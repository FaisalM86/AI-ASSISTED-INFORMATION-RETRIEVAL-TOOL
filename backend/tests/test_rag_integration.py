"""
Integration tests for RAG service with query router

Tests the full flow:
1. User query → Query processing
2. Query → Retrieval 
3. Retrieval → RAG answer generation
4. Full endpoint integration with mocked Azure OpenAI
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from datetime import datetime

from app.main import app
from app.schemas.query import CitationResponse


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def mock_retrieval_results():
    """Mock successful retrieval results"""
    return [
        CitationResponse(
            paragraph_id="para_bachelor_180",
            content="En bachelorgrad skal ha et omfang på 180 studiepoeng.",
            section_reference="§ 3-1",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.95
        ),
        CitationResponse(
            paragraph_id="para_bachelor_structure",
            content="Graden skal ha en bredde og faglig sammenheng som kvalifiserer for videre studier.",
            section_reference="§ 3-2",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.88
        ),
        CitationResponse(
            paragraph_id="para_bachelor_specialization",
            content="Graden skal bygge på et spesialisert studium som gir innsikt og oversikt i et fagområde.",
            section_reference="§ 3-3",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.82
        )
    ]


class TestRAGIntegrationRetrievalOnly:
    """Test retrieval without RAG answer generation"""
    
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_query_without_rag(self, mock_process, mock_retrieve, client, mock_retrieval_results):
        """Test standard query without RAG answer generation"""
        # Mock query processing
        mock_process.return_value = {
            "query": "What are bachelor requirements?",
            "normalized_query": "what are bachelor requirements?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="en",
            total_results=len(mock_retrieval_results)
        )
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "What are bachelor requirements?",
            "top_k": 5,
            "generate_answer": False
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "query" in data
        assert "citations" in data
        assert "rag_answer" in data
        assert data["rag_answer"] is None  # No RAG answer requested
        assert len(data["citations"]) == 3


class TestRAGIntegrationWithAnswer:
    """Test full RAG pipeline integration"""
    
    @patch('app.services.rag.rag_service.client.chat.completions.create')
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_query_with_valid_rag_answer(
        self, 
        mock_process, 
        mock_retrieve, 
        mock_openai,
        client, 
        mock_retrieval_results
    ):
        """Test complete RAG flow with valid citations"""
        # Mock query processing
        mock_process.return_value = {
            "query": "What are bachelor requirements?",
            "normalized_query": "what are bachelor requirements?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="en",
            total_results=len(mock_retrieval_results)
        )
        
        # Mock OpenAI response with proper citations
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = (
            "According to Norwegian regulations, bachelor degrees require 180 credits [para_bachelor_180]. "
            "The degree must have breadth and academic coherence that qualifies for further studies [para_bachelor_structure]. "
            "Additionally, the degree should build on specialized studies that provide insight and overview in a subject area [para_bachelor_specialization]."
        )
        mock_completion.choices[0].finish_reason = "stop"
        mock_completion.usage.prompt_tokens = 500
        mock_completion.usage.completion_tokens = 100
        mock_completion.usage.total_tokens = 600
        mock_openai.return_value = mock_completion
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "What are bachelor requirements?",
            "top_k": 5,
            "generate_answer": True
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "rag_answer" in data
        assert data["rag_answer"] is not None
        
        rag_answer = data["rag_answer"]
        assert "answer" in rag_answer
        assert "citations_used" in rag_answer
        assert "is_grounded" in rag_answer
        assert "confidence_score" in rag_answer
        
        # Verify answer is grounded
        assert rag_answer["is_grounded"] is True
        assert len(rag_answer["citations_used"]) == 3
        assert len(rag_answer["citation_validation_errors"]) == 0
        assert rag_answer["confidence_score"] > 0.5
        
        # Verify citations are properly extracted
        citation_ids = [c["paragraph_id"] for c in rag_answer["citations_used"]]
        assert "para_bachelor_180" in citation_ids
        assert "para_bachelor_structure" in citation_ids
        assert "para_bachelor_specialization" in citation_ids
    
    @patch('app.services.rag.rag_service.client.chat.completions.create')
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_query_with_invalid_citations(
        self, 
        mock_process, 
        mock_retrieve, 
        mock_openai,
        client, 
        mock_retrieval_results
    ):
        """Test RAG with answer containing invalid citation references"""
        # Mock query processing
        mock_process.return_value = {
            "query": "What are bachelor requirements?",
            "normalized_query": "what are bachelor requirements?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="en",
            total_results=len(mock_retrieval_results)
        )
        
        # Mock OpenAI response with invalid citation
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = (
            "Bachelor degrees require 180 credits [para_invalid_999]."
        )
        mock_completion.choices[0].finish_reason = "stop"
        mock_completion.usage.prompt_tokens = 500
        mock_completion.usage.completion_tokens = 50
        mock_completion.usage.total_tokens = 550
        mock_openai.return_value = mock_completion
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "What are bachelor requirements?",
            "top_k": 5,
            "generate_answer": True
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Answer should not be grounded
        rag_answer = data["rag_answer"]
        assert rag_answer["is_grounded"] is False
        assert len(rag_answer["citation_validation_errors"]) > 0
        assert rag_answer["citation_validation_errors"][0]["error_type"] == "not_found"
        assert rag_answer["confidence_score"] == 0.0
    
    @patch('app.services.rag.rag_service.client.chat.completions.create')
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_query_with_no_citations_in_answer(
        self, 
        mock_process, 
        mock_retrieve, 
        mock_openai,
        client, 
        mock_retrieval_results
    ):
        """Test RAG with answer containing no citation markers"""
        # Mock query processing
        mock_process.return_value = {
            "query": "What are bachelor requirements?",
            "normalized_query": "what are bachelor requirements?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="en",
            total_results=len(mock_retrieval_results)
        )
        
        # Mock OpenAI response without citations
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = "Bachelor degrees require 180 credits."
        mock_completion.choices[0].finish_reason = "stop"
        mock_completion.usage.prompt_tokens = 500
        mock_completion.usage.completion_tokens = 30
        mock_completion.usage.total_tokens = 530
        mock_openai.return_value = mock_completion
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "What are bachelor requirements?",
            "top_k": 5,
            "generate_answer": True
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Answer should not be grounded
        rag_answer = data["rag_answer"]
        assert rag_answer["is_grounded"] is False
        assert len(rag_answer["citations_used"]) == 0
        assert rag_answer["confidence_score"] == 0.0


class TestRAGIntegrationErrorCases:
    """Test error handling in RAG integration"""
    
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_rag_request_with_no_retrieved_citations(
        self, 
        mock_process, 
        mock_retrieve, 
        client
    ):
        """Test RAG request when no citations are retrieved"""
        # Mock query processing
        mock_process.return_value = {
            "query": "Obscure query with no results",
            "normalized_query": "obscure query with no results",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock empty retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=[],
            query_language_detected="en",
            total_results=0
        )
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "Obscure query with no results",
            "top_k": 5,
            "generate_answer": True
        })
        
        # Should return 400 error
        assert response.status_code == 400
        assert "no relevant citations found" in response.json()["detail"].lower()
    
    @patch('app.services.rag.rag_service.client.chat.completions.create')
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_rag_openai_api_failure(
        self, 
        mock_process, 
        mock_retrieve, 
        mock_openai,
        client,
        mock_retrieval_results
    ):
        """Test handling of OpenAI API failures"""
        # Mock query processing
        mock_process.return_value = {
            "query": "What are bachelor requirements?",
            "normalized_query": "what are bachelor requirements?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="en",
            total_results=len(mock_retrieval_results)
        )
        
        # Mock OpenAI failure
        mock_openai.side_effect = Exception("OpenAI API error")
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "What are bachelor requirements?",
            "top_k": 5,
            "generate_answer": True
        })
        
        # Should return 500 error
        assert response.status_code == 500
        assert "failed to generate answer" in response.json()["detail"].lower()


class TestRAGIntegrationNorwegianQuery:
    """Test RAG with Norwegian queries"""
    
    @patch('app.services.rag.rag_service.client.chat.completions.create')
    @patch('app.services.retrieval.retrieval_service.retrieve')
    @patch('app.services.query.query_service.process_query')
    def test_norwegian_query_english_answer(
        self, 
        mock_process, 
        mock_retrieve, 
        mock_openai,
        client, 
        mock_retrieval_results
    ):
        """Test that Norwegian queries get English RAG answers"""
        # Mock query processing - Norwegian detected
        mock_process.return_value = {
            "query": "Hva er kravene til bachelorgrad?",
            "normalized_query": "hva er kravene til bachelorgrad?",
            "language": "no",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult
        mock_retrieve.return_value = RetrievalResult(
            citations=mock_retrieval_results,
            query_language_detected="no",
            total_results=len(mock_retrieval_results)
        )
        
        # Mock OpenAI response - should be in English
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = (
            "Bachelor degrees require 180 credits [para_bachelor_180]."
        )
        mock_completion.choices[0].finish_reason = "stop"
        mock_completion.usage.prompt_tokens = 500
        mock_completion.usage.completion_tokens = 50
        mock_completion.usage.total_tokens = 550
        mock_openai.return_value = mock_completion
        
        # Make request
        response = client.post("/api/query/ask", json={
            "query": "Hva er kravene til bachelorgrad?",
            "top_k": 5,
            "generate_answer": True
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify Norwegian query detected
        assert data["query_language_detected"] == "no"
        
        # Verify English answer generated
        rag_answer = data["rag_answer"]
        assert rag_answer is not None
        assert "Bachelor" in rag_answer["answer"]  # English content

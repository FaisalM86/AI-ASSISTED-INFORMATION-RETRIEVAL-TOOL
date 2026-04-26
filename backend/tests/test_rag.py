"""
Unit tests for RAG service

Tests cover:
- Prompt building with citations
- Answer generation via OpenAI
- Citation extraction from answers
- Citation validation against retrieved content
- Answer quality assessment
- Complete RAG pipeline orchestration
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from app.services.rag import RAGService, rag_service
from app.schemas.query import (
    CitationResponse,
    ExtractedCitation,
    CitationValidationError,
    RAGAnswerResponse
)


@pytest.fixture
def sample_citations():
    """Sample retrieved citations for testing"""
    return [
        CitationResponse(
            paragraph_id="para_001",
            content="En bachelorgrad skal ha et omfang på 180 studiepoeng.",
            section_reference="§ 3-1",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.92
        ),
        CitationResponse(
            paragraph_id="para_002",
            content="Graden skal ha en bredde og faglig sammenheng som kvalifiserer for videre studier.",
            section_reference="§ 3-2",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.78
        ),
        CitationResponse(
            paragraph_id="para_003",
            content="Mastergraden skal ha et omfang på 120 studiepoeng.",
            section_reference="§ 4-1",
            document_title="Forskrift om studier og eksamener ved UiO",
            source="lovdata",
            publication_date=datetime(2023, 1, 1),
            relevance_score=0.65
        )
    ]


@pytest.fixture
def rag_svc():
    """RAG service instance for testing"""
    return RAGService()


class TestPromptBuilding:
    """Test prompt building functionality"""
    
    def test_build_rag_prompt_structure(self, rag_svc, sample_citations):
        """Test that prompt has correct structure with system and user messages"""
        query = "What are the credit requirements for a bachelor degree?"
        messages = rag_svc.build_rag_prompt(query, sample_citations, "en")
        
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert "Question:" in messages[1]["content"]
        assert query in messages[1]["content"]
    
    def test_build_rag_prompt_includes_citations(self, rag_svc, sample_citations):
        """Test that prompt includes all citation details"""
        query = "Bachelor requirements?"
        messages = rag_svc.build_rag_prompt(query, sample_citations, "en")
        
        system_content = messages[0]["content"]
        
        # Check all citations are included
        for citation in sample_citations:
            assert citation.paragraph_id in system_content
            assert citation.section_reference in system_content
            assert citation.content in system_content
            assert citation.document_title in system_content
    
    def test_build_rag_prompt_citation_instructions(self, rag_svc, sample_citations):
        """Test that prompt includes citation format instructions"""
        query = "Test query"
        messages = rag_svc.build_rag_prompt(query, sample_citations, "en")
        
        system_content = messages[0]["content"]
        
        # Check key instructions are present
        assert "paragraph ID" in system_content.lower() or "paragraph_id" in system_content
        assert "[paragraph_id]" in system_content
        assert "Norwegian" in system_content
        assert "English" in system_content
    
    def test_build_rag_prompt_language_info(self, rag_svc, sample_citations):
        """Test that detected language is included in prompt"""
        query = "Test query"
        
        # Test with English
        messages_en = rag_svc.build_rag_prompt(query, sample_citations, "en")
        assert "en" in messages_en[0]["content"].lower()
        
        # Test with Norwegian
        messages_no = rag_svc.build_rag_prompt(query, sample_citations, "no")
        assert "no" in messages_no[0]["content"].lower()


class TestCitationExtraction:
    """Test citation extraction from generated answers"""
    
    def test_extract_single_citation(self, rag_svc):
        """Test extracting a single citation from answer"""
        answer = "Bachelor degrees require 180 credits [para_001]."
        extracted = rag_svc.extract_citations(answer)
        
        assert len(extracted) == 1
        assert extracted[0].paragraph_id == "para_001"
        assert extracted[0].confidence > 0.0
    
    def test_extract_multiple_citations(self, rag_svc):
        """Test extracting multiple unique citations"""
        answer = (
            "Bachelor degrees require 180 credits [para_001]. "
            "Master degrees need 120 credits [para_002]."
        )
        extracted = rag_svc.extract_citations(answer)
        
        assert len(extracted) == 2
        ids = [c.paragraph_id for c in extracted]
        assert "para_001" in ids
        assert "para_002" in ids
    
    def test_extract_duplicate_citations(self, rag_svc):
        """Test that duplicate citations are counted once with higher confidence"""
        answer = (
            "Bachelor degrees require 180 credits [para_001]. "
            "The rule is clear [para_001]. "
            "As stated in [para_001], this is mandatory."
        )
        extracted = rag_svc.extract_citations(answer)
        
        # Should only return one citation despite multiple occurrences
        assert len(extracted) == 1
        assert extracted[0].paragraph_id == "para_001"
        # Confidence should be higher due to multiple mentions
        assert extracted[0].confidence > 0.9
    
    def test_extract_no_citations(self, rag_svc):
        """Test extraction from answer with no citations"""
        answer = "This answer has no citations at all."
        extracted = rag_svc.extract_citations(answer)
        
        assert len(extracted) == 0
    
    def test_extract_various_id_formats(self, rag_svc):
        """Test extraction of various paragraph ID formats"""
        answer = (
            "Reference [para_001], [doc_123_para_456], "
            "[section-3-1], [123abc]."
        )
        extracted = rag_svc.extract_citations(answer)
        
        assert len(extracted) == 4
        ids = [c.paragraph_id for c in extracted]
        assert "para_001" in ids
        assert "doc_123_para_456" in ids
        assert "section-3-1" in ids
        assert "123abc" in ids


class TestCitationValidation:
    """Test citation validation against retrieved content"""
    
    def test_validate_all_valid(self, rag_svc, sample_citations):
        """Test validation when all citations are valid"""
        extracted = [
            ExtractedCitation(paragraph_id="para_001", section_reference="", confidence=0.9),
            ExtractedCitation(paragraph_id="para_002", section_reference="", confidence=0.85)
        ]
        
        validated, errors = rag_svc.validate_citations(extracted, sample_citations)
        
        assert len(validated) == 2
        assert len(errors) == 0
        # Check section references were filled
        assert validated[0].section_reference == "§ 3-1"
        assert validated[1].section_reference == "§ 3-2"
    
    def test_validate_not_found(self, rag_svc, sample_citations):
        """Test validation when citation not found in retrieved"""
        extracted = [
            ExtractedCitation(paragraph_id="para_999", section_reference="", confidence=0.9)
        ]
        
        validated, errors = rag_svc.validate_citations(extracted, sample_citations)
        
        assert len(validated) == 0
        assert len(errors) == 1
        assert errors[0].paragraph_id == "para_999"
        assert errors[0].error_type == "not_found"
    
    def test_validate_low_relevance(self, rag_svc):
        """Test validation rejects low relevance citations"""
        low_relevance = CitationResponse(
            paragraph_id="para_low",
            content="Some content",
            section_reference="§ 5",
            document_title="Test Doc",
            source="lovdata",
            relevance_score=0.1  # Below threshold
        )
        
        extracted = [
            ExtractedCitation(paragraph_id="para_low", section_reference="", confidence=0.9)
        ]
        
        validated, errors = rag_svc.validate_citations(extracted, [low_relevance])
        
        assert len(validated) == 0
        assert len(errors) == 1
        assert errors[0].error_type == "low_relevance"
    
    def test_validate_mixed_results(self, rag_svc, sample_citations):
        """Test validation with mix of valid and invalid citations"""
        extracted = [
            ExtractedCitation(paragraph_id="para_001", section_reference="", confidence=0.9),
            ExtractedCitation(paragraph_id="para_999", section_reference="", confidence=0.8),
            ExtractedCitation(paragraph_id="para_002", section_reference="", confidence=0.85)
        ]
        
        validated, errors = rag_svc.validate_citations(extracted, sample_citations)
        
        assert len(validated) == 2
        assert len(errors) == 1
        validated_ids = [c.paragraph_id for c in validated]
        assert "para_001" in validated_ids
        assert "para_002" in validated_ids


class TestAnswerQualityAssessment:
    """Test answer quality and grounding assessment"""
    
    def test_assess_grounded_answer(self, rag_svc):
        """Test assessment of properly grounded answer"""
        answer = "Bachelor degrees require 180 credits [para_001] and proper structure [para_002]."
        validated = [
            ExtractedCitation(paragraph_id="para_001", section_reference="§ 3-1", confidence=0.9),
            ExtractedCitation(paragraph_id="para_002", section_reference="§ 3-2", confidence=0.85)
        ]
        errors = []
        metadata = {"finish_reason": "stop", "total_tokens": 150}
        
        is_grounded, confidence = rag_svc.assess_answer_quality(
            answer, validated, errors, metadata
        )
        
        assert is_grounded is True
        assert confidence > 0.5
    
    def test_assess_no_citations(self, rag_svc):
        """Test assessment when no citations are present"""
        answer = "This answer has no citations."
        validated = []
        errors = []
        metadata = {"finish_reason": "stop", "total_tokens": 50}
        
        is_grounded, confidence = rag_svc.assess_answer_quality(
            answer, validated, errors, metadata
        )
        
        assert is_grounded is False
        assert confidence == 0.0
    
    def test_assess_with_validation_errors(self, rag_svc):
        """Test assessment when validation errors exist"""
        answer = "Test answer [para_001]."
        validated = []
        errors = [
            CitationValidationError(
                paragraph_id="para_001",
                error_type="not_found",
                details="Not found"
            )
        ]
        metadata = {"finish_reason": "stop", "total_tokens": 50}
        
        is_grounded, confidence = rag_svc.assess_answer_quality(
            answer, validated, errors, metadata
        )
        
        assert is_grounded is False
        assert confidence == 0.0
    
    def test_assess_truncated_answer(self, rag_svc):
        """Test assessment when answer was truncated"""
        answer = "This is a truncated answer [para_001]..."
        validated = [
            ExtractedCitation(paragraph_id="para_001", section_reference="§ 3-1", confidence=0.9)
        ]
        errors = []
        metadata = {"finish_reason": "length", "total_tokens": 1000}  # Hit token limit
        
        is_grounded, confidence = rag_svc.assess_answer_quality(
            answer, validated, errors, metadata
        )
        
        assert is_grounded is False
    
    def test_assess_short_answer(self, rag_svc):
        """Test assessment when answer is too short"""
        answer = "Yes [para_001]."  # Too short
        validated = [
            ExtractedCitation(paragraph_id="para_001", section_reference="§ 3-1", confidence=0.9)
        ]
        errors = []
        metadata = {"finish_reason": "stop", "total_tokens": 20}
        
        is_grounded, confidence = rag_svc.assess_answer_quality(
            answer, validated, errors, metadata
        )
        
        assert is_grounded is False


class TestRAGPipeline:
    """Test complete RAG pipeline"""
    
    @patch.object(RAGService, 'generate_answer')
    def test_generate_rag_answer_success(self, mock_generate, rag_svc, sample_citations):
        """Test successful RAG answer generation"""
        # Mock OpenAI response
        mock_answer = "Bachelor degrees require 180 credits [para_001] as specified in regulations [para_002]."
        mock_metadata = {
            "model": "gpt-4",
            "prompt_tokens": 500,
            "completion_tokens": 100,
            "total_tokens": 600,
            "finish_reason": "stop"
        }
        mock_generate.return_value = (mock_answer, mock_metadata)
        
        # Generate answer
        query = "What are bachelor degree requirements?"
        result = rag_svc.generate_rag_answer(query, sample_citations, "en")
        
        # Verify result structure
        assert isinstance(result, RAGAnswerResponse)
        assert result.answer == mock_answer
        assert len(result.citations_used) > 0
        assert result.is_grounded is True
        assert result.confidence_score > 0.0
        assert "model" in result.generation_metadata
    
    def test_generate_rag_answer_no_citations(self, rag_svc):
        """Test that RAG fails without citations"""
        query = "Test query"
        
        with pytest.raises(ValueError, match="Cannot generate answer without retrieved citations"):
            rag_svc.generate_rag_answer(query, [], "en")
    
    @patch.object(RAGService, 'generate_answer')
    def test_generate_rag_answer_invalid_citations(self, mock_generate, rag_svc, sample_citations):
        """Test RAG with answer containing invalid citations"""
        # Mock answer with non-existent citation
        mock_answer = "Bachelor degrees require 180 credits [para_999]."
        mock_metadata = {
            "model": "gpt-4",
            "finish_reason": "stop",
            "total_tokens": 100
        }
        mock_generate.return_value = (mock_answer, mock_metadata)
        
        query = "What are bachelor degree requirements?"
        result = rag_svc.generate_rag_answer(query, sample_citations, "en")
        
        # Should have validation errors and not be grounded
        assert len(result.citation_validation_errors) > 0
        assert result.is_grounded is False
        assert result.confidence_score == 0.0
    
    @patch.object(RAGService, 'generate_answer')
    def test_generate_rag_answer_no_extracted_citations(self, mock_generate, rag_svc, sample_citations):
        """Test RAG with answer containing no citation markers"""
        # Mock answer without citations
        mock_answer = "Bachelor degrees require 180 credits."
        mock_metadata = {
            "model": "gpt-4",
            "finish_reason": "stop",
            "total_tokens": 100
        }
        mock_generate.return_value = (mock_answer, mock_metadata)
        
        query = "What are bachelor degree requirements?"
        result = rag_svc.generate_rag_answer(query, sample_citations, "en")
        
        # Should not be grounded
        assert len(result.citations_used) == 0
        assert result.is_grounded is False


class TestServiceInstance:
    """Test service singleton and initialization"""
    
    def test_rag_service_singleton(self):
        """Test that rag_service is properly instantiated"""
        assert rag_service is not None
        assert isinstance(rag_service, RAGService)
        assert hasattr(rag_service, 'client')
        assert hasattr(rag_service, 'chat_model')

import pytest
import pytest_asyncio
from unittest.mock import MagicMock, patch
from datetime import datetime

from app.services.retrieval import RetrievalService, retrieval_service
from app.schemas.query import CitationResponse, RetrievalResult


@pytest.mark.asyncio
async def test_semantic_search():
    """Test pure semantic/vector search"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.vector_search.return_value = [
            {"id": "para-1", "content": "Test content 1", "@search.score": 0.95},
            {"id": "para-2", "content": "Test content 2", "@search.score": 0.85}
        ]
        
        embedding = [0.1] * 1536
        results = service.semantic_search(embedding, top_k=5)
        
        assert len(results) == 2
        mock_search.vector_search.assert_called_once_with(embedding, 5)


@pytest.mark.asyncio
async def test_hybrid_search():
    """Test hybrid search (vector + lexical)"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.hybrid_search.return_value = [
            {"id": "para-1", "content": "Test content", "@search.score": 0.9}
        ]
        
        query = "test query"
        embedding = [0.1] * 1536
        results = service.hybrid_search(query, embedding, top_k=5)
        
        assert len(results) == 1
        mock_search.hybrid_search.assert_called_once_with(query, embedding, 5)


@pytest.mark.asyncio
async def test_deduplicate_results():
    """Test deduplication removes duplicate paragraph_ids"""
    service = RetrievalService()
    
    results = [
        {"id": "para-1", "content": "Content 1"},
        {"id": "para-2", "content": "Content 2"},
        {"id": "para-1", "content": "Content 1 duplicate"},  # Duplicate
        {"id": "para-3", "content": "Content 3"}
    ]
    
    deduplicated = service.deduplicate_results(results)
    
    assert len(deduplicated) == 3
    ids = [r["id"] for r in deduplicated]
    assert ids == ["para-1", "para-2", "para-3"]


@pytest.mark.asyncio
async def test_score_and_rank_results():
    """Test scoring and ranking by relevance"""
    service = RetrievalService()
    
    results = [
        {"id": "para-1", "@search.score": 0.7},
        {"id": "para-2", "@search.score": 0.9},
        {"id": "para-3", "@search.score": 0.5}
    ]
    
    ranked = service.score_and_rank_results(results)
    
    # Should be sorted by score descending
    assert ranked[0]["id"] == "para-2"  # Highest score
    assert ranked[1]["id"] == "para-1"
    assert ranked[2]["id"] == "para-3"  # Lowest score
    
    # Should have normalized relevance_score
    assert all("relevance_score" in r for r in ranked)
    assert ranked[0]["relevance_score"] == 1.0  # Normalized to max


@pytest.mark.asyncio
async def test_format_citations():
    """Test formatting search results as CitationResponse objects"""
    service = RetrievalService()
    
    results = [
        {
            "id": "para-1",
            "content": "Test content",
            "section_reference": "§ 1",
            "document_title": "Test Document",
            "source": "lovdata",
            "publication_date": "2024-01-15T10:00:00",
            "relevance_score": 0.95
        }
    ]
    
    citations = service.format_citations(results)
    
    assert len(citations) == 1
    assert isinstance(citations[0], CitationResponse)
    assert citations[0].paragraph_id == "para-1"
    assert citations[0].content == "Test content"
    assert citations[0].section_reference == "§ 1"
    assert citations[0].relevance_score == 0.95


@pytest.mark.asyncio
async def test_format_citations_missing_fields():
    """Test formatting handles missing/null fields gracefully"""
    service = RetrievalService()
    
    results = [
        {
            "id": "para-1",
            "content": "Test content",
            "section_reference": "§ 1",
            "document_title": "Test Document",
            "source": "lovdata",
            "publication_date": None,  # Missing date
            "relevance_score": 0.8
        }
    ]
    
    citations = service.format_citations(results)
    
    assert len(citations) == 1
    assert citations[0].publication_date is None


@pytest.mark.asyncio
async def test_retrieve_hybrid_mode():
    """Test complete retrieval pipeline with hybrid search"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.hybrid_search.return_value = [
            {
                "id": "para-1",
                "content": "Test content 1",
                "section_reference": "§ 1",
                "document_title": "Test Doc",
                "source": "lovdata",
                "publication_date": None,
                "@search.score": 0.95
            },
            {
                "id": "para-2",
                "content": "Test content 2",
                "section_reference": "§ 2",
                "document_title": "Test Doc",
                "source": "lovdata",
                "publication_date": None,
                "@search.score": 0.85
            }
        ]
        
        query = "test query"
        embedding = [0.1] * 1536
        result = service.retrieve(query, embedding, top_k=2, use_hybrid=True)
        
        assert isinstance(result, RetrievalResult)
        assert len(result.citations) == 2
        assert result.total_results == 2
        mock_search.hybrid_search.assert_called_once()


@pytest.mark.asyncio
async def test_retrieve_semantic_mode():
    """Test retrieval with semantic-only search"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.vector_search.return_value = [
            {
                "id": "para-1",
                "content": "Test content",
                "section_reference": "§ 1",
                "document_title": "Test Doc",
                "source": "lovdata",
                "publication_date": None,
                "@search.score": 0.9
            }
        ]
        
        embedding = [0.1] * 1536
        result = service.retrieve("test", embedding, top_k=1, use_hybrid=False)
        
        assert len(result.citations) == 1
        mock_search.vector_search.assert_called_once()


@pytest.mark.asyncio
async def test_retrieve_with_deduplication():
    """Test retrieval deduplicates results"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.hybrid_search.return_value = [
            {
                "id": "para-1",
                "content": "Content 1",
                "section_reference": "§ 1",
                "document_title": "Doc",
                "source": "lovdata",
                "publication_date": None,
                "@search.score": 0.9
            },
            {
                "id": "para-1",  # Duplicate
                "content": "Content 1",
                "section_reference": "§ 1",
                "document_title": "Doc",
                "source": "lovdata",
                "publication_date": None,
                "@search.score": 0.85
            }
        ]
        
        embedding = [0.1] * 1536
        result = service.retrieve("test", embedding, top_k=5, use_hybrid=True)
        
        # Should only have one result after deduplication
        assert len(result.citations) == 1


@pytest.mark.asyncio
async def test_retrieve_empty_results():
    """Test retrieval handles empty results gracefully"""
    service = RetrievalService()
    
    with patch('app.services.retrieval.azure_search_service') as mock_search:
        mock_search.hybrid_search.return_value = []
        
        embedding = [0.1] * 1536
        result = service.retrieve("test", embedding, top_k=5, use_hybrid=True)
        
        assert len(result.citations) == 0
        assert result.total_results == 0

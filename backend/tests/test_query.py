import pytest
import pytest_asyncio
from unittest.mock import MagicMock, patch

from app.services.query import QueryService, query_service


@pytest.mark.asyncio
async def test_detect_language_norwegian():
    """Test language detection for Norwegian query"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.detect_language.return_value = "Norwegian"
        
        language = service.detect_language("Hva sier § 3 om studiepoeng?")
        
        assert language == "no"
        mock_openai.detect_language.assert_called_once()


@pytest.mark.asyncio
async def test_detect_language_english():
    """Test language detection for English query"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.detect_language.return_value = "English"
        
        language = service.detect_language("What does section 3 say about credits?")
        
        assert language == "en"


@pytest.mark.asyncio
async def test_detect_language_fallback():
    """Test language detection fallback on error"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.detect_language.side_effect = Exception("API error")
        
        language = service.detect_language("Some query")
        
        assert language == "en"  # Should fallback to English


@pytest.mark.asyncio
async def test_normalize_query_norwegian():
    """Test Norwegian query normalization with legal patterns"""
    service = QueryService()
    
    query = "Hva sier § 3 første ledd om studiepoeng?"
    normalized = service.normalize_query(query, "no")
    
    # Should convert "første" to "1."
    assert "1. ledd" in normalized or "1.ledd" in normalized
    assert "§ 3" in normalized


@pytest.mark.asyncio
async def test_normalize_query_english():
    """Test English query normalization (no legal pattern conversion)"""
    service = QueryService()
    
    query = "What does section 3 say about credits?"
    normalized = service.normalize_query(query, "en")
    
    # Should just apply light normalization
    assert "section 3" in normalized.lower()
    assert len(normalized) > 0


@pytest.mark.asyncio
async def test_generate_query_embedding():
    """Test embedding generation"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.get_embedding.return_value = [0.1] * 1536
        
        embedding = service.generate_query_embedding("test query")
        
        assert isinstance(embedding, list)
        assert len(embedding) == 1536
        mock_openai.get_embedding.assert_called_once_with("test query")


@pytest.mark.asyncio
async def test_generate_query_embedding_failure():
    """Test embedding generation error handling"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.get_embedding.side_effect = Exception("API error")
        
        with pytest.raises(RuntimeError, match="Embedding generation failed"):
            service.generate_query_embedding("test query")


@pytest.mark.asyncio
async def test_process_query_complete_flow():
    """Test complete query processing pipeline"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.detect_language.return_value = "Norwegian"
        mock_openai.get_embedding.return_value = [0.1] * 1536
        
        result = service.process_query("Hva sier § 3 første ledd?")
        
        assert "original_query" in result
        assert "normalized_query" in result
        assert "language" in result
        assert "embedding" in result
        assert result["language"] == "no"
        assert len(result["embedding"]) == 1536


@pytest.mark.asyncio
async def test_process_query_with_provided_language():
    """Test query processing with language override"""
    service = QueryService()
    
    with patch('app.services.query.azure_openai_service') as mock_openai:
        mock_openai.get_embedding.return_value = [0.1] * 1536
        
        result = service.process_query("Some query", language="en")
        
        assert result["language"] == "en"
        # Should not call detect_language when language is provided
        mock_openai.detect_language.assert_not_called()


@pytest.mark.asyncio
async def test_normalize_norwegian_ordinals():
    """Test Norwegian ordinal conversion in queries"""
    service = QueryService()
    
    test_cases = [
        ("første ledd", "1. ledd"),
        ("andre avsnitt", "2. avsnitt"),
        ("tredje kapittel", "3. kapittel"),
    ]
    
    for input_text, expected in test_cases:
        normalized = service.normalize_query(input_text, "no")
        assert expected in normalized

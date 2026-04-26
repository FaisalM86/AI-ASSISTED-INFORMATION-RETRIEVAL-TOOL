import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from app.services.embeddings import generate_embeddings_batch, generate_single_embedding
from app.models.retrieval_unit import RetrievalUnit


@pytest.mark.asyncio
async def test_generate_embeddings_batch_success(mock_azure_openai_service, sample_retrieval_units):
    """Test successful batch embedding generation"""
    # Mock the OpenAI service to return embeddings
    mock_azure_openai_service.get_embedding.return_value = [0.1] * 1536
    
    # Generate embeddings
    successful, failed = await generate_embeddings_batch(sample_retrieval_units, batch_size=10)
    
    # Verify results
    assert len(successful) == 5
    assert len(failed) == 0
    
    # Check that each result has unit_id and embedding
    for unit_id, embedding in successful:
        assert isinstance(unit_id, type(uuid4()))
        assert isinstance(embedding, list)
        assert len(embedding) == 1536


@pytest.mark.asyncio
async def test_generate_embeddings_batch_with_batching(mock_azure_openai_service, sample_retrieval_units):
    """Test batch embedding generation with small batch size"""
    mock_azure_openai_service.get_embedding.return_value = [0.1] * 1536
    
    # Generate embeddings with batch size of 2
    successful, failed = await generate_embeddings_batch(sample_retrieval_units, batch_size=2)
    
    # Should still get all 5 embeddings
    assert len(successful) == 5
    assert len(failed) == 0


@pytest.mark.asyncio
async def test_generate_embeddings_batch_partial_failure(mock_azure_openai_service, sample_retrieval_units):
    """Test handling of partial failures during embedding generation"""
    # Mock to fail on third call
    call_count = [0]
    
    def mock_get_embedding(text):
        call_count[0] += 1
        if call_count[0] == 3:
            raise Exception("Rate limit exceeded")
        return [0.1] * 1536
    
    mock_azure_openai_service.get_embedding.side_effect = mock_get_embedding
    
    # Generate embeddings with batch size of 1
    successful, failed = await generate_embeddings_batch(sample_retrieval_units, batch_size=1)
    
    # Should have some successful and some failed
    assert len(successful) == 4
    assert len(failed) == 1


@pytest.mark.asyncio
async def test_generate_embeddings_retry_logic(mock_azure_openai_service, sample_retrieval_units):
    """Test retry logic for rate limiting errors"""
    # Mock to fail twice then succeed
    call_count = [0]
    
    def mock_get_embedding(text):
        call_count[0] += 1
        if call_count[0] <= 2:
            raise Exception("429 Rate limit exceeded")
        return [0.1] * 1536
    
    mock_azure_openai_service.get_embedding.side_effect = mock_get_embedding
    
    # Generate embeddings (should retry and eventually succeed)
    successful, failed = await generate_embeddings_batch([sample_retrieval_units[0]], batch_size=1)
    
    # Should succeed after retries
    assert len(successful) == 1
    assert len(failed) == 0


@pytest.mark.asyncio
async def test_generate_single_embedding(mock_azure_openai_service):
    """Test single embedding generation"""
    mock_azure_openai_service.get_embedding.return_value = [0.1] * 1536
    
    embedding = await generate_single_embedding("Test Norwegian text")
    
    assert isinstance(embedding, list)
    assert len(embedding) == 1536
    mock_azure_openai_service.get_embedding.assert_called_once_with("Test Norwegian text")


@pytest.mark.asyncio
async def test_generate_embeddings_empty_list(mock_azure_openai_service):
    """Test embedding generation with empty list"""
    successful, failed = await generate_embeddings_batch([], batch_size=10)
    
    assert len(successful) == 0
    assert len(failed) == 0

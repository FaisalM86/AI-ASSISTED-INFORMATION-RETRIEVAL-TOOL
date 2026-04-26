import pytest
import pytest_asyncio
from sqlalchemy import select, func

from app.services.indexing import index_document, reindex_all_documents, get_indexing_status
from app.models.retrieval_unit import RetrievalUnit
from app.models.document import Document, DocumentStatus


@pytest.mark.asyncio
async def test_index_document_success(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test successful document indexing"""
    # Index the document
    result = await index_document(sample_document.id, test_db)
    
    # Verify results
    assert result["total"] == 5
    assert result["successful"] == 5
    assert result["failed"] == 0
    assert len(result["errors"]) == 0
    
    # Verify database updates
    units_result = await test_db.execute(
        select(RetrievalUnit)
        .where(RetrievalUnit.document_id == sample_document.id)
        .where(RetrievalUnit.embedding_indexed == True)
    )
    indexed_units = units_result.scalars().all()
    assert len(indexed_units) == 5
    
    # Verify document status updated to INDEXED
    await test_db.refresh(sample_document)
    assert sample_document.status == DocumentStatus.INDEXED


@pytest.mark.asyncio
async def test_index_document_no_unindexed_units(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test indexing when all units are already indexed"""
    # Mark all units as indexed
    for unit in sample_retrieval_units:
        unit.embedding_indexed = True
    await test_db.commit()
    
    # Try to index
    result = await index_document(sample_document.id, test_db)
    
    # Should return early with no work done
    assert result["total"] == 0
    assert result["message"] == "No unindexed units found"


@pytest.mark.asyncio
async def test_index_document_partial_failure(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test handling of partial indexing failures"""
    # Mock Azure Search to report partial failure
    mock_azure_search_service.index_documents.return_value = {
        "success": True,
        "successful": 3,
        "failed": 2,
        "errors": [
            {"key": "test-para-3", "error": "Invalid field"},
            {"key": "test-para-4", "error": "Schema mismatch"}
        ]
    }
    
    # Index the document
    result = await index_document(sample_document.id, test_db)
    
    # Verify partial success
    assert result["total"] == 5
    assert result["successful"] == 5  # Embeddings succeeded
    assert len(result["errors"]) > 0  # But some indexing failed


@pytest.mark.asyncio
async def test_index_document_not_found(test_db, mock_azure_openai_service, mock_azure_search_service):
    """Test indexing a non-existent document"""
    from uuid import uuid4
    
    fake_id = uuid4()
    result = await index_document(fake_id, test_db)
    
    assert result["total"] == 0
    assert result["message"] == "Document not found"


@pytest.mark.asyncio
async def test_reindex_all_documents(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test bulk reindexing of all documents"""
    result = await reindex_all_documents(test_db, source=None, force=False)
    
    assert result["total_documents"] == 1
    assert result["successful_documents"] == 1
    assert result["failed_documents"] == 0
    assert result["total_units_indexed"] == 5


@pytest.mark.asyncio
async def test_reindex_all_documents_with_force(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test forced reindexing (reindex already-indexed documents)"""
    # Mark all units as indexed
    for unit in sample_retrieval_units:
        unit.embedding_indexed = True
    await test_db.commit()
    
    # Force reindex
    result = await reindex_all_documents(test_db, source=None, force=True)
    
    # Should reindex despite already being indexed
    assert result["total_documents"] == 1
    assert result["successful_documents"] == 1
    assert result["total_units_indexed"] == 5


@pytest.mark.asyncio
async def test_reindex_all_documents_with_source_filter(
    test_db,
    sample_document,
    sample_retrieval_units,
    mock_azure_openai_service,
    mock_azure_search_service
):
    """Test reindexing with source filter"""
    result = await reindex_all_documents(test_db, source="lovdata", force=False)
    
    assert result["total_documents"] == 1
    assert result["successful_documents"] == 1


@pytest.mark.asyncio
async def test_get_indexing_status_not_started(test_db, sample_document, sample_retrieval_units):
    """Test indexing status when indexing hasn't started"""
    status = await get_indexing_status(sample_document.id, test_db)
    
    assert status["document_id"] == str(sample_document.id)
    assert status["total_units"] == 5
    assert status["indexed_units"] == 0
    assert status["percentage_complete"] == 0.0
    assert status["status"] == "not_started"


@pytest.mark.asyncio
async def test_get_indexing_status_in_progress(test_db, sample_document, sample_retrieval_units):
    """Test indexing status when partially indexed"""
    # Mark 2 out of 5 as indexed
    sample_retrieval_units[0].embedding_indexed = True
    sample_retrieval_units[1].embedding_indexed = True
    await test_db.commit()
    
    status = await get_indexing_status(sample_document.id, test_db)
    
    assert status["total_units"] == 5
    assert status["indexed_units"] == 2
    assert status["percentage_complete"] == 40.0
    assert status["status"] == "in_progress"


@pytest.mark.asyncio
async def test_get_indexing_status_completed(test_db, sample_document, sample_retrieval_units):
    """Test indexing status when fully indexed"""
    # Mark all as indexed
    for unit in sample_retrieval_units:
        unit.embedding_indexed = True
    await test_db.commit()
    
    status = await get_indexing_status(sample_document.id, test_db)
    
    assert status["total_units"] == 5
    assert status["indexed_units"] == 5
    assert status["percentage_complete"] == 100.0
    assert status["status"] == "completed"

import logging
from typing import Dict, Any, Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime

from ..models.retrieval_unit import RetrievalUnit
from ..models.document import Document, DocumentStatus
from .embeddings import generate_embeddings_batch
from .azure_search import azure_search_service

logger = logging.getLogger(__name__)


async def index_document(document_id: UUID, db: AsyncSession) -> Dict[str, Any]:
    """
    Index a single document: generate embeddings and upload to Azure Cognitive Search.
    
    Args:
        document_id: UUID of the document to index
        db: Database session
    
    Returns:
        Dict with indexing results: {total, successful, failed, errors}
    """
    logger.info(f"Starting indexing for document {document_id}")
    
    # Query unindexed retrieval units for this document
    result = await db.execute(
        select(RetrievalUnit)
        .where(RetrievalUnit.document_id == document_id)
        .where(RetrievalUnit.embedding_indexed == False)
    )
    retrieval_units = result.scalars().all()
    
    if not retrieval_units:
        logger.info(f"No unindexed retrieval units found for document {document_id}")
        return {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "errors": [],
            "message": "No unindexed units found"
        }
    
    # Fetch document metadata
    doc_result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = doc_result.scalar_one_or_none()
    
    if not document:
        logger.error(f"Document {document_id} not found")
        return {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "errors": ["Document not found"],
            "message": "Document not found"
        }
    
    total_units = len(retrieval_units)
    logger.info(f"Found {total_units} unindexed retrieval units for document {document_id}")
    
    # Generate embeddings in batches
    successful_embeddings, failed_embeddings = await generate_embeddings_batch(retrieval_units)
    
    if not successful_embeddings:
        logger.error(f"Failed to generate any embeddings for document {document_id}")
        return {
            "total": total_units,
            "successful": 0,
            "failed": total_units,
            "errors": [f"{unit_id}: {error}" for unit_id, error in failed_embeddings],
            "message": "All embedding generations failed"
        }
    
    # Create mapping of unit_id to embedding
    embedding_map = {unit_id: embedding for unit_id, embedding in successful_embeddings}

    # Create mapping of paragraph_id to unit for reverse lookup
    paragraph_to_unit = {}

    # Transform to Azure Search document format
    search_documents = []
    for unit in retrieval_units:
        if unit.id in embedding_map:
            paragraph_to_unit[unit.paragraph_id] = unit
            search_doc = {
                "id": unit.paragraph_id,  # Use paragraph_id as the search document ID
                "content": unit.content,
                "embedding": embedding_map[unit.id],
                "section_reference": unit.section_reference,
                "document_id": str(document.id),
                "document_title": document.title,
                "source": document.source.value,
                "publication_date": document.publication_date.isoformat() if document.publication_date else None
            }
            search_documents.append(search_doc)

    # Upload to Azure Cognitive Search
    logger.info(f"Uploading {len(search_documents)} documents to Azure Search")
    upload_result = azure_search_service.index_documents(search_documents)

    # Update database for successfully indexed units based on Azure Search result keys
    successful_count = 0
    failed_count = len(failed_embeddings)
    errors = []

    # Collect all errors from failed embeddings
    for unit_id, error_msg in failed_embeddings:
        errors.append({"unit_id": str(unit_id), "error": error_msg})

    if upload_result["success"]:
        # Build set of successful paragraph_ids from Azure Search upload results
        # Azure Search returns the keys (paragraph_ids) that succeeded
        successful_paragraph_ids = set()
        failed_paragraph_ids = set()

        # Check for partial failures in upload result
        if upload_result.get("errors"):
            # There were some failures, track them
            for error_item in upload_result["errors"]:
                failed_paragraph_ids.add(error_item["key"])
                errors.append({"paragraph_id": error_item["key"], "error": error_item["error"]})

        # Determine which paragraph_ids succeeded
        for search_doc in search_documents:
            paragraph_id = search_doc["id"]
            if paragraph_id not in failed_paragraph_ids:
                successful_paragraph_ids.add(paragraph_id)

        # Update embedding_indexed flag only for successfully uploaded units
        for paragraph_id in successful_paragraph_ids:
            unit = paragraph_to_unit.get(paragraph_id)
            if unit:
                unit.embedding_indexed = True
                unit.last_indexed_at = datetime.utcnow()
                successful_count += 1

        # Track failed Azure Search uploads
        failed_count += len(failed_paragraph_ids)

        # Check if all units for this document are now indexed
        all_units_result = await db.execute(
            select(func.count(RetrievalUnit.id))
            .where(RetrievalUnit.document_id == document_id)
            .where(RetrievalUnit.embedding_indexed == False)
        )
        remaining_unindexed = all_units_result.scalar()

        if remaining_unindexed == 0:
            document.status = DocumentStatus.INDEXED
            logger.info(f"All retrieval units indexed for document {document_id}, updating status to INDEXED")

        await db.commit()
        logger.info(f"Successfully indexed {successful_count} retrieval units for document {document_id}")
    else:
        # Complete failure of Azure Search upload
        if upload_result.get("errors"):
            errors.extend(upload_result["errors"])
        failed_count += len(search_documents)
        logger.error(f"Failed to upload documents to Azure Search: {errors}")

    return {
        "total": total_units,
        "successful": successful_count,
        "failed": failed_count,
        "errors": errors,
        "message": f"Indexed {successful_count}/{total_units} retrieval units"
    }


async def reindex_all_documents(
    db: AsyncSession,
    source: Optional[str] = None,
    force: bool = False
) -> Dict[str, Any]:
    """
    Reindex all documents, optionally filtered by source.
    
    Args:
        db: Database session
        source: Optional source filter (lovdata or nokut)
        force: If True, reset embedding_indexed flag for all units before reindexing
    
    Returns:
        Dict with aggregated results across all documents
    """
    logger.info(f"Starting bulk reindexing (source={source}, force={force})")
    
    # Build query for documents
    query = select(Document)
    if source:
        from ..models.document import DocumentSource
        query = query.where(Document.source == DocumentSource(source))
    
    result = await db.execute(query)
    documents = result.scalars().all()
    
    if not documents:
        logger.info("No documents found for reindexing")
        return {
            "total_documents": 0,
            "successful_documents": 0,
            "failed_documents": 0,
            "total_units_indexed": 0,
            "errors": {}
        }
    
    logger.info(f"Found {len(documents)} documents to reindex")
    
    # If force=True, reset embedding_indexed flag
    if force:
        logger.info("Force flag set, resetting embedding_indexed for all retrieval units")
        for document in documents:
            units_result = await db.execute(
                select(RetrievalUnit).where(RetrievalUnit.document_id == document.id)
            )
            units = units_result.scalars().all()
            for unit in units:
                unit.embedding_indexed = False
        await db.commit()
    
    # Index each document
    total_documents = len(documents)
    successful_documents = 0
    failed_documents = 0
    total_units_indexed = 0
    errors = {}
    
    for i, document in enumerate(documents, 1):
        logger.info(f"Indexing document {i}/{total_documents}: {document.id}")
        
        try:
            result = await index_document(document.id, db)
            
            if result["successful"] > 0:
                successful_documents += 1
                total_units_indexed += result["successful"]
            
            if result["failed"] > 0:
                failed_documents += 1
                errors[str(document.id)] = result["errors"]
        
        except Exception as e:
            logger.error(f"Exception while indexing document {document.id}: {str(e)}")
            failed_documents += 1
            errors[str(document.id)] = [str(e)]
    
    logger.info(
        f"Bulk reindexing complete: {successful_documents}/{total_documents} documents successful, "
        f"{total_units_indexed} total units indexed"
    )
    
    return {
        "total_documents": total_documents,
        "successful_documents": successful_documents,
        "failed_documents": failed_documents,
        "total_units_indexed": total_units_indexed,
        "errors": errors
    }


async def get_indexing_status(document_id: UUID, db: AsyncSession) -> Dict[str, Any]:
    """
    Get indexing status for a document.
    
    Args:
        document_id: UUID of the document
        db: Database session
    
    Returns:
        Dict with indexing status information
    """
    # Count total and indexed units
    total_result = await db.execute(
        select(func.count(RetrievalUnit.id))
        .where(RetrievalUnit.document_id == document_id)
    )
    total_units = total_result.scalar()
    
    indexed_result = await db.execute(
        select(func.count(RetrievalUnit.id))
        .where(RetrievalUnit.document_id == document_id)
        .where(RetrievalUnit.embedding_indexed == True)
    )
    indexed_units = indexed_result.scalar()
    
    # Calculate percentage
    percentage = (indexed_units / total_units * 100) if total_units > 0 else 0
    
    # Determine status
    if total_units == 0:
        status = "not_started"
    elif indexed_units == 0:
        status = "not_started"
    elif indexed_units < total_units:
        status = "in_progress"
    else:
        status = "completed"
    
    return {
        "document_id": str(document_id),
        "total_units": total_units,
        "indexed_units": indexed_units,
        "percentage_complete": round(percentage, 2),
        "status": status
    }

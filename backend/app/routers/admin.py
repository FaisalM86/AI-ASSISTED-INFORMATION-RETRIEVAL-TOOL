from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete as sql_delete
from typing import Optional
from uuid import UUID
from datetime import datetime
import uuid
import json
import logging

from ..database import get_db
from ..models.document import Document, DocumentSource, DocumentStatus
from ..models.retrieval_unit import RetrievalUnit
from ..models.user import User
from ..schemas.document import DocumentResponse, DocumentList
from ..schemas.indexing import IndexingResult, ReindexingResult, IndexingStatus
from ..services.local_storage import local_storage_service, fetch_extracted_text_from_local_storage
from ..services.extraction import extract_text_from_file
from ..services import preprocessing
from ..services import indexing
from .auth import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/admin",
    tags=["admin"],
    dependencies=[Depends(get_current_admin_user)]
)

@router.post("/documents/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    source: str = Form(...),
    title: str = Form(...),
    publication_date: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Upload a document (PDF or HTML) with metadata.

    - **file**: The document file (PDF or HTML)
    - **source**: Document source (lovdata or nokut)
    - **title**: Document title
    - **publication_date**: Optional publication date (ISO format)
    - **metadata**: Optional JSON metadata
    
    Requires admin authentication.
    """
    # Validate source
    try:
        doc_source = DocumentSource(source)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid source. Must be one of: {', '.join([s.value for s in DocumentSource])}"
        )

    # Parse publication date if provided
    pub_date = None
    if publication_date:
        try:
            pub_date = datetime.fromisoformat(publication_date.replace('Z', '+00:00'))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid publication_date format. Use ISO format (e.g., 2024-01-15T10:30:00)"
            )

    # Parse metadata JSON if provided
    metadata_dict = {}
    if metadata:
        try:
            metadata_dict = json.loads(metadata)
            if not isinstance(metadata_dict, dict):
                raise ValueError("Metadata must be a JSON object")
        except (json.JSONDecodeError, ValueError) as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid metadata JSON: {str(e)}"
            )

    # Extract text from file (also validates file type and size)
    extracted_text, file_content = await extract_text_from_file(file)

    # Generate unique blob name
    file_extension = file.filename.split('.')[-1] if file.filename and '.' in file.filename else 'bin'
    blob_name = f"documents/{uuid.uuid4()}.{file_extension}"

    # Upload original file to local storage
    try:
        blob_url = local_storage_service.upload_document(file_content, blob_name)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file to storage: {str(e)}"
        )

    # Upload extracted text as a separate blob (using same base name)
    import os
    base_name = os.path.splitext(blob_name)[0]
    text_blob_name = f"{base_name}_extracted.txt"
    try:
        local_storage_service.upload_document(
            extracted_text.encode('utf-8'),
            text_blob_name
        )
    except Exception as e:
        # Log error but don't fail the upload
        print(f"Warning: Failed to upload extracted text: {str(e)}")

    # Create document record in database
    document = Document(
        source=doc_source,
        title=title,
        publication_date=pub_date,
        blob_storage_path=blob_name,
        uploaded_by_user_id=current_user.id,
        status=DocumentStatus.UPLOADED,
        metadata_json=metadata_dict
    )

    db.add(document)

    try:
        await db.commit()
        await db.refresh(document)
    except Exception as e:
        await db.rollback()
        # Try to clean up uploaded blobs
        try:
            local_storage_service.delete_document(blob_name)
            local_storage_service.delete_document(text_blob_name)
        except:
            pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save document to database: {str(e)}"
        )

    return document

@router.post("/documents/{document_id}/preprocess")
async def preprocess_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    # Fetch document
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Fetch extracted text from local storage
    try:
        # Reconstruct text blob name
        base_name = document.blob_storage_path.rsplit('.', 1)[0] if '.' in document.blob_storage_path else document.blob_storage_path
        text_blob_name = f"{base_name}_extracted.txt"
        extracted_text = fetch_extracted_text_from_local_storage(text_blob_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Preprocess
    segments = preprocessing.preprocess_document(extracted_text, document_id=document.id)

    # Store retrieval units
    for seg in segments:
        ru = RetrievalUnit(
            document_id=document.id,
            paragraph_id=seg["paragraph_id"],
            content=seg["text"],
            section_reference=seg["section_reference"]
        )
        db.add(ru)
    document.status = DocumentStatus.PROCESSING
    await db.commit()
    return {"message": f"Preprocessing complete for document {document_id}", "segments": len(segments)}

@router.post("/documents/{document_id}/index", response_model=IndexingResult)
async def index_document_endpoint(document_id: UUID, db: AsyncSession = Depends(get_db)):
    """
    Generate embeddings and index a document in Azure Cognitive Search.
    
    - **document_id**: UUID of the document to index
    """
    # Validate document exists
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    try:
        # Call indexing service
        index_result = await indexing.index_document(document_id, db)
        
        return IndexingResult(
            document_id=document_id,
            total_units=index_result["total"],
            indexed_units=index_result["successful"],
            failed_units=index_result["failed"],
            errors=[str(e) for e in index_result.get("errors", [])],
            message=index_result.get("message", "")
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to index document: {str(e)}"
        )

@router.get("/documents/{document_id}/indexing-status", response_model=IndexingStatus)
async def get_indexing_status_endpoint(document_id: UUID, db: AsyncSession = Depends(get_db)):
    """
    Get the current indexing status for a document.
    
    - **document_id**: UUID of the document
    """
    # Validate document exists
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    try:
        status_result = await indexing.get_indexing_status(document_id, db)
        return IndexingStatus(**status_result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get indexing status: {str(e)}"
        )

@router.post("/reindex", response_model=ReindexingResult)
async def reindex_documents_endpoint(
    source: Optional[str] = None,
    force: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """
    Reindex all documents or filter by source.
    
    - **source**: Optional filter by document source (lovdata or nokut)
    - **force**: If true, reindex already-indexed documents
    """
    # Validate source if provided
    if source:
        try:
            DocumentSource(source)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid source. Must be one of: {', '.join([s.value for s in DocumentSource])}"
            )
    
    try:
        result = await indexing.reindex_all_documents(db, source=source, force=force)
        return ReindexingResult(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reindex documents: {str(e)}"
        )

@router.get("/documents", response_model=DocumentList)
async def list_documents(
    page: int = 1,
    size: int = 20,
    source: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    List documents with pagination and filters.

    - **page**: Page number (default: 1)
    - **size**: Items per page (default: 20, max: 100)
    - **source**: Filter by document source (lovdata or nokut)
    - **status_filter**: Filter by document status (uploaded, processing, indexed, failed)
    """
    # Validate pagination parameters
    if page < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page must be >= 1"
        )

    if size < 1 or size > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Size must be between 1 and 100"
        )

    # Build query
    query = select(Document)

    # Apply filters
    if source:
        try:
            doc_source = DocumentSource(source)
            query = query.where(Document.source == doc_source)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid source. Must be one of: {', '.join([s.value for s in DocumentSource])}"
            )

    if status_filter:
        try:
            doc_status = DocumentStatus(status_filter)
            query = query.where(Document.status == doc_status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join([s.value for s in DocumentStatus])}"
            )

    # Get total count
    count_query = select(func.count()).select_from(Document)
    if source:
        count_query = count_query.where(Document.source == doc_source)
    if status_filter:
        count_query = count_query.where(Document.status == doc_status)

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Apply pagination
    query = query.order_by(Document.upload_date.desc())
    query = query.offset((page - 1) * size).limit(size)

    # Execute query
    result = await db.execute(query)
    documents = result.scalars().all()

    return DocumentList(
        items=documents,
        total=total,
        page=page,
        size=size
    )

@router.delete("/documents/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a document and its associated blobs from storage.

    - **document_id**: The UUID of the document to delete
    """
    # Find the document
    query = select(Document).where(Document.id == document_id)
    result = await db.execute(query)
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )

    # Delete blob from local storage
    blob_path = document.blob_storage_path

    try:
        local_storage_service.delete_document(blob_path)
    except Exception as e:
        # Log error but continue with database deletion
        print(f"Warning: Failed to delete blob {blob_path}: {str(e)}")

    # Also try to delete extracted text blob if it exists
    try:
        # Reconstruct text blob name
        base_name = blob_path.rsplit('.', 1)[0] if '.' in blob_path else blob_path
        text_blob_name = f"{base_name}_extracted.txt"
        local_storage_service.delete_document(text_blob_name)
    except Exception as e:
        # Silently ignore if text blob doesn't exist
        pass

    # Delete associated retrieval units and their embeddings
    try:
        # First, get all paragraph_ids for this document to delete from Azure Search
        retrieval_units_query = select(RetrievalUnit).where(RetrievalUnit.document_id == document_id)
        retrieval_result = await db.execute(retrieval_units_query)
        retrieval_units = retrieval_result.scalars().all()

        # Delete embeddings from Azure Search if any units were indexed
        if retrieval_units:
            paragraph_ids = [ru.paragraph_id for ru in retrieval_units]
            try:
                from ..services.azure_search import azure_search_service
                azure_search_service.delete_documents(paragraph_ids)
                logger.info(f"Deleted {len(paragraph_ids)} embeddings from Azure Search for document {document_id}")
            except Exception as e:
                # Log error but continue with database deletion
                logger.warning(f"Failed to delete embeddings from Azure Search: {str(e)}")

        # Delete all retrieval units associated with this document
        await db.execute(sql_delete(RetrievalUnit).where(RetrievalUnit.document_id == document_id))

        # Now delete the document record
        await db.execute(sql_delete(Document).where(Document.id == document_id))

        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document from database: {str(e)}"
        )

    return {
        "message": f"Document {document_id} deleted successfully",
        "document_id": str(document_id)
    }

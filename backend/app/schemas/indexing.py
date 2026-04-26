from pydantic import BaseModel
from uuid import UUID
from typing import List, Dict, Optional
from enum import Enum


class IndexingStatusEnum(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class IndexingResult(BaseModel):
    """Response for single document indexing"""
    document_id: UUID
    total_units: int
    indexed_units: int
    failed_units: int
    errors: List[str] = []
    message: Optional[str] = None


class ReindexingResult(BaseModel):
    """Response for bulk re-indexing"""
    total_documents: int
    successful_documents: int
    failed_documents: int
    total_units_indexed: int
    errors: Dict[str, List[str]] = {}


class IndexingStatus(BaseModel):
    """Response for indexing status check"""
    document_id: str
    total_units: int
    indexed_units: int
    percentage_complete: float
    status: IndexingStatusEnum

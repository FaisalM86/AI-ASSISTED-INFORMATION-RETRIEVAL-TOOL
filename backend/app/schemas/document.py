from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict, Any, List
from ..models.document import DocumentSource, DocumentStatus

class DocumentBase(BaseModel):
    source: DocumentSource
    title: str
    publication_date: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict, alias="metadata_json")

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: UUID
    upload_date: datetime
    status: DocumentStatus
    # metadata is already in base

    class Config:
        from_attributes = True
        populate_by_name = True

class DocumentList(BaseModel):
    items: List[DocumentResponse]
    total: int
    page: int
    size: int

from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class RetrievalUnitBase(BaseModel):
    content: str
    section_reference: str
    paragraph_id: str

class RetrievalUnitCreate(RetrievalUnitBase):
    document_id: UUID

class RetrievalUnitResponse(RetrievalUnitBase):
    id: UUID
    document_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class RetrievalUnitPreprocessed(BaseModel):
    section_reference: str
    document_id: UUID
    paragraph_id: str
    text: str

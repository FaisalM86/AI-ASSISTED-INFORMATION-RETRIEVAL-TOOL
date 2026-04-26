from sqlalchemy import String, Enum, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from ..database import Base
import enum

class DocumentSource(str, enum.Enum):
    LOVDATA = "lovdata"
    NOKUT = "nokut"

class DocumentStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[DocumentSource] = mapped_column(Enum(DocumentSource))
    title: Mapped[str] = mapped_column(String)
    publication_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    blob_storage_path: Mapped[str] = mapped_column(String)
    upload_date: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    uploaded_by_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    status: Mapped[DocumentStatus] = mapped_column(Enum(DocumentStatus), default=DocumentStatus.UPLOADED)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)

    uploader = relationship("User", back_populates="documents")
    retrieval_units = relationship("RetrievalUnit", back_populates="document")

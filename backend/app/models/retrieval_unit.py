from sqlalchemy import String, ForeignKey, Text, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from typing import Optional
from ..database import Base

class RetrievalUnit(Base):
    __tablename__ = "retrieval_units"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id"), index=True)
    paragraph_id: Mapped[str] = mapped_column(String, unique=True, index=True) # unique identifier for citation
    content: Mapped[str] = mapped_column(Text)
    section_reference: Mapped[str] = mapped_column(String)
    embedding_indexed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    last_indexed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    document = relationship("Document", back_populates="retrieval_units")

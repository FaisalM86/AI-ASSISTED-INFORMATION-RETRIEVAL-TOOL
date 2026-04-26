from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    query: str = Field(..., min_length=1, max_length=1000, description="User query text")
    language: Optional[str] = Field(None, pattern="^(en|no)$", description="Query language: 'en' or 'no'")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to return")
    use_hybrid: bool = Field(True, description="Use hybrid search (vector + lexical)")
    generate_answer: bool = Field(False, description="Generate RAG answer from retrieved content")


class CitationResponse(BaseModel):
    """Citation with metadata and relevance score"""
    paragraph_id: str = Field(..., description="Unique paragraph identifier")
    content: str = Field(..., description="Text content of the paragraph")
    section_reference: str = Field(..., description="Legal section reference (e.g., § 1)")
    document_title: str = Field(..., description="Title of source document")
    source: str = Field(..., description="Document source (lovdata or nokut)")
    publication_date: Optional[datetime] = Field(None, description="Document publication date")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score (0-1)")


class ExtractedCitation(BaseModel):
    """Citation extracted from generated answer"""
    paragraph_id: str = Field(..., description="Referenced paragraph ID")
    section_reference: str = Field(..., description="Legal section reference")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")


class CitationValidationError(BaseModel):
    """Error in citation validation"""
    paragraph_id: str = Field(..., description="Invalid paragraph ID")
    error_type: str = Field(..., description="Error type: 'not_found', 'mismatched_reference', 'low_relevance'")
    details: str = Field(..., description="Human-readable error details")


class RAGAnswerResponse(BaseModel):
    """RAG-generated answer with validated citations"""
    answer: str = Field(..., description="Generated answer in English")
    citations_used: List[ExtractedCitation] = Field(default_factory=list, description="Citations used in answer")
    citation_validation_errors: List[CitationValidationError] = Field(
        default_factory=list, 
        description="Validation errors for citations"
    )
    is_grounded: bool = Field(..., description="Whether answer is properly grounded in citations")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall answer confidence")
    generation_metadata: Dict[str, Any] = Field(
        default_factory=dict, 
        description="Metadata about generation (model, tokens, etc.)"
    )
    
    @field_validator('is_grounded')
    @classmethod
    def validate_grounding(cls, v, info):
        """Ensure grounded answers have valid citations"""
        data = info.data
        if v and not data.get('citations_used'):
            raise ValueError("Grounded answer must have at least one citation")
        return v


class RetrievalResult(BaseModel):
    """Result of retrieval operation"""
    citations: List[CitationResponse] = Field(default_factory=list, description="Retrieved citations")
    query_language_detected: str = Field(..., description="Detected query language")
    total_results: int = Field(..., description="Total number of results returned")


class QueryResponse(RetrievalResult):
    """Complete query response with normalization details"""
    query: str = Field(..., description="Original query text")
    normalized_query: str = Field(..., description="Normalized query text")
    rag_answer: Optional[RAGAnswerResponse] = Field(None, description="Generated RAG answer if requested")

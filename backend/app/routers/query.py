from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
import logging
import time

from ..schemas.query import QueryRequest, QueryResponse, RetrievalResult, RAGAnswerResponse
from ..services.query import query_service
from ..services.retrieval import retrieval_service
from ..services.rag import rag_service
from ..services.metrics import metrics_service
from ..config import settings
from ..models.user import User
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/query",
    tags=["query"]
)


@router.post("/ask", response_model=QueryResponse)
async def ask_question(
    request: QueryRequest
):
    """
    Process a user query and return relevant citations from Norwegian educational regulations.

    This endpoint:
    1. Detects the query language (English or Norwegian) if not provided
    2. Normalizes Norwegian legal patterns (§, ledd, ordinals, etc.)
    3. Generates semantic embeddings for the query
    4. Performs hybrid search (vector + lexical) or pure semantic search
    5. Returns ranked citations with relevance scores
    6. Optionally generates a citation-grounded RAG answer

    This endpoint is publicly accessible (no authentication required).
    
    Args:
        request: QueryRequest with fields:
            - query: User query text (1-1000 characters)
            - language: Optional language override ("en" or "no")
            - top_k: Number of results to return (1-20, default 5)
            - use_hybrid: Use hybrid search (default True)
            - generate_answer: Generate RAG answer from citations (default False)
    
    Returns:
        QueryResponse with:
            - query: Original query text
            - normalized_query: Normalized query used for search
            - citations: List of relevant citations with metadata
            - query_language_detected: Detected/provided language
            - total_results: Number of citations returned
            - rag_answer: Optional RAG-generated answer (if generate_answer=True)
    
    Raises:
        400 Bad Request: Invalid input (empty query, invalid parameters, no citations for RAG)
        500 Internal Server Error: Service failures (embedding, search, RAG generation)
    
    Example (retrieval only):
        Request:
        {
            "query": "Hva sier § 3 første ledd om studiepoeng?",
            "top_k": 5,
            "use_hybrid": true
        }
        
        Response:
        {
            "query": "Hva sier § 3 første ledd om studiepoeng?",
            "normalized_query": "hva sier § 3 1. ledd om studiepoeng?",
            "citations": [...],
            "query_language_detected": "no",
            "total_results": 5
        }
    
    Example (with RAG answer):
        Request:
        {
            "query": "What are the credit requirements for bachelor degrees?",
            "top_k": 5,
            "generate_answer": true
        }
        
        Response:
        {
            "query": "What are the credit requirements for bachelor degrees?",
            "normalized_query": "what are the credit requirements for bachelor degrees?",
            "citations": [...],
            "query_language_detected": "en",
            "total_results": 5,
            "rag_answer": {
                "answer": "Bachelor degrees require 180 credits [para_123]...",
                "citations_used": [...],
                "is_grounded": true,
                "confidence_score": 0.85
            }
        }
    """
    logger.info(f"Public query: '{request.query[:100]}...'")

    # Start timing for metrics
    start_time = time.time()
    metrics = {
        "query": request.query,
        "top_k": request.top_k,
        "use_hybrid": request.use_hybrid,
        "generate_answer": request.generate_answer,
    }

    # Input validation
    if not request.query or request.query.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query cannot be empty"
        )

    if len(request.query) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query exceeds maximum length of 1000 characters"
        )

    if request.top_k < 1 or request.top_k > settings.QUERY_MAX_TOP_K:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"top_k must be between 1 and {settings.QUERY_MAX_TOP_K}"
        )

    if request.language and request.language not in ["en", "no"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="language must be 'en' or 'no'"
        )

    try:
        # Process query: detect language, normalize, generate embedding
        query_data = query_service.process_query(request.query, request.language)
        
        # Retrieve relevant documents
        retrieval_result = retrieval_service.retrieve(
            query_text=query_data["normalized_query"],
            query_embedding=query_data["embedding"],
            top_k=request.top_k,
            use_hybrid=request.use_hybrid
        )
        
        # Construct response
        response = QueryResponse(
            query=request.query,
            normalized_query=query_data["normalized_query"],
            citations=retrieval_result.citations,
            query_language_detected=query_data["language"],
            total_results=retrieval_result.total_results
        )
        
        # Generate RAG answer if requested
        if request.generate_answer:
            if len(retrieval_result.citations) == 0:
                # Instead of throwing an error, return a friendly "no information found" message
                logger.info("No citations found - generating 'no information' response")

                # Create appropriate message based on language
                no_info_message = (
                    "I'm sorry, but I couldn't find any relevant information in the Norwegian educational regulations "
                    "database to answer your question. Please try rephrasing your question or asking about a different topic."
                    if query_data["language"] == "en"
                    else "Beklager, men jeg fant ingen relevant informasjon i databasen over norske utdanningsforskrifter "
                    "for å svare på spørsmålet ditt. Vennligst prøv å omformulere spørsmålet eller spør om et annet emne."
                )

                response.rag_answer = RAGAnswerResponse(
                    answer=no_info_message,
                    citations_used=[],
                    citation_validation_errors=[],
                    is_grounded=False,
                    confidence_score=0.0,
                    generation_metadata={"reason": "no_citations_found"}
                )
            else:
                try:
                    logger.info(f"Generating RAG answer with {len(retrieval_result.citations)} citations")
                    rag_answer = rag_service.generate_rag_answer(
                        query=request.query,
                        citations=retrieval_result.citations,
                        query_language=query_data["language"]
                    )
                    response.rag_answer = rag_answer

                    logger.info(
                        f"RAG answer generated: grounded={rag_answer.is_grounded}, "
                        f"confidence={rag_answer.confidence_score:.3f}"
                    )

                except ValueError as e:
                    # Uncited/invalid answers are rejected per Comment 1
                    # Return retrieval response with rag_answer=null instead of error
                    logger.warning(f"⚠️ RAG ANSWER REJECTED (uncited/invalid): {str(e)}")
                    logger.warning(f"   Query: '{request.query}'")
                    logger.warning(f"   Citations available: {len(retrieval_result.citations)}")
                    response.rag_answer = None
                except Exception as e:
                    logger.error(f"❌ RAG ANSWER GENERATION ERROR: {str(e)}", exc_info=True)
                    logger.error(f"   Query: '{request.query}'")
                    logger.error(f"   Citations available: {len(retrieval_result.citations)}")
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Failed to generate answer: {str(e)}"
                    )

        logger.info(f"✅ Query processed successfully: {response.total_results} citations, rag_answer={'present' if response.rag_answer else 'NULL'}")

        # Log metrics
        total_time = (time.time() - start_time) * 1000  # Convert to ms
        metrics.update({
            "total_time": total_time,
            "language": query_data["language"],
            "normalized_query": query_data["normalized_query"],
            "results_count": response.total_results,
            "top_relevance_score": response.citations[0].relevance_score if response.citations else 0,
        })

        if response.rag_answer:
            metrics.update({
                "is_grounded": response.rag_answer.is_grounded,
                "confidence_score": response.rag_answer.confidence_score,
                "citations_count": len(response.rag_answer.citations_used),
                "validation_errors": len(response.rag_answer.citation_validation_errors),
            })

        metrics_service.log_query(metrics)

        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}", exc_info=True)

        # Log error metrics
        total_time = (time.time() - start_time) * 1000
        metrics.update({
            "total_time": total_time,
            "error": str(e),
            "error_type": type(e).__name__,
        })
        metrics_service.log_query(metrics)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process query: {str(e)}"
        )


@router.get("/history")
async def get_query_history(current_user: User = Depends(get_current_user)):
    """
    Get user's query history.
    
    This endpoint is a placeholder for future implementation.
    Will return historical queries and their results for the authenticated user.
    
    Requires authentication.
    """
    return {"items": []}

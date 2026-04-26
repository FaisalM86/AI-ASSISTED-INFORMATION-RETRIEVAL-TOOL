import logging
from typing import Dict, Any, List
from datetime import datetime

from ..services.azure_search import azure_search_service
from ..schemas.query import CitationResponse, RetrievalResult

logger = logging.getLogger(__name__)


class RetrievalService:
    """Service for retrieving relevant documents using semantic and hybrid search"""
    
    def semantic_search(self, query_embedding: List[float], top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Perform pure vector/semantic search.

        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return

        Returns:
            List of search results with metadata

        Raises:
            RuntimeError: When Azure Search call fails
        """
        logger.info(f"Performing semantic search with top_k={top_k}")

        try:
            results = azure_search_service.vector_search(query_embedding, top_k)
            logger.info(f"Semantic search returned {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Semantic search failed: {str(e)}")
            raise RuntimeError(f"Semantic search failed: {str(e)}") from e
    
    def hybrid_search(self, query_text: str, query_embedding: List[float], top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining vector and lexical matching.

        Args:
            query_text: Query text for lexical search
            query_embedding: Query embedding vector for semantic search
            top_k: Number of results to return

        Returns:
            List of search results with metadata

        Raises:
            RuntimeError: When Azure Search call fails
        """
        logger.info(f"Performing hybrid search with top_k={top_k}")

        try:
            results = azure_search_service.hybrid_search(query_text, query_embedding, top_k)
            logger.info(f"Hybrid search returned {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Hybrid search failed: {str(e)}")
            raise RuntimeError(f"Hybrid search failed: {str(e)}") from e
    
    def deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate results based on paragraph_id, keeping first occurrence.
        
        Args:
            results: List of search results
            
        Returns:
            Deduplicated list preserving order
        """
        seen_ids = set()
        deduplicated = []
        
        for result in results:
            paragraph_id = result.get("id")
            if paragraph_id and paragraph_id not in seen_ids:
                seen_ids.add(paragraph_id)
                deduplicated.append(result)
        
        if len(deduplicated) < len(results):
            logger.info(f"Deduplicated {len(results)} results to {len(deduplicated)}")
        
        return deduplicated
    
    def score_and_rank_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract and normalize relevance scores, ensuring results are sorted.
        
        Args:
            results: List of search results
            
        Returns:
            Ranked list with normalized relevance_score field
        """
        # Extract scores
        scored_results = []
        for result in results:
            score = result.get("@search.score", 0.0)
            result["relevance_score"] = score
            scored_results.append(result)
        
        # Sort by score descending (Azure Search should already provide sorted results)
        scored_results.sort(key=lambda x: x.get("relevance_score", 0.0), reverse=True)
        
        # Normalize scores to 0-1 range if needed
        if scored_results:
            max_score = max(r.get("relevance_score", 0.0) for r in scored_results)
            if max_score > 0:
                for result in scored_results:
                    result["relevance_score"] = result.get("relevance_score", 0.0) / max_score
        
        logger.info(f"Ranked {len(scored_results)} results")
        return scored_results
    
    def format_citations(self, results: List[Dict[str, Any]]) -> List[CitationResponse]:
        """
        Transform Azure Search results into CitationResponse schema objects.
        
        Args:
            results: List of search results with metadata
            
        Returns:
            List of CitationResponse objects
        """
        citations = []
        
        for result in results:
            try:
                # Parse publication_date if present
                pub_date = None
                if result.get("publication_date"):
                    pub_date_str = result["publication_date"]
                    if isinstance(pub_date_str, str):
                        try:
                            pub_date = datetime.fromisoformat(pub_date_str.replace('Z', '+00:00'))
                        except ValueError:
                            logger.warning(f"Could not parse publication_date: {pub_date_str}")
                    elif isinstance(pub_date_str, datetime):
                        pub_date = pub_date_str
                
                citation = CitationResponse(
                    paragraph_id=result.get("id", ""),
                    content=result.get("content", ""),
                    section_reference=result.get("section_reference", ""),
                    document_title=result.get("document_title", ""),
                    source=result.get("source", ""),
                    publication_date=pub_date,
                    relevance_score=result.get("relevance_score", 0.0)
                )
                citations.append(citation)
                
            except Exception as e:
                logger.warning(f"Failed to format citation: {str(e)}, skipping result")
                continue
        
        logger.info(f"Formatted {len(citations)} citations")
        return citations
    
    def retrieve(
        self,
        query_text: str,
        query_embedding: List[float],
        top_k: int = 5,
        use_hybrid: bool = True
    ) -> RetrievalResult:
        """
        Complete retrieval pipeline: search, deduplicate, rank, and format.
        
        Args:
            query_text: Normalized query text
            query_embedding: Query embedding vector
            top_k: Number of results to return
            use_hybrid: Use hybrid search (True) or semantic only (False)
            
        Returns:
            RetrievalResult with citations and metadata
        """
        logger.info(f"Starting retrieval (hybrid={use_hybrid}, top_k={top_k})")
        
        # Get more candidates than needed for better deduplication
        candidate_count = top_k * 2
        
        # Perform search
        if use_hybrid:
            results = self.hybrid_search(query_text, query_embedding, candidate_count)
        else:
            results = self.semantic_search(query_embedding, candidate_count)
        
        # Deduplicate
        results = self.deduplicate_results(results)
        
        # Score and rank
        results = self.score_and_rank_results(results)
        
        # Slice to top_k
        results = results[:top_k]
        
        # Format as citations
        citations = self.format_citations(results)
        
        # Determine language (simplified - could be passed in)
        query_language = "no" if any(c in query_text.lower() for c in "æøå§") else "en"
        
        return RetrievalResult(
            citations=citations,
            query_language_detected=query_language,
            total_results=len(citations)
        )


# Singleton instance
retrieval_service = RetrievalService()

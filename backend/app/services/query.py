import logging
from typing import Dict, Any, Optional, List
import re

from ..services.azure_openai import azure_openai_service
from ..services import preprocessing

logger = logging.getLogger(__name__)


class QueryService:
    """Service for processing user queries: language detection, normalization, and embedding generation"""
    
    def detect_language(self, query: str) -> str:
        """
        Detect the language of the query text.
        
        Args:
            query: User query text
            
        Returns:
            Language code: "en" or "no"
        """
        logger.info(f"Detecting language for query: '{query[:50]}...'")
        
        try:
            # Use Azure OpenAI to detect language
            detected = azure_openai_service.detect_language(query)
            
            # Parse response and standardize to "en" or "no"
            detected_lower = detected.lower()
            if "norwegian" in detected_lower or "norsk" in detected_lower or detected_lower == "no":
                language = "no"
            else:
                language = "en"
            
            logger.info(f"Language detected: {language}")
            return language
            
        except Exception as e:
            logger.warning(f"Language detection failed: {str(e)}, defaulting to 'en'")
            return "en"  # Default fallback
    
    def normalize_query(self, query: str, language: str) -> str:
        """
        Normalize query text based on language.
        
        Args:
            query: User query text
            language: Language code ("en" or "no")
            
        Returns:
            Normalized query text
        """
        logger.info(f"Normalizing query (language: {language}): '{query[:50]}...'")
        
        # Apply light normalization (whitespace, dashes)
        normalized = preprocessing.normalize_text_light(query)
        
        # Apply Norwegian-specific legal normalization if needed
        if language == "no":
            normalized = preprocessing.normalize_norwegian_legal_query(normalized)
            logger.info(f"Applied Norwegian legal normalization: '{normalized[:50]}...'")
        
        return normalized
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding vector for query text.
        
        Args:
            query: Query text (should be normalized)
            
        Returns:
            Embedding vector (1536 dimensions for text-embedding-ada-002)
        """
        logger.info(f"Generating embedding for query: '{query[:50]}...'")
        
        try:
            embedding = azure_openai_service.get_embedding(query)
            logger.info(f"Embedding generated successfully (dimensions: {len(embedding)})")
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            raise RuntimeError(f"Embedding generation failed: {str(e)}")
    
    def process_query(self, query: str, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Complete query processing pipeline: detect language, normalize, and generate embedding.
        
        Args:
            query: User query text
            language: Optional language override (if None, will be detected)
            
        Returns:
            Dict with keys: original_query, normalized_query, language, embedding
        """
        logger.info(f"Processing query: '{query[:50]}...'")
        
        # Detect language if not provided
        if language is None:
            language = self.detect_language(query)
        else:
            logger.info(f"Using provided language: {language}")
        
        # Normalize query
        normalized_query = self.normalize_query(query, language)
        
        # Generate embedding
        embedding = self.generate_query_embedding(normalized_query)
        
        return {
            "original_query": query,
            "normalized_query": normalized_query,
            "language": language,
            "embedding": embedding
        }


# Singleton instance
query_service = QueryService()

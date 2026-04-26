import asyncio
import logging
from typing import List, Tuple, Optional
from uuid import UUID

from .azure_openai import azure_openai_service
from ..models.retrieval_unit import RetrievalUnit
from ..config import settings

logger = logging.getLogger(__name__)


async def generate_embeddings_batch(
    retrieval_units: List[RetrievalUnit],
    batch_size: Optional[int] = None
) -> Tuple[List[Tuple[UUID, List[float]]], List[Tuple[UUID, str]]]:
    """
    Generate embeddings for a batch of retrieval units.
    
    Args:
        retrieval_units: List of RetrievalUnit objects to generate embeddings for
        batch_size: Number of texts to embed in one API call (default from config)
    
    Returns:
        Tuple of (successful_results, failed_results)
        - successful_results: List of (retrieval_unit_id, embedding_vector)
        - failed_results: List of (retrieval_unit_id, error_message)
    """
    if batch_size is None:
        batch_size = settings.EMBEDDING_BATCH_SIZE
    
    successful_results = []
    failed_results = []
    
    # Split into batches
    total_units = len(retrieval_units)
    logger.info(f"Starting batch embedding generation for {total_units} retrieval units")
    
    for i in range(0, total_units, batch_size):
        batch = retrieval_units[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (total_units + batch_size - 1) // batch_size
        
        logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} units)")
        
        # Extract texts from batch
        texts = [unit.content for unit in batch]
        unit_ids = [unit.id for unit in batch]
        
        # Try to generate embeddings with retry logic
        for attempt in range(settings.EMBEDDING_RETRY_ATTEMPTS):
            try:
                embeddings = await _generate_embeddings_with_openai(texts)
                
                # Pair unit IDs with embeddings
                for unit_id, embedding in zip(unit_ids, embeddings):
                    successful_results.append((unit_id, embedding))
                
                logger.info(f"Batch {batch_num}/{total_batches} completed successfully")
                break  # Success, exit retry loop
                
            except Exception as e:
                error_msg = str(e)
                
                # Check if it's a rate limit error (429)
                if "429" in error_msg or "rate limit" in error_msg.lower():
                    if attempt < settings.EMBEDDING_RETRY_ATTEMPTS - 1:
                        delay = settings.EMBEDDING_RETRY_DELAY * (2 ** attempt)
                        logger.warning(
                            f"Rate limit hit on batch {batch_num}/{total_batches}, "
                            f"retrying in {delay}s (attempt {attempt + 1}/{settings.EMBEDDING_RETRY_ATTEMPTS})"
                        )
                        await asyncio.sleep(delay)
                        continue
                
                # Permanent failure or max retries reached
                logger.error(f"Failed to generate embeddings for batch {batch_num}/{total_batches}: {error_msg}")
                for unit_id in unit_ids:
                    failed_results.append((unit_id, error_msg))
                break
        
        # Small delay between batches to avoid rate limiting
        if i + batch_size < total_units:
            await asyncio.sleep(0.5)
    
    logger.info(
        f"Batch embedding generation complete: {len(successful_results)} successful, "
        f"{len(failed_results)} failed"
    )
    
    return successful_results, failed_results


async def _generate_embeddings_with_openai(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using Azure OpenAI API in a single batch call.

    Args:
        texts: List of text strings to embed

    Returns:
        List of embedding vectors

    Raises:
        Exception: If API call fails
    """
    # Call the batch embedding method off the event loop to avoid blocking
    embeddings = await asyncio.to_thread(
        azure_openai_service.get_embeddings_batch,
        texts
    )
    return embeddings


async def generate_single_embedding(text: str) -> List[float]:
    """
    Generate embedding for a single text.
    
    Args:
        text: Text string to embed
    
    Returns:
        Embedding vector
    """
    return azure_openai_service.get_embedding(text)

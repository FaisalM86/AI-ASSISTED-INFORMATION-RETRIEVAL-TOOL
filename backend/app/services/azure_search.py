from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
    SemanticConfiguration,
    SemanticSearch,
    SemanticField,
    SemanticPrioritizedFields
)
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential
from typing import List, Dict, Any
import logging
from ..config import settings

logger = logging.getLogger(__name__)

class AzureCognitiveSearchService:
    _instance = None
    _index_initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureCognitiveSearchService, cls).__new__(cls)
            credential = AzureKeyCredential(settings.AZURE_SEARCH_API_KEY)
            cls._instance.search_client = SearchClient(
                endpoint=settings.AZURE_SEARCH_ENDPOINT,
                index_name=settings.AZURE_SEARCH_INDEX_NAME,
                credential=credential
            )
            cls._instance.index_client = SearchIndexClient(
                endpoint=settings.AZURE_SEARCH_ENDPOINT,
                credential=credential
            )
        return cls._instance

    def create_or_update_index(self):
        """
        Create or update the Azure Cognitive Search index with the complete schema.
        This method is idempotent and safe to call multiple times.
        """
        # Skip if already initialized (prevents concurrent worker conflicts)
        if self._index_initialized:
            logger.info(f"Index '{settings.AZURE_SEARCH_INDEX_NAME}' already initialized, skipping")
            return

        logger.info(f"Creating or updating index: {settings.AZURE_SEARCH_INDEX_NAME}")

        # Define index fields
        fields = [
            SearchField(
                name="id",
                type=SearchFieldDataType.String,
                key=True,
                filterable=True
            ),
            SearchField(
                name="content",
                type=SearchFieldDataType.String,
                searchable=True,
                analyzer_name="no.lucene"  # Norwegian analyzer
            ),
            SearchField(
                name="embedding",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True,
                vector_search_dimensions=settings.AZURE_SEARCH_VECTOR_DIMENSIONS,
                vector_search_profile_name="vector-profile"
            ),
            SearchField(
                name="section_reference",
                type=SearchFieldDataType.String,
                filterable=True,
                facetable=True
            ),
            SearchField(
                name="document_id",
                type=SearchFieldDataType.String,
                filterable=True
            ),
            SearchField(
                name="document_title",
                type=SearchFieldDataType.String,
                searchable=True,
                filterable=True
            ),
            SearchField(
                name="source",
                type=SearchFieldDataType.String,
                filterable=True,
                facetable=True
            ),
            SearchField(
                name="publication_date",
                type=SearchFieldDataType.DateTimeOffset,
                filterable=True,
                sortable=True
            )
        ]
        
        # Configure vector search with HNSW algorithm
        vector_search = VectorSearch(
            profiles=[
                VectorSearchProfile(
                    name="vector-profile",
                    algorithm_configuration_name="hnsw-config"
                )
            ],
            algorithms=[
                HnswAlgorithmConfiguration(
                    name="hnsw-config",
                    parameters={
                        "m": 4,
                        "efConstruction": 400,
                        "efSearch": 500,
                        "metric": "cosine"
                    }
                )
            ]
        )
        
        # Configure semantic search
        semantic_search = SemanticSearch(
            configurations=[
                SemanticConfiguration(
                    name="semantic-config",
                    prioritized_fields=SemanticPrioritizedFields(
                        title_field=SemanticField(field_name="document_title"),
                        content_fields=[SemanticField(field_name="content")]
                    )
                )
            ]
        )
        
        # Create index
        index = SearchIndex(
            name=settings.AZURE_SEARCH_INDEX_NAME,
            fields=fields,
            vector_search=vector_search,
            semantic_search=semantic_search
        )
        
        try:
            self.index_client.create_or_update_index(index)
            self._index_initialized = True
            logger.info(f"Index '{settings.AZURE_SEARCH_INDEX_NAME}' created or updated successfully")
        except Exception as e:
            # Check if it's a concurrency error - if so, assume another worker succeeded
            error_str = str(e)
            if "concurrent operation" in error_str.lower() or "concurrency" in error_str.lower():
                logger.warning(f"Concurrent index operation detected - assuming another worker succeeded")
                self._index_initialized = True
            else:
                logger.error(f"Failed to create or update index: {error_str}")
                raise

    def index_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Upload documents to Azure Cognitive Search index.
        
        Args:
            documents: List of document dictionaries with all required fields
        
        Returns:
            Dict with success/failure information
        """
        logger.info(f"Indexing {len(documents)} documents to Azure Search")
        
        try:
            result = self.search_client.upload_documents(documents=documents)
            
            successful = sum(1 for r in result if r.succeeded)
            failed = len(result) - successful
            
            if failed > 0:
                logger.warning(f"Indexed {successful}/{len(documents)} documents successfully, {failed} failed")
                errors = [{"key": r.key, "error": r.error_message} for r in result if not r.succeeded]
                return {
                    "success": successful > 0,
                    "successful": successful,
                    "failed": failed,
                    "errors": errors
                }
            else:
                logger.info(f"All {successful} documents indexed successfully")
                return {
                    "success": True,
                    "successful": successful,
                    "failed": 0,
                    "errors": []
                }
        except Exception as e:
            logger.error(f"Failed to index documents: {str(e)}")
            return {
                "success": False,
                "successful": 0,
                "failed": len(documents),
                "errors": [{"error": str(e)}]
            }

    def vector_search(self, query_embedding: List[float], top_k: int) -> List[dict]:
        """
        Perform vector search with query embedding.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
        
        Returns:
            List of search results with all metadata fields
        """
        logger.info(f"Performing vector search with top_k={top_k}")
        
        vector_query = VectorizedQuery(vector=query_embedding, k_nearest_neighbors=top_k, fields="embedding")
        results = self.search_client.search(
            search_text="*",
            vector_queries=[vector_query],
            select=["id", "content", "section_reference", "document_id", "document_title", "source", "publication_date"]
        )
        return list(results)

    def hybrid_search(self, query_text: str, query_embedding: List[float], top_k: int) -> List[dict]:
        """
        Perform hybrid search combining text and vector search.
        
        Args:
            query_text: Text query
            query_embedding: Query embedding vector
            top_k: Number of results to return
        
        Returns:
            List of search results with all metadata fields
        """
        logger.info(f"Performing hybrid search with query: '{query_text}', top_k={top_k}")
        
        vector_query = VectorizedQuery(vector=query_embedding, k_nearest_neighbors=top_k, fields="embedding")
        results = self.search_client.search(
            search_text=query_text,
            vector_queries=[vector_query],
            select=["id", "content", "section_reference", "document_id", "document_title", "source", "publication_date"]
        )
        return list(results)
    
    def delete_documents(self, document_ids: List[str]) -> Dict[str, Any]:
        """
        Delete documents from Azure Cognitive Search index.
        
        Args:
            document_ids: List of document IDs (paragraph_ids) to delete
        
        Returns:
            Dict with success/failure information
        """
        logger.info(f"Deleting {len(document_ids)} documents from Azure Search")
        
        try:
            documents = [{"id": doc_id} for doc_id in document_ids]
            result = self.search_client.delete_documents(documents=documents)
            
            successful = sum(1 for r in result if r.succeeded)
            failed = len(result) - successful
            
            if failed > 0:
                logger.warning(f"Deleted {successful}/{len(document_ids)} documents, {failed} failed")
            else:
                logger.info(f"All {successful} documents deleted successfully")
            
            return {
                "success": successful > 0,
                "successful": successful,
                "failed": failed
            }
        except Exception as e:
            logger.error(f"Failed to delete documents: {str(e)}")
            return {
                "success": False,
                "successful": 0,
                "failed": len(document_ids),
                "error": str(e)
            }

azure_search_service = AzureCognitiveSearchService()

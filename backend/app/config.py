from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_API_KEY: str
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT: str
    AZURE_OPENAI_CHAT_DEPLOYMENT: str

    # Azure Cognitive Search
    AZURE_SEARCH_ENDPOINT: str
    AZURE_SEARCH_API_KEY: str
    AZURE_SEARCH_INDEX_NAME: str

    # Azure Blob Storage (Optional)
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = None
    AZURE_STORAGE_CONTAINER_NAME: Optional[str] = None

    # Local File Storage (FREE - for SQLite setup)
    LOCAL_STORAGE_PATH: str = "./storage/documents"

    # Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440

    # Embedding and Indexing Configuration
    EMBEDDING_BATCH_SIZE: int = 10
    EMBEDDING_RETRY_ATTEMPTS: int = 3
    EMBEDDING_RETRY_DELAY: int = 1
    AZURE_SEARCH_VECTOR_DIMENSIONS: int = 1536

    # Query and Retrieval Configuration
    QUERY_DEFAULT_TOP_K: int = 5
    QUERY_MAX_TOP_K: int = 20
    RETRIEVAL_USE_HYBRID_DEFAULT: bool = True
    RETRIEVAL_DEDUPLICATION_ENABLED: bool = True

    # RAG Configuration
    RAG_TEMPERATURE: float = 0.3
    RAG_MAX_TOKENS: int = 1000
    RAG_MIN_CITATION_RELEVANCE: float = 0.3
    RAG_ANSWER_MIN_LENGTH: int = 50
    RAG_ANSWER_MAX_LENGTH: int = 2000

    class Config:
        env_file = ".env"

settings = Settings()

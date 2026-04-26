import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.routers.auth import get_current_user
from app.database import get_db
from app.models.user import User


client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_auth_override(test_db: AsyncSession, sample_user: User):
    """
    Override get_current_user and get_db dependencies for all tests.
    This fixture runs automatically for every test in this module.
    """
    # Override get_current_user to return the sample_user
    def override_get_current_user() -> User:
        return sample_user

    # Override get_db to return the test database session
    async def override_get_db():
        yield test_db

    # Apply overrides
    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    yield

    # Clear overrides after each test to avoid cross-test contamination
    app.dependency_overrides.clear()


def test_ask_endpoint_valid_query():
    """Test /ask endpoint with valid query"""
    with patch('app.routers.query.query_service') as mock_query, \
         patch('app.routers.query.retrieval_service') as mock_retrieval:
        
        # Mock query processing
        mock_query.process_query.return_value = {
            "original_query": "What is § 3?",
            "normalized_query": "what is § 3?",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        # Mock retrieval
        from app.schemas.query import RetrievalResult, CitationResponse
        mock_retrieval.retrieve.return_value = RetrievalResult(
            citations=[
                CitationResponse(
                    paragraph_id="para-1",
                    content="Test content",
                    section_reference="§ 3",
                    document_title="Test Document",
                    source="lovdata",
                    publication_date=None,
                    relevance_score=0.95
                )
            ],
            query_language_detected="en",
            total_results=1
        )
        
        response = client.post(
            "/api/query/ask",
            json={"query": "What is § 3?", "top_k": 5}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["query"] == "What is § 3?"
        assert data["normalized_query"] == "what is § 3?"
        assert len(data["citations"]) == 1
        assert data["total_results"] == 1


def test_ask_endpoint_empty_query():
    """Test /ask endpoint rejects empty query"""
    response = client.post(
        "/api/query/ask",
        json={"query": ""}
    )
    
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_ask_endpoint_query_too_long():
    """Test /ask endpoint rejects query exceeding max length"""
    long_query = "a" * 1001
    response = client.post(
        "/api/query/ask",
        json={"query": long_query}
    )
    
    assert response.status_code == 400
    assert "maximum length" in response.json()["detail"].lower()


def test_ask_endpoint_invalid_top_k():
    """Test /ask endpoint rejects invalid top_k values"""
    # top_k too small
    response = client.post(
        "/api/query/ask",
        json={"query": "test", "top_k": 0}
    )
    assert response.status_code == 422  # Pydantic validation error
    
    # top_k too large
    response = client.post(
        "/api/query/ask",
        json={"query": "test", "top_k": 100}
    )
    assert response.status_code == 422


def test_ask_endpoint_invalid_language():
    """Test /ask endpoint rejects invalid language"""
    response = client.post(
        "/api/query/ask",
        json={"query": "test", "language": "fr"}
    )
    
    assert response.status_code == 422  # Pydantic validation error


def test_ask_endpoint_norwegian_query():
    """Test /ask endpoint with Norwegian query"""
    with patch('app.routers.query.query_service') as mock_query, \
         patch('app.routers.query.retrieval_service') as mock_retrieval:
        
        mock_query.process_query.return_value = {
            "original_query": "Hva sier § 3 første ledd?",
            "normalized_query": "hva sier § 3 1. ledd?",
            "language": "no",
            "embedding": [0.1] * 1536
        }
        
        from app.schemas.query import RetrievalResult
        mock_retrieval.retrieve.return_value = RetrievalResult(
            citations=[],
            query_language_detected="no",
            total_results=0
        )
        
        response = client.post(
            "/api/query/ask",
            json={"query": "Hva sier § 3 første ledd?", "language": "no"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["query_language_detected"] == "no"
        assert "1. ledd" in data["normalized_query"]


def test_ask_endpoint_service_failure():
    """Test /ask endpoint handles service failures"""
    with patch('app.routers.query.query_service') as mock_query:
        mock_query.process_query.side_effect = Exception("Service error")
        
        response = client.post(
            "/api/query/ask",
            json={"query": "test query"}
        )
        
        assert response.status_code == 500
        assert "Failed to process query" in response.json()["detail"]


def test_ask_endpoint_hybrid_vs_semantic():
    """Test /ask endpoint with different search modes"""
    with patch('app.routers.query.query_service') as mock_query, \
         patch('app.routers.query.retrieval_service') as mock_retrieval:
        
        mock_query.process_query.return_value = {
            "original_query": "test",
            "normalized_query": "test",
            "language": "en",
            "embedding": [0.1] * 1536
        }
        
        from app.schemas.query import RetrievalResult
        mock_retrieval.retrieve.return_value = RetrievalResult(
            citations=[],
            query_language_detected="en",
            total_results=0
        )
        
        # Test hybrid mode
        response = client.post(
            "/api/query/ask",
            json={"query": "test", "use_hybrid": True}
        )
        assert response.status_code == 200
        
        # Test semantic-only mode
        response = client.post(
            "/api/query/ask",
            json={"query": "test", "use_hybrid": False}
        )
        assert response.status_code == 200


def test_history_endpoint():
    """Test /history endpoint (placeholder)"""
    response = client.get("/api/query/history")
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert isinstance(data["items"], list)

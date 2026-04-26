import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from typing import AsyncGenerator, Dict
import uuid

from app.database import Base
from app.models.user import User, UserRole
from app.models.document import Document, DocumentSource, DocumentStatus
from app.models.retrieval_unit import RetrievalUnit
from app.services.auth import hash_password, create_access_token


# Test database URL (use in-memory SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def test_engine():
    """Create a test database engine"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        echo=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture
async def test_db(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session"""
    async_session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def sample_user(test_db: AsyncSession) -> User:
    """Create a sample admin user for testing"""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("testpassword"),
        role=UserRole.ADMIN
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest_asyncio.fixture
async def sample_regular_user(test_db: AsyncSession) -> User:
    """Create a sample regular user for testing"""
    user = User(
        username="regularuser",
        email="regular@example.com",
        hashed_password=hash_password("testpassword"),
        role=UserRole.USER
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest_asyncio.fixture
def auth_headers(sample_user: User) -> Dict[str, str]:
    """Generate authentication headers with valid JWT token"""
    token = create_access_token(data={"sub": sample_user.username})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
def admin_auth_headers(sample_user: User) -> Dict[str, str]:
    """Generate admin authentication headers with valid JWT token"""
    token = create_access_token(data={"sub": sample_user.username})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
def regular_user_auth_headers(sample_regular_user: User) -> Dict[str, str]:
    """Generate regular user authentication headers with valid JWT token"""
    token = create_access_token(data={"sub": sample_regular_user.username})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def sample_document(test_db: AsyncSession, sample_user: User) -> Document:
    """Create a sample document for testing"""
    document = Document(
        source=DocumentSource.LOVDATA,
        title="Test Norwegian Law Document",
        blob_storage_path="documents/test.pdf",
        uploaded_by_user_id=sample_user.id,
        status=DocumentStatus.UPLOADED,
        metadata_json={}
    )
    test_db.add(document)
    await test_db.commit()
    await test_db.refresh(document)
    return document


@pytest_asyncio.fixture
async def sample_retrieval_units(test_db: AsyncSession, sample_document: Document):
    """Create sample retrieval units for testing"""
    units = []
    for i in range(5):
        unit = RetrievalUnit(
            document_id=sample_document.id,
            paragraph_id=f"test-para-{i}-{uuid.uuid4()}",
            content=f"Test content for paragraph {i}. This is Norwegian legal text about § {i}.",
            section_reference=f"§ {i}",
            embedding_indexed=False
        )
        test_db.add(unit)
        units.append(unit)
    
    await test_db.commit()
    for unit in units:
        await test_db.refresh(unit)
    
    return units


@pytest.fixture
def mock_azure_openai_service(mocker):
    """Mock Azure OpenAI service for testing"""
    mock_service = mocker.patch('app.services.embeddings.azure_openai_service')
    mock_service.get_embedding.return_value = [0.1] * 1536  # Mock 1536-dimensional embedding
    return mock_service


@pytest.fixture
def mock_azure_search_service(mocker):
    """Mock Azure Cognitive Search service for testing"""
    mock_service = mocker.patch('app.services.indexing.azure_search_service')
    mock_service.index_documents.return_value = {
        "success": True,
        "successful": 5,
        "failed": 0,
        "errors": []
    }
    return mock_service

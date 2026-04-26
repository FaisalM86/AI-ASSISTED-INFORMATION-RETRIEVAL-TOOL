from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator
from .config import settings

# Create async engine
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# Create session factory
async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

# Base class for models
class Base(DeclarativeBase):
    pass

# Import models to register them
from .models.user import User
from .models.document import Document
from .models.retrieval_unit import RetrievalUnit

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

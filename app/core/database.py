from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings

settings = get_settings()

# Pool manager: keeps reusable DB connections open across requests
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True
)

# Session factory: wraps 1 pooled connection into an isolated AsyncSession per request
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

class Base(DeclarativeBase):
    """Single declarative base for all SQLAlchemy ORM models."""

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a scoped async database session per HTTP request."""
    # runs BEFORE route starts
    async with async_session_maker() as session:

        yield session  # PAUSE! hands 'session' to route and freezes right here.

    # resumes AFTER route finishes (or crashes)
    # exits 'async with' -> closes session -> returns connection to pool.




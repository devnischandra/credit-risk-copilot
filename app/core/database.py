from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# 1. Create the AsyncEngine (Connection Pool)
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,       # Logs raw SQL queries in terminal when DEBUG=true
    pool_pre_ping=True,        # Verifies connection liveness before checkout
    pool_size=5,               # Steady-state open connections in pool
    max_overflow=10,           # Extra burst connections allowed under spike load
)

# 2. Create the Session Factory (Produces one AsyncSession per request)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,    # Prevents implicit lazy-load I/O after commit
    autoflush=False,
)

# 3. Declarative Base for all SQLAlchemy 2.0 ORM Models (used starting Day 5)
class Base(DeclarativeBase):
    pass

# 4. FastAPI Dependency Injection Generator
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
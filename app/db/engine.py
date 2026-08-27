"""Async SQLAlchemy engine and session factory."""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings

if not settings.database_url:
    url = "sqlite+aiosqlite:///./planner.db"
else:
    url = settings.database_url

if "sqlite" in url:
    from sqlalchemy.pool import NullPool
    engine = create_async_engine(url, echo=False, poolclass=NullPool)
else:
    engine = create_async_engine(
        url,
        echo=False,
        pool_size=10,
        max_overflow=20,
    )

async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    """Dependency that yields an async session."""
    async with async_session_factory() as session:
        yield session

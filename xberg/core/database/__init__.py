"""Async database engine, session factory and FastAPI session dependency.

A single :class:`AsyncEngine` is created per process with a connection pool sized
from settings. Request-scoped sessions are yielded by :func:`get_session`, which
commits on success and rolls back on error.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from xberg.core.config import settings

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_pre_ping=True,
    pool_recycle=1800,
)

async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield a transactional session for the lifetime of a request.

    Commits when the request handler returns normally and rolls back on any
    exception, always closing the session.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def dispose_engine() -> None:
    """Dispose the engine's connection pool (called on application shutdown)."""
    await engine.dispose()


__all__ = [
    "async_session_factory",
    "dispose_engine",
    "engine",
    "get_session",
]

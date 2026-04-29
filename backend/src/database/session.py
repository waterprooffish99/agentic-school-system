"""
ASMS Database Session Management.

Provides async connection pools for PostgreSQL and Redis
with proper lifecycle management (startup/shutdown).
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Optional

import redis.asyncio as aioredis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.config import Settings

# ── Module-level singletons (set during startup) ──────────────────

engine: Optional[object] = None
async_session_factory: Optional[async_sessionmaker[AsyncSession]] = None
redis_pool: Optional[aioredis.Redis] = None


async def init_db_pools(settings: Settings) -> None:
    """
    Initialize PostgreSQL and Redis connection pools.

    Called once during application startup via FastAPI lifespan.
    Uses settings from the fail-fast config to guarantee valid values.
    """
    global engine, async_session_factory, redis_pool

    # ── PostgreSQL Pool ──────────────────────────────────────────
    engine = create_async_engine(
        settings.database_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_recycle=settings.db_pool_recycle,
        pool_pre_ping=True,  # Verify connections before use
        echo=settings.debug,
    )

    async_session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )

    # ── Redis Pool ───────────────────────────────────────────────
    redis_pool = aioredis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
        retry_on_timeout=True,
        health_check_interval=30,
    )

    # Verify connections
    await _verify_postgres()
    await _verify_redis()


async def close_db_pools() -> None:
    """Dispose of all connection pools (called on shutdown)."""
    global engine, redis_pool

    if engine is not None:
        await engine.dispose()  # type: ignore[union-attr]
        engine = None

    if redis_pool is not None:
        await redis_pool.aclose()
        redis_pool = None


async def _verify_postgres() -> None:
    """Test PostgreSQL connectivity."""
    if engine is None:
        raise RuntimeError("PostgreSQL engine not initialized")
    async with engine.begin() as conn:  # type: ignore[union-attr]
        await conn.execute(text("SELECT 1"))


async def _verify_redis() -> None:
    """Test Redis connectivity."""
    if redis_pool is None:
        raise RuntimeError("Redis pool not initialized")
    await redis_pool.ping()


# ── Dependency Injection Helpers ─────────────────────────────────


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Provide an async DB session per request.

    Usage:
        async with get_db_session() as session:
            session.execute(...)
    """
    if async_session_factory is None:
        raise RuntimeError("Database not initialized. Call init_db_pools() first.")

    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency wrapper for async DB session.

    Usage:
        @router.get("/")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            await db.execute(...)
    """
    async with get_db_session() as session:
        yield session


def get_redis() -> aioredis.Redis:
    """
    Return the Redis connection pool.

    Usage (FastAPI dependency):
        def endpoint(redis: aioredis.Redis = Depends(get_redis)):
            await redis.get("key")
    """
    if redis_pool is None:
        raise RuntimeError("Redis not initialized. Call init_db_pools() first.")
    return redis_pool

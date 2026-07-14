"""Application cache abstraction over Redis (fail-open).

Analytics is read-heavy and expensive, so results are cached. The cache is a
*performance optimisation, never a correctness dependency*: every operation is
**fail-open** — if Redis is unreachable or errors, we log and behave as a cache
miss so the request still succeeds against the database.

Values are JSON-serialised with ``orjson``. :class:`NullCache` is a no-op used in
tests and when caching is disabled.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

import orjson
import redis.asyncio as aioredis
from redis.exceptions import RedisError

from xberg.core.config import settings
from xberg.core.logging import get_logger

logger = get_logger("xberg.cache")

DEFAULT_TTL = 300  # 5 minutes


@runtime_checkable
class Cache(Protocol):
    """Minimal async cache interface."""

    async def get(self, key: str) -> Any | None: ...

    async def set(self, key: str, value: Any, ttl: int = DEFAULT_TTL) -> None: ...

    async def delete(self, *keys: str) -> None: ...

    async def delete_prefix(self, prefix: str) -> None: ...


class RedisCache(Cache):
    """Redis-backed cache. All methods swallow Redis errors (fail-open)."""

    def __init__(self, client: aioredis.Redis) -> None:
        self._client = client

    async def get(self, key: str) -> Any | None:
        try:
            raw = await self._client.get(key)
        except RedisError as exc:  # pragma: no cover - infra failure path
            logger.warning("cache_get_failed", key=key, error=str(exc))
            return None
        if raw is None:
            return None
        try:
            return orjson.loads(raw)
        except orjson.JSONDecodeError:  # pragma: no cover - defensive
            return None

    async def set(self, key: str, value: Any, ttl: int = DEFAULT_TTL) -> None:
        try:
            await self._client.set(key, orjson.dumps(value), ex=ttl)
        except (RedisError, TypeError) as exc:  # pragma: no cover
            logger.warning("cache_set_failed", key=key, error=str(exc))

    async def delete(self, *keys: str) -> None:
        if not keys:
            return
        try:
            await self._client.delete(*keys)
        except RedisError as exc:  # pragma: no cover
            logger.warning("cache_delete_failed", error=str(exc))

    async def delete_prefix(self, prefix: str) -> None:
        """Delete all keys under a prefix (used to invalidate a user's analytics)."""
        try:
            async for key in self._client.scan_iter(match=f"{prefix}*", count=500):
                await self._client.delete(key)
        except RedisError as exc:  # pragma: no cover
            logger.warning("cache_delete_prefix_failed", prefix=prefix, error=str(exc))


class NullCache(Cache):
    """No-op cache: always misses. Used in tests / when caching is disabled."""

    async def get(self, key: str) -> Any | None:
        return None

    async def set(self, key: str, value: Any, ttl: int = DEFAULT_TTL) -> None:
        return None

    async def delete(self, *keys: str) -> None:
        return None

    async def delete_prefix(self, prefix: str) -> None:
        return None


_redis_client: aioredis.Redis | None = None


def _get_client() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=False
        )
    return _redis_client


def get_cache() -> Cache:
    """Return the process cache. Falls back to NullCache in the test environment."""
    if settings.ENVIRONMENT == "test":
        return NullCache()
    return RedisCache(_get_client())


async def close_cache() -> None:
    """Close the Redis connection pool (shutdown hook)."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


__all__ = [
    "DEFAULT_TTL",
    "Cache",
    "NullCache",
    "RedisCache",
    "close_cache",
    "get_cache",
]

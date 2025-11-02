"""Redis cache service for categories and other data."""

import json
from typing import Any

import redis.asyncio as redis

from myproject.core.config import settings


class CacheService:
    """Redis cache service."""

    def __init__(self) -> None:
        """Initialize Redis connection."""
        self.redis: redis.Redis | None = None

    async def connect(self) -> None:
        """Connect to Redis."""
        if not self.redis:
            self.redis = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
            self.redis = None

    async def get(self, key: str) -> Any | None:
        """Get value from cache."""
        if not self.redis:
            await self.connect()

        value = await self.redis.get(key)  # type: ignore
        if value:
            return json.loads(value)
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
    ) -> None:
        """Set value in cache with optional TTL (time-to-live in seconds)."""
        if not self.redis:
            await self.connect()

        ttl = ttl or settings.redis_cache_ttl
        await self.redis.setex(  # type: ignore
            key,
            ttl,
            json.dumps(value),
        )

    async def delete(self, key: str) -> None:
        """Delete key from cache."""
        if not self.redis:
            await self.connect()

        await self.redis.delete(key)  # type: ignore

    async def clear_pattern(self, pattern: str) -> None:
        """Clear all keys matching pattern."""
        if not self.redis:
            await self.connect()

        keys = await self.redis.keys(pattern)  # type: ignore
        if keys:
            await self.redis.delete(*keys)  # type: ignore


# Global cache instance
cache = CacheService()


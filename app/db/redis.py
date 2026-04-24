"""
app/db/redis.py
───────────────
Async Redis client used for:

1. Caching freshness scores (avoid re-calling Gemini for the same
   sensor batch within a 5-minute window).
2. Pub/Sub: the MQTT sensor listener publishes freshness updates to
   the "freshness:{batch_id}" channel so connected WebSocket clients
   receive real-time updates without polling the DB.
3. JWT refresh token blacklist (invalidated tokens stored with TTL).
4. Rate-limit counters per farmer/device.

We use a single connection pool (max 50 connections) shared across
all async workers in the process.
"""

from typing import Optional

import redis.asyncio as aioredis

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Module-level pool — created once at startup, reused everywhere
_pool: Optional[aioredis.ConnectionPool] = None


async def init_redis() -> None:
    """Called from app lifespan on startup."""
    global _pool
    _pool = aioredis.ConnectionPool.from_url(
        settings.REDIS_URL,
        max_connections=50,
        decode_responses=True,
    )
    # Verify connection
    client = aioredis.Redis(connection_pool=_pool)
    await client.ping()
    logger.info("redis_connected", url=settings.REDIS_URL)


async def close_redis() -> None:
    """Called from app lifespan on shutdown."""
    global _pool
    if _pool:
        await _pool.disconnect()
        logger.info("redis_disconnected")


def get_redis() -> aioredis.Redis:
    """
    Returns a Redis client using the shared pool.

    FastAPI dependency usage:
        async def endpoint(redis: aioredis.Redis = Depends(get_redis)):
    """
    if _pool is None:
        raise RuntimeError("Redis pool not initialised. Was init_redis() called?")
    return aioredis.Redis(connection_pool=_pool)


# ── Convenience helpers ─────────────────────────────────────────

FRESHNESS_CACHE_TTL = 300   # 5 minutes — matches sensor recalc interval


async def cache_freshness_score(
    redis: aioredis.Redis,
    batch_id: str,
    score: float,
    ttl: int = FRESHNESS_CACHE_TTL,
) -> None:
    key = f"freshness:{batch_id}"
    await redis.set(key, str(score), ex=ttl)


async def get_cached_freshness_score(
    redis: aioredis.Redis,
    batch_id: str,
) -> Optional[float]:
    key = f"freshness:{batch_id}"
    val = await redis.get(key)
    return float(val) if val is not None else None


async def publish_freshness_event(
    redis: aioredis.Redis,
    batch_id: str,
    payload: str,        # JSON string
) -> None:
    """Push freshness update to all subscribed WebSocket clients."""
    channel = f"freshness:{batch_id}"
    await redis.publish(channel, payload)


async def blacklist_token(
    redis: aioredis.Redis,
    jti: str,
    ttl_seconds: int,
) -> None:
    """Add a JWT ID to the blacklist so it can't be reused after logout."""
    await redis.set(f"blacklist:{jti}", "1", ex=ttl_seconds)


async def is_token_blacklisted(redis: aioredis.Redis, jti: str) -> bool:
    return bool(await redis.exists(f"blacklist:{jti}"))
"""Redis-backed idempotency guard using SET NX for webhook redelivery safety."""
import redis.asyncio as redis

from app.config import get_settings

_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(get_settings().redis_url, decode_responses=True)
    return _client


async def claim_idempotency_key(key: str, ttl_seconds: int = 86400) -> bool:
    """Returns True if this is the first time we've seen `key` (claim succeeded)."""
    client = get_redis()
    claimed = await client.set(name=f"idempotency:{key}", value="1", nx=True, ex=ttl_seconds)
    return bool(claimed)

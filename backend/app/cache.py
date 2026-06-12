"""Banking System — Redis Cache Configuration."""

from redis.asyncio import Redis

from app.config.settings import get_settings

settings = get_settings()

redis_client = Redis(
    host=settings.redis.host,
    port=settings.redis.port,
    db=settings.redis.db,
    password=settings.redis.password,
    decode_responses=True,
)


async def ping_redis() -> bool:
    """Check if the Redis connection is active."""
    try:
        return await redis_client.ping()
    except Exception:
        return False

from redis.asyncio import Redis

from app.db.redis.connection import create_redis


def create_redis_clients() -> dict[str, Redis]:
    """Create Redis clients for application services."""

    return {
        "auth": create_redis(db_index=1),

    }
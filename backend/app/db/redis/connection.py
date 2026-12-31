from redis.asyncio import Redis

from app.core.settings import settings


def create_redis(db_index: int | None = None) -> Redis:
    """Create an async Redis client instance using settings from config."""
    return Redis(
        # Redis server hostname or service name in Docker Compose
        host=settings.redis.HOST,
        # Redis server port (default 6379)
        port=settings.redis.PORT,
        # Logical database index (0-15) within the same Redis instance
        db=db_index if db_index is not None else settings.redis.DB_INDEX,
        # Authentication password if configured (or None for local dev without auth)
        password=settings.redis.PASSWORD.get_secret_value(),
        # Decode responses from bytes to UTF-8 strings automatically
        decode_responses=True,
        # Max seconds to wait when establishing a new TCP connection
        socket_connect_timeout=5,
        # Max seconds to wait for a read/write operation on an open socket
        socket_timeout=5,
        # Interval in seconds between automatic PING health checks on idle connections
        health_check_interval=30,
    )

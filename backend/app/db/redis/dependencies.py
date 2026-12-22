from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis


def get_redis_client(name: str):
    """Create a dependency for a named Redis client."""

    async def dependency(request: Request) -> Redis:
        return request.app.state.redis_clients[name]

    return dependency


AuthRedis = Annotated[Redis, Depends(get_redis_client("auth"))]
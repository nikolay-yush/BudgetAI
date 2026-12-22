from collections.abc import AsyncGenerator

import pytest
from redis.asyncio import Redis

from app.db.redis.registry import create_redis_clients


@pytest.fixture
async def get_redis_clients() -> AsyncGenerator[dict[str, Redis], None]:
    clients = create_redis_clients()

    try:
        yield clients
    finally:
        for client in clients.values():
            await client.aclose()
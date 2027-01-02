import uuid

from redis.asyncio import Redis


class TestRedis:
    async def test_auth_connection(
        self,
        get_redis_clients: dict[str, Redis],
    ) -> None:
        redis = get_redis_clients["auth"]

        assert await redis.ping() is True

    async def test_auth_set_get_delete(
        self,
        get_redis_clients: dict[str, Redis],
    ) -> None:
        redis = get_redis_clients["auth"]

        key = f"test:auth:{uuid.uuid4()}"
        value = "budgetai"

        try:
            await redis.set(key, value, ex=30)

            result = await redis.get(key)

            assert result == value
        finally:
            await redis.delete(key)
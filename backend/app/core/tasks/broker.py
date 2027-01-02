from taskiq_redis import RedisAsyncResultBackend, RedisStreamBroker

from app.core.settings import settings

redis_url = (
    f"redis://{settings.redis.HOST}:"
    f"{settings.redis.PORT}/{settings.taskiq.TASKS_REDIS_DB}"
)

redis_password = settings.redis.PASSWORD.get_secret_value() or None

result_backend = RedisAsyncResultBackend(
    redis_url=redis_url,
    password=redis_password,
    result_ex_time=3600,
)

broker = RedisStreamBroker(
    url=redis_url,
    queue_name="budgetai:tasks",
    consumer_group_name="budgetai-workers",
    password=redis_password,
    socket_connect_timeout=5,
    socket_timeout=5,
    health_check_interval=30,
    unacknowledged_lock_timeout=30,
).with_result_backend(result_backend)
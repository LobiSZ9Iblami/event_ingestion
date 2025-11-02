from redis.asyncio import Redis, ConnectionPool
from app.core.settings import settings


class RedisConnection:
    _connection_pool: ConnectionPool | None = None
    _redis_client: Redis | None = None

    @classmethod
    def redis_connection(cls):
        if cls._connection_pool is None:
            cls._connection_pool = ConnectionPool(
                host=settings.redis.REDIS_HOST,
                port=settings.redis.REDIS_PORT,
                password=settings.redis.REDIS_PASSWORD or None,
                decode_responses=True,
            )
            cls._redis_client = Redis(connection_pool=cls._connection_pool)

    @classmethod
    def get_redis(cls):
        if not cls._redis_client:
            cls.redis_connection()
        return cls._redis_client

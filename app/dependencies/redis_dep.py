from redis.asyncio import Redis
from app.db.redis import RedisConnection

async def get_redis() -> Redis:
    return RedisConnection.get_redis()
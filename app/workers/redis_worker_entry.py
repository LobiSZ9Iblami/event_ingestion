import asyncio
from redis.asyncio import Redis

from app.db.redis import RedisConnection
from app.dependencies.events_service import get_events_service
from app.workers.events_worker import event_worker
from app.uow.uow import get_uow


async def wait_redis():
    redis = RedisConnection.get_redis()
    for i in range(10):
        try:
            await redis.ping()
            print("Redis ready")
            return redis
        except ConnectionError:
            print("Redis not ready, retrying...")
            await asyncio.sleep(1)
    raise RuntimeError("Cannot connect to Redis")

async def main():
    redis: Redis = RedisConnection.get_redis()
    uow = get_uow()
    service = get_events_service(uow)

    await event_worker(service, redis)


if __name__ == "__main__":
    asyncio.run(main())

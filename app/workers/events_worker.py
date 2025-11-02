from redis.asyncio import Redis

from app.services.events import EventsService
from app.schemas.events import EventsCreate
from app.uow.uow import UnitOfWork
from app.db.database import async_session


stream_name = "events:stream"
group_name = "events:group"
consumer_name = "worker-1"
dead_letter_stream = "events:dead-letter"
max_retries = 1


async def process_event(event_payload: dict):
    event = EventsCreate(**event_payload)
    async with async_session() as session:
        async with UnitOfWork(session) as uow:
            service = EventsService(uow)
            await service.api_create_events(event)

async def event_worker(service: EventsService, redis: Redis):
    try:
        await redis.xgroup_create(name=stream_name, groupname=group_name, id="$", mkstream=True)
    except Exception as e:
        if "BUSYGROUP" in str(e):
            print("Group already exists, skipping...", flush=True)
        else:
            raise

    while True:
        resp = await redis.xreadgroup(group_name, consumer_name, {stream_name: ">"}, count=10, block=1000)
        if not resp:
            continue

        for stream, messages in resp:
            for msg_id, msg_data in messages:
                attempts = int(msg_data.get("attempts", 1))

                try:
                    event_payload = EventsCreate.model_validate_json(msg_data["payload"])
                    await process_event(event_payload.model_dump())
                    await redis.xack(stream_name, group_name, msg_id)
                    await redis.xdel(stream_name, msg_id)
                except Exception as e:
                    attempts += 1
                    print(f"Attempts errors - {e}")

                    if attempts > max_retries:
                        await redis.xadd(dead_letter_stream, {
                            "payload": msg_data["payload"],
                            "error": str(e)
                        })
                        await redis.xack(stream_name, group_name, msg_id)
                        await redis.xdel(stream_name, msg_id)
                    else:
                        await redis.xadd(stream_name, {
                            "payload": msg_data["payload"],
                            "attempts": attempts
                        })
                        await redis.xack(stream_name, group_name, msg_id)
                        await redis.xdel(stream_name, msg_id)

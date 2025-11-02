import asyncio
import aiohttp
import uuid
import random
import time
from datetime import datetime, timezone
from redis.asyncio import Redis

from app.db.redis import RedisConnection


url = "http://app:8000/events/"


stream_name = "events:stream"
dead_letter_stream = "events:dead-letter"
event_count = 100_000
requests = 200  # number of requests in one call
batch_size = 1000

async def make_event() -> dict:
    event = {
        "event_id": str(uuid.uuid4()),
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "user_id": random.randint(1000, 10_000),
        "event_type": random.choice([
            "view_item",
            "app_open",
            "logout",
            "add_to_cart",
            "string",
            "login",
            "message_sent",
            "purchase"
        ]),
        "properties": {"country": f"{random.choice(['PL', 'UA', 'USA'])}",
                       "session_id": f"{random.randint(10_000_000, 99_999_999)}",
                       "price": f"{random.randint(1, 200)}",
                       "currency": "USD"
                       }
    }
    return event

import json

async def send_event(session: aiohttp.ClientSession, sem: asyncio.Semaphore, success_count: dict, error_count: dict):
    async with sem:
        event = await make_event()

        if asyncio.iscoroutine(event):
            raise TypeError("Event is a coroutine, not a dict!")

        try:
            json.dumps(event)
        except TypeError as e:
            print("❌ JSON serialization error:", e, flush=True)
            print("Типы внутри event:", {k: type(v) for k, v in event.items()}, flush=True)
            raise

        try:
            async with session.post(url, json=event) as resp:
                if resp.status == 202:
                    success_count["count"] += 1
                else:
                    error_count["count"] += 1
                    text = await resp.text()
                    print(f"Bad status {resp.status}: {text}", flush=True)
        except Exception as e:
            error_count["count"] += 1
            print(f"Request error123: {e}", flush=True)

async def wait_until_redis_empty():
    redis: Redis = RedisConnection.get_redis()
    while True:
        length = await redis.xlen(stream_name)
        dlq_len = await redis.xlen(dead_letter_stream)
        print(f"⏳ Redis pending: {length}, dead-letter: {dlq_len}", flush=True)
        if length == 0:
            break
        await asyncio.sleep(2)
    await redis.close()

async def main():
    try:
        print(f"🚀 Sending {event_count} events with concurrency={requests}", flush=True)
        sem = asyncio.Semaphore(requests)
        success_count = {"count": 0}
        error_count = {"count": 0}

        start = time.perf_counter()

        async with aiohttp.ClientSession() as session:
            for batch_num, i in enumerate(range(0, event_count, batch_size), 1):
                batch_actual = min(batch_size, event_count - i)
                print(f"📦 Starting batch {batch_num} with {batch_actual} events...", flush=True)
                tasks = [send_event(session, sem, success_count, error_count) for _ in range(batch_actual)]
                await asyncio.gather(*tasks)
                print(f"✅ Batch {batch_num} completed", flush=True)

        print("✅ All events sent. Waiting for Redis to drain...", flush=True)
        await wait_until_redis_empty()
        
        total_time = time.perf_counter() - start
        print(f"⚡ Total events: {event_count}", flush=True)
        print(f"✅ Success: {success_count['count']}, ❌ Errors: {error_count['count']}", flush=True)
        print(f"⏱ Total time: {total_time:.2f}s", flush=True)
        print(f"🚀 Throughput: {event_count / total_time:.2f} events/sec", flush=True)
    except Exception as e:
        print(f"❌ Fatal error in main: {e}", flush=True)
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"❌ Fatal error at top level: {e}", flush=True)
        import traceback
        traceback.print_exc()
        exit(1)
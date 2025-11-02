from fastapi import APIRouter, Depends, status
from redis.asyncio import Redis

from app.schemas.events import EventsDetail, EventsCreate
from app.dependencies.events_service import get_events_service
from app.services.events import EventsService
from app.dependencies.redis_dep import get_redis


router = APIRouter(
    prefix="/events",
    tags=["events"],
    responses={404: {"description": "Not found"}},
)


# @router.post("/", response_model=EventsDetail)
# async def post_events(
#     input_event: EventsCreate,
#     service: EventsService = Depends(get_events_service)
# ) -> EventsDetail:
#     return await service.api_create_events(
#         event_data=input_event
#     )
@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def post_events(
    input_event: EventsCreate,
    redis: Redis = Depends(get_redis)
) -> dict:
    payload = input_event.model_dump_json()
    await redis.xadd("events:stream", {"payload": payload})
    return {"status": "ok"}

@router.get("/ping-redis")
async def ping_redis(redis: Redis = Depends(get_redis)):
    pong = await redis.ping()
    return {"redis_pong": pong}
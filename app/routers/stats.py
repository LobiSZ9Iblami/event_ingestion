from datetime import date
from fastapi import APIRouter, Depends, Query

from app.schemas.stats import (
    StatsDAUResponse,
    StatsTopEventsResponse,
    StatsRetentionResponse
)
from app.dependencies.stats_service import get_stats_service
from app.services.stats import StatsService


router = APIRouter(
    prefix="/stats",
    tags=["stats"],
    responses={404: {"description": "Not found"}},
)


@router.get("/dau", response_model=StatsDAUResponse)
async def get_dau(
        from_date: date = Query(required=True, alias="from"),
        to_date: date = Query(required=True, alias="to"),
        segment: str | None = Query(None),
        service: StatsService = Depends(get_stats_service)
) -> StatsDAUResponse:
    return await service.get_stats_dau(from_date, to_date, segment)

@router.get("/top_events", response_model=StatsTopEventsResponse)
async def get_top_events(
        from_date: date = Query(required=True, alias="from"),
        to_date: date = Query(required=True, alias="to"),
        limit: int = Query(10),
        service: StatsService = Depends(get_stats_service)
) -> StatsTopEventsResponse:
    return await service.get_stats_top_events(from_date, to_date, limit)

@router.get("/retention", response_model=StatsRetentionResponse)
async def get_retention(
        start_date: date = Query(required=True),
        windows: int = Query(3),
        service: StatsService = Depends(get_stats_service)
) -> StatsRetentionResponse:
    return await service.get_retentions(start_date, windows)

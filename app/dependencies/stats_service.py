from fastapi import Depends

from app.uow.uow import UnitOfWork, get_uow
from app.services.stats import StatsService


def get_stats_service(uow: UnitOfWork = Depends(get_uow)) -> StatsService:
    return StatsService(uow)

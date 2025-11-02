from fastapi import Depends

from app.uow.uow import UnitOfWork, get_uow
from app.services.events import EventsService


def get_events_service(uow: UnitOfWork = Depends(get_uow)) -> EventsService:
    return EventsService(uow)

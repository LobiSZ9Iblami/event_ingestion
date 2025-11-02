from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EventsBase(BaseModel):
    event_id: UUID
    occurred_at: datetime
    user_id: int
    event_type: str
    properties: dict


class EventsDetail(EventsBase):

    model_config = ConfigDict(from_attributes=True)


class EventsCreate(EventsBase):
    pass

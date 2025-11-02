from pydantic import BaseModel
from datetime import date


class StatsDAUItem(BaseModel):
    date: date
    active_users: int


class StatsDAUResponse(BaseModel):
    data: list[StatsDAUItem]


class StatsTopEventsItem(BaseModel):
    event_type: str
    count: int


class StatsTopEventsResponse(BaseModel):
    data: list[StatsTopEventsItem]


class StatsRetentionDay(BaseModel):
    day: date
    retained_users: int
    retention: float


class StatsRetentionResponse(BaseModel):
    start_date: date
    cohort_size: int
    data: list[StatsRetentionDay]
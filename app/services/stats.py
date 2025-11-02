from datetime import date
from sqlalchemy import cast, String, ColumnElement

from app.uow.uow import UnitOfWork
from app.schemas.stats import (
    StatsDAUItem,
    StatsDAUResponse,
    StatsTopEventsItem,
    StatsTopEventsResponse,
    StatsRetentionDay,
    StatsRetentionResponse
)
from app.core.exceptions import InvalidAttributeException
from app.models.events import Events


class StatsService:

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def _parse_segment(self, segment: str) -> ColumnElement[bool] | None:

        if not segment:
            return None

        segment = segment.lower()
        try:
            if ":" in segment:
                field, value = segment.split(":", 1)
                return cast(getattr(Events, field), String) == value
            elif "." and "=" in segment:
                field, json = segment.split(".", 1)
                json_key, json_value = json.split("=", 1)
                return cast(getattr(Events, field).op("->>")(json_key), String) == json_value
        except AttributeError:
            field, json = segment.split(".", 1)
            raise InvalidAttributeException(detail=f"There is no such column {field}")

    async def get_stats_dau(
            self,
            from_date: date,
            to_date: date,
            segment: str | None = None
    ) -> StatsDAUResponse:
        segment = self._parse_segment(segment)

        dau_from_db = await self.uow.stats.stats_dau(from_date, to_date, segment)

        data = []
        for dau in dau_from_db:
            item = StatsDAUItem(
                date=dau.day,
                active_users=dau.user_id
            )
            data.append(item)

        return StatsDAUResponse(data=data)

    async def get_stats_top_events(
            self,
            from_date: date,
            to_date: date,
            limit: int
    ) -> StatsTopEventsResponse:
        top_events = await self.uow.stats.stats_top_events(from_date, to_date, limit)

        data = []
        for top_event in top_events:
            item = StatsTopEventsItem(
                event_type=top_event.event_type,
                count=top_event.event_type_count
            )
            data.append(item)

        return StatsTopEventsResponse(data=data)

    async def get_retentions(
            self,
            start_date: date,
            windows: int
    ) -> StatsRetentionResponse:
        retentions_data = await self.uow.stats.retentions(start_date, windows)

        if not retentions_data:
            return StatsRetentionResponse(start_date=start_date, cohort_size=0, data=[])

        cohort_size = retentions_data[0].retained_users

        data =[]
        for retention in retentions_data:
            item = StatsRetentionDay(
                day=retention.day,
                retained_users=retention.retained_users,
                retention=round(retention.retained_users / cohort_size * 100, 2)
            )
            data.append(item)

        return StatsRetentionResponse(
            start_date=start_date,
            cohort_size=cohort_size,
            data=data
        )

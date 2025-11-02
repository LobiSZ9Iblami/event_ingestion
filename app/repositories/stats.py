from datetime import date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, cast, Date, ColumnElement

from app.models.events import Events


class StatsRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def get_local_date():
        local_date = cast(
                    Events.occurred_at.op("AT TIME ZONE")('UTC').op("AT TIME ZONE")('UTC+2'),
                    Date
        )
        return local_date

    async def stats_dau(
            self,
            from_date: date,
            to_date: date,
            segment: ColumnElement | None = None
    ):
        local_date = self.get_local_date()

        db_uniq_users = (
            select(
                local_date.label("day"),
                func.count(func.distinct(Events.user_id)).label("user_id")
            )
            .where(
                local_date >= from_date,
                local_date < to_date
            )
        )

        if segment is not None:
            db_uniq_users = db_uniq_users.where(
                segment
            )

        db_uniq_users = db_uniq_users.group_by("day").order_by("day")

        result = await self.session.execute(db_uniq_users)
        return result.all()

    async def stats_top_events(
            self,
            from_date: date,
            to_date: date,
            limit: int
    ):
        local_date = self.get_local_date()

        select_top_events = (
            select(
                Events.event_type.label("event_type"),
                func.count(Events.event_type).label("event_type_count")
            )
            .where(
                local_date >= from_date,
                local_date < to_date
            )
            .group_by("event_type")
            .order_by(func.count().desc())
            .limit(limit)
        )

        result = await self.session.execute(select_top_events)
        return result.all()

    async def retentions(
            self,
            start_date: date,
            windows: int
    ):
        local_date = self.get_local_date()

        users_on_start_date = (
            select(
                func.distinct(Events.user_id).label("user_id")
            )
            .where(
                local_date == start_date
            )
            .subquery()
        )

        users_retention = (
            select(
                func.count(func.distinct(Events.user_id)).label("retained_users"),
                local_date.label("day")
            )
            .select_from(Events)
            .join(users_on_start_date, users_on_start_date.c.user_id == Events.user_id)
            .where(
                local_date >= start_date,
                local_date < start_date + timedelta(days=windows)
            )
            .group_by("day")
            .order_by("day")
        )

        result = await self.session.execute(users_retention)
        return result.all()
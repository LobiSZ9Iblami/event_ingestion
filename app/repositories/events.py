from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.events import EventsCreate
from app.models.events import Events

class EventsRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_events(self, event_data: EventsCreate) -> Events:
        new_event = Events(
            occurred_at = event_data.occurred_at,
            user_id = event_data.user_id,
            event_type = event_data.event_type,
            properties = event_data.properties
        )
        self.session.add(new_event)

        return new_event

    async def receive_events_from_db(self, event_id: int | None = None) -> Events | None:
        select_event = await self.session.get(Events, event_id)

        return select_event

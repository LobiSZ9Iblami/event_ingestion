import csv
from datetime import datetime
import uuid
import json

from app.uow.uow import UnitOfWork
from app.schemas.events import EventsCreate, EventsDetail
from app.core.exceptions import AlreadyExistsException


class EventsService:

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def api_create_events(self, event_data: EventsCreate) -> EventsDetail:
        get_event_duplication = await self.uow.events.receive_events_from_db(event_id=event_data.event_id)

        if get_event_duplication:
            raise AlreadyExistsException(detail="Event with such event_id exists")

        new_event = await self.uow.events.create_events(event_data=event_data)
        await self.uow.session.flush()
        await self.uow.session.refresh(new_event)

        return EventsDetail.model_validate(new_event)

    async def batch_create_events(self, file_path: str) -> tuple[int, int]:
        created_counter = 0
        exists_counter = 0

        events = []

        with open(file_path, "r", encoding="utf_8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                event = EventsCreate(
                    event_id=uuid.UUID(row["event_id"]),
                    occurred_at=datetime.fromisoformat(row["occurred_at"]),
                    user_id=int(row["user_id"]),
                    event_type=row["event_type"],
                    properties=json.loads(row["properties_json"].replace('""', '"')),
                )
                events.append(event)

        for event in events:
            existing_event = await self.uow.events.receive_events_from_db(event.event_id)
            if existing_event:
                exists_counter += 1
                continue

            await self.uow.events.create_events(event_data=event)
            created_counter += 1

        await self.uow.session.flush()

        return created_counter, exists_counter
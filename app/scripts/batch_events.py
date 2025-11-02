import sys
import asyncio

from app.services.events import EventsService
from app.db.database import async_session
from app.uow.uow import UnitOfWork


async def run_batch_create_events(file_path: str):
    async with async_session() as session:
        async with UnitOfWork(session) as uow:
            service = EventsService(uow)
            created, exists = await service.batch_create_events(file_path)
            print(f"✅ Created: {created} | ⚠️ Exists: {exists}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Use command - docker compose exec app python -m app.scripts.batch_events /app/<csv_file>"
              "The file must be in the project root directory!!!")
        sys.exit(1)

    csv_file_path = sys.argv[1]
    asyncio.run(run_batch_create_events(csv_file_path))
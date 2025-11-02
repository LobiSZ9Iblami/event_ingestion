import pathlib
import pytest_asyncio
import asyncpg
import asyncio
from sqlalchemy import text

from tests.conf.settings_test import tst_settings
from tests.db.database_test import async_session, engine
from app.db.database import get_session
from app.main import app
from app.models import Base
from httpx import AsyncClient, ASGITransport


DockerComposeFile = "docker-compose.test.yml"


@pytest_asyncio.fixture(scope="session")
def docker_compose_file():
    return str(pathlib.Path(__file__).resolve().parent / DockerComposeFile)

@pytest_asyncio.fixture(scope="session", autouse=True)
def wait_for_postgres(docker_ip, docker_services):
    port = docker_services.port_for("test_db", 5432)

    async def is_responsive():
        try:
            conn = await asyncpg.connect(
                user=tst_settings.test_db.POSTGRES_USER,
                password=tst_settings.test_db.POSTGRES_PASSWORD,
                database=tst_settings.test_db.POSTGRES_DB,
                host=docker_ip,
                port=port,
            )
            await conn.close()
            return True
        except Exception:
            return False

    def check():
        return asyncio.run(is_responsive())

    docker_services.wait_until_responsive(timeout=30.0, pause=1.0, check=check)

@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_test_db():
    async with engine.begin() as connection:
        await connection.execute(
            text(
                """
                DO $$ 
                BEGIN
                    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'company_role_enum') THEN
                        CREATE TYPE company_role_enum AS ENUM ('owner','worker','admin');
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'invitation_status_enum') THEN
                        CREATE TYPE invitation_status_enum AS ENUM ('pending','accepted','declined');
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'join_request_status_enum') THEN
                        CREATE TYPE join_request_status_enum AS ENUM ('pending','accepted','declined');
                    END IF;
                END $$;
                """
            )
        )

        await connection.run_sync(Base.metadata.create_all)

    yield

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.execute(text("DROP TYPE IF EXISTS company_role_enum;"))
        await conn.execute(text("DROP TYPE IF EXISTS invitation_status_enum;"))
        await conn.execute(text("DROP TYPE IF EXISTS join_request_status_enum;"))

@pytest_asyncio.fixture
async def async_client() -> AsyncClient:
    async with async_session() as session:

        async def override_get_session():
            yield session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://localhost") as client:
        yield client, session

@pytest_asyncio.fixture
async def create_events_api(async_client):
    async def _create(
            event_id,
            occurred_at,
            user_id,
            event_type,
            properties
    ):
        client, session = async_client

        payload = {
            "event_id": event_id,
            "occurred_at": occurred_at,
            "user_id": user_id,
            "event_type": event_type,
            "properties": properties
        }

        request = await client.post("/events/", json=payload)
        response_data = request.json()

        response_data["request_status"] = request.status_code
        return response_data

    return _create

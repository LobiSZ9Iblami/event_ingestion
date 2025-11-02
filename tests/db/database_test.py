from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.ext.asyncio import AsyncSession
import pytest_asyncio
from sqlalchemy.pool import NullPool

from tests.conf.settings_test import tst_settings


postgres_url_test = tst_settings.test_db.postgresql_url_test

engine = create_async_engine(postgres_url_test, echo=True, poolclass=NullPool)

async_session = async_sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


@pytest_asyncio.fixture
async def get_test_session() -> AsyncSession:
    async with async_session() as session:
        yield session

import pytest
from datetime import datetime

from tests.conftest import async_client


@pytest.mark.asyncio
async def test_create_events(async_client, create_events_api):
    event_id = "25a4b866-040b-466f-945c-148e4720f511"
    occurred_at = "2025-08-21 06:52:34"
    user_id = 1
    event_type = "view_item"
    properties = {"country": "PL", "session_id": "5ef18783", "item_id": "SKU6991", "price": 118.64, "currency": "USD"}

    response = await create_events_api(event_id, occurred_at, user_id, event_type, properties)

    assert response["request_status"] == 200
    assert response["event_id"] == event_id
    assert datetime.strptime(response["occurred_at"], "%Y-%m-%dT%H:%M:%SZ")
    assert response["user_id"] == user_id
    assert response["event_type"] == event_type
    assert response["properties"] == properties

@pytest.mark.asyncio
async def test_duplication_create_events(async_client, create_events_api):
    event_id = "25a4b866-040b-466f-945c-148e4720f511"
    occurred_at = "2025-08-21 06:52:34"
    user_id = 1
    event_type = "view_item"
    properties = {"country": "PL", "session_id": "5ef18783", "item_id": "SKU6991", "price": 118.64, "currency": "USD"}

    response = await create_events_api(event_id, occurred_at, user_id, event_type, properties)
    response2 = await create_events_api(event_id, occurred_at, user_id, event_type, properties)

    assert response2["request_status"] == 409
    assert response2["detail"] == "Event with such event_id exists"

@pytest.mark.asyncio
async def test_ingest_stats(async_client, create_events_api):

    await create_events_api(
        event_id="25a4b866-040b-466f-945c-148e4720f511",
        occurred_at = "2025-08-21 06:52:34",
        user_id = 1,
        event_type = "view_item",
        properties = {}
    )

    await create_events_api(
        event_id="25a4b866-040b-466f-945c-148e4720f512",
        occurred_at = "2025-06-22 06:52:34",
        user_id = 1,
        event_type = "view_item",
        properties = {}
    )

    client, session = async_client

    response = await client.get("/stats/dau", params={
        "from": "2025-08-21",
        "to": "2025-08-23"
    })
    data = response.json()
    assert response.status_code == 200
    for stat in data["data"]:
        assert "date" in stat
        assert "active_users" in stat
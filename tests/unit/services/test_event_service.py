import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

import pytest
from data.event import EventSchema, EventUpdateSchema
from fastapi import HTTPException
from services.event_service import EventService

VALID_EVENT_ID = "507f1f77bcf86cd799439011"


def _build_service() -> EventService:
    service = EventService.__new__(EventService)  # type: ignore[misc]
    service.repo = AsyncMock()
    service.user_repo = AsyncMock()
    service.checkin_repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_event(**overrides):
    data = {
        "title": "Test",
        "location": "Arena",
        "start_time": datetime.utcnow(),
        "end_time": datetime.utcnow(),
    }
    data.update(overrides)
    return EventSchema(**data)


def test_create_event_applies_timestamp():
    service = _build_service()
    event = _example_event(created_at=None)
    service.repo.insert_event.return_value = "event123"

    result = run(service.create_event(event))

    assert result == "event123"
    inserted = service.repo.insert_event.await_args.args[0]
    assert "created_at" in inserted


def test_update_event_returns_zero_when_no_fields():
    service = _build_service()
    updates = EventUpdateSchema()

    result = run(service.update_event(VALID_EVENT_ID, updates))

    assert result == 0
    service.repo.update_event.assert_not_called()


def test_get_event_participants_rejects_invalid_id():
    service = _build_service()

    with pytest.raises(HTTPException):
        run(service.get_event_participants("bad-id", None, None, None))


def test_get_event_participants_filters_results():
    service = _build_service()
    service.repo.get_event.return_value = {"_id": VALID_EVENT_ID}
    service.user_repo.find_users_by_event.return_value = [
        {
            "_id": "u1",
            "first_name": "A",
            "last_name": "One",
            "email": "a@x",
            "role": "athlete",
        },
        {
            "_id": "u2",
            "first_name": "B",
            "last_name": "Two",
            "email": "b@x",
            "role": "athlete",
        },
    ]
    service.checkin_repo.find_event_checkins_for_users.return_value = {
        "u1": {"checkin_time": "2024"}
    }

    result = run(service.get_event_participants(VALID_EVENT_ID, "checked-in", 1, None))

    assert result["count"] == 1
    assert result["items"][0]["memberId"] == "u1"


def test_get_event_participants_empty_when_no_users():
    service = _build_service()
    service.repo.get_event.return_value = {"_id": VALID_EVENT_ID}
    service.user_repo.find_users_by_event.return_value = []

    result = run(service.get_event_participants(VALID_EVENT_ID, None, None, None))

    assert result == {"eventId": VALID_EVENT_ID, "count": 0, "items": []}

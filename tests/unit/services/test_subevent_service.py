import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

from data.subevent import SubeventSchema, SubeventUpdateSchema
from services.subevent_service import SubeventService


def _build_service() -> SubeventService:
    service = SubeventService.__new__(SubeventService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_subevent(**overrides):
    data = {
        "title": "Heat 1",
        "event_id": "event-1",
        "start_time": datetime.utcnow(),
        "end_time": datetime.utcnow(),
    }
    data.update(overrides)
    return SubeventSchema(**data)


def test_create_subevent_sets_timestamp():
    service = _build_service()
    subevent = _example_subevent(created_at=None)
    service.repo.insert_subevent.return_value = "sub123"

    result = run(service.create_subevent(subevent))

    assert result == "sub123"
    inserted = service.repo.insert_subevent.await_args.args[0]
    assert isinstance(inserted["created_at"], datetime)


def test_update_subevent_requires_fields():
    service = _build_service()
    result = run(service.update_subevent("sub1", SubeventUpdateSchema()))
    assert result == 0

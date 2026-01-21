import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

from data.support_message import (
    SupportMessageSchema,
    SupportMessageUpdateSchema,
)
from services.support_message_service import SupportMessageService


def _build_service() -> SupportMessageService:
    service = SupportMessageService.__new__(SupportMessageService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_message(**overrides):
    data = {
        "sender_id": "s1",
        "recipient_ids": ["r1"],
        "content": "hello",
    }
    data.update(overrides)
    return SupportMessageSchema(**data)


def test_create_message_sets_timestamp():
    service = _build_service()
    message = _example_message(timestamp=None)
    service.repo.insert_message.return_value = "msg123"

    result = run(service.create_message(message))
    assert result == "msg123"
    inserted = service.repo.insert_message.await_args.args[0]
    assert isinstance(inserted["timestamp"], datetime)


def test_update_message_requires_changes():
    service = _build_service()
    result = run(service.update_message("msg1", SupportMessageUpdateSchema()))
    assert result == 0

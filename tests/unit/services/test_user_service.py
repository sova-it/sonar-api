import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

import pytest
from data.user import UserSchema, UserUpdateSchema
from services.user_service import UserService


def _build_service() -> UserService:
    service = UserService.__new__(UserService)  # type: ignore[misc]
    service._db = AsyncMock()
    service.repo = AsyncMock()
    service.event_repo = AsyncMock()
    service.subevent_repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_user(**overrides):
    data = {
        "role": "volunteer",
        "first_name": "Test",
        "last_name": "User",
        "email": "user@example.com",
        "password_hash": "secret",
        "phone": "123",
        "pronouns": "they/them",
        "auth_type": "local",
    }
    data.update(overrides)
    return UserSchema(**data)


def test_create_user_generates_member_id(monkeypatch):
    service = _build_service()
    user = _example_user(created_at=None)

    async def fake_generate(role, db):
        return 42

    monkeypatch.setattr(
        "services.user_service.generate_unique_member_id", fake_generate
    )
    service.repo.insert_user.return_value = "new-user"

    result = run(service.create_user(user))

    assert result == "new-user"
    inserted = service.repo.insert_user.await_args.args[0]
    assert inserted["member_id"] == 42
    assert isinstance(inserted["created_at"], datetime)


def test_update_user_without_fields_returns_zero():
    service = _build_service()
    result = run(service.update_user("user1", UserUpdateSchema()))
    assert result == 0


def test_get_user_events_returns_empty_when_user_missing():
    service = _build_service()
    service.repo.get_user.return_value = None

    result = run(service.get_user_events("user1"))
    assert result == []


def test_get_user_events_returns_ordered_events():
    service = _build_service()
    service.repo.get_user.return_value = {
        "events": ["507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012"]
    }
    service.event_repo.find_by_ids.return_value = {
        "507f1f77bcf86cd799439011": {"_id": "507f1f77bcf86cd799439011", "title": "A"},
        "507f1f77bcf86cd799439012": {"_id": "507f1f77bcf86cd799439012", "title": "B"},
    }

    result = run(service.get_user_events("user1"))
    assert [event["title"] for event in result] == ["A", "B"]


def test_get_user_subevents_filters_projection():
    service = _build_service()
    service.repo.get_user.return_value = {"subevents": ["507f1f77bcf86cd799439013"]}
    service.subevent_repo.find_by_ids.return_value = {
        "507f1f77bcf86cd799439013": {"_id": "507f1f77bcf86cd799439013", "title": "Heat"}
    }

    result = run(service.get_user_subevents("user1"))
    assert result == [{"_id": "507f1f77bcf86cd799439013", "title": "Heat"}]

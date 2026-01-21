import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock

from data.notification import NotificationSchema, NotificationUpdateSchema
from services.notification_service import NotificationService


def _build_service() -> NotificationService:
    service = NotificationService.__new__(NotificationService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_notification(**overrides):
    data = {"user_id": "user-1", "message": "Hi there"}
    data.update(overrides)
    return NotificationSchema(**data)


def test_create_notification_sets_timestamp_when_missing():
    service = _build_service()
    notification = _example_notification(created_at=None)
    service.repo.insert_notification.return_value = "notif123"

    result = run(service.create_notification(notification))

    assert result == "notif123"
    inserted = service.repo.insert_notification.await_args.args[0]
    assert isinstance(inserted["created_at"], datetime)


def test_update_notification_returns_zero_with_no_changes():
    service = _build_service()
    updates = NotificationUpdateSchema()

    result = run(service.update_notification("notif1", updates))
    assert result == 0
    service.repo.update_notification.assert_not_called()


def test_delete_notification_delegates_to_repo():
    service = _build_service()
    service.repo.delete_notification.return_value = 1

    result = run(service.delete_notification("notif1"))

    assert result == 1
    service.repo.delete_notification.assert_awaited_once_with("notif1")

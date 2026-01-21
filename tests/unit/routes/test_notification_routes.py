from __future__ import annotations

from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_notification_service
from main import app


def _notification_payload():
    return {
        "user_id": str(ObjectId()),
        "message": "Test notification",
        "type": "info",
        "attachment_url": None,
        "is_read": False,
    }


def test_list_notifications_returns_payload(client):
    service = AsyncMock()
    service.list_notifications.return_value = [{"_id": "n1"}]
    app.dependency_overrides[get_notification_service] = lambda: service

    response = client.get("/notifications")

    assert response.status_code == 200
    assert response.json() == {"notifications": [{"_id": "n1"}]}


def test_create_notification_returns_message(client):
    service = AsyncMock()
    service.create_notification.return_value = "notif123"
    app.dependency_overrides[get_notification_service] = lambda: service

    response = client.post("/notifications", json=_notification_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Notification created",
        "notification_id": "notif123",
    }


def test_update_notification_invalid_id_returns_warning(client):
    service = AsyncMock()
    app.dependency_overrides[get_notification_service] = lambda: service

    response = client.put("/notifications/not-valid", json={"title": "Updated"})

    assert response.status_code == 200
    assert response.json() == {"warning": "Invalid notification ID"}
    service.update_notification.assert_not_called()


def test_delete_notification_invalid_id_returns_error(client):
    service = AsyncMock()
    app.dependency_overrides[get_notification_service] = lambda: service

    response = client.delete("/notifications/not-valid")

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid notification ID"}


def test_update_notification_not_found_returns_warning(client):
    notif_id = str(ObjectId())
    service = AsyncMock()
    service.update_notification.return_value = 0
    app.dependency_overrides[get_notification_service] = lambda: service

    response = client.put(f"/notifications/{notif_id}", json={"title": "Updated"})

    assert response.status_code == 200
    assert response.json() == {"warning": "No changes or notification not found"}

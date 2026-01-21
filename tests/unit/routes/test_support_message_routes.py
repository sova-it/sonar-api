from __future__ import annotations

from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_support_message_service
from main import app


def _message_payload():
    return {
        "sender_id": str(ObjectId()),
        "recipient_ids": [str(ObjectId())],
        "content": "Need assistance",
    }


def test_list_support_messages(client):
    service = AsyncMock()
    service.list_messages.return_value = [{"_id": "m1"}]
    app.dependency_overrides[get_support_message_service] = lambda: service

    response = client.get("/support_messages")

    assert response.status_code == 200
    assert response.json() == {"support_messages": [{"_id": "m1"}]}


def test_create_support_message_returns_id(client):
    service = AsyncMock()
    service.create_message.return_value = "msg123"
    app.dependency_overrides[get_support_message_service] = lambda: service

    response = client.post("/support_messages", json=_message_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Support message sent",
        "message_id": "msg123",
    }


def test_update_support_message_invalid_id_returns_warning(client):
    service = AsyncMock()
    app.dependency_overrides[get_support_message_service] = lambda: service

    response = client.put("/support_messages/not-valid", json={"content": "updated"})

    assert response.status_code == 200
    assert response.json() == {"warning": "Invalid message ID"}


def test_delete_support_message_invalid_id_returns_error(client):
    service = AsyncMock()
    app.dependency_overrides[get_support_message_service] = lambda: service

    response = client.delete("/support_messages/not-valid")

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid message ID"}

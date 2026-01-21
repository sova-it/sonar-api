from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_subevent_service
from main import app


def _subevent_payload():
    now = datetime.now(tz=timezone.utc).isoformat()
    return {
        "title": "100M Heat",
        "event_id": str(ObjectId()),
        "start_time": now,
        "end_time": now,
        "location": "Track",
    }


def test_list_subevents_returns_payload(client):
    service = AsyncMock()
    service.list_subevents.return_value = [{"_id": "s1"}]
    app.dependency_overrides[get_subevent_service] = lambda: service

    response = client.get("/subevents")

    assert response.status_code == 200
    assert response.json() == {"subevents": [{"_id": "s1"}]}


def test_create_subevent_returns_id(client):
    service = AsyncMock()
    service.create_subevent.return_value = "sub123"
    app.dependency_overrides[get_subevent_service] = lambda: service

    response = client.post("/subevents", json=_subevent_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Subevent inserted successfully",
        "subevent_id": "sub123",
    }


def test_update_subevent_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_subevent_service] = lambda: service

    response = client.put("/subevents/not-valid", json={"title": "Updated"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid subevent ID"


def test_delete_subevent_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_subevent_service] = lambda: service

    response = client.delete("/subevents/not-valid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid subevent ID"

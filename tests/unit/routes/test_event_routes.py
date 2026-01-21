from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_event_service
from main import app


def _event_payload() -> dict[str, str]:
    now = datetime.now(tz=timezone.utc)
    return {
        "title": "Opening Ceremony",
        "location": "Stadium",
        "start_time": now.isoformat(),
        "end_time": (now + timedelta(minutes=30)).isoformat(),
    }


def test_list_events_returns_payload(client):
    service = AsyncMock()
    service.list_events.return_value = [{"_id": "1"}]
    app.dependency_overrides[get_event_service] = lambda: service

    response = client.get("/events")

    assert response.status_code == 200
    assert response.json() == {"events": [{"_id": "1"}]}
    service.list_events.assert_awaited_once()


def test_create_event_returns_insert_id(client):
    service = AsyncMock()
    service.create_event.return_value = "event-123"
    app.dependency_overrides[get_event_service] = lambda: service

    response = client.post("/events", json=_event_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Event inserted successfully",
        "event_id": "event-123",
    }
    service.create_event.assert_awaited_once()


def test_update_event_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_event_service] = lambda: service

    response = client.put("/events/not-valid", json={})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid event ID"
    service.update_event.assert_not_called()


def test_update_event_not_found_returns_404(client):
    event_id = str(ObjectId())
    service = AsyncMock()
    service.update_event.return_value = 0
    app.dependency_overrides[get_event_service] = lambda: service

    response = client.put(f"/events/{event_id}", json={"title": "Updated"})

    assert response.status_code == 404
    assert (
        response.json()["detail"]
        == f"No changes made or event with ID {event_id} not found"
    )


def test_delete_event_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_event_service] = lambda: service

    response = client.delete("/events/not-valid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid event ID"
    service.delete_event.assert_not_called()


def test_get_event_participants_passes_filters(client):
    service = AsyncMock()
    payload = {"eventId": "abc", "items": [], "count": 0}
    service.get_event_participants.return_value = payload
    app.dependency_overrides[get_event_service] = lambda: service

    event_id = str(ObjectId())
    response = client.get(
        f"/events/{event_id}/participants",
        params={"status": "checked-in", "limit": 5, "search": "ann"},
        headers={"x-user-role": "Admin"},
    )

    assert response.status_code == 200
    assert response.json() == payload
    service.get_event_participants.assert_awaited_once_with(
        event_id, "checked-in", 5, "ann"
    )

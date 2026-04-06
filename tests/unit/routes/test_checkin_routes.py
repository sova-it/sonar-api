from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_checkin_service
from main import app


def _checkin_payload():
    now = datetime.now(tz=timezone.utc).isoformat()
    return {
        "type_id": "event",
        "event_id": str(ObjectId()),
        "subevent_id": None,
        "task_id": None,
        "user_id": str(ObjectId()),
        "qr_value": None,
        "checkin_time": now,
        "checkout_time": None,
        "method": "QR",
        "by": "tester",
        "meta": {},
        "updated_at": now,
    }


def test_list_checkins_returns_payload(client):
    service = AsyncMock()
    service.list_checkins.return_value = [{"_id": "1"}]
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.get("/checkins")

    assert response.status_code == 200
    assert response.json() == {"checkins": [{"_id": "1"}]}


def test_update_checkin_invalid_id_returns_warning(client):
    service = AsyncMock()
    app.dependency_overrides[get_checkin_service] = lambda: service

    payload = {
        "checkout_time": datetime.now(tz=timezone.utc).isoformat(),
        "by": "tester",
        "meta": None,
        "updated_at": datetime.now(tz=timezone.utc).isoformat(),
    }
    response = client.put("/checkins/not-valid", json=payload)

    assert response.status_code == 200
    assert response.json() == {"warning": "Invalid check-in ID"}
    service.update_checkin.assert_not_called()


def test_update_checkin_not_found_returns_warning(client):
    checkin_id = str(ObjectId())
    service = AsyncMock()
    service.update_checkin.return_value = 0
    app.dependency_overrides[get_checkin_service] = lambda: service

    payload = {
        "checkout_time": datetime.now(tz=timezone.utc).isoformat(),
        "by": "tester",
        "meta": None,
        "updated_at": datetime.now(tz=timezone.utc).isoformat(),
    }
    response = client.put(f"/checkins/{checkin_id}", json=payload)

    assert response.status_code == 200
    assert response.json() == {"warning": "No changes made or check-in not found"}


def test_delete_checkin_invalid_id_returns_error(client):
    service = AsyncMock()
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.delete("/checkins/not-valid")

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid check-in ID"}
    service.delete_checkin.assert_not_called()


def test_event_check_in_existing_returns_200(client):
    service = AsyncMock()
    service.check_in_event.return_value = {
        "created": False,
        "message": "Already checked in",
    }
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.post("/checkins/event", json=_checkin_payload())

    assert response.status_code == 200
    assert response.json() == {"message": "Already checked in"}


def test_event_check_in_new_returns_201(client):
    service = AsyncMock()
    service.check_in_event.return_value = {
        "created": True,
        "message": "Welcome",
        "checkin_id": "chk123",
    }
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.post("/checkins/event", json=_checkin_payload())

    assert response.status_code == 201
    assert response.json() == {"message": "Welcome", "checkin_id": "chk123"}


def test_event_check_in_accepts_qr_value_payload(client):
    service = AsyncMock()
    service.check_in_event.return_value = {
        "created": True,
        "message": "Welcome",
        "checkin_id": "chk123",
    }
    app.dependency_overrides[get_checkin_service] = lambda: service

    payload = _checkin_payload()
    payload["user_id"] = None
    payload["qr_value"] = "SOVA-123"

    response = client.post("/checkins/event", json=payload)

    assert response.status_code == 201
    forwarded_payload = service.check_in_event.await_args.args[0]
    assert forwarded_payload.user_id is None
    assert forwarded_payload.qr_value == "SOVA-123"


def test_subevent_check_in_existing_returns_200(client):
    service = AsyncMock()
    service.check_in_subevent.return_value = {
        "created": False,
        "message": "Already checked in",
    }
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.post("/checkins/subevent", json=_checkin_payload())

    assert response.status_code == 200
    assert response.json() == {"message": "Already checked in"}


def test_subevent_check_in_new_returns_201(client):
    service = AsyncMock()
    service.check_in_subevent.return_value = {
        "created": True,
        "message": "Recorded",
        "checkin_id": "chk456",
    }
    app.dependency_overrides[get_checkin_service] = lambda: service

    response = client.post("/checkins/subevent", json=_checkin_payload())

    assert response.status_code == 201
    assert response.json() == {"message": "Recorded", "checkin_id": "chk456"}

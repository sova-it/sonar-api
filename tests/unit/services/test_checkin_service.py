import asyncio
from datetime import datetime, timezone
from typing import Any
from unittest.mock import AsyncMock

import pytest
from data.checkin import CheckinSchema
from fastapi import HTTPException, status
from hypothesis import Verbosity, given, settings
from hypothesis import strategies as st
from services.checkin_service import CheckinService

identifier_strategy = st.text(min_size=1, max_size=20).filter(str.strip)
datetime_strategy = st.datetimes(
    min_value=datetime(2020, 1, 1),
    max_value=datetime(2030, 12, 31),
).map(lambda dt: dt.replace(tzinfo=timezone.utc))


def _build_payload(data: dict[str, Any]) -> CheckinSchema:
    return CheckinSchema(
        type_id=data["type_id"],
        event_id=data["event_id"],
        subevent_id=data["subevent_id"],
        task_id=data["task_id"],
        user_id=data.get("user_id"),
        qr_value=data.get("qr_value"),
        checkin_time=data["checkin_time"],
        checkout_time=None,
        method=data["method"],
        by=data["by"],
        meta=data["meta"],
        updated_at=None,
    )


def _build_service() -> CheckinService:
    service = CheckinService.__new__(CheckinService)  # type: ignore[misc]
    service.repo = AsyncMock()
    service.user_repo = AsyncMock()
    service.event_repo = AsyncMock()
    service.subevent_repo = AsyncMock()
    return service


@settings(max_examples=25, deadline=None, verbosity=Verbosity.normal, print_blob=True)
@given(
    user_id=identifier_strategy,
    event_id=identifier_strategy,
    task_id=st.one_of(st.none(), identifier_strategy),
    checkin_time=datetime_strategy,
    method=st.sampled_from(["QR", "manual"]),
    actor_id=identifier_strategy,
)
def test_check_in_event_success(
    user_id: str,
    event_id: str,
    task_id: str | None,
    checkin_time: datetime,
    method: str,
    actor_id: str,
) -> None:
    checkin_service = _build_service()
    payload = _build_payload(
        {
            "type_id": "event",
            "event_id": event_id,
            "subevent_id": None,
            "task_id": task_id,
            "user_id": user_id,
            "checkin_time": checkin_time,
            "method": method,
            "by": actor_id,
            "meta": {"note": "ok"},
        }
    )
    checkin_service.user_repo.get_user.return_value = {"_id": user_id}
    checkin_service.event_repo.get_event.return_value = {"_id": event_id}
    checkin_service.user_repo.is_user_registered_for_event.return_value = True
    checkin_service.user_repo.user_has_role.return_value = True
    checkin_service.repo.find_existing_event_checkin.return_value = None
    checkin_service.repo.insert_checkin.return_value = "new-checkin-id"

    result = asyncio.run(checkin_service.check_in_event(payload))

    assert result["created"] is True
    assert result["checkin_id"] == "new-checkin-id"
    checkin_service.repo.insert_checkin.assert_awaited_once()


def test_check_in_event_rejects_existing_entry() -> None:
    checkin_service = _build_service()
    payload = _build_payload(
        {
            "type_id": "event",
            "event_id": "event-1",
            "subevent_id": None,
            "task_id": None,
            "user_id": "user-1",
            "checkin_time": datetime.now(tz=timezone.utc),
            "method": "QR",
            "by": "actor-1",
            "meta": None,
        }
    )
    checkin_service.user_repo.get_user.return_value = {"_id": "user-1"}
    checkin_service.event_repo.get_event.return_value = {"_id": "event-1"}
    checkin_service.user_repo.is_user_registered_for_event.return_value = True
    checkin_service.user_repo.user_has_role.return_value = True
    checkin_service.repo.find_existing_event_checkin.return_value = {"_id": "existing"}

    result = asyncio.run(checkin_service.check_in_event(payload))

    assert result == {
        "created": False,
        "message": "User is already checked in for this event.",
    }
    checkin_service.repo.insert_checkin.assert_not_called()


def test_check_in_event_resolves_user_from_qr_value() -> None:
    checkin_service = _build_service()
    resolved_user_id = "507f1f77bcf86cd799439011"
    payload = _build_payload(
        {
            "type_id": "event",
            "event_id": "event-1",
            "subevent_id": None,
            "task_id": None,
            "user_id": None,
            "qr_value": "SOVA-123",
            "checkin_time": datetime.now(tz=timezone.utc),
            "method": "QR",
            "by": "actor-1",
            "meta": None,
        }
    )
    checkin_service.user_repo.get_user.return_value = {"_id": resolved_user_id}
    checkin_service.user_repo.get_user_by_linked_athlete_id.return_value = {
        "_id": resolved_user_id
    }
    checkin_service.event_repo.get_event.return_value = {"_id": "event-1"}
    checkin_service.user_repo.is_user_registered_for_event.return_value = True
    checkin_service.user_repo.user_has_role.return_value = True
    checkin_service.repo.find_existing_event_checkin.return_value = None
    checkin_service.repo.insert_checkin.return_value = "new-checkin-id"

    result = asyncio.run(checkin_service.check_in_event(payload))

    assert result["created"] is True
    checkin_service.user_repo.get_user_by_linked_athlete_id.assert_awaited_once_with(
        "SOVA-123"
    )
    inserted_doc = checkin_service.repo.insert_checkin.await_args.args[0]
    assert inserted_doc["user_id"] == resolved_user_id


def test_check_in_event_resolves_linked_athlete_id_from_user_id_field() -> None:
    checkin_service = _build_service()
    resolved_user_id = "507f1f77bcf86cd799439011"
    payload = _build_payload(
        {
            "type_id": "event",
            "event_id": "event-1",
            "subevent_id": None,
            "task_id": None,
            "user_id": "SOVA-123",
            "checkin_time": datetime.now(tz=timezone.utc),
            "method": "QR",
            "by": "actor-1",
            "meta": None,
        }
    )
    checkin_service.user_repo.get_user.side_effect = [None, {"_id": resolved_user_id}]
    checkin_service.user_repo.get_user_by_linked_athlete_id.return_value = {
        "_id": resolved_user_id
    }
    checkin_service.event_repo.get_event.return_value = {"_id": "event-1"}
    checkin_service.user_repo.is_user_registered_for_event.return_value = True
    checkin_service.user_repo.user_has_role.return_value = True
    checkin_service.repo.find_existing_event_checkin.return_value = None
    checkin_service.repo.insert_checkin.return_value = "new-checkin-id"

    result = asyncio.run(checkin_service.check_in_event(payload))

    assert result["created"] is True
    checkin_service.user_repo.get_user_by_linked_athlete_id.assert_awaited_once_with(
        "SOVA-123"
    )
    inserted_doc = checkin_service.repo.insert_checkin.await_args.args[0]
    assert inserted_doc["user_id"] == resolved_user_id


def test_check_in_event_raises_not_found_for_unknown_qr_value() -> None:
    checkin_service = _build_service()
    payload = _build_payload(
        {
            "type_id": "event",
            "event_id": "event-1",
            "subevent_id": None,
            "task_id": None,
            "user_id": None,
            "qr_value": "missing-athlete",
            "checkin_time": datetime.now(tz=timezone.utc),
            "method": "QR",
            "by": "actor-1",
            "meta": None,
        }
    )
    checkin_service.user_repo.get_user_by_linked_athlete_id.return_value = None

    async def _run():
        await checkin_service.check_in_event(payload)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(_run())

    assert exc.value.status_code == status.HTTP_404_NOT_FOUND
    assert exc.value.detail == "User was not found."


def test_check_in_subevent_requires_main_event_entry() -> None:
    checkin_service = _build_service()
    payload = _build_payload(
        {
            "type_id": "subevent",
            "event_id": "event-1",
            "subevent_id": "subevent-1",
            "task_id": None,
            "user_id": "user-1",
            "checkin_time": datetime.now(tz=timezone.utc),
            "method": "manual",
            "by": "actor-1",
            "meta": None,
        }
    )
    checkin_service.user_repo.get_user.return_value = {"_id": "user-1"}
    checkin_service.event_repo.get_event.return_value = {"_id": "event-1"}
    checkin_service.subevent_repo.get_subevent.return_value = {"_id": "subevent-1"}
    checkin_service.repo.find_main_event_checkin.return_value = None
    checkin_service.user_repo.user_has_role.return_value = True
    checkin_service.user_repo.is_user_registered_for_subevent.return_value = True

    async def _run():
        await checkin_service.check_in_subevent(payload)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(_run())

    assert exc.value.status_code == status.HTTP_403_FORBIDDEN
    assert "main event" in exc.value.detail.lower()

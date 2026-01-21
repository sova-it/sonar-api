from __future__ import annotations

import asyncio

import dependencies
import pytest


def test_get_db_returns_database(monkeypatch):
    fake_db = object()
    monkeypatch.setattr(dependencies, "database", fake_db)

    assert asyncio.run(dependencies.get_db()) is fake_db


@pytest.mark.parametrize(
    "factory_name, service_attr",
    [
        ("get_user_service", "UserService"),
        ("get_event_service", "EventService"),
        ("get_subevent_service", "SubeventService"),
        ("get_score_service", "ScoreService"),
        ("get_volunteer_task_service", "VolunteerTaskService"),
        ("get_volunteer_task_assignment_service", "VolunteerTaskAssignmentService"),
        ("get_checkin_service", "CheckinService"),
        ("get_support_message_service", "SupportMessageService"),
        ("get_notification_service", "NotificationService"),
        ("get_auth_service", "AuthService"),
    ],
)
def test_service_factories_instantiate_with_db(monkeypatch, factory_name, service_attr):
    fake_db = object()
    recorded_db = {}

    class FakeService:
        def __init__(self, db):
            recorded_db["value"] = db

    monkeypatch.setattr(dependencies, service_attr, FakeService)

    factory = getattr(dependencies, factory_name)
    result = factory(db=fake_db)

    assert isinstance(result, FakeService)
    assert recorded_db["value"] is fake_db

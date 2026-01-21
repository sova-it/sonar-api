from __future__ import annotations

from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_volunteer_task_service
from main import app


def _task_payload():
    return {
        "title": "Registration Desk",
        "description": "Assist participants",
        "assigned_to": [str(ObjectId())],
        "subevent_id": str(ObjectId()),
        "is_completed": False,
    }


def test_list_volunteer_tasks_returns_payload(client):
    service = AsyncMock()
    service.list_tasks.return_value = [{"_id": "task1"}]
    app.dependency_overrides[get_volunteer_task_service] = lambda: service

    response = client.get("/volunteer_tasks")

    assert response.status_code == 200
    assert response.json() == {"volunteer_tasks": [{"_id": "task1"}]}


def test_create_volunteer_task_returns_id(client):
    service = AsyncMock()
    service.create_task.return_value = "task123"
    app.dependency_overrides[get_volunteer_task_service] = lambda: service

    response = client.post("/volunteer_tasks", json=_task_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Volunteer task created",
        "task_id": "task123",
    }


def test_update_volunteer_task_invalid_id_returns_warning(client):
    service = AsyncMock()
    app.dependency_overrides[get_volunteer_task_service] = lambda: service

    response = client.put("/volunteer_tasks/not-valid", json={"title": "Closed"})

    assert response.status_code == 200
    assert response.json() == {"warning": "Invalid task ID"}


def test_delete_volunteer_task_invalid_id_returns_error(client):
    service = AsyncMock()
    app.dependency_overrides[get_volunteer_task_service] = lambda: service

    response = client.delete("/volunteer_tasks/not-valid")

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid task ID"}

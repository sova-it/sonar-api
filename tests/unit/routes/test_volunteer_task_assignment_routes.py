from __future__ import annotations

from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_volunteer_task_assignment_service
from main import app


def _assignment_payload():
    return {
        "volunteer_id": str(ObjectId()),
        "task_id": str(ObjectId()),
        "assigned_by": "coordinator",
        "is_confirmed": False,
    }


def test_list_assignments_returns_payload(client):
    service = AsyncMock()
    service.list_assignments.return_value = [{"_id": "assign1"}]
    app.dependency_overrides[get_volunteer_task_assignment_service] = lambda: service

    response = client.get("/volunteer_task_assignment")

    assert response.status_code == 200
    assert response.json() == {"assignments": [{"_id": "assign1"}]}


def test_create_assignment_returns_id(client):
    service = AsyncMock()
    service.create_assignment.return_value = "assign123"
    app.dependency_overrides[get_volunteer_task_assignment_service] = lambda: service

    response = client.post("/volunteer_task_assignment", json=_assignment_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Assignment created",
        "assignment_id": "assign123",
    }


def test_update_assignment_invalid_id_returns_warning(client):
    service = AsyncMock()
    app.dependency_overrides[get_volunteer_task_assignment_service] = lambda: service

    response = client.put(
        "/volunteer_task_assignment/not-valid", json={"is_confirmed": True}
    )

    assert response.status_code == 200
    assert response.json() == {"warning": "Invalid assignment ID"}


def test_delete_assignment_invalid_id_returns_error(client):
    service = AsyncMock()
    app.dependency_overrides[get_volunteer_task_assignment_service] = lambda: service

    response = client.delete("/volunteer_task_assignment/not-valid")

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid assignment ID"}

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_user_service
from main import app


def _sample_user_payload() -> dict[str, Any]:
    return {
        "role": "volunteer",
        "first_name": "Test",
        "last_name": "User",
        "email": "user@example.com",
        "password_hash": "hashed",
        "phone": "555-0000",
        "pronouns": "he/him",
        "auth_type": "local",
    }


def test_list_users_returns_payload(client):
    service = AsyncMock()
    service.list_users.return_value = [{"_id": "1"}]
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.get("/users")

    assert response.status_code == 200
    assert response.json() == {"users": [{"_id": "1"}]}
    service.list_users.assert_awaited_once()


def test_get_user_invalid_id_returns_400(client):
    service = AsyncMock()
    service.get_user.side_effect = Exception("invalid id")
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.get("/users/not-valid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid user ID"


def test_get_user_not_found_returns_404(client):
    service = AsyncMock()
    service.get_user.return_value = None
    app.dependency_overrides[get_user_service] = lambda: service

    user_id = str(ObjectId())
    response = client.get(f"/users/{user_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_get_user_success_returns_wrapper(client):
    user_id = str(ObjectId())
    service = AsyncMock()
    service.get_user.return_value = {"_id": user_id, "first_name": "T"}
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.get(f"/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {"user": {"_id": user_id, "first_name": "T"}}


def test_create_user_delegates_to_service(client):
    service = AsyncMock()
    service.create_user.return_value = "new-id"
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.post("/users", json=_sample_user_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "User inserted successfully",
        "user_id": "new-id",
    }
    service.create_user.assert_awaited_once()


def test_update_user_invalid_id_short_circuits(client):
    service = AsyncMock()
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.put("/users/not-valid", json={})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid user ID"
    service.update_user.assert_not_called()


def test_update_user_not_found_raises_404(client):
    user_id = str(ObjectId())
    service = AsyncMock()
    service.update_user.return_value = 0
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.put(f"/users/{user_id}", json={"first_name": "Changed"})

    assert response.status_code == 404
    assert (
        response.json()["detail"]
        == f"No changes made or user with ID {user_id} not found"
    )


def test_delete_user_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.delete("/users/not-valid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid user ID"
    service.delete_user.assert_not_called()

from __future__ import annotations

from unittest.mock import AsyncMock

from dependencies import get_auth_service
from main import app


def _login_payload():
    return {"email": "user@example.com", "password": "secret"}


def test_login_delegates_to_service(client):
    service = AsyncMock()
    service.login.return_value = {"token": "abc"}
    app.dependency_overrides[get_auth_service] = lambda: service

    response = client.post("/login", json=_login_payload())

    assert response.status_code == 200
    assert response.json() == {"token": "abc"}
    service.login.assert_awaited_once()

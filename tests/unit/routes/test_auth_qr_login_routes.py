from __future__ import annotations

from unittest.mock import AsyncMock

from dependencies import get_auth_service
from main import app


def test_qr_login_accepts_qr_value_payload(client):
    service = AsyncMock()
    service.qr_login.return_value = {"token": "abc"}
    app.dependency_overrides[get_auth_service] = lambda: service

    response = client.post("/auth/qr-login", json={"qr_value": "SOVA-123"})

    assert response.status_code == 200
    assert response.json() == {"token": "abc"}
    forwarded_payload = service.qr_login.await_args.args[0]
    assert forwarded_payload.qr_value == "SOVA-123"


def test_qr_login_accepts_linked_athlete_id_payload(client):
    service = AsyncMock()
    service.qr_login.return_value = {"token": "abc"}
    app.dependency_overrides[get_auth_service] = lambda: service

    response = client.post(
        "/auth/qr-login", json={"linked_athlete_id": "SOVA-123"}
    )

    assert response.status_code == 200
    assert response.json() == {"token": "abc"}
    forwarded_payload = service.qr_login.await_args.args[0]
    assert forwarded_payload.qr_value == "SOVA-123"
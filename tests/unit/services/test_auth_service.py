import asyncio
from unittest.mock import AsyncMock

import pytest
from data.auth import LoginSchema
from fastapi import HTTPException, status
from services.auth_service import AuthService


def _build_service() -> AuthService:
    service = AuthService.__new__(AuthService)  # type: ignore[misc]
    service.user_repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def test_login_requires_email_and_password():
    service = _build_service()
    payload = LoginSchema(email="", password="secret")

    with pytest.raises(HTTPException) as exc:
        run(service.login(payload))

    assert exc.value.status_code == status.HTTP_400_BAD_REQUEST


def test_login_invalid_credentials():
    service = _build_service()
    payload = LoginSchema(email="user@example.com", password="secret")
    service.user_repo.find_by_email.return_value = {"password_hash": "other"}

    with pytest.raises(HTTPException) as exc:
        run(service.login(payload))

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_success():
    service = _build_service()
    payload = LoginSchema(email="user@example.com", password="secret")
    service.user_repo.find_by_email.return_value = {
        "_id": "abc123",
        "password_hash": "secret",
        "role": "admin",
    }

    result = run(service.login(payload))

    assert result["user_id"] == "abc123"
    assert result["role"] == "admin"

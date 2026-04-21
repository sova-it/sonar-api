import asyncio
import sys
import types
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from data.auth import QRLoginSchema
from fastapi import HTTPException, status


passlib_module = types.ModuleType("passlib")
passlib_hash_module = types.ModuleType("passlib.hash")


class _StubBcrypt:
    @staticmethod
    def hash(value: str) -> str:
        return value


passlib_hash_module.bcrypt = _StubBcrypt
passlib_module.hash = passlib_hash_module
sys.modules.setdefault("passlib", passlib_module)
sys.modules.setdefault("passlib.hash", passlib_hash_module)

session_manager_module = types.ModuleType("repositories.session_manager_repository")


class _StubSessionManager:
    @staticmethod
    async def create_session(*args, **kwargs):
        return "session-token", datetime.utcnow() + timedelta(minutes=60)


session_manager_module.SessionManager = _StubSessionManager
sys.modules.setdefault(
    "repositories.session_manager_repository", session_manager_module
)

from services.auth_service import AuthService


def _build_service() -> AuthService:
    service = AuthService.__new__(AuthService)  # type: ignore[misc]
    service.user_repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def test_qr_login_accepts_direct_user_id_qr_value():
    service = _build_service()
    payload = QRLoginSchema(qr_value="507f1f77bcf86cd799439011")
    service.user_repo.get_user.return_value = {
        "_id": "507f1f77bcf86cd799439011",
        "email": "athlete@example.com",
        "name": "Athlete One",
        "role": "athlete",
        "created_at": "2026-04-15T12:00:00",
    }

    with patch("services.auth_service.SessionManager.create_session", new=AsyncMock(return_value=("session-token", datetime.utcnow() + timedelta(minutes=60)))):
        result = run(service.qr_login(payload, ip_address="127.0.0.1", user_agent="pytest"))

    assert result.session_token == "session-token"
    assert result.user.id == "507f1f77bcf86cd799439011"
    service.user_repo.get_user.assert_awaited_once_with("507f1f77bcf86cd799439011")
    service.user_repo.get_user_by_linked_athlete_id.assert_not_called()


def test_qr_login_falls_back_to_linked_athlete_id():
    service = _build_service()
    payload = QRLoginSchema(qr_value="SOVA-123")
    service.user_repo.get_user.return_value = None
    service.user_repo.get_user_by_linked_athlete_id.return_value = {
        "_id": "507f1f77bcf86cd799439011",
        "email": "athlete@example.com",
        "name": "Athlete One",
        "role": "athlete",
        "created_at": "2026-04-15T12:00:00",
    }

    with patch("services.auth_service.SessionManager.create_session", new=AsyncMock(return_value=("session-token", datetime.utcnow() + timedelta(minutes=60)))):
        result = run(service.qr_login(payload, ip_address="127.0.0.1", user_agent="pytest"))

    assert result.session_token == "session-token"
    assert result.user.id == "507f1f77bcf86cd799439011"
    service.user_repo.get_user.assert_awaited_once_with("SOVA-123")
    service.user_repo.get_user_by_linked_athlete_id.assert_awaited_once_with("SOVA-123")


def test_qr_login_rejects_unknown_qr_value():
    service = _build_service()
    payload = QRLoginSchema(qr_value="missing-athlete")
    service.user_repo.get_user.return_value = None
    service.user_repo.get_user_by_linked_athlete_id.return_value = None

    with pytest.raises(HTTPException) as exc:
        run(service.qr_login(payload))

    assert exc.value.status_code == status.HTTP_404_NOT_FOUND
    assert exc.value.detail == "User not found"


def test_qr_login_rejects_blank_qr_value():
    service = _build_service()
    payload = QRLoginSchema(qr_value="   ")

    with pytest.raises(HTTPException) as exc:
        run(service.qr_login(payload))

    assert exc.value.status_code == status.HTTP_404_NOT_FOUND
    assert exc.value.detail == "User not found"
    service.user_repo.get_user.assert_not_called()
    service.user_repo.get_user_by_linked_athlete_id.assert_not_called()
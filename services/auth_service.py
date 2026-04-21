from datetime import datetime
from fastapi import HTTPException, status
from passlib.hash import bcrypt
import secrets

from repositories.session_manager_repository import SessionManager
from data.auth import (
    LoginSchema,
    UserRegister,
    LoginResponse,
    MessageResponse,
    UserResponse
)
from repositories.base import DatabaseProtocol
from repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.user_repo = UserRepository(db)

    async def login(
        self, 
        payload: LoginSchema,
        ip_address: str = None,
        user_agent: str = None
    ) -> LoginResponse:
        """
        Authenticate user and create session
        """
        if not payload.email or not payload.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email and password are required",
            )

        # Find user by email
        user = await self.user_repo.find_by_email(payload.email)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        password_hash = user.get("password_hash")
        if not password_hash or not (payload.password == password_hash): 
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Get user_id
        user_id = user.get("_id")

        # Create session
        session_token, expires_at = await SessionManager.create_session(
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent
        )

        await self.user_repo.update_user(
            user_id=user_id,
            updates={"last_login": datetime.utcnow().isoformat()}
        )

        # Build response
        user_response = UserResponse(
            id=user_id,
            email=user.get("email"),
            name=user.get("name") or f"{user.get('first_name', '')} {user.get('last_name', '')}".strip(),
            role=user.get("role", "user"),
            created_at=user.get("created_at", datetime.utcnow().isoformat()) if isinstance(user.get("created_at"), str) else (user.get("created_at") or datetime.utcnow()).isoformat(),
            phone=user.get("phone", ""),
            pronouns=user.get("pronouns", "")
        )

        expires_in = int((expires_at - datetime.utcnow()).total_seconds())

        print(f"User logged in: {user['email']}")

        return LoginResponse(
            session_token=session_token,
            user=user_response,
            expires_in=expires_in
        )

    async def register(self, payload: UserRegister) -> MessageResponse:
        """
        Register new user
        """
        existing_user = await self.user_repo.find_by_email(payload.email)
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password
        password_hash = bcrypt.hash(payload.password)

        user_doc = {
            "email": payload.email,
            "password_hash": password_hash,
            "name": payload.name,
            "created_at": datetime.utcnow().isoformat(),
            "last_login": None,
            "role": "user",
            "events": [],  # Initialize empty arrays
            "subevents": []
        }

        # Save user 
        user_id = await self.user_repo.insert_user(user_doc)

        print(f"✅ Registered new user: {payload.email} (ID: {user_id})")

        return MessageResponse(
            message=f"User {payload.email} registered successfully"
        )

    async def logout(self, session_token: str) -> MessageResponse:
        """
        Logout user (delete session)
        """
        success = await SessionManager.delete_session(session_token)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found or already expired"
            )

        return MessageResponse(message="Logged out successfully")

    async def logout_all_devices(self, session_token: str) -> MessageResponse:
        """
        Logout from all devices
        """
        # Validate current session to get user
        user = await SessionManager.validate_session(session_token)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session"
            )

        # Delete all sessions for this user
        count = await SessionManager.delete_all_user_sessions(user["_id"])

        return MessageResponse(
            message=f"Logged out from {count} device(s)"
        )

    async def validate_session(self, session_token: str) -> dict:
        """
        Validate session and return user data
        
        Used by authentication dependency
        """
        user = await SessionManager.validate_session(session_token)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session",
                headers={"WWW-Authenticate": "Bearer"}
            )

        return user

    async def _get_user_from_qr_value(self, qr_value: str):
        identifier = qr_value.strip()
        if not identifier:
            return None

        user = await self.user_repo.get_user(identifier)
        if user:
            return user

        return await self.user_repo.get_user_by_linked_athlete_id(identifier)
    
    async def qr_login(self, data, ip_address=None, user_agent=None):
        user = await self._get_user_from_qr_value(data.qr_value)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        user_id = user.get("_id")

        session_token, expires_at = await SessionManager.create_session(
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent
        )

        user_response = UserResponse(
            id=user_id,
            email=user.get("email"),
            name=user.get("name") or f"{user.get('first_name', '')} {user.get('last_name', '')}".strip() or "User",
            role=user.get("role", "user"),
            created_at=(
                user.get("created_at").isoformat()
                if hasattr(user.get("created_at"), "isoformat")
                else str(user.get("created_at"))
            ),
            phone=user.get("phone", ""),
            pronouns=user.get("pronouns", "")
        )

        expires_in = int((expires_at - datetime.utcnow()).total_seconds())

        return LoginResponse(
            session_token=session_token,
            user=user_response,
            expires_in=expires_in
        )
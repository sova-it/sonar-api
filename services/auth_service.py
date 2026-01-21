from data.auth import LoginSchema
from repositories.base import DatabaseProtocol
from fastapi import HTTPException, status
from repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.user_repo = UserRepository(db)

    async def login(self, payload: LoginSchema):
        if not payload.email or not payload.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email and password are required",
            )

        user = await self.user_repo.find_by_email(payload.email)
        if not user or user.get("password_hash") != payload.password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )

        return {
            "message": "Login successful",
            "user_id": str(user["_id"]),
            "role": user["role"],
        }

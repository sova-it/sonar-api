from data.auth import LoginSchema
from dependencies import get_auth_service
from fastapi import APIRouter, Depends
from services.auth_service import AuthService

router = APIRouter()


@router.post("/login")
async def login_user(
    data: LoginSchema, service: AuthService = Depends(get_auth_service)
):
    """
    Authenticate a user by email and password.
    """
    return await service.login(data)

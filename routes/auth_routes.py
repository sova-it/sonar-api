from data.auth import LoginSchema, QRLoginSchema, UserRegister, LoginResponse, MessageResponse
from dependencies import get_auth_service
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentications"])
security = HTTPBearer()

##Add user register (?)

@router.post("/login", response_model=LoginResponse)
async def login_user(
    data: LoginSchema, 
    request: Request,
    service: AuthService = Depends(get_auth_service)
):
    """
    Authenticate a user by email and get session token.
    """
    return await service.login(
        data,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
        )
    
@router.post("/qr-login")
async def qr_login(
    data: QRLoginSchema,
    request: Request,
    service: AuthService = Depends(get_auth_service),
):
    return await service.qr_login(
        data,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )

@router.post("/logout", response_model=MessageResponse)
async def logout_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    service: AuthService = Depends(get_auth_service)
):
    """Logout from current device"""
    return await service.logout(credentials.credentials)

@router.post("/logout-all", response_model=MessageResponse)
async def logout_all_devices(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    service: AuthService = Depends(get_auth_service)
):
    """Logout from all devices"""
    return await service.logout_all_devices(credentials.credentials)

#Authentication dependency
async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        service: AuthService = Depends(get_auth_service)
) -> dict:
    """Validate session and get current user"""
    return await service.validate_session(credentials.credentials)


def require_roles(*roles: str):
    """Dependency factory that enforces role-based access control."""
    async def check(current_user: dict = Depends(get_current_user)):
        if current_user.get("role") not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return check

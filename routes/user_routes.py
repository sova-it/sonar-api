from bson import ObjectId
from data.user import UserSchema, UserUpdateSchema
from dependencies import get_user_service
from fastapi import APIRouter, Body, Depends, HTTPException
from routes.auth_routes import require_roles
from services.user_service import UserService
from utils.scrub import scrub_user

router = APIRouter(prefix="/users", tags=["users"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("")
async def list_users(
    service: UserService = Depends(get_user_service),
    current_user: dict = Depends(_admin_coordinator),
):
    users = await service.list_users()
    return {"users": [scrub_user(u, current_user.get("role", "")) for u in users]}


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    service: UserService = Depends(get_user_service),
    current_user: dict = Depends(_admin_coordinator),
):
    try:
        user = await service.get_user(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID")
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": scrub_user(user, current_user.get("role", ""))}


@router.post("", dependencies=[Depends(_admin)])
async def create_user(
    user: UserSchema, service: UserService = Depends(get_user_service)
):
    inserted_id = await service.create_user(user)
    return {"message": "User inserted successfully", "user_id": inserted_id}


@router.put("/{user_id}", dependencies=[Depends(_admin)])
async def update_user(
    user_id: str,
    updated_data: UserUpdateSchema = Body(...),
    service: UserService = Depends(get_user_service),
):
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")

    modified = await service.update_user(user_id, updated_data)
    if not modified:
        raise HTTPException(
            status_code=404,
            detail=f"No changes made or user with ID {user_id} not found",
        )
    return {"message": f"User {user_id} updated successfully"}


@router.delete("/{user_id}", dependencies=[Depends(_admin)])
async def delete_user(user_id: str, service: UserService = Depends(get_user_service)):
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")

    deleted = await service.delete_user(user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")
    return {"message": f"User {user_id} deleted successfully"}


@router.get("/{user_id}/events", dependencies=[Depends(_admin_coordinator)])
async def get_user_events(
    user_id: str, service: UserService = Depends(get_user_service)
):
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail=f"Invalid user ID: {user_id}")

    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")

    events = await service.get_user_events(user_id)
    return {"events": events}


@router.get("/{user_id}/subevents", dependencies=[Depends(_admin_coordinator)])
async def get_user_subevents(
    user_id: str, service: UserService = Depends(get_user_service)
):
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail=f"Invalid user ID: {user_id}")

    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")

    subevents = await service.get_user_subevents(user_id)
    return {"subevents": subevents}

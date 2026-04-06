from typing import Optional

from bson import ObjectId
from data.subevent import SubeventSchema, SubeventUpdateSchema
from dependencies import get_subevent_service
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from routes.auth_routes import get_current_user, require_roles
from services.subevent_service import SubeventService
from utils.scrub import scrub_participant

router = APIRouter(prefix="/subevents", tags=["subevents"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("")
async def list_subevents(service: SubeventService = Depends(get_subevent_service)):
    subevents = await service.list_subevents()
    return {"subevents": subevents}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_subevent(
    subevent: SubeventSchema,
    service: SubeventService = Depends(get_subevent_service),
):
    subevent_id = await service.create_subevent(subevent)
    return {"message": "Subevent inserted successfully", "subevent_id": subevent_id}


@router.put("/{subevent_id}", dependencies=[Depends(_admin_coordinator)])
async def update_subevent(
    subevent_id: str,
    updates: SubeventUpdateSchema,
    service: SubeventService = Depends(get_subevent_service),
):
    if not ObjectId.is_valid(subevent_id):
        raise HTTPException(status_code=400, detail="Invalid subevent ID")

    modified = await service.update_subevent(subevent_id, updates)
    if not modified:
        raise HTTPException(
            status_code=404,
            detail=f"No changes made or subevent with ID {subevent_id} not found",
        )
    return {"message": f"Subevent {subevent_id} updated successfully"}


@router.delete("/{subevent_id}", dependencies=[Depends(_admin)])
async def delete_subevent(
    subevent_id: str, service: SubeventService = Depends(get_subevent_service)
):
    if not ObjectId.is_valid(subevent_id):
        raise HTTPException(status_code=400, detail="Invalid subevent ID")

    deleted = await service.delete_subevent(subevent_id)
    if not deleted:
        raise HTTPException(
            status_code=404, detail=f"Subevent with ID {subevent_id} not found"
        )
    return {"message": f"Subevent {subevent_id} deleted successfully"}


@router.get("/{subevent_id}/participants")
async def get_subevent_participants(
    subevent_id: str,
    request: Request,
    status: Optional[str] = Query(None, pattern="^(registered|checked-in)$"),
    limit: Optional[int] = Query(None, gt=0),
    search: Optional[str] = Query(None),
    service: SubeventService = Depends(get_subevent_service),
    current_user: dict = Depends(get_current_user),
):
    result = await service.get_subevent_participants(subevent_id, status, limit, search)
    role = current_user.get("role", "")
    result["items"] = [scrub_participant(p, role) for p in result.get("items", [])]
    return result

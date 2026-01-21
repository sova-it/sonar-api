from typing import Optional

from bson import ObjectId
from data.subevent import SubeventSchema, SubeventUpdateSchema
from dependencies import get_subevent_service
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from services.subevent_service import SubeventService

router = APIRouter(prefix="/subevents", tags=["subevents"])


@router.get("")
async def list_subevents(service: SubeventService = Depends(get_subevent_service)):
    subevents = await service.list_subevents()
    return {"subevents": subevents}


@router.post("")
async def create_subevent(
    subevent: SubeventSchema,
    service: SubeventService = Depends(get_subevent_service),
):
    subevent_id = await service.create_subevent(subevent)
    return {"message": "Subevent inserted successfully", "subevent_id": subevent_id}


@router.put("/{subevent_id}")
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


@router.delete("/{subevent_id}")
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
):
    # requester_role = request.headers.get("x-user-role")
    # if requester_role not in ALLOWED_PARTICIPANT_ROLES:
    #     raise HTTPException(
    #         status_code=403,
    #         detail={
    #             "error": {
    #                 "code": "FORBIDDEN",
    #                 "message": "Insufficient permissions to view event participants",
    #             }
    #         },
    #     )

    return await service.get_subevent_participants(subevent_id, status, limit, search)

from typing import Optional

from bson import ObjectId
from data.event import EventSchema, EventUpdateSchema
from dependencies import get_event_service
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from routes.auth_routes import get_current_user, require_roles
from services.event_service import EventService
from utils.scrub import scrub_participant

router = APIRouter(prefix="/events", tags=["events"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("")
async def list_events(service: EventService = Depends(get_event_service)):
    events = await service.list_events()
    return {"events": events}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_event(
    event: EventSchema, service: EventService = Depends(get_event_service)
):
    event_id = await service.create_event(event)
    return {"message": "Event inserted successfully", "event_id": event_id}


@router.put("/{event_id}", dependencies=[Depends(_admin_coordinator)])
async def update_event(
    event_id: str,
    updates: EventUpdateSchema,
    service: EventService = Depends(get_event_service),
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    modified = await service.update_event(event_id, updates)
    if not modified:
        raise HTTPException(
            status_code=404,
            detail=f"No changes made or event with ID {event_id} not found",
        )
    return {"message": f"Event {event_id} updated successfully"}


@router.delete("/{event_id}", dependencies=[Depends(_admin)])
async def delete_event(
    event_id: str, service: EventService = Depends(get_event_service)
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event ID")

    deleted = await service.delete_event(event_id)
    if not deleted:
        raise HTTPException(
            status_code=404, detail=f"Event with ID {event_id} not found"
        )
    return {"message": f"Event {event_id} deleted successfully"}


@router.get("/{event_id}/participants")
async def get_event_participants(
    event_id: str,
    request: Request,
    status: Optional[str] = Query(None, pattern="^(registered|checked-in)$"),
    limit: Optional[int] = Query(None, gt=0),
    search: Optional[str] = Query(None),
    service: EventService = Depends(get_event_service),
    current_user: dict = Depends(get_current_user),
):
    result = await service.get_event_participants(event_id, status, limit, search)
    role = current_user.get("role", "")
    result["items"] = [scrub_participant(p, role) for p in result.get("items", [])]
    return result

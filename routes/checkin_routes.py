from bson import ObjectId
from data.checkin import AthleteCheckinSchema, CheckinSchema, CheckoutSchema
from dependencies import get_checkin_service
from fastapi import APIRouter, Depends, Header, status
from fastapi.responses import JSONResponse
from services.checkin_service import CheckinService
from typing import Optional

router = APIRouter()


@router.get("/checkins")
async def list_checkins(service: CheckinService = Depends(get_checkin_service)):
    checkins = await service.list_checkins()
    return {"checkins": checkins}


@router.post("/checkins", deprecated=True)
async def create_checkin(
    payload: CheckinSchema, service: CheckinService = Depends(get_checkin_service)
):
    checkin_id = await service.create_checkin(payload)
    return {"message": "Check-in recorded", "checkin_id": checkin_id}


@router.put("/checkins/{checkin_id}")
async def update_checkin(
    checkin_id: str,
    updates: CheckoutSchema,
    service: CheckinService = Depends(get_checkin_service),
):
    if not ObjectId.is_valid(checkin_id):
        return {"warning": "Invalid check-in ID"}

    modified = await service.update_checkin(checkin_id, updates)
    if modified:
        return {"message": f"Check-in {checkin_id} updated"}
    return {"warning": "No changes made or check-in not found"}


@router.delete("/checkins/{checkin_id}")
async def delete_checkin(
    checkin_id: str, service: CheckinService = Depends(get_checkin_service)
):
    if not ObjectId.is_valid(checkin_id):
        return {"error": "Invalid check-in ID"}

    deleted = await service.delete_checkin(checkin_id)
    if deleted:
        return {"message": f"Check-in {checkin_id} deleted"}
    return {"error": "Check-in not found"}


@router.post("/checkins/event")
async def event_check_in(
    payload: CheckinSchema, service: CheckinService = Depends(get_checkin_service)
):
    result = await service.check_in_event(payload)
    if not result.get("created"):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": result.get("message", "User already checked in.")},
        )

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "message": result.get("message", "Check-in recorded"),
            "checkin_id": result.get("checkin_id"),
        },
    )


@router.post("/checkins/subevent")
async def subevent_check_in(
    payload: CheckinSchema, service: CheckinService = Depends(get_checkin_service)
):
    result = await service.check_in_subevent(payload)
    if not result.get("created"):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": result.get("message", "User already checked in.")},
        )

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "message": result.get("message", "Check-in recorded"),
            "checkin_id": result.get("checkin_id"),
        },
    )


@router.post("/checkins/athlete/event")
async def athlete_event_check_in(
    payload: AthleteCheckinSchema,
    service: CheckinService = Depends(get_checkin_service),
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
):
    """
    Check in an athlete to an event using their bib QR code.
    
    Headers:
    - Idempotency-Key: Optional UUID to prevent duplicate check-ins
    - Authorization: Bearer token (TODO: implement auth)
    
    Returns:
    - 201 Created: New check-in created
    - 200 OK: Athlete already checked in (idempotent)
    - 400 Bad Request: Bib number mismatch
    - 403 Forbidden: Not an athlete, insufficient permissions, or event closed
    - 404 Not Found: Athlete or event not found
    - 409 Conflict: Athlete not registered for event
    """
    result = await service.athlete_check_in_event(payload, idempotency_key)
    
    # Determine status code based on whether it was created or already existed
    status_code = status.HTTP_201_CREATED if "has been created" in result["message"] else status.HTTP_200_OK
    
    return JSONResponse(
        status_code=status_code,
        content=result,
    )


@router.post("/checkins/athlete/subevent")
async def athlete_subevent_check_in(
    payload: AthleteCheckinSchema,
    service: CheckinService = Depends(get_checkin_service),
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
):
    """
    Check in an athlete to a subevent using their bib QR code.
    
    Headers:
    - Idempotency-Key: Optional UUID to prevent duplicate check-ins
    - Authorization: Bearer token (TODO: implement auth)
    
    Returns:
    - 201 Created: New check-in created
    - 200 OK: Athlete already checked in (idempotent)
    - 400 Bad Request: Bib number mismatch
    - 403 Forbidden: Not an athlete, insufficient permissions, or subevent closed
    - 404 Not Found: Athlete or subevent not found
    - 409 Conflict: Athlete not registered for subevent
    - 412 Precondition Failed: Athlete not checked in to main event
    """
    result = await service.athlete_check_in_subevent(payload, idempotency_key)
    
    # Determine status code based on whether it was created or already existed
    status_code = status.HTTP_201_CREATED if "has been created" in result["message"] else status.HTTP_200_OK
    
    return JSONResponse(
        status_code=status_code,
        content=result,
    )

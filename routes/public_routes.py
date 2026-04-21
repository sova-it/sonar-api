from fastapi import APIRouter, Depends
from services.event_service import EventService
from services.subevent_service import SubeventService
from dependencies import get_event_service, get_subevent_service

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/events-with-subevents")
async def get_events_with_subevents(
    event_service: EventService = Depends(get_event_service),
    subevent_service: SubeventService = Depends(get_subevent_service),
):
    events = await event_service.list_events()
    subevents = await subevent_service.list_subevents()

    # attach subevents to their parent event
    event_map = {str(e["_id"]): e for e in events}

    for e in event_map.values():
        e["subevents"] = []

    for sub in subevents:
        event_id = str(sub.get("event_id"))
        if event_id in event_map:
            event_map[event_id]["subevents"].append(sub)

    return {
        "events": list(event_map.values())
    }
from fastapi import APIRouter, Depends
from services.event_service import EventService
from services.subevent_service import SubeventService
from services.user_service import UserService
from dependencies import get_event_service, get_subevent_service, get_user_service
from utils.scrub import scrub_user
import math

def sanitize_user_data(user):
    """Sanitize user data by replacing NaN and Infinity values with None."""
    for key, value in user.items():
        if isinstance(value, float):
            if math.isnan(value) or math.isinf(value):
                user[key] = None
        elif isinstance(value, dict):
            sanitize_user_data(value)  # Recursively sanitize nested dictionaries
        elif isinstance(value, list):
            for i in range(len(value)):
                if isinstance(value[i], float) and (math.isnan(value[i]) or math.isinf(value[i])):
                    value[i] = None
                elif isinstance(value[i], dict):
                    sanitize_user_data(value[i])
    return user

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

@router.get("/users")
async def list_users(
    service: UserService = Depends(get_user_service),
):
    users = await service.list_users()
    sanitized_users = [sanitize_user_data(scrub_user(u, "")) for u in users]
    return {"users": sanitized_users}

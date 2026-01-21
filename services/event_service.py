from datetime import datetime
from typing import Any, Optional

from bson import ObjectId
from data.event import EventSchema, EventUpdateSchema
from repositories.base import DatabaseProtocol
from fastapi import HTTPException, status
from repositories.checkin_repository import CheckinRepository
from repositories.event_repository import EventRepository
from repositories.user_repository import UserRepository


class EventService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = EventRepository(db)
        self.user_repo = UserRepository(db)
        self.checkin_repo = CheckinRepository(db)

    async def list_events(self):
        return await self.repo.list_events()

    async def create_event(self, event: EventSchema):
        event_dict = event.dict()
        event_dict["created_at"] = event_dict.get("created_at") or datetime.utcnow()
        return await self.repo.insert_event(event_dict)

    async def update_event(self, event_id: str, updates: EventUpdateSchema):
        update_data = {k: v for k, v in updates.dict().items() if v is not None}
        if not update_data:
            return 0
        return await self.repo.update_event(event_id, update_data)

    async def delete_event(self, event_id: str):
        return await self.repo.delete_event(event_id)

    async def get_event_participants(
        self,
        event_id: str,
        status_filter: Optional[str],
        limit: Optional[int],
        search: Optional[str],
    ) -> dict[str, Any]:
        if not ObjectId.is_valid(event_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "NOT_FOUND", "message": "Event not found"}},
            )

        event = await self.repo.get_event(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "NOT_FOUND", "message": "Event not found"}},
            )

        users = await self.user_repo.find_users_by_event(event_id, search)
        if not users:
            return {"eventId": event_id, "count": 0, "items": []}

        user_ids = [user["_id"] for user in users]
        checkins_map = await self.checkin_repo.find_event_checkins_for_users(
            user_ids, event_id
        )

        participants: list[dict[str, Any]] = []
        for user in users:
            user_id = user["_id"]
            checkin = checkins_map.get(user_id)
            participant = {
                "memberId": user_id,
                "firstName": user.get("first_name", ""),
                "lastName": user.get("last_name", ""),
                "email": user.get("email", ""),
                "phone": user.get("phone", ""),
                "registeredAt": user.get("created_at"),
                "checkedInAt": checkin.get("checkin_time") if checkin else None,
                "status": "checked-in" if checkin else "registered",
                "role": user.get("role", ""),
            }

            if status_filter and participant["status"] != status_filter:
                continue

            participants.append(participant)
            if limit and len(participants) >= limit:
                break

        return {"eventId": event_id, "count": len(participants), "items": participants}

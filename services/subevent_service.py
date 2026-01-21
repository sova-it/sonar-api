from datetime import datetime
from typing import Any, Optional

from bson import ObjectId
from data.subevent import SubeventSchema, SubeventUpdateSchema
from repositories.base import DatabaseProtocol
from fastapi import HTTPException, status
from repositories.checkin_repository import CheckinRepository
from repositories.user_repository import UserRepository
from repositories.subevent_repository import SubeventRepository


class SubeventService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = SubeventRepository(db)
        self.user_repo = UserRepository(db)
        self.checkin_repo = CheckinRepository(db)

    async def list_subevents(self):
        return await self.repo.list_subevents()

    async def create_subevent(self, subevent: SubeventSchema):
        subevent_dict = subevent.dict()
        subevent_dict["created_at"] = (
            subevent_dict.get("created_at") or datetime.utcnow()
        )
        return await self.repo.insert_subevent(subevent_dict)

    async def update_subevent(self, subevent_id: str, updates: SubeventUpdateSchema):
        update_data = {k: v for k, v in updates.dict().items() if v is not None}
        if not update_data:
            return 0
        return await self.repo.update_subevent(subevent_id, update_data)

    async def delete_subevent(self, subevent_id: str):
        return await self.repo.delete_subevent(subevent_id)

    async def get_subevent_participants(
        self,
        subevent_id: str,
        status_filter: Optional[str],
        limit: Optional[int],
        search: Optional[str],
    ) -> dict[str, Any]:
        if not ObjectId.is_valid(subevent_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "NOT_FOUND", "message": "Subevent not found"}},
            )

        subevent = await self.repo.get_subevent(subevent_id)
        if not subevent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "NOT_FOUND", "message": "Subevent not found"}},
            )

        users = await self.user_repo.find_users_by_subevent(subevent_id, search)
        if not users:
            return {"subeventId": subevent_id, "count": 0, "items": []}

        user_ids = [user["_id"] for user in users]
        checkins_map = await self.checkin_repo.find_subevent_checkins_for_users(
            user_ids, subevent_id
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

        return {"subeventId": subevent_id, "count": len(participants), "items": participants}

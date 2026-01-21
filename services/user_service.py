from datetime import datetime
from typing import Any, Iterable

from bson import ObjectId
from data.user import UserSchema, UserUpdateSchema
from repositories.base import DatabaseProtocol
from repositories.event_repository import EventRepository
from repositories.subevent_repository import SubeventRepository
from repositories.user_repository import UserRepository
from utils.member_id import generate_unique_member_id


class UserService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._db = db
        self.repo = UserRepository(db)
        self.event_repo = EventRepository(db)
        self.subevent_repo = SubeventRepository(db)

    async def list_users(self):
        return await self.repo.list_users()

    async def get_user(self, user_id: str):
        return await self.repo.get_user(user_id)

    async def create_user(self, payload: UserSchema):
        doc = payload.dict()
        role = doc.get("role")
        if role is None:
            raise ValueError("User role is required to generate member_id")
        doc["created_at"] = doc.get("created_at") or datetime.utcnow()
        doc["member_id"] = await generate_unique_member_id(role, self._db)
        return await self.repo.insert_user(doc)

    async def update_user(self, user_id: str, updates: UserUpdateSchema):
        clean_updates = {k: v for k, v in updates.dict().items() if v is not None}
        if not clean_updates:
            return 0
        return await self.repo.update_user(user_id, clean_updates)

    async def delete_user(self, user_id: str):
        return await self.repo.delete_user(user_id)

    async def get_user_events(self, user_id: str) -> list[dict[str, Any]]:
        user = await self.repo.get_user(user_id)
        if not user:
            return []
        registered_events = user.get("events") or []
        order = self._collect_valid_ids(registered_events)
        if not order:
            return []
        events_map = await self.event_repo.find_by_ids(order)
        return [events_map[eid] for eid in self._to_str_ids(order) if eid in events_map]

    async def get_user_subevents(self, user_id: str) -> list[dict[str, Any]]:
        user = await self.repo.get_user(user_id)
        if not user:
            return []
        registered_subevents = user.get("subevents") or []
        order = self._collect_valid_ids(registered_subevents)
        if not order:
            return []
        projection = {
            "_id": 1,
            "title": 1,
            "event_id": 1,
            "start_time": 1,
            "end_time": 1,
        }
        subevents_map = await self.subevent_repo.find_by_ids(order, projection)
        return [
            subevents_map[eid]
            for eid in self._to_str_ids(order)
            if eid in subevents_map
        ]

    def _collect_valid_ids(self, ids: Iterable[Any]) -> list[Any]:
        valid: list[Any] = []
        for value in ids:
            if isinstance(value, ObjectId):
                valid.append(value)
            elif isinstance(value, str) and ObjectId.is_valid(value):
                valid.append(value)
        return valid

    def _to_str_ids(self, ids: Iterable[Any]) -> list[str]:
        return [str(value) if isinstance(value, ObjectId) else value for value in ids]

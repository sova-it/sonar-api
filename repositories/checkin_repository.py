from typing import Any, Dict, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class CheckinRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["checkins"]

    async def list_checkins(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_checkin(self, checkin: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(checkin)
        return str(result.inserted_id)

    async def update_checkin(self, checkin_id: str, updates: Mapping[str, Any]) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(checkin_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_checkin(self, checkin_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(checkin_id)})
        return result.deleted_count

    async def find_existing_event_checkin(
        self, user_id: str, event_id: str, checkin_time: Any
    ):
        return await self._collection.find_one(
            {
                "user_id": user_id,
                "event_id": event_id,
                "checkin_time": {"$lte": checkin_time},
            }
        )

    async def find_existing_subevent_checkin(
        self, user_id: str, subevent_id: str, checkin_time: Any
    ):
        return await self._collection.find_one(
            {
                "user_id": user_id,
                "subevent_id": subevent_id,
                "checkin_time": {"$lte": checkin_time},
            }
        )

    async def find_main_event_checkin(self, user_id: str, event_id: str):
        return await self._collection.find_one(
            {
                "user_id": user_id,
                "event_id": event_id,
            }
        )

    async def find_event_checkins_for_users(
        self, user_ids: Sequence[str], event_id: str
    ) -> Dict[str, Mapping[str, Any]]:
        if not user_ids:
            return {}

        cursor = self._collection.find(
            {"user_id": {"$in": list(user_ids)}, "event_id": event_id}
        )
        checkins: Dict[str, Mapping[str, Any]] = {}
        async for doc in cursor:
            checkins[doc["user_id"]] = doc
        return checkins

    async def find_athlete_checkin_by_idempotency_key(
        self, idempotency_key: str
    ) -> Mapping[str, Any] | None:
        """Find a check-in by idempotency key."""
        return await self._collection.find_one({"idempotency_key": idempotency_key})

    async def find_existing_athlete_event_checkin(
        self, athlete_id: str, event_id: str
    ) -> Mapping[str, Any] | None:
        """Find existing event check-in for an athlete."""
        return await self._collection.find_one(
            {"athlete_id": athlete_id, "event_id": event_id}
        )

    async def find_existing_athlete_subevent_checkin(
        self, athlete_id: str, subevent_id: str
    ) -> Mapping[str, Any] | None:
        """Find existing subevent check-in for an athlete."""
        return await self._collection.find_one(
            {"athlete_id": athlete_id, "subevent_id": subevent_id}
        )

    async def find_subevent_checkins_for_users(
        self, user_ids: Sequence[str], subevent_id: str
    ) -> Dict[str, Mapping[str, Any]]:
        if not user_ids:
            return {}

        cursor = self._collection.find(
            {"user_id": {"$in": list(user_ids)}, "subevent_id": subevent_id}
        )
        checkins: Dict[str, Mapping[str, Any]] = {}
        async for doc in cursor:
            checkins[doc["user_id"]] = doc
        return checkins

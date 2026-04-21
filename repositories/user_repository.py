import re
from typing import Any, Iterable, Mapping, Sequence
import math
from bson import ObjectId
from repositories.base import DatabaseProtocol


class UserRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["users"]
    
    def _sanitize(self,value: Any) -> Any:
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            return None
        if isinstance(value, dict):
            return {k: self._sanitize(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self._sanitize(v) for v in value]
        return value
   
    async def list_users(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [self._sanitize({**doc, "_id": str(doc["_id"])}) async for doc in cursor]

    async def get_user(self, user_id: str) -> Mapping[str, Any] | None:
        if not ObjectId.is_valid(user_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(user_id)})
        return {**doc, "_id": str(doc["_id"])} if doc else None

    async def insert_user(self, doc: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(doc)
        return str(result.inserted_id)

    async def update_user(self, user_id: str, updates: Mapping[str, Any]) -> int:
        if not ObjectId.is_valid(user_id):
            return 0
        result = await self._collection.update_one(
            {"_id": ObjectId(user_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_user(self, user_id: str) -> int:
        if not ObjectId.is_valid(user_id):
            return 0
        result = await self._collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count

    async def find_by_email(self, email: str) -> Mapping[str, Any] | None:
        user = await self._collection.find_one(
            {"email": {"$regex": f"^{email}$", "$options": "i"}}
        )
        if not user:
            return None
        user["_id"] = str(user["_id"])
        return user

    async def get_user_by_linked_athlete_id(
        self, linked_athlete_id: str
    ) -> Mapping[str, Any] | None:
        identifier = linked_athlete_id.strip()
        if not identifier:
            return None

        doc = await self._collection.find_one({"linked_athlete_id": identifier})
        return {**doc, "_id": str(doc["_id"])} if doc else None

    async def is_user_registered_for_event(self, user_id: str, event_id: str) -> bool:
        if not ObjectId.is_valid(user_id):
            return False

        values: list[Any] = [event_id]
        if ObjectId.is_valid(event_id):
            values.append(ObjectId(event_id))

        doc = await self._collection.find_one(
            {"_id": ObjectId(user_id), "events": {"$in": values}}
        )
        return doc is not None

    async def is_user_registered_for_subevent(
        self, user_id: str, subevent_id: str
    ) -> bool:
        if not ObjectId.is_valid(user_id):
            return False

        values: list[Any] = [subevent_id]
        if ObjectId.is_valid(subevent_id):
            values.append(ObjectId(subevent_id))

        doc = await self._collection.find_one(
            {"_id": ObjectId(user_id), "subevents": {"$in": values}}
        )
        return doc is not None

    async def user_has_role(self, user_id: str, roles: Iterable[str]) -> bool:
        if not ObjectId.is_valid(user_id):
            return False
        doc = await self._collection.find_one(
            {"_id": ObjectId(user_id), "role": {"$in": list(roles)}}
        )
        return doc is not None

    async def find_users_by_event(
        self, event_id: str, search: str | None = None
    ) -> list[Mapping[str, Any]]:
        query: dict[str, Any] = {"events": event_id}
        if search:
            search_regex = re.compile(re.escape(search), re.IGNORECASE)
            query["$or"] = [
                {"first_name": search_regex},
                {"last_name": search_regex},
                {"email": search_regex},
            ]

        cursor = self._collection.find(query)
        users: list[Mapping[str, Any]] = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            users.append(doc)
        return users

    async def get_user_by_bib_number(self, bib_number: str) -> Mapping[str, Any] | None:
        """Find a user by their bib number."""
        doc = await self._collection.find_one({"bib_number": bib_number})
        return {**doc, "_id": str(doc["_id"])} if doc else None

    async def verify_athlete_bib_match(self, athlete_id: str, bib_number: str) -> bool:
        """Verify that the athlete_id matches the bib_number."""
        if not ObjectId.is_valid(athlete_id):
            return False
        doc = await self._collection.find_one(
            {"_id": ObjectId(athlete_id), "bib_number": bib_number}
        )
        return doc is not None

    async def find_users_by_subevent(
        self, subevent_id: str, search: str | None = None
    ) -> list[Mapping[str, Any]]:
        query: dict[str, Any] = {"subevents": subevent_id}
        if search:
            search_regex = re.compile(re.escape(search), re.IGNORECASE)
            query["$or"] = [
                {"first_name": search_regex},
                {"last_name": search_regex},
                {"email": search_regex},
            ]

        cursor = self._collection.find(query)
        users: list[Mapping[str, Any]] = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            users.append(doc)
        return users

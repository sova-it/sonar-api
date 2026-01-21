from typing import Any, Dict, Iterable, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class EventRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["events"]

    async def list_events(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_event(self, event: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(event)
        return str(result.inserted_id)

    async def update_event(self, event_id: str, updates: Mapping[str, Any]) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(event_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_event(self, event_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(event_id)})
        return result.deleted_count

    async def get_event(self, event_id: str) -> Dict[str, Any] | None:
        if not ObjectId.is_valid(event_id):
            return None
        document = await self._collection.find_one({"_id": ObjectId(event_id)})
        if not document:
            return None
        document["_id"] = str(document["_id"])
        return document

    async def find_by_ids(
        self, event_ids: Iterable[str | ObjectId]
    ) -> Dict[str, Dict[str, Any]]:
        object_ids: list[ObjectId] = []
        for event_id in event_ids:
            if isinstance(event_id, ObjectId):
                object_ids.append(event_id)
            elif isinstance(event_id, str) and ObjectId.is_valid(event_id):
                object_ids.append(ObjectId(event_id))

        if not object_ids:
            return {}

        cursor = self._collection.find({"_id": {"$in": object_ids}})
        events: Dict[str, Dict[str, Any]] = {}
        async for doc in cursor:
            doc_id = str(doc["_id"])
            doc["_id"] = doc_id
            events[doc_id] = doc
        return events

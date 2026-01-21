from typing import Any, Dict, Iterable, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class SubeventRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["subevents"]

    async def list_subevents(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_subevent(self, subevent: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(subevent)
        return str(result.inserted_id)

    async def update_subevent(
        self, subevent_id: str, updates: Mapping[str, Any]
    ) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(subevent_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_subevent(self, subevent_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(subevent_id)})
        return result.deleted_count

    async def get_subevent(self, subevent_id: str) -> Dict[str, Any] | None:
        if not ObjectId.is_valid(subevent_id):
            return None
        document = await self._collection.find_one({"_id": ObjectId(subevent_id)})
        if not document:
            return None
        document["_id"] = str(document["_id"])
        return document

    async def find_by_ids(
        self,
        subevent_ids: Iterable[str | ObjectId],
        projection: Mapping[str, int] | None = None,
    ) -> Dict[str, Dict[str, Any]]:
        object_ids: list[ObjectId] = []
        for subevent_id in subevent_ids:
            if isinstance(subevent_id, ObjectId):
                object_ids.append(subevent_id)
            elif isinstance(subevent_id, str) and ObjectId.is_valid(subevent_id):
                object_ids.append(ObjectId(subevent_id))

        if not object_ids:
            return {}

        cursor = self._collection.find({"_id": {"$in": object_ids}}, projection)
        subevents: Dict[str, Dict[str, Any]] = {}
        async for doc in cursor:
            doc_id = str(doc["_id"])
            doc["_id"] = doc_id
            subevents[doc_id] = doc
        return subevents

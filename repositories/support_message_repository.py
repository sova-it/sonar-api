from typing import Any, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class SupportMessageRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["support_messages"]

    async def list_messages(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_message(self, message: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(message)
        return str(result.inserted_id)

    async def update_message(self, message_id: str, updates: Mapping[str, Any]) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(message_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_message(self, message_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(message_id)})
        return result.deleted_count

from typing import Any, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class NotificationRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["notifications"]

    async def list_notifications(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_notification(self, notification: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(notification)
        return str(result.inserted_id)

    async def update_notification(
        self, notification_id: str, updates: Mapping[str, Any]
    ) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(notification_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_notification(self, notification_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(notification_id)})
        return result.deleted_count

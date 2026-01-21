from typing import Any, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class VolunteerTaskRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["volunteer_tasks"]

    async def list_tasks(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_task(self, task: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(task)
        return str(result.inserted_id)

    async def update_task(self, task_id: str, updates: Mapping[str, Any]) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(task_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_task(self, task_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(task_id)})
        return result.deleted_count

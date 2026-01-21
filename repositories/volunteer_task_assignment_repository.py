from typing import Any, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class VolunteerTaskAssignmentRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["volunteer_task_assignment"]

    async def list_assignments(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_assignment(self, assignment: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(assignment)
        return str(result.inserted_id)

    async def update_assignment(
        self, assignment_id: str, updates: Mapping[str, Any]
    ) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(assignment_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_assignment(self, assignment_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(assignment_id)})
        return result.deleted_count

from typing import Any, Mapping, Sequence

from bson import ObjectId
from repositories.base import DatabaseProtocol


class ScoreRepository:
    def __init__(self, db: DatabaseProtocol) -> None:
        self._collection = db["scores"]

    async def list_scores(self) -> Sequence[Mapping[str, Any]]:
        cursor = self._collection.find()
        return [{**doc, "_id": str(doc["_id"])} async for doc in cursor]

    async def insert_score(self, score: Mapping[str, Any]) -> str:
        result = await self._collection.insert_one(score)
        return str(result.inserted_id)

    async def update_score(self, score_id: str, updates: Mapping[str, Any]) -> int:
        result = await self._collection.update_one(
            {"_id": ObjectId(score_id)}, {"$set": updates}
        )
        return result.modified_count

    async def delete_score(self, score_id: str) -> int:
        result = await self._collection.delete_one({"_id": ObjectId(score_id)})
        return result.deleted_count

    async def find_existing_athlete_score(
        self, athlete_id: str, subevent_id: str
    ) -> Mapping[str, Any] | None:
        """Find existing score for an athlete in a specific subevent."""
        return await self._collection.find_one(
            {"athlete_id": athlete_id, "subevent_id": subevent_id}
        )

    async def get_score_by_id(self, score_id: str) -> Mapping[str, Any] | None:
        """Get a score by its ID."""
        if not ObjectId.is_valid(score_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(score_id)})
        return {**doc, "_id": str(doc["_id"])} if doc else None

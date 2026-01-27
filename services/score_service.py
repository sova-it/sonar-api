from datetime import datetime
from typing import Any, Dict

from data.score import AthleteScoreEntrySchema, ScoreSchema, ScoreUpdateSchema
from fastapi import HTTPException, status
from repositories.base import DatabaseProtocol
from repositories.score_repository import ScoreRepository
from repositories.subevent_repository import SubeventRepository
from repositories.user_repository import UserRepository


class ScoreService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = ScoreRepository(db)
        self.user_repo = UserRepository(db)
        self.subevent_repo = SubeventRepository(db)

    async def list_scores(self):
        return await self.repo.list_scores()

    async def create_score(self, score: ScoreSchema):
        score_dict = score.dict()
        score_dict["recorded_at"] = score_dict.get("recorded_at") or datetime.utcnow()
        return await self.repo.insert_score(score_dict)

    async def update_score(self, score_id: str, updates: ScoreUpdateSchema):
        update_fields = {k: v for k, v in updates.dict().items() if v is not None}
        if not update_fields:
            return 0
        return await self.repo.update_score(score_id, update_fields)

    async def delete_score(self, score_id: str):
        return await self.repo.delete_score(score_id)

    async def enter_athlete_score(self, payload: AthleteScoreEntrySchema) -> Dict[str, Any]:
        
        # Validate athlete exists
        athlete = await self.user_repo.get_user(payload.athlete_id)
        if not athlete:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "ATHLETE_NOT_FOUND", "message": "Athlete not found."},
            )

        # Validate athlete role
        if athlete.get("role") != "athlete":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "NOT_AN_ATHLETE",
                    "message": "User is not an athlete.",
                },
            )

        # Validate subevent exists
        subevent = await self.subevent_repo.get_subevent(payload.subevent_id)
        if not subevent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "SUBEVENT_NOT_FOUND", "message": "Subevent not found."},
            )

        # Get event_id from subevent
        event_id = subevent.get("event_id")
        if not event_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"code": "INVALID_SUBEVENT", "message": "Subevent has no parent event."},
            )

        # Validate athlete is registered for subevent
        if not await self.user_repo.is_user_registered_for_subevent(
            payload.athlete_id, payload.subevent_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "NOT_REGISTERED",
                    "message": "Athlete is not registered for this subevent.",
                },
            )

        # Validate recorder exists and has permission
        recorder = await self.user_repo.get_user(payload.recorded_by)
        if not recorder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "RECORDER_NOT_FOUND", "message": "Score recorder not found."},
            )

        # Check if recorder has appropriate role
        allowed_roles = ["admin", "event_staff", "coordinator", "volunteer"]
        if recorder.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "INSUFFICIENT_PERMISSIONS",
                    "message": "User does not have permission to record scores.",
                },
            )

        # Check if score already exists for this athlete/subevent
        existing_score = await self.repo.find_existing_athlete_score(
            payload.athlete_id, payload.subevent_id
        )

        score_doc = {
            "athlete_id": payload.athlete_id,
            "subevent_id": payload.subevent_id,
            "event_id": event_id,
            "score": payload.score,
            "rank": payload.rank,
            "recorded_by": payload.recorded_by,
            "recorded_at": payload.recorded_at or datetime.utcnow(),
            "notes": payload.notes,
        }

        if existing_score:
            # Update existing score
            score_id = str(existing_score["_id"])
            await self.repo.update_score(score_id, score_doc)
            updated_score = await self.repo.get_score_by_id(score_id)
            return {
                "message": f"Score {score_id} has been updated.",
                "score_id": score_id,
                "athlete_id": payload.athlete_id,
                "subevent_id": payload.subevent_id,
                "score": payload.score,
                "rank": payload.rank,
                "recorded_at": score_doc["recorded_at"],
                "created": False,
            }
        else:
            # Create new score
            score_id = await self.repo.insert_score(score_doc)
            return {
                "message": f"Score {score_id} has been created.",
                "score_id": score_id,
                "athlete_id": payload.athlete_id,
                "subevent_id": payload.subevent_id,
                "score": payload.score,
                "rank": payload.rank,
                "recorded_at": score_doc["recorded_at"],
                "created": True,
            }

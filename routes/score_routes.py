from bson import ObjectId
from data.score import AthleteScoreEntrySchema, ScoreSchema, ScoreUpdateSchema
from dependencies import get_score_service
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import JSONResponse
from routes.auth_routes import require_roles
from services.score_service import ScoreService

router = APIRouter(prefix="/scores", tags=["scores"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")
_admin_coordinator_volunteer = require_roles("admin", "coordinator", "volunteer")


@router.get("", dependencies=[Depends(_admin_coordinator)])
async def list_scores(service: ScoreService = Depends(get_score_service)):
    scores = await service.list_scores()
    return {"scores": scores}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_score(
    score: ScoreSchema, service: ScoreService = Depends(get_score_service)
):
    score_id = await service.create_score(score)
    return {"message": "Score inserted successfully", "score_id": score_id}


@router.put("/{score_id}", dependencies=[Depends(_admin_coordinator)])
async def update_score(
    score_id: str,
    updates: ScoreUpdateSchema,
    service: ScoreService = Depends(get_score_service),
):
    if not ObjectId.is_valid(score_id):
        raise HTTPException(status_code=400, detail="Invalid score ID")

    modified = await service.update_score(score_id, updates)
    if not modified:
        raise HTTPException(
            status_code=404,
            detail=f"No changes made or score with ID {score_id} not found",
        )
    return {"message": f"Score {score_id} updated successfully"}


@router.delete("/{score_id}", dependencies=[Depends(_admin)])
async def delete_score(
    score_id: str, service: ScoreService = Depends(get_score_service)
):
    if not ObjectId.is_valid(score_id):
        raise HTTPException(status_code=400, detail="Invalid score ID")

    deleted = await service.delete_score(score_id)
    if not deleted:
        raise HTTPException(
            status_code=404, detail=f"Score with ID {score_id} not found"
        )
    return {"message": f"Score {score_id} deleted successfully"}


@router.post("/athlete", dependencies=[Depends(_admin_coordinator_volunteer)])
async def enter_athlete_score(
    response: Response,
    payload: AthleteScoreEntrySchema,
    service: ScoreService = Depends(get_score_service),
):
    result = await service.enter_athlete_score(payload)
    status_code = status.HTTP_201_CREATED if result.get("created") else status.HTTP_200_OK
    response.status_code = status_code
    return result

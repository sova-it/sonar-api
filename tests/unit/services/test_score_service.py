import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

from data.score import ScoreSchema, ScoreUpdateSchema
from services.score_service import ScoreService


def _build_service() -> ScoreService:
    service = ScoreService.__new__(ScoreService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_score(**overrides):
    data = {
        "athlete_id": "athlete-1",
        "subevent_id": "sub-1",
        "event_id": "event-1",
        "score": "10",
        "rank": "1",
        "recorded_by": "coach-1",
    }
    data.update(overrides)
    return ScoreSchema(**data)


def test_create_score_sets_recorded_at():
    service = _build_service()
    score = _example_score(recorded_at=None)
    service.repo.insert_score.return_value = "score123"

    result = run(service.create_score(score))

    assert result == "score123"
    inserted = service.repo.insert_score.await_args.args[0]
    assert isinstance(inserted["recorded_at"], datetime)


def test_update_score_requires_changes():
    service = _build_service()
    result = run(service.update_score("score1", ScoreUpdateSchema()))
    assert result == 0
    service.repo.update_score.assert_not_called()


def test_delete_score_delegates():
    service = _build_service()
    service.repo.delete_score.return_value = 1

    result = run(service.delete_score("score1"))
    assert result == 1

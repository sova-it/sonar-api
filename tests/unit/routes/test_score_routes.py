from __future__ import annotations

from unittest.mock import AsyncMock

from bson import ObjectId
from dependencies import get_score_service
from main import app


def _score_payload():
    return {
        "athlete_id": str(ObjectId()),
        "subevent_id": str(ObjectId()),
        "event_id": str(ObjectId()),
        "score": "100",
        "rank": "1",
        "recorded_by": "judge",
    }


def test_list_scores_returns_payload(client):
    service = AsyncMock()
    service.list_scores.return_value = [{"_id": "score1"}]
    app.dependency_overrides[get_score_service] = lambda: service

    response = client.get("/scores")

    assert response.status_code == 200
    assert response.json() == {"scores": [{"_id": "score1"}]}


def test_create_score_returns_id(client):
    service = AsyncMock()
    service.create_score.return_value = "score123"
    app.dependency_overrides[get_score_service] = lambda: service

    response = client.post("/scores", json=_score_payload())

    assert response.status_code == 200
    assert response.json() == {
        "message": "Score inserted successfully",
        "score_id": "score123",
    }


def test_update_score_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_score_service] = lambda: service

    response = client.put("/scores/not-valid", json={"score": "101"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid score ID"


def test_delete_score_invalid_id_returns_400(client):
    service = AsyncMock()
    app.dependency_overrides[get_score_service] = lambda: service

    response = client.delete("/scores/not-valid")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid score ID"

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ScoreSchema(BaseModel):
    athlete_id: str
    subevent_id: str
    event_id: str
    score: str
    rank: str
    recorded_by: str
    recorded_at: Optional[datetime] = None


class ScoreUpdateSchema(BaseModel):
    athlete_id: Optional[str] = None
    subevent_id: Optional[str] = None
    event_id: Optional[str] = None
    score: Optional[str] = None
    rank: Optional[str] = None
    recorded_by: Optional[str] = None
    recorded_at: Optional[datetime] = None


class AthleteScoreEntrySchema(BaseModel):
    """Schema for entering athlete scores and ranks."""
    athlete_id: str = Field(..., description="Athlete's user ID")
    subevent_id: str = Field(..., description="Subevent ID where score was achieved")
    score: str = Field(..., description="Athlete's score (numeric or time format)")
    rank: Optional[str] = Field(None, description="Athlete's rank/placement (e.g., '1', '2', 'Gold')")
    recorded_by: str = Field(..., description="User ID of coordinator/staff recording the score")
    notes: Optional[str] = Field(None, description="Optional notes about the score")
    recorded_at: Optional[datetime] = Field(None, description="Timestamp when score was recorded")

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class SubeventSchema(BaseModel):
    title: str
    description: str | None = None
    event_id: str
    start_time: datetime
    end_time: datetime
    location: str | None = None
    volunteer_ids: list[str] = Field(default_factory=list)
    scores: list[dict[str, object]] = Field(default_factory=list)
    qr_code_url: str | None = None
    created_at: datetime | None = None


class SubeventUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_id: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    volunteer_ids: Optional[list[str]] = None
    scores: Optional[list[dict[str, object]]] = None
    qr_code_url: Optional[str] = None
    created_at: Optional[datetime] = None

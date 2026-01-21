from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class EventSchema(BaseModel):
    title: str
    location: str
    start_time: datetime
    end_time: datetime
    description: Optional[str] = None
    subevents: Optional[List[str]] = []
    coordinator_id: Optional[str] = None
    qr_code_url: Optional[str] = None
    tasks: Optional[List[str]] = []
    created_at: Optional[datetime] = None
    participants: Optional[int] = 0


class EventUpdateSchema(BaseModel):
    title: Optional[str] = None
    location: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    description: Optional[str] = None
    subevents: Optional[List[str]] = None
    coordinator_id: Optional[str] = None
    qr_code_url: Optional[str] = None
    tasks: Optional[List[str]] = None
    created_at: Optional[datetime] = None
    participants: Optional[int] = None

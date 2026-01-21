from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class VolunteerTaskSchema(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_to: Optional[List[str]] = []
    subevent_id: Optional[str] = None
    is_completed: Optional[bool] = False
    created_at: Optional[datetime] = None


class VolunteerTaskUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assigned_to: Optional[List[str]] = None
    subevent_id: Optional[str] = None
    is_completed: Optional[bool] = None
    created_at: Optional[datetime] = None

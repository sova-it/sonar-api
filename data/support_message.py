from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class SupportMessageSchema(BaseModel):
    thread_id: Optional[str] = None
    sender_id: str
    recipient_ids: List[str]
    content: str
    timestamp: Optional[datetime] = None
    form_type: Optional[str] = Field(
        default="feedback",
        description="Type of message (feedback, inquiry, complaint, chat)",
    )


class SupportMessageUpdateSchema(BaseModel):
    thread_id: Optional[str] = None
    sender_id: Optional[str] = None
    recipient_ids: Optional[List[str]] = None
    content: Optional[str] = None
    timestamp: Optional[datetime] = None
    form_type: Optional[str] = None

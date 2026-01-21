from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationSchema(BaseModel):
    user_id: str
    message: str
    type: Optional[str] = None
    attachment_url: Optional[str] = None
    created_at: Optional[datetime] = None
    is_read: bool = False


class NotificationUpdateSchema(BaseModel):
    user_id: Optional[str] = None
    message: Optional[str] = None
    type: Optional[str] = None
    attachment_url: Optional[str] = None
    created_at: Optional[datetime] = None
    is_read: Optional[bool] = None

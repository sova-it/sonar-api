from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, model_validator


class CheckinSchema(BaseModel):
    type_id: Literal["event", "subevent"]
    event_id: str
    subevent_id: Optional[str]
    task_id: Optional[str]
    user_id: Optional[str] = None
    qr_value: Optional[str] = None
    checkin_time: datetime
    checkout_time: Optional[datetime]
    method: Literal["QR", "manual"]
    by: str
    meta: Optional[dict[str, Any]]
    updated_at: Optional[datetime]

    @model_validator(mode="after")
    def validate_user_identifier(self) -> "CheckinSchema":
        if self.user_id or self.qr_value:
            return self

        raise ValueError("Either user_id or qr_value is required.")


class CheckoutSchema(BaseModel):
    checkout_time: datetime
    by: Optional[str]
    meta: Optional[dict[str, Any]]
    updated_at: datetime


class AthleteCheckinSchema(BaseModel):
    athlete_id: str
    bib_number: str
    event_id: Optional[str] = None
    subevent_id: Optional[str] = None
    checkin_time: Optional[datetime] = None
    checkout_time: Optional[datetime] = None
    method: Literal["qr", "manual"] = "qr"
    checked_in_by: str
    created_at: Optional[datetime] = None

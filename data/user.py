from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class UserSchema(BaseModel):
    role: str = Field(
        ..., description="User role (admin, volunteer, athlete, guardian, etc.)"
    )
    first_name: str
    last_name: str
    email: EmailStr
    password_hash: str
    phone: str
    profile_picture: Optional[str] = None
    pronouns: Literal["she/her", "he/him", "they/them", "she/they", "he/they"]
    linked_athlete_id: Optional[str] = None
    guardian_id: Optional[str] = None
    guardian_name: Optional[str] = None
    dob: Optional[str] = None
    medical_info: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    events: Optional[List[str]] = []
    subevents: Optional[List[str]] = []
    tasks: Optional[List[str]] = []
    qr_code: Optional[str] = None
    auth_type: str = Field(..., description="Authentication method: local or SSO")
    created_at: Optional[datetime] = None
    mailing_city: Optional[str] = None
    volunteer_notes: Optional[str] = None
    volunteer_organization: Optional[str] = None


class UserUpdateSchema(BaseModel):
    role: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password_hash: Optional[str] = None
    phone: Optional[str] = None
    profile_picture: Optional[str] = None
    pronouns: Optional[str] = None
    linked_athlete_id: Optional[str] = None
    guardian_id: Optional[str] = None
    guardian_name: Optional[str] = None
    dob: Optional[str] = None
    medical_info: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    events: Optional[List[str]] = None
    subevents: Optional[List[str]] = None
    tasks: Optional[List[str]] = None
    qr_code: Optional[str] = None
    auth_type: Optional[str] = None
    created_at: Optional[datetime] = None
    mailing_city: Optional[str] = None
    volunteer_notes: Optional[str] = None
    volunteer_organization: Optional[str] = None

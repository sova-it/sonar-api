from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import Optional


class LoginSchema(BaseModel):
    email: str
    password: str

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length= 8)
    name: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    created_at: str
    phone: str = ""
    pronouns: str = ""

class LoginResponse(BaseModel):
    session_token: str
    user: UserResponse
    expires_in: int

class MessageResponse(BaseModel):
    message: str

#internal use 
class SessionDB(BaseModel):
    """Session document structure is CosmoDB"""
    id: str
    user_id: str
    session_token: str
    created_at: str
    expires_at: str
    ttl: int
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class QRLoginSchema(BaseModel):
    qr_value: str

    @model_validator(mode="before")
    @classmethod
    def normalize_qr_value(cls, data):
        if isinstance(data, dict) and "qr_value" not in data:
            linked_athlete_id = data.get("linked_athlete_id")
            if linked_athlete_id is not None:
                return {**data, "qr_value": linked_athlete_id}
        return data
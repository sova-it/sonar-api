from pydantic import BaseModel, EmailStr, Field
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

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal
from datetime import datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=72)
    full_name: Optional[str] = Field(default=None, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    role: Literal["user", "company"] = "user"
    company_name: Optional[str] = Field(default=None, max_length=200)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    company_id: Optional[int] = None
    is_active: bool
    is_verified: bool
    trust_score: float
    created_at: datetime

    class Config:
        from_attributes = True

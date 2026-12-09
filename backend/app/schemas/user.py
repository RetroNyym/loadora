from pydantic import BaseModel
from typing import Optional

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class UserProfile(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_verified: bool
    trust_score: float
    avatar_url: Optional[str] = None
    company_id: Optional[int] = None

    class Config:
        from_attributes = True

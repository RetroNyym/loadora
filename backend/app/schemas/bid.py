from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BidCreate(BaseModel):
    load_id: int
    vehicle_id: Optional[int] = None
    offered_price: float
    message: Optional[str] = None
    estimated_days: Optional[int] = None

class BidResponse(BaseModel):
    id: int
    load_id: int
    user_id: int
    vehicle_id: Optional[int] = None
    offered_price: float
    message: Optional[str] = None
    estimated_days: Optional[int] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

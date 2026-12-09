from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.vehicle import PublicVehicleResponse

class LoadCreate(BaseModel):
    title: str
    description: Optional[str] = None
    from_city: str
    from_district: Optional[str] = None
    to_city: str
    to_district: Optional[str] = None
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    from_lat: Optional[float] = None
    from_lng: Optional[float] = None
    to_lat: Optional[float] = None
    to_lng: Optional[float] = None
    load_type: Optional[str] = None
    weight: Optional[float] = None
    volume: Optional[float] = None
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    vehicle_type: Optional[str] = None
    price: Optional[float] = None
    price_type: str = "fixed"
    loading_date: datetime
    delivery_date: Optional[datetime] = None
    is_return_load: bool = False
    is_urgent: bool = False

class LoadUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    from_city: Optional[str] = None
    from_district: Optional[str] = None
    to_city: Optional[str] = None
    to_district: Optional[str] = None
    load_type: Optional[str] = None
    weight: Optional[float] = None
    vehicle_type: Optional[str] = None
    price: Optional[float] = None
    loading_date: Optional[datetime] = None
    delivery_date: Optional[datetime] = None
    status: Optional[str] = None
    is_return_load: Optional[bool] = None
    is_urgent: Optional[bool] = None

class LoadSearch(BaseModel):
    from_city: Optional[str] = None
    from_district: Optional[str] = None
    to_city: Optional[str] = None
    to_district: Optional[str] = None
    load_type: Optional[str] = None
    vehicle_type: Optional[str] = None
    min_weight: Optional[float] = None
    max_weight: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    status: Optional[str] = "active"
    is_return_load: Optional[bool] = None
    page: int = 1
    page_size: int = 20

class LoadResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    from_city: str
    from_district: Optional[str] = None
    to_city: str
    to_district: Optional[str] = None
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    load_type: Optional[str] = None
    weight: Optional[float] = None
    volume: Optional[float] = None
    vehicle_type: Optional[str] = None
    price: Optional[float] = None
    price_type: str
    loading_date: datetime
    delivery_date: Optional[datetime] = None
    status: str
    is_return_load: bool
    is_urgent: bool
    is_sponsored: bool
    distance_km: Optional[float] = None
    estimated_duration: Optional[str] = None
    view_count: int
    favorite_count: int
    user_id: int
    source: str
    created_at: datetime

    class Config:
        from_attributes = True


class LoadRecommendations(BaseModel):
    vehicles: list[PublicVehicleResponse]
    return_loads: list[LoadResponse]

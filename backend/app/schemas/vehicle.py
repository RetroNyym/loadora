from pydantic import BaseModel, Field
from app.models.vehicle import VehicleStatus
from typing import Optional
from datetime import datetime

class VehicleCreate(BaseModel):
    plate: str = Field(min_length=1, max_length=20, pattern=r".*\S.*")
    vehicle_type: str = Field(min_length=1, max_length=50, pattern=r".*\S.*")
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    capacity_ton: Optional[float] = Field(default=None, gt=0, allow_inf_nan=False)
    capacity_m3: Optional[float] = None
    length_m: Optional[float] = None
    width_m: Optional[float] = None
    height_m: Optional[float] = None
    current_city: Optional[str] = None
    current_district: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    has_refrigeration: bool = False
    has_adr: bool = False
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    description: Optional[str] = None
    price_per_km: Optional[float] = None
    min_price: Optional[float] = None
    is_available_for_return: bool = True

class VehicleUpdate(BaseModel):
    plate: Optional[str] = None
    vehicle_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    capacity_ton: Optional[float] = Field(default=None, gt=0, allow_inf_nan=False)
    current_city: Optional[str] = None
    current_district: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    status: VehicleStatus = Field(default=VehicleStatus.available)
    has_refrigeration: Optional[bool] = None
    has_adr: Optional[bool] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    price_per_km: Optional[float] = None
    min_price: Optional[float] = None
    is_available_for_return: Optional[bool] = None

class PublicVehicleResponse(BaseModel):
    id: int
    vehicle_type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    capacity_ton: Optional[float] = None
    capacity_m3: Optional[float] = None
    current_city: Optional[str] = None
    current_district: Optional[str] = None
    status: str
    has_refrigeration: bool
    has_adr: bool
    price_per_km: Optional[float] = None
    min_price: Optional[float] = None
    is_available_for_return: bool
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VehicleResponse(PublicVehicleResponse):
    plate: str
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None

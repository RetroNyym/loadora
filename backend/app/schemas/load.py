from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Annotated, Optional
from datetime import datetime
from zoneinfo import ZoneInfo
from app.models.load import LoadStatus
from app.schemas.vehicle import PublicVehicleResponse

Title = Annotated[str, Field(min_length=1, max_length=200, pattern=r".*\S.*")]
City = Annotated[str, Field(min_length=1, max_length=100, pattern=r".*\S.*")]
PositiveAmount = Annotated[float, Field(gt=0, allow_inf_nan=False)]
NonnegativeAmount = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class LoadDates(BaseModel):
    @field_validator("loading_date", "delivery_date", check_fields=False)
    @classmethod
    def local_date(cls, value: Optional[datetime]) -> Optional[datetime]:
        if value is not None and value.tzinfo is not None:
            return value.astimezone(ZoneInfo("Europe/Istanbul")).replace(tzinfo=None)
        return value


class LoadCreate(LoadDates):
    title: Title
    description: Optional[str] = None
    from_city: City
    from_district: Optional[str] = None
    to_city: City
    to_district: Optional[str] = None
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    from_lat: Optional[float] = None
    from_lng: Optional[float] = None
    to_lat: Optional[float] = None
    to_lng: Optional[float] = None
    load_type: Optional[str] = None
    weight: Optional[PositiveAmount] = None
    volume: Optional[float] = None
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    vehicle_type: Optional[str] = None
    price: Optional[NonnegativeAmount] = None
    price_type: str = "fixed"
    loading_date: datetime
    delivery_date: Optional[datetime] = None
    is_return_load: bool = False
    is_urgent: bool = False

    @model_validator(mode="after")
    def verify_delivery_date(self):
        if self.delivery_date is not None and self.delivery_date < self.loading_date:
            raise ValueError("Teslim tarihi yükleme tarihinden önce olamaz")
        return self


class LoadUpdate(LoadDates):
    title: Optional[Title] = None
    description: Optional[str] = None
    from_city: Optional[City] = None
    from_district: Optional[str] = None
    to_city: Optional[City] = None
    to_district: Optional[str] = None
    load_type: Optional[str] = None
    weight: Optional[PositiveAmount] = None
    vehicle_type: Optional[str] = None
    price: Optional[NonnegativeAmount] = None
    loading_date: Optional[datetime] = None
    delivery_date: Optional[datetime] = None
    status: Optional[LoadStatus] = None
    is_return_load: Optional[bool] = None
    is_urgent: Optional[bool] = None

    @model_validator(mode="after")
    def required_fields_cannot_be_cleared(self):
        for name in ("title", "from_city", "to_city", "loading_date", "status", "is_return_load", "is_urgent"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} boş olamaz")
        return self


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

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class VehicleStatus(str, enum.Enum):
    available = "available"
    busy = "busy"
    maintenance = "maintenance"
    inactive = "inactive"

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    plate = Column(String(20), nullable=False)
    vehicle_type = Column(String(50), nullable=False)
    brand = Column(String(100))
    model = Column(String(100))
    year = Column(Integer)
    capacity_ton = Column(Float)
    capacity_m3 = Column(Float)
    length_m = Column(Float)
    width_m = Column(Float)
    height_m = Column(Float)

    current_city = Column(String(100))
    current_district = Column(String(100), nullable=True)
    current_lat = Column(Float)
    current_lng = Column(Float)

    status = Column(SQLEnum(VehicleStatus), default=VehicleStatus.available, index=True)
    has_refrigeration = Column(Boolean, default=False)
    has_adr = Column(Boolean, default=False)

    driver_name = Column(String(100))
    driver_phone = Column(String(20))
    driver_license = Column(String(50))

    description = Column(Text)
    photo_url = Column(String(500))

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    price_per_km = Column(Float)
    min_price = Column(Float)

    is_available_for_return = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="vehicles")

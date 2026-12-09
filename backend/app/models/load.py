from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class LoadStatus(str, enum.Enum):
    active = "active"
    pending = "pending"
    matched = "matched"
    in_transit = "in_transit"
    completed = "completed"
    cancelled = "cancelled"
    expired = "expired"

class Load(Base):
    __tablename__ = "loads"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)

    from_city = Column(String(100), nullable=False, index=True)
    from_district = Column(String(100), nullable=True)
    to_city = Column(String(100), nullable=False, index=True)
    to_district = Column(String(100), nullable=True)
    from_address = Column(String(300))
    to_address = Column(String(300))
    from_lat = Column(Float)
    from_lng = Column(Float)
    to_lat = Column(Float)
    to_lng = Column(Float)

    load_type = Column(String(50))
    weight = Column(Float)
    volume = Column(Float)
    length = Column(Float)
    width = Column(Float)
    height = Column(Float)

    vehicle_type = Column(String(50))
    price = Column(Float)
    price_type = Column(String(20), default="fixed")  # fixed, negotiable

    loading_date = Column(DateTime, nullable=False)
    delivery_date = Column(DateTime)
    status = Column(SQLEnum(LoadStatus), default=LoadStatus.active, index=True)

    is_return_load = Column(Boolean, default=False)
    is_urgent = Column(Boolean, default=False)
    is_sponsored = Column(Boolean, default=False)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source = Column(String(50), default="manual")

    distance_km = Column(Float)
    estimated_duration = Column(String(50))

    view_count = Column(Integer, default=0)
    favorite_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime)

    user = relationship("User", back_populates="loads")
    bids = relationship("Bid", back_populates="load")

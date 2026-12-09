from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from datetime import datetime
from app.database import Base

class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200))
    from_city = Column(String(100), nullable=False, index=True)
    to_city = Column(String(100), nullable=False, index=True)
    distance_km = Column(Float)
    estimated_duration = Column(String(50))
    fuel_cost = Column(Float)
    toll_cost = Column(Float)

    waypoints = Column(Text)  # JSON string of coordinates

    is_optimized = Column(Boolean, default=False)
    optimization_score = Column(Float)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

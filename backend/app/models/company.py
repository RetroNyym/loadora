from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    tax_number = Column(String(20), unique=True)
    address = Column(Text)
    city = Column(String(100))
    phone = Column(String(20))
    email = Column(String(100))
    website = Column(String(200))
    description = Column(Text)
    logo_url = Column(String(500))
    is_verified = Column(Boolean, default=False)
    is_sponsored = Column(Boolean, default=False)
    trust_score = Column(Float, default=50.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="company")

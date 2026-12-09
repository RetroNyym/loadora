from sqlalchemy import Column, DateTime, Integer, String

from app.database import Base


class AuthAttempt(Base):
    __tablename__ = "auth_attempts"

    key = Column(String(96), primary_key=True)
    count = Column(Integer, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)


class AdminAudit(Base):
    __tablename__ = "admin_audit"

    id = Column(Integer, primary_key=True)
    actor_id = Column(Integer, nullable=False)
    action = Column(String(50), nullable=False)
    target_id = Column(Integer, nullable=False)
    occurred_at = Column(DateTime(timezone=True), nullable=False)

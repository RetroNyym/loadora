from datetime import datetime, timedelta, timezone
from hmac import digest
from secrets import randbelow

from fastapi import HTTPException, Request
from sqlalchemy import case, delete, or_
from sqlalchemy.dialects.postgresql import insert

from app.auth import signing_key
from app.database import SessionLocal
from app.models import AdminAudit, AuthAttempt


def limit_auth_attempts(request: Request, action: str, limit: int) -> None:
    host = request.client.host if request.client else "unknown"
    token = digest(signing_key().encode(), host.encode(), "sha256").hex()
    key = f"{action}:{token}"
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=1)
    expired = AuthAttempt.expires_at <= now
    attempt = insert(AuthAttempt).values(key=key, count=1, expires_at=expires)
    attempt = attempt.on_conflict_do_update(
        index_elements=[AuthAttempt.key],
        set_={
            "count": case((expired, 1), else_=AuthAttempt.count + 1),
            "expires_at": case((expired, expires), else_=AuthAttempt.expires_at),
        },
        where=or_(expired, AuthAttempt.count < limit),
    ).returning(AuthAttempt.count)
    with SessionLocal.begin() as db:
        allowed = db.execute(attempt).scalar()
        if randbelow(512) == 0:
            db.execute(delete(AuthAttempt).where(AuthAttempt.expires_at <= now))
    if allowed is None:
        raise HTTPException(status_code=429, detail="Çok fazla deneme. Bir dakika sonra tekrar deneyin.",
                            headers={"Retry-After": "60"})


def record_admin_action(db, actor_id, action, target_id):
    db.add(AdminAudit(
        actor_id=actor_id,
        action=action,
        target_id=target_id,
        occurred_at=datetime.now(timezone.utc),
    ))

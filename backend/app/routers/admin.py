from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, ConfigDict
from typing import Optional
from app.database import get_db
from app.models import User, Load, Vehicle, Company, Bid, AdminAudit
from app.security import record_admin_action
from app.auth import get_current_admin
from app.schemas.load import LoadResponse
from app.models.load import LoadStatus

class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str
    is_active: bool
    company_id: Optional[int] = None


class AdminCompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: Optional[str] = None
    is_verified: bool
    is_sponsored: bool


router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()
    total_loads = db.query(Load).count()
    active_loads = db.query(Load).filter(Load.status == "active").count()
    total_vehicles = db.query(Vehicle).count()
    total_companies = db.query(Company).count()
    total_bids = db.query(Bid).count()

    return {
        "total_users": total_users,
        "total_loads": total_loads,
        "active_loads": active_loads,
        "total_vehicles": total_vehicles,
        "total_companies": total_companies,
        "total_bids": total_bids
    }

@router.get("/users", response_model=list[AdminUserResponse])
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return users

@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).with_for_update().first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")

    if user.role == "admin":
        raise HTTPException(status_code=403, detail="Yönetici hesabı buradan devre dışı bırakılamaz")

    user.is_active = not user.is_active
    record_admin_action(db, current_admin.id, 'user-activation', user.id)
    db.commit()
    return {"message": f"Kullanıcı {'aktifleştirildi' if user.is_active else 'devre dışı bırakıldı'}"}

@router.get("/loads", response_model=list[LoadResponse])
def list_loads(
    status: Optional[LoadStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Load)
    if status:
        query = query.filter(Load.status == status)

    loads = query.order_by(Load.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return loads

@router.delete("/loads/{load_id}")
def admin_delete_load(
    load_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")

    db.delete(load)
    record_admin_action(db, current_admin.id, 'load-deletion', load.id)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="İlişkili teklif veya mesaj bulunan ilan silinemez") from error
    return {"message": "İlan silindi"}

@router.get("/companies", response_model=list[AdminCompanyResponse])
def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    companies = db.query(Company).order_by(Company.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return companies

@router.put("/companies/{company_id}/sponsor")
def toggle_sponsor(
    company_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    company = db.query(Company).filter(Company.id == company_id).with_for_update().first()
    if not company:
        raise HTTPException(status_code=404, detail="Firma bulunamadı")

    company.is_sponsored = not company.is_sponsored
    record_admin_action(db, current_admin.id, 'company-sponsorship', company.id)
    db.commit()
    return {"message": f"Firma {'sponsorlu' if company.is_sponsored else 'standart'} olarak işaretlendi"}


class CompanyVerification(BaseModel):
    verified: bool


@router.put("/companies/{company_id}/verification", response_model=AdminCompanyResponse)
def set_company_verification(
    company_id: int,
    decision: CompanyVerification,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    company = db.query(Company).filter(Company.id == company_id).with_for_update().first()
    if company is None:
        raise HTTPException(status_code=404, detail="Firma bulunamadı")
    company.is_verified = decision.verified
    record_admin_action(db, current_admin.id, 'company-verification', company.id)
    db.commit()
    return company


@router.get("/audit")
def list_admin_audit(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(AdminAudit).order_by(AdminAudit.id.desc()).offset((page - 1) * page_size).limit(page_size)
    return [
        {"id": row.id, "actor_id": row.actor_id, "action": row.action,
         "target_id": row.target_id, "occurred_at": row.occurred_at}
        for row in rows
    ]

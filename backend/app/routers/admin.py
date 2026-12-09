from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.models import User, Load, Vehicle, Company, Bid
from app.auth import get_current_admin
from app.models import User as UserModel

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    current_admin: UserModel = Depends(get_current_admin),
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

@router.get("/users")
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).offset((page - 1) * page_size).limit(page_size).all()
    return users

@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")

    user.is_active = not user.is_active
    db.commit()
    return {"message": f"Kullanıcı {'aktifleştirildi' if user.is_active else 'devre dışı bırakıldı'}"}

@router.get("/loads")
def list_loads(
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Load)
    if status:
        query = query.filter(Load.status == status)

    loads = query.order_by(Load.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return loads

@router.delete("/loads/{load_id}")
def admin_delete_load(
    load_id: int,
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")

    db.delete(load)
    db.commit()
    return {"message": "İlan silindi"}

@router.get("/companies")
def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    companies = db.query(Company).offset((page - 1) * page_size).limit(page_size).all()
    return companies

@router.put("/companies/{company_id}/sponsor")
def toggle_sponsor(
    company_id: int,
    current_admin: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Firma bulunamadı")

    company.is_sponsored = not company.is_sponsored
    db.commit()
    return {"message": f"Firma {'sponsorlu' if company.is_sponsored else 'standart'} olarak işaretlendi"}

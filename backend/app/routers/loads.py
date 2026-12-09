from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_, and_
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.models import Load
from app.models.load import LoadStatus
from app.schemas.load import LoadCreate, LoadUpdate, LoadResponse, LoadSearch
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/loads", tags=["loads"])

@router.get("/", response_model=list[LoadResponse])
def search_loads(
    from_city: Optional[str] = None,
    to_city: Optional[str] = None,
    load_type: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    status: Optional[str] = "active",
    is_return_load: Optional[bool] = None,
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Load)

    if status:
        query = query.filter(Load.status == status)
    if from_city:
        query = query.filter(Load.from_city.ilike(f"%{from_city}%"))
    if to_city:
        query = query.filter(Load.to_city.ilike(f"%{to_city}%"))
    if load_type:
        query = query.filter(Load.load_type == load_type)
    if vehicle_type:
        query = query.filter(Load.vehicle_type == vehicle_type)
    if min_weight is not None:
        query = query.filter(Load.weight >= min_weight)
    if max_weight is not None:
        query = query.filter(Load.weight <= max_weight)
    if min_price is not None:
        query = query.filter(Load.price >= min_price)
    if max_price is not None:
        query = query.filter(Load.price <= max_price)
    if is_return_load is not None:
        query = query.filter(Load.is_return_load == is_return_load)
    if q:
        query = query.filter(
            or_(
                Load.title.ilike(f"%{q}%"),
                Load.description.ilike(f"%{q}%"),
                Load.from_city.ilike(f"%{q}%"),
                Load.to_city.ilike(f"%{q}%")
            )
        )

    query = query.order_by(Load.is_sponsored.desc(), Load.created_at.desc())
    loads = query.offset((page - 1) * page_size).limit(page_size).all()
    return loads

@router.post("/", response_model=LoadResponse)
def create_load(
    load: LoadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_load = Load(
        **load.model_dump(),
        user_id=current_user.id,
        status=LoadStatus.active
    )
    db.add(new_load)
    db.commit()
    db.refresh(new_load)
    return new_load

@router.get("/{load_id}", response_model=LoadResponse)
def get_load(load_id: int, db: Session = Depends(get_db)):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    load.view_count = (load.view_count or 0) + 1
    db.commit()
    return load

@router.put("/{load_id}", response_model=LoadResponse)
def update_load(
    load_id: int,
    load_update: LoadUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    if load.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Bu ilanı düzenleme yetkiniz yok")

    for key, value in load_update.model_dump(exclude_unset=True).items():
        setattr(load, key, value)
    db.commit()
    db.refresh(load)
    return load

@router.delete("/{load_id}")
def delete_load(
    load_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    if load.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Bu ilanı silme yetkiniz yok")

    db.delete(load)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="İlişkili teklif veya mesaj bulunan ilan silinemez",
        ) from error
    return {"message": "İlan silindi"}

@router.post("/{load_id}/favorite")
def toggle_favorite(
    load_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    load = db.query(Load).filter(Load.id == load_id).first()
    if not load:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")
    load.favorite_count = (load.favorite_count or 0) + 1
    db.commit()
    return {"message": "Favorilere eklendi", "favorite_count": load.favorite_count}

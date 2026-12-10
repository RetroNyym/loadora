from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func, or_
from typing import Optional
from datetime import datetime
from zoneinfo import ZoneInfo
from app.database import get_db
from app.geography import validate_district
from app.models import Load, User, Vehicle
from app.models.load import LoadStatus
from app.schemas.load import LoadCreate, LoadUpdate, LoadResponse, LoadRecommendations
from app.auth import get_current_user
from app.models.vehicle import VehicleStatus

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
    status: Optional[LoadStatus] = LoadStatus.active,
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

    query = query.order_by(Load.is_sponsored.desc(), Load.created_at.desc(), Load.id.desc())
    loads = query.offset((page - 1) * page_size).limit(page_size).all()
    return loads

@router.get("/sources")
def list_load_sources(db: Session = Depends(get_db)):
    counts = db.query(Load.source, func.count(Load.id)).group_by(Load.source).order_by(Load.source).all()
    return [{"source": source, "count": count} for source, count in counts]


@router.post("/", response_model=LoadResponse)
def create_load(
    load: LoadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    validate_district(load.from_city, load.from_district)
    validate_district(load.to_city, load.to_district)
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

    changes = load_update.model_dump(exclude_unset=True)
    loading_date = changes.get("loading_date", load.loading_date)
    delivery_date = changes.get("delivery_date", load.delivery_date)
    if delivery_date is not None and delivery_date < loading_date and (
        "loading_date" in changes or "delivery_date" in changes
    ):
        raise HTTPException(status_code=422, detail="Teslim tarihi yükleme tarihinden önce olamaz")
    if "from_city" in changes or "from_district" in changes:
        if "from_city" in changes and changes["from_city"] != load.from_city:
            changes.setdefault("from_district", None)
        validate_district(changes.get("from_city", load.from_city), changes.get("from_district", load.from_district))
    if "to_city" in changes or "to_district" in changes:
        if "to_city" in changes and changes["to_city"] != load.to_city:
            changes.setdefault("to_district", None)
        validate_district(changes.get("to_city", load.to_city), changes.get("to_district", load.to_district))
    for key, value in changes.items():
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


def city_key(column):
    return func.lower(func.translate(func.trim(column), "Iİ", "ıi"))


@router.get("/{load_id}/recommendations", response_model=LoadRecommendations)
def recommend_for_load(
    load_id: int,
    limit: int = Query(8, ge=1, le=20),
    db: Session = Depends(get_db),
):
    load = db.get(Load, load_id)
    if load is None:
        raise HTTPException(status_code=404, detail="İlan bulunamadı")

    today = datetime.now(ZoneInfo("Europe/Istanbul")).replace(
        hour=0, minute=0, second=0, microsecond=0, tzinfo=None
    )
    vehicles = []
    if load.status == LoadStatus.active and load.loading_date >= today and load.weight and load.weight > 0:
        query = db.query(Vehicle).filter(
            Vehicle.status == VehicleStatus.available,
            city_key(Vehicle.current_city) == city_key(load.from_city),
            Vehicle.capacity_ton >= load.weight,
            Vehicle.user_id != load.user_id,
        )
        if load.vehicle_type:
            query = query.filter(Vehicle.vehicle_type == load.vehicle_type)
        if load.vehicle_type == "Frigorifik":
            query = query.filter(Vehicle.has_refrigeration.is_(True))
        vehicles = query.order_by(Vehicle.capacity_ton.asc(), Vehicle.id.desc()).limit(limit).all()

    earliest_return = max(today, load.delivery_date or load.loading_date)
    returns = (
        db.query(Load)
        .filter(
            Load.id != load.id,
            Load.status == LoadStatus.active,
            city_key(Load.from_city) == city_key(load.to_city),
            city_key(Load.to_city) == city_key(load.from_city),
            Load.loading_date >= earliest_return,
        )
    )
    if load.vehicle_type:
        returns = returns.filter(or_(Load.vehicle_type.is_(None), Load.vehicle_type == load.vehicle_type))
    return {
        "vehicles": vehicles,
        "return_loads": returns.order_by(Load.loading_date, Load.is_return_load.desc(), Load.id)
        .limit(limit)
        .all(),
    }

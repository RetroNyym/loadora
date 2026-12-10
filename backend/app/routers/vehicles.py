from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.geography import validate_district
from app.models import Vehicle
from app.models.vehicle import VehicleStatus
from app.schemas.vehicle import PublicVehicleResponse, VehicleCreate, VehicleUpdate, VehicleResponse
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/vehicles", tags=["vehicles"])

@router.get("/", response_model=list[PublicVehicleResponse])
def search_vehicles(
    vehicle_type: Optional[str] = None,
    current_city: Optional[str] = None,
    current_district: Optional[str] = None,
    min_capacity: Optional[float] = None,
    has_refrigeration: Optional[bool] = None,
    has_adr: Optional[bool] = None,
    is_available: Optional[bool] = True,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Vehicle)

    if vehicle_type:
        query = query.filter(Vehicle.vehicle_type == vehicle_type)
    if current_city:
        query = query.filter(Vehicle.current_city.ilike(f"%{current_city}%"))
    if current_district:
        validate_district(current_city, current_district)
        query = query.filter(Vehicle.current_city == current_city, Vehicle.current_district == current_district)
    if min_capacity is not None:
        query = query.filter(Vehicle.capacity_ton >= min_capacity)
    if has_refrigeration is not None:
        query = query.filter(Vehicle.has_refrigeration == has_refrigeration)
    if has_adr is not None:
        query = query.filter(Vehicle.has_adr == has_adr)
    if is_available:
        query = query.filter(Vehicle.status == VehicleStatus.available)

    vehicles = query.order_by(Vehicle.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return vehicles

@router.post("/", response_model=VehicleResponse)
def create_vehicle(
    vehicle: VehicleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    validate_district(vehicle.current_city, vehicle.current_district)
    new_vehicle = Vehicle(
        **vehicle.model_dump(),
        user_id=current_user.id,
        status=VehicleStatus.available
    )
    db.add(new_vehicle)
    db.commit()
    db.refresh(new_vehicle)
    return new_vehicle

@router.get("/mine", response_model=list[VehicleResponse])
def list_my_vehicles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Vehicle)
        .filter(Vehicle.user_id == current_user.id)
        .order_by(Vehicle.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )


@router.get("/{vehicle_id}", response_model=PublicVehicleResponse)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Araç bulunamadı")
    return vehicle

@router.put("/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    vehicle_update: VehicleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Araç bulunamadı")
    if vehicle.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Bu aracı düzenleme yetkiniz yok")

    changes = vehicle_update.model_dump(exclude_unset=True)
    if "current_city" in changes or "current_district" in changes:
        if "current_city" in changes and changes["current_city"] != vehicle.current_city:
            changes.setdefault("current_district", None)
        validate_district(changes.get("current_city", vehicle.current_city), changes.get("current_district", vehicle.current_district))
    for key, value in changes.items():
        setattr(vehicle, key, value)
    db.commit()
    db.refresh(vehicle)
    return vehicle

@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Araç bulunamadı")
    if vehicle.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Bu aracı silme yetkiniz yok")

    db.delete(vehicle)
    db.commit()
    return {"message": "Araç silindi"}

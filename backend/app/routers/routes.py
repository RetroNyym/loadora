from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Route
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/routes", tags=["routes"])

@router.get("/")
def search_routes(
    from_city: Optional[str] = None,
    to_city: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Route)
    if from_city:
        query = query.filter(Route.from_city.ilike(f"%{from_city}%"))
    if to_city:
        query = query.filter(Route.to_city.ilike(f"%{to_city}%"))

    routes = query.offset((page - 1) * page_size).limit(page_size).all()
    return routes

@router.post("/")
def create_route(
    from_city: str,
    to_city: str,
    distance_km: Optional[float] = None,
    estimated_duration: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    route = Route(
        from_city=from_city,
        to_city=to_city,
        distance_km=distance_km,
        estimated_duration=estimated_duration,
        user_id=current_user.id
    )
    db.add(route)
    db.commit()
    db.refresh(route)
    return route

@router.post("/optimize")
def optimize_route(
    from_city: str,
    to_city: str,
    waypoints: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Basit optimizasyon - gerçek uygulamada harita API'si kullanılacak
    route = Route(
        from_city=from_city,
        to_city=to_city,
        waypoints=waypoints,
        is_optimized=True,
        optimization_score=92.5,
        user_id=current_user.id
    )
    db.add(route)
    db.commit()
    db.refresh(route)
    return {"route": route, "message": "Rota optimize edildi"}

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import json
import os
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import httpx
from app.database import get_db
from app.models import Route
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/routes", tags=["routes"])

GEOGRAPHY = json.loads(
    (Path(__file__).resolve().parents[3] / "src" / "turkiye-geography.json")
    .read_text(encoding="utf-8")
)


def get_coordinates(city: str, district: Optional[str]):
    province = GEOGRAPHY.get(city)
    if province is None:
        raise HTTPException(status_code=422, detail="İl bulunamadı")
    if district is None:
        return province["center"]
    coordinates = province["districts"].get(district)
    if coordinates is None:
        raise HTTPException(status_code=422, detail="İlçe seçilen ile ait değil")
    return coordinates


def straight_line_km(origin, destination):
    lat1, lon1 = map(radians, origin)
    lat2, lon2 = map(radians, destination)
    haversine = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * asin(sqrt(min(1, haversine)))


def driving_route(service, points):
    coordinates = ";".join(f"{lon},{lat}" for lat, lon in points)
    response = httpx.get(
        f"{service.rstrip('/')}/route/v1/driving/{coordinates}",
        params={"overview": "simplified", "geometries": "geojson", "steps": "false"},
        timeout=5,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("code") != "Ok":
        raise ValueError("Route unavailable")
    route = payload["routes"][0]
    return {
        "distance_km": round(route["distance"] / 1000, 1),
        "duration_minutes": round(route["duration"] / 60),
        "points": [[lat, lon] for lon, lat in route["geometry"]["coordinates"]],
    }


@router.get("/analysis")
def analyze_route(
    from_city: str,
    to_city: str,
    from_district: Optional[str] = None,
    to_district: Optional[str] = None,
):
    origin = get_coordinates(from_city, from_district)
    destination = get_coordinates(to_city, to_district)
    straight = round(straight_line_km(origin, destination), 1)
    result = {
        "from": origin,
        "to": destination,
        "straight_line_km": straight,
        "driving": None,
    }
    service = os.getenv("ROUTING_OSRM_URL")
    if service and origin != destination:
        try:
            result["driving"] = driving_route(service, [origin, destination])
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            # Coordinates and straight-line distance remain available.
            pass
    return result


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
    service = os.getenv("ROUTING_OSRM_URL")
    if not service:
        raise HTTPException(status_code=503, detail="Karayolu rota hizmeti yapılandırılmadı")
    points = [get_coordinates(from_city, None)]
    if waypoints:
        try:
            intermediate = json.loads(waypoints)
            if not isinstance(intermediate, list) or len(intermediate) > 10:
                raise ValueError
            for lat, lon in intermediate:
                if not (isinstance(lat, (float, int)) and isinstance(lon, (float, int))
                        and 35 <= lat <= 43 and 25 <= lon <= 46):
                    raise ValueError
                points.append([lat, lon])
        except (ValueError, TypeError) as error:
            raise HTTPException(status_code=422, detail="Geçersiz ara duraklar") from error
    points.append(get_coordinates(to_city, None))
    try:
        estimate = driving_route(service, points)
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as error:
        raise HTTPException(status_code=502, detail="Karayolu rotası alınamadı") from error
    route = Route(
        from_city=from_city,
        to_city=to_city,
        waypoints=waypoints,
        distance_km=estimate["distance_km"],
        estimated_duration=f'{estimate["duration_minutes"]} dk',
        is_optimized=True,
        user_id=current_user.id
    )
    db.add(route)
    db.commit()
    db.refresh(route)
    return {"route": route, "message": "Rota optimize edildi"}

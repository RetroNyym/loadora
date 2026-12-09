import json
from pathlib import Path
from typing import Optional

from fastapi import HTTPException


GEOGRAPHY = json.loads(
    (Path(__file__).resolve().parents[2] / "src" / "turkiye-geography.json")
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


def validate_district(city: Optional[str], district: Optional[str]) -> None:
    if district is not None:
        get_coordinates(city, district)

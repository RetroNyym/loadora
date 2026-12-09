import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


@pytest.mark.skipif(
    os.getenv("LOADORA_TEST_POSTGRES") != "1",
    reason="Requires the dedicated PostgreSQL test database",
)
def test_web_preview_serves_assets_and_publishes_shared_load():
    from main import app

    identity = f"web-{uuid4().hex}"
    with TestClient(app) as client:
        page = client.get("/app/")
        assert page.status_code == 200
        assert page.headers["content-type"].startswith("text/html")
        for asset in ("styles.css", "api.js", "app.js", "vehicles.js"):
            assert f"src/{asset}" in page.text
            assert client.get(f"/app/src/{asset}").status_code == 200

        credentials = {"email": f"{identity}@example.org", "password": "preview-test-password"}
        registration = client.post("/api/auth/register", json={**credentials, "username": identity})
        assert registration.status_code == 201, registration.text
        login = client.post("/api/auth/login", json=credentials)
        assert login.status_code == 200, login.text
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        listing = client.post(
            "/api/loads/",
            headers=headers,
            json={
                "title": identity,
                "from_city": "Ankara",
                "to_city": "İstanbul",
                "weight": 2.5,
                "loading_date": "2030-01-01T00:00:00",
            },
        )
        assert listing.status_code == 200, listing.text
        search = client.get("/api/loads/", params={"q": identity})
        assert search.status_code == 200, search.text
        assert [load["id"] for load in search.json()] == [listing.json()["id"]]


        load_id = listing.json()["id"]
        other_identity = f"web-{uuid4().hex}"
        other = {"email": f"{other_identity}@example.org", "password": credentials["password"]}
        assert client.post(
            "/api/auth/register", json={**other, "username": other_identity}
        ).status_code == 201
        other_login = client.post("/api/auth/login", json=other)
        assert other_login.status_code == 200, other_login.text
        other_headers = {"Authorization": f"Bearer {other_login.json()['access_token']}"}
        endpoint = f"/api/loads/{load_id}"

        assert client.put(endpoint, headers=other_headers, json={"weight": 1}).status_code == 403
        assert client.delete(endpoint, headers=other_headers).status_code == 403
        edited = client.put(endpoint, headers=headers, json={"weight": 3.5, "price": 1200.50})
        assert edited.status_code == 200, edited.text
        assert edited.json()["weight"] == 3.5
        assert client.get(endpoint).json()["price"] == 1200.50
        assert client.delete(endpoint, headers=headers).status_code == 200
        assert client.get(endpoint).status_code == 404


        created_vehicle = client.post(
            "/api/vehicles/",
            headers=headers,
            json={
                "plate": "06 TEST 001",
                "vehicle_type": "Kamyon",
                "current_city": "Ankara",
                "capacity_ton": 15,
                "driver_phone": "5550000000",
            },
        )
        assert created_vehicle.status_code == 200, created_vehicle.text
        vehicle_id = created_vehicle.json()["id"]
        vehicle_endpoint = f"/api/vehicles/{vehicle_id}"
        vehicles = client.get("/api/vehicles/", params={"current_city": "Ankara", "min_capacity": 12})
        public = next(vehicle for vehicle in vehicles.json() if vehicle["id"] == vehicle_id)
        assert "plate" not in public and "driver_phone" not in public
        assert "plate" not in client.get(vehicle_endpoint).json()
        mine = client.get("/api/vehicles/mine", headers=headers)
        assert [vehicle["id"] for vehicle in mine.json()] == [vehicle_id]
        assert client.get("/api/vehicles/mine", headers=other_headers).json() == []
        assert client.put(vehicle_endpoint, headers=other_headers, json={"status": "inactive"}).status_code == 403
        assert client.put(vehicle_endpoint, headers=headers, json={"status": "inactive"}).status_code == 200
        assert vehicle_id not in {vehicle["id"] for vehicle in client.get("/api/vehicles/").json()}
        assert client.put(vehicle_endpoint, headers=headers, json={"status": "available"}).status_code == 200
        assert vehicle_id in {vehicle["id"] for vehicle in client.get("/api/vehicles/").json()}

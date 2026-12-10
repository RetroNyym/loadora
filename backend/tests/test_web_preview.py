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
        for asset in ("styles.css", "api.js", "app.js", "vehicles.js", "communication.js", "admin.js", "route-analysis.js"):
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
        invalid = client.put(
            f"/api/loads/{listing.json()['id']}", headers=headers, json={"weight": -1}
        )
        assert invalid.status_code == 422
        invalid = client.put(
            f"/api/loads/{listing.json()['id']}",
            headers=headers,
            json={"delivery_date": "2029-01-01T00:00:00"},
        )
        assert invalid.status_code == 422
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


        def create_listing(title, origin, destination, date, **fields):
            response = client.post(
                "/api/loads/",
                headers=other_headers,
                json={
                    "title": title,
                    "from_city": origin,
                    "to_city": destination,
                    "loading_date": date,
                    "vehicle_type": "Kamyon",
                    "weight": 12,
                    **fields,
                },
            )
            assert response.status_code == 200, response.text
            return response.json()["id"]

        outbound = create_listing(
            "Gidiş", "ANKARA", "İZMİR", "2099-01-10T00:00:00",
            delivery_date="2099-01-12T00:00:00",
        )
        matching_return = create_listing(
            "Dönüş", "İzmir", "Ankara", "2099-01-12T00:00:00", is_return_load=True,
        )
        create_listing("Erken dönüş", "İzmir", "Ankara", "2099-01-11T00:00:00")
        create_listing("Başka hedef", "İzmir", "Bursa", "2099-01-12T00:00:00")
        unsuitable = client.post(
            "/api/vehicles/",
            headers=headers,
            json={
                "plate": "06 TEST 002", "vehicle_type": "Kamyon",
                "current_city": "Ankara", "capacity_ton": 3,
            },
        )
        assert unsuitable.status_code == 200, unsuitable.text
        recommendations = client.get(f"/api/loads/{outbound}/recommendations")
        assert recommendations.status_code == 200, recommendations.text
        matches = recommendations.json()
        assert [vehicle["id"] for vehicle in matches["vehicles"]] == [vehicle_id]
        assert "plate" not in matches["vehicles"][0]
        assert [load["id"] for load in matches["return_loads"]] == [matching_return]


        messages = "/api/messages/"
        payload = {"receiver_id": registration.json()["id"], "load_id": outbound}
        assert client.post(messages, headers=other_headers, json={**payload, "content": "   "}).status_code == 422
        sent = client.post(messages, headers=other_headers, json={**payload, "content": "  Yük müsait mi?  "})
        assert sent.status_code == 200, sent.text
        message = sent.json()
        assert message["content"] == "Yük müsait mi?"
        assert message["sender_username"] == other_identity
        assert message["receiver_username"] == identity
        assert client.get("/api/messages/unread/count", headers=headers).json() == {"unread_count": 1}
        assert client.get("/api/messages/unread/count", headers=other_headers).json() == {"unread_count": 0}
        inbox = client.get(messages, headers=headers)
        assert [item["id"] for item in inbox.json()] == [message["id"]]
        read_path = f"/api/messages/{message['id']}/read"
        assert client.put(read_path, headers=other_headers).status_code == 403
        assert client.put(read_path, headers=headers).status_code == 200
        assert client.get("/api/messages/unread/count", headers=headers).json() == {"unread_count": 0}
        assert client.get("/api/notifications/unread/count", headers=headers).json() == {"unread_count": 1}
        notices = client.get("/api/notifications/", headers=headers)
        assert [notice["type"] for notice in notices.json()] == ["message"]
        assert client.get("/api/notifications/", headers=other_headers).json() == []
        assert client.put("/api/notifications/read-all", headers=headers).status_code == 200
        assert client.get("/api/notifications/unread/count", headers=headers).json() == {"unread_count": 0}


        from app.database import SessionLocal
        from app.models import User

        assert client.get("/api/admin/stats", headers=headers).status_code == 403
        firm = f"firm-{uuid4().hex}"
        firm_response = client.post(
            "/api/auth/register",
            json={
                "email": f"{firm}@example.org", "username": firm,
                "password": credentials["password"], "role": "company",
                "company_name": "Deneme Nakliyat",
            },
        )
        assert firm_response.status_code == 201, firm_response.text
        company_id = firm_response.json()["company_id"]
        assert company_id is not None
        admin_id = client.get("/api/auth/me", headers=other_headers).json()["id"]
        with SessionLocal.begin() as db:
            db.get(User, admin_id).role = "admin"

        admin_headers = other_headers
        assert client.get("/api/admin/stats", headers=admin_headers).status_code == 200
        assert client.put(f"/api/admin/users/{admin_id}/toggle-active", headers=admin_headers).status_code == 403
        users = client.get("/api/admin/users", headers=admin_headers).json()
        assert all("hashed_password" not in user for user in users)
        verification = f"/api/admin/companies/{company_id}/verification"
        assert client.put(verification, headers=headers, json={"verified": True}).status_code == 403
        verified = client.put(verification, headers=admin_headers, json={"verified": True})
        assert verified.status_code == 200, verified.text
        assert verified.json()["name"] == "Deneme Nakliyat"
        assert verified.json()["is_verified"] is True
        assert client.delete(f"/api/admin/loads/{outbound}", headers=admin_headers).status_code == 409
        assert client.delete(f"/api/admin/loads/{matching_return}", headers=admin_headers).status_code == 200


        geography = client.get("/app/src/turkiye-geography.json").json()
        assert len(geography) == 81
        assert sum(len(province["districts"]) for province in geography.values()) == 973
        params = {
            "from_city": "Ankara", "from_district": "Çankaya",
            "to_city": "İstanbul", "to_district": "Kadıköy",
        }
        analysis = client.get("/api/routes/analysis", params=params)
        assert analysis.status_code == 200, analysis.text
        assert analysis.json()["from"] == geography["Ankara"]["districts"]["Çankaya"]
        assert analysis.json()["to"] == geography["İstanbul"]["districts"]["Kadıköy"]
        assert 300 < analysis.json()["straight_line_km"] < 450
        assert client.get(
            "/api/routes/analysis", params={**params, "from_district": "Kadıköy"}
        ).status_code == 422


        from import_feeds import FeedListing, import_listings

        feed = FeedListing(
            external_id=identity,
            title=f"Dış kaynak {identity}",
            from_city="Ankara",
            from_district="Çankaya",
            to_city="İstanbul",
            to_district="Kadıköy",
            loading_date="2099-01-15T00:00:00",
            weight=4.5,
        )
        firm_owner = firm_response.json()["id"]
        assert import_listings("partner-test", firm_owner, [feed]) == 1
        assert import_listings("partner-test", firm_owner, [feed]) == 0
        sourced = client.get("/api/loads/", params={"q": feed.title}).json()
        assert len(sourced) == 1 and sourced[0]["from_district"] == "Çankaya"
        assert {"source": "feed:partner-test", "count": 1} in client.get("/api/loads/sources").json()
        assert client.delete(f"/api/admin/loads/{sourced[0]['id']}", headers=admin_headers).status_code == 200
        assert import_listings("partner-test", firm_owner, [feed]) == 0


        audits = client.get("/api/admin/audit", headers=admin_headers)
        assert audits.status_code == 200
        assert any(row["action"] == "company-verification" and row["target_id"] == company_id
                   for row in audits.json())
        assert client.get("/api/admin/audit", headers=headers).status_code == 403
        assert login.headers["cache-control"] == "no-store"

        from fastapi import HTTPException, Request
        from app.security import limit_auth_attempts

        request = Request({"type": "http", "client": ("192.0.2.15", 1234), "headers": []})
        scope = f"test-{uuid4().hex[:8]}"
        limit_auth_attempts(request, scope, 1)
        with pytest.raises(HTTPException) as limited:
            limit_auth_attempts(request, scope, 1)
        assert limited.value.status_code == 429

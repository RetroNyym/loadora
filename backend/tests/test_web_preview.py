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
        for asset in ("styles.css", "api.js", "app.js"):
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

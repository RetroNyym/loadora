from app.routers import routes


def test_route_provider_returns_distance_duration_and_map_points(monkeypatch):
    def get_route(url, *, params, timeout):
        assert url.endswith("/route/v1/driving/32.8,39.9;29.0,41.0")
        assert params["geometries"] == "geojson"
        assert timeout == 5

        class Response:
            def raise_for_status(self):
                pass

            def json(self):
                return {
                    "code": "Ok",
                    "routes": [{
                        "distance": 450000,
                        "duration": 18000,
                        "geometry": {"coordinates": [[32.8, 39.9], [29.0, 41.0]]},
                    }],
                }

        return Response()

    monkeypatch.setattr(routes.httpx, "get", get_route)
    assert routes.driving_route("http://localhost:5000", [[39.9, 32.8], [41.0, 29.0]]) == {
        "distance_km": 450.0,
        "duration_minutes": 300,
        "points": [[39.9, 32.8], [41.0, 29.0]],
    }

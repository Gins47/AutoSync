"""Feature tests for the mock Provider B HTTP contract."""

from fastapi.testclient import TestClient

from provider_b.inventory import load_vehicles
from provider_b.main import app


def test_cursor_walk_preserves_nested_provider_contract() -> None:
    with TestClient(app) as client:
        cursor = None
        listings = []
        while True:
            params = {"size": 17}
            if cursor is not None:
                params["cursor"] = cursor
            response = client.get("/vehicles", params=params)
            assert response.status_code == 200
            body = response.json()
            listings.extend(body["vehicles"])
            cursor = body["next_cursor"]
            if cursor is None:
                break
        assert len({item["listing_id"] for item in listings}) == 100
        assert listings == load_vehicles()
        assert all(
            "pricing" in item and "odometer" in item["vehicle"] for item in listings
        )
        assert client.get("/vehicles", params={"cursor": "!!!"}).status_code == 400
        assert client.get("/vehicles", params={"size": 0}).status_code == 422


def test_configured_503(monkeypatch) -> None:
    monkeypatch.setenv("MOCK_FAILURE", "503")
    with TestClient(app) as client:
        assert client.get("/vehicles").status_code == 503


def test_timeout_simulation_delays_response(monkeypatch) -> None:
    import time

    monkeypatch.setenv("MOCK_FAILURE", "timeout")
    monkeypatch.setenv("MOCK_TIMEOUT_SECONDS", "0.05")
    with TestClient(app) as client:
        start = time.monotonic()
        assert client.get("/vehicles").status_code == 200
        assert time.monotonic() - start >= 0.05

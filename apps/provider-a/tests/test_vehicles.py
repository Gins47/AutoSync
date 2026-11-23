"""Feature tests for the mock Provider A HTTP contract."""

from fastapi.testclient import TestClient

from provider_a.inventory import load_vehicles
from provider_a.main import app


def test_all_pages_preserve_flat_provider_contract() -> None:
    with TestClient(app) as client:
        listings = []
        for page in range(1, 6):
            response = client.get("/vehicles", params={"page": page, "size": 20})
            assert response.status_code == 200
            body = response.json()
            assert body["page"] == page and body["total"] == 100
            assert body["has_more"] is (page < 5)
            listings.extend(body["vehicles"])
        assert len({item["id"] for item in listings}) == 100
        assert listings == load_vehicles()
        assert all("price_eur" in item and "mileage_km" in item for item in listings)
        assert client.get("/vehicles", params={"page": 0}).status_code == 422


def test_configured_429(monkeypatch) -> None:
    monkeypatch.setenv("MOCK_FAILURE", "429")
    with TestClient(app) as client:
        response = client.get("/vehicles")
        assert response.status_code == 429
        assert response.headers["retry-after"] == "1"

"""Feature checks for the published fictional provider datasets."""
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATHS = ["apps/provider-a/src/provider_a/data/vehicles.json", "apps/provider-b/src/provider_b/data/vehicles.json"]
BRANDS = {"BMW", "Audi", "Mercedes-Benz", "Tesla", "Volkswagen"}


def generate(root: Path) -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts/generate_vehicles.py"), "--output-root", str(root)], check=True)


def test_generation_reproducible_and_matches_checked_in_files(tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    generate(first)
    generate(second)
    for path in PATHS:
        assert (first / path).read_bytes() == (second / path).read_bytes() == (ROOT / path).read_bytes()


def test_provider_datasets_contract_and_distributions() -> None:
    for path in PATHS:
        data = json.loads((ROOT / path).read_text(encoding="utf-8"))
        assert data["generated_at"] == "2026-11-17T00:00:00Z"
        items = data["vehicles"]
        assert len(items) == 100
        a = data["provider"] == "provider_a"
        brand = lambda item, is_a=a: item["brand"] if is_a else item["vehicle"]["make"]
        category = lambda item, is_a=a: item["condition"] if is_a else item["vehicle"]["category"]
        assert Counter(map(brand, items)) == {name: 20 for name in BRANDS}
        assert Counter(map(category, items)) == {"NEUWAGEN": 50, "JAHRESWAGEN": 50}
        ids, vins, dealers = set(), set(), {}
        for item in items:
            vehicle = item if a else item["vehicle"]
            identifier = item["id"] if a else item["listing_id"]
            vin = vehicle["vin"]
            assert identifier not in ids and vin not in vins
            ids.add(identifier); vins.add(vin)
            assert re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", vin)
            price = item["price_eur"] if a else item["pricing"]["amount"]
            mileage = item["mileage_km"] if a else vehicle["odometer"]["value"]
            registration = item["first_registration"] if a else vehicle["registration"]["first_registered_on"]
            dealer_id = item["dealer_id"] if a else item["dealer"]["id"]
            dealer_name = item["dealer_name"] if a else item["dealer"]["name"]
            location = item if a else item["location"]
            assert price >= 0 and mileage >= 0 and location["country_code"] == "DE"
            assert re.fullmatch(r"[0-9]{5}", location["postal_code"])
            assert dealers.setdefault(dealer_id, dealer_name) == dealer_name
            if category(item) == "NEUWAGEN":
                assert registration is None and mileage <= 100
            else:
                assert date(2025, 11, 17) <= date.fromisoformat(registration) <= date(2026, 11, 17)
            if not a:
                assert item["pricing"]["currency"] == "EUR" and vehicle["odometer"]["unit"] == "km"
                assert item["status"] in {"active", "reserved", "sold"}


def test_vins_are_independent_across_providers() -> None:
    provider_a, provider_b = [
        json.loads((ROOT / path).read_text(encoding="utf-8"))["vehicles"]
        for path in PATHS
    ]
    vins_a = {item["vin"] for item in provider_a}
    vins_b = {item["vehicle"]["vin"] for item in provider_b}
    assert vins_a.isdisjoint(vins_b)

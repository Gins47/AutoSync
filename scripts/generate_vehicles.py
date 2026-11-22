"""Generate fictional provider inventories; VINs are not verified against real vehicles."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_DATE = date(2026, 11, 17)
SEED = 42
CATALOG = {
    "BMW": [
        ("3 Series", "PETROL", "AUTOMATIC", 48000),
        ("i4", "ELECTRIC", "AUTOMATIC", 55000),
    ],
    "Audi": [
        ("A3", "PETROL", "AUTOMATIC", 38000),
        ("Q4 e-tron", "ELECTRIC", "AUTOMATIC", 51000),
    ],
    "Mercedes-Benz": [
        ("C-Class", "DIESEL", "AUTOMATIC", 54000),
        ("GLA", "PETROL", "AUTOMATIC", 45000),
    ],
    "Tesla": [
        ("Model 3", "ELECTRIC", "AUTOMATIC", 43000),
        ("Model Y", "ELECTRIC", "AUTOMATIC", 49000),
    ],
    "Volkswagen": [
        ("Golf", "PETROL", "MANUAL", 31000),
        ("ID.3", "ELECTRIC", "AUTOMATIC", 40000),
    ],
}
LOCATIONS = [
    ("München", "80331", "Bayern"),
    ("Berlin", "10115", "Berlin"),
    ("Hamburg", "20095", "Hamburg"),
    ("Frankfurt am Main", "60311", "Hessen"),
    ("Stuttgart", "70173", "Baden-Württemberg"),
    ("Köln", "50667", "Nordrhein-Westfalen"),
    ("Düsseldorf", "40213", "Nordrhein-Westfalen"),
    ("Leipzig", "04109", "Sachsen"),
]
WMI = {
    "BMW": "WBA",
    "Audi": "WAU",
    "Mercedes-Benz": "WDD",
    "Tesla": "5YJ",
    "Volkswagen": "WVW",
}


class Listing(BaseModel):
    """Validate the shared generation rules before provider formatting."""

    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(min_length=1)
    vin: str = Field(pattern=r"^[A-HJ-NPR-Z0-9]{17}$")
    brand: Literal["BMW", "Audi", "Mercedes-Benz", "Tesla", "Volkswagen"]
    model: str
    model_year: int = Field(ge=2025, le=2026)
    condition: Literal["NEUWAGEN", "JAHRESWAGEN"]
    first_registration: str | None
    price_eur: int = Field(ge=0)
    mileage_km: int = Field(ge=0)
    fuel_type: Literal["PETROL", "DIESEL", "ELECTRIC", "HYBRID"]
    transmission: Literal["MANUAL", "AUTOMATIC"]
    availability: Literal["AVAILABLE", "RESERVED", "SOLD"]
    dealer_id: str = Field(min_length=1)
    dealer_name: str = Field(min_length=1)
    city: str
    postal_code: str = Field(pattern=r"^[0-9]{5}$")
    state: str
    country_code: Literal["DE"]
    updated_at: str

    @model_validator(mode="after")
    def validate_listing(self) -> Listing:
        if (self.city, self.postal_code, self.state) not in LOCATIONS:
            raise ValueError("location is not in the curated set")
        if not any(
            (self.model, self.fuel_type, self.transmission) == entry[:3]
            for entry in CATALOG[self.brand]
        ):
            raise ValueError("invalid model and powertrain combination")
        if self.condition == "NEUWAGEN" and (
            self.first_registration is not None or self.mileage_km > 100
        ):
            raise ValueError("invalid new vehicle registration or mileage")
        if self.condition == "JAHRESWAGEN":
            registered = date.fromisoformat(self.first_registration or "")
            if (
                not REFERENCE_DATE - timedelta(days=365) <= registered <= REFERENCE_DATE
                or self.mileage_km > 30000
            ):
                raise ValueError("invalid nearly-new registration or mileage")
        return self


def make_listing(provider: str, brand: str, index: int, rng: random.Random) -> Listing:
    """Build a deterministic listing with coherent vehicle and location attributes."""
    model, fuel, transmission, base_price = CATALOG[brand][index % 2]
    # Ten of each manufacturer's twenty listings have each condition.
    is_new = index < 10
    condition = "NEUWAGEN" if is_new else "JAHRESWAGEN"
    brand_index = list(CATALOG).index(brand)
    city, postal_code, state = LOCATIONS[(index + brand_index) % len(LOCATIONS)]
    prefix = "PA" if provider == "provider_a" else "PB"
    ordinal = brand_index * 20 + index + 1
    # Provider-specific ranges keep fictional vehicle identities independent.
    vin_number = ordinal + (0 if is_new else 1000)
    if provider == "provider_b":
        vin_number += 10000
    dealer_number = (ordinal - 1) % 8 + 1
    registered = (
        None
        if is_new
        else (REFERENCE_DATE - timedelta(days=rng.randint(60, 365))).isoformat()
    )
    return Listing(
        id=f"{prefix}-{ordinal:04d}",
        vin=f"{WMI[brand]}{vin_number:014d}",
        brand=brand,
        model=model,
        model_year=2026 if is_new else date.fromisoformat(registered).year,
        condition=condition,
        first_registration=registered,
        price_eur=base_price + rng.randint(-2000, 2000) - (0 if is_new else 5000),
        mileage_km=rng.randint(0, 100) if is_new else rng.randint(3000, 25000),
        fuel_type=fuel,
        transmission=transmission,
        availability="AVAILABLE",
        dealer_id=f"{prefix}-DEALER-{dealer_number:03d}",
        dealer_name=f"Synthetic {prefix} Dealer {dealer_number:03d}",
        city=city,
        postal_code=postal_code,
        state=state,
        country_code="DE",
        updated_at=f"{REFERENCE_DATE.isoformat()}T00:00:00Z",
    )


def provider_b(item: Listing) -> dict[str, Any]:
    """Translate the validated listing into Provider B's nested contract."""
    return {
        "listing_id": item.id,
        "vehicle": {
            "vin": item.vin,
            "make": item.brand,
            "model_name": item.model,
            "year": item.model_year,
            "category": item.condition,
            "registration": {"first_registered_on": item.first_registration},
            "odometer": {"value": item.mileage_km, "unit": "km"},
            "powertrain": {
                "fuel": item.fuel_type.lower(),
                "gearbox": item.transmission.lower(),
            },
        },
        "pricing": {"amount": item.price_eur, "currency": "EUR"},
        "dealer": {"id": item.dealer_id, "name": item.dealer_name},
        "location": {
            "city": item.city,
            "postal_code": item.postal_code,
            "state": item.state,
            "country_code": "DE",
        },
        "status": {"AVAILABLE": "active", "RESERVED": "reserved", "SOLD": "sold"}[
            item.availability
        ],
        "last_modified": item.updated_at,
    }


def generate(provider: str) -> dict[str, Any]:
    """Generate and validate one provider's 100-record snapshot."""
    if provider not in {"provider_a", "provider_b"}:
        raise ValueError("unknown provider")
    # Separate deterministic streams give the providers different sample values.
    rng = random.Random(SEED + (provider == "provider_b"))
    listings = [
        make_listing(provider, brand, i, rng) for brand in CATALOG for i in range(20)
    ]
    if Counter(x.brand for x in listings) != Counter({brand: 20 for brand in CATALOG}):
        raise ValueError("invalid manufacturer distribution")
    if Counter(x.condition for x in listings) != Counter(NEUWAGEN=50, JAHRESWAGEN=50):
        raise ValueError("invalid condition distribution")
    if len({x.id for x in listings}) != 100 or len({x.vin for x in listings}) != 100:
        raise ValueError("duplicate ID or VIN")
    return {
        "dataset_version": "1.0",
        "provider": provider,
        "generated_at": f"{REFERENCE_DATE.isoformat()}T00:00:00Z",
        "vehicles": [
            item.model_dump() if provider == "provider_a" else provider_b(item)
            for item in listings
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root", type=Path, default=ROOT, help="destination repository root"
    )
    args = parser.parse_args()
    for provider, path in [
        ("provider_a", "apps/provider-a/src/provider_a/data/vehicles.json"),
        ("provider_b", "apps/provider-b/src/provider_b/data/vehicles.json"),
    ]:
        destination = args.output_root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(generate(provider), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(destination)


if __name__ == "__main__":
    main()

"""Provider A's flat public listing schema."""

from typing import Literal

from pydantic import BaseModel


class Vehicle(BaseModel):
    id: str
    vin: str
    brand: str
    model: str
    model_year: int
    condition: Literal["NEUWAGEN", "JAHRESWAGEN"]
    first_registration: str | None
    price_eur: int
    mileage_km: int
    fuel_type: str
    transmission: str
    availability: Literal["AVAILABLE", "RESERVED", "SOLD"]
    dealer_id: str
    dealer_name: str
    city: str
    postal_code: str
    state: str
    country_code: Literal["DE"]
    updated_at: str
    latitude: float | None = None
    longitude: float | None = None

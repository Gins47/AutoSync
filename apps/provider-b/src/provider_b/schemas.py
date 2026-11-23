"""Provider B's nested public listing schema."""

from typing import Literal

from pydantic import BaseModel


class Registration(BaseModel):
    first_registered_on: str | None


class Odometer(BaseModel):
    value: int
    unit: Literal["km"]


class Powertrain(BaseModel):
    fuel: str
    gearbox: str


class VehicleDetails(BaseModel):
    vin: str
    make: str
    model_name: str
    year: int
    category: Literal["NEUWAGEN", "JAHRESWAGEN"]
    registration: Registration
    odometer: Odometer
    powertrain: Powertrain


class Pricing(BaseModel):
    amount: int
    currency: Literal["EUR"]


class Dealer(BaseModel):
    id: str
    name: str


class Coordinates(BaseModel):
    latitude: float
    longitude: float


class Location(BaseModel):
    city: str
    postal_code: str
    state: str
    country_code: Literal["DE"]
    coordinates: Coordinates | None = None


class Vehicle(BaseModel):
    listing_id: str
    vehicle: VehicleDetails
    pricing: Pricing
    dealer: Dealer
    location: Location
    status: Literal["active", "reserved", "sold"]
    last_modified: str

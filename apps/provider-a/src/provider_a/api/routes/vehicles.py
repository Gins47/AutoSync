"""Page-number inventory endpoint for Provider A."""

from fastapi import APIRouter, Query
from pydantic import BaseModel

from provider_a.inventory import load_vehicles
from provider_a.schemas import Vehicle

router = APIRouter()


class Page(BaseModel):
    vehicles: list[Vehicle]
    page: int
    size: int
    total: int
    has_more: bool


@router.get("/vehicles", response_model=Page, response_model_exclude_unset=True)
def list_vehicles(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)
) -> Page:
    vehicles = load_vehicles()
    start = (page - 1) * size
    return Page(
        vehicles=vehicles[start : start + size],
        page=page,
        size=size,
        total=len(vehicles),
        has_more=start + size < len(vehicles),
    )

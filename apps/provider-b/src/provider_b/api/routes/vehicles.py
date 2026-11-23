"""Cursor-based inventory endpoint for Provider B."""

import base64
import binascii

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from provider_b.inventory import load_vehicles
from provider_b.schemas import Vehicle

router = APIRouter()


class Page(BaseModel):
    vehicles: list[Vehicle]
    next_cursor: str | None


def encode_cursor(offset: int) -> str:
    """Represent the next inventory offset as an opaque cursor."""
    return base64.urlsafe_b64encode(str(offset).encode("ascii")).decode("ascii")


def decode_cursor(cursor: str | None, total: int) -> int:
    """Recover and validate the inventory offset from a cursor."""
    if cursor is None:
        return 0
    try:
        value = base64.b64decode(
            cursor.encode("ascii"), altchars=b"-_", validate=True
        ).decode("ascii")
        if not value.isdecimal() or str(int(value)) != value:
            raise ValueError("invalid cursor")
        offset = int(value)
        if offset >= total:
            raise ValueError("cursor outside inventory")
        return offset
    except (ValueError, UnicodeError, binascii.Error) as exc:
        raise HTTPException(status_code=400, detail="Invalid cursor") from exc


@router.get("/vehicles", response_model=Page, response_model_exclude_unset=True)
def list_vehicles(
    cursor: str | None = None, size: int = Query(20, ge=1, le=100)
) -> Page:
    vehicles = load_vehicles()
    start = decode_cursor(cursor, len(vehicles))
    end = min(start + size, len(vehicles))
    next_cursor = encode_cursor(end) if end < len(vehicles) else None
    return Page(vehicles=vehicles[start:end], next_cursor=next_cursor)

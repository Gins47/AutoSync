"""Read the provider-owned, immutable synthetic baseline."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


@lru_cache(maxsize=1)
def load_vehicles() -> list[dict[str, Any]]:
    path = Path(__file__).parent / "data" / "vehicles.json"
    with path.open(encoding="utf-8") as file:
        return json.load(file)["vehicles"]

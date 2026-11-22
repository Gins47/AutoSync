# Synthetic provider seed-data specification

## Scope and distribution

Generate deterministic, explicitly synthetic German-market listings: 100 per provider, with 20 each for BMW, Audi, Mercedes-Benz, Tesla and Volkswagen, and 50 `NEUWAGEN` and 50 `JAHRESWAGEN` per provider. Use a fixed seed and the agreed reference date, initially 2026-11-17. Prices and specifications are illustrative, not verified market data. VINs are fictional and generated, not sourced from actual vehicles, but an accidental match with a real VIN cannot be ruled out. No personal data may be used. Models, model years, fuel, transmission, registration, mileage and prices must form plausible combinations.

## Examples

These are structural examples, not baseline data or generator output. Their timestamps are illustrative and do not set the dataset reference date. Provider B's sample registration predates the roughly one-year baseline window; generated Jahreswagen must meet the reference-date rule below. The example VIN-shaped strings have not been verified as collision-free and are not used by the generator.

### Provider A — flat listing

```json
{
  "dataset_version": "1.0",
  "provider": "provider_a",
  "generated_at": "2026-11-18T12:00:00Z",
  "vehicles": [
    {
      "id": "PA-BMW-0001",
      "vin": "WBA00000000000001",
      "brand": "BMW",
      "model": "320i",
      "model_year": 2026,
      "condition": "NEUWAGEN",
      "first_registration": null,
      "price_eur": 48900,
      "mileage_km": 15,
      "fuel_type": "PETROL",
      "transmission": "AUTOMATIC",
      "availability": "AVAILABLE",
      "dealer_id": "PA-DEALER-001",
      "dealer_name": "Autohaus München Nord",
      "city": "München",
      "postal_code": "80939",
      "state": "Bayern",
      "country_code": "DE",
      "latitude": 48.19,
      "longitude": 11.61,
      "updated_at": "2026-11-18T10:00:00Z"
    }
  ]
}
```

### Provider B — nested listing

```json
{
  "dataset_version": "1.0",
  "provider": "provider_b",
  "generated_at": "2026-11-18T12:00:00Z",
  "vehicles": [
    {
      "listing_id": "PB-AUDI-0001",
      "vehicle": {
        "vin": "WAU00000000000001",
        "make": "Audi",
        "model_name": "A3 Sportback",
        "year": 2025,
        "category": "JAHRESWAGEN",
        "registration": {
          "first_registered_on": "2025-06-12"
        },
        "odometer": {
          "value": 12500,
          "unit": "km"
        },
        "powertrain": {
          "fuel": "petrol",
          "gearbox": "automatic"
        }
      },
      "pricing": {
        "amount": 32900,
        "currency": "EUR"
      },
      "dealer": {
        "id": "PB-DEALER-001",
        "name": "Rheinblick Automobile"
      },
      "location": {
        "city": "Köln",
        "postal_code": "50667",
        "state": "Nordrhein-Westfalen",
        "country_code": "DE",
        "coordinates": {
          "latitude": 50.94,
          "longitude": 6.96
        }
      },
      "status": "active",
      "last_modified": "2026-11-18T09:30:00Z"
    }
  ]
}
```

## Dataset envelope

Both JSON files are objects with required `dataset_version` (nonempty string, initially `1.0`), `provider` (exactly `provider_a` or `provider_b`), `generated_at` (UTC ISO 8601 timestamp), and `vehicles` (array of exactly 100 listing objects). The timestamp is fixed or derived deterministically from generation inputs, never the current clock. Record ordering, field ordering, UTF-8 encoding, whitespace, numeric formatting and final newline must be specified by the generator so identical inputs yield identical bytes.

## Listing field definitions

All fields below are mandatory unless described as nullable or optional. Strings must be nonempty unless otherwise stated. Dates use ISO 8601 `YYYY-MM-DD`; timestamps are ISO 8601 in UTC with `Z`. Integers exclude booleans. Prices are integer EUR in these seed formats; normalization must use integer cents or `Decimal`, never binary floating point.

| Meaning | Provider A | Provider B | Type and validation |
| --- | --- | --- | --- |
| External listing ID | `id` | `listing_id` | Stable nonempty string; unique within its provider. It identifies a listing, not a physical vehicle. |
| VIN-shaped identifier | `vin` | `vehicle.vin` | Required fictional 17-character uppercase VIN-format string, excluding I, O and Q. Accidental matches to real VINs cannot be excluded; do not infer cross-provider identity. |
| Manufacturer | `brand` | `vehicle.make` | One of `BMW`, `Audi`, `Mercedes-Benz`, `Tesla`, `Volkswagen`. |
| Model | `model` | `vehicle.model_name` | Plausible manufacturer/model/powertrain combination; use the project catalogue as seed candidates. |
| Model year | `model_year` | `vehicle.year` | Integer plausible relative to model and fixed reference date. |
| Condition | `condition` | `vehicle.category` | `NEUWAGEN` or `JAHRESWAGEN`. |
| First registration | `first_registration` | `vehicle.registration.first_registered_on` | Date or null; normally null for new cars; required for Jahreswagen and roughly within the year before the reference date. Not after reference date. |
| Price | `price_eur` | `pricing.amount` | Nonnegative integer EUR; `pricing.currency` is required and exactly `EUR`. |
| Mileage | `mileage_km` | `vehicle.odometer.value` | Nonnegative integer km; B requires `vehicle.odometer.unit` exactly `km`. New cars have low delivery/test mileage; Jahreswagen mileage is plausible. |
| Fuel | `fuel_type` | `vehicle.powertrain.fuel` | A: `PETROL`, `DIESEL`, `ELECTRIC`, `HYBRID`; B: corresponding lowercase values. Restrict combinations to plausible models. |
| Transmission | `transmission` | `vehicle.powertrain.gearbox` | A: `MANUAL`, `AUTOMATIC`; B: corresponding lowercase values. Electric vehicles may use `AUTOMATIC` to represent single-speed transmission. |
| Availability | `availability` | `status` | A: `AVAILABLE`, `RESERVED`, `SOLD`; B: `active`, `reserved`, `sold`. |
| Dealer | `dealer_id`, `dealer_name` | `dealer.id`, `dealer.name` | Nonempty stable provider-scoped ID and fictional name; a dealer can have multiple listings, and each ID maps consistently to one name within its provider. |
| Location | `city`, `postal_code`, `state`, `country_code` | same keys under `location` | Nonempty city and German federal state; five-digit postal code as a string, including leading zeroes; country exactly `DE`. Tuples must match a curated geographically consistent location set. |
| Coordinates | `latitude`, `longitude` | `location.coordinates.latitude`, `.longitude` | Optional pair of numeric values; if supplied both are required, within latitude -90 to 90 and longitude -180 to 180, and consistent with the curated location. |
| Provider update | `updated_at` | `last_modified` | Required UTC ISO 8601 timestamp, deterministic and consistent with the dataset snapshot. |

Provider A listings are flat. Provider B requires `vehicle`, `vehicle.registration`, `vehicle.odometer`, `vehicle.powertrain`, `pricing`, `dealer`, and `location` objects; `location.coordinates` is optional. API pagination and provider limits are defined in [provider contracts](provider-contracts.md).

## Dealer, location and determinism

Use fictional dealer names without personal information. Dealer identity is provider-scoped; do not assume the same dealer across providers. Location is the car's current location and may differ from a dealer's registered address. Use a curated set including München, Berlin, Hamburg, Frankfurt am Main, Stuttgart, Köln, Düsseldorf and Leipzig. Validate each postal code, city, state and optional coordinate pair against that set rather than merely checking their formats.

Seed the generator and any Faker usage; do not read wall-clock time or unseeded random state. Stable inputs, IDs, ordering and serialization must produce byte-identical JSON on repeat generation. Record generator version and assumptions as appropriate; keep generated baseline snapshots immutable. Independently resettable fixtures or controlled API behavior supply price, mileage, availability, dealer and location changes; new and removed listings; duplicate external IDs; malformed records; stale timestamps; and incomplete responses. Never modify baseline JSON to produce a scenario.

Use seed `42`, derive timestamps from the fixed reference date, and serialize as UTF-8 JSON with two-space indentation and a final newline. Use realistic vehicle combinations and document the illustrative assumptions behind chosen ranges; do not present synthetic prices as verified market data.

## File ownership

```text
apps/provider-a/src/provider_a/data/vehicles.json
apps/provider-b/src/provider_b/data/vehicles.json
scripts/generate_vehicles.py
docs/seed-data-specification.md
```

Each provider owns its dataset and remains independently executable. AutoSync obtains listings over the documented HTTP API, never by reading provider JSON files or importing provider internals. From the repository root, regenerate both baselines with `apps/provider-a/.venv/bin/python scripts/generate_vehicles.py`; this uses that project's installed Pydantic and overwrites the generated baseline files. Run the focused tests with `apps/provider-a/.venv/bin/python -m pytest scripts/tests/test_seed_data.py -q`.

## Generation assumptions

The generator uses model-specific illustrative base prices with a ±2,000 EUR variation and a 5,000 EUR reduction for Jahreswagen. New-car mileage is 0–100 km; Jahreswagen registration is within 365 days of the reference date and mileage is 3,000–25,000 km. These are deterministic PoC assumptions, not verified market valuations. Curated city, postal-code and state tuples are embedded in the generator; coordinates are omitted. All baseline listings are available. Listings are ordered by catalogue and sequence, and JSON preserves the generated field order. Faker is not used. Fictional VINs are distinct across both provider datasets. VIN validation checks the 17-character alphabet and length; it does not verify registration, manufacturer assignment or a check digit.

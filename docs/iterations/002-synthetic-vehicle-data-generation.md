# Iteration 002 — Synthetic Vehicle Data Generation

**Status: Complete.** The baseline datasets and focused reproducibility, distribution and cross-provider independence tests are in place.

- [x] Define the synthetic vehicle data specification.
- [x] Resolve the synthetic VIN-shaped identifier strategy and other open generation decisions in the [seed-data specification](../seed-data-specification.md) before implementing the generator.
- [x] Implement a deterministic generator.
- [x] Generate 100 listings for Provider A and 100 for Provider B.
- [x] Validate brand distribution, condition distribution, uniqueness, and field consistency.
- [x] Validate required fields, enums, synthetic identifiers, dealer consistency, curated German locations and plausible vehicle attributes against the seed specification.
- [x] Save the datasets to the provider projects.
- [x] Add automated generator tests.

**Acceptance criteria:** Repeated generation with the same seed and reference date produces byte-identical JSON; all 200 records pass the agreed validation rules, each provider has 100 records with the specified brand and condition distributions, and each dataset is saved in its own provider project. Baselines remain unchanged by future scenario fixtures.

Use the fixed reference date and seed, Pydantic validation, and Faker where useful. Generate explicitly synthetic records with plausible model/year, registration, EUR price, mileage, fuel, transmission, condition, availability, stable external ID and provider update timestamp. Each provider has 20 listings per agreed brand and 50 per vehicle condition; persist JSON within each provider project.

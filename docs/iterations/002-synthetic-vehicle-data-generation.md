# Iteration 002 — Synthetic Vehicle Data Generation

- [ ] Define the synthetic vehicle data specification.
- [ ] Implement a deterministic generator.
- [ ] Generate 100 listings for Provider A and 100 for Provider B.
- [ ] Validate brand distribution, condition distribution, uniqueness, and field consistency.
- [ ] Save the datasets to the provider projects.
- [ ] Add automated generator tests.

**Acceptance criteria:** Repeated generation with the same seed produces identical datasets, and all 200 records pass validation.

Use the fixed reference date and seed, Pydantic validation, and Faker where useful. Generate explicitly synthetic records with plausible model/year, registration, EUR price, mileage, fuel, transmission, condition, availability, stable external ID and provider update timestamp. Each provider has 20 listings per agreed brand and 50 per vehicle condition; persist JSON within each provider project.

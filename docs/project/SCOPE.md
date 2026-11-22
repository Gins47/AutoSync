# Project scope and plan

Prioritize business correctness and data integrity, reproducible local Compose workflows, business and failure tests, integration reliability and observability, a small UI, and future cloud readiness. Deliver using the [iteration checkpoints](../iterations/README.md).

## Purpose

Build an production-style Python backend proof of concept that synchronizes vehicle listings from two simulated German-market inventory providers. Prioritize backend correctness, reliability, testability, and local operation. Keep the UI small. Make AWS and Azure deployment possible later without requiring it for the initial release.

## Scope and goals

- **Two mock providers**, each initially exposing **100 listings** (200 total).
- **Five manufacturers:** BMW, Audi, Mercedes-Benz, Tesla, Volkswagen (VW).
- **Per provider:** 20 listings per manufacturer; 50 `NEUWAGEN` and 50 `JAHRESWAGEN` overall.
- Modern, **synthetic** German-market data, prices in EUR; no dependence on an old Kaggle snapshot.
- Reproducible seed generation and controlled changes between sync runs.
- Inventory listing ingestion, normalization, validation, idempotent upserts, change detection, reconciliation, and run reporting.
- Small dashboard for inventory, sync runs, failures, and test scenarios.

## Data semantics

- `NEUWAGEN`: new car, normally not previously registered and with minimal delivery/test mileage.
- `JAHRESWAGEN`: nearly new vehicle, generally registered within roughly the last year relative to the dataset's reference date. Registration and mileage must be plausible.
- Use a **fixed dataset reference date** (initially 2026-11-17) so generated data is reproducible; do not silently base test outcomes on wall-clock time.
- Synthetic prices and configurations are **illustrative, not verified market valuations**. Keep model/powertrain combinations plausible; explicitly document assumptions.
- An external listing ID identifies a **provider listing**, not necessarily a distinct physical vehicle. Never automatically merge across providers without a defined identity rule.
- Use fictional VIN-format identifiers and no personal data. Generated VINs are synthetic, but an accidental match with a real VIN cannot be ruled out.

## Initial model catalogue (seed candidates)

- BMW: 1 Series, 3 Series, X1, X3, i4, iX1.
- Audi: A3, A5, Q3, Q5, Q4 e-tron, A6 e-tron.
- Mercedes-Benz: A-Class, C-Class, E-Class, GLA, GLC, CLA.
- Tesla: Model 3, Model Y.
- Volkswagen: Golf, Polo, Tiguan, T-Roc, ID.3, ID.4.

## Seed scenarios

- Baseline: 200 listings (100 per provider).
- Price changes: 10 listings.
- Availability changes: 5 sold listings.
- New inventory: 10 listings.
- Missing from full snapshot: 5 listings (apply explicit reconciliation policy).
- Invalid payloads: 3 records.
- Additional tests: duplicate records, stale updates, 429, 503, timeout, worker interruption, overlapping sync requests.

Scenario fixtures must be deterministic and independently resettable.

## Non-goals for v1

Live marketplace scraping, real provider credentials, intentionally sourced real VINs, ML-based pricing, cross-provider vehicle identity matching, payments, auctions, multi-tenant authorization, Kubernetes, and always-on cloud hosting.

## Definition of done

A reviewer can clone the repository, start it locally, run deterministic sync scenarios, inspect real database-backed inventory changes, and verify via automated tests that failures do not silently corrupt inventory.

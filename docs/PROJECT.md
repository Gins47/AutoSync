# AutoSync — Vehicle Inventory Synchronization

## Purpose
Build an interview-ready, production-style Python backend proof of concept that synchronizes vehicle listings from two simulated German-market inventory providers. Prioritize backend correctness, reliability, testability, and local operation. Keep the UI small. Make AWS and Azure deployment possible later without requiring it for the initial release.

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
- Never use real VINs or personal data; use clearly synthetic identifiers.

## Initial model catalogue (seed candidates)
- BMW: 1 Series, 3 Series, X1, X3, i4, iX1.
- Audi: A3, A5, Q3, Q5, Q4 e-tron, A6 e-tron.
- Mercedes-Benz: A-Class, C-Class, E-Class, GLA, GLC, CLA.
- Tesla: Model 3, Model Y.
- Volkswagen: Golf, Polo, Tiguan, T-Roc, ID.3, ID.4.

## Canonical listing fields
`provider_id`, `external_id`, `manufacturer`, `model`, `model_year`, `vehicle_type`, `first_registration` (nullable for new cars), `mileage_km`, `fuel_type`, `transmission`, `price_amount`, `currency`, `availability`, `provider_updated_at`, `ingested_at`.

Recommended availability values: `AVAILABLE`, `RESERVED`, `SOLD`. Store provider-specific source fields separately where needed. Prefer integer cents or `Decimal` for monetary values, never binary floating-point.

## Mock provider contracts
| Behavior | Provider A | Provider B |
|---|---|---|
| Pagination | Page/size | Cursor |
| Price payload | `price_eur` | `price: {amount, currency}` |
| Mileage payload | `mileage_km` | `odometer: {value, unit}` |
| Availability | `AVAILABLE`, `RESERVED`, `SOLD` | `active`, `reserved`, `sold` |
| Simulated limit | 50 requests/second | 20 requests/second |
| Simulated max concurrency | 10 | 5 |
| Failure cases | 429, optional Retry-After | 503, timeouts |

These limits are simulated test contracts, not claims about real providers.

## Core synchronization workflow
1. Create a sync run for one provider and record its state.
2. Fetch all pages/cursors with HTTPX, respecting provider constraints.
3. Validate and normalize records with Pydantic.
4. Upsert by unique `(provider_id, external_id)`; distinguish inserted, updated, unchanged, invalid.
5. Reject stale updates according to a documented provider-version/timestamp policy.
6. Reconcile missing listings **only after a complete, successful full snapshot**; never mark records sold merely because a partial sync failed.
7. Persist run counts, errors, checkpoints, and finish status for audit and UI.

## Data model (initial)
- `providers`: identity, adapter configuration, enabled status.
- `vehicles`: normalized physical vehicle attributes where appropriate; avoid premature cross-provider identity matching.
- `provider_listings`: external IDs, vehicle references, price, availability, source version/timestamp, last-seen run.
- `sync_runs`: provider, start/end timestamps, status, counts, checkpoint metadata.
- `sync_errors`: run, external listing reference, error category, safe diagnostic details.

Enforce foreign keys, check constraints (nonnegative price/mileage), and unique `(provider_id, external_id)`. Make database writes transactional and replay-safe.

## API (proposed)
- `GET /api/vehicles` and `GET /api/vehicles/{id}`
- `GET /api/providers`
- `POST /api/sync-runs`
- `GET /api/sync-runs` and `GET /api/sync-runs/{id}`
- `GET /api/sync-runs/{id}/errors`
- `POST /api/sync-runs/{id}/retry` (only eligible retry cases)

## Seed scenarios
- Baseline: 200 listings (100 per provider).
- Price changes: 10 listings.
- Availability changes: 5 sold listings.
- New inventory: 10 listings.
- Missing from full snapshot: 5 listings (apply explicit reconciliation policy).
- Invalid payloads: 3 records.
- Additional tests: duplicate records, stale updates, 429, 503, timeout, worker interruption, overlapping sync requests.

Scenario fixtures must be deterministic and independently resettable.

## Technology and architecture
- Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PostgreSQL, HTTPX, pytest.
- Add Redis + Celery when introducing durable background processing; avoid them in the first synchronous end-to-end slice unless necessary.
- Shared rate limiting: Redis + atomic Lua when multiple workers are introduced; start with bounded local concurrency for a single worker.
- Minimal React + Vite + Tailwind dashboard after backend workflow and tests.
- Docker Compose is the **primary deployment target**.
- Structure as a modular monolith with API, worker, and mock-provider processes; avoid unnecessary microservices.

## Cloud portability (later, optional)
| Local | AWS | Azure |
|---|---|---|
| API/worker containers | ECS Fargate | Container Apps |
| PostgreSQL | RDS PostgreSQL | Azure Database for PostgreSQL |
| Redis/Celery | ElastiCache/Redis or adapt queue to SQS | Azure Managed Redis or adapt to Service Bus |
| Frontend | S3 + CloudFront | Static Web Apps |
| Logs | CloudWatch | Azure Monitor |

Use environment-based configuration, health/readiness endpoints, structured logs, graceful shutdown, and migrations. Cloud messaging substitutions require adapter work; portability does **not** mean infrastructure is identical. Prefer temporary/on-demand cloud tests to avoid ongoing cost.

## Milestones and acceptance criteria
### Iteration 001 — Dataset and provider contracts
- Deterministic generator with a fixed seed/reference date.
- Exactly 100 records per provider, 20 per manufacturer, 50 new/50 Jahreswagen per provider.
- Validate realistic vehicle combinations, dates, prices, and identifiers.
- Mock Provider A and B endpoints with distinct schemas/pagination.
- Automated tests verify counts, schema mapping, pagination, and repeatability.

### Iteration 002 — Inventory persistence and first sync
- Alembic schema, FastAPI inventory endpoints, provider adapter.
- One complete provider sync persists records; repeating it creates no duplicates.
- Tests for inserts, updates, unchanged, invalid and stale records.

### Iteration 003 — Jobs and resilience
- Background processing, retries/backoff, bounded concurrency, rate limits.
- Durable progress tracking, crash/replay handling, overlapping-run policy.

### Iteration 004 — Reconciliation and observability
- Safe full-snapshot reconciliation, failure injection, structured logs, metrics.
- Automated failure and recovery tests.

### Iteration 005 — Minimal UI and packaging
- Dashboard with inventory, sync progress, errors, scenario controls.
- One-command Docker Compose startup, README, architecture diagram, demo script.
- Document AWS and Azure deployment paths; actual cloud deployment optional.

## Non-goals for v1
Live marketplace scraping, real provider credentials, real VINs, ML-based pricing, cross-provider vehicle identity matching, payments, auctions, multi-tenant authorization, Kubernetes, and always-on cloud hosting.

## Definition of done
A reviewer can clone the repository, start it locally, run deterministic sync scenarios, inspect real database-backed inventory changes, and verify via automated tests that failures do not silently corrupt inventory.

# Architecture and domain contracts

See the [target architecture](../architecture.md) and [provider contracts](../provider-contracts.md).

## Canonical listing fields

`provider_id`, `external_id`, `manufacturer`, `model`, `model_year`, `vehicle_type`, `first_registration` (nullable for new cars), `mileage_km`, `fuel_type`, `transmission`, `price_amount`, `currency`, `availability`, `provider_updated_at`, `ingested_at`.

Recommended availability values: `AVAILABLE`, `RESERVED`, `SOLD`. Store provider-specific source fields separately where needed. Prefer integer cents or `Decimal` for monetary values, never binary floating-point.

## Core synchronization workflow

1. Create a sync run for one provider and record its state.
2. Fetch all pages/cursors with HTTPX, respecting provider constraints.
3. Validate and normalize records with Pydantic.
4. Upsert by unique `(provider_id, external_id)`; distinguish inserted, updated, unchanged, invalid.
5. Reject stale updates according to a documented provider-version/timestamp policy.
6. Reconcile missing listings **only after a complete, successful full snapshot**; never mark records sold merely because a partial sync failed.
7. Persist run counts, errors, checkpoints, and finish status for audit and UI.

Before implementing reconciliation, agree on snapshot consistency, invalid-record handling, missing-listing semantics, equal timestamps and conflicting duplicates, and overlapping-run policy. These decisions remain open.

## Data model (initial)

See the [iteration 004 database design](database-design.md) for the agreed initial table responsibilities and constraints.

- `providers`: identity, adapter configuration, enabled status.
- `vehicles`: normalized physical vehicle attributes where appropriate; avoid premature cross-provider identity matching.
- `provider_listings`: external IDs, vehicle references, price, availability, source version/timestamp, last-seen run.
- `sync_runs`: provider, start/end timestamps, status, counts, checkpoint metadata.
- `sync_errors`: run, external listing reference, error category, safe diagnostic details.

Enforce foreign keys, check constraints (nonnegative price/mileage), and unique `(provider_id, external_id)`. Make database writes transactional and replay-safe.

Use database-backed idempotency keys for operations that can be retried, including sync initiation and worker execution. Define each key's scope, ownership, retention, payload-conflict behavior, and in-progress/recovery semantics during database design. Enforce uniqueness with database constraints and coordinate operation state and effects transactionally so concurrent retries cannot duplicate work. The listing identity constraint remains separate from an operation idempotency key; independent scheduled syncs must not be suppressed as replays. Test repeated and concurrent requests, conflicting reuse, and interruption/recovery.

## API (proposed)

- `GET /api/vehicles` and `GET /api/vehicles/{id}`
- `GET /api/providers`
- `POST /api/sync-runs`
- `GET /api/sync-runs` and `GET /api/sync-runs/{id}`
- `GET /api/sync-runs/{id}/errors`
- `POST /api/sync-runs/{id}/retry` (only eligible retry cases)

## Cloud portability (later, optional)

| Local                 | AWS                                     | Azure                                       |
| --------------------- | --------------------------------------- | ------------------------------------------- |
| API/worker containers | ECS Fargate                             | Container Apps                              |
| PostgreSQL            | RDS PostgreSQL                          | Azure Database for PostgreSQL               |
| Redis/Celery          | ElastiCache/Redis or adapt queue to SQS | Azure Managed Redis or adapt to Service Bus |
| Frontend              | S3 + CloudFront                         | Static Web Apps                             |
| Logs                  | CloudWatch                              | Azure Monitor                               |

Use environment-based configuration, health/readiness endpoints, structured logs, graceful shutdown, and migrations. Cloud messaging substitutions require adapter work; portability does **not** mean infrastructure is identical. Prefer temporary/on-demand cloud tests to avoid ongoing cost.

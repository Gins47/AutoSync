# AutoSync — Agent Working Instructions

## Mission
Implement the AutoSync project described in `PROJECT.md` as an interview-ready, production-style **Python backend** PoC. Read `PROJECT.md` before making architectural or domain changes. Do not expand the product scope without approval.

## Priorities
1. Correct business behavior and data integrity.
2. Reproducible local Docker Compose workflow.
3. Tests for business rules and failure cases.
4. Reliable integration patterns and clear observability.
5. Small functional UI.
6. AWS/Azure deployment readiness, **not** immediate cloud provisioning.

## Working style
- Work in small, reviewable iterations; explain the business rule and acceptance criteria before implementation.
- Prefer a working vertical slice over speculative abstractions.
- Use established Python libraries and simple, explicit code.
- Before introducing infrastructure, explain the failure mode it solves and the simpler alternative.
- Do not silently add features, change provider contracts, or invent production market data.
- Summarize changed files, how to run tests, trade-offs, and remaining risks after each iteration.

## Stack
Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PostgreSQL, HTTPX, pytest. Add Redis/Celery for asynchronous durable processing in a later milestone. Minimal React/Vite frontend. Docker Compose first.

## Domain invariants
- Two providers, **100 baseline listings each**; 20 per manufacturer: BMW, Audi, Mercedes-Benz, Tesla, Volkswagen.
- Per provider: 50 `NEUWAGEN`, 50 `JAHRESWAGEN`.
- Deterministic synthetic records; fixed reference date; no real VINs or personal information.
- Unique listing key: `(provider_id, external_id)`.
- A listing is not automatically the same as a physical vehicle; do not merge across providers by model/name.
- Use `Decimal` or integer cents for money; validate nonnegative price and mileage.
- New vehicles have plausible registration/mileage; Jahreswagen have plausible first-registration dates.
- Never regress inventory state with stale provider updates.
- Never infer a sold listing from a missing record in an incomplete sync.
- Replaying a sync or task must not duplicate listings or corrupt counts.

## Provider adapters
- Provider A: page/size pagination; `price_eur`, `mileage_km`, uppercase availability; simulated 50 RPS/10 concurrency.
- Provider B: cursor pagination; nested price/odometer, lowercase availability; simulated 20 RPS/5 concurrency.
- Normalize provider payloads at adapter boundaries. Keep canonical domain models provider-agnostic.
- Retry only transient errors (429, 503, timeouts) with bounded exponential backoff and jitter; honor `Retry-After` where provided.
- Bound concurrency and document whether limits are process-local or distributed. Never claim a process-local semaphore enforces a global limit.

## Testing expectations
- Start with focused unit tests for validation, normalization, transitions, and reconciliation.
- Add integration tests for SQL constraints, idempotent upserts, pagination, and sync-run state.
- Test duplicates, stale events, invalid records, partial snapshots, timeouts, 429/503, overlapping runs, and worker interruption as the corresponding features are added.
- Use seeded deterministic fixtures; tests must not require live external APIs or cloud credentials.
- Do not claim tests passed unless executed; report commands and actual results.

## Implementation boundaries
- Keep HTTP handlers thin; domain logic in services; persistence in repositories/adapters.
- Explicit database transactions and meaningful constraints are preferred to application-only checks.
- Keep secrets out of source control; provide `.env.example`.
- Structured logs should include provider and sync-run identifiers; avoid sensitive data.
- Provide health/readiness endpoints and graceful shutdown when processes are introduced.
- Avoid unnecessary microservices, Kubernetes, and cloud resources for v1.

## Iteration order
1. Deterministic dataset + mock provider contracts.
2. Database schema + first complete sync.
3. Durable background jobs, rate limiting, retries, recovery.
4. Safe reconciliation, observability, failure tests.
5. Minimal dashboard, Docker Compose, README and cloud deployment notes.

## Completion checklist for every change
- [ ] Matches `PROJECT.md` scope and invariants.
- [ ] Appropriate tests added/updated and run.
- [ ] Migration provided for schema changes.
- [ ] Local startup and seed/reset instructions remain accurate.
- [ ] Error handling and retry semantics documented.
- [ ] No secrets, real VINs, or unverifiable pricing claims.

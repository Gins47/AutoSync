# Coding and working standards

- No function exceeds 50 lines of code. Keep functions focused and use type annotations wherever possible. Add short, focused function comments where they improve readability; avoid comments that merely repeat the code.
- Prefer established libraries, simple explicit code and working vertical slices over speculative abstractions. Keep HTTP handlers thin, business rules in services and persistence in repositories/adapters.
- Use explicit database transactions and meaningful constraints; provide migrations for schema changes. Keep secrets out of source control and provide `.env.example`.
- Keep startup and seed/reset instructions accurate; document error handling and retry semantics. Provide health/readiness endpoints and graceful shutdown. Structured logs include provider and sync-run identifiers without sensitive data.
- Work in small, reviewable checkpoints. Explain the business rule and acceptance criteria before implementation; discuss changes to an agreed checkpoint before implementing them. Summarize changed files, commands and actual test results, trade-offs and remaining risks afterward.

## Testing

Prefer focused end-to-end feature tests over many overlapping tests. Add unit tests for shared functions used by multiple callers where useful, and for isolated business rules or failure cases when clearer or more practical to verify independently. Add integration coverage for SQL constraints, idempotent upserts, pagination and sync-run state as features arrive. Cover duplicates, stale events, invalid records, partial snapshots, timeouts, 429/503, overlapping runs and worker interruption as applicable. Use deterministic seeded fixtures; tests must not require live APIs or cloud credentials. Never claim tests passed unless executed.

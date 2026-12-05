# Iteration 004 — AutoSync Database and Domain Models

The [database design](../architecture/database-design.md) records agreed table responsibilities and integrity rules; operation-key lifecycle and detailed schema decisions remain open.

- [ ] Design PostgreSQL tables for providers, vehicles, provider listings, sync runs, and sync errors.
- [ ] Implement SQLAlchemy models and Alembic migrations.
- [ ] Add unique constraints, foreign keys, and indexes.
- [ ] Design database-backed operation idempotency keys, including scope, retention, conflict and recovery semantics; add the necessary migration and uniqueness constraints. Keep listing identity separate from operation identity.
- [ ] Implement basic repository methods.
- [ ] Add integration tests.
- [ ] Verify key uniqueness and concurrent claims against PostgreSQL, including conflicting reuse.

**Acceptance criteria:** Migrations apply successfully and repository tests verify data integrity.

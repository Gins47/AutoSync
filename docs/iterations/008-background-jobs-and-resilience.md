# Iteration 008 — Background Jobs and Resilience

- [ ] Integrate Celery and Redis.
- [ ] Execute synchronizations in background workers.
- [ ] Add retry policies with exponential backoff and jitter.
- [ ] Handle HTTP 429, HTTP 503, and timeouts.
- [ ] Implement provider-specific distributed rate limiting where needed.
- [ ] Add idempotency and worker recovery tests.
- [ ] Carry the operation idempotency key through worker retries and verify redelivery and concurrent execution do not duplicate effects.

**Acceptance criteria:** Synchronizations remain reliable under simulated provider failures and concurrent execution.

Include periodic scheduling and agree schedule configuration and overlapping-run policy before implementation. Enforce the [outbound provider limits](../provider-contracts.md), including retries and shared enforcement across workers.

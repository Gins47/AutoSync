# Iteration 006 — Inventory Synchronization

- [ ] Implement sync-run tracking.
- [ ] Implement transactional upserts.
- [ ] Apply operation idempotency keys to synchronization and coordinate recorded operation state with database effects; distinguish retries from independent runs.
- [ ] Detect new and updated listings.
- [ ] Detect price, mileage, and availability changes.
- [ ] Handle duplicates and stale updates.
- [ ] Add synchronization workflow tests.
- [ ] Verify repeated and concurrent operations do not duplicate effects and interrupted operations can recover safely.

**Acceptance criteria:** Running synchronization repeatedly does not create duplicate listings or overwrite newer data with stale records.

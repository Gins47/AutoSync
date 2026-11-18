# Iteration 007 — Reconciliation and Failure Safety

- [ ] Detect missing listings only after a complete successful provider snapshot.
- [ ] Preserve existing inventory when a provider fails or returns incomplete data.
- [ ] Handle malformed records.
- [ ] Record synchronization errors.
- [ ] Support safe retries.
- [ ] Limit retries to transient 429, 503 and timeout failures, using bounded exponential backoff and jitter and honoring `Retry-After`; count retries against provider limits.

**Acceptance criteria:** Failed or incomplete synchronizations never incorrectly remove or mark existing listings as sold.

Agree completeness, invalid-record handling, missing-listing semantics, equal timestamps and duplicate conflicts before implementing reconciliation.

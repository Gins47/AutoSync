# Iteration 005 — Provider Adapters and Normalization

- [ ] Implement HTTPX-based clients for both providers.
- [ ] Handle pagination.
- [ ] Normalize provider-specific schemas into a common vehicle model.
- [ ] Validate incoming data.
- [ ] Implement timeouts and basic HTTP error handling.
- [ ] Apply the [provider-specific request-rate and concurrency limits](../provider-contracts.md) from the first outbound calls; test and document the initial single-process scope.

**Acceptance criteria:** AutoSync can retrieve and normalize the complete inventories from both providers.

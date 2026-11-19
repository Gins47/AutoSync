# Mock provider contracts

| Behavior                  | Provider A                      | Provider B                   |
| ------------------------- | ------------------------------- | ---------------------------- |
| Pagination                | Page/size                       | Cursor                       |
| Price payload             | `price_eur`                     | `price: {amount, currency}`  |
| Mileage payload           | `mileage_km`                    | `odometer: {value, unit}`    |
| Availability              | `AVAILABLE`, `RESERVED`, `SOLD` | `active`, `reserved`, `sold` |
| Simulated limit           | 50 requests/second              | 20 requests/second           |
| Simulated max concurrency | 10                              | 5                            |
| Failure cases             | 429, optional Retry-After       | 503, timeouts                |

These limits are simulated test contracts, not claims about real providers.

Normalize payloads at adapter boundaries. Retry only transient errors (429, 503 and timeouts), using bounded exponential backoff and jitter; honor `Retry-After` when provided.

The worker must independently limit outbound calls to each provider to at most **25 requests per second** and **10 concurrent connections**, including retries. Apply the lower of these worker limits and the provider's simulated limits: Provider A therefore allows up to 25 requests/second and 10 concurrent connections; Provider B allows up to 20 requests/second and 5 concurrent connections. A concurrency bound alone does not enforce a request rate. Limits must be shared across workers when multiple workers are used; document any single-worker, process-local implementation.

Both providers load deterministic synthetic JSON datasets and support controlled inventory mutations in later iterations. Contract tests cover pagination, schemas, limits and configured failure responses.

The [seed-data specification](seed-data-specification.md) defines the dataset envelopes, listing fields, dealer and location rules, examples, and deterministic generation. Provider A's seed listings are flat; Provider B's are nested, with `pricing` and `vehicle.odometer`. The existing proposed HTTP contract above uses `price` and top-level `odometer` for Provider B. Whether the API should expose the seed shape or transform it is an open contract decision; resolve it before implementing the Provider B API. Seed-file structure alone does not change the HTTP contract.

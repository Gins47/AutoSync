# Mock provider contracts

| Behavior                  | Provider A                      | Provider B                   |
| ------------------------- | ------------------------------- | ---------------------------- |
| Pagination                | Page/size                       | Cursor                       |
| Price payload             | `price_eur`                     | `pricing: {amount, currency}` |
| Mileage payload           | `mileage_km`                    | `vehicle.odometer: {value, unit}` |
| Availability              | `AVAILABLE`, `RESERVED`, `SOLD` | `active`, `reserved`, `sold` |
| Simulated limit           | 50 requests/second              | 20 requests/second           |
| Simulated max concurrency | 10                              | 5                            |
| Failure cases             | 429, optional Retry-After       | 503, timeouts                |

These limits are simulated test contracts, not claims about real providers.

Normalize payloads at adapter boundaries. Retry only transient errors (429, 503 and timeouts), using bounded exponential backoff and jitter; honor `Retry-After` when provided.

The worker must independently limit outbound calls to each provider to at most **25 requests per second** and **10 concurrent connections**, including retries. Apply the lower of these worker limits and the provider's simulated limits: Provider A therefore allows up to 25 requests/second and 10 concurrent connections; Provider B allows up to 20 requests/second and 5 concurrent connections. A concurrency bound alone does not enforce a request rate. Limits must be shared across workers when multiple workers are used; document any single-worker, process-local implementation.

Both providers load deterministic synthetic JSON datasets and support controlled inventory mutations in later iterations. Contract tests cover pagination, schemas, limits and configured failure responses.

The [seed-data specification](seed-data-specification.md) defines the dataset envelopes, listing fields, dealer and location rules, examples, and deterministic generation. Provider A's HTTP listings use the flat seed shape; Provider B's HTTP listings expose the nested seed shape directly, with `pricing` and `vehicle.odometer`.

### Mock inventory endpoints

- Provider A: `GET /vehicles?page=1&size=20` returns `vehicles`, `page`, `size`, `total`, and `has_more`. Pages start at 1; `size` is 1–100. Pages beyond the end are empty.
- Provider B: `GET /vehicles?size=20` returns `vehicles` and `next_cursor`. Pass the returned opaque cursor as `cursor` to fetch the next page; a null cursor marks the end. `size` is 1–100; malformed or out-of-range cursors return 400.
- Each service reads its own baseline JSON on first use. The listing schemas are exposed in each FastAPI OpenAPI document. Health requests are not rate-limited.

The mocks enforce a rolling one-second request limit and a concurrent request-handler limit **per process**. Excess traffic receives 429 with `Retry-After: 1`. These are not distributed limits and do not model TCP connection counts; multiple processes each have their own allowance. The concurrency count covers request handling until the response is produced, not the complete streaming of its body.

For local failure testing, set `MOCK_FAILURE` to `429` or `503` to make inventory requests return that status. Set it to `timeout` to delay inventory responses by `MOCK_TIMEOUT_SECONDS` (default 5 seconds); a client times out only if its timeout is shorter than the delay. A simulated 429 includes `Retry-After: 1`. Clear `MOCK_FAILURE` for normal operation. These controls do not alter the baseline datasets.

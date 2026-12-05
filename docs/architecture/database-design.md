# AutoSync database design

This document records the agreed initial design for [iteration 004](../iterations/004-autosync-database-and-domain-models.md). Field lists describe the intended data, not a final migration; names, nullability, indexes, and deletion rules still need to be specified.

## Records and relationships

- **Providers** identify the inventory source and hold its enabled state and configuration.
- **Vehicles** hold normalized attributes: VIN, manufacturer, model, model year, vehicle type, first registration, mileage, fuel type, and transmission. First registration may be null for new cars.
- **Dealers** hold a provider-scoped external dealer ID and name. Each dealer belongs to one provider.
- **Provider listings** associate a provider and its external listing ID with a vehicle and dealer. They hold price, currency, availability, provider update time, ingestion time, and the last-seen sync run. Vehicle location belongs to the listing: city, postal code, state, country, and optional coordinates.
- **Sync runs** each represent one execution for one provider. They hold a UUID, status, retry count, start and finish times, counts, and checkpoint metadata.
- **Per-run listing outcomes** identify which listings were inserted, updated, or unchanged in a run. They allow a recovering worker to identify progress from earlier attempts; their exact representation remains to be designed.
- **Sync errors** belong to a run and record an error category, safe diagnostic details, and an external listing reference where available.
- **Operation keys** record retryable operation identity and state, separately from listing identity. Their lifecycle remains to be agreed below.

Initially, a vehicle record represents at most one provider listing; do not merge vehicles across providers based on VIN. The seed data does not provide a dealer street address, and a vehicle's location can differ from a dealer's registered address.

## First schema draft: providers and dealers

These two tables are the first small review checkpoint. The responsibilities and uniqueness rules are agreed; column types, nullability, and deletion behavior below are proposals for review, not a final migration.

### `providers`

| Column | Proposed PostgreSQL type | Purpose |
| --- | --- | --- |
| `id` | `bigint`, primary key | Internal provider identity. |
| `code` | `text`, required, unique | Stable code such as `provider_a` or `provider_b`. |
| `name` | `text`, required | Human-readable provider name. |
| `enabled` | `boolean`, required | Whether AutoSync can initiate syncs for this provider. |
| `config` | `jsonb`, required | Non-secret adapter configuration; exact contents remain open. |

### `dealers`

| Column | Proposed PostgreSQL type | Purpose |
| --- | --- | --- |
| `id` | `bigint`, primary key | Internal dealer identity. |
| `provider_id` | `bigint`, required foreign key to `providers.id` | Provider that supplied the dealer. |
| `external_id` | `text`, required | Dealer ID supplied by that provider. |
| `name` | `text`, required | Dealer name supplied by the provider. |

The pair `(provider_id, external_id)` is unique. The same external dealer ID can occur under another provider. A provider can have many dealers. Vehicle location is stored with the listing, not here.

For review: use nonempty `code`, `external_id`, and `name` values; restrict deletion of a provider while dependent records exist; and use a composite relationship where needed to ensure a listing references a dealer belonging to its provider. Exact configuration storage, defaults, and constraint names remain open.

## Agreed integrity rules

- A listing is unique by `(provider_id, external_id)`; a dealer is unique by `(provider_id, external_id)`.
- VIN is stored but is not a unique cross-provider identity.
- Store price in integer cents, with currency; price and mileage must be nonnegative.
- Enforce foreign keys. A listing's dealer and last-seen run, when present, must belong to the same provider as the listing.
- A sync run belongs to one provider and can have multiple errors.
- Use transactions for related writes. Listing identity and operation idempotency are distinct: independent scheduled syncs must not be suppressed as retries.

## Decisions before implementation

- Define the operation key's scope and owner, retention, payload comparison and conflicting reuse, in-progress behavior, and interruption recovery. Specify how operation state and database effects are coordinated transactionally, including concurrent claims.
- Decide exact field types, required and nullable fields, deletion rules, indexes, and which provider-specific fields to retain separately.
- Define timeout configuration, claim ownership and renewal, exact retry counting under concurrency, and initial count and checkpoint fields. Do not infer cross-provider vehicle identity.

## Sync run lifecycle

- When a sync is requested, create a UUID for that provider's run and persist it with status `CREATED`.
- When a worker picks up the run, mark it `IN_PROGRESS` before fetching provider data. Retries and redeliveries use the same run UUID.
- Track the number of retries, including recovery after a worker crash. Configure the maximum through an environment variable, defaulting to 5; the initial attempt has retry count 0. Exact counting under concurrent recovery remains to be designed.
- A worker can take over a run after its sync timeout, initially agreed as 5 seconds. Give each claim an ownership token; a replacement claim receives a new token. Each write must verify current ownership transactionally so an earlier worker cannot commit changes after takeover, including if it resumes after the timeout. Renewal and the exact claim mechanism remain open.
- Record which listings were updated in each run, and distinguish unchanged listings; a successful run can have no updates.
- Fetch provider data outside database transactions. After receiving data, use short transactions that verify worker ownership and commit each listing's changes and its outcome together, so a crash cannot record progress without the corresponding effect, or vice versa. A new worker can consult these outcomes when recovering a run. Whether it can safely skip provider records also depends on snapshot consistency, timestamps, and duplicate handling, which remain open.
- Provider HTTP requests must have a timeout, configured separately from the worker ownership timeout. Its value and configuration remain to be agreed; provider timeout failures are eligible for bounded retry under the provider contracts.
- Mark a successful run `COMPLETE`. Mark a run `FAILED` when it fails and its retry limit has been reached. Treatment of non-retryable failures still needs to be defined.

The run UUID identifies an existing run. Deduplicating repeated requests to create a run may require a separate caller-supplied operation key; its scope and lifecycle remain open.

The decisions on snapshot completeness, invalid records, missing listings, equal timestamps, conflicting duplicates, and overlapping runs remain open as described in the [domain contracts](ARCHITECTURE.md). They must be agreed before implementing reconciliation.

# Iteration roadmap

Implement only the selected iteration. Work in small reviewable checkpoints; explain the business rule and acceptance criteria before implementation, and discuss changes to an agreed checkpoint. Checkboxes are planned work. Iteration 001 is the next implementation step.

1. [Development Environment and Project Initialization](001-development-environment-and-project-initialization.md) — All three Python applications start independently, and PostgreSQL/Redis health checks pass.
2. [Synthetic Vehicle Data Generation](002-synthetic-vehicle-data-generation.md) — Repeated generation with the same seed produces identical datasets, and all 200 records pass validation.
3. [Mock Provider APIs](003-mock-provider-apis.md) — Both provider APIs independently serve all their listings through their respective pagination mechanisms.
4. [AutoSync Database and Domain Models](004-autosync-database-and-domain-models.md) — Migrations apply successfully and repository tests verify data integrity.
5. [Provider Adapters and Normalization](005-provider-adapters-and-normalization.md) — AutoSync can retrieve and normalize the complete inventories from both providers.
6. [Inventory Synchronization](006-inventory-synchronization.md) — Running synchronization repeatedly does not create duplicate listings or overwrite newer data with stale records.
7. [Reconciliation and Failure Safety](007-reconciliation-and-failure-safety.md) — Failed or incomplete synchronizations never incorrectly remove or mark existing listings as sold.
8. [Background Jobs and Resilience](008-background-jobs-and-resilience.md) — Synchronizations remain reliable under simulated provider failures and concurrent execution.
9. [AutoSync REST API](009-autosync-rest-api.md) — All core AutoSync workflows are accessible through documented REST endpoints.
10. [React Dashboard](010-react-dashboard.md) — The frontend starts independently, and a user can demonstrate the complete synchronization workflow from the browser.
11. [Observability and End-to-End Testing](011-observability-and-end-to-end-testing.md) — The complete workflow is reproducible and failures can be diagnosed through logs and recorded sync-run data.
12. [Containerization and Deployment Preparation](012-containerization-and-deployment-preparation.md) — The complete project can be started reproducibly through Docker Compose and is ready for a future cloud deployment iteration.

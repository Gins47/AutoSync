# AutoSync agent instructions

Read [PROJECT.md](PROJECT.md), [architecture](docs/architecture.md), [domain contracts](docs/architecture/ARCHITECTURE.md), [provider contracts](docs/provider-contracts.md), [coding standards](docs/Coding-standard.md), [stack](docs/Tech-stack.md), and the relevant [iteration](docs/iterations/README.md). Do not expand scope or change provider contracts without discussion.

Implement only the selected iteration; do not scaffold future components. Keep projects independent, share no internal Python code between providers and AutoSync, and communicate through documented HTTP APIs. AutoSync API and worker share a project but run separately. Use local uv environments; run PostgreSQL and Redis in Compose. Work in reviewable checkpoints: explain the business rule and acceptance criteria first, discuss changes to agreed checkpoints, and summarize changes, actual test results, trade-offs and risks afterward.

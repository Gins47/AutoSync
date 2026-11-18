# AutoSync project

AutoSync is a portfolio proof of concept demonstrating production-style backend correctness, reliability and observability through synchronization of synthetic vehicle listings from two mock providers. The scope, data rules, scenarios and non-goals are in [project scope](docs/project/SCOPE.md).

The target is a monorepo of four independently managed projects: AutoSync API and worker, Provider A, Provider B, and a React frontend. See [architecture](docs/architecture.md), [domain and synchronization rules](docs/architecture/ARCHITECTURE.md), and [provider contracts](docs/provider-contracts.md).

Development uses independent local uv environments on macOS and the existing Compose configuration for PostgreSQL 18 and Redis; full application containerization is a later milestone. See the [technology stack](docs/Tech-stack.md) and [coding standards](docs/Coding-standard.md).

The [12-iteration roadmap](docs/iterations/README.md) moves from environment setup through deterministic datasets, providers, persistence, adapters, synchronization, safety, jobs, API, dashboard, observability and deployment preparation. Iteration 001 is the next implementation step.

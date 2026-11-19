# Target architecture

AutoSync is a monorepo with four independently managed projects: `apps/autosync` (FastAPI backend and Celery worker), `apps/provider-a` and `apps/provider-b` (independent FastAPI mock providers), and `apps/web` (React, TypeScript and Vite). The API and worker belong to the same Python project but run as separate processes and may later be deployed as separate containers. Keep HTTP handlers thin, domain rules in services, and persistence in repositories/adapters.

Each Python project has its own `pyproject.toml`, `uv.lock`, `.python-version`, ignored `.venv`, `src/`, `tests/`, and eventual Dockerfile. No root-level uv workspace is used. The frontend owns its `package.json`, npm lockfile and dependencies. Each application owns its configuration, tests and execution commands and is independently buildable and deployable. Applications communicate through documented HTTP APIs; never import another application's internal code or introduce shared application libraries that couple them. Providers A and B are independent of AutoSync's implementation and database. The AutoSync API and worker may share their own project's business logic and run as separate processes. PostgreSQL and Redis serve AutoSync, with Celery handling background work. The frontend calls the AutoSync HTTP API. Provider contracts are specified in [provider contracts](provider-contracts.md); data and workflow invariants are in [architecture and domain contracts](architecture/ARCHITECTURE.md).

## Development and deployment boundaries

On macOS, use local uv virtual environments for Python projects and local Node tooling for the frontend. Use the existing `docker-compose.yaml` for PostgreSQL 18 with pgvector, Redis 8.10.3 and RedisInsight. Dev Containers are deferred. Production-oriented Dockerfiles and full-stack Compose deployment arrive in iteration 012; future AWS/Azure deployment is supported by the design but cloud infrastructure is outside initial implementation. Keep secrets in environment configuration, not source control.

## Intended target structure

This is a target, not an instruction to create future files or placeholder modules. The sample `docs/` entries below are illustrative: the existing [documentation index](PROJECT.md) and domain documents remain authoritative. The `.venv` directories are local and Git ignored.

```text
autosync/
├── apps/
│   ├── autosync/
│   │   ├── pyproject.toml
│   │   ├── uv.lock
│   │   ├── .python-version
│   │   ├── src/autosync/
│   │   │   ├── main.py
│   │   │   ├── api/
│   │   │   │   ├── dependencies.py
│   │   │   │   └── routes/
│   │   │   │       ├── health.py
│   │   │   │       ├── vehicles.py
│   │   │   │       ├── providers.py
│   │   │   │       └── sync_runs.py
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   ├── logging.py
│   │   │   │   └── exceptions.py
│   │   │   ├── domain/
│   │   │   │   ├── vehicle.py
│   │   │   │   ├── provider.py
│   │   │   │   └── sync_run.py
│   │   │   ├── schemas/
│   │   │   ├── db/
│   │   │   │   ├── session.py
│   │   │   │   ├── base.py
│   │   │   │   └── models/
│   │   │   │       ├── vehicle.py
│   │   │   │       ├── provider.py
│   │   │   │       ├── provider_listing.py
│   │   │   │       ├── sync_run.py
│   │   │   │       └── sync_error.py
│   │   │   ├── repositories/
│   │   │   ├── providers/
│   │   │   │   ├── base.py
│   │   │   │   ├── provider_a.py
│   │   │   │   └── provider_b.py
│   │   │   ├── services/
│   │   │   │   ├── inventory_sync.py
│   │   │   │   ├── normalization.py
│   │   │   │   ├── reconciliation.py
│   │   │   │   └── change_detection.py
│   │   │   └── worker/
│   │   │       ├── celery_app.py
│   │   │       └── tasks.py
│   │   ├── migrations/
│   │   │   ├── env.py
│   │   │   └── versions/
│   │   ├── tests/
│   │   │   ├── unit/
│   │   │   ├── integration/
│   │   │   └── e2e/
│   │   ├── alembic.ini
│   │   └── Dockerfile
│   │
│   ├── provider-a/
│   │   ├── pyproject.toml
│   │   ├── uv.lock
│   │   ├── .python-version
│   │   ├── src/provider_a/
│   │   │   ├── main.py
│   │   │   ├── schemas.py
│   │   │   ├── pagination.py
│   │   │   ├── rate_limit.py
│   │   │   └── data/vehicles.json
│   │   ├── tests/
│   │   └── Dockerfile
│   │
│   ├── provider-b/
│   │   ├── pyproject.toml
│   │   ├── uv.lock
│   │   ├── .python-version
│   │   ├── src/provider_b/
│   │   │   ├── main.py
│   │   │   ├── schemas.py
│   │   │   ├── pagination.py
│   │   │   ├── rate_limit.py
│   │   │   └── data/vehicles.json
│   │   ├── tests/
│   │   └── Dockerfile
│   │
│   └── web/
│       ├── src/
│       │   ├── App.tsx
│       │   ├── components/
│       │   ├── pages/
│       │   └── services/api.ts
│       ├── public/
│       ├── package.json
│       ├── package-lock.json
│       ├── vite.config.ts
│       ├── tsconfig.json
│       └── Dockerfile
│
├── scripts/
│   └── generate_vehicles.py
├── infra/
│   ├── aws/
│   └── azure/
├── docs/
│   ├── architecture.md
│   ├── provider-contracts.md
│   ├── sync-workflow.md
│   └── iterations/
├── compose.yaml
├── .env.example
├── .gitignore
├── README.md
├── PROJECT.md
└── AGENTS.md
```

# Technology stack

- Three independent Python 3.12+ projects using uv, FastAPI, Pydantic v2 and pytest; AutoSync additionally uses SQLAlchemy 2.x, Alembic, HTTPX and Celery where appropriate.
- The existing `docker-compose.yaml` runs PostgreSQL 18 with pgvector, Redis 8.10.3 and RedisInsight for local development. Redis and Celery support background jobs in iteration 008. Shared provider rate limiting is required when multiple workers are introduced; Redis with atomic Lua is a planned option. The pgvector extension is available but does not add vector-search functionality to the project scope.
- The independent frontend uses React, TypeScript and Vite. Tailwind remains an optional prior choice to evaluate when the UI is implemented.
- macOS local uv environments and local frontend tooling are used during development; Dev Containers are deferred. Production-oriented application containers and full-stack Compose are planned for iteration 012.

Discuss future stack changes and their trade-offs before implementation. Explain the failure mode and simpler alternative before introducing infrastructure. See [architecture](architecture.md) for deployment boundaries.

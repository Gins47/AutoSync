# AutoSync

Run commands from this directory. Install the project and its development
dependencies with `uv sync`, then start the development server with:

```sh
uv run python -m src
```

The service exposes `GET /health`. Configure its port and PostgreSQL connection
using `PORT` and `DATABASE_URL` in the environment or a local `.env` file; see
`.env.example`. The example database URL is for the local Compose PostgreSQL
service when AutoSync runs on the host. Sessions do not commit automatically;
the caller owns each transaction.

Run the tests with `uv run pytest`.

Alembic uses the same `DATABASE_URL` for migrations. From this directory, check
the current database revision with `uv run alembic current` and apply migrations
with `uv run alembic upgrade head`. Models must inherit from `src.db.base.Base`
and be imported in `migrations/env.py` for autogeneration.

The separate disposable PostgreSQL test container is available on port 55432
for database-backed tests. From this directory, start and stop it with:

```sh
docker compose -f compose.test.yaml up -d --wait
docker compose -f compose.test.yaml down
```

The container stores its database in temporary memory, not the development
database volume. Database-backed tests still need to be configured to use it;
the existing test suite does not connect to this container.

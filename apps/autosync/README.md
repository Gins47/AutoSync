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
the current database revision with `uv run alembic current`. No application
migrations have been created yet. Future SQLAlchemy models must inherit from
`src.db.base.Base` and be imported in `migrations/env.py` for autogeneration.

# AutoSync

Run commands from this directory. Install the project and its development
dependencies with `uv sync`, then start the development server with:

```sh
uv run python -m src
```

The service exposes `GET /health`. Configure its port using `PORT` in the
environment or a local `.env` file; see `.env.example`.

Run the tests with `uv run pytest`.

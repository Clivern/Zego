# Zego — Agent Guide

A FastAPI skeleton with a Vue frontend served by the same app. It is async end to end: async routes, async SQLAlchemy on `aiosqlite`, and Alembic migrations. There are no workers.

## Layout

- `app/main.py`: builds the app, adds the middleware, mounts the routers and serves `web/dist`.
- `app/middleware/`: `Logging` (one line per request and response), `SecurityHeaders` (browser security headers) and `Metrics` (Prometheus counters and histograms by route template). Add middleware here and register it in `create_app`.
- `app/config.py`: settings. `DATABASE_URL` is an async URL: `sqlite+aiosqlite:///` (the default, in `storage/db/`) or `postgresql+psycopg://`. The test suite uses `TEST_DATABASE_URL` when it is set and resets the schema for each test.
- `app/database.py`: the SQLAlchemy `Base`, the async engine, the async session factory and the `get_db` dependency. Repositories and services are `async`; every route is `async def`.
- `app/model/`: tables. Each model is imported in `app/model/__init__.py`.
- `app/repository/`: database access, one module per table. Repositories flush but never commit.
- `app/container.py`: `Services`, one per request, built on the request's session. Each service is a `cached_property`. Routes take it as one parameter, `svc: Svcs`, and call `svc.options.list_all()`. Add a service there when you add a module.
- `app/clients/`: clients for external services, one module per service, such as `stripe.py`. Services call clients. Routes never call a client directly.
- `app/service/`: logic behind the routes. `health.py` holds the readiness checks.
- `app/controller/`: HTTP routes, one module per feature. Each module has its own router `r` with its own prefix, such as `options.py` with `/api/v1/options`. `health.py` has `/_health`, `/_ready` and `/_metrics` with no prefix. `main.py` includes every router. Routes never build services or open sessions themselves.
- `app/exception/`: `AppError` and its subclasses (`NotFound`, `Conflict`). Raise one from a route or service. The handler sends it as `{"errorMessage": message}`, like zyee. Validation errors are 400. `errorMessage` is the first problem's message, so write validator messages without the submitted value. Unhandled errors are 500.
- `app/util/`: small helpers, such as `new_token()` in `security.py`.
- `app/schemas.py`: response models.
- `app/migrations/`: Alembic environment and versions.
- `web/`: the Vue frontend. It calls `/api/v1/` through `web/src/api/`.

## Database migrations

Alembic manages the schema. Migrations live in `app/migrations/versions/`, numbered `0001`, `0002` and so on. Never change the schema with `Base.metadata.create_all` (only test fixtures use it).

When asked to add or change a table, column, index or constraint:

1. Change the model in `app/model/`. A new model must be imported in `app/model/__init__.py`.
2. Add a migration with `make migration name="..."`, then check it: column types, `nullable`, and `server_default` for a non-null column on an existing table.
3. Run `make migrate` and `make test`. `tests/test_migrations.py` fails if the migrations and the models disagree.

## Docstrings

Follow PEP 257 with the Google style for sections.

- Every public module, class, function and method has a docstring, with a one-line summary ending in a period.
- Every function with parameters has an `Args:` section. Every function that returns a value has a `Returns:` section.
- Don't repeat types in `Args:`. Keep entries to a few words.
- `ruff check` enforces these rules on `app/`. `tests/` is exempt.

## Comments

Keep inline comments to a short phrase. Don't explain the design or restate the code.

## Tests

`tests/unit/` has tests of pure code, with no app, database or HTTP. `tests/integration/` has tests that build the app or use the database. Its fixtures are in `tests/integration/conftest.py`. Run `make test-unit` or `make test-integration`.

## Checks

Run `make ci` before you finish. Build the frontend with `make web-build` before you run the server, since the app serves `web/dist`.

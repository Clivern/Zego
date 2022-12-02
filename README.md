# ZEGO

A FastAPI skeleton. One app serves the API under `/api/v1/` and the built Vue frontend. It is async end to end: async routes, async SQLAlchemy on `aiosqlite`, and Alembic migrations. There are no workers.

## What is included

- `GET /_health`: reports that the process is running.
- `GET /_ready`: checks that the database answers.
- `GET /_metrics`: Prometheus metrics. Keep it off the public internet.
- `GET /openapi.json`, `/docs` and `/redoc`: the OpenAPI schema and its interactive pages.
- `GET /api/v1/options`: the rows of the `options` table, shown in a table on the frontend. The first migration seeds them.
- `/`: a blank page with the options table. Other paths fall back to the same page.

## Quick start

Requirements: Python 3.11+, [uv](https://docs.astral.sh/uv/), Node 22+.

```sh
make config        # install Python dependencies
make web-install   # install frontend dependencies
make web-build     # build the frontend into web/dist
make run           # apply migrations, then serve the API and frontend on http://localhost:8000
```

The database is SQLite in `storage/db/` by default. To use PostgreSQL, start the bundled server and set `DATABASE_URL`:

```sh
docker compose up -d postgres
echo 'DATABASE_URL=postgresql+psycopg://zego:zego@127.0.0.1:5432/zego' >> .env
```

To run the test suite against PostgreSQL, create an empty database and set `TEST_DATABASE_URL`. The suite resets its schema on every test.

```sh
TEST_DATABASE_URL=postgresql+psycopg://zego:zego@127.0.0.1:5432/zego_test make test
```

```sh
make migrate                          # apply pending migrations
make migration name="add users"       # write a migration from model changes
```

For frontend work, run `make dev` in one terminal and `make web-dev` in another, then open http://localhost:3000.

## Specs

`specs/test/` holds the API specs as `.feature` files. An agent runs them against a live server. See `specs/test/README.md`.

## Checks

```sh
make ci            # ruff, mypy and pytest
```

## Docker

```sh
docker build -t zego .
docker run -p 8000:8000 zego
```

The container starts with `entry.sh`, which applies migrations and then runs the server with `exec`, so `docker stop` shuts it down cleanly.

## Layout

```
entry.sh               container start: migrations, then the server
app/
  main.py              app factory, middleware, routers, frontend mount
  middleware/          request logging, security headers, Prometheus metrics
  config.py            settings from the environment and .env
  const.py             paths and version
  database.py          SQLAlchemy base, async engine, sessions, get_db
  container.py         Services: one dependency (Svcs) that gives routes their services
  schemas.py           response models
  model/               tables (options)
  repository/          database access per table
  migrations/          Alembic environment and versions
  controller/          one module per feature, each with its own router
    health.py          /_health, /_ready, /_metrics
    options.py         /api/v1/options
  service/
    health.py          readiness checks
    options.py         options logic
web/                   Vue frontend (Vite)
tests/                 API, middleware, OpenAPI and migration tests
specs/test/            API specs (.feature) for running against a live server
```

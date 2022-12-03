# Zego

A FastAPI app with a Vue frontend, served from one process. Async end to end, with Alembic migrations.

## Endpoints

- `GET /_health`: the process is up.
- `GET /_ready`: the database answers.
- `GET /_metrics`: Prometheus metrics. Keep it off the public internet.
- `GET /api/v1/options`: the options table, shown on the frontend.
- `/`: the frontend.

## Run

Requires Python 3.11+, [uv](https://docs.astral.sh/uv/) and Node 22+.

```sh
make config        # Python dependencies
make web-install   # frontend dependencies
make web-build     # build the frontend
make run           # migrate, then serve on http://localhost:8000
```

## Commands

```sh
make ci                          # lint, types and tests
make test-unit                    # unit tests only
make test-integration            # tests that use the app and database
make migrate                     # apply migrations
make migration name="add users"  # create a migration from model changes
make dev                         # API with reload
make web-dev                     # frontend dev server on :3000
```

## Database

SQLite by default, in `storage/db/`. To use PostgreSQL:

```sh
docker compose up -d postgres
echo 'DATABASE_URL=postgresql+psycopg://zego:zego@127.0.0.1:5432/zego' >> .env
```

Tests run against PostgreSQL when `TEST_DATABASE_URL` is set:

```sh
TEST_DATABASE_URL=postgresql+psycopg://zego:zego@127.0.0.1:5432/zego_test make test
```

## Docker

Run the app and PostgreSQL together:

```sh
docker compose up -d --build   # http://localhost:8000
```

Or the image alone:

```sh
docker build -t zego .
docker run -p 8000:8000 zego
```

`entry.sh` runs migrations, then starts the server with `exec`, so `docker stop` shuts it down cleanly.

## Layout

- `app/clients/`: clients for external services. Add one module per service.
- `app/exception/`: application errors and their JSON handler.
- `app/util/`: small helpers.
- `app/controller/`: routes, one module per feature.
- `app/service/`: logic behind the routes.
- `app/repository/`: database access, one module per table.

## Specs

`specs/test/` has the API specs as `.feature` files. See `specs/test/README.md`.

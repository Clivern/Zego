#!/bin/sh
set -eu

# Apply pending migrations, then replace this shell with the server so it receives signals.
.venv/bin/alembic upgrade head
exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

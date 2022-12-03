# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import get_envs
from app.const import BASE_DIR
from app.main import create_app


@pytest.fixture
def db_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    # TEST_DATABASE_URL points the suite at PostgreSQL, e.g. postgresql+psycopg://user@host/zego_test.
    url = os.environ.get("TEST_DATABASE_URL") or f"sqlite+aiosqlite:///{tmp_path / 'test.sqlite3'}"
    monkeypatch.setenv("DATABASE_URL", url)
    get_envs.cache_clear()

    yield url

    get_envs.cache_clear()


@pytest.fixture
def web_dist(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!DOCTYPE html><div id=app></div>")
    (dist / "assets" / "app.js").write_text("console.log('zego')")

    return dist


@pytest.fixture
def migrated(db_url: str) -> str:
    """Reset the test database, then apply every migration to it."""
    config = Config(str(BASE_DIR / "alembic.ini"))
    command.downgrade(config, "base")
    command.upgrade(config, "head")

    return db_url


@pytest.fixture
def app(migrated: str, web_dist: Path) -> FastAPI:
    return create_app(web_dist)


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    # The context manager keeps one event loop for the whole test, so the pool stays valid.
    with TestClient(app) as test_client:
        yield test_client

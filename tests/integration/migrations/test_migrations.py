# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine

from app import model  # noqa: F401  registers the tables on Base.metadata
from app.database import Base


def test_migrations_match_models(migrated: str):
    # Alembic's comparison is sync, so the test uses the sync SQLite driver.
    engine = create_engine(migrated.replace("+aiosqlite", ""))

    with engine.connect() as connection:
        diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)

    engine.dispose()

    assert diff == [], f"migrations and models disagree: {diff}"


def test_options_table_is_seeded(migrated: str):
    engine = create_engine(migrated.replace("+aiosqlite", ""))

    with engine.connect() as connection:
        rows = connection.exec_driver_sql("SELECT key FROM options ORDER BY key").all()

    engine.dispose()

    assert [row[0] for row in rows] == [
        "app.name",
        "app.version",
        "feature.database",
        "feature.workers",
        "log.level",
    ]

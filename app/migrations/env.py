# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Alembic environment: runs migrations against the app's database through an async engine."""

import asyncio

from alembic import context
from sqlalchemy.engine import Connection

from app import model  # noqa: F401  registers the tables on Base.metadata
from app.config import get_envs
from app.database import Base, make_engine


def run(connection: Connection) -> None:
    """Run the migrations on a connection.

    SQLite foreign keys are turned off first, since batch mode rebuilds tables by dropping them.
    SQLite ignores the pragma inside a transaction, so it runs before Alembic opens one.

    Args:
        connection: The connection to migrate, adapted to sync for Alembic.
    """
    if connection.dialect.name == "sqlite":
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()

    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations(url: str) -> None:
    """Open an async engine for the URL and run the migrations on it.

    Args:
        url: The async database URL to migrate.
    """
    engine = make_engine(url)

    async with engine.connect() as connection:
        await connection.run_sync(run)

    await engine.dispose()


url = context.config.get_main_option("sqlalchemy.url") or get_envs().database_url

asyncio.run(run_async_migrations(url))

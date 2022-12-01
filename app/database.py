# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""The database: the SQLAlchemy base, the async engine and the async session factory."""

from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from fastapi import Request
from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

SQLITE_PREFIX = "sqlite+aiosqlite:///"


class Base(DeclarativeBase):
    """Base class for all database models."""


def make_engine(database_url: str) -> AsyncEngine:
    """Create an async database engine. For SQLite, also create the database's parent directory.

    Args:
        database_url: An async SQLAlchemy URL, such as sqlite+aiosqlite:/// or postgresql+asyncpg://.

    Returns:
        The engine.
    """
    if database_url.startswith(SQLITE_PREFIX):
        Path(database_url.removeprefix(SQLITE_PREFIX)).parent.mkdir(parents=True, exist_ok=True)

    engine = create_async_engine(database_url)

    if database_url.startswith(SQLITE_PREFIX):

        @event.listens_for(engine.sync_engine, "connect")
        def enable_foreign_keys(dbapi_connection: Any, _record: Any) -> None:
            """Turn on foreign keys for a new SQLite connection.

            Args:
                dbapi_connection: The new database connection.
                _record: The connection record, unused.
            """
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def make_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Return an async session factory bound to the engine. Objects stay usable after commit.

    Args:
        engine: The engine to bind sessions to.

    Returns:
        The session factory.
    """
    return async_sessionmaker(bind=engine, expire_on_commit=False)


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """Open a session for one request. Commits when the request succeeds, else rolls back.

    Args:
        request: The request, for the app's session factory.

    Yields:
        The session.
    """
    session = request.app.state.session_factory()

    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Readiness checks, run by /_ready. Add a check here when the app gains a dependency."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class Health:
    """Reports whether the app and its dependencies are up."""

    def __init__(self, db: AsyncSession):
        """Set up with the database session.

        Args:
            db: The database session.
        """
        self.db = db

    async def check_database(self) -> None:
        """Run a trivial query to check the database answers."""
        await self.db.execute(text("SELECT 1"))

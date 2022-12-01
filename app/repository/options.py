# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Database access for options. Services decide when to commit."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model import Option


class OptionRepository:
    """Read and write options. Methods flush but never commit."""

    def __init__(self, db: AsyncSession):
        """Set up with the database session.

        Args:
            db: The database session.
        """
        self.db = db

    async def find_by_key(self, key: str) -> Option | None:
        """Return the option with this key, if any.

        Args:
            key: The option's key.

        Returns:
            The option, or None when it does not exist.
        """
        return await self.db.scalar(select(Option).where(Option.key == key))

    async def list_sorted_by_key(self) -> list[Option]:
        """Return all options, sorted by key.

        Returns:
            All options, sorted by key.
        """
        result = await self.db.scalars(select(Option).order_by(Option.key))

        return list(result)

    async def add(self, option: Option) -> None:
        """Stage a new option for saving.

        Args:
            option: The option to add.
        """
        self.db.add(option)
        await self.db.flush()

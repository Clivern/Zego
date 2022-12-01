# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Options: app-wide settings stored in the options table."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.model import Option
from app.repository.options import OptionRepository
from app.schemas import Option as OptionOut


class Options:
    """Reads and writes options."""

    def __init__(self, db: AsyncSession):
        """Set up with the database session.

        Args:
            db: The database session.
        """
        self.db = db
        self.options = OptionRepository(db)

    async def list_all(self) -> list[OptionOut]:
        """Return all options, sorted by key.

        Returns:
            The options as response models.
        """
        options = await self.options.list_sorted_by_key()

        return [OptionOut(key=option.key, value=option.value) for option in options]

    async def find(self, key: str) -> Option | None:
        """Return the option with this key, if any.

        Args:
            key: The option's key.

        Returns:
            The option, or None when it does not exist.
        """
        return await self.options.find_by_key(key)

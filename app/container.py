# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""The request's database session and the services built on it, which routes take as one dependency."""

from functools import cached_property
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.service.health import Health
from app.service.options import Options

DbSession = Annotated[AsyncSession, Depends(get_db)]


class Services:
    """The services a request uses, each made on first use and sharing the request's session.

    Routes take it as `svc: Svcs`.
    """

    def __init__(self, db: DbSession):
        """Set up with the request's database session.

        Args:
            db: The database session.
        """
        self.db = db

    @cached_property
    def health(self) -> Health:
        """Return the health checks service."""
        return Health(self.db)

    @cached_property
    def options(self) -> Options:
        """Return the options service."""
        return Options(self.db)


Svcs = Annotated[Services, Depends()]

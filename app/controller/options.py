# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Options routes under /api/v1/options."""

from fastapi import APIRouter

from app.container import Svcs
from app.schemas import Option

r = APIRouter(prefix="/api/v1/options", tags=["options"])


@r.get("", response_model=list[Option])
async def list_options(svc: Svcs) -> list[Option]:
    """Return the app options from the options table.

    Args:
        svc: The request's services.

    Returns:
        The options, sorted by key.
    """
    return await svc.options.list_all()

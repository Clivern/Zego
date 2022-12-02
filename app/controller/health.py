# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Health and readiness routes for load balancers and orchestrators."""

from fastapi import APIRouter
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.container import Svcs
from app.schemas import Status

r = APIRouter(tags=["health"])


# Keep off the public internet.
@r.get("/_metrics", include_in_schema=False)
def metrics() -> Response:
    """Expose the Prometheus metrics in the text format.

    Returns:
        The metrics.
    """
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@r.get("/_health", response_model=Status)
async def health() -> Status:
    """Report that the process is running.

    Returns:
        A status of ok.
    """
    return Status(status="ok")


@r.get("/_ready", response_model=Status)
async def ready(svc: Svcs) -> Status:
    """Report that the app can reach its database.

    Args:
        svc: The request's services.

    Returns:
        A status of ok when the database answers.
    """
    await svc.health.check_database()

    return Status(status="ok")

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""The FastAPI app: health routes, the feature routers, the database and the web build."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_envs
from app.const import VERSION
from app.controller import health, options
from app.database import make_engine, make_session_factory
from app.middleware.logging import Logging
from app.middleware.metrics import Metrics
from app.middleware.security import SecurityHeaders


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Close the database connections when the app shuts down.

    Args:
        app: The app whose engine is disposed.

    Yields:
        Nothing. The app serves requests while it is yielded.
    """
    yield

    await app.state.engine.dispose()


def create_app() -> FastAPI:
    """Build the FastAPI app with its routes, database and frontend.

    No connection is opened here. The first request or migration does that.

    Returns:
        The app.
    """
    env = get_envs()
    logging.basicConfig(level=env.log_level.upper())
    app = FastAPI(
        title=env.app_name,
        version=VERSION,
        description="ZEGO: an API layer and a Vue frontend in one app.",
        lifespan=lifespan,
    )

    app.state.engine = make_engine(env.database_url)
    app.state.session_factory = make_session_factory(app.state.engine)

    app.include_router(health.r)
    app.include_router(options.r)
    shorten_openapi(app)

    # Added last, so Metrics is the outermost and counts every request.
    app.add_middleware(SecurityHeaders)
    app.add_middleware(Logging)
    app.add_middleware(Metrics)

    # Added after the routers, so the frontend's catch-all never shadows an API route.
    mount_web(app, env.web_dist_path)

    return app


def shorten_openapi(app: FastAPI) -> None:
    """Keep only each operation's prose in the OpenAPI schema, not its Args and Returns sections.

    Args:
        app: The app whose schema is shortened.
    """
    generate = app.openapi

    def openapi() -> dict[str, Any]:
        """Return the schema with shortened operation descriptions.

        Returns:
            The OpenAPI schema.
        """
        schema = generate()

        for path in schema.get("paths", {}).values():
            for operation in path.values():
                if isinstance(operation, dict) and operation.get("description"):
                    prose = operation["description"].split("\n\nArgs:")[0]
                    operation["description"] = prose.split("\n\nReturns:")[0].strip()

        return schema

    app.openapi = openapi  # type: ignore[method-assign]


def mount_web(app: FastAPI, dist: Path) -> None:
    """Serve the built frontend from dist, with index.html for paths that are not files.

    Does nothing if the frontend is not built.

    Args:
        app: The app to mount the frontend on.
        dist: The folder with the built frontend.
    """
    if not (dist / "index.html").exists():
        return

    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def serve_web(path: str) -> FileResponse:
        """Serve a built file, or index.html for a path that is not a file.

        Args:
            path: The requested path.

        Returns:
            The file, or index.html when the path is not a file.

        Raises:
            HTTPException: When the path is under /api/, so unknown API routes answer 404.
        """
        if path.startswith("api/"):
            raise HTTPException(status_code=404)

        file = (dist / path).resolve()

        if path and file.is_file() and file.is_relative_to(dist.resolve()):
            return FileResponse(file)

        return FileResponse(dist / "index.html")


app = create_app()

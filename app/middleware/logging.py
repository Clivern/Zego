# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Request logging middleware."""

import logging
import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger("zego.http")


class Logging:
    """Logs each HTTP request with its status and duration."""

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the app.

        Args:
            app: The ASGI app to wrap.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Log the request, its response status and duration, and any unhandled error.

        Args:
            scope: The ASGI connection scope.
            receive: Receives messages from the client.
            send: Sends messages to the client.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope["method"]
        path = scope["path"]
        started = time.perf_counter()

        async def send_wrapper(message: Message) -> None:
            """Log the response status and pass the message on.

            Args:
                message: The ASGI message being sent.
            """
            if message["type"] == "http.response.start":
                elapsed_ms = (time.perf_counter() - started) * 1000
                logger.info(
                    "response method=%s path=%s status=%s duration_ms=%.1f",
                    method,
                    path,
                    message["status"],
                    elapsed_ms,
                )
            await send(message)

        logger.info("request method=%s path=%s", method, path)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception:
            elapsed_ms = (time.perf_counter() - started) * 1000
            logger.exception(
                "unhandled exception method=%s path=%s duration_ms=%.1f",
                method,
                path,
                elapsed_ms,
            )
            raise

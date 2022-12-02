# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Prometheus metrics middleware."""

import time

from prometheus_client import Counter, Gauge, Histogram
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class Metrics:
    """Records Prometheus metrics for each HTTP request, labeled by route template."""

    REQUESTS = Counter(
        "http_requests_total", "HTTP requests handled", ["method", "route", "status"]
    )
    DURATION = Histogram(
        "http_request_duration_seconds", "Time taken to handle HTTP requests", ["method", "route"]
    )
    IN_PROGRESS = Gauge("http_requests_in_progress", "HTTP requests being handled", ["method"])

    def __init__(self, app: ASGIApp) -> None:
        """Wrap the app.

        Args:
            app: The ASGI app to wrap.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Count the request, time it and record its status.

        Args:
            scope: The ASGI connection scope.
            receive: Receives messages from the client.
            send: Sends messages to the client.
        """
        if scope["type"] != "http" or scope["path"] == "/_metrics":
            await self.app(scope, receive, send)
            return

        method = scope["method"]
        status = 500
        started = time.perf_counter()

        async def send_wrapper(message: Message) -> None:
            """Record the response status and pass the message on.

            Args:
                message: The ASGI message being sent.
            """
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        self.IN_PROGRESS.labels(method).inc()

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            route = route_label(scope)
            self.IN_PROGRESS.labels(method).dec()
            self.REQUESTS.labels(method, route, str(status)).inc()
            self.DURATION.labels(method, route).observe(time.perf_counter() - started)


def route_label(scope: Scope) -> str:
    """Return the matched route's template, such as /api/v1/options, or "unmatched".

    Args:
        scope: The ASGI connection scope.

    Returns:
        The route's path template, or "unmatched" when no route matched.
    """
    route = scope.get("route")

    return getattr(route, "path", None) or "unmatched"

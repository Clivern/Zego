# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Exception handlers that turn errors into JSON responses with an errorMessage field."""

import logging

from fastapi import Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.responses import Response

from app.exception.errors import AppError, NotFound

logger = logging.getLogger("zego.http")

INVALID_REQUEST = "Invalid request."


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Turn an AppError into a JSON error response.

    Args:
        request: The request that raised the error.
        exc: The application error.

    Returns:
        The error as a JSON response.
    """
    # A 4xx is the client's mistake, so info. A 5xx is a server problem, so error.
    log = logger.error if exc.status_code >= 500 else logger.info
    log(
        "app error method=%s path=%s error=%s status=%s message=%s",
        request.method,
        request.url.path,
        type(exc).__name__,
        exc.status_code,
        exc.message,
    )

    return JSONResponse({"errorMessage": exc.message}, status_code=exc.status_code)


async def http_error_handler(request: Request, exc: HTTPException) -> Response:
    """Turn an HTTP error on an API path into a JSON response. Other paths keep FastAPI's.

    Args:
        request: The request that raised the error.
        exc: The HTTP error.

    Returns:
        The error as a JSON response, or FastAPI's response for non-API paths.
    """
    if not request.url.path.startswith("/api/"):
        return await http_exception_handler(request, exc)

    logger.warning(
        "http error method=%s path=%s status=%s detail=%s",
        request.method,
        request.url.path,
        exc.status_code,
        exc.detail,
    )

    # Unknown API routes answer like a missing record.
    detail = NotFound.message if exc.status_code == 404 else exc.detail

    return JSONResponse({"errorMessage": detail}, status_code=exc.status_code)


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Turn a request validation error into a 400 JSON response with the first message.

    Args:
        request: The request that failed validation.
        exc: The validation error.

    Returns:
        The error as a 400 JSON response.
    """
    errors = exc.errors()
    logger.info("validation error method=%s path=%s", request.method, request.url.path)

    message = errors[0]["msg"] if errors else INVALID_REQUEST

    return JSONResponse({"errorMessage": message}, status_code=400)


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Turn an unhandled error into a 500 JSON response with a fixed message.

    Args:
        request: The request that raised the error.
        exc: The error. Logged with its traceback by the logging middleware.

    Returns:
        The error as a 500 JSON response.
    """
    logger.error(
        "unhandled error method=%s path=%s", request.method, request.url.path, exc_info=exc
    )

    return JSONResponse({"errorMessage": "Something went wrong."}, status_code=500)

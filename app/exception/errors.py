# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Application errors. Raise one from a route or service; the handler sends it as JSON."""


class AppError(Exception):
    """An error with an HTTP status and a message that is safe to show a client."""

    status_code: int = 500
    message: str = "Something went wrong."

    def __init__(self, message: str | None = None) -> None:
        """Set the message, or keep the class default.

        Args:
            message: The message to send to the client.
        """
        self.message = message or type(self).message

        super().__init__(self.message)


class NotFound(AppError):
    """The requested resource does not exist."""

    status_code = 404
    message = "Not Found"


class Conflict(AppError):
    """The request clashes with the current state, such as a duplicate."""

    status_code = 409
    message = "Conflict"

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Helpers for models: new IDs and the current UTC time."""

import uuid
from datetime import datetime, timezone


def new_id() -> str:
    """Return a new UUID string.

    Returns:
        A UUID string.
    """
    return str(uuid.uuid4())


def utcnow() -> datetime:
    """Return the current UTC time without timezone info.

    Returns:
        The current time in UTC, with no timezone info.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)

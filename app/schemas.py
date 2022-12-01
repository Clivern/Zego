# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Response models for the API."""

from pydantic import BaseModel


class Status(BaseModel):
    """A health or readiness report."""

    status: str


class Option(BaseModel):
    """A named app option and its value."""

    key: str
    value: str | int | bool

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Database models. Import each model here so Alembic and the app see its table."""

from app.model.option import Option

__all__ = ["Option"]

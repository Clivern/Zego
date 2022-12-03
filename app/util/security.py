# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Security helpers: random tokens."""

import secrets


def new_token() -> str:
    """Return a random URL-safe token.

    Returns:
        A token of 32 random bytes, URL-safe encoded.
    """
    return secrets.token_urlsafe(32)

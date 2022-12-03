# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from app.util.security import new_token


def test_new_token_is_random_and_url_safe():
    first, second = new_token(), new_token()

    assert first != second
    assert len(first) >= 40
    assert all(char.isalnum() or char in "-_" for char in first)

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from app.exception.errors import AppError, Conflict, NotFound


def test_status_comes_from_the_class():
    assert NotFound().status_code == 404
    assert Conflict().status_code == 409
    assert AppError().status_code == 500


def test_default_message_comes_from_the_class():
    assert Conflict().message == "Conflict"


def test_custom_message_overrides_the_default():
    assert Conflict("Email already in use.").message == "Email already in use."

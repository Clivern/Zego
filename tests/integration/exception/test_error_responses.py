# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.exception.errors import Conflict
from app.main import create_app


def build(tmp_path: Path) -> FastAPI:
    # No frontend build, so only the API and the test routes below exist.
    return create_app(tmp_path / "missing")


def test_app_error_becomes_json_with_its_status(tmp_path: Path):
    app = build(tmp_path)

    @app.get("/_conflict")
    def conflict() -> None:
        raise Conflict("Email already in use.")

    with TestClient(app) as client:
        response = client.get("/_conflict")

    assert response.status_code == 409
    assert response.json() == {"errorMessage": "Email already in use."}


def test_app_error_uses_class_default_message(tmp_path: Path):
    app = build(tmp_path)

    @app.get("/_conflict")
    def conflict() -> None:
        raise Conflict()

    with TestClient(app) as client:
        response = client.get("/_conflict")

    assert response.json() == {"errorMessage": "Conflict"}


def test_validation_error_is_400_with_first_message(tmp_path: Path):
    app = build(tmp_path)

    @app.get("/_items")
    def items(limit: int) -> dict[str, int]:
        return {"limit": limit}

    with TestClient(app) as client:
        response = client.get("/_items", params={"limit": "abc"})

    assert response.status_code == 400
    assert response.json() == {
        "errorMessage": "Input should be a valid integer, unable to parse string as an integer",
    }


def test_malformed_json_body_is_400(tmp_path: Path):
    app = build(tmp_path)

    @app.post("/_echo")
    def echo(body: dict[str, int]) -> dict[str, int]:
        return body

    with TestClient(app) as client:
        response = client.post(
            "/_echo", content="{not json", headers={"content-type": "application/json"}
        )

    assert response.status_code == 400
    assert response.json()["errorMessage"]


def test_unhandled_error_is_500_with_fixed_message(tmp_path: Path):
    app = build(tmp_path)

    @app.get("/_boom")
    def boom() -> None:
        raise RuntimeError("secret detail")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/_boom")

    assert response.status_code == 500
    assert response.json() == {"errorMessage": "Something went wrong."}
    assert "secret detail" not in response.text

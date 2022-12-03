# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def test_root_serves_frontend(client: TestClient):
    response = client.get("/")

    assert response.status_code == 200
    assert "<div id=app>" in response.text


def test_client_route_falls_back_to_index(client: TestClient):
    response = client.get("/some/page")

    assert response.status_code == 200
    assert "<div id=app>" in response.text


def test_built_asset_is_served(client: TestClient):
    response = client.get("/assets/app.js")

    assert response.status_code == 200
    assert "zego" in response.text


def test_path_traversal_does_not_leave_dist(client: TestClient, web_dist: Path):
    (web_dist.parent / "secret.txt").write_text("nope")

    response = client.get("/..%2Fsecret.txt")

    assert "nope" not in response.text


def test_without_build_only_api_is_served(migrated: str, tmp_path: Path):
    with TestClient(create_app(tmp_path / "missing")) as client:
        assert client.get("/_health").status_code == 200
        assert client.get("/").status_code == 404

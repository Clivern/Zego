# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from fastapi.testclient import TestClient


def test_health(client: TestClient):
    response = client.get("/_health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_checks_database(client: TestClient):
    response = client.get("/_ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from fastapi.testclient import TestClient


def test_unknown_api_route_is_404_json(client: TestClient):
    response = client.get("/api/v1/missing")

    assert response.status_code == 404
    assert response.json() == {"errorMessage": "Not Found"}

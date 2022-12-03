# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from fastapi.testclient import TestClient


def test_metrics_endpoint_exposes_request_counters(client: TestClient):
    client.get("/_health")

    response = client.get("/_metrics")

    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert 'route="/_health"' in response.text


def test_metrics_endpoint_is_not_counted(client: TestClient):
    client.get("/_metrics")

    response = client.get("/_metrics")

    assert 'route="/_metrics"' not in response.text

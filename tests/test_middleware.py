from fastapi.testclient import TestClient


def test_security_headers_on_api_responses(client: TestClient):
    response = client.get("/api/v1/options")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "strict-transport-security" in response.headers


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


def test_request_is_logged(client: TestClient, caplog):
    with caplog.at_level("INFO", logger="zego.http"):
        client.get("/_health")

    messages = [record.getMessage() for record in caplog.records]
    assert any("request method=GET path=/_health" in message for message in messages)
    assert any("status=200" in message for message in messages)

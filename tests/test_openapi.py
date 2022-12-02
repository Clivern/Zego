from fastapi.testclient import TestClient


def test_openapi_schema_lists_every_route(client: TestClient):
    schema = client.get("/openapi.json").json()

    assert schema["info"]["title"] == "ZEGO"
    assert {"/_health", "/_ready", "/api/v1/options"} <= set(schema["paths"])
    assert "/_metrics" not in schema["paths"]


def test_operations_are_tagged_by_feature(client: TestClient):
    paths = client.get("/openapi.json").json()["paths"]

    assert paths["/api/v1/options"]["get"]["tags"] == ["options"]
    assert paths["/_health"]["get"]["tags"] == ["health"]


def test_descriptions_omit_docstring_sections(client: TestClient):
    paths = client.get("/openapi.json").json()["paths"]

    description = paths["/api/v1/options"]["get"]["description"]
    assert description == "Return the app options from the options table."


def test_docs_pages_are_served(client: TestClient):
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200

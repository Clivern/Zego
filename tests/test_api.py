from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.config import get_envs
from app.main import create_app


def test_health(client: TestClient):
    response = client.get("/_health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_checks_database(client: TestClient):
    response = client.get("/_ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_options_come_from_the_table_sorted_by_key(client: TestClient):
    response = client.get("/api/v1/options")

    assert response.status_code == 200
    keys = [option["key"] for option in response.json()]
    assert keys == sorted(keys)
    assert {"key": "app.name", "value": "Zego"} in response.json()


def test_options_reflect_table_changes(client: TestClient, migrated: str):
    # Writes through a sync driver; the app reads through the async one.
    engine = create_engine(migrated.replace("+aiosqlite", ""))

    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO options (id, key, value, created_at, updated_at) "
                "VALUES ('t1', 'test.key', '\"hello\"', '2026-01-01', '2026-01-01')"
            )
        )

    engine.dispose()

    response = client.get("/api/v1/options")

    assert {"key": "test.key", "value": "hello"} in response.json()


def test_unknown_api_route_is_404_json(client: TestClient):
    response = client.get("/api/v1/missing")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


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


def test_without_build_only_api_is_served(migrated: str, tmp_path: Path, monkeypatch):
    monkeypatch.setenv("WEB_DIST_PATH", str(tmp_path / "missing"))
    get_envs.cache_clear()

    with TestClient(create_app()) as client:
        assert client.get("/_health").status_code == 200
        assert client.get("/").status_code == 404

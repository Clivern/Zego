# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text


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

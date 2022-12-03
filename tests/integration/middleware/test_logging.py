# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

from fastapi.testclient import TestClient


def test_request_is_logged(client: TestClient, caplog):
    with caplog.at_level("INFO", logger="zego.http"):
        client.get("/_health")

    messages = [record.getMessage() for record in caplog.records]
    assert any("request method=GET path=/_health" in message for message in messages)
    assert any("status=200" in message for message in messages)

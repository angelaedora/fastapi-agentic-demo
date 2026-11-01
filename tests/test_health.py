import json

from fastapi.testclient import TestClient

from tasks_api.settings import Settings


def test_health_reports_ok_with_database(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_every_request_is_logged_as_json_with_echoed_request_id(
    client: TestClient, settings: Settings
) -> None:
    response = client.get("/health", headers={"x-request-id": "abc-123"})
    assert response.headers["x-request-id"] == "abc-123"
    assert settings.log_file is not None
    lines = [json.loads(line) for line in settings.log_file.read_text().splitlines()]
    entry = next(line for line in lines if line.get("request_id") == "abc-123")
    assert entry["event"] == "request"
    assert entry["method"] == "GET"
    assert entry["path"] == "/health"
    assert entry["status"] == 200
    assert entry["duration_ms"] >= 0

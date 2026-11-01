from datetime import UTC, datetime

from fastapi.testclient import TestClient


def test_create_returns_201_location_and_defaults(client: TestClient) -> None:
    before = datetime.now(UTC)
    response = client.post("/tasks", json={"title": "  Write README  ", "description": "first"})
    assert response.status_code == 201
    body = response.json()
    assert response.headers["location"] == f"/tasks/{body['id']}"
    assert body["title"] == "Write README"
    assert body["description"] == "first"
    assert body["status"] == "todo"
    assert body["created_at"].endswith("Z")
    assert datetime.fromisoformat(body["created_at"]) >= before.replace(microsecond=0)


def test_create_accepts_explicit_status_and_null_description(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "x", "status": "doing", "description": None})
    assert response.status_code == 201
    assert response.json()["status"] == "doing"
    assert response.json()["description"] is None


def test_duplicate_title_is_409_case_insensitive(client: TestClient) -> None:
    assert client.post("/tasks", json={"title": "Write README"}).status_code == 201
    response = client.post("/tasks", json={"title": "write readme"})
    assert response.status_code == 409
    assert response.json() == {"detail": "A task titled 'write readme' already exists"}


def test_invalid_payloads_are_422(client: TestClient) -> None:
    cases = [
        {},
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 201},
        {"title": "ok", "status": "later"},
        {"title": "ok", "description": "d" * 2001},
        {"title": "ok", "priority": 1},
        {"title": None},
    ]
    for payload in cases:
        assert client.post("/tasks", json=payload).status_code == 422, payload


def test_malformed_json_is_422(client: TestClient) -> None:
    response = client.post("/tasks", content=b"{", headers={"content-type": "application/json"})
    assert response.status_code == 422

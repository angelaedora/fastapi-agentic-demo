from fastapi.testclient import TestClient


def test_get_returns_the_created_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Read me", "description": "d"}).json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_is_404_with_detail(client: TestClient) -> None:
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 999 not found"}


def test_get_non_integer_id_is_422(client: TestClient) -> None:
    assert client.get("/tasks/abc").status_code == 422

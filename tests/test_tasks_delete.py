from fastapi.testclient import TestClient


def test_delete_returns_204_and_task_is_gone(client: TestClient) -> None:
    task_id = client.post("/tasks", json={"title": "bye"}).json()["id"]
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tasks/{task_id}").status_code == 404
    assert client.get("/tasks").json()["total"] == 0


def test_delete_frees_the_title(client: TestClient) -> None:
    task_id = client.post("/tasks", json={"title": "reuse"}).json()["id"]
    client.delete(f"/tasks/{task_id}")
    assert client.post("/tasks", json={"title": "reuse"}).status_code == 201


def test_delete_missing_is_404(client: TestClient) -> None:
    response = client.delete("/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 999 not found"}

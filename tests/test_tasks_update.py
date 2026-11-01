from typing import Any

from fastapi.testclient import TestClient


def create(client: TestClient, **fields: Any) -> dict[str, Any]:
    body: dict[str, Any] = client.post("/tasks", json={"title": "t", **fields}).json()
    return body


def test_patch_changes_only_sent_fields(client: TestClient) -> None:
    task = create(client, description="keep me")
    response = client.patch(f"/tasks/{task['id']}", json={"status": "doing"})
    assert response.status_code == 200
    assert response.json() == {**task, "status": "doing"}
    assert client.get(f"/tasks/{task['id']}").json()["status"] == "doing"


def test_patch_can_clear_description_and_rename(client: TestClient) -> None:
    task = create(client, description="old")
    response = client.patch(f"/tasks/{task['id']}", json={"description": None, "title": " New "})
    assert response.json() | {"created_at": task["created_at"]} == {
        **task,
        "title": "New",
        "description": None,
    }


def test_patch_empty_body_is_a_no_op(client: TestClient) -> None:
    task = create(client)
    assert client.patch(f"/tasks/{task['id']}", json={}).json() == task


def test_patch_rejects_null_title_or_status_and_unknown_fields(client: TestClient) -> None:
    task = create(client)
    for payload in ({"title": None}, {"status": None}, {"title": " "}, {"done": True}):
        assert client.patch(f"/tasks/{task['id']}", json=payload).status_code == 422, payload


def test_patch_to_an_existing_title_is_409(client: TestClient) -> None:
    create(client, title="taken")
    task = create(client, title="other")
    response = client.patch(f"/tasks/{task['id']}", json={"title": "TAKEN"})
    assert response.status_code == 409
    assert client.get(f"/tasks/{task['id']}").json()["title"] == "other"


def test_patch_keeping_own_title_in_new_case_is_allowed(client: TestClient) -> None:
    task = create(client, title="mine")
    assert client.patch(f"/tasks/{task['id']}", json={"title": "MINE"}).status_code == 200


def test_patch_missing_is_404(client: TestClient) -> None:
    assert client.patch("/tasks/999", json={"status": "done"}).status_code == 404

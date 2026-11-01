from fastapi.testclient import TestClient

TOO_BIG = 2**63


def test_ids_beyond_int64_are_422_not_500(client: TestClient) -> None:
    assert client.get(f"/tasks/{TOO_BIG}").status_code == 422
    assert client.patch(f"/tasks/{TOO_BIG}", json={"status": "done"}).status_code == 422
    assert client.delete(f"/tasks/{TOO_BIG}").status_code == 422
    assert client.get("/tasks", params={"offset": TOO_BIG}).status_code == 422


def test_non_positive_ids_are_422(client: TestClient) -> None:
    assert client.get("/tasks/0").status_code == 422


def test_undecodable_body_is_documented_400(client: TestClient) -> None:
    response = client.post(
        "/tasks", content=b"<?\xff", headers={"content-type": "application/json"}
    )
    assert response.status_code == 400
    assert "detail" in response.json()


def test_405_lists_every_method_of_the_path(client: TestClient) -> None:
    collection = client.request("OPTIONS", "/tasks")
    assert collection.status_code == 405
    assert collection.headers["allow"] == "GET, POST"
    item = client.request("PUT", "/tasks/1")
    assert item.headers["allow"] == "DELETE, GET, PATCH"

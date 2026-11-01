from fastapi.testclient import TestClient


def seed(client: TestClient) -> list[int]:
    specs = [("a", "todo"), ("b", "doing"), ("c", "todo"), ("d", "done"), ("e", "todo")]
    return [client.post("/tasks", json={"title": t, "status": s}).json()["id"] for t, s in specs]


def test_list_empty(client: TestClient) -> None:
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "limit": 50, "offset": 0}


def test_list_orders_by_id_and_filters_by_status(client: TestClient) -> None:
    ids = seed(client)
    body = client.get("/tasks", params={"status": "todo"}).json()
    assert [item["id"] for item in body["items"]] == [ids[0], ids[2], ids[4]]
    assert body["total"] == 3


def test_list_paginates_with_total_ignoring_limit(client: TestClient) -> None:
    ids = seed(client)
    body = client.get("/tasks", params={"limit": 2, "offset": 2}).json()
    assert [item["id"] for item in body["items"]] == ids[2:4]
    assert (body["total"], body["limit"], body["offset"]) == (5, 2, 2)


def test_list_rejects_bad_query_params(client: TestClient) -> None:
    for params in ({"limit": 0}, {"limit": 101}, {"offset": -1}, {"status": "later"}):
        assert client.get("/tasks", params=params).status_code == 422, params

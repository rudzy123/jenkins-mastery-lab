def test_openapi_lists_task_routes(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/health" in paths
    assert "/tasks" in paths
    assert "/tasks/{task_id}" in paths
    assert "get" in paths["/tasks"]
    assert "post" in paths["/tasks"]
    assert "get" in paths["/tasks/{task_id}"]
    assert "delete" in paths["/tasks/{task_id}"]


def test_task_lifecycle(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    first = client.post("/tasks", json={"title": "Lint"})
    second = client.post("/tasks", json={"title": "Test", "done": True})
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == 1
    assert second.json()["id"] == 2

    fetched = client.get("/tasks/2")
    assert fetched.status_code == 200
    assert fetched.json() == {"id": 2, "title": "Test", "done": True}

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert [task["title"] for task in listed.json()] == ["Lint", "Test"]

    deleted = client.delete("/tasks/1")
    assert deleted.status_code == 204

    remaining = client.get("/tasks")
    assert remaining.json() == [{"id": 2, "title": "Test", "done": True}]
    assert client.get("/tasks/1").status_code == 404


def test_delete_is_not_repeatable(client):
    created = client.post("/tasks", json={"title": "Once"})
    task_id = created.json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    missing = client.delete(f"/tasks/{task_id}")
    assert missing.status_code == 404
    assert missing.json()["detail"] == f"Task {task_id} not found"
    assert client.get("/tasks").json() == []

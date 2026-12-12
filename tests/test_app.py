def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "taskflow",
        "version": "0.1.0",
    }


def test_create_task_returns_id_and_strips_title(client):
    response = client.post("/tasks", json={"title": "  Write the pipeline  "})
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Write the pipeline",
        "done": False,
    }


def test_done_flag_is_stored(client):
    response = client.post("/tasks", json={"title": "Ship it", "done": True})
    assert response.status_code == 201
    assert response.json()["done"] is True


def test_list_tasks_is_ordered_by_id(client):
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [1, 2]


def test_get_task(client):
    client.post("/tasks", json={"title": "Read the log"})
    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Read the log"


def test_blank_title_is_rejected(client):
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_empty_title_is_rejected(client):
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422


def test_title_over_max_length_is_rejected(client):
    response = client.post("/tasks", json={"title": "x" * 121})
    assert response.status_code == 422


def test_missing_title_is_rejected(client):
    response = client.post("/tasks", json={"done": False})
    assert response.status_code == 422


def test_non_numeric_id_is_rejected(client):
    response = client.get("/tasks/not-a-number")
    assert response.status_code == 422


def test_get_missing_task(client):
    response = client.get("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 99 not found"}


def test_delete_missing_task(client):
    response = client.delete("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 99 not found"}


def test_delete_removes_task(client):
    client.post("/tasks", json={"title": "Temporary"})
    deleted = client.delete("/tasks/1")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get("/tasks/1").status_code == 404
    assert client.get("/tasks").json() == []


def test_ids_restart_at_one_after_reset(client):
    from app.main import reset_store

    client.post("/tasks", json={"title": "Before reset"})
    reset_store()
    created = client.post("/tasks", json={"title": "Fresh"})
    assert created.status_code == 201
    assert created.json()["id"] == 1

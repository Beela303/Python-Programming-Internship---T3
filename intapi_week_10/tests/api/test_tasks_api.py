def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "api": "IntAPI"}


def test_create_and_fetch_task(client):
    created = client.post(
        "/tasks",
        json={"title": "Write tests", "priority": "high", "due_date": "2026-12-04"},
    )
    assert created.status_code == 201
    task = created.json()

    fetched = client.get(f"/tasks/{task['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Write tests"


def test_create_task_uses_defaults(client):
    response = client.post("/tasks", json={"title": "Default priority"})
    assert response.status_code == 201
    assert response.json()["priority"] == "medium"


def test_invalid_payload_returns_422(client):
    response = client.post("/tasks", json={"title": "", "priority": "urgent"})
    assert response.status_code == 422


def test_missing_task_returns_404(client):
    response = client.get("/tasks/500")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found."


def test_list_endpoint_applies_selected_strategy(client):
    client.post("/tasks", json={"title": "Low", "priority": "low"})
    client.post("/tasks", json={"title": "High", "priority": "high"})
    client.post("/tasks", json={"title": "Medium", "priority": "medium"})

    response = client.get("/tasks?order_by=priority")

    assert response.status_code == 200
    assert [task["priority"] for task in response.json()] == ["high", "medium", "low"]


def test_unknown_ordering_is_rejected(client):
    response = client.get("/tasks?order_by=alphabetical")
    assert response.status_code == 422

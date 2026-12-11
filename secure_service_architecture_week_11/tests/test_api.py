def test_health_is_public(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_tasks_require_key(client):
    assert client.get("/api/v1/tasks").status_code == 401


def test_create_read_update_delete(client, auth_headers):
    response = client.post("/api/v1/tasks", headers=auth_headers,
                           json={"title": "  Learn layers ", "description": "Practice"})
    assert response.status_code == 201
    task = response.json()
    assert task["title"] == "Learn layers"

    fetched = client.get(f"/api/v1/tasks/{task['id']}", headers=auth_headers)
    assert fetched.status_code == 200

    updated = client.patch(f"/api/v1/tasks/{task['id']}", headers=auth_headers,
                           json={"status": "completed"})
    assert updated.json()["status"] == "completed"

    deleted = client.delete(f"/api/v1/tasks/{task['id']}", headers=auth_headers)
    assert deleted.status_code == 204


def test_blank_title_is_rejected(client, auth_headers):
    response = client.post("/api/v1/tasks", headers=auth_headers,
                           json={"title": "   "})
    assert response.status_code == 422


def test_pagination_is_bounded(client, auth_headers):
    response = client.get("/api/v1/tasks?limit=1000", headers=auth_headers)
    assert response.status_code == 422


def test_unknown_task_returns_404(client, auth_headers):
    response = client.get("/api/v1/tasks/999", headers=auth_headers)
    assert response.status_code == 404

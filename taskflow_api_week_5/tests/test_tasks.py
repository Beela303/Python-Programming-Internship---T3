import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_task_service
from app.main import app
from app.services import TaskService

@pytest.fixture
def client():
    #one service instance for each test
    test_service = TaskService()

    #every request in this test uses the same instance
    app.dependency_overrides[get_task_service] = (
        lambda: test_service
    )

    with TestClient(app) as test_client:
        yield test_client

    #cleanup after each test
    app.dependency_overrides.clear()

def test_create_task(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Build a REST API",
            "priority": "high",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Learn FastAPI"

def test_list_tasks(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/tasks", 
        json={"title": "First task"}
    )

    assert create_response.status_code == 201

    response = client.get("/api/v1/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_invalid_task_title(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tasks", 
        json={"title": "Hi"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

def test_task_not_found(client: TestClient) -> None:
    response = client.get("/api/v1/tasks/999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "TASK_NOT_FOUND"

def test_update_task(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/tasks",
        json={"title": "Learn testing"},
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"completed": True},
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True

def test_delete_task(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/tasks",
        json={"title": "Delete this task"},
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/tasks/{task_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    missing_response = client.get(
        f"/api/v1/tasks/{task_id}"
    )

    assert missing_response.status_code == 404

def test_empty_update_is_rejected(client: TestClient) -> None:
    created = client.post(
        "/api/v1/tasks",
        json={"title": "Update task"},
    )

    task_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}", 
        json={}
    )

    assert response.status_code == 400

def test_null_update_is_rejected(client: TestClient) -> None:
    created = client.post(
        "/api/v1/tasks",
        json={"title": "Update task"},
    )
    task_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"completed": None},
    )

    assert response.status_code == 422

def test_extra_update_field_is_rejected(client: TestClient) -> None:
    created = client.post(
        "/api/v1/tasks",
        json={"title": "Update task"},
    )

    task_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"unexpected": "value"},
    )

    assert response.status_code == 422

def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

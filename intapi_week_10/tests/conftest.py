from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from intapi.api import create_app
from intapi.models import Priority, Task
from intapi.repository import SQLiteTaskRepository


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    return tmp_path / "test_intapi.sqlite3"


@pytest.fixture
def repository(database_path: Path) -> SQLiteTaskRepository:
    return SQLiteTaskRepository(database_path)


@pytest.fixture
def sample_tasks() -> list[Task]:
    return [
        Task(id=1, title="Low task", priority=Priority.LOW, due_date="2026-12-10"),
        Task(id=2, title="Urgent task", priority=Priority.HIGH, due_date="2026-12-05"),
        Task(id=3, title="Medium task", priority=Priority.MEDIUM, due_date=None),
    ]


@pytest.fixture
def mock_repository() -> Mock:
    return Mock()


@pytest.fixture
def client(database_path: Path) -> TestClient:
    app = create_app(database_path)
    with TestClient(app) as test_client:
        yield test_client

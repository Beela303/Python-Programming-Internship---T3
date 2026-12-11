from unittest.mock import Mock
import pytest
from app.services.task_service import TaskNotFoundError, TaskService


def test_missing_task_raises_domain_error():
    repository = Mock()
    repository.get.return_value = None
    service = TaskService(repository)
    with pytest.raises(TaskNotFoundError):
        service.get_task(99)


def test_create_delegates_to_repository():
    repository = Mock()
    service = TaskService(repository)
    service.create_task("A title", "A description")
    repository.create.assert_called_once_with("A title", "A description")

from unittest.mock import call

import pytest

from intapi.models import Priority
from intapi.service import TaskService
from intapi.strategies import PriorityStrategy


def test_create_task_trims_title_and_delegates(mock_repository):
    from intapi.models import Task

    expected = Task(id=7, title="Prepare report", priority=Priority.HIGH, due_date=None)
    mock_repository.add.return_value = expected
    service = TaskService(mock_repository)

    result = service.create_task("  Prepare report  ", Priority.HIGH, None)

    assert result == expected
    mock_repository.add.assert_called_once_with("Prepare report", Priority.HIGH, None)


def test_create_task_rejects_blank_title_without_repository_call(mock_repository):
    service = TaskService(mock_repository)
    with pytest.raises(ValueError, match="cannot be blank"):
        service.create_task("   ", Priority.LOW, None)
    mock_repository.add.assert_not_called()


def test_get_task_delegates(mock_repository):
    service = TaskService(mock_repository)
    service.get_task(12)
    mock_repository.get.assert_called_once_with(12)


def test_list_tasks_uses_injected_strategy(mock_repository, sample_tasks):
    mock_repository.list_all.return_value = sample_tasks
    service = TaskService(mock_repository)

    result = service.list_tasks(PriorityStrategy())

    assert result[0].priority == Priority.HIGH
    mock_repository.list_all.assert_has_calls([call()])

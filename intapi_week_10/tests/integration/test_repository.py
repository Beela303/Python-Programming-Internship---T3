from intapi.models import Priority
from intapi.repository import SQLiteTaskRepository


def test_sqlite_repository_persists_and_reads_task(database_path):
    repository = SQLiteTaskRepository(database_path)

    created = repository.add("Integration task", Priority.HIGH, "2026-12-01")
    fetched = repository.get(created.id)
    all_tasks = repository.list_all()

    assert fetched == created
    assert all_tasks == [created]


def test_repository_returns_none_for_missing_task(repository):
    assert repository.get(999) is None


def test_repository_keeps_optional_due_date(repository):
    task = repository.add("No deadline", Priority.LOW, None)
    assert task.due_date is None

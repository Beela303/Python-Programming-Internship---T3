from intapi.models import Priority
from intapi.service import TaskService


def test_service_and_sqlite_repository_work_together(repository):
    service = TaskService(repository)

    created = service.create_task("  Ship feature  ", Priority.HIGH, "2026-12-02")
    loaded = service.get_task(created.id)

    assert loaded is not None
    assert loaded.title == "Ship feature"
    assert loaded.priority == Priority.HIGH

from intapi.models import Priority, Task
from intapi.repository import TaskRepository
from intapi.strategies import TaskOrderingStrategy


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def create_task(
        self, title: str, priority: Priority, due_date: str | None
    ) -> Task:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title cannot be blank.")
        return self.repository.add(clean_title, priority, due_date)

    def get_task(self, task_id: int) -> Task | None:
        return self.repository.get(task_id)

    def list_tasks(
        self, strategy: TaskOrderingStrategy | None = None
    ) -> list[Task]:
        tasks = self.repository.list_all()
        return strategy.sort(tasks) if strategy else tasks

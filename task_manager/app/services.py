from app.errors import InvalidTaskTitleError, TaskNotFoundError
from app.models import Task
from app.storage import TaskStorage

class TaskService: 
    def __init__(self, storage: TaskStorage) -> None: 
        self.storage = storage
        self._next_id = 1

    def create_task(self, title: str) -> Task:
        title=title.strip()

        if not title:
            raise InvalidTaskTitleError(
                "Task title cannot be empty."
            )

        task = Task(
            id=self._next_id,
            title=title
        )

        self.storage.add(task)
        self._next_id += 1

        return task

    def complete_task(self, task_id: int) -> Task:
        task = self.storage.get_by_id(task_id)

        if task is None:
            raise TaskNotFoundError(
                f"Task with ID {task_id} was not found."
            )

        task.complete()

        return task

    def get_tasks(self) -> list[Task]:
        return self.storage.get_all()
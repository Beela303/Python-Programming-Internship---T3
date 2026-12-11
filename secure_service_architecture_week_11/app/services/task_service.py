from app.repositories.task_repository import TaskRepository


class TaskNotFoundError(Exception):
    pass


class TaskService:
    ALLOWED_STATUSES = {"pending", "in_progress", "completed"}

    def __init__(self, repository: TaskRepository):
        self.repository = repository

    def create_task(self, title: str, description: str):
        return self.repository.create(title, description)

    def get_task(self, task_id: int):
        task = self.repository.get(task_id)
        if task is None:
            raise TaskNotFoundError
        return task

    def list_tasks(self, limit: int, offset: int):
        return self.repository.list(limit, offset)

    def update_task(self, task_id: int, changes: dict):
        task = self.get_task(task_id)
        if "status" in changes and changes["status"] not in self.ALLOWED_STATUSES:
            raise ValueError("Unsupported status")
        for field, value in changes.items():
            setattr(task, field, value)
        return self.repository.save(task)

    def delete_task(self, task_id: int):
        self.repository.delete(self.get_task(task_id))

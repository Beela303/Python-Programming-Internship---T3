from app.models import Task

class TaskStorage: 
    """Handles in-memory task storage"""
    
    def __init__(self) -> None:
        self._tasks: list[Task] = []

    def add(self, task: Task) -> None:
        """Add a task to storage"""
        self._tasks.append(task)

    def get_all(self) -> list[Task]:
        """Return all stored tasks"""
        return self._tasks.copy()

    def get_by_id(self, task_id: int) -> Task | None:
        """Find a task using its ID"""

        for task in self._tasks:
            if task.id == task_id:
                return task

        return None
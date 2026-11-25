from typing import Protocol

from intapi.models import Priority, Task


class TaskOrderingStrategy(Protocol):
    def sort(self, tasks: list[Task]) -> list[Task]: ...


class PriorityStrategy:
    """Order tasks by high, medium, then low priority; preserve stable order."""

    _rank = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}

    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(tasks, key=lambda task: self._rank[task.priority])


class DueDateStrategy:
    """Tasks with the nearest due date come first; undated tasks come last."""

    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(
            tasks,
            key=lambda task: (
                task.due_date is None,
                task.due_date,
                task.id,
            ),
        )

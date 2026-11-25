from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, status

from intapi.models import Task, TaskCreate
from intapi.repository import SQLiteTaskRepository
from intapi.service import TaskService
from intapi.strategies import DueDateStrategy, PriorityStrategy

Ordering = Literal["priority", "due_date"]


def create_app(database_path: str | Path = "intapi.db") -> FastAPI:
    app = FastAPI(
        title="IntAPI",
        version="1.0.0",
        description="A task API built to demonstrate test strategy and CI.",
    )
    repository = SQLiteTaskRepository(database_path)
    service = TaskService(repository)

    def get_service() -> TaskService:
        return service

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "api": "IntAPI"}

    @app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
    def create_task(
        payload: TaskCreate,
        task_service: Annotated[TaskService, Depends(get_service)],
    ) -> Task:
        try:
            return task_service.create_task(
                payload.title,
                payload.priority,
                payload.due_date.isoformat() if payload.due_date else None,
            )
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.get("/tasks", response_model=list[Task])
    def list_tasks(
        task_service: Annotated[TaskService, Depends(get_service)],
        order_by: Annotated[Ordering, Query()] = "priority",
    ) -> list[Task]:
        strategy = (
            PriorityStrategy() if order_by == "priority" else DueDateStrategy()
        )
        return task_service.list_tasks(strategy)

    @app.get("/tasks/{task_id}", response_model=Task)
    def get_task(
        task_id: int,
        task_service: Annotated[TaskService, Depends(get_service)],
    ) -> Task:
        task = task_service.get_task(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found.")
        return task

    return app

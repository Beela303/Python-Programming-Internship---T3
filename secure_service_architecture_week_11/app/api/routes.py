from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from app.api.schemas import TaskCreate, TaskRead, TaskUpdate
from app.core.security import make_api_key_dependency
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskNotFoundError, TaskService


def build_task_router(settings, session_dependency):
    router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])
    authenticate = make_api_key_dependency(settings)

    def service(db: Session = Depends(session_dependency)):
        return TaskService(TaskRepository(db))

    protected = [Depends(authenticate)]

    @router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED,
                 dependencies=protected)
    def create_task(payload: TaskCreate, tasks: TaskService = Depends(service)):
        return tasks.create_task(payload.title, payload.description)

    @router.get("", response_model=list[TaskRead], dependencies=protected)
    def list_tasks(
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        offset: Annotated[int, Query(ge=0)] = 0,
        tasks: TaskService = Depends(service),
    ):
        return tasks.list_tasks(limit, offset)

    @router.get("/{task_id}", response_model=TaskRead, dependencies=protected)
    def get_task(task_id: int, tasks: TaskService = Depends(service)):
        try:
            return tasks.get_task(task_id)
        except TaskNotFoundError:
            raise HTTPException(404, "Task not found")

    @router.patch("/{task_id}", response_model=TaskRead, dependencies=protected)
    def update_task(task_id: int, payload: TaskUpdate, tasks: TaskService = Depends(service)):
        try:
            return tasks.update_task(task_id, payload.model_dump(exclude_unset=True))
        except TaskNotFoundError:
            raise HTTPException(404, "Task not found")

    @router.delete("/{task_id}", status_code=204, dependencies=protected)
    def delete_task(task_id: int, tasks: TaskService = Depends(service)):
        try:
            tasks.delete_task(task_id)
        except TaskNotFoundError:
            raise HTTPException(404, "Task not found")
        return Response(status_code=204)

    return router

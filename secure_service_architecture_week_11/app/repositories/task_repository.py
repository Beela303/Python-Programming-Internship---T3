from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import TaskModel


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, title: str, description: str) -> TaskModel:
        task = TaskModel(title=title, description=description)
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get(self, task_id: int) -> TaskModel | None:
        return self.db.get(TaskModel, task_id)

    def list(self, limit: int, offset: int) -> list[TaskModel]:
        query = select(TaskModel).order_by(TaskModel.id).limit(limit).offset(offset)
        return list(self.db.scalars(query).all())

    def save(self, task: TaskModel) -> TaskModel:
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: TaskModel) -> None:
        self.db.delete(task)
        self.db.commit()

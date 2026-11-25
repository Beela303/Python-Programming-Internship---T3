from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    priority: Priority = Priority.MEDIUM
    due_date: date | None = None


class Task(TaskCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

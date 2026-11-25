from datetime import datetime
from pydantic import BaseModel

class TaskRunOut(BaseModel):
    id: int
    task_name: str
    idempotency_key: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    message: str
    output_path: str | None
    model_config = {"from_attributes": True}

class TriggerOut(BaseModel):
    status: str
    task_name: str
    idempotency_key: str
    message: str
    output_path: str | None = None

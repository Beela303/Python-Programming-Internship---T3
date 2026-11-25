from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import TaskRun
from app.schemas import TaskRunOut, TriggerOut
from app.scheduler import start_scheduler, stop_scheduler
from app.services.tasks import create_daily_report, run_task, stable_key, sync_external_api, with_retries

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    if settings.schedule_enabled:
        start_scheduler(settings.schedule_interval_minutes)
    yield
    stop_scheduler()

app = FastAPI(title="AutoAPI", version="1.0.0",
              description="Safe, repeatable automation with audit logs, retries and scheduling.",
              lifespan=lifespan)

@app.get("/")
def root():
    return {"api": "AutoAPI", "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy", "api": "AutoAPI"}

@app.post("/automations/report", response_model=TriggerOut)
def trigger_report(db: Session = Depends(get_db)):
    period = datetime.now(timezone.utc).date().isoformat()
    return run_task(db, "daily_report", stable_key("daily_report", period), create_daily_report)

@app.post("/automations/sync", response_model=TriggerOut)
def trigger_sync(db: Session = Depends(get_db)):
    period = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H")
    return run_task(db, "api_sync", stable_key("api_sync", period),
                    lambda: with_retries(sync_external_api))

@app.get("/runs", response_model=list[TaskRunOut])
def list_runs(limit: int = 50, db: Session = Depends(get_db)):
    if not 1 <= limit <= 200:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 200")
    return list(db.scalars(select(TaskRun).order_by(TaskRun.id.desc()).limit(limit)).all())

@app.get("/runs/{run_id}", response_model=TaskRunOut)
def get_run(run_id: int, db: Session = Depends(get_db)):
    run = db.get(TaskRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run

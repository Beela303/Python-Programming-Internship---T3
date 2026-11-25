import csv
import hashlib
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
import httpx
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import get_settings
from app.models import TaskRun
from app.services.notifications import notify_failure

logger = logging.getLogger(__name__)

def stable_key(task_name: str, period: str) -> str:
    """Same task + period always produces the same key (idempotency)."""
    return hashlib.sha256(f"{task_name}:{period}".encode()).hexdigest()

def _start_run(db: Session, task_name: str, key: str) -> TaskRun | None:
    existing = db.scalar(select(TaskRun).where(
        TaskRun.task_name == task_name, TaskRun.idempotency_key == key
    ))
    if existing and existing.status == "success":
        return None
    # A previous failed run may be retried using the same key.
    if existing:
        existing.status = "running"
        existing.message = "Retry started"
        existing.finished_at = None
        db.commit()
        return existing
    run = TaskRun(task_name=task_name, idempotency_key=key, status="running")
    db.add(run)
    try:
        db.commit()
        db.refresh(run)
        return run
    except IntegrityError:
        db.rollback()
        return None

def run_task(db: Session, task_name: str, key: str, operation: Callable[[], tuple[str, str]]) -> dict:
    run = _start_run(db, task_name, key)
    if run is None:
        return {"status": "skipped", "task_name": task_name, "idempotency_key": key,
                "message": "This task period has already completed or is running."}
    try:
        message, output_path = operation()
        run.status = "success"
        run.message = message
        run.output_path = output_path or None
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "success", "task_name": task_name, "idempotency_key": key,
                "message": message, "output_path": output_path or None}
    except Exception as exc:
        db.rollback()
        run = db.get(TaskRun, run.id)
        run.status = "failed"
        run.message = f"{type(exc).__name__}: {str(exc)[:400]}"
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        logger.exception("Automation %s failed", task_name)
        notify_failure(task_name, run.message)
        return {"status": "failed", "task_name": task_name, "idempotency_key": key,
                "message": run.message}

def create_daily_report() -> tuple[str, str]:
    settings = get_settings()
    source = Path(settings.input_dir)
    output = Path(settings.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    if source.exists():
        for path in sorted(source.glob("*.json")):
            with path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
            rows.append({"source_file": path.name, "records": len(payload) if isinstance(payload, list) else 1})
    today = datetime.now(timezone.utc).date().isoformat()
    destination = output / f"daily_report_{today}.csv"
    temporary = destination.with_suffix(".csv.tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source_file", "records"])
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, destination)  # atomic replacement avoids partial reports
    return f"Prepared report containing {len(rows)} source file(s).", str(destination)

def sync_external_api() -> tuple[str, str]:
    settings = get_settings()
    headers = {"Authorization": f"Bearer {settings.external_api_token}"} if settings.external_api_token else {}
    # Safe demo: read-only GET and persist a local snapshot; no remote mutation.
    response = httpx.get(settings.external_api_url, headers=headers, timeout=10)
    response.raise_for_status()
    payload = response.json()
    output = Path(settings.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    destination = output / "api_snapshot.json"
    temporary = destination.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(temporary, destination)
    count = len(payload) if isinstance(payload, list) else 1
    return f"Synchronised a read-only snapshot ({count} item(s)).", str(destination)

def with_retries(operation: Callable[[], tuple[str, str]], attempts: int = 3, delay: float = 1.0):
    """Small exponential-backoff retry helper for transient external failures."""
    last_error = None
    for attempt in range(attempts):
        try:
            return operation()
        except (httpx.TimeoutException, httpx.TransportError, httpx.HTTPStatusError) as exc:
            last_error = exc
            if attempt == attempts - 1:
                raise
            time.sleep(delay * (2 ** attempt))
    raise RuntimeError("Retry loop ended unexpectedly") from last_error

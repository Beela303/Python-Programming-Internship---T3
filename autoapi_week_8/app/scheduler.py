import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal
from app.services.tasks import create_daily_report, run_task, stable_key, sync_external_api, with_retries

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler(timezone="UTC")

def scheduled_report():
    period = datetime.now(timezone.utc).date().isoformat()
    with SessionLocal() as db:
        return run_task(db, "daily_report", stable_key("daily_report", period), create_daily_report)

def scheduled_sync():
    period = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H")
    with SessionLocal() as db:
        return run_task(db, "api_sync", stable_key("api_sync", period),
                        lambda: with_retries(sync_external_api))

def start_scheduler(interval_minutes: int = 60):
    if scheduler.running:
        return
    scheduler.add_job(scheduled_report, "interval", minutes=interval_minutes,
                      id="daily_report", replace_existing=True, max_instances=1, coalesce=True)
    scheduler.add_job(scheduled_sync, "interval", minutes=interval_minutes,
                      id="api_sync", replace_existing=True, max_instances=1, coalesce=True)
    scheduler.start()

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)

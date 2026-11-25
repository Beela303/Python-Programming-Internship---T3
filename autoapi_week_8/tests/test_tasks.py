from app.models import TaskRun
from app.services.tasks import run_task, stable_key

def test_stable_key_is_repeatable():
    assert stable_key("report", "2026-01-01") == stable_key("report", "2026-01-01")
    assert stable_key("report", "2026-01-01") != stable_key("report", "2026-01-02")

def test_successful_task_is_idempotent(db):
    calls = []
    def operation():
        calls.append(1)
        return "created", "outputs/report.csv"
    key = stable_key("report", "today")
    first = run_task(db, "report", key, operation)
    second = run_task(db, "report", key, operation)
    assert first["status"] == "success"
    assert second["status"] == "skipped"
    assert len(calls) == 1
    assert db.query(TaskRun).count() == 1

def test_failed_task_is_recorded(db, monkeypatch):
    monkeypatch.setattr("app.services.tasks.notify_failure", lambda *args: None)
    result = run_task(db, "broken", "same-key", lambda: (_ for _ in ()).throw(ValueError("bad input")))
    assert result["status"] == "failed"
    record = db.query(TaskRun).one()
    assert record.status == "failed"
    assert "bad input" in record.message

def test_failed_task_can_be_retried(db, monkeypatch):
    monkeypatch.setattr("app.services.tasks.notify_failure", lambda *args: None)
    key = "retry-key"
    first = run_task(db, "retryable", key, lambda: (_ for _ in ()).throw(ValueError("temporary")))
    second = run_task(db, "retryable", key, lambda: ("ok", ""))
    assert first["status"] == "failed"
    assert second["status"] == "success"

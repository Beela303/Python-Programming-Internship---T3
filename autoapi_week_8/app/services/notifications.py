import logging
import httpx
from app.config import get_settings

logger = logging.getLogger(__name__)

def notify_failure(task_name: str, details: str) -> None:
    """Best-effort webhook notification. Never logs secrets or blocks the task."""
    url = get_settings().notification_webhook_url
    if not url:
        logger.warning("Failure notification (webhook not configured): %s failed: %s", task_name, details)
        return
    try:
        response = httpx.post(url, json={"event": "automation_failed", "task": task_name, "details": details[:500]}, timeout=5)
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Could not deliver failure notification for %s", task_name)

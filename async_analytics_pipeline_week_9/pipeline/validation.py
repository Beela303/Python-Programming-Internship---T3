from __future__ import annotations
from typing import Any

REQUIRED_FIELDS = {
    "posts": ("id", "userId", "title", "body"),
    "users": ("id", "name", "username", "email"),
    "comments": ("id", "postId", "name", "email", "body"),
}


def validate_records(data: dict[str, list[dict[str, Any]]]):
    """Return (accepted, rejected); rejected entries include a useful reason."""
    accepted: dict[str, list[dict[str, Any]]] = {}
    rejected: list[dict[str, Any]] = []
    for source, records in data.items():
        accepted[source] = []
        required = REQUIRED_FIELDS[source]
        seen: set[int] = set()
        for index, record in enumerate(records):
            reason = None
            missing = [field for field in required if field not in record]
            if missing:
                reason = f"missing required fields: {', '.join(missing)}"
            else:
                identifier = record.get("id")
                if not isinstance(identifier, int) or isinstance(identifier, bool) or identifier <= 0:
                    reason = "id must be a positive integer"
                elif identifier in seen:
                    reason = f"duplicate id: {identifier}"
                elif any(not isinstance(record.get(field), str) or not record[field].strip()
                         for field in required if field not in {"id", "userId", "postId"}):
                    reason = "required text fields must be non-empty strings"
                elif source == "posts" and (not isinstance(record["userId"], int) or record["userId"] <= 0):
                    reason = "userId must be a positive integer"
                elif source == "comments" and (not isinstance(record["postId"], int) or record["postId"] <= 0):
                    reason = "postId must be a positive integer"
            if reason:
                rejected.append({"source": source, "index": index, "record": record, "reason": reason})
            else:
                seen.add(record["id"])
                accepted[source].append(record)
    return accepted, rejected

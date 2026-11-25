from __future__ import annotations

from contextlib import closing

import json
import sqlite3
from pathlib import Path
from typing import Any


def store_run(db_path: Path, run_id: str, data: dict[str, list[dict[str, Any]]],
              rejected: list[dict[str, Any]], metrics: dict[str, Any]) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
            metrics_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS records (
            run_id TEXT NOT NULL, source TEXT NOT NULL, record_id INTEGER NOT NULL,
            payload_json TEXT NOT NULL,
            PRIMARY KEY (run_id, source, record_id),
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        );
        CREATE TABLE IF NOT EXISTS invalid_records (
            run_id TEXT NOT NULL, source TEXT NOT NULL, record_index INTEGER NOT NULL,
            payload_json TEXT NOT NULL,
            PRIMARY KEY (run_id, source, record_index),
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        );
        """)
        with connection:
            connection.execute(
                "INSERT OR IGNORE INTO runs(run_id, created_at, metrics_json) VALUES (?, ?, ?)",
                (run_id, metrics["created_at"], json.dumps(metrics)),
            )
            for source, records in data.items():
                connection.executemany(
                    "INSERT OR IGNORE INTO records VALUES (?, ?, ?, ?)",
                    [(run_id, source, item["id"], json.dumps(item)) for item in records],
                )
            connection.executemany(
                "INSERT OR IGNORE INTO invalid_records VALUES (?, ?, ?, ?)",
                [(run_id, item["source"], item["index"], json.dumps(item))
                 for item in rejected],
            )

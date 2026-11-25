import json
import sqlite3
import tempfile
import unittest

from contextlib import closing
from pathlib import Path

from pipeline.storage import store_run

class StorageTests(unittest.TestCase):
    def test_stores_run_and_records_idempotently(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "pipeline.db"
            data = {
                "posts": [
                    {"id": 1, "title": "hello"}
                    ]
                }
            metrics = {
                "created_at": "2026-01-01T00:00:00+00:00"
            }
            store_run(db, "run-1", data, [], metrics)
            store_run(db, "run-1", data, [], metrics)

            with closing(sqlite3.connect(db)) as connection:
                count = connection.execute(
                    "SELECT COUNT(*) FROM records"
                ).fetchone()[0]
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()

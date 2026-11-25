# Async Analytics Pipeline

An intermediate Python project demonstrating an observable, asynchronous end-to-end data pipeline.

![Demo](./screenshots/pipeline_async.jpg)

## What it does

1. Collects posts, users, and comments from JSONPlaceholder concurrently.
2. Limits concurrent requests with an `asyncio.Semaphore`.
3. Retries transient HTTP failures with exponential backoff.
4. Validates incoming records and separates invalid rows.
5. Calculates analytics (posts per user, comments per post, top users).
6. Stores raw valid records, invalid records, and run metadata in SQLite.
7. Writes JSON and Markdown reports plus a CSV of user activity.
8. Logs progress and records measurable stage runtimes.

The pipeline is intentionally read-only: it does not modify the remote API.

## Requirements

- Python 3.11+
- Internet connection for live collection

## Setup

```bash
# Windows PowerShell
py -m venv .venv
.venv\Scripts\Activate
python -m pip install -r requirements.txt
```

On macOS/Linux, activate with `source .venv/bin/activate`.

## Run

```bash
python -m pipeline
```
![Pipeline](./screenshots/pipeline_async.jpg)

Optional settings:

```bash
python -m pipeline --limit 100 --concurrency 3 --output-dir outputs
python -m pipeline --timeout 10 --retries 4
```
![Screenshots](./screenshots/pipeline_3_async.jpg)

![Screenshots](./screenshots/pipeline_2_async.jpg)

`--limit` caps the number of posts and comments processed (users are collected in full).
The API returns a finite demo dataset, so a normal run should complete quickly.

## Outputs

The output directory contains:

- `report.json` — machine-readable metrics and runtime measurements
- `report.md` — human-readable summary
- `user_activity.csv` — user-level analytics
- `pipeline.db` — SQLite database with run history and records
- `invalid_records.json` — records rejected by validation
- `pipeline.log` — detailed execution log

Each run receives a unique run ID. 
Existing run history is retained in SQLite; the latest report files are overwritten.

## Project structure

```text
async_analytics_pipeline/
├── pipeline/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── collector.py
│   ├── validation.py
│   ├── analytics.py
│   ├── storage.py
│   └── reporting.py
├── tests/
│   ├── test_validation.py
│   ├── test_analytics.py
│   └── test_storage.py
├── requirements.txt
└── README.md
```

## Architecture and concurrency decisions

### Where concurrency helps

The three HTTP resources are independent. 
Fetching posts, users, and comments sequentially would wait for each network round trip before starting the next. `asyncio.gather()` overlaps these waits, while the semaphore places an upper bound on simultaneous requests. 
This is useful for I/O-bound work.

### Where concurrency introduces risk

- **Rate limits:** too many simultaneous requests can trigger throttling. Keep concurrency bounded.
- **Partial failure:** one endpoint can fail while others succeed. The collector retries transient failures; the pipeline records endpoint failures and continues with available data.
- **Duplicate writes:** concurrent workers writing to one SQLite connection can cause locking and transaction problems. This design collects concurrently but validates, aggregates, and writes in a single controlled flow.
- **CPU-bound work:** `asyncio` does not make CPU-heavy analytics faster. For expensive CPU work, consider a process pool after profiling.
- **Cancellation and timeouts:** network calls have timeouts, and retries are bounded so a stalled endpoint cannot block forever.

### Failure recovery

HTTP 429 and 5xx responses, timeouts, and connection errors are retried with exponential backoff. Non-retryable 4xx responses fail immediately. If an endpoint still fails, the other endpoint results are retained and the failure is included in the report. A run with no usable records exits unsuccessfully.

### Idempotency and storage

Every execution has a distinct run ID. Records are stored with `(run_id, source, record_id)` uniqueness, so retrying an insert for the same run cannot create duplicate rows. A SQLite transaction ensures the database write batch is atomic.

## Testing

```bash
python -m unittest discover -s tests -v
```
![Test](./screenshots/tests_async.jpg)

Tests do not require internet access.
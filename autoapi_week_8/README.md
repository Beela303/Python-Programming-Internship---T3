# AutoAPI — Automation, External Services & Scheduled Work

AutoAPI is an intermediate Python project built with FastAPI. 
It demonstrates safe repeatable automation, local file/report preparation, read-only external 
API synchronisation, environment-based configuration, idempotency, scheduling, retries, failure 
notification and an audit trail.

![Demo](./screenshots/docs_autoapi.jpg)

## Features

- **File/report automation:** reads JSON files from `data/incoming/` and produces a dated CSV report in `outputs/`.
- **External API synchronisation:** performs a read-only HTTP GET and stores a local JSON snapshot. The default endpoint is JSONPlaceholder, a public demo API.
- **Idempotent tasks:** a task name plus time period produces a stable key. Repeating a successful task for the same period skips duplicate work.
- **Audit history:** each run is stored in SQLite with status, timestamps, message and output path.
- **Retries:** transient network errors during API synchronisation use exponential backoff.
- **Scheduling:** APScheduler can run the report and API sync at a configured interval.
- **Failure notification:** optional webhook notification; if not configured, the failure is logged.

## Screenshots
Docs:
![Docs](./screenshots/docs_autoapi.jpg)
Automation Report:
![Automation Report](./screenshots/automation_report_auto_api.jpg)
Automation Sync:
![Automation Sync](./screenshots/automation_sync_auto_api.jpg)
Health:
![Health](./screenshots/health_autoapi.jpg)
Health Page:
![Health](./screenshots/health2_autoapi.jpg)
Redoc:
![Redoc](./screenshots/redoc_autoapi.jpg)
Tests:
![Tests](./screenshots/test_autoapi.jpg)

## Project structure

```text
AutoAPI/
├── app/
│   ├── services/
│   │   ├── notifications.py
│   │   └── tasks.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── scheduler.py
│   └── schemas.py
├── data/incoming/
├── outputs/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 1. Set up the environment

Python 3.11 or newer is recommended.

### Windows PowerShell

```powershell
cd autoapi_week_8
py -m venv venv
venv\Scripts\Activate
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Command Prompt

```Commamd Prompt
cd autoapi_week_8
py -m venv venv
venv\Scripts\Activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```
### macOS / Linux

```bash
cd AutoAPI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## 2. Add sample input data

Create `data/incoming/orders.json`:

```json
[
  {"order_id": 1, "amount": 1200},
  {"order_id": 2, "amount": 850}
]
```

## 3. Start AutoAPI

```bash
uvicorn app.main:app --reload
```

Open:
- Swagger UI: `http://127.0.0.1:8000/docs`
![Docs](./screenshots/docs_autoapi.jpg)

- ReDoc: `http://127.0.0.1:8000/redoc`
![Redoc](./screenshots/redoc_autoapi.jpg)

- Health check: `http://127.0.0.1:8000/health`
![Health](./screenshots/health2_autoapi.jpg)

## 4. Run automations

Use Swagger UI, or send requests from another terminal:

```bash
curl -X POST http://127.0.0.1:8000/automations/report
curl -X POST http://127.0.0.1:8000/automations/sync
```
![Automation Report](./screenshots/automation_report_auto_api.jpg)

![Automation Sync](./screenshots/automation_sync_auto_api.jpg)

On Windows PowerShell, `curl` may be an alias. Use:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/automations/report
Invoke-RestMethod -Method Post http://127.0.0.1:8000/automations/sync
```

Inspect history:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/runs
```

![Runs](./screenshots/runs_autoapi.jpg)

![Not Found](./screenshots/not_found_run_autoapi.jpg)

![Retrieved Run](./screenshots/retrieved_run_autoapi.jpg)

A repeated successful run for the same idempotency period returns `skipped`. 
The report key is daily; the API sync key is hourly. 
Wait for the next period or change the input period in a test to see a new run.

## 5. Run tests

```bash
pytest -v
```

![Tests](./screenshots/test_autoapi.jpg)

The tests use an isolated in-memory SQLite database and verify stable keys, duplicate prevention,
 failure recording and retrying a failed task.

## 6. API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | AutoAPI status |
| GET | `/health` | Health check |
| POST | `/automations/report` | Prepare the daily CSV report |
| POST | `/automations/sync` | Fetch and save external API snapshot |
| GET | `/runs` | List recent task executions |
| GET | `/runs/{run_id}` | Get one execution |

## Design concepts

1. **Idempotency:** `stable_key()` creates a deterministic key for a task/time period. A successful task with the same key is not repeated.
2. **Auditability:** every attempt has a database record, including failures.
3. **Atomic file writes:** output is written to a temporary file and then atomically replaced, preventing partially written final files.
4. **Retry boundaries:** retry only transient network failures. Avoid blindly retrying non-idempotent operations such as payments or sending email.
5. **Least privilege:** the demo synchronisation is GET-only. If you later add POST/PUT operations, design remote idempotency keys and verify the service's semantics first.
6. **Secrets:** configuration is loaded from environment variables; credentials are not hard-coded.
7. **Scheduling:** schedules trigger the same task functions as manual API calls, avoiding duplicated business logic.

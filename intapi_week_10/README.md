# IntAPI — Strategy, Integration Testing & Continuous Integration

IntAPI is a small FastAPI task service designed as a practical testing project. 
It demonstrates the Strategy design pattern, isolated unit tests, real database integration 
tests, HTTP/API tests, coverage measurement, and an automated GitHub Actions pipeline.

## What the API does

- `GET /health` — health check.
- `POST /tasks` — create a task.
- `GET /tasks` — list tasks, ordered by a selected strategy.
- `GET /tasks/{task_id}` — retrieve one task.
- Interactive API documentation: `/docs` and `/redoc`.

Task priorities are `low`, `medium`, and `high`. A due date is optional.

## Screenshots
Docs:
![Docs](./screenshots/docs_intapi.jpg)
Run:
![Run](./screenshots/api_run_intapi.jpg)
Create Task:
![Create Task](./screenshots/create_task_intapi.jpg)
Task Created:
![Task Created](./screenshots/task_created_intapi.jpg)
Task ID:
![Task ID](./screenshots/task_id_intapi.jpg)
Get Task:
![Get Task](./screenshots/get_task_intapi.jpg)
List Tasks:
![List Tasks](./screenshots/list_tasks_intapi.jpg)
Health:
![Health](./screenshots/health_intapi.jpg)
HTML Coverage:
![HTML Coverage](./screenshots/html_coverage_intapi.jpg)
HTML Coverage Report:
![HTML Coverage Report](./screenshots/html_coverage_report_intapi.jpg)
Test:
![Test](./screenshots/test_intapi.jpg)
Test Coverage:
![Test Coverage](./screenshots/test_coverage_intapi.jpg)
Ruff Check:
![Ruff Check](./screenshots/ruff_check_intapi.jpg)

## Project structure

```text
IntAPI/
├── .github/
│   └── workflows/
│       └── ci.yml
├── intapi/
│   ├── __init__.py
│   ├── api.py
│   ├── main.py
│   ├── models.py
│   ├── repository.py
│   ├── service.py
│   └── strategies.py
├── tests/
│   ├── api/
│   │   └── test_tasks_api.py
│   ├── integration/
│   │   ├── test_repository.py
│   │   └── test_service_repository.py
│   ├── unit/
│   │   ├── test_service.py
│   │   └── test_strategies.py
│   └── conftest.py
├── .gitignore
├── pyproject.toml
└── README.md
```

## 1. Set up the project

Python 3.11 or newer is required.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## 2. Run the API

From the project root:

```bash
uvicorn intapi.main:app --reload
```

![Demo](./screenshots/api_run_intapi.jpg)

Open `http://127.0.0.1:8000/docs` to try the endpoints. 
The default local database is `intapi.db`, created automatically. 

Example request body:

```json
{
  "title": "Prepare the release",
  "priority": "high",
  "due_date": "2026-12-15"
}
```

To list by priority:

```text
GET /tasks?order_by=priority
```

To list by due date:

```text
GET /tasks?order_by=due_date
```

## 3. Strategy pattern

`TaskOrderingStrategy` defines the sorting behaviour expected by the service. 
`PriorityStrategy` and `DueDateStrategy` provide interchangeable implementations.

The service does not need to know the sorting algorithm. 
It receives a strategy and calls its `sort()` method. 
The API selects the appropriate strategy from the `order_by` query parameter.

This keeps the service open to new ordering rules without adding a growing chain of sorting 
conditionals to the service itself.

## 4. Test strategy

The suite deliberately separates three levels:

| Test level | Files | What it verifies |
|---|---|---|
| Unit | `tests/unit/` | Strategy ordering and service behaviour in isolation. |
| Integration | `tests/integration/` | Real SQLite persistence and service/repository collaboration. |
| API | `tests/api/` | HTTP status codes, request validation, response bodies and routing. |

### Fixtures

`tests/conftest.py` provides reusable fixtures:

- `database_path`: a unique SQLite database path for each test.
- `repository`: a real repository connected to the temporary database.
- `sample_tasks`: predictable test data.
- `mock_repository`: a mock for isolated service tests.
- `client`: a FastAPI TestClient using a temporary database.

Temporary databases prevent tests from contaminating one another or the developer's 
local database.

### Mocking

Unit tests mock the repository to verify service decisions without SQLite. 
For example, a blank task title must raise a `ValueError` and must not call the repository.

Integration tests intentionally do **not** mock the database. 
They check that SQL, persistence, mapping, and service collaboration work together.

API tests use the real application and temporary SQLite database. 
This is more valuable than mocking every endpoint dependency because it exercises routing, 
validation, service logic, and persistence as a connected path.

## 5. Run the tests and coverage

Run the complete suite:

```bash
pytest
```

![Test](./screenshots/test_intapi.jpg)

Run with branch coverage and a readable missing-lines report:

```bash
pytest --cov=intapi --cov-branch --cov-report=term-missing
```
![Test Coverage](./screenshots/test_coverage_intapi.jpg)

Create an HTML report:

```bash
pytest --cov=intapi --cov-branch --cov-report=html
```
![HTML Coverage](./screenshots/html_coverage_intapi.jpg)

Then open `htmlcov/index.html` in a browser.
![HTML Coverage Report](./screenshots/html_coverage_report_intapi.jpg)

The project enforces a minimum **85% total coverage** through `pyproject.toml`. 

## 6. Run quality checks locally

```bash
ruff check .
```
![Ruff Check](./screenshots/ruff_check_intapi.jpg)

Ruff checks common errors, imports, and selected Python style rules. 

## 7. Continuous Integration with GitHub Actions

The workflow is `.github/workflows/ci.yml`. 
It runs on pushes and pull requests targeting `main` or `master`.

For both Python 3.11 and 3.12 it:

1. Checks out the repository.
2. Installs the project and development dependencies.
3. Runs Ruff lint checks.
4. Runs the full test suite with branch coverage.
5. Enforces the 85% coverage threshold.
6. Uploads `coverage.xml` as a workflow artifact.

## 8. Reviewing a failed pipeline

When a GitHub Actions run fails:

1. Open the repository's **Actions** tab.
2. Select the failed workflow run and the failing Python-version job.
3. Expand the red step and read the **first meaningful traceback or Ruff diagnostic**. Later errors may be consequences of the first failure.
4. Reproduce locally using the same command shown in the workflow.
5. Classify the failure:
   - **Import/dependency failure:** inspect `pyproject.toml` and installation logs.
   - **Lint failure:** run `ruff check .` and fix the reported file and line.
   - **Unit failure:** inspect the isolated service or strategy behaviour.
   - **Integration failure:** inspect SQLite setup, SQL, and repository mapping.
   - **API failure:** inspect request payload, validation response, status code, and endpoint behaviour.
   - **Coverage failure:** inspect the missing-line report and decide whether the behaviour needs a test.
6. Fix the cause, rerun the complete local checks, commit, and push.
7. Confirm the new workflow run is green before merging.

A failing test should not be hidden, nor should the coverage threshold be lowered.
A test should only be changed when its expected behaviour was incorrect.

## Design decisions and trade-offs

- SQLite keeps the project runnable without an external database server.
- The repository protocol separates persistence from business logic.
- Strategy objects isolate interchangeable ordering algorithms.
- Unit tests are fast and use mocks only at a meaningful boundary.
- Integration tests use a real temporary database to catch wiring and SQL issues.
- API tests use FastAPI's test client to verify the external contract.
- The CI matrix catches Python-version-specific issues across supported versions.

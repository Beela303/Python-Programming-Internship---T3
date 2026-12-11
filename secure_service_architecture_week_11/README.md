# Secure Service Architecture

A team-sized Python task API demonstrating separation of concerns, service/repository
patterns, environment configuration, secret handling, validation, and least privilege.

![Docs](./screenshots/docs_ssa.jpg)

### Docs
[Architecture](./docs/architecture.md)

[Threat checklist](./docs/architecture.md)

[Architectural decisions](./docs/adr/0001-layered-architecture.md)

## Stack
- FastAPI: HTTP API
- Pydantic Settings: environment-based configuration
- Pydantic: input/output validation
- SQLAlchemy 2: persistence
- pytest + httpx: tests

## Screenshots
![Docs](./screenshots/docs_ssa.jpg)

Run:
![Run](./screenshots/run_ssa.jpg)

Secret Key generation:
![Secret Key generation](./screenshots/secret_key_ssa.jpg)

API:
![API](./screenshots/api_ssa.jpg)

Protected routes:
![Protected routes](./screenshots/protected_routes_ssa.jpg)

Health:
![Health](./screenshots/docs_health_ssa.jpg)

Create task:
![Create task](./screenshots/docs_create_task_ssa.jpg)
![Create task](./screenshots/docs_create_task_2_ssa.jpg)

List tasks:
![List tasks](./screenshots/docs_list_tasks_ssa.jpg)

Get task:
![get task](./screenshots/docs_get_task_ssa.jpg)
![get task](./screenshots/docs_get_task_ssa.jpg)

Delete task:
![delete task](./screenshots/docs_delete_task_ssa.jpg)
![delete task](./screenshots/docs_delete_task_ssa.jpg)

Update task:
![Update task](./screenshots/docs_update_task_ssa.jpg)

Tests:
![Tests](./screenshots/test_ssa.jpg)

## Structure

```text
app/
  api/          routes and Pydantic schemas
  core/         settings and security
  db/           engine, sessions, ORM model
  repositories/ database queries
  services/     business rules
  main.py       application factory / dependency wiring
tests/
docs/
  architecture.md
  threat-checklist.md
  adr/0001-layered-architecture.md
.env.example
```

API: Handles HTTP requests and responses
SCHEMAS: Validates incoming and outgoing data
SERVICES: Contains business logic
REPOSITORIES: Handles database operations
CORE: Handles configuration and security
DATABASE: Manages database connections and models

## Project Architecture
Task management API that supports: 
-Creating tasks
-Retrieving individual tasks
-Listing tasks
-Deleting tasks
-Validating incoming requests
-Protecting endpoints using API-key authentication

### Architecture diagram
```code
HTTP Client -> API/Routes -> Pydantic Validation -> Task Service (Business Logic) -> Task Repository (Data Access) -> Database    Environment Variables -> Settings -> Application Factory
```

## Windows CMD setup

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`. Set `API_KEY` to a long random value. Generate one with:

```bat
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

![Secret Key generation](./screenshots/secret_key_ssa.jpg)

## Run

```bat
uvicorn app.main:app --reload
```

![Run](./screenshots/run_ssa.jpg)

- Docs: http://127.0.0.1:8000/docs
![Docs](./screenshots/docs_ssa.jpg)

- Public health check: http://127.0.0.1:8000/health
![Health](./screenshots/docs_health_ssa.jpg)

- Protected routes: `/api/v1/tasks`
![Protected routes](./screenshots/protected_routes_ssa.jpg)

![Create task](./screenshots/docs_create_task_ssa.jpg)
![Create task](./screenshots/docs_create_task_2_ssa.jpg)
![List tasks](./screenshots/docs_list_tasks_ssa.jpg)
![get task](./screenshots/docs_get_task_ssa.jpg)
![get task](./screenshots/docs_get_task_ssa.jpg)
![delete task](./screenshots/docs_delete_task_ssa.jpg)
![delete task](./screenshots/docs_delete_task_ssa.jpg)
![Update task](./screenshots/docs_update_task_ssa.jpg)

Send `X-API-Key: <your API_KEY>` to protected routes. Example:

```bash
curl http://127.0.0.1:8000/api/v1/tasks -H "X-API-Key: your-secret"
```

![API](./screenshots/api_ssa.jpg)

## Test

```bat
python -m pytest -v
```
![Tests](./screenshots/test_ssa.jpg)
# TaskFlow API

A typed REST API built with Python, FastAPI, and Pydantic. 
It demonstrates RESTful endpoint design, request and response validation, dependency injection, HTTP status codes, JSON communication, structured errors, automated tests, and automatic API documentation.
![Docs](./screenshots/docs_api.jpg)

## Features

- Create, retrieve, update, and delete tasks.
- Validate requests with Pydantic.
- Use typed request and response schemas.
- Inject a task service into route handlers.
- Return consistent JSON errors for validation and application-level failures.
- Generate OpenAPI documentation.
- Test API behavior using Pytest and FastAPI's TestClient (powered by HTTPX).

## Requirements

- Python 3.11 or newer
- pip

## Installation

Create a virtual environment from the project root:

```bash
python -m venv venv
```

Activate it:

**Windows Command Prompt**
```cmd
.venv\Scripts\activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m uvicorn app.main:app --reload
``` 

Local base URL: `http://127.0.0.1:8000`

## Automatic documentation

- Swagger UI: `http://127.0.0.1:8000/docs`
![Docs](./screenshots/docs_api.jpg)
- ReDoc: `http://127.0.0.1:8000/redoc`
![ReDoc](./screenshots/redoc_api.jpg)
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
![JSON](./screenshots/json_api.jpg)

## API endpoints

| Method | Endpoint | Description | Success |
|---|---|---|---|
| POST | `/api/v1/tasks` | Create a task | 201 |
| GET | `/api/v1/tasks` | List tasks | 200 |
| GET | `/api/v1/tasks/{task_id}` | Retrieve a task | 200 |
| PATCH | `/api/v1/tasks/{task_id}` | Update task fields | 200 |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task | 204 |
| GET | `/health` | Health check | 200 |

![Post/Add task](./screenshots/post_api.jpg)

## Example request

```json
{
  "title": "Learn FastAPI",
  "description": "Build a typed REST API",
  "priority": "high"
}
```

`title` is required and must contain 3–100 characters. 
`description` is optional and has a maximum length of 500 characters. 
`priority` can be `low`, `medium`, or `high`.

## Error contract

Errors use a consistent JSON structure:

```json
{
  "error": {
    "code": "TASK_NOT_FOUND",
    "message": "Task with ID 99 was not found.",
    "details": null
  }
}
```

Validation errors use the `VALIDATION_ERROR` code and include validation details. 
Empty PATCH requests return `400`; 
invalid input returns `422`; 
missing tasks return `404`.

## Run tests

```bash
python -m pytest -v
```
![Tests](./screenshots/pytest_api.jpg)

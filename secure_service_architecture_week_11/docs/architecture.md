# Architecture and refactor

```mermaid
flowchart TD
  Client[HTTP client] --> API[FastAPI routes]
  API --> Schema[Pydantic validation]
  API --> Service[Task service]
  Service --> Repo[Task repository]
  Repo --> DB[(SQL database)]
  Env[Environment variables / .env] --> Settings[Settings]
  Settings --> App[Application factory]
  App --> API
  App --> DB
```

## Request flow
1. FastAPI receives the request.
2. Pydantic validates the input and enforces field constraints.
3. An API-key dependency protects task routes.
4. The route delegates to the service.
5. The service applies business rules.
6. The repository performs database operations.
7. FastAPI serializes the response using `TaskRead`.

## Layer ownership

| Layer | Responsibility | Avoid |
|---|---|---|
| API | HTTP, routing, status codes | SQL and business policy |
| Schemas | Input/output contracts | Database access |
| Service | Business rules | HTTP request objects |
| Repository | Persistence queries | HTTP status codes |
| Core | Configuration/security helpers | Feature workflows |
| DB | Engine, sessions, ORM model | Response formatting |

The application factory is the composition root: it constructs the engine and session
factory, then injects the session dependency into the router.

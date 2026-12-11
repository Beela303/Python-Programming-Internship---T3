# ADR 0001: Adopt layered service/repository architecture

- Status: Accepted
- Date: 2026-12-05

## Context
Mixing HTTP handling, business rules, and SQL in route functions makes a growing
service difficult to test and review. Configuration and credentials must also vary
between development, testing, and production without source-code edits.

## Decision
Use FastAPI routes as the HTTP boundary, Pydantic schemas for contracts, a service
layer for business rules, and repositories for persistence. Load configuration from
environment variables using a Settings object. Inject database sessions through the
application factory. Protect task endpoints with an API-key dependency.

## Consequences
Benefits: clearer ownership, isolated service tests, replaceable persistence, and
environment-specific configuration.

Costs: more files and abstractions than a single-file app. The shared API key is a
teaching example only; production needs per-client credentials and authorization.
`create_all` is used for this exercise; production schema evolution should use Alembic.

## Alternatives
- Single-file app: rejected because responsibilities become tightly coupled.
- SQL directly in routes: rejected because transport and persistence become coupled.
- Full ports-and-adapters architecture: deferred as unnecessary complexity for this scope.

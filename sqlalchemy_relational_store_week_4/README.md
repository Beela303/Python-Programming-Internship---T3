# Relational Store: SQLite → SQLAlchemy

An intermediate Python project for learning relational modelling and a maintainable persistence layer. It models a small bookstore, supports transactional order creation, demonstrates SQLAlchemy Core and ORM, and tests rollback behavior.

![Demo](./screenshots/demo_sql.jpg)

## Learning outcomes

- Inspect raw SQLite and understand tables, primary keys, foreign keys, constraints, and joins.
- Define ORM models with SQLAlchemy 2.x typed mappings.
- Express one-to-many and many-to-many-through relationships.
- Use sessions and explicit transaction boundaries.
- Keep business rules in a service and database operations in repositories.
- Seed repeatable demo data.
- Test successful CRUD operations and transaction rollback.
- Understand schema migration workflows with Alembic.

## Domain model

- **Author** 1 → many **Book**
- **Customer** 1 → many **Order**
- **Order** 1 → many **OrderItem**
- **Book** 1 → many **OrderItem**

`OrderItem` is an association object between `Order` and `Book`: it stores quantity and the unit price at purchase time. This preserves historical order prices if a book's current price changes.

Important constraints:
- `Book.price >= 0`
- `Book.stock >= 0`
- `OrderItem.quantity > 0`
- Foreign keys connect related records.
- Order totals are derived from line items, rather than stored redundantly.

## Project layout

```text
relational_store/
├── __init__.py
├── config.py
├── database.py
├── models.py
├── repositories.py
├── services.py
├── raw_sqlite_demo.py
└── seed.py
tests/
├── conftest.py
└── test_store.py
alembic.ini
migrations/
├── env.py
└── versions/
    └── 0001_initial_schema.py
pyproject.toml
requirements.txt
```

## Setup

Python 3.11+ is recommended.

```bash
python -m venv venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate

python -m pip install -r requirements.txt
```

## Run the project

Create the schema and load demo data:

```bash
python -m relational_store.seed
```

Place yourself in the directory containing `relational_store/`, then run the command above. The default database is `store.db` in the current working directory. Set `DATABASE_URL` to override it, for example:

```bash
# macOS/Linux
DATABASE_URL=sqlite:///./demo.db python -m relational_store.seed
# Windows PowerShell
$env:DATABASE_URL="sqlite:///./demo.db"
python -m relational_store.seed
```

Run the raw SQLite example:

```bash
python -m relational_store.raw_sqlite_demo
```
![Demo](./screenshots/demo_sql.jpg)

Run tests:

```bash
pytest
```
![Tests](./screenshots/tests_sql.jpg)

## Example usage

```python
from decimal import Decimal

from relational_store.database import create_schema, make_session_factory
from relational_store.services import StoreService

engine = create_schema("sqlite:///./store.db")
SessionFactory = make_session_factory(engine)

with SessionFactory() as session:
    service = StoreService(session)
    order = service.place_order(
        customer_id=1,
        items=[(1, 2)],  # (book_id, quantity)
    )
    print(order.id, order.total)
```
![Example Usage](./screenshots/example_usage_sql.jpg)

The service method owns the transaction using `session.begin()`. Do not call `commit()` in each repository method: doing so would make a multi-step operation difficult to roll back as one unit.

## Architecture

- `models.py`: relational schema and ORM mappings only.
- `repositories.py`: persistence queries and CRUD operations.
- `services.py`: business rules and transaction boundaries.
- `database.py`: engine, SQLite foreign-key enforcement, and session factory.
- `seed.py`: deterministic demo-data setup.
- `tests/`: behavior tests using a temporary SQLite database.

This is a small project but in a larger application, repositories will be injected into services or define interfaces for persistence adapters. Here, repositories receive the current session, so the service controls the unit of work.

## Raw SQLite vs SQLAlchemy

`raw_sqlite_demo.py` demonstrates parameterized SQL using Python's built-in `sqlite3`. It is useful for understanding SQL and transactions directly. SQLAlchemy Core provides SQL expression objects and connection-level execution; SQLAlchemy ORM adds identity management and object relationships. The ORM does not eliminate SQL knowledge—joins, indexes, constraints, and query plans still matter.

## Migrations with Alembic

`Base.metadata.create_all()` is convenient for local demos and tests, but it does not update an existing schema when models change. For a maintained application, use versioned migrations:

```bash
alembic upgrade head
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
alembic downgrade -1
```

Before autogenerating a migration, update `DATABASE_URL` in the environment and ensure Alembic can import the model metadata. Review every generated migration; autogeneration is a proposal, not a substitute for review. The included initial migration illustrates the versioned-migration pattern; for a fresh database, either use `create_schema()` for the learning workflow or configure `DATABASE_URL` and run Alembic, rather than mixing both approaches.

## Transaction behavior

`StoreService.place_order()` performs these steps in one transaction:
1. Validate the customer and requested books.
2. Check quantities and available stock.
3. Decrement stock.
4. Create the order and line items.
5. Commit only when the complete operation succeeds.

If any step raises an exception, SQLAlchemy rolls back the whole transaction. The tests verify that insufficient stock does not leave a partial order or reduced stock.
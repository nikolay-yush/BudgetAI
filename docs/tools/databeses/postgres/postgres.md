# PostgreSQL

## 🎯 Short overview

Primary relational database for **BudgetAI**, storing user accounts, financial entities, audit/activity data, and versioned schema history.

Provides ACID transactions, relational integrity, precise monetary calculations, and reliable schema versioning.

## ⚙️ Technical overview

### Current Setup & Scope

- **Infrastructure:** Runs in Docker and is controlled via root `Makefile` targets:
  - `make migrate`
  - `make migration`
  - `make downgrade`
  - `make db-shell`
  - `make reset-db`
- **ORM:** SQLAlchemy 2 with asynchronous PostgreSQL access through `asyncpg`.
- **Connection management:** A shared async engine is configured in `app/db/postgres/engine.py` and disposed during application shutdown.
- **Migrations:** All schema changes go exclusively through Alembic.
- **Base model:** Shared declarative `Base` is defined in `app/db/postgres/base.py`.
- **Model registration:** Models are imported through `app/db/postgres/models.py` so Alembic can discover their metadata.
- **Initial schema:** The `users` model includes:
  - Internal integer `id` and public UUID `public_id`.
  - Case-insensitive unique email index (`lower(email)`).
  - Composite `(created_at, id)` index.
  - GIN trigram index on `full_name` (requires `pg_trgm`).

### Rules & Edge Cases

- **Migrations:** Never modify the database schema manually; use Alembic migrations.
- **Extensions:** Enable required PostgreSQL extensions (e.g. `pg_trgm`) before applying dependent migrations.
- **Money representation:** Always use `NUMERIC` with Python `Decimal` for monetary amounts and balances. Never use floating-point types.
- **Transactions:** Keep related database changes within a single transaction. Transaction boundaries and commit/rollback decisions belong to the service layer.
- **Relationships:** Use foreign keys and database constraints to enforce data integrity rather than relying exclusively on application-side checks.
- **Public identifiers:** Expose `public_id` in external APIs; use internal integer IDs for database relations.
- **Async sessions:** Use the shared session factory and inject sessions through FastAPI dependencies. Do not create a new engine per request.

## 📝 Notes

- **Source of truth:** PostgreSQL is the primary persistent storage for users, wallets, categories, transactions, and other financial records.
- **Redis separation:** Temporary authentication codes, rate limits, and cache data belong in Redis, not PostgreSQL.
- **Environment isolation:** Development, testing, and production must use separate databases and credentials. Tests must never run against development or production databases.
- **Test migrations:** Apply Alembic migrations to the test database before running database-dependent tests.
- **Schema changes:** Generate migrations after model changes, review the generated SQL, and verify both upgrade and downgrade paths.
- **Future extensions:** Additional relations, audit structures, receipt data, and `pgvector` integration will be documented as the corresponding features are implemented.
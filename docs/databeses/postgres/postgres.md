# PostgreSQL — Main DB

## Overview
Primary relational database for **BudgetAI**, storing user accounts, financial entities, audit/activity data, and versioned schema history.

## Why PostgreSQL
- **Financial data integrity:** ACID transactions and foreign keys keep balances, categories, and ledger records consistent.
- **Exact money types:** `NUMERIC` (`Decimal`) avoids floating-point rounding bugs in budgets and transactions.
- **Rich indexing & types:** Supports B-tree indexes, GIN trigram search (`pg_trgm`), `UUID`, timezone-aware timestamps (`TIMESTAMPTZ`), and `JSONB` (useful later for extracted receipt data or AI snapshots).
- **Predictable stack:** Mature tooling with `SQLAlchemy` and `Alembic`, running cleanly in Docker with low overhead.

## Current Setup & Scope
- **In place now:**
  - Runs as a container service in Docker and is managed through root `Makefile` targets (`make migrate`, `make migration`, `make downgrade`, `make db-shell`, `make reset-db`).
  - Schema changes are versioned through `Alembic` migrations rather than manual SQL edits.
  - First model (`users`) is in place with `id` + `public_id`, case-insensitive unique email index (`lower(email)`), composite `(created_at, id)` index, and GIN trigram index on `full_name` (requires `pg_trgm`).
- **Deferred parts:** Full ER diagram, cross-table relations, and `Redis` / `pgvector` details will be added once core financial models (`wallets`, `categories`, `transactions`) are in place.

## Notes & Rules & Edge Cases
- Apply all schema changes through `Alembic` migrations instead of ad-hoc SQL edits, and verify required extensions (`pg_trgm`) are enabled before running dependent index migrations.
- Always use `NUMERIC` (`Decimal`) rather than floating-point types for monetary amounts and balances.

## Decisions
- **[2026-12-15] PostgreSQL as primary database**
  - **Context:** Financial ledgers, balances, and multi-entity workflows require strict consistency, exact decimal arithmetic, and flexible querying without fragmenting core data across multiple stores.
  - **Decision:** Use PostgreSQL as the primary database for strict transactional integrity, `NUMERIC` precision, and rich indexing (`B-tree`, `GIN`, `JSONB`).
  - **Alternatives:** Document or NoSQL stores, or relaxing relational constraints in favor of application-level consistency.
  - **Consequences:** Keep relational invariants and schema migrations disciplined in PostgreSQL/Alembic while offloading ephemeral state and caches to Redis.
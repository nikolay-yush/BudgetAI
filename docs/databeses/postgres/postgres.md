# PostgreSQL - Main DB

## Why PostgreSQL
- **Financial data integrity:** ACID transactions and foreign keys keep balances, categories, and ledger records consistent.
- **Exact money types:** `NUMERIC` (`Decimal`) avoids floating-point rounding bugs in budgets and transactions.
- **Rich indexing & types:** Supports B-tree indexes, GIN trigram search (`pg_trgm`), `UUID`, timezone-aware timestamps (`TIMESTAMPTZ`), and `JSONB` (useful later for extracted receipt data or AI snapshots).
- **Predictable stack:** Mature tooling with `SQLAlchemy` and `Alembic`, running cleanly in Docker with low overhead.

## What Is in Place Now
- **Runtime & access:** PostgreSQL runs as a service in Docker and is managed via root `Makefile` targets (`make migrate`, `make migration`, `make downgrade`, `make db-shell`, `make reset-db`).
- **Migrations:** Schema changes are versioned through `Alembic` migrations rather than manual SQL edits.
- **First model (`users`):** Implemented with `id` + `public_id`, case-insensitive unique email index (`lower(email)`), composite `(created_at, id)` index, and GIN trigram index on `full_name` (requires `pg_trgm`).
- **Deferred parts:** Full ER diagram, cross-table relations, and `Redis` / `pgvector` details will be added once core financial models (`wallets`, `categories`, `transactions`) are in place.

## Decisions
- **[2026-12-15] PostgreSQL as primary database:** Chosen for strict transactional consistency, `NUMERIC` precision, and flexible indexing (`B-tree`, `GIN`, `JSONB`) over document or NoSQL stores.
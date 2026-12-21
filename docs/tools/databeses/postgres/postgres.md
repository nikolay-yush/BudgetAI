# PostgreSQL

# 🎯 Short overview

Primary relational database for **BudgetAI**, storing user accounts, financial entities, audit/activity data, and versioned schema history.

**What problems it solves:**
* **Ledger & balance drift:** ACID transactions and foreign keys enforce consistency across accounts, categories, and financial records.
* **Rounding bugs:** `NUMERIC` (`Decimal`) avoids floating-point precision loss in budgets and transactions.
* **Search & flexible payloads:** Combines B-tree indexes, `pg_trgm` GIN trigram search, `UUID`, `TIMESTAMPTZ`, and `JSONB` (for future receipt extracts or AI snapshots).
* **Schema drift:** Versioned `Alembic` migrations keep database state reproducible across environments.

**Why it beats alternatives (for this role):**
Compared to NoSQL/document stores or relying on application-side checks, PostgreSQL pairs strict relational invariants with mature `SQLAlchemy` / `Alembic` ergonomics and low-overhead Docker operation.

# ⚙️ Technical overview

### Current Setup & Scope
* **In place now:**
  * Runs in Docker and is controlled via root `Makefile` targets (`make migrate`, `make migration`, `make downgrade`, `make db-shell`, `make reset-db`).
  * Schema changes go exclusively through `Alembic` migrations.
  * Initial `users` model includes `id` + `public_id`, case-insensitive unique email index (`lower(email)`), composite `(created_at, id)` index, and a GIN trigram index on `full_name` (requires `pg_trgm`).
* **Deferred parts:** Full ER diagram, cross-table relations, and `Redis` / `pgvector` details will be added once `wallets`, `categories`, and `transactions` are in place.

### Rules & Edge Cases
* **Migrations & extensions:** Never make ad-hoc SQL edits; confirm required extensions (such as `pg_trgm`) are enabled before running dependent index migrations.
* **Money representation:** Always use `NUMERIC` (`Decimal`) instead of floating-point types for monetary amounts and balances.


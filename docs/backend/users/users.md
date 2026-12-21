# Feature: Users

## 🎯 Short overview
Manages user accounts, profile data, verification status, access roles (`UserRole`), lifecycle states (`UserStatus`), and activity timestamps in **BudgetAI**.

**What problems it solves:**
* Prevents duplicate accounts caused by email casing differences and enables fast partial-name profile search.
* Separates internal database identifiers from external API references while keeping relational joins and cursor pagination fast.
* Establishes a clear foundation for account moderation, access control, and safe profile serialization before full API layers are finished.

## ⚙️ Technical overview

- **Data representation:**
  - Stored in the `users` PostgreSQL table (`User` model in `app/features/users/models.py`, `eager_defaults = True`) with `UserRole` and `UserStatus` enums (`app/features/users/enums.py`, persisted as `.value`).
  - Core fields: `id` (internal PK), `public_id` (unique `UUID` for external contracts), `email`, `hashed_password`, `full_name`, `avatar_key`, `email_verified`, `role`, `status`, `ban_reason`, and timestamps (`last_login_at`, `last_seen_at`, `created_at`, `updated_at`).
  - Indexes: `uq_users_email_lower` (unique on `lower(email)`), `ix_users_created_at_id` (composite `(created_at, id)`), and `ix_users_full_name_trgm` (GIN trigram index on `full_name` via `gin_trgm_ops`).
  - Current status: table, model, enums, and indexes are in place; endpoints, schemas, and service/repository layers are still being built out.

- **Processing flow:**
  - Incoming requests pass through router and service layers, normalize inputs (such as trimming/lowercasing `email`), and validate roles and account status.
  - Repository/model operations execute against PostgreSQL and map results into external schemas.
  - Potential problem areas: duplicate conflicts on `uq_users_email_lower`, non-active accounts attempting restricted actions, missing `pg_trgm` extension during migrations, and write amplification from frequent `last_seen_at` updates.

- **Result:**
  - Validated, persisted user records and profile responses with predictable error handling, without exposing internal `id` values or `hashed_password` externally.

## 📝 Notes
- Always normalize `email` (lowercase and trim) before lookups and handle `uq_users_email_lower` conflicts cleanly.
- Block restricted actions for non-active accounts and keep `ban_reason` consistent when suspending or restoring users.
- Throttle or batch `last_seen_at` updates instead of writing on every request.
- Never return `hashed_password` in API responses.
- Keep enum changes synced with Alembic migrations and verify `pg_trgm` is enabled before applying `ix_users_full_name_trgm`.

## 💡 Decisions

- **[2026-12-15] 🔴 Dual `id` and `public_id` identifiers on `User`**
  - Context: Internal joins and cursor pagination favor compact integers, while external APIs should hide sequential IDs.
  - Decision: Keep `id` as internal PK and expose `public_id` (`UUID`) externally.
  - Alternatives: Exposing sequential `id` values; using `UUID` alone as PK with heavier index keys on related tables.
  - Consequences: Use `id` internally for joins/pagination and map external references through `public_id`.

- **[2026-12-15] 🟠 Case-insensitive email uniqueness and trigram index on `full_name`**
  - Context: Users enter emails with varying casing and need partial-name profile search.
  - Decision: Enforce uniqueness on `lower(email)` (`uq_users_email_lower`) and add a GIN `gin_trgm_ops` index on `full_name`.
  - Alternatives: Plain `unique=True` on `email` or standard B-tree indexes for substring/trigram queries.
  - Consequences: Normalize `email` consistently in code and ensure `pg_trgm` is enabled before migrations.
  
- **[2026-12-16] 🟠 Implemented service, repository, and Pydantic schemas**
  - Added the `service -> repository` layers and validation/response schemas for user operations.

- **[2026-12-17] 🔵 Added test coverage for Users module**
  - Covered the Users feature with tests.
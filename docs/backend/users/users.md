# Feature: Users

## Overview
Manages user accounts, profile data, verification status, access roles (`UserRole`), account lifecycle states (`UserStatus`), and basic activity timestamps in **BudgetAI**. Currently, the `users` table, `User` model, enums, and PostgreSQL indexes are implemented, while endpoints, schemas, and service/repository layers are still being built out.

## Technical essence of data:
- **Data representation:**
  - Stored in the `users` PostgreSQL table (`User` model in `app/features/users/models.py`, `eager_defaults = True`) with `UserRole` and `UserStatus` enums (`app/features/users/enums.py`, persisted as `.value`).
  - Key fields: `id` (internal primary key), `public_id` (unique `UUID` for external references), `email`, `hashed_password`, `full_name`, `avatar_key`, `email_verified`, `role`, `status`, `ban_reason`, and activity/audit timestamps (`last_login_at`, `last_seen_at`, `created_at`, `updated_at`).
  - Indexes: `uq_users_email_lower` (unique on `lower(email)`), `ix_users_created_at_id` (composite index `(created_at, id)`), and `ix_users_full_name_trgm` (GIN trigram index on `full_name` using `gin_trgm_ops`).
- **Processing & Flow:**
  - Requests pass through the router and service layer, normalize inputs (such as `email`), validate roles and account status, execute queries via the repository/model layer against PostgreSQL, and shape safe responses.
- **Expected Result:**
  - Validated and persisted user records or profile data with predictable error handling, without exposing internal `id` values or `hashed_password` in external responses.

## Notes & Rules & Edge Cases:
- Normalize `email` (lowercase and trim) before lookups and handle duplicate email conflicts on `uq_users_email_lower`.
- Restrict actions when account `status` is not active, and keep `ban_reason` aligned when blocking or restoring an account.
- Throttle or batch `last_seen_at` updates instead of writing on every request to avoid excess write load on `users`.
- Never return `hashed_password` in API responses.
- Keep enum updates synchronized with Alembic migrations, and ensure `pg_trgm` is enabled in PostgreSQL before applying `ix_users_full_name_trgm`.

## Decisions:
- **[2026-12-15]** Dual `id` and `public_id` identifiers on `User`
  - **Context:** Internal relational joins and cursor pagination benefit from compact integer keys, while external APIs should not expose sequential IDs.
  - **Decision:** Keep `id` as the internal primary key and use a unique `public_id` (`UUID`) for external contracts.
  - **Alternatives:** Exposing sequential `id` values externally; using a `UUID` alone as primary key with heavier index keys on related tables.
  - **Consequences:** Use `id` for internal joins and pagination, and map external references through `public_id`.

- **[2026-12-15]** Case-insensitive email uniqueness and trigram index on `full_name`
  - **Context:** Users may enter emails with different casing and search profiles by partial name matches.
  - **Decision:** Enforce case-insensitive uniqueness via `uq_users_email_lower` (`lower(email)`) and index `full_name` with a GIN `gin_trgm_ops` index.
  - **Alternatives:** Relying on a plain `unique=True` constraint on `email` or standard B-tree indexes for substring/trigram lookups.
  - **Consequences:** Normalize `email` consistently in application code and ensure `pg_trgm` is enabled before running migrations.
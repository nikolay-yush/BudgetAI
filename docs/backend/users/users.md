# Feature: Users

## Overview
Manages user accounts, profile attributes, email verification state, access roles (`UserRole`), account lifecycle status (`UserStatus`), and activity tracking in **BudgetAI**. Currently the `User` SQLAlchemy model, enums, and PostgreSQL indexes are defined; HTTP endpoints, schemas, and service/repository layers will be added during feature implementation.

## Models, Endpoints & Flow
- **Table & Model:** `users` (`User` in `app/features/users/models.py`), with `eager_defaults = True`.
- **Enums:** `UserRole` (`user_role_enum`) and `UserStatus` (`user_status_enum`) in `app/features/users/enums.py`, persisted via enum `.value` strings.
- **Identifiers & Profile:** `id` (`Integer`, PK, autoincrement), `public_id` (`UUID`, unique, `uuid4` default), `email` (`String(255)`), `hashed_password` (`String(255)`), `full_name` (`String(150)`, nullable), `avatar_key` (`String(512)`, nullable).
- **Access & Lifecycle:** `email_verified` (`Boolean`, default/server_default `false`), `role` (`UserRole`, default `USER`), `status` (`UserStatus`, default `ACTIVE`), `ban_reason` (`String(500)`, nullable).
- **Activity & Timestamps:** `last_login_at` (`DateTime(timezone=True)`, nullable), `last_seen_at` (`DateTime(timezone=True)`, nullable), `created_at` and `updated_at` (`DateTime(timezone=True)`, server timestamps).
- **Indexes:**
  - `uq_users_email_lower` — unique index on `lower(email)`.
  - `ix_users_created_at_id` — composite B-tree index on `(created_at, id)`.
  - `ix_users_full_name_trgm` — GIN index on `full_name` using `gin_trgm_ops` (requires `pg_trgm`).
- **Planned Flow:** Registration and profile lookup/update will normalize email and attributes, enforce role/status checks, and avoid exposing internal identifiers or password hashes in API responses.

## Rules & Edge Cases
- **Case-insensitive email uniqueness:** Normalize/lowercase `email` before lookups and handle unique constraint conflicts on `uq_users_email_lower` cleanly.
- **Enum changes:** Because `role` and `status` store `.value` strings in PostgreSQL enum types, adding or renaming enum members requires a coordinated Alembic migration.
- **Account status & bans:** Restrict actions when `status` is not active, and handle `ban_reason` intentionally when suspending or restoring an account.
- **Activity tracking (`last_seen_at`):** Do not update `last_seen_at` on every single high-frequency request; throttle or batch updates to avoid unnecessary write load on `users`.
- **Sensitive fields & trigram index:** Never return `hashed_password` in schemas, and ensure the `pg_trgm` extension is enabled before applying migrations containing `ix_users_full_name_trgm`.

## Decisions
- **[2026-12-15]** Dual `id` and `public_id` identifiers on `User`
- **Context:** Internal relational joins and cursor pagination benefit from compact integer keys, while public APIs should not expose sequential record counts or guessable IDs.
- **Decision:** Keep sequential `id` as primary key alongside a non-null unique `public_id` (`UUID`).
- **Alternatives:** Using only `id` exposes sequential identifiers externally; using `UUID` alone as primary key adds heavier index keys across foreign tables.
- **Consequences:** Internal queries/joins can use `id`, while external contracts and references should map through `public_id`.

- **[2026-12-15]** Case-insensitive email uniqueness and GIN trigram search on `full_name`
- **Context:** Users may register or log in with mixed-case emails and search accounts by partial name matches.
- **Decision:** Enforce uniqueness via `uq_users_email_lower` (`lower(email)`) and index `full_name` with a GIN `gin_trgm_ops` index.
- **Alternatives:** Relying on a plain `unique=True` constraint on `email` allows case duplicates; standard B-tree indexes do not accelerate substring/trigram searches efficiently.
- **Consequences:** Application code must normalize email casing consistently, and migrations must ensure `pg_trgm` is available in PostgreSQL.
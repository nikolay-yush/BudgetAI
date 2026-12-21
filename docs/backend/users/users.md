# Feature: Users

## 🎯 Short overview

Manages user accounts, profile data, verification status, access roles (`UserRole`), lifecycle states (`UserStatus`), and activity timestamps in **BudgetAI**.

**What problems it solves:**
- Prevents duplicate accounts caused by email casing differences and enables fast partial-name profile search.
- Separates internal database identifiers from external API references while keeping relational joins and cursor pagination efficient.
- Establishes a foundation for account moderation, access control, and safe profile serialization.
- Provides a central user entity for authentication, authorization, and other application features.

## ⚙️ Technical overview

- **Data representation:**
  - Stored in the PostgreSQL `users` table (`User` model in `app/features/users/models.py`) with `eager_defaults = True`.
  - Enums `UserRole` and `UserStatus` are defined in `app/features/users/enums.py` and persisted using their `.value`.
  - Core fields:
    - `id` — internal integer primary key.
    - `public_id` — unique UUID used in external API contracts.
    - `email` — user email, unique case-insensitively.
    - `hashed_password` — password hash, never exposed externally.
    - `full_name`, `avatar_key` — profile information.
    - `email_verified` — email verification state.
    - `role` — user permissions category.
    - `status`, `ban_reason` — account lifecycle and moderation state.
    - `last_login_at`, `last_seen_at` — user activity.
    - `created_at`, `updated_at` — record timestamps.
  - Indexes:
    - `uq_users_email_lower` — unique index on `lower(email)`.
    - `ix_users_created_at_id` — composite index on `(created_at, id)`.
    - `ix_users_full_name_trgm` — GIN trigram index on `full_name` using `gin_trgm_ops`.
  - Current status: model, enums, indexes, repositories, services, schemas, router, and tests are implemented.

- **Processing flow:**
  - Incoming requests are validated through Pydantic schemas and the router layer.
  - Services coordinate business logic, validation, repository operations, transactions, and error handling.
  - Repositories execute database queries and persistence operations through SQLAlchemy 2 async.
  - User records are mapped into external response schemas without exposing internal identifiers or sensitive fields.
  - Authentication and authorization features use the user entity to verify account status, email verification, and access roles.
  - Potential problem areas: duplicate email conflicts, non-active users attempting restricted operations, missing `pg_trgm` extension during migrations, and excessive writes caused by frequent activity timestamp updates.

- **Result:**
  - A central user account entity with consistent identity, profile data, verification state, moderation controls, and activity tracking.
  - Provides a foundation for authentication, authorization, administration, and future user-related functionality.

## 📝 Notes

- Always normalize email by trimming whitespace and converting it to lowercase before lookups and registration.
- Handle conflicts on `uq_users_email_lower` explicitly.
- Never return `hashed_password` or internal `id` in public API responses.
- Use `public_id` for external user references and `id` for internal database relations.
- Block restricted actions for non-active accounts.
- Keep `ban_reason` consistent when banning or restoring users.
- Throttle or batch `last_seen_at` updates instead of writing on every request.
- Keep enum changes synchronized with Alembic migrations.
- Ensure `pg_trgm` is enabled before applying the trigram index migration.
- Authentication credentials, refresh tokens, verification codes, and reset tokens belong to the Auth feature, not the Users model.

## 💡 Decisions

  Importance:
    🔴 High — architecture or behavior  
    🟠 Medium — modification of partial functionality  
    🔵 Low — correction without radical changes

  **[2026-12-15] 🔴 Dual `id` and `public_id` identifiers on User**

  - Context: Internal joins and cursor pagination favor compact integers, while external APIs should hide sequential IDs.
  - Decision: Keep `id` as the internal PK and expose `public_id` (`UUID`) externally.
  - Alternatives: Exposing sequential IDs; using UUID alone as the primary key.
  - Consequences: Use `id` internally for joins and relations, and resolve external references through `public_id`.

  **[2026-12-15] 🟠 Case-insensitive email uniqueness and trigram index on `full_name`**

  - Context: Users may enter emails with different casing and need partial-name profile search.
  - Decision: Enforce uniqueness on `lower(email)` using `uq_users_email_lower` and add a GIN trigram index on `full_name`.
  - Alternatives: Plain unique constraint on email or standard B-tree index for substring search.
  - Consequences: Normalize email consistently and ensure `pg_trgm` is enabled before migrations.

  **[2026-12-16] 🟠 Implemented service, repository, and Pydantic schemas**

  - Context: User operations require separation of HTTP handling, business logic, and database access.
  - Decision: Implement the service → repository structure with validation and response schemas.
  - Consequences: Business logic stays in services, database operations in repositories, and API contracts in schemas.

  **[2026-12-17] 🔵 Added test coverage for Users module**

  - Context: User operations require regression protection and predictable behavior.
  - Decision: Cover the Users feature with automated tests.
  - Consequences: Changes to user management can be validated through the test suite before integration.

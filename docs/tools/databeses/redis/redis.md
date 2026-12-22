# Redis

## 🎯 Short overview

In-memory data store used by **BudgetAI** for temporary authentication state, rate limiting, caching, and lightweight background coordination.

Keeps short-lived and frequently updated data outside PostgreSQL, using native TTL expiration.

## ⚙️ Technical overview

- **Connection factory (`connection.py`):** Creates asynchronous Redis clients using application settings. Supports selecting a specific Redis DB index.
- **Client registry (`registry.py`):** Creates and registers named Redis clients (e.g. `auth`, `presence`).
- **Dependencies (`dependencies.py`):** Provides access to registered clients through FastAPI dependencies.
- **Application lifecycle (`lifespan`):** Creates clients at startup, stores them in `app.state.redis_clients`, checks connectivity, and closes them at shutdown.

### Client access flow

1. `registry.py` creates Redis clients.
2. `lifespan` stores them in `app.state.redis_clients`.
3. `dependencies.py` retrieves the required client using `request.app.state.redis_clients`.
4. Routers receive clients through `Depends` and pass them to services via constructors.

Each client is created once and reused. Services do not create or manage Redis connections themselves.

## 📝 Notes

- **Data ownership:** Redis stores ephemeral or derived data; PostgreSQL remains the source of truth for persistent user and financial records.
- **Expiration:** Temporary keys must have explicit TTLs.
- **Database separation:** Different Redis DB indexes are accessed through separately registered clients.
- **Client reuse:** Use existing registered clients instead of creating new connections for individual operations.
- **Degraded mode:** Non-critical cache operations should handle misses and temporary Redis unavailability gracefully.
- **Future integrations:** Key naming conventions, TTL policies, caching, and queue configuration will be documented as corresponding features are implemented.
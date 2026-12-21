# Redis

# 🎯 Short overview

In-memory data store for **BudgetAI** handling short-lived authentication and security state, rate limiting, caching, and lightweight background coordination alongside PostgreSQL.

**What problems it solves:**
* **High write/read churn:** Keeps ephemeral counters, token tracking, and caches off PostgreSQL disk tables.
* **Abuse & auth pressure:** Absorbs rate limiting and refresh-token revocation checks without extra DB load.
* **Latency bottlenecks:** Speeds up repeated analytics aggregations and throttled activity updates.
* **Simple local orchestration:** Runs as a lightweight Docker service alongside PostgreSQL via the root `Makefile`.

**Why it beats alternatives (for this role):**
Compared to putting rate limits, revocation state, or caches in PostgreSQL tables, Redis delivers sub-millisecond operations, native TTL expiration, and clean separation between derived state and relational data.

# ⚙️ Technical overview

### Current Setup & Scope
* **In place now:**
  * Containerized service in the project stack, managed from the repository root (`Makefile`).
  * Targeted at auth session/token state, rate limits, short-lived analytics/AI result caching, and background job queues.
* **Deferred parts:** Concrete key naming conventions, TTLs, and queue/cache integration details will be added as auth, analytics, and receipt-processing modules land.

### Rules & Edge Cases
* **Source of truth:** Treat Redis as ephemeral or derived state—never as the primary store for persistent financial or user records.
* **Expiration:** Set explicit TTLs on temporary keys so stale entries cannot accumulate.
* **Degraded mode:** Handle cache misses and transient Redis unavailability gracefully on non-critical paths.

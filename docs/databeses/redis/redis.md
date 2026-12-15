# Redis — In-Memory Cache, Rate Limiter & Ephemeral State

## Overview
In-memory data store for **BudgetAI** handling short-lived authentication and security state, rate limiting, caching, and lightweight background coordination alongside PostgreSQL.

## Why Redis
- **Fast in-memory state:** Low-latency reads and writes for short-lived data that does not belong on PostgreSQL disk tables.
- **Auth & abuse protection:** Fits refresh token rotation/revocation tracking and rate limiting on sensitive endpoints without extra DB load.
- **Caching & async coordination:** Helps cache heavy analytics aggregations and coordinate background tasks or throttled activity updates.
- **Lightweight in Docker:** Runs cleanly alongside PostgreSQL with minimal memory overhead.

## Current Setup & Scope
- **In place now:**
  - Runs as a container service in the stack managed from the repository root (`Makefile`).
  - Intended for auth session/token state, rate limits, short-lived analytics/AI result caching, and background job queues.
- **Deferred parts:** Concrete key naming conventions, TTLs, and queue/cache integration details will be documented as auth, analytics, and receipt-processing features are implemented.

## Notes & Rules & Edge Cases
- Treat Redis as ephemeral/derived state and cache, not as the primary source of truth for persistent financial or user records.
- Set explicit TTLs on temporary keys and handle cache misses or transient Redis unavailability gracefully where non-critical paths allow.

## Decisions
- **[2026-12-15] Redis alongside PostgreSQL**
  - **Context:** Short-lived tokens, rate counters, caches, and background queues create write/read churn that should not burden primary relational tables.
  - **Decision:** Run Redis alongside PostgreSQL for ephemeral state, rate limiting, caching, and queues while keeping PostgreSQL as the single source of truth for persistent financial data.
  - **Alternatives:** Storing all rate limits, token revocation state, and caches directly in PostgreSQL tables.
  - **Consequences:** Keep persistent domain data in PostgreSQL and document key schemas and TTL rules as dependent features are implemented.
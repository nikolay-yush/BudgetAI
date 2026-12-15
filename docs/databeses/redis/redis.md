# Redis

## Why Redis
- **Fast in-memory state:** Low-latency reads and writes for short-lived data that does not belong on PostgreSQL disk tables.
- **Auth & abuse protection:** Fits refresh token rotation/revocation tracking and rate limiting on sensitive endpoints without extra DB load.
- **Caching & async coordination:** Helps cache heavy analytics aggregations and coordinate background tasks or throttled activity updates.
- **Lightweight in Docker:** Runs cleanly alongside PostgreSQL with minimal memory overhead.

## What Is in Place Now
- **Runtime:** Redis runs as a container service in the stack managed from the repository root (`Makefile`).
- **Role in architecture:** Intended for auth session/token state, rate limits, short-lived analytics/AI result caching, and background job queues.
- **Deferred parts:** Concrete key naming conventions, TTLs, and queue/cache integration details will be documented as auth, analytics, and receipt-processing features are implemented.

## Decisions
- **[2026-12-15] Redis alongside PostgreSQL:** Used for ephemeral state, rate limiting, caching, and queues while PostgreSQL remains the single source of truth for persistent financial data.
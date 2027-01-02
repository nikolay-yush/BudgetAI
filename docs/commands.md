# Project Management Commands

Run `make` commands from the repository root (`BudgetAI/`).
Without `make`, go into the target directory and call `uv` or `npm` directly.

## Project

* `make help` — Show available targets
* `make dev` — Start backend and frontend dev workflows in parallel

## Backend (`backend/`, `uv`)

* `make back-up` — Start PostgreSQL and Redis, then run FastAPI locally
* `cd backend && uv sync` — Install dependencies and sync the environment
* `cd backend && uv run alembic upgrade head` — Apply database migrations
* `cd backend && uv run pytest` — Run unit and integration tests
* `cd backend && uv run ruff check .` — Check code style and lint rules

## Frontend (`frontend/`, `npm`)

* `make front-up` — Run Nuxt in dev mode
* `cd frontend && npm install` — Install dependencies
* `cd frontend && npm run build` — Build the production bundle
* `cd frontend && npm run lint` — Run linting

## PostgreSQL

* `make pg-up` — Start and wait until ready
* `make pg-down` — Stop
* `make pg-restart` — Restart
* `make pg-recreate` — Force-recreate the container
* `make pg-logs` — Stream logs

## Redis

* `make redis-up` — Start and wait until ready
* `make redis-down` — Stop
* `make redis-restart` — Restart
* `make redis-recreate` — Force-recreate the container
* `make redis-logs` — Stream logs

## Test Infrastructure

Test PostgreSQL and Redis.

* `make test-db-up` — Start and wait until ready
* `make test-db-down` — Remove containers, keep volumes
* `make test-db-restart` — Restart
* `make test-db-reset` — Remove containers **and delete volumes (test data is lost)**
* `make test-db-logs` — Stream logs
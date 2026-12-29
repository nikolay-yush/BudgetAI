# BudgetAI Overview

BudgetAI is a modern full-stack personal budgeting and financial management platform powered by AI.

## Architecture 

**BudgetAI** is organized as a **monorepo** separating backend, frontend, infrastructure, and documentation into isolated top-level directories while sharing common root orchestration (`Makefile`, Docker Compose, and `docs/`).

- **Backend (`backend/`):** Built with **FastAPI** using a **feature-based vertical architecture** (`router -> service -> repository -> model`), dependency injection, and explicit Pydantic schemas. Each business domain lives in its own self-contained feature module.

- **Frontend (`frontend/`):** Built with **Nuxt 4 (Vue)** using a **domain- and page-oriented modular structure** (`app/pages/`, `app/components/`, `app/composables/`, `app/stores/`, `app/services/`) to keep UI views, state management, and API communication cleanly separated.
  
## Tech Stack

- **Backend**
  - Core framework: FastAPI(Python)
  - ORM: SQLAlchemy(Async)
  - Migrations tool: Alembic
  - Tests & QA: Pytest
  - Background tasks: Taskiq
  - Email SMTP: aiosmtplib

- **Frontend**
  - Core framework: Nuxt/Vue (JS/TS)

- **Databases**
  - Main DB: PostgreSQL
  - RAM DB: Redis

- **Tooling & Runtime**
  - Containers & orchestration: Docker Compose
  - Task runner: `Makefile`

## Project Preparation

*Install*
- **Git**
- **Docker** & **Docker Compose**
- **Make** (`make`)
  
```bash
Step 1. Clone the Repository
git clone <repository-url>

Step 2. Create Environment Files in Each Directory
cd BudgetAI
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

Step 3. Configure docker files
docker-compose.yml
backend/Dockerfile
frontend/Dockerfile

Step 4. Start Services & Apply Migrations
make up
make migrate
```
## Documentations

Project documentation is organized using a **docs-near-code** approach to keep specs, architectural decisions, and troubleshooting logs close to the relevant module:

- **`docs/README.md`** — central documentation hub with conventions, path rules, and templates.


## Tests

Automated tests verify backend logic, frontend UI behavior, database constraints, and cross-service flows:

- **Backend (`backend/tests/`)** — unit and integration tests executed via `pytest` (validating services, repositories, schemas, and DB constraints).
- **Frontend (`frontend/tests/` or co-located `*.spec.ts`)** — Nuxt component, composable, and store tests run via `Vitest` (`@nuxt/test-utils`).
- **E2E & Cross-Service (`tests/`)** — end-to-end scenarios (e.g., `Playwright`) verifying full user flows across Nuxt, FastAPI, PostgreSQL, and Redis.
- **Running Tests** — executed locally via `pytest`, `npm run test` (or `pnpm test`), and unified `Makefile` targets before merging.
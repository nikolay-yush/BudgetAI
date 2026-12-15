# BudgetAI

BudgetAI is a modern full-stack personal budgeting and financial management platform powered by AI.

## Architecture & Tech Stack

- **Backend environment**
  - Core framework: FastAPI (Python)
  - ORM: SQLAlchemy (Async)
  - Migrations tool: Alembic
  - Tests & QA: Pytest

- **Frontend environment**
  - Core framework: Nuxt / Vue (JS / TS)

- **Databases**
  - Main DB: PostgreSQL
  - RAM DB: Redis

- **Tooling & Runtime**
  - Containers & orchestration: Docker Compose
  - Task runner: `Makefile`

## Project map

```bash
BudgetAI/
├── backend/                  # FastAPI API, async SQLAlchemy models, Alembic migrations, Pytest suite
│   ├── docs/                 # Backend feature specs, ADRs, and backend bug log
│   ├── Dockerfile            # Backend container image definition
│   └── .env.example          # Backend environment template
├── frontend/                 # Nuxt / Vue client application
│   ├── docs/                 # Frontend feature flows, ADRs, and frontend bug log
│   ├── Dockerfile            # Frontend container image definition
│   └── .env.example          # Frontend environment template
├── docs/                     # Shared architecture, Git conventions, cross-service bug log
├── docker-compose.yml        # Multi-container setup (backend, frontend, postgres, redis)
├── .env.example              # Root environment template for Docker Compose
├── Makefile                  # Unified commands for running, testing, linting, and cleanup
└── README.md                 # Project overview, setup, and navigation
```

## Preparation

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

Project documentation is organized using a **docs-near-code** approach to keep specs, architectural decisions, and troubleshooting logs close to the relevant layer:

- **`docs/README.md`** — central documentation hub with conventions, path rules, and templates.
- **`<layer>/docs/features/<feature>.md`** — feature specifications, data flows, edge cases, and chronological `Decisions` (`ADR`-style).
- **`<layer>/docs/troubleshooting.md`** — log of confirmed bugs, root causes, and fixes.
- **Visuals & Diagrams** — stored inside the target feature's `assets/` folder (or inline via `Mermaid`) and linked via relative paths.

## Tests

Automated tests verify backend logic, frontend UI behavior, database constraints, and cross-service flows:

- **Backend (`backend/tests/`)** — unit and integration tests executed via `pytest` (validating services, repositories, schemas, and DB constraints).
- **Frontend (`frontend/tests/` or co-located `*.spec.ts`)** — Nuxt component, composable, and store tests run via `Vitest` (`@nuxt/test-utils`).
- **E2E & Cross-Service (`tests/`)** — end-to-end scenarios (e.g., `Playwright`) verifying full user flows across Nuxt, FastAPI, PostgreSQL, and Redis.
- **Running Tests** — executed locally via `pytest`, `npm run test` (or `pnpm test`), and unified `Makefile` targets before merging.
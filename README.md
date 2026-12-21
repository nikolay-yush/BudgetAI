# BudgetAI

BudgetAI is a modern full-stack personal budgeting and financial management platform powered by AI.

## Architecture & Tech Stack

**BudgetAI** is organized as a **monorepo** separating backend, frontend, infrastructure, and documentation into isolated top-level directories while sharing common root orchestration (`Makefile`, Docker Compose, and `docs/`).

- **Backend (`backend/`):** Built with **FastAPI** using a **feature-based vertical architecture** (`router -> service -> repository -> model`), dependency injection, and explicit Pydantic schemas. Each business domain lives in its own self-contained feature module under `app/features/<feature>/` rather than grouping files globally by technical layer.

- **Frontend (`frontend/`):** Built with **Nuxt 4 (Vue)** using a **domain- and page-oriented modular structure** (`app/pages/`, `app/components/`, `app/composables/`, `app/stores/`, `app/services/`) to keep UI views, state management, and API communication cleanly separated.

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

### Project Structure

```bash
BudgetAI/
├── backend/                  # FastAPI backend (feature-based vertical architecture)
│   ├── alembic/              # Database schema migrations
│   ├── app/
│   │   ├── core/             # Config, DB engine/sessions, security, shared dependencies
│   │   ├── features/         # Self-contained business domains (e.g. users/, auth/, wallets/)
│   │   │   └── users/        # Example slice: router.py, service.py, repository.py, models.py, schemas.py, enums.py
│   │   └── main.py           # FastAPI application entrypoint
│   ├── tests/                # Pytest unit and integration tests
│   ├── docs/                 # Backend feature specs, decisions, and troubleshooting
│   ├── Dockerfile            # Build recipe for the backend container
│   └── .env.example          # Sample env variables for the backend
├── frontend/                 # Nuxt 4 / Vue client application (modular domain & UI structure)
│   ├── app/
│   │   ├── components/       # Reusable UI blocks and domain widgets (e.g. layout/, wallets/, transactions/)
│   │   ├── composables/      # Reusable reactive logic and hooks (e.g. useAuth.ts, useApi.ts)
│   │   ├── pages/            # File-based routes and views (e.g. index.vue, login.vue, wallets.vue)
│   │   ├── services/         # Typed API client wrappers talking to FastAPI
│   │   └── stores/           # Client-side state management (Pinia)
│   ├── docs/                 # Frontend flows, decisions, and troubleshooting
│   ├── Dockerfile            # Build recipe for the frontend container
│   └── .env.example          # Sample env variables for the frontend
├── docs/                     # Shared project-wide docs: architecture guide, Git rules, cross-service issues
├── docker-compose.yml        # Runs the full stack together: backend, frontend, PostgreSQL, and Redis
├── .env.example              # Sample root env variables for Docker Compose
├── Makefile                  # Short commands for start/stop, migrations, tests, linters, and cleanup
└── README.md                 # Entry point: quick overview, setup steps, and links across the repo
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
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



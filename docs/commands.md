## Project Management Commands (`Makefile`)

All operational tasks are executed from the repository root (`BudgetAI/`) via `Makefile`.

### Stack & Containers
| Command | Purpose |
| :--- | :--- |
| `make up` | Build and start all containers (`PostgreSQL`, `Redis`, `backend`, `frontend`) in detached mode |
| `make down` | Stop and remove containers while preserving database volumes |
| `make restart` | Restart all running services |
| `make logs` | Follow live combined logs across all containers |
| `make logs-back` | Follow live logs for the `backend` service only |
| `make logs-front` | Follow live logs for the `frontend` service only |
| `make ps` | Check container status and healthchecks |

### Database & Migrations
| Command | Purpose |
| :--- | :--- |
| `make migrate` | Apply all pending Alembic migrations (`alembic upgrade head`) |
| `make migration msg="..."` | Generate a new Alembic migration from SQLAlchemy models |
| `make downgrade` | Roll back the last applied database migration |
| `make db-shell` | Open an interactive `psql` session inside the PostgreSQL container |

### Testing & Code Quality

| Command | Purpose |
| :--- | :--- |
| `make test` | Run backend and frontend test suites |
| `make test-backend` | Run the `Pytest` test suite inside the backend container |
| `make test-cov` | Run backend tests with a code coverage report |
| `make test-frontend` | Run the frontend test suite |
| `make lint` | Run linters and type checks (`ruff`, frontend checks) |
| `make format` | Auto-format code across backend and frontend |

### Cleanup
| Command | Purpose |
| :--- | :--- |
| `make clean` | Stop containers and remove unused images, networks, and build cache |
| `make reset-db` | Destroy database volumes, recreate containers, and re-run migrations (destroys local data) |
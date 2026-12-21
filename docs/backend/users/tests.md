# Users Tests (`pytest`)

Run backend tests from `backend/` using `uv` with `ENV_STATE=test`.

> **Prerequisite:** `tests/conftest.py` enforces `ENV_STATE=test` and a database name ending in `_test`. Start the test PostgreSQL and Redis containers from the repo root before running tests:
> ```bash
> make test-db-up
> ```

## Commands

| Command | Purpose |
| :--- | :--- |
| `ENV_STATE=test uv run pytest` | Run all backend tests |
| `ENV_STATE=test uv run pytest tests/features/users/` | Run all tests for the `users` feature |
| `ENV_STATE=test uv run pytest tests/features/users/test_service.py` | Run `UsersService` unit tests |
| `ENV_STATE=test uv run pytest tests/features/users/test_repository.py` | Run `UsersRepository` tests |
| `ENV_STATE=test uv run pytest tests/features/users/test_router.py` | Run `users` FastAPI router/endpoint tests |
| `ENV_STATE=test uv run pytest tests/features/users/ -k test_create_user` | Run tests matching a name pattern |
| `ENV_STATE=test uv run pytest tests/features/users/ -x --tb=short` | Stop on first failure with a short traceback |
| `ENV_STATE=test uv run pytest tests/features/users/ --cov=app/features/users` | Run `users` tests with coverage report |

## Notes
- `backend/pyproject.toml` configures `-v`, `--strict-markers`, and `asyncio_mode = "auto"`, so verbose output and async tests work automatically.
- `test_repository.py` and `test_router.py` are currently empty placeholders; only `test_service.py` has tests implemented.
- Stop or reset test containers from the repo root with `make test-db-down` or `make test-db-reset`.

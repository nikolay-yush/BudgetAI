import pytest

from app.core.settings import settings

pytest_plugins = [
    "tests.fixtures.apply_migrations",
    "tests.fixtures.postgres_session",
    "tests.fixtures.redis",
    "tests.fixtures.lifespan",
    "tests.fixtures.client",
    "tests.fixtures.taskiq_worker"
]


def validate_test_env() -> None:
    """Ensure tests are running only against the test environment."""

    if settings.env.STATE != "test":
        raise pytest.UsageError("Tests can only run with ENV_STATE='test'.")

    if not settings.postgres.DB_NAME.endswith("_test"):
        raise pytest.UsageError(
            f"Unsafe database '{settings.postgres.DB_NAME}'. "
            "Tests may run only on *_test databases."
        )


def pytest_sessionstart(session: pytest.Session) -> None:
    """Validate environment before running tests."""

    validate_test_env()

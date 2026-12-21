from pathlib import Path

import pytest
from alembic.config import Config

from alembic import command

ROOT_DIR = Path(__file__).resolve().parents[2]
ALEMBIC_INI = ROOT_DIR / "alembic.ini"


@pytest.fixture(scope="session", autouse=True)
def apply_migrations() -> None:
    """Apply all database migrations before running the test suite."""

    config = Config(str(ALEMBIC_INI))
    command.upgrade(config, "head")

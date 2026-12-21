from collections.abc import AsyncGenerator

import pytest_asyncio
from asgi_lifespan import LifespanManager

from main import app


@pytest_asyncio.fixture(scope="session")
async def app_lifespan() -> AsyncGenerator[LifespanManager, None]:
    """Manage application lifespan during the test session."""

    async with LifespanManager(app) as manager:
        yield manager
from collections.abc import AsyncGenerator

import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.dependencies import get_postgres_session
from main import app


@pytest_asyncio.fixture
async def client(
    postgres_session: AsyncSession,
    app_lifespan: LifespanManager,
) -> AsyncGenerator[AsyncClient, None]:
    """Provide an HTTP client with an isolated PostgreSQL session."""

    async def override_get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
        yield postgres_session

    previous_override = app.dependency_overrides.get(get_postgres_session)
    app.dependency_overrides[get_postgres_session] = override_get_postgres_session

    transport = ASGITransport(app=app_lifespan.app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            yield client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_postgres_session, None)
        else:
            app.dependency_overrides[get_postgres_session] = previous_override
from collections.abc import AsyncGenerator

import pytest
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.postgres.engine import engine


@pytest.fixture
async def postgres_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an isolated database session for each test."""

    async with engine.connect() as connection:
        transaction = await connection.begin()

        session = AsyncSession(
            bind=connection,
            expire_on_commit=False,
        )

        await session.begin_nested()

        def restart_savepoint(
            sync_session,
            nested_transaction,
        ) -> None:
            """Recreate the savepoint after each session commit."""

            if (
                nested_transaction.nested
                and not nested_transaction.parent.nested
            ):
                sync_session.begin_nested()

        event.listen(
            session.sync_session,
            "after_transaction_end",
            restart_savepoint,
        )

        try:
            yield session
        finally:
            event.remove(
                session.sync_session,
                "after_transaction_end",
                restart_savepoint,
            )

            await session.close()

            if transaction.is_active:
                await transaction.rollback()


@pytest.fixture
def async_session_factory():
    """Provide a factory for independent database sessions."""

    return async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )
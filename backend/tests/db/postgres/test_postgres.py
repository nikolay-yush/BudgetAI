from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.engine import engine


class TestPostgres:
    """Test PostgreSQL database connection and session."""

    async def test_postgres_connection(self) -> None:
        """Check PostgreSQL engine connection and test database."""

        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT 1, current_database()")
            )

            value, database_name = result.one()

        assert value == 1
        assert database_name == "budgetai_test"

    async def test_postgres_session(
        self,
        postgres_session: AsyncSession,
    ) -> None:
        """Check PostgreSQL session fixture."""

        result = await postgres_session.execute(
            text("SELECT 1")
        )

        assert result.scalar_one() == 1
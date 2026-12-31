from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.settings import settings

postgres_database_url = URL.create(
    drivername="postgresql+asyncpg",
    username=settings.postgres.USER,
    password=settings.postgres.PASSWORD.get_secret_value(),
    host=settings.postgres.HOST,
    port=settings.postgres.PORT,
    database=settings.postgres.DB_NAME,
)

engine = create_async_engine(
    postgres_database_url,
    # Log all generated SQL statements (enable only for local debugging)
    echo=settings.env.DEBUG,
    # Number of persistent connections kept open in the pool
    pool_size=5,
    # Maximum temporary connections allowed above pool_size during traffic spikes
    max_overflow=5,
    # Seconds to wait for an available connection from the pool before TimeoutError
    pool_timeout=30,
    # Close and replace connections older than 30 minutes to avoid stale DB/firewall
    pool_recycle=1800,
    # Test connection liveness before checkout to prevent errors on dropped connections
    pool_pre_ping=True,
)

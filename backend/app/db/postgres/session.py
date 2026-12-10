from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.postgres.engine import engine

async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

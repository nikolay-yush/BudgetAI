import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.db.postgres.engine import engine
from app.db.redis.connection import create_redis

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    redis = None

    logger.info("Application startup")

    try:
        redis = create_redis()
        app.state.redis = redis

        # Check PostgreSQL connection.
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

        logger.info("PostgreSQL connected successfully")

        # Check Redis connection.
        await redis.ping()

        logger.info("Redis connected successfully")
        logger.info("Application started")

        yield

    except Exception:
        logger.exception("Application lifecycle error")
        raise

    finally:
        logger.info("Application shutting down")

        if redis is not None:
            try:
                await redis.aclose()
                logger.info("Redis connection closed")
            except Exception:
                logger.exception("Failed to close Redis connection")

        try:
            await engine.dispose()
            logger.info("PostgreSQL engine disposed")
        except Exception:
            logger.exception("Failed to dispose PostgreSQL engine")

        logger.info("Application resources closed")

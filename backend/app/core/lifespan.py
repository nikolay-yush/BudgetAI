import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.core.email.client import MailClient
from app.core.settings import settings
from app.db.postgres.engine import engine
from app.db.redis.registry import create_redis_clients
from app.core.tasks.broker import broker


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Application startup")

    app.state.redis_clients = {}

    try:
        # Initialize Redis clients.
        app.state.redis_clients = create_redis_clients()

        # Initialize mail client.
        app.state.mail_client = MailClient(settings.gmail)

        # Check PostgreSQL connection.
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

        logger.info("PostgreSQL connected successfully")

        # Check Redis connections.
        for name, redis in app.state.redis_clients.items():
            await redis.ping()
            logger.info("Redis '%s' connected successfully", name)

        logger.info("Application started")

        # Start Taskiq broker.
        await broker.startup()
        logger.info("Taskiq broker started")


        yield

    except Exception:
        logger.exception("Application lifecycle error")
        raise

    finally:
        logger.info("Application shutting down")

        for name, redis in app.state.redis_clients.items():
            try:
                await redis.aclose()
                logger.info("Redis '%s' connection closed", name)
            except Exception:
                logger.exception(
                    "Failed to close Redis '%s' connection",
                    name,
                )

        try:
            await engine.dispose()
            logger.info("PostgreSQL engine disposed")
        except Exception:
            logger.exception("Failed to dispose PostgreSQL engine")

        await broker.shutdown()
        logger.info("Taskiq broker shut down")

        logger.info("Application resources closed")
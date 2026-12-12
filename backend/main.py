import logging

from fastapi import FastAPI

from app.api.v1.router import api_v1_router
from app.core.lifespan import lifespan
from app.core.logger import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="BudgetAI",
    lifespan=lifespan,
)

app.include_router(api_v1_router) 


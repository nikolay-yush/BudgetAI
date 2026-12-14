import logging

from backend.app.api.exception_handlers import (
    handle_app_error,
    handle_http_error,
    handle_unexpected_error,
    handle_validation_error,
)
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_v1_router
from app.core.exceptions import AppError
from app.core.lifespan import lifespan
from app.core.logger import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="BudgetAI",
    lifespan=lifespan,
)

app.include_router(api_v1_router)

app.add_exception_handler(AppError, handle_app_error)
app.add_exception_handler(StarletteHTTPException, handle_http_error)
app.add_exception_handler(RequestValidationError, handle_validation_error)
app.add_exception_handler(Exception, handle_unexpected_error)
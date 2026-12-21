import logging

from fastapi import APIRouter

from app.features.users.router import users_router

logger = logging.getLogger(__name__)

api_v1_router = APIRouter(prefix="/api/v1")


@api_v1_router.get("/health", tags=["Health"])
async def health_api() -> dict[str, str]:
    """Check whether the FastAPI process is running."""

    return {
        "status": "ok",
        "service": "fastapi",
    }

api_v1_router.include_router(users_router)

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


# @api_v1_router.get("/health/postgres", tags=["Health"])
# async def health_postgres() -> JSONResponse:
#     """Check PostgreSQL connectivity."""

#     try:
#         async with engine.connect() as conn:
#             await conn.execute(text("SELECT 1"))

#     except Exception:
#         logger.exception("PostgreSQL health check failed")

#         return JSONResponse(
#             status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
#             content={
#                 "status": "error",
#                 "service": "postgres",
#             },
#         )

#     return JSONResponse(
#         status_code=status.HTTP_200_OK,
#         content={
#             "status": "ok",
#             "service": "postgres",
#         },
#     )


# @api_v1_router.get("/health/redis", tags=["Health"])
# async def health_redis(
#     redis: Redis = Depends(get_redis),
# ) -> JSONResponse:
#     """Check Redis connectivity."""

#     try:
#         pong = await redis.ping()

#         if not pong:
#             raise RuntimeError("Empty PING response from Redis")

#     except Exception:
#         logger.exception("Redis health check failed")

#         return JSONResponse(
#             status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
#             content={
#                 "status": "error",
#                 "service": "redis",
#             },
#         )

#     return JSONResponse(
#         status_code=status.HTTP_200_OK,
#         content={
#             "status": "ok",
#             "service": "redis",
#         },
#     )


# Register feature routers below:
api_v1_router.include_router(users_router, prefix="/users", tags=["Users"])

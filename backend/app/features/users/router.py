
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.features.users.dependencies import get_users_service
from app.features.users.schemas import (
    UserCreateData,
    UserListResponse,
    UserRead,
    UsersFilters,
    UserUpdateData,
)
from app.features.users.services import UsersService

users_router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


UsersServiceDep = Annotated[
    UsersService,
    Depends(get_users_service),
]


@users_router.post(
    "/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    data: UserCreateData,
    service: UsersServiceDep,
) -> UserRead:
    return await service.create_user(data)


@users_router.get(
    "/",
    response_model=UserListResponse,
    status_code=status.HTTP_200_OK,
)
async def get_users(
    service: UsersServiceDep,
    filters: Annotated[UsersFilters, Query()],
) -> UserListResponse:
    users, total = await service.get_users(filters)

    return UserListResponse(
        users=users,
        total=total,
    )


@users_router.get(
    "/{public_id}",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
)
async def get_user(
    public_id: UUID,
    service: UsersServiceDep,
) -> UserRead:
    return await service.get_user_by_public_id(public_id)


@users_router.patch(
    "/{public_id}",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
)
async def update_user(
    public_id: UUID,
    data: UserUpdateData,
    service: UsersServiceDep,
) -> UserRead:
    return await service.update_user(public_id, data)

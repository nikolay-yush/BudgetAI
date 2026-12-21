from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.dependencies import get_postgres_session
from app.features.users.repositories import UsersRepository
from app.features.users.services import UsersService


def get_users_repository(
    db_session: Annotated[AsyncSession, Depends(get_postgres_session)],
) -> UsersRepository:
    return UsersRepository(db_session)


def get_users_service(
    db_session: Annotated[AsyncSession, Depends(get_postgres_session)],
    user_repository: Annotated[
        UsersRepository,
        Depends(get_users_repository),
    ],
) -> UsersService:
    return UsersService(
        db_session=db_session,
        user_repository=user_repository,
    )

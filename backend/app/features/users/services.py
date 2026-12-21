from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.users.enums import UserStatus
from app.features.users.exceptions import (
    EmailAlreadyExistsError,
    InvalidUserStatusError,
    UserNotFoundError,
)
from app.features.users.models import User
from app.features.users.repositories import UsersRepository
from app.features.users.schemas import (
    UserCreateData,
    UsersFilters,
    UserUpdateData,
)


class UsersService:
    """Business logic for user management."""

    def __init__(
        self,
        db_session: AsyncSession,
        user_repository: UsersRepository,
    ) -> None:
        self._db = db_session
        self.user_repo = user_repository

    # Reading.

    async def get_user_by_id(self, user_id: int) -> User:
        user = await self.user_repo.get_user_by_id(user_id)

        if user is None:
            raise UserNotFoundError()

        return user

    async def get_user_by_public_id(self, public_id: UUID) -> User:
        user = await self.user_repo.get_user_by_public_id(public_id)

        if user is None:
            raise UserNotFoundError()

        return user

    async def get_user_by_email(self, email: str) -> User | None:
        return await self.user_repo.get_user_by_email(email)

    async def get_users(
        self,
        filters: UsersFilters,
    ) -> tuple[list[User], int]:
        filter_values = filters.model_dump(exclude_none=True)

        return await self.user_repo.get_users_by_filters(filter_values)

    # Creating.

    async def create_user(self, data: UserCreateData) -> User:
        existing_user = await self.user_repo.get_user_by_email(str(data.email))

        if existing_user is not None:
            raise EmailAlreadyExistsError()

        user_values = data.model_dump()

        try:
            user = await self.user_repo.create_user(user_values)
            await self._db.commit()
            return user

        except IntegrityError as exc:
            await self._db.rollback()

            original_error = getattr(exc, "orig", None)
            diagnostic = getattr(original_error, "diag", None)
            constraint_name = getattr(
                diagnostic,
                "constraint_name",
                "",
            )

            if constraint_name == "uq_users_email_lower":
                raise EmailAlreadyExistsError() from exc

            raise

        except Exception:
            await self._db.rollback()
            raise

    # Updating.

    async def update_user(
        self,
        public_id: UUID,
        user_data: UserUpdateData,
    ) -> User:
        user_values = user_data.model_dump(exclude_unset=True)

        try:
            user = await self.user_repo.get_user_by_public_id(public_id)
        except Exception:
            await self._db.rollback()
            raise

        if user is None:
            raise UserNotFoundError()

        try:
            updated_user = await self.user_repo.update_user(
                user_id=user.id,
                data=user_values,
            )

            if updated_user is None:
                raise UserNotFoundError()

            await self._db.commit()
            return updated_user

        except Exception:
            await self._db.rollback()
            raise
        
    async def update_user_status(
        self,
        user_id: int,
        status: UserStatus,
        ban_reason: str | None = None,
    ) -> User:
        if status == UserStatus.BANNED:
            if ban_reason is None or not ban_reason.strip():
                raise InvalidUserStatusError()

            ban_reason = ban_reason.strip()
        else:
            ban_reason = None

        try:
            user = await self.user_repo.update_user_status(
                user_id=user_id,
                status=status,
                ban_reason=ban_reason,
            )
        except Exception:
            await self._db.rollback()
            raise

        if user is None:
            raise UserNotFoundError()

        try:
            await self._db.commit()
            return user
        except Exception:
            await self._db.rollback()
            raise

    async def deactivate_user(self, user_id: int) -> User:
        return await self.update_user_status(
            user_id=user_id,
            status=UserStatus.INACTIVE,
        )

    # User activity.

    async def update_user_last_login(self, user_id: int) -> None:
        try:
            updated = await self.user_repo.update_user_last_login(user_id)
        except Exception:
            await self._db.rollback()
            raise

        if not updated:
            raise UserNotFoundError()

        try:
            await self._db.commit()
        except Exception:
            await self._db.rollback()
            raise

    async def update_user_last_seen(self, user_id: int) -> bool:
        try:
            updated = await self.user_repo.update_user_last_seen(user_id)
            await self._db.commit()
            return updated

        except Exception:
            await self._db.rollback()
            raise

from uuid import UUID

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.users.models import User
from app.features.users.schemas import UserCreateData, UsersFilters, UserUpdateData


class UsersRepository:
    """Repository for user database operations."""

    def __init__(self, db_session: AsyncSession) -> None:
        self._db = db_session

    # Reading.

    async def get_user_by_id(self, user_id: int) -> User | None:
        query = select(User).where(User.id == user_id)
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def get_user_by_public_id(self, public_id: UUID) -> User | None:
        query = select(User).where(User.public_id == public_id)
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        query = select(User).where(func.lower(User.email) == email.strip().lower())
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def get_users_by_filters(
        self,
        filters: UsersFilters,
    ) -> tuple[list[User], int]:
        conditions = []

        if filters.email is not None:
            conditions.append(func.lower(User.email) == str(filters.email).lower())

        if filters.full_name is not None:
            conditions.append(
                User.full_name.icontains(
                    filters.full_name,
                    autoescape=True,
                )
            )

        if filters.role is not None:
            conditions.append(User.role == filters.role)

        if filters.status is not None:
            conditions.append(User.status == filters.status)

        if filters.email_verified is not None:
            conditions.append(User.email_verified == filters.email_verified)

        date_filters = (
            (User.last_seen_at, filters.last_seen_from, filters.last_seen_to),
            (User.last_login_at, filters.last_login_from, filters.last_login_to),
            (User.created_at, filters.created_from, filters.created_to),
            (User.updated_at, filters.updated_from, filters.updated_to),
        )

        for column, date_from, date_to in date_filters:
            if date_from is not None:
                conditions.append(column >= date_from)

            if date_to is not None:
                conditions.append(column <= date_to)

        # Count matching users.
        count_query = select(func.count()).select_from(User).where(*conditions)

        total = await self._db.scalar(count_query)

        # Retrieve paginated users.
        users_query = (
            select(User)
            .where(*conditions)
            .order_by(User.created_at.desc(), User.id.desc())
            .offset(filters.skip)
            .limit(filters.limit)
        )

        result = await self._db.execute(users_query)

        users = list(result.scalars().all())

        return users, total or 0

    # Writing.

    async def create_user(
        self,
        data: UserCreateData
    ) -> User:
        query = (
            insert(User)
            .values(**data.model_dump())
            .returning(User)
        )

        result = await self._db.execute(query)

        return result.scalar_one()

    # Updating.

    async def update_user(
        self,
        user_id: int,
        data: UserUpdateData,
    ) -> User | None:
        query = (
            update(User)
            .where(User.id == user_id)
            .values(**data)
            .returning(User)
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    # Deleting.

    async def delete_user(self, user_id: int) -> User | None:
        query = (
            delete(User)
            .where(User.id == user_id)
            .returning(User)
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    # Updating user activities.

    async def update_user_last_login(self, user_id: int) -> bool:
        query = (
            update(User)
            .where(User.id == user_id)
            .values(
                last_login_at=func.now(),
                updated_at=User.updated_at,
            )
        )

        result = await self._db.execute(query)

        return result.rowcount > 0

    async def update_user_last_seen(self, user_id: int) -> bool:
        query = (
            update(User)
            .where(User.id == user_id)
            .values(
                last_seen_at=func.now(),
                updated_at=User.updated_at,
            )
        )

        result = await self._db.execute(query)

        return result.rowcount > 0

    
from typing import Any
from uuid import UUID

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.users.enums import UserStatus
from app.features.users.models import User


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
        filters: dict[str, Any],
    ) -> tuple[list[User], int]:
        conditions = []

        if filters.get("email") is not None:
            conditions.append(func.lower(User.email) == str(filters["email"]).strip().lower())

        if filters.get("full_name") is not None:
            conditions.append(
                User.full_name.icontains(
                    filters["full_name"],
                    autoescape=True,
                )
            )

        if filters.get("role") is not None:
            conditions.append(User.role == filters["role"])

        if filters.get("status") is not None:
            conditions.append(User.status == filters["status"])

        if filters.get("email_verified") is not None:
            conditions.append(User.email_verified == filters["email_verified"])

        date_filters = (
            (
                User.last_seen_at,
                filters.get("last_seen_from"),
                filters.get("last_seen_to"),
            ),
            (
                User.last_login_at,
                filters.get("last_login_from"),
                filters.get("last_login_to"),
            ),
            (User.created_at, filters.get("created_from"), filters.get("created_to")),
            (User.updated_at, filters.get("updated_from"), filters.get("updated_to")),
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
        skip = max(filters.get("skip") or 0, 0)
        limit = filters.get("limit")
        limit = 100 if limit is None else min(max(limit, 0), 100)

        users_query = (
            select(User)
            .where(*conditions)
            .order_by(User.created_at.desc(), User.id.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await self._db.execute(users_query)

        users = list(result.scalars().all())

        return users, total or 0

    # Writing.

    async def create_user(
        self,
        data: dict[str, Any],
    ) -> User:
        query = insert(User).values(**data).returning(User)

        result = await self._db.execute(query)

        return result.scalar_one()

    # Updating.

    async def update_user(
        self,
        user_id: int,
        data: dict[str, Any],
    ) -> User | None:
        query = update(User).where(User.id == user_id).values(**data).returning(User)

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    # Deleting.

    async def delete_user(self, user_id: int) -> User | None:
        query = delete(User).where(User.id == user_id).returning(User)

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
            .returning(User)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return result.one_or_none() is not None

    async def update_user_last_seen(self, user_id: int) -> bool:
        query = (
            update(User)
            .where(User.id == user_id)
            .values(
                last_seen_at=func.now(),
                updated_at=User.updated_at,
            )
            .returning(User)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return result.one_or_none() is not None

    async def update_user_status(
        self,
        user_id: int,
        status: UserStatus,
        ban_reason: str | None = None,
    ) -> User | None:
        query = (
            update(User)
            .where(User.id == user_id)
            .values(
                status=status,
                ban_reason=ban_reason,
            )
            .returning(User)
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()
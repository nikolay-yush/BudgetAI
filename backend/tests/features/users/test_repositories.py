
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.users.enums import UserRole, UserStatus
from app.features.users.repositories import UsersRepository
from tests.factories.users import UserFactory


@pytest.fixture
def users_repository(
    postgres_session: AsyncSession,
) -> UsersRepository:
    """Provide a users repository instance."""

    return UsersRepository(postgres_session)


class TestUsersRepository:
    """Integration tests for UsersRepository."""

    # Reading.

    async def test_get_user_by_id(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        result = await users_repository.get_user_by_id(user.id)

        assert result is not None
        assert result.id == user.id
        assert result.email == user.email

    async def test_get_user_by_public_id(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        result = await users_repository.get_user_by_public_id(
            user.public_id
        )

        assert result is not None
        assert result.id == user.id
        assert result.public_id == user.public_id

    async def test_get_user_by_email_case_insensitive(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="Test@Example.com",
        )

        result = await users_repository.get_user_by_email(
            "  test@example.COM  "
        )

        assert result is not None
        assert result.id == user.id

    async def test_get_user_returns_none_when_not_found(
        self,
        users_repository: UsersRepository,
    ) -> None:
        assert await users_repository.get_user_by_id(999999) is None

        assert await users_repository.get_user_by_public_id(
            uuid4()
        ) is None

        assert await users_repository.get_user_by_email(
            "missing@example.com"
        ) is None

    # Creating.

    async def test_create_user(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        assert user.id is not None
        assert user.public_id is not None
        assert user.email == "test@example.com"
        assert user.role == UserRole.USER
        assert user.status == UserStatus.ACTIVE
        assert user.email_verified is False
        assert user.created_at is not None
        assert user.updated_at is not None

    async def test_create_user_with_unique_email_constraint(
        self,
        users_repository: UsersRepository,
    ) -> None:
        await UserFactory.create_test_user(
            users_repository,
            email="duplicate@example.com",
        )

        with pytest.raises(IntegrityError):
            await UserFactory.create_test_user(
                users_repository,
                email="DUPLICATE@example.com",
            )

    # Filtering.

    async def test_get_users_without_filters(
        self,
        users_repository: UsersRepository,
    ) -> None:
        await UserFactory.create_test_user(
            users_repository,
            email="first@example.com",
        )
        await UserFactory.create_test_user(
            users_repository,
            email="second@example.com",
        )

        users, total = await users_repository.get_users_by_filters({})

        assert total == 2
        assert len(users) == 2

    async def test_get_users_by_email_filter(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="target@example.com",
        )
        await UserFactory.create_test_user(
            users_repository,
            email="other@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {"email": "TARGET@example.com"}
        )

        assert total == 1
        assert users[0].id == user.id

    async def test_get_users_by_full_name_filter(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="john@example.com",
            full_name="John Smith",
        )
        await UserFactory.create_test_user(
            users_repository,
            email="alice@example.com",
            full_name="Alice Brown",
        )

        users, total = await users_repository.get_users_by_filters(
            {"full_name": "john"}
        )

        assert total == 1
        assert users[0].id == user.id

    async def test_get_users_by_role_filter(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="admin@example.com",
            role=UserRole.ADMIN,
        )
        await UserFactory.create_test_user(
            users_repository,
            email="regular@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {"role": UserRole.ADMIN}
        )

        assert total == 1
        assert users[0].id == user.id

    async def test_get_users_by_status_filter(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="inactive@example.com",
            status=UserStatus.INACTIVE,
        )
        await UserFactory.create_test_user(
            users_repository,
            email="active@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {"status": UserStatus.INACTIVE}
        )

        assert total == 1
        assert users[0].id == user.id

    async def test_get_users_by_email_verified_filter(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="verified@example.com",
            email_verified=True,
        )
        await UserFactory.create_test_user(
            users_repository,
            email="unverified@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {"email_verified": True}
        )

        assert total == 1
        assert users[0].id == user.id

    async def test_get_users_by_created_date_range(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            email="date-filter@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {
                "created_from": user.created_at,
                "created_to": user.created_at,
            }
        )

        assert total == 1
        assert len(users) == 1
        assert users[0].id == user.id

    async def test_get_users_with_pagination(
        self,
        users_repository: UsersRepository,
    ) -> None:
        await UserFactory.create_test_user(
            users_repository,
            email="first@example.com",
        )
        await UserFactory.create_test_user(
            users_repository,
            email="second@example.com",
        )
        await UserFactory.create_test_user(
            users_repository,
            email="third@example.com",
        )

        users, total = await users_repository.get_users_by_filters(
            {"skip": 1, "limit": 1}
        )

        assert total == 3
        assert len(users) == 1

    # Updating.

    async def test_update_user(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        updated = await users_repository.update_user(
            user.id,
            {
                "full_name": "Updated User",
                "email_verified": True,
            },
        )

        assert updated is not None
        assert updated.id == user.id
        assert updated.full_name == "Updated User"
        assert updated.email_verified is True

    async def test_update_user_returns_none_when_not_found(
        self,
        users_repository: UsersRepository,
    ) -> None:
        result = await users_repository.update_user(
            999999,
            {"full_name": "Updated User"},
        )

        assert result is None

    async def test_update_user_status(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        updated = await users_repository.update_user_status(
            user.id,
            UserStatus.INACTIVE,
        )

        assert updated is not None
        assert updated.status == UserStatus.INACTIVE
        assert updated.ban_reason is None

    async def test_update_user_status_with_ban_reason(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        updated = await users_repository.update_user_status(
            user.id,
            UserStatus.BANNED,
            "Suspicious activity",
        )

        assert updated is not None
        assert updated.status == UserStatus.BANNED
        assert updated.ban_reason == "Suspicious activity"

    async def test_update_user_status_returns_none_when_not_found(
        self,
        users_repository: UsersRepository,
    ) -> None:
        result = await users_repository.update_user_status(
            999999,
            UserStatus.INACTIVE,
        )

        assert result is None

    # User activity.

    async def test_update_user_last_login(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        result = await users_repository.update_user_last_login(user.id)

        assert result is True

        updated = await users_repository.get_user_by_id(user.id)

        assert updated is not None
        assert updated.last_login_at is not None

    async def test_update_user_last_seen(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        result = await users_repository.update_user_last_seen(user.id)

        assert result is True

        updated = await users_repository.get_user_by_id(user.id)

        assert updated is not None
        assert updated.last_seen_at is not None

    async def test_update_activity_returns_false_when_not_found(
        self,
        users_repository: UsersRepository,
    ) -> None:
        assert await users_repository.update_user_last_login(999999) is False

        assert await users_repository.update_user_last_seen(999999) is False

    # Deleting.

    async def test_delete_user(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        deleted = await users_repository.delete_user(user.id)

        assert deleted is not None
        assert deleted.id == user.id

        assert await users_repository.get_user_by_id(user.id) is None

    async def test_delete_user_returns_none_when_not_found(
        self,
        users_repository: UsersRepository,
    ) -> None:
        result = await users_repository.delete_user(999999)

        assert result is None


    async def test_create_user_with_verified_recovery_email(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(
            users_repository,
            recovery_email="recovery@example.com",
            recovery_email_verified=True,
        )

        assert user.recovery_email == "recovery@example.com"
        assert user.recovery_email_verified is True

    async def test_create_user_without_recovery_email(
        self,
        users_repository: UsersRepository,
    ) -> None:
        user = await UserFactory.create_test_user(users_repository)

        assert user.recovery_email is None
        assert user.recovery_email_verified is False

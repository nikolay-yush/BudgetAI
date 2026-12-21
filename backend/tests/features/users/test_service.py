
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.features.users.enums import UserStatus
from app.features.users.exceptions import (
    EmailAlreadyExistsError,
    InvalidUserStatusError,
    UserNotFoundError,
)
from app.features.users.schemas import UserUpdateData
from app.features.users.services import UsersService


# Helpers.


def make_integrity_error(constraint_name: str) -> IntegrityError:
    """Create a simulated PostgreSQL integrity error."""
    original_error = SimpleNamespace(
        diag=SimpleNamespace(constraint_name=constraint_name),
    )

    return IntegrityError(
        statement="INSERT INTO users",
        params={},
        orig=original_error,
    )


# Fixtures.


@pytest.fixture
def db_session() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def user_repository() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def users_service(
    db_session: AsyncMock,
    user_repository: AsyncMock,
) -> UsersService:
    return UsersService(
        db_session=db_session,
        user_repository=user_repository,
    )


# Reading.


@pytest.mark.asyncio
async def test_get_user_by_id(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    user = MagicMock()
    user_repository.get_user_by_id.return_value = user

    result = await users_service.get_user_by_id(1)

    assert result is user
    user_repository.get_user_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_get_user_by_id_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    user_repository.get_user_by_id.return_value = None

    with pytest.raises(UserNotFoundError):
        await users_service.get_user_by_id(1)


@pytest.mark.asyncio
async def test_get_user_by_public_id(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    public_id = uuid4()
    user = MagicMock()
    user_repository.get_user_by_public_id.return_value = user

    result = await users_service.get_user_by_public_id(public_id)

    assert result is user
    user_repository.get_user_by_public_id.assert_awaited_once_with(public_id)


@pytest.mark.asyncio
async def test_get_user_by_email(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    user = MagicMock()
    user_repository.get_user_by_email.return_value = user

    result = await users_service.get_user_by_email("user@example.com")

    assert result is user
    user_repository.get_user_by_email.assert_awaited_once_with(
        "user@example.com",
    )


@pytest.mark.asyncio
async def test_get_users(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    filters = MagicMock()
    filters.model_dump.return_value = {"status": "active"}

    expected_result = ([MagicMock()], 1)
    user_repository.get_users_by_filters.return_value = expected_result

    result = await users_service.get_users(filters)

    assert result == expected_result
    user_repository.get_users_by_filters.assert_awaited_once_with(
        {"status": "active"},
    )


# Creating.


@pytest.mark.asyncio
async def test_create_user(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"
    data.model_dump.return_value = {
        "email": "user@example.com",
        "full_name": "Test User",
    }

    user = MagicMock()
    user_repository.get_user_by_email.return_value = None
    user_repository.create_user.return_value = user

    result = await users_service.create_user(data)

    assert result is user
    user_repository.get_user_by_email.assert_awaited_once_with(
        "user@example.com",
    )
    user_repository.create_user.assert_awaited_once_with(
        data.model_dump.return_value,
    )
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_user_duplicate_email(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"

    user_repository.get_user_by_email.return_value = MagicMock()

    with pytest.raises(EmailAlreadyExistsError):
        await users_service.create_user(data)

    user_repository.create_user.assert_not_awaited()
    db_session.commit.assert_not_awaited()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_user_integrity_error_duplicate_email(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"
    data.model_dump.return_value = {}

    user_repository.get_user_by_email.return_value = None
    user_repository.create_user.side_effect = make_integrity_error(
        "uq_users_email_lower",
    )

    with pytest.raises(EmailAlreadyExistsError):
        await users_service.create_user(data)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_user_integrity_error_other_constraint(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"
    data.model_dump.return_value = {}

    user_repository.get_user_by_email.return_value = None
    error = make_integrity_error("some_other_constraint")
    user_repository.create_user.side_effect = error

    with pytest.raises(IntegrityError) as exc_info:
        await users_service.create_user(data)

    assert exc_info.value is error
    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_user_repository_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"
    data.model_dump.return_value = {}

    user_repository.get_user_by_email.return_value = None
    user_repository.create_user.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.create_user(data)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_user_commit_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    data = MagicMock()
    data.email = "user@example.com"
    data.model_dump.return_value = {}

    user_repository.get_user_by_email.return_value = None
    user_repository.create_user.return_value = MagicMock()
    db_session.commit.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.create_user(data)

    db_session.rollback.assert_awaited_once()


# Updating.


@pytest.mark.asyncio
async def test_update_user(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    public_id = uuid4()

    data = MagicMock()
    data.model_dump.return_value = {"full_name": "Updated Name"}

    user = MagicMock()
    user.id = 1

    user_repository.get_user_by_public_id.return_value = user
    user_repository.update_user.return_value = user

    result = await users_service.update_user(public_id, data)

    assert result is user

    user_repository.get_user_by_public_id.assert_awaited_once_with(public_id)
    user_repository.update_user.assert_awaited_once_with(
        user_id=user.id,
        data={"full_name": "Updated Name"},
    )
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    public_id = uuid4()

    data = MagicMock()
    data.model_dump.return_value = {"full_name": "Updated Name"}

    user_repository.get_user_by_public_id.return_value = None

    with pytest.raises(UserNotFoundError):
        await users_service.update_user(public_id, data)

    user_repository.update_user.assert_not_awaited()
    db_session.commit.assert_not_awaited()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_repository_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    public_id = uuid4()

    data = MagicMock()
    data.model_dump.return_value = {"full_name": "Updated Name"}

    user_repository.get_user_by_public_id.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user(public_id, data)

    user_repository.update_user.assert_not_awaited()
    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_update_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    public_id = uuid4()

    data = MagicMock()
    data.model_dump.return_value = {"full_name": "Updated Name"}

    user = MagicMock()
    user.id = 1

    user_repository.get_user_by_public_id.return_value = user
    user_repository.update_user.return_value = None

    with pytest.raises(UserNotFoundError):
        await users_service.update_user(public_id, data)

    db_session.commit.assert_not_awaited()
    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_commit_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    public_id = uuid4()

    data = MagicMock()
    data.model_dump.return_value = {"full_name": "Updated Name"}

    user = MagicMock()
    user.id = 1

    user_repository.get_user_by_public_id.return_value = user
    user_repository.update_user.return_value = user
    db_session.commit.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user(public_id, data)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_empty_data() -> None:
    with pytest.raises(ValidationError):
        UserUpdateData()


# User status.


@pytest.mark.asyncio
async def test_update_user_status(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user = MagicMock()
    user_repository.update_user_status.return_value = user

    result = await users_service.update_user_status(
        user_id=1,
        status=UserStatus.BANNED,
        ban_reason="Violation",
    )

    assert result is user
    user_repository.update_user_status.assert_awaited_once_with(
        user_id=1,
        status=UserStatus.BANNED,
        ban_reason="Violation",
    )
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("ban_reason", [None, "", "   "])
async def test_ban_user_without_reason(
    ban_reason: str | None,
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    with pytest.raises(InvalidUserStatusError):
        await users_service.update_user_status(
            user_id=1,
            status=UserStatus.BANNED,
            ban_reason=ban_reason,
        )

    user_repository.update_user_status.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_status_strips_ban_reason(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    user = MagicMock()
    user_repository.update_user_status.return_value = user

    result = await users_service.update_user_status(
        user_id=1,
        status=UserStatus.BANNED,
        ban_reason="  Violation  ",
    )

    assert result is user
    user_repository.update_user_status.assert_awaited_once_with(
        user_id=1,
        status=UserStatus.BANNED,
        ban_reason="Violation",
    )


@pytest.mark.asyncio
async def test_update_user_status_not_banned_clears_ban_reason(
    users_service: UsersService,
    user_repository: AsyncMock,
) -> None:
    user_repository.update_user_status.return_value = MagicMock()

    await users_service.update_user_status(
        user_id=1,
        status=UserStatus.ACTIVE,
        ban_reason="Old reason",
    )

    user_repository.update_user_status.assert_awaited_once_with(
        user_id=1,
        status=UserStatus.ACTIVE,
        ban_reason=None,
    )


@pytest.mark.asyncio
async def test_update_user_status_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_status.return_value = None

    with pytest.raises(UserNotFoundError):
        await users_service.update_user_status(
            user_id=1,
            status=UserStatus.INACTIVE,
        )

    db_session.commit.assert_not_awaited()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_status_repository_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_status.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_status(
            user_id=1,
            status=UserStatus.INACTIVE,
        )

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_status_commit_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_status.return_value = MagicMock()
    db_session.commit.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_status(
            user_id=1,
            status=UserStatus.INACTIVE,
        )

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_deactivate_user(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user = MagicMock()
    user_repository.update_user_status.return_value = user

    result = await users_service.deactivate_user(1)

    assert result is user
    user_repository.update_user_status.assert_awaited_once_with(
        user_id=1,
        status=UserStatus.INACTIVE,
        ban_reason=None,
    )
    db_session.commit.assert_awaited_once()


# User activity.


@pytest.mark.asyncio
async def test_update_user_last_login(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_login.return_value = True

    await users_service.update_user_last_login(1)

    user_repository.update_user_last_login.assert_awaited_once_with(1)
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_last_login_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_login.return_value = False

    with pytest.raises(UserNotFoundError):
        await users_service.update_user_last_login(1)

    db_session.commit.assert_not_awaited()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_last_login_repository_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_login.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_last_login(1)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_last_login_commit_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_login.return_value = True
    db_session.commit.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_last_login(1)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_last_seen(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_seen.return_value = True

    result = await users_service.update_user_last_seen(1)

    assert result is True
    user_repository.update_user_last_seen.assert_awaited_once_with(1)
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_last_seen_not_found(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_seen.return_value = False

    result = await users_service.update_user_last_seen(1)

    assert result is False
    db_session.commit.assert_awaited_once()
    db_session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_user_last_seen_repository_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_seen.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_last_seen(1)

    db_session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_last_seen_commit_error(
    users_service: UsersService,
    user_repository: AsyncMock,
    db_session: AsyncMock,
) -> None:
    user_repository.update_user_last_seen.return_value = True
    db_session.commit.side_effect = RuntimeError

    with pytest.raises(RuntimeError):
        await users_service.update_user_last_seen(1)

    db_session.rollback.assert_awaited_once()

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.features.auth.models import AuthSession, RefreshToken
from app.features.auth.repositories import (
    AuthSessionsRepository,
    RefreshTokensRepository,
)
from app.features.users.models import User
from app.features.users.repositories import UsersRepository
from tests.factories.users import UserFactory


@pytest.fixture
async def auth_session(
    postgres_session: AsyncSession,
) -> AuthSession:
    """Create an authentication session for tests."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    repository = AuthSessionsRepository(postgres_session)

    return await repository.create_session(
        {
            "user_id": user.id,
            "ip_address": "127.0.0.1",
            "user_agent": "pytest",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )


# AuthSessionsRepository


@pytest.mark.asyncio
async def test_create_session(
    postgres_session: AsyncSession,
) -> None:
    """Create authentication session."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    repository = AuthSessionsRepository(postgres_session)

    session = await repository.create_session(
        {
            "user_id": user.id,
            "ip_address": "127.0.0.1",
            "user_agent": "pytest",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )

    assert session.id is not None
    assert session.public_id is not None
    assert session.user_id == user.id
    assert session.revoked_at is None


@pytest.mark.asyncio
async def test_get_session_by_id(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Get session by internal ID."""

    repository = AuthSessionsRepository(postgres_session)

    session = await repository.get_session_by_id(auth_session.id)

    assert session is not None
    assert session.id == auth_session.id


@pytest.mark.asyncio
async def test_get_session_by_public_id(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Get session by public UUID."""

    repository = AuthSessionsRepository(postgres_session)

    session = await repository.get_session_by_public_id(
        auth_session.public_id,
    )

    assert session is not None
    assert session.public_id == auth_session.public_id


@pytest.mark.asyncio
async def test_get_active_session_by_id(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Get active session."""

    repository = AuthSessionsRepository(postgres_session)

    session = await repository.get_active_session_by_id(
        auth_session.id,
    )

    assert session is not None
    assert session.id == auth_session.id


@pytest.mark.asyncio
async def test_get_expired_session_returns_none(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Expired session must not be returned as active."""

    auth_session.expires_at = datetime.now(UTC) - timedelta(days=1)

    await postgres_session.flush()

    repository = AuthSessionsRepository(postgres_session)

    session = await repository.get_active_session_by_id(
        auth_session.id,
    )

    assert session is None


@pytest.mark.asyncio
async def test_get_user_sessions(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Get sessions belonging to a user."""

    repository = AuthSessionsRepository(postgres_session)

    sessions = await repository.get_user_sessions(
        auth_session.user_id,
    )

    assert len(sessions) == 1
    assert sessions[0].id == auth_session.id


@pytest.mark.asyncio
async def test_revoke_session(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Revoke an active session."""

    repository = AuthSessionsRepository(postgres_session)

    result = await repository.revoke_session(
        auth_session.id,
        "logout",
    )

    assert result is True
    assert auth_session.revoked_at is not None
    assert auth_session.revoke_reason == "logout"


@pytest.mark.asyncio
async def test_revoke_session_twice_returns_false(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Already revoked session must not be revoked again."""

    repository = AuthSessionsRepository(postgres_session)

    first_result = await repository.revoke_session(
        auth_session.id,
        "logout",
    )

    second_result = await repository.revoke_session(
        auth_session.id,
        "logout",
    )

    assert first_result is True
    assert second_result is False


@pytest.mark.asyncio
async def test_revoke_user_sessions(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Revoke all sessions belonging to a user."""

    repository = AuthSessionsRepository(postgres_session)

    revoked_count = await repository.revoke_user_sessions(
        auth_session.user_id,
        "logout_all",
    )

    assert revoked_count == 1
    assert auth_session.revoked_at is not None
    assert auth_session.revoke_reason == "logout_all"


@pytest.mark.asyncio
async def test_update_last_used_at(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Update session last usage timestamp."""

    repository = AuthSessionsRepository(postgres_session)

    result = await repository.update_last_used_at(
        auth_session.id,
    )

    assert result is True

    session = await repository.get_session_by_id(auth_session.id)

    assert session is not None
    assert session.last_used_at >= auth_session.last_used_at


# RefreshTokensRepository


@pytest.fixture
async def refresh_token(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> RefreshToken:
    """Create a refresh token for tests."""

    repository = RefreshTokensRepository(postgres_session)

    return await repository.create_refresh_token(
        {
            "session_id": auth_session.id,
            "token_hash": "test_refresh_token_hash",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )


@pytest.mark.asyncio
async def test_create_refresh_token(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
) -> None:
    """Create refresh token record."""

    repository = RefreshTokensRepository(postgres_session)

    token = await repository.create_refresh_token(
        {
            "session_id": auth_session.id,
            "token_hash": "new_refresh_token_hash",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )

    assert token.id is not None
    assert token.session_id == auth_session.id
    assert token.revoked_at is None


@pytest.mark.asyncio
async def test_get_token_by_hash(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Get refresh token by hash."""

    repository = RefreshTokensRepository(postgres_session)

    token = await repository.get_token_by_hash(
        refresh_token.token_hash,
    )

    assert token is not None
    assert token.id == refresh_token.id


@pytest.mark.asyncio
async def test_get_active_token_by_hash(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Get active refresh token."""

    repository = RefreshTokensRepository(postgres_session)

    token = await repository.get_active_token_by_hash(
        refresh_token.token_hash,
    )

    assert token is not None
    assert token.id == refresh_token.id


@pytest.mark.asyncio
async def test_get_revoked_token_returns_none(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Revoked token must not be returned as active."""

    refresh_token.revoked_at = datetime.now(UTC)

    await postgres_session.flush()

    repository = RefreshTokensRepository(postgres_session)

    token = await repository.get_active_token_by_hash(
        refresh_token.token_hash,
    )

    assert token is None


@pytest.mark.asyncio
async def test_rotate_refresh_token(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Replace old refresh token with a new one."""

    repository = RefreshTokensRepository(postgres_session)

    new_token = await repository.rotate_refresh_token(
        refresh_token.id,
        {
            "session_id": refresh_token.session_id,
            "token_hash": "rotated_refresh_token_hash",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )

    assert new_token is not None
    assert new_token.id != refresh_token.id
    assert new_token.token_hash == "rotated_refresh_token_hash"
    assert new_token.session_id == refresh_token.session_id

    old_token = await repository.get_token_by_hash(
        refresh_token.token_hash,
    )

    assert old_token is not None
    assert old_token.revoked_at is not None
    assert old_token.replaced_by_id == new_token.id


@pytest.mark.asyncio
async def test_rotate_revoked_token_returns_none(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Revoked token cannot be rotated."""

    repository = RefreshTokensRepository(postgres_session)

    result = await repository.revoke_token(refresh_token.id)

    assert result is True
    assert refresh_token.revoked_at is not None

    new_token = await repository.rotate_refresh_token(
        refresh_token.id,
        {
            "session_id": refresh_token.session_id,
            "token_hash": "should_not_be_created",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )

    assert new_token is None


@pytest.mark.asyncio
async def test_revoke_token(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Revoke refresh token."""

    repository = RefreshTokensRepository(postgres_session)

    result = await repository.revoke_token(refresh_token.id)

    assert result is True

    token = await repository.get_token_by_hash(
        refresh_token.token_hash,
    )

    assert token is not None
    assert token.revoked_at is not None


@pytest.mark.asyncio
async def test_revoke_token_twice_returns_false(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Already revoked token must not be revoked again."""

    repository = RefreshTokensRepository(postgres_session)

    first_result = await repository.revoke_token(refresh_token.id)
    second_result = await repository.revoke_token(refresh_token.id)

    assert first_result is True
    assert second_result is False


@pytest.mark.asyncio
async def test_revoke_session_tokens(
    postgres_session: AsyncSession,
    auth_session: AuthSession,
    refresh_token: RefreshToken,
) -> None:
    """Revoke all refresh tokens belonging to a session."""

    repository = RefreshTokensRepository(postgres_session)

    revoked_count = await repository.revoke_session_tokens(
        auth_session.id,
    )

    assert revoked_count == 1

    token = await repository.get_token_by_hash(
        refresh_token.token_hash,
    )

    assert token is not None
    assert token.revoked_at is not None


@pytest.mark.asyncio
async def test_rotate_expired_token_returns_none(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    """Expired refresh token cannot be rotated."""

    refresh_token.expires_at = datetime.now(UTC) - timedelta(seconds=1)

    await postgres_session.flush()

    repository = RefreshTokensRepository(postgres_session)

    new_token = await repository.rotate_refresh_token(
        refresh_token.id,
        {
            "session_id": refresh_token.session_id,
            "token_hash": "should_not_be_created",
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )

    assert new_token is None

    token = await repository.get_token_by_hash(
        "should_not_be_created",
    )

    assert token is None

@pytest.mark.asyncio
async def test_rotate_refresh_token_rollbacks_on_duplicate_hash(
    postgres_session: AsyncSession,
    refresh_token: RefreshToken,
    auth_session: AuthSession,
) -> None:
    """Rollback rotation when new token violates unique constraint."""

    repository = RefreshTokensRepository(postgres_session)

    old_token_id = refresh_token.id
    old_token_hash = refresh_token.token_hash
    session_id = auth_session.id
    duplicate_hash = "existing_token_hash"

    existing_token = await repository.create_refresh_token(
        {
            "session_id": session_id,
            "token_hash": duplicate_hash,
            "expires_at": datetime.now(UTC) + timedelta(days=30),
        },
    )
    existing_token_id = existing_token.id

    with pytest.raises(IntegrityError):
        async with postgres_session.begin_nested():
            await repository.rotate_refresh_token(
                old_token_id,
                {
                    "token_hash": duplicate_hash,
                    "expires_at": datetime.now(UTC) + timedelta(days=30),
                },
            )

    old_token = await repository.get_token_by_hash(old_token_hash)
    conflicting_token = await repository.get_token_by_hash(duplicate_hash)

    assert old_token is not None
    assert old_token.revoked_at is None
    assert old_token.replaced_by_id is None

    assert conflicting_token is not None
    assert conflicting_token.id == existing_token_id

@pytest.mark.asyncio
async def test_concurrent_refresh_token_rotation(
    async_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Only one concurrent refresh token rotation can succeed."""

    user_id: int | None = None

    try:
        # Prepare and commit shared test data.
        async with async_session_factory() as session:
            user = await UserFactory.create_test_user(
                UsersRepository(session),
            )
            user_id = user.id

            auth_session = await AuthSessionsRepository(
                session,
            ).create_session(
                {
                    "user_id": user.id,
                    "ip_address": "127.0.0.1",
                    "user_agent": "pytest",
                    "expires_at": datetime.now(UTC) + timedelta(days=30),
                },
            )

            refresh_token = await RefreshTokensRepository(
                session,
            ).create_refresh_token(
                {
                    "session_id": auth_session.id,
                    "token_hash": "concurrent_refresh_token_hash",
                    "expires_at": datetime.now(UTC) + timedelta(days=30),
                },
            )

            token_id = refresh_token.id
            session_id = auth_session.id

            await session.commit()

        async def rotate(token_hash: str) -> int | None:
            async with async_session_factory() as session:
                repository = RefreshTokensRepository(session)

                result = await repository.rotate_refresh_token(
                    token_id,
                    {
                        "token_hash": token_hash,
                        "expires_at": datetime.now(UTC) + timedelta(days=30),
                    },
                )

                await session.commit()

                return result.id if result is not None else None

        # Run two independent rotations simultaneously.
        results = await asyncio.gather(
            rotate("concurrent_rotated_token_1"),
            rotate("concurrent_rotated_token_2"),
        )

        # Exactly one rotation must succeed.
        successful_results = [result for result in results if result is not None]

        assert len(successful_results) == 1
        assert results.count(None) == 1

        # Verify the final database state.
        async with async_session_factory() as session:
            old_token = await session.get(RefreshToken, token_id)

            assert old_token is not None
            assert old_token.revoked_at is not None
            assert old_token.replaced_by_id == successful_results[0]

            tokens = (
                await session.scalars(
                    select(RefreshToken).where(
                        RefreshToken.session_id == session_id,
                    ),
                )
            ).all()

            assert len(tokens) == 2

    finally:
        # Remove committed test data.
        if user_id is not None:
            async with async_session_factory() as session:
                await session.execute(
                    delete(User).where(User.id == user_id),
                )
                await session.commit()
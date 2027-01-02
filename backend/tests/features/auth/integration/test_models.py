from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.auth.models import AuthSession, RefreshToken
from app.features.users.repositories import UsersRepository
from tests.factories.users import UserFactory


@pytest.mark.asyncio
async def test_auth_session_creation(
    postgres_session: AsyncSession,
) -> None:
    """Create auth session with valid data."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    session = AuthSession(
        user_id=user.id,
        ip_address="127.0.0.1",
        user_agent="Test Agent",
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(session)
    await postgres_session.flush()

    assert session.id is not None
    assert session.public_id is not None
    assert session.user_id == user.id
    assert session.ip_address == "127.0.0.1"
    assert session.user_agent == "Test Agent"
    assert session.created_at is not None
    assert session.last_used_at is not None
    assert session.revoked_at is None
    assert session.revoke_reason is None


@pytest.mark.asyncio
async def test_auth_session_user_relationship(
    postgres_session: AsyncSession,
) -> None:
    """Auth session must reference an existing user."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    session = AuthSession(
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(session)
    await postgres_session.flush()

    assert session.user_id == user.id


@pytest.mark.asyncio
async def test_refresh_token_creation(
    postgres_session: AsyncSession,
) -> None:
    """Create refresh token with valid data."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    auth_session = AuthSession(
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(auth_session)
    await postgres_session.flush()

    refresh_token = RefreshToken(
        session_id=auth_session.id,
        token_hash="a" * 64,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(refresh_token)
    await postgres_session.flush()

    assert refresh_token.id is not None
    assert refresh_token.session_id == auth_session.id
    assert refresh_token.token_hash == "a" * 64
    assert refresh_token.created_at is not None
    assert refresh_token.revoked_at is None
    assert refresh_token.replaced_by_id is None


@pytest.mark.asyncio
async def test_refresh_token_hash_must_be_unique(
    postgres_session: AsyncSession,
) -> None:
    """Refresh token hash must be unique in database."""

    user = await UserFactory.create_test_user(
        UsersRepository(postgres_session),
    )

    auth_session = AuthSession(
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(auth_session)
    await postgres_session.flush()

    first_token = RefreshToken(
        session_id=auth_session.id,
        token_hash="b" * 64,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    postgres_session.add(first_token)
    await postgres_session.flush()

    duplicate_token = RefreshToken(
        session_id=auth_session.id,
        token_hash="b" * 64,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    with pytest.raises(IntegrityError):
        async with postgres_session.begin_nested():
            postgres_session.add(duplicate_token)
            await postgres_session.flush()


@pytest.mark.asyncio
async def test_refresh_token_must_reference_existing_session(
    postgres_session: AsyncSession,
) -> None:
    """Refresh token must reference an existing auth session."""

    refresh_token = RefreshToken(
        session_id=999999999,
        token_hash="c" * 64,
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )

    with pytest.raises(IntegrityError):
        async with postgres_session.begin_nested():
            postgres_session.add(refresh_token)
            await postgres_session.flush()
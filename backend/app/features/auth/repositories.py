
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.auth.models import AuthSession, RefreshToken


class AuthSessionsRepository:
    """Repository for authentication sessions."""

    def __init__(self, db_session: AsyncSession) -> None:
        self._db = db_session

    async def create_session(self, data: dict) -> AuthSession:
        """Create a new authentication session."""

        session = AuthSession(**data)

        self._db.add(session)
        await self._db.flush()

        return session

    async def get_session_by_id(
        self,
        session_id: int,
    ) -> AuthSession | None:
        """Get session by internal ID."""

        return await self._db.get(AuthSession, session_id)

    async def get_session_by_public_id(
        self,
        public_id: UUID,
    ) -> AuthSession | None:
        """Get session by public UUID."""

        query = select(AuthSession).where(
            AuthSession.public_id == public_id,
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    async def get_active_session_by_id(
        self,
        session_id: int,
    ) -> AuthSession | None:
        """Get active, non-revoked and non-expired session."""

        query = select(AuthSession).where(
            AuthSession.id == session_id,
            AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > datetime.now(UTC),
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    async def get_user_sessions(
        self,
        user_id: int,
    ) -> list[AuthSession]:
        """Get all sessions belonging to a user."""

        query = (
            select(AuthSession)
            .where(AuthSession.user_id == user_id)
            .order_by(AuthSession.created_at.desc())
        )

        result = await self._db.execute(query)

        return list(result.scalars().all())

    async def revoke_session(
        self,
        session_id: int,
        reason: str,
    ) -> bool:
        """Revoke an active session."""

        query = (
            update(AuthSession)
            .where(
                AuthSession.id == session_id,
                AuthSession.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(UTC),
                revoke_reason=reason,
            )
            .returning(AuthSession)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return result.one_or_none() is not None

    async def revoke_user_sessions(
        self,
        user_id: int,
        reason: str,
    ) -> int:
        """Revoke all active sessions belonging to a user."""

        query = (
            update(AuthSession)
            .where(
                AuthSession.user_id == user_id,
                AuthSession.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(UTC),
                revoke_reason=reason,
            )
            .returning(AuthSession)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return len(result.all())

    async def update_last_used_at(
        self,
        session_id: int,
    ) -> bool:
        """Update session last usage timestamp."""

        query = (
            update(AuthSession)
            .where(
                AuthSession.id == session_id,
                AuthSession.revoked_at.is_(None),
            )
            .values(last_used_at=datetime.now(UTC))
            .returning(AuthSession)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return result.one_or_none() is not None
    
    async def get_active_session_for_update(
        self,
        session_id: int,
    ) -> AuthSession | None:
        """Get and lock an active session for update."""

        query = (
            select(AuthSession)
            .where(
                AuthSession.id == session_id,
                AuthSession.revoked_at.is_(None),
                AuthSession.expires_at > datetime.now(UTC),
            )
            .with_for_update()
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()


class RefreshTokensRepository:
    """Repository for refresh tokens."""

    def __init__(self, db_session: AsyncSession) -> None:
        self._db = db_session

    async def create_refresh_token(
        self,
        data: dict,
    ) -> RefreshToken:
        """Create a new refresh token record."""

        token = RefreshToken(**data)

        self._db.add(token)
        await self._db.flush()

        return token

    async def get_token_by_hash(
        self,
        token_hash: str,
    ) -> RefreshToken | None:
        """Get refresh token by hash, including revoked tokens."""

        query = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    async def get_active_token_by_hash(
        self,
        token_hash: str,
    ) -> RefreshToken | None:
        """Get active, non-revoked and non-expired refresh token."""

        query = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(UTC),
        )

        result = await self._db.execute(query)

        return result.scalar_one_or_none()

    async def rotate_refresh_token(
        self,
        token_id: int,
        new_token_data: dict,
    ) -> RefreshToken | None:
        """Atomically replace an active refresh token with a new one.

        The new token always belongs to the original session.
        The caller owns the transaction and must commit it.
        """

        now = datetime.now(UTC)

        query = (
            update(RefreshToken)
            .where(
                RefreshToken.id == token_id,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > now,
            )
            .values(
                revoked_at=now,
                revoke_reason="rotated",
            )
            .returning(RefreshToken)
            .execution_options(populate_existing=True)
        )

        old_token = (await self._db.scalars(query)).one_or_none()

        if old_token is None:
            return None

        token_data = {
            key: value
            for key, value in new_token_data.items()
            if key != "session_id"
        }
        token_data["session_id"] = old_token.session_id

        new_token = RefreshToken(**token_data)

        self._db.add(new_token)
        await self._db.flush()

        old_token.replaced_by_id = new_token.id

        await self._db.flush()

        return new_token

    async def revoke_token(
        self,
        token_id: int,
        reason: str,
    ) -> bool:
        """Revoke an active refresh token."""

        query = (
            update(RefreshToken)
            .where(
                RefreshToken.id == token_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(UTC),
                revoke_reason=reason
            )
            .returning(RefreshToken)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return result.one_or_none() is not None

    async def revoke_session_tokens(
        self,
        session_id: int,
        reason: str,
    ) -> int:
        """Revoke all active refresh tokens belonging to a session."""

        query = (
            update(RefreshToken)
            .where(
                RefreshToken.session_id == session_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(UTC),
                revoke_reason=reason
            )
            .returning(RefreshToken)
            .execution_options(populate_existing=True)
        )

        result = await self._db.scalars(query)

        return len(result.all())


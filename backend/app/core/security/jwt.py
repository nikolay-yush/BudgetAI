from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import jwt
from jwt import InvalidTokenError
from pydantic import BaseModel, ConfigDict, ValidationError

from app.core.settings import settings

# Defines the purpose of this token.
# Prevents accepting tokens issued for other purposes.
ACCESS_TOKEN_TYPE = "access"


class AccessTokenPayload(BaseModel):
    """Validated payload of an Access JWT."""

    model_config = ConfigDict(extra="forbid")

    # Internal user ID used as the JWT subject.
    sub: int

    # Public UUID of the authentication session.
    sid: UUID

    # Unique identifier of this JWT.
    jti: UUID

    # Defines the token purpose.
    type: str

    # Token issuance and expiration timestamps.
    iat: datetime
    exp: datetime

    # Token issuer and intended audience.
    iss: str
    aud: str


def create_access_token(
    user_id: int,
    session_id: UUID,
) -> str:
    """Create and sign an Access JWT."""

    # Use timezone-aware UTC timestamps.
    now = datetime.now(timezone.utc)

    # Calculate the token expiration time.
    expire = now + timedelta(
        minutes=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES,
    )

    # Build the JWT payload.
    # JWT payloads are signed, not encrypted.
    payload = {
        "sub": str(user_id),
        "sid": str(session_id),
        "jti": str(uuid4()),
        "type": ACCESS_TOKEN_TYPE,
        "iat": now,
        "exp": expire,
        "iss": settings.jwt.ISSUER,
        "aud": settings.jwt.AUDIENCE,
    }

    # Sign the payload using the configured secret
    # and the explicitly configured algorithm.
    return jwt.encode(
        payload,
        settings.jwt.SECRET_KEY.get_secret_value(),
        algorithm=settings.jwt.ALGORITHM,
    )


def decode_access_token(
    token: str,
) -> AccessTokenPayload | None:
    """Decode and validate an Access JWT."""

    try:
        # Verify the signature, expiration, issuer,
        # audience, and required claims.
        payload = jwt.decode(
            token,
            settings.jwt.SECRET_KEY.get_secret_value(),
            algorithms=[settings.jwt.ALGORITHM],
            issuer=settings.jwt.ISSUER,
            audience=settings.jwt.AUDIENCE,
            options={
                "require": [
                    "sub",
                    "sid",
                    "jti",
                    "type",
                    "iat",
                    "exp",
                    "iss",
                    "aud",
                ],
            },
        )

        # Reject tokens issued for another purpose.
        if payload.get("type") != ACCESS_TOKEN_TYPE:
            return None

        # Validate the decoded payload structure and types.
        return AccessTokenPayload.model_validate(payload)

    except (
        InvalidTokenError,
        ValidationError,
        ValueError,
        TypeError,
    ):
        # Return None for invalid tokens without
        # exposing internal validation details.
        return None


def get_user_id_from_access_token(
    token: str,
) -> int | None:
    """Return the user ID if the Access JWT is valid."""

    payload = decode_access_token(token)

    if payload is None:
        return None

    return payload.sub
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest
from sqlalchemy import UUID

from app.core.security.jwt import (
    ACCESS_TOKEN_TYPE,
    AccessTokenPayload,
    create_access_token,
    decode_access_token,
    get_user_id_from_access_token,
)
from app.core.settings import settings


@pytest.fixture
def user_id() -> int:
    return 123


@pytest.fixture
def session_id() -> UUID:
    return uuid4()


@pytest.fixture
def access_token(
    user_id: int,
    session_id: UUID,
) -> str:
    return create_access_token(
        user_id=user_id,
        session_id=session_id,
    )


def test_create_access_token_returns_jwt(
    access_token: str,
) -> None:
    """Created token should be a valid JWT string."""

    assert isinstance(access_token, str)
    assert access_token.count(".") == 2


def test_decode_access_token_returns_payload(
    access_token: str,
    user_id: int,
    session_id: UUID,
) -> None:
    """Valid token should return a validated payload."""

    payload = decode_access_token(access_token)

    assert isinstance(payload, AccessTokenPayload)
    assert payload.sub == user_id
    assert payload.sid == session_id
    assert payload.type == ACCESS_TOKEN_TYPE


def test_access_token_contains_required_claims(
    access_token: str,
) -> None:
    """Created token should contain all required claims."""

    payload = jwt.decode(
        access_token,
        settings.jwt.SECRET_KEY.get_secret_value(),
        algorithms=[settings.jwt.ALGORITHM],
        issuer=settings.jwt.ISSUER,
        audience=settings.jwt.AUDIENCE,
    )

    assert payload["sub"]
    assert payload["sid"]
    assert payload["jti"]
    assert payload["type"] == ACCESS_TOKEN_TYPE
    assert payload["iat"]
    assert payload["exp"]
    assert payload["iss"] == settings.jwt.ISSUER
    assert payload["aud"] == settings.jwt.AUDIENCE


def test_access_token_expiration(
    access_token: str,
) -> None:
    """Token should have the configured expiration time."""

    payload = jwt.decode(
        access_token,
        settings.jwt.SECRET_KEY.get_secret_value(),
        algorithms=[settings.jwt.ALGORITHM],
        issuer=settings.jwt.ISSUER,
        audience=settings.jwt.AUDIENCE,
    )

    issued_at = datetime.fromtimestamp(
        payload["iat"],
        tz=timezone.utc,
    )

    expires_at = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc,
    )

    expected_duration = timedelta(
        minutes=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES,
    )

    assert expires_at - issued_at == expected_duration


def test_decode_access_token_rejects_invalid_signature(
    access_token: str,
) -> None:
    """Token signed with another key should be rejected."""

    invalid_token = jwt.encode(
        jwt.decode(
            access_token,
            settings.jwt.SECRET_KEY.get_secret_value(),
            algorithms=[settings.jwt.ALGORITHM],
            options={
                "verify_exp": False,
                "verify_iss": False,
                "verify_aud": False,
            },
        ),
        "wrong-secret-key-that-is-at-least-32-bytes-long",
        algorithm=settings.jwt.ALGORITHM,
    )

    assert decode_access_token(invalid_token) is None


def test_decode_access_token_rejects_expired_token() -> None:
    """Expired token should be rejected."""

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "123",
        "sid": str(uuid4()),
        "jti": str(uuid4()),
        "type": ACCESS_TOKEN_TYPE,
        "iat": now - timedelta(minutes=20),
        "exp": now - timedelta(minutes=10),
        "iss": settings.jwt.ISSUER,
        "aud": settings.jwt.AUDIENCE,
    }

    expired_token = jwt.encode(
        payload,
        settings.jwt.SECRET_KEY.get_secret_value(),
        algorithm=settings.jwt.ALGORITHM,
    )

    assert decode_access_token(expired_token) is None


def test_decode_access_token_rejects_wrong_type() -> None:
    """Token with another purpose should be rejected."""

    payload = {
        "sub": "123",
        "sid": str(uuid4()),
        "jti": str(uuid4()),
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
        "iss": settings.jwt.ISSUER,
        "aud": settings.jwt.AUDIENCE,
    }

    token = jwt.encode(
        payload,
        settings.jwt.SECRET_KEY.get_secret_value(),
        algorithm=settings.jwt.ALGORITHM,
    )

    assert decode_access_token(token) is None


@pytest.mark.parametrize(
    "token",
    [
        "",
        "wrong-secret-key-that-is-at-least-32-bytes-long",
        "header.payload.signature",
        "not.a.jwt",
    ],
)
def test_decode_access_token_rejects_malformed_token(
    token: str,
) -> None:
    """Malformed token should be rejected safely."""

    assert decode_access_token(token) is None


def test_get_user_id_from_access_token(
    access_token: str,
    user_id: int,
) -> None:
    """Valid token should return its subject."""

    assert get_user_id_from_access_token(access_token) == user_id


def test_get_user_id_from_invalid_token() -> None:
    """Invalid token should not return a user ID."""

    assert get_user_id_from_access_token("wrong-secret-key-that-is-at-least-32-bytes-long") is None  # noqa: E501

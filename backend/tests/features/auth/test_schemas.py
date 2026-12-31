
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.features.auth.schemas import (
    AuthSessionRead,
    AuthUserRead,
    EmailVerificationRequest,
    LoginRequest,
    LoginResponse,
    PasswordResetConfirmRequest,
    RegisterRequest,
)
from app.features.users.enums import UserRole, UserStatus

# ---------------------------------------------------------------------------
# RegisterRequest
# ---------------------------------------------------------------------------


def test_register_request_valid_data() -> None:
    schema = RegisterRequest(
        email="  TEST@example.com ",
        password="StrongPassword123",
        full_name="Test User",
        recovery_email="Recovery@example.com",
    )

    assert schema.email == "test@example.com"
    assert schema.password == "StrongPassword123"
    assert schema.full_name == "Test User"
    assert schema.recovery_email == "recovery@example.com"


def test_register_request_without_optional_fields() -> None:
    schema = RegisterRequest(
        email="test@example.com",
        password="StrongPassword123",
    )

    assert schema.full_name is None
    assert schema.recovery_email is None


def test_register_request_rejects_short_password() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="short",
        )


def test_register_request_rejects_long_password() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="A" * 129,
        )


def test_register_request_rejects_same_recovery_email() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            recovery_email="TEST@example.com",
        )


def test_register_request_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            role="admin",
        )


def test_register_request_rejects_control_characters_in_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            full_name="Test\nUser",
        )


# ---------------------------------------------------------------------------
# LoginRequest
# ---------------------------------------------------------------------------


def test_login_request_normalizes_email() -> None:
    schema = LoginRequest(
        email=" TEST@example.com ",
        password="StrongPassword123",
    )

    assert schema.email == "test@example.com"


def test_login_request_accepts_existing_short_password() -> None:
    schema = LoginRequest(
        email="test@example.com",
        password="oldpass",
    )

    assert schema.password == "oldpass"


def test_login_request_rejects_empty_password() -> None:
    with pytest.raises(ValidationError):
        LoginRequest(
            email="test@example.com",
            password="",
        )


# ---------------------------------------------------------------------------
# Email verification
# ---------------------------------------------------------------------------


def test_email_verification_accepts_six_digit_code() -> None:
    schema = EmailVerificationRequest(code="123456")

    assert schema.code == "123456"


@pytest.mark.parametrize(
    "code",
    [
        "12345",
        "1234567",
        "abcdef",
        "12 456",
    ],
)
def test_email_verification_rejects_invalid_code(code: str) -> None:
    with pytest.raises(ValidationError):
        EmailVerificationRequest(code=code)


# ---------------------------------------------------------------------------
# Password reset
# ---------------------------------------------------------------------------


def test_password_reset_confirm_normalizes_email() -> None:
    schema = PasswordResetConfirmRequest(
        email=" TEST@example.com ",
        code="123456",
        new_password="NewStrongPassword123",
    )

    assert schema.email == "test@example.com"


def test_password_reset_confirm_rejects_short_password() -> None:
    with pytest.raises(ValidationError):
        PasswordResetConfirmRequest(
            email="test@example.com",
            code="123456",
            new_password="short",
        )


# ---------------------------------------------------------------------------
# LoginResponse
# ---------------------------------------------------------------------------


def test_login_response_valid_data() -> None:
    schema = LoginResponse(
        access_token="access-token",
        expires_in=600,
    )

    assert schema.access_token == "access-token"
    assert schema.token_type == "bearer"
    assert schema.expires_in == 600


def test_login_response_rejects_zero_expiration() -> None:
    with pytest.raises(ValidationError):
        LoginResponse(
            access_token="access-token",
            expires_in=0,
        )


# ---------------------------------------------------------------------------
# AuthUserRead
# ---------------------------------------------------------------------------


def test_auth_user_read_valid_data() -> None:
    schema = AuthUserRead(
        public_id=uuid4(),
        email="test@example.com",
        full_name="Test User",
        email_verified=False,
        recovery_email=None,
        recovery_email_verified=False,
        role=UserRole.USER,
        status=UserStatus.ACTIVE,
    )

    assert schema.email == "test@example.com"
    assert schema.role == UserRole.USER
    assert schema.status == UserStatus.ACTIVE


# ---------------------------------------------------------------------------
# AuthSessionRead
# ---------------------------------------------------------------------------


def test_auth_session_read_from_orm_attributes() -> None:
    now = datetime.now(UTC)

    session = SimpleNamespace(
        public_id=uuid4(),
        ip_address="127.0.0.1",
        user_agent="pytest",
        created_at=now,
        last_used_at=now,
        expires_at=now,
        revoked_at=None,
        revoke_reason=None,
    )

    schema = AuthSessionRead.model_validate(session)

    assert schema.public_id == session.public_id
    assert schema.ip_address == session.ip_address
    assert schema.revoked_at is None


def test_auth_session_read_rejects_naive_datetime() -> None:
    now = datetime.now()

    with pytest.raises(ValidationError):
        AuthSessionRead(
            public_id=uuid4(),
            ip_address=None,
            user_agent=None,
            created_at=now,
            last_used_at=now,
            expires_at=now,
            revoked_at=None,
            revoke_reason=None,
        )


from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.features.auth.schemas import (
    AuthSessionRead,
    AuthSessionsResponse,
    AuthSessionRevokeResponse,
    AuthUserRead,
    ChangePasswordRequest,
    ChangePasswordResponse,
    EmailVerificationRequest,
    EmailVerificationResendRequest,
    EmailVerificationResendResponse,
    EmailVerificationResponse,
    LoginRequest,
    LoginResponse,
    LogoutAllResponse,
    LogoutResponse,
    PasswordResetConfirmRequest,
    PasswordResetConfirmResponse,
    PasswordResetRequest,
    PasswordResetRequestResponse,
    RefreshResponse,
    RegisterRequest,
    RegisterResponse,
)
from app.features.users.enums import UserRole, UserStatus


# ---------------------------------------------------------------------------
# RegisterRequest / RegisterResponse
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


def test_register_request_preserves_password_whitespace() -> None:
    password = " StrongPassword123 "

    schema = RegisterRequest(
        email="test@example.com",
        password=password,
    )

    assert schema.password == password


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


def test_register_request_rejects_empty_full_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            full_name="   ",
        )


def test_register_request_rejects_control_characters_in_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            full_name="Test\nUser",
        )


def test_register_request_rejects_control_characters_in_password() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword\n123",
        )


def test_register_request_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="test@example.com",
            password="StrongPassword123",
            role="admin",
        )


def test_register_response_valid_data() -> None:
    schema = RegisterResponse(message="Registration successful")

    assert schema.message == "Registration successful"


# ---------------------------------------------------------------------------
# LoginRequest / LoginResponse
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


def test_login_request_preserves_password_whitespace() -> None:
    password = " oldpass "

    schema = LoginRequest(
        email="test@example.com",
        password=password,
    )

    assert schema.password == password


def test_login_request_rejects_empty_password() -> None:
    with pytest.raises(ValidationError):
        LoginRequest(
            email="test@example.com",
            password="",
        )


def test_login_request_rejects_long_password() -> None:
    with pytest.raises(ValidationError):
        LoginRequest(
            email="test@example.com",
            password="A" * 129,
        )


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
# RefreshResponse
# ---------------------------------------------------------------------------


def test_refresh_response_valid_data() -> None:
    schema = RefreshResponse(
        access_token="new-access-token",
        expires_in=600,
    )

    assert schema.access_token == "new-access-token"
    assert schema.token_type == "bearer"
    assert schema.expires_in == 600


def test_refresh_response_rejects_negative_expiration() -> None:
    with pytest.raises(ValidationError):
        RefreshResponse(
            access_token="new-access-token",
            expires_in=-1,
        )


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------


def test_logout_response_valid_data() -> None:
    schema = LogoutResponse(message="Logged out")

    assert schema.message == "Logged out"


def test_logout_all_response_valid_data() -> None:
    schema = LogoutAllResponse(
        message="All sessions revoked",
        revoked_sessions=3,
    )

    assert schema.revoked_sessions == 3


def test_logout_all_response_accepts_zero_revoked_sessions() -> None:
    schema = LogoutAllResponse(
        message="No active sessions",
        revoked_sessions=0,
    )

    assert schema.revoked_sessions == 0


def test_logout_all_response_rejects_negative_revoked_sessions() -> None:
    with pytest.raises(ValidationError):
        LogoutAllResponse(
            message="Invalid",
            revoked_sessions=-1,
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


def test_auth_user_read_from_orm_attributes() -> None:
    user = SimpleNamespace(
        public_id=uuid4(),
        email="test@example.com",
        full_name="Test User",
        email_verified=True,
        recovery_email=None,
        recovery_email_verified=False,
        role=UserRole.USER,
        status=UserStatus.ACTIVE,
    )

    schema = AuthUserRead.model_validate(user)

    assert schema.public_id == user.public_id
    assert schema.email == user.email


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
        "12345\n",
    ],
)
def test_email_verification_rejects_invalid_code(code: str) -> None:
    with pytest.raises(ValidationError):
        EmailVerificationRequest(code=code)


def test_email_verification_response_valid_data() -> None:
    schema = EmailVerificationResponse(
        message="Email verified",
        email_verified=True,
    )

    assert schema.email_verified is True


def test_email_verification_resend_request_normalizes_email() -> None:
    schema = EmailVerificationResendRequest(
        email=" TEST@example.com ",
    )

    assert schema.email == "test@example.com"


def test_email_verification_resend_response_valid_data() -> None:
    schema = EmailVerificationResendResponse(
        message="Verification code sent",
    )

    assert schema.message == "Verification code sent"


# ---------------------------------------------------------------------------
# Change password
# ---------------------------------------------------------------------------


def test_change_password_request_valid_data() -> None:
    schema = ChangePasswordRequest(
        current_password="CurrentPassword123",
        new_password="NewStrongPassword123",
    )

    assert schema.current_password == "CurrentPassword123"
    assert schema.new_password == "NewStrongPassword123"


def test_change_password_request_rejects_short_new_password() -> None:
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="CurrentPassword123",
            new_password="short",
        )


def test_change_password_request_rejects_empty_current_password() -> None:
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="",
            new_password="NewStrongPassword123",
        )


def test_change_password_request_rejects_same_password() -> None:
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="SamePassword123",
            new_password="SamePassword123",
        )


def test_change_password_request_rejects_control_characters() -> None:
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="CurrentPassword123",
            new_password="NewPassword\n123",
        )


def test_change_password_response_valid_data() -> None:
    schema = ChangePasswordResponse(message="Password changed")

    assert schema.message == "Password changed"


# ---------------------------------------------------------------------------
# Password reset
# ---------------------------------------------------------------------------


def test_password_reset_request_normalizes_email() -> None:
    schema = PasswordResetRequest(email=" TEST@example.com ")

    assert schema.email == "test@example.com"


def test_password_reset_request_response_valid_data() -> None:
    schema = PasswordResetRequestResponse(
        message="If the account exists, instructions will be sent",
    )

    assert schema.message.startswith("If the account exists")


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


def test_password_reset_confirm_rejects_invalid_code() -> None:
    with pytest.raises(ValidationError):
        PasswordResetConfirmRequest(
            email="test@example.com",
            code="invalid",
            new_password="NewStrongPassword123",
        )


def test_password_reset_confirm_preserves_password_whitespace() -> None:
    password = " NewStrongPassword123 "

    schema = PasswordResetConfirmRequest(
        email="test@example.com",
        code="123456",
        new_password=password,
    )

    assert schema.new_password == password


def test_password_reset_confirm_response_valid_data() -> None:
    schema = PasswordResetConfirmResponse(
        message="Password reset successful",
    )

    assert schema.message == "Password reset successful"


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


def test_auth_session_read_accepts_timezone_aware_datetime() -> None:
    now = datetime.now(UTC)

    schema = AuthSessionRead(
        public_id=uuid4(),
        ip_address=None,
        user_agent=None,
        created_at=now,
        last_used_at=now,
        expires_at=now,
        revoked_at=now,
        revoke_reason="logout",
    )

    assert schema.revoked_at == now


# ---------------------------------------------------------------------------
# AuthSessionsResponse
# ---------------------------------------------------------------------------


def test_auth_sessions_response_valid_data() -> None:
    now = datetime.now(UTC)

    session = AuthSessionRead(
        public_id=uuid4(),
        ip_address="127.0.0.1",
        user_agent="pytest",
        created_at=now,
        last_used_at=now,
        expires_at=now,
        revoked_at=None,
        revoke_reason=None,
    )

    schema = AuthSessionsResponse(
        sessions=[session],
        total=1,
    )

    assert len(schema.sessions) == 1
    assert schema.total == 1


def test_auth_sessions_response_accepts_empty_sessions() -> None:
    schema = AuthSessionsResponse(
        sessions=[],
        total=0,
    )

    assert schema.sessions == []
    assert schema.total == 0


def test_auth_sessions_response_rejects_negative_total() -> None:
    with pytest.raises(ValidationError):
        AuthSessionsResponse(
            sessions=[],
            total=-1,
        )


# ---------------------------------------------------------------------------
# AuthSessionRevokeResponse
# ---------------------------------------------------------------------------


def test_auth_session_revoke_response_valid_data() -> None:
    schema = AuthSessionRevokeResponse(
        message="Session revoked",
    )

    assert schema.message == "Session revoked"

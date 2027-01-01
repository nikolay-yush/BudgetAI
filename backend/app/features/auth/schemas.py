
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.features.users.enums import UserRole, UserStatus

# ---------------------------------------------------------------------------
# Shared validation
# ---------------------------------------------------------------------------


class AuthSchema(BaseModel):
    """Base schema for authentication feature."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=False,
    )


def normalize_email(value: EmailStr | None) -> str | None:
    """Normalize email address."""

    if value is None:
        return None

    return str(value).strip().lower()


def validate_control_characters(value: str) -> str:
    """Reject control characters."""

    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ValueError("Value contains control characters")

    return value


def validate_timezone(value: datetime | None) -> datetime | None:
    """Require timezone-aware datetime."""

    if value is not None and (
        value.tzinfo is None or value.utcoffset() is None
    ):
        raise ValueError("Datetime must include a timezone")

    return value


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


class RegisterRequest(AuthSchema):
    """Data required to register a new user."""

    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    recovery_email: EmailStr | None = None

    @field_validator("email", "recovery_email")
    @classmethod
    def normalize_emails(cls, value: EmailStr | None) -> str | None:
        return normalize_email(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_control_characters(value)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Full name cannot be empty")

            validate_control_characters(value)

        return value

    @model_validator(mode="after")
    def validate_emails(self):
        if self.recovery_email == self.email:
            raise ValueError(
                "Recovery email must differ from account email"
            )

        return self


class RegisterResponse(AuthSchema):
    """Registration result."""

    message: str


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------


class LoginRequest(AuthSchema):
    """Credentials required to authenticate a user."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_control_characters(value)


class LoginResponse(AuthSchema):
    """Successful authentication response."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(gt=0)


# ---------------------------------------------------------------------------
# Access token refresh
# ---------------------------------------------------------------------------


class RefreshResponse(AuthSchema):
    """Successful access token refresh response."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(gt=0)


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------


class LogoutResponse(AuthSchema):
    """Logout result."""

    message: str


class LogoutAllResponse(AuthSchema):
    """Logout from all user sessions result."""

    message: str
    revoked_sessions: int = Field(ge=0)


# ---------------------------------------------------------------------------
# Authenticated user
# ---------------------------------------------------------------------------


class AuthUserRead(AuthSchema):
    """Safe authenticated user representation."""

    model_config = ConfigDict(from_attributes=True)

    public_id: UUID
    email: EmailStr
    full_name: str | None

    email_verified: bool
    recovery_email: EmailStr | None
    recovery_email_verified: bool

    role: UserRole
    status: UserStatus


# ---------------------------------------------------------------------------
# Email verification
# ---------------------------------------------------------------------------


class EmailVerificationRequest(AuthSchema):
    """Verify account email using a temporary code."""

    code: str = Field(pattern=r"^[0-9]{6}$")


class EmailVerificationResponse(AuthSchema):
    """Email verification result."""

    message: str
    email_verified: bool


class EmailVerificationResendRequest(AuthSchema):
    """Request a new email verification code."""

    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class EmailVerificationResendResponse(AuthSchema):
    """Email verification resend result."""

    message: str


# ---------------------------------------------------------------------------
# Password management
# ---------------------------------------------------------------------------


class ChangePasswordRequest(AuthSchema):
    """Change authenticated user's password."""

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)

    @field_validator("current_password", "new_password")
    @classmethod
    def validate_passwords(cls, value: str) -> str:
        return validate_control_characters(value)

    @model_validator(mode="after")
    def validate_new_password(self):
        if self.current_password == self.new_password:
            raise ValueError(
                "New password must differ from current password"
            )

        return self


class ChangePasswordResponse(AuthSchema):
    """Password change result."""

    message: str


# ---------------------------------------------------------------------------
# Password reset
# ---------------------------------------------------------------------------


class PasswordResetRequest(AuthSchema):
    """Request password reset."""

    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class PasswordResetRequestResponse(AuthSchema):
    """Generic password reset request result."""

    message: str


class PasswordResetConfirmRequest(AuthSchema):
    """Confirm password reset using a temporary code."""

    email: EmailStr
    code: str = Field(pattern=r"^[0-9]{6}$")
    new_password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_control_characters(value)


class PasswordResetConfirmResponse(AuthSchema):
    """Password reset confirmation result."""

    message: str


# ---------------------------------------------------------------------------
# Auth sessions
# ---------------------------------------------------------------------------


class AuthSessionRead(AuthSchema):
    """Safe representation of an authenticated session."""

    model_config = ConfigDict(from_attributes=True)

    public_id: UUID
    ip_address: str | None
    user_agent: str | None

    created_at: datetime
    last_used_at: datetime
    expires_at: datetime

    revoked_at: datetime | None
    revoke_reason: str | None

    @field_validator(
        "created_at",
        "last_used_at",
        "expires_at",
        "revoked_at",
    )
    @classmethod
    def validate_datetimes(
        cls,
        value: datetime | None,
    ) -> datetime | None:
        return validate_timezone(value)


class AuthSessionsResponse(AuthSchema):
    """Authenticated user sessions."""

    sessions: list[AuthSessionRead]
    total: int = Field(ge=0)


class AuthSessionRevokeResponse(AuthSchema):
    """Session revocation result."""

    message: str

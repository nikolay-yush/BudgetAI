from datetime import datetime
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


class UserCreateData(BaseModel):
    """Internal data required to create a user."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: EmailStr
    hashed_password: str = Field(min_length=20, max_length=255)
    full_name: str | None = Field(default=None, min_length=1, max_length=150)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserUpdateData(BaseModel):
    """Allowed user profile fields for updating."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str | None) -> str | None:
        if value is not None and any(
            ord(char) < 32 or ord(char) == 127 for char in value
        ):
            raise ValueError("Full name contains control characters")

        return value

    @model_validator(mode="after")
    def validate_not_empty(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        return self


class UsersFilters(BaseModel):
    """Filters and pagination for retrieving users."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: EmailStr | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=150)

    role: UserRole | None = None
    status: UserStatus | None = None
    email_verified: bool | None = None

    last_seen_from: datetime | None = None
    last_seen_to: datetime | None = None

    last_login_from: datetime | None = None
    last_login_to: datetime | None = None

    created_from: datetime | None = None
    created_to: datetime | None = None

    updated_from: datetime | None = None
    updated_to: datetime | None = None

    skip: int = Field(default=0, ge=0, le=1_000_000)
    limit: int = Field(default=50, ge=1, le=100)

    @field_validator(
        "email",
        mode="before",
    )
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip().lower()

        return value

    @field_validator(
        "last_seen_from",
        "last_seen_to",
        "last_login_from",
        "last_login_to",
        "created_from",
        "created_to",
        "updated_from",
        "updated_to",
    )
    @classmethod
    def validate_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Datetime must include a timezone")

        return value

    @model_validator(mode="after")
    def validate_date_ranges(self):
        ranges = (
            ("last_seen_from", "last_seen_to"),
            ("last_login_from", "last_login_to"),
            ("created_from", "created_to"),
            ("updated_from", "updated_to"),
        )

        for start_field, end_field in ranges:
            start = getattr(self, start_field)
            end = getattr(self, end_field)

            if start is not None and end is not None and start > end:
                raise ValueError(f"{start_field} cannot be later than {end_field}")

        return self


class UserRead(BaseModel):
    """Public user representation."""

    model_config = ConfigDict(from_attributes=True)

    public_id: UUID
    email: EmailStr
    full_name: str | None
    email_verified: bool
    role: UserRole
    status: UserStatus

    last_login_at: datetime | None
    last_seen_at: datetime | None

    created_at: datetime
    updated_at: datetime


class UserListResponse(BaseModel):
    """Paginated list of users."""

    users: list[UserRead]
    total: int = Field(ge=0)

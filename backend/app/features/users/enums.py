from enum import StrEnum


class UserRole(StrEnum):
    """Available user roles."""

    USER = "user"
    ADMIN = "admin"


class UserStatus(StrEnum):
    """Available user account statuses."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    BANNED = "banned"

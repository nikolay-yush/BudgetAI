from app.core.exceptions import AppError


class UserNotFoundError(AppError):
    """Raised when a user does not exist."""

    status_code = 404
    code = "user_not_found"
    message = "User not found"


class EmailAlreadyExistsError(AppError):
    """Raised when a user with this email already exists."""

    status_code = 409
    code = "email_already_exists"
    message = "User with this email already exists"


class UserBannedError(AppError):
    """Raised when a banned user attempts an operation."""

    status_code = 403
    code = "user_banned"
    message = "User is banned"


class InvalidUserStatusError(AppError):
    status_code = 400
    code = "invalid_user_status"
    message = "Invalid user status operation"

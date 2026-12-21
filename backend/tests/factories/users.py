from typing import Any

from app.features.users.enums import UserRole, UserStatus
from app.features.users.models import User
from app.features.users.repositories import UsersRepository


async def create_test_user(
    repository: UsersRepository,
    **overrides: Any,
) -> User:
    """Create a user with default test data."""

    data = {
        "email": "test@example.com",
        "hashed_password": "hashed_test_password",
        "full_name": "Test User",
        "email_verified": False,
        "role": UserRole.USER,
        "status": UserStatus.ACTIVE,
    }

    data.update(overrides)

    return await repository.create_user(data)
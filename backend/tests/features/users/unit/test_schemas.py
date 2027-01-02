from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.features.users.enums import UserRole, UserStatus
from app.features.users.schemas import (
    UserCreateData,
    UserListResponse,
    UserRead,
    UserUpdateData,
    UsersFilters,
)


class TestUserCreateData:
    def test_create_user(self):
        data = UserCreateData(
            email="Test@Example.com",
            hashed_password="a" * 20,
            full_name="John Doe",
        )

        assert data.email == "test@example.com"
        assert data.hashed_password == "a" * 20
        assert data.full_name == "John Doe"

    def test_normalize_email(self):
        data = UserCreateData(
            email="  TEST@EXAMPLE.COM  ",
            hashed_password="a" * 20,
        )

        assert data.email == "test@example.com"

    @pytest.mark.parametrize(
        "password",
        ["", "short"],
    )
    def test_invalid_password(self, password):
        with pytest.raises(ValidationError):
            UserCreateData(
                email="test@example.com",
                hashed_password=password,
            )

    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreateData(
                email="invalid-email",
                hashed_password="a" * 20,
            )

    def test_extra_field_forbidden(self):
        with pytest.raises(ValidationError):
            UserCreateData(
                email="test@example.com",
                hashed_password="a" * 20,
                is_admin=True,
            )


class TestUserUpdateData:
    def test_update_full_name(self):
        data = UserUpdateData(full_name="John Doe")

        assert data.full_name == "John Doe"

    def test_update_full_name_to_none(self):
        data = UserUpdateData(full_name=None)

        assert data.full_name is None

    def test_empty_update_forbidden(self):
        with pytest.raises(ValidationError):
            UserUpdateData()

    @pytest.mark.parametrize("full_name", ["", "   "])
    def test_empty_full_name_forbidden(self, full_name):
        with pytest.raises(ValidationError):
            UserUpdateData(full_name=full_name)

    def test_control_characters_forbidden(self):
        with pytest.raises(ValidationError):
            UserUpdateData(full_name="John\nDoe")

    def test_extra_field_forbidden(self):
        with pytest.raises(ValidationError):
            UserUpdateData(full_name="John", email="test@example.com")


class TestUsersFilters:
    def test_default_values(self):
        filters = UsersFilters()

        assert filters.skip == 0
        assert filters.limit == 50
        assert filters.email is None
        assert filters.full_name is None

    def test_normalize_email(self):
        filters = UsersFilters(email="  TEST@EXAMPLE.COM  ")

        assert filters.email == "test@example.com"

    def test_filter_values(self):
        role = next(iter(UserRole))
        status = next(iter(UserStatus))

        filters = UsersFilters(
            email="test@example.com",
            full_name="John",
            role=role,
            status=status,
            email_verified=True,
            skip=10,
            limit=20,
        )

        assert filters.role == role
        assert filters.status == status
        assert filters.email_verified is True
        assert filters.skip == 10
        assert filters.limit == 20

    @pytest.mark.parametrize(
        ("skip", "limit"),
        [
            (-1, 10),
            (0, 0),
            (0, 101),
            (1_000_001, 10),
        ],
    )
    def test_invalid_pagination(self, skip, limit):
        with pytest.raises(ValidationError):
            UsersFilters(skip=skip, limit=limit)

    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UsersFilters(email="invalid-email")

    def test_invalid_role(self):
        with pytest.raises(ValidationError):
            UsersFilters(role="invalid-role")

    def test_invalid_status(self):
        with pytest.raises(ValidationError):
            UsersFilters(status="invalid-status")

    def test_datetime_without_timezone(self):
        with pytest.raises(ValidationError):
            UsersFilters(
                created_from=datetime(2026, 1, 1),
            )

    def test_datetime_with_timezone(self):
        filters = UsersFilters(
            created_from=datetime(2026, 1, 1, tzinfo=UTC),
        )

        assert filters.created_from is not None
        assert filters.created_from.tzinfo is not None

    def test_invalid_date_range(self):
        with pytest.raises(ValidationError):
            UsersFilters(
                created_from=datetime(2026, 2, 1, tzinfo=UTC),
                created_to=datetime(2026, 1, 1, tzinfo=UTC),
            )

    def test_valid_date_range(self):
        filters = UsersFilters(
            created_from=datetime(2026, 1, 1, tzinfo=UTC),
            created_to=datetime(2026, 2, 1, tzinfo=UTC),
        )

        assert filters.created_from < filters.created_to

    def test_extra_field_forbidden(self):
        with pytest.raises(ValidationError):
            UsersFilters(unknown_filter="value")

    def test_email_none(self):
        filters = UsersFilters(email=None)

        assert filters.email is None


class TestUserRead:
    def test_read_from_attributes(self):
        user = SimpleNamespace(
            public_id=uuid4(),
            email="test@example.com",
            full_name="John Doe",
            email_verified=False,
            role=next(iter(UserRole)),
            status=next(iter(UserStatus)),
            last_login_at=None,
            last_seen_at=None,
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
            updated_at=datetime(2026, 1, 1, tzinfo=UTC),
        )

        data = UserRead.model_validate(user)

        assert data.public_id == user.public_id
        assert data.email == user.email
        assert data.full_name == user.full_name
        assert data.role == user.role
        assert data.status == user.status
        assert data.last_login_at is None


class TestUserListResponse:
    def test_user_list_response(self):
        response = UserListResponse(users=[], total=0)

        assert response.users == []
        assert response.total == 0

    def test_negative_total_forbidden(self):
        with pytest.raises(ValidationError):
            UserListResponse(users=[], total=-1)
import uuid
from datetime import datetime

from sqlalchemy import (
    UUID,
    CheckConstraint,
    DateTime,
    Index,
    String,
    func,
    text,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres.base import Base
from app.features.users.enums import UserRole, UserStatus


class User(Base):
    """Model representing a user in the system."""

    __tablename__ = "users"

    __mapper_args__ = {"eager_defaults": True}

    __table_args__ = (
        Index(
            "uq_users_email_lower",
            text("lower(email)"),
            unique=True,
        ),
        Index("ix_users_created_at_id", "created_at", "id"),
        Index(
            "ix_users_full_name_trgm",
            "full_name",
            postgresql_using="gin",
            postgresql_ops={"full_name": "gin_trgm_ops"},
        ),
        Index(
            "uq_users_recovery_email_lower",
            text("lower(recovery_email)"),
            unique=True,
            postgresql_where=text("recovery_email IS NOT NULL"),
        ),
        CheckConstraint(
            "recovery_email IS NOT NULL OR recovery_email_verified = false",
            name="ck_users_recovery_email_verified",
        ),
    )

    # Primary keys.
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )
    public_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        nullable=False,
    )

    # Account information.
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    full_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )
    avatar_key: Mapped[str | None] = mapped_column(
        String(512),
        nullable=True,
    )

    # Account verification and permissions.
    email_verified: Mapped[bool] = mapped_column(
        default=False,
        server_default="false",
        nullable=False,
    )
    recovery_email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    recovery_email_verified: Mapped[bool] = mapped_column(
        default=False,
        server_default="false",
        nullable=False,
    )
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(
            UserRole,
            name="user_role_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        default=UserRole.USER,
        server_default=UserRole.USER.value,
        nullable=False,
    )

    # Account status.
    status: Mapped[UserStatus] = mapped_column(
        SQLEnum(
            UserStatus,
            name="user_status_enum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        default=UserStatus.ACTIVE,
        server_default=UserStatus.ACTIVE.value,
        nullable=False,
    )
    ban_reason: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # User activity.
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_seen_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Timestamps.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

from app.features.notifications.tasks import (
    send_password_reset_email_task,
    send_verification_email_task,
)


class NotificationsService:
    """Service responsible for scheduling notifications."""

    async def send_verification_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        """Schedule email verification notification."""

        await send_verification_email_task.kiq(
            recipient,
            context,
        )

    async def send_password_reset_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        """Schedule password reset notification."""

        await send_password_reset_email_task.kiq(
            recipient,
            context,
        )
from app.core.email.client import MailClient
from app.core.email.services import MailService
from app.core.settings import settings
from app.core.tasks.broker import broker

mail_client = MailClient(settings.gmail)
mail_service = MailService(mail_client)


@broker.task
async def send_verification_email_task(
    recipient: str,
    context: dict[str, object],
) -> None:
    """Send email verification message."""

    await mail_service.send_verification_email(
        recipient=recipient,
        context=context,
    )


@broker.task
async def send_password_reset_email_task(
    recipient: str,
    context: dict[str, object],
) -> None:
    """Send password reset message."""

    await mail_service.send_password_reset_email(
        recipient=recipient,
        context=context,
    )
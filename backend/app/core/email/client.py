from email.message import EmailMessage

import aiosmtplib
from aiosmtplib.errors import SMTPException

from app.core.email.exceptions import MailDeliveryError
from app.core.settings import GmailSettings


class MailClient:
    """Asynchronous SMTP client."""

    def __init__(self, settings: GmailSettings) -> None:
        self._settings = settings

    async def __aenter__(self) -> "MailClient":
        """Initialize the mail client."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        """Release client resources."""

    async def send(self, message: EmailMessage) -> None:
        """Send an email message through SMTP."""
        try:
            await aiosmtplib.send(
                message,
                hostname=self._settings.SERVER,
                port=self._settings.PORT,
                username=self._settings.USERNAME,
                password=self._settings.PASSWORD.get_secret_value(),
                start_tls=self._settings.STARTTLS,
                use_tls=self._settings.SSL_TLS,
                timeout=20,
            )
        except (SMTPException, OSError, TimeoutError) as exc:
            raise MailDeliveryError(
                "Failed to send email through SMTP."
            ) from exc
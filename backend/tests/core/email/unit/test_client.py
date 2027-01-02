from email.message import EmailMessage
from unittest.mock import AsyncMock, patch

import pytest
from aiosmtplib.errors import SMTPException

from app.core.email.client import MailClient
from app.core.email.exceptions import MailDeliveryError
from app.core.settings import settings


@pytest.mark.asyncio
async def test_send_raises_mail_delivery_error() -> None:
    client = MailClient(settings.gmail)

    message = EmailMessage()
    message["From"] = settings.gmail.FROM
    message["To"] = "user@example.com"
    message["Subject"] = "Test email"
    message.set_content("Test")

    smtp_error = SMTPException("SMTP connection failed")

    with patch(
        "app.core.email.client.aiosmtplib.send",
        new_callable=AsyncMock,
        side_effect=smtp_error,
    ) as smtp_send:
        with pytest.raises(MailDeliveryError) as exc_info:
            await client.send(message)

    smtp_send.assert_awaited_once()
    assert exc_info.value.__cause__ is smtp_error
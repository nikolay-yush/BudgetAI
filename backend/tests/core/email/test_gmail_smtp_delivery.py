import os
from email.message import EmailMessage

import pytest

from app.core.email.client import MailClient
from app.core.settings import settings


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("MAIL_INTEGRATION_TO"),
    reason="MAIL_INTEGRATION_TO is not configured",
)
async def test_gmail_smtp_delivery() -> None:
    recipient = os.environ["MAIL_INTEGRATION_TO"]

    message = EmailMessage()
    message["From"] = (
        f"{settings.gmail.FROM_NAME} <{settings.gmail.FROM}>"
    )
    message["To"] = recipient
    message["Subject"] = "BudgetAI SMTP Integration Test"
    message.set_content(
        "This email confirms that BudgetAI SMTP integration works."
    )

    client = MailClient(settings.gmail)

    await client.send(message)
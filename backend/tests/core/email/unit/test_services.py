from email.message import EmailMessage
from unittest.mock import AsyncMock

import pytest

from app.core.email.client import MailClient
from app.core.email.services import MailService


@pytest.fixture
def mail_client() -> MailClient:
    client = AsyncMock(spec=MailClient)
    return client


@pytest.fixture
def mail_service(mail_client: MailClient) -> MailService:
    return MailService(mail_client)


@pytest.mark.asyncio
async def test_send_verification_email(
    mail_service: MailService,
    mail_client: MailClient,
) -> None:
    await mail_service.send_verification_email(
        recipient="user@example.com",
        context={
            "code": "123456",
            "expires_in": 10,
        },
    )

    mail_client.send.assert_awaited_once()

    message = mail_client.send.await_args.args[0]

    assert isinstance(message, EmailMessage)
    assert message["To"] == "user@example.com"
    assert message["Subject"] == "Verify your BudgetAI email"

    html = message.get_body(preferencelist=("html",))
    assert html is not None

    html_content = html.get_content()

    assert "123456" in html_content
    assert "10" in html_content

@pytest.mark.asyncio
async def test_send_password_reset_email(
    mail_service: MailService,
    mail_client: MailClient,
) -> None:
    await mail_service.send_password_reset_email(
        recipient="user@example.com",
        context={
            "code": "654321",
            "expires_in": 10,
        },
    )

    mail_client.send.assert_awaited_once()

    message = mail_client.send.await_args.args[0]

    assert isinstance(message, EmailMessage)
    assert message["To"] == "user@example.com"
    assert message["Subject"] == "Reset your BudgetAI password"

    html = message.get_body(preferencelist=("html",))
    assert html is not None

    html_content = html.get_content()

    assert "654321" in html_content
    assert "10" in html_content
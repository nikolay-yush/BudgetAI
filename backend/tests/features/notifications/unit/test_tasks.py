from unittest.mock import AsyncMock, patch

import pytest

from app.features.notifications import tasks


@pytest.mark.asyncio
async def test_send_verification_email_task() -> None:
    recipient = "test@example.com"
    context = {"code": "123456"}

    with patch.object(
        tasks.mail_service,
        "send_verification_email",
        new_callable=AsyncMock,
    ) as mock_send:
        await tasks.send_verification_email_task(
            recipient=recipient,
            context=context,
        )

    mock_send.assert_awaited_once_with(
        recipient=recipient,
        context=context,
    )


@pytest.mark.asyncio
async def test_send_password_reset_email_task() -> None:
    recipient = "test@example.com"
    context = {"code": "654321"}

    with patch.object(
        tasks.mail_service,
        "send_password_reset_email",
        new_callable=AsyncMock,
    ) as mock_send:
        await tasks.send_password_reset_email_task(
            recipient=recipient,
            context=context,
        )

    mock_send.assert_awaited_once_with(
        recipient=recipient,
        context=context,
    )


@pytest.mark.asyncio
async def test_verification_email_task_propagates_error() -> None:
    with patch.object(
        tasks.mail_service,
        "send_verification_email",
        new_callable=AsyncMock,
    ) as mock_send:
        mock_send.side_effect = RuntimeError("SMTP unavailable")

        with pytest.raises(RuntimeError, match="SMTP unavailable"):
            await tasks.send_verification_email_task(
                recipient="test@example.com",
                context={"code": "123456"},
            )


@pytest.mark.asyncio
async def test_password_reset_email_task_propagates_error() -> None:
    with patch.object(
        tasks.mail_service,
        "send_password_reset_email",
        new_callable=AsyncMock,
    ) as mock_send:
        mock_send.side_effect = RuntimeError("SMTP unavailable")

        with pytest.raises(RuntimeError, match="SMTP unavailable"):
            await tasks.send_password_reset_email_task(
                recipient="test@example.com",
                context={"code": "654321"},
            )
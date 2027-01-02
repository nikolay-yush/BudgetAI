from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from app.features.notifications.services import NotificationsService


@pytest.fixture
def notifications_service() -> NotificationsService:
    return NotificationsService()


@pytest.mark.asyncio
async def test_send_verification_email(
    notifications_service: NotificationsService,
) -> None:
    recipient = "test@example.com"
    context = {"code": "123456"}

    with patch(
        "app.features.notifications.services.send_verification_email_task.kiq",
        new_callable=AsyncMock,
    ) as mock_task:
        await notifications_service.send_verification_email(
            recipient=recipient,
            context=context,
        )

    mock_task.assert_awaited_once_with(recipient, context)


@pytest.mark.asyncio
async def test_send_password_reset_email(
    notifications_service: NotificationsService,
) -> None:
    recipient = "test@example.com"
    context = {"code": "654321"}

    with patch(
        "app.features.notifications.services.send_password_reset_email_task.kiq",
        new_callable=AsyncMock,
    ) as mock_task:
        await notifications_service.send_password_reset_email(
            recipient=recipient,
            context=context,
        )

    mock_task.assert_awaited_once_with(recipient, context)


@pytest.mark.asyncio
async def test_send_verification_email_propagates_error(
    notifications_service: NotificationsService,
) -> None:
    with patch(
        "app.features.notifications.services.send_verification_email_task.kiq",
        new_callable=AsyncMock,
    ) as mock_task:
        mock_task.side_effect = RuntimeError("Redis unavailable")

        with pytest.raises(RuntimeError, match="Redis unavailable"):
            await notifications_service.send_verification_email(
                recipient="test@example.com",
                context={"code": "123456"},
            )
@pytest.mark.asyncio
async def test_send_password_reset_email_propagates_error(
    notifications_service: NotificationsService,
) -> None:
    with patch(
        "app.features.notifications.services.send_password_reset_email_task",
        SimpleNamespace(kiq=AsyncMock(side_effect=RuntimeError("Redis unavailable"))),
    ) as mock_task:
        with pytest.raises(RuntimeError, match="Redis unavailable"):
            await notifications_service.send_password_reset_email(
                recipient="test@example.com",
                context={"code": "654321"},
            )

    mock_task.kiq.assert_awaited_once_with(
        "test@example.com",
        {"code": "654321"},
    )
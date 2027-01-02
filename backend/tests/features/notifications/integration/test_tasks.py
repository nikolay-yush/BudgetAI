async def test_send_verification_email_through_worker(
    taskiq_worker,
) -> None:
    from app.features.notifications.tasks import (
        send_verification_email_task,
    )

    task = await send_verification_email_task.kiq(
        recipient="test@example.com",
        context={"code": "123456"},
    )

    result = await task.wait_result(timeout=15)

    assert result.is_err is False
    assert result.return_value is None


async def test_send_password_reset_email_through_worker(
    taskiq_worker,
) -> None:
    from app.features.notifications.tasks import (
        send_password_reset_email_task,
    )

    task = await send_password_reset_email_task.kiq(
        recipient="test@example.com",
        context={"code": "654321"},
    )

    result = await task.wait_result(timeout=15)

    assert result.is_err is False
    assert result.return_value is None
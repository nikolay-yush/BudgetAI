from app.features.notifications import tasks as notification_tasks


class FakeMailService:
    """Fake mail service for Taskiq integration tests."""

    async def send_verification_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        if recipient != "test@example.com":
            raise AssertionError(f"Unexpected recipient: {recipient}")

        if context != {"code": "123456"}:
            raise AssertionError(f"Unexpected context: {context}")

    async def send_password_reset_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        if recipient != "test@example.com":
            raise AssertionError(f"Unexpected recipient: {recipient}")

        if context != {"code": "654321"}:
            raise AssertionError(f"Unexpected context: {context}")


notification_tasks.mail_service = FakeMailService()
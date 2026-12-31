from email.message import EmailMessage
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.email.client import MailClient
from app.core.settings import settings

TEMPLATES_DIR = Path(__file__).parent / "templates"


class MailService:
    """Service responsible for composing and sending emails."""

    def __init__(self, client: MailClient) -> None:
        self._client = client
        self._templates = Environment(
            loader=FileSystemLoader(TEMPLATES_DIR),
            autoescape=select_autoescape(["html", "xml"]),
        )
    def _render_template(
        self,
        template_name: str,
        context: dict[str, object],
    ) -> str:
        template = self._templates.get_template(template_name)
        return template.render(**context)

    async def _send_html_email(
        self,
        recipient: str,
        subject: str,
        html: str,
    ) -> None:
        message = EmailMessage()
        message["From"] = (
            f"{settings.gmail.FROM_NAME} <{settings.gmail.FROM}>"
        )
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(
            "Please view this email in an HTML-compatible mail client."
        )
        message.add_alternative(html, subtype="html")

        await self._client.send(message)

    async def send_verification_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        html = self._render_template(
            "verification.html",
            context,
        )

        await self._send_html_email(
            recipient=recipient,
            subject="Verify your BudgetAI email",
            html=html,
        )
        
    async def send_password_reset_email(
        self,
        recipient: str,
        context: dict[str, object],
    ) -> None:
        html = self._render_template(
            "password_reset.html",
            context,
        )

        await self._send_html_email(
            recipient=recipient,
            subject="Reset your BudgetAI password",
            html=html,
        )
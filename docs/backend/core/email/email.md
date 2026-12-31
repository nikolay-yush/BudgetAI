# Email

## 🎯 Short overview

The Email module provides asynchronous email delivery for the application.

It separates email composition and template rendering from SMTP communication, allowing application services to send emails without handling SMTP details directly.

Currently, Gmail SMTP is used as the email provider.

## ⚙️ Technical overview

- **Data representation:**
  - `MailClient` — handles asynchronous SMTP communication through Gmail.
  - `MailService` — prepares email messages, renders HTML templates, and delegates delivery to `MailClient`.
  - `EmailMessage` — Python standard library structure used to represent email messages.
  - `Jinja2` — renders HTML email templates.
  - `GmailSettings` — stores SMTP configuration and credentials.
  - `app.state.mail_client` — stores the application-level mail client instance.
  - `templates/` — contains HTML email templates.

- **Processing flow:**
  1. `lifespan` initializes `MailClient` using `GmailSettings`.
  2. The client is stored in `app.state.mail_client`.
  3. FastAPI dependencies provide access to `MailClient` and `MailService`.
  4. Application services call the required `MailService` method.
  5. `MailService` selects the appropriate HTML template and renders it using Jinja2.
  6. An `EmailMessage` is created with sender, recipient, subject, plain-text fallback, and HTML content.
  7. `MailClient` sends the message using `aiosmtplib`.
  8. SMTP-related errors are wrapped in `MailDeliveryError`.

- **Result:**

  The application can send HTML emails asynchronously through a centralized service without exposing SMTP implementation details to business logic.

## 📝 Notes

- Gmail uses SMTP with STARTTLS on port `587`.
- Google App Password is used for SMTP authentication.
- Credentials are stored using Pydantic `SecretStr`.
- Passwords and verification codes must never be written to application logs.
- SMTP connections are created and closed by `aiosmtplib.send()`. No explicit client shutdown is required.
- Email templates use Jinja2 autoescaping for HTML.
- Each email type has its own service method and HTML template.
- Email delivery is currently performed directly, without a background task queue.
- Unit tests mock SMTP communication. A separate integration test verifies real Gmail delivery.

## 💡 Decisions

- [2026-12-31] 🔴 Separate email composition from SMTP communication.

  `MailService` handles email content and templates, while `MailClient` handles SMTP delivery. This separation keeps business logic independent of SMTP implementation details.

- [2026-12-31] 🟠 Use Gmail SMTP with `aiosmtplib`.

  Asynchronous SMTP delivery is used with Google's SMTP server and an App Password.

- [2026-12-31] 🟠 Use Jinja2 for HTML templates.

  Email content is stored in separate HTML files instead of being embedded directly in Python code.

- [2026-12-31] 🟠 Use FastAPI dependency injection.

  The mail client is initialized once during application startup and reused through `app.state`. Services access it through dependencies.

- [2026-12-31] 🟢 Keep email delivery synchronous within the application flow for now.

  Background processing with Taskiq and Redis is deferred until a later implementation stage.
# Notifications

## 🎯 Short overview

The Notifications module provides asynchronous notification delivery for application features.

Currently, it is responsible for sending email notifications without blocking the main application flow.

The module uses Taskiq for background execution and delegates email delivery to the existing MailService.

## ⚙️ Technical overview

- **Data representation:**
  - `service.py` — provides the public interface for other application features to schedule notifications.
  - `tasks.py` — contains registered background tasks responsible for notification delivery.
  - Taskiq Broker — transports tasks through Redis Streams.
  - MailService — renders email templates and handles email sending.
  - MailClient — performs SMTP communication.

  Notifications are not persisted in PostgreSQL at this stage. Task messages and execution results are handled by the background task infrastructure.

- **Processing flow:**

  1. An application feature calls the corresponding method of `NotificationsService`.
  2. `NotificationsService` schedules a background task through Taskiq using `.kiq()`.
  3. The task is published to Redis Streams.
  4. A separate Worker receives and executes the task.
  5. The task delegates email delivery to `MailService`.
  6. `MailService` renders the required email template and sends the message through `MailClient`.
  7. `MailClient` communicates with the SMTP server.

  **Current notification types:**

  - Email verification.
  - Password reset.

- **Result:**

  Application features can request email notifications without performing SMTP operations during the main request lifecycle.

## 📝 Notes

- Notifications are currently email-only.
- The module reuses the existing MailService and MailClient instead of implementing duplicate email delivery logic.
- Notification tasks must not depend on FastAPI request objects or request-scoped dependencies.
- Task handlers are executed by the independent Taskiq Worker.
- Notification history and in-app notifications are not implemented yet.
- Additional delivery channels can be introduced when required.

## 💡 Decisions

[2027-01-02] 🔴 Asynchronous notification delivery

Email notifications are processed by background workers instead of being sent directly during HTTP request processing.

[2027-01-02] 🔴 Reuse existing email infrastructure

The Notifications module delegates email rendering and delivery to MailService and MailClient. It does not duplicate SMTP functionality.

[2027-01-02] 🟠 No notification history in PostgreSQL

Notification history is deferred until there is a concrete need for persistent in-app notifications or delivery history.

[2027-01-02] 🟠 Feature-owned notification tasks

Notification-specific background tasks are registered inside the Notifications feature and loaded through the centralized task registry.
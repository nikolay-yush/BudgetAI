class MailError(Exception):
    """Base exception for mail-related errors."""


class MailDeliveryError(MailError):
    """Raised when an email cannot be delivered."""
class AppError(Exception):
    """Base exception for application errors."""

    status_code = 400
    code = "App_error"
    message = "Request failed"

    def __init__(self) -> None:
        super().__init__(self.message)

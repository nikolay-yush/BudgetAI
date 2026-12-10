import atexit
import logging
import sys
from logging.handlers import (
    QueueHandler,
    QueueListener,
    RotatingFileHandler,
)
from pathlib import Path
from queue import Queue

from app.core.settings import settings

LOG_FORMAT = (
    "%(asctime)s | "
    "%(levelname)-8s | "
    "PID:%(process)d | "
    "%(threadName)s | "
    "%(name)s | "
    "%(filename)s:%(lineno)d | "
    "%(message)s"
)

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


_listener: QueueListener | None = None
_queue_handler: QueueHandler | None = None
_output_handlers: list[logging.Handler] = []


def get_log_level() -> int:
    """Resolve logging level from configuration or environment."""

    if settings.logger.LEVEL:
        return getattr(logging, settings.logger.LEVEL)

    levels = {
        "dev": logging.DEBUG,
        "test": logging.WARNING,
        "prod": logging.INFO,
    }

    return levels[settings.env.ENV_STATE]


def shutdown_logging() -> None:
    """Stop the listener and release logging handlers."""

    global _listener, _queue_handler, _output_handlers

    app_logger = logging.getLogger("app")

    if _listener is not None:
        _listener.stop()
        _listener = None

    if _queue_handler is not None:
        app_logger.removeHandler(_queue_handler)
        _queue_handler.close()
        _queue_handler = None

    for handler in _output_handlers:
        handler.flush()
        handler.close()

    _output_handlers.clear()


def setup_logging() -> logging.Logger:
    """Configure application logging."""

    global _listener, _queue_handler, _output_handlers

    shutdown_logging()

    app_logger = logging.getLogger("app")

    level = get_log_level()
    env = settings.env.ENV_STATE

    app_logger.setLevel(level)
    app_logger.propagate = False

    # Preserve pytest logging handlers.
    if env == "test":
        return app_logger

    formatter = logging.Formatter(
        fmt=LOG_FORMAT,
        datefmt=DATE_FORMAT,
    )

    # Console output.
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    handlers: list[logging.Handler] = [console_handler]

    # Enable rotating file logging in development.
    if settings.logger.TO_FILE and env == "dev":
        log_dir = Path(settings.logger.LOG_DIR)
        log_dir.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(
            filename=log_dir / "app.log",
            maxBytes=settings.logger.MAX_BYTES,
            backupCount=settings.logger.BACKUP_COUNT,
            encoding="utf-8",
        )

        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)

        handlers.append(file_handler)

    # Queue-based logging.
    log_queue: Queue[logging.LogRecord] = Queue(-1)

    _queue_handler = QueueHandler(log_queue)
    app_logger.addHandler(_queue_handler)

    _listener = QueueListener(
        log_queue,
        *handlers,
        respect_handler_level=True,
    )

    _output_handlers = handlers

    _listener.start()

    return app_logger


atexit.register(shutdown_logging)

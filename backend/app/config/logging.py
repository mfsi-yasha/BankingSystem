"""Banking System — Logging Configuration."""

import logging
import sys


def setup_logging(log_level: str = "info", app_env: str = "development") -> None:
    """Configures global standard logging."""
    if app_env == "development":
        log_level = "debug"

    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(numeric_level)


def get_logger(name: str) -> logging.Logger:
    """Returns a standard logger instance."""
    return logging.getLogger(name)

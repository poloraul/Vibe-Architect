"""Logging configuration."""

import logging
import sys
from pathlib import Path

from rich.logging import RichHandler


def setup_logger(name: str = "vibe_architect", level: int = logging.INFO) -> logging.Logger:
    """Set up a logger with Rich handler."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = RichHandler(
            show_time=True,
            show_path=False,
            rich_tracebacks=True,
        )
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)

    return logger


def get_logger(name: str = "vibe_architect") -> logging.Logger:
    """Get or create a logger."""
    return logging.getLogger(name)


# Module-level logger
logger = setup_logger()

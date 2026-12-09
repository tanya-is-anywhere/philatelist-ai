"""Logging configuration for the PhilatelistAI application.

Sets up structured logging to both console and file, with configurable
log levels for different environments.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

from app.core.config import settings


def setup_logging(level: str = "INFO") -> None:
    """Configure application logging.

    Logs are output to:
    - Console (stdout) with a simple format
    - Rotating file log at ``backend/logs/app.log`` with a detailed format

    The log level can be set via the ``LOG_LEVEL`` environment variable
    or the ``level`` parameter.
    """
    # Determine log level
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Create logger
    logger = logging.getLogger("philatelistai")
    logger.setLevel(log_level)

    # Prevent propagation to root logger to avoid duplicate logs
    logger.propagate = False

    # Clear any existing handlers
    logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # File handler (rotating)
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_dir / "app.log", maxBytes=10_000_000, backupCount=5
    )
    file_handler.setLevel(log_level)
    file_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)

    # Log startup message
    logger.info("Logging configured - level: %s", level.upper())
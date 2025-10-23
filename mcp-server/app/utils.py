"""Utility functions for MCP Server."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

from app.config import LOG_LEVEL, LOG_FILE


def setup_logging():
    """Configure logging for the application."""
    # Create logs directory if it doesn't exist
    log_path = Path(LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    # Remove existing handlers
    logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler with rotation
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=7  # Keep 7 days of logs
    )
    file_handler.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Reduce noise from some libraries
    logging.getLogger('googleapiclient').setLevel(logging.WARNING)
    logging.getLogger('google').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)

    logger.info("Logging configured successfully")


def sanitize_email(email: str) -> str:
    """Sanitize email address for logging.

    Args:
        email: Email address

    Returns:
        Sanitized email (e.g., j***@example.com)
    """
    if not email or '@' not in email:
        return email

    parts = email.split('@')
    if len(parts[0]) > 2:
        sanitized_local = parts[0][0] + '***' + parts[0][-1]
    else:
        sanitized_local = parts[0][0] + '***'

    return f"{sanitized_local}@{parts[1]}"

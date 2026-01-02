"""Centralized logging utilities for CC-assistant.

This module configures a file-based logger that forces timestamps to
Asia/Shanghai (UTC+8) and exposes lightweight helper functions for
consistent logging across modules.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

LOG_FILE = Path("/var/log/claude-automation.log")
LOG_FORMAT = "[%(levelname)s] [%(asctime)s] %(message)s"
LOG_TIMEZONE = ZoneInfo("Asia/Shanghai")


class SGTimeFormatter(logging.Formatter):
    """Formatter that renders timestamps in Asia/Shanghai timezone."""

    def __init__(self, fmt: str = LOG_FORMAT) -> None:
        super().__init__(fmt=fmt)

    def formatTime(self, record: logging.LogRecord, datefmt: Optional[str] = None) -> str:
        dt = datetime.fromtimestamp(record.created, tz=LOG_TIMEZONE)
        if datefmt:
            return dt.strftime(datefmt)
        return dt.strftime("%Y-%m-%d %H:%M:%S")


def _ensure_log_file(log_file: Path) -> None:
    """Create the log file with secure permissions if it does not exist."""
    if not log_file.exists():
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, "a", encoding="utf-8"):
            os.chmod(log_file, 0o600)
    else:
        os.chmod(log_file, 0o600)


def setup_logging(log_file: Path = LOG_FILE) -> logging.Logger:
    """Configure the shared logger.

    Args:
        log_file: Destination for log entries.

    Returns:
        Configured logger instance.
    """
    _ensure_log_file(log_file)
    logger = logging.getLogger("claude_automation")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)

    handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    handler.setFormatter(SGTimeFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def _get_logger() -> logging.Logger:
    logger = logging.getLogger("claude_automation")
    if not logger.handlers:
        setup_logging()
    return logger


def log_info(message: str) -> None:
    """Log an info-level message."""
    _get_logger().info(message)


def log_warn(message: str) -> None:
    """Log a warning-level message."""
    _get_logger().warning(message)


def log_error(message: str) -> None:
    """Log an error-level message."""
    _get_logger().error(message)

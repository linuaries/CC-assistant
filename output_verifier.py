"""Activation output verification utilities."""

from __future__ import annotations

import re
from typing import Tuple

from logger import log_info, log_warn

RATE_LIMIT_PATTERN = re.compile(r"You've hit your limit resets", re.IGNORECASE)


def verify_activation(stdout: str | None, stderr: str | None) -> tuple[bool, bool, str]:
    """Determine activation success based on CLI output.

    Args:
        stdout: Standard output from the CLI.
        stderr: Standard error from the CLI.

    Returns:
        Tuple of (is_rate_limited, is_success, matched_text).
    """
    combined_output = f"{stdout or ''}\n{stderr or ''}"
    combined_stripped = combined_output.strip()

    if not combined_stripped:
        log_warn("Activation produced no output; treating as success")
        return False, True, ""

    match = RATE_LIMIT_PATTERN.search(combined_output)
    if match:
        log_info("Rate limit detected in activation output")
        return True, False, match.group(0)

    log_info("Activation output verified as successful")
    return False, True, ""

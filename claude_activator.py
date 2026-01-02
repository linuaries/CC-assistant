"""Invoke the Claude Code CLI in a safe, logged manner."""

from __future__ import annotations

import subprocess
from typing import Tuple

from logger import log_error, log_info


def activate_claude() -> tuple[int, str, str]:
    """Run ``claude -p hi`` with safe defaults.

    Returns:
        Tuple of (exit_code, stdout, stderr).
    """
    command = ["claude", "-p", "hi"]
    log_info("Activating Claude Code via CLI")
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        log_info(f"Claude CLI exited with code {result.returncode}")
        return result.returncode, result.stdout, result.stderr
    except FileNotFoundError:
        message = "Claude CLI not found in PATH"
        log_error(message)
        return 127, "", message
    except subprocess.TimeoutExpired:
        message = "Activation timeout after 10s"
        log_error(message)
        return 124, "", message

"""Retry controller for Claude Code activation with fixed backoff."""

from __future__ import annotations

import time
from typing import Tuple

from claude_activator import activate_claude
from logger import log_info, log_warn
from output_verifier import verify_activation
from vpn_detector import check_vpn_connection


def execute_with_retry(
    schedule_slot: str, max_attempts: int = 5, backoff_minutes: int = 30
) -> tuple[bool, int]:
    """Execute activation attempts with retry and backoff.

    Args:
        schedule_slot: Slot identifier (e.g., "05:00").
        max_attempts: Maximum attempts when rate limited.
        backoff_minutes: Minutes to wait between retries.

    Returns:
        Tuple of (final_success, attempts_made) where:
            - final_success: True if activation succeeded, False otherwise
            - attempts_made: Number of retry attempts actually executed
              (0 if VPN disconnected, 1-5 otherwise)
    """
    attempts_made = 0

    while attempts_made < max_attempts:
        is_connected, detected_ip, service = check_vpn_connection()
        if not is_connected:
            ip_info = (
                f"detected IP {detected_ip} via {service}" if detected_ip else "no IP detected"
            )
            log_warn(f"VPN not connected; {ip_info}. Skipping activation.")
            return False, attempts_made

        attempts_made += 1
        log_info(f"Activation attempt {attempts_made}/{max_attempts} for {schedule_slot}")

        exit_code, stdout, stderr = activate_claude()
        is_rate_limited, is_success, matched_text = verify_activation(stdout, stderr)

        if is_success and exit_code == 0:
            log_info(f"Activation succeeded on attempt {attempts_made}")
            return True, attempts_made

        if is_rate_limited and attempts_made < max_attempts:
            log_warn(
                f"Rate limit hit - Retry {attempts_made}/{max_attempts} "
                f"in {backoff_minutes} minutes"
            )
            time.sleep(backoff_minutes * 60)
            continue

        log_warn(
            f"Activation failed on attempt {attempts_made} "
            f"(rate_limited={is_rate_limited}, exit_code={exit_code})"
        )
        return False, attempts_made

    return False, attempts_made

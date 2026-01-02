"""Main entry point for scheduled Claude Code activations."""

from __future__ import annotations

import re
import sys

from logger import log_error, log_info, setup_logging
from retry_controller import execute_with_retry

SLOT_PATTERN = re.compile(r"^[0-9]{2}:[0-9]{2}$")


def main(schedule_slot: str) -> None:
    """Run the activation workflow for the provided schedule slot."""
    if not SLOT_PATTERN.match(schedule_slot):
        setup_logging()
        log_error(f"Invalid schedule slot format: {schedule_slot}")
        sys.exit(2)

    setup_logging()
    log_info(f"CC-assistant starting for schedule {schedule_slot}")

    try:
        success, attempts = execute_with_retry(schedule_slot)
    except Exception as exc:  # pragma: no cover - defensive
        log_error(f"Unexpected error during activation: {exc}")
        sys.exit(2)

    if success:
        sys.exit(0)

    if attempts == 0:
        sys.exit(1)

    sys.exit(2)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        setup_logging()
        log_error("Schedule slot argument is required")
        sys.exit(2)
    main(sys.argv[1])

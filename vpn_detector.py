"""VPN connectivity detection with multi-service fallback."""

from __future__ import annotations

import re
from typing import Callable, Tuple

import requests

from logger import log_error, log_info, log_warn

TARGET_IP = "203.127.132.144"
REQUEST_TIMEOUT = 5

ServiceParser = Callable[[str], str | None]


def _parse_html_ip(html: str) -> str | None:
    """Extract an IPv4 address from HTML content."""
    match = re.search(r"IPv4[^0-9]*([0-9]{1,3}(?:\.[0-9]{1,3}){3})", html, re.IGNORECASE)
    return match.group(1) if match else None


def _parse_plain_ip(text: str) -> str | None:
    """Normalize plain text IP results."""
    ip = text.strip()
    return ip if ip else None


SERVICES: Tuple[Tuple[str, str, ServiceParser], ...] = (
    ("whatismyipaddress.com", "https://whatismyipaddress.com/", _parse_html_ip),
    ("api.ipify.org", "https://api.ipify.org?format=text", _parse_plain_ip),
    ("icanhazip.com", "https://icanhazip.com/", _parse_plain_ip),
)


def check_vpn_connection() -> tuple[bool, str, str]:
    """Check VPN connectivity against the Singapore office IP.

    Returns:
        Tuple of (is_connected, detected_ip, source_service).
    """
    for service_name, url, parser in SERVICES:
        log_info(f"Attempting VPN detection via {service_name}")
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.Timeout:
            log_warn(f"{service_name} request timed out after {REQUEST_TIMEOUT}s")
            continue
        except requests.RequestException as exc:
            log_warn(f"{service_name} request failed: {exc}")
            continue

        ip = parser(response.text)
        if not ip:
            log_warn(f"{service_name} response did not contain a valid IP")
            continue

        is_connected = ip == TARGET_IP
        log_info(
            f"{service_name} detected IP {ip} "
            f"({'connected' if is_connected else 'disconnected'})"
        )
        return is_connected, ip, service_name

    log_error("VPN detection failed across all services")
    return False, "", ""

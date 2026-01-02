import itertools

import pytest

from retry_controller import execute_with_retry


def test_retry_success_first_attempt(monkeypatch) -> None:
    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (0, "ok", ""))
    monkeypatch.setattr("retry_controller.verify_activation", lambda *_: (False, True, ""))

    success, attempts = execute_with_retry("05:00")
    assert success is True
    assert attempts == 1


def test_retry_success_second_attempt(monkeypatch, mock_sleep) -> None:
    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (0, "ok", ""))

    results = itertools.cycle([(True, False, "limit"), (False, True, "")])

    def fake_verify(*_):
        return next(results)

    monkeypatch.setattr("retry_controller.verify_activation", fake_verify)

    success, attempts = execute_with_retry("10:00")
    assert success is True
    assert attempts == 2
    assert mock_sleep == [1800]


def test_retry_fail_after_max_attempts(monkeypatch, mock_sleep) -> None:
    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (1, "", ""))
    monkeypatch.setattr("retry_controller.verify_activation", lambda *_: (True, False, "limit"))

    success, attempts = execute_with_retry("15:00")
    assert success is False
    assert attempts == 5
    assert mock_sleep == [1800, 1800, 1800, 1800]


def test_retry_vpn_disconnected(monkeypatch) -> None:
    monkeypatch.setattr("retry_controller.check_vpn_connection", lambda: (False, "", ""))

    activated = False

    def fake_activate():
        nonlocal activated
        activated = True
        return 0, "", ""

    monkeypatch.setattr("retry_controller.activate_claude", fake_activate)
    monkeypatch.setattr("retry_controller.verify_activation", lambda *_: (False, True, ""))

    success, attempts = execute_with_retry("05:00")
    assert success is False
    assert attempts == 0
    assert activated is False


def test_retry_vpn_disconnect_mid_retry(monkeypatch, mock_sleep) -> None:
    vpn_results = iter([(True, "203.127.132.144", "svc"), (False, "1.2.3.4", "svc")])

    def fake_vpn():
        return next(vpn_results)

    monkeypatch.setattr("retry_controller.check_vpn_connection", fake_vpn)
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (0, "ok", ""))
    monkeypatch.setattr("retry_controller.verify_activation", lambda *_: (True, False, "limit"))

    success, attempts = execute_with_retry("10:00")
    assert success is False
    assert attempts == 1
    assert mock_sleep == [1800]


def test_retry_exhaust_all_attempts_return_line_62(monkeypatch, mock_sleep) -> None:
    """Test that line 62 is executed after exhausting all 5 retry attempts."""
    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (1, "", ""))
    monkeypatch.setattr("retry_controller.verify_activation", lambda *_: (True, False, "limit"))

    success, attempts = execute_with_retry("15:00", max_attempts=5)
    assert success is False
    assert attempts == 5
    assert mock_sleep == [1800, 1800, 1800, 1800]
    # This test ensures line 62 (return False, attempts_made) is executed

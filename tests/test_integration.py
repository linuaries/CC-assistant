"""Integration tests for the complete activation workflow."""

import importlib.util
from pathlib import Path
from unittest.mock import MagicMock
import threading

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "claude-activate.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("claude_activate_module", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)  # type: ignore[arg-type]
    return module


def test_integration_happy_path(monkeypatch, tmp_path) -> None:
    """Test complete workflow: VPN check → activation → success."""
    module = _load_module()

    # Mock VPN connection check
    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "whatismyipaddress.com"),
    )

    # Mock Claude CLI activation
    monkeypatch.setattr(
        "retry_controller.activate_claude",
        lambda: (0, "Success response", ""),
    )

    # Mock output verification
    monkeypatch.setattr(
        "retry_controller.verify_activation",
        lambda *_: (False, True, ""),
    )

    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)
    monkeypatch.setattr(module, "log_error", lambda *_: None)

    # Test the main workflow with minimal mocking
    with pytest.raises(SystemExit) as exc:
        module.main("05:00")
    assert exc.value.code == 0


def test_integration_vpn_disconnected_skips_activation(monkeypatch, tmp_path) -> None:
    """Test that VPN disconnect prevents activation."""
    module = _load_module()
    activated = False

    def fake_activate():
        nonlocal activated
        activated = True
        return (0, "", "")

    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (False, "1.2.3.4", "whatismyipaddress.com"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", fake_activate)
    monkeypatch.setattr(
        "retry_controller.verify_activation",
        lambda *_: (False, True, ""),
    )

    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)

    with pytest.raises(SystemExit) as exc:
        module.main("10:00")
    assert exc.value.code == 1
    assert activated is False  # Activation should NOT be called


def test_rate_limit_scenario(monkeypatch, tmp_path) -> None:
    """Test rate limit scenario triggers retry logic."""
    module = _load_module()

    # First attempt hits rate limit, second succeeds
    attempt_results = [
        (1, "", "Rate limit"),  # First attempt: rate limited
        (0, "Success", ""),     # Second attempt: success
    ]
    attempt_index = [0]

    def fake_activate():
        idx = attempt_index[0]
        attempt_index[0] += 1
        return attempt_results[idx] if idx < len(attempt_results) else (0, "Success", "")

    def fake_verify(*_):
        return (True, False, "limit") if attempt_index[0] == 1 else (False, True, "")

    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", fake_activate)
    monkeypatch.setattr("retry_controller.verify_activation", fake_verify)
    monkeypatch.setattr("retry_controller.time.sleep", lambda _: None)  # Skip sleep

    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)

    # The actual main function will use default max_attempts=5
    # We just verify it succeeds after retries
    with pytest.raises(SystemExit) as exc:
        module.main("15:00")
    assert exc.value.code == 0


def test_activation_failures_return_exit_code_2(monkeypatch, tmp_path) -> None:
    """Test that activation failures return exit code 2."""
    module = _load_module()

    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", lambda: (2, "", "Error"))
    monkeypatch.setattr(
        "retry_controller.verify_activation",
        lambda *_: (False, False, ""),
    )

    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)

    with pytest.raises(SystemExit) as exc:
        module.main("05:00")
    assert exc.value.code == 2


def test_concurrent_activations_no_interference(monkeypatch, tmp_path) -> None:
    """Test that two schedule slots can run concurrently without interference."""
    module = _load_module()
    activation_log = []
    log_lock = threading.Lock()

    def fake_activate():
        thread_id = threading.get_ident()
        with log_lock:
            activation_log.append(f"activation-{thread_id}")
        return (0, "Success", "")

    monkeypatch.setattr(
        "retry_controller.check_vpn_connection",
        lambda: (True, "203.127.132.144", "svc"),
    )
    monkeypatch.setattr("retry_controller.activate_claude", fake_activate)
    monkeypatch.setattr(
        "retry_controller.verify_activation",
        lambda *_: (False, True, ""),
    )

    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)

    # Simulate concurrent activations
    results = []
    exceptions = []

    def run_slot(slot: str):
        try:
            module.main(slot)
            results.append((slot, 0))  # If no exception, success
        except SystemExit as e:
            results.append((slot, e.code))
        except Exception as e:
            exceptions.append(e)

    thread1 = threading.Thread(target=run_slot, args=("05:00",))
    thread2 = threading.Thread(target=run_slot, args=("10:00",))

    thread1.start()
    thread2.start()
    thread1.join()
    thread2.join()

    # Both should succeed independently
    assert len(exceptions) == 0, f"Exceptions occurred: {exceptions}"
    assert len(results) == 2
    assert all(exit_code == 0 for _, exit_code in results)
    assert len(activation_log) == 2  # Two separate activations

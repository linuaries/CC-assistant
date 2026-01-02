import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "claude-activate.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("claude_activate_module", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)  # type: ignore[arg-type]
    return module


def test_main_success(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)
    monkeypatch.setattr(module, "log_error", lambda *_: None)
    monkeypatch.setattr(module, "execute_with_retry", lambda _: (True, 1))

    with pytest.raises(SystemExit) as exc:
        module.main("05:00")
    assert exc.value.code == 0


def test_main_vpn_failure(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)
    monkeypatch.setattr(module, "log_error", lambda *_: None)
    monkeypatch.setattr(module, "execute_with_retry", lambda _: (False, 0))

    with pytest.raises(SystemExit) as exc:
        module.main("10:00")
    assert exc.value.code == 1


def test_main_activation_failure(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)
    monkeypatch.setattr(module, "log_error", lambda *_: None)
    monkeypatch.setattr(module, "execute_with_retry", lambda _: (False, 3))

    with pytest.raises(SystemExit) as exc:
        module.main("15:00")
    assert exc.value.code == 2


def test_main_invalid_schedule(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module, "setup_logging", lambda: None)
    monkeypatch.setattr(module, "log_info", lambda *_: None)
    monkeypatch.setattr(module, "log_error", lambda *_: None)
    monkeypatch.setattr(module, "execute_with_retry", lambda _: (True, 1))

    with pytest.raises(SystemExit) as exc:
        module.main("5:00")
    assert exc.value.code == 2

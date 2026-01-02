import types
from pathlib import Path
from typing import List, Tuple

import pytest
import requests
import subprocess

import logger


class MockResponse:
    def __init__(self, text: str, status_code: int = 200) -> None:
        self.text = text
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"Status code: {self.status_code}")


class MockRequests:
    def __init__(self) -> None:
        self.queue: List[Tuple[str, int, Exception | None]] = []
        self.calls: list[dict] = []

    def add_response(self, text: str, status_code: int = 200, exc: Exception | None = None) -> None:
        self.queue.append((text, status_code, exc))

    def get(self, url: str, timeout: int) -> MockResponse:
        self.calls.append({"url": url, "timeout": timeout})
        if not self.queue:
            raise AssertionError("No mock responses available")
        text, status_code, exc = self.queue.pop(0)
        if exc:
            raise exc
        return MockResponse(text, status_code=status_code)


class MockSubprocess:
    def __init__(self) -> None:
        self.queue: List[Tuple[int, str, str, Exception | None]] = []
        self.calls: list[dict] = []

    def add_result(
        self, returncode: int = 0, stdout: str = "", stderr: str = "", exc: Exception | None = None
    ) -> None:
        self.queue.append((returncode, stdout, stderr, exc))

    def run(self, *args, **kwargs):
        self.calls.append({"args": args, "kwargs": kwargs})
        if not self.queue:
            raise AssertionError("No mock subprocess results available")
        returncode, stdout, stderr, exc = self.queue.pop(0)
        if exc:
            raise exc
        return types.SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)


@pytest.fixture(autouse=True)
def configure_logging(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    log_path = tmp_path / "claude-automation.log"
    monkeypatch.setattr(logger, "LOG_FILE", log_path)
    logger.setup_logging(log_path)


@pytest.fixture
def mock_requests(monkeypatch: pytest.MonkeyPatch) -> MockRequests:
    mock = MockRequests()
    monkeypatch.setattr("vpn_detector.requests.get", mock.get)
    return mock


@pytest.fixture
def mock_subprocess(monkeypatch: pytest.MonkeyPatch) -> MockSubprocess:
    mock = MockSubprocess()
    monkeypatch.setattr("claude_activator.subprocess.run", mock.run)
    return mock


@pytest.fixture
def mock_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    sleeps: list[float] = []

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)

    monkeypatch.setattr("retry_controller.time.sleep", fake_sleep)
    return sleeps

import subprocess

from claude_activator import activate_claude


def test_activate_success(mock_subprocess) -> None:
    mock_subprocess.add_result(returncode=0, stdout="output", stderr="")
    code, stdout, stderr = activate_claude()
    assert code == 0
    assert stdout == "output"
    assert stderr == ""
    assert mock_subprocess.calls[0]["args"][0] == ["claude", "-p", "hi"]


def test_activate_file_not_found(mock_subprocess) -> None:
    mock_subprocess.add_result(exc=FileNotFoundError())
    code, stdout, stderr = activate_claude()
    assert code == 127
    assert stdout == ""
    assert "Claude CLI not found" in stderr


def test_activate_timeout(mock_subprocess) -> None:
    mock_subprocess.add_result(exc=subprocess.TimeoutExpired(["claude", "-p", "hi"], 10))
    code, stdout, stderr = activate_claude()
    assert code == 124
    assert stdout == ""
    assert "timeout" in stderr


def test_activate_nonzero_exit(mock_subprocess) -> None:
    mock_subprocess.add_result(returncode=1, stdout="bad", stderr="fail")
    code, stdout, stderr = activate_claude()
    assert code == 1
    assert stdout == "bad"
    assert stderr == "fail"

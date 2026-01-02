from output_verifier import verify_activation


def test_verify_rate_limited() -> None:
    is_rate_limited, is_success, matched = verify_activation(
        "You've hit your limit resets 2am (Asia/Shanghai)", ""
    )
    assert is_rate_limited is True
    assert is_success is False
    assert "limit resets" in matched


def test_verify_success() -> None:
    is_rate_limited, is_success, matched = verify_activation("Welcome back", "")
    assert is_rate_limited is False
    assert is_success is True
    assert matched == ""


def test_verify_empty_output() -> None:
    is_rate_limited, is_success, matched = verify_activation("", "")
    assert is_rate_limited is False
    assert is_success is True
    assert matched == ""


def test_verify_stderr_only() -> None:
    is_rate_limited, is_success, matched = verify_activation("", "error occurred")
    assert is_rate_limited is False
    assert is_success is True
    assert matched == ""

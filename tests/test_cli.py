import sys
from unittest.mock import Mock

from src.lab import cli


def test_cli_accepts_repeated_headers_without_printing_values(
    monkeypatch,
    capsys,
) -> None:
    result = {
        "url": "http://127.0.0.1:8000/protected",
        "method": "GET",
        "status": 200,
        "elapsed_ms": 1.0,
        "response_headers": {},
        "error_type": None,
        "error_message": None,
    }
    check_mock = Mock(return_value=result)
    monkeypatch.setattr(cli, "check", check_mock)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "lab",
            "http://127.0.0.1:8000/protected",
            "--header",
            "Authorization: Bearer do-not-print-token",
            "--header",
            "X-API-Key: do-not-print-key",
        ],
    )

    assert cli.main() == 0

    check_mock.assert_called_once_with(
        "http://127.0.0.1:8000/protected",
        "GET",
        None,
        10.0,
        headers={
            "Authorization": "Bearer do-not-print-token",
            "X-API-Key": "do-not-print-key",
        },
    )
    output = capsys.readouterr()
    assert "Authorization" in output.out
    assert "X-API-Key" in output.out
    assert "do-not-print-token" not in output.out
    assert "do-not-print-key" not in output.out
    assert "do-not-print-token" not in output.err
    assert "do-not-print-key" not in output.err
    assert "Response headers of interest:" not in output.out
    assert "Retry-After" not in output.out


def test_cli_shows_retry_after_and_hint_for_429(
    monkeypatch,
    capsys,
) -> None:
    result = {
        "url": "http://127.0.0.1:8000/limited",
        "method": "GET",
        "status": 429,
        "elapsed_ms": 1.0,
        "response_headers": {
            "Retry-After": "42",
            "RateLimit-Limit": "3",
            "RateLimit-Remaining": "0",
            "RateLimit-Reset": "1234567890",
            "X-RateLimit-Burst": "3",
            "Content-Type": "application/json",
        },
        "error_type": None,
        "error_message": None,
    }
    monkeypatch.setattr(cli, "check", Mock(return_value=result))
    monkeypatch.setattr(
        sys,
        "argv",
        ["lab", "http://127.0.0.1:8000/limited"],
    )

    assert cli.main() == 0

    output = capsys.readouterr().out
    assert "Response headers of interest:" in output
    assert "Retry-After: 42" in output
    assert "RateLimit-Limit: 3" in output
    assert "RateLimit-Remaining: 0" in output
    assert "RateLimit-Reset: 1234567890" in output
    assert "X-RateLimit-Burst: 3" in output
    assert "Content-Type" not in output
    assert (
        "Hint: Wait for the Retry-After period, then retry. "
        "Reduce request frequency or add backoff."
    ) in output


def test_cli_timeout_message_includes_configured_duration(
    monkeypatch,
    capsys,
) -> None:
    result = {
        "url": "http://127.0.0.1:8000/slow?seconds=5",
        "method": "GET",
        "status": None,
        "elapsed_ms": 2000.0,
        "response_headers": {},
        "error_type": "read_timeout",
        "error_message": "The server did not respond before the read timeout.",
    }
    monkeypatch.setattr(cli, "check", Mock(return_value=result))
    monkeypatch.setattr(
        sys,
        "argv",
        ["lab", "http://127.0.0.1:8000/slow?seconds=5", "--timeout", "2"],
    )

    assert cli.main() == 1

    output = capsys.readouterr()
    assert "Request timed out after 2 seconds." in output.err
    assert "Traceback" not in output.out
    assert "Traceback" not in output.err


def test_cli_prints_server_error_details_for_500(
    monkeypatch,
    capsys,
) -> None:
    result = {
        "url": "http://127.0.0.1:8000/error",
        "method": "GET",
        "status": 500,
        "elapsed_ms": 1.0,
        "response_headers": {},
        "error_type": None,
        "error_message": None,
    }
    monkeypatch.setattr(cli, "check", Mock(return_value=result))
    monkeypatch.setattr(sys, "argv", ["lab", "http://127.0.0.1:8000/error"])

    assert cli.main() == 0

    output = capsys.readouterr().out
    assert "Category: server-side error" in output
    assert "Meaning: Internal Server Error:" in output
    assert (
        "The provider may have encountered an unexpected server-side error." in output
    )


def test_cli_prints_retry_after_and_hint_for_503(
    monkeypatch,
    capsys,
) -> None:
    result = {
        "url": "http://127.0.0.1:8000/unavailable",
        "method": "GET",
        "status": 503,
        "elapsed_ms": 1.0,
        "response_headers": {"Retry-After": "30"},
        "error_type": None,
        "error_message": None,
    }
    monkeypatch.setattr(cli, "check", Mock(return_value=result))
    monkeypatch.setattr(sys, "argv", ["lab", "http://127.0.0.1:8000/unavailable"])

    assert cli.main() == 0

    output = capsys.readouterr().out
    assert "Category: server-side error" in output
    assert "Meaning: Service Unavailable:" in output
    assert "The provider may be overloaded or performing maintenance." in output
    assert "Retry-After: 30" in output
    assert "Hint: Wait for the Retry-After period, then retry." in output

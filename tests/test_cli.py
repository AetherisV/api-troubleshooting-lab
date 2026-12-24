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

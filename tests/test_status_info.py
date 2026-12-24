from unittest.mock import Mock, patch

import pytest
import requests

from src.lab.checker import check
from src.lab.status_info import (
    classify,
    get_likely_causes,
    get_status_info,
)


def test_get_status_info_for_known_code() -> None:
    assert get_status_info(200) == "OK: The request succeeded."


def test_get_status_info_for_not_found() -> None:
    assert get_status_info(404) == (
        "Not Found: The requested resource does not exist at this address."
    )


def test_get_status_info_for_unknown_code() -> None:
    assert get_status_info(999) == "Unknown HTTP status code."


@pytest.mark.parametrize(
    ("status_code", "category"),
    [
        (200, "success"),
        (302, "redirect"),
        (404, "client-side error (check your request)"),
        (503, "server-side error (provider's problem)"),
        (699, "unknown"),
    ],
)
def test_classify(status_code: int, category: str) -> None:
    assert classify(status_code) == category


def test_known_status_code_has_likely_causes() -> None:
    assert get_likely_causes(404)
    assert get_likely_causes(999) == ()


def test_authentication_status_explanations_are_plain_language() -> None:
    assert "I don't know who you are" in get_status_info(401)
    assert "I know who you are, but you're not allowed" in get_status_info(403)


def test_check_sends_post_json_and_returns_response_details() -> None:
    response = Mock(status_code=201, headers={})
    with patch("src.lab.checker.requests.request", return_value=response) as request:
        result = check(
            "https://api.test/items",
            method="post",
            json_body={"name": "lab"},
            timeout=2.0,
        )

    request.assert_called_once_with(
        "POST",
        "https://api.test/items",
        json={"name": "lab"},
        timeout=2.0,
        headers=None,
    )
    assert result["url"] == "https://api.test/items"
    assert result["method"] == "POST"
    assert result["status"] == 201
    assert result["elapsed_ms"] >= 0
    assert result["error_type"] is None
    assert result["error_message"] is None


def test_check_passes_headers_to_request() -> None:
    response = Mock(status_code=200, headers={})
    headers = {"Authorization": "Bearer reader-token", "X-API-Key": "fake-key"}
    with patch("src.lab.checker.requests.request", return_value=response) as request:
        check("https://api.test/protected", headers=headers)

    request.assert_called_once_with(
        "GET",
        "https://api.test/protected",
        json=None,
        timeout=10.0,
        headers=headers,
    )


def test_check_returns_response_headers() -> None:
    response = Mock(
        status_code=429,
        headers={
            "Retry-After": "10",
            "RateLimit-Limit": "3",
            "X-RateLimit-Remaining": "0",
            "Set-Cookie": "not-for-cli-output",
        },
    )
    with patch("src.lab.checker.requests.request", return_value=response):
        result = check("https://api.test/limited")

    assert result["response_headers"] == dict(response.headers)


def test_check_returns_connect_timeout_details() -> None:
    with patch(
        "src.lab.checker.requests.request",
        side_effect=requests.exceptions.ConnectTimeout("connect timed out"),
    ):
        result = check("https://api.test", timeout=0.1)

    assert result["status"] is None
    assert result["error_type"] == "connect_timeout"
    assert result["error_message"] == "Timed out while connecting to the server."
    assert result["elapsed_ms"] >= 0


@pytest.mark.parametrize(
    ("error", "expected_type"),
    [
        (
            requests.exceptions.ReadTimeout("read timed out"),
            "read_timeout",
        ),
        (
            requests.exceptions.SSLError("certificate verify failed"),
            "ssl_tls_error",
        ),
        (
            requests.exceptions.ConnectionError(
                "Failed to resolve host; getaddrinfo failed"
            ),
            "dns_failure",
        ),
        (
            requests.exceptions.ConnectionError("actively refused"),
            "connection_refused",
        ),
        (
            requests.exceptions.RequestException("request failed"),
            "request_error",
        ),
    ],
)
def test_check_categorizes_request_errors(
    error: requests.exceptions.RequestException,
    expected_type: str,
) -> None:
    with patch("src.lab.checker.requests.request", side_effect=error):
        result = check("https://api.test")

    assert result["status"] is None
    assert result["error_type"] == expected_type
    assert result["error_message"]

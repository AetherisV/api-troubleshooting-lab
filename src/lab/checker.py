"""Make an HTTP request and return its status or a categorized error."""

from time import perf_counter
from typing import TypeAlias, TypedDict

import requests

JSONValue: TypeAlias = (
    str | int | float | bool | None | list["JSONValue"] | dict[str, "JSONValue"]
)


class CheckResult(TypedDict):
    url: str
    method: str
    status: int | None
    elapsed_ms: float
    response_headers: dict[str, str]
    error_type: str | None
    error_message: str | None


def _failure(
    url: str,
    method: str,
    started_at: float,
    error_type: str,
    error_message: str,
) -> CheckResult:
    return {
        "url": url,
        "method": method,
        "status": None,
        "elapsed_ms": (perf_counter() - started_at) * 1000,
        "response_headers": {},
        "error_type": error_type,
        "error_message": error_message,
    }


def check(
    url: str,
    method: str = "GET",
    json_body: JSONValue = None,
    timeout: float | None = 10.0,
    headers: dict[str, str] | None = None,
) -> CheckResult:
    """Make a GET or POST request and report its result without raising request errors."""
    normalized_method = method.upper()
    started_at = perf_counter()

    if normalized_method not in {"GET", "POST"}:
        return _failure(
            url,
            normalized_method,
            started_at,
            "invalid_method",
            "Method must be GET or POST.",
        )

    try:
        response = requests.request(
            normalized_method,
            url,
            json=json_body,
            timeout=timeout,
            headers=headers,
        )
    except requests.exceptions.ConnectTimeout:
        return _failure(
            url,
            normalized_method,
            started_at,
            "connect_timeout",
            "Timed out while connecting to the server.",
        )
    except requests.exceptions.ReadTimeout:
        return _failure(
            url,
            normalized_method,
            started_at,
            "read_timeout",
            "The server did not respond before the read timeout.",
        )
    except requests.exceptions.SSLError:
        return _failure(
            url,
            normalized_method,
            started_at,
            "ssl_tls_error",
            "The secure connection failed during TLS/SSL negotiation or certificate validation.",
        )
    except requests.exceptions.ConnectionError as error:
        details = str(error).lower()
        if any(
            marker in details
            for marker in (
                "failed to resolve",
                "getaddrinfo",
                "name resolution",
                "name or service not known",
                "nodename nor servname",
                "no address associated with hostname",
            )
        ):
            error_type = "dns_failure"
            message = "DNS lookup failed; check the hostname and DNS configuration."
        elif any(
            marker in details
            for marker in (
                "connection refused",
                "actively refused",
                "errno 111",
                "errno 10061",
                "winerror 10061",
            )
        ):
            error_type = "connection_refused"
            message = "The server refused the connection; check that it accepts requests at this address."
        else:
            error_type = "connection_error"
            message = f"Could not connect to the server: {error}"
        return _failure(
            url,
            normalized_method,
            started_at,
            error_type,
            message,
        )
    except requests.exceptions.RequestException as error:
        return _failure(
            url,
            normalized_method,
            started_at,
            "request_error",
            f"The HTTP request failed: {error}",
        )

    return {
        "url": url,
        "method": normalized_method,
        "status": response.status_code,
        "elapsed_ms": (perf_counter() - started_at) * 1000,
        "response_headers": dict(response.headers),
        "error_type": None,
        "error_message": None,
    }

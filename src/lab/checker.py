"""Make a basic HTTP request and explain the response status."""

import requests

from .status_info import get_status_info


def check_url(url: str, timeout: float = 10.0) -> tuple[int, str]:
    """GET a URL and return its HTTP status code and a plain-language explanation.

    Network errors are left to the caller to handle.
    """
    response = requests.get(url, timeout=timeout)
    status_code = response.status_code
    return status_code, get_status_info(status_code)
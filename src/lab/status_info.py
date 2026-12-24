"""Plain-language explanations for common HTTP status codes."""

HTTP_STATUS_INFO: dict[int, str] = {
    200: "OK: The request succeeded.",
    201: "Created: The request succeeded and created a resource.",
    204: "No Content: The request succeeded, with no response body.",
    301: "Moved Permanently: The resource has a new permanent address.",
    302: "Found: The resource is temporarily available at another address.",
    400: "Bad Request: The server could not understand the request.",
    401: "Unauthorized: I don't know who you are; authentication is missing or invalid.",
    403: "Forbidden: I know who you are, but you're not allowed.",
    404: "Not Found: The requested resource does not exist at this address.",
    429: "Too Many Requests: The server is limiting the number of requests.",
    500: "Internal Server Error: The server encountered an unexpected problem.",
    502: "Bad Gateway: A server between you and the API received an invalid response.",
    503: "Service Unavailable: The server is temporarily unable to handle the request.",
}

HTTP_STATUS_CAUSES: dict[int, tuple[str, ...]] = {
    200: ("The API processed the request successfully.",),
    201: ("The API created a resource as requested.",),
    204: ("The API completed the request without returning a response body.",),
    301: ("The resource has moved to a new permanent URL.",),
    302: ("The resource is temporarily available at another URL.",),
    400: ("The URL, parameters, or JSON body may be malformed or incomplete.",),
    401: ("Credentials may be missing, invalid, or expired.",),
    403: (
        "The account may lack permission, or an access policy may block the request.",
    ),
    404: ("The URL path may be incorrect, or the requested resource may not exist.",),
    429: (
        "The API may have received too many requests or the account may have reached its quota.",
    ),
    500: ("The provider may have encountered an unexpected server-side error.",),
    502: ("A gateway or upstream service may have returned an invalid response.",),
    503: ("The provider may be overloaded or performing maintenance.",),
}


def classify(status_code: int) -> str:
    """Return a broad category for an HTTP status code."""
    if 200 <= status_code < 300:
        return "success"
    if 300 <= status_code < 400:
        return "redirect"
    if 400 <= status_code < 500:
        return "client-side error (check your request)"
    if 500 <= status_code < 600:
        return "server-side error"
    return "unknown"


def get_status_info(status_code: int) -> str:
    """Return a plain-language explanation, or a fallback for unknown codes."""
    return HTTP_STATUS_INFO.get(status_code, "Unknown HTTP status code.")


def get_likely_causes(status_code: int) -> tuple[str, ...]:
    """Return likely causes for a known status code."""
    return HTTP_STATUS_CAUSES.get(status_code, ())

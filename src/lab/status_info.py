"""Plain-language explanations for common HTTP status codes."""

HTTP_STATUS_INFO: dict[int, str] = {
    200: "OK: The request succeeded.",
    201: "Created: The request succeeded and created a resource.",
    204: "No Content: The request succeeded, with no response body.",
    301: "Moved Permanently: The resource has a new permanent address.",
    302: "Found: The resource is temporarily available at another address.",
    400: "Bad Request: The server could not understand the request.",
    401: "Unauthorized: Authentication is required or was not accepted.",
    403: "Forbidden: The server understood the request but refused it.",
    404: "Not Found: The requested resource does not exist at this address.",
    429: "Too Many Requests: The server is limiting the number of requests.",
    500: "Internal Server Error: The server encountered an unexpected problem.",
    502: "Bad Gateway: A server between you and the API received an invalid response.",
    503: "Service Unavailable: The server is temporarily unable to handle the request.",
}


def get_status_info(status_code: int) -> str:
    """Return a plain-language explanation, or a fallback for unknown codes."""
    return HTTP_STATUS_INFO.get(status_code, "Unknown HTTP status code.")
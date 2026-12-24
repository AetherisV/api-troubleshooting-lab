"""Command-line entry point for the API troubleshooting lab."""

import argparse
import json
import sys

from .checker import check
from .status_info import classify, get_likely_causes, get_status_info

_RATE_LIMIT_RESPONSE_HEADERS = {
    "retry-after",
    "ratelimit-limit",
    "ratelimit-remaining",
    "ratelimit-reset",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Check an API URL's HTTP status.")
    parser.add_argument("url", help="The API URL to check")
    parser.add_argument(
        "--method",
        choices=("GET", "POST"),
        default="GET",
        help="HTTP method to use (default: GET)",
    )
    parser.add_argument("--data", help="JSON request body")
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Request timeout in seconds (default: 10)",
    )
    parser.add_argument(
        "--header",
        action="append",
        default=[],
        metavar="NAME: VALUE",
        help="HTTP header to send; may be repeated",
    )
    args = parser.parse_args()

    try:
        json_body = json.loads(args.data) if args.data is not None else None
    except json.JSONDecodeError as error:
        parser.error(f"--data must be valid JSON: {error.msg}")

    headers: dict[str, str] = {}
    for header in args.header:
        name, separator, value = header.partition(":")
        name = name.strip()
        if not separator or not name:
            parser.error('Each --header must use the format "Name: value".')
        headers[name] = value.strip()

    if headers:
        print(f"Headers sent: {', '.join(headers)}")

    result = check(
        args.url,
        args.method,
        json_body,
        args.timeout,
        headers=headers or None,
    )
    if result["error_type"] is not None:
        print(f"Response time: {result['elapsed_ms']:.2f} ms")
        if result["error_type"] in {"connect_timeout", "read_timeout"}:
            print(
                f"Request timed out after {args.timeout:g} seconds.",
                file=sys.stderr,
            )
        else:
            print(
                f"Request failed ({result['error_type']}): {result['error_message']}",
                file=sys.stderr,
            )
        return 1

    status_code = result["status"]
    if status_code is None:
        print("Request failed: no HTTP status was returned.", file=sys.stderr)
        return 1

    print(f"HTTP status: {status_code}")
    print(f"Response time: {result['elapsed_ms']:.2f} ms")
    print(f"Category: {classify(status_code)}")
    print(f"Meaning: {get_status_info(status_code)}")
    print("Likely causes:")
    causes = get_likely_causes(status_code)
    if causes:
        for cause in causes:
            print(f"- {cause}")
    else:
        print("- No likely causes are listed for this status code.")
    response_headers = {
        name: value
        for name, value in result["response_headers"].items()
        if name.lower() in _RATE_LIMIT_RESPONSE_HEADERS
        or name.lower().startswith("x-ratelimit-")
    }
    if response_headers:
        print("Response headers of interest:")
        for name, value in response_headers.items():
            print(f"{name}: {value}")
    if status_code == 429:
        print(
            "Hint: Wait for the Retry-After period, then retry. "
            "Reduce request frequency or add backoff."
        )
    elif status_code == 503:
        print("Hint: Wait for the Retry-After period, then retry.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

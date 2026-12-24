"""Command-line entry point for the API troubleshooting lab."""

import argparse
import sys

import requests

from .checker import check_url


def main() -> int:
    parser = argparse.ArgumentParser(description="Check an API URL's HTTP status.")
    parser.add_argument("url", help="The API URL to check")
    args = parser.parse_args()

    try:
        status_code, explanation = check_url(args.url)
    except requests.RequestException as error:
        print(f"Request failed: {error}", file=sys.stderr)
        return 1

    print(f"HTTP status: {status_code}")
    print(explanation)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
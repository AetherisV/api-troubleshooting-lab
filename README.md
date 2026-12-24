# API Troubleshooting Lab

[![CI](https://github.com/AetherisV/api-troubleshooting-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AetherisV/api-troubleshooting-lab/actions/workflows/ci.yml)

A small command-line tool for checking an API URL, measuring response time, and
explaining HTTP status codes or request failures.

## Set up

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run

From the project folder, provide the URL you want to check. The default method
is GET:

```powershell
python -m src.lab.cli https://httpbin.org/status/404
```

Use `--method POST` and `--data` to send a JSON body:

```powershell
python -m src.lab.cli https://httpbin.org/status/404 --method POST --data '{"message":"hello"}'
```

Set a timeout in seconds to see how a slow response is reported:

```powershell
python -m src.lab.cli https://httpbin.org/delay/10 --timeout 2
```

Try a hostname reserved for invalid domains to see a DNS error:

```powershell
python -m src.lab.cli https://doesnotexist.invalid
```

The checker reports the status, elapsed time, category, meaning, and likely
causes when an HTTP response is received. On request failures, it reports the
error type and message and exits with a nonzero code.
When present, rate-limit response headers are displayed; a 429 also includes a
plain-language wait-and-backoff hint.
When available, rate-limit response headers are shown; a 429 also includes a
plain-language retry and backoff hint.

## Local authentication practice API

Install the requirements if you have not already:

```powershell
python -m pip install -r requirements.txt
```

Start the local API in one terminal:

```powershell
python -m uvicorn src.lab.demo_api:app --reload
```

In a second terminal, check the public endpoint:

```powershell
python -m src.lab.cli http://127.0.0.1:8000/public
```

The protected endpoints accept only fake practice tokens. Send a header with
`--header`; repeat the option to send more than one header. The CLI displays
header names only, never their values:

```powershell
python -m src.lab.cli http://127.0.0.1:8000/protected --header "Authorization: Bearer reader-token"
python -m src.lab.cli http://127.0.0.1:8000/admin --header "Authorization: Bearer reader-token"
python -m src.lab.cli http://127.0.0.1:8000/admin --header "Authorization: Bearer admin-token"
```

The reader token can access `/protected` but receives 403 from `/admin`; the
admin token can access both. The `/limited` endpoint allows three calls per
client in 60 seconds. Run the following command four times within that window
to observe a 429 response and its `Retry-After` header:

```powershell
python -m src.lab.cli http://127.0.0.1:8000/limited
```

The demo also includes these server-error and timeout routes:

| Route | Behavior |
| --- | --- |
| `/error` | Always returns 500 with a generic JSON message. |
| `/unavailable` | Returns 503 with `Retry-After: 30`. |
| `/slow?seconds=5` | Waits the requested time (default 3 seconds, maximum 10), then returns 200. Add `--timeout 2` to try a client timeout. |

## Test

Run the tests from the project folder:

```powershell
python -m pytest
```

## Case studies

- [Case Study 001: Understanding 401 vs. 403](docs/case-studies/001-401-vs-403.md)
- [Case Study 002: Troubleshooting 429 Rate Limits](docs/case-studies/002-429-rate-limiting.md)
- [Case Study 003: Understanding 5xx Errors and Timeouts](docs/case-studies/003-5xx-and-timeouts.md)

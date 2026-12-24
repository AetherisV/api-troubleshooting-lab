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

## Test

Run the tests from the project folder:

```powershell
python -m pytest
```

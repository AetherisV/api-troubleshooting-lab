# API Troubleshooting Lab

API Troubleshooting Lab is a hands-on project with a CLI status checker, a
local FastAPI practice API, and written support case studies. It demonstrates
HTTP status interpretation, authentication, rate limiting, 5xx and timeout
diagnosis, clear customer communication, testing, and CI.

[![CI](https://github.com/AetherisV/api-troubleshooting-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AetherisV/api-troubleshooting-lab/actions/workflows/ci.yml)

## Quick start

From the project folder in Windows PowerShell, create and activate a virtual
environment, then install the project requirements:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the demo API in a separate process. Resolving the virtual-environment
Python path first makes this work when the project folder contains spaces:

```powershell
$python = (Resolve-Path '.\.venv\Scripts\python.exe').Path
$project = (Get-Location).Path
Start-Process -FilePath $python -WorkingDirectory $project -ArgumentList @('-m', 'uvicorn', 'src.lab.demo_api:app', '--host', '127.0.0.1', '--port', '8000')
```

Alternatively, open a second terminal at the project folder, activate the
virtual environment there, and run Uvicorn in the foreground:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn src.lab.demo_api:app --host 127.0.0.1 --port 8000
```

With the API running, use the activated environment to run the CLI:

```powershell
python -m src.lab.cli http://127.0.0.1:8000/public
```

## Usage examples

The authentication examples use only fake local demo tokens (`reader-token`
and `admin-token`); they are not real credentials. The CLI displays request
header names, not their values.

- **Public:** `python -m src.lab.cli http://127.0.0.1:8000/public` — gets a
  response without authentication.
- **Protected:** `python -m src.lab.cli http://127.0.0.1:8000/protected --header "Authorization: Bearer reader-token"` — the fake reader token authenticates successfully.
- **Admin:** `python -m src.lab.cli http://127.0.0.1:8000/admin --header "Authorization: Bearer admin-token"` — the fake admin token is allowed.
- **Rate limited:** `python -m src.lab.cli http://127.0.0.1:8000/limited` — allows three requests per client in 60 seconds, then returns 429 with `Retry-After`.
- **Server error:** `python -m src.lab.cli http://127.0.0.1:8000/error` — returns a generic 500 response.
- **Unavailable:** `python -m src.lab.cli http://127.0.0.1:8000/unavailable` — returns 503 with `Retry-After: 30`.
- **Slow:** `python -m src.lab.cli "http://127.0.0.1:8000/slow?seconds=5" --timeout 2` — the client times out before the requested delay completes.

The CLI prints status, response time, category, meaning, and likely causes. It
shows selected rate-limit response headers when present, gives retry guidance
for 429/503, and reports request failures with a nonzero exit code.

The CLI also supports POST with a JSON body and can check other URLs. These
examples use external test addresses:

```powershell
python -m src.lab.cli https://httpbin.org/status/404
python -m src.lab.cli https://httpbin.org/status/404 --method POST --data '{"message":"hello"}'
python -m src.lab.cli https://httpbin.org/delay/10 --timeout 2
python -m src.lab.cli https://doesnotexist.invalid
```

## Demo API routes

| Route | Behavior |
| --- | --- |
| `GET /public` | Returns 200 without authentication. |
| `GET /protected` | Returns 200 for either fake token; returns 401 if authentication is missing or invalid. |
| `GET /admin` | Returns 200 for the fake admin token, 403 for the fake reader token, and 401 if authentication is missing or invalid. |
| `GET /limited` | Allows three requests per client per 60-second window; further requests return 429 with `Retry-After`. |
| `GET /error` | Always returns 500 with a generic JSON message. |
| `GET /unavailable` | Returns 503 with `Retry-After: 30`. |
| `GET /slow` | Waits for the optional `seconds` value (default 3, maximum 10), then returns 200; the CLI may time out first. |

## Case studies

- [001 — 401 vs. 403](docs/case-studies/001-401-vs-403.md): distinguish missing/invalid identity from valid identity without permission.
- [002 — 429 rate limiting](docs/case-studies/002-429-rate-limiting.md): read `Retry-After` and investigate a per-client request limit.
- [003 — 5xx errors and timeouts](docs/case-studies/003-5xx-and-timeouts.md): separate server responses from a client that stopped waiting.

## Running the tests

From the project folder with the virtual environment active:

```powershell
python -m pytest
```

## What this demonstrates

- Interpreting HTTP status codes and distinguishing 4xx, 5xx, and client timeouts.
- Troubleshooting authentication, authorization, and rate-limit behavior.
- Handling response timing, retry headers, and backoff guidance.
- Writing focused tests with mocks and FastAPI's in-process `TestClient`.
- Communicating technical findings clearly through support case studies.
- Automating tests with GitHub Actions on Ubuntu and Python 3.12/3.13.

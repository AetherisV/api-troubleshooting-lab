"""Local practice API for authentication and rate-limit troubleshooting."""

import asyncio
from collections import defaultdict, deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import FastAPI, Header, HTTPException, Request, Response

# These are fake local practice tokens, not real credentials.
READER_TOKEN = "reader-token"
ADMIN_TOKEN = "admin-token"

RATE_LIMIT = 3
RATE_WINDOW_SECONDS = 60.0
_request_times: dict[str, deque[float]] = defaultdict(deque)
_rate_limit_lock = Lock()

app = FastAPI(title="API Troubleshooting Lab Demo API")


def _role_for(authorization: str | None) -> str | None:
    if authorization is None:
        return None

    scheme, separator, token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer":
        return None
    if token == READER_TOKEN:
        return "reader"
    if token == ADMIN_TOKEN:
        return "admin"
    return None


@app.get("/public")
def public() -> dict[str, str]:
    return {"message": "This endpoint is public."}


@app.get("/protected")
def protected(
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    role = _role_for(authorization)
    if role is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"message": f"Authenticated as {role}."}


@app.get("/admin")
def admin(
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    role = _role_for(authorization)
    if role is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    if role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return {"message": "Admin access granted."}


@app.get("/limited")
def limited(request: Request, response: Response) -> dict[str, str]:
    client_ip = request.client.host if request.client is not None else "unknown"
    now = monotonic()

    with _rate_limit_lock:
        request_times = _request_times[client_ip]
        while request_times and now - request_times[0] >= RATE_WINDOW_SECONDS:
            request_times.popleft()

        if len(request_times) >= RATE_LIMIT:
            retry_after = max(1, ceil(RATE_WINDOW_SECONDS - (now - request_times[0])))
            response.status_code = 429
            response.headers["Retry-After"] = str(retry_after)
            return {"detail": "Rate limit exceeded; try again later."}

        request_times.append(now)

    return {"message": "Request allowed."}


@app.get("/error")
def error(response: Response) -> dict[str, str]:
    response.status_code = 500
    return {"detail": "Internal server error."}


@app.get("/unavailable")
def unavailable(response: Response) -> dict[str, str]:
    response.status_code = 503
    response.headers["Retry-After"] = "30"
    return {"detail": "Service temporarily unavailable."}


@app.get("/slow")
async def slow(seconds: float = 3.0) -> dict[str, str]:
    delay_seconds = min(max(seconds, 0.0), 10.0)
    await asyncio.sleep(delay_seconds)
    return {"message": "Response after delay."}

# Case Study 002: Troubleshooting 429 Rate Limits

## 1. Ticket summary

> “My script works for a few calls, then fails with 429. Is the API down?”

## 2. Environment

- A local instance of the API Troubleshooting Lab demo API.
- The `/limited` endpoint, which allows 3 requests per client in a 60-second
  window.
- The project command-line checker, `python -m src.lab.cli`.

## 3. Symptom

The first three calls receive `200 OK`. Further calls receive `429 Too Many
Requests` and a `Retry-After` response header telling the client how many
seconds remain before it can retry.

## 4. Investigation

1. **Request 1**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 200
   Response time: 45.76 ms
   ```

   The first request is allowed and begins the client's 60-second window.

2. **Request 2**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 200
   Response time: 6.74 ms
   ```

   This is the second request in the window, so it is allowed.

3. **Request 3**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 200
   Response time: 20.32 ms
   ```

   This is the third allowed request. The client has used its limit for the
   current window.

4. **Request 4**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 429
   Response time: 5.27 ms
   retry-after: 59
   ```

   The limit has been reached. The header reports the rounded-up time remaining
   until the oldest allowed request leaves the 60-second window.

5. **Request 5**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 429
   Response time: 24.51 ms
   retry-after: 59
   ```

   This retry arrived soon after the first rejection, so nearly the same amount
   of time remained. A value of `59` means only about 1–2 seconds of the oldest
   request's 60-second window had elapsed. The rejected request did not start
   a new wait period.

6. **Request 6**, about 42 seconds after Request 1

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 429
   Response time: 8.12 ms
   retry-after: 17
   ```

   The countdown has dropped because the oldest request is closer to leaving
   the window. The timing is approximate; the header uses the API's measured
   elapsed time, not the estimate in this report.

7. **Request 7**, after waiting about 17 more seconds

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/limited
   ```

   ```text
   HTTP status: 200
   Response time: 5.29 ms
   ```

   The request succeeded and there was no `Retry-After` header. This confirms
   that waiting for the indicated period allows a request once the old request
   has left the window.

The demo calculates the header as the number of seconds until the oldest
accepted request is 60 seconds old, rounded up, with a minimum of 1 second.
Thus, `59` means about 59 seconds remained; after roughly 42 seconds, the
remaining value had fallen to `17`. The limiter records accepted calls but
does not add rejected calls to the window, so repeated 429 responses do not
restart the countdown.

A 429 is a 4xx, or client-side, status because the request rate exceeded the
allowed limit. It is different from a 401, which means the API could not
authenticate the caller, and a 403, which means the caller was authenticated
but did not have permission for the requested action.

## 5. Root cause

The client sent more than 3 requests within the 60-second window. The API
rejected additional requests until the oldest accepted request aged out of
that window.

## 6. Resolution

Wait for the `Retry-After` period before trying again. Add backoff so the client
does not retry immediately, and reduce request frequency where possible.
Batch related calls or cache results to avoid unnecessary requests. If the
workload is legitimate and still exceeds the limit, ask the API provider about
an approved higher quota.

## 7. Customer reply

Thanks for sharing the results. The API is limiting this client to 3 requests
per 60 seconds. The latest `Retry-After` value is 17 seconds; please wait at
least that long before retrying. We also recommend adding backoff or reducing
the request rate to avoid another 429.

## 8. Prevention and lessons

- Read `Retry-After` as the time to wait before retrying. This demo sends the
  value in seconds; follow the format and wait period provided by the API.
- Immediate retries send more traffic while the limit is still active. In this
  demo they do not extend the countdown, but they continue to receive 429
  responses and can add load. Other APIs may apply their own retry policies.
- Exponential backoff means waiting a short time after the first 429, then
  doubling the delay after each consecutive 429 (for example, 1, 2, 4, then 8
  seconds). Stop after a reasonable number of attempts, and reset the delay
  after a successful response.

## 9. 401, 403, and 429 at a glance

| Status | Meaning | Likely responsibility | First thing to check |
| --- | --- | --- | --- |
| 401 | The API cannot authenticate the caller. | The caller's credentials or authentication setup. | Is the authentication header present and is the token current and valid? |
| 403 | The caller is authenticated but not allowed to perform this action. | The caller's role, permissions, or access policy. | Does the caller have the role or scope required by this endpoint? |
| 429 | The client has exceeded the allowed request rate or quota. | The client's request frequency, subject to the provider's quota policy. | What does `Retry-After` say, and is the client respecting the rate limit? |

Related case study: [Case Study 001: Understanding 401 vs. 403](001-401-vs-403.md).

Also see [Case Study 003: Understanding 5xx Errors and Timeouts](003-5xx-and-timeouts.md).

# Case Study 003: Understanding 5xx Errors and Timeouts

## 1. Ticket summary

> “The API sometimes fails or hangs. Is the service broken?”

## 2. Environment

- A local instance of the API Troubleshooting Lab demo API.
- The `/error`, `/unavailable`, and `/slow` endpoints.
- The project command-line checker, `python -m src.lab.cli`.

## 3. Symptom

The customer describes three different outcomes as “it's broken”:

- `/error` returns an HTTP 500 response.
- `/unavailable` returns HTTP 503 and tells the caller to wait before retrying.
- `/slow` can take longer than the CLI's timeout, so the CLI stops waiting
  without receiving an HTTP status.

These results have different causes and should not be treated as the same
failure.

## 4. Investigation

1. **Check `/error`.**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/error
   ```

   ```text
   HTTP status: 500
   Response time: 51.30 ms
   Category: server-side error
   ```

   The API returned a real HTTP response. The 500 category and short response
   time show that the server answered with an error; this is different from a
   client timing out before a response arrives.

2. **Check `/unavailable`.**

   ```powershell
   python -m src.lab.cli http://127.0.0.1:8000/unavailable
   ```

   ```text
   HTTP status: 503
   Response time: 26.96 ms
   Retry-After: 30
   ```

   The server responded that it is temporarily unavailable and supplied a
   30-second retry period. The header tells the client when to try again.

3. **Request a five-second delay with a two-second client timeout.**

   ```powershell
   python -m src.lab.cli "http://127.0.0.1:8000/slow?seconds=5" --timeout 2
   ```

   ```text
   No HTTP status received
   Response time: 2024.12 ms
   Request timed out after 2 seconds.
   ```

   The client stopped waiting after its two-second timeout, before the
   five-second delay finished. A timeout means the client stopped waiting; it
   does not prove that the server failed.

4. **Request a two-second delay with a five-second client timeout.**

   ```powershell
   python -m src.lab.cli "http://127.0.0.1:8000/slow?seconds=2" --timeout 5
   ```

   ```text
   HTTP status: 200
   Response time: 2038.28 ms
   ```

   The same slow endpoint returned successfully when the client's timeout was
   longer than the requested delay. The response was slow, but successful.

## 5. Root cause

- **500 on `/error`:** The endpoint returned an internal server error. The
  response does not expose a stack trace or identify a deeper provider cause.
- **503 on `/unavailable`:** The endpoint is deliberately marked temporarily
  unavailable and tells clients to wait 30 seconds before retrying.
- **Timeout on `/slow`:** The requested five-second delay exceeded the
  client's two-second wait limit. The client gave up before receiving a
  response; this alone does not establish that the server failed.

## 6. Resolution

- **For 500:** Escalate to the API provider with the endpoint, timestamp,
  status, response time, and any request ID. Do not retry blindly: a persistent
  server error may not clear, and automatic retries can add load or repeat an
  operation.
- **For 503:** Wait for the `Retry-After` period, then retry. If the service is
  still unavailable, use backoff rather than retrying continuously.
- **For a timeout:** If the operation is expected to take longer, raise the
  client timeout. If the delay is unexpected, report the slow endpoint. Retry
  carefully with backoff, especially if the request could change data or
  trigger an action that may still be running on the server.

## 7. Customer reply

**For a 500:**  
Thanks for reporting this. The API returned an internal server error. We’ll
escalate it to the service provider with the request time and response details.
Please avoid repeatedly retrying until we know whether the issue is transient.

**For a 503:**  
Thanks for the report. The API is temporarily unavailable and asks clients to
wait 30 seconds before retrying. Please wait for that period, then try again;
if it continues, let us know.

## 8. Prevention and lessons

For an escalation, collect:

- The endpoint and HTTP method.
- The time of the request, including the time zone.
- The HTTP status, if a response arrived.
- The response time or the timeout duration.
- A request ID from the response, if one is available.

Do not include `Authorization` values, API keys, cookies, passwords, or other
secrets in tickets, logs, or screenshots. Remove sensitive request data before
sharing diagnostic details.

## 9. 4xx, 5xx, and timeout at a glance

| Result | Who is likely responsible? | Does retry help? | First thing to check |
| --- | --- | --- | --- |
| 4xx | Usually the caller's request, credentials, permissions, or rate of use; the provider defines the access and quota rules. | Only after fixing the request or waiting as directed (for example, by `Retry-After`). | Check the exact 4xx status and the request, authentication, permissions, or quota it points to. |
| 5xx | Usually the service or an upstream provider. | Sometimes: retry a transient 503 after `Retry-After`; investigate a 500 rather than retrying blindly. | Check the status, response details, request ID, and provider status. |
| Timeout | Not known from the timeout alone: the client stopped waiting, but the server may still be working. | Carefully, with backoff and only when repeating the operation is safe. | Compare the configured timeout with expected duration; check whether the server may still be processing the request. |

Related case study: [Case Study 002: Troubleshooting 429 Rate Limits](002-429-rate-limiting.md).

# Choosing between HTTP statuses and application errors

Fang provides structured application errors (`ApplicationError`) alongside explicit HTTP responses (`Response::new`). This decision guide explains how to map expected client input errors, internal system failures, error redaction, and 401 authentication challenges.

## Error decision matrix

| Error scenario | Preferred API | Returned Status | Wire Response Body & Redaction |
| --- | --- | ---: | --- |
| **Expected client error** (e.g. invalid parameter) | `ApplicationError::BadRequest` | 400 | `Bad Request\n` (Redacted phrase; input details hidden) |
| **Resource not found** | `ApplicationError::NotFound` | 404 | `Not Found\n` |
| **State conflict** | `ApplicationError::Conflict` | 409 | `Conflict\n` |
| **Unprocessable payload** | `ApplicationError::UnprocessableContent` | 422 | `Unprocessable Content\n` |
| **Rate limit exceeded** | `ApplicationError::TooManyRequests` | 429 | `Too Many Requests\n` |
| **Internal failure / panic** | `ApplicationError::Internal` (or unhandled `Err`) | 500 | `Internal Server Error\n` (Fully redacted) |
| **Service unavailable** | `ApplicationError::ServiceUnavailable` | 503 | `Service Unavailable\n` |
| **Authentication challenge** | `Response::new(Status::Unauthorized, ...)` | 401 | Custom body + application-supplied `WWW-Authenticate` header |

## Client errors vs. internal failures

### Expected client error (400 Bad Request)

When a client submits invalid parameters or malformed input, return a typed `ApplicationError::BadRequest`:

```rust
use fang::{ApplicationError, Request, RequestValues, Response};

fn handle(_: &Request, _: &mut RequestValues) -> Result<Response, ApplicationError> {
    Err(ApplicationError::BadRequest)
}
```

**Wire response**:

```http
HTTP/1.1 400 Bad Request
Connection: close
Content-Type: text/plain; charset=utf-8
Content-Length: 12

Bad Request
```

### Internal failure (500 Internal Server Error)

When an internal invariant breaks or a database/upstream dependency fails unexpectedly, return `ApplicationError::Internal` (or let an unhandled error propagate):

```rust
use fang::{ApplicationError, Request, RequestValues, Response};

fn handle(_: &Request, _: &mut RequestValues) -> Result<Response, ApplicationError> {
    Err(ApplicationError::Internal)
}
```

**Wire response**:

```http
HTTP/1.1 500 Internal Server Error
Connection: close
Content-Type: text/plain; charset=utf-8
Content-Length: 22

Internal Server Error
```

## Error redaction and security

To prevent information disclosure and sensitive data leaks, Fang redacts default error responses. `ApplicationError` variants emit fixed reason phrases on the wire without echoing raw error messages, stack traces, query parameters, or internal execution details.

If an application response exceeds configured metadata limits or server response caps, Fang discards the response and returns a fixed redacted `500 Internal Server Error`.

## 401 Unauthorized and WWW-Authenticate challenges

`ApplicationError` does not include a 401 variant because the HTTP/1.1 specification requires a `WWW-Authenticate` challenge header (such as `Basic` or `Bearer`) for 401 responses. Because Fang cannot infer the application's authentication scheme, the application handler or authentication middleware must supply the challenge explicitly.

Construct a 401 response using `Response::new` and `add_header`:

```rust
use fang::{ApplicationError, Request, RequestValues, Response, Status};

fn auth_middleware(req: &Request, _: &mut RequestValues) -> Result<Option<Response>, RequestError> {
    if req.header_values(b"Authorization").is_empty() {
        let mut res = Response::new(Status::Unauthorized, b"Unauthorized\n".to_vec())?;
        res.add_header(b"WWW-Authenticate: Basic realm=\"Restricted Area\"")?;
        return Ok(Some(res));
    }
    Ok(None)
}
```

**Wire response**:

```http
HTTP/1.1 401 Unauthorized
Connection: close
Content-Type: text/plain; charset=utf-8
Content-Length: 13
WWW-Authenticate: Basic realm="Restricted Area"

Unauthorized
```

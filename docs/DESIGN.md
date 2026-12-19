# Design direction

## Status

This document describes the implemented core exchange and planned capabilities, not a supported public API. The [project plan](../PLAN.md) defines scope and dependencies.

## Purpose (Planned)

Planned: build a lightweight, high-performance HTTP web framework for Rattle. Take inspiration from Gin's simplicity and developer experience without copying its internals. Design the request and response model around verified Rattle capabilities, not Rust compatibility.

## Target qualities (Planned)

- Correctness before breadth or speed. Keep the public surface small and test observable behavior on remote Linux CI.
- Readable applications. Make a minimal application easy to understand without framework internals.
- Composition and clear boundaries. Keep transport, routing, and shared request processing separate in responsibility without committing to a module layout.
- Predictable failures. Make errors explicit, document limits, and omit sensitive details from default responses.
- Measured performance. Profile before complex optimizations and substantiate claims with benchmarks.

## Feature areas

### Core HTTP exchange (Implemented)

The exchange uses blocking `std::net` TCP sockets and accepts one connection per `serve_one` call. Accept can block while idle. The selected upstream revision has no asynchronous network runtime; the exchange does not provide cancellation, graceful shutdown, or concurrent handling. Socket operations and socket drops require unconfined code. The baseline workflow runs the pinned upstream TCP loopback test as a toolchain capability check; it does not establish Fang HTTP behavior or resource bounds.

The exchange accepts one `GET` request per connection using HTTP/1.0 or HTTP/1.1 and an origin-form target. It requires exactly three request-line tokens separated by single spaces; the version token is case-sensitive and must be exactly `HTTP/1.0` or `HTTP/1.1`. The target begins `/`. In the path, it accepts RFC 3986 [`pchar`](https://www.rfc-editor.org/rfc/rfc3986#section-3.3) and `/`; in the optional query, `pchar`, `/`, and `?`. A percent sign must begin a valid `%HH` triplet. Fragments, raw whitespace, controls, and non-ASCII bytes are rejected. The exchange preserves target bytes without decoding or normalization and never maps them to a filesystem path. Other methods are rejected.

Field names are HTTP token bytes with no whitespace before the colon and are compared case-insensitively. Field values allow SP, HTAB, and visible ASCII; other controls, DEL, non-ASCII bytes, and obsolete folding are rejected. HTTP/1.1 requires exactly one non-empty `Host`; HTTP/1.0 permits zero or one, but any present Host must be non-empty after trimming surrounding spaces and tabs. Host values must use an ASCII DNS-style name up to 253 bytes with labels of 1–63 letters, digits, or interior hyphens, optionally followed by a decimal port from 0 through 65535. Bracketed IP literals are unsupported. Host values are not resolved or canonicalized. No request body is accepted: `Content-Length` may be absent or a single decimal zero after trimming surrounding spaces and tabs. Duplicate or comma-list lengths, every `Transfer-Encoding`, and every `Expect` or `Upgrade` field are rejected.

- The request line is at most 2 KiB including CRLF. The entire head is at most 8 KiB, counted from the first request-line byte through the final CRLF of the terminating empty line. The limit includes delimiters and permits at most 32 fields, excluding the terminating empty line.
- Success uses the fixed body `OK\n`; response bodies are limited to 64 KiB.
- The request-head read deadline starts when `accept` returns; a separate five-second response-write deadline starts when the response is ready. Both use a monotonic clock across partial I/O. Per-call socket timeouts alone do not bound slow trickle input. Neither deadline covers `accept` or future handler execution.
- A supported request receives `200 OK` in its request version. A non-`GET`, malformed, unsupported, or oversized request receives one fixed-text `HTTP/1.0 400 Bad Request` with body `Bad Request\n`; input bytes are never reflected. Responses include exact `Content-Length` and `Connection: close`. The exchange stops reading at the first complete head and does not parse trailing bytes as a body or another request. It does not drain trailing bytes to avoid an unbounded wait; closing with unread data may reset the TCP connection, so clients must not send a body or pipeline requests. Incomplete EOF, timeout, or transport failure closes without a response. A write failure after partial output can leave the peer with a truncated response.

This core exchange passed its proof-enabled protocol and loopback checks on GitHub-hosted Linux. It is not a supported public API or production-readiness claim. Upstream Rattle does not guarantee that programs terminate or stay within resource bounds.

### Routing and handlers (Planned)

Planned: map request methods and paths to Rattle handlers, give handlers the relevant request data, and produce responses from their results.

### Middleware and error handling (Planned)

Planned: composable request processing shared across handlers, and a consistent way to turn failures into HTTP responses.

### Testing support (Planned)

Planned: help applications exercise handlers and routes in remote Linux CI. Determine what support is needed from implemented behavior before considering a public testing API.

### Examples and guides (Planned)

Planned: add at least one realistic example application and a getting-started guide when there is behavior to demonstrate. Exercise executable examples in CI.

## Constraints

- The mandatory Rattle CI baseline runs on approved remote Linux runners only. See the [project standards](../AGENTS.md) for the platform rule and security requirements.
- Production-quality open source is a goal, not a current claim. Upstream Rattle warns against production use. Document upstream limitations and do not imply that Rattle's guarantees secure a deployment.

## Non-goals

- Production support guarantees.
- Rust API compatibility or reuse of Rust web framework crates.
- Desktop, mobile, or graphical interfaces.
- Deployment, hosting, or orchestration tooling.
- Public API stability before the MVP is complete.
- macOS build support.

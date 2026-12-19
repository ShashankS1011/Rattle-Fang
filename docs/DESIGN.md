# Design direction

## Status

Fang has no implementation. This document describes Planned capabilities and design constraints, not a public API. The [project plan](../PLAN.md) defines scope and dependencies.

## Purpose (Planned)

Planned: build a lightweight, high-performance HTTP web framework for Rattle. Take inspiration from Gin's simplicity and developer experience without copying its internals. Design the request and response model around verified Rattle capabilities, not Rust compatibility.

## Target qualities (Planned)

- Correctness before breadth or speed. Keep the public surface small and test observable behavior on remote Linux CI.
- Readable applications. Make a minimal application easy to understand without framework internals.
- Composition and clear boundaries. Keep transport, routing, and shared request processing separate in responsibility without committing to a module layout.
- Predictable failures. Make errors explicit, document limits, and omit sensitive details from default responses.
- Measured performance. Profile before complex optimizations and substantiate claims with benchmarks.

## Feature areas (Planned)

### Core HTTP runtime (Planned)

The first runtime is planned to use blocking `std::net` TCP sockets and process accepted connections serially. The selected upstream revision has no asynchronous network runtime; accept can block while idle, and the initial server will not promise concurrent handling, cancellation, or graceful shutdown. Socket operations and socket drops require unconfined code. The baseline workflow runs the pinned upstream TCP loopback test as a toolchain capability check; it does not establish HTTP behavior or resource bounds.

The planned initial HTTP subset is one `GET` request per connection using HTTP/1.0 or HTTP/1.1 and an origin-form target. Require exactly three request-line tokens separated by single spaces; the version token is case-sensitive and must be exactly `HTTP/1.0` or `HTTP/1.1`. The target begins `/`. In the path, allow RFC 3986 [`pchar`](https://www.rfc-editor.org/rfc/rfc3986#section-3.3) and `/`; in the optional query, allow `pchar`, `/`, and `?`. A percent sign must begin a valid `%HH` triplet. Reject fragments and raw whitespace, controls, or non-ASCII bytes. Preserve target bytes without decoding or normalization and never map them to a filesystem path. Reject all non-`GET` methods.

Parse field names as HTTP token bytes with no whitespace before the colon; compare names case-insensitively. Permit SP, HTAB, and visible ASCII in field values; reject other controls, DEL, non-ASCII bytes, and obsolete folding. Require exactly one non-empty `Host` field for HTTP/1.1; allow zero or one for HTTP/1.0, but any present Host must be non-empty after trimming surrounding spaces and tabs. For this subset, accept only an ASCII DNS-style name up to 253 bytes with labels of 1–63 letters, digits, or interior hyphens, optionally followed by a colon and a decimal port from 0 through 65535; bracketed IP literals are unsupported. Do not resolve or canonicalize the Host value. Accept no body: `Content-Length` may be absent or a single decimal zero after trimming surrounding spaces and tabs; reject duplicate or comma-list lengths, every `Transfer-Encoding`, and every `Expect` or `Upgrade` field.

- The request line is at most 2 KiB including CRLF. The entire head is at most 8 KiB, counted from the first request-line byte through the final CRLF of the terminating empty line. The limit includes delimiters and permits at most 32 fields, excluding the terminating empty line.
- The initial success response has the fixed body `OK\n`; the response body limit is 64 KiB.
- Start the request-head read deadline when `accept` returns and start a separate five-second response-write deadline when the response is ready. Check each monotonic deadline across partial I/O; per-call socket timeouts alone do not bound slow trickle input. Neither deadline covers `accept` or handler execution.
- Return `200 OK` in the request's version with the fixed initial body `OK\n`. Return one fixed-text `HTTP/1.0 400 Bad Request` with body `Bad Request\n` for non-`GET`, malformed, unsupported, or oversized requests; never reflect input bytes. Use exact `Content-Length` and `Connection: close` on responses. Stop reading at the first complete head; do not parse trailing bytes as a body or another request. The server does not drain trailing bytes to avoid an unbounded wait; closing with unread data may reset the TCP connection, so clients must not send a body or pipeline requests. On incomplete EOF, timeout, or transport failure, close without starting a response. If a response write fails after partial output, close; the peer may receive a truncated response.

These are planned limits and status rules, not implemented behavior or production-readiness claims. They remain subject to executable implementation tests and must be documented as implemented only after those checks pass. No HTTP behavior is implemented yet.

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

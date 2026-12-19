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

The planned initial HTTP subset is one `GET` request per connection using HTTP/1.0 or HTTP/1.1 and an origin-form target. The server preserves the target without decoding or normalization and never maps it to a filesystem path. It accepts a bounded request head and no non-empty body; it sends one bounded response with `Content-Length` and `Connection: close`.

- The request line is at most 2 KiB including CRLF; the entire request head is at most 8 KiB including delimiters and contains at most 32 fields.
- The response body is at most 64 KiB.
- Request-head reads and response writes each have a separate five-second absolute deadline, checked against a monotonic clock across all partial I/O. These deadlines do not cover accept or handler execution. Per-call socket timeouts alone do not bound slow trickle input.
- Reject malformed request lines and fields, unsupported transfer framing, and nonzero request bodies. On timeout or transport failure, close the connection; malformed-request responses use fixed text and never reflect input bytes.

Exact syntax and status mapping remain subject to executable implementation tests and must be documented as implemented only after those checks pass. These are planned limits, not implemented behavior or production-readiness claims. No HTTP behavior is implemented yet.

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

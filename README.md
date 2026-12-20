# Fang

Fang is an experimental HTTP framework for [Rattle](https://github.com/anthropics/rattle). Its verified implementation currently provides a bounded, one-request HTTP/1 exchange, exact method-and-path routing, ordered pre-handler middleware, and explicit fixed-error responses. It is not production-ready, and its API is not stable. Rattle itself is a research preview and warns against production use.

## Current capabilities

- Parse a bounded HTTP/1.0 or HTTP/1.1 request head and reject ambiguous framing.
- Route one request to an exact method-and-path handler.
- Compose synchronous middleware that continues, returns a response, or fails.
- Return bounded response bodies and fixed, redacted protocol/application errors.
- Verify a downstream Rattle consumer and an executable loopback health example on hosted Linux CI.

The merged exchange is bodyless and does not serve continuously, reuse connections, or run handlers concurrently. FANG-012 adds bounded fixed-length request bodies, and FANG-013 adds request query/header helpers and validated response metadata on active development branches; both changes remain subject to hosted verification. A call to `serve_one_with_routes` blocks until a connection arrives and then handles only that connection. See the [status](docs/STATUS.md) and [design](docs/DESIGN.md) for verified limits.

## Quick start

There is no registry package or standalone server yet. A separate Rattle project can use a Fang checkout through Bazel's `local_path_override`; the tested arrangement is in [`tests/consumer/MODULE.bazel`](tests/consumer/MODULE.bazel). It requires the pinned Rattle toolchain and Bazel version documented in [status](docs/STATUS.md#rattle-baseline).

The executable [`GET /healthz` example](tests/consumer/health_example.rt) creates an exact route and listener, queues a loopback request, calls `fang::serve_one_with_routes`, and checks the full response. Run it in the verified hosted environment from `tests/consumer`:

```sh
bazel test \
  --override_module="rattle=$RATTLE_WORKSPACE" \
  --sandbox_default_allow_network=false \
  --test_output=errors \
  //:health_example_test
```

`RATTLE_WORKSPACE` is supplied by the pinned setup-rattle action in GitHub Actions. This is a one-shot example, not a continuously running application. The [getting-started guide](docs/GETTING_STARTED.md) describes its behavior and constraints.

## Development and license

See the [project plan](PLAN.md) for the Gin-referenced feature matrix and sequenced roadmap, the [documentation index](docs/README.md) for current guides, and [CONTRIBUTING](CONTRIBUTING.md) for the hosted verification workflow.

Fang is licensed under [Apache License 2.0](LICENSE). The planned `v0.1.0` source release is not published; its hosted reproduction checks and required tag-protection prerequisite are tracked under FANG-010.

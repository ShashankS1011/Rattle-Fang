# Run a one-shot health endpoint

The [health example](../tests/consumer/health_example.rt) registers one exact method-and-path route, `GET /healthz`. Its handler returns `200 OK` with the six-byte body `ready\n`. The routing API and example execution passed hosted verification; the API is not stable.

## Run the consumer test

Use the [consumer CI job](../.github/workflows/exchange.yml) on GitHub-hosted `ubuntu-24.04`. It selects Bazel 9.3.1 and supplies `RATTLE_WORKSPACE`, the absolute path to the pinned Rattle module with its prebuilt compiler. The [consumer module](../tests/consumer/MODULE.bazel) resolves Fang to the checkout at `../..`, not a registry package. From `tests/consumer`, the job runs:

```sh
bazel test --override_module="rattle=$RATTLE_WORKSPACE" --sandbox_default_allow_network=false --test_output=errors //:health_example_test
```

The test queues a bodyless HTTP/1.1 request on an ephemeral IPv4 loopback port and closes the client's write half. It calls `serve_one_with_routes` once, reads to EOF, and compares every response byte, including `Connection: close`, `Content-Length: 6`, and the body's final newline. Success means the program exits zero; it does not print the response.

The health request needs no `Content-Length`; its handler receives an empty `Request::body()` slice. A client sending a body must declare its byte length (at most 65,536) in a single `Content-Length` field. The handler runs only after all declared bytes arrive.

The listener blocks in `accept` if no client connects. Each call handles one connection, not a stream of requests. The example has no concurrency or graceful shutdown and is not a production server. See the [design](DESIGN.md) for request limits, middleware ordering, and error responses.

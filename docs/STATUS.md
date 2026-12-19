# Status

## Current state

The framework is Planned. The repository contains [exchange source](../src/lib.rt), a [parser and serializer](../src/protocol.rt), and [loopback checks](../tests/exchange.rt). The [exchange workflow](../.github/workflows/exchange.yml) names the protocol and loopback targets explicitly.

- The exchange is in progress; it is not a supported application API.
- There are no examples or getting-started guide.
- There is no installable Fang package.
- There are no Fang releases.
- Fang is not usable or deployable.

Upstream [Rattle](https://github.com/anthropics/rattle) is a research preview and warns against using it for production use cases.

Documentation validation is implemented. The [documentation validation workflow](../.github/workflows/docs.yml) runs on pull requests and pushes to `master` using the standard GitHub-hosted `ubuntu-24.04` runner. It runs the [path and fragment fixtures](../scripts/test-check-docs.py) and the [Markdown checker](../scripts/check-docs.py), which verifies exact-case repository links, heading fragments, final newlines, and trailing whitespace without fetching external links. It does not run the Rattle toolchain.

### Exchange verification scope

FANG-005 targets one bodyless origin-form GET per connection. Its acceptance criteria are HTTP/1.0 or HTTP/1.1, a 2 KiB request line and 8 KiB head (both including delimiters), at most 32 fields, and a 64 KiB response body ceiling. Success uses the request version; rejection uses a fixed HTTP/1.0 400 without echoing input. Neither outcome permits a second response on the connection.

The read and write budgets are five seconds each, measured from acceptance and response preparation respectively. Neither bounds listener accept. Incomplete EOF and read failure must close the connection without a response; a write failure can leave a partial response. These are verification targets, not deployment guarantees.

## Rattle baseline

The [pinned upstream README](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) lists x86-64 Linux, AVX2, 16 GiB of RAM, about 10 GB of disk, network access, GCC, and Bazelisk as prerequisites for getting started. The 32 GiB requirement and the four-to-six-hour estimate on 12 cores describe building the compiler from source, not running the prebuilt compiler. Standard GitHub-hosted `ubuntu-24.04` is approved for the initial baseline attempt; its ability to complete the smoke build is not yet verified.

The [Rattle baseline workflow](../.github/workflows/rattle-baseline.yml) pins [`CS21B043/setup-rattle` at `904e1c6fca6a3562a1964d2b281451dd12ba0316`](https://github.com/CS21B043/setup-rattle/blob/904e1c6fca6a3562a1964d2b281451dd12ba0316/action.yml) and selects upstream Rattle revision `3237c1496bb7566637d2bacf51c67d8c984d4e56`. The action installs the compiler from the [unofficial `rattle-3237c1496` release](https://github.com/CS21B043/rattle-bench/releases/tag/rattle-3237c1496), whose tag points to [rattle-bench commit `d21b3b83f40ebed8be336708bba34515d7056074`](https://github.com/CS21B043/rattle-bench/commit/d21b3b83f40ebed8be336708bba34515d7056074). It checks the archive SHA-256 before extraction and the compiler SHA-256 before use:

- `rattle-3237c1496-x86_64-linux.tar.zst`: `05c736b843a8db2713e532f3c047bb35ba4d3f7d05e24341dc5c36dc4b74af8d`
- `rattle` executable: `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`

The publisher reports that the last two bootstrap stages match byte for byte, and the executable digest matches a separately reported build. The checksum checks verify byte identity against the pinned values; the publisher's build has no verified signature or Anthropic endorsement.

On pull requests, the workflow runs `echo hello | bazel run //tests/programs/cat` in the matching upstream source workspace, which [pins Bazel to `9.3.1`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/.bazelversion). This compiles and runs the upstream program and requires an exact `hello` line on standard output. The workflow pins 16 GiB of swap because proving the standard library can exceed 16 GiB of RAM. It does not bootstrap the compiler or cache Bazel proofs across runs.

The [baseline run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50546255282) passed on `ubuntu-24.04`: the installer verified both pinned hashes, and the upstream `cat` target compiled and ran with the expected output. The [documentation run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50546255283) also passed. Future Rattle checks should use the existing pinned installer and add their build or test steps after installation; the compiler is not bootstrapped in CI. The baseline does not build Fang. Fang source and Fang build configuration may start after this baseline is merged.

## Completed

| Item | Evidence |
| --- | --- |
| Documentation scaffold | The repository contains the [README](../README.md), [plan](../PLAN.md), this status page, [design direction](DESIGN.md), [docs index](README.md), [project standards](../AGENTS.md), [contributor guide](../CONTRIBUTING.md), and [Claude instruction pointer](../CLAUDE.md). |
| Documentation validation | The repository contains the [documentation validation workflow](../.github/workflows/docs.yml), [Markdown checker](../scripts/check-docs.py), [path and fragment fixtures](../scripts/test-check-docs.py), and [contributor instructions](../CONTRIBUTING.md). Remote Linux CI passes these checks on pull requests and on `master`. |

## Planned

The [project plan](../PLAN.md) defines the sequence:

- In progress: runner selection and Rattle toolchain CI baseline (FANG-002 and FANG-003).
- In progress: bounded HTTP exchange in Rattle.
- Planned: routing, handlers, middleware, and error handling.
- Planned: examples, a getting-started guide, and a reproducible release.

No framework item is available until it is implemented, documented, and verified by remote Linux CI.

# Status

## Current state

Fang is Planned, not implemented. The repository contains documentation and an implemented [documentation validation workflow](../.github/workflows/docs.yml) that checks documentation on Linux.

- There is no Fang source code.
- There is no Fang public API or runtime.
- There are no examples or getting-started guide.
- There is no Fang build configuration or installable package.
- There are no Fang releases.
- Fang is not usable or deployable.

Upstream [Rattle](https://github.com/anthropics/rattle) is a research preview and warns against using it for production use cases.

Documentation validation is implemented. The [documentation validation workflow](../.github/workflows/docs.yml) runs on pull requests and pushes to `master` using the standard GitHub-hosted `ubuntu-24.04` runner. It runs the [path and fragment fixtures](../scripts/test-check-docs.py) and the [Markdown checker](../scripts/check-docs.py), which verifies exact-case repository links, heading fragments, final newlines, and trailing whitespace without fetching external links. It does not run the Rattle toolchain.

## Rattle baseline

The [pinned upstream README](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) lists x86-64 Linux, AVX2, 16 GiB of RAM, about 10 GB of disk, network access, GCC, and Bazelisk as prerequisites for getting started. The 32 GiB requirement and the four-to-six-hour estimate on 12 cores describe building the compiler from source, not running the prebuilt compiler. The baseline compile and run have passed on standard GitHub-hosted `ubuntu-24.04`.

The [Rattle baseline workflow](../.github/workflows/rattle-baseline.yml) pins [`CS21B043/setup-rattle` at `904e1c6fca6a3562a1964d2b281451dd12ba0316`](https://github.com/CS21B043/setup-rattle/blob/904e1c6fca6a3562a1964d2b281451dd12ba0316/action.yml) and selects upstream Rattle revision `3237c1496bb7566637d2bacf51c67d8c984d4e56`. The action installs the compiler from the [unofficial `rattle-3237c1496` release](https://github.com/CS21B043/rattle-bench/releases/tag/rattle-3237c1496), whose tag points to [rattle-bench commit `d21b3b83f40ebed8be336708bba34515d7056074`](https://github.com/CS21B043/rattle-bench/commit/d21b3b83f40ebed8be336708bba34515d7056074). It checks the archive SHA-256 before extraction and the compiler SHA-256 before use:

- `rattle-3237c1496-x86_64-linux.tar.zst`: `05c736b843a8db2713e532f3c047bb35ba4d3f7d05e24341dc5c36dc4b74af8d`
- `rattle` executable: `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`

The publisher reports that the last two bootstrap stages match byte for byte, and the executable digest matches a separately reported build. The checksum checks verify byte identity against the pinned values; the publisher's build has no verified signature or Anthropic endorsement.

On pull requests, the workflow runs `echo hello | bazel run //tests/programs/cat` and `bazel test //tests/library/net:sockets_test` in the matching upstream source workspace, which [pins Bazel to `9.3.1`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/.bazelversion). The first compiles and runs the upstream program and requires an exact `hello` line on standard output; the second compiles and runs the upstream TCP loopback test with proofs enabled. The target is declared as a loopback `program_test` in the [network test BUILD file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/library/net/BUILD.bazel); `program_test` uses `rattle_binary` without disabling proofs, and the [`proved` attribute defaults to `true`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/bazel/proofs.bzl). The workflow pins 16 GiB of swap because proving the standard library can exceed 16 GiB of RAM. It does not bootstrap the compiler or cache Bazel proofs across runs.

The [baseline run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50547399952) passed on `ubuntu-24.04`: the installer verified both pinned hashes, and the upstream `cat` target compiled and ran with the expected output. The [documentation run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50547400055) also passed. PR #3 merged as `3e06a2fa9f3831c3aac6e3187c929fa2a93a7b66`. Future Rattle checks use the same pinned installer; CI does not bootstrap the compiler. This baseline does not build Fang.

## HTTP runtime prerequisites

FANG-004 is in progress; its CI check passes and PR #4 is awaiting merge. The selected upstream [`std::net` implementation](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/third_party/rust/std/src/net/tcp.rt) includes blocking TCP listener/stream APIs, and its [socket options](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/third_party/rust/std/src/net/socket/options.rt) include per-call timeouts. Its [network test target](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/library/net/BUILD.bazel) is marked for loopback; the workflow names it explicitly and the default `program_test` configuration checks proofs. The [FANG-004 run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50549548378) passed on `ubuntu-24.04`: the pinned installer verified both hashes, the upstream `cat` smoke passed, and the loopback target compiled with theorem and verdict checks and passed. This is a prerequisite check only: it does not test Fang's parser, absolute deadlines, request limits, or response behavior. The [planned HTTP limits](DESIGN.md#core-http-runtime-planned) are design decisions for FANG-005, not implemented behavior. Rattle's [guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md) documents unconfined I/O and warns that verified programs can still block, run forever, or exceed resource bounds; Fang must enforce protocol limits explicitly.

## Completed

| Item | Evidence |
| --- | --- |
| Documentation scaffold | The repository contains the [README](../README.md), [plan](../PLAN.md), this status page, [design direction](DESIGN.md), [docs index](README.md), [project standards](../AGENTS.md), [contributor guide](../CONTRIBUTING.md), and [Claude instruction pointer](../CLAUDE.md). |
| Documentation validation | The repository contains the [documentation validation workflow](../.github/workflows/docs.yml), [Markdown checker](../scripts/check-docs.py), [path and fragment fixtures](../scripts/test-check-docs.py), and [contributor instructions](../CONTRIBUTING.md). Remote Linux CI passes these checks on pull requests and on `master`. |

## Planned

The [project plan](../PLAN.md) defines the sequence:

- Planned: bounded core HTTP runtime in Rattle (FANG-005).
- Planned: routing, handlers, middleware, and error handling.
- Planned: examples, a getting-started guide, and a reproducible release.

No framework item is available until it is implemented, documented, and verified by remote Linux CI.

# Status

## Current state

Fang is Planned, not implemented. The repository contains documentation and an implemented [documentation validation workflow](../.github/workflows/docs.yml) that checks documentation on Linux.

- There is no Fang source code.
- There is no Fang public API or runtime.
- There are no examples or getting-started guide.
- There is no Fang build configuration, installable package, or Rattle toolchain CI.
- There are no Fang releases.
- Fang is not usable or deployable.

Upstream [Rattle](https://github.com/anthropics/rattle) is a research preview and warns against using it for production use cases.

Documentation validation is implemented. The [documentation validation workflow](../.github/workflows/docs.yml) runs on pull requests and pushes to `master` using the standard GitHub-hosted `ubuntu-24.04` runner. It runs the [path and fragment fixtures](../scripts/test-check-docs.py) and the [Markdown checker](../scripts/check-docs.py), which verifies exact-case repository links, heading fragments, final newlines, and trailing whitespace without fetching external links. It does not run the Rattle toolchain.

## Rattle baseline

Standard GitHub-hosted `ubuntu-24.04` is approved for the initial baseline attempt. Rattle revision `3237c1496bb7566637d2bacf51c67d8c984d4e56` [supports x86-64 Linux](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md). Getting started requires AVX2 and about 10 GB of disk. The [source bootstrap](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/bootstrap/README.md) needs 32 GiB of RAM; upstream reports four to six hours on 12 cores. GitHub [lists the standard public Linux x64 runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) at 4 CPUs and 16 GB of RAM and [limits hosted jobs](https://docs.github.com/en/actions/reference/limits) to six hours.

The [runner preflight](../.github/workflows/rattle-baseline.yml) reports the actual platform, AVX2 flag, CPU count, memory and free disk on pull requests. It fails on unsupported hardware or insufficient memory or disk. It neither builds the compiler nor runs a Rattle program.

FANG-003 remains incomplete: there is no verified toolchain baseline. On sufficient approved capacity, extend CI to run the pinned upstream bootstrap through its final byte comparison, then run `echo hello | bazel run //tests/programs/cat` and check for `hello` on standard output. Fang source and Fang build configuration must wait until that baseline passes and is merged.

## Completed

| Item | Evidence |
| --- | --- |
| Documentation scaffold | The repository contains the [README](../README.md), [plan](../PLAN.md), this status page, [design direction](DESIGN.md), [docs index](README.md), [project standards](../AGENTS.md), [contributor guide](../CONTRIBUTING.md), and [Claude instruction pointer](../CLAUDE.md). |
| Documentation validation | The repository contains the [documentation validation workflow](../.github/workflows/docs.yml), [Markdown checker](../scripts/check-docs.py), [path and fragment fixtures](../scripts/test-check-docs.py), and [contributor instructions](../CONTRIBUTING.md). Remote Linux CI passes these checks on pull requests and on `master`. |

## Planned

The [project plan](../PLAN.md) defines the sequence:

- In progress: runner selection and Rattle toolchain CI baseline (FANG-002 and FANG-003).
- Planned: core HTTP runtime implemented in Rattle.
- Planned: routing, handlers, middleware, and error handling.
- Planned: examples, a getting-started guide, and a reproducible release.

No framework item is available until it is implemented, documented, and verified by remote Linux CI.

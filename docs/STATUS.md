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

The Rattle toolchain baseline is incomplete. The GitHub-hosted `ubuntu-24.04` runner has not been validated for the Rattle toolchain. FANG-002 remains Planned and blocked on runner approval and selection of a supported Rattle revision. FANG-003 requires a passing toolchain smoke check on an approved remote Linux runner.

## Completed

| Item | Evidence |
| --- | --- |
| Documentation scaffold | The repository contains the [README](../README.md), [plan](../PLAN.md), this status page, [design direction](DESIGN.md), [docs index](README.md), [project standards](../AGENTS.md), [contributor guide](../CONTRIBUTING.md), and [Claude instruction pointer](../CLAUDE.md). |
| Documentation validation | The repository contains the [documentation validation workflow](../.github/workflows/docs.yml), [Markdown checker](../scripts/check-docs.py), [path and fragment fixtures](../scripts/test-check-docs.py), and [contributor instructions](../CONTRIBUTING.md). Remote Linux CI passes these checks on pull requests and on `master`. |

## Planned

The [project plan](../PLAN.md) defines the sequence:

- Planned: Rattle toolchain CI baseline (FANG-002 and FANG-003) before Fang source or build configuration.
- Planned: core HTTP runtime implemented in Rattle.
- Planned: routing, handlers, middleware, and error handling.
- Planned: examples, a getting-started guide, and a reproducible release.

No framework item is available until it is implemented, documented, and verified by remote Linux CI.

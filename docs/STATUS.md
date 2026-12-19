# Status

## Current state

Fang is Planned, not implemented. The repository contains documentation and a [documentation validation workflow](../.github/workflows/docs.yml).

- There is no Fang source code.
- There is no Fang public API or runtime.
- There are no examples or getting-started guide.
- There is no Fang build configuration, installable package, or Rattle toolchain CI.
- There are no Fang releases.
- Fang is not usable or deployable.

Upstream [Rattle](https://github.com/anthropics/rattle) is a research preview and warns against using it for production use cases.

Documentation checks use the standard GitHub-hosted `ubuntu-24.04` runner. This runner has not been validated for the Rattle toolchain. FANG-002 establishes runner suitability for the selected Rattle revision. FANG-003 requires a passing toolchain smoke check.

## Completed

| Item | Evidence |
| --- | --- |
| Documentation scaffold | The repository contains the [README](../README.md), [plan](../PLAN.md), this status page, [design direction](DESIGN.md), [docs index](README.md), [project standards](../AGENTS.md), [contributor guide](../CONTRIBUTING.md), and [Claude instruction pointer](../CLAUDE.md). |

## Planned

The [project plan](../PLAN.md) defines the sequence:

- Planned: mandatory remote Linux CI baseline before Fang source or build configuration.
- Planned: core HTTP runtime implemented in Rattle.
- Planned: routing, handlers, middleware, and error handling.
- Planned: examples, a getting-started guide, and a reproducible release.

No framework item is available until it is implemented, documented, and verified by remote Linux CI.

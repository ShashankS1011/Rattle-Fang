# Fang project plan

This is the canonical roadmap for Fang. See [Status](docs/STATUS.md) for what exists and [Design direction](docs/DESIGN.md) for planned capabilities. The [project standards](AGENTS.md) apply to every phase.

## Task status

Each task has a stable ID. Keep unfinished requirements in this plan and leave tasks unchecked until Done. Use Planned for work not started, In progress for active work, Blocked when a specific missing prerequisite prevents the next necessary action, and Unsupported only when pinned upstream evidence establishes a technical limitation. Record the evidence and exact blocker, and continue independent work. Mark a task Done only when its acceptance criteria, required implementation, tests, and documentation are complete, and any remote Linux CI checks required by that task have passed.

## MVP

The minimum viable product is Planned. It is the smallest Fang release with which a Rattle developer can build and run a minimal HTTP application. It must meet these conditions:

- A Rattle project can depend on Fang and build against it using a mechanism verified against the selected upstream version. A package registry is not a prerequisite.
- The application can start an HTTP server, route requests, and return responses from Rattle handlers. It can compose shared request processing and handle failures explicitly.
- Remote Linux CI tests the supported surface and exercises at least one realistic example application.
- A short getting-started guide covers only verified behavior, including relevant limitations.
- A tagged release can be reproduced from remote Linux CI alone.

## Tasks

### Phase 0: Documentation scaffold

- [x] **FANG-001: Establish the documentation scaffold** — Done
  - **Objective:** Define the project scope, standards, and contribution process.
  - **Scope:** Repository documentation only.
  - **Dependencies:** Existing scaffold and confirmed project requirements.
  - **Deliverables:** README, plan, project standards, Claude instruction pointer, contributor guide, docs index, status, and design direction.
  - **Acceptance:** Inspect the scaffold for the listed documents, exact-case links, and separation of current facts from planned work. Confirm the scaffold adds no source, build configuration, or workflow. Remote CI is not required for this documentation scaffold.

### Phase 1: Remote Linux CI baseline

Complete this phase before adding any Fang source or build configuration. The baseline workflow must not depend on either.

- [x] **FANG-011: Validate repository documentation on Linux** — Done
  - **Objective:** Catch broken documentation links before merge.
  - **Scope:** Documentation checks only, on a standard GitHub-hosted Linux runner.
  - **Dependencies:** FANG-001.
  - **Deliverables:** A read-only [workflow](.github/workflows/docs.yml), a dependency-free Markdown checker, and [contributor instructions](CONTRIBUTING.md).
  - **Acceptance:** GitHub Actions passes the documentation checks on Linux x64. Review confirms exact-case relative paths and heading fragments are checked without fetching external links. Merge after independent review.

Documentation checks do not verify the Rattle toolchain. Pass and merge the pinned toolchain smoke check before starting Fang source.

- [x] **FANG-002: Confirm the runner and Rattle revision** — Done
  - **Objective:** Establish a verified basis for the baseline workflow.
  - **Scope:** Select an approved remote Linux runner, an upstream Rattle revision, and a prebuilt compiler for that revision.
  - **Dependencies:** FANG-001, upstream documentation for the candidate revision, and prebuilt compiler provenance.
  - **Deliverables:** The approved runner and selected revision, with platform references, installation pins, and expected SHA-256 checksums.
  - **Acceptance:** Confirm the runner approval, the prebuilt compiler's match to the selected revision, and runner support for the toolchain's documented requirements for compiling programs, not for bootstrapping the compiler.
  - **Selection:** Standard GitHub-hosted `ubuntu-24.04` (Linux x64) is approved. The [pinned Rattle revision](https://github.com/anthropics/rattle/commit/3237c1496bb7566637d2bacf51c67d8c984d4e56) and prebuilt compiler support x86-64 Linux. The compiler archive and executable hashes are pinned by the installer. See [runner requirements and toolchain provenance](docs/STATUS.md#rattle-baseline).

- [x] **FANG-003: Verify the baseline workflow** — Done
  - **Objective:** Run reproducible baseline checks before Fang implementation starts.
  - **Scope:** Configure the remote Linux workflow for the selected prebuilt toolchain without adding Fang source or build configuration.
  - **Dependencies:** FANG-002.
  - **Deliverables:** The workflow and instructions identifying the runner environment, version pins where supported, and how to add checks in later phases.
  - **Acceptance:** On the approved runner, the pinned installer verifies the prebuilt archive and compiler SHA-256 checksums. The upstream `cat` smoke program compiles and runs in the matching source workspace, reproducing `hello` on standard output. Documentation CI passes. Review confirms reproducibility, minimal permissions, no secrets, no macOS runners, and no failure bypasses. The passing baseline is merged before Fang source or Fang build configuration is added.

### Phase 2: Core HTTP runtime

- [x] **FANG-004: Verify HTTP runtime prerequisites** — Done
  - **Objective:** Define an HTTP subset that the selected toolchain can support.
  - **Scope:** Verify networking and runtime behavior against the selected Rattle revision.
  - **Dependencies:** FANG-003.
  - **Deliverables:** A documented HTTP subset with request and response limits, timeout behavior, and upstream constraints.
  - **Acceptance:** Review the subset, limits, proof constraints, and failure behavior against pinned upstream evidence. On the approved runner, compile and run the pinned upstream TCP loopback test with proofs enabled. The merged prerequisite workflow passes checksum validation, the upstream `cat` smoke, and `//tests/library/net:sockets_test` theorem/verdict checks.

- [x] **FANG-005: Implement a bounded HTTP exchange** — Done
  - **Objective:** Support a minimal HTTP request and response exchange.
  - **Scope:** Connection handling, request parsing, and response writing for the verified subset.
  - **Dependencies:** FANG-004.
  - **Deliverables:** A minimal runtime, documentation of protocol behavior and limits, and exchange and rejection tests.
  - **Acceptance:** On GitHub-hosted `ubuntu-24.04`, the proof-enabled pinned Rattle protocol and loopback targets pass, and documentation CI passes. The [exchange run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50554801370), [Rattle prerequisite run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50554801394), and [docs run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50554801373) passed for PR #5, merged as `0eff458c2d02fbb7e6e6fe998bc73b0f134114f4`.

### Phase 3: Routing and handlers

- [x] **FANG-006: Verify consumption by a Rattle application** — Done
  - **Objective:** Make the runtime consumable by a separate Rattle project.
  - **Scope:** Verify a checkout-based Bazel build against the selected Rattle revision without requiring a Fang registry entry. HTTP runtime behavior remains in FANG-005.
  - **Dependencies:** FANG-005.
  - **Deliverables:** The [checkout-based dependency mechanism](docs/STATUS.md#checkout-based-consumer-verification) and a [separate consumer module](tests/consumer/MODULE.bazel) built by the [Linux workflow](.github/workflows/exchange.yml).
  - **Acceptance:** On GitHub-hosted `ubuntu-24.04`, the proof-enabled Bazel 9.3.1 consumer build links an executable against the Fang checkout and verifies its artifact. The [consumer job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50556081441/job/155995677141), [Rattle prerequisite run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50556081465), and [docs run](https://github.com/hvckfy/Rattle-Fang/actions/runs/50556081498) passed for PR #7, merged as `48d0cbfcc4c04aeadc935632854a09a34fd8291a`.

- [x] **FANG-007: Route requests to registered handlers** — Done
  - **Objective:** Let Rattle applications respond to requests through registered handlers.
  - **Scope:** Method and path matching, handler access to request data, and response construction.
  - **Dependencies:** FANG-006.
  - **Deliverables:** Ordered exact-match routes, a [handler contract](docs/DESIGN.md#routing-and-handlers-implemented-api-not-stable), and a [dependent application loopback test](tests/consumer/routing.rt).
  - **Acceptance:** On GitHub-hosted `ubuntu-24.04`, the proof-enabled dependent consumer test verifies matched and unmatched dispatch, handler data and responses, ordering, HEAD framing, CONNECT rejection, invalid requests, and limits. The [consumer job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50559359664/job/156006136016), [exchange job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50559359664/job/156006136243), and [pinned prerequisite job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50559359646/job/156006136035) passed. PR #8 merged as `aa62d5f20c7dc431edde0892a99bc438736e107e`.

### Phase 4: Middleware and error handling

- [x] **FANG-008: Compose middleware and handle failures** — Done
  - **Objective:** Compose shared request processing and give failures consistent, safe defaults.
  - **Scope:** Middleware composition and ordering, explicit error handling, and safe default client-facing errors.
  - **Dependencies:** FANG-007.
  - **Deliverables:** Middleware and error handling behavior, documented guarantees and defaults, and integration and regression tests.
  - **Acceptance:** The proof-enabled [dependent consumer job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50559359664/job/156006136016) verifies ordered short-circuiting, all-continue dispatch, middleware and handler failures, safe fixed 500 responses in both HTTP versions, sensitive-data omission, and HEAD framing. The [documentation job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50559359635/job/156006135772), exchange job, and pinned prerequisite job passed. PR #8 merged as `aa62d5f20c7dc431edde0892a99bc438736e107e`.

### Phase 5: Examples, guides, and release

- [x] **FANG-009: Verify the example and getting-started guide** — Done
  - **Objective:** Demonstrate the smallest usable Fang application workflow.
  - **Scope:** A realistic application and a short guide to verified behavior and its limitations.
  - **Dependencies:** FANG-008.
  - **Deliverables:** An executable example and an accurate getting-started guide.
  - **Acceptance:** On GitHub-hosted `ubuntu-24.04`, the proof-enabled consumer job executes `//:health_example_test`, which sends a loopback request through the checkout-based Fang module and asserts the exact response. The [consumer job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50560839371/job/156010804541), [exchange job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50560839371/job/156010804197), [pinned prerequisite job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50560839328/job/156010804047), and [documentation job](https://github.com/hvckfy/Rattle-Fang/actions/runs/50560839352/job/156010804191) passed. PR #9 merged as `74ad31617bb0b3b3a7457cbf6b3067d1f316046a`.

- [ ] **FANG-010: Produce a reproducible tagged release** — In progress; publication blocked
  - **Objective:** Release the verified MVP through remote Linux CI alone.
  - **Scope:** Publish only the source archive and SHA-256 manifest for `v0.1.0`, without compiler binaries or a registry package.
  - **Dependencies:** FANG-009, the approved [Apache License 2.0](LICENSE), authorization for hosted publication of `v0.1.0`, and an active repository tag-protection rule that restricts creation to an authorized publisher and prevents the tag from being updated or deleted. Publication authorization and license approval are granted; the required protection is not verified.
  - **Deliverables:** A tagged release produced by the [hosted workflow](.github/workflows/release.yml) and [hosted reproduction instructions](CONTRIBUTING.md#reproduce-the-source-release).
  - **Acceptance:** Remote Linux CI produces and reproduces the release from its tag. Review confirms all MVP conditions are met.

## MVP non-goals

- Production readiness or support guarantees for Fang or Rattle.
- Compatibility with Rust frameworks or packages.
- Desktop, mobile, or graphical interfaces.
- Hosting, deployment orchestration, or managed services.
- Public API stability before the MVP is complete.
- macOS builds.

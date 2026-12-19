# Contributing to Fang

Follow the [project standards](AGENTS.md). Write code and documentation in English. The [project plan](PLAN.md#phase-1-remote-linux-ci-baseline) defines the work that must precede the Fang implementation.

The [documentation workflow](.github/workflows/docs.yml) runs on pull requests and pushes to `master` using GitHub-hosted `ubuntu-24.04`. Use single-line inline links to exact-case tracked file paths. Enclose destinations containing spaces in angle brackets. Destinations can contain balanced parentheses and take an optional quoted or parenthesized title. For fragment targets, use plain ATX headings with or without closing `#` markers.

The checker skips links and headings inside backtick and tilde fences at the top level, in explicitly marked blockquotes, and in a single list item with space-indented continuation lines. It also checks final newlines and trailing whitespace. It does not fetch external links, parse all Markdown syntax, or run the Rattle toolchain.

## Prepare a change

1. Select the corresponding task in [PLAN.md](PLAN.md). Confirm its scope, dependencies, and acceptance criteria before starting.
2. Create a task branch named `<type>/<task-id>-<description>`. Use `feat`, `fix`, `refactor`, `docs`, `test`, `ci`, `perf`, or `chore` as the type and a short, hyphenated description.
3. Keep the change coherent and preserve unrelated work. Update affected tests, documentation, and roadmap entries. Leave unfinished tasks unchecked.
4. Review the complete diff against the project standards. Exclude secrets, temporary files, unrelated edits, and generated artifacts.

## Submit and merge

1. Commit using [Conventional Commits](https://www.conventionalcommits.org/), such as `docs: clarify the CI baseline`. Push the task branch and open a pull request.
2. In the pull request, reference the roadmap task. Explain the change and report applicable tests and checks with actual results or reasons they did not run. Run required checks only on approved remote Linux CI.
3. Merge only after acceptance criteria, required review, and applicable CI checks are satisfied. Never bypass branch protections or force-push shared history. Do not perform other destructive history operations without approval.
4. Remove the task branch after merge.

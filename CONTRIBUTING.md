# Contributing to Fang

Follow the [project standards](AGENTS.md). Write code and documentation in English. Fang contains documentation only and has no CI workflow. The [project plan](PLAN.md) defines the work that must precede the Fang implementation.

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

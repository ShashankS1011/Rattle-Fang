"""Select pull request checks from the Git merge-base diff."""

import argparse
import os
import re
import subprocess
from pathlib import Path


def classify(paths):
    checks = dict.fromkeys(("exchange", "consumer", "baseline", "release"), False)
    for path in paths:
        if path == ".github/workflows/rattle-baseline.yml":
            checks["baseline"] = True
        elif path in {".github/workflows/release.yml", "scripts/package-source.sh", "LICENSE"}:
            checks["release"] = True
        elif path.rsplit("/", 1)[-1] == ".gitattributes":
            # Attributes can affect both checkout and archive contents.
            checks.update(exchange=True, consumer=True, release=True)
        elif (
            path.startswith("site/")
            or path.lower().endswith((".md", ".mdx"))
            or path
            in {
                ".github/workflows/docs.yml",
                ".github/workflows/docs-site.yml",
                "scripts/check-docs.py",
                "scripts/test-check-docs.py",
            }
        ):
            continue
        elif path.startswith("tests/consumer/"):
            checks.update(consumer=True, release=True)
        elif path.startswith("tests/"):
            checks.update(exchange=True, release=True)
        else:
            # The consumer depends on the root Fang module. Check unknown paths too.
            checks.update(exchange=True, consumer=True, release=True)
    return checks


def readme_rattle_sample(revision):
    """Return the sole sample recognized by the consumer, or None if ambiguous."""
    result = subprocess.run(
        ["git", "show", f"{revision}:README.md"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    if result.returncode:
        return None
    try:
        text = result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return None

    # Match Path.read_text() newline handling in the consumer before applying
    # the same literal delimiters used by check-app-example.py.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    marker = "```rattle\n"
    if text.count(marker) != 1:
        return None

    sample = text.split(marker, 1)[1].split("```", 1)
    if len(sample) != 2:
        return None
    return marker + sample[0] + "```"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    args = parser.parse_args()
    if not all(re.fullmatch(r"[0-9a-f]{40}", sha) for sha in (args.base, args.head)):
        parser.error("base and head must be full commit SHAs")

    # Report both names for renames, including moves between source and docs.
    diff = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--no-renames", f"{args.base}...{args.head}", "--"],
        check=True,
        stdout=subprocess.PIPE,
    )
    paths = [os.fsdecode(path) for path in diff.stdout.split(b"\0") if path]
    checks = classify(paths)
    if "README.md" in paths and (
        (sample := readme_rattle_sample(args.base)) is None
        or sample != readme_rattle_sample(args.head)
    ):
        # If either sample is missing or ambiguous, retain the expensive checks.
        checks.update(exchange=True, consumer=True, release=True)
    outputs = "".join(f"{name}={str(value).lower()}\n" for name, value in checks.items())
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as file:
        file.write(outputs)
    print(outputs, end="")


if __name__ == "__main__":
    main()

"""Exercise CI path classification against exact commits in a Git fixture."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CLASSIFIER = Path(__file__).with_name("classify-ci-changes.py").resolve()
CHECKS = ("exchange", "consumer", "baseline", "release")


class ClassifierTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.output = self.root / "job-output"
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.write("src/old.rt")
        self.common = self.commit()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=CI", "-c", "user.email=ci@example.invalid", *args],
            cwd=self.repo,
            text=True,
        ).strip()

    def write(self, path):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("fixture\n", encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "Fixture")
        return self.git("rev-parse", "HEAD")

    def run_classifier(self, base, head):
        self.output.unlink(missing_ok=True)
        return subprocess.run(
            [sys.executable, "-I", CLASSIFIER, base, head],
            cwd=self.repo,
            env={**os.environ, "GITHUB_OUTPUT": str(self.output)},
            capture_output=True,
            text=True,
        )

    def assert_outputs(self, base, head, *enabled):
        result = self.run_classifier(base, head)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = "".join(f"{name}={'true' if name in enabled else 'false'}\n" for name in CHECKS)
        self.assertEqual(self.output.read_text(encoding="utf-8"), expected)

    def test_path_policy(self):
        for paths, enabled in [
            (("PLAN.md", "notes.MDX", "docs/diagram.svg", ".github/workflows/docs.yml",
              "docs/notes\n.github/workflows/rattle-baseline.yml",
              "scripts/check-docs.py", "scripts/test-check-docs.py"), ()),
            (("src/new.rt", "README.md"), ("exchange", "consumer")),
            (("BUILD.bazel", "MODULE.bazel", ".bazelversion"), ("exchange", "consumer")),
            (("tests/consumer/BUILD.bazel",), ("consumer",)),
            (("tests/BUILD.bazel", "tests/exchange.rt"), ("exchange",)),
            (("build/new rule\nname.bzl",), ("exchange", "consumer")),
            ((".github/workflows/rattle-baseline.yml",), ("baseline",)),
            ((".github/workflows/release.yml",), ("release",)),
            (("scripts/package-source.sh",), ("release",)),
            (("LICENSE",), ("release",)),
            ((".gitattributes",), ("exchange", "consumer", "release")),
            (("docs/.gitattributes",), ("exchange", "consumer", "release")),
            ((".github/workflows/rattle-baseline.yml", "tests/consumer/new.rt", "LICENSE"),
             ("consumer", "baseline", "release")),
        ]:
            with self.subTest(paths=paths):
                self.git("checkout", "-q", "--detach", self.common)
                for path in paths:
                    self.write(path)
                self.assert_outputs(self.common, self.commit(), *enabled)

    def test_uses_merge_base_and_exact_head(self):
        self.write("src/base-only.rt")
        base = self.commit()
        self.git("checkout", "-q", "--detach", self.common)
        self.write("docs/only.md")
        head = self.commit()
        self.write("src/later.rt")
        self.commit()
        self.assert_outputs(base, head)

    def test_cross_category_rename(self):
        (self.repo / "docs").mkdir()
        self.git("mv", "src/old.rt", "docs/old.md")
        self.assert_outputs(self.common, self.commit(), "exchange", "consumer")

    def test_no_changes(self):
        self.assert_outputs(self.common, self.common)

    def test_invalid_or_unavailable_commit_writes_no_outputs(self):
        for sha in ("HEAD", "0" * 40):
            with self.subTest(sha=sha):
                result = self.run_classifier(self.common, sha)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()

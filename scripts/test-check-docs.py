"""Exercise the documentation checker in a temporary Git repository."""

import subprocess
import sys
import tempfile
from pathlib import Path


checker = Path(__file__).with_name("check-docs.py").resolve()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root / "Guide.md").write_text("# Getting started\n", encoding="utf-8")
    page = root / "README.md"
    page.touch()
    subprocess.run(["git", "add", "Guide.md", "README.md"], cwd=root, check=True)
    for link, diagnostic in [
        ("Guide.md#getting-started", None),
        ("guide.md#getting-started", "no tracked file guide.md"),
        ("Guide.md#Getting-Started", "missing heading Guide.md#Getting-Started"),
    ]:
        page.write_text(f"[Guide]({link})\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", checker], cwd=root, text=True, capture_output=True
        )
        if diagnostic is None:
            result.check_returncode()
        elif result.returncode != 1 or diagnostic not in result.stderr:
            raise SystemExit(f"Unexpected result for {link}: {result}")
        print(f"PASS {link}")

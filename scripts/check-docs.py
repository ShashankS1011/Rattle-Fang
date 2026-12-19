"""Check inline repository links and plain ATX headings used in Fang documentation."""

import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


def destinations(line):
    for label in re.finditer(r"\[[^\]]*\]\(", line):
        start = label.end()
        depth = 1
        for index in range(start, len(line)):
            char = line[index]
            if char.isspace():
                break
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    yield line[start:index]
                    break


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    files = set(tracked) - {""}
    headings = {}
    links = []
    errors = []
    for name in sorted(files):
        if not name.endswith(".md"):
            continue
        anchors = headings[name] = set()
        path = Path(name)
        if path.is_symlink():
            errors.append(f"{name}: Markdown must be a regular file")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            errors.append(f"{name}: missing final newline")
        fence = ""
        for number, line in enumerate(text.splitlines(), 1):
            if line.rstrip() != line:
                errors.append(f"{name}:{number}: trailing whitespace")
            marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
            if fence:
                if marker and marker[1].startswith(fence) and not marker[2].strip():
                    fence = ""
                continue
            if marker and (marker[1][0] == "~" or "`" not in marker[2]):
                fence = marker[1]
                continue
            heading = re.fullmatch(r"#{1,6}\s+(.+)", line)
            if heading:
                slug = re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-")
                anchor = slug
                suffix = 0
                while anchor in anchors:
                    suffix += 1
                    anchor = f"{slug}-{suffix}"
                anchors.add(anchor)
            for destination in destinations(line):
                url = urlsplit(destination)
                if not url.scheme and not url.netloc:
                    links.append((name, number, url))

    for name, number, url in links:
        target = name
        if url.path:
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(url.path)))
        if target not in files:
            errors.append(f"{name}:{number}: no tracked file {target}")
        elif url.fragment and unquote(url.fragment) not in headings.get(target, set()):
            errors.append(f"{name}:{number}: missing heading {target}#{url.fragment}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(headings)} Markdown files and {len(links)} repository links; no errors.")


if __name__ == "__main__":
    main()

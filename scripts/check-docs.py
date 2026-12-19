"""Check inline repository links and plain ATX headings used in Fang documentation."""

import posixpath
import re
import string
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK_END = re.compile(r'''[ \t]+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\))?[ \t]*\)''')
ESCAPE = re.compile(r"\\([" + re.escape(string.punctuation) + r"])")
BACKTICKS = re.compile(r"`+")


def link_target(line, start):
    while start < len(line) and line[start] in " \t":
        start += 1
    depth = 1
    index = start
    while index < len(line):
        char = line[index]
        if ESCAPE.match(line, index):
            index += 2
            continue
        if char.isspace():
            end = LINK_END.match(line, index)
            if depth == 1 and end:
                return line[start:index], end.end()
            break
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return line[start:index], index + 1
        index += 1
    return None


def destinations(line):
    depth = 0
    index = 0
    while index < len(line):
        char = line[index]
        index += 1
        if char == "\\" and index < len(line) and line[index] in string.punctuation:
            index += 1
        elif char == "`":
            opener = BACKTICKS.match(line, index - 1)
            index = opener.end()
            for closer in BACKTICKS.finditer(line, index):
                if closer[0] == opener[0]:
                    index = closer.end()
                    break
        elif char == "[":
            depth += 1
        elif char == "]" and depth:
            depth -= 1
            if line.startswith("(", index):
                target = link_target(line, index + 1)
                if target:
                    destination, index = target
                    yield ESCAPE.sub(r"\1", destination)


def prose(lines):
    fence = ""
    list_indent = 0
    previous_depth = 0
    for number, line in enumerate(lines, 1):
        if fence:
            container = re.match(rf"(?: {{0,3}}>[ \t]?){{{fence_depth}}}", line)
            if container:
                body = line[container.end():]
                if not body.strip() or body.startswith(" " * fence_indent):
                    if re.fullmatch(
                        rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*", body[fence_indent:]
                    ):
                        fence = ""
                    continue
            fence = ""
        prefix = re.match(r"(?: {0,3}>[ \t]?)*", line)[0]
        depth = prefix.count(">")
        body = line[len(prefix):]
        if depth != previous_depth:
            list_indent = 0
        previous_depth = depth
        item = re.match(r" {0,3}(?:[-+*]|\d{1,9}[.)]) {1,4}(?=\S)", body)
        if item:
            list_indent = item.end()
        elif body.strip() and not body.startswith(" " * list_indent):
            list_indent = 0
        content = body[list_indent:]
        marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", content)
        if marker and (marker[1][0] == "~" or "`" not in marker[2]):
            fence = marker[1]
            fence_depth, fence_indent = depth, list_indent
        else:
            yield number, content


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
        lines = text.splitlines()
        for number, line in enumerate(lines, 1):
            if line.rstrip() != line:
                errors.append(f"{name}:{number}: trailing whitespace")
        for number, line in prose(lines):
            heading = re.fullmatch(r" {0,3}#{1,6}[ \t]+(.+?)\s*", line)
            if heading:
                title = re.sub(r"[ \t]+#+$", "", heading[1])
                slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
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

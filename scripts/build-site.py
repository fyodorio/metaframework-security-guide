#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Stage the guide's Markdown for the static site, without changing the sources.

The repository is the source of truth and stays readable on GitHub as it is.
This script copies the pages into a staging directory that the site generator
(see mkdocs.yml) builds from, and adapts only the copy:

  - README.md is left out: index.md is the site's home page.
  - data/README.md is staged as data/index.md, so it is served at data/.
  - Links to files that are not pages (data/*.toml, LICENSE, scripts/...) point
    to those files on GitHub instead of being served raw from the site.
  - Every heading gets an explicit id equal to the anchor GitHub generates for
    it, so links such as checklist.md#mfs-entry-... behave the same on GitHub
    and on the site whatever slug rules the generator uses.

Checks, all of which fail the run:
  - every relative link resolves to a file in the repository;
  - every link with a fragment (#...) to a page names a heading on that page.

Usage:
  python3 scripts/build-site.py                      # stage into .site-src/
  python3 scripts/build-site.py --out DIR --ref main # choose output and git ref

Requires Python 3.11+ and nothing else.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import shutil
import sys
import unicodedata
from urllib.parse import unquote

ROOT = pathlib.Path(__file__).resolve().parent.parent
# GitHub Actions names the repository it runs in, so links follow a transfer.
REPO_URL = "https://github.com/" + os.environ.get(
    "GITHUB_REPOSITORY", "fyodorio/metaframework-security-guide")

# Repository path -> staged path, for every page published on the site.
def pages() -> dict[str, str]:
    found = sorted(ROOT.glob("*.md")) + sorted(ROOT.glob("risk-areas/*.md"))
    staged = {p.relative_to(ROOT).as_posix(): p.relative_to(ROOT).as_posix()
              for p in found if p.name != "README.md"}
    staged["data/README.md"] = "data/index.md"
    return staged


FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
# Inline links and images: [text](target) / ![alt](target), target without spaces.
LINK = re.compile(r"(!?\[(?:[^\[\]]|\[[^\]]*\])*\])\(([^)\s]+)\)")


def heading_text(raw: str) -> str:
    """The plain text GitHub derives an anchor from."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", raw)  # links -> their text
    text = re.sub(r"<[^>]+>", "", text)                     # inline HTML
    return text.replace("`", "").replace("*", "")


def github_slug(text: str) -> str:
    """GitHub's heading anchor: lower-case, punctuation dropped, spaces to hyphens."""
    text = unicodedata.normalize("NFC", text).strip().lower()
    text = "".join(c for c in text if c in " -_" or unicodedata.category(c)[0] in "LNM")
    return text.replace(" ", "-")


def lines_outside_fences(lines: list[str]):
    """Yield (index, line) for lines that are not inside fenced code blocks."""
    fenced = False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield i, line


def anchors(lines: list[str]) -> tuple[dict[int, str], set[str]]:
    """Heading line index -> anchor, and the set of anchors, numbered like GitHub."""
    seen: dict[str, int] = {}
    by_line: dict[int, str] = {}
    for i, line in lines_outside_fences(lines):
        m = HEADING.match(line)
        if not m:
            continue
        slug = github_slug(heading_text(m.group(2)))
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        by_line[i] = slug if n == 0 else f"{slug}-{n}"
    return by_line, set(by_line.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(ROOT / ".site-src"),
                        help="staging directory (replaced on every run)")
    parser.add_argument("--ref", default="main",
                        help="git ref that links to non-page files point at")
    args = parser.parse_args()

    out = pathlib.Path(args.out).resolve()
    if out == ROOT or ROOT.is_relative_to(out):
        parser.error("--out must not contain the repository")
    staged = pages()
    blob = f"{REPO_URL}/blob/{args.ref}/"

    sources = {src: (ROOT / src).read_text(encoding="utf-8").splitlines() for src in staged}
    page_anchors = {src: anchors(lines) for src, lines in sources.items()}
    errors: list[str] = []

    def rewrite(src: str, target: str) -> str:
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
            return target  # absolute URL, mailto:, ...
        path, _, fragment = target.partition("#")
        if not path:  # same-page anchor
            dest = src
        else:
            dest = (pathlib.PurePosixPath(src).parent / unquote(path)).as_posix()
            dest = pathlib.PurePosixPath(*_normalise(dest)).as_posix()
            if not (ROOT / dest).exists():
                errors.append(f"{src}: link to missing file {target}")
                return target
        if dest not in staged:
            # Not a page: link to the file on GitHub (a directory gets /tree/).
            url = blob + dest
            if (ROOT / dest).is_dir():
                url = url.replace("/blob/", "/tree/", 1)
            return url + (f"#{fragment}" if fragment else "")
        if fragment and fragment not in page_anchors[dest][1]:
            errors.append(f"{src}: link to missing heading {target}")
        if not path:
            return target
        rel = _relative(staged[src], staged[dest])
        return rel + (f"#{fragment}" if fragment else "")

    if out.exists():
        shutil.rmtree(out)
    for src, lines in sources.items():
        by_line, _ = page_anchors[src]
        result = list(lines)
        for i, line in lines_outside_fences(lines):
            line = LINK.sub(lambda m: f"{m.group(1)}({rewrite(src, m.group(2))})", line)
            if i in by_line:
                line = f"{line.rstrip()} {{ #{by_line[i]} }}"
            result[i] = line
        dest = out / staged[src]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("\n".join(result) + "\n", encoding="utf-8")

    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"staged {len(staged)} pages into {out}")
    return 0


def _normalise(path: str) -> list[str]:
    parts: list[str] = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return parts


def _relative(from_page: str, to_page: str) -> str:
    """Relative link from one staged page to another."""
    up = len(pathlib.PurePosixPath(from_page).parts) - 1
    return "../" * up + to_page


if __name__ == "__main__":
    sys.exit(main())

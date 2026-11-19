#!/usr/bin/env python3
"""Export a reading copy of the book for the static site that publishes it.

    python tools/export_pages.py <target-dir>

The site renders every `name.md` to `name/index.html` and puts `../` in front of relative links. It does not rewrite
links between Markdown files, so this export does: a link to `name.md` becomes `name/`. The table of contents
(`book/README.md`) is written as `contents.md`. Every chapter and appendix gets a line with links to the previous
page, the contents and the next page. `index.html` sends the visitor to the contents.

Markdown files that an earlier export left in the target directory are deleted first.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent / "book"
REPOSITORY = "https://github.com/flcl42/cavemen-eth-pq-p2p"

MD_LINK = re.compile(r"\]\(([^)\s/:#]+)\.md\)")
REPO_PATHS = re.compile(r"^Experiments: `\.\./experiments/`\..*$", re.M)

INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url=contents/">
<title>{title}</title>
</head>
<body>
<p><a href="contents/">{title}: contents</a></p>
</body>
</html>
"""


def page(stem: str) -> str:
    return "contents" if stem == "README" else stem


def title_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def for_site(text: str) -> str:
    """Point links at rendered pages, and the paths into the repository at the repository itself."""
    text = MD_LINK.sub(lambda m: f"]({page(m.group(1))}/)", text)
    return REPO_PATHS.sub(f"The experiments, the sources and the research notes are in the repository: <{REPOSITORY}>.",
                          text)


def write(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    for old in target.glob("*.md"):
        old.unlink()

    contents = "[Contents](contents/)"
    pages = sorted(BOOK.glob("[0-9][0-9]-*.md")) + sorted(BOOK.glob("[A-G]-*.md"))
    for i, path in enumerate(pages):
        links = [contents]
        if i > 0:
            links.insert(0, f"[← {title_of(pages[i - 1])}]({pages[i - 1].stem}/)")
        if i + 1 < len(pages):
            links.append(f"[{title_of(pages[i + 1])} →]({pages[i + 1].stem}/)")
        nav = " · ".join(links)
        body = for_site(path.read_text(encoding="utf-8")).rstrip()
        write(target / path.name, f"{nav}\n\n{body}\n\n---\n\n{nav}")

    write(target / "contents.md", for_site((BOOK / "README.md").read_text(encoding="utf-8")))
    write(target / "BOOK.md", f"{contents}\n\n" + for_site((BOOK / "BOOK.md").read_text(encoding="utf-8")))
    write(target / "index.html", INDEX.format(title=title_of(BOOK / "README.md")))
    print(f"exported {len(pages) + 2} pages to {target}")


if __name__ == "__main__":
    main()

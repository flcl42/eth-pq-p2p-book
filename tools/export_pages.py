#!/usr/bin/env python3
"""Export a reading copy of the book for the static site that publishes it.

    python tools/export_pages.py <target-dir>

The site renders every `name.md` to `name/index.html` and puts `../` in front of relative links. It does not rewrite
links between Markdown files, so this export does: a link to `name.md` becomes `name/`. The table of contents
(`book/README.md`) is written as `contents.md`. Every chapter and appendix gets a line with links to the previous
page, the contents and the next page. `index.html` sends the visitor to the contents.

The site's renderer knows nothing about Mermaid, so every ```mermaid block is written as a `<pre class="mermaid">`
element, and a page that has such blocks gets a short script that loads the Mermaid library from the jsDelivr CDN and
draws them: in the colours of the page's theme, again when the reader switches the theme, and only when a diagram
comes near the visible part of the page (the one-page copy of the book has hundreds). A click on a diagram that was
shrunk to fit the column shows it in full size. Without JavaScript the reader sees the source of the diagram.

The site has no outline, so every page with at least two `## ` sections gets a list of links to them just before the
first one, and `BOOK.md` gets the same list inside every chapter. Each section heading is preceded by an explicit
`<div id="sec-...">` anchor, because the ids that the site computes for headings are not stable enough to link to.
The sources in `book/` are not changed.

Chapters were renumbered twice after the first publication. For every address in OLD_PAGES the export writes a small
page that sends the visitor, and a link to a section in it, to the chapter's present address.

Markdown files that an earlier export left in the target directory are deleted first.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent / "book"
REPOSITORY = "https://github.com/flcl42/eth-pq-p2p-book"

MERMAID = "11.17.2"  # keep in step with tools/check_diagrams.py, which renders the diagrams with the same version

# A picture of the book. The site sets no width for pictures, so the export writes the tag with a limit itself.
FIGURE = re.compile(r"!\[([^\]]*)\]\((figures/[\w.-]+)\)")
MD_LINK = re.compile(r"\]\(([^)\s/:#]+)\.md\)")
MERMAID_BLOCK = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
SECTION_NUMBER = re.compile(r"^([0-9]+|[A-G])\.([0-9]+)\b")
CHAPTER_HEADING = re.compile(r"^(?:Chapter ([0-9]+)|Appendix ([A-G]))\.")
REPO_PATHS = re.compile(r"^Experiments: `\.\./experiments/`\..*$", re.M)

# Addresses that chapters had before they were renumbered (27 November and 3 December 2026). The name after the number
# finds the present chapter. When a chapter gets a new number again, add its old address here.
OLD_PAGES = """
34-pq-channels-and-identity 35-pq-transactions 36-pq-data-availability 37-migration 38-decision-catalogue
39-open-problems 40-laboratory
37-pq-channels-and-identity 38-pq-transactions 39-pq-data-availability 40-migration 41-decision-catalogue
42-open-problems 43-laboratory
""".split()

MOVED = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}</title>
<script>location.replace("../{new}/" + location.hash.replace(/^#sec-{old_number}-/, "#sec-{new_number}-"));</script>
<noscript><meta http-equiv="refresh" content="0; url=../{new}/"></noscript>
</head>
<body>
<p>This chapter has moved: <a href="../{new}/">{title}</a></p>
</body>
</html>
"""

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


DRAW = """<style>
pre.mermaid{text-align:center}
pre.mermaid.drawn{background:none;padding:0}
pre.mermaid.shrunk{cursor:zoom-in}
pre.mermaid.full{cursor:zoom-out;text-align:left}
</style>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@__VERSION__/dist/mermaid.esm.min.mjs";
const root = document.documentElement;
const blocks = [...document.querySelectorAll("pre.mermaid")];
let serial = 0;
let chain = Promise.resolve();
function setup() {
  const dark = root.getAttribute("data-theme") === "dark";
  mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme: dark ? "dark" : "default" });
}
async function draw(block) {
  const id = "mermaid-" + serial++;
  try {
    const { svg } = await mermaid.render(id, block.dataset.source);
    block.innerHTML = svg;
    block.classList.add("drawn");
    block.classList.remove("full");
    const drawn = block.querySelector("svg");
    const natural = drawn.viewBox.baseVal.width;
    block.classList.toggle("shrunk", drawn.getBoundingClientRect().width < 0.95 * natural);
  } catch (error) {
    block.textContent = block.dataset.source;
    document.getElementById("d" + id)?.remove();
  }
}
const queue = (block) => { chain = chain.then(() => draw(block)); };
setup();
const near = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (entry.isIntersecting) { near.unobserve(entry.target); queue(entry.target); }
  }
}, { rootMargin: "1000px" });
for (const block of blocks) {
  block.dataset.source = block.textContent;
  near.observe(block);
  block.addEventListener("click", () => {
    const drawn = block.querySelector("svg");
    if (!drawn || !(block.classList.contains("shrunk") || block.classList.contains("full"))) return;
    const full = block.classList.toggle("full");
    block.classList.toggle("shrunk", !full);
    drawn.style.width = full ? drawn.viewBox.baseVal.width + "px" : "";
    drawn.style.maxWidth = full ? "none" : drawn.viewBox.baseVal.width + "px";
  });
}
new MutationObserver(() => {
  setup();
  blocks.filter((block) => block.classList.contains("drawn")).forEach(queue);
}).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
</script>
""".replace("__VERSION__", MERMAID)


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
    text = FIGURE.sub(lambda m: f'<img src="{m.group(2)}" alt="{html.escape(m.group(1))}" '
                                'style="max-width:100%;height:auto">', text)
    return REPO_PATHS.sub(f"The experiments, the sources and the research notes are in the repository: <{REPOSITORY}>.",
                          text)


def with_diagrams(text: str) -> str:
    """Write every Mermaid block as an element that the script in DRAW finds, and add that script to the page."""
    text, count = MERMAID_BLOCK.subn(
        lambda m: f'<pre class="mermaid">\n{html.escape(m.group(1).rstrip(), quote=False)}\n</pre>', text)
    return f"{text.rstrip()}\n\n{DRAW}" if count else text


def section_headings(lines: list[str]) -> list[int]:
    """Return the indexes of the lines that start a second-level heading, ignoring fenced code blocks."""
    found, fenced = [], False
    for i, line in enumerate(lines):
        if line.lstrip(" ").startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## ") and line[3:].strip():
            found.append(i)
    return found


def section_id(heading: str, key: str, used: set[str]) -> str:
    """Make an id that is unique in `used`: from the section number if there is one, else from the heading text."""
    number = SECTION_NUMBER.match(heading)
    if number:
        base = f"sec-{number.group(1)}-{number.group(2)}"
    else:
        base = f"sec-{key}-{re.sub('[^a-z0-9]+', '-', heading.lower()).strip('-') or 'x'}"
    name, n = base, 2
    while name in used:
        name, n = f"{base}-{n}", n + 1
    used.add(name)
    return name


def section_list(headings: list[str], ids: list[str]) -> list[str]:
    """Write the links to the sections: a bullet list, or one line when the headings are very short."""
    links = [f"[{h}](#{i})" for h, i in zip(headings, ids)]
    if sum(map(len, headings)) / len(headings) < 6:
        return ["**Sections:** " + " · ".join(links)]
    return ["**Sections**", ""] + [f"- {link}" for link in links]


def with_sections(text: str, key: str, used: set[str]) -> str:
    """Put an anchor before every `## ` heading of one page, and the list of links before the first one."""
    lines = text.split("\n")
    at = section_headings(lines)
    if len(at) < 2:
        return text
    headings = [lines[i][3:].strip() for i in at]
    ids = [section_id(h, key, used) for h in headings]
    out: list[str] = []
    for i, line in enumerate(lines):
        if i in at:
            if out and out[-1].strip():
                out.append("")
            if i == at[0]:
                out += section_list(headings, ids) + [""]
            out += [f'<div id="{ids[at.index(i)]}"></div>', ""]
        out.append(line)
    return "\n".join(out)


def page_key(heading: str, number: int) -> str:
    """Name a part of BOOK.md for the ids: the chapter number or appendix letter, else `p<number>`."""
    found = CHAPTER_HEADING.match(heading)
    if found:
        return found.group(2) or found.group(1).zfill(2)
    return "00" if heading.startswith("Preface") else f"p{number}"


def book_with_sections(text: str) -> str:
    """Add the section anchors and lists to the preface, every chapter and every appendix of the one-file book.

    A part starts at the `# ` title of a chapter, an appendix or the preface. Other first-level headings (the two
    parts of the chapter on open problems) stay inside their chapter, as on the chapter's own page.
    """
    lines, fenced, starts = text.split("\n"), False, []
    for i, line in enumerate(lines):
        if line.lstrip(" ").startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("# ") and (CHAPTER_HEADING.match(line[2:]) or line.startswith("# Preface")):
            starts.append(i)
    bounds = sorted({0, *starts, len(lines)})
    used: set[str] = set()
    parts = []
    for n, (a, b) in enumerate(zip(bounds, bounds[1:]), 1):
        part = lines[a:b]
        heading = part[0][2:].strip() if part[0].startswith("# ") else ""
        parts.append(with_sections("\n".join(part), page_key(heading, n), used))
    return "\n".join(parts)


def write_moved(target: Path, pages: list[Path]) -> None:
    """Write a page at every old address that leads to the chapter's present address."""
    present = {path.stem.split("-", 1)[1]: path for path in pages}
    current = {path.stem for path in pages}
    for old in OLD_PAGES:
        number, name = old.split("-", 1)
        if name not in present or old in current:
            sys.exit(f"OLD_PAGES: {old} has no present chapter, or is a present chapter itself")
        new = present[name]
        (target / old).mkdir(exist_ok=True)
        (target / old / "index.html").write_text(
            MOVED.format(title=html.escape(title_of(new)), new=new.stem, old_number=number,
                         new_number=new.stem.split("-", 1)[0]), encoding="utf-8", newline="\n")


def write(path: Path, text: str) -> None:
    path.write_text(with_diagrams(text).rstrip() + "\n", encoding="utf-8", newline="\n")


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
        body = with_sections(body, path.name.split("-")[0], set())
        write(target / path.name, f"{nav}\n\n{body}\n\n---\n\n{nav}")

    write(target / "contents.md", for_site((BOOK / "README.md").read_text(encoding="utf-8")))
    write(target / "BOOK.md", f"{contents}\n\n" + book_with_sections(
        for_site((BOOK / "BOOK.md").read_text(encoding="utf-8"))))
    write(target / "index.html", INDEX.format(title=title_of(BOOK / "README.md")))
    write_moved(target, pages)
    (target / "figures").mkdir(exist_ok=True)
    for figure in sorted((BOOK / "figures").glob("*.svg")):
        shutil.copyfile(figure, target / "figures" / figure.name)
    print(f"exported {len(pages) + 2} pages to {target}")


if __name__ == "__main__":
    main()

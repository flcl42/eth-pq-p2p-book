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

Markdown files that an earlier export left in the target directory are deleted first.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent / "book"
REPOSITORY = "https://github.com/flcl42/cavemen-eth-pq-p2p"

MERMAID = "11.17.2"  # keep in step with tools/check_diagrams.py, which renders the diagrams with the same version

MD_LINK = re.compile(r"\]\(([^)\s/:#]+)\.md\)")
MERMAID_BLOCK = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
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
    return REPO_PATHS.sub(f"The experiments, the sources and the research notes are in the repository: <{REPOSITORY}>.",
                          text)


def with_diagrams(text: str) -> str:
    """Write every Mermaid block as an element that the script in DRAW finds, and add that script to the page."""
    text, count = MERMAID_BLOCK.subn(
        lambda m: f'<pre class="mermaid">\n{html.escape(m.group(1).rstrip(), quote=False)}\n</pre>', text)
    return f"{text.rstrip()}\n\n{DRAW}" if count else text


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
        write(target / path.name, f"{nav}\n\n{body}\n\n---\n\n{nav}")

    write(target / "contents.md", for_site((BOOK / "README.md").read_text(encoding="utf-8")))
    write(target / "BOOK.md", f"{contents}\n\n" + for_site((BOOK / "BOOK.md").read_text(encoding="utf-8")))
    write(target / "index.html", INDEX.format(title=title_of(BOOK / "README.md")))
    print(f"exported {len(pages) + 2} pages to {target}")


if __name__ == "__main__":
    main()

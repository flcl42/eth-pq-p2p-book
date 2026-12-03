#!/usr/bin/env python3
"""Check the Mermaid diagrams of the book by rendering them in a real browser. Changes nothing in the book.

    python tools/check_diagrams.py                   # every chapter and appendix
    python tools/check_diagrams.py 26 34             # only the files whose names start with 26 or 34
    python tools/check_diagrams.py 26 --shots DIR    # also save pictures: DIR/<file>-1.png, DIR/<file>-2.png, ...
    python tools/check_diagrams.py 26 --dark         # use the dark theme of the site (default: light)
    python tools/check_diagrams.py --mermaid 10.9.8  # render with another Mermaid version
    python tools/check_diagrams.py path/to/file.md   # any Markdown file

Every ```mermaid block is rendered with the Mermaid library in a headless Chrome or Edge, in a column as wide as the
page of the reading site. A diagram that Mermaid cannot parse or draw is reported with the file, the line and the
error, and a diagram that is much wider than the column (so that the browser shrinks it and the text gets small) is
reported too. The pictures written by --shots show the diagrams as a reader sees them, a few per picture, each under
its file name and line, so that a person can look at them.

The script also reports, without a browser, the rules of book/STYLE.md that can be checked mechanically: a Mermaid
block inside a quotation or a list, a source line wider than 100 columns, a tab, a fixed fill colour, and a line of
a flowchart label that is longer than 26 characters (renderers wrap it, each in its own way).

It needs Chrome or Edge, and the network (the library is loaded from the jsDelivr CDN). Set the environment variable
BROWSER to the path of the browser if it is not found.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent / "book"
MERMAID = "11.17.2"          # the version that tools/export_pages.py puts on the site
COLUMN = 920                 # pixels: the width of the text column of the reading site
MAX_WIDTH = 100              # columns: the widest line allowed in a Mermaid block
LABEL = 26                   # characters: a longer line of a flowchart label is wrapped by the renderer
SHEET = 1500                 # pixels: the height of one picture written by --shots
SHRUNK = 0.75                # a diagram shown below this share of its natural size is reported
FENCE = re.compile(r"^(?P<indent>[ >\t]*)```mermaid[ \t]*$")
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

PAGE = """<!doctype html>
<html lang="en" data-theme="__THEME__">
<head>
<meta charset="utf-8">
<style>
:root{--bg:#fff;--fg:#1a1a1a;--muted:#f4f4f5}
:root[data-theme="dark"]{--bg:#101014;--fg:#e4e4e7;--muted:#1d1d24}
body{font-family:system-ui,"Segoe UI",sans-serif;margin:0;background:var(--bg);color:var(--fg)}
main{width:__COLUMN__px;margin:0 auto;padding:16px 20px}
h3{font:600 13px ui-monospace,Consolas,monospace;margin:28px 0 6px;padding:4px 8px;background:var(--muted)}
.d{text-align:center}
.err{color:#e5484d;font:13px ui-monospace,Consolas,monospace;white-space:pre-wrap;text-align:left}
</style>
</head>
<body>
<main id="main"></main>
<pre id="report" hidden></pre>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@__VERSION__/dist/mermaid.esm.min.mjs";
const blocks = __BLOCKS__;
const dark = document.documentElement.getAttribute("data-theme") === "dark";
mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme: dark ? "dark" : "default" });
const main = document.getElementById("main");
const report = [];
for (let i = 0; i < blocks.length; i++) {
  const b = blocks[i];
  const head = document.createElement("h3");
  head.textContent = b.where;
  const box = document.createElement("div");
  box.className = "d";
  main.append(head, box);
  try {
    const { svg } = await mermaid.render("g" + i, b.source);
    box.innerHTML = svg;
    const drawn = box.querySelector("svg");
    const natural = drawn && drawn.viewBox && drawn.viewBox.baseVal ? drawn.viewBox.baseVal.width : 0;
    const size = drawn.getBoundingClientRect();
    report.push({ where: b.where, ok: true, natural: Math.round(natural), shown: Math.round(size.width),
                  height: Math.round(size.height) });
  } catch (e) {
    box.className = "err";
    box.textContent = String(e && e.message ? e.message : e);
    report.push({ where: b.where, ok: false, error: box.textContent, height: 60 });
    document.querySelectorAll("body > [id^='dg'], body > svg").forEach((n) => n.remove());
  }
}
document.getElementById("report").textContent = JSON.stringify({ height: document.documentElement.scrollHeight, report });
document.title = "done";
</script>
</body>
</html>
"""


def find_browser() -> str:
    candidates = [os.environ.get("BROWSER", "")] + BROWSERS
    candidates += [shutil.which(name) or "" for name in ("google-chrome", "chromium", "chromium-browser", "msedge")]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    sys.exit("No Chrome or Edge found. Set BROWSER to the path of one of them.")


def blocks_of(path: Path) -> tuple[list[dict], list[str]]:
    """Return the Mermaid blocks of a file and the problems that need no browser."""
    blocks: list[dict] = []
    problems: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        match = FENCE.match(lines[i])
        if not match:
            i += 1
            continue
        start = i + 1
        where = f"{path.name}:{start}"
        if match.group("indent"):
            problems.append(f"{where}: the Mermaid block is inside a quotation or a list; put it at the left margin")
        i += 1
        body: list[str] = []
        while i < len(lines) and not lines[i].lstrip(" >\t").startswith("```"):
            body.append(lines[i])
            i += 1
        i += 1
        kind = next((line.split()[0] for line in body if line.strip() and not line.strip().startswith("%%")), "")
        for offset, line in enumerate(body, start + 1):
            if kind in ("flowchart", "graph") and not line.strip().startswith("subgraph"):
                for label in re.findall(r'"([^"]*)"', line):
                    for part in re.split(r"<br\s*/?>", label):
                        shown = html.unescape(re.sub(r"<[^>]+>", "", part)).strip()
                        if len(shown) > LABEL:
                            problems.append(f"{path.name}:{offset}: label line of {len(shown)} characters "
                                            f"(\"{shown}\"); renderers wrap at about 25, break it with <br/>")
            if len(line) > MAX_WIDTH:
                problems.append(f"{path.name}:{offset}: line of {len(line)} columns (limit {MAX_WIDTH})")
            if "\t" in line:
                problems.append(f"{path.name}:{offset}: tab character")
            if re.search(r"\bfill\s*:", line):
                problems.append(f"{path.name}:{offset}: fixed fill colour; it will be wrong in one of the two themes")
        blocks.append({"where": where, "source": "\n".join(body)})
    return blocks, problems


def run_browser(browser: str, page: Path, extra: list[str]) -> str:
    command = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--virtual-time-budget=120000", *extra, page.as_uri()]
    done = subprocess.run(command, capture_output=True, timeout=600)
    return done.stdout.decode("utf-8", errors="replace")


def render(browser: str, blocks: list[dict], version: str, theme: str, work: Path, shot: Path | None = None) -> dict:
    page = work / "page.html"
    text = (PAGE.replace("__THEME__", theme).replace("__COLUMN__", str(COLUMN)).replace("__VERSION__", version)
            .replace("__BLOCKS__", json.dumps(blocks).replace("</", "<\\/")))
    page.write_text(text, encoding="utf-8")
    dom = run_browser(browser, page, ["--dump-dom"])
    found = re.search(r'<pre id="report"[^>]*>(.*?)</pre>', dom, flags=re.S)
    if not found or not found.group(1).strip():
        sys.exit("The browser returned no result. Is the network reachable (the library comes from the CDN)?")
    result = json.loads(html.unescape(found.group(1)))
    if shot is not None:
        height = min(max(int(result["height"]) + 20, 200), 4000)
        run_browser(browser, page, [f"--screenshot={shot}", f"--window-size={COLUMN + 60},{height}"])
    return result


def sheets(blocks: list[dict], report: list[dict]) -> list[list[dict]]:
    """Split the diagrams of a file into groups that fit into one picture of about SHEET pixels."""
    groups: list[list[dict]] = [[]]
    used = 0
    for block, item in zip(blocks, report):
        need = item.get("height", 60) + 70
        if groups[-1] and used + need > SHEET:
            groups.append([])
            used = 0
        groups[-1].append(block)
        used += need
    return groups


def main() -> None:
    args = sys.argv[1:]
    version, shots, theme = MERMAID, None, "light"
    if "--dark" in args:
        args.remove("--dark")
        theme = "dark"
    if "--mermaid" in args:
        at = args.index("--mermaid")
        version = args[at + 1]
        del args[at:at + 2]
    if "--shots" in args:
        at = args.index("--shots")
        shots = Path(args[at + 1]).resolve()
        shots.mkdir(parents=True, exist_ok=True)
        del args[at:at + 2]

    every = sorted(BOOK.glob("[0-9][0-9]-*.md")) + sorted(BOOK.glob("[A-G]-*.md"))
    files: list[Path] = []
    for arg in args:
        if Path(arg).is_file():
            files.append(Path(arg).resolve())
        else:
            files += [p for p in every if p.name.startswith(arg)]
    if not args:
        files = every

    browser = find_browser()
    failures = total = 0
    with tempfile.TemporaryDirectory() as tmp:
        for path in files:
            blocks, problems = blocks_of(path)
            for line in problems:
                print(line)
            failures += len(problems)
            if not blocks:
                continue
            total += len(blocks)
            result = render(browser, blocks, version, theme, Path(tmp))
            for item in result["report"]:
                if not item["ok"]:
                    failures += 1
                    print(f"{item['where']}: does not render: {item['error'].splitlines()[0][:300]}")
                elif item["natural"] and item["shown"] < SHRUNK * item["natural"]:
                    failures += 1
                    print(f"{item['where']}: {item['natural']} px wide, shown at {100 * item['shown'] // item['natural']} % "
                          f"in the {COLUMN} px column; make it narrower (fewer boxes in a row, shorter labels, or top-down)")
            pictures = ""
            if shots:
                for old in shots.glob(f"{path.stem}-*.png"):
                    old.unlink()
                groups = sheets(blocks, result["report"])
                for number, group in enumerate(groups, 1):
                    render(browser, group, version, theme, Path(tmp), shots / f"{path.stem}-{number}.png")
                pictures = f"; {len(groups)} picture(s) in {shots}"
            print(f"{path.name}: {len(blocks)} diagram(s) rendered with Mermaid {version}{pictures}")
    print(f"\ndiagrams: {total}, problems: {failures}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()

"""Mechanical quality checks for the book. Prints a report; changes nothing.

Usage (from the repository root):
    python tools/check_book.py            # summary table and problem lists
    python tools/check_book.py --urls     # also list URLs that are not found in sources/

Checks per chapter: required sections, number of decision boxes, words, share of long sentences,
filler words and idioms from book/STYLE.md, code-block lines wider than 78 columns (100 in a
Mermaid block), leftover placeholders, cross-references whose chapter number does not exist, and
(optionally) cited URLs that do not appear anywhere under sources/notes, sources/raw or
sources/links.md. The diagrams have their own check: tools/check_diagrams.py.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
REQUIRED = ["Summary", "Check yourself", "Terms introduced", "Sources and further reading"]
EXEMPT = {0: REQUIRED, 42: REQUIRED, 43: ["Check yourself", "Terms introduced"],
          44: ["Check yourself", "Terms introduced"]}
FILLER = ["simply", "obviously", "of course", "basically", "it is worth noting", "as we all know", "seamless",
          "revolutionary", "utilise", "utilize", "facilitate", "in a nutshell", "under the hood", "rule of thumb",
          "low-hanging", "silver bullet", "elephant in the room", "boil the ocean"]
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|PLACEHOLDER|lorem ipsum)\b")
URL = re.compile(r"https?://[^\s<>)\"'`\]]+")


def prose_of(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^\|.*$", " ", text, flags=re.M)
    text = re.sub(r"^#+ .*$", " ", text, flags=re.M)
    return re.sub(r"[>*_`]", "", text)


def long_sentence_share(prose: str, limit: int = 35) -> float:
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", prose) if len(s.split()) >= 4]
    if not sentences:
        return 0.0
    return sum(1 for s in sentences if len(s.split()) > limit) / len(sentences)


def main() -> None:
    check_urls = "--urls" in sys.argv
    chapters = sorted(BOOK.glob("[0-9][0-9]-*.md"))
    numbers = {int(p.name[:2]) for p in chapters}
    corpus = ""
    if check_urls:
        parts = [p.read_text(encoding="utf-8", errors="replace") for p in (ROOT / "sources" / "notes").glob("*.md")]
        links = ROOT / "sources" / "links.md"
        if links.exists():
            parts.append(links.read_text(encoding="utf-8", errors="replace"))
        for p in (ROOT / "sources" / "raw").rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt", ".json", ".tsv", ".html"} and p.stat().st_size < 3_000_000:
                parts.append(p.read_text(encoding="utf-8", errors="replace"))
        corpus = "\n".join(parts)

    print(f"{'ch':>2} {'words':>7} {'boxes':>5} {'long%':>5} {'wide':>4} {'fill':>4}  missing sections / problems")
    problems: list[str] = []
    total_words = total_boxes = 0
    for path in chapters:
        number = int(path.name[:2])
        text = path.read_text(encoding="utf-8")
        words = len(text.split())
        boxes = len(re.findall(r"^> \*\*Design decision:", text, flags=re.M))
        total_words += words
        total_boxes += boxes if number != 42 else 0
        missing = [h for h in REQUIRED if not re.search(rf"^## {re.escape(h)}\s*$", text, flags=re.M)
                   and h not in EXEMPT.get(number, [])]
        prose = prose_of(text)
        share = long_sentence_share(prose)
        wide = 0
        inside = diagram = False
        for line in text.splitlines():
            if line.startswith("```"):
                inside = not inside
                diagram = inside and line.startswith("```mermaid")
            elif inside and len(line) > (100 if diagram else 78):
                wide += 1
        lowered = prose.lower()
        filler = sum(len(re.findall(rf"\b{re.escape(word)}\b", lowered)) for word in FILLER)
        notes = list(missing)
        if number != 42:
            for match in PLACEHOLDER.finditer(prose):
                line_no = text[: text.find(match.group(0))].count("\n") + 1
                notes.append(f"{match.group(0)}@{line_no}")
                break
            bad_refs = sorted({int(m) for m in re.findall(r"\bChapters? (\d{1,2})\b", text) if int(m) not in numbers and int(m) <= 45})
            if bad_refs:
                notes.append("refs to missing chapters: " + ",".join(map(str, bad_refs)))
            if check_urls:
                unknown = sorted({u.rstrip(".,;:") for u in URL.findall(text) if u.rstrip(".,;:") not in corpus})
                for url in unknown:
                    problems.append(f"{path.name}: URL not found in sources: {url}")
        print(f"{number:>2} {words:>7,} {boxes:>5} {share * 100:>5.1f} {wide:>4} {filler:>4}  {'; '.join(notes)}")
    print(f"\nchapters: {len(chapters)}, words: {total_words:,}, decision boxes: {total_boxes}")
    if problems:
        print(f"\n{len(problems)} URL(s) not found in sources (may still be valid; check by hand):")
        for line in problems:
            print("  " + line)


if __name__ == "__main__":
    main()

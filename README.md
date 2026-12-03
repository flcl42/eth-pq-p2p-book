# Ethereum's PQ P2P for Cavemen

*Ethereum networking, from devp2p to the post-quantum era.* A book about how Ethereum's execution-layer and
consensus-layer networks work, why they were built this way, and what changes when elliptic-curve cryptography stops
being safe. It describes the state of the world in November 2026; the parts that move fastest (stateless signatures
and the choice of the broadcast layer) were researched again on 2 December 2026.

**Start here:** [`book/README.md`](book/README.md) is the table of contents. [`book/00-preface.md`](book/00-preface.md)
explains how to read the book. [`book/BOOK.md`](book/BOOK.md) is the whole book in one file. A reading copy is
published at <https://docs.flcl.me/pq-p2p/>.

## What is in this repository

| Path | Content |
|---|---|
| `book/` | 45 chapters in six parts and 7 appendices (glossary, timeline, message catalogues, parameters, EIP index, sources, the Discord record) |
| `book/STYLE.md`, `OUTLINE.md`, `AUTHOR_BRIEF.md`, `REVIEW_BRIEF.md` | How the book was written and checked: the style contract, the plan, and the instructions for authors and reviewers |
| `experiments/` | Six small Python experiments whose real output the chapters quote: wire formats, discovery, gossip and coded broadcast (with all the candidate broadcast designs in one model), erasure coding and sampling, hash-based signatures (stateful and stateless), the vote-pipeline bandwidth calculator. Chapter 44 is the guided tour |
| `sources/notes/` | Research notes, one file per topic, each with a timeline, mechanisms, decision records, numbers, open questions and a list of what could not be verified |
| `sources/raw/` | Copies of primary sources: specification files and branches, EIPs, forum posts, papers' abstracts, call records |
| `sources/links.md` | Index of 462 forum topics (ethresear.ch, ethereum-magicians.org), 178 repositories and the most-posted Discord links |
| `sources/discord/` | Transcripts of the public Ethereum R&D Discord archive up to 2026-10-09, and instructions for exporting a channel that is newer than the archive |
| `tools/` | `export_discord_archive.py`, `import_dce_export.py`, `build_book.py` (glossary, decision catalogue, EIP index, source list, table of contents, `BOOK.md`), `check_book.py` (mechanical checks), `check_diagrams.py` (renders every Mermaid diagram in a headless browser), `export_pages.py` (the reading copy for the site) |

`sources/_clones/` (shallow clones of the specification repositories) and `sources/_work/` (scratch files, including the
list of reference values used for the consistency pass) are not part of the book and are ignored by git.

## Rebuilding and checking

```text
python tools/build_book.py        # regenerate the generated appendices, the catalogue, README and BOOK.md
python tools/check_book.py        # required sections, decision boxes, long sentences, wide code lines, placeholders
python tools/check_book.py --urls # also list cited URLs that are not found under sources/
python tools/check_diagrams.py    # render every diagram with Mermaid; add "26 --shots DIR" to save pictures of one chapter
python tools/export_pages.py DIR  # write the reading copy for the site into DIR (the site's pages/pq-p2p folder)
```

The diagrams are Mermaid blocks. GitHub and the reading site draw them; in VS Code the preview draws them with the
extension "Markdown Preview Mermaid Support" (`bierner.markdown-mermaid`). `check_diagrams.py` needs Chrome or Edge.

The experiments need Python 3.13; two of them use numpy and the wire-format tools use pycryptodome. Each experiment
folder has its own README with the exact commands.

## What to know before relying on it

- Every chapter was checked by a second reader against primary sources, and the chapters were then aligned with each
  other. Errors will remain; the preface says which kinds of statement need the most care.
- Part V describes unfinished work. Statuses, sizes and proving times there are tied to named versions and dates.
- The Discord channel that the original task named (created 2026-11-10) is newer than the public archive and is not
  in the sources. `sources/discord/README.md` explains how to add it.

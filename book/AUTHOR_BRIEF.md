# How to write a chapter (instructions for chapter authors)

You are writing one chapter of a technical book. All paths below are relative to the repository root. Work only
inside the repository. Do not commit.

## Steps

1. **Read the contract.** `book/STYLE.md`, all of it. It defines the reader, the teaching method, the language level
   (B2+ English), the chapter structure, the decision box, the status labels and the truth rules.
2. **Read the plan.** In `book/OUTLINE.md` read the chapter table, "Threads that run through the whole book", your own
   chapter brief, and the briefs of the chapters before and after yours and of every chapter your brief mentions. You
   must know where your chapter stops and a neighbour's begins.
3. **Read the model chapters** to hear the voice and see the expected depth: `book/01-the-map.md` (an overview
   chapter) and `book/31-roads-to-pq-finality.md` (a deep technical chapter with step-by-step load arithmetic and
   decision boxes). Match them. Numbers that these two chapters state (validator count, attestations per slot,
   message sizes, the per-slot loads of PQ-Gasper and PQ-DC) are the book's reference values: use the same ones, and
   if you find one of them wrong, say so in your final message instead of silently using a different value.
4. **Read your material.** Every notes file named under "Material" in your brief, in full (`sources/notes/`). Then open
   the primary sources for anything you will state exactly: `sources/raw/<topic>/`, the cloned specifications under
   `sources/_clones/` (consensus-specs, devp2p, EIPs, execution-apis, libp2p-specs, ethp2p, lean specs and others), and
   the Discord transcripts under `sources/discord/archive/`. Read the README of each experiment you will cite
   (`experiments/<name>/README.md`) and quote only its real output. You may fetch additional public sources with
   `curl`/`gh` when the notes leave a gap (see `sources/RESEARCH_GUIDE.md` for endpoints). Do not send any personal or
   project information to outside services.
5. **Plan before writing.** Decide the opening problem, the order in which ideas are introduced (no term before its
   definition), the worked examples, and the list of decision boxes with their counterfactuals. If your brief lists a
   decision, it needs a box; add boxes for decisions you find in the sources.
6. **Write** the chapter to the file named in the outline table (`book/NN-slug.md`), with the exact structure of
   STYLE.md section 5. Write the whole chapter; do not leave placeholders or "TODO". Save the file early and extend it
   section by section, so that nothing is lost if you are interrupted.
7. **Check** against STYLE.md section 11. In addition:
   - recompute every number you derived;
   - make sure every URL in "Sources and further reading" appears in the notes or raw sources
     (`grep -rF "<url>" sources/notes sources/raw sources/links.md`), or that you fetched it yourself successfully;
   - make sure cross-references use the chapter numbers and titles of the outline;
   - re-read the first page as the B2+ reader: is the problem clear before the solution appears?

## Boundaries and consistency

- Stay inside your brief. When a topic belongs to another chapter, give one or two sentences and a pointer.
- Use the running examples of STYLE.md section 7 (reference network, home node in Lisbon, Alice/Bob/Carol/Mallory, slot N).
- Parameters, sizes and dates must agree with the notes. If two notes disagree, open the primary source and use what it
  says; mention the disagreement in your final message.
- The book describes November 2026. For anything after the Fulu fork, say exactly what its status is.
- Facts outrank the outline. If the sources show that the outline's assumption is wrong (a name, a number, a status),
  follow the sources and report it.

## What to send back (under 200 words)

The file path and word count; the names of the decision boxes; anything you could not verify and how you handled it;
conflicts you found between sources; overlaps with neighbouring chapters that the editor should resolve.

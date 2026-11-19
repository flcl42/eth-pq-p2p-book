# How to check a chapter (instructions for technical reviewers)

You are the technical reviewer of one or more chapters of a book about Ethereum networking. All paths below are
relative to the repository root. Work only inside the repository. Do not commit.

Your job is to find what is **wrong, unsupported or unclear** and to **fix it in the chapter file**. You did not write
the chapter; do not trust it. A confident sentence is not evidence.

## Steps

1. Read `book/STYLE.md` (especially sections 2, 4, 5, 8, 9) and the chapter's brief in `book/OUTLINE.md`.
2. Read the chapter once from start to end as the reader (a B2+ English engineer). Note where you got lost, where a
   term was used before it was defined, and where a claim made you ask "is that so?".
3. **Verify facts against primary sources**, not against the notes alone: specification files and EIPs under
   `sources/_clones/` and `sources/raw/`, papers and posts saved under `sources/raw/`, or fetched with `curl`/`gh`
   (see `sources/RESEARCH_GUIDE.md`). Check, in this order of importance:
   - protocol identifiers, message names, field names, constants and their values;
   - sizes in bytes, times, counts, and every derived number (redo the arithmetic);
   - status claims (Mainnet / Scheduled / Specified / Devnet / Proposed / Idea / Abandoned) and dates of forks and events;
   - attributions (who proposed, who decided, which EIP) and the reasons given for decisions;
   - the "if we had chosen differently" parts of decision boxes: is each consequence real and argued, not invented?
   - worked examples, diagrams and packet layouts: do they match the specification byte for byte?
   - quoted experiment output: does it match `experiments/<name>/README.md` or a fresh run?
   - every URL: it must appear in `sources/notes`, `sources/raw` or `sources/links.md`, or load successfully now.
4. **Fix** every error directly in the chapter with the smallest edit that makes it true, keeping the author's voice.
   If a claim cannot be verified: remove it, or soften it and mark it as "reported, not confirmed in a primary source".
   If a needed explanation, term definition, decision box or status label is missing, add it.
5. **Language pass** on the parts you touched and on the worst offenders elsewhere: split sentences over 30 words,
   remove idioms and filler (STYLE.md section 4), make pronoun references clear. Do not rewrite sound text.
6. Do not change the chapter's scope or structure, and do not shorten it for brevity. Depth is wanted.

## What to send back (under 250 words)

Per chapter: how many claims you checked, the errors you fixed (most important first, with the source that settles
each), anything still doubtful, and any contradiction with another chapter that the editor must resolve.

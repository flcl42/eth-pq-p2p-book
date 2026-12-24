# Style guide for authors and reviewers

This file is the contract for everyone who writes or checks a chapter. Read all of it before you write.

## 1. The reader

One reader, pictured precisely:

- A professional software engineer who builds Ethereum client software. Reads code daily. Knows what a hash, a TCP
  socket and a public key are in general terms, and has heard most Ethereum words, but could not explain *why* the
  network is built the way it is.
- English is a second language at B2+ level. The reader understands clear technical English well, but idioms, rare
  words, long nested sentences and cultural references cost effort and sometimes meaning.
- Goal: after the book, to work as a consensus-layer and execution-layer networking expert - to read any spec, EIP or
  research post in this area, judge it, and take part in the design discussions of the post-quantum era.

The reader is intelligent and motivated. Never talk down. Never skip a step either.

## 2. The promise of every chapter

A chapter is successful if the reader can afterwards do four things:

1. **Explain the problem** the mechanism solves, in their own words, to a colleague.
2. **Explain the mechanism** precisely enough to implement or debug it: the messages, the fields, the numbers.
3. **Explain the choice**: what else could have been done, why this was chosen, and what would have gone wrong (or
   better) with the alternatives.
4. **Place it on the map**: what it depends on, what depends on it, and what the post-quantum transition does to it.

Point 3 is what makes this book different from a specification. Treat it as the main product, not as decoration.

## 3. How to teach (the method)

1. **Problem first.** Open each chapter and each main section with the concrete problem. The reader should feel the
   need before seeing the solution. "Nodes must find each other without a central server" comes before "Kademlia".
2. **Naive solution, then why it fails.** Show the simplest thing that could work. Break it with a specific scenario
   or with arithmetic. Then introduce the real design as the repair. Readers remember repairs.
3. **One new idea at a time.** Do not use a term before it is defined. If a later chapter owns the full explanation,
   give a one-sentence working definition now and a pointer ("Chapter 14 explains gossipsub in full").
4. **Concrete before abstract.** A worked example with real numbers comes before, or right after, every general rule.
   Use the same running examples throughout the book (section 7).
5. **Do the arithmetic in front of the reader.** Bytes, milliseconds, messages per slot. Show the multiplication. A
   number without a derivation or a source is not allowed.
6. **Show the wire.** For protocols, show the real message: field names exactly as in the spec, sizes in bytes, an
   annotated example. Then walk through an exchange step by step.
7. **Say what is true today.** Mark the status of every mechanism (section 8). Research moves fast; a reader must
   never confuse a proposal with a deployed protocol.
8. **Be honest about uncertainty and disagreement.** When experts disagree, present each position with its best
   argument, then say what evidence would settle it. Do not invent a consensus.
9. **Close the loop.** End each chapter by returning to the opening problem and stating what is now solved and what
   new problem appeared. That new problem is the bridge to the next chapter.
10. **Say who holds what, and who does what.** When you explain a scheme or a protocol, state for every party what
    it stores, what it computes when needed and what it sends. For a signature scheme this means: what the private
    key is, what the public key is, and each of key generation, signing and verification as numbered steps on one
    worked example. A reader must never have to guess where a secret lives.

## 4. Language rules (B2+ English)

- **Sentences**: mostly 10-22 words; almost never over 30. One main idea per sentence. Prefer two short sentences to one
  long sentence with "which", "whereby" or a dash-inserted remark.
- **Voice**: active. "The node sends a PING", not "a PING is sent". Name the actor: node, peer, proposer, attacker.
- **Person**: "we" when author and reader work through something together; "you" for instructions and for the reader's
  own node. No "I".
- **Tense**: present for how things work; past for history; "will" only for scheduled events; "would" for counterfactuals.
- **Words**: choose the common word. use (not utilise), help (not facilitate), about (not approximately, unless precision
  matters), so (not thus/hence), but (not albeit), before (not prior to), enough (not sufficient), show (not demonstrate).
- **No idioms or figures of speech that need cultural knowledge**: no "silver bullet", "low-hanging fruit", "boil the
  ocean", "under the hood", "rule of thumb" (say "a practical rule"), "in a nutshell", "the elephant in the room".
  A simple, explained analogy is welcome when it truly helps; label it as an analogy and say where it stops being true.
- **No filler and no hype**: delete "simply", "just", "obviously", "of course", "clearly", "basically", "very",
  "powerful", "elegant", "robust", "seamless", "revolutionary", "it is worth noting that", "as we all know".
- **One name per thing.** Pick the term used by the specification and never vary it for style. If two names exist in
  the wild, give both once ("the fork digest, also called fork ID on the execution layer - they differ, see ...").
- **Define every term of art at first use**, in bold, with a plain definition in the same or next sentence. Expand every
  acronym at first use in each chapter: "Ethereum Node Record (ENR)". Then add the term to the chapter's term list.
- **Pronouns**: make the referent obvious. Repeat the noun when "it" or "this" could point to two things.
- **Numbers and units**: digits with units and a space: 96 bytes, 4 s, 12.8 minutes, 1 MiB, 50 Mbit/s. Use "about" for
  rounded values. Write large numbers with commas: 1,048,576. Give the date for anything that changes: "about one
  million active validators (October 2026)".
- **Spelling**: British or American is fine but be consistent inside a chapter. Spec identifiers keep their exact form
  in code font: `beacon_attestation_{subnet_id}`, `GetBlockHeaders`, `MAX_PAYLOAD_SIZE`.
- **Humour**: light and rare; never needed to understand the text.

## 5. Chapter structure (use these exact headings)

```markdown
# Chapter N. Title

> **In one paragraph.** What problem this chapter solves, what the reader will be able to do afterwards, and how it
> connects to the chapters before and after. 60-120 words.

**You need:** Chapter numbers whose ideas are required.  **You will meet again:** where this returns later.

## N.1 First section title   (sections numbered N.1, N.2, ...; subsections N.1.1 only when needed)
...
## N.x What changes in the post-quantum era
(Short for chapters before Part V: which keys, proofs or sizes in this chapter depend on elliptic curves or pairings,
what breaks, and a pointer to the chapter that treats the replacement. Omit only when truly not applicable.)

## Summary
(5-10 bullet points; each a full sentence that states a fact or a reason, not a topic.)

## Check yourself
(5-10 questions that test understanding, not memory: "what breaks if...", "compute...", "why not...".
Put short answers directly below in a section titled `### Answers`.)

## Terms introduced
(Bulleted list: **term** - one-sentence definition. These feed the book glossary; keep definitions self-contained.)

## Sources and further reading
(Primary sources first: spec files, EIPs, papers; then forum posts and talks. One line each on what to read it for.
Only real URLs taken from the research notes or raw sources. Never write a URL from memory.)
```

### The decision box

Every significant design choice gets a decision box in the body, placed where the choice is explained:

```markdown
> **Design decision: <short name>**
>
> - **The question.** What had to be decided, and when.
> - **The options.** The realistic alternatives, including the obvious one that was rejected.
> - **The choice and the reason.** What was chosen and the argument that won, attributed (who, when, source).
> - **If we had chosen differently.** A concrete consequence for each main alternative - with numbers where possible.
>   Include the honest cases where the alternative would have been better in some respect.
> - **Status.** Mainnet since <fork/date> / specified / devnet / proposed / under debate.
```

A chapter normally has between three and ten decision boxes. They are the book's backbone: an appendix collects them.

### Other recurring elements

- `> **Example.**` - a worked example with real values.
- `> **Try it.**` - a command or a short script the reader can run (point to `experiments/<name>/` when a prepared
  experiment exists; quote its measured output, do not invent output).
- `> **Common mistake.**` - a misunderstanding that engineers really have, and the correction.
- `> **History.**` - a short account of how something came to be, when it explains the present shape.

The book describes the current state and the planned future state. It is not a change log. Do not tell how a text, a
size or a constant moved from one draft to the next, and do not add a page about what changed in the book. Keep a past
state only when the reader needs it to understand the present design, a decision or a measurement that used it.
- `> **Status (November 2026).**` - for moving targets.

## 6. Diagrams, tables, code

### 6.1 Diagrams are Mermaid

A drawing is a fenced block with the language `mermaid`. GitHub draws it, the reading site draws it
(`tools/export_pages.py` adds the library), and VS Code draws it in the preview with the extension "Markdown Preview
Mermaid Support". The rules below exist because the same block is drawn by several renderers, in a column about
900 pixels wide, on a light page and on a dark page.

- **Place.** The block starts at the left margin: never inside a quotation (a decision box) or a list.
- **Types.** Use only `flowchart` (structures, trees, pipelines, topologies, layouts of fields), `sequenceDiagram`
  (message exchanges), `stateDiagram-v2` (state machines), `gantt` (a slot or another schedule with times) and
  `timeline` (history by year). Every renderer in use has these. Do not use the newer types (`packet`, `block`,
  `architecture`, `xychart` and the others whose keyword ends in `-beta`).
- **Width.** A diagram wider than the column is shrunk and its text becomes small. So: at most five or six boxes in a
  row; top-down (`flowchart TD`) for chains and trees with long labels; two diagrams instead of one large one.
- **Labels of a flowchart.** Renderers wrap a label line at about 25 characters, each in its own way. So break the
  lines yourself: at most 24 characters per line, lines separated by `<br/>`, the label in double quotes. `<b>...</b>`
  for the title line of a box is allowed. Details belong in the sentence under the diagram, not in the boxes.
- **No colours.** Never set a fill or a text colour (`fill:`, `color:`, `style ... fill`): it will be wrong on one of
  the two pages. To make a node stand out, change its border, and say in the text what the border means:
  `classDef shown stroke-width:4px` for the thing the text talks about, and
  `classDef path stroke-width:3px,stroke-dasharray:7 4` for a second kind.
- **Order.** Boxes that are not linked are placed in an order that the renderer chooses. Link them, with the
  invisible link `~~~` if no line should be drawn.
- **Source lines** are at most 100 columns wide. No tabs.
- **Say what the picture shows.** Follow each diagram with one or two sentences that tell the reader how to read it.
  Everything that the text refers to ("the dashed nodes", "the second arrow") must exist in the diagram.
- **Define every name in a picture.** A label such as N(l, i) or C[i][j] is notation. Define it in the text before
  the diagram, with its formula if it has one, and say from where the numbers count (from the bottom, from the left,
  from 0). A small example drawn in full is better than a corner of a large one.

Check every diagram by rendering it, and look at the result:

```text
python tools/check_diagrams.py 26 --shots DIR    # renders the diagrams of Chapter 26, saves pictures into DIR
```

**A message exchange.** A solid arrow is a message, a dashed arrow a reply. `Note over` marks a phase; `alt`, `opt`,
`loop` and `par` group messages. Keep a message label under about 45 characters.

```mermaid
sequenceDiagram
    participant I as Initiator
    participant R as Responder
    I->>R: auth (ECIES, about 300 B)
    R-->>I: ack (ECIES, about 210 B)
    Note over I,R: both sides derive the frame keys
    loop every message
        I->>R: frame, encrypted with AES-CTR
    end
```

**A tree, a pipeline, a topology.** One box per thing, the border for emphasis.

```mermaid
flowchart TD
    R(["root = public key"]) --> A["N(1,0)"]
    R --> B["N(1,1)"]:::path
    A --> L0["leaf 0"]:::path
    A --> L1["leaf 1<br/>the signing key"]:::shown
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

**The fields of a message or a signature.** One row of boxes joined by invisible links, each with its size. For
several rows, use one `subgraph` per row with `direction LR` and join the rows with `~~~`. If a layout has more than
six fields, or if offsets matter, use a table instead.

```mermaid
flowchart TD
    subgraph head["header, 24 B"]
        direction LR
        i["e<br/>4 B"] ~~~ r["R<br/>20 B"]
    end
    subgraph chains["chain values, 1,600 B"]
        direction LR
        y0["y0<br/>20 B"] ~~~ y1["y1<br/>20 B"] ~~~ yd["..."] ~~~ y79["y79<br/>20 B"]
    end
    subgraph path["path, 640 B"]
        direction LR
        p0["pi0<br/>20 B"] ~~~ p1["pi1<br/>20 B"] ~~~ pd["..."] ~~~ p31["pi31<br/>20 B"]
    end
    head ~~~ chains ~~~ path
```

**A slot or another schedule.** Times are written in milliseconds from the start (`dateFormat x`); the axis shows
seconds. `crit` marks a deadline, `milestone` a moment. For a schedule shorter than a second, use
`axisFormat %L ms` and `tickInterval 100millisecond`.

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    title Slot N (4 s)
    section Proposer
    builds and sends the block     :0, 800
    section Attesters
    wait for the block             :0, 1600
    vote                           :milestone, 1600, 1600
    section Aggregators
    collect the votes              :1600, 2400
    send the aggregate             :crit, 2400, 3200
```

**A state machine.**

```mermaid
stateDiagram-v2
    [*] --> Dialing
    Dialing --> Handshake: TCP connected
    Handshake --> Active: Hello and Status accepted
    Handshake --> [*]: timeout or wrong network
    Active --> [*]: Disconnect
```

### 6.2 What stays plain text

A fenced block with the language `text` is for text, not for drawings: the output of a program (copied, never
retyped), arithmetic, formulas, pseudocode, the bytes of a message, configuration, a numbered list of steps. Keep
its lines at most 78 columns wide.

### 6.3 Tables, code, formulas

- Tables for comparisons, parameter lists and message catalogues. Every table gets a one-line caption above it
  ("Table N.1 - ...") and columns with units. One exception: a small table that shows the fields of one message or
  structure at the place where the text explains it, and that no other place refers to, may stand without a
  number. The sentence before it must say what it shows.
- Code: short, runnable Python where code explains better than words; real spec pseudocode when the spec is the point
  (say which file it comes from). No long listings; link to `experiments/` instead.
- Formulas in plain text or code font with Unicode symbols (×, ≤, ≥, √, log₂, ⌈x⌉). No LaTeX.

## 7. Running examples (use them, do not invent new ones without need)

- **The reference network**: about 10,000 nodes; each keeps about 100 peers; gossip mesh degree 8; a typical one-way
  latency of 50-100 ms between peers and up to 150-200 ms between continents. Use it for propagation arithmetic.
- **The home node**: a validator run from a home in Lisbon on a consumer line (say 100 Mbit/s down, 20 Mbit/s up),
  behind a NAT router. Use it to judge bandwidth and reachability. Its counterpart is **the data-centre node** in
  Frankfurt with a public address and a 1 Gbit/s link.
- **The reference validator set**: 786,795 active validators on mainnet on 2026-11-18 (beacon API, see
  `sources/notes/cl-networking.md`), so about 24,600 attestations per slot. Say "about 790,000". Many design documents
  assume one million; when you use one million, say that it is the design assumption, not today's count.
- **The reference node counts**: 8,115 consensus-layer nodes and 9,546 execution-layer nodes seen by the ProbeLab
  crawler on 2026-11-17 (`sources/notes/p2p-foundations-attacks-alternatives.md`). Say "about 9,000 nodes"; the
  reference network of 10,000 is the round number used for arithmetic.
- **Named actors**: Alice proposes or sends; Bob receives; Carol relays; Mallory attacks. Nodes in diagrams: A, B, C.
- **Slot N**: when following one block or one vote through the network, call the slot N and give times as offsets from
  its start (t = 0 s, t = 4 s).

## 8. Status labels

Use exactly these words when describing the state of a mechanism, and give the fork or date:

| Label | Meaning |
|---|---|
| **Mainnet** | Runs on Ethereum mainnet today (say since which fork and date) |
| **Scheduled** | Included in a named future fork with a specification |
| **Specified** | Has a merged specification or a draft EIP, not scheduled |
| **Devnet** | Runs on test networks only (name them) |
| **Proposed** | Published design (forum post, paper), no agreed specification |
| **Idea** | Discussed in calls or chat; no written design |
| **Abandoned** | Was specified or deployed and then removed or given up (say why) |

The book describes the state of the world in **November 2026**. Write "as of November 2026" for anything that is
likely to change, so that the reader knows what to re-check.

The book was checked again on **7 December 2026**, and the two signature schemes on **22 December 2026**. A fact that
changed in such a check carries its own date ("since 3 December 2026", "since 15 December 2026"). A status box for such
a fact reads `> **Status (22 December 2026).**`. The text gives one current value. The value it replaced stays only
where the history itself is the subject, as dated history ("2,404 bytes in November 2026"); for the signature schemes
that is Chapter 26. A measurement or a quotation that was made with an old value keeps that value and says so.

## 9. Truth rules

- Every fact comes from the research notes in `sources/notes/`, the raw sources in `sources/raw/`, the cloned
  specifications in `sources/_clones/`, or a source you fetch yourself. Not from memory. If the notes and your memory
  disagree, the primary source decides - go and read it.
- Exact identifiers, constants and sizes are copied from the source, not paraphrased.
- If something could not be verified, either leave it out or mark it: "reported, not confirmed in a primary source".
- Do not smooth over gaps. "The specification does not say" is a valid and useful sentence.
- Attribute opinions: "Proposal authors argue...", "Client teams objected that...". Name people only when the source
  is public and the attribution matters (authors of papers, EIPs, forum posts). Do not name Discord users for
  casual remarks; say "a client developer" instead.
- No invented quotations, measurements, benchmark numbers, dates or URLs.

## 10. Length and depth

No fixed limit. A typical chapter is 5,000-9,000 words; hard topics may need more. Depth beats breadth inside a chapter:
it is better to explain three mechanisms fully than seven in passing. If a chapter grows past about 12,000 words,
propose a split.

## 11. Before you hand in (self-check)

- [ ] Could the reader pass the four tests in section 2?
- [ ] Is every term defined before use and listed under "Terms introduced"?
- [ ] Is every name and symbol in a diagram or formula defined in the text, and does the text say what each party
      stores, computes and sends?
- [ ] Does every number have a unit, a derivation or a source, and a date if it can change?
- [ ] Does every mechanism carry a status label?
- [ ] Are there decision boxes for all real choices, each with a concrete "if we had chosen differently"?
- [ ] Are sentences short and free of idioms and filler? Read three random paragraphs aloud.
- [ ] Does `python tools/check_diagrams.py NN` pass, and have you looked at the rendered diagrams?
- [ ] Are all URLs taken from sources, and do cross-references point to the right chapter numbers in `book/OUTLINE.md`?

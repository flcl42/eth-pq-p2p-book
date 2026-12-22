# Preface: how to use this book

## What this book is

This is a book about how Ethereum's nodes talk to each other, and about how that conversation must change when
elliptic-curve cryptography stops being safe.

It covers both of Ethereum's peer-to-peer networks. The execution-layer network (devp2p) carries transactions and
serves state. The consensus-layer network (libp2p) carries blocks, votes and blob data. The book explains each of
them from the first packet of discovery to the last byte of a block, and then follows the work of 2025 and 2026 on a
post-quantum Ethereum: hash-based signatures, proof-based aggregation, lean consensus, the two competing drafts for a
post-quantum consensus layer (PQ-Gasper and PQ-DC), the new network stack ethp2p, and what changes for handshakes,
transactions and data availability.

Many texts describe *what* these protocols do. This book is built around a different question: *why this, and not
something else?* Every design in a running network is the answer to a problem under constraints, and somebody
considered other answers and rejected them. If you know the problem, the constraints and the rejected answers, you
can judge the next proposal yourself. That is the skill the book tries to give you.

In the title, *PQ* means post-quantum and *P2P* means peer-to-peer. The method is simple: the book assumes very
little, begins every topic with the simplest idea that could work, and uses plain words.

## Who it is for

You are an engineer. You read code every day and you know in general what a hash, a socket and a public key are.
You may already work on an Ethereum client. You want to be able to read any specification, improvement proposal or
research post about Ethereum networking, to judge it, and to take part in the design discussions that are going on
now.

You do not need to know cryptography beyond that level, or distributed-systems theory, or the consensus protocol.
Part I gives you what you need. You also do not need perfect English. The book is written for readers at about B2
level: short sentences, common words, no idioms, and every technical term defined where it first appears and again
in the glossary (Appendix A).

## What you will be able to do

After the book you should be able to:

- follow a transaction, a block, a vote and a blob through both networks, message by message, and say how large each
  message is and when it must arrive;
- explain each major design decision of the two networks: what the options were, what was chosen, why, and what
  would have happened otherwise;
- take a new proposal, write down its constants, do the arithmetic, and place the result on the time line of a slot;
- say exactly which parts of Ethereum a quantum computer breaks, what replaces each part, and what the replacement
  costs the network;
- read the two post-quantum consensus drafts and the debate around them, and form your own opinion.

## The state of the world: November 2026

The book describes Ethereum as it was in the second half of November 2026. Most chapters were researched on 18 and 19
November 2026. The list of security measures in Chapter 10 (Section 10.17) and the revision of Chapters 28 and 31
were researched on 27 November 2026. The parts that move fastest were researched again on 2 December 2026: the
stateless signatures of Chapter 26 (Sections 26.10 and 26.11), the broadcast designs of Chapters 33 to 37, and the
open problems of Chapter 43. Where the dates give different answers, the text says which date it describes. Much
of Part V describes work that is unfinished, so some of it will be out of date when you read it.

The first week of December 2026 moved several foundations of Part V, so the whole book was checked again on
7 December 2026. Four things changed:

- The validators' signature scheme, leanXMSS, became one Merkle tree (Chapter 26).
- The post-quantum consensus draft stopped deriving the one-time key from the slot. The validator now counts its own
  signatures (Chapters 26 and 31).
- On 2 and 5 December 2026 the government of the United States and two AI companies said that weaknesses were found
  in some cryptography in use today. On 3 December an Ethereum Foundation researcher said that a classical attack on
  elliptic curves exists. These are claims by named people and bodies. No attack is published, and no key is known
  to be broken (Section 25.9.3).
- The fork after Glamsterdam, Hegotá, may be cut down to a small post-quantum fork. The champions of FOCIL withdrew
  it from Hegotá on 3 December 2026, and the final contents of Hegotá are due on 17 December 2026 (Sections 25.9.3
  and 25.10.2).

Where a fact changed in that week, the text gives the date, for example "since 7 December 2026". The earlier design
stays in the book as the alternative that was not chosen, because the reasons for a change are part of the story.

The signatures were checked once more on 22 December 2026, because both of Ethereum's hash-based signatures grew to a
higher security level on 14 December. The hash values inside them now have 20 bytes instead of 16. A validator's
signature (leanXMSS) is 2,264 bytes, an account's signature (leanSPHINCS) is 6,772 bytes, and the public keys of both
schemes are 40 bytes. All calculations in the book use these sizes. Both schemes are under audit, so the sizes can
still change (Chapter 26).

Only the signatures and the numbers that follow from them have this later date. The consensus protocol and the plan of
the forks (above all Chapters 28, 31, 36 and 41) are still described as of 7 December 2026.

To help you, every mechanism carries one of these status labels, with a fork or a date:

| Label | Meaning |
|---|---|
| **Mainnet** | Runs on Ethereum mainnet today |
| **Scheduled** | Included in a named future fork with a specification |
| **Specified** | Has a merged specification or a draft EIP, not scheduled |
| **Devnet** | Runs on test networks only |
| **Proposed** | A published design without an agreed specification |
| **Idea** | Discussed in calls or chat; no written design |
| **Abandoned** | Was specified or deployed, then removed or given up |

When a sentence begins "as of November 2026", it is a signal: check whether this is still true. Chapter 43 lists the
open problems in one place and tells you where to look for news.

## How the book is organised

**Part I, Foundations (Chapters 2-7).** Cryptography for network engineers, encodings, how peers find each other, how
messages spread, transports and secure channels, and the basics of consensus.

**Part II, The execution-layer network (Chapters 8-13).** Discovery, the RLPx transport, the `eth` protocol version by
version, the transaction and blob pool, synchronisation and history, and the Engine API that joins the two layers.

**Part III, Consensus: what the network carries (Chapters 14-16).** The Gasper protocol in two chapters, and the slot
as a schedule of deadlines.

**Part IV, The consensus-layer network (Chapters 17-24).** libp2p, discovery and peers, gossipsub in two chapters,
attestation subnets and BLS aggregation, request/response and sync, blobs and data availability, and attacks,
privacy and measurement.

**Part V, The post-quantum era (Chapters 25-41).** The threat, hash-based signatures, aggregation by proofs, the
redesigned vote pipeline, lean consensus and its network, the two roads to post-quantum finality, ethp2p in two
chapters, the other new broadcast designs (Waggle with its bindings, informed diffusion and SEACAST), the simulations
that ask whether the network can carry post-quantum votes and proofs, a chapter that puts all the broadcast designs
side by side for the reader who has to choose between them, secure channels and node identity, transactions, data
availability, and migration.

**Part VI, Synthesis (Chapters 42-44).** Every design decision of the book in one catalogue, the open problems and
how to follow the research, and a laboratory chapter for the experiments.

**Part VII, Deep dives (Chapters 45-46).** Chapters that open a black box of the main text in full depth. The first opens
the hash functions: SHA-256 and SHA-512 bit by bit, Keccak-f[1600] and its sponge, the padding that separates
Keccak-256 from SHA3-256, length extension and HMAC, the best attacks, the costs, and where Ethereum uses each one.
The second opens discovery: the discv5 packet, handshake, messages, table and lookup byte by byte, and then topic
discovery (TopDisc) in full, with its waiting times, tickets, search and open pull requests.

**Appendices.** A glossary, a timeline, message catalogues, parameters, an index of EIPs, the sources, and a guide to
the Discord record.

## Reading paths

The chapters build on each other, and the best way is to read them in order. If you have less time, these paths work.

| If you are... | Read | Then |
|---|---|---|
| new to Ethereum networking | everything, in order | the experiments of Chapter 44 as you go |
| an execution-layer engineer | 1, then 2-6, then 8-13 | 25, 38, 39, 41 for the post-quantum side |
| a consensus-layer engineer | 1, then 2-7, then 14-24 | all of Part V |
| already at home in both networks | 1, 16 and 21 as a refresher | Part V in order: 25-41 |
| here to choose the broadcast layer | 5, 19, 20, then 32-36 | Chapter 37 (the candidates side by side), then the experiments of Section 44.4 |
| short of time | 1, 21, 28, 31 | Chapter 42 (the decision catalogue) and Chapter 43 (open problems) |

Each chapter begins with two lines, "You need" and "You will meet again", so you can also jump in anywhere and see
what you have skipped.

## The elements you will see

Every chapter follows the same pattern. It states a problem first. It shows the simplest solution and why that
solution fails. Then it explains the real design, with the real messages, sizes and numbers.

> **Design decision: an example**
>
> - **The question.** What had to be decided.
> - **The options.** The realistic alternatives.
> - **The choice and the reason.** What was chosen, and the argument that won.
> - **If we had chosen differently.** A concrete consequence for each alternative.
> - **Status.** One of the labels above.

Decision boxes like this one are the backbone of the book. There are more than two hundred of them, and Chapter 42
collects them all.

Other boxes are marked **Example** (a worked example with real values), **Try it** (a command or script you can run),
**Common mistake** (a misunderstanding that engineers really have), **History** and **Status**.

The same examples return in every chapter. **The home node** is a validator in a flat in Lisbon on a consumer line,
100 Mbit/s down and 20 Mbit/s up, behind a home router. **The reference network** has about 10,000 nodes with about 100
peers each and a gossip mesh of degree 8; it is a round number for arithmetic (a crawler counted 8,115
consensus-layer and 9,546 execution-layer nodes on 17 November 2026). Alice sends, Bob receives, Carol relays and Mallory attacks. When we follow
one block or one vote, the slot is called N and times are counted from its start.

Each chapter ends with a summary, questions with answers ("Check yourself"), the terms it introduced, and its
sources.

## The experiments

The folder `experiments/` contains six small programs in Python: wire formats, a discovery simulator, a gossip and
coded-broadcast simulator, erasure coding and sampling, hash-based signatures, and a bandwidth calculator for the vote
pipeline. The chapters quote their real output. Chapter 44 is a guided tour with exercises. They need Python 3.13;
two of them also need numpy, and the wire-format tools need pycryptodome for the Keccak hash.

A warning that the book repeats often: these are models. A number from a simulation is not a measurement of
Ethereum. Where a real measurement exists, the text gives it next to the simulated value and explains the difference.

## Where the facts come from, and how far to trust them

The facts in this book come from primary sources: the specifications of both layers, the EIPs, research papers,
posts on the research and proposal forums, the call records of the core developers, the source code of clients and
of ethp2p, and the public archive of the Ethereum R&D Discord. The research notes that were written from these
sources are in `sources/notes/`, with a decision record for each design choice and a list of what could not be
verified. Copies of the most important sources are in `sources/raw/`.

Each chapter was written from the notes and the primary sources. Then a second reader, who had not written it,
checked it against the primary sources: identifiers, constants, sizes, dates, quotations, every calculation, and the
output of every experiment. These checks found and removed many errors. They will not have found all of them.

Some kinds of statement deserve extra care, and the text marks them:

- **Our own arithmetic.** Many load figures in Part V are derived in this book from the constants of drafts. The
  derivation is always shown, so you can repeat it.
- **Call summaries.** Some records of developer calls are produced automatically from recordings. When a statement
  rests only on such a summary, the text says so.
- **Estimates given in conversation**, for example about how widely a feature is deployed.
- **Disagreements between sources.** Where two sources disagree, the text gives both and says which one it follows.
- **Drafts that changed during the research.** Signature sizes, proof sizes and proving times changed several
  times in 2026. Every such number is tied to a named version and a date.

One source is missing. The task that started this book named a channel of the Ethereum R&D Discord that was created
on 10 November 2026. It is newer than the public archive, which ends on 9 October 2026, so its content is not in
the book. Appendix G explains how to export it and add it to the sources.

## The repository

```text
book/          the chapters, the appendices, and BOOK.md (everything in one file)
experiments/   the six experiments, each with a README and saved results
sources/
  notes/       research notes with decision records, one file per topic
  raw/         copies of primary sources
  discord/     transcripts of the public Ethereum R&D Discord archive
  links.md     index of forum posts, repositories and Discord links
tools/         scripts: the Discord export, and the build of the book
```

To rebuild the glossary, the decision catalogue, the EIP index, the source list and `BOOK.md` after a change, run
`python tools/build_book.py` from the repository root.

## A last word before you start

Networks are built from decisions, and decisions are made by people with limited time and limited knowledge, under
pressure, in public. The people who made the decisions in this book did not have the book. Some of their choices look
wrong today, and the text says so; most look better the more closely you study the constraints. When you reach
Part V you will be reading about decisions that have not been made yet. By then you will have the tools to take part
in making them.

Chapter 1 begins with a small computer in Lisbon that has four seconds to do its job.

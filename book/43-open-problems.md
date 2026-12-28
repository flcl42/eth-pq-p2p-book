# Chapter 43. Open problems and how to follow the research

> **In one paragraph.** The book has described a network that works today and a network that is being designed.
> This chapter is about the gap between them. Its first part lists the problems that are not solved on 23 December
> 2026, grouped by theme and ranked by how much depends on each answer. For each problem it states the question
> precisely, explains why it is hard, gives the positions and who holds them, and names the evidence that would
> settle it. Its second part is a practical guide: where the work is discussed, how to read a specification pull
> request, an EIP or a research post critically, how a proposal moves from idea to fork, and how an engineer can
> take part. Chapter 44 then turns the method into experiments.

**You need:** the whole book. Each theme leans on a few chapters most: post-quantum consensus and aggregation on
Chapters 21, 26-29 and 31; dissemination on Chapters 5, 19, 20 and 32-37; data availability on Chapters 23 and 40;
the execution-layer network and transactions on Chapters 10-12 and 39; transport, identity and discovery on Chapters
4, 8, 9, 17, 18 and 38; privacy and attacks on Chapter 24; the order of change on Chapter 41. **You will meet again:**
Chapter 44 (the laboratory), Appendix F (sources), Appendix G (the Discord record).

## 43.1 How to read this list

A list of open problems is easy to write and hard to use. "Post-quantum aggregation is unsolved" is true, but it does
not tell you what to measure, whom to ask, or which result would change a decision. So every problem below has the
same five parts:

1. **The question**, stated so that an answer could be checked.
2. **Why it is hard**: the constraint or trade-off behind it. Most of them are the four constraints of Chapter 1
   (open membership, home nodes, many clients, adversaries with money) or the time budget of the slot.
3. **The positions**: the candidate answers, and who holds them, as recorded in the sources.
4. **What would settle it**: a measurement, a simulation, a specification or a decision on a call.
5. **Background**: the chapter that explains the mechanism.

Inside each theme the problems of the next forks come first, then those of later designs. Table 43.1 in Section 43.9
ranks the most important ones across all themes.

Three warnings about the sources. First, the state described here is that of 23 December 2026. That is one day after
the core developers chose their first post-quantum consensus design (Section 43.2.1), and some answers are due soon.
The specification of the fork Hegotá is to freeze around the call of 29 December, and the audits of the validators'
signature scheme run into January. Second, the public archive of the Eth R&D Discord stops on 2026-10-09, and the
channel created on 2026-11-10 for the post-quantum consensus work is not in the sources of this book
(`sources/discord/README.md`). The weeks in which the three consensus designs were written are therefore covered by
forum posts, calls and commit messages, not by the working chat. Third, every item below can be traced to a research
note in `sources/notes/` or to a chapter of this book. Where a position is our extrapolation, we say so.

# Part 1. The open problems

## 43.2 Post-quantum consensus and aggregation

This theme comes first because the other themes wait for it. The size of a vote, the number of votes per slot and
the place where they are aggregated set the load for the gossip layer, the time line of the slot and the order of the
migration.

On 22 December 2026 the theme changed. The core developers scheduled PQ Orbit (EIP-8558) as the main feature of
Izar, the fork after Hegotá (Section 31.6). PQ Orbit puts hash-based signatures into blocks without any proof
aggregation. It limits the voters instead: a core of at most 7,168 large validators votes in every epoch, and an
orbit of 1,024 others is drawn anew each epoch. That is 256 votes per slot. So the open problems fall into two groups:

- Sections 43.2.1 to 43.2.7 are the problems that PQ Orbit brings with it. They decide whether the first
  post-quantum fork is safe, and when it comes.
- Sections 43.2.8 to 43.2.11 are the problems of aggregation and of large validator sets. The first fork no longer
  waits for them. They decide how long PQ Orbit has to stay.

### 43.2.1 What follows PQ Orbit, and when

**The question.** PQ Orbit is meant as a temporary step. Which design comes after it: Gasper with proof-based
aggregation (**PQ-Gasper**, branch `pq` of `ethereum/consensus-specs`), or decoupled consensus with the same
cryptography (**PQ-DC**, EIP-8453)? When can it come? And what makes sure that the temporary step ends?

**Why it is hard.** PQ Orbit was chosen because it needs no prover. Everything that comes after it does. With 786,795
validators, PQ-Gasper has about 24,600 votes per slot, 96 times as many as PQ Orbit. That is 24,600 × 2,408 B = 59.2
MB of signed votes, and only proofs can make them fit into blocks. The proving system, leanVM, has one implementation.
Its field and its security target changed in December 2026, and our sources name no audit of it. PQ-DC takes most
votes off the critical path of the slot, but its finality pipeline is not designed yet (Section 43.2.11).

The second difficulty is not technical. Before Izar, the quantum threat pushes everybody in one direction. After Izar
the chain is post-quantum, and the next fork repairs something less visible: small validators vote rarely, and their
votes do not count for finality. Operators will also have merged their validators for the core by then. So the
pressure to change again will be lower than the pressure to change now (our reading).

**The positions.**

- *It is temporary by intention.* EIP-8558 calls itself "an interim design that can ship before proof aggregation is
  ready and is to be replaced once it is". Mark (ethDreamer) called it "a stopgap measure" (ACDC #194, 22 December
  2026, 00:45:34).
- *It needs a promise.* On the same call Dima Gusakov of Lido asked everybody to commit to "a clear goal to return
  back to a balanced situation, somewhat similar to what we have right now" (00:48:13). Ben Edgington, who moderates
  the call, answered: "we don't bind ... our future selves to anything" (00:49:57).
- *First PQ-Gasper, then PQ-DC.* The authors of PQ Orbit sketched this order on 10 December (Ethereum Magicians topic
  30718): PQ Orbit about the first quarter of 2027, PQ-Gasper about the second, PQ-DC about the fourth. These are
  their estimates. The same post allows for one step that brings aggregation and PQ-DC together.
- *From PQ Orbit straight to PQ-DC.* Oisin Kyne of Obol wrote in the chat of ACDC #194 that "there's not a lot of
  ROI going to pq-gasper in the middle to me" (00:36:53). Mikhail Kalinin proposed the same on the PQ-CL breakout of
  15 December. Barnabé Monnot found it too early to commit (both according to the machine-made summary).
- *A date for the review.* A reader of the forum thread warned of "a timing trap": once devnets, clients and staking
  operations are built around PQ Orbit, the network may stay on it even if leanVM matures early. The proposal was to
  "set one clear review date" (11 December). No date was set.

No fork after Izar has any scheduled content. A line in the chat of ACDC #194, "J* headliner: leanVM and remove
orbit", is an **Idea**. J* is the working name of the next fork.

**What would settle it.** First, the state of leanVM: a stable specification (Tom Wambsgans expects it to be
"extremely solid" by 31 January 2027, according to the summary of ACDC #193), an audit, and a second implementation.
Second, four measurements at the scale of mainnet, which choose between the two designs:

1. the time in which about 25,000 votes of 2.4 kB cover 16 subnets that include home nodes;
2. the time to prove a committee of 1,500 to 2,000 signatures on the hardware that aggregators will really have;
3. the time in which the proofs of a slot reach every node, and how many proofs each committee sends;
4. the time of the final merge at the proposer.

Part of the answers exists. For (1), a simulated subnet of 1,600 votes failed on home links with gossipsub (Section
36.5), and votes by announce and request did better in first runs (Section 36.8.10). For (3), devnets of December
2026 gave numbers for 65,536 validators, less than a tenth of mainnet (Section 43.3.2). Third, a review date in the
calendar of the core developers. It costs nothing and is still missing.

**Background.** Chapter 31, Sections 31.6 to 31.10; Chapter 28 (the aggregation pipeline).

### 43.2.2 Finality on a smaller stake

**The question.** How much stake will the core hold when Izar activates, and who will own it? Is that enough to
protect finality?

**Why it is hard.** Under PQ Orbit only the votes of the core count for justification, finality and fork choice
(Section 31.6.3). The core has 7,168 seats. How much stake sits on them depends on a voluntary act: operators must
merge their validators into larger ones before the fork. If nobody holds more than 2,048 ETH per validator, the core
can hold at most 14,680,064 ETH. With the new limit of 8,192 ETH it can hold 58,720,256 ETH, more than all ETH staked
today. The real value lies between, and no rule of the protocol fixes it.

Two effects pull in opposite directions. Merging brings stake into the core, so an attack on finality costs more. But
the seats go to the largest balances, so large operators get a larger share of the votes than of the stake.
Allowing still larger validators is no way out either. Each slot has about 224 votes of the core. If a few of them
are very heavy, one operator sometimes holds the majority of a slot by chance and can reorganise the chain without a
penalty.

**The positions.**

- *The authors' scenarios.* The forum post of 10 December assumes 44.4 million staked ETH. In its low scenario the
  core holds 60 % of it, in the middle one 70 %, in the high one 96 %. In the low scenario, reverting finality costs
  8.8 million ETH instead of 14.3 million today, and a staker with 10 % of the stake has 16.6 % of the votes that
  count. The newer model shown at ACDC #194 has a middle scenario in which economic finality, the stake that an
  attacker must lose, falls "from 14 million to 9 million" ETH (Caspar Schwarz-Schilling, 00:31:41).
- *The starting point is lower.* "Today a 6k core holds only about 29% of stake" (same forum post).
- *Large operators plan to merge.* Lido expects that 6 to 7 million ETH of its curated operators could move to
  validators of 8,192 ETH, and Coinbase would do the same if the rules and the time allow it (PQ-CL breakout #10,
  15 December, machine-made summary).
- *The incentive is weak.* An operator who stays outside the core earns the same expected reward per ETH, while only a
  small part of the stake votes and can be slashed in any epoch (a question by aelowsson in the forum thread). That
  is a reason not to merge.
- *Small operators carry more variance.* With 200,000 validators outside the core, each of them votes once in about
  195 epochs, or 20.8 hours, and the reward and the penalty of that one vote are multiplied by 195 (our arithmetic,
  Section 31.6.3). Dima Gusakov: a small validator that votes once a day and misses that vote is in the
  position of a core validator that is "missing the attestation for the whole day" (00:48:13).
- *Limits for the validator size.* Potuz published rates for an attacker with 33 % of the stake (chat of ACDC #194,
  01:05:47 and 01:06:02). With validators of 8,192 ETH and 43.8 million ETH staked, such an attacker controls a slot
  about 8 times a year; at 18.4 million ETH, about 8 times a day. We recomputed both values and agree. He concluded
  that 8,192 ETH is "actually the limit" (00:51:59).
- *No orbit at all.* Anders Elowsson recalled the alternative in which only about 8,000 validators vote and the others
  are paid without voting. Caspar Schwarz-Schilling answered that "it didn't make it simpler" (01:05:09).

**What would settle it.** A measurement, repeated until the fork: how much stake do the 7,168 largest validators hold,
and how many entities own a third of it? EIP-8558 asks for this itself. Economic security "should be measured before
the fork is scheduled", it says. The fork was scheduled on the basis of models. The numbers `CORE_SIZE` and
`ORBIT_SIZE` can still change: "It doesn't mean that it's necessarily in its final form" (Ben Edgington, 01:05:54).

**Background.** Chapter 31, Sections 31.6.2, 31.6.3 and 31.6.6; Chapter 24.

### 43.2.3 The largest block on a home connection

**The question.** Can a beacon block that carries up to 1,024 signatures reach home nodes before the attestation
deadline, 3 s after the start of the slot, over gossipsub as it is today? If not, should the block get smaller or the
broadcast better?

**Why it is hard.** In a normal slot the block carries the 256 signatures of the slot before it: 256 × 2,264 B =
0.58 MB. After missed slots it may carry the votes of four slots: 1,024 × 2,264 B = 2,318,336 B, or 2.32 MB. So the
largest blocks come when the network already has a problem. Gossipsub forwards a block only when it has arrived
completely, and it sends it to about eight peers. A home uplink of 25 Mbit/s needs 0.74 s for one copy of the largest
block and 5.9 s for eight copies (our arithmetic). A home node may also be the proposer.

**What is known.** All results come from models and simulations by Csaba Kiraly, almost all with honest nodes only.

- In a normal PQ Orbit slot with a payload of 1 MiB, plain gossipsub failed on the slowest links (50 Mbit/s down,
  25 Mbit/s up). From the second slot on, most of these nodes missed the 3 s deadline (ethresear.ch 26514).
- Two changes of the rules met every deadline in the same test, one run of four slots: Gossipsub-Plus, which requests an
  object from one peer at a time and paces its announcements, and SEACAST (Chapter 35).
- With a home proposer on 50/25 Mbit/s, 41 % of the votes were for its block with plain gossipsub, and 98 % with
  Gossipsub-Plus (network-specs #345).
- Kiraly computed what a node must receive at least, without any duplicates: 2.70 MB per slot in the normal case and
  9.0 MB with the largest block and the largest payload at 200M gas (ethresear.ch 26527). Today it is 1.26 MB.
- For the block alone, he asked which size reaches 99 % of 1,000 nodes within 3 s in nine slots. Whole blocks with
  gossipsub's defaults: none of the tested sizes, not even 0.58 MB. Chunks with a careful forwarding rule: 1.16 MB
  from a home proposer and 1.74 MB from better connected ones (Ethereum Magicians topic 30908).

**The positions.**

- *Keep the network, limit the block.* Potuz: "it'd be nice if we could agree that we do not want to have P2P changes
  for broadcasting of the CL block", together with a limit for its size (ACDC #194, 01:17:55). Francesco D'Amato
  agreed. In the chat he estimated about 1.5 MB for 8,000 validators and threefold redundancy, and added: "We don't
  have the full slot, only 3s" (01:20:55).
- *Improve the broadcast.* EIP-8554, "Fast Beacon Block Broadcast" (**Proposed**, open pull request #12890), cuts the
  block into chunks, and the proposer commits to them in the block body. It needs a fork. A companion draft, EIP-8577,
  "Bitmap-Based Chunk Broadcast" (**Proposed**, #13020), sends the same chunks over Waggle. Its rules delivered 2.32 MB
  in time from all proposers in simulation, if the nodes also spread their gossip of the slot's other messages (Section
  36.11.7).
- *Leave the signatures out.* Every node subscribes to the one attestation subnet, so most nodes have already seen the
  256 votes. References of about 2 KB could replace the 0.58 MB of signatures (ethresear.ch 26525; **Idea**).
- *Measure first.* Mark (ethDreamer) wants to see devnet results before the group adopts anything (01:23:07).

The call kept gossipsub as the base case for Izar and left the improvements optional.

**What would settle it.** A devnet of PQ Orbit with home links as in EIP-7870, in which proposers fail on purpose, so
that full blocks occur. Potuz asked for such runs on 15 December ("2 of 3 blocks missing", machine-made summary). The
first devnet, orb-devnet-0, has finalized since 17 December, but it runs on servers, and we found no published delivery
times (Section 31.6.4). The next one, orb-devnet-1, is planned with 30 nodes, half of them with slower links (Section
36.11.5). Then a decision on
`MAX_ATTESTATION_SIGNATURES_PER_BLOCK`: 1,024 signatures, or fewer and a slower recovery after missed slots.

**Background.** Chapter 31, Section 31.6.4; Chapter 36, Section 36.11, which has the tables of these simulations;
Chapters 34 and 35.

### 43.2.4 The signature parameters, the audits and the security of a vote

**The question.** Do the two hash-based signature schemes and the registration contract survive their audits without a
change? And do the parts around the signatures have the same strength?

**What was decided.** Three choices are made, and Chapter 26 explains them.

- *The hash and the tree.* Both schemes use Keccak-256. leanXMSS, for validators, is one Merkle tree with 2^32 leaves.
- *The security level.* Since 14 December 2026 both schemes aim at 160 bits, with hash values of 20 bytes (Section
  25.4.4). leanXMSS has a signature of 2,264 bytes and a check of 126 Keccak permutations (Section 26.8.4).
  leanSPHINCS, for accounts, has 6,772 bytes and 920 permutations (Section 26.11.2). Both have a public key of 40
  bytes.
- *The normative text.* Each scheme has its own repository, `ethereum/lean-xmss` and `ethereum/lean-sphincs`. The
  specification is a program in Lean 4, and the security statement is a theorem about that program. Against quantum
  attackers there is a proved bound in an idealised model of Keccak (Section 25.4.4).

**Why it is still hard.** A signature scheme is only one link. A vote is first hashed to a short value, then signed,
and in a design with aggregation replaced by a proof. An attacker chooses the weakest of these steps. And a late
change reaches far. The registration contract checks one exact version of leanXMSS, and EIP-8141 names one exact
version of leanSPHINCS. A new parameter after the first registrations would invalidate the keys of all validators that
registered early.

**What is still open.**

- *The audits of leanXMSS.* The scheme is frozen except for what auditors find (ACDC #194, 01:02:30 to 01:03:09). Three
  auditors work on it. The first started on 23 December and the last starts on 4 January 2027. No result is published.
- *The audit of the registration contract.* "I mean, the structure is frozen, I would say" (Justin Traglia, 00:24:40),
  but its audit is still to come. The contract must be deployed before operators can register, so every week counts
  against the date of Izar (Section 43.2.5).
- *17 or 18 trees in leanSPHINCS.* A leanSPHINCS signature contains a few-time signature called FORS, which is made of
  small trees (Section 26.10.3). The chosen version has 17 of them, and three layers of larger trees with heights 20, 5
  and 5. A post on ethresear.ch (26451) proposes 18 trees and the heights 16, 6 and 6. The signature would grow by 180
  bytes, to 6,952 (+2.66 %). In return, making a full key would be 16 times cheaper, but each signature would take
  longer to make. These are the proposer's figures; we did not check them.
- *The message of a vote.* leanXMSS signs 40 bytes, but a signing root in the beacon chain is a 32-byte SHA-256 hash.
  The Izar specification fills the gap with 8 zero bytes (`compute_signing_root`). The zeros add length, not strength.
  Suppose that Mallory finds two different votes with the same 32-byte root. Then a signature on one is a signature on
  the other. Finding such a pair takes about 2^128 hash calls, not 2^160. EIP-8141 does it differently for
  transactions: its signing hash has 40 bytes from the start. Whether consensus objects should get wider roots is not
  decided.
- *Fields of 32 bytes in other drafts.* EIP-8288, which aggregates transaction signatures, still stores a leanSPHINCS
  key and message in fields of 32 bytes. EIP-8141 notes that they "cannot hold the 40-byte leanSPHINCS key and
  message". The merged text of EIP-8530 also still has a 32-byte validator key. An open pull request (#13019) updates
  it to 40 bytes and removes aggregation from it, as Izar needs.
- *Aggregation at 128 bits.* The proof that would replace signatures after PQ Orbit claims 128 bits (Section 27.4.6).
  Nobody has published the size or the time of a 160-bit proof.
- *One packet.* A signature of 2,264 bytes does not fit one packet; a vote needs two packets on a 1,500-byte path
  (Section 28.8.5). Csaba Kiraly's budget (7 December 2026) allows at most 1,071 bytes for one packet. At the 160-bit
  level this looks out of reach. Kamil Salakhiev's simulation found "no cliff at the MTU" on QUIC streams, so the
  packet count matters mainly for datagrams.

One alternative is closed for validators. Justin Traglia wrote in the EIP-8530 thread (4 December 2026): "We will not
use a lattice-based signature scheme in the consensus layer."

**What would settle it.** The published audit reports, before the registration contract is deployed. A measured
comparison of the 17-tree and 18-tree versions by somebody other than their authors. A decision on the width of signing
roots, together with the first estimate of a 160-bit aggregate proof, because raising only one of the two gains nothing
inside a block (our reading). Until then, ask of every size you read: which instance, and which date?

**Background.** Chapter 26 (Sections 26.8, 26.9 and 26.11); Chapter 27, Sections 27.3 and 27.4; Chapter 25, Section
25.4.4; Chapter 41, Section 41.4.2.

### 43.2.5 The dates of Hegotá and Izar, and whether operators are ready

**The question.** When do the two forks activate, and will enough validators have registered a post-quantum key by the
last moment that counts?

**Why it is hard.** Three forks stand in one line. Glamsterdam has a date: 26 January 2027. Hegotá brings the
registration of keys (EIP-8483), and Izar uses the keys. A validator without a finalized registration loses its duties
at Izar and is exited (Section 41.5). So the time between Hegotá and Izar must be long enough for all operators, and
every week of it is a week with signatures that a quantum computer could break. The speed of the software teams is
only half of the problem. Operators must create keys, back them up, update their signing setups and send one
transaction per validator, many of them through pools with their own contracts and votes.

**The positions.**

- *Hegotá.* No date. The PQAI community call of 15 December named the first quarter of 2027. The specification is to
  freeze around ACDE #252 on 29 December.
- *Izar in the first quarter.* The slides of its authors say so. Barnabé Monnot: "it's still helpful to anchor on end
  of March" (ACDC #194, 01:01:30).
- *Izar later.* Greg K: "I don't see any way that it would be before April 20th, and realistically, beginning of May"
  (00:59:41). Four more participants supported him in the chat. A week earlier, on PQ-CL breakout #10, the guesses had
  gone from March to early May (machine-made summary).
- *A small fork first.* About 1,000 epochs (4.4 days) before Izar, the consensus layer stops processing registrations.
  Without it, a registration that is sent late and not yet finalized at the fork would cancel an earlier valid one
  (Section 41.5.1). ACDC #194 chose this extra fork over a rule in Hegotá. Mikhail Kalinin found that the fork "seems
  really an overkill" for a small problem (01:12:39). Ben Edgington sees the risk in communication: operators must be
  ready 4 days earlier than the date of Izar says (01:11:22).
- *Spam against the queue.* The registration costs no fee, only gas (decided on ACDC #194). The analysis of Maria Silva
  (ethresear.ch 26494) had recommended 0.003 ETH. In her model, with gas alone, an attacker who spends 10,000 to 100,000
  ETH can delay honest registrations by two weeks or more. The call accepted the risk, because the attack is visible
  early and the consensus layer can be changed to process more requests per block. A small fee "doesn't actually buy us
  very much" (Ben Edgington, 00:21:59).
- *What happens if too few register.* The specification of Izar has no lower limit. EIP-8530 leaves the matter to
  people: "Registration levels should be checked before the fork is scheduled." Which level is enough has not been
  said.

**What would settle it.** Dates for both forks, which the calls of January 2027 should bring. After that, public data:
the share of the stake with a finalized registration, per day, and the same share for the 7,168 largest validators.
Anybody can compute both from the beacon state once Hegotá is active.

**Background.** Chapter 41, Sections 41.4, 41.5 and 41.8.3; Chapter 25, Section 25.10.

### 43.2.6 Changing a key after the fork

**The question.** How does a validator replace its post-quantum key after Izar, and how do different programs that share
one key avoid using the same leaf twice?

**Why it is hard.** leanXMSS is stateful. Each leaf may sign one message only, and two signatures at one leaf can give
the key away (Section 26.7). Izar accepts a signature at any leaf, and the validator client counts. That made the
protocol simpler and moved the whole risk to operators: a restored backup, a second machine or a deposit tool can use a
leaf again. After such an accident the key should be replaced. Izar has no way to do that. The only remedy is to move
the stake to a validator with another key, by an exit and a new deposit or by a consolidation. The other half of the
registered data, the root for the RANDAO reveals, can never change.

**The positions.**

- *Rotation through the registry.* EIP-8581, "Post-Quantum Validator Key Rotation" (by Satyajit Das and Terence,
**Proposed**, EIPs pull request #13024), keeps the contract of EIP-8483 in use after Izar. The withdrawal address sends
a registration that names the validator's present key and proves possession of the new one. It replaces the root for the
RANDAO reveals too. The change waits until the request is finalized and until a limit per epoch, equal to the limit for
consolidations, has room. The validator keeps its index, its balance and its duties. Votes signed with the old key stay
slashable for 4,096 epochs, about 18 days. The authors mean it for the fork after Izar, or for Izar itself. An earlier
draft for a single rotation (`consensus-specs` #6040) was closed on 24 December.
- *No rotation in the first fork.* Potuz argued for this earlier in December. The merged specification follows him.
  EIP-8588, which would close the registration contracts at a fixed time, points the same way; a later fork could open
  them again.
- *A common record of used leaves.* EIP-8559 (**Specified**, Draft of 14 December) extends the slashing-protection file
  of EIP-3076, so that a validator can move between clients. Lido's signer may derive leaves from timestamps, which
  leaves gaps, and the format allows ranges for this reason (PQ-CL breakout #11, 18 December, machine-made summary).
- *A common rule for choosing leaves.* Potuz asked for one on the same call, so that the tool that signs a proof of
  possession and the validator client never pick the same leaf. No text exists.
- *Distributed validators.* A key that several operators hold in shares must be generated in a multi-party computation
  (Section 41.4.5). Obol's analysis (`ObolNetwork/pqdv`, 7 December 2026) lists key rotation and leaf rules for
  threshold signers as open.

**What would settle it.** A decision on EIP-8581 before the specification of Izar is final, or a decision to leave it to
the next fork, as its authors suggest. Izar has no rotation. Its validator guide says that a validator whose leaves are
all used "needs a new key", and names two ways to get one today: exit and create a new validator, or consolidate into
another validator with a different key. With 2^32 leaves that case is far away; a stolen or doubtful key is not.

**Background.** Chapter 26, Sections 26.6.4 and 26.7; Chapter 31, Section 31.6.5; Chapter 41, Section 41.4.5.

### 43.2.7 Light clients without a sync committee

**The question.** Izar removes the sync committee (EIP-8390) and with it the light-client protocol of Chapter 22. How
does a phone or a bridge follow the chain afterwards?

**Why it is hard.** A light client needs a small set of signers that it can learn once and then follow. The sync
committee had 512 members and one 96-byte aggregate per slot. With hash-based signatures, 512 separate signatures
would add 512 × 2,264 B = 1,159,168 B to each block. The votes of PQ Orbit are already in the block, but their signers
change: which 224 of the 7,168 core members vote in a slot depends on the shuffling of the epoch.

**The positions.**

- *Verify the votes of the core.* EIP-8576, "PQ Light Client Verification" (**Proposed**, pull request #13007; its post
  on ethresear.ch, 26515, still uses the number 8566), lets a client keep the list of core members, about 400 KB once
  and a few KB of changes per epoch. The client accepts a head when two thirds of the core weight that is on duty in one
  slot have signed it. That is a confirmation of the head, not finality. It needs one new field in the state,
  `core_root` (`consensus-specs` pull request #6101, open), which Francesco D'Amato supported on 27 December as "a
  fairly light way for the protocol to keep some light client support". The protocol itself is a separate optional
  feature (#6102, open) and needs no fork.
- *Is it sound?* In the chat of ACDC #194 Francesco D'Amato expected it to work, and Potuz questioned it.
- *Not needed for the fork.* Izar's specification offers no replacement. EIP-8530 points to optional execution proofs
  instead, but the authors of EIP-8576 object: such proofs "show that a payload is valid, not that its block is
  canonical". Coinbase uses sync-committee light clients as an extra check today and would lose certainty, not
  function (PQ-CL breakout #10, machine-made summary).

**What would settle it.** An analysis of the rule "two thirds of one slot" by somebody other than its authors. Then a
decision before the specification freezes, because the field is cheap to add to Izar and needs its own fork later.
Without a decision, light clients stop at the fork or trust a server.

**Background.** Chapter 22, Section 22.10; Chapter 31, Section 31.6.

### 43.2.8 Who aggregates, how they are chosen, and how they are paid

PQ Orbit has no aggregators, so this problem no longer blocks the first fork. It returns with every design in which all
validators vote again.

**The question.** Which validators turn the raw signatures of a committee into a proof; how are they selected; what
do they earn; and how does the protocol defend itself when they are slow, offline, attacked or dishonest?

**Why it is hard.** With BLS, aggregation is cheap, anyone can do it, and the aggregators are chosen by a secret
lottery (Chapter 21). With proofs, aggregation needs a many-core machine for 0.9-1.6 s per committee of 1,300 (December
2026 measurements with 8 threads, Section 27.4.5), so it has a hardware floor. If aggregators are few, they are a
target; if they are public in advance, they are an easier target; if they are paid too little, nobody runs the
hardware; if they are paid well, the role centralises.

**The positions.**

- *Sampled aggregators*: PQ-Gasper gives every committee exactly four aggregators, sampled by effective balance and
  known one to two epochs ahead (ethereum/pm issue #2310). EIP-8530 explains the choice: self-selection "with a target
  of four ... would regularly leave a committee without an aggregator".
- *Opt-in aggregators* (EIP-8292, Draft, June 2026), as in the lean devnets. Its own open questions include
  incentives and centralisation.
- *Builders as aggregators* (raised by Potuz); others called this "brittle" (`lean-consensus.md`).
- *No aggregators at all*: short-lived BLS keys derived from or certified by post-quantum keys (Potuz, Discord,
  June-July 2026). This is an idea with no written design.
- *PQ-DC*: the finality votes use the same committees of four; the selection of head-vote aggregators is still to be
  written. A networking strawman of early December proposes 64 leaf and 16 intermediate aggregators in four subnets
  (Yann Vonlanthen's choice, written up by agents).
- *More aggregators per vote.* Agent-written studies in `ethereum/dc-networking` count how many aggregators an attacker
  must flood to halt finality: 24 for 16 subnets, about 35 with "woven" committees on 64 subnets. No selection rule was
  adopted.

No draft specifies a reward for aggregators. Kamil Salakhiev asked on a workshop slide whether a committee is needed
that attests to proofs that were withheld; no draft contains one.

**What would settle it.** For selection: an attack analysis of four public aggregators per committee (denial of
service, censorship of single votes). For incentives: a reward rule and a cost model of the hardware floor. Neither
exists.

**Background.** Chapter 27, Section 27.6 and the decision box "A dedicated proving role"; Chapter 28, Section 28.6.

### 43.2.9 Does the proving budget fit the slot?

**The question.** What proof size, proving time, fan-in and recursion depth make aggregation fit between the vote
deadline and the block that includes the votes, on hardware an aggregator can be asked to own?

**Why it is hard.** Every choice trades one cost against another. A proof for 1,300 signatures has about 252 KiB and
takes 0.746 s on a 16-core laptop (leanVM README, 22 December 2026). So the 64 proofs of a PQ-Gasper slot are 64 ×
252 KiB = 16,128 KiB, or 15.75 MiB. Smaller proofs cost more proving time. The numbers also move with decisions made
for other reasons. In December 2026 two security decisions, a larger field in leanVM and wider hash values in the
signature, halved the proving speed and made the proof 23 % larger (Section 27.4.5). The proposer's merge of 16 proofs
into one (358 KiB) takes 1.2-1.9 s with 8 threads, so PQ-Gasper gives the proposer an extra slot for it. The lean
devnets gave aggregators 800 ms in the specification and measured 3-4 s. A deadline in a specification is a wish until
a network has met it.

**The positions.** The budget was one of the reasons for PQ Orbit: its EIP exists because "the post-quantum migration
cannot be completed until" the proof system is ready. On the PQ-CL breakout of 15 December, Mark (ethDreamer) noted
that the slower prover of December had never been benchmarked on a devnet (machine-made summary). Hardware minimums of
16 cores were suggested for aggregators in the lean interop calls. The leanVM measurement post (ethresear.ch 26227)
reports that folding gives no gain over full-verifier recursion today. A survey of aggregation trees lists the optimal
tree construction as open.

**What would settle it.** Benchmarks of the current leanVM at committee sizes of 1,500 to 2,000 on named hardware, and
a devnet that runs the full pipeline at mainnet scale. Read the date of every benchmark: the README changed several
times in November and December 2026. The README machine is a laptop; the leanVM site lists four machines, with
0.94-1.59 s on 8 threads for an aggregation of 1,300 signatures.

**Background.** Chapter 27, Sections 27.4-27.8; Chapter 28, Sections 28.4 and 28.5.

### 43.2.10 The size of the validator set

**The question.** How many validators must vote, and how often?

**Why it is hard.** Every load number in Chapters 28 and 31 is proportional to the number of voters. PQ Orbit answers
the question for one fork: 8,192 voters per epoch, whatever the size of the set. For the time after it, the question is
open again. Merging validators (EIP-7251, on mainnet since May 2025) reduces the count. For a long time this was slow;
now it is fast. There were 786,795 active validators on 18 November 2026, 736,480 on 7 December (Kiraly's count) and
679,424 on 23 December (beacon API). Our sources do not say how many were merged and how many left. A cap reduces load
but changes who can vote.

**The positions.** The strawmap of 2 November 2026 had a note about a cap of 128K attesters; the version of 14 December
has only the long-term wish to "return to 1M attesters". The leanroadmap goal is a minimum stake of 1 ETH. For PQ-DC a
written proposal exists since 4 December, the "finality participation cap" (author aelowsson, EIPs pull request #12809,
open; **Proposed**): only the validators with the largest balances cast finality votes, and the others keep proposals,
head votes and custody. PQ Orbit uses the same idea in a stronger form. The debate about concentration (Section 43.2.2)
is therefore also a test for this proposal.

The signature size matters as much as the count. Kiraly's model compares designs at equal numbers of voters: with only
8,192 voters per epoch, PQ-Gasper would need 2.4 MB per slot at a node, about as much as PQ Orbit with 2.70 MB. The
proofs pay off only when many validators vote.

**What would settle it.** The experience with PQ Orbit: how far operators merge their validators before and after Izar.
Then a decision on the number of voters that the design after it must support.

**Background.** Chapter 28, decision box "validator-set size and voting frequency"; Chapter 31, Section 31.9.

### 43.2.11 The open parts of decoupled consensus

**The question.** If PQ-DC is chosen one day, how does it handle its head votes and its finality votes?

**Why it is hard.** The design moves the large broadcast off the critical path, but the moved part still needs a
pipeline. With rounds of 8 slots, as in the specification, 786,795 / 8 ≈ 98,300 finality votes of 2,369 bytes arrive
per slot, and they must be aggregated across slots. Head voters are chosen by a verifiable random function, and each of
the about 512 head votes per slot carries a proof of 1,320 bytes. These proofs cannot be aggregated, so a head vote has
3,633 bytes and a slot about 1.86 MB of them (our estimate).

**What the `pq` branch settled.** EIP-8453 on the `pq` branch fixes the head-vote lottery (512 expected tickets, "an
expectation, not a bound"), the fast lock at 327 tickets, the unlock at 277, `SLOW_LOCK_WINDOW` at 32 slots, and rewards
and penalties. Chapter 31 describes the mechanism.

**The positions and open items.** Francesco D'Amato, a co-author of PQ Orbit, said on ACDC #193
(10 December 2026): "This probably remains, like, the long-term solution, but, like, definitely does not seem like the
path that we should be going down now" (01:06:55). These parts are not written:

- head votes: how their signatures are proven, and who aggregates them;
- the finality gadget: a proof that spans several slots, and the aggregate topics;
- the networking design: a strawman with rounds of 32 slots, 64 vote subnets and four aggregation subnets exists
  (Yann Vonlanthen's choices, text by agents, not reviewed by him). It estimates finality at 774 s with 95 %
  participation, against 954 s for Gasper today. None of this is in a specification branch;
- Goldilocks or a full stabilisation gadget, the fork transition, and the slasher.

**What would settle it.** A complete specification and a devnet. The specification has not changed since early
December.

**Background.** Chapter 31, Sections 31.3 and 31.5.

### 43.2.12 Smaller items

- **Front-running of new deposits.** After Izar a deposit for a new validator is not signed. An attacker who sees it
  can send a small deposit for the same key first, with a withdrawal address of the attacker. EIP-8394, a new deposit
  contract with a proof of possession, would close the gap (**Specified**, Draft of 11 December). For full safety it
  needs a list of all keys that were already used. Potuz opposed any version in which Hegotá must fill this list,
  because it would delay the fork (PQ-CL breakout #11, 18 December). The preregistration of EIP-8205 was removed from
  Izar on 22 December. So the first post-quantum specification has no protection yet (Section 41.4.6).
- **Hash agility.** The registered key is bound to one scheme and one hash. What happens to the registrations if an
  audit or an attack forces a change is not specified (Section 41.4.4).
- **Validators with `0x00` credentials.** Their stake is locked for good at Izar if they do not change their
  credentials before. How many owners can still be reached is unknown (Section 41.5).
- **Slashing before Izar.** Attester slashings are switched off from 7 January 2027 to Izar (EIP-8560), because a forger
  of BLS signatures could slash honest validators with them. In this window a double vote costs nothing automatically.
  Proposer slashings stay (Chapter 21).
- **More reorganisations after Glamsterdam.** After the fork of the Hoodi test network, about 3.6 % of the first slots
  of an epoch were reorganised, against 1.1 % before (chat of ACDT #108, 21 December, 00:18:24). This is a first look,
  and the cause is open.
- **Repacking votes after a reorganisation.** Nobody can take a signature out of an aggregate proof. In leanVM a new
  proof can publish chosen votes of an old one, but this costs a recursion step, and no draft says who does it. PQ
  Orbit does not have the problem, because its blocks carry the votes one by one. A design
  with proofs has it again (Chapter 27, Section 27.8).
- **Slot length.** Quick slots (EIP-8198, 10 s) were declined for Hegotá on 12 November 2026. The transcript records
  Potuz's reason: "Gasper and PQ would not work with 10 seconds". The strawmap places them in K*.
- **One-round finality.** Raising the finality threshold from 2/3 to 80-83 % and accepting a fault bound below 20 %
  was discussed; no specification exists. The strawmap shows it in L* (Chapter 31, Section 31.9).
- **Inclusion lists after FOCIL.** FOCIL (EIP-7805) was declined for Hegotá on 10 December 2026 (ACDC #193), after its
  champions had withdrawn it. Its specification lives on as a feature without a fork. Open: whether it returns, and how
  inclusion lists work with post-quantum transactions. Jihoon Song argued that lists with recursive proofs would need
  a delay of one slot or 8 includers instead of 16 (ethresear.ch 26292; Chapter 16).

## 43.3 Dissemination and the network stack

The post-quantum era asks the gossip layer for three things it was not built for. The first is a beacon block of up to
2.3 MB within 3 s, which comes with Izar (Section 43.2.3). The second is an execution payload of megabytes in a fraction
of a slot, which comes with the gas limit of Glamsterdam. The third belongs to the designs after PQ Orbit: thousands
of small votes per second, and proofs of hundreds of kilobytes, without sending each one eight times. So the problems
of this theme are about the shape of the broadcast layer. None of them blocks Izar, because gossipsub is its base case.

### 43.3.1 Extend gossipsub, add a coded broadcast beside it, or replace it

**The question.** For the loads of 2027 and later, should Ethereum keep gossipsub and extend it, run a coded
broadcast beside it for large objects only, or move to a new stack (ethp2p)?

**Why it is hard.** This is the duplicates-latency-robustness triangle of the book in its sharpest form. Gossipsub
pays for robustness with copies: in 2024 measurements on Holesky, sent IHAVE messages took 23.4 % of a measuring
node's bandwidth, and duplicates an estimated 42 % (only the received duplicates were measured; Chapters 19 and 20).
Each relay must receive a whole message before it validates and forwards it, so a large message pays its full transfer
time at every hop. In the simulator of Chapter 20, a 2 MB message in an all-home network took 17.0 s with the mesh and
2.3-3.1 s with coded broadcast. But gossipsub v1.1 has a security record of years, and a new stack has a record of
simulations. A second stack also doubles the attack surface and needs a rule to remove duplicates between the two
paths.

**The positions.**

- *Extend gossipsub.* This is what the network does in practice: gossipsub v1.3 extensions, partial messages for columns
  (on by default on mainnet in Lighthouse since October 2026, according to the call summary), batch publishing. Several
  further libp2p proposals are open: Waggle (#732), Topic Streams (#729), choke (#681), v2.0 lazy push (#653), PREAMBLE
  (#654, #706, #720). For Izar, ACDC #194 kept gossipsub and requires no new protocol. The smallest step on this road is
  Kiraly's Gossipsub-Plus: the same messages, one request at a time, paced announcements. It carried a normal PQ Orbit
  slot in his simulation, but not a payload of 5.6 MB (Section 43.2.3). The next step is his Gossipsub-PushPull: two
  pushes, then announcements. Both have been open drafts in `ethereum/network-specs` since 26 December (#345 and #346;
  Chapter 20, Sections 20.7.6 and 20.7.7).
- *Move away from gossipsub.* Age Manning (2025-11-26) spoke of "moving more towards custom implementations ... and
  shifting from gossipsub".
- *Coded broadcast beside gossipsub.* ethp2p's shared QUIC connection lets its streams run beside libp2p; its first
  stated target is execution-payload propagation after Glamsterdam, through a test deployment in Prysm (ethp2p issue
  #12). Two lean clients run it today as an extra network and remove duplicates at the consensus layer.
- *Replace.* The strawmap places "p2p unification" in fork L*.
- *A new pubsub on the same connections.* Waggle carries objects made of pieces and leaves every dissemination rule to
  the application (Chapter 34). A first specification was merged into `ethereum/network-specs` on 11 December 2026
  with the status `experimental`. Drafts bind payloads, votes, proofs and beacon blocks onto it. All are **Proposed**.
- *A better schedule on any carrier.* SEACAST (Chapter 35) pushes a little and lets peers ask for the rest, with
  bindings onto gossipsub, Waggle and its own stream. In Kiraly's simulation of a full PQ-Gasper slot (1,000 nodes,
  ethresear.ch 26514), SEACAST was the only one of four setups that delivered every kind of message to every class of
  nodes in time. The code of these runs is public. Nobody outside its author's work has reproduced them.

The client teams have not converged. On P2P call #13 (16 December 2026, machine-made summary) two developers found it
too early to choose one protocol and wanted room for tuning.

**What would settle it.** Measured copy factors for large messages on gossipsub with `IDONTWANT` (whose real-world
benefit is disputed, `discord-cl-networking.md`), and a benchmark of ethp2p for post-quantum objects, which was
prototyped but not benchmarked (lean interop call #48). For Waggle and SEACAST: the same binding run by two
independent implementations on one network with home links, against Gossipsub-Plus, and with peers that announce
pieces but do not serve them (Section 34.7.3). The devnets of December 2026 did the first part of this for proofs
(Section 43.3.2); the devnets of PQ Orbit can do it for blocks.

**Background.** Chapter 20 (decision box "extend gossipsub or replace it"); Chapters 32 to 36; Chapter 37, which
puts the candidates side by side and lists the evidence that is missing for each.

### 43.3.2 Proofs on a global topic

PQ Orbit sends no proofs, so Izar does not need an answer. The question decides whether the step after it can have
aggregation, and EIP-8288 asks a similar one for transactions (Section 43.5.1).

**The question.** How do 64 aggregate proofs per slot, each about 250 KiB, reach every node in time?

**Why it is hard.** A proof cannot be checked in parts; a relay must hold it whole or trust a commitment to its pieces.
Chapter 28 estimates 0.61 s per hop for a home relay that sends 217 kB to 7 peers at 2.5 MB/s, against about 12 ms plus
latency for a data-centre relay.

**The positions and the measurements.** PQ-Gasper limits the copies at the sender: its four aggregators per committee
take turns, and one that has received a complete aggregate stays silent (Section 28.8.1). For the transport, WOOF
(EIP-8529, **Devnet**; open pull request #12792) cuts a proof into 64 pieces under one signed Merkle root and sends
them over Waggle. Its price: "an aggregator can make the network disseminate an invalid proof" (Section 34.6).

Three devnets compared the transports between 8 and 15 December 2026 (report by Kamil Salakhiev, 65,536 validators on
182 nodes, of which 25 have home links of 50/15 Mbit/s). With 16 committees per slot, these are the 95th percentiles
of the time until a supernode and a small node held a committee's aggregate:

- gossipsub (pq-devnet-2): 0.5 s and 12.3 s;
- WOOF with an early push (pq-devnet-3): 6.2 s and more than 24 s;
- WOOF with announce and pull only (pq-devnet-4): 2.9 s and 6.9 s.

The report calls the last one "the safest for the network as a whole". Without the nodes of three clients that behaved
differently (Lodestar, Nimbus, Prysm), the small nodes needed 15.8 s, 12.6 s and 2.6 s. The devnets did not cover the
worst case, in which all 64 aggregators send. Erasure coding of the pieces helps against peers that announce but do
not serve: in the report's simulation, small nodes stayed at about 4.4 s with up to 10 % of such peers, against 5.0 to
5.4 s without coding.

**What would settle it.** The same comparison with all aggregators sending, with today's proof size (252 KiB instead of
the 175 to 213 KB of these devnets), and with corrected clients. pq-devnet-5 is planned, probably with WOOF again.
PQ-DC would remove the problem from the critical path, but not from the network.

**Background.** Chapter 28, Sections 28.4 and 28.8; Chapter 34, Section 34.6; Chapter 36, Section 36.8.9.

### 43.3.3 Is payload propagation the next bottleneck?

**The question.** Does the execution payload need its own fast broadcast (EIP-8411: the payload envelope cut into 64
chunks, Merkle-committed in the bid), and in which fork?

**Why it is hard.** Under ePBS the builder publishes the payload late, and the payload grows with the gas limit, which
rises to 200M on mainnet with Glamsterdam. Kiraly estimates the largest payload at that limit at 5.6 MB. Proponents see
a coming bottleneck; opponents see no data yet.

**The positions.** Hegotá will not have it: EIP-8411 was declined on ACDC #193 (10 December 2026), after its champion
had withdrawn it. For the change speak Csaba Kiraly, Kamil Salakhiev, Potuz and builders. In Kiraly's PQ Orbit slot, a
payload of 1.68 MB that a home builder published reached no node in time under gossipsub or Gossipsub-Plus, and every
node under SEACAST (ethresear.ch 26514). Lodestar and Teku developers had asked for mainnet data first. Three open
pull requests would change the text: #12535 puts the block access list first in the chunk stream, #12671 moves the
chunks onto Waggle (Chapter 34), and #12674 adds a chunking descriptor and Reed-Solomon coding and leaves the schedule
to each node (Chapter 35). A related draft, EIP-8513 (#12706, open), sends encrypted payloads early and only the key
at the deadline.

**What would settle it.** Payload arrival times on mainnet after 26 January 2027, at the higher gas limit, for home
nodes separately. If the blocks of PQ Orbit get chunks (Section 43.2.3), the payload could use the same format.

**Background.** Chapter 16; Chapters 33 to 35.

### 43.3.4 Attestation bandwidth

**The question.** Should attestations be bundled, or their common `AttestationData` gossiped once, instead of
carrying it in every message?

**Why it is hard.** Redundant aggregates and per-attestation signatures dominate message counts today. A 2024 post
(ethresear.ch 19157) claimed attestations are "responsible for 90% of the traffic" and that gossiping
`AttestationData` separately "would halve" that traffic. With signatures of kilobytes the picture turns around: the
signature is almost the whole message, and nothing in it is shared.

**The positions.** EIP-8334 (bundled attestation propagation, open pull request #11905) was declined for Hegotá on 10
December 2026; its champion had withdrawn it. With post-quantum signatures, bundling saves little: a bundle of 20
votes is 144 + 20 × (8 + 2,264) = 45,584 bytes against 20 × 2,408 = 48,160 bytes for separate votes, 5.3 % less. Izar
takes the simple road. All 256 votes of a slot, 616,448 bytes, travel as single messages on one subnet to which every
node subscribes. That is 96 times fewer votes than under PQ-Gasper. "For attestations I really think we should be
fine", Francesco D'Amato wrote about gossipsub (chat of ACDC #194, 01:21:09).

For more voters the problem stays open. In simulations gossipsub could not deliver one PQ-Gasper subnet of about 1,600
votes to home nodes on EIP-7870 links; it passed every link class at about 300 votes per subnet (Section 36.5). The
alternatives announce votes with bitmaps and let peers pull them: Pollinate on Waggle, and SEACAST (Section 36.8.10).

**What would settle it.** For Izar: the delivery time of the 256 votes on the devnets of PQ Orbit, together with the
block of the same slot (Section 36.11.2). For the designs after it: runs of a vote broadcast at the full load of
Chapter 36 by a second group.

**Background.** Chapter 21; Chapter 28; Chapters 34 and 36.

### 43.3.5 Coded broadcast without a stake-weighted relay set

**The question.** Can erasure-coded or network-coded relay keep its gains in a permissionless network that protects
validator privacy?

**Why it is hard.** Solana and Monad show that coded relay works when the relay set is known and weighted by stake.
Ethereum's network has neither a public map of validators nor a wish to create one (Chapter 24).

**The positions.** Random linear network coding (Potuz 2025; homomorphic signatures, February 2026), segmentation
with push and pull ("Wen fast payload broadcast?", ethresear.ch 25913), gossipsub partial messages, and Turbine- or
Rotor-style relays (`p2p-foundations-attacks-alternatives.md`).

**What would settle it.** Simulations with adversarial relays and home nodes, then a devnet.

**Background.** Chapter 5; Chapter 33.

### 43.3.6 The open questions of ethp2p itself

ethp2p is the most complete proposal for a new stack, and its own documents list what is missing. Before it can carry
a payload or a proof on mainnet, these need answers (Chapter 33, Section 33.12):

1. **A binding for the root.** Every piece now has a Merkle proof, but nobody vouches for the root yet. Either the
   builder's bid commits to it (a change of a consensus object, so a fork) or a second signed message does.
2. **Double signing.** How many roots per slot and builder may a node admit? Each node keeps the first one it sees.
3. **The code word.** No node checks that the parity shards fit the data shards. A dishonest origin can make honest
   nodes decode different objects. The repair, to encode again and compare the root, costs time after decoding.
4. **The parity construction.** The notes do not specify it, so a second team cannot build a compatible
   implementation (issue #7, open). The Zig and Rust ports speak an older wire format.
5. **Coexistence with gossipsub**: replace the topic, run a parallel topic, or use a fallback, in a fleet of mixed
   clients, without paying for both.
6. **Peer scoring.** The engine reports faults and applies no penalty. A slow sender can also hold shard numbers for up
   to 10 s if it stays just above the least pace (our analysis, Section 33.7.3).
7. **Larger and dirtier tests.** The published run has 500 nodes, one object at a time and no signature checks.
8. **Large evidence.** Every piece repeats the signature over the root. A post-quantum signature makes that 1.7 % of the
   largest PQ Orbit block, but 15.6 % of a proof of 252 KiB (Section 33.13).

The December rewrite settled three older questions: an object now has an end time that fits the slot, sessions per peer
have limits, and the notes are in the public domain (CC0).

**Background.** Chapters 32 and 33.

### 43.3.7 Smaller items in the gossip layer

- **Peer scoring standardisation.** Scoring is still specific to each client. A new client team in 2026 was told that
  peer scoring "is mostly up to implementation ... kind of self-regulating" (Chapter 20).
- **Gossip parameters.** ProbeLab recommends a 1 s heartbeat and limits on IWANT; the parameters remain 0.7 s and
  D = 8 (Chapter 19).
- **Forwarding of IGNOREd messages.** Lighthouse defers; Nimbus does not; go-libp2p now re-validates local
  re-publishes (Chapter 20).
- **Timing games against faster propagation.** Saved gossip milliseconds can be absorbed by proposers who wait
  longer (0.0065 ETH per second of delay, 2023). Under ePBS the game moves to the builder's reveal time. Who captures
  the saved time depends on deadline and fork-choice design (Chapter 16).
- **Payloads that are slow to execute.** Malicious payloads caused up to 12 s of execution on Glamsterdam devnet 8
  (ACDC #191). Whether payload-timeliness or fork-choice rules must become stricter is open (Chapter 16).

## 43.4 Data availability

PeerDAS as shipped in Fulu is subnet sampling only: a node without validators custodies 4 of 128 columns, a
validator at least 8. The open problems of this theme are about how far that design scales, and about the KZG
commitments under it, which a quantum computer breaks.

### 43.4.1 When to raise blob capacity again

**The question.** When should the next blob-parameter-only fork raise the blob target, and which network changes
must come first?

**Why it is hard.** PeerDAS made the typical node cheaper, but the tail got worse at high blob counts: columns depend
on the proposer's uplink, on `getBlobs`, on the subnets and on supernodes, and the slowest of them sets the tail
(Chapter 23, Section 23.8). Demand was low in 2026: client developers quoted 3.9 blobs per slot in June and "below 5
blobs/block on average" in October. Raising capacity early wastes nothing if the network holds; raising it late may
miss demand. Izar adds a side effect. Custody grows with the stake of a node, and a node with one validator of
8,192 ETH must keep all 128 columns. So the operators who merge their validators for the core also become supernodes.

**The positions.** MigaLabs (2026-01-15): no further increase until high-blob miss rates normalise and demand appears.
Chainbound: tail latency and attestation rates worsen with blob count; it proposed a seeding network of supernodes.
In the Discord (2026-10-09) one researcher argued for preparing for latent demand; another asked whether the network
can sustain high bandwidth; a networking researcher replied that capacity needs networking changes made in advance;
a testing lead said an increase could be scheduled in about three weeks if usage trends up.

**What would settle it.** Tail latency and missed-slot rates at 21 blobs after the improvements of Chapter 23,
Section 23.10 (partial messages, sparse blobpool) are deployed.

**Background.** Chapter 23.

### 43.4.2 The sparse blobpool: when, and with which Engine API

**The question.** When do nodes use the sparse blobpool (EIP-8070, which makes execution clients fetch only the cells
that match their consensus client's custody), and what shape does the Engine API take?

**Why it is hard.** EIP-8070 crosses both layers. The execution client must learn the custody columns from the
consensus client, and the consensus client must fetch cells (`getBlobsV4`), which most consensus clients lacked in
June 2026. The blob pool is also an attack surface of its own: replace-by-fee, selective withholding and eclipse
are listed as open points in the EIP.

**The positions.** The wire part exists: `eth/72` is the current version of the `eth` protocol in the specification.
Clients differ. On 23 December 2026 Geth and Nethermind offer it, reth keeps it behind a flag, Besu serves cells
without advertising the version, and Erigon has none of it (Section 10.12). EIP-8070 is in Last Call; its deadline of
1 November has passed without a change. It is listed only among the networking EIPs of Glamsterdam, not as an item of
the fork. Whether `custodyColumns` belongs in `forkchoiceUpdatedV4` (Potuz) or in a separate call is unresolved.
Whether `getBlobs` should be V3, a `hasBlobs` call or V4 with cells is open. Clients also disagree on a wire detail,
the position of the request ID (Magicians thread, 2026-11-05).

**What would settle it.** A decision on the Engine API call shape, consensus-client support for cell retrieval, and
a period on Hoodi, which has the rules of Glamsterdam since 15 December.

**Background.** Chapter 10, Sections 10.6.3 and 10.12; Chapter 11; Chapter 23.

### 43.4.3 Post-quantum data availability

**The question.** When should KZG be replaced, and by what? The only concrete draft is EIP-8479 (Merkle commitments
per blob plus a LeanDA proof that the cells form a code word), an open pull request since 2026-10-26.

**Why it is hard.** KZG gives PeerDAS small proofs per cell (48 bytes) and cheap checks. The hash-based replacement
costs 224 bytes per cell, about 8-10 % more per column at today's cell size, and moves seconds of proving work to a
"proof producer". It depends on the proving stack of Chapter 27 and on the aggregating mempool of EIP-8288, so it can
only move after them. Izar does not touch data availability. After it, the KZG commitments are the last part of the
consensus layer that a quantum computer breaks.

**The positions and open items** (Chapter 40, Section 40.7):

- *Who proves*: the blob submitter, a mempool aggregator or the builder. The draft names a role, not an actor. The
  answer decides whether senders need prover hardware.
- *Cost of the draft's own construction*: the benchmarks are for a Poseidon-based prototype and for leanVM's Keccak-256
  circuit. Neither is exactly the construction of the draft (Section 40.3.4).
- *Small blobs*: the separate draft EIP-8521 allows blobs of 2,048 bytes. At equal blob gas they would put about 2.8
  times more bytes on the column network than full-size blobs, because the network carries a path per column (Section
  40.5.1).
- *Timing*: the plan of the Ethereum Foundation's post-quantum team puts it into a fork after Izar, when leanVM is
  ready. No fork includes EIP-8479.
- *Security analysis*: the formal proof covers the abstract scheme, not the recursion path or an implementation. Its
  bound is also loose: with a 128-bit hash it "becomes vacuous at roughly Q = 2^85.3" hash queries, not at 2^128.
  On 24 November 2026 Benedikt Wagner proposed a variant that hashes a second proof into the challenge and proves a
  bound close to 128 bits in Lean, at the price of a second SNARK per commitment (ethresear.ch 26285; Proposed).
  Whether EIP-8479 adopts it "depends on how big the efficiency impact would be" (Wagner).

**What would settle it.** Benchmarks of the draft's construction inside leanVM (with one SNARK and with two), an
assignment of the proving role, and a fork placement.

**Background.** Chapter 40.

### 43.4.4 Scaling the sampling design

- **Reconstruction.** RowDAS (EIP-8371, declined for Hegotá) against relying on supernodes; consensus-specs PR #4657
  on publishing only custody columns is open (Chapter 23).
- **One dimension with smaller cells, or two dimensions.** Smaller cells of 32 field elements, against FullDAS with
  separate row and column sampling. The per-message overhead at 200 or more blobs and the cost of a vertical
  extension on the critical path are the arguments (Chapter 23). Under EIP-8479 every smaller sample also pays a path
  and proving time (Chapter 40, Section 40.5.3).
- **Ahead of time or just in time.** Blob streaming and tickets (ethresear.ch 24202) would make pre-propagation
  reliable and sampled; under ePBS builders reveal columns after the attestation deadline (Chapter 23).
- **Partial messages in production.** Scoring of peers that send partial messages, eager push policy, mixed networks
  and IHAVE leakage, and client coverage (Teku was behind in September 2026) (Chapter 20, Chapter 23).
- **Execution proofs.** Caps of 400 KiB or 4 MiB for proofs, and whether payload blobs (EIP-8142) plus PeerDAS can
  carry the payload when attesters stop downloading it. Optional execution proofs (EIP-8025) were declined for
  Hegotá at ACDC #189 (Chapter 16).

## 43.5 The execution-layer network and transactions

The main choices for the execution side of Hegotá were made on ACDE #251 (17 December 2026) and ACDC #194 (22
December). Scheduled are frame transactions (EIP-8141), an account setting that turns the ECDSA key off (EIP-7851), a
restricted `ecRecover` (EIP-8151), a reserved opcode (EIP-8163) and a `SELFDESTRUCT` that only moves the balance
(EIP-4758). The key registration (EIP-8483) and two clean-ups of the consensus layer (EIP-8015, EIP-8365) join them.
More than twenty other proposals were declined. The open problems are now what these choices leave for the network.

### 43.5.1 Post-quantum transactions on the wire

**The question.** How do post-quantum transaction signatures, and the proofs that replace them in blocks, travel
between execution clients?

**Why it is hard.** A leanSPHINCS signature is 6,772 bytes against 65 for ECDSA. EIP-8288 takes signatures out of the
block and replaces them with recursive proofs made in the mempool, so every mempool node becomes a prover with a
standing upload of 8-17 Mbit/s and a proving job about every second (Chapter 39). That makes the mempool a second
aggregation network, with the same questions as the aggregated designs of the consensus layer.

**The positions.**

- *First without aggregation.* Hegotá schedules only the signatures, not EIP-8288. Until a later fork, every
  signature stays in the block: 23,500 gas for the check plus the price of its bytes. EIP-8288 has no fork. On 15
  December Vitalik Buterin named the fork after Hegotá as a "tentative internal plan" (chat of the PQAI community
  call); a week later that fork became Izar with PQ Orbit, and no call has placed EIP-8288 since.
- *Wire protocol.* Four drafts form a chain after `eth/72`: EIP-8408 (`eth/73`, indexed cell masks), EIP-8512
  (`eth/74`, dependency proofs), EIP-8437 (`eth/75`, proof wrappers for EIP-8288) and the open pull request of EIP-8479
  (`eth/76`, post-quantum data availability). The first three are merged Drafts (**Specified**). Their texts for the
  protocol document are open pull requests (`network-specs` #322 to #324). None is scheduled. Pull request #12784 would
  reduce EIP-8437 to aggregates only, and #12787 adapts EIP-8288 to the proof frames of EIP-8141. The authors of
  EIP-8408 themselves say measurements are needed.
- *Push or fetch.* Push proofs to some peers every interval, or announce coverage and let peers fetch. Open items
  include the number of push peers, the interval against the prover's speed, who aggregates, caps per wrapper, and
  proof reuse (Csaba Kiraly, "EIP-8288: the networking side of recursive aggregation", ethresear.ch 26263). A cap of
  16 STARKs per block would limit privacy transactions to about 1.3 per second.
- *What is signed.* The signing hash of a frame transaction is now a SHAKE256 hash of 40 bytes over the RLP form.
  Whether it becomes a Merkle tree hash over an SSZ form (EIPs pull request #12845) is to be decided around ACDE #252.
- *More verifiers.* EIP-8141 has three built-in verifiers, among them `LEANSPHINCS_VERIFIER`. SLH-DSA (EIP-8562),
  ML-DSA-44 and larger classical curves are proposed for users who need NIST standards, and are declined by default.
  A general opcode for the Keccak permutation (EIP-8563) is planned by default. The last discussion is due on 29
  December (Section 39.3.3).
- *Inline or segregated witnesses.* The scheduled design carries the signature inside the transaction's proof frame.
  EIP-8504 (open PR #12672) would keep it beside the transaction. LambdaClass compared four such designs on one client
  (ethresear.ch 26304, 27 November 2026): without aggregation a 200M-gas block holds 270-385 leanSPHINCS transfers
  (with the 7,740-byte signature of that month), against 7,677 with secp256k1. With a builder's proof it holds
  2,989-3,591, but building the block took 7.6-9.3 s, and peers still carry every raw signature. Open: how a
  transaction keeps one identity when its proof is removed later.
- *Key lifetime.* The scheme has two profiles (Section 26.11.2): a standard key may sign 130,687 times, an automated
  key 33,981,680 times. A verifier cannot tell them apart, and "Neither the verifier nor the protocol enforces" the
  limit. 130,687 signatures are about 100 a day for 3.6 years (our arithmetic). So wallets must count signatures and
  change the key in time. Who counts when several devices share one key is open (Section 39.8.4).

**What would settle it.** Mempool measurements on the Hegotá devnets with leanSPHINCS transactions: bytes per node, and
the time until 95 % of the nodes have a transaction. For aggregation: measurements of the wrapper protocol on a testnet
(the daisugi testnet runs EIP-8288 at version 0.3), a rule for transaction identity, and a fork.

**Background.** Chapter 39; Chapter 10.

### 43.5.2 Mempool views and announcements

**The question.** Should transaction announcements carry more metadata, and should nodes keep only part of the pool?

**Why it is hard.** More metadata helps scheduling but costs bytes on every announcement. Partial views save
bandwidth but make the pool easier to manipulate. Both matter more when a transfer grows from about 265 bytes to about
7 KB.

**The positions.** EIP-8077 (sender and nonce in announcements) was declined for Hegotá on ACDE #251, and EIP-8094
(a blob pool keyed by versioned hash) earlier. Neither needs a fork, because `eth` versions are negotiated between
peers, so both can return as part of a new version. Several "mempool sharding" proposals exist. CHAMP-style peer
scoring stands against EIP-8070's rejection of normative scoring.

**What would settle it.** The share of the mempool traffic that announcements cause under post-quantum transactions,
measured on a devnet with realistic gaps between nonces.

**Background.** Chapter 11.

### 43.5.3 History, sync and state

- **Retention window.** Clients converged on 33,024 epochs, the consensus-layer window that applies until Gloas;
  the specifications point to `HISTORY_PRUNE_EPOCHS` = 14,299 epochs, the Gloas formula. Glamsterdam makes the shorter
  window real on 26 January 2027. Developers question the safety basis of the formula. A further cut (EIP-8383) was
  declined for Hegotá (Chapter 12).
- **Who serves expired history.** `etha` (EIP-7801), the Portal history network inside execution clients, torrents
  and era files over HTTP all coexist. Nobody has committed to a mandatory mechanism; receipts are the pressure point
  for staking operators (Chapter 12).
- **From snap/2 to snap/3.** snap/2 (EIP-8189) is the current version in the specification. Open are how long snap/1
  lives and whether access lists of orphaned blocks are kept for reorg recovery. A draft of snap/3 (`network-specs`
  #341, 18 December) lets a server offer only a moving window of the state, so that nobody has to serve all of it
  (Chapter 12).
- **Binary Engine API**: experimental for Glamsterdam; the benefit of HTTP/2 is unproven (Chapter 13).
- **Specification hygiene** in `ethereum/network-specs`: many small corrections were merged on 11 December. Open are
  the pooled encoding of type 3 transactions (PR #281), frame-transaction receipts (#283), integer encodings of block
  access lists (#284), an ENR `snap` entry (#287), the bit order of the cells bitmap (#293), the slot number in the
  block header (#305) and the reaction to undecodable transactions (#336) (Chapter 10). These are small, reviewable,
  and a good place to start (Section 43.13).
- **The retirement of ECDSA**: whether and when to set `SECP256K1_RETIREMENT_TIME` for accounts that never migrate. It
  is still "TBD" in EIP-8425, which keeps one recovery path, a proof of knowledge of the wallet seed (Section 39.7).
- **What breaks when an account turns ECDSA off.** Hegotá does it with EIP-7851 and EIP-8151. Then `ecRecover` no
  longer accepts the old key of a migrated account. Contracts that call it directly, such as many permit tokens,
  refuse such an account, and some could lock its funds. EIP-8565, an instruction by which an account vouches for a
  signature, is tested on hegota-devnet-1; its design is open until the freeze (Chapter 39).

## 43.6 Transport, identity and discovery

### 43.6.1 Node identity after elliptic curves

**The question.** What key identifies a node once a quantum computer can break secp256k1, what is the node ID, and
what replaces the 300-byte ENR? (Section 43.6.5 asks the same question for a classical attack.)

**Why it is hard.** A node must be found before it can be authenticated, and the record that lets it be found has
room for 300 bytes; no post-quantum signature fits in it or in a 1,280-byte discovery packet (Chapter 38). Discovery
and both handshakes rest on the same identity. A quantum attacker who can forge identities can impersonate bootnodes,
the signer of a DNS list, or a validator's trusted peers (Chapter 24, Section 24.9).

**The positions.** Node IDs will be hashes of the large keys; that much is agreed. A KEM key with authentication that
needs no signature (the "Tectonic" proposal for RLPx, March 2026) stands against a lattice signature such as ML-DSA
(libp2p specs PR #710). The newest step is the QUIC draft of December 2026 (Section 43.6.2). Its authors accept that a
post-quantum record cannot be signed: the record would carry only the hash of a key or certificate, and a node would
fetch and check the full record in the handshake. Discovery itself is to move onto the same QUIC transport later (P2P
call #13, 16 December). For that part no text exists, so a post-quantum discv5 is still an **Idea**.

**What would settle it.** A concrete post-quantum discv5 and ENR design with measured lookup costs on a large
simulated network, and with an answer to records that lie. Any node that passes on an unsigned record can change it
(our reading).

**Background.** Chapter 38; Chapters 8 and 18.

### 43.6.2 The execution-layer transport

**The question.** Should RLPx be upgraded in place, or replaced by QUIC with TLS, and can both layers share one
transport?

**Why it is hard.** RLPx's cryptography has not changed since Frontier in 2015, and its encryption has been called
broken since about 2019. Every execution client must change at once if the handshake changes, but no fork is
needed. The priority was contested through the autumn. Accounts and validators come first.

**The positions.** Two drafts of 2026 must not be confused. The first (`network-specs` #276) was merged on 8 December
as `webtx/1` over WebTransport. It lets browsers send transactions and does not replace RLPx. The second is #340,
"QUIC between nodes", by Felix and Bosul (**Proposed**, open since December). It would serve both layers, replace the
libp2p handshake, and exchange node records inside the TLS handshake. Open points from the call of 16 December: QUIC
allows a server to send only three times as many bytes as the client has sent, about 3,600 bytes, which a post-quantum
certificate exceeds; and some client teams want to keep parts of libp2p. No decision to deprecate RLPx exists, but the
README of `network-specs` already calls it "the legacy transport of the execution layer".

**What would settle it.** An interoperable implementation of #340 in two execution clients and one consensus client,
with the time and bytes of a post-quantum handshake.

**Background.** Chapter 9 (decision box "Patch RLPx, replace it, or leave it alone"); Chapter 32; Chapter 38.

### 43.6.3 Hybrid key exchange on libp2p Noise, or the end of Noise

**The question.** Should libp2p's Noise handshake over TCP get a post-quantum key exchange, or should the path with
Noise disappear?

**Why it is hard.** On QUIC, hybrid X25519MLKEM768 is negotiated by TLS libraries when both sides support it. One
mainnet node measured in December 2026 that 96 % of its inbound and 76 % of its outbound QUIC connections used it
(Section 38.6.1).
The TCP path with Noise is still classical. A TCP path is wanted for networks that block UDP.

**The positions.** Two designs compete for a hybrid Noise: `/noise-mlkem768-hfs/0.1.0` (libp2p specs #727) and
`Noise_hybridXX`. Both are open. On P2P call #13 the discussion moved past them. QUIC support is mandatory from
Glamsterdam, so that "in the next fork" mplex and later TCP with Noise can go (Lucas Saldanha, 01:20:51, recalling a
plan of mid-2026). Lighthouse wants to keep "Yamux and TCP". Felix prefers TLS on TCP as well, with the same setup as
on QUIC: "if we actually have to convert this to PQ, we only really have one shot" (01:27:16).

**What would settle it.** The share of nodes that can only be reached over TCP, measured after Glamsterdam. Then one
decision: TLS on TCP, hybrid Noise, or no TCP.

**Background.** Chapter 38, Sections 38.5 and 38.6; Chapter 41, Section 41.3.

### 43.6.4 Discovery and connection management today

- **Turning off discv4** on the execution layer. The specification now calls it the "legacy discovery protocol of the
  execution layer". Geth's maintainer wants it off by default; Nimbus will not turn it off unless other clients commit
  to discv5; Besu's mainnet default still includes v4; some Hive discv5 tests fail. No common date exists (Chapter 8).
- **Topic discovery** (TopDisc), merged in June 2026, is not deployed. Pull request `network-specs` #338 (13 December,
  open, no review yet) would rewrite most of it: a new search algorithm, an explicit cap for the waiting time and a
  fixed ENR key (`ng`). It answers several old questions and needs reviewers (Chapter 46).
- **discv5 v5.2**: NAT hole punching, the notification packet, the id-nonce change, version-upgrade semantics, and
  Portal's multi-packet needs, all open since 2023 (`network-specs` #227 and #231; Chapter 8).
- **NAT and reachability.** About half of the nodes that discovery shows cannot accept inbound connections. The
  consensus specification still says relay and AutoNAT use "will be specifically re-examined soon" (Chapter 4,
  Chapter 18).
- **mplex.** The merged text still requires mplex on TCP; removal is Proposed in consensus-specs PR #3866, to follow
  Glamsterdam. Teku has no complete yamux yet, so the end of mplex depends on the decision about TCP (Section 43.6.3).
- **Light-client servers.** Serving is optional and inconsistent across consensus clients, and there is no discovery
  for light-client servers (Chapter 22). A new light-client protocol for Izar would meet the same problem.
- **The lean network.** Its specification has no discovery, no peer scoring and no Ping, MetaData or Goodbye; these
  were devnet simplifications, and no design for a public lean network exists (Chapter 30, Section 30.12).

### 43.6.5 The classical security of the elliptic curves in the networks

The book assumed until December 2026 that the elliptic curves of the networks are safe against classical computers and
fall only to a quantum computer. This assumption is now in doubt.

**The question.** How secure, against classical attackers, are the elliptic curves that Ethereum's networks use, and
what must change first if that security is lower than believed? The keys concerned are these. The node identities of
RLPx, discv4, discv5 and the ENR, and the libp2p identities of the consensus layer, are secp256k1 keys; RLPx also
derives its session keys by ECDH on secp256k1. Noise over TCP and TLS 1.3 over QUIC agree their session keys with
X25519, and X25519 is also the elliptic-curve half of the hybrid X25519MLKEM768. The libp2p TLS certificate key is
usually a P-256 key (Chapters 9, 17 and 38).

**What was said, and by whom.** No attack is published, and no key is known to be broken. Section 25.9.3 quotes the
statements in full. The main ones:

- On 2 December 2026 the US government (ONCD, NSA and CISA) said that "American SI companies have disclosed discoveries
  that impact the security of some cryptography currently in use", and that these advances "do not present an
  immediate and widespread threat". "SI" is the statement's word for super intelligence. The statement names no
  algorithm and no curve.
- On 3 December Justin Drake of the Ethereum Foundation wrote that secp256k1 "can no longer be considered
  unconditionally safe" and that "the attack runtime is not public". His figure of about 85 bits for secp256k1 is, in
  his words, a "speculative" guess.
- On 5 December Anthropic and OpenAI said that they had found "weaknesses in some of the cryptography that protects
  the internet", that the findings "do not affect NIST's post-quantum standards", and that they "are not publishing
  our methods".
- On 6 December the Ethereum Foundation wrote that BN254 "should now be treated as insecure, including against
  classical, non-quantum attackers". BN254 is used by precompiles and SNARK verifiers, not by the network.
- On ACDE #251 (17 December) Drake reported that a team studies the curves one by one. Results that apply to all of
  them are "quite scary from an asymptotic standpoint" (00:08:36). Vitalik Buterin ranked the curves by "attackability"
  in the chat: "bn128 > bls12_381 > secp256k1 > r1" (00:09:56), where bn128 is BN254 and r1 is P-256. So the curves of
  the network rank last. X25519 is not on the list.

**Why it is hard.** Without an algorithm or a runtime, nobody can say what an attack on one key would cost, so nobody
can rank the network's keys by risk. The plan of migration (Chapter 41) assumes that the curves fail only when a
quantum computer arrives: classical authentication was thought acceptable until close to that day, and only recorded
traffic was urgent. A classical attack, if it is real, would make both live impersonation and the decryption of
recorded sessions a question of cost, before any quantum computer exists (our reading). The hybrid key exchange on
QUIC would still protect session keys as long as ML-KEM holds, but the identity keys and the certificate keys are not
hybrid, and Noise over TCP, RLPx and discv5 are wholly classical. The post-quantum replacements are not ready either
(Section 43.6.1).

**The positions.** For the networks none is recorded; we found no call of December that discussed transport or
discovery keys under this aspect. For the forks the effect is visible. Drake asked for "contingency plans", among them
to put the consensus layer before the execution layer (ACDE #251, 00:10:01), and Buterin summed up: "CL ASAP is the
main conclusion" (chat, 00:10:25). BLS12-381, the curve of the validators, is second in his list, and PQ Orbit is the
fastest known way to leave it. On the other side, a client developer had written on 3 December that "every warning so
far has been overhyped", and Cloudflare that "nothing indicates a practical threat" (1 December).

**What would settle it.** Publication of the attack: the algorithm, its runtime, and the curves it applies to. Then an
estimate of the cost per key type, and a decision on which network keys to replace first.

**Background.** Chapter 25, Section 25.9.3; Chapter 38, Section 38.9.4; Chapters 9 and 17.

## 43.7 Privacy and attacks

### 43.7.1 Validator privacy

**The question.** Can the network hide which IP address hosts which validator, at an acceptable cost in latency and
spam resistance?

**Why it is hard.** In 2024, four rented machines and three days were enough to locate validators from subnet
subscriptions and first-seen timing, and no protocol fix has shipped since (Chapter 24). Anonymity, latency and spam
resistance form a triangle: delays that hide the sender cost time, and anonymous senders are hard to penalise. Faster
slots leave less room for Dandelion-style delays.

Izar changes the problem in both directions (our reading). Every node subscribes to the one attestation subnet, so
subscriptions no longer tell an observer anything about the validators of a node. But the core is a public list of
7,168 validators that changes slowly. Each of them votes in every epoch, and its first broadcast can be timed. Whoever
silences the machines behind a third of the core's stake stops finality. In designs with aggregation the aggregators are
public too, one to two epochs in advance (Section 28.7).

**The positions.** Setups with several nodes, trusted peering, secret single leader election (whose Whisk design was
abandoned in 2026), and SPREAD (anonymous gossipsub, experimental, presented on P2P call #4, ethresear.ch 25343). The
older proposal of more backbone subnets loses its purpose when there is one subnet. No consensus-specification change
has been proposed.

**What would settle it.** A defence measured against the 2024 method on a test network, with its latency cost. For
Izar: a repetition of the 2024 measurement on a devnet of PQ Orbit, with timing alone.

**Background.** Chapter 24, Sections 24.5 and 24.7.

### 43.7.2 Other attack surfaces that remain

- **Sybil resistance of discovery** still rests on the price of IPv4 /24 subnets; IPv6 makes addresses nearly free.
  Lookups can lie, and disjoint paths are allowed but not used by default. Cold boot is the weak moment of every
  scoring scheme (Chapter 24, Section 24.2.7).
- **Denial of service with expensive messages.** Post-quantum signatures are larger and slower to check, so every
  guard that checks a signature costs the victim more (Chapter 24, Section 24.9). Under PQ Orbit only 256 known
  validators may vote in a slot, so a forged vote that names anybody else is refused before its signature is checked.
  In designs with aggregation, public aggregators need defences against denial of service, and the network needs
  defences against censoring aggregators and withholding proposers (Chapter 28).
- **Proposer privacy.** The secret leader election that was designed (Whisk) was removed from the specifications as
  stagnant in March 2026 (consensus-specs PR #4977; Abandoned). It also used elliptic curves and would not survive a
  quantum computer, so any future design must start again on post-quantum primitives (Chapter 24).

## 43.8 Measurement and tooling

The problems above end with "what would settle it", and most answers are measurements. This theme lists the
measurements and tools that are missing.

1. **Devnets of PQ Orbit with home nodes.** The first, orb-devnet-0, started directly with the new rules and runs on
   servers. The next one is to pass through the real sequence Gloas, Hegotá, Izar.
   Missing are home links as in EIP-7870, failing proposers, and published delivery times of blocks and votes
   (Section 43.2.3).
2. **The distribution of the stake for the core.** A daily count of the stake in the 7,168 largest validators, per
   operator (Section 43.2.2), and later the share of registered validators (Section 43.2.5).
3. **A large, globally distributed devnet for aggregation.** It would answer the four measurements of Section 43.2.1
   and the proof-delivery question of Section 43.3.2. The devnets of December 2026 had 65,536 validators on 182 nodes,
   the largest that our sources describe, and still less than a tenth of mainnet.
4. **Networking conformance tests for the consensus layer.** A developer proposed tests in the style of the
   execution-spec tests in June 2026; Geth's maintainer noted that devp2p has Hive tests and "something similar is
   needed for CL testing" (`discord-cl-networking.md`).
5. **Who propagates blocks.** Under MEV-Boost relays publish most blocks, under ePBS builders publish payloads and
   columns; the relay share in propagation was not measured in the sources (`slot-timeline-block-pipeline.md`).
6. **How many machines run Ethereum.** Crawlers count reachable nodes (8,115 consensus-layer and 9,546
   execution-layer nodes on 2026-11-17); the total may be about twice as large if the 2024 ratio of seen to
   reachable still holds, but no source measures it (Chapter 24, Section 24.8.5).
7. **The real benefit of `IDONTWANT`** and the copy factor of large messages (Sections 43.3.1-43.3.2).
8. **Simulations that a second group has repeated.** The tools exist: Shadow, a planned 500-node ethshadow test,
   `lean-shadow-fuzzer`, the leanBench topology explorer, Kamil Salakhiev's leansim, and Csaba Kiraly's Wavetank, whose
   runs of December 2026 are public with their code. Only one result was checked by a second person so far: Kiraly
   repeated leansim's runs on proofs (Section 36.8.9). The case for changing the broadcast of blocks rests on one
   author's simulator. An independent run would carry more weight than a new design.

## 43.9 The problems in one table

Table 43.1 ranks the most consequential problems across themes by how much depends on them, with the evidence that
would settle each. The first five concern the forks that are scheduled.

Table 43.1 - Twelve open problems that block the most (23 December 2026)

| # | Problem | What depends on it | What would settle it | Section |
|---|---|---|---|---|
| 1 | Dates, registrations and readiness for Hegotá and Izar | when the consensus layer is post-quantum; how many validators are exited | dates from the calls of January 2027; the share of stake that is registered | 43.2.5 |
| 2 | Audits of leanXMSS and of the registration contract | every key that is registered; the start of the registration | the audit reports | 43.2.4 |
| 3 | Stake in the core, and who owns it | the cost of an attack on finality; the influence of large operators | a measurement of the 7,168 largest validators, repeated until the fork | 43.2.2 |
| 4 | The largest block of PQ Orbit on home links | whether home nodes can follow the chain after missed slots | a devnet with home links and failing proposers; a decision on the block limit | 43.2.3 |
| 5 | The classical security of the elliptic curves | the order of the whole migration, both layers | publication of the claimed attack | 43.6.5 |
| 6 | What follows PQ Orbit, and when | whether all validators vote again; slot length | the state of leanVM; four measurements; a review date | 43.2.1 |
| 7 | Changing a key after the fork, and leaf rules | how an operator repairs an accident | a decision on EIP-8581 (key rotation) | 43.2.6 |
| 8 | Light clients after the sync committee | phones and bridges after Izar | a review of EIP-8576 before the freeze | 43.2.7 |
| 9 | Aggregation: who proves, for what reward, in which time | every design with all validators voting; aggregated transactions | benchmarks on named hardware; a reward rule; an attack analysis | 43.2.8, 43.2.9 |
| 10 | Broadcast layer for large objects | larger blocks and payloads; proofs; columns | copy factors on gossipsub; independent runs of SEACAST and the Waggle bindings | 43.3.1-43.3.4 |
| 11 | Node identity and discovery after elliptic curves | all connections, both layers | a post-quantum discv5 and ENR design; two implementations of the QUIC draft | 43.6.1, 43.6.2 |
| 12 | Post-quantum transactions and data availability at scale | throughput after Hegotá; blobs after KZG | mempool measurements on devnets; a fork for EIP-8288; a proving role for EIP-8479 | 43.5.1, 43.4.3 |

Read the fourth column. Seven of the twelve problems wait, at least in part, for a measurement or a benchmark, not for
an argument. That is the practical lesson of Part 1: much of this work is open to anyone who can run a network and
measure it carefully.

Compare the table with the state of early December 2026. Then the first three places belonged to aggregation: which
design, who aggregates, and whether proving fits the slot. PQ Orbit did not solve these problems. It removed them from
the path of the first fork, and paid with problems 3, 4 and 8.

# Part 2. How to follow the research and take part

## 43.10 Where the work is discussed

Ethereum has no single place where decisions are made. Ideas start in forum posts and chat, become EIPs and
specification pull requests, and are decided on calls. You need to know all four kinds of place, because each one
shows a different stage.

### 43.10.1 The two forums

- **Ethereum Research, `ethresear.ch`.** Research posts, with a Networking category (category id 27; listing at
  `https://ethresear.ch/c/networking/27.json`). Most of the designs in Part V first appeared here: the registry post
  (ethresear.ch 25040), the folding measurements (26227), "Wen fast payload broadcast?" (25913), SPREAD (25343),
  RowDAS (25897), the networking side of EIP-8288 (26263), the slot of PQ Orbit in simulation (26514). Posts are
  proposals, not decisions.
- **Ethereum Magicians, `ethereum-magicians.org`.** The discussion forum for EIPs. Every EIP names a
  `discussions-to` thread here, and there is an "EIPs networking" category (category id 64). The category "Protocol
  Calls & happenings" carries an automatic post for every call, with its agenda and, later, links to the summary.
  Plans that span forks also appear here. PQ Orbit began as such a post: "The fastest path to pqai consensus: pq-orbit"
  (topic 30718, 10 December 2026). Twelve days later it was scheduled.

Both forums run Discourse, so every topic is available as Markdown at `https://ethresear.ch/raw/<topic_id>` and as
JSON at `.../t/<topic_id>.json` (`sources/RESEARCH_GUIDE.md`). The index in `sources/links.md` lists 462 topics on
networking, post-quantum cryptography, lean consensus, data availability, mempools, discovery and slot timing, as of
18 November 2026.

### 43.10.2 The calls

Table 43.2 - The calls that matter for networking (23 December 2026)

| Call | Rhythm and scope | Next call | Where the agenda and the record are |
|---|---|---|---|
| All Core Devs Execution (ACDE) | execution layer; fork scope and dates; latest #251 (17 December) | #252, 29 December: freeze of Hegotá's specification | issues of `github.com/ethereum/pm` (#2353); forkcast transcripts and machine-made summaries (`acde`) |
| All Core Devs Consensus (ACDC) | consensus layer; fork scope; latest #194 (22 December: PQ Orbit scheduled for Izar) | 7 January 2027 | same (#2346 for #194; `acdc`) |
| All Core Devs Testing (ACDT) | devnets, testnets, readiness for Scheduled for Inclusion; weekly | #109, 28 December | same (#2354; `acdt`) |
| P2P Networking | both layers; about every two weeks since 2026-05-20; latest #13 (16 December) | about 13 January 2027; the call of 30 December is cancelled | same (#2340 for #13; `p2p`) |
| PQ-CL breakout | post-quantum beacon-chain specifications; since 17 November 2026, up to twice a week | #12, 5 January 2027 | same (#2352; `pqcl`) |
| PQ-EL breakout | the execution-layer post-quantum scope; #1 on 8 December 2026 | not announced in our sources | same (#2334; `pqel`) |
| PQAI community call | for wallets, applications and institutions; first on 15 December 2026; informs, does not decide | planned, no date | same (#2343; `pqai`) |
| PQTS breakout | post-quantum transaction signatures; #1 (February 2026) to #19 (25 November 2026) | not announced in our sources | Magicians, e.g. topic 27554 (kickoff); forkcast (`pqts`) |
| PQ Interop | lean consensus devnets; calls #1-#49, the last on 29 July 2026 | none | `leanEthereum/pm`; forkcast (`pqi`) |

The rules became looser in December 2026. Since ACDC #193, ACDC and ACDE may each decide questions of the other layer,
and such items come first on the agenda. So a consensus question can be settled on a call of the execution layer. And
calls move for holidays, so read the date in the issue, not the rhythm.

The P2P Networking call is the one closest to this book. Its agendas in 2026 covered cell-level deltas, the sparse
blobpool, ethp2p, SPREAD, attestation bundling, Waggle, RowDAS, EIP-8411, service discovery and decoupled consensus
simulations. Call #13 compared the devnets with gossipsub and WOOF and presented the first draft of a QUIC transport for
both layers. Decisions about the network of Izar were taken elsewhere, on ACDC #194.

Two cautions about the records. The forkcast and Magicians summaries are machine-generated. They garble names: the PQ
Interop summaries write "Zim" for Zeam and "Reem" for Ream, and the transcript of ACDC #194 writes "Eyes Our" where
the speaker says "Izar". They also get figures wrong, so check a number against the recording or transcript before you
use it. And a summary records what was said, not what was decided: "declared dead" in a summary is a sentence on a
call, not a change to a specification.

### 43.10.3 The R&D Discord

The Eth R&D Discord server (server id `595666850260713488`) is where client developers talk between calls. Its public
archive, `github.com/ethereum/eth-rnd-archive`, is updated weekly; the copy in `sources/discord/archive/` holds 165
channels and threads and 299,409 messages from 2019-07-02 to 2026-10-09. Table 43.3 maps the themes of Part 1 to
channels.

Table 43.3 - Discord channels by theme

| Theme | Channels |
|---|---|
| Post-quantum consensus and aggregation | `#post-quantum` (mostly a mirror of a Telegram group by `bridge-bot`; the real author is in angle brackets), `#pos-consensus`, `#consensus-dev` |
| Dissemination | `#networking` (consensus layer), `#8411-fast-payloads`, `#epbs`, `#inclusion-lists`, `#shorter-slot-times`, `#8198-quick-slots` |
| Data availability | `#cell-level-deltas`, `#sparse-blobpool`, `#data-availability-sampling` |
| Execution-layer network | `#el-networking`, `#block-access-lists`, `#history-expiry`, `#8141-frames` |
| Discovery, sync, light clients | `#light-clients`, `#history-network`, `#beacon-network` |
| Testing and devnets | `#interop` threads, `#cl-testing`, `#el-testing`, `#testnets` |
| Process | `#allcoredevs`, `#eip-editing` |

Some channels that matter for history are archived in the "Channel Graveyard" category: `#libp2p` (to 2021),
`#discv5-focus` (to 2021), `#sync` (to 2021) and `#portal-network` (to 2021). Read them for the reasons behind old
decisions, not for the current state. New channels and threads appear for each EIP under discussion, and the newest
are not in the archive: the channel created on 2026-11-10 for the post-quantum consensus work, for example. Appendix G
describes how to export a channel.

### 43.10.4 The specification repositories and their branches

Table 43.4 - Where the specifications live (28 December 2026)

| Repository | What it holds | Branches and folders to watch |
|---|---|---|
| `github.com/ethereum/consensus-specs` | beacon chain, p2p interface, fork choice | default branch: `specs/gloas/`, `specs/heze/` and, since 22 December 2026, **`specs/izar/`** with PQ Orbit; `specs/_features/` for features without a fork (e.g. `eip7805`, FOCIL; `eip8198`; `eip8025`); branch `pq` with PQ-Gasper and EIP-8453, the reference for a later aggregation step; pull requests #6104 (late registration, no deposits), #6101 and #6102 (light clients) |
| `github.com/ethereum/network-specs` | the network protocols of both layers; until December 2026 `ethereum/devp2p` | `execution/eth.md`, `execution/snap.md`, `transport/rlpx.md`, `transport/libp2p.md`, `discovery/`, `broadcast/waggle.md`, `consensus/beacon.md`; pull requests #340 (QUIC between nodes), #341 (snap/3), #338 (topic discovery), #343 (WOOF), #345 and #346 (Gossipsub-Plus and Gossipsub-PushPull), #322-#324 (`eth/74` to `eth/76`) |
| `github.com/ethereum/EIPs` | all EIPs, including fork meta EIPs | EIP-8558 (PQ Orbit), EIP-8530, EIP-8483 (all Draft); open pull requests #12989 (scope of Hegotá), #13044 (closing the registry), #13024 (key rotation), #13019 (EIP-8530 without aggregation), #13007 (light clients), #12890 and #13020 (EIP-8554 and EIP-8577, block in chunks), #12604 (EIP-8479), #12792 (WOOF) |
| `github.com/ethereum/lean-xmss-specs` and `github.com/ethereum/lean-sphincs-specs` | the two signature schemes (since 14 December 2026) | `formal/Scheme/Spec.lean`, the normative specification; `formal/Statements` for costs and security; the README for the state of the audit |
| `github.com/leanEthereum/leanVM` | the proving system | the README's benchmarks; `doc/leanvm` for the proof system, `formal/` for its security statement |
| `github.com/ethereum/execution-apis` | Engine API, JSON-RPC | Engine API files per fork (e.g. Amsterdam) |
| `github.com/ethereum/execution-specs` | executable execution-layer specification | `devnets/<upgrade>/<version>` branches |
| `github.com/libp2p/specs` | gossipsub, Noise, TLS, QUIC | open PRs #653-#737 (gossipsub extensions, Waggle #732, hybrid Noise, ML-DSA peer IDs) |
| `github.com/cskiraly/eth-networking-studies` | Csaba Kiraly's studies with data tags | tags `bytes-a-slot-6`, `pq-slot-four-arms`, `pq-slot-code` and `pre-distribution` (December 2026) |
| `github.com/cskiraly/seacast-spec` | SEACAST: executable specification, bindings, formal models, toy simulator | releases and the CHANGELOG; newest release v0.13.0 (27 December 2026) |
| `github.com/ethereum/dc-networking` | the decoupled-consensus networking group: reports and simulations of post-quantum votes | `posts/`, `research/` (some reports marked "provenance: agent"); no change since 7 December |
| `github.com/ethp2p/ethp2p` | ethp2p specification and Go reference | adoption drafts and open issues (#7, #12, #19) |
| `github.com/leanEthereum/leanSpec` | lean consensus (`lstar`) | archived on 2026-11-29; the frozen text remains the record of the lean devnets. Its README points to `ethereum/EthLib` as the successor |

Old links into `ethereum/devp2p` need care. The address of the repository redirects, but the files moved, so a link such
as `/blob/master/rlpx.md` answers with an error. Pull requests and issues kept their numbers.

Three web pages complete the picture. `forkcast.org` shows the forks with their EIPs and stages (`/upgrade/hegota`), the
dates (`/schedule`), the decisions of the calls (`/decisions`) and the post-quantum transition for each group of users
(`/pqai`). The strawmap (`strawmap.org`, version of 2026-12-14) places features in forks up to L*, and
`pq.ethereum.org/plan` is the post-quantum roadmap (draft of 23 December 2026: Hegotá in the first quarter of 2027, Izar
in the first or second). The last two are drafts by Ethereum Foundation researchers. A placement there is a plan, not a
schedule. The two differ: the strawmap still says I* for Izar and puts leanXMSS votes, leanDA sampling and the
aggregation of account signatures together into it, while the plan moves the last two to a later fork.

## 43.11 How to read a proposal critically

Every chapter of this book used one method: write down the constants, do the arithmetic, place the result on the time
line of the slot, and say what its status is. The same method works on a document you meet for the first time.

### 43.11.1 What to look at first

Before you read the argument, answer four questions from the document's frame.

1. **What kind of document is it, and what is its state?** A research post, an EIP (with an EIP status: Draft,
   Review, Last Call, Final), a pull request (open, merged, or on a feature branch), or a call summary. Be careful with
   both directions. The PQ-Gasper draft is a branch that was never merged into the main text. PQ Orbit is merged,
   as `specs/izar/`, but no fork date exists, and its numbers may still change.
2. **When was it written, and what changed since?** Texts lag behind decisions and behind each other. On 23 December
   2026 the row "Mainnet" in the meta EIP of Glamsterdam (EIP-7773) was still empty, although the date is in the
   released specification. The meta EIP of Hegotá (EIP-8081) still listed EIP-7851 as declined, six days after a call
   had scheduled it. And EIP-8558 describes a core of 6,144 seats and an orbit of 2,048, while the specification has
   7,168 and 1,024. If two texts disagree, look for the newer one and for the one that clients implement.
3. **What does it change on the wire?** New topics, new messages, new fields, new limits. This is where a networking
   engineer can judge a proposal fastest.
4. **Who wrote it, and who has to implement it?** A proposal from one client team that needs all clients to change
   has a long road; Section 43.12 shows the road.

### 43.11.2 Check the constants

Copy every constant from its source, with the instance it belongs to. The book met six different post-quantum
signature sizes in seven weeks: 2,536 bytes (leanSig in leanSpec, Poseidon, 52-byte key), "about 1.17 KiB" (EIP-8292,
an instance that is not fully explained), and four versions of leanXMSS over Keccak, with 2,404, 1,556, 1,894 and
2,264 bytes. Only the last one is current (23 December 2026). The others live on in simulations, EIP texts and forum
posts: the merged text of EIP-8558 still counts with 1,894 bytes, and the slot simulations of Section 43.2.3 with
2,264 or 2,404, depending on the design. A claim that "PQ votes are 1.2 KB" and a claim that "they are 2.4 KB" can
both be true; the question is which instance a design is built on, and on which date. Two texts can even give the same
key in a different order. The specification of leanXMSS puts the public parameter first and the root second, while a
comment in the `pq` branch says the opposite. Also look for placeholders: `LEANDA_GUEST_VERIFICATION_KEY_HASH` = "TBD"
in EIP-8479, `SECP256K1_RETIREMENT_TIME` = "TBD" in EIP-8425, `IZAR_FORK_EPOCH` set to the largest possible number, or
the lean `GOSSIP_DIGEST = "12345678"`. A placeholder means the design question behind it is open.

### 43.11.3 Redo the arithmetic

Recompute every derived number. Three examples show why.

> **Example.** EIP-8558 says that a validator outside the core "is drawn about once every 98 epochs, or about every ten
> hours", if 200,000 candidates are outside the core. Redo it with the EIP's orbit: 200,000 / 2,048 = 97.7 epochs, or
> 10.4 hours. The sentence is right for its text. Now use the specification, where the orbit has 1,024 seats: 200,000 /
> 1,024 = 195.3 epochs, or 20.8 hours. A reader who copies the EIP's sentence tells a home staker half of the real
> waiting time.

> **Example.** A post-quantum consensus call of November 2026 cites 6.25 MiB per slot of aggregation proofs. Redo it:
> 64 proofs × 100 KiB = 6,400 KiB = 6.25 MiB. Now check the input. The proof for 1,400 signatures measured on the day
> of the call was about 209 KiB, so 64 × 209 KiB = 13,376 KiB, about 13 MiB. The cited figure is correct for its
> assumption, and the assumption is half the measured size. Measurements move too. In December the input changed to
> 1,300 signatures with wider hash values, and the proof system got a larger field. On 22 December the proof has 252
> KiB, so 64 proofs are 15.75 MiB. Always note the commit, the date and the input.

> **Example.** The Tectonic post on a post-quantum RLPx handshake prints today's RLPx sizes as 385-485 bytes and
> 312-412 bytes in a figure, while its text says "800 B". go-ethereum's real sizes are 384-483 bytes for `auth` and
> 317-416 bytes for `ack` (Chapter 38). The design may still be good; its size comparison must be redone before you
> use it.

Watch also for counts that hide a factor: the number of copies each node uploads (4 at the measured low end for
small messages, up to 7-8 in the corrected model, Chapter 19), or the number of validators (786,795 in November 2026,
736,480 in one count of December, one million in many design documents).

### 43.11.4 Place it on the time line of the slot

A message that is small enough may still arrive too late. Ask at what offset from the start of slot N the message is
created, by which deadline it must arrive, and what else uses the same seconds. Under Gloas the deadlines are
fractions of the slot: attestations at 25 %, aggregates and the payload at 50 %, payload-timeliness votes at 75 %.
PQ Orbit has no aggregates, so its hard second is the first deadline: a block of up to 2.32 MB must arrive within 3 s.
"We don't have the full slot, only 3s", as one of its authors reminded the others. A proposal that adds proving work
between two deadlines must show that the work fits on the hardware it assumes. The lean devnets are the warning: 800 ms
in the specification, 3-4 s on the network. And a proposal that shortens the slot must say which deadline it shrinks:
slots of 10 s would cut the 3 s for a block to 2.5 s.

### 43.11.5 Label the status

Finish by giving the mechanism one label from the book's list: Mainnet, Scheduled, Specified, Devnet, Proposed,
Idea, Abandoned. Most confusions in discussions come from mixing them. "Hybrid TLS is deployed" is true for
consensus-layer QUIC connections where both libraries support it; it is false for Noise over TCP and for all of devp2p
(Chapter 38). "Ethereum's consensus is post-quantum from the first quarter of 2027" mixes a scheduled feature with the
hope for a date. Write such facts down with their status and date, and re-check them when you return to the topic.

> **Common mistake.** Treating an EIP's status as a fork decision. An EIP in Last Call (EIP-8070, for example) is
> close to a final text, but that says nothing about which fork includes it. The reverse exists too: EIP-8558 is a
> Draft, and it is scheduled for Izar. Inclusion is a separate track, described next.

## 43.12 How a proposal moves from idea to fork

### 43.12.1 The usual path

A change to the protocol usually passes through these steps:

```mermaid
flowchart TD
    I1["<b>idea</b><br/>chat, call<br/>status: Idea"]
    I2["<b>research post</b><br/>ethresear.ch<br/>status: Proposed"]
    I3["<b>EIP draft +<br/>Magicians thread</b><br/>status: Specified<br/>(draft)"]
    P["<b>Proposed for Inclusion<br/>(PFI)</b><br/>someone opens a PR to<br/>the fork's meta EIP"]
    C["<b>Considered for<br/>Inclusion (CFI)</b><br/>client teams intend<br/>to try it on devnets"]
    S["<b>Scheduled for<br/>Inclusion (SFI)</b><br/>stable devnet,<br/>near-final spec, tests"]
    M["<b>public testnets,<br/>then mainnet</b><br/>Included"]
    D["<b>Declined for<br/>Inclusion (DFI)</b><br/>possible from any<br/>stage, per fork"]
    I1 --> I2 --> I3
    I3 -- "feature spec:<br/>consensus-specs<br/>specs/_features/..." --> P
    P --> C --> S --> M
    P -.-> D
    C -.-> D
    S -.-> D
```

Each box is one step, with the book's status label of the mechanism where the step changes it. The dashed arrows
show that a fork can decline the EIP at any of the inclusion stages.

The inclusion stages come from EIP-7723, "Network Upgrade Inclusion Stages" (a Meta EIP in Last Call). Its rules
that matter most for a reader of call notes:

- Every stage applies to **one** network upgrade. Proposals do not carry over: an EIP declined for Hegotá may be
  proposed again for the next fork.
- **Anyone** may draft the upgrade's meta EIP, and "someone MUST open a pull request" to add an EIP to its Proposed
  for Inclusion list. The proposer should be the contact for the whole cycle.
- **Considered for Inclusion** "signals that client developers intend to attempt to include the EIP in devnets"; it is
  "similar to 'concept ACK'" and "not sufficient to result in deployment to mainnet".
- **Scheduled for Inclusion** needs strong intent and maturity: a devnet that has shown stability (for example no
  critical bugs for at least a week), a specification "close to final (no placeholder values or pending design
  decisions)", tested interactions with other EIPs, and adequate test coverage. Testing calls review eligibility;
  ACDE or ACDC ratify it.
- **Declined for Inclusion** may happen at any stage if client teams are against the EIP for that upgrade.
- Upgrade devnets are named `upgradeName-devnet-version`.

The Hegotá cycle shows every stage, and also that no stage is final before the freeze. Frame transactions (EIP-8141)
stayed Scheduled through the whole autumn. FOCIL (EIP-7805) was Scheduled as the headliner of the consensus layer and
ended Declined, after its champions had withdrawn it. Fast payload broadcast (EIP-8411) and bundled attestations
(EIP-8334) went from Considered to Declined, and so did the announcement metadata of EIP-8077. The key registry
(EIP-8483) jumped from Proposed to Scheduled on 10 December 2026. EIP-7851 was Declined first and Scheduled on 17
December.

PQ Orbit took a shorter road still: a forum post on 10 December, a Draft EIP on 15 December, one short devnet, and
Scheduled for Inclusion on 22 December. The moderator, Ben Edgington, said openly that the usual steps were skipped:
"we could go through CFI and headlining process and all of that, but under circumstances, I'd be happy just to… leap"
(ACDC #194, 01:05:54). Measured by the rules of EIP-7723, the devnet has not yet shown stability, and the design is not
"close to final". The hurry comes from the warnings about elliptic curves (Section 43.6.5). For a reader this means that
"Scheduled" says less about maturity in December 2026 than it did before.

### 43.12.2 Changes that need no fork

Much of the network changes without a fork, because peers negotiate it. Hybrid key exchange arrived on
consensus-layer QUIC through library defaults. Gossipsub partial messages were turned on by default by one client.
Turning off discv4 needs what the sources call "implementation consensus": clients agreeing to change defaults, often
tied to a fork as a forcing function but not part of it. New `eth` versions are negotiated per connection. ethp2p's
planned first step is a test deployment in one client. For these changes the decisive places are the P2P Networking
call, the client repositories and the specification repositories, not the meta EIP.

### 43.12.3 Changes that need a large plan

The post-quantum migration does not fit one EIP. It moves through a sequence of forks (Hegotá with the registration and
the accounts, a small fork that stops the registration, Izar with the new signatures), through working groups (the PQ-CL
and PQ-EL breakouts), and through several EIPs per fork. Izar alone combines EIP-8530 (signatures), 8558 (core and
orbit), 8390 (no sync committees), 8148 (sweep threshold) and 8561 (larger validators). The written EIPs lag behind the
specification: a pull request to bring EIP-8530 into line with Izar is still open. Chapter 41 shows how these pieces
depend on each other. When you follow the migration, read `specs/izar/` and the agendas of the breakouts; the meta EIPs
show the result last.

## 43.13 How an engineer can contribute

The sources show five ways in which engineers outside the core teams already take part. None of them needs
permission.

1. **Run a devnet and report what you see.** Multi-client devnets can be started with the Kurtosis
   `ethpandaops/ethereum-package`; lean clients with `blockblaz/lean-quickstart` or `ReamLabs/pq-devnet-package`.
   Upgrade devnets and their bugs are discussed in the `#interop` threads and on the testing calls; the slot
   explorer `ethpandaops/dora` and the traffic generator `ethpandaops/spamoor` help to see and load a devnet.
2. **Simulate.** Most open problems of Part 1 need simulations with realistic latency, bandwidth and adversaries.
   Shadow (`shadow/shadow`) runs real client code on simulated networks; `libp2p/unified-testing` targets libp2p and
   ethp2p implementations; `kamilsa/lean-shadow-fuzzer` fuzzes lean clients under Shadow. The most useful run today is
   a second opinion on the largest block of PQ Orbit: 1,024 × 2,264 bytes from a home proposer, over gossipsub as
   clients configure it, with a deadline of 3 s (Section 43.2.3). The experiments of this book
   (`experiments/gossip-sim`, `attestation-bandwidth`, `erasure-coding`, `hash-sigs`, `kademlia-sim`, `wire-formats`)
   are starting points; Chapter 44 explains them.
3. **Measure the live network.** Crawlers and listeners are open source: `dennis-tra/nebula`, `migalabs/armiarma`,
   `probe-lab/hermes` (a gossipsub listener), `probe-lab/eth-das-guardian` (PeerDAS custody), `ethpandaops/xatu`
   (monitoring pipeline), `cskiraly/fast-ethereum-crawler`. The missing measurements of Section 43.8 (the stake of the
   largest validators, relay share in propagation, the copy factor of large messages, the number of unreachable
   machines) are open to anyone with these tools and a careful method. The first one needs only a beacon state. Say
   where your instrument stands; Chapter 24, Section 24.8 explains why.
4. **Work on clients and specifications.** The hygiene pull requests in `network-specs` (Section 43.5.3), the rewrite of
   topic discovery (#338), the open questions of EIP-8070 and EIP-8288, and the ethp2p issues (#7, the Leopard
   specification for other languages; #12, payload adoption; #19, handshake convergence) are concrete and reviewable. A
   second implementation of the current ethp2p wire format would answer its "interoperability is untested" in one step.
   Comment on the EIP's Magicians thread; review the pull request on GitHub.
5. **Write tests.** Hive (`ethereum/hive`) already tests devp2p and discv5. Its discv5 tests were "quite red" in
   April 2026, one of the reasons why the discv4 sunset is slow (Chapter 8). Networking conformance tests for the
   consensus layer were proposed but do not exist yet.

When you bring results to a call or a forum, bring them in the form this book has used: constants with their sources,
arithmetic shown, a place on the slot's time line, and a status. Call agendas are issues in `ethereum/pm`, and the
P2P Networking agendas of 2026 made room for research results next to client updates: a networking simulator,
Chainscope's map of node IDs, SPREAD, and simulations of decoupled consensus.

## 43.14 Back to the map

Chapter 1 opened with a question: how do thousands of computers that do not trust each other find each other, pass
every new block and every vote to everybody within a few seconds, and do so on home internet connections, with no
machine in charge?

For today's network the book has given the answer, decision by decision: two peer-to-peer networks, discovery tables
defended by the price of IP addresses, a gossip mesh with scores, subnets and BLS aggregates, columns sampled instead
of blobs downloaded, and a slot cut into deadlines. In November 2026 that answer worked for about 790,000 validators,
8,115 reachable consensus-layer nodes and 9,546 reachable execution-layer nodes.

For the post-quantum network the question is the same, but every word in it has become harder. "Find each other":
the record that lets a node be found has 300 bytes, and no post-quantum signature fits; and since December 2026 even
the classical security of the curves under today's records is in public doubt, though no attack is published. "Pass
every vote": a vote is about 2.4 kilobytes instead of 240 bytes, and votes can no longer be added together.

The first answer to this, PQ Orbit, changes the number of votes and not the network. A home node that sends each of the
256 votes four times uploads 256 × 2,408 bytes × 4 = 2.5 MB per slot, about one second of a 20 Mbit/s uplink. For all
validators, even one of 16 subnets would need 1,537 votes × 2,408 bytes × 4 = 14.8 MB, twice what the same uplink can
send before the 3 s deadline (our arithmetic). "Within a few seconds" is now a question about one large block. And "no
machine in charge" is the word that pays the price: for some time, only the votes of about 7,000 large validators will
finalise the chain.

Whether that time is short depends on the problems of this chapter. The designs that let everybody vote again exist on
paper and on small devnets. Section 43.9 showed that more than half of the top problems wait for a measurement, so the
next answers will come from devnets, simulators and crawlers. A reader who can write down the constants, multiply,
place the result on the time line of the slot and label its status can produce those answers, not only read them.
Chapter 44 is where to start.

## Summary

- On 22 December 2026 the core developers scheduled PQ Orbit for Izar, the fork after Hegotá. The old question
  "PQ-Gasper or PQ-DC first" is gone. Open is which of them follows PQ Orbit and when, and nothing guarantees that the
  temporary step ends.
- PQ Orbit brings its own problems: finality on the stake of 7,168 large validators, blocks of up to 2.32 MB that must
  reach home nodes in 3 s, no way to change a key after the fork, and no light clients.
- Neither Hegotá nor Izar has a date. Estimates for Izar range from the end of March to May 2027. The dates depend on
  the audits of leanXMSS and of the registration contract, and on operators who must register their keys in time.
- Aggregation by proofs is no longer on the path of the first fork. Who aggregates, who pays them, and whether proving
  fits the slot are still open, and they decide how long PQ Orbit stays.
- For Izar the network keeps gossipsub. Simulations by one author say that plain gossipsub is too slow for blocks with
  many signatures on home links, and that chunks or better request rules help. Devnets of December 2026 found announce
  and pull safest for aggregate proofs.
- FOCIL, the fast payload broadcast and bundled attestations were declined for Hegotá. Its execution side brings
  post-quantum signatures for accounts without aggregation; EIP-8288, which would aggregate them, has no fork.
- Data availability after KZG has a draft (EIP-8479) but no assigned prover, no benchmark of its own construction and
  no fork; near-term scaling waits on partial messages, the sparse blobpool and reconstruction.
- A first draft of a QUIC transport for both layers exists since December 2026. For post-quantum discovery and the ENR
  there is only a direction. A classical attack on elliptic curves was claimed in December 2026 but not published; the
  warnings about it are the reason for the hurry.
- The work is discussed on two forums, on the All Core Devs, P2P Networking and post-quantum breakout calls, in the
  R&D Discord, and in specification repositories; call summaries are machine-made and must be checked against
  transcripts.
- Inclusion in a fork follows the stages of EIP-7723 (Proposed, Considered, Scheduled, Declined, Included) for each
  upgrade separately; in December 2026 these stages were shortened. Many network changes need no fork.
- The book's method (constants, arithmetic, the slot's time line, status) is the way to read a proposal and the way
  to contribute the measurements that most problems wait for.

## Sources and further reading

PQ Orbit and Izar

- `specs/izar/` in https://github.com/ethereum/consensus-specs (default branch, 22 December 2026) - the specification
  of the fork: beacon chain, fork choice, network, validator guide, fork transition.
- EIP-8558, "Post-Quantum Orbit Consensus" (`EIPS/eip-8558.md` in https://github.com/ethereum/EIPs, Draft of 15 December
  2026) and its thread https://ethereum-magicians.org/t/the-fastest-path-to-pqai-consensus-pq-orbit/30718 - the idea,
  the scenarios for the stake in the core, the objections. The numbers in the EIP are older than the specification.
- https://github.com/ethereum/pm/issues/2346 - ACDC #194 (22 December 2026), the call that scheduled PQ Orbit; its
  transcript and chat are the source of the quotations with a time in Section 43.2.
- https://ethresear.ch/t/26514 - Kiraly, "Efficient networking for a post-quantum slot": four set-ups, 1,000 nodes.
- https://ethresear.ch/t/26527 - "Post-quantum blocks and payloads: how large can they get, and can home nodes keep up?"
- https://notes.ethereum.org/@cskiraly/pq-slot-bytes - the least that a node must receive per slot, design by design.
- https://ethereum-magicians.org/t/30908 (EIP-8554) and https://ethereum-magicians.org/t/30909 (EIP-8577) -
  the beacon block in pieces; https://ethresear.ch/t/26525 - rebuilding blocks from data that a node already holds.
- https://ethresear.ch/t/26494 - Maria Silva on the registration fee and the lead time of an honest validator.
- https://ethresear.ch/t/26515 and https://github.com/ethereum/EIPs/pull/13007 - light clients that verify the votes of
  the core (EIP-8576, first called EIP-8566).
- https://github.com/ethereum/EIPs/pull/13024 - EIP-8581, key rotation after the fork (open).
- EIP-8483, post-quantum material registration: `EIPS/eip-8483.md`; discussion https://ethereum-magicians.org/t/30186;
  the zero fee came with https://github.com/ethereum/EIPs/pull/12998.
- EIP-8394, the new deposit contract: https://ethereum-magicians.org/t/pq-deposit/30728. EIP-8559, the file of used
  leaves: https://ethereum-magicians.org/t/leanxmss-signing-protection-interchange/30778.

Aggregation and decoupled consensus

- https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq and
  https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453 - PQ-Gasper and PQ-DC on the `pq` branch
  (last commit `4aa9b2e`, 15 December 2026).
- EIP-8530, "Post-Quantum Consensus Signatures" (`EIPS/eip-8530.md`; discussion
  https://ethereum-magicians.org/t/30592); https://github.com/ethereum/EIPs/pull/13019 would align it with Izar.
- https://github.com/leanEthereum/leanVM - the proving system; read the README for current benchmarks (commit
  `652b0d5b`, 22 December 2026).
- https://github.com/ethereum/EIPs/pull/12809 and https://ethereum-magicians.org/t/30606 - the finality participation
  cap for PQ-DC (Proposed, 4 December 2026).
- https://ethereum-magicians.org/t/28778 - EIP-8292, PQ attestation aggregators: read its open questions.
- https://ethresear.ch/t/26227 - folding against full-verifier recursion: measurements and negative results.
- https://www.potuz.net/posts/pq/ - Potuz, "My Thoughts on the PQ Roadmap" (2026-11-09);
  https://ethereum-magicians.org/t/30351 - Ethlabs, pqai27: two plans from the time before PQ Orbit.
- https://github.com/ethereum/dc-networking - simulations of post-quantum votes and the agent-written PQ-DC strawman.

Signatures and keys

- https://github.com/ethereum/lean-xmss-specs (commit `85ea0cc`, 23 December 2026) and
  https://github.com/ethereum/lean-sphincs-specs (commit `395169f`, 22 December 2026) - the normative specifications,
  the
  security theorems and the audit notes.
- https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775 - the reasons for
  the level.
- https://ethereum-magicians.org/t/notes-on-comparison-between-leansphincs-vs-bonsai-vs-shrincs/30776 and
  https://ethresear.ch/t/160-bit-leansphincs-parameter-cliffs-17-vs-18-fors-trees-16-6-6-hypertrees-and-the-5x-calldata-floor-overhang/26451
  - the debate about 17 or 18 FORS trees.
- https://ethresear.ch/t/25040 - the public-key registry design space and its open questions.
- https://github.com/ObolNetwork/pqdv - Obol's analysis of distributed validators with leanXMSS ("What we ask of
  Ethereum").
- https://ethresear.ch/t/26003 - "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers".

Broadcast, transport and discovery

- https://github.com/ethereum/network-specs - the network specifications of both layers, formerly `ethereum/devp2p`:
  `broadcast/waggle.md`, pull requests #340 (QUIC between nodes), #341 (snap/3), #338 (topic discovery), #343 (WOOF).
- https://github.com/libp2p/specs - gossipsub extensions, hybrid Noise, ML-DSA peer IDs (open PRs).
- https://github.com/ethereum/EIPs/pull/12792 - EIP-8529, WOOF: aggregate proofs in pieces on Waggle.
- https://github.com/ethereum/EIPs/pull/12671, https://github.com/ethereum/EIPs/pull/12674 and
  https://github.com/ethereum/EIPs/pull/12535 - the open changes to EIP-8411 (Chapters 34 and 35), whose discussion is
  https://ethereum-magicians.org/t/29613.
- https://github.com/ethereum/EIPs/pull/11905 - EIP-8334, bundled attestation propagation, in its Waggle form.
- https://github.com/cskiraly/seacast-spec and
  https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167
  - SEACAST's executable specification, formal models and toy simulator, and the post that introduced it.
- https://github.com/ethp2p/ethp2p - ethp2p specification, reference code and open issues.
- https://ethresear.ch/t/25913 - "Wen fast payload broadcast? Segment, code, push, pull".
- https://notes.ethereum.org/@cskiraly/woof-protocol-variants - Kiraly's runs of WOOF's variants, with withholding
  peers (3 December 2026).
- https://notes.ethereum.org/@cskiraly/pq-vote-mtu and https://notes.ethereum.org/@kamilsa/r1dqD6wqMg - the MTU
  budget of post-quantum votes, and "Crossing the MTU Is Not the Goal".
- https://ethresear.ch/t/19157 - attestation traffic and gossiping `AttestationData` separately.
- https://ethresear.ch/t/25343 - SPREAD, anonymous gossipsub.

Transactions and data availability

- EIP-8141 and EIP-8425 (`EIPS/` in https://github.com/ethereum/EIPs) - frame transactions, and the retirement of
  secp256k1.
- https://ethresear.ch/t/26263 - "EIP-8288: the networking side of recursive aggregation".
- https://ethresear.ch/t/26304 - LambdaClass, four designs for post-quantum transactions in Hegotá, measured.
- https://ethresear.ch/t/26358 - in-place account migration and the permit tokens that still accept ECDSA.
- https://ethresear.ch/t/26292 - Jihoon Song on FOCIL and the PQ transition.
- https://eips.ethereum.org/EIPS/eip-8070 - sparse blobpool, with its "Open points";
  https://github.com/ethereum/execution-apis - the Engine API.
- https://github.com/ethereum/EIPs/pull/12604 and https://ethereum-magicians.org/t/30167 - EIP-8479, post-quantum
  PeerDAS (draft).
- https://ethresear.ch/t/26285 - Wagner, post-quantum DAS with improved provable security (the two-SNARK variant).
- https://ethresear.ch/t/25897 - RowDAS; https://ethresear.ch/t/24202 - blob streaming and tickets.

Process and calls

- EIP-7723, Network Upgrade Inclusion Stages (`EIPS/eip-7723.md` in https://github.com/ethereum/EIPs; discussion
  https://ethereum-magicians.org/t/eip-7723-network-upgrade-inclusion-stages/20281) - the PFI, CFI, SFI, DFI stages.
- https://github.com/ethereum/EIPs/pull/12989 - the decisions of ACDE #251 for the list of Hegotá (open).
- https://github.com/ethereum/forkcast (`public/artifacts/`) - transcripts, chats and machine-made summaries of all
  calls; the pages are at https://forkcast.org.
- https://github.com/ethereum/pm/issues/2322 (ACDC #193: FOCIL declined, Izar named),
  https://github.com/ethereum/pm/issues/2336 (ACDE #251: scope of Hegotá),
  https://github.com/ethereum/pm/issues/2340 (P2P #13: devnets compared, QUIC between nodes),
  https://github.com/ethereum/pm/issues/2344 and https://github.com/ethereum/pm/issues/2351 (PQ-CL breakouts #10 and
  #11), https://github.com/ethereum/pm/issues/2343 (PQAI community call).
- https://github.com/ethereum/pm/issues/2353 (ACDE #252, 29 December 2026) and
  https://github.com/ethereum/pm/issues/2352 (PQ-CL #12, 5 January 2027) - the next agendas.
- https://github.com/leanEthereum/pm - lean consensus project management, devnet plans and meeting notes.

Statements on elliptic curves, December 2026 (Section 43.6.5; Chapter 25 quotes them in full)

- https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities -
  joint statement of ONCD, NSA and CISA, 2 December 2026.
- https://www.anthropic.com/news/joint-statement-cryptography - joint statement of Anthropic and OpenAI, 5 December
  2026.
- https://blog.ethereum.org/2026/12/06/bn254-security-warning - the Ethereum Foundation's BN254 warning, 6 December
  2026.
- https://x.com/drakefjustin/status/2128545577956782355 - Justin Drake's post of 3 December 2026 (read for this book
  through a mirror).

Roadmaps, archives and tools

- https://strawmap.org - the strawmap (version of 2026-12-14): fork placements, not schedules.
- https://pq.ethereum.org - post-quantum roadmap (`/plan`), list of devnets and workshop pages.
- https://github.com/ethereum/eth-rnd-archive - public archive of the Eth R&D Discord.
- https://bench.leanroadmap.org/topology.html - leanBench topology explorer for aggregation.
- https://github.com/ethereum/hive, https://github.com/ethpandaops/ethereum-package, https://github.com/shadow/shadow,
  https://github.com/libp2p/unified-testing - test harness, devnets and simulation.
- https://github.com/dennis-tra/nebula, https://github.com/probe-lab/hermes, https://github.com/ethpandaops/xatu -
  crawling and listening to the live network.
- In this repository: `sources/links.md` (forum, Discord and repository index), `sources/discord/archive/INDEX.md`
  (channels), `sources/notes/*.md` section 6 of each file (open questions with their sources).

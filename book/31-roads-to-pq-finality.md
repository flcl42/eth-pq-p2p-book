# Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and their relatives

> **In one paragraph.** Chapters 26 to 28 showed the new building blocks: signatures of about 2.4 kB (leanXMSS, 2,404 bytes) that cannot be
> added together, and proofs of a few hundred kilobytes that take seconds to compute. This chapter asks which
> consensus protocol can live with them. In November 2026 two specification drafts compete. PQ-Gasper keeps today's
> protocol and replaces only the cryptography. PQ-DC changes the protocol itself: it separates the votes that choose
> the head of the chain from the votes that finalise it. We derive the network load of each design from its constants,
> present the arguments of both sides, and state what is still open. After this chapter you can read either draft and
> judge a proposal by one question: what must cross the network before which deadline?

**You need:** Chapter 14 (Gasper I), Chapter 15 (Gasper II), Chapter 16 (The slot as a schedule), Chapter 21
(Attestations on the wire), Chapters 26-28 (hash-based signatures, proof-based aggregation, the redesigned pipeline).
**You will meet again:** Chapter 37 (Migration), Chapter 38 (The decision catalogue), Chapter 39 (Open problems).

## 31.1 The constraint, as arithmetic

Start with what Gasper asks of the network today (Chapter 21). Every active validator sends one attestation per epoch.
That one message does two jobs. Its **head vote** says which block the validator sees as the head of the chain; the
fork-choice rule LMD-GHOST uses it. Its **finality vote** names a source and a target checkpoint; Casper FFG uses it
to justify and finalise. With 786,795 active validators (18 November 2026) this gives 786,795 / 32 ≈ 24,600
attestations per slot. Each is 240 bytes, and all of them are due 4 seconds into the slot. Sixty-four committees of
about 384 validators send them on 64 subnets, about 92 kB per subnet per slot. Then aggregators add the signatures
together. The proposer of the next block needs only the aggregates.

Three numbers decide whether such a pipeline works:

1. **The burst.** How many bytes must spread across a subnet before the attestation deadline?
2. **The compression time.** How long does it take to turn the collected signatures into something small?
3. **The result.** How many bytes must then reach the next proposer, and how many go into the block?

With BLS the answers are: 92 kB per subnet; a few milliseconds; about 1,000 aggregates of a few hundred bytes, of
which the block keeps a handful. The design has a lot of spare room. This spare room is why a slot can also carry
blocks, blob columns and sync-committee messages.

Now replace the signature. In the consensus-specification drafts of November 2026 a validator signature is 2,404
bytes (`XMSS_SIGNATURE_SIZE`; Chapter 26 explains where the bytes come from). Signatures can no longer be added. They
are compressed by a prover, which produces a proof that it has seen valid signatures from a list of validators
(Chapter 27). Producing a proof for a committee takes from a fraction of a second to several seconds, depending on
the proving software and the machine. A proof is a few hundred kilobytes.

So the three numbers change by one to three orders of magnitude, and they change in the wrong direction. The rest of
this chapter is about one question: **which consensus design makes the three numbers fit into a slot again?**

There are two ways to make them fit. The first is to keep the protocol and to reduce everything around it: fewer and
larger committees, fewer aggregators, fewer message types. This is PQ-Gasper. The second is to ask whether so many
votes must be on the critical path at all. This is decoupled consensus, and with post-quantum signatures it is called
PQ-DC. Before we look at the two drafts, we need the ideas they are built from.

## 31.2 The research line that led here

The wish to change Gasper is older than the quantum threat. Gasper finalises a block after about 13 minutes at best,
because finality needs two rounds of votes from two thirds of all stake and one round takes an epoch. Researchers
have tried since 2022 to make finality faster. Each attempt met the same wall: the number of signatures per slot.
Table 31.1 gives the line of ideas. The post-quantum designs reuse almost all of them.

Table 31.1 - Research designs for faster finality, 2022-2026

| Design (year) | Core idea | Who votes in each slot | What stopped it or what it became |
|---|---|---|---|
| Single-slot finality, SSF (2022-2023) | finalise every block within its own slot | every validator, in three voting phases | three aggregation rounds per slot for the whole validator set; needed far fewer validators |
| Goldfish (2022) | votes expire after one slot; proposer and voters merge their views | a committee can be enough | breaks if honest votes arrive late for a short time |
| RLMD-GHOST (2023) | votes expire after a window of several slots | every validator | again the whole set in every slot |
| 3SF, three-slot finality (2024) | one voting phase per slot, finality after three slots | every validator | still the whole set in every slot; a small version, 3SF-mini, runs in lean consensus (Chapter 29) |
| "256 validators plus a trailing finality gadget" (2025) | do not couple head votes and finality votes | about 256 for the head; everybody for finality, more slowly | became decoupled consensus, EIP-8453 |

Three terms from this table are tools that we need below.

**Vote expiry.** In Gasper, the fork choice counts the *latest* vote of every validator, however old. An attacker
can therefore hold votes back and release them later at a chosen moment; several known attacks on Gasper work this
way (Chapter 15). With vote expiry, the fork choice at slot *t* counts only the votes of slot *t* - 1. An old vote
is worth nothing, so there is nothing to hold back.

**View-merge.** Honest validators may have seen slightly different sets of votes, so they may disagree about the
head. Gasper repairs this with proposer boost, an extra weight for a timely block. View-merge is a cleaner repair.
Validators stop adding new votes to their view at a fixed moment, the view freeze. The next proposer lists in its
block the votes that it used. Every validator merges that list into its own view before it computes the head. If the
proposer is honest, all honest validators now work from the same votes and reach the same head.

**Dynamic availability.** A protocol is dynamically available if it keeps producing blocks when many validators are
offline. Gasper's fork choice is meant to have this property; a classical Byzantine fault tolerant (BFT) protocol
does not, because it stops when it cannot collect a quorum of two thirds. The availability-finality dilemma (Chapter
7) says that no single chain can be both dynamically available and safe under network partitions. This is why
Ethereum has two layers: an **available chain** that never stops, and a **finality gadget** that marks a prefix of
it as final. Luca Zanolini's post "Why Ethereum Needs a Dynamically Available Protocol" (March 2026) restates the
point for the new designs: participation has fallen to about one third during real outages, and the chain kept going.

Single-slot finality and 3SF share one assumption: every validator votes in every slot. With about a million
validators this was too much even for BLS. The proposed ways out were to shrink the validator set (the "8,192
signatures" proposal of December 2023), to rotate who votes (Orbit, 2024), or to let operators merge validators into
larger ones (EIP-7251, on mainnet since the Electra fork of May 2025). Consolidation is happening, but slowly. Ben
Edgington, writing for the Ethereum Foundation in May 2026, summarised the earlier attempts as "essentially
all-or-nothing: they required that we solve everything before we can solve anything".

The step out of this trap was to stop asking for one vote that does everything. In the summer of 2025 Vitalik
Buterin proposed an "LMD GHOST chain where ~256 validators are randomly selected per slot", used as the primary
"heartbeat", and a "finalizing consensus mechanism" that would "trail closely behind" and use all validators. His summary of the design
rule: "Don't try to couple LMD GHOST votes and finalizing consensus votes." He also noted what this means for
post-quantum signatures: "if a quantum-resistant signature takes up 3 KB and there's 256 of them per slot, that's
768 kB per slot".

That sentence contains the whole idea of PQ-DC. To understand the draft, we first describe decoupled consensus as it
was specified with BLS in mind.

## 31.3 Decoupled consensus (EIP-8453)

**Decoupled consensus (DC)** is the design of EIP-8453, a draft EIP opened on 21 October 2026 by Francesco D'Amato,
Roberto Saltini, Yann Vonlanthen, Mikhail Kalinin and Ben Edgington. Its design rationale was published in March 2026
in D'Amato's post "Unblocking faster finality with decoupled consensus", and it was reworked at a workshop on fast
finality in Cambridge in October 2026. It splits the single attestation of Gasper into two kinds of votes, sent by
different groups at different speeds. Figure 31.1 shows the two pipelines.

```text
Figure 31.1 - The two pipelines of decoupled consensus

 every slot (12 s)                          every round (8 slots = 96 s)

 +-----------------------------+            +-------------------------------+
 | AVAILABLE CHAIN "Goldilocks"|            | FINALITY GADGET               |
 |                             |            |                               |
 | head vote committee:        |            | every validator votes once    |
 |   1,024 validators per slot |            |   per round; the committees   |
 | message: head vote          |  reads     |   of a round are spread over  |
 | topic:   head_vote (global) | ---------> |   its 8 slots                 |
 | decides: the head, now      |  two       | message: attestation with     |
 | deadline: 25 % of the slot  |  blocks    |   target, timeout, finality   |
 |                             |            | decides: what is final        |
 | CRITICAL PATH               |            | NOT ON THE CRITICAL PATH      |
 +-----------------------------+            +-------------------------------+
```

### 31.3.1 The available chain: Goldilocks

In each slot a **head vote committee** votes for the head of the chain. The specification drafts set its size to
1,024 (`HEAD_VOTE_COMMITTEE_SIZE`); the text of the EIP says "approximately 512". The members are sampled in
proportion to their effective balance, so a large validator can hold several seats. A member publishes a
`HeadVoteMessage` on one global gossip topic, `head_vote`. The message contains the validator's index, the slot,
the root of the block it votes for, the status of that block's payload, and a signature.

The fork choice uses two of the tools from Section 31.2. Votes expire: only the head votes of the previous slot
count. Views are merged: a block carries up to 8 `HeadVote` entries (`MAX_HEAD_VOTES`) that list the votes of the
previous slot, and bits that mark which of them the proposer counted. This is the protocol called Goldfish.

Goldfish alone has a known weakness. Suppose the network is slow for a few seconds and the honest head votes of one
slot arrive late. Old votes do not count, new votes are missing, and for one slot the fork choice has, in D'Amato's
words, become "devoid of honest contributions". An attacker with a few votes could then turn the chain to a
different branch, even far back.

The repair adopted in Cambridge is the **lock**. A block becomes *fast-locked* when timely head votes from at least
half of one slot's committee support it and those voters did not vote twice. A *slow lock* forms on a block that is
a common ancestor of the confirmations of 4 consecutive slots (`SLOW_LOCK_WINDOW`). A single confirmation needs only
more than half of the committee seats that actually voted, so slow locks still form when participation is low. The
fork choice starts from the latest lock that is still alive and applies the previous slot's votes only from there.
A new lock lives for about 4 slots: its deadline is set `SLOW_LOCK_WINDOW` + 1 slots ahead, so it must be renewed
by new confirmations. If voters that hold at least half of a committee's seats oppose a locked block, the lock moves
back to an ancestor that has less opposition. Goldfish
with locks is called **Goldilocks**. The workshop slides state the effect in one line: "Stabilization moves from the
round layer to the committee layer. The round layer keeps only one job: finality."

The timing inside the slot is given in fractions of the slot, as in the Gloas fork (Chapter 16). Head votes are due
at 25 % (`HEAD_VOTE_DUE_BPS = 2500`), which is 3 seconds in a 12-second slot. The cutoff for support and confirmation
is at 50 %, and views freeze at 75 %.

### 31.3.2 The finality gadget

The finality gadget (FG) runs more slowly and uses everybody. Time is cut into **rounds** of 8 slots
(`SLOTS_PER_ROUND`), 96 seconds. Every validator sends one FG attestation per round. For this the validator set is
split into 2,048 committees per round (`ATTESTATION_COMMITTEES_PER_ROUND`), and 256 of them are assigned to each slot
of the round. So in each slot one eighth of all validators send a finality vote, instead of one thirty-second in
Gasper.

An FG attestation no longer names a slot, a head block or a source checkpoint. It contains three fields:

- `target` - a checkpoint at the current **height** of the gadget. Heights are the gadget's own counter of
  progress; the block that opens a height is the candidate to be justified.
- `timeout` - a flag that says "I have waited long enough at this height; let us move on without justifying".
- `finality` - a checkpoint that this validator has seen justified and now confirms as final.

Blocks include these attestations, and the state transition applies three rules when it processes them:

1. If validators with two thirds of the total weight voted for the same target at height *h*, that target is
   **justified** and the height advances.
2. If target votes and timeouts together reach two thirds, the height advances without a justification. This is
   allowed only 8 slots (`TIMEOUT_DELAY_SLOTS`) after the target, so that a slow but honest network is not skipped.
3. If two thirds confirm a justified checkpoint with their `finality` field, it is **finalised**. Up to 4
   justifications can wait for finalisation at the same time (`PENDING_FINALITY_WINDOW`).

These transitions happen as soon as the attestations are in a block. In the words of the EIP, they "do not wait for
epoch boundaries". A reader who knows classical BFT protocols will recognise the pattern: vote, time out, move to
the next attempt. The difference is that it runs behind an available chain. The gadget reads two blocks from that
chain when an attestation is due: the deepest fast-locked block, which is the source of the validator's vote, and a
head that extends it. If no such block exists, the validator must not attest.

The safety rules are again two slashing conditions (Chapter 15 explained those of Casper FFG). A validator must not
vote for two different targets at the same height. And after it has signed a finality confirmation for a height, it
must not sign a timeout or another target for that height. The EIP text leaves the exact slashing penalties "still
to be specified". For rewards, the specification branches state: "There are no penalties." Inactivity instead
lowers a validator's weight in the quorums, and a validator whose weight reaches zero is exited and keeps its stake.
Rewards for head votes are not yet specified.

### 31.3.3 What decoupling buys

The EIP states its goal carefully: "The initial target is at least a fourfold reduction in time to finality." The
arithmetic is simple. A round of 8 slots replaces an epoch of 32 slots as the voting period of the gadget. One round
is 96 seconds, and justification followed by finalisation needs about two rounds: about 3.2 minutes instead of 12.8.
The Cambridge slides say "under 4 minutes" and call this "a highly conservative speed up".

For this book the important gain is in the network. Look again at the three numbers of Section 31.1.

- The critical path, where a late message changes the head of the chain, now carries about 1,024 votes per slot
  instead of about 24,600. They travel on one global topic and need no aggregation before they are used.
- The finality votes are four times more numerous per slot than today (one eighth of the validators instead of one
  thirty-second). But no decision about the head waits for them. As the rationale of the EIP says, they can "use
  bandwidth throughout the voting round". They can be aggregated in several steps, by whoever has the hardware.

This is the first half of the trade. The second half is the cost: a committee of 1,024 is a sample, and a sample
can be unlucky or attacked.

> **Design decision: one coupled vote or two decoupled votes**
>
> - **The question.** Should a validator's vote for the head of the chain and its vote for finality be one message
>   with one schedule, or two messages with two schedules?
> - **The options.** (a) Coupled, as in Gasper: every validator, once per epoch, one attestation with both votes.
>   (b) Coupled and faster, as in single-slot finality and 3SF: every validator in every slot. (c) Decoupled: a
>   small committee votes for the head in every slot; all validators vote for finality once per round of 8 slots.
> - **The choice and the reason.** Gasper chose (a) in 2020. With BLS aggregation, one message per validator per
>   epoch was the cheapest way to obtain a fork choice and finality from the whole validator set. EIP-8453 proposes
>   (c). D'Amato's argument: with coupling, the committee size fixes both the slot time and the time to finality;
>   after decoupling, in his words, "The tradeoff can be eliminated entirely, and both pipelines can be
>   independently optimized."
> - **If we had chosen differently.** Option (b) has the best finality on paper, and all of the research from 2022
>   to 2024 went there. It needs the whole validator set to be aggregated within each slot. That was already too
>   much with BLS, and with proof-based aggregation it is further away. Option (c) has costs that option (a) does
>   not have. A sampled committee can by chance contain too many dishonest members, so its size is a security
>   parameter. Its members are known shortly before they vote, so they can be attacked with denial of service. Head
>   votes of one slot must arrive in that slot or they are lost, because votes expire. And almost every part of a
>   client changes: fork choice, state transition, slashing detection, rewards.
> - **Status.** (a): mainnet since December 2020. (c): specified as a draft (EIP-8453, 21 October 2026), with
>   specification branches, a prototype in the Prysm client and a formal verification effort in progress. The
>   strawmap of 2 November 2026 places it in the fork I*, in 2028. Chapter 14 describes today's coupled attestation.

One more status note belongs here. The machine-made summary of the consensus-layer developers' call of 12 November
2026 (ACDC #191) records "BLS decoupled Consensus declared dead" and adds that any decoupled-consensus work "must target PQ-DC
directly". So decoupled consensus is now prepared only together with post-quantum signatures. No specification
change records this decision; the `pq-dc` branch of 17 November is consistent with it.

## 31.4 PQ-Gasper: keep the protocol, replace the cryptography

**PQ-Gasper** is the informal name of the feature specification in the branch `pq` of the consensus-specifications
repository, in the folder `specs/_features/pq/`. Justin Traglia started it on 10 November 2026; this chapter
describes its state on 17 November. It is built on top of the Gloas fork and of a small earlier step, EIP-8483,
in which validators register a post-quantum public key while BLS is still trusted (Chapter 37).

The introduction of the draft states its purpose in one sentence: the upgrade "replaces the BLS signatures used by
validators and builders with leanXMSS" and is "meant as an emergency fork for when elliptic curve cryptography can
no longer be trusted, so it keeps only what consensus needs". Read it as a contingency plan that has been written
down in full, so that it can be measured.

### 31.4.1 What stays

The attestation data stay the same: head, source, target. LMD-GHOST and Casper FFG stay. Slots stay 12 seconds long,
with the deadlines of Gloas: attestations due at 25 % of the slot (3 s), aggregates at 50 % (6 s). The builder
payments of Gloas, which depend on the attestations of the same slot, stay. A client team can keep most of its fork
choice and state transition code. This is the main argument for PQ-Gasper.

### 31.4.2 Signatures with a state

The new signature type is `XMSSSignature`, 2,404 bytes, with a 32-byte public key. It is a **stateful** signature
(Chapter 26): a key is a Merkle tree of one-time keys, each leaf may sign only once, and a signer that uses a leaf
twice gives an attacker what is needed to forge. With BLS a validator could sign anything at any time. Now the
protocol must say *which leaf* signs *which message*, so that honest software never uses a leaf twice, even after a
restart or on two machines.

The draft solves this with a fixed map from duties to leaf numbers:

```text
leaf index
0 ............... 32,767            reserved              (XMSS_RESERVED_LEAVES = 2**15)
32,768 + epoch                      attestations          (XMSS_ATTESTATION_LEAVES = 2**29)
next 2**30 leaves                   builder bids          (XMSS_BUILDER_BID_LEAVES = 2**30)
then, for each slot, 8 leaves       slot duties           (XMSS_LEAVES_PER_SLOT = 8)
     offset 0  beacon block proposal
     offset 1  aggregate-and-proof
     offset 2  payload timeliness vote
     offset 3  proposer preferences
     offset 4  execution payload envelope
```

> **Example.** Mainnet is at slot 15,682,720 on 18 November 2026, which is epoch 490,085. A validator's attestation
> in that epoch would use leaf 32,768 + 490,085 = 522,853. A block proposal in that slot would use leaf
> 32,768 + 2²⁹ + 2³⁰ + 15,682,720 × 8 + 0 = 1,736,107,264. How long does such a key last? The attestation range has
> 2²⁹ leaves; at one per epoch of 384 seconds that is about 6,500 years. If the key has 2³² leaves in total (Chapter
> 26), then 2³² - 2¹⁵ - 2²⁹ - 2³⁰ = 2,684,321,792 leaves remain for slot duties. At 8 leaves per slot of 12 seconds
> this is about 128 years. The key outlives its owner. The arithmetic is ours, from the constants of the draft.

The attestation rule deserves a second look, because it shows good protocol design. Why one leaf per *epoch* and not
one per slot? Because a validator attests once per epoch, and two different attestations with the same target epoch
are already a slashable offence in Casper FFG. The one-time rule of the signature and the slashing rule of the
protocol now forbid the same thing. Honest software that respects one respects the other.

A second consequence concerns randomness. Today the RANDAO, the beacon chain's source of randomness, mixes in a BLS
signature from each proposer. This works because a BLS signature on a given message is unique: the proposer has no
choice. A hash-based signature is not unique, so a proposer could try many valid signatures and pick the one that
gives the randomness it likes. The draft therefore replaces the signature by a commitment made in advance. Each
validator registers the root of a Merkle tree over one secret per slot (`VRF_TREE_DEPTH = 31`, so 2³¹ slots). To
reveal, the proposer publishes the secret for the slot and its Merkle branch of 31 hashes, a `VRFProof`: 32 values
of 32 bytes, 1,024 bytes per block.

### 31.4.3 Aggregation and the block

An `Attestation` inside a block no longer has a signature field. Instead, a block carries one field `proof` for all
of its attestations. Its maximum size is 2²⁰ bytes, 1 MiB, and the draft calls this value "a placeholder". The
specification treats the proof system as three functions: one that proves a set of signatures, one that merges
proofs into one, and one that verifies. What is proven is a list of statements, one per committee: these public
keys, this leaf index, this message. The reference code of the draft simply concatenates its inputs and says that
this stands in for a recursive proof. The draft fixes the interface and leaves the performance to the proof system.

### 31.4.4 Fewer committees, chosen aggregators, less of everything else

The draft then reduces the load wherever it can.

**Committees and subnets: 64 become 16.** `MAX_COMMITTEES_PER_SLOT_PQ = 16` and `ATTESTATION_SUBNET_COUNT_PQ = 16`.
Each committee is four times larger than today. The reason is that every committee needs its own proof, and proofs
are the scarce resource. A block may contain at most 16 attestations (`MAX_ATTESTATIONS_PQ`). One attestation can
cover several committees of a slot, and each committee becomes one statement in the block's proof.

**Aggregators: sampled, exactly four.** Today a validator finds out privately whether it is an aggregator by
signing the slot number and looking at the result (Chapter 21). This cannot be kept, for the same reason as the
RANDAO: the signature is not unique, so the result could be chosen. In the draft, each committee has an
**aggregation committee** of 4 validators (`AGGREGATORS_PER_COMMITTEE`), sampled in proportion to effective balance
and stored in the beacon state. An aggregator publishes a `SignedAggregateAndProof` that covers exactly one
committee; the message may be up to about 1 MiB.

**Gossip of aggregates: only the best.** The draft adds a forwarding rule for the aggregate topic. During the slot
of the attestation, a node forwards an aggregate only if it contains more attesting balance than the best one it has
seen for that committee and the same vote data. After that slot, the old rule returns: a node ignores an aggregate
whose participants are a subset of an aggregate it has already seen. With proofs of hundreds of kilobytes, the network cannot afford to pass on four overlapping
aggregates per committee as it does today with BLS.

**Removed.** Sync committees and the light-client protocol are removed. The draft's reason: their "hundreds of
signatures per slot serve only light clients". Payload timeliness votes are still gossiped and used in the fork
choice, but they are no longer included in blocks. Voluntary exits no longer travel on consensus-layer gossip; they
become requests from the execution layer. Validators that did not register a post-quantum key before the fork are
exited.

> **Design decision: sampled aggregation committees instead of self-selected aggregators**
>
> - **The question.** Who turns the signatures of a committee into one proof, and how are those validators chosen?
> - **The options.** (a) Secret self-selection with a signature, as with BLS today. (b) A small aggregation
>   committee sampled by the protocol and written into the state (PQ-Gasper: 4 per committee). (c) Volunteers with
>   strong hardware who announce themselves (EIP-8292; the lean devnets configure them by hand). (d) Block builders,
>   who already have strong machines and a reason to produce good blocks.
> - **The choice and the reason.** The `pq` branch chose (b) on 17 November 2026. Option (a) is not available: a
>   hash-based signature is not unique, so a validator could search for a signature that makes it an aggregator. The
>   draft gives no further reason; the small number follows from the cost of proving.
> - **If we had chosen differently.** With (a), had it been possible, aggregators would stay unknown until they
>   publish, which protects them from targeted attacks; in (b) they are public in advance, and an attacker who takes
>   4 known machines offline for 3 seconds silences a whole committee for that slot. With (c) and (d) the hardware
>   question is solved, since only willing and capable nodes aggregate, but the protocol then depends on a role
>   that it does not select, and it must be shown that these parties cannot delay or censor votes. For this reason
>   the post-quantum networking session at the Cambridge workshop asked whether a further committee is needed that
>   attests that the aggregate proof was published in time for the next proposer.
>   Option (b) with balance-weighted sampling also means that the largest operators aggregate most often. They can
>   afford the hardware, but small validators will sometimes be selected too and must be able to prove in time.
> - **Status.** Specified in the `pq` branch (not merged, not reviewed). The `pq-dc` branch leaves aggregator
>   selection open. EIP-8292 is a draft.

> **Design decision: remove sync committees in the post-quantum fork**
>
> - **The question.** Should the light-client protocol of Altair, in which 512 validators sign every block header,
>   survive the change of signatures?
> - **The options.** (a) Keep it with hash-based signatures and a proof per slot. (b) Remove it and design a
>   replacement later.
> - **The choice and the reason.** Both drafts remove it. With BLS the 512 signatures cost 160 bytes in each block
>   (a 64-byte bitfield and one 96-byte aggregate signature).
>   With hash-based signatures they would be a second aggregation pipeline in every slot, for a service that
>   consensus itself does not need.
> - **If we had chosen differently.** Keeping it would add about 512 × 2.4 kB ≈ 1.2 MB of signatures per slot and
>   one more proof to produce and carry. Removing it has a real price: until a replacement exists, there is no
>   trust-minimised light client for the consensus layer, and bridges and wallets that rely on sync committees stop
>   working.
> - **Status.** Removed in the `pq` and `pq-dc` branches. No replacement is specified.

### 31.4.5 The load of PQ-Gasper, step by step

We now compute the three numbers of Section 31.1 for PQ-Gasper. The inputs are the constants of the draft and
today's validator count. The arithmetic is ours; the draft does not state it.

**Step 1: the burst.** One unaggregated attestation is 16 bytes of indices, 128 bytes of vote data and a 2,404-byte
signature: 2,548 bytes. There are about 24,600 per slot.

```text
network:     24,600 × 2,548 B  ≈ 62.7 MB per slot      (today with BLS: 5.9 MB)
per subnet:  24,600 / 16       ≈ 1,540 attestations
             1,540 × 2,548 B   ≈ 3.9 MB per slot       (today: 92 kB)
deadline:    3 s into the slot
```

With one million validators, the number that many design documents assume, a committee has about 1,950 members
and a subnet carries about 5 MB per slot.

What does 3.9 MB mean for the home node? In a gossip mesh a node receives each message from one peer and passes it
on to several others; Chapter 19 showed that a node typically uploads a few copies of every message. Assume four,
the low end of Table 19.3 for small messages (the corrected model gives up to 7-8, so these figures are lower bounds).
Then Bob's node uploads about 15.7 MB in every slot for each subnet that it relays. Averaged over the slot this is
10.5 Mbit/s per subnet, half of his line. A beacon node today subscribes to two long-lived subnets
(`SUBNETS_PER_NODE = 2`, Chapter 21). If the draft keeps this rule, Bob relays two of the 16 subnets: about 31 MB
per slot, 21 Mbit/s on average, which is more than his whole upload. And the messages do not arrive evenly.
Validators attest when they have seen the block, so most of the 3.9 MB of a subnet appears within a second or two
before the deadline. To forward 15.7 MB in two seconds Bob would need about 63 Mbit/s of upload for one subnet, and
about 125 Mbit/s for two. He has 20.

**Step 2: the compression time.** There are 16 committees with 4 aggregators each, so 64 proofs are produced per
slot. An aggregator must collect about 1,540 signatures, prove them, and publish the result between the 3-second
and the 6-second mark. Two published measurements bracket the proving time. EIP-8292 (June 2026) reports 2.6
seconds on 16 cores, 3.7 seconds on 8 cores and 11.0 seconds on 2 cores to prove 1,000 signatures. The benchmark
tables of the proving software (leanVM) from 17 November 2026, after it changed its internals, report 0.24 to about
1.1 seconds for 1,400 signatures with all cores of the machine in use, and up to about 2 seconds when it is limited
to 4 threads (Chapter 27 discusses both sets and why they differ). Scaled to a committee of about 1,540, the June
numbers give about 4 seconds even on 16 cores, so in June this step did not fit into 3 seconds. In November it fits
on strong machines.

**Step 3: the result.** The 64 proofs go on the global aggregate topic. The first call of the working group on the
post-quantum consensus layer, on 17 November 2026, assumed about 100 KiB per proof, estimated the total at about
6.25 MiB per slot, and recorded it as the main open bandwidth problem. The 100 KiB per proof is the call's own
assumption (its notes, forkcast `pqcl/2026-11-17_001`). The leanVM benchmarks of the same day measure 209 KiB for a
proof of 1,400 signatures, about one committee (Chapter 27). With that size the 64 proofs are about 64 × 209 KiB ≈
13 MiB per slot, twice the call's estimate. The "only the best" forwarding rule exists
to cut this down. Then the proposer of the next block merges one proof per committee into the block's single proof.
Potuz, a developer of the Prysm client, writes in his post of 9 November 2026 that "The final STARK recursion can
take between 2 and 3 seconds", and that "the CL block will take at least 300KB just for the attestation STARK". The
call of 17 November estimated 2 to 2.5 seconds for this 16-to-1 merge; the leanVM tables of the same day report
0.37 to 1.33 seconds with all cores in use. Today's beacon block is mostly its execution payload, which averaged
about 79 KiB compressed in October 2026 (Chapter 1); Potuz speaks of "150KB blocks" for today.

Put the three steps on the slot's time line:

```text
Figure 31.2 - PQ-Gasper in a 12-second slot (sizes for 786,795 validators)

 0 s        3 s                    6 s                           12 s
 |----------|----------------------|-----------------------------|
 block      attestations due       aggregates due                next block
 spreads    62.7 MB on 16 subnets  64 proofs, 6 to 13 MiB        must contain
            (3.9 MB per subnet)    on one global topic           one merged proof
                                                                 (>= 300 kB;
            <- collect and prove ->  <- deliver, merge 2-3 s ->   limit 1 MiB)
```

Nothing in this picture is impossible in principle. But every stage is close to its limit at the same time, and
the limits are those of home connections and ordinary machines. This is why the question "is PQ-Gasper viable?" is
answered by measurement, not by reading the specification.

## 31.5 PQ-DC: move the large broadcast off the critical path

**PQ-DC** is the feature specification in the branch `pq-dc`, in the same folder. It consists of one large commit by
terence, a developer of the Prysm client, dated 17 November 2026 and titled "Replace PQ-Gasper with decoupled
consensus in the PQ specs". The commit message is the shortest summary of the debate:

> Port EIP-8453 from the `decoupled-consensus` branch into the PQ feature, so the PQ upgrade uses the finality
> gadget and head votes in place of the combined LMD-GHOST and Casper FFG attestation. The aggregation load of
> PQ-Gasper looks infeasible within a slot.

### 31.5.1 What it takes from each parent

From PQ-Gasper it keeps everything about the cryptography: the 2,404-byte signatures, the map of leaves, the
commitment-based randomness, the single proof per block, the removal of sync committees, key registration and the
exit of unregistered validators.

From EIP-8453 it takes the whole protocol of Section 31.3: the head vote committee of 1,024, rounds of 8 slots,
2,048 attestation committees per round, heights, pending finalities, locks. Beacon committees, aggregation
committees and the legacy attester-slashing operation (for Casper FFG votes made before the fork) are removed.

Three details show how the two parents were joined.

*The leaf for finality votes.* A validator now attests once per round, not once per epoch. The attestation carries
an unsigned field `round`, and the leaf is 32,768 + round. The commit message gives the reason: "a validator attests
once per round and each attestation needs its own XMSS leaf". Leaves are used four times faster than in PQ-Gasper,
which does not matter: 2²⁹ rounds of 96 seconds are still about 1,600 years.

*The leaf for head votes.* Head votes are signed with a new per-slot leaf, offset 5 in the block of 8 leaves that
every slot has. The design of PQ-Gasper, with spare leaves in every slot, made this a one-line change.

*The proof in the block.* The block's single proof now covers "the statements of its attestations, followed by
those of its head votes".

On the network, the topics `beacon_attestation_{subnet_id}` and `beacon_aggregate_and_proof` are deprecated. Two
topics replace them: the global topic `head_vote`, on which a message is ignored unless it is for the current slot
and rejected unless its sender is in the head vote committee; and `attestation_{subnet_id}` on 16 subnets, for
which the specification says: "Each validator may propagate one attestation per round, in the slot of its
attestation committee." The handshake
message `Status` reports the finalised slot instead of the finalised epoch.

The commit message ends with an honest list: "The proof of head vote signatures, the aggregation of attestations
over multiple slots and aggregator selection are left as TODOs. The tests are not yet updated." Topics for
aggregated head votes and aggregated attestations exist only as placeholders.

### 31.5.2 The load of PQ-DC, step by step

Again the arithmetic is ours, from the constants.

**The critical path: head votes.** A `HeadVoteMessage` is 8 bytes of index, 41 bytes of vote data and a 2,404-byte
signature: 2,453 bytes.

```text
head votes:  1,024 × 2,453 B ≈ 2.5 MB per slot, one global topic, due at 3 s
compare:     PQ-Gasper puts 62.7 MB before the same deadline
```

The critical path is 25 times lighter than in PQ-Gasper. It needs no proof before the votes can be used: a node
checks each signature by itself and counts the vote. If the committee were 512 or 256, as earlier texts suggest,
the load would be 1.3 MB or 0.6 MB.

It is still not small. The topic is global, so every node carries all of it. With the same assumption of four
uploaded copies, Bob's node uploads about 10 MB of head votes per slot, 6.7 Mbit/s on average, again concentrated
before the deadline. For comparison, 2.5 MB is about thirty times today's average compressed execution block of about 80 KiB. Whether head votes must be
proven or can stay as a list of signatures in the block is one of the open points.

**Off the critical path: finality votes.** One eighth of the validators vote in each slot.

```text
finality votes:  786,795 / 8 ≈ 98,300 per slot
                 98,300 × 2,509 B ≈ 247 MB per slot
per subnet (16): 6,150 × 2,509 B ≈ 15.4 MB per slot, about 10 Mbit/s
                 without pause
```

An FG `SingleAttestation` is 8 + 8 bytes of indices, 81 bytes of vote data, a 2,404-byte signature and an 8-byte
`round`: 2,509 bytes, the size used above. This is four times the volume of PQ-Gasper. With one million
validators it is 125,000 votes per slot. The networking session in Cambridge assumed 131,072 (2¹⁷) validators
voting in every slot, which matches about 1.05 million validators.

Here the two designs must be compared with care. PQ-DC does not send fewer bytes. It sends *more* bytes, and takes
the deadline away from most of them. Its claim is that bytes without a deadline are cheap and bytes with a
3-second deadline are expensive. Without a deadline, finality votes can be collected by nodes with good
connections, aggregated in several steps and over several slots, and included in a block whenever a proof is ready.
A validator whose vote has been counted can stay silent until the height changes. Potuz puts it this way:
"Decoupled consensus solves both compute and bandwidth by simply moving the big broadcast out of the hot path. Weak
validators do not need to include and aggregate finality attestations right away, and we can get a stable chain by
broadcasting 512 votes instead of the current 30K."

But the numbers above also show what the TODO list of the commit hides. A subnet that carries 10 Mbit/s without
pause is not a subnet in which home nodes can relay. The finality pipeline of PQ-DC works only if raw votes travel
a short distance to an aggregator and proofs travel the rest of the way. Who those aggregators are, how votes of
different slots are combined (all signers of one proof statement must have used the same leaf, so the natural unit
is the round), and how they are paid: these are not details to be filled in later. They are the design.

## 31.6 The debate of November 2026

The two drafts were written within one week, and so were the main public arguments. We present the positions with
their own words, because the reader will meet these people and these arguments again.

**The plan.** A post by the research group Ethlabs on the Ethereum Magicians forum, under the short name "pqai27",
proposes to bring post-quantum consensus into the fork Hegotá. The saved copy dates the first post 17 November 2026,
probably the time of its last edit, because the first reply is dated 12 November. It names both roads. For Gasper: "making the current consensus protocol, Gasper, post-quantum is plausibly
the easier change and scoping work has already started". For decoupled consensus: it "is the desirable end state and
where a lot of progress was made recently, for example on aggregators and incentives". And it gives something up
for the plan: "We will withdraw quick slots from Hegotá and commit to dedicating our resources to pqai27".

**The case for PQ-Gasper first.** Potuz's post "My Thoughts on the PQ Roadmap" (9 November 2026) argues from the
cost of change. Decoupled consensus is "a very large change affecting every aspect of the clients, and is very
likely to require much more effort than Gasper". He reports: "A preliminary exploration we did during Devcon shows
that Gasper may be viable. If it is, I believe we should focus on shipping PQ + Gasper, and only later upgrade to
DC, as it will unlock further improvements and stabilization." No data from that exploration is public. His position has a clear exit condition: "if Gasper cannot handle
the attestation load with 12-second slots, and we need to start tweaking slots per epoch, slot duration, or any of
those parameters that will blow up our codebases, I would rather invest in moving to DC at that point and delay the
fork." And he names the experiment that is missing: "We need POCs on the CL right now to see whether gossipsub is
even viable."

**The case for PQ-DC.** The commit that created the `pq-dc` branch states it: the aggregation load of PQ-Gasper
"looks infeasible within a slot". Zanolini had argued in March that a post-quantum heartbeat of a few hundred
members, with signatures simply listed and not proven, is "solvable with existing schemes today".

**The working group.** The summary of the first call on the post-quantum consensus layer (17 November 2026) records
that a PQ-Gasper specification is being drafted on top of Glamsterdam (building on Glamsterdam, not the choice of
PQ-Gasper, was "decided at Devcon as an emergency-preparedness measure"), that
the 64 proofs per slot on the global topic are the main open bandwidth problem, and that the fallback, if the timing
cannot be met, is to "move directly to Decoupled Consensus".

Notice that the two sides agree on more than they disagree. Both accept that decoupled consensus is the better
final design. Both accept that PQ-Gasper is less work. Both accept that the question is empirical. The disagreement
is about the order and about the risk of each order.

> **Design decision: PQ-Gasper or PQ-DC for the first post-quantum fork**
>
> - **The question.** Which consensus protocol should the first post-quantum fork of the beacon chain carry?
> - **The options.** (a) PQ-Gasper: Gasper with hash-based signatures and proofs, 16 committees, 4 sampled
>   aggregators each. (b) PQ-DC: decoupled consensus (EIP-8453) with the same cryptography. (c) First a
>   post-quantum head-vote committee alone, and finality votes later.
> - **The choice and the reason.** None yet. Both drafts are unmerged branches as of 17 November 2026.
> - **If we choose PQ-Gasper.** Clients change least and the fork can be ready sooner, which matters if the
>   quantum threat comes early. The risk is that the load of Section 31.4.5 does not fit a 12-second slot on real
>   networks. Then the choices are to weaken the home-node constraint, to lengthen slots or epochs, or to change to
>   PQ-DC late, after much work has been spent. Slots also cannot get shorter while this design is in use.
> - **If we choose PQ-DC.** The critical path is light (2.5 MB per slot instead of 62.7 MB), finality is about four
>   times faster, and the design has room to shorten slots later. The risk is the size of the change and its
>   immaturity: the lock rules were adopted in October 2026, rewards for head votes are not specified, and the
>   aggregation of finality votes is an open design problem with four times more votes per slot than today. A
>   fork that is late is also a security risk.
> - **What would settle it.** Four measurements, on a test network with realistic latency and bandwidth: (1) the
>   time for about 25,000 messages of 2.5 kB to cover 16 subnets, and for 1,024 such messages to cover a global
>   topic; (2) proving time for a committee of 1,500 to 2,000 signatures on the hardware that aggregators are
>   expected to have; (3) delivery time of the proofs to the next proposer under the "only the best" rule; (4) the
>   time of the final merge. One simulation from the Cambridge workshop gives a first data point for (1): with
>   1,024 nodes and messages of about 1.4 kB, the time until 95 % of nodes held 90 % of the messages was about
>   1.7 seconds.
> - **Status.** Under debate.

> **Design decision: shorter slots or post-quantum signatures first**
>
> - **The question.** Hegotá had a candidate proposal to shorten slots from 12 to 10 seconds (EIP-8198, "quick
>   slots"). Can it share a fork with post-quantum consensus?
> - **The options.** (a) Quick slots in Hegotá, post-quantum signatures later. (b) Post-quantum consensus in
>   Hegotá, shorter slots later. (c) Both.
> - **The choice and the reason.** On 12 November 2026 quick slots were moved from "considered" to "declined" for
>   Hegotá, at the request of the proposal's own champion. The transcript records Potuz's argument: "If we had
>   10-second slots, I'm pretty certain that Gasper and PQ would not work with 10 seconds". Every deadline in
>   Figure 31.2 is a fraction of the slot; a shorter slot shrinks the 3 seconds for proving to 2.5.
> - **If we had chosen differently.** With (a), users would get faster blocks in 2027 and a post-quantum consensus
>   layer later; the cost is exposure if a quantum computer arrives early. Option (c) is what one reply in the
>   forum thread demands: "Ethereum cannot win with 12-second slots, and it cannot win unless it's post-quantum. We
>   have to find a way to do both." Of the designs in this chapter, only decoupled consensus offers a way to do
>   that: a slot whose critical path is a small committee can be shortened without touching the finality votes.
>   This is an argument for PQ-DC that has little to do with the cryptography.
> - **Status.** Quick slots: declined for Hegotá (12 November 2026); the strawmap of 2 November places them in the
>   fork J*. Post-quantum consensus in Hegotá: Proposed. Chapter 16 has the full decision box on slot length.

## 31.7 The designs side by side

Table 31.2 puts all designs of this chapter and of Chapter 29 into one view. "Votes per slot" assumes today's
validator count for the designs that could run on mainnet.

Table 31.2 - Consensus designs compared by what they ask of the network (November 2026)

| Design | Votes per slot | Bytes on the critical path per slot | Aggregation needed before the next block | Time to finality | Status |
|---|---|---|---|---|---|
| Gasper with BLS | about 24,600 | 5.9 MB on 64 subnets, due at 4 s | additions; about 1,000 small aggregates | 12.8 min at best | Mainnet |
| Single-slot finality | all validators, 3 phases | 3 × the whole validator set | 3 rounds per slot for everybody | within the slot | Proposed 2022-2023, not pursued |
| 3SF | all validators, 1 phase | the whole validator set | 1 round per slot for everybody | 3 slots | Proposed 2024 |
| 3SF-mini (lean) | all validators (devnets: tens to hundreds) | all votes, in one 800 ms interval | proofs within an 800 ms interval | a few slots | Devnet (pq-devnet-0 to 5) |
| Decoupled consensus, BLS | 1,024 head votes + 98,300 finality votes | 1,024 small votes on one topic | none for head votes; additions for finality | about 3-4 min | Specified (draft EIP-8453) |
| PQ-Gasper | about 24,600 | 62.7 MB on 16 subnets, due at 3 s | 64 proofs in 3 s, then one merged proof | 12.8 min at best | Specified (branch `pq`) |
| PQ-DC | 1,024 head votes + 98,300 finality votes | 2.5 MB on one topic, due at 3 s | open (head votes: list or proof; finality: proofs over several slots) | about 3-4 min | Specified (branch `pq-dc`), with open TODOs |

Read the table by columns. The column of votes shows that PQ-DC has the most messages. The column of critical-path
bytes shows that it has the fewest where it matters. The fourth column shows where each design puts its unsolved
problem: PQ-Gasper in the 3 seconds between two deadlines, PQ-DC in a pipeline that is not yet designed.

The row for lean consensus is a warning from experience. Its specification gives aggregators 800 milliseconds. The
devnets measured 3 to 4 seconds (Chapter 28). A deadline written into a specification is a wish until a network has
met it.

## 31.8 After the first fork: finality in one round

Both drafts keep finality at minutes. The longer-term goal on the strawmap is "finality in seconds", and it has an
entry "1-round finality", in the fork L* as far as the exported drawing shows (the column assignment is read from
text positions in a PDF export).

Today's gadgets need two rounds of votes: one to justify, one to finalise. Recent BFT protocols finalise in one
round if they accept a stricter assumption. Yann Vonlanthen's note on the subject lists the options. Keep the
classical bound of one third faulty stake, and one round is enough only when *all* validators vote. Or accept that
fewer than one fifth may be faulty (the condition written n ≥ 5f + 1), and one round is always enough; the protocol
Minimmit (2025) is built this way. Or choose a point in between, with a fast path when, say, 95 % vote. He notes
that Ethereum "already consistently captures more than 95% of attestations", and that saving a round "could yield
up to a 40% speedup in finalization time".

For the network, one-round finality is attractive for a simple reason: it halves the number of proofs that finality
needs. We found no evidence that Ethereum plans to adopt one of these protocols as a whole. They halt when
participation drops, and Section 31.2 explained why Ethereum will not give up its available chain. They are
candidates for the finality gadget inside a decoupled design. This is one more reason why researchers call
decoupling the step that unlocks the others.

## 31.9 What is decided and what is open

Decided, as far as public sources show on 18 November 2026:

- The signature scheme for consensus will be hash-based, and aggregation will be done with proofs (Chapters 26, 27).
- A post-quantum specification for the beacon chain is being written now, not after the lean chain is finished.
- Sync committees will not survive the first post-quantum fork in their present form.
- Slots will not become shorter in Hegotá.

Open:

1. **PQ-Gasper or PQ-DC** for the first fork. It depends on the four measurements listed above.
2. **Who aggregates**, how they are chosen and paid, and how the protocol defends itself when they are slow or
   dishonest. PQ-Gasper has an answer on paper; PQ-DC has none yet.
3. **Head votes in PQ-DC**: the committee size (256, 512 or 1,024), and whether the block lists the signatures or
   proves them.
4. **Finality votes in PQ-DC**: aggregation across slots, subnet design, and how much of the validator set must
   vote in each round.
5. **The lock rules of Goldilocks**: thresholds, windows, and whether committee members should be selected by a
   verifiable random function. Such selection would need a proof per member, and those proofs cannot be aggregated.
6. **Builder payments**, which in Gloas depend on same-slot attestations being in blocks.
7. **Light clients** after sync committees.
8. **The validator count.** Every number in this chapter is proportional to it. Consolidation (EIP-7251) reduces
   it slowly; the strawmap carries both a note about a cap of 128,000 attesters and a long-term wish to "return to
   1M attesters".

Return to the question of Section 31.1. Three numbers must fit into a slot: the burst of signatures, the time to
compress them, and the size of the result. PQ-Gasper tries to fit them by reducing committees, aggregators and
message types. PQ-DC changes which votes are subject to the slot at all. The first is a smaller change with a larger
risk of not fitting. The second fits the critical path with room to spare and moves the hard problem to a place
where it has more time. Neither has been run on a network. When you read this, the measurements may exist; the
method of this chapter - write down the constants, multiply, and place the result on the time line of the slot - is
how to read them.

Both roads make the same demand of the layer below: move a few megabytes of small messages to thousands of nodes in
about a second, and deliver proofs of hundreds of kilobytes without sending each one eight times. Gossipsub was not
designed for either. The next two chapters describe the stack that was: ethp2p.

## Summary

- Gasper couples two votes in one attestation. With BLS this costs 5.9 MB of small messages per slot and almost no
  aggregation time; with 2,404-byte hash-based signatures and proof-based aggregation, the same structure costs
  62.7 MB before a 3-second deadline and 64 proofs in the 3 seconds after it.
- PQ-Gasper (branch `pq`, November 2026) keeps Gasper and reduces everything around it: 16 committees and subnets
  instead of 64, exactly 4 sampled aggregators per committee, one proof per block, no sync committees.
- A stateful signature forces the protocol to assign a leaf to every duty. PQ-Gasper uses one leaf per epoch for
  attestations, so the one-time rule and the slashing rule forbid the same act.
- Signatures that are not unique can no longer select aggregators secretly or feed the RANDAO. Both mechanisms
  are replaced by values fixed in advance in the state.
- Decoupled consensus (EIP-8453) separates head votes from finality votes: a committee of 1,024 votes on the head
  in every slot (Goldilocks: vote expiry, view-merge, locks), and every validator votes on finality once per
  8-slot round.
- PQ-DC (branch `pq-dc`) applies the post-quantum cryptography to that design. Its critical path carries 2.5 MB per
  slot, 25 times less than PQ-Gasper, but its finality pipeline carries four times more votes and is not yet
  designed.
- The debate of November 2026 is about order and risk. Both sides agree that PQ-Gasper is less work, that
  decoupled consensus is the better end state, and that only measurements can decide.
- Shorter slots were declined for Hegotá because PQ-Gasper would not fit into 10 seconds. Decoupling is the only
  design in this chapter that leaves room to shorten slots with post-quantum signatures.

## Check yourself

1. Compute the size of all unaggregated attestations of one slot in PQ-Gasper for 1,000,000 validators, and the
   load per subnet.
2. Why can PQ-Gasper not keep today's secret selection of aggregators? Which other mechanism is replaced for the
   same reason?
3. In PQ-Gasper an attestation uses the leaf 32,768 + epoch. Explain why this choice makes honest validator
   software safer than a leaf per slot would.
4. PQ-DC sends about four times as many post-quantum signatures per slot as PQ-Gasper. Why do its supporters still
   say that it reduces the load?
5. A head vote of slot *t* arrives at a node during slot *t* + 2. What does the Goldilocks fork choice do with it,
   and which attack does this rule prevent?
6. What weakness of Goldfish do locks repair? Describe the situation in one or two sentences.
7. The draft for PQ-DC lists the aggregation of attestations over several slots as "TODO". Using the numbers of
   Section 31.5.2, explain why this is a central design question and not a detail.
8. Suppose slots were shortened to 6 seconds with PQ-Gasper's deadlines kept as fractions. How long would
   aggregators have to prove? Compare it with the two published proving times.

### Answers

1. 1,000,000 / 32 = 31,250 attestations; × 2,548 bytes ≈ 79.6 MB per slot. Per subnet: 31,250 / 16 ≈ 1,953
   attestations, about 5.0 MB per slot.
2. Selection today uses a BLS signature, which is unique for a given key and message, so the validator cannot
   influence the result. A hash-based signature is not unique: the validator could try many and pick one that makes
   it an aggregator. The RANDAO reveal is replaced for the same reason.
3. A validator must attest only once per target epoch anyway; two different attestations with the same target are
   slashable. With one leaf per epoch, software that never signs twice with one leaf also never commits this
   offence, and the reverse. With a leaf per slot the two rules would cover different sets of mistakes.
4. Because only the head votes (1,024 per slot, 2.5 MB) are on the critical path. The finality votes have no
   3-second deadline: they can be aggregated over several slots by capable nodes. The bytes are more, but the
   bytes with a deadline are 25 times fewer.
5. It ignores the vote: only votes of the previous slot count, and gossip accepts head votes only for the current
   slot. This prevents attacks in which an adversary withholds votes and releases them later to change the head.
6. If honest head votes of one slot arrive late, pure Goldfish has no honest votes for that slot, and an adversary
   with few votes can redirect the chain. A lock keeps the fork choice anchored on a block that half of a recent
   committee supported, until the lock expires.
7. Raw finality votes are about 247 MB per slot (98,300 × 2,509 bytes), about 15.4 MB or 10 Mbit/s per subnet without pause. Home nodes
   cannot relay that. So raw votes must be turned into proofs close to their source, and the protocol must define
   who does it, with which leaf rules, and how proofs of different slots are combined.
8. Attestations due at 1.5 s, aggregates at 3 s: 1.5 seconds to collect and prove. The June 2026 measurements
   (2.6 to 11 s per 1,000 signatures) do not fit. The November 2026 measurements (0.24 to about 1.1 s per 1,400,
   all cores) fit
   only on fast machines, and leave almost no time for the signatures to arrive.

## Terms introduced

- **Aggregation committee** - in PQ-Gasper, the 4 validators sampled by the protocol to produce the proof for one
  attestation committee.
- **Available chain** - the part of a two-layer consensus protocol that keeps producing blocks under low
  participation; in decoupled consensus it is driven by head votes.
- **Decoupled consensus (DC)** - the design of EIP-8453: head votes from a small committee in every slot, finality
  votes from all validators once per round, as separate messages.
- **Fast lock, slow lock** - in Goldilocks, a mark on a block that recent committees supported; the fork choice
  starts from the latest live lock.
- **Finality gadget (FG)** - the part of a two-layer consensus protocol that marks blocks as final; in decoupled
  consensus it advances through heights using target, timeout and finality votes.
- **Goldfish** - an available-chain protocol with vote expiry and view-merge, published in 2022.
- **Goldilocks** - Goldfish with locks; the available chain of EIP-8453.
- **Head vote** - a vote for the block that a validator sees as the head of the chain.
- **Head vote committee** - the validators (1,024 in the drafts) sampled to send head votes in one slot.
- **Height** - the progress counter of the finality gadget in EIP-8453; each height has one target block.
- **One-round finality** - finalising with a single round of votes, at the price of a stricter fault assumption or
  near-complete participation.
- **PQ-DC** - the draft in the branch `pq-dc` of the consensus specifications: decoupled consensus with hash-based
  signatures and proof-based aggregation.
- **PQ-Gasper** - the draft in the branch `pq` of the consensus specifications: Gasper with hash-based signatures
  and proof-based aggregation.
- **Round** - in EIP-8453, 8 slots; every validator sends one finality-gadget attestation per round.
- **Timeout vote** - a finality-gadget vote to leave the current height without justifying its target.
- **View-merge** - a rule by which validators merge the set of votes listed by the proposer into their own view
  before computing the head.
- **Vote expiry** - a fork-choice rule that counts only votes from the previous slot.

## Sources and further reading

- PQ-Gasper: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> - read `beacon-chain.md` first
  (introduction, constants, leaf indices), then `validator.md` and `p2p-interface.md`. State described here: commit
  `ee867e91` of 17 November 2026; a copy is in `sources/raw/consensus-evolution/spec-pq-gasper/`.
- PQ-DC: <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> - commit `bde2349e` of 17
  November 2026; copy in `sources/raw/consensus-evolution/spec-pq-dc/`. Read the commit message first.
- EIP-8453, "Decoupled Consensus" (draft): <https://github.com/ethereum/EIPs/pull/12566> - motivation, rationale and
  the list of open questions.
- Francesco D'Amato, "Unblocking faster finality with decoupled consensus" (March 2026):
  <https://ethresear.ch/t/24527> - the design argument in full.
- Luca Zanolini, "Why Ethereum Needs a Dynamically Available Protocol" (March 2026): <https://ethresear.ch/t/24418>.
- Vitalik Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (2025):
  <https://ethresear.ch/t/22856> - the origin of the decoupling idea, with the first post-quantum arithmetic.
- Ben Edgington, "Upgrading Finality 1: Decoupling Consensus" (May 2026):
  <https://consensus.ethereum.foundation/blog/upgrading-finality-edition-1> - the most readable introduction.
- Fast Finality Workshop, Cambridge, October 2026: <https://consensus.ethereum.foundation/cambridge/> - slides on
  the decoupled design, Goldilocks, rewards and networking; text copies in `sources/raw/consensus-evolution/`.
- Potuz, "My Thoughts on the PQ Roadmap" (9 November 2026): <https://www.potuz.net/posts/pq/> - the case for
  PQ-Gasper first, with the load estimates quoted here.
- Ethlabs, "pqai27" (November 2026): <https://ethereum-magicians.org/t/30351> - the proposal to bring post-quantum
  consensus into Hegotá, and the replies.
- Agenda and notes of the post-quantum consensus-layer calls ("PQ-CL Breakout"): the first call of 17 November 2026
  is ethereum/pm issue 2304 (summary and transcript in the forkcast artifacts, `pqcl/2026-11-17_001`); the
  following one is <https://github.com/ethereum/pm/issues/2310>.
- Summary and transcript of ACDC #191 (12 November 2026): forkcast artifacts `acdc/2026-11-12_191` - the
  decisions on quick slots and on BLS decoupled consensus.
- Papers: Gasper <https://arxiv.org/abs/2003.03052>; the availability-finality dilemma
  <https://arxiv.org/abs/2009.04987>; Goldfish <https://arxiv.org/abs/2209.03255>; RLMD-GHOST
  <https://arxiv.org/abs/2302.11326>; single-slot finality <https://arxiv.org/abs/2302.12745>; 3SF
  <https://arxiv.org/abs/2411.00558>; Minimmit <https://arxiv.org/abs/2508.10862>.
- The strawmap: <https://strawmap.org> - for the placement of decoupled consensus, post-quantum attestations and
  one-round finality on the fork time line.

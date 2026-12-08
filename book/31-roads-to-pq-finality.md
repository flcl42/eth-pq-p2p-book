# Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and their relatives

> **In one paragraph.** Chapters 26 to 28 showed the new building blocks. Signatures of about 1.6 kB (leanXMSS, 1,556
> bytes since 7 December 2026, 2,404 in November) cannot be added together, and proofs of a few hundred kilobytes take
> about a second to compute. This chapter asks which consensus protocol can live with them. Two specification drafts
> compete, since late November as two forks in one branch. PQ-Gasper (EIP-8530) keeps today's protocol and replaces only
> the cryptography. PQ-DC (EIP-8453) changes the protocol itself: it separates the votes that choose the head of the
> chain from the votes that finalise it. We derive the network load of each design from its constants, present the
> arguments of both sides, and state what is still open. After this chapter you can read either draft and judge a
> proposal by one question: what must cross the network before which deadline?

**You need:** Chapter 14 (Gasper I), Chapter 15 (Gasper II), Chapter 16 (The slot as a schedule), Chapter 21
(Attestations on the wire), Chapters 26-28 (hash-based signatures, proof-based aggregation, the redesigned pipeline).
**You will meet again:** Chapter 41 (Migration), Chapter 42 (The decision catalogue), Chapter 43 (Open problems).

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

Now replace the signature. In the consensus-specification drafts a validator signature is 1,556 bytes
(`XMSS_SIGNATURE_SIZE`, since 7 December 2026; Chapter 26 explains where the bytes come from). The November drafts,
which this chapter was first written from, had 2,404 bytes; a measurement or a simulation made with that size keeps
its numbers below, and we say so. Nor is 1,556 final: the leanVM README calls the parameters "not the definitive
parameter set", and the breakout call of 4 December asked for final parameters within about a week.

Signatures can no longer be added. They are compressed by a prover, which produces a proof that it has seen valid
signatures from a list of validators (Chapter 27). Producing a proof for a committee takes from a fraction of a second
to several seconds, depending on the proving software and the machine. A proof is a few hundred kilobytes.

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

That sentence contains the whole idea of PQ-DC. To understand the draft, we first describe decoupled consensus itself.
We give the values of its current text: EIP-8453 as written in the `pq` branch of the consensus specifications
(commit `67c1688`, 7 December 2026). Where the first texts used other values, we say so. These are the BLS branch
`decoupled-consensus` and the first post-quantum port, the branch `pq-dc` of 17 November 2026.

## 31.3 Decoupled consensus (EIP-8453)

**Decoupled consensus (DC)** is the design of EIP-8453, a draft EIP opened on 21 October 2026 by Francesco D'Amato,
Roberto Saltini, Yann Vonlanthen, Mikhail Kalinin and Ben Edgington. Its design rationale was published in March 2026
in D'Amato's post "Unblocking faster finality with decoupled consensus", and it was reworked at a workshop on fast
finality in Cambridge in October 2026. It splits the single attestation of Gasper into two kinds of votes, sent by
different groups at different speeds. Figure 31.1 shows the two pipelines.

Figure 31.1 - The two pipelines of decoupled consensus

```mermaid
flowchart LR
    subgraph AC["AVAILABLE CHAIN, every slot (12 s)"]
        direction TB
        a1["<b>Goldilocks</b><br/>head votes: about<br/>512 tickets per slot"]
        a2["message: head vote<br/>topic: head_vote<br/>(global)"]
        a3["decides: the head, now<br/>deadline: 25 % of<br/>the slot"]
        a4["<b>CRITICAL PATH</b>"]:::shown
        a1 ~~~ a2 ~~~ a3 ~~~ a4
    end
    subgraph FG["FINALITY GADGET, every round (8 slots = 96 s)"]
        direction TB
        f1["every validator votes<br/>once per round"]
        f2["the committees of a<br/>round are spread over<br/>its 8 slots"]
        f3["message: attestation<br/>with target, timeout,<br/>finality"]
        f4["decides: what is final"]
        f5["<b>NOT ON THE<br/>CRITICAL PATH</b>"]
        f1 ~~~ f2 ~~~ f3 ~~~ f4 ~~~ f5
    end
    AC -- "reads<br/>two blocks" --> FG
    classDef shown stroke-width:4px
```

The left frame runs in every slot and is on the critical path (the box with the thick border); the right frame runs
once per round and is not. The arrow says that the finality gadget reads two blocks from the available chain (Section 31.3.2 says
which ones).

### 31.3.1 The available chain: Goldilocks

In each slot a small, random part of the validator set votes for the head of the chain. We call it the **head vote
committee**. The first texts sampled it publicly: 1,024 seats per slot (`HEAD_VOTE_COMMITTEE_SIZE = 2**10`), drawn
in proportion to effective balance, in the BLS branch and in `pq-dc`. The text of the EIP said "approximately 512".
The `pq` branch has used a private lottery since 29 November 2026. In every slot each validator draws
**tickets**: balance-proportional shares, drawn from two frozen snapshots of the balances
(`HEAD_VOTE_COMMITTEE_SIZE = 2**9`, so 512 tickets are expected). The draw uses the validator's secret for that slot
from the same Merkle tree that serves the RANDAO reveal (Section 31.4.2). Nobody else knows the result in advance.
A validator that wins at least one ticket casts one vote, weighted by its tickets. The specification warns: "The
committee size is an expectation, not a bound." The snapshots change slowly: when a block of the current
**dynasty** is finalized, a new dynasty starts and one seat index (`HEAD_VOTE_SEATS_PER_DYNASTY = 1`) moves to the
newer snapshot.

A voter publishes a `HeadVoteMessage` on one global gossip topic, `head_vote`. The message contains the validator's
index, the vote data and a signature. The vote data are the slot, the root of the block voted for, and the status
of that block's payload. New in the `pq` branch is a fourth field, `proof`: the opening of the validator's secret
for the slot, a `VRFProof` of 1,024 bytes. With it every node can check that the voter really won tickets.

The fork choice uses two of the tools from Section 31.2. Votes expire: only the head votes of the previous slot
count. Views are merged: a block declares the votes of the previous slot that its proposer holds, one 41-byte
`HeadVoteDeclaration` per vote, with one support bit each (`head_vote_declarations`, `head_vote_support_bits`).
The first texts used up to 8 `HeadVote` entries with bitlists for this. This is the protocol called Goldfish.

Goldfish alone has a known weakness. Suppose the network is slow for a few seconds and the honest head votes of one
slot arrive late. Old votes do not count, new votes are missing, and for one slot the fork choice has, in D'Amato's
words, become "devoid of honest contributions". An attacker with a few votes could then turn the chain to a
different branch, even far back.

The repair adopted in Cambridge is the **lock**. In the `pq` branch a block becomes *fast-locked* when timely head votes
with at least 327 tickets support it (`HEAD_VOTE_FAST_LOCK_THRESHOLD`) and those voters did not vote twice. A *slow
lock* forms on a block that is a common ancestor of the confirmations of 32 consecutive slots (`SLOW_LOCK_WINDOW =
2**5`). A single confirmation needs only a strict majority of the tickets that actually voted, so slow locks still form
when participation is low. The fork choice starts from the latest lock that is still alive and applies the previous
slot's votes only from there. Fast and slow locks are kept separately, each with its own last slot. A slow lock lives at
most 32 slots. A fast lock lives at least 2 slots, and a new one extends the latest live fast lock by 2 slots
(`FAST_LOCK_EXTENSION`), up to the same limit. If opposing votes reach 277 tickets (`HEAD_VOTE_UNLOCK_THRESHOLD`), the
lock moves back to an ancestor that has less opposition; a voter that voted twice counts as opposition to every block.
Goldfish with locks is called **Goldilocks**. The workshop slides state the effect in one line: "Stabilization moves
from the round layer to the committee layer. The round layer keeps only one job: finality."

The thresholds are absolute numbers of tickets, sized for 512 expected tickets: 327 is about 64 % of them, 277
about 54 %. The specification explains: "The fast-lock threshold is sized against the upper tail of the total
ticket count to make disjoint fast quorums unlikely." It also states the price: "Under a Poisson model, two thirds
of stake voting reaches the mainnet fast-lock threshold in about 79% of slots." The first texts had other rules:
"at least half of all committee seats" for both tests, `SLOW_LOCK_WINDOW = 4`, and one lock that lived about
4 slots. The BLS branch rewrote its lock storage on 30 November (commit `d36376e`) but kept 4 slots and the
half-of-seats tests.

The timing inside the slot is given in fractions of the slot, as in the Gloas fork (Chapter 16). Head votes are due
at 25 % (`HEAD_VOTE_DUE_BPS = 2500`), which is 3 seconds in a 12-second slot. The cutoff for support and confirmation
is at 50 %, and views freeze at 75 %.

> **Design decision: a public head-vote committee or a private ticket lottery**
>
> - **The question.** How are the few validators chosen that vote on the head in a slot, and who may know them in
>   advance? Decided for the post-quantum text in the `pq` branch on 29 November 2026 (commit `241e84f`).
> - **The options.** (a) A public committee, sampled by balance from the state: 1,024 seats per slot (the BLS
>   branch and `pq-dc`). (b) A private lottery: each validator draws tickets with its secret for the slot and proves
>   the win with an opening of its VRF tree (the `pq` branch, 512 expected tickets). (c) Every validator, as in Gasper
>   (the coupled design of the box below).
> - **The choice and the reason.** (b). The commit gives no reason, and the specification explains only its numbers:
>   the fast-lock threshold is "sized against the upper tail of the total ticket count", and the lock thresholds use
>   "a 10× seed-grinding buffer". The November version of this chapter listed as open whether members should be
>   chosen by a verifiable random function; the `pq` branch answers yes. Our reading of the benefit: nobody learns who
>   votes in a slot
>   before the votes appear, so an attacker cannot aim a denial of service at the voters.
> - **If we had chosen differently.** With (a) the voters can be computed from the state before the slot, and an
>   attacker who silences enough of them blocks fast locks. But (a) needs no proof in each vote. With 1,556-byte
>   signatures a vote would be 8 + 41 + 1,556 = 1,605 bytes. So 1,024 votes would be about 1.64 MB per slot, and
>   512 public seats about 0.82 MB. In (b) the proof is 1,024 of the 2,629 bytes of a vote (39 %), and a block
>   carries a 1,032-byte credential for each voter it pays (Section 31.5.2). The number of tickets is random, so
>   the thresholds are absolute numbers with a margin, and two thirds of stake reach the fast-lock threshold in only
>   about 79 % of slots (the specification's estimate under a Poisson model). Option (c) would put Gasper's
>   24,600 votes per slot back on the critical path.
> - **Status.** Specified in the `pq` branch (EIP-8453 in `specs/_features/eip8453/`, commit `67c1688`, 7 December
>   2026). The BLS branch `decoupled-consensus` keeps (a).

### 31.3.2 The finality gadget

The finality gadget (FG) runs more slowly and uses everybody. Time is cut into **rounds** of 8 slots
(`SLOTS_PER_ROUND`), 96 seconds. Every validator sends one FG attestation per round. For this the validator set is
split into 2,048 committees per round (`ATTESTATION_COMMITTEES_PER_ROUND`), and 256 of them are assigned to each slot
of the round. So in each slot one eighth of all validators send a finality vote, instead of one thirty-second in
Gasper. In the `pq` branch the committee is fixed: a validator sits in committee `validator_index % 2048`, and a
committee's slot moves by at most one slot from round to round.

An FG attestation no longer names a slot, a head block or a source checkpoint. It contains three fields:

- `target` - a checkpoint at the current **height** of the gadget. Heights are the gadget's own counter of
  progress; the block that opens a height is the candidate to be justified.
- `timeout` - a flag that says "I have waited long enough at this height; let us move on without justifying".
- `finality` - a checkpoint that this validator has seen justified and now confirms as final.

Blocks include these attestations, and the state transition applies three rules when it processes them:

1. If validators with two thirds of the total weight voted for the same target at height *h*, that target is
   **justified** and the height advances. In the `pq` branch, "A target quorum justifies only if the previous
   height is not justified or is already finalized."
2. If target votes and timeouts together reach two thirds, the height advances without a justification. This is
   allowed only 8 slots (`TIMEOUT_DELAY_SLOTS`) after the target, so that a slow but honest network is not skipped.
3. If two thirds confirm a justified checkpoint with their `finality` field, it is **finalised**. Up to 2
   justifications can wait for finalisation at the same time (`PENDING_FINALITY_WINDOW`; 4 in the first texts).

These transitions happen as soon as the attestations are in a block. In the words of the EIP, they "do not wait for
epoch boundaries". A reader who knows classical BFT protocols will recognise the pattern: vote, time out, move to
the next attempt. The difference is that it runs behind an available chain. The gadget reads two blocks from that
chain when an attestation is due: a source for the validator's vote and a head that extends it. The source is the
deepest live fast lock whose votes are at most 2 slots old. If there is none, the source is an ancestor of the
highest lock received at least 1,024 slots earlier (`DEEP_FG_SOURCE_SLOTS`, a value the specification calls
"experimental"). The first texts took the deepest fast-locked block and, without one, did not attest.

The safety rules are again two slashing conditions (Chapter 15 explained those of Casper FFG). A validator must not
vote for two different targets at the same height. And after it has signed a finality confirmation for a height, it
must not sign a timeout or another target for that height. The EIP text leaves the exact slashing penalties "still
to be specified". Inactivity lowers a validator's weight in the quorums, with the square of its inactivity score,
and a validator whose weight reaches zero is exited and keeps its stake.

Rewards changed most. The first texts said: "There are no penalties", and rewards for head votes were not specified.
Since 30 November 2026 (commit `4619847`, Mikhail Kalinin) the `pq` branch pays for three duties. The weights are
sixty-fourths of a validator's base reward. A correct head vote of the previous slot earns 4 (`HEAD_VOTE_WEIGHT`). A
prompt finality vote earns 24 for the attester (`FG_ATTESTER_WEIGHT`) and 3 for the proposer who includes it
(`FG_PROPOSER_WEIGHT`). The payment falls with each slot of delay and reaches zero after 16 slots (`FG_REWARD_WINDOW`).
And there are penalties now: "At the end of the first inclusion slot, the attester and the proposer assigned to that
slot each pay a fixed penalty per duty. A prompt target vote or finality pair pays each party twice its penalty, so a
missed duty costs as much as a prompt one earns." Builder payments settle when 256 distinct head voters have been
credited (`HEAD_VOTE_PAYMENT_TARGET`).

### 31.3.3 What decoupling buys

The EIP states its goal carefully: "The initial target is at least a fourfold reduction in time to finality." The
arithmetic is simple. A round of 8 slots replaces an epoch of 32 slots as the voting period of the gadget. One round
is 96 seconds, and justification followed by finalisation needs about two rounds: about 3.2 minutes instead of 12.8.
The Cambridge slides say "under 4 minutes" and call this "a highly conservative speed up".

For this book the important gain is in the network. Look again at the three numbers of Section 31.1.

- The critical path, where a late message changes the head of the chain, now carries at most about 512 votes per
  slot (1,024 in the first texts) instead of about 24,600. They travel on one global topic and need no aggregation
  before they are used.
- The finality votes are four times more numerous per slot than today (one eighth of the validators instead of one
  thirty-second). But no decision about the head waits for them. As the rationale of the EIP says, they can "use
  bandwidth throughout the voting round". They can be aggregated in several steps, by whoever has the hardware.

This is the first half of the trade. The second half is the cost: a lottery of 512 expected tickets is a sample,
and a sample can be unlucky or attacked.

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
>   parameter. If the sample is public, its members are known shortly before they vote, so they can be attacked
>   with denial of service. A private lottery avoids this, at the price of a proof in every vote (Section 31.3.1). Head
>   votes of one slot must arrive in that slot or they are lost, because votes expire. And almost every part of a
>   client changes: fork choice, state transition, slashing detection, rewards.
> - **Status.** (a): mainnet since December 2020. (c): specified as a draft (EIP-8453, 21 October 2026), with
>   specification branches, a prototype in the Prysm client and a formal verification effort in progress. Since
>   29 November 2026 it is also written in the `pq` branch, as a fork on top of the post-quantum fork (Section 31.5).
>   The strawmap of 2 November 2026 places it in the fork I*, in 2028. In December 2026 developers planned the
>   post-quantum switch of the consensus layer for soon after Hegotá instead, but set no date (Section 31.6).
>   Chapter 14 describes today's coupled attestation.

One more status note belongs here. The machine-made summary of the consensus-layer developers' call of 12 November
2026 (ACDC #191) records "BLS decoupled Consensus declared dead" and adds that any decoupled-consensus work "must
target PQ-DC directly". The transcript confirms it. Potuz said: "it doesn't look like we have any future in which we
ship DC first, and then we move PQ". Ben Edgington answered: "I think, BLS, decoupled Consensus is dead. And we do
need to jump straight to PQ decoupled Consensus, if we're gonna do it at all." So decoupled consensus is now
prepared only together with post-quantum signatures. No specification change records this decision, but the
texts follow it. The `pq-dc` branch of 17 November did, and since 29 November so does the `pq` branch, which writes
EIP-8453 on top of the post-quantum fork (Section 31.5).

## 31.4 PQ-Gasper: keep the protocol, replace the cryptography

**PQ-Gasper** is the informal name of the feature specification in the branch `pq` of the consensus-specifications
repository, in the folder `specs/_features/pq/`. Justin Traglia started it on 10 November 2026. This chapter was
written from its state at commit `b73c695` of 26 November 2026 and updated to commit `67c1688` of 7 December 2026.
The branch changed fast in its second week: three commits of 18 and 19 November rewrote how aggregates are
forwarded, timed and included, and Section 31.4.4 marks them. In early December it changed again: the signature
became smaller, the protocol stopped fixing which leaf signs which message (Section 31.4.2), and the payload
timeliness committee shrank. Since 4 and 5 December 2026 it is built on top of the Heze fork. Heze contains EIP-8483,
in which validators register a post-quantum public key while BLS is still trusted (Chapter 41), together with
EIP-8015 and EIP-8365. Until then the branch was built on Gloas plus a separate EIP-8483 step.

Since 3 December 2026 the branch also has an EIP: EIP-8530, "Post-Quantum Consensus Signatures" (Draft; authors
Justin Traglia, Mikhail Kalinin, Kevaundray Wedderburn and Potuz). Each change in the branch is now tagged with its
EIP. `PQ:EIP8530` marks the signatures, committees and aggregation, and `PQ:EIP8205` the preregistrations.
`PQ:EIPXXXX` marks voluntary exits as execution-layer requests, which "will get their own EIP". The EIP is prose
only; it gives no container or signature sizes, leaf ranges or timings. Its text of 3 December already disagrees
with the branch of 7 December in several places:

- **Leaves.** The EIP still says that "Most messages use a leaf derived from their slot and type" and that
  "verifiers reject any signature at a leaf that the message may not use". The branch dropped both on 4 and
  5 December (Section 31.4.2).
- **Payload timeliness committee.** The EIP does not mention its size; the branch cut it from 512 to 128 members on
  5 December (Section 31.4.4).
- **Registrations in execution requests.** The EIP says "Execution requests no longer carry EIP-8483
  registrations"; the branch keeps the two lists, unprocessed, so that the first post-quantum block can build on a
  full parent from before the fork.
- **Sizes.** The EIP's "about 1.2 MB" for sync committees is 512 × 2,404 bytes, the November signature.
- **Voluntary exits** as execution-layer requests are not covered by the EIP. It names voluntary exits only as
  messages that sign at a leaf from a reserved range.

The introduction of the draft states its purpose in one sentence: the upgrade "replaces the BLS signatures used by
validators and builders with leanXMSS" and is "meant as an emergency fork for when elliptic curve cryptography can
no longer be trusted, so it keeps only what consensus needs". Read it as a contingency plan that has been written
down in full, so that it can be measured. EIP-8530 gives the reason for keeping Gasper in its section "Why keep the
existing consensus mechanism?": "This keeps its scope narrow and allows the migration to be specified, implemented,
and tested on its own. If the existing mechanism proves unable to support post-quantum signatures, this EIP can
instead be deployed together with a new consensus mechanism."

### 31.4.1 What stays

The attestation data stay the same: head, source, target. LMD-GHOST and Casper FFG stay. Slots stay 12 seconds long,
and attestations stay due at 25 % of the slot (3 s), as in Gloas. Aggregates no longer use the Gloas deadline of
50 % (6 s); since 19 November they follow a staggered schedule of their own (Section 31.4.4). The builder payments of
Gloas, which depend on the attestations of the same slot, stay. A client team can keep most of its fork choice and
state transition code. This is the main argument for PQ-Gasper.

### 31.4.2 Signatures with a state

The new signature type is `XMSSSignature`, 1,556 bytes since 7 December 2026 (2,404 in the November draft), with a
32-byte public key. It is a **stateful** signature (Chapter 26): a key is a Merkle tree of one-time keys, each leaf
may sign only once, and a signer that uses a leaf twice gives an attacker what is needed to forge. With BLS a
validator could sign anything at any time. Now some piece of software must make sure that no leaf is used twice,
even after a restart or on two machines. Should that be the protocol, or the signer?

Since 4 and 5 December 2026 the draft answers: the signer. Each signature carries its leaf index, and in the words
of the draft, "verification accepts a signature at any leaf. An honest signer picks its leaves so that it never
reuses one." Each signing function takes the leaf as a parameter, `leaf_index`. The validator guide states the
rule: "An XMSS key MUST NOT sign two different messages at the same leaf, because that exposes the leaf and lets
others forge signatures at it." It recommends a **leaf counter** (`XMSSLeafCounter`, `get_next_xmss_leaf_index`):
take the next unused leaf, and record that it is used before the signature is released. The guide calls this "a
minimal example of leaf management". Like the slashing protection database, the record "must survive restarts and
move with the key". Chapter 26, Section 26.6, tells the full story of the leaf rule and its alternatives.

The November draft gave the opposite answer. Its design explains an argument that you will still meet, so here it
is. The protocol fixed a map from duties to leaf numbers, and verifiers rejected a signature at any other leaf:

| Leaf index | Used for | Constant |
|---|---|---|
| 0 to 32,767 | reserved | `XMSS_RESERVED_LEAVES = 2**15` |
| 32,768 + epoch | attestations | `XMSS_ATTESTATION_LEAVES = 2**29` |
| the next 2**30 leaves | builder bids | `XMSS_BUILDER_BID_LEAVES = 2**30` |
| then, for each slot, 8 leaves | slot duties | `XMSS_LEAVES_PER_SLOT = 8` |
| slot leaf, offset 0 | beacon block proposal | |
| slot leaf, offset 1 | aggregate-and-proof | |
| slot leaf, offset 2 | payload timeliness vote | |
| slot leaf, offset 3 | proposer preferences | |
| slot leaf, offset 4 | execution payload envelope | |

The rows run from the first leaf of the key to the last. The last five rows divide the 8 leaves of one slot.

> **Example.** Mainnet is at slot 15,682,720 on 18 November 2026, which is epoch 490,085. Under the November map, a
> validator's attestation in that epoch would use leaf 32,768 + 490,085 = 522,853. A block proposal in that slot
> would use leaf 32,768 + 2²⁹ + 2³⁰ + 15,682,720 × 8 + 0 = 1,736,107,264. How long does such a key last? The
> attestation range has 2²⁹ leaves; at one per epoch of 384 seconds that is about 6,500 years. The key has 2³²
> leaves in total (Chapter 26), so 2³² - 2¹⁵ - 2²⁹ - 2³⁰ = 2,684,321,792 leaves remained for slot duties. At 8 leaves
> per slot of 12 seconds this is about 128 years. With the counter, a key lasts for 2³² signed messages instead. A
> validator signs about 86,400 / 384 = 225 attestations a day, so attestations alone would use up the key in about
> 2³² / 225 / 365.25 ≈ 52,000 years. The arithmetic is ours, from the constants of the drafts.

The attestation rule of that map shows what was given up. A validator attests once per epoch, and two different
attestations with the same target epoch are already a slashable offence in Casper FFG. With one leaf per epoch, the
one-time rule of the signature and the slashing rule of the protocol forbade the same thing: honest software that
respected one respected the other. A developer named a second advantage on the breakout call of 4 December 2026.
If leaf 0 may sign only for slot 0, a leaf that leaks through double signing can forge only messages of that slot.

Two arguments won on that call. First, a fixed layout wastes leaves. A distributed validator, whose operators build one
key together by multi-party computation, pays for every leaf it generates, and its developers asked for "dense" leaves,
one per duty. Second, in words that the call's machine-made transcript gives to Potuz, "The protocol should be
completely agnostic as to how validators choose to use their leaves." Since then only the slashing rule forbids a
different vote for the same target, and a vote lost on the network can be signed again at a new leaf. This chapter needs
one more consequence: a proof no longer requires its signers to share a leaf (Section 31.4.3).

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
keys, this message. Until 4 December 2026 a statement also named one leaf index, which all its signers had to share;
now each signature carries its own leaf. The reference code of the draft simply concatenates its inputs and says that
this stands in for a recursive proof. The draft fixes the interface and leaves the performance to the proof system.

An attestation without a signature raised one more problem, fixed on 3 December 2026. Gossip had checked an
attestation against the committees of the node's head state, and the block against those of the including block's
state. When the two chains shuffled the target epoch differently, votes were credited to validators who had not
signed them. Now gossip uses the state of the block voted for, and fork choice rejects an attestation from a block
whose shuffling differs.

### 31.4.4 Fewer committees, chosen aggregators, less of everything else

The draft then reduces the load wherever it can.

**Committees and subnets: 64 become 16.** `MAX_COMMITTEES_PER_SLOT_PQ = 16` and `ATTESTATION_SUBNET_COUNT_PQ = 16`.
Each committee is four times larger than today. The reason is that every committee needs its own proof, and proofs
are the scarce resource. A block may contain at most 16 attestations (`MAX_ATTESTATIONS_PQ`). One attestation can
cover several committees of a slot, and each committee becomes one statement in the block's proof. Since
1 December 2026 a devnet that starts at the post-quantum fork may set `X_COMMITTEE_COUNTS`, a list of committee
counts that changes every 8 epochs. Its purpose is to "compare proving, aggregate traffic, validation and merging
costs across committee sizes" on one network: the specification's example runs committees of 128 to 2,048 members.
Mainnet keeps 16.

**Aggregators: sampled, exactly four.** Today a validator finds out privately whether it is an aggregator by
signing the slot number and looking at the result (Chapter 21). This cannot be kept, for the same reason as the
RANDAO: the signature is not unique, so the result could be chosen. In the draft, each committee has an
**aggregation committee** of 4 validators (`AGGREGATORS_PER_COMMITTEE`), sampled in proportion to effective balance
and stored in the beacon state. An aggregator publishes a `SignedAggregateAndProof` that covers exactly one
committee; the message may be up to about 1 MiB.

**Gossip of aggregates: the superset rule, and fewer aggregates sent.** With proofs of hundreds of kilobytes, the
network cannot afford to pass on four overlapping aggregates per committee as it does today with BLS. The draft
first tried a receiver-side rule. From 17 to 18 November, during the slot of the attestation, a node forwarded an
aggregate only if it contained more attesting balance than the best one seen for that committee and vote data. The
rule was dropped after about 19 hours (commit `98814e4`). On the breakout call of the same day, developers had
objected that an aggregate with most of the stake would stop other aggregates that held different votes (Chapter
28, Section 28.8.1). Since then the topic uses today's
superset rule at all times: a node ignores an aggregate only if one already seen contains all of its attesters.
The limit moved to the sender on 19 November (commit `4595f0f`). The four aggregators of a committee now take turns.
The aggregator at position p stops collecting votes at 40 % of the slot plus 5 % per position (4.8, 5.4, 6.0 or
6.6 s). It broadcasts 2.4 s later (7.2 to 9.0 s). Three new constants set this schedule:
`AGGREGATION_CUTOFF_BPS = 4000`, `AGGREGATE_DUE_BPS_PQ = 6000` and `AGGREGATOR_DELAY_BPS = 500`. An aggregator that
has already received an aggregate containing all of its attesters does not broadcast. So a committee sends between
one and four aggregates.

**Inclusion two slots later.** Since 18 November (commit `ec4e216`) a block includes attestations only from at least
two slots before it (`MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`). The votes of slot N enter the chain at the earliest
in block N+2, whose proposer has until 24 s to receive the aggregates and merge their proofs. The timely-head reward
now requires an inclusion delay of exactly two slots.

**Removed.** Sync committees and the light-client protocol are removed. The draft's reason: their "hundreds of
signatures per slot serve only light clients". Payload timeliness votes are still gossiped and used in the fork
choice, but they are no longer included in blocks. Since 5 December 2026 the payload timeliness committee has 128
members instead of Gloas's 512 (`PTC_SIZE_PQ`); a payload counts as timely with more than 64 of 128 votes. A vote
is 146 - 96 + 1,556 = 1,606 bytes. So the committee sends 128 × 1,606 = 205,568 bytes per slot on one global topic,
against 822,272 bytes for 512 members (our arithmetic; the commit gives no cost argument). Voluntary exits no
longer travel on consensus-layer gossip; they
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
>   hash-based signature is not unique, so a validator could search for a signature that makes it an aggregator.
>   The small number follows from the cost of proving. Since 3 December 2026 EIP-8530 adds the reason for
>   assigning them: "Self-selection cannot provide this, since with a target of four it would regularly leave a
>   committee without an aggregator. Aggregators are instead assigned through aggregation committees, which
>   guarantee four per committee."
> - **If we had chosen differently.** With (a), had it been possible, aggregators would stay unknown until they
>   publish, which protects them from targeted attacks. In (b) they are public in advance. An attacker who takes
>   4 known machines offline for about 6 seconds (from the vote deadline at 3 s to the last broadcast at 9 s)
>   silences a whole committee for that slot. With (c) and (d) the hardware
>   question is solved, since only willing and capable nodes aggregate, but the protocol then depends on a role
>   that it does not select, and it must be shown that these parties cannot delay or censor votes. For this reason
>   the post-quantum networking session at the Cambridge workshop asked whether a further committee is needed that
>   attests that the aggregate proof was published in time for the next proposer.
>   Option (b) with balance-weighted sampling also means that the largest operators aggregate most often. They can
>   afford the hardware, but small validators will sometimes be selected too and must be able to prove in time.
> - **Status.** Specified in the `pq` branch (not merged, not reviewed) and in EIP-8530 (Draft, 3 December 2026).
>   The `pq-dc` branch of 17 November left aggregator selection open. EIP-8453 in the `pq` branch keeps
>   aggregation committees of 4 for finality votes, and its text still says "*TODO*: Specify aggregator selection
>   for head votes." EIP-8292 is a draft. The breakout call of 24 November 2026 discussed a separate aggregator role
>   and postponed it.

> **Design decision: remove sync committees in the post-quantum fork**
>
> - **The question.** Should the light-client protocol of Altair, in which 512 validators sign every block header,
>   survive the change of signatures?
> - **The options.** (a) Keep it with hash-based signatures and a proof per slot. (b) Remove it and design a
>   replacement later.
> - **The choice and the reason.** Both drafts remove it. With BLS the 512 signatures cost 160 bytes in each block
>   (a 64-byte bitfield and one 96-byte aggregate signature).
>   With hash-based signatures they would be a second aggregation pipeline in every slot, for a service that
>   consensus itself does not need. EIP-8530 (3 December 2026) puts it the same way: the signatures "would add
>   about 1.2 MB to each block, or require a second STARK proof competing with attestations for prover capacity,
>   solely to serve light clients. Light clients can instead rely on an alternative such as EIP-8025 optional
>   proofs."
> - **If we had chosen differently.** Keeping it would add 512 × 1,556 = 796,672 bytes, about 0.8 MB, of
>   signatures per slot, and one more proof to produce and carry. (The EIP's 1.2 MB is 512 × 2,404 bytes, the
>   November size.) Removing it has a real price: until a replacement exists, there is no
>   trust-minimised light client for the consensus layer, and bridges and wallets that rely on sync committees stop
>   working.
> - **Status.** Removed in the `pq` branch (EIP-8530) and in the `pq-dc` branch. Since 3 December 2026 the `pq`
>   branch also removes the `syncnets` field from `MetaData` and from the node record, with a new `GetMetaData`
>   version 4. No replacement light client is specified.

### 31.4.5 The load of PQ-Gasper, step by step

We now compute the three numbers of Section 31.1 for PQ-Gasper. The inputs are the constants of the draft and
today's validator count. The arithmetic is ours; the draft does not state it.

**Step 1: the burst.** One unaggregated attestation is 16 bytes of indices, 128 bytes of vote data and a 1,556-byte
signature: 1,700 bytes (2,548 bytes with the November signature). There are about 24,600 per slot.

```text
network:     24,600 × 1,700 B  ≈ 41.8 MB per slot     (today with BLS: 5.9 MB)
per subnet:  24,600 / 16       ≈ 1,540 attestations
             1,540 × 1,700 B   ≈ 2.6 MB per slot      (today: 92 kB)
deadline:    3 s into the slot
```

With the November size the same lines gave 62.7 MB and 3.9 MB. With one million validators, the number that many
design documents assume, a committee has about 1,950 members and a subnet carries about 3.3 MB per slot.

What does 2.6 MB mean for the home node? In a gossip mesh a node receives each message from one peer and passes it
on to several others; Chapter 19 showed that a node typically uploads a few copies of every message. Assume four,
the low end of Table 19.3 for small messages. The corrected model gives up to 7-8, and simulations of 2.4 kB votes
measured 4.2-5.5 copies per message (Chapter 36), so these figures are lower bounds.
Then Bob's node uploads about 10.5 MB in every slot for each subnet that it relays. Averaged over the slot this is
7.0 Mbit/s per subnet, a third of his line. A beacon node today subscribes to two long-lived subnets
(`SUBNETS_PER_NODE = 2`, Chapter 21). If the draft keeps this rule, Bob relays two of the 16 subnets: about 21 MB
per slot, 14 Mbit/s on average, 70 % of his whole upload. And the messages do not arrive evenly.
Validators attest when they have seen the block, so most of the 2.6 MB of a subnet appears within a second or two
before the deadline. To forward 10.5 MB in two seconds Bob would need about 42 Mbit/s of upload for one subnet, and
about 84 Mbit/s for two. He has 20. A simulation of one such subnet on gossipsub agrees (Chapter 36); it was run
with 2,404-byte signatures. In the worst slot only 23 % of the home nodes on 50/15 Mbit/s lines and 53 % of those
on 50/25 lines held every signature in time. To pass, a home node needed about 100 Mbit/s down and 75-100 Mbit/s up
on an almost loss-free line. Smaller signatures reduce these bytes by a third; they do not change the verdict of
the arithmetic above.

**Step 2: the compression time.** There are 16 committees with 4 aggregators each, so up to 64 proofs are produced
per slot. An aggregator collects the signatures of its committee, about 1,540, until its cut-off (4.8 to 6.6 s). It
then has exactly 2.4 seconds to prove them before its broadcast time. In the first version of the draft all four
aggregators had to collect, prove and publish between the 3-second and the 6-second mark. Two published
measurements bracket the proving time. EIP-8292 (June 2026) reports 2.6 seconds on 16 cores, 3.7 seconds on 8 cores
and 11.0 seconds on 2 cores to prove 1,000 signatures. The benchmark tables of the proving software (leanVM) from
17 November 2026, after it changed its internals, report 0.24 to about 1.1 seconds for 1,400 signatures with all
cores of the machine in use, and up to about 2 seconds when it is limited to 4 threads (Chapter 27 discusses both
sets and why they differ). One week later, at commit `be190e90a` (24 November 2026), the tables give 0.70 to 1.27 s
on the four machines then listed; the 32-core server of the earlier table is no longer among them. Scaled to a
committee of about 1,540, the June numbers give about 4 seconds even on 16 cores, so in June this step did not fit.
The November numbers give about 0.8 to 1.4 s, which fits the 2.4-second window on all four benchmark machines.
All of these were measured with the two-layer signature of November. The one-tree leanXMSS of 5 December needs 100
hash permutations per verification instead of 186. leanVM's benchmark page of 5 December gives 0.48 to 0.79 s for
1,300 signatures with 8 threads on four machines (Chapter 27). Scaled by 1,540 / 1,300, that is about 0.57 to
0.94 s for one committee (our estimate).

**Step 3: the result.** Up to 64 proofs go on the global aggregate topic. The first call of the working group on the
post-quantum consensus layer, on 17 November 2026, assumed about 100 KiB per proof, estimated the total at about 6.25
MiB per slot, and recorded it as the main open bandwidth problem. The 100 KiB per proof is the call's own assumption
(its notes, forkcast `pqcl/2026-11-17_001`). The leanVM benchmarks of the same day measure 209 KiB for a proof of 1,400
signatures, about one committee (Chapter 27). With that size 64 proofs are about 64 × 209 KiB ≈ 13 MiB per slot, twice
the call's estimate; with the 204 KiB of 24 November they are 12.75 MiB. The one-tree signature does not change this:
leanVM's README of 7 December gives 204.4 KiB for a proof of 1,300 signatures. For one day the draft tried to cut this
down with an "only the best" forwarding rule. Since 19 November it relies on the aggregators instead: they take turns,
and one that has nothing to add stays silent. A committee that received all its votes on time then sends one proof, not
four. Then the proposer of slot N+2, no longer the next block, merges one proof per committee into the block's single
proof. Potuz, a developer of the Prysm client, writes in his post of 9 November 2026 that "The final STARK recursion can
take between 2 and 3 seconds", and that "the CL block will take at least 300KB just for the attestation STARK". The call
of 17 November estimated 2 to 2.5 seconds for this 16-to-1 merge. The leanVM tables of the same day report 0.37 to 1.33
seconds with all cores in use, those of 24 November 0.65 to 1.27 seconds. With the two-slot inclusion delay the proposer
has 15 to 16.8 seconds between the broadcasts and its block, so the merge is no longer the tight step. Today's beacon
block is mostly its execution payload, which averaged about 79 KiB compressed in October 2026 (Chapter 1); Potuz speaks
of "150KB blocks" for today.

Put the three steps on the time line. Since 18 November it spans more than one slot:

Figure 31.2 - PQ-Gasper in 12-second slots (sizes for 786,795 validators and 1,556-byte signatures; branch pq at
67c1688, 7 December 2026; the times have not changed since 19 November)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 3second
    section Slots
    slot N                                 :0, 12000
    slot N+1                               :12000, 24000
    section Block N
    block N starts to spread               :milestone, 0, 0
    section Votes
    votes due, 41.8 MB on 16 subnets       :crit, milestone, 3000, 3000
    section Aggregators
    cut off in turn                        :4800, 6600
    prove, 2.4 s each                      :4800, 9000
    up to 64 proofs sent                   :7200, 9000
    section Slot N+1
    fork choice counts the votes of slot N :12000, 15000
    section Slot N+2
    block N+2 includes slot N              :milestone, 24000, 24000
```

The votes of slot N are 2.6 MB on each of the 16 subnets. The aggregators cut off between 4.8 and 6.6 s and send
between 7.2 and 9.0 s: up to 64 proofs, up to 13 MiB on one topic. Each aggregator proves for 2.4 s between its
cut-off and its broadcast, so the proving bar covers all four positions, from 4.8 to 9.0 s. The bar in slot N+1
runs from its start (12 s) to the votes of its attesters (15 s), the time in which the fork choice of slot N+1 counts
the votes of slot N. Block N+2, at 24 s, carries one merged proof for slot N (at least 300 kB; limit 1 MiB).

Nothing in this picture is impossible in principle. But every stage is close to its limit at the same time, and
the limits are those of home connections and ordinary machines. The inclusion delay relieved the proposer. The
tight step is now the fork choice: it needs the aggregates of slot N by the start of slot N+1 (12 s), and before
the attesters of N+1 vote (15 s). This is why the question "is PQ-Gasper viable?" is answered by measurement, not by
reading the specification. The first answer of this kind is a simulation of one subnet, not yet a measurement on
a real network (Chapter 36). On
today's gossipsub, home nodes cannot carry the 1,600 votes per subnet of 800,000 validators. Every class of node
passes up to about 300. Those runs used 2,404-byte signatures.

## 31.5 PQ-DC: move the large broadcast off the critical path

**PQ-DC** is decoupled consensus (EIP-8453) with the post-quantum cryptography of PQ-Gasper. It has had two homes.
The first was the branch `pq-dc`, in the same folder as PQ-Gasper. It consists of one large commit by
terence, a developer of the Prysm client, dated 17 November 2026 and titled "Replace PQ-Gasper with decoupled
consensus in the PQ specs". The commit message is the shortest summary of the debate:

> Port EIP-8453 from the `decoupled-consensus` branch into the PQ feature, so the PQ upgrade uses the finality
> gadget and head votes in place of the combined LMD-GHOST and Casper FFG attestation. The aggregation load of
> PQ-Gasper looks infeasible within a slot.

The `pq-dc` branch has not changed since. On 29 November 2026 Mikhail Kalinin added EIP-8453 to the `pq` branch
itself (commit `241e84f`, "Add EIP-8453 decoupled consensus on top of PQ"), in the folder
`specs/_features/eip8453/`. There it no longer replaces PQ-Gasper. It is a separate fork after it: "EIP8453
activates decoupled consensus on a PQ chain. Validators and builders retain their PQ registrations, keys, balances
and pending execution requests." The fork has its own version (`EIP8453_FORK_VERSION = 0xe1000000`) and its own
upgrade function, `upgrade_to_eip8453(pre: pq.BeaconState)`; no epoch is set. The order of forks in the branch is
now Gloas, Heze (with EIP-8483), PQ, EIP-8453. The text does not say whether PQ and EIP-8453 could activate at the
same epoch. So the two drafts of November are now one draft in two steps. In this chapter, PQ-DC means the
`eip8453` folder of the `pq` branch at commit `67c1688` (7 December 2026); `pq-dc` is its version of 17 November.

### 31.5.1 What it takes from each parent

From PQ-Gasper it keeps everything about the cryptography. That means the 1,556-byte signatures (2,404 bytes in
`pq-dc`), the leaf rule of Section 31.4.2 and the commitment-based randomness. It also means the single proof per block,
the removal of sync committees, key registration and the exit of unregistered validators. Since it is a fork on top of
PQ, it inherits these by construction.

From EIP-8453 it takes the whole protocol of Section 31.3: the head votes, rounds of 8 slots, 2,048 attestation
committees per round, heights, pending finalities, locks. Beacon committees are removed, and the legacy
attester-slashing operation of the BLS branch (for Casper FFG votes made before the fork) is left out. Aggregation
committees of 4 stay, now to
aggregate finality votes; `pq-dc` had removed them.

Three details show how the two parents were joined.

*The leaf for finality votes.* A validator now attests once per round, not once per epoch. The attestation carries
an unsigned field `round`. In `pq-dc` the leaf was 32,768 + round, because, in the words of its commit message, "a
validator attests once per round and each attestation needs its own XMSS leaf". Since 5 December 2026 (commit
`60f3e77`) this rule is gone, as in PQ-Gasper: the signer chooses the leaf. The commit "also drops the round
tracking from its finality signing record since leaves no longer depend on the round". The field `round` remains.

*The leaf for head votes.* In `pq-dc`, head votes were signed with a new per-slot leaf, offset 5 in the block of 8
leaves that every slot had. That rule is gone too.

*The proof in the block.* The block's single proof covers "attestation statements followed by head vote
statements". The declarations of Section 31.3.1 add no statements: "Fork choice accepts a declaration only if it
holds the signed vote." For rewards and builder payments the block also includes head votes. They carry one
`HeadVoteCredential` per distinct voter, up to 1,024 per block: the validator index and the voter's `VRFProof`,
1,032 bytes.

On the network, the topics `beacon_attestation_{subnet_id}` and `beacon_aggregate_and_proof` are deprecated. Two
topics replace them. The first is the global topic `head_vote`. A node forwards a head vote of the current or the
previous slot, at most "two distinct valid vote data values per validator and slot, so one equivocation can
propagate". It rejects a vote with an invalid opening of the secret, ignores a vote that wins no ticket in its
view, and rejects a bad signature. (In `pq-dc` a node ignored any vote not for the current slot and rejected
senders outside the committee.) The second is `attestation_{subnet_id}` on 16 subnets: one attestation per round
and validator, whose `round` must match the slot of its committee. The handshake message `Status` reports the
finalised slot instead of the finalised epoch.

The `pq-dc` commit message ended with an honest list: "The proof of head vote signatures, the aggregation of
attestations over multiple slots and aggregator selection are left as TODOs. The tests are not yet updated." The
`pq` text of 7 December still has three TODOs in its introduction: "Specify how the signatures of head votes are
proven", "Specify how `AttestationProof` fits attestations aggregated over multiple slots", and "Specify aggregator
selection for head votes". The topics for aggregated head votes and aggregated attestations still exist only as
placeholders.

> **Design decision: decoupled consensus inside the post-quantum fork, or as a fork after it**
>
> - **The question.** When decoupled consensus is written with post-quantum signatures, is it one fork with them, or
>   a step after them? Answered in the repository on 29 November 2026 (commit `241e84f`) and in the fork order of
>   4 and 5 December (commits `2f2bf71`, `02c6914`).
> - **The options.** (a) One fork that changes signatures and protocol together (`pq-dc`, 17 November:
>   `upgrade_to_pq`, fork version `0xe0000000`). (b) PQ-Gasper first and decoupled consensus as a separate later
>   fork (`pq` since 29 November: `upgrade_to_eip8453(pre: pq.BeaconState)`, `0xe1000000`). (c) Decoupled consensus
>   with BLS first.
> - **The choice and the reason.** (b), in the repository. The commits give no reason. EIP-8530 gives the argument
>   for leaving the consensus protocol unchanged in the signature fork: "This keeps its scope narrow and allows the
>   migration to be
>   specified, implemented, and tested on its own." Its next sentence keeps (a) possible: the EIP "can instead be
>   deployed together with a new consensus mechanism". Option (c) was rejected at ACDC #191 (Section 31.3.3).
> - **If we had chosen differently.** With (a), the first post-quantum fork would wait for the least mature parts of
>   decoupled consensus: the proof of head votes, multi-slot aggregation and the aggregate topics, all still TODO
>   on 7 December. In return clients would build only one new protocol. With (b) they first build the PQ-Gasper
>   pipeline of Section 31.4.4 and then replace much of it (our reading). With (c) the network would first carry
>   BLS head votes, and the signatures would have to change a second time.
> - **Status.** Specified as the structure of the `pq` branch (`specs/_features/pq/` and `specs/_features/eip8453/`,
>   commit `67c1688`). No fork has a date. Whether both forks may activate at the same epoch is not stated.

### 31.5.2 The load of PQ-DC, step by step

Again the arithmetic is ours, from the constants.

**The critical path: head votes.** We build a `HeadVoteMessage` from its fields in the `pq` branch:

```text
validator_index      ValidatorIndex                         8 B
data                 HeadVoteData: slot 8 + root 32
                     + payload_status 1                     41 B
signature            XMSSSignature                       1,556 B
proof                VRFProof: 32 × 32 B                 1,024 B
HeadVoteMessage                                          2,629 B
```

In `pq-dc` the message had no `proof` and a 2,404-byte signature: 8 + 41 + 2,404 = 2,453 bytes. A validator that
wins several tickets still sends one message, so 512 expected tickets give at most about 512 messages.

```text
head votes:  512 × 2,629 B ≈ 1.35 MB per slot, one global topic, due at 3 s
             (pq-dc, 17 November: 1,024 × 2,453 B ≈ 2.5 MB)
compare:     PQ-Gasper puts 41.8 MB before the same deadline
```

The critical path is about 31 times lighter than in PQ-Gasper (41.8 / 1.35). It needs no proof before the votes
can be used: a node checks each signature and each opening by itself and counts the vote. The opening costs bytes:
without it, 512 votes would be 512 × 1,605 B ≈ 0.82 MB. If the expected number of tickets were 256, the load would
be about 0.67 MB.

It is still not small. The topic is global, so every node carries all of it. With the same assumption of four
uploaded copies, Bob's node uploads about 5.4 MB of head votes per slot, 3.6 Mbit/s on average, again concentrated
before the deadline. For comparison, 1.35 MB is about sixteen times today's average compressed execution block of
about 80 KiB. The block adds its own copy of the openings: one credential of 1,032 bytes per distinct voter, about
512 × 1,032 B ≈ 0.53 MB per block. Whether head votes must be proven or can stay as a list of signatures in the
block is still one of the TODOs.

**Off the critical path: finality votes.** One eighth of the validators vote in each slot. An FG
`SingleAttestation` in the `pq` branch:

```text
committee_index      CommitteeIndex                         8 B
attester_index       ValidatorIndex                         8 B
data                 AttestationData: target 40
                     + timeout 1 + finality 40              81 B
signature            XMSSSignature                       1,556 B
round                Round                                  8 B
SingleAttestation                                        1,661 B
```

A target and a finality checkpoint are each a height of 8 bytes and a root of 32. With the 2,404-byte signature of
`pq-dc` the sum was 2,509 bytes.

```text
finality votes:  786,795 / 8 ≈ 98,300 per slot
                 98,300 × 1,661 B ≈ 163 MB per slot
per subnet (16): 6,150 × 1,661 B ≈ 10.2 MB per slot, about 6.8 Mbit/s
                 without pause
(pq-dc sizes:    98,300 × 2,509 B ≈ 247 MB; 15.4 MB per subnet)
```

This is four times the votes of PQ-Gasper and about 3.9 times its bytes (163 / 41.8). With one million
validators it is 125,000 votes per slot. The networking session in Cambridge assumed 131,072 (2¹⁷) validators
voting in every slot, which matches about 1.05 million validators.

**The networking strawman uses other values.** The specification has rounds of 8 slots and 16 subnets. On
3 December 2026 Yann Vonlanthen, one of the EIP's authors, sent a write-up for a first networking design of PQ-DC.
In it and in his answers of the same day he decided some values for that design: "we're fine with 32-slot
rounds, especially for the regular path", 64 vote subnets (256 as a future option) and 4 subnets for intermediate
aggregators. Five AI agents turned the
write-up into a "strawman" (dc-networking `overview.md` and `research/strawman/`, 4 December). Its documents say
that they were written by agents and that he has not reviewed them. Everything else in it is the agents' proposal,
such as inclusion three slots after the vote instead of one. None of it is in a specification branch. Here are the
two sets of numbers side by side, ours for the specification and the strawman's own:

Table 31.3 - Finality votes in the specification and in the PQ-DC networking strawman

| | Specification (`pq`, `eip8453`) | Networking strawman (proposal, 4 December 2026) |
|---|---|---|
| Round | 8 slots (`SLOTS_PER_ROUND`) | 32 slots (decided by Vonlanthen for the design) |
| Vote subnets | 16 | 64 (decided), each node backs 2 |
| Votes per slot, 786,795 validators | about 98,300 | about 24,600 |
| Votes per slot, 1,000,000 validators | 125,000 | 31,250 |
| Votes a node carries per slot on 2 subnets, 1,000,000 validators | 15,625 (`SUBNETS_PER_NODE = 2`) | 977 |
| Bytes a node carries per slot, at 1,661 B | 15,625 × 1,661 B ≈ 26.0 MB | 977 × 1,661 B ≈ 1.6 MB (strawman: 2.45 MB at 2,509 B) |
| Time to finality | about 3-4 min | 774 s at 95 % participation, 1,047 s near 2/3 (agents' estimate) |

At 32-slot rounds a validator votes for finality as often as in Gasper today, once every 32 slots. Near two thirds
participation the agents' estimate is even slower than the 954 s that they give for Gasper. The strawman therefore
adds a fast path outside the specification. Chapters 36 and 37 discuss its broadcast layer.

Here the two designs must be compared with care. PQ-DC does not send fewer bytes. It sends *more* bytes, and takes
the deadline away from most of them. Its claim is that bytes without a deadline are cheap and bytes with a
3-second deadline are expensive. Without a deadline, finality votes can be collected by nodes with good
connections, aggregated in several steps and over several slots, and included in a block whenever a proof is ready.
A validator whose vote has been counted can stay silent until the height changes. Potuz puts it this way:
"Decoupled consensus solves both compute and bandwidth by simply moving the big broadcast out of the hot path. Weak
validators do not need to include and aggregate finality attestations right away, and we can get a stable chain by
broadcasting 512 votes instead of the current 30K."

But the numbers above also show what the TODO list of the specification hides. A subnet that carries 6.8 Mbit/s
without pause is not a subnet in which home nodes can relay. The finality pipeline of PQ-DC works only if raw votes
travel a short distance to an aggregator and proofs travel the rest of the way. Who those aggregators are, how
votes of different slots are combined, and how the network carries them: these are not details to be filled in
later. They are the design. Since 4 December one obstacle is smaller. Until then all signers of one proof
statement had to use the same leaf, so the natural unit of aggregation was the round; now a statement names only
keys and a message. Payment is now specified (Section 31.3.2), and the strawman is the first written proposal for
the rest.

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
DC, as it will unlock further improvements and stabilization." No data from that exploration is public. A separate
simulation study of one PQ-Gasper subnet on gossipsub, posted as a draft on 24 November, is the first public answer
to his question (Chapter 36). His position has a clear exit condition: "if Gasper cannot handle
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
cannot be met, is to "move directly to Decoupled Consensus". The breakout calls of the following week (18, 20 and
24 November) moved the draft on. The "only the best" rule was dropped, and Potuz's staggered aggregators were
adopted. A separate aggregator role was discussed and postponed. And a first small devnet of the `pq` branch,
PQ devnet-0, was reported.

**December 2026.** The first week of December changed the setting of the debate, though not its question. On
3 December EIP-8530 gave PQ-Gasper an EIP. Its rationale states the order that Potuz had argued for, signatures
first: "If the existing mechanism proves unable to support post-quantum signatures, this EIP can instead
be deployed together with a new consensus mechanism." The repository now has the same shape. PQ-DC is no longer a
rival branch but a fork that can follow PQ-Gasper, or perhaps ship with it (Section 31.5). On the breakout call of
4 December, Mikhail Kalinin weighed the signature parameters by protocol: for PQ-Gasper "shorter aggregation time
... is more critical than saving on the bandwidths ... with PQDC ... we could save on the bandwidth". The calendar
moved too. On 3 December the champions of FOCIL withdrew it as the headliner of Hegotá, citing new reports of
cryptanalysis (Chapter 25, the account of December 2026). Hegotá is being reshaped into a minimal post-quantum fork,
and its consensus-layer part would be the registration of keys (EIP-8483, in the Heze specification since
5 December). The strawmap placed the switch of the consensus layer's signatures in 2028. Developers now plan it for
soon after Hegotá (Potuz in the chat of ACDE #250, 3 December; PQ-CL breakout #7, 4 December), but no new date is
set. Nothing is decided before the calls of 10 December (ACDC #193) and 17 December (ACDE #251, the final scope of
Hegotá).

Notice that the two sides agree on more than they disagree. Both accept that decoupled consensus is the better
final design. Both accept that PQ-Gasper is less work. Both accept that the question is empirical. The disagreement
is about the order and about the risk of each order.

> **Design decision: PQ-Gasper or PQ-DC for the first post-quantum fork**
>
> - **The question.** Which consensus protocol should the first post-quantum fork of the beacon chain carry?
> - **The options.** (a) PQ-Gasper: Gasper with hash-based signatures and proofs, 16 committees, 4 sampled
>   aggregators each. (b) PQ-DC: decoupled consensus (EIP-8453) with the same cryptography. (c) First a
>   post-quantum head-vote committee alone, and finality votes later.
> - **The choice and the reason.** None yet. Both drafts were still unmerged branches at the developers' call of
>   26 November 2026 (ACDC #192). A researcher summarised there: "The PQ Consensus, either it be PQGasper or PQDC,
>   is still in the research phase." Since 29 November the `pq` branch orders them as two forks, PQ and then
>   EIP-8453. EIP-8530 (3 December) argues for changing only the signatures first. This shape favours (a)
>   followed by (b), but it decides nothing: the text does not say whether both forks could activate at once.
> - **If we choose PQ-Gasper.** Clients change least and the fork can be ready sooner, which matters if the
>   quantum threat comes early. The risk is that the load of Section 31.4.5 does not fit a 12-second slot on real
>   networks. Then the choices are to weaken the home-node constraint, to lengthen slots or epochs, or to change to
>   PQ-DC late, after much work has been spent. Slots also cannot get shorter while this design is in use.
> - **If we choose PQ-DC.** The critical path is light: about 1.35 MB per slot instead of 41.8 MB with 1,556-byte
>   signatures (2.5 MB instead of 62.7 MB in the November drafts). Finality is about four times faster, and the
>   design has room to shorten slots later. The risk is the size of the change and its immaturity. The lock rules
>   were adopted in October 2026 and rewritten in the `pq` branch at the end of November. Rewards for head votes were
>   specified only on 30 November. And the aggregation of finality votes is an open design problem with four times
>   more votes per slot than today. A fork that is late is also a security risk.
> - **What would settle it.** Four measurements, on a test network with realistic latency and bandwidth: (1) the
>   time for about 25,000 messages of 1.7 kB to cover 16 subnets, and for about 512 messages of 2.6 kB to cover a
>   global topic; (2) proving time for a committee of 1,500 to 2,000 signatures on the hardware that aggregators are
>   expected to have; (3) delivery time of the staggered proofs to every node before the fork choice of the next
>   slot, and how many of the four per committee are actually sent; (4) the time of the final merge. One
>   simulation from the Cambridge workshop gave a first data point for (1): with 1,024 nodes and messages of about
>   1.4 kB, the time until 95 % of nodes held 90 % of the messages was about 1.7 seconds. A Shadow simulation of one
>   PQ-Gasper subnet now answers (1) for one subnet (Chapter 36), with 2,404-byte signatures. It fails for home
>   nodes on the lines of EIP-7870. It passes for nodes on 1 Gbit/s and on loss-free 100/100 Mbit/s lines.
> - **Status.** Under debate. As of 7 December 2026 the switch of the consensus layer is planned for soon after
>   Hegotá, with no date; Hegotá's scope is due on 17 December 2026.

> **Design decision: shorter slots or post-quantum signatures first**
>
> - **The question.** Hegotá had a candidate proposal to shorten slots from 12 to 10 seconds (EIP-8198, "quick
>   slots"). Can it share a fork with post-quantum consensus?
> - **The options.** (a) Quick slots in Hegotá, post-quantum signatures later. (b) Post-quantum consensus in
>   Hegotá, shorter slots later. (c) Both.
> - **The choice and the reason.** On 12 November 2026 quick slots were moved from "considered" to "declined" for
>   Hegotá, at the request of the proposal's own champion. The transcript records Potuz's argument: "If we had
>   10-second slots, I'm pretty certain that Gasper and PQ would not work with 10 seconds". Every deadline in
>   Figure 31.2 is a fraction of the slot. At the time of the decision, a 10-second slot would have shrunk the
>   3 seconds for proving to 2.5. With the staggered schedule adopted a week later, it would shrink each
>   aggregator's 2.4 seconds to 2.0.
> - **If we had chosen differently.** With (a), users would get faster blocks in 2027 and a post-quantum consensus
>   layer later; the cost is exposure if a quantum computer arrives early. Option (c) is what one reply in the
>   forum thread demands: "Ethereum cannot win with 12-second slots, and it cannot win unless it's post-quantum. We
>   have to find a way to do both." Of the designs in this chapter, only decoupled consensus offers a way to do
>   that: a slot whose critical path is a small committee can be shortened without touching the finality votes.
>   This is an argument for PQ-DC that has little to do with the cryptography.
> - **Status.** Quick slots: declined for Hegotá (12 November 2026); the strawmap of 2 November places them in the
>   fork J*. Post-quantum consensus in Hegotá: Proposed in November. As of 7 December 2026 Hegotá is being reshaped
>   into a minimal post-quantum fork. Its consensus-layer part would be the registration of keys (EIP-8483). The
>   signature switch is planned for soon after it, and nothing is decided before 17 December 2026. Chapter 16 has
>   the full decision box on slot length.

## 31.7 The designs side by side

Table 31.2 puts all designs of this chapter and of Chapter 29 into one view. "Votes per slot" assumes today's
validator count for the designs that could run on mainnet.

Table 31.2 - Consensus designs compared by what they ask of the network (November 2026; post-quantum sizes with
1,556-byte signatures, 7 December 2026)

| Design | Votes per slot | Bytes on the critical path per slot | Aggregation needed before the next block | Time to finality | Status |
|---|---|---|---|---|---|
| Gasper with BLS | about 24,600 | 5.9 MB on 64 subnets, due at 4 s | additions; about 1,000 small aggregates | 12.8 min at best | Mainnet |
| Single-slot finality | all validators, 3 phases | 3 × the whole validator set | 3 rounds per slot for everybody | within the slot | Proposed 2022-2023, not pursued |
| 3SF | all validators, 1 phase | the whole validator set | 1 round per slot for everybody | 3 slots | Proposed 2024 |
| 3SF-mini (lean) | all validators (devnets: tens to hundreds) | all votes, in one 800 ms interval | proofs within an 800 ms interval | a few slots | Devnet (pq-devnet-0 to 5) |
| Decoupled consensus, BLS | 1,024 head votes + 98,300 finality votes | 1,024 small votes on one topic | none for head votes; additions for finality | about 3-4 min | Specified (draft EIP-8453, branch `decoupled-consensus`); declared dead at ACDC #191 |
| PQ-Gasper | about 24,600 | 41.8 MB on 16 subnets, due at 3 s | up to 64 proofs, staggered, 2.4 s of proving each (broadcast 7.2-9.0 s); one merged proof in block N+2 | 12.8 min at best | Specified (branch `pq`; EIP-8530, Draft) |
| PQ-DC | at most about 512 head votes + 98,300 finality votes | about 1.35 MB on one topic, due at 3 s | open (head votes: proof format still TODO; finality: aggregation committees of 4, multi-slot proofs TODO) | about 3-4 min | Specified (EIP-8453 in branch `pq`, a fork after PQ-Gasper), with open TODOs; `pq-dc` (17 November) had 1,024 votes, 2.5 MB |
| PQ-DC networking strawman | at most about 512 head votes + 24,600 finality votes | about 1.35 MB on one topic, due at 3 s | leaf and intermediate aggregators on 4 aggregation subnets | 774-1,047 s (agents' estimate) | Proposed (4 December 2026, written by agents, not reviewed) |

Read the table by columns. The column of votes shows that PQ-DC has the most messages. The column of critical-path bytes
shows that it has the fewest where it matters. The fourth column shows where each design puts its unsolved problem:
PQ-Gasper in the seconds between the vote deadline and the fork choice of the next slot, PQ-DC in a pipeline that the
specification has not yet designed. A first proposal, the strawman, has only begun to fill it. The strawman row also
shows the price of its fewer votes: slower finality.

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

Decided, as far as public sources show on 26 November 2026:

- The signature scheme for consensus will be hash-based, and aggregation will be done with proofs (Chapters 26, 27).
- A post-quantum specification for the beacon chain is being written now, not after the lean chain is finished.
- Sync committees will not survive the first post-quantum fork in their present form.
- Slots will not become shorter in Hegotá.

Added in the first week of December 2026 (specified in the `pq` branch, not final):

- The validator signature is one leanXMSS tree of height 32, 1,556 bytes (Chapter 26).
- The protocol no longer says which leaf signs which message; the validator client keeps a record, for example a
  counter, and must never sign two different messages at one leaf (Section 31.4.2).
- PQ-DC is written as EIP-8453 on top of PQ-Gasper (EIP-8530), not as a rival branch (Section 31.5).

Open:

1. **PQ-Gasper or PQ-DC** for the first fork, or both one after the other. It depends on the four measurements
   listed above, and on the fork plan, which is due to be settled from 10 December 2026.
2. **Who aggregates**, how they are chosen and paid, and how the protocol defends itself when they are slow or
   dishonest. PQ-Gasper has an answer on paper. PQ-DC keeps aggregation committees of 4 for finality votes; for
   head votes its text says "TODO".
3. **Head votes in PQ-DC**: the `pq` branch has chosen 512 expected tickets. Still open is whether the block lists
   the signatures or proves them, and whether a 1,024-byte opening in every vote is worth its bytes.
4. **Finality votes in PQ-DC**: aggregation across slots, subnet design, and how much of the validator set must
   vote in each round. The specification has 8-slot rounds and 16 subnets; the networking strawman proposes
   32-slot rounds and 64 subnets.
5. **The lock rules of Goldilocks**: the `pq` branch has thresholds (327 and 277 tickets) and windows (32 slots).
   It selects voters with a verifiable random function, so each vote carries a proof of its own. The block does not
   aggregate these proofs; the specification notes that this would need leanVM support for the opening statement. Open
   is whether these thresholds give enough safety and liveness: by the specification's own
   estimate, two thirds of stake reach the fast-lock threshold in about 79 % of slots.
6. **Builder payments**, which in Gloas depend on same-slot attestations being in blocks. EIP-8453 settles them
   when 256 distinct head voters have been credited.
7. **Light clients** after sync committees.
8. **The validator count.** Every number in this chapter is proportional to it. Consolidation (EIP-7251) reduces
   it slowly; the strawmap carries both a note about a cap of 128,000 attesters and a long-term wish to "return to
   1M attesters". The gossip simulations of Chapter 36 point the same way from the network side: home nodes carry
   about 300 votes per subnet, which with 16 subnets "means consolidating to about 150k validators". For PQ-DC a
   written proposal appeared on 4 December 2026, the "finality participation cap" (EIPs pull request #12809,
   Ethereum Magicians topic 30606; Proposed). Only the validators with the largest effective balances, up to a cap,
   would cast finality votes; the others keep proposals, head votes and custody.

Return to the question of Section 31.1. Three numbers must fit into a slot: the burst of signatures, the time to
compress them, and the size of the result. PQ-Gasper tries to fit them by reducing committees, aggregators and
message types. PQ-DC changes which votes are subject to the slot at all. The first is a smaller change with a larger
risk of not fitting. The second fits the critical path with room to spare and moves the hard problem to a place
where it has more time. PQ-Gasper has run only on small test networks and, for one subnet, in a 2,048-node
simulation (Chapter 36). The first test network was PQ devnet-0, by 24 November 2026; PQ DevNet 2 and two Waggle
devnets were planned for 8 December. PQ-DC has run on
no test network; its vote broadcast was first simulated on 4 December 2026, in agent-written runs of the strawman
that nobody has reviewed yet (Chapter 36). When you read this, more measurements may
exist; the method of this chapter - write down the constants, multiply, and place the result on the time line of
the slot - is how to read them.

Both roads make the same demand of the layer below: move a few megabytes of small messages to thousands of nodes in
about a second, and deliver proofs of hundreds of kilobytes without sending each one eight times. Gossipsub was not
designed for either. The next chapters describe stacks that were: ethp2p (Chapters 32 and 33), Waggle (Chapter 34)
and informed diffusion with SEACAST (Chapter 35). Chapter 36 then shows what simulations found when post-quantum
votes were put on today's gossipsub.

## Summary

- Gasper couples two votes in one attestation. With BLS this costs 5.9 MB of small messages per slot and almost no
  aggregation time. With 1,556-byte hash-based signatures and proof-based aggregation, the same structure costs
  41.8 MB before a 3-second deadline (62.7 MB with the November size of 2,404 bytes). It also needs up to 64 proofs,
  each made in a 2.4-second window between 4.8 and 9.0 s.
- PQ-Gasper (branch `pq`, commit `67c1688` of 7 December 2026; EIP-8530, Draft) keeps Gasper and reduces everything
  around it. It has 16 committees and subnets instead of 64, and exactly 4 sampled aggregators per committee that
  take turns and skip redundant aggregates. One proof per block carries the votes two slots later, sync committees
  are gone, and the payload timeliness committee has 128 members. A receiver-side "only the best" rule was tried
  for one day and abandoned.
- A stateful signature forces somebody to make sure that no leaf signs twice. Until 4 December 2026 the protocol
  did it with a leaf per duty, which made the one-time rule and the slashing rule forbid the same act. Since then
  the validator client does it, for example with a counter.
- Signatures that are not unique can no longer select aggregators secretly or feed the RANDAO. Both mechanisms
  are replaced by values fixed in advance in the state.
- Decoupled consensus (EIP-8453) separates head votes from finality votes. A private lottery of about 512 tickets
  chooses the head voters of each slot (Goldilocks: vote expiry, view-merge, locks at 327 and 277 tickets). Every
  validator votes on finality once per 8-slot round.
- PQ-DC (EIP-8453 in the `pq` branch, a fork after PQ-Gasper; first written in branch `pq-dc`) applies the
  post-quantum cryptography to that design. Its critical path carries about 1.35 MB per slot, about 31 times less
  than PQ-Gasper. But its finality pipeline carries four times more votes (about 163 MB per slot), and their
  aggregation is not yet specified.
- The debate of November 2026 is about order and risk. Both sides agree that PQ-Gasper is less work, that
  decoupled consensus is the better end state, and that only measurements can decide.
- Shorter slots were declined for Hegotá because PQ-Gasper would not fit into 10 seconds. Decoupling is the only
  design in this chapter that leaves room to shorten slots with post-quantum signatures.

## Check yourself

1. Compute the size of all unaggregated attestations of one slot in PQ-Gasper for 1,000,000 validators, and the
   load per subnet.
2. Why can PQ-Gasper not keep today's secret selection of aggregators? Which other mechanism is replaced for the
   same reason?
3. Until 4 December 2026 a PQ-Gasper attestation had to use the leaf 32,768 + epoch. What did this rule tie
   together, and what must a validator client do now that the protocol accepts any leaf?
4. PQ-DC sends about four times as many post-quantum signatures per slot as PQ-Gasper. Why do its supporters still
   say that it reduces the load?
5. A head vote of slot *t* arrives at a node during slot *t* + 2. What does the Goldilocks fork choice do with it,
   and which attack does this rule prevent?
6. What weakness of Goldfish do locks repair? Describe the situation in one or two sentences.
7. The draft for PQ-DC lists the aggregation of attestations over several slots as "TODO". Using the numbers of
   Section 31.5.2, explain why this is a central design question and not a detail.
8. Suppose slots were shortened to 6 seconds with PQ-Gasper's deadlines kept as fractions of the slot. How long would
   the first aggregator of a committee have to collect votes, and how long to prove? Compare it with the published
   proving times.

### Answers

1. 1,000,000 / 32 = 31,250 attestations; × 1,700 bytes ≈ 53.1 MB per slot. Per subnet: 31,250 / 16 ≈ 1,953
   attestations, about 3.3 MB per slot. (With the November signature: 2,548 bytes, 79.6 MB and 5.0 MB.)
2. Selection today uses a BLS signature, which is unique for a given key and message, so the validator cannot
   influence the result. A hash-based signature is not unique: the validator could try many and pick one that makes
   it an aggregator. The RANDAO reveal is replaced for the same reason.
3. It tied the one-time rule of the signature to the slashing rule of Casper FFG. Two different attestations with
   the same target are slashable, so with one leaf per target epoch, software that never signed twice with one leaf
   also never committed this offence, and the reverse. Now the client must keep its own record of used leaves, for
   example a counter, record each leaf before it releases the signature, and keep the record across restarts,
   crashes and moves to another client. Only the slashing rule now forbids a different vote for the same target.
4. Because only the head votes (at most about 512 per slot, about 1.35 MB) are on the critical path. The finality
   votes have no 3-second deadline: they can be aggregated over several slots by capable nodes. The bytes are more,
   but the bytes with a deadline are about 31 times fewer.
5. It ignores the vote: only votes of the previous slot count, and gossip forwards head votes only of the current
   or the previous slot. This prevents attacks in which an adversary withholds votes and releases them later to
   change the head.
6. If honest head votes of one slot arrive late, pure Goldfish has no honest votes for that slot, and an adversary
   with few votes can redirect the chain. A lock keeps the fork choice anchored on a block that recent votes
   supported. A fast lock needs at least 327 tickets; a slow lock is the common ancestor of 32 slots of
   confirmations. A lock holds until it expires or opposing votes reach 277 tickets.
7. Raw finality votes are about 163 MB per slot (98,300 × 1,661 bytes), about 10.2 MB or 6.8 Mbit/s per subnet
   without pause. Home nodes cannot relay that. So raw votes must be turned into proofs close to their source, and
   the protocol must define who does it, how proofs of different slots are combined, and which topics carry them.
8. Attestations are due at 25 % of 6 s = 1.5 s. The first aggregator cuts off at 40 % = 2.4 s and broadcasts at
   60 % = 3.6 s: 0.9 seconds to collect and 1.2 seconds to prove. The June 2026 measurements (2.6 to 11 s per
   1,000 signatures) do not fit. The measurements of 24 November 2026 give 0.70 to 1.27 s per 1,400 signatures with
   all cores, about 0.8 to 1.4 s for a committee of 1,540. They fit on three of the four machines (not on the
   16-core mini-PC, about 1.4 s), with little margin, and the 0.9 s of collection is less than a second for the
   signatures to arrive.

## Terms introduced

- **Aggregation committee** - in PQ-Gasper, the 4 validators sampled by the protocol to produce the proof for one
  attestation committee.
- **Available chain** - the part of a two-layer consensus protocol that keeps producing blocks under low
  participation; in decoupled consensus it is driven by head votes.
- **Decoupled consensus (DC)** - the design of EIP-8453: head votes from a small committee in every slot, finality
  votes from all validators once per round, as separate messages.
- **Dynasty** - in EIP-8453 in the `pq` branch, the period between finalizations of blocks of the current dynasty;
  each new dynasty moves one head-vote seat index to the newer of two frozen balance snapshots.
- **Fast lock, slow lock** - in Goldilocks, a mark on a block that recent head votes supported; the fork choice
  starts from the latest live lock. In the `pq` branch a fast lock needs 327 tickets, and a slow lock is a common
  ancestor of 32 slots of confirmations.
- **Finality gadget (FG)** - the part of a two-layer consensus protocol that marks blocks as final; in decoupled
  consensus it advances through heights using target, timeout and finality votes.
- **Goldfish** - an available-chain protocol with vote expiry and view-merge, published in 2022.
- **Goldilocks** - Goldfish with locks; the available chain of EIP-8453.
- **Head vote** - a vote for the block that a validator sees as the head of the chain.
- **Head vote committee** - the validators that send head votes in one slot. In EIP-8453 in the `pq` branch, they
  are those that win at least one ticket (512 tickets expected); in `pq-dc` and in the BLS branch, 1,024 publicly
  sampled seats.
- **Head vote declaration** - a 41-byte record (validator index, block root, payload status) by which a block
  declares a head vote of the previous slot that its proposer holds, with one support bit; used for view-merge.
- **Height** - the progress counter of the finality gadget in EIP-8453; each height has one target block.
- **One-round finality** - finalising with a single round of votes, at the price of a stricter fault assumption or
  near-complete participation.
- **PQ-DC** - decoupled consensus with hash-based signatures and proof-based aggregation; since 29 November 2026
  the folder `specs/_features/eip8453/` of the `pq` branch, a fork after PQ-Gasper; first written in the branch
  `pq-dc` (17 November 2026).
- **PQ-DC strawman** - the first concrete networking design of PQ-DC (4 December 2026), written by AI
  agents from Yann Vonlanthen's write-up of 3 December, with 32-slot rounds and 64 vote subnets; not in any
  specification.
- **PQ-Gasper** - the draft in the folder `specs/_features/pq/` of the branch `pq` of the consensus specifications,
  and EIP-8530 (Draft, 3 December 2026): Gasper with hash-based signatures and proof-based aggregation.
- **Round** - in EIP-8453, 8 slots; every validator sends one finality-gadget attestation per round.
- **Ticket** - in EIP-8453 in the `pq` branch, a balance-proportional share in the per-slot head-vote lottery,
  drawn privately from the validator's secret for the slot. A validator with at least one ticket casts one head
  vote, weighted by its tickets.
- **Timeout vote** - a finality-gadget vote to leave the current height without justifying its target.
- **View-merge** - a rule by which validators merge the set of votes listed by the proposer into their own view
  before computing the head.
- **Vote expiry** - a fork-choice rule that counts only votes from the previous slot.

## Sources and further reading

- PQ-Gasper: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> - read `beacon-chain.md` first
  (introduction, constants), then `validator.md` (leaf counter, "Protection best practices") and
  `p2p-interface.md`. State described here: commit `67c1688` of 7 December 2026 (copies in
  `sources/raw/update-2026-12/pq-spec/`). The chapter was first written from commit `b73c695` of 26 November 2026
  (copies of `validator.md` and `p2p-interface.md` in `sources/raw/dc-networking/specs/`); the first state, commit
  `ee867e91` of 17 November 2026, is in `sources/raw/consensus-evolution/spec-pq-gasper/`. The commits `98814e4`
  and `ec4e216` (18 November) and `4595f0f` (19 November) changed the aggregate rules; `9e6a7e4` (4 December) and
  `60f3e77` (5 December) removed the leaf checks and the leaf layout; `3105519` (5 December) set `PTC_SIZE_PQ`;
  `2f2bf71` and `02c6914` (4 and 5 December) put the branch on Heze; `67c1688` (7 December) set the 1,556-byte
  signature. Read their messages.
- EIP-8530, "Post-Quantum Consensus Signatures" (Draft, created 3 December 2026): `EIPS/eip-8530.md` in the EIPs
  repository at commit `b7d5b74`; discussion <https://ethereum-magicians.org/t/30592>. Read the rationale ("Why keep
  the existing consensus mechanism?") and compare its leaf text with the branch.
- PQ-DC: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453> - commit `67c1688` of
  7 December 2026; added by `241e84f` (29 November), incentives by `4619847` (30 November). Read the introduction
  of `beacon-chain.md`, the head-vote presets and `fork-choice/available-chain.md` (locks). Copies in
  `sources/raw/update-2026-12/pq-spec/eip8453/`.
- PQ-DC, first version: <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> - commit
  `bde2349e` of 17 November 2026; copy in `sources/raw/consensus-evolution/spec-pq-dc/`. Read the commit message
  first.
- The PQ-DC networking strawman: `ethereum/dc-networking`, `overview.md`, `research/strawman/README.md` and Yann
  Vonlanthen's `write-up-as-sent.md`, at commit `fe45a63` (7 December 2026). The overview and the README were
  written by AI agents and are not reviewed; the write-up is his own.
- Finality participation cap (Proposed, 4 December 2026): <https://ethereum-magicians.org/t/30606> and EIPs pull
  request #12809 - a cap on the number of finality voters in PQ-DC.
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
  following one is <https://github.com/ethereum/pm/issues/2310>. Transcripts of calls #2 to #4 (18 to 24 November)
  are in `pqcl/2026-11-18_002` to `pqcl/2026-11-24_004`.
- Summary and transcript of ACDC #191 (12 November 2026): forkcast artifacts `acdc/2026-11-12_191` - the
  decisions on quick slots and on BLS decoupled consensus. Transcript of ACDC #192 (26 November 2026):
  `acdc/2026-11-26_192` - the status of both drafts ("still in the research phase").
- Transcripts and chats of ACDE #250 (3 December 2026) and PQ-CL breakout #7 (4 December 2026): ethereum/pm,
  `.github/ACDbot/artifacts/acde/2026-12-03_250` and `pqcl/2026-12-04_007` - FOCIL out of Hegotá, the fork plan,
  the one-tree signature and the removal of the leaf checks. The transcripts are machine-made.
- Papers: Gasper <https://arxiv.org/abs/2003.03052>; the availability-finality dilemma
  <https://arxiv.org/abs/2009.04987>; Goldfish <https://arxiv.org/abs/2209.03255>; RLMD-GHOST
  <https://arxiv.org/abs/2302.11326>; single-slot finality <https://arxiv.org/abs/2302.12745>; 3SF
  <https://arxiv.org/abs/2411.00558>; Minimmit <https://arxiv.org/abs/2508.10862>.
- The strawmap: <https://strawmap.org> - for the placement of decoupled consensus, post-quantum attestations and
  one-round finality on the fork time line.

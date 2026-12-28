# Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and PQ Orbit

> **In one paragraph.** Chapters 26 to 28 showed the new building blocks. Signatures of about 2.3 kB (leanXMSS, 2,264
> bytes) cannot be added together, and proofs of a few hundred kilobytes take about a second to compute. This chapter
> asks which consensus protocol can live with them. There are three answers. **PQ-Gasper** keeps today's protocol and
> compresses the signatures with proofs. **PQ-DC** separates the votes that choose the head of the chain from the votes
> that finalise it. **PQ Orbit** lets only 8,192 validators vote in each epoch, so that no compression is needed. On 22
> December 2026 the developers chose PQ Orbit for the fork Izar. The other two are candidates for a later fork, when
> aggregation is ready. We derive the network load of each design from its constants, explain the rules of PQ Orbit
> completely, and state what the choice costs. After this chapter you can judge a proposal by one question: what must
> cross the network before which deadline?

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

Now replace the signature. In the consensus-specification drafts a validator signature is 2,264 bytes
(`XMSS_SIGNATURE_SIZE`, since 15 December 2026; Chapter 26, Section 26.8.4, explains where the bytes come from). That
is 23.6 times a BLS signature. The size is not final, because the scheme is still under audit. A measurement or a
simulation that was made with another size keeps its numbers below, and we name the size.

Signatures can no longer be added. They are compressed by a prover, which produces a proof that it has seen valid
signatures from a list of validators (Chapter 27). Producing a proof for a committee takes from a fraction of a second
to several seconds, depending on the proving software and the machine. A proof is a few hundred kilobytes.

So the three numbers change by one to three orders of magnitude, and they change in the wrong direction. The rest of
this chapter is about one question: **which consensus design makes the three numbers fit into a slot again?**

There are three ways to make them fit. The first is to keep the protocol and to reduce everything around it: fewer and
larger committees, fewer aggregators, fewer message types. This is PQ-Gasper. The second is to ask whether so many
votes must be on the critical path at all. This is decoupled consensus, and with post-quantum signatures it is called
PQ-DC. The third is to let fewer validators vote in each epoch, so few that their signatures need no compression. This
is PQ Orbit.

The third way is the one that Ethereum will take first. On 23 December 2026, the date of all statements about the
present in this chapter, PQ Orbit is scheduled for **Izar**, the fork after Hegotá. Neither fork has a date. PQ-Gasper
and PQ-DC are written specifications without a fork. We still describe them first, for two reasons. The choice of PQ
Orbit is a choice against their costs, so you need those costs to judge it. And PQ Orbit is meant as an interim step.
The designs that aggregate votes are the candidates for the step after it. A reader who wants only the scheduled design
can go to Section 31.6.

Before we look at the designs, we need the ideas they are built from.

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
larger ones (EIP-7251, on mainnet since the Electra fork of May 2025). All three ideas return in PQ Orbit: 8,192
signatures, a rotating group of voters, and larger validators (Section 31.6). Consolidation was slow at first and has
become faster: the number of active validators fell from 786,795 on 18 November 2026 to 679,424 on 23 December.
Ben Edgington, writing for the Ethereum Foundation in May 2026, summarised the earlier attempts as "essentially
all-or-nothing: they required that we solve everything before we can solve anything".

The step out of this trap was to stop asking for one vote that does everything. In the summer of 2025 Vitalik Buterin
proposed an "LMD GHOST chain where ~256 validators are randomly selected per slot", used as the primary "heartbeat",
and a "finalizing consensus mechanism" that would "trail closely behind" and use all validators. His summary of the
design rule: "Don't try to couple LMD GHOST votes and finalizing consensus votes." He also noted what this means for
post-quantum signatures: "if a quantum-resistant signature takes up 3 KB and there's 256 of them per slot, that's
768 kB per slot".

That sentence contains the whole idea of PQ-DC. To understand the draft, we first describe decoupled consensus itself.
We give the values of EIP-8453 as written in the `pq` branch of the consensus specifications (commit `4aa9b2e`, 15
December 2026).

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
    AC -- "reads<br/>one block" --> FG
    classDef shown stroke-width:4px
```

The left frame runs in every slot and is on the critical path (the box with the thick border); the right frame runs
once per round and is not. The arrow says that the finality gadget reads one block from the available chain (Section
31.3.2 says which one).

### 31.3.1 The available chain: Goldilocks

In each slot a small, random part of the validator set votes for the head of the chain. We call it the **head vote
committee**. The `pq` branch chooses it by a private lottery. In every slot each validator draws **tickets**:
balance-proportional shares, 512 expected tickets for all validators together (`HEAD_VOTE_COMMITTEE_SIZE = 2**9`). A
validator with 1 % of the stake expects 5.12 tickets. It gets 5 for sure, and a sixth with a probability of 12 %. The
draw uses the validator's secret for that slot from the same Merkle tree that serves the RANDAO reveal (Section
31.4.2). Nobody else knows the result in advance. A validator that wins at least one ticket casts one vote, weighted
by its tickets. The specification warns: "The committee size is an expectation, not a bound."

The balances come from two frozen snapshots. Each ticket also picks one of 512 seat indices at random, and this index
decides which of the two snapshots the ticket counts from. The snapshots change slowly: when a block of the current
**dynasty** is finalized, a new dynasty starts and one seat index (`HEAD_VOTE_SEATS_PER_DYNASTY = 1`) moves to the
newer snapshot.

A voter publishes a `HeadVoteMessage` on one global gossip topic, `head_vote`. The message contains the validator's
index, the vote data and a signature. The vote data are the slot, the root of the block voted for, and the status
of that block's payload. New in the `pq` branch is a fourth field, `proof`: the opening of the validator's secret
for the slot, a `VRFProof` of 1,320 bytes. With it every node can check that the voter really won tickets.

The fork choice uses two of the tools from Section 31.2. Votes expire: only the head votes of the previous slot
count. Views are merged: a block declares the votes of the previous slot that its proposer holds, one 41-byte
`HeadVoteDeclaration` per vote, with one support bit each (`head_vote_declarations`, `head_vote_support_bits`).
This is the protocol called Goldfish.

Goldfish alone has a known weakness. Suppose the network is slow for a few seconds and the honest head votes of one
slot arrive late. Old votes do not count, new votes are missing, and for one slot the fork choice has, in D'Amato's
words, become "devoid of honest contributions". An attacker with a few votes could then turn the chain to a
different branch, even far back.

The repair adopted in Cambridge is the **lock**. In the `pq` branch a block becomes *fast-locked* when timely head votes
with at least 327 tickets support it (`HEAD_VOTE_FAST_LOCK_THRESHOLD`) and those voters did not vote twice. A *slow
lock* forms on a block that is a common ancestor of the confirmations of 32 consecutive slots (`SLOW_LOCK_WINDOW =
2**5`). A single confirmation needs only a strict majority of the tickets that actually voted, so slow locks still form
when participation is low. The fork choice starts from the highest lock that is still alive, or from the finalized
block if there is none, and applies the previous slot's votes only from there. It moves on to an older block only if
more than half of the tickets that voted support this block or its descendants; a voter that voted twice counts for
every block here. A block of the current slot needs no votes. Fast and slow locks are kept separately, each with its
own last slot. A slow lock lives at
most 32 slots. A fast lock lives at least 2 slots, and a new one extends the latest live fast lock by 2 slots
(`FAST_LOCK_EXTENSION`), up to the same limit. If opposing votes reach 277 tickets (`HEAD_VOTE_UNLOCK_THRESHOLD`), the
lock moves back to an ancestor that has less opposition; a voter that voted twice counts as opposition to every block.
Goldfish with locks is called **Goldilocks**. The workshop slides state the effect in one line: "Stabilization moves
from the round layer to the committee layer. The round layer keeps only one job: finality."

The thresholds are absolute numbers of tickets, sized for 512 expected tickets: 327 is about 64 % of them, 277
about 54 %. The specification explains: "The fast-lock threshold is sized against the upper tail of the total
ticket count to make disjoint fast quorums unlikely." It also states the price: "Under a Poisson model, two thirds
of stake voting reaches the mainnet fast-lock threshold in about 79% of slots."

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
>   "a 10× seed-grinding buffer". Our reading of the benefit: nobody learns who votes in a slot before the votes
>   appear, so an attacker cannot aim a denial of service at the voters.
> - **If we had chosen differently.** With (a) the voters can be computed from the state before the slot, and an
>   attacker who silences enough of them blocks fast locks. But (a) needs no proof in each vote. With 2,264-byte
>   signatures a vote would be 8 + 41 + 2,264 = 2,313 bytes. So 1,024 votes would be about 2.37 MB per slot, and
>   512 public seats about 1.18 MB. In (b) the proof is 1,320 of the 3,633 bytes of a vote (36 %), and a block
>   carries a 1,328-byte credential for each voter it pays (Section 31.5.2). The number of tickets is random, so
>   the thresholds are absolute numbers with a margin, and two thirds of stake reach the fast-lock threshold in only
>   about 79 % of slots (the specification's estimate under a Poisson model). Option (c) would put Gasper's
>   24,600 votes per slot back on the critical path.
> - **Status.** Specified in the `pq` branch (EIP-8453 in `specs/_features/eip8453/`, commit `4aa9b2e`, 15 December
>   2026); in no fork. The BLS branch `decoupled-consensus` keeps (a).

### 31.3.2 The finality gadget

The finality gadget (FG) runs more slowly and uses everybody. Time is cut into **rounds** of 8 slots
(`SLOTS_PER_ROUND`), 96 seconds. Every validator has one duty per round, in which it sends at most one FG attestation.
For this the validator set is split into 2,048 committees per round (`ATTESTATION_COMMITTEES_PER_ROUND`), and 256 of
them are assigned to each slot of the round. So in each slot one eighth of all validators send a finality vote,
instead of one thirty-second in Gasper. In the `pq` branch the committee is fixed: a validator sits in committee
`validator_index % 2048`, and a committee's slot moves by at most one slot from round to round.

An FG attestation no longer names a slot, a head block or a source checkpoint. It contains three fields:

- `target` - a checkpoint at the current **height** of the gadget. Heights are the gadget's own counter of
  progress; the block that opens a height is the candidate to be justified.
- `timeout` - a flag. A validator sets it when it has already voted for another target at the same height, for example
  because the chain has changed to another branch. The vote then names the new target and helps only to leave this
  height, not to justify.
- `finality` - a checkpoint that this validator has seen justified and now confirms as final.

Blocks include these attestations, and the state transition applies three rules when it processes them:

1. If validators with two thirds of the total weight voted for the same target at height *h*, that target is
   **justified** and the height advances. In the `pq` branch, "A target quorum justifies only if the previous
   height is not justified or is already finalized."
2. If target votes and timeouts together reach two thirds, the height advances without a justification. This is
   allowed only 8 slots (`TIMEOUT_DELAY_SLOTS`) after the target, so that a slow but honest network is not skipped.
3. If two thirds confirm a justified checkpoint with their `finality` field, it is **finalised**. Up to 2
   justifications can wait for finalisation at the same time (`PENDING_FINALITY_WINDOW`).

These transitions happen as soon as the attestations are in a block. In the words of the EIP, they "do not wait for
epoch boundaries". A reader who knows classical BFT protocols will recognise the pattern: vote, time out, move to
the next attempt. The difference is that it runs behind an available chain. The gadget reads one block from that chain
when an attestation is due: the source of the validator's vote. The source is the deepest live fast lock whose votes
are at most 2 slots old. If there is none, it is the highest live lock or its deepest ancestor that the node received
at least 1,024 slots earlier (`DEEP_FG_SOURCE_SLOTS`, a value the specification calls "experimental"). Without a
source the validator does not attest. The state after the source block names the target of the current height, and the
validator votes for this target.

The safety rules are again two slashing conditions (Chapter 15 explained those of Casper FFG). A validator must not
vote for two different targets at the same height. And if it has signed a finality confirmation for a height, it must
not sign, before or after it, a target vote or a timeout at that height that names another block. The EIP text leaves
the exact slashing penalties "still
to be specified". Inactivity lowers a validator's weight in the quorums, with the square of its inactivity score,
and a validator whose weight reaches zero is exited and keeps its stake.

The `pq` branch pays for three duties (commit `4619847`, Mikhail Kalinin): a head vote, a target vote and a finality
confirmation. The weights are sixty-fourths of the base rewards. A prompt target vote earns 24 parts of the
validator's own base reward for the attester (`FG_ATTESTER_WEIGHT`) and 3 for the proposer who includes it
(`FG_PROPOSER_WEIGHT`). A confirmation in the same attestation earns the same again. Head votes are paid per ticket:
the 512 expected tickets of a slot share 4 parts (`HEAD_VOTE_WEIGHT`) of the base rewards of all validators for one
slot, if the vote names the right block and is in the next block. The proposer who includes it earns the same amount
per ticket. So the weights add up to 4 + 4 + 2 × (24 + 3) = 62. The payment for finality votes falls with each slot of
delay and reaches zero after 16 slots (`FG_REWARD_WINDOW`). There are penalties: "At the end of the first inclusion
slot, the attester and the proposer assigned to that slot each pay a fixed penalty per duty. A prompt target vote or
finality pair pays each party twice its penalty, so a missed duty costs as much as a prompt one earns." A prompt
timeout only balances the penalty. Builder payments settle when 256 distinct head voters have been credited
(`HEAD_VOTE_PAYMENT_TARGET`).

### 31.3.3 What decoupling buys

The EIP states its goal carefully: "The initial target is at least a fourfold reduction in time to finality." The
arithmetic is simple. A round of 8 slots replaces an epoch of 32 slots as the voting period of the gadget. One round
is 96 seconds, and justification followed by finalisation needs about two rounds: about 3.2 minutes instead of 12.8.
The Cambridge slides say "under 4 minutes" and call this "a highly conservative speed up".

For this book the important gain is in the network. Look again at the three numbers of Section 31.1.

- The critical path, where a late message changes the head of the chain, now carries at most about 512 votes per
  slot instead of about 24,600. They travel on one global topic and need no aggregation before they are used.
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
>   29 November 2026 it is also written in the `pq` branch, as a fork on top of PQ-Gasper (Section 31.5). It is in no
>   fork. The first post-quantum fork, Izar, keeps (a) for the validators that vote (PQ Orbit, Section 31.6), and
>   (c) is a candidate for a later fork. Chapter 14 describes today's coupled attestation.

One more status note belongs here. The machine-made summary of the consensus-layer developers' call of 12 November
2026 (ACDC #191) records "BLS decoupled Consensus declared dead" and adds that any decoupled-consensus work "must
target PQ-DC directly". The transcript confirms it. Potuz said: "it doesn't look like we have any future in which we
ship DC first, and then we move PQ". Ben Edgington answered: "I think, BLS, decoupled Consensus is dead. And we do
need to jump straight to PQ decoupled Consensus, if we're gonna do it at all." So decoupled consensus is prepared only
for a chain that already has post-quantum signatures. No specification change records this decision, but the texts
follow it: the `pq` branch writes EIP-8453 on top of PQ-Gasper (Section 31.5).

## 31.4 PQ-Gasper: keep the protocol, aggregate with proofs

**PQ-Gasper** is the informal name of the feature specification in the branch `pq` of the consensus-specifications
repository, in the folder `specs/_features/pq/`. Justin Traglia started it on 10 November 2026. It keeps Gasper, with
the vote of every validator in every epoch, and replaces the addition of BLS signatures by proofs.

> **Status (23 December 2026).** PQ-Gasper is specified, but it is **not scheduled**. Until 22 December it was a
> candidate for the first post-quantum fork. That fork, Izar, will carry PQ Orbit instead, which has no proofs
> (Section 31.6). PQ-Gasper is now the reference for a design in which every validator votes and the votes are
> aggregated: the step that may follow PQ Orbit. We describe the branch at commit `4aa9b2e` of 15 December 2026.

The two designs share much. Both use the same signatures, the same replacement for the RANDAO, the same registration of
keys and the same exit of validators without a key. Both remove sync committees. What this section says about these
parts (Section 31.4.2 and the end of Section 31.4.4) is therefore also true for Izar. The branch is built on top of
the Heze fork, which contains EIP-8483: validators register a post-quantum public key while BLS is still trusted
(Chapter 41).

Four EIPs belong to the design. EIP-8530, "Post-Quantum Consensus Signatures" (Draft, 3 December 2026; authors Justin
Traglia, Mikhail Kalinin, Kevaundray Wedderburn and Potuz), replaces the signatures. EIP-8390 removes the sync
committees. EIP-8531 turns voluntary exits into requests from the execution layer; its text is an open pull request
(EIPs #12807). EIP-8205 protects deposits with a preregistration. Izar takes the first two and leaves out the other two.

A reader of EIP-8530 needs a warning. Its merged text still describes the aggregation of PQ-Gasper: aggregation
committees, a proof in each block, a later inclusion of votes. An open pull request (EIPs #13019, "align with the Izar
specification", state of 27 December) removes all of this. It leaves in the EIP only what Izar needs: keys, signatures,
RANDAO and the migration. When it is merged, the branch `pq` will be the only full text of PQ-Gasper. The sentences of
EIP-8530 that this section quotes are from the merged text of 3 December.

The section "Why keep the existing consensus mechanism?" of that text gives the reason for staying with Gasper: "This
keeps its scope narrow and allows the migration to be specified, implemented, and tested on its own. If the existing
mechanism proves unable to support post-quantum signatures, this EIP can instead be deployed together with a new
consensus mechanism."

### 31.4.1 What stays

The attestation data stay the same: head, source, target. LMD-GHOST and Casper FFG stay. Slots stay 12 seconds long,
and attestations stay due at 25 % of the slot (3 s), as in Gloas. Aggregates do not use the Gloas deadline of
50 % (6 s); they follow a staggered schedule of their own (Section 31.4.4). The builder payments of
Gloas, which depend on the attestations of the same slot, stay. A client team can keep most of its fork choice and
state transition code. Economic security also stays as it is today, because the whole stake votes. These are the two
main arguments for PQ-Gasper.

### 31.4.2 Signatures with a state

The new signature type is `XMSSSignature`, 2,264 bytes, with a 40-byte public key. The message is 40 bytes too: the
32-byte signing root, padded with 8 zero bytes. leanXMSS
is a **stateful** signature (Chapter 26): a key is a Merkle tree of one-time keys, each leaf
may sign only once, and a signer that uses a leaf twice gives an attacker what is needed to forge. With BLS a
validator could sign anything at any time. Now some piece of software must make sure that no leaf is used twice,
even after a restart or on two machines. Should that be the protocol, or the signer?

The specifications answer: the signer. Each signature carries its leaf index, and a verifier accepts a signature at
any leaf. Each signing function takes the leaf as a parameter, `leaf_index`, "which the validator chooses so that it
never signs at the same leaf twice". The validator guide states the rule: "An XMSS key MUST NOT sign two different
messages at the same leaf, because that exposes the leaf and lets others forge signatures at it." It recommends a
**leaf counter** (`XMSSLeafCounter`, `get_next_xmss_leaf_index`): take the next unused leaf, and record that it is
used before the signature is released. The guide calls this "a minimal example of leaf management". Like the slashing
protection database, the record "must survive restarts and move with the key". The key has 2³² leaves, and the counter
stops at the last one. Izar has the same rules. Chapter 26, Section 26.6, tells the full story of the leaf rule and
its alternatives.

An earlier draft gave the opposite answer, and its argument is worth knowing. The protocol fixed which leaf signs which
duty: an attestation, for example, had to use leaf 32,768 + epoch. A verifier rejected a signature at any other leaf.
Two different attestations with the same target epoch are already a slashable offence in Casper FFG. With one leaf per
epoch, the one-time rule of the signature and the slashing rule of the protocol forbade the same thing: honest software
that respected one respected the other.

Two arguments won against this rule on the breakout call of 4 December 2026. First, a fixed layout wastes leaves. A
distributed validator, whose operators build one key together by multi-party computation, pays for every leaf it
generates, and its developers asked for "dense" leaves, one per duty. Second, in words that the call's machine-made
transcript gives to Potuz, "The protocol should be completely agnostic as to how validators choose to use their leaves."

So today only the slashing rule forbids a different vote for the same target, and a vote lost on the network can be
signed again at a new leaf. With the counter, a key lasts for 2³² signed messages. A validator that votes in every
epoch signs 86,400 / 384 = 225 attestations a day, so attestations alone would use up the key in about 2³² / 225 /
365.25 ≈ 52,000 years (our arithmetic). One more consequence matters for this chapter: a proof does not require its
signers to share a leaf (Section 31.4.3).

The new signature also affects randomness. Today the RANDAO, the beacon chain's source of randomness, mixes in a BLS
signature from each proposer. This works because a BLS signature on a given message is unique: the proposer has no
choice. A hash-based signature is not unique, so a proposer could try many valid signatures and pick the one that
gives the randomness it likes. The draft therefore replaces the signature by a commitment made in advance. Each
validator registers the root of a Merkle tree over one secret per slot (`VRF_TREE_DEPTH = 32`, so 2³² slots). To
reveal, the proposer publishes the secret for the slot and its Merkle branch of 32 hashes, a `VRFProof`: 33 values
of 40 bytes, 1,320 bytes per block. The tree is hashed with SHAKE256, cut to 40 bytes.

### 31.4.3 Aggregation and the block

An `Attestation` inside a block no longer has a signature field. Instead, a block carries one field `proof` for all of
its attestations. Its maximum size is 2²⁰ bytes, 1 MiB (`MAX_STARK_PROOF_SIZE`). The specification treats the proof
system as three functions: one that proves a set of signatures, one that merges proofs into one, and one that
verifies. What is proven is a list of statements, one per committee: these public keys, this message. The signers of
one statement may use different leaves, because each signature carries its own. The reference code of the draft simply
concatenates its inputs and says that this stands in for a recursive proof. The draft fixes the interface and leaves
the performance to the proof system.

An attestation without a signature raises one more problem. If two chains shuffled the target epoch differently, votes
could be credited to validators who had not signed them. Gossip therefore checks an attestation against the committees
in the state of the block voted for, and fork choice rejects an attestation from a block whose shuffling differs.

### 31.4.4 Fewer committees, chosen aggregators, less of everything else

The draft then reduces the load wherever it can.

**Committees and subnets: 64 become 16.** `MAX_COMMITTEES_PER_SLOT_PQ = 16` and `ATTESTATION_SUBNET_COUNT_PQ = 16`.
Each committee is four times larger than today. The reason is that every committee needs its own proof, and proofs are
the scarce resource. A block may contain at most 16 attestations (`MAX_ATTESTATIONS_PQ`). One attestation can cover
several committees of a slot, and each committee becomes one statement in the block's proof. A devnet that starts at
the post-quantum fork may set `X_COMMITTEE_COUNTS`, a list of committee counts that changes every 8 epochs. Its
purpose is to "compare proving, aggregate traffic, validation and merging costs across committee sizes" on one
network: the specification's example runs committees of 128 to 2,048 members. Mainnet keeps 16.

**Aggregators: sampled, exactly four.** Today a validator finds out privately whether it is an aggregator by
signing the slot number and looking at the result (Chapter 21). This cannot be kept, for the same reason as the
RANDAO: the signature is not unique, so the result could be chosen. In the draft, each committee has an
**aggregation committee** of 4 validators (`AGGREGATORS_PER_COMMITTEE`), sampled in proportion to effective balance
and stored in the beacon state. An aggregator publishes a `SignedAggregateAndProof` that covers exactly one
committee; the message may be up to about 1 MiB.

**Gossip of aggregates: the superset rule, and fewer aggregates sent.** With proofs of hundreds of kilobytes, the
network cannot afford to pass on four overlapping aggregates per committee as it does today with BLS. The topic uses
today's two rules: a node ignores an aggregate if one already seen contains all of its attesters, and it forwards only
one aggregate per aggregator and epoch. The limit
is at the sender. The four aggregators of a committee take turns. The aggregator at position p stops collecting votes
at 40 % of the slot plus 5 % per position (4.8, 5.4, 6.0 or 6.6 s). It broadcasts 2.4 s later (7.2 to 9.0 s). Three
constants set this schedule: `AGGREGATION_CUTOFF_BPS = 4000`, `AGGREGATE_DUE_BPS_PQ = 6000` and `AGGREGATOR_DELAY_BPS
= 500`. An aggregator that has already received an aggregate containing all of its attesters does not broadcast. So a
committee sends between one and four aggregates.

**Inclusion two slots later.** A block includes attestations only from at least two slots before it
(`MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`). The votes of slot N enter the chain at the earliest in block N+2, whose
proposer has until 24 s to receive the aggregates and merge their proofs. The timely-head reward now requires an
inclusion delay of exactly two slots.

**Removed.** Sync committees and the light-client protocol are removed (EIP-8390; see the box below). Payload timeliness
votes are still gossiped and used in the fork choice, but they are no longer included in blocks. The payload timeliness
committee has 32 members instead of Gloas's 512 (`PTC_SIZE_PQ`), and a payload counts as timely with more than half of
their votes. A vote is 146 - 96 + 2,264 = 2,314 bytes. So the committee sends 32 × 2,314 = 74,048 bytes per slot on one
global topic, against 1,184,768 bytes for 512 members (our arithmetic). Voluntary exits no longer travel on
consensus-layer gossip; they become requests from the execution layer (EIP-8531). Validators that did not register a
post-quantum key before the fork are exited.

> **Design decision: sampled aggregation committees instead of self-selected aggregators**
>
> - **The question.** Who turns the signatures of a committee into one proof, and how are those validators chosen?
> - **The options.** (a) Secret self-selection with a signature, as with BLS today. (b) A small aggregation committee
>   sampled by the protocol and written into the state (PQ-Gasper: 4 per committee). (c) Volunteers with strong
>   hardware who announce themselves (EIP-8292; the lean devnets configure them by hand). (d) Block builders, who
>   already have strong machines and a reason to produce good blocks.
> - **The choice and the reason.** The `pq` branch chose (b) on 17 November 2026. Option (a) is not available: a
>   hash-based signature is not unique, so a validator could search for a signature that makes it an aggregator. The
>   small number follows from the cost of proving. EIP-8530 (text of 3 December 2026) adds the reason for assigning
>   them: "Self-selection cannot provide this, since with a target of four it would regularly leave a committee
>   without an aggregator. Aggregators are instead assigned through aggregation committees, which guarantee four per
>   committee."
> - **If we had chosen differently.** With (a), had it been possible, aggregators would stay unknown until they
>   publish, which protects them from targeted attacks. In (b) they are public in advance. An attacker who takes 4
>   known machines offline for about 6 seconds (from the vote deadline at 3 s to the last broadcast at 9 s) silences a
>   whole committee for that slot. With (c) and (d) the hardware question is solved, since only willing and capable
>   nodes aggregate, but the protocol then depends on a role that it does not select, and it must be shown that these
>   parties cannot delay or censor votes. For this reason the post-quantum networking session at the Cambridge
>   workshop asked whether a further committee is needed that attests that the aggregate proof was published in time
>   for the next proposer. Option (b) with balance-weighted sampling also means that the largest operators aggregate
>   most often. They can afford the hardware, but small validators will sometimes be selected too and must be able to
>   prove in time.
> - **Status.** Specified in the `pq` branch (a feature branch, in no fork). PQ Orbit in Izar has no aggregators at
>   all, so the question returns only with a later fork. EIP-8453 in the `pq` branch keeps aggregation committees of 4
>   for finality votes, and its text still says "*TODO*: Specify aggregator selection for head votes." EIP-8292 is a
>   draft. The breakout call of 24 November 2026 discussed a separate aggregator role and postponed it.

> **Design decision: remove sync committees in the post-quantum fork**
>
> - **The question.** Should the light-client protocol of Altair, in which 512 validators sign every block header,
>   survive the change of signatures?
> - **The options.** (a) Keep it with hash-based signatures and a proof per slot. (b) Remove it and design a
>   replacement later.
> - **The choice and the reason.** (b), in every design of this chapter. With BLS the 512 signatures cost 160 bytes in
>   each block (a 64-byte bitfield and one 96-byte aggregate signature). With hash-based signatures they would be a
>   second aggregation pipeline in every slot, for a service that consensus itself does not need. EIP-8530 (text of 3
>   December 2026) says that the signatures "would add about 1.2 MB to each block, or require a second STARK proof
>   competing with attestations for prover capacity, solely to serve light clients". EIP-8390 adds two reasons that have
>   nothing to do with quantum computers. The committee "is not slashable", so a corrupted one can sign a false header
>   "and lose nothing". And "Proving Casper FFG finality over the full active validator set now fits within one epoch on
>   a single GPU", so a better light client is possible.
> - **If we had chosen differently.** Keeping it would add 512 × 2,264 = 1,159,168 bytes, about 1.2 MB, of
>   signatures per slot, or one more proof to produce and carry. In Izar these signatures alone would be twice as large
>   as those of all attestations of a slot (Section 31.6.4). Removing it has a real price: until a replacement exists,
>   there is no trust-minimised light client for the consensus layer, and bridges and wallets that rely on sync
>   committees stop working.
> - **Status.** Scheduled for Izar (EIP-8390) and specified in `specs/izar/`; also removed in the `pq` branch. The
>   `syncnets` field disappears from `MetaData` and from the node record, with a new `GetMetaData` version 4. No
>   replacement is part of Izar; Section 31.6.6 names the proposal.

### 31.4.5 The load of PQ-Gasper, step by step

We now compute the three numbers of Section 31.1 for PQ-Gasper. The inputs are the constants of the draft and the
786,795 validators of 18 November 2026. On 23 December there were 679,424, and with them all votes would be 51.1 MB
instead of 59.2 MB. The arithmetic is ours; the draft does not state it.

**Step 1: the burst.** One unaggregated attestation is 16 bytes of indices, 128 bytes of vote data and a 2,264-byte
signature: 2,408 bytes, ten times the 240 bytes of today. There are about 24,600 per slot.

```text
network:     24,600 × 2,408 B  ≈ 59.2 MB per slot     (today with BLS: 5.9 MB)
per subnet:  24,600 / 16       ≈ 1,540 attestations
             1,540 × 2,408 B   ≈ 3.7 MB per slot      (today: 92 kB)
deadline:    3 s into the slot
```

With one million validators, the number that many design documents assume, a committee has about 1,950 members and a
subnet carries about 4.7 MB per slot.

What does 3.7 MB mean for the home node? In a gossip mesh a node receives each message from one peer and passes it on
to several others; Chapter 19 showed that a node typically uploads a few copies of every message. Assume four, the low
end of Table 19.3 for small messages. The corrected model gives up to 7-8, and simulations of 2.4 kB votes measured
4.2-5.5 copies per message (Chapter 36), so these figures are lower bounds. Then Bob's node uploads about 14.8 MB in
every slot for each subnet that it relays. The branch asks every node to relay one subnet (`SUBNETS_PER_NODE_PQ = 1`);
today it is two (Chapter 21). Averaged over the slot, one subnet is 9.9 Mbit/s, half of his line, before any aggregate
or block. And the messages do not arrive evenly. Validators attest when they have seen the block, so most of the
3.7 MB of a subnet appears within a second or two before the deadline. To forward 14.8 MB in two seconds Bob would
need about 59 Mbit/s of upload. He has 20. A simulation of one such subnet on gossipsub agrees (Chapter 36); it was
run with 2,404-byte signatures, 6 % larger than today's, so its result applies almost directly. In the worst slot only
23 % of the home nodes on 50/15 Mbit/s lines and 53 % of those on 50/25 lines held every signature in time. To pass, a
home node needed about 100 Mbit/s down and 75-100 Mbit/s up on an almost loss-free line.

**Step 2: the compression time.** There are 16 committees with 4 aggregators each, so up to 64 proofs are produced per
slot. An aggregator collects the signatures of its committee, about 1,540, until its cut-off (4.8 to 6.6 s). It then
has exactly 2.4 seconds to prove them before its broadcast time. Two published measurements show how the proving time
fell. EIP-8292 (June 2026) reports 2.6 seconds on 16 cores, 3.7 seconds on 8 cores and 11.0 seconds on 2 cores to
prove 1,000 signatures of the generation-1 scheme. Scaled to a committee of about 1,540, that is about 4 seconds even
on 16 cores, so in June this step did not fit. The benchmark page of the proving software (leanVM, commit `f8e8dad18`,
15 December 2026) measures the current 2,264-byte signature on four machines. With 8 threads they prove 1,300
signatures in 0.94 to 1.59 s, and with 4 threads in 1.51 to 2.47 s (Chapter 27 gives the tables). Scaled by 1,540 /
1,300, one committee takes about 1.1 to 1.9 s with 8 threads, which fits the 2.4-second window on all four machines.
With 4 threads it takes about 1.8 to 2.9 s, and two of the four machines miss the window (our estimates).

**Step 3: the result.** Up to 64 proofs go on the global aggregate topic. The first call of the working group on the
post-quantum consensus layer, on 17 November 2026, assumed about 100 KiB per proof, estimated the total at about
6.25 MiB per slot, and recorded it as the main open bandwidth problem. The 100 KiB per proof is the call's own
assumption (its notes, forkcast `pqcl/2026-11-17_001`). The leanVM README of 22 December 2026 measures 252 KiB for a
proof of 1,300 signatures, a little less than one committee (Chapter 27). With that size 64 proofs are 64 × 252 KiB =
15.75 MiB per slot, 2.5 times the call's estimate. The draft relies on the aggregators to cut this down: they take
turns, and one that has nothing to add stays silent. A committee that received all its votes on time then sends one
proof, not four. Then the proposer of slot N+2 merges one proof per committee into the block's single proof. Potuz, a
developer of the Prysm client, writes in his post of 9 November 2026 that "The final STARK recursion can take between
2 and 3 seconds", and that "the CL block will take at least 300KB just for the attestation STARK". The call of 17
November estimated 2 to 2.5 seconds for this 16-to-1 merge. The leanVM benchmark of 15 December measures 1.19 to 1.88
seconds with 8 threads, for a merged proof of 358 KiB. With the two-slot inclusion delay the proposer has 15 to 16.8
seconds between the broadcasts and its block, so the merge is no longer the tight step. Today's beacon block is mostly
its execution payload, which averaged about 79 KiB compressed in October 2026 (Chapter 1); Potuz speaks of "150KB
blocks" for today.

Put the three steps on the time line. It spans more than one slot:

Figure 31.2 - PQ-Gasper in 12-second slots (sizes for 786,795 validators and 2,264-byte signatures; branch pq,
December 2026)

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
    votes due, 59.2 MB on 16 subnets       :crit, milestone, 3000, 3000
    section Aggregators
    cut off in turn                        :4800, 6600
    prove, 2.4 s each                      :4800, 9000
    up to 64 proofs sent                   :7200, 9000
    section Slot N+1
    fork choice counts the votes of slot N :12000, 15000
    section Slot N+2
    block N+2 includes slot N              :milestone, 24000, 24000
```

The votes of slot N are 3.7 MB on each of the 16 subnets. The aggregators cut off between 4.8 and 6.6 s and send
between 7.2 and 9.0 s: up to 64 proofs, up to 16 MiB on one topic. Each aggregator proves for 2.4 s between its
cut-off and its broadcast, so the proving bar covers all four positions, from 4.8 to 9.0 s. The bar in slot N+1
runs from its start (12 s) to the votes of its attesters (15 s), the time in which the fork choice of slot N+1 counts
the votes of slot N. Block N+2, at 24 s, carries one merged proof for slot N (at least 358 KiB; limit 1 MiB).

How much does Bob upload in the whole slot? With four copies, the votes of his subnet are 14.8 MB and the block is 1.5
MB. An aggregate is a proof of 252 KiB and about 2.6 kB of signature and vote data. Four copies of all aggregates are
between 16.7 MB (one per committee) and 66.7 MB (all four). The sum is 33.0 to 83.0 MB, or 22 to 55 Mbit/s on average,
on a line of 20 (Chapter 28, Table 28.3). He also receives a lot. Csaba Kiraly counted
what a node with 8 data columns must receive at least, if every message arrives only once. His result is 9.47 MB per
slot for PQ-Gasper with one aggregate per committee, against 2.1 MB for today's rules with the same payload ("What a
node must receive in a post-quantum slot", 23 December 2026; 736,480 validators, a median payload scaled to a gas
limit of 200 million).

Nothing in this picture is impossible in principle. But every stage is close to its limit at the same time, and
the limits are those of home connections and ordinary machines. The inclusion delay relieved the proposer. The
tight step is now the fork choice: it needs the aggregates of slot N by the start of slot N+1 (12 s), and before
the attesters of N+1 vote (15 s). This is why the question "is PQ-Gasper viable?" is answered by measurement, not by
reading the specification. The first answer of this kind is a simulation of one subnet, not yet a measurement on
a real network (Chapter 36). On today's gossipsub, home nodes cannot carry the 1,600 votes per subnet of 800,000
validators. Every class of node passes up to about 300. Those runs used 2,404-byte signatures, 6 % larger than the
current ones. The first devnets with 16 committees per slot ran in December, with 65,536 validators (Section 36.8.9).

The missing answer is one reason for the decision of 22 December. PQ-Gasper needs a proof system that is fast, audited
and implemented in every client before the first post-quantum vote can be counted. PQ Orbit needs none.

## 31.5 PQ-DC: move the large broadcast off the critical path

**PQ-DC** is decoupled consensus (EIP-8453) with the post-quantum cryptography of PQ-Gasper.

> **Status (23 December 2026).** PQ-DC is specified with open TODOs, and it is **not scheduled**. It is the long-term
> research line. It was a rival of PQ-Gasper for the first post-quantum fork, and that fork will carry neither
> (Section 31.6). Some developers would like to go from PQ Orbit directly to PQ-DC, others by way of an aggregating
> Gasper. No fork is chosen for any of these steps.

Its first text was the branch `pq-dc`, in the same folder as PQ-Gasper. It consists of one large commit by terence, a
developer of the Prysm client, dated 17 November 2026 and titled "Replace PQ-Gasper with decoupled consensus in the PQ
specs". The commit message is the shortest summary of the debate of that month:

> Port EIP-8453 from the `decoupled-consensus` branch into the PQ feature, so the PQ upgrade uses the finality
> gadget and head votes in place of the combined LMD-GHOST and Casper FFG attestation. The aggregation load of
> PQ-Gasper looks infeasible within a slot.

On 29 November 2026 Mikhail Kalinin added EIP-8453 to the `pq` branch itself (commit `241e84f`, "Add EIP-8453 decoupled
consensus on top of PQ"), in the folder `specs/_features/eip8453/`. There it does not replace PQ-Gasper. It is a
separate fork after it: "EIP8453 activates decoupled consensus on a PQ chain. Validators and builders retain their PQ
registrations, keys, balances and pending execution requests." The fork has its own version (`EIP8453_FORK_VERSION =
0xe1000000`) and its own upgrade function, `upgrade_to_eip8453(pre: pq.BeaconState)`; no epoch is set. In this chapter,
PQ-DC means this folder at commit `4aa9b2e` (15 December 2026). It starts from the state of PQ-Gasper, not from the
state of Izar, so it would have to be adapted before it could follow PQ Orbit.

### 31.5.1 What it takes from each parent

From PQ-Gasper it keeps everything about the cryptography. That means the 2,264-byte signatures,
the leaf rule of Section 31.4.2 and the commitment-based randomness. It also means the single proof per block,
the removal of sync committees, key registration and the exit of unregistered validators. Since it is a fork on top of
PQ, it inherits these by construction.

From EIP-8453 it takes the whole protocol of Section 31.3: the head votes, rounds of 8 slots, 2,048 attestation
committees per round, heights, pending finalities, locks. Beacon committees are removed, and the legacy
attester-slashing operation of the BLS branch (for Casper FFG votes made before the fork) is left out. Aggregation
committees of 4 stay, now to aggregate finality votes.

Three details show how the two parents were joined.

*The round of a finality vote.* A validator attests once per round, not once per epoch. The attestation carries an
unsigned field `round`, so that a node can compute the committee.

*The leaves.* Head votes and finality votes are signed at any unused leaf, as in PQ-Gasper. A validator uses more
leaves: one per round of 96 seconds and one per head vote, instead of one per epoch.

*The proof in the block.* The block's single proof covers "attestation statements followed by head vote
statements". The declarations of Section 31.3.1 add no statements: "Fork choice accepts a declaration only if it
holds the signed vote." For rewards and builder payments the block also includes head votes. They carry one
`HeadVoteCredential` per distinct voter, up to 1,024 per block: the validator index and the voter's `VRFProof`,
1,328 bytes.

On the network, the topics `beacon_attestation_{subnet_id}` and `beacon_aggregate_and_proof` are deprecated. Two
topics replace them. The first is the global topic `head_vote`. A node forwards a head vote of the current or the
previous slot, at most "two distinct valid vote data values per validator and slot, so one equivocation can
propagate". It rejects a vote with an invalid opening of the secret, ignores a vote that wins no ticket in its
view, and rejects a bad signature. The second is `attestation_{subnet_id}` on 16 subnets: one attestation per round
and validator, whose `round` must match the slot of its committee. The handshake message `Status` reports the
finalised slot instead of the finalised epoch.

The text of 15 December has three TODOs in its introduction: "Specify how the signatures of head votes are
proven", "Specify how `AttestationProof` fits attestations aggregated over multiple slots", and "Specify aggregator
selection for head votes". The topics for aggregated head votes and aggregated attestations exist only as
placeholders.

> **Design decision: decoupled consensus inside the post-quantum fork, or as a fork after it**
>
> - **The question.** When decoupled consensus is written with post-quantum signatures, is it one fork with them, or a
>   step after them?
> - **The options.** (a) One fork that changes signatures and protocol together (`pq-dc`, 17 November 2026). (b) First
>   the signatures with a protocol close to Gasper, and decoupled consensus as a separate later fork (`pq` since 29
>   November: `upgrade_to_eip8453(pre: pq.BeaconState)`). (c) Decoupled consensus with BLS first.
> - **The choice and the reason.** (b). The repository had this order since 29 November, and the decision of 22
>   December confirmed it: Izar changes the signatures and limits the voters, but it keeps the coupled vote of Gasper.
>   The merged text of EIP-8530 gives the argument for leaving the consensus protocol unchanged in the signature fork:
>   "This keeps its scope narrow and allows the migration to be specified, implemented, and tested on its own." Option
>   (c) was rejected at ACDC #191 (Section 31.3.3).
> - **If we had chosen differently.** With (a), the first post-quantum fork would wait for the least mature parts of
>   decoupled consensus: the proof of head votes, multi-slot aggregation and the aggregate topics, all still TODO on
>   15 December. In return clients would build only one new protocol. With (b) they build PQ Orbit first and replace
>   parts of it later (our reading). With (c) the network would first carry BLS head votes, and the signatures would
>   have to change a second time.
> - **Status.** The first step is Scheduled (Izar with PQ Orbit). The step to decoupled consensus is specified as a
>   feature of the `pq` branch, with TODOs, and is in no fork.

### 31.5.2 The load of PQ-DC, step by step

Again the arithmetic is ours, from the constants.

**The critical path: head votes.** We build a `HeadVoteMessage` from its fields in the `pq` branch:

```text
validator_index      ValidatorIndex                         8 B
data                 HeadVoteData: slot 8 + root 32
                     + payload_status 1                     41 B
signature            XMSSSignature                       2,264 B
proof                VRFProof: 33 × 40 B                 1,320 B
HeadVoteMessage                                          3,633 B
```

A validator that wins several tickets still sends one message, so 512 expected tickets give at most about 512 messages.

```text
head votes:  512 × 3,633 B ≈ 1.86 MB per slot, one global topic, due at 3 s
compare:     PQ-Gasper puts 59.2 MB before the same deadline
```

The critical path is about 32 times lighter than in PQ-Gasper (59.2 / 1.86). It needs no proof before the votes
can be used: a node checks each signature and each opening by itself and counts the vote. The opening costs bytes:
without it, 512 votes would be 512 × 2,313 B ≈ 1.18 MB. If the expected number of tickets were 256, the load would
be about 0.93 MB. The opening also costs a packet. A head vote of 3,633 bytes needs three packets on an ordinary
1,500-byte path, while a PQ-Gasper vote needs two (Chapter 28, Section 28.8.5).

It is still not small. The topic is global, so every node carries all of it. With the same assumption of four
uploaded copies, Bob's node uploads about 7.4 MB of head votes per slot, 5.0 Mbit/s on average, again concentrated
before the deadline. That is a quarter of his line. For comparison, 1.86 MB is about 23 times today's average compressed
execution block of about 80 KiB. The block adds its own copy of the openings: one credential of 1,328 bytes per distinct
voter, about 512 × 1,328 B ≈ 0.68 MB per block. Whether head votes must be proven or can stay as a list of signatures
in the block is still one of the TODOs.

**Off the critical path: finality votes.** One eighth of the validators vote in each slot. An FG
`SingleAttestation` in the `pq` branch:

```text
committee_index      CommitteeIndex                         8 B
attester_index       ValidatorIndex                         8 B
data                 AttestationData: target 40
                     + timeout 1 + finality 40              81 B
signature            XMSSSignature                       2,264 B
round                Round                                  8 B
SingleAttestation                                        2,369 B
```

A target and a finality checkpoint are each a height of 8 bytes and a root of 32.

```text
finality votes:  786,795 / 8 ≈ 98,300 per slot
                 98,300 × 2,369 B ≈ 233 MB per slot
per subnet (16): 6,150 × 2,369 B ≈ 14.6 MB per slot, about 9.7 Mbit/s
                 without pause
```

This is four times the votes of PQ-Gasper and about 3.9 times its bytes (233 / 59.2). With one million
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

Table 31.2 - Finality votes in the specification and in the PQ-DC networking strawman

| | Specification (`pq`, `eip8453`) | Networking strawman (proposal, 4 December 2026) |
|---|---|---|
| Round | 8 slots (`SLOTS_PER_ROUND`) | 32 slots (decided by Vonlanthen for the design) |
| Vote subnets | 16 | 64 (decided), each node backs 2 |
| Votes per slot, 786,795 validators | about 98,300 | about 24,600 |
| Votes per slot, 1,000,000 validators | 125,000 | 31,250 |
| Votes a node carries per slot, 1,000,000 validators | 7,813 (one subnet, `SUBNETS_PER_NODE_PQ = 1`) | 977 (two subnets) |
| Bytes a node carries per slot, at 2,369 B | 7,813 × 2,369 B ≈ 18.5 MB | 977 × 2,369 B ≈ 2.3 MB (strawman: 2.45 MB at 2,509 B) |
| Time to finality | about 3-4 min | 774 s at 95 % participation, 1,047 s near 2/3 (agents' estimate) |

At 32-slot rounds a validator votes for finality as often as in Gasper today, once every 32 slots. Near two thirds
participation the agents' estimate is even slower than the 954 s that they give for Gasper. The strawman therefore
adds a fast path outside the specification. Chapters 36 and 37 discuss its broadcast layer.

Here the two designs must be compared with care. PQ-DC does not send fewer bytes. It sends *more* bytes, and takes
the deadline away from most of them. Its claim is that bytes without a deadline are cheap and bytes with a
3-second deadline are expensive. Without a deadline, finality votes can be collected by nodes with good
connections, aggregated in several steps and over several slots, and included in a block whenever a proof is ready.
A validator that has voted for the target of a height sends nothing more until the target changes. Potuz puts it this
way:
"Decoupled consensus solves both compute and bandwidth by simply moving the big broadcast out of the hot path. Weak
validators do not need to include and aggregate finality attestations right away, and we can get a stable chain by
broadcasting 512 votes instead of the current 30K."

But the numbers above also show what the TODO list of the specification hides. A subnet that carries 9.7 Mbit/s
without pause is not a subnet in which home nodes can relay. The finality pipeline of PQ-DC works only if raw votes
travel a short distance to an aggregator and proofs travel the rest of the way. Who those aggregators are, how
votes of different slots are combined, and how the network carries them: these are not details to be filled in
later. They are the design. Payment is specified (Section 31.3.2), and the strawman is the first written proposal for
the rest. Kiraly's count shows the size of the open part. A node must receive at least 19.0 MB per slot under EIP-8453,
even if no finality aggregate reaches it. If one finality aggregate per committee travelled on a global topic, it would
be 85.8 MB.

## 31.6 PQ Orbit: the design that was chosen

### 31.6.1 The idea and its status

PQ-Gasper compresses the votes. PQ-DC moves them away from the deadline. **PQ Orbit** does neither. It asks fewer
validators to vote in an epoch, so few that their signatures can travel and be stored as they are.

The idea fits into five sentences. In each epoch only 8,192 validators vote. The 7,168 largest of them form the
**core**; they vote in every epoch, and their votes decide the fork choice and finality. The other 1,024 form the
**orbit**; they are drawn by lot from all remaining validators, anew for each epoch, and are paid more for each vote.
Core and orbit together are the **attesting set** of the epoch. Everybody, also a validator that does not vote now,
can still be chosen to propose a block.

So a slot has 8,192 / 32 = 256 votes instead of 24,600. There is no aggregator, no proof and no aggregate topic. The
proposer copies the signatures into its block. Caspar Schwarz-Schilling of the research group Ethlabs described the
design as an attempt "to remove that dependency on LeanVM", the proof system of Chapter 27 (ACDC #194, 22 December
2026, 00:28:15).

The rest of the protocol is Gasper. Slots have 12 seconds and epochs have 32 slots. The vote still names a head, a
source and a target. The deadlines are those of Gloas (Chapter 16).

> **Status (28 December 2026).** **Scheduled** for the fork **Izar**. The consensus-layer developers chose PQ Orbit as
> its main feature on 22 December 2026 (ACDC #194). Ben Edgington, who chaired the call, said: "PQ orbit, we're going to
> adopt it as Izar. headliner, we will SFI it today" (01:05:54; SFI means Scheduled for Inclusion). He added: "It
> doesn't mean that it's necessarily in its final form." The specification was merged on the same day, in `specs/izar/`
> of the consensus specifications. Izar has no date. It comes after Hegotá, which has no date either.

Izar consists of five EIPs. EIP-8558 is PQ Orbit itself. EIP-8530 changes the signatures and the RANDAO. EIP-8561 raises
the maximum effective balance to 8,192 ETH. EIP-8390 removes the sync committees. EIP-8148 gives each validator its own
balance above which rewards are paid out, the sweep threshold. It is set by the registration of the key or by the
deposit, and it cannot be changed later. This section describes the specification at commit `b756863` of 25 December
2026. The text of EIP-8558 is a week older and has other numbers: a core of 6,144, an orbit of 2,048 and a smaller
signature. It also has another budget for entering the core, and no separate limit for orbit votes in a block. A pull
request that updates it is open (EIPs #12933). Where the two differ, the specification counts.

> **Design decision: PQ Orbit instead of PQ-Gasper for the first post-quantum fork**
>
> - **The question.** Should the first fork with post-quantum signatures wait for aggregation by proofs, or limit the
>   number of voters so that it needs none?
> - **The options.** (a) PQ-Gasper: every validator votes in every epoch, and proofs compress the votes (Section
>   31.4). (b) PQ Orbit: 8,192 voters per epoch and no proofs. (c) The same limit without the orbit: only the largest
>   validators vote, and all others are paid without voting.
> - **The choice and the reason.** (b), at ACDC #194 on 22 December 2026. Nobody on the call objected in principle. The
>   reason is time and risk. Caspar Schwarz-Schilling said that PQ-Gasper keeps all properties of today, at the cost of
>   a "big new piece of technology" with "timeline uncertainty", and that the authors do not want it as a dependency "on
>   the critical path" (00:41:39 to 00:44:26). The forum post that proposed PQ Orbit (10 December) expected PQ Orbit
>   about one quarter earlier than PQ-Gasper. PQ Orbit also changes little on the network, and it is known: it is Gasper
>   with a different choice of the voters.
> - **If we had chosen differently.** With (a), the whole stake would stay behind finality. But the fork would wait
>   until a new proof system is fast, audited and built into every client, and until the network can carry the load of
>   Section 31.4.5. In that time a quantum computer could forge BLS signatures. With (c) there would be no lottery and
>   no variance of rewards. But most validators would be paid for doing nothing, and nobody could see if their nodes
>   run. The participant danny called the vote of the orbit "a proof that you are online, and you're running a full
>   node" (01:05:21).
> - **Status.** Scheduled for Izar. The EIP calls itself "an interim design that can ship before proof aggregation is
>   ready and is to be replaced once it is". No later fork is chosen (Section 31.6.6).

### 31.6.2 The core and the orbit

**When the set is fixed.** The beacon state holds three attesting sets: those of the previous, the current and the
next epoch (`ATTESTING_SET_EPOCHS = 3`). At the end of epoch E the state transition computes the set of epoch E+2. A
validator therefore learns its duties at least one whole epoch, 6.4 minutes, in advance, as today.

**Who can be in it.** The **candidates** are all validators that are active in that epoch and not slashed. Figure 31.3
shows how they are divided.

Figure 31.3 - How the attesting set of one epoch is made, and what it does

```mermaid
flowchart TD
    C["<b>all candidates</b><br/>active, not slashed"]
    C --> R["rank by effective<br/>balance; ties by a<br/>hash of the epoch"]
    K["<b>CORE</b><br/>7,168 seats<br/>stay from epoch<br/>to epoch"]:::shown
    R -->|"the highest ranks,<br/>slowly (budget)"| K
    R -->|"all others"| L["a lottery without<br/>regard to balance"]
    L -->|"drawn anew<br/>each epoch"| O["<b>ORBIT</b><br/>1,024 seats"]
    K --> S["<b>attesting set</b><br/>8,192 votes per epoch<br/>= 256 per slot"]
    O --> S
    K -.-> F["fork choice<br/>and finality"]
    S --> B["signatures in<br/>the next block;<br/>rewards"]
    classDef shown stroke-width:4px
```

The core (thick border) is filled by rank and changes slowly. The orbit is filled by lot and changes completely in
each epoch. Both vote in the same way, but only the votes of the core reach the fork choice and finality (dotted
arrow).

**The core.** The rank of a validator is its effective balance: more ETH, better rank. Many validators have the same
balance, for example exactly 2,048 ETH. Among them a hash of the epoch's random seed and the validator's index
decides. The seed changes in each epoch, so the order among equal validators changes too.

The core is not just the 7,168 best ranks of each epoch. If it were, a large part could change at once, and that
would be dangerous. Finality is safe because two quorums of two thirds always have at least one third of the voters in
common. If the set of voters changes quickly, the common part shrinks, and two conflicting blocks could be finalised
without anybody being slashed (Chapter 15). The specification therefore limits how fast the core can change. It has
five rules.

1. **A member stays as long as it is active** and no entrant displaces it (rule 3). A slashed member can stay until
   its exit epoch. A member that is no longer active frees its seat.
2. **The target** is the list of the 7,168 best ranks among the members and the candidates that are not already
   exiting. A validator on this list that is not yet a member is an **entrant**. Entrants are served in the order of
   their rank.
3. **An entrant pays from a budget.** Taking a free seat costs its own effective balance. If no seat is free, the
   entrant displaces the member with the lowest rank, and the cost is its own balance plus twice the balance of the
   displaced member. The specification gives the reason for the factor two: "a leaving validator moves the quorum
   twice as much as an entering one".
4. **The budget** grows in each epoch by the exit churn limit. This is the stake of the attesting set divided by
   32,768, but at least 128 ETH. The first entrant that cannot be paid stops the process, and the rest of the budget
   is kept for the next epoch. If nobody waits, the rest is lost. A departure adds nothing to the budget.
5. **During an inactivity leak nobody enters** the core, unless it is empty. The budget does not grow in these epochs;
   what was saved before the leak stays.

**The orbit.** All candidates that are not in the core go into the lottery. The specification shuffles them and takes
the first 1,024. The effective balance plays no role here: a validator with 32 ETH has the same chance as one with
2,000 ETH. The next epoch draws again.

> **Example.** *A small attesting set.* Suppose the core had 3 seats and the orbit 2. There are eight validators: A
> with 8,192 ETH, B with 4,096, C with 2,048, and D, E, F, G, H with 32 each. The core is A, B, C. The orbit is
> drawn from D, E, F, G, H, so each of them votes in 2 of 5 epochs on average.
>
> Now D receives stake from a consolidation and has 4,096 ETH. The three best ranks are A, B and D. So D is an
> entrant, and C has the lowest rank. The price is 4,096 + 2 × 2,048 = 8,192 ETH. We take the budget from a realistic
> network: with 26.6 million ETH in the core and 0.08 million in the orbit the churn limit is 814 ETH per epoch. After
> 10 epochs 8,140 ETH are saved,
> which is not enough. In epoch 11 the budget is 8,954 ETH. D enters, and C leaves the core. The remaining 762 ETH are
> lost, because no other entrant waits. From then on C takes part in the lottery, with the same chance as E.
>
> During the 11 epochs, about 70 minutes, D was in the lottery too. No validator was without a chance to vote.

The rules also make equal validators take turns. Suppose C had been displaced by another validator with 2,048 ETH that
had the better hash in this epoch. That costs 2,048 + 2 × 2,048 = 6,144 ETH, or about 7.5 epochs of budget. On a
network where thousands of validators with 2,048 ETH compete for seats, somebody always waits, so the budget is always
used. The result is one such exchange about every 48 minutes, 30 per day (our arithmetic). This is slow, but it never
stops. Francesco D'Amato, an author of the EIP, said: "there's never a state where the core is, like, frozen somehow"
(ACDC #194, 00:55:29).

### 31.6.3 What counts and what is paid

A vote of the core and a vote of the orbit look the same on the network. They differ in their effect.

Table 31.3 - What the votes of core and orbit are used for (`specs/izar/`, 22 December 2026)

| Use | Core | Orbit |
|---|---|---|
| Justification and finality | yes: target votes of the core against the total balance of the core | no |
| Fork choice (LMD-GHOST), proposer boost, fast confirmation | yes: the latest vote of each member of the core | no |
| Builder payment (enough votes for the block in its slot, Chapter 16) | yes | yes |
| Included in a block and paid | yes | yes, at most 128 per block |
| Slashable for two conflicting votes | yes | yes |
| Eligible for the payload timeliness committee of its slot | yes | yes |

**Finality.** A checkpoint is justified when target votes of the core reach two thirds of the core's total balance.
The votes are those of the core of the checkpoint's epoch; the total is always the balance of the core of the current
epoch. A slashed member counts in the total, but its vote does not count. The stake outside the core does not appear
in the calculation, neither above nor below the line.

**Fork choice.** A node takes the core from the state of the justified checkpoint and counts the latest message of
each member that is not slashed. This message can also be a vote that the member cast earlier as part of the orbit.
The proposer boost stays at 40 % of the weight of one slot, but this weight is now that of the core.

**Proposers** are not affected. The protocol draws them from all candidates by effective balance, as before. The EIP
rests its argument about censorship on this: "Censorship resistance at the level of proposers depends on who proposes
blocks, not on who attests."

**Rewards.** The rule is that a validator should earn the same per ETH, in the core or outside it. Today's rewards are
built from a **base reward** for each ETH of effective balance (Chapter 15). PQ Orbit keeps this and changes two
things.

- The base reward is computed from the stake of *all* active validators, not only of the attesting set. If it used the
  attesting set, the reward per ETH would grow, because it falls with the square root of the stake.
- A validator in the orbit votes rarely, so each of its votes counts for many epochs. Its rewards and penalties for
  source, target and head are multiplied by the number of candidates outside the core, divided by the size of the
  orbit.

A validator outside the attesting set earns and loses nothing for votes in that epoch. The weights also change a
little. The sync committee is gone, and its 2 of 64 parts go to source and head: source 15, target 26, head 15,
proposer 8. As today, a missed head vote has no penalty.

> **Example.** *One vote per day.* Take 44.4 million ETH of active stake and 200,000 candidates outside the core. The
> base reward is 10⁹ × 64 / √(44.4 × 10¹⁵) ≈ 303 gwei per ETH and epoch. A validator with 32 ETH has a base reward of
> 9,696 gwei. A complete vote brings (15 + 26 + 15) / 64 of it: 8,484 gwei.
>
> The factor of the orbit is 200,000 / 1,024 ≈ 195.3. So the validator is drawn once in about 195 epochs, 20.8 hours,
> and each duty pays 195.3 × 8,484 gwei ≈ 0.00166 ETH. That is exactly what it would earn in 195 epochs with a vote in
> each. A member of the core with 2,048 ETH earns 0.106 ETH in the same time, which is 64 times as much for 64 times
> the stake.
>
> Now the validator is offline when its turn comes. It loses the reward, and it pays the penalties for source and
> target: 195 × 9,696 × 41 / 64 gwei ≈ 0.00121 ETH. One missed slot costs as much as 20.8 hours offline cost a core
> member with the same balance. (Our arithmetic. It assumes that nearly all others vote.)

The proposer that includes the vote of an orbit validator is paid with the same factor. Otherwise a proposer would
prefer votes of large validators.

Two rules keep the factor from doing harm. The penalties of an inactivity leak are not multiplied, and the inactivity
score of a validator outside the core changes only in epochs in which it is in the orbit. And a slashed validator pays
its flag penalties without the factor, because it pays them in every epoch.

> **Design decision: an orbit that votes but does not count**
>
> - **The question.** The orbit signs, sends and is paid. Should its votes also count for the fork choice and
>   finality?
> - **The options.** (a) Count them like the votes of the core. (b) Include and pay them, but count only the core. (c)
>   Have no orbit (option (c) of the previous box).
> - **The choice and the reason.** (b). Counting is complicated, and it would add little. The orbit changes completely
>   in each epoch. To count for finality it would have to "rotate slowly under a churn limit of its own", which would
>   raise "the variance of their rewards and offline penalties" (EIP-8558). The gain is small, because 1,024
>   validators drawn by lot hold little stake. The forum post estimates it at 83,000 to 370,000 ETH, against at least
>   26.6 million in the core. D'Amato wrote in the chat of ACDC #194: "Counting it significantly complicates things
>   (particularly in the fork-choice) for ~0 gain" (00:42:53).
> - **If we had chosen differently.** With (a), small validators would have a voice in every decision, but a tiny one,
>   and the safety argument of finality would need new rules. With (b), critics see a vote without meaning. Anders
>   Elowsson called it "a bit like paper voting" (01:04:14). A dishonest operator could also copy what others vote,
>   without running a node of its own; Dima Gusakov of Lido pointed this out in the chat (01:05:54 and 01:06:01).
> - **Status.** Scheduled for Izar as (b).

### 31.6.4 The block and the network, step by step

We follow the votes of slot N. Figure 31.4 has the time line; compare it with Figure 31.2.

Figure 31.4 - PQ Orbit in 12-second slots (a full attesting set, 2,264-byte signatures; `specs/izar/`, December 2026)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 3second
    section Slots
    slot N                                :0, 12000
    slot N+1                              :12000, 24000
    section Block N
    block N starts to spread (0.59 MB)    :milestone, 0, 0
    section Votes
    256 votes due, 0.62 MB on one topic   :crit, milestone, 3000, 3000
    every node checks and counts them     :3000, 12000
    section Payload
    32 timeliness votes due               :milestone, 9000, 9000
    section Block N+1
    carries the 256 signatures of slot N  :milestone, 12000, 12000
```

The votes are due at 3 s, as in every design here. Nothing has to be proved, so they can be used at once: every node
sees all of them and counts those of the core. The next block, at 12 s, already carries their signatures.

**Step 1: sign and send.** The protocol shuffles the attesting set of an epoch, core and orbit together, into 64
committees of 128, two for each slot. So the number of orbit votes in a slot varies around 32. A voter signs its
attestation at an unused leaf and publishes one `SingleAttestation`. Both committees of a slot use the same topic,
`beacon_attestation_0` (`ATTESTATION_SUBNET_COUNT_IZAR = 1`). Every node subscribes to it.

**Step 2: check and forward.** A node accepts one valid vote per validator and target epoch, and forwards it. It
checks the signature by itself. Nobody aggregates: the topic `beacon_aggregate_and_proof` is removed.

```text
votes per slot:  8,192 / 32 = 256  (on average 224 core + 32 orbit)
one vote:        SingleAttestation                          2,408 B
network:         256 × 2,408 B = 616,448 B ≈ 0.62 MB per slot, one topic
deadline:        3 s into the slot
compare:         today 5.9 MB on 64 subnets, PQ-Gasper 59.2 MB on 16
```

**Step 3: pack the block.** The proposer of slot N+1 groups the votes with equal data. Each group becomes one
`Attestation`, which contains a bitfield, the vote data and the list of signatures, one per voter in the order of the
validator index. The block has four limits:

- at most 16 attestations (`MAX_ATTESTATIONS_IZAR`);
- at most 1,024 signatures in attestations and attester slashings together (`MAX_ATTESTATION_SIGNATURES_PER_BLOCK`);
- at most 128 of them in attester slashings, which Izar allows again (EIP-8560 switches them off from 7 January 2027 to
  Izar);
- at most 128 votes of the orbit.

Nodes check the limits on signatures already when they receive the block on gossip, and they reject a block that breaks
one. The limits count voters, not signatures, so nodes also check that each attestation and each slashing carries
exactly one signature per voter. Otherwise Mallory could fill a block with signatures that nobody counts. The limit for
the orbit needs the beacon state, so only block processing checks it.

Normally the block carries the 256 votes of the slot before it. If all voters agree, they are one attestation.

**Step 4: after missed slots.** When slot N+1 has no block, the votes of slot N wait for the next one. The limit of
1,024 signatures is the votes of four slots. So one block can take its own 256 and three older slots; a longer backlog
clears "by at most three slots per block" (EIP-8558). With the maximum of slashings, 896 signatures remain, or 3.5
slots. When not all votes fit, the validator guide gives an order:

1. Attester slashings come first.
2. Only votes that still earn something for their voter are included.
3. The votes of the previous slot come first, because only they still earn the reward for the head. Then come votes
   that are still in time for the source reward (at most 5 slots old), then the rest. In the rest, votes with a target
   in the previous epoch come first.
4. Within a slot, the attestation with more voters comes first.
5. An orbit vote beyond the 128th is left out, and the next vote is taken.

The limit of 128 leaves the rest of a full block to the core, "whose votes count toward justification" (comment in the
preset file). It can hurt the orbit. If four slots of one epoch fall into one block, they have on average 128 orbit
voters, so the limit is exceeded in about half of the cases: 48 % in Kiraly's calculation. Then about 8 orbit votes
are left out, or 4 on average over all cases.

**The load for the home node.** We use the same model as for the other designs: Bob uploads four copies of each
message on a line of 20 Mbit/s. The arithmetic is ours.

```text
votes:              4 × 616,448 B                       ≈ 2.47 MB per slot
block (signatures): 4 × 256 × 2,264 B = 4 × 579,584 B   ≈ 2.32 MB per slot
timeliness votes:   4 × 32 × 2,314 B  = 4 × 74,048 B    ≈ 0.30 MB per slot
sum:                                                    ≈ 5.1 MB per slot
                    3.4 Mbit/s on average, 17 % of the uplink
```

PQ-Gasper needs 33 to 83 MB for the same tasks. The burst fits too: four copies of all votes within the two seconds
before the deadline are 9.9 Mbit/s, half of the line. Checking 256 signatures takes about 6 ms of one core, at our
estimate of 22 µs for each (Chapter 28, Section 28.3.3).

The tight step is the block. Bob needs 0.93 s to upload four copies of the 0.58 MB of signatures. The largest block
has 1,024 × 2,264 = 2,318,336 bytes of signatures. Four copies of it are 9.3 MB and take 3.7 s, more than the 3 s
until the votes are due.

**What has been measured.** Chapter 36, Section 36.11, has the tables; here is the result. Kiraly's count of the
smallest possible receive load for a node with 8 data columns gives 2.70 MB per slot for PQ Orbit, against 2.1 MB for
today's rules with the same payload and 9.47 MB for PQ-Gasper. With the largest block it is 4.4 MB. If the largest
payload under a gas limit of 200 million is added, it is 9.0 MB.

The same author simulated a slot of PQ Orbit with 1,000 nodes, a block of 587,029 bytes and a payload of 1 MiB. Plain
gossipsub was not good enough for the slowest home nodes, those with 50 Mbit/s down and 25 Mbit/s up. In the first slot
87 to 93 of 100 such nodes had the block at 3 s, in the fourth slot only 7 to 10. The nodes were still busy with copies
of older messages. Two improved protocols delivered everything in time: Gossipsub-Plus, in which a node asks one peer at
a time for a large message (Chapter 20, Section 20.7.6), and SEACAST (Chapter 35).

**The first devnet.** orb-devnet-0 has run PQ Orbit since its genesis on 17 December 2026. Its public explorer shows the
mechanism with real clients. We read it on 23 December at 14:40 UTC, in epoch 1,486 (the maximum balance of a validator
was still 2,048 ETH there):

```text
active validators   45,116   with 22,782,183 ETH
core                 7,168   with 13,917,537 ETH   61.1 % of the stake
orbit                1,024   with    254,386 ETH    1.1 % of the stake
smallest balance in the core: 726 ETH
change to the epoch before:   core  1 in, 1 out
                              orbit 1,005 in, 1,005 out
last 98 complete epochs:      all finalized
                              29 of 32 blocks (median)
                              88 to 92 % of the attesting stake voted
                              for the target
```

The numbers show the two parts at work. The core hardly changes, while the orbit is almost completely new in every
epoch. And 16 % of the validators hold 61 % of the stake, because this devnet was set up with large validators. The
numbers do not show that home connections can carry the load. The devnet runs on servers, and its delivery times are
not published. The next devnet is meant to go through all forks from Glamsterdam to Izar (Francesco D'Amato, ACDC
#194, 00:39:35).

At ACDC #194 the developers made no change of the network protocol a condition for Izar. The base case is gossipsub as
it is. Better protocols and a separate path for the signatures of a block stay possible. "We'll do our best with what
we've got, but we have options if it… if it doesn't, work out", said Ben Edgington (01:22:51). The maximum block size
was left for later.

### 31.6.5 Keys, randomness and the fork

**Keys.** Each validator has one leanXMSS key with 2³² leaves: 40 bytes for the public key and 2,264 for a signature.
The rules are those of Section 31.4.2. The verifier accepts any leaf, and the signer must never use a leaf for two
different messages. The validator client keeps a counter, records a leaf before it releases the signature, and moves the
counter together with the key. After the fork a validator cannot change its key. A draft for the fork after Izar,
EIP-8581, would allow it by a request from the withdrawal address (EIPs #13024, open; Section 43.2.6).

**Randomness.** The RANDAO reveal is a `VRFProof` of 1,320 bytes: the secret of the slot and its path to the
registered root (Section 31.4.2). The new mix is a hash of the old mix and the secret. The proposer cannot choose
between secrets. As today, it can only stay silent and lose its block.

**Payload timeliness.** The committee has 32 seats, drawn from the voters of the slot by effective balance. Its votes
are no longer put into blocks, because each would cost 2,264 bytes. This opens a small gap: a dishonest member can
send different votes to different nodes, and no block will show one common list. The fork choice therefore needs a
margin before it uses these votes against a proposer that built on an empty payload. As before, more than half of the
32 seats must vote for the payload. In addition, the votes in favour must exceed those against it by more than 40 % of
the 32 seats, so by at least 13. Both tests are made twice: for the votes on timeliness and for the votes on the
availability of the blob data. The margin has a price too: a proposer that controls 10 of the seats can now remove a
payload that was in time, "where it needed half before" (EIP-8558).

**Removed messages.** Blocks no longer contain voluntary exits, a sync aggregate, changes of BLS withdrawal credentials
or payload votes. The topics for aggregates, exits, credential changes and sync committees disappear, and so do the
light-client protocol and the field `syncnets` in the metadata and the node record. A validator leaves with a withdrawal
request for its full balance, sent from its withdrawal address (EIP-7002). The validator key alone can no longer start
an exit; the specification plans an exit request signed with that key for later. Appendix C, Section C.13, lists every
message.

**The fork.** Validators register their key before Izar, by EIP-8483 in Hegotá (Section 41.4). At the first slot of
Izar every registered validator changes from its BLS key to its leanXMSS key. The others are exited at once. They get
their stake back after 16,384 epochs, about 73 days. The first core is filled without a budget: the 7,168 highest
ranks that are not exiting. No vote for an epoch before the fork can enter a block after it. Section 41.5 describes
the switch in full, with its deadlines and special cases.

### 31.6.6 The price

PQ Orbit is cheap for the network because it gives something up. This section lists what.

**Less stake behind finality.** Two conflicting checkpoints can be finalised only if at least one third of the voting
stake breaks the rules and is slashed. Today one third is about 14 million ETH. With PQ Orbit it is one third of the
core. How much stake the core holds depends on how many operators merge their validators into larger ones. The authors
gave three scenarios.

Table 31.4 - Three scenarios for the core (forum post of 10 December 2026; 44.4 million ETH staked, maximum balance
8,192 ETH; the last column is our division by three)

| Scenario | Stake in the core | Candidates outside the core | A small validator votes | Cost of reverting finality |
|---|---|---|---|---|
| Low | about 60 %, 26.6 million ETH | about 223,000 | every 23 hours | about 8.9 million ETH |
| Medium | about 70 %, 31.1 million ETH | about 104,000 | every 11 hours | about 10.4 million ETH |
| High | about 96 %, 42.8 million ETH | about 4,400 | every 28 to 50 minutes | about 14.3 million ETH |

The numbers are projections. If nobody changed anything, the picture would be worse: the post says that a core of
6,000 validators holds "only about 29% of stake" today. On the call of 22 December the authors used a newer model. In
its medium scenario the cost falls "from 14 million to 9 million" ETH (Caspar Schwarz-Schilling, 00:31:41). For a very
good preparation Barnabé Monnot hoped for "85% of the voting stake in the core" (00:36:36).

**More concentrated votes.** A staker who has all its stake in the core gains weight, because the stake outside is not
counted. The post gives an example: 10 % of all stake becomes 16.6 % of the voting stake in the low scenario. To reach
one third of the votes takes "two to three entities" today and two under PQ Orbit (ACDC #194, 00:32:14). For a
majority in the fork choice a staker needs 50 % of the stake today, and 40 % when the core holds 80 % (D'Amato in the
forum thread). Such a majority could orphan the blocks of others. Small validators still propose blocks, but they no
longer have weight in this contest.

**More risk for small stakers.** The average reward is the same, but it comes in few large pieces. In the low scenario
the attestation rewards of a year are within about 5 % of the expected amount in most years; in the medium scenario
within about 3.5 % (forum post). The larger problem is an outage at the wrong moment. Dima Gusakov of Lido said: "if
you do one attestation a day and you miss this attestation, it effectively results in the same situation as if you are
in the core, and you are missing the attestation for the whole day" (00:48:13). The proposer has more power too. If it
leaves out the vote of an orbit validator, that validator loses a day of rewards, unless a later block includes the
vote.

**Fewer voters per slot.** With 224 core votes per slot, chance has more influence than with 24,600. A large staker
sometimes has more than half of the votes of one slot. Then it can replace a block without help. This limits how large
a validator may become.

> **Design decision: a maximum effective balance of 8,192 ETH**
>
> - **The question.** Larger validators bring more stake into the 7,168 seats of the core. How large may a validator
>   be?
> - **The options.** (a) 2,048 ETH, as since Electra. (b) 8,192 ETH (EIP-8561). (c) 16,384 ETH or more.
> - **The choice and the reason.** (b). With (a) the core can hold at most 7,168 × 2,048 = 14.7 million ETH, a third
>   of the stake. With (b) the limit is 58.7 million ETH, more than all stake of today. Above (b), chance becomes
>   dangerous. Potuz computed how often one staker with a third of the stake has more than half of the votes of a slot
>   (chat of ACDC #194, 01:05:47 and 01:06:02). With the 43.8 million ETH staked in October 2026 it is "effectively
>   never" at 2,048 ETH, about 8 times per year at 8,192 ETH and about 88 times per day at 32,768 ETH. If the total
>   stake fell to 18.4 million ETH, as in 2023, it would be about 8 times per day at 8,192 ETH. He concluded: "I think
>   8K is actually the limit" (00:51:59).
> - **If we had chosen differently.** With (a), two thirds of the stake would be outside the core, and the cost of
>   reverting finality would fall below 5 million ETH (14.7 / 3). With (c), more stake would fit into fewer seats, but
>   a large staker could "cause a reorg for free" (Potuz, 00:51:59). For a staker with 20 % he later called 16,384 ETH
>   "still ~fine" at the current stake, "But anything bigger (stake I mean) quickly becomes crazy dangerous" (chat,
>   01:08:40 and 01:08:59). A third way to reduce the number of voters, a higher *minimum* balance, was rejected in
>   the EIP, because it would "push small validators out of the validator set".
> - **Status.** Scheduled for Izar (EIP-8561, Draft). The higher maximum is voluntary: a validator keeps 2,048 ETH
>   until its owner chooses more.

**Slower exits.** Other limits of the protocol are computed from the voting stake too. In the low scenario only 814
ETH may exit per epoch, against 1,354 ETH if all 44.4 million ETH counted (our arithmetic). The penalty for slashings
that happen together (Chapter 15) is measured against the voting stake as well, so the same slashed stake costs more.
And the weak
subjectivity period (Chapter 15) now rests on the balance of the core and on the speed at which the core changes.

**Light clients.** Izar removes the sync committee and puts nothing in its place. A proposal exists: a light client
stores the 7,168 keys of the core and checks the votes of a slot directly. It accepts a block when two thirds of the
core weight of that slot have signed it (EIP-8576, open pull request EIPs #13007; consensus-specs #6101 and #6102 are
open too). Until something like this is adopted, light clients that rely on sync committees stop at the fork.

**Is it temporary?** The authors say yes. The EIP calls it an "interim design", and Mark (ethDreamer) called it "a
stopgap measure" (00:45:34). But no rule ends it. When Dima Gusakov asked for a commitment, Ben Edgington answered:
"we don't bind future… our future selves. to anything" and "there are no guarantees" (00:49:57). What comes next is
also open. One proposal in the chat was a fork J* that adds aggregation and removes the orbit, and then a fork K* with
decoupled consensus and shorter slots (Greg K, 01:09:34). Others would go from PQ Orbit directly to PQ-DC. This is why
Sections 31.3 to 31.5 are still worth reading: they describe the candidates.

## 31.7 The debate, and how it ended

The two drafts with aggregation were written within one week of November 2026, and so were the main public arguments.
For six weeks the question was "PQ-Gasper or PQ-DC?". The answer was a third design. The arguments are still worth
knowing, because the same question returns when votes are aggregated again.

**The plan.** A post by the research group Ethlabs on the Ethereum Magicians forum, under the short name "pqai27",
proposed to bring post-quantum consensus into the fork Hegotá. (The saved copy dates the first post 17 November 2026,
probably the time of its last edit, because the first reply is dated 12 November.) It named both roads. For Gasper:
"making the current consensus protocol, Gasper, post-quantum is plausibly the easier change and scoping work has
already started". For decoupled consensus: it "is the desirable end state and where a lot of progress was made
recently, for example on aggregators and incentives". And it gave something up for the plan: "We will withdraw quick
slots from Hegotá and commit to dedicating our resources to pqai27".

**The case for PQ-Gasper first.** Potuz's post "My Thoughts on the PQ Roadmap" (9 November 2026) argued from the cost
of change. Decoupled consensus is "a very large change affecting every aspect of the clients, and is very likely to
require much more effort than Gasper". He reported: "A preliminary exploration we did during Devcon shows that Gasper
may be viable. If it is, I believe we should focus on shipping PQ + Gasper, and only later upgrade to DC, as it will
unlock further improvements and stabilization." No data from that exploration is public. His position had a clear exit
condition: "if Gasper cannot handle the attestation load with 12-second slots, and we need to start tweaking slots per
epoch, slot duration, or any of those parameters that will blow up our codebases, I would rather invest in moving to
DC at that point and delay the fork." And he named the experiment that was missing: "We need POCs on the CL right now
to see whether gossipsub is even viable." A simulation of one PQ-Gasper subnet, posted on 24 November, was the first
public answer (Chapter 36).

**The case for PQ-DC.** The commit that created the `pq-dc` branch states it: the aggregation load of PQ-Gasper "looks
infeasible within a slot". Zanolini had argued in March that a post-quantum heartbeat of a few hundred members, with
signatures listed and not proven, is "solvable with existing schemes today".

**What moved the debate.** Three things happened in the first weeks of December.

- *The specifications took an order.* The working group had already decided to write the post-quantum work on top of
  Glamsterdam, "decided at Devcon as an emergency-preparedness measure". On 29 November PQ-DC became a fork that
  follows PQ-Gasper, and on 3 December PQ-Gasper received an EIP of its own (EIP-8530). Signatures first, a new
  consensus protocol later: that part of the debate was settled in practice.
- *Time became the main argument.* On 3 December the champions of FOCIL withdrew it as the main feature of Hegotá,
  citing new reports of cryptanalysis (Chapter 25). Hegotá was reshaped into a minimal post-quantum fork, and the
  signature switch of the consensus layer moved from 2028-29, its place in the strawmap of November, to the fork right
  after it.
- *A design without proofs appeared.* On 10 December Caspar Schwarz-Schilling, Francesco D'Amato and Barnabé Monnot of
  Ethlabs published PQ Orbit. Their estimate of the earliest dates was about the first quarter of 2027 for PQ Orbit,
  the second for PQ-Gasper and the fourth for PQ-DC. These are estimates of the authors, not dates of a fork.

Until then all sides had agreed that only measurements could decide. PQ Orbit changed the question. One no longer had
to know whether 59 MB of votes and 64 proofs fit into a slot, because the design has 0.62 MB of votes and no proofs.
On 10 December the developers postponed the choice (ACDC #193); on 22 December they adopted PQ Orbit (ACDC #194).

**The objections.** The forum thread and the call also contain the arguments against the choice. The participant
Swarles wrote that the stake numbers hide the real loss: "because all of the solo stakers are in the tail", the number
of actors who must be corrupted falls much more than the stake. D'Amato answered that a tail with little stake has
little influence in any case: if the core had 80 % of the stake, "getting a majority would now require controlling 40%
of the stake instead of 50%". Anders Elowsson pointed to incentives in the thread and to the "paper voting" of the
orbit on the call. Dima Gusakov of Lido spoke for small operators, whose income varies more. Nobody on the call
opposed the decision itself. Section 31.6.6 describes these costs.

> **Design decision: PQ-Gasper or PQ-DC for the first post-quantum fork**
>
> - **The question.** Which consensus protocol should the first post-quantum fork of the beacon chain carry?
> - **The options.** (a) PQ-Gasper: Gasper with hash-based signatures and proofs, 16 committees, 4 sampled aggregators
>   each. (b) PQ-DC: decoupled consensus (EIP-8453) with the same cryptography. (c) First a post-quantum head-vote
>   committee alone, and finality votes later. (d) PQ Orbit: Gasper with 8,192 voters per epoch and no proofs.
> - **The choice and the reason.** (d), on 22 December 2026, because it removes the dependency on the proof system
>   from the first fork. Section 31.6.1 has the reasons in full.
> - **What remains of the question.** PQ Orbit is meant as an interim step, so the choice between (a) and (b) returns
>   for the fork that brings back the votes of all validators. The arguments are unchanged. With (a) clients change
>   least, but the load of Section 31.4.5 may not fit into a 12-second slot, and slots cannot get shorter. With (b)
>   the critical path is light (about 1.86 MB per slot instead of 59.2 MB), finality is about four times faster, and
>   slots can become shorter. But the change is large, and the aggregation of its finality votes is not designed.
> - **What would settle it.** Four measurements, on a test network with realistic latency and bandwidth: (1) the time
>   for about 25,000 messages of 2.4 kB to cover 16 subnets, and for about 512 messages of 3.6 kB to cover a global
>   topic; (2) proving time for a committee of 1,500 to 2,000 signatures on the hardware that aggregators are expected
>   to have; (3) delivery time of the staggered proofs to every node before the fork choice of the next slot, and how
>   many of the four per committee are actually sent; (4) the time of the final merge. For (1) there is a simulation
>   of one PQ-Gasper subnet with 2,404-byte signatures (Chapter 36). It fails for home nodes on the lines of EIP-7870.
>   It passes for nodes on 1 Gbit/s and on loss-free 100/100 Mbit/s lines. For (3) there are first devnet results with
>   65,536 validators (Section 36.8.9).
> - **Status.** Decided for the first fork: PQ Orbit, Scheduled for Izar. PQ-Gasper and PQ-DC are Specified and in no
>   fork.

> **Design decision: shorter slots or post-quantum signatures first**
>
> - **The question.** Hegotá had a candidate proposal to shorten slots from 12 to 10 seconds (EIP-8198, "quick
>   slots"). Can it share a fork with post-quantum consensus?
> - **The options.** (a) Quick slots in Hegotá, post-quantum signatures later. (b) Post-quantum consensus first,
>   shorter slots later. (c) Both together.
> - **The choice and the reason.** (b). On 12 November 2026 quick slots were moved from "considered" to "declined" for
>   Hegotá, at the request of the proposal's own champion. The transcript records Potuz's argument: "If we had
>   10-second slots, I'm pretty certain that Gasper and PQ would not work with 10 seconds". He spoke about PQ-Gasper:
>   every deadline in Figure 31.2 is a fraction of the slot, and a 10-second slot would shrink the 2.4 seconds of each
>   aggregator to 2.0. PQ Orbit has no such step, so this argument does not apply to it (our reading). Izar still
>   keeps 12 seconds, because the fork is meant to change as little as possible.
> - **If we had chosen differently.** With (a), users would get faster blocks earlier and a post-quantum consensus
>   layer later; the cost is exposure if a quantum computer arrives early. Option (c) is what one reply in the forum
>   thread demanded: "Ethereum cannot win with 12-second slots, and it cannot win unless it's post-quantum. We have to
>   find a way to do both." With the votes of all validators, only decoupled consensus offers a way to do that: a slot
>   whose critical path is a small committee can be shortened without touching the finality votes. This is an argument
>   for PQ-DC that has little to do with the cryptography.
> - **Status.** Quick slots: declined for Hegotá (12 November 2026) and in no later fork. The strawmap of 14 December
>   places them in the fork K*. Post-quantum consensus: Scheduled for Izar. Chapter 16 has the full decision box on slot
>   length.

## 31.8 The designs side by side

Table 31.5 puts all designs of this chapter and of Chapter 29 into one view. "Votes per slot" assumes the 786,795
validators of 18 November 2026 for the designs that could run on mainnet.

Table 31.5 - Consensus designs compared by what they ask of the network (23 December 2026; post-quantum sizes with
2,264-byte signatures)

| Design | Votes per slot | Bytes on the critical path per slot | Aggregation needed before the next block | Time to finality | Status |
|---|---|---|---|---|---|
| Gasper with BLS | about 24,600 | 5.9 MB on 64 subnets, due at 4 s | additions; about 1,000 small aggregates | 12.8 min at best | Mainnet |
| **PQ Orbit** | 256 (224 core + 32 orbit) | 0.62 MB on one topic, due at 3 s | none; the block lists 0.58 MB of signatures | 12.8 min at best, with the stake of the core only | Scheduled for Izar (EIP-8558; `specs/izar/`) |
| PQ-Gasper | about 24,600 | 59.2 MB on 16 subnets, due at 3 s | up to 64 proofs, staggered, 2.4 s of proving each (broadcast 7.2-9.0 s); one merged proof in block N+2 | 12.8 min at best | Specified (branch `pq`), in no fork |
| PQ-DC | at most about 512 head votes + 98,300 finality votes | about 1.86 MB on one topic, due at 3 s | open (head votes: proof format still TODO; finality: aggregation committees of 4, multi-slot proofs TODO) | about 3-4 min | Specified with open TODOs (EIP-8453 in branch `pq`), in no fork |
| PQ-DC networking strawman | at most about 512 head votes + 24,600 finality votes | about 1.86 MB on one topic, due at 3 s | leaf and intermediate aggregators on 4 aggregation subnets | 774-1,047 s (agents' estimate) | Proposed (4 December 2026, written by agents, not reviewed) |
| Decoupled consensus, BLS | 1,024 head votes + 98,300 finality votes | 1,024 small votes on one topic | none for head votes; additions for finality | about 3-4 min | Specified (branch `decoupled-consensus`); declared dead at ACDC #191 |
| Single-slot finality | all validators, 3 phases | 3 × the whole validator set | 3 rounds per slot for everybody | within the slot | Proposed 2022-2023, not pursued |
| 3SF | all validators, 1 phase | the whole validator set | 1 round per slot for everybody | 3 slots | Proposed 2024 |
| 3SF-mini (lean) | all validators (devnets: tens to hundreds) | all votes, in one 800 ms interval | proofs within an 800 ms interval | a few slots | Devnet (pq-devnet-0 to 5) |

Read the table by columns. The column of votes shows that PQ-DC has the most messages and PQ Orbit the fewest. The
fourth column shows where each design puts its unsolved problem. PQ-Gasper has it in the seconds between the vote
deadline and the fork choice of the next slot. PQ-DC has it in a pipeline that the specification has not yet designed.
PQ Orbit has no entry there, because its price is not on the network. It is in the column of finality: the time is the
same as today, but only the stake of the core stands behind it.

The row for lean consensus is a warning from experience. Its specification gives aggregators 800 milliseconds. The
devnets measured 3 to 4 seconds (Chapter 28). A deadline written into a specification is a wish until a network has
met it.

## 31.9 After the first fork: finality in one round

All three designs keep finality at minutes. The longer-term goal on the strawmap is "finality in seconds", and it has
an entry "1-round finality", in the fork L*, around the middle of 2029 (version of 14 December 2026).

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

## 31.10 What is decided and what is open

Decided, as far as public sources show on 23 December 2026:

- **The first post-quantum fork of the consensus layer is Izar, with PQ Orbit.** It keeps Gasper, limits the voters to
  8,192 per epoch and has no aggregation of votes (Section 31.6).
- **Signatures come before a new consensus protocol.** Decoupled consensus is not part of Izar.
- The validator signature is leanXMSS with one tree of height 32: 2,264 bytes, with a 40-byte key and a security level
  of 160 bits. Its design is frozen except for changes that the audits demand. The first audits are running (Chapter
  26).
- The protocol does not say which leaf signs which message. The validator client keeps a counter and must never sign
  two different messages at one leaf (Section 31.4.2).
- Izar removes the sync committees and with them today's light-client protocol.
- Slots will not become shorter in Hegotá.

"Decided" means Scheduled for Inclusion. Developers can still change the specification of Izar, and they can remove an
EIP from a fork.

Open for Izar:

1. **The date.** Neither Hegotá nor Izar has one. Barnabé Monnot found it "helpful to anchor on end of March", while
   Greg K did not see "any way that it would be before April 20th" (ACDC #194, 01:01:30 and 00:59:41).
2. **The largest block.** After missed slots a block can carry 2.3 MB of signatures besides its other content. A limit
   for the whole block, better gossip protocols and a separate path for the signatures were postponed until there are
   measurements (Section 31.6.4).
3. **How much stake the core will hold.** This depends on how many operators consolidate before the fork.
4. **Change of a key** after the fork (EIP-8581, a draft).
5. **Light clients.** A replacement is proposed (EIP-8576), not scheduled.

Open for the time after Izar:

6. **PQ-Gasper, PQ-DC or something else** as the step that lets all validators vote again. It depends on the four
   measurements listed in Section 31.7 and on the maturity of the proof system.
7. **Who aggregates**, how they are chosen and paid, and how the protocol defends itself when they are slow or
   dishonest. PQ-Gasper has an answer on paper. PQ-DC keeps aggregation committees of 4 for finality votes; for head
   votes its text says "TODO".
8. **Head votes in PQ-DC**: the `pq` branch has chosen 512 expected tickets. Still open is whether the block lists the
   signatures or proves them, and whether a 1,320-byte opening in every vote is worth its bytes.
9. **Finality votes in PQ-DC**: aggregation across slots, subnet design, and how much of the validator set must vote
   in each round. The specification has 8-slot rounds and 16 subnets; the networking strawman proposes 32-slot rounds
   and 64 subnets.
10. **The lock rules of Goldilocks**: the `pq` branch has thresholds (327 and 277 tickets) and windows (32 slots).
    Open is whether these thresholds give enough safety and liveness. By the specification's own estimate, two thirds
    of stake reach the fast-lock threshold in about 79 % of slots.
11. **The validator count.** The load of PQ-Gasper and PQ-DC is proportional to it; the load of PQ Orbit is not.
    Consolidation (EIP-7251) reduces the count, and PQ Orbit gives operators a new reason to consolidate. The
    gossip simulations of Chapter 36 show what aggregation designs need: home nodes carry about 300 votes per subnet,
    which with 16 subnets "means consolidating to about 150k validators". For PQ-DC there is a written proposal that
    resembles PQ Orbit, the "finality participation cap" (EIPs pull request #12809; Proposed). Only the validators
    with the largest effective balances, up to a cap, would cast finality votes.

Return to the question of Section 31.1. Three numbers must fit into a slot: the burst of signatures, the time to
compress them, and the size of the result. PQ-Gasper tries to fit them by reducing committees, aggregators and message
types. PQ-DC changes which votes are subject to the slot at all. PQ Orbit makes the burst so small that the second
number disappears and the third is a list in the block. It pays with stake: fewer ETH stand behind each final block.
Ethereum chose this price because it wants the protection against quantum computers before the proof system is ready.

None of the three has run on a public network. PQ-Gasper has run on small devnets, PQ Orbit on one devnet that started
with it. The vote broadcast of PQ-DC has only been simulated (Chapter 36). When you read this, more measurements may
exist; the method of this chapter - write down the constants, multiply, and place the result on the time line of the
slot - is how to read them.

All roads make demands on the layer below. The designs with aggregation must move a few megabytes of small messages to
thousands of nodes in about a second, and deliver proofs of hundreds of kilobytes without sending each one eight
times. PQ Orbit asks for less, but its blocks are several times larger than today's, and in the simulation of Section
31.6.4 plain gossipsub did not deliver them in time to the slowest home nodes. The next chapters describe stacks that
were designed for such loads: ethp2p (Chapters 32 and 33), Waggle (Chapter 34) and informed diffusion with SEACAST
(Chapter 35). Chapter 36 then shows what simulations found when post-quantum votes were put on today's gossipsub.

## Summary

- Gasper couples two votes in one attestation. With BLS this costs 5.9 MB of small messages per slot and almost no
  aggregation time. If every validator votes with a 2,264-byte hash-based signature, the same structure costs 59.2 MB
  before a 3-second deadline. The votes must then be compressed with proofs.
- **PQ Orbit** (EIP-8558) is Scheduled for Izar, the first post-quantum fork of the consensus layer. It avoids the
  compression: only 8,192 validators vote in an epoch, 256 per slot. Their votes are 0.62 MB on one topic, and the
  next block lists the signatures. There are no aggregators and no proofs.
- The **core** has 7,168 seats for the largest validators. It decides fork choice and finality, and it changes only as
  fast as a budget allows. The **orbit** has 1,024 seats, drawn by lot in each epoch from all others. Its votes are
  included and paid, with a factor that makes up for the long wait, but they do not count.
- A block carries at most 1,024 attestation signatures, the votes of four slots, and at most 128 votes of the orbit.
- The price of PQ Orbit is less stake behind finality (about 9 instead of 14 million ETH in the authors' lower
  estimates), more weight for the largest stakers, more variance for small ones, and no light-client protocol. The
  maximum balance rises to 8,192 ETH to bring more stake into the core. The design is meant as an interim step, but
  nothing binds the later decision.
- **PQ-Gasper** (branch `pq`) lets every validator vote and compresses the votes: 16 committees and subnets, 4 sampled
  aggregators per committee that take turns, up to 64 proofs, each made in a 2.4-second window between 4.8 and 9.0 s,
  and one merged proof per block two slots later. The votes of one subnet alone fill half of a 20 Mbit/s uplink. It is
  in no fork.
- **Decoupled consensus** (EIP-8453) separates head votes from finality votes. A private lottery of about 512 tickets
  chooses the head voters of each slot (Goldilocks: vote expiry, view-merge, locks at 327 and 277 tickets). Every
  validator votes on finality once per 8-slot round.
- **PQ-DC** applies the post-quantum cryptography to that design. Its critical path carries about 1.86 MB per slot,
  about 32 times less than PQ-Gasper. But its finality pipeline carries four times more votes (about 233 MB per slot),
  and their aggregation is not yet specified. It is in no fork.
- A stateful signature forces somebody to make sure that no leaf signs twice. In all three designs this is the
  validator client, with a counter.
- Signatures that are not unique can no longer select aggregators secretly or feed the RANDAO. The RANDAO uses secrets
  committed in advance, and aggregators, where they exist, are drawn from the state.

## Check yourself

1. Compute the size of all unaggregated attestations of one slot in PQ-Gasper for 1,000,000 validators, and the
   load per subnet.
2. Why can PQ-Gasper not keep today's secret selection of aggregators? Which other mechanism is replaced for the
   same reason?
3. The protocol accepts a signature at any leaf. What must a validator client therefore do, and which rule still
   forbids two different votes for the same target?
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
9. A validator with 32 ETH is outside the core of PQ Orbit, together with 100,000 others. How often does it vote on
   average, by which factor is each vote paid, and why is its average income the same as that of a core member per ETH?
10. The core is full, and its lowest member has 2,048 ETH. A new validator with 6,144 ETH is the only entrant. The churn
    limit is 814 ETH per epoch and the budget is empty. After how many epochs does it enter? What if a seat were free?
11. Two slots in a row have no block in Izar. How many signatures does the next block carry if everybody voted, and how
    long does Bob need to upload four copies of them on 20 Mbit/s?
12. An attacker controls 9 million ETH, all of it in the core, which holds 26.6 million ETH. Can it finalise two
    conflicting checkpoints? Could it do the same today, with 44.4 million ETH voting?

### Answers

1. 1,000,000 / 32 = 31,250 attestations; × 2,408 bytes ≈ 75.3 MB per slot. Per subnet: 31,250 / 16 ≈ 1,953
   attestations, about 4.7 MB per slot.
2. Selection today uses a BLS signature, which is unique for a given key and message, so the validator cannot
   influence the result. A hash-based signature is not unique: the validator could try many and pick one that makes
   it an aggregator. The RANDAO reveal is replaced for the same reason.
3. It must keep its own record of used leaves, a counter. It records each leaf before it releases the signature, and it
   keeps the record across restarts, crashes and moves to another client. The one-time rule of the signature no longer
   says anything about votes. Only the slashing rule of Casper FFG forbids a different vote for the same target.
4. Because only the head votes (at most about 512 per slot, about 1.86 MB) are on the critical path. The finality
   votes have no 3-second deadline: they can be aggregated over several slots by capable nodes. The bytes are more,
   but the bytes with a deadline are about 32 times fewer.
5. It ignores the vote: only votes of the previous slot count, and gossip forwards head votes only of the current
   or the previous slot. This prevents attacks in which an adversary withholds votes and releases them later to
   change the head.
6. If honest head votes of one slot arrive late, pure Goldfish has no honest votes for that slot, and an adversary
   with few votes can redirect the chain. A lock keeps the fork choice anchored on a block that recent votes
   supported. A fast lock needs at least 327 tickets; a slow lock is the common ancestor of 32 slots of
   confirmations. A lock holds until it expires or opposing votes reach 277 tickets.
7. Raw finality votes are about 233 MB per slot (98,300 × 2,369 bytes), about 14.6 MB or 9.7 Mbit/s per subnet
   without pause. Home nodes cannot relay that. So raw votes must be turned into proofs close to their source, and
   the protocol must define who does it, how proofs of different slots are combined, and which topics carry them.
8. Attestations are due at 25 % of 6 s = 1.5 s. The first aggregator cuts off at 40 % = 2.4 s and broadcasts at
   60 % = 3.6 s: 0.9 seconds to collect and 1.2 seconds to prove. The June 2026 measurements (2.6 to 11 s per
   1,000 signatures) do not fit. The benchmark of 15 December 2026 gives 0.94 to 1.59 s per 1,300 signatures with 8
   threads, about 1.1 to 1.9 s for a committee of 1,540. Only two of the four machines stay within 1.2 s, with almost no
   margin. And the 0.9 s of collection is less than a second for the signatures to arrive.
9. There are 1,024 seats, so it votes about once in 100,000 / 1,024 ≈ 98 epochs, or 10.4 hours. Each vote is paid with
   the factor 98, the same number. It votes 98 times less often and gets 98 times more for each vote. The average is
   equal; the variance is not, and one missed vote costs as much as 98.
10. The price is 6,144 + 2 × 2,048 = 10,240 ETH. Twelve epochs give 9,768 ETH, thirteen give 10,582. So it enters in the
    thirteenth epoch, after about 83 minutes. For a free seat it pays only 6,144 ETH, which takes 8 epochs.
11. The block carries the votes of three slots: 3 × 256 = 768 signatures, 1.74 MB. This is below the limit of 1,024. The
    votes of the orbit are 96 on average, below the limit of 128. Four copies are 6.96 MB, which takes 2.8 s. The votes
    of the new slot are due at 3 s.
12. Yes: one third of the core is 8.9 million ETH, so it can sign both sides. It would be slashed, and that is the cost
    of the attack. Today one third is 14.8 million ETH, so 9 million are not enough.

## Terms introduced

- **Attesting set** - in Izar, the validators that vote in one epoch: the core and the orbit, at most 8,192.
- **Aggregation committee** - in PQ-Gasper, the 4 validators sampled by the protocol to produce the proof for one
  attestation committee.
- **Available chain** - the part of a two-layer consensus protocol that keeps producing blocks under low
  participation; in decoupled consensus it is driven by head votes.
- **Core** - in PQ Orbit, the up to 7,168 validators with the largest effective balances. They vote in every epoch, and
  only their votes count for the fork choice and finality.
- **Core entry budget** - in PQ Orbit, the amount of stake that may enter the core; it grows by the exit churn limit in
  each epoch and is spent by entrants in the order of their rank.
- **Decoupled consensus (DC)** - the design of EIP-8453: head votes from a small committee in every slot, finality
  votes from all validators once per round, as separate messages.
- **Dynasty** - in EIP-8453 in the `pq` branch, the period between finalizations of blocks of the current dynasty;
  each new dynasty moves one head-vote seat index to the newer of two frozen balance snapshots.
- **Fast lock, slow lock** - in Goldilocks, a mark on a block that recent head votes supported; the fork choice starts
  from the highest live lock. In the `pq` branch a fast lock needs 327 tickets, and a slow lock is a common ancestor
  of 32 slots of confirmations.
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
- **Izar** - the fork of the consensus layer after Hegotá, without a date; it replaces BLS by leanXMSS signatures and
  carries PQ Orbit.
- **One-round finality** - finalising with a single round of votes, at the price of a stricter fault assumption or
  near-complete participation.
- **Orbit** - in PQ Orbit, up to 1,024 validators drawn by lot in each epoch from all validators outside the core. Their
  votes are included and paid, but they do not count for the fork choice or finality.
- **PQ-DC** - decoupled consensus with hash-based signatures and proof-based aggregation: the folder
  `specs/_features/eip8453/` of the `pq` branch, a fork after PQ-Gasper; not scheduled.
- **PQ-DC strawman** - the first concrete networking design of PQ-DC (4 December 2026), written by AI
  agents from Yann Vonlanthen's write-up of 3 December, with 32-slot rounds and 64 vote subnets; not in any
  specification.
- **PQ-Gasper** - Gasper with hash-based signatures, the votes of all validators and proof-based aggregation: the folder
  `specs/_features/pq/` in the branch `pq` of the consensus specifications; not scheduled.
- **PQ Orbit** - EIP-8558, the main feature of Izar: Gasper with hash-based signatures and at most 8,192 voters per
  epoch (core and orbit), without aggregation.
- **Round** - in EIP-8453, 8 slots; every validator sends at most one finality-gadget attestation per round.
- **Ticket** - in EIP-8453 in the `pq` branch, a balance-proportional share in the per-slot head-vote lottery,
  drawn privately from the validator's secret for the slot. A validator with at least one ticket casts one head
  vote, weighted by its tickets.
- **Timeout vote** - a finality-gadget vote of a validator that has already voted for another target at the same
  height. It helps to leave the height, but it does not help to justify the new target.
- **View-merge** - a rule by which validators merge the set of votes listed by the proposer into their own view
  before computing the head.
- **Vote expiry** - a fork-choice rule that counts only votes from the previous slot.

## Sources and further reading

- PQ Orbit, the specification: <https://github.com/ethereum/consensus-specs/tree/master/specs/izar> (state described
  here: commit `b756863`, 25 December 2026) - read `beacon-chain.md` first (attesting sets, core entry, rewards,
  limits), then `fork-choice.md`, `validator.md` (order of packing) and `p2p-interface.md`. The constants with their
  reasons are in `presets/mainnet/izar.yaml`.
- EIP-8558, "Post-Quantum Orbit Consensus" (Draft, 15 December 2026; Francesco D'Amato, Terence): `EIPS/eip-8558.md` -
  the rationale in full. Its numbers are older than the specification; EIPs pull request #12933 updates them. EIP-8561
  (maximum balance of 8,192 ETH) and EIP-8390 (removal of the sync committee) are in the same repository.
- Caspar Schwarz-Schilling, Francesco D'Amato and Barnabé Monnot, the PQ Orbit proposal (10 December 2026):
  <https://ethereum-magicians.org/t/30718> - the scenarios of Table 31.4, the alternatives and the criticism in the
  replies.
- Transcript and chat of ACDC #194 (22 December 2026): ethereum/pm, `.github/ACDbot/artifacts/acdc/`; copies in
  `sources/raw/update-2026-12-23/acdc194/` - the decision, the objections and Potuz's table on the maximum balance. The
  transcript is machine-made.
- Csaba Kiraly, "What a node must receive in a post-quantum slot" (23 December 2026):
  <https://notes.ethereum.org/@cskiraly/pq-slot-bytes> - the smallest possible load of all designs. His simulation of a
  whole slot: <https://ethresear.ch/t/26514>.
- Light clients after Izar (Simon Jentzsch and Steffen Kux, 22 December 2026): <https://ethresear.ch/t/26515>, with
  consensus-specs pull requests #6101 and #6102 (open).
- PQ-Gasper: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> - read `beacon-chain.md` first
  (types, constants), then `validator.md` (leaf counter, "Protection best practices") and
  `p2p-interface.md`. State described here: commit `4aa9b2e` of 15 December 2026.
- leanXMSS: <https://github.com/ethereum/lean-xmss-specs> (commit `d0c79c5`, 22 December 2026) - the signature scheme of
  all
  three designs, with its costs and its security claims; under audit.
- EIP-8530, "Post-Quantum Consensus Signatures" (Draft, created 3 December 2026): `EIPS/eip-8530.md`; discussion
  <https://ethereum-magicians.org/t/30592>. The merged text still describes aggregation; EIPs pull request #13019
  (open on 23 December) reduces it to what Izar needs.
- PQ-DC: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453> - commit `4aa9b2e` of 15 December
  2026. Read the introduction of `beacon-chain.md`, the head-vote presets and `fork-choice/available-chain.md` (locks).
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

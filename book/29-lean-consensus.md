# Chapter 29. Lean consensus: 3SF-mini and the lean chain

> **In one paragraph.** Between 2024 and 2026 a group of researchers and about ten client teams asked a radical
> question: if we designed Ethereum's consensus layer again, with post-quantum signatures from the start, what would
> it look like? The answer was "lean consensus", a small chain with 4-second slots, a vote from every validator in
> every slot, and a finality rule called 3SF-mini that can finalize a block about 12 seconds after it is proposed. This
> chapter explains that design as it is written in its executable specification: the containers, the five intervals
> of a slot, the exact justification and finalization rules with worked examples, the fork choice, and the duties. It
> also tells what the devnets showed, why the specification stopped changing in September 2026, and which of its
> ideas now live on in the beacon-chain post-quantum work of Chapter 31.

**You need:** Chapters 14 and 15 (Gasper, checkpoints, justification, finality), 16 (the slot as a schedule), 26
(hash-based signatures), 27 (aggregation by proofs). Chapter 28 helps but is not required.
**You will meet again:** Chapter 30 (the lean network protocol), Chapter 31 (PQ-Gasper and PQ-DC), Chapter 41
(migration), Chapter 43 (open problems).

## 29.1 A chain designed from a blank page

Chapter 15 ended with an uncomfortable number. On today's beacon chain a block becomes final after 64 to 95 slots,
which is 12.8 to 19 minutes. Chapter 25 added a second problem: the BLS signatures that make Gasper's votes cheap are
broken by a large quantum computer, and the hash-based signatures that replace them (Chapter 26) are much larger
(2,536 bytes in the lean specification against 96 bytes, about 26 times) and cannot be added together. Chapter
27 showed that they can be combined only by a proof, and that the proof costs seconds of computing.

You can repair these problems one at a time. Each repair is a hard fork, and each fork must keep every old mechanism
working beside the new one. After ten such forks the protocol carries ten layers of patches. Chapter 15 already
showed some of them: proposer boost, unrealized justification, pull-up tips, equivocation discounting.

The alternative is to stop, take a blank page, and design the consensus layer again with everything we know now. In
November 2024, at Devcon SEA, Justin Drake proposed exactly this under the name **beam chain**. In July 2025
the effort was renamed. A blog post of 31 July 2025 calls **lean consensus** "beacon chain 2.0: hardened for ultimate
security and decentralization, plus finality in seconds". **Lean Ethereum** is the wider programme. Besides consensus
it has a cryptography track ("hash-based signatures ready for both SNARKs and quantum computers"), a governance track
and a "craft" track ("minimalism, modularity, and formal verification"), in the words of the leanroadmap.org site.

The educational companion of the specification (`lean_consensus.pdf`, February 2026) gives the method a name:
**ossification accelerationism**. The idea is to "batch major architectural changes into one big upgrade, instead of
spreading them across many incremental hard forks". After the big upgrade the protocol would change little.

The design lives in an executable specification, **leanSpec**: a Python repository
(`leanEthereum/leanSpec`) that both defines the protocol and generates test vectors for clients. Its single fork is
called **`lstar`**, after the placeholder fork name L* of the **strawmap**, the draft fork roadmap published by
Ethereum Foundation researchers (strawmap.org). Every rule in this chapter is copied from leanSpec at
commit `0b7d33e` of 2 September 2026, the last commit that changed the specification. On 29 November 2026 leanSpec
was archived (commit `657c740`). Its README now says: "This repository is archived and no longer maintained. The
Lean Ethereum specifications continue in EthLib", the Lean 4 library `ethereum/EthLib`. As of 23 December 2026
EthLib holds no lean-consensus modules, so commit `0b7d33e` remains the last text of lean consensus. What this
chapter quotes from leanSpec stays true as a record of the lean devnets.

> **Status (23 December 2026).** Lean consensus is a research and devnet track, and it is not the plan for mainnet.
> Six interop devnets, pq-devnet-0 to pq-devnet-5, started between October 2025 and June 2026. The last summarized
> interop call was in July 2026, but a shared devnet of devnet-5 clients was still running in September 2026
> (leanSpec issues #1210 and #1211). No mainnet fork is scheduled for it. For mainnet, the All Core Devs call of the
> consensus layer (ACDC #194, 22 December 2026) scheduled **PQ Orbit** as the main feature of the fork **Izar**: fewer
> validators attest in an epoch, and their hash-based signatures go into blocks without aggregation (Chapter 31,
> Section 31.6). The designs with aggregation, PQ-Gasper and PQ-DC, are not scheduled (Chapter 31). All three use the
> lean family of signatures; none uses the lean chain or 3SF-mini. Keep the tracks apart when you read numbers: this
> chapter gives lean numbers. Keep the names apart too: the small devnet of the PQ-Gasper branch, running in late
> November 2026, is also called PQ devnet-0 (Chapter 36, Section 36.10.3), and the SEACAST test images of 25 November
> 2026, tagged `pq-devnet-0-seacast`, are built from a Prysm branch and from Gattaca's Rust client `pq-silver`, not
> from lean clients (Chapter 35, Section 35.13.3). Neither belongs to the lean track.

> **Design decision: a new consensus layer, tested in its own devnet series**
>
> - **The question.** In 2024-2025: should post-quantum signatures and faster finality reach Ethereum through
>   incremental beacon-chain forks, or through a redesigned consensus layer built and tested separately?
> - **The options.** (a) Incremental upgrades of the beacon chain, one feature per fork. (b) A clean-slate chain,
>   developed in its own specification and devnets, shipped as one large fork. (c) A clean-slate test bed whose
>   results are later moved into the beacon chain piece by piece.
> - **The choice and the reason.** Option (b) was the stated goal: batch the changes to avoid "living for many years
>   with an increasingly complex intermediate design" (`lean_consensus.pdf`, ch. 1.3.1). The client teams accepted
>   that (c) might be the outcome. Zeam's devnet proposal (interop call #1, 18 July 2025) called it a win "whether it's
>   implemented as a Beam hard fork or just absorbed by the normal Beacon research and development".
> - **If we had chosen differently.** With option (a) alone, the teams would have measured post-quantum aggregation
>   only inside the full beacon-chain machinery (32-slot epochs, 64 subnets, execution payloads, about 790,000
>   validators). Every experiment would have cost far more. The separate track was cheap to change: the specification
>   went from nothing to six devnets in about a year, with about ten client teams in six programming languages. Its
>   cost was that the result did not fit mainnet directly: the devnets ran with tens to low hundreds of validators, not
>   hundreds of thousands.
> - **Status.** Devnet only. As of December 2026 the outcome is option (c): lean components are being moved into the
>   beacon-chain specification (section 29.10).

## 29.2 What lean consensus keeps and what it removes

A redesign does not throw everything away. Table 29.1 compares the `lstar` specification with the beacon chain on
mainnet. Read it as a map of this chapter; each row returns in a later section.

Table 29.1 - The beacon chain (Gasper, mainnet, November 2026) and the lean `lstar` specification

| Aspect | Beacon chain | Lean `lstar` (leanSpec `0b7d33e`) |
|---|---|---|
| Slot length | 12 s, grouped in 32-slot epochs | 4 s (`SECONDS_PER_SLOT = 4`), no epochs |
| Phases inside a slot | attest at 1/3, aggregate at 2/3 | 5 intervals of 800 ms (`INTERVALS_PER_SLOT = 5`) |
| Who votes | every validator once per epoch | every validator in every slot |
| Finality gadget | Casper FFG on epoch-boundary checkpoints | 3SF-mini on slot checkpoints |
| Fork choice | LMD-GHOST, proposer boost, FFG filters | LMD-GHOST from the latest justified block, no proposer boost |
| Signatures | BLS12-381, 96 bytes, added together | XMSS, 2,536 bytes in the spec, combined by a proof |
| Keys per validator | 1 BLS key | 2 XMSS keys (attestation, proposal), 52 bytes each |
| Proposer selection | RANDAO, weighted by balance | round robin: `slot % num_validators` |
| Validator set | deposits, exits, balances, rewards, slashing | fixed at genesis, weight 1 each, at most 4,096 |
| Committees | 64 per slot, VRF-selected aggregators | `ATTESTATION_COMMITTEE_COUNT = 1`, opt-in aggregators |
| Block body | operations plus execution payload | aggregated attestations only |
| Block signature | one BLS signature by the proposer | one proof covering all attestations and the proposer |

Several things are kept. The chain still uses SSZ for its data structures (Chapter 3). Votes still name a source, a
target and a head, as in Gasper (Chapter 14). A target still needs votes from two thirds of the validators. The fork
choice is still LMD-GHOST. The network still uses libp2p and gossipsub with the beacon chain's message-id function
(Chapter 30).

Other things are removed, and most removals are simplifications for devnets rather than final design choices. There
is no execution payload: lean blocks carry only votes. There are no deposits, withdrawals, rewards or slashing: the
validator set is written into the genesis state and never changes. Every validator has weight 1, so "two thirds of
the stake" becomes "two thirds of the validators". The registry holds at most `VALIDATOR_REGISTRY_LIMIT = 2**12` =
4,096 validators.

> **Design decision: devnet simplifications**
>
> - **The question.** In mid-2025, before pq-devnet-0: how much of a real consensus layer must the first devnets
>   contain?
> - **The options.** (a) A complete chain with execution payloads, validator lifecycle and committees. (b) A minimal
>   chain: fixed validator set, equal weights, one committee, round-robin proposers, no execution. (c) Even less: a
>   "perfect consensus" with a predetermined chain, so that only signature aggregation is tested. Roberto Saltini
>   proposed (c) in August 2025.
> - **The choice and the reason.** (b). The devnets existed to measure post-quantum signatures and aggregation on a
>   real network. Saltini's argument for (c) was that with a fork choice, "high network latency or partitions could
>   very well cause nodes to have different views of the chain, leading them to sign different messages for the same
>   slot, which therefore cannot be aggregated". The teams answered that a fork choice was needed anyway, because the
>   stack would end up approximating one, and interop call #5 (13 August 2025) kept 3SF-mini with real parent links.
> - **If we had chosen differently.** With (a), every team would first have had to build an execution-layer
>   connection and a validator lifecycle; ethlambda did demonstrate an Engine API integration, but outside the
>   specification. With (c), the devnets would have shown aggregation numbers without the effect Saltini described.
>   The devnets did see small aggregates: pq-devnet-3 aggregated a median of 2 signatures per slot where about 13
>   were expected (interop call #33). The call summary gives no cause; Saltini's effect (votes for different data
>   cannot share one proof) is one plausible contributor, not a confirmed one.
> - **When they must be revisited.** Any mainnet version needs balances (stake-weighted votes), a changing validator
>   set, accountable safety through slashing, an execution payload, and committees for a set larger than 4,096. The
>   beacon-chain designs of Chapter 31 keep all of these from the beacon chain instead of rebuilding them on `lstar`.
> - **Status.** Specified in leanSpec; devnet only.

## 29.3 Containers and state

Before we can follow a vote, we need the objects. All definitions are in `src/lean_spec/spec/forks/lstar/containers/`.
A `Slot` and a `ValidatorIndex` are 8-byte unsigned integers, and a root is a 32-byte hash.

```text
Checkpoint       { root: Bytes32, slot: Slot }                        40 bytes
AttestationData  { slot: Slot,                                         8 bytes
                   head: Checkpoint,                                  40 bytes
                   target: Checkpoint,                                40 bytes
                   source: Checkpoint }                               40 bytes
                                                              total  128 bytes
SignedAttestation { validator_index, data: AttestationData, signature }
```

A **checkpoint** in lean consensus is a pair (block root, slot). On the beacon chain a checkpoint is a block at an
epoch boundary. Here every slot that has a block can be a checkpoint. This is the first big difference, and the rest
of the chapter depends on it.

The **attestation data** is the vote itself. It says: "in slot `slot`, my head is `head`; I vote to justify `target`,
building on the justified checkpoint `source`". It is the same three-part vote as in Gasper. The signature is made with
the validator's attestation key over `hash_tree_root(AttestationData)`.

Votes travel in three forms. A validator publishes a single `SignedAttestation`. An aggregator turns many signatures
over the same data into a `SignedAggregatedAttestation { data, proof }`, whose proof is a `SingleMessageAggregate {
participants, proof }`: a bitfield of the signers plus a proof of up to 512 KiB (`ByteList512KiB`). A block carries
`AggregatedAttestation { aggregation_bits, data }` entries without proofs; the proofs of the whole block are merged
into one `MultiMessageAggregate` in the `SignedBlock`:

```text
Block       { slot, proposer_index, parent_root, state_root, body }
BlockBody   { attestations: List[AggregatedAttestation, 4096] }
SignedBlock { block: Block, proof: MultiMessageAggregate }
```

A block may carry at most `MAX_ATTESTATIONS_DATA = 8` distinct attestation data values. Chapter 27 explains the two
kinds of proof, and Chapter 28 explains how they are built under time pressure.

The **state** is small compared with the beacon state:

```text
State {
  config: { genesis_time }
  slot, latest_block_header
  latest_justified: Checkpoint,  latest_finalized: Checkpoint
  historical_block_hashes:  List[Bytes32, 2**18]   one root per slot
  justified_slots:          BitList[2**18]         one bit per slot after finality
  validators:               List[Validator, 2**12]
  justifications_roots:     List[Bytes32, 2**18]   targets with open tallies
  justifications_validators: BitList[2**18 * 2**12] one bit per (target, validator)
}
Validator { attestation_public_key: Bytes52, proposal_public_key: Bytes52, index }
```

`historical_block_hashes` holds the root of the block at each slot, or the zero hash for an empty slot. Its limit,
`HISTORICAL_ROOTS_LIMIT = 2**18` = 262,144 slots, is about 12.1 days at 4 s per slot (262,144 × 4 s = 1,048,576 s).
`justified_slots` records which slots after the finalized slot are justified. The two `justifications_*` fields are
the open **tallies**: for each target root that has votes but is not yet justified, one bit per validator. They are a
flattened form of a dictionary from root to bitfield, sorted by root so that every client computes the same state root.

Each node also keeps a **store** for the fork choice, as on the beacon chain. Its time is counted in intervals (the
next section defines them). It holds the head, the latest justified and finalized checkpoints, all known blocks and
states, and two pools of aggregated votes: `latest_new_aggregated_payloads` (received, not yet counted) and
`latest_known_aggregated_payloads` (counted by the fork choice). Aggregators also keep raw signatures.

## 29.4 The slot and its five intervals

### 29.4.1 The problem: when does a message count?

A short slot leaves little time. In a 4-second slot a block must spread, every validator must vote, the votes must be
combined, and the next proposer must have them. Suppose a node acts on every message as soon as it arrives: it moves
its head when a vote arrives, and it counts a block as soon as it sees it. Then the exact arrival time of each message
decides the outcome. A proposer who publishes late collects more transactions and more fees, but gives voters less
time. Chapter 16 called this behaviour a **timing game**. In a 12-second slot it is a nuisance; in a 4-second slot it
can break consensus, because the safety margin for propagation is three times smaller (`lean_consensus.pdf`, ch. 3.6).

The lean answer is to make time coarse. A node collects messages, but it lets them change its view only at fixed
points in the slot.

### 29.4.2 The schedule

The constants are in `config.py`: `SECONDS_PER_SLOT = 4`, `INTERVALS_PER_SLOT = 5`, so
`MILLISECONDS_PER_INTERVAL = 4000 // 5 = 800`. An **interval** is one of these 800 ms phases. The function
`tick_interval` in `timeline.py` says what happens at each one.

Table 29.2 - Duties in one lean slot N (leanSpec `timeline.py` and the validator service)

| Interval | Time in slot N | Proposer | Every validator | Aggregator | Fork-choice store |
|---|---|---|---|---|---|
| 0 | 0-800 ms | builds and publishes the block | - | - | if the block arrived: count pending votes |
| 1 | 800-1,600 ms | - | waits briefly for the block, then signs and publishes its vote | collects signatures | - |
| 2 | 1,600-2,400 ms | - | - | proves one aggregate per distinct vote data, publishes it | - |
| 3 | 2,400-3,200 ms | - | - | - | computes the safe target (section 29.6.2) |
| 4 | 3,200-4,000 ms | - | - | - | counts pending votes, recomputes the head |

At interval 1 the validator waits up to 8 × 50 ms = 400 ms for the slot's block before voting. The code explains the
order of the later points: "Aggregation waits until interval 2 so a block proposed at the slot start has time to
propagate and gather votes before they are bundled. Fast confirmation sits at interval 3, after aggregates exist, so
the safe target reflects the freshest votes the node has seen."

Read the schedule as a network engineer and you get a delivery budget:

- A block published at t = 0 must reach most validators by about t = 800 ms, or by t = 1,200 ms at the latest.
- Raw votes published at about t = 800 ms have about 800 ms on their subnet before aggregation starts at t = 1,600 ms.
- Aggregates must be proved and spread before t = 2,400 ms (safe target) and t = 3,200 ms (head). The next proposer
  needs them before t = 4,000 ms, and must then build one proof for its whole block.

The devnets never met this budget at scale on ordinary hardware. The 95th percentile of aggregation time was 3-4 s
against the 0.8 s interval (interop calls #40, #41 and #48), and the block-level proof took 2.5-2.8 s on 8-core
machines (calls #44 and #45). Chapter 28 analyses this pipeline in detail.

> **History.** The first three devnets used 4 intervals of 1 s: propose, vote, compute the safe target, accept votes.
> This is the schedule of Vitalik Buterin's 3sf-mini simulation (`ethereum/research/3sf-mini`, last change 30 April
> 2025), which computes the safe target at half of the slot, "to ensure that, assuming network latency assumptions are
> satisfied, anything that one honest node receives by this time, every honest node will receive by the general
> attestation deadline". When pq-devnet-3 (completed 26 March 2026) introduced a separate aggregator role, it needed a
> phase for proving, and the slot became 5 intervals of 800 ms.

> **Design decision: 4-second slots**
>
> - **The question.** How long should a lean slot be? Decided in the first interop calls of July 2025, and reopened in
>   June 2026.
> - **The options.** 12 s (today's beacon chain), 6-8 s (the range of the beacon-chain quick-slot proposals of Chapter
>   16), or 4 s.
> - **The choice and the reason.** 4 s. The specification's companion gives three reasons (`lean_consensus.pdf`, ch.
>   3.5): faster confirmation for layer-2 settlement; less loss-versus-rebalancing for automated market makers,
>   because prices go stale for a shorter time; and "resource smoothing", since for the same gas per second smaller
>   blocks more often avoid bandwidth peaks. Zeam (call #1, July 2025): "this is what we want to target eventually. We
>   don't have any baggage".
> - **If we had chosen differently.** With 12-second slots the 800 ms intervals would have been 2.4 s, which is about
>   the measured aggregation time (3-4 s at the 95th percentile) and close to the block proof time (2.5-2.8 s). Interop
>   calls #47 and #49 named delayed aggregates as a root cause of the devnet finality gaps, so a longer slot would
>   probably have given more stable finality; the price would have been slower confirmation, which lean consensus
>   wanted to improve.
>   With 4 s the devnets exposed the limits of post-quantum aggregation early, which was useful research, but they
>   never ran stably at scale.
> - **Status.** In the `lstar` specification (4 s). Interop call #45 (24 June 2026) decided to raise the devnet-5 slot
>   time "exact value TBD"; Zeam proposed 8 intervals of 0.8 s = 6.4 s (call #46). By call #48 (22 July 2026) no team
>   had implemented a longer slot, and `config.py` still says 4 s. On the beacon-chain side, quick slots were declined
>   for Hegotá on 12 November 2026 because of post-quantum signatures (Chapter 16).

> **Design decision: fixed intervals instead of acting on arrival**
>
> - **The question.** Should a node let each vote change its fork choice as soon as the vote arrives, or only at
>   fixed points of the slot?
> - **The options.** (a) Act on arrival, as most beacon clients do for blocks. (b) Hold votes in a pending pool and
>   count them at fixed interval boundaries.
> - **The choice and the reason.** (b). Votes wait in `latest_new_aggregated_payloads` and move to the counted pool at
>   interval 4, or at interval 0 if a block arrived. This reduces the reward of fine-grained timing
>   (`lean_consensus.pdf`, ch. 3.2 and 3.6) and makes honest nodes see the same set of votes when they decide, if the
>   network delivers within an interval. The same idea, "view merge", appears in Goldfish (a fork-choice protocol in which votes expire after one slot,
>   Chapter 31) and in 3SF (section 29.5.4).
> - **If we had chosen differently.** With (a), two honest nodes that received the same votes 100 ms apart could
>   choose different heads at the moment they vote, and their votes could not share one aggregate proof. The cost of
>   (b) is a delay: a vote counts up to one interval (800 ms) later than it could.
> - **Status.** In the `lstar` specification; devnets since pq-devnet-0 (4 intervals) and pq-devnet-3 (5 intervals).

## 29.5 Finality in every slot: the 3SF-mini rules

### 29.5.1 The problem

Recall Casper FFG from Chapter 15. Validators vote for a link from a **source** checkpoint, which must already be
justified, to a **target** checkpoint. When votes from two thirds of the stake support links into a target, the
target is **justified**. When a justified checkpoint is followed by a justified checkpoint in the next epoch, the
first one is **finalized**. On the beacon chain the checkpoints are epoch boundaries, so finality needs at least two
epochs of votes. That is where most of the 12.8 minutes come from.

In lean consensus every validator votes in every slot. So the naive idea is clear: make every slot a checkpoint, and
run the FFG rules once per slot. "Adjacent" now means "in the next slot", and a block could be finalized a few slots
after it is proposed.

Two things go wrong with the naive idea.

First, *votes scatter under latency*. Suppose the network is slow, finality has stopped, and honest validators see
heads that differ by a few slots. If each validator targets its own recent block, the votes split between several
targets. No target reaches two thirds, so nothing is justified, so finality never restarts. The slower the network,
the worse the scattering.

Second, *"adjacent" is too strict after a pause*. After a pause, the next justified checkpoint is many slots after the
last one. With the strict rule, the first can be finalized only when a justified checkpoint follows in the next
slot. Nothing steers the votes toward that.

3SF-mini repairs both with one idea: after the last finalized slot, only a sparse set of slots may become justified,
and "adjacent" means "no allowed slot in between".

### 29.5.2 Justifiable slots

A slot is **justifiable** after a finalized slot F if its distance δ = slot − F is:

1. at most 5 (`IMMEDIATE_JUSTIFICATION_WINDOW = 5`), or
2. a perfect square: 9, 16, 25, 36, ..., or
3. a **pronic number**, a number of the form x² + x: 6, 12, 20, 30, 42, ...

This is the code from `slot.py` (method `Slot.is_justifiable_after`), shortened:

```python
def is_justifiable_after(self, finalized_slot):
    if self < finalized_slot:
        return False
    delta = int(self - finalized_slot)
    if delta <= IMMEDIATE_JUSTIFICATION_WINDOW:          # 0..5
        return True
    if math.isqrt(delta) ** 2 == delta:                  # 9, 16, 25, ...
        return True
    # pronic x^2 + x  <=>  4*delta + 1 is an odd perfect square
    pronic_discriminant = 4 * delta + 1
    root = math.isqrt(pronic_discriminant)
    return root ** 2 == pronic_discriminant and root % 2 == 1
```

The pronic test works because 4(x² + x) + 1 = (2x + 1)². For δ = 12: 4 × 12 + 1 = 49 = 7², and 7 is odd, so 12 is
pronic (3 × 4). For δ = 10: 41 is not a square, so 10 is not.

Table 29.3 - Justifiable distances δ (in slots) from the finalized slot, and the gap to the next one

| δ | 0-5 | 6 | 9 | 12 | 16 | 20 | 25 | 30 | 36 | 42 | 49 | 56 | 64 | 72 | 81 | 90 | 100 | 110 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gap to next (slots) | 1 | 3 | 3 | 4 | 4 | 5 | 5 | 6 | 6 | 7 | 7 | 8 | 8 | 9 | 9 | 10 | 10 | 11 |

The squares and pronics alternate: x², x² + x, (x + 1)², (x + 1)² + (x + 1), ... The gap from x² to x² + x is x, and
from x² + x to (x + 1)² it is x + 1. So the gap grows like √δ. Ten slots after finality, allowed targets are 3 slots
apart; a hundred slots after finality, they are 10 slots apart. Vitalik Buterin's original comment explains the
purpose: "This gives us a backoff technique and ensures finality keeps progressing even under high latency."

> **Common mistake.** The distance is measured from the **finalized** slot, not from the latest justified slot and
> not from genesis. When finality advances, the whole ladder moves with it, and slots that were not justifiable become
> justifiable. Two nodes with different finalized checkpoints therefore disagree about which slots are justifiable.

### 29.5.3 Processing votes in the state transition

The state transition applies the votes of a block in `process_attestations` (`state_transition.py`). For each
`AggregatedAttestation` it checks, in this order:

1. the source slot is already justified (slots at or before the finalized slot count as justified);
2. the target slot is not yet justified;
3. the source, target and head roots are the roots recorded in `historical_block_hashes` at their slots, so the vote
   is about this chain (a zero hash never matches);
4. the target slot is after the source slot;
5. the target slot is justifiable after the current finalized slot.

A vote that fails a check is **ignored**; the block stays valid. The specification's companion only says that such
a vote "is ignored" and gives no reason. A likely benefit is that a proposer can include a slightly stale vote without
risking its block. Three problems in the votes do make the whole block invalid: more than `MAX_ATTESTATIONS_DATA = 8`
distinct attestation data values, a vote that passes the checks but has no bit set, and a bit in the aggregation
bitfield that points outside the validator registry.

A vote that passes sets its validators' bits in the tally of `target.root`. Then the threshold is tested with
integers, to avoid division:

```text
justified  if  3 × count ≥ 2 × validator_count
```

With 4 validators: 3 × 3 = 9 ≥ 8, so 3 votes are enough and 2 are not (6 < 8). With 14 validators: 3 × 10 = 30 ≥
28, so 10 votes are enough and 9 are not (27 < 28).

When a target becomes justified:

- `latest_justified` moves to the target, but only if the target slot is higher (justification never moves back);
- the target's bit in `justified_slots` is set, and its tally is deleted;
- **finalization test:** if the source slot is after the current finalized slot, and *no slot strictly between source
  and target is justifiable*, then the source becomes the new `latest_finalized`. The bitfield and the tallies are then
  cut so that they start after the new finalized slot.

Genesis needs a special case. When the first block after genesis is processed, its parent at slot 0 becomes
justified and finalized by definition (`process_block_header`).

> **Common mistake.** The tally is keyed by the target *root* only, not by the (source, target) link. Votes with
> different sources for the same target are added together, as long as each source is justified. The specification's
> companion speaks of a "source-target link", but the code counts per target. When the threshold is crossed, the
> finalization test uses the source of the vote that crossed it.

### 29.5.4 Comparison with Casper FFG and with full 3SF

Three differences from Casper FFG as used in Gasper matter:

- **Checkpoints.** Every slot can hold a checkpoint, and the gadget runs once per slot, not once per epoch.
- **"Adjacent" is generalised.** Gasper finalizes a justified epoch checkpoint when the next epoch is justified from
  it (and it has a few rules for longer links). 3SF-mini finalizes a source when no justifiable slot lies between it
  and the newly justified target. This works only because the justifiable set is sparse.
- **No accountability.** `lstar` has no slashing and no balances. Gasper's guarantee that a safety violation proves
  that one third of the stake broke a rule (Chapter 15) has no counterpart here, because nothing checks for double or
  surround votes. The sources used for this chapter contain no written safety proof for 3SF-mini itself.

The name comes from **3SF** ("3-slot finality"), a protocol by D'Amato, Saltini, Tran and Zanolini (ethresear.ch post
of November 2024, arXiv 2411.00558). 3SF has one voting phase per slot and finalizes an honestly proposed block within
3 slots. It reaches this with tools that 3SF-mini leaves out: targets chosen by a fast-confirmation rule, and an
extended justification rule in which a vote (Bs, ss) → (Bt, st) also counts for "any checkpoint (B', st) where Bs ≤
B' ≤ Bt". 3SF-mini, written by Vitalik Buterin as a short Python model, replaces these with a simpler heuristic (the
safe target, next section) and with the justifiability ladder. Devnet documents call the lean version "modified
3SF-mini". The main changes against Buterin's code are the threshold (his code fires when `count == (2*N)//3`, the
spec when `3*count >= 2*N`), the rule that the source must be after the finalized slot, and the cap of 8 distinct vote
data per block.

> **Design decision: 3SF-mini as the finality gadget**
>
> - **The question.** Which finality mechanism should the lean devnets run? Discussed in interop calls #2-#5
>   (July-August 2025) and again in April-May 2026.
> - **The options.** (a) Casper FFG on epochs, as on the beacon chain. (b) Full 3SF. (c) 3SF-mini. (d) A small
>   sampled committee running Goldfish as a fast "heartbeat" chain, with a separate finality gadget trailing behind
>   (Buterin, ethresear.ch/t/22856, August 2025; proposed for pq-devnet-5 on 29 April 2026).
> - **The choice and the reason.** (c). Reference code existed and was short, it gave per-slot finality to measure,
>   and two teams had ported it from Python by 8 August 2025. Call #3 "debated full 3SF vs. mini ... agreed to use
>   mini for DevNet-0". In 2026 the Goldfish heartbeat was deferred: "PQ testing prioritized over consensus mechanism
>   changes", "Goldfish incompatible with 3SF; finality gadget research needed" (call #38, 6 May 2026), and "Stay on
>   3SF Mini for now; do not switch to Goldfish until stability is confirmed" (call #39, 13 May 2026).
> - **If we had chosen differently.** With (a), finality would have needed two epochs of votes; with 32-slot epochs
>   of 4 s that is at least 64 × 4 s = 256 s, and the devnets would not have tested fast finality at all. With (b),
>   each team would have implemented fast confirmation and the extended rule, with no reference code. With (d), only
>   about 256 validators would vote on the head per slot. Buterin's own arithmetic: "if a quantum-resistant signature
>   takes up 3 KB and there's 256 of them per slot, that's 768 kB per slot", with no aggregation on the critical path.
>   The price of (c) was the main finding of the devnets: one vote per validator per slot means all signatures must
>   be aggregated inside every slot. Section 29.9 shows the consequences.
> - **Status.** In the `lstar` specification; devnets pq-devnet-0 to pq-devnet-5. On the beacon-chain side, the
>   scheduled PQ Orbit keeps Gasper's Casper FFG, counted over a core of the validators (Chapter 31, Section 31.6); the
>   decoupled design, PQ-DC, is closer to option (d) and remains a research line. The strawmap of 14 December 2026
>   shows "1-round finality" in L*.

> **Design decision: the justifiability ladder (δ ≤ 5, squares, pronics)**
>
> - **The question.** Which slots may become justified after the finalized slot?
> - **The options.** (a) Every slot. (b) A fixed stride, for example every fourth slot. (c) A dense window followed by
>   a ladder whose gaps grow like √δ.
> - **The choice and the reason.** (c), taken from Buterin's 3sf-mini code: a "backoff technique" that "ensures
>   finality keeps progressing even under high latency". The companion adds two reasons: it "limits the number of
>   candidate links that nodes must track" and it "constrains long-range attacks by preventing validators from forming
>   arbitrary justification paths far into the future" (`lean_consensus.pdf`, ch. 6.5.3.2).
> - **If we had chosen differently.** With (a), honest validators whose heads differ by a few slots vote for
>   different targets and split their votes (Example 29.4 shows this with numbers), and a node must keep one tally per
>   recent slot. With (b), the stride is a fixed latency tolerance: a stride of 4 slots tolerates views that differ by
>   up to about 16 s, no more, and it slows finality in the normal case. The ladder is dense when the network is
>   healthy and tolerant when it is not. Its weakness was found on a devnet in September 2026: the same ladder that
>   makes votes converge also makes finalization refuse long jumps, and the two effects can lock each other for an
>   hour (section 29.7.5).
> - **Status.** In the `lstar` specification. leanSpec issue #1211 (open since September 2026) asks whether the rule
>   should change.

## 29.6 What a validator votes for, and the fork choice

The state transition decides what votes *do*. The validator side decides what votes *say*. Each vote has three
checkpoints, and `produce_attestation_data` in `validator_duties.py` fills them in three different ways.

### 29.6.1 Head: LMD-GHOST from the justified block

The **head** is the result of the fork choice. `update_head` in `fork_choice.py` runs LMD-GHOST (Chapter 14):

1. Start at the block of `store.latest_justified`.
2. Take each validator's latest vote from the *counted* pool (`latest_known_aggregated_payloads`). Ignore votes whose
   head is at or below the finalized slot.
3. Give each block a weight: the number of latest votes whose head is that block or one of its descendants.
4. Walk down from the start block. At each fork take the heaviest child. On equal weight take the child with the
   lexicographically larger root.
5. The leaf where the walk stops is the head.

There is no proposer boost, and the specification does not say why. Votes that arrive inside a block also behave
differently from the beacon chain. The block carries one merged proof for all its votes, and the fork choice never
splits it. So a block's votes enter the counted pool with no proof and add no head weight. They count only when the
same votes arrive on gossip with their own aggregate proof. The code comment calls this "deferred by up to one slot".

### 29.6.2 The safe target

At interval 3 every node computes the **safe target** (`update_safe_target`). It runs the same LMD-GHOST walk from the
latest justified block, with two changes. It uses the *pending* pool, which holds the aggregates received in this slot.
And it follows a child only if the child's weight is at least ⌈2N/3⌉, where N is the number of validators. With 100
validators that is ⌈66.67⌉ = 67 votes. The walk stops where no child reaches the threshold. So the safe target is the
deepest block that two thirds of the validators named in their votes of this slot. The code calls interval 3 the
"fast-confirmation point".

If no aggregates arrived in the slot, no child passes the threshold, and the safe target falls back to the latest
justified block itself.

### 29.6.3 Target: behind the head, toward the safe target

The **target** is chosen by `get_attestation_target`:

```python
target = store.head
lower_bound = max(slot(store.safe_target), store.latest_finalized.slot)
for _ in range(JUSTIFICATION_LOOKBACK_SLOTS):        # 3
    if slot(target) > lower_bound:
        target = parent(target)
while slot(target) > finalized_slot and not slot(target).is_justifiable_after(finalized_slot):
    target = parent(target)
```

In words: start at the head; walk back toward the safe target, but at most 3 blocks; then keep walking back until the
slot is justifiable. In a healthy network the safe target computed in slot N−1 is block N−1, so a validator voting in
slot N, whose head is block N, takes one step back and targets block N−1. When the safe target is stale, the target
can still move ahead of it, by at most 3 blocks. The code comment says this "balances liveness against safety".

### 29.6.4 Source: the head's own justified checkpoint

The **source** is the latest justified checkpoint *in the head block's state*, not in the store. The code explains:
"The store can advance its justified from a minority fork the head never extended. Voting with the head's justified
keeps the source on the chain the vote extends." A vote whose source is not on the chain of its target would be
ignored by the state transition (check 3 of section 29.5.3), so this rule avoids wasted votes.

> **Design decision: vote for a target behind the head**
>
> - **The question.** Which block should a validator name as its finality target in slot N?
> - **The options.** (a) Its head. (b) The safe target. (c) Its head, moved back toward the safe target by at most
>   `JUSTIFICATION_LOOKBACK_SLOTS = 3` blocks, then down to a justifiable slot.
> - **The choice and the reason.** (c), from Buterin's 3sf-mini simulation, where the comment reads "If there is no
>   very recent safe target, then vote for the k'th ancestor". The safe target is the block that two thirds have
>   already named as head, so most honest validators will name the same target block.
> - **If we had chosen differently.** With (a), each validator targets the newest block it has seen. A block published
>   late, or seen by only half of the validators, splits the votes between it and its parent, and neither may reach
>   two thirds. With (b) alone, a stale safe target (after missed aggregates) freezes all targets at the justified
>   block, and justification cannot restart until a full slot of aggregates arrives on time. Option (c) can still
>   move the target 3 blocks ahead. The cost of (c) is one slot of finality delay in the normal case: the vote of slot
>   N targets block N−1, not block N.
> - **Status.** In the `lstar` specification; devnets.

## 29.7 Worked examples

The examples follow the rules of sections 29.5 and 29.6 exactly. To check them, we wrote a small Python model of these
rules (one chain, a block in every slot, and every vote of a slot either delivered on time or lost). We traced every
slot by hand and with the model, and the two agree.

### 29.7.1 The happy path from genesis

> **Example 29.1 (happy path).** Four validators V0-V3, so 3 votes justify (3 × 3 = 9 ≥ 8). Genesis G is at slot 0.
> Every block arrives in interval 0, every vote is aggregated in interval 2 of its slot, and the next proposer
> includes it. Write Bk for the block of slot k, and "s → t" for a vote with source slot s and target slot t.

Table 29.4 - Justification and finality from genesis (all four validators vote every slot)

| Slot | Block imported at interval 0 carries | Effect of the block | Vote in this slot (head Bk) | Safe target at interval 3 |
|---|---|---|---|---|
| 1 | B1: no votes | genesis rule: slot 0 justified and finalized | 0 → 0 | B1 |
| 2 | B2: votes 0 → 0 | ignored (target slot 0 is already justified, and not after the source) | 0 → 1 | B2 |
| 3 | B3: votes 0 → 1 | **B1 justified**; source 0 is not after finalized slot 0, so no finality | 1 → 2 | B3 |
| 4 | B4: votes 1 → 2 | **B2 justified**; no slot strictly between 1 and 2, so **B1 finalized** | 2 → 3 | B4 |
| 5 | B5: votes 2 → 3 | B3 justified, B2 finalized | 3 → 4 | B5 |

Look at slot 2. The head is B2 and the safe target from slot 1 is B1, so the target walk stops after one step at B1.
The source is B2's justified checkpoint, slot 0. In slot 3 the head's state (B3) already has B1 justified, so the
source moves to slot 1.

From slot 4 on, the pipeline is regular. Block B(k) justifies B(k−2) and finalizes B(k−3):

```mermaid
flowchart TD
    B0["<b>slot n, 0 s</b><br/>block Bn"]
    V1["<b>slot n+1, 4 s</b><br/>votes in n+1<br/>target Bn"]
    B2["<b>slot n+2, 8 s</b><br/>B(n+2) carries them:<br/>Bn justified"]
    V2["<b>slot n+2, 8 s</b><br/>votes in n+2:<br/>Bn → B(n+1)"]
    B3["<b>slot n+3, 12 s</b><br/>B(n+3) carries them:<br/>B(n+1) justified,<br/>Bn final"]:::shown
    B0 --> V1 --> B2 --> V2 --> B3
    classDef shown stroke-width:4px
```

The first line of each box is the slot and its start time. A vote "Bn → B(n+1)" has source Bn and target B(n+1).
The box with the thick border is the moment when Bn becomes final, three slots after it was proposed.

So in the best case a block is final about 3 slots, 12 s, after it is proposed. That matches the "3-slot finality"
of the name. Compare Gasper: 64 to 95 slots of 12 s, 12.8 to 19 minutes. Devnet reports measured "finality delay" in
the same unit: pq-devnet-3 saw 20-82 slots where 3 were expected (interop call #33).

### 29.7.2 The ladder at work

> **Example 29.2 (sparse targets).** The finalized slot is F = 100. By Table 29.3 the justifiable slots are 100-106,
> 109, 112, 116, 120, 125, 130, 136, ... Assume two thirds of the validators vote in each case.
>
> - Slot 109 is justified, and validators vote 109 → 112. Slot 112 becomes justified. The slots strictly between are
>   110 and 111, with δ = 10 and 11; neither is justifiable. So **109 is finalized.**
> - Slot 106 is justified, and validators vote 106 → 112. Slot 112 becomes justified. But slot 109 lies between and is
>   justifiable (δ = 9). So **106 is not finalized.** The protocol waits for a pair of neighbours on the ladder.
> - A vote 106 → 110 is ignored by the state transition, because 110 (δ = 10) is not justifiable. Honest validators
>   never cast it: their target walk moves from 110 back to 109.
> - Slot 104 is justified, and validators vote 104 → 105. Inside the dense window neighbours are adjacent slots, so
>   **104 is finalized.**
>
> After 109 is finalized, the ladder is rebuilt from F = 109: slot 110 now has δ = 1 and is justifiable.

### 29.7.3 Recovery after an aggregation outage

> **Example 29.3 (outage).** The chain runs as in Example 29.1. After block B103 the finalized slot is 100 and the
> latest justified slot is 101. Then, from slot 103 to slot 114, no aggregate reaches the network (for example, the
> aggregators fail, as happened on devnets). Proposers still produce a block in every slot, but the blocks carry no
> votes. In slot 115 aggregation works again.

During the outage the safe target falls back to the justified block B101, so the lower bound of the target walk is
max(101, 100) = 101. Votes are still cast, and lost. Their targets show how the walk behaves:

Table 29.5 - Targets during the outage (finalized slot 100, justified slot 101)

| Slot (= head) | After at most 3 steps back | δ from 100 | Justifiable? | Final target |
|---|---|---|---|---|
| 104 | 101 | 1 | yes | 101 (already justified, useless) |
| 107 | 104 | 4 | yes | 104 |
| 109 | 106 | 6 | yes | 106 |
| 110 | 107 | 7 | no -> 106 | 106 |
| 111 | 108 | 8 | no -> 107, 106 | 106 |
| 112 | 109 | 9 | yes | 109 |
| 114 | 111 | 11 | no -> 110, 109 | 109 |
| 115 | 112 | 12 | yes | 112 |

Now the recovery, slot by slot:

- **Slot 115.** Votes 101 → 112 are aggregated. The safe target becomes B115.
- **Slot 116.** B116 carries them: **112 is justified**. No finality: 102 to 106 and 109 lie between 101 and 112 and
  are justifiable. The votes of slot 116 have head B116 and safe target B115; the walk goes 116 → 115, and since 115,
  114 and 113 (δ = 15, 14, 13) are not justifiable, it continues to 112. The source in B116's state is also 112. A vote
  112 → 112 is useless.
- **Slot 117.** Target B116 (δ = 16, a square), source 112.
- **Slot 118.** B118 carries the votes 112 → 116: **116 is justified**, and since 113, 114 and 115 are not
  justifiable, **112 is finalized**.
- **Slot 119.** The ladder now starts at 112. Votes 116 → 117 (δ = 5) are carried by B119: 117 is justified and 116 is
  finalized. The regular pipeline is back.

Finality was stuck at slot 100 from block B103 to block B118, for 15 slots or 60 s, after an outage of 12 slots.

What if every slot were justifiable? In this scenario, where all nodes see the same chain, the result is almost the
same: slot 116 votes would target 115, B117 would justify it, and B118 would finalize 115 instead of 112. The ladder
does not help when everyone agrees. It earns its place when views differ.

### 29.7.4 Why sparse targets make votes converge

> **Example 29.4 (convergence).** The finalized slot is 100, the justified slot is 101, and the safe target is stale
> at 101. The network is slow, and honest validators see different heads: some at 115, some at 116, 117 or 118.

Table 29.6 - Targets of validators whose heads differ, with and without the ladder

| Head | After 3 steps back | Target with the ladder | Target if every slot were justifiable |
|---|---|---|---|
| 115 | 112 | 112 | 112 |
| 116 | 113 | 112 | 113 |
| 117 | 114 | 112 | 114 |
| 118 | 115 | 112 | 115 |

With the ladder, all four groups vote for the same block, B112, and the votes add up in one tally. They add up even
when they arrive in different slots, because the tally is kept per target root until the target is justified.
Without the ladder, the votes split four ways. If the groups are about equal, no target gets more than about a
quarter, and nothing is justified.

At δ around 12-16 the ladder tolerates views that differ by 4 slots (16 s). Near δ = 100 the gap is 10 slots, so it
tolerates 40 s. The longer finality has been lost, the more disagreement the protocol absorbs. This is the "backoff"
of Buterin's comment.

### 29.7.5 The dark side of the ladder: hour-long finality stalls

The same ladder has a cost, and a devnet measured it. leanSpec issue #1211 ("Finalisation and attestation-target
selection share one candidate ladder, turning brief justification pauses into hour-long finality stalls", opened 23
September 2026) reports a 14-node devnet of three clients (gean, ethlambda, Lantern) with 14 validators, 4 committees
and 4 s slots. Finality froze four times, for up to 68 minutes, "while justification kept advancing throughout". The
head never stalled.

In the 68-minute episode the finalized slot stayed at 12,227 while the justified slot moved forward fourteen times.
Every justification landed on the ladder of the frozen finalized slot. Here are some of the steps, as δ from 12,227:

Table 29.7 - Part of the 68-minute stall (leanSpec issue #1211)

| Source δ | Target δ | Justifiable δ strictly between | Finalization test |
|---|---|---|---|
| 9 | 20 | 12, 16 | refused |
| 20 | 36 | 25, 30 | refused |
| 36 | 169 | 42, 49, 56, 64, ... | refused |
| 841 | 900 | 870 | refused |
| 900 | 961 | 930 | refused |
| 961 | 992 | none (961 = 31², 992 = 31 × 32) | **finalizes** |

The issue explains the loop. A justification pause lets the head run ahead. Validators at different heads walk back
to different rungs of the ladder, so their votes scatter. When a target is finally justified, it has jumped past at
least one rung, so the finalization test refuses. Finality stays frozen, so the ladder stays sparse, so the next jump
is also too long. Escape needs "two consecutive justifications on adjacent rungs", which nothing in the protocol
steers toward; the four episodes escaped at δ = 132, 961, 529 and 361. A 68-minute stall is about 4,080 s / 4 s =
1,020 slots, which matches the peak head-to-finalized distance of about 1,030 slots in the report.

The issue also shows an effect in healthy operation. When justified minus finalized sits at δ = 6, the rungs are 3
slots apart, so three slots of validators vote for the same target. The first aggregate justifies it, and the votes
of the next slots are filtered out as "already justified". Over one hour, "62.8% of slots put no vote on chain at
all". Some clients (gean and ethlambda were checked) take head votes from the votes in blocks, so each dropped vote
is also a head vote that never reaches other nodes through a block.

> **Status (December 2026).** Issue #1211 is open. Its author asks questions and proposes no fix ("The gap check is a
> safety condition and should not be loosened without analysis"). Earlier proposals from the interop calls aimed at
> the same finality lag: implicit votes for ancestors of the target (call #46), cumulative "additive justification"
> (call #47), and Zeam's "split-target votes" (call #48), for which "no safety argument" had been documented. None of
> them entered the specification before it stopped changing.

## 29.8 Duties, and where signatures and aggregation plug in

So far we treated a vote as a fact. On the wire every vote and every block is signed, and the signatures are
hash-based. This section shows the points where Chapters 26-28 connect to the consensus rules.

### 29.8.1 The three roles

**Proposer.** The proposer of slot N is validator `N % num_validators` (`ValidatorIndex.proposer_for_slot`). With 4
validators, V1 proposes in slots 1, 5, 9, ... There is no randomness, so everybody knows the proposer of every future
slot. That is acceptable on a devnet. On mainnet it would let an attacker plan denial-of-service attacks on future
proposers; Chapter 24 discusses attacks of this kind.

Block building in `block_production.py` has an interesting loop. A vote can be included only if its source is
justified, but including votes is what justifies sources. So `build_block` repeats: select aggregate proofs for vote
data whose source is justified (greedy set cover over the known proofs), apply the state transition, see whether a new
checkpoint became justified, and select again with that checkpoint as possible source. It stops when nothing new is
added. The block may contain at most `MAX_ATTESTATIONS_DATA = 8` distinct vote data. The proposer then signs
`hash_tree_root(Block)` with its proposal key, wraps that signature as a one-signer aggregate, and merges it with the
per-data proofs into one `MultiMessageAggregate`, the `proof` field of `SignedBlock`.

**Attester.** Every validator votes in every slot. In interval 1 it builds the attestation data (section 29.6),
signs `hash_tree_root(AttestationData)` with its attestation key, and publishes a `SignedAttestation` on gossip topic
`attestation_{subnet_id}`, where `subnet_id = validator_index % ATTESTATION_COMMITTEE_COUNT`. With the specification's
value of 1, all validators share one subnet; devnets configured more.

**Aggregator.** An aggregator is a node that chose the role (command-line flag `--is-aggregator`, and an
`is_aggregator` entry in its node record). It collects the raw signatures of its subnet. In interval 2 it builds one
`SingleMessageAggregate` per distinct attestation data, reusing existing proofs where possible, and publishes them on
the global `aggregation` topic. Every node verifies the aggregates and uses them for the safe target and the head.
Non-aggregators never store raw signatures. EIP-8292 (Draft, June 2026) describes this role for Ethereum in general.
Chapter 28 covers the role, its load and its failures; Chapter 30 covers the topics.

### 29.8.2 The signature is tied to the slot

The signature scheme is XMSS, a stateful hash-based scheme (Chapter 26). Each key has a fixed number of one-time
leaves. Lean consensus uses the **slot as the leaf index**: `verify(public_key, slot, message, signature)`. With
`LOG_LIFETIME = 32`, one key has 2³² leaves, enough for 2³² × 4 s, about 544 years of slots. The rule has a strong
consequence: a key must never sign two different messages in the same slot. Behind each leaf is a set of
hash chains. A signature reveals one value in each chain, and the message decides how far along the chain that value
lies. Anyone can walk a chain forward by hashing, but not backward. Two messages reveal two values per chain, and
Mallory can start from the earlier of the two. So she may reach the values of a third message that Alice never signed
(Sections 26.2.3 and 26.3).

Why does the slot make a good leaf number? Every node knows the slot, so the signer needs no memory of its own, and a
verifier can reject a signature with the wrong leaf at once. The price is the consequence above: one key, one message
per slot (Section 26.6 compares this rule with the counter that the beacon-chain specification of Izar uses).

> **Design decision: two keys per validator**
>
> - **The question.** A proposer must sign both its vote and its block in the same slot. With leaf index = slot, one
>   key would sign two messages with one leaf. Discussed from August 2025, agreed in interop call #29 (4 March 2026)
>   and confirmed in call #30 (11 March 2026), specified for pq-devnet-4.
> - **The options.** (a) One key, and a proof that binds the block and the vote together. (b) One key, with even leaf
>   indices for votes and odd ones for blocks. (c) Two independent keys: `attestation_public_key` and
>   `proposal_public_key`.
> - **The choice and the reason.** (b) as a short-term fix, then (c): "Short-term: use even/odd XMSS indices;
>   long-term: dual key system with independent lifetimes" (call #29). Option (a) was rejected because the proofs are
>   "succinct but not zero-knowledge"; the call notes say "Do not assume zero-knowledge properties for consensus layer
>   design".
> - **If we had chosen differently.** With (b), one key covers both duties, so it must have twice as many leaves for
>   the same lifetime, and every client must agree on the index mapping. With (a), a security property that the proof
>   system does not provide would sit under consensus. The cost of (c) is a second key: 52 more bytes per validator
>   in the state, a second key generation, and a second key that must be stored and protected.
> - **Status.** In the `lstar` specification (`Validator` has two `Bytes52` keys); devnets since pq-devnet-4.
>   leanSpec issues #1203 and #1204 note that the specification still has "no durable guard against signing two
>   different messages in one slot".

### 29.8.3 The arithmetic of "every validator, every slot"

This is the central number of the lean design, and the reason the track turned out as it did.

- **Lean at its specification limit.** 4,096 validators vote every 4 s: 4,096 / 4 = 1,024 signatures per second must
  be verified and aggregated.
- **Gasper today.** About 790,000 validators (786,795 on 2026-11-18) vote once per 32 slots of 12 s:
  786,795 / 32 ≈ 24,587 votes per slot, and 24,587 / 12 s ≈ 2,049 per second. BLS adds them together cheaply.
- **Lean rules with today's validator set.** 786,795 / 4 s ≈ 196,699 signatures per second. That is 96 times today's
  rate (32 slots per epoch × 3 times shorter slots = 96).

Now compare with the measured cost of proving. EIP-8292 reports that aggregating 1,000 signatures takes 11.0 s on 2
cores, 3.7 s on 8 cores and 2.6 s on 16 cores. The "PQ networking" talk at the Cambridge workshop in October 2026 assumed
about 1,000 signatures per second (an assumption on its slides, close to the devnet-era benchmarks). At that rate, 196,699 signatures per second would need about 200 aggregators working in
parallel, every second, before any recursive merging. Even the devnets, with tens of validators, saw aggregation take
3-4 s against an 800 ms interval. Chapters 27 and 28 give the full analysis. The conclusion for this chapter is
simple: 3SF-mini's one-vote-per-slot design and post-quantum signatures do not fit together at mainnet scale with the
proving speed of 2026.

## 29.9 The devnet sequence

The lean specification was developed together with six interop devnets. Table 29.8 gives the consensus side of their
history; Chapter 30 gives the networking side (transport, gossip and the interop bugs). The interop-call summaries
for calls #28-#49 are machine-generated (Forkcast), so their numbers are reported, not confirmed in a primary source.

Table 29.8 - Lean devnets (dates from `leanEthereum/pm` and the interop-call summaries)

| Devnet | Completed | What it added | What it showed about consensus |
|---|---|---|---|
| pq-devnet-0 | 2025-10-06 | 4 s slots, 3SF-mini, round-robin proposers, votes without signatures | Three clients (Ream, Zeam, Qlean) finalize with 3SF-mini; no test vectors, so debugging by comparing state dumps |
| pq-devnet-1 | 2026-01-20 | XMSS signatures, aggregation by plain concatenation | With 1 validator per client, losing 2 of 4-5 clients drops below two thirds and stops finality |
| pq-devnet-2 | 2026-02-27 | proof-based aggregation by the proposer (no recursion), sync by block root | 24 hours or more of continuous finality (call #28) |
| pq-devnet-3 | 2026-03-26 | separate aggregators, subnet topics (one subnet configured), 5 intervals of 800 ms, safe target from aggregates | 100,000+ slots finalized, but finality delays of 20-82 slots (3 expected), a median of 2 signatures aggregated per slot (about 13 expected), frequent reorgs |
| pq-devnet-4 | abandoned 2026-06-10 | two keys per validator, recursive aggregation, one aggregate per vote data in blocks | Aggregation P95 3-4 s against 0.8 s; more than 2 subnets failed |
| pq-devnet-5 | spec 2026-05-20, ran from June 2026; a 3-client shared devnet still ran in September 2026 | one proof per block, Goldfish heartbeat deferred | block proof 2.5-2.8 s; finality gaps of 30-45 minutes in a 6-client run; by late July one client measured time to finality under 20-25 slots on 64 nodes; in September the finality stalls of issue #1211 |

Three lessons stand out for consensus.

First, **finality was always limited by aggregation, never by the 3SF-mini rules in the happy path.** When aggregates
arrived on time, finality followed in about 3 slots. When they arrived late, the safe target went stale, targets
scattered, and the ladder of section 29.7.5 turned short pauses into long stalls.

Second, **the fork choice and the proof format interact.** Because a block carries one merged proof, its votes cannot
be taken out and counted for the head (section 29.6.1). A client developer from a beacon-chain team warned about this
in October 2025: "Clients rely on the hability of being able to take out attestations from every block in a reorged
branch and reinsert them all in the canonical branch after a reorg" (spelling as in the original). The devnet-5
design accepted the loss: block
votes count for the head only when the same votes arrive on gossip.

Third, **the slot was too short for the hardware.** The decision to lengthen the slot (call #45) came too late and was
never implemented.

## 29.10 Status in December 2026 and where the ideas went

### 29.10.1 A frozen specification

The last commit that changed the specification on leanSpec `main` is `0b7d33e`, of 2 September 2026. Issues and pull
requests continued into October, but nothing was merged. On 29 November 2026 a last commit (`657c740`, "docs: archive
the repository and point to EthLib") archived the repository. The last summarized interop call was #49 (29 July 2026).
One client, Lantern, was archived in October 2026. Another, ethlambda, announced support for Ethereum mainnet (the
beacon chain) on 30 September 2026.

The deployed devnets and the frozen specification have also drifted apart. leanSpec issue #1210 (22 September 2026) reports
that the specification "specifies XMSS over Poseidon, with a public key of root + parameter [52 bytes]", while every
client on the shared devnet "now runs leanVM's BLAKE2s XMSS, whose public key is the bare 32-byte root", so "the
spec's generated fixtures cannot be consumed". Chapter 26 explains these signature instances.

Lean consensus therefore has the status **Devnet**, with a specification that stopped changing in September 2026. It
is not scheduled for any fork. The archive notice names EthLib as the successor, but EthLib has no lean-consensus
modules as of 23 December 2026, so where the text of lean consensus will live next is not stated. (EthLib is not the
same project as EthCLLib, a Lean 4 framework of the Etheorem project for the beacon-chain specifications.)

### 29.10.2 What moved to the beacon chain

In autumn 2026 the post-quantum work for mainnet moved to `ethereum/consensus-specs`, in two steps. First came two
designs with aggregation, PQ-Gasper and then PQ-DC, both kept in the branch `pq`. Then, in December, a third design
without aggregation appeared, **PQ Orbit** (EIP-8558), and it was the one scheduled. In PQ Orbit at most 8,192
validators attest in an epoch: a **core** of 7,168 with the largest balances, whose votes count for finality and fork
choice, and an **orbit** of 1,024 drawn at random from the others, whose votes are included and paid. That is 256
votes a slot, on one gossip topic, and each signature goes into a block as it is. PQ-Gasper is now the reference for
an aggregation step that may follow, and PQ-DC stays the long-term research line; neither is scheduled. Chapter 31
describes all three. Table 29.9 says what each takes from the lean track.

Table 29.9 - Lean ideas in the beacon-chain post-quantum designs (December 2026)

| Lean idea | PQ Orbit (scheduled, Izar) | PQ-Gasper and PQ-DC (not scheduled) | Note |
|---|---|---|---|
| XMSS signatures | yes, changed | yes, changed | leanXMSS over Keccak-256 at a 160-bit level: signature 2,264 bytes, key 40 bytes; under audit (Section 26.8.4). Lean keeps 2,536 and 52 bytes |
| leaf = slot | no | no | the beacon signer chooses the leaf and keeps a counter (Section 26.6.4) |
| proof-based aggregation (leanVM) | no | yes | the same engine, with recursion (Chapter 27) |
| dedicated aggregator role (EIP-8292) | no | yes, changed | opt-in in lean; in PQ-Gasper 4 aggregators per committee, sampled by effective balance |
| 4 s slots, 5 intervals | no | no | Orbit and PQ-Gasper keep Glamsterdam's 12 s slot; Chapter 31 gives the PQ-DC timing |
| 3SF-mini and its ladder | no | no | Orbit and PQ-Gasper keep Casper FFG; PQ-DC has its own gadget with 8-slot rounds |
| every validator votes every slot | no | no | the arithmetic of section 29.8.3 is the reason |
| fixed set, weight 1, no execution | no | no | all build on the full beacon chain |

The lean question "how can every validator vote often, when a signature is large?" is therefore postponed, not
answered. PQ Orbit avoids it by letting fewer validators vote. Its authors call it an interim design, but nothing
binds a later decision. In the chat of ACDC #194 one idea for the fork after Izar (J*) was to bring leanVM and remove
the orbit, which would let every validator vote again; it is only an idea.

The lean devnets also left people and code: about ten client teams with post-quantum experience, libp2p-over-QUIC
stacks in several languages, the `ethereum/lean-pq-bindings` used by beacon-client teams to prototype, and the
measurements of this chapter. Those measurements, on the cost of aggregation, are part of the background of the choice
of a design that needs none.

The strawmap of 14 December 2026, drawn eight days before the choice, places "leanXMSS attestations" in fork I*,
decoupled consensus in J* and "1-round finality" in L*. The fork I* is now called Izar. The drawing does not show PQ
Orbit, the way in which Izar carries these attestations. Read it as a plan of its date.

### 29.10.3 Open design questions

- **The finality gadget.** 3SF-mini in the frozen specification; a Goldfish heartbeat with trailing finality
  (Buterin 2025; Zanolini, ethresear.ch/t/24418, 2026); decoupled consensus (EIP-8453); one-round finality on the
  strawmap. None of these is scheduled.
- **The ladder.** Should finalization and target selection use the same candidate set (issue #1211)? A written safety
  argument for any change is missing.
- **Slot length.** 4 s in the specification, 6.4-8 s proposed for devnet-5, 12 s in PQ Orbit and PQ-Gasper.
- **Validator set size.** At most 4,096 in `lstar`; at most 8,192 attesters an epoch in PQ Orbit; the strawmap's
  longer-term column says "return to 1M attesters".
- **Aggregators.** Opt-in, sampled or builders; EIP-8292 specifies no rewards yet.
- **Accountability.** `lstar` has no slashing; any mainnet version needs it.

## 29.11 What changes in the post-quantum era

This whole chapter is about the post-quantum era, so this section only collects the dependencies. Lean consensus has
no elliptic curves and no pairings in its consensus objects: votes and blocks are signed with XMSS (Chapter 26) and
combined by hash-based proofs (Chapter 27). Two parts are still classical. The node identity in the network layer is a
secp256k1 key, and the transport is QUIC with TLS 1.3 (Chapters 30 and 38). The lesson of the track is that the
signature swap is the easy part. The hard part is the number of signatures per second that the consensus protocol
asks for, which is a property of the protocol, not of the signature. That is why the next step, Chapter 31, changes
the protocol: the scheduled design, PQ Orbit, cuts the number of votes to 256 a slot.

## Summary

- Lean consensus (first called the beam chain) is a clean-slate consensus layer specified in leanSpec as the fork
  `lstar`: 4-second slots of five 800 ms intervals, a vote from every validator in every slot, XMSS signatures and
  proof-based aggregation.
- It keeps SSZ, LMD-GHOST, source/target/head votes and the two-thirds threshold, and it removes, for the devnets,
  execution payloads, balances, the validator lifecycle, slashing, epochs and proposer boost.
- A node collects votes in a pending pool and lets them change its view only at fixed interval boundaries, which
  limits timing games in a short slot.
- 3SF-mini allows justification only at slots whose distance from the finalized slot is at most 5, a square or a
  pronic number, and it finalizes a justified source when no justifiable slot lies between it and the next justified
  target.
- A validator targets a block behind its head (toward the safe target, at most 3 blocks back, then down to a
  justifiable slot), and takes its source from the head block's own state.
- In the happy path block N is justified by block N+2 and finalized by block N+3, about 12 s after its proposal,
  against 12.8-19 minutes on today's beacon chain.
- The ladder makes the votes of validators with different views converge on the same target, but issue #1211 showed
  that it can also lock finality for over an hour, because finalization refuses jumps across a rung.
- One signature per validator per slot means about 196,699 signatures per second at today's validator count, 96 times
  Gasper's rate; the devnets could not aggregate even tens of validators within the 800 ms interval.
- The leanSpec specification has not changed since 2 September 2026, and the repository was archived on 29 November
  2026. The scheduled beacon-chain design, PQ Orbit, takes over only the hash-based signature; the aggregation engine
  and the aggregator role live on in the unscheduled PQ-Gasper and PQ-DC, and 3SF-mini stays behind.

## Check yourself

1. The finalized slot is 200. Which of the slots 205, 206, 207, 209, 212, 213, 216 are justifiable?
2. With 30 validators of weight 1, how many votes justify a target? Show the integer test.
3. The finalized slot is 50, and slot 59 is justified. Two thirds vote 59 → 62. What is justified, and what is
   finalized? What if the vote were 56 → 62 with 56 justified?
4. In the happy path of Example 29.1, why does the vote of slot N target block N−1 and not block N? What would change
   if the target were the head?
5. A block's merged proof covers votes that the fork choice cannot use for the head until they arrive on gossip. Which
   design choice causes this, and what does a beacon-chain client lose compared with today?
6. Why does a proposer need two XMSS keys in lean consensus, while a beacon-chain proposer signs both its block and its
   attestation with one BLS key?
7. In Example 29.3, at which block is finality restored, and why does the vote of slot 116 contribute nothing?
8. Compute the signatures per second that 3SF-mini would ask for with 131,072 voters per slot and 4 s slots. Compare
   with the 1,024 per second at the `lstar` registry limit.
9. Explain in your own words how issue #1211's stall sustains itself, and why it is a finality stall but not a
   justification stall.
10. Which parts of lean consensus appear in PQ Orbit, which only in PQ-Gasper and PQ-DC, and which in none? Give
    one reason for each part that PQ Orbit leaves out.

### Answers

1. Deltas 5, 6, 7, 9, 12, 13, 16. Justifiable: 205 (δ ≤ 5), 206 (pronic 2 × 3), 209 (square 3²), 212 (pronic 3 × 4),
   216 (square 4²). Not justifiable: 207 and 213.
2. The test is 3 × count ≥ 2 × 30 = 60, so count ≥ 20. With 19 votes, 57 < 60.
3. Deltas: 59 → 9, 62 → 12, between them 60 and 61 (δ 10 and 11), neither justifiable. So 62 is justified and 59 is
   finalized. With 56 → 62: 62 is justified, but 59 (δ 9) lies between and is justifiable, so 56 is not finalized.
4. The target walk goes back toward the safe target, which in slot N is block N−1 (computed at interval 3 of slot
   N−1). If validators targeted their head, a late or partly seen block N would split the votes between N and N−1;
   in the happy path finality would be one slot faster.
5. The decision to merge all proofs of a block into one `MultiMessageAggregate`, which the fork choice does not split.
   Beacon clients today can take attestations out of any block, including a block of a reorged branch, and reuse them;
   in `lstar` the votes of a block count for the head only through their gossip aggregates.
6. XMSS is stateful and lean consensus uses the slot as the leaf index. Signing a block and a vote in the same slot
   with one key would use one one-time leaf twice. BLS keys are not one-time keys, so one key can sign many messages.
7. Block B118 finalizes 112. In slot 116 the safe target is B115, the walk reaches 112 because 113-115 are not
   justifiable, and B116's state already has 112 as justified source: a vote 112 → 112 has its target not after its
   source and is ignored.
8. 131,072 / 4 s = 32,768 signatures per second, 32 times the 1,024 per second at 4,096 validators.
9. A pause lets the head run ahead; validators walk back to different rungs, votes scatter, and the next
   justification jumps past a rung, so the finalization test refuses; finality stays frozen, so the ladder stays sparse
   and the next jump is also long. Justification keeps advancing (fourteen times in the 68-minute episode) while the
   finalized slot does not move.
10. In PQ Orbit: XMSS signatures (as leanXMSS). Only in PQ-Gasper and PQ-DC: leanVM proof aggregation and a dedicated
    aggregator role (Orbit has so few voters that it needs neither). In none: 3SF-mini (Orbit keeps Casper FFG), 4 s
    slots (too short for post-quantum work), every validator voting every slot (too many signatures per second), and
    the fixed validator set without execution (mainnet needs balances, slashing and payloads).

## Terms introduced

- **Beam chain** - the name under which a from-scratch consensus-layer redesign was proposed in November 2024; renamed
  lean consensus in July 2025.
- **Lean consensus** - the redesigned consensus layer of the Lean Ethereum programme, with 4 s slots, per-slot votes,
  3SF-mini finality and hash-based signatures.
- **Lean Ethereum** - the research programme around lean consensus, lean cryptography and related tracks.
- **Ossification accelerationism** - the strategy of batching many architectural changes into one large upgrade so
  that the protocol changes little afterwards.
- **leanSpec** - the Python executable specification and test-vector generator of lean consensus; archived on
  29 November 2026 with a pointer to EthLib.
- **EthLib** - `ethereum/EthLib`, a Lean 4 library of formally verified Ethereum definitions, named in leanSpec's
  archive notice as its successor; as of 23 December 2026 it has no lean-consensus modules.
- **`lstar`** - the single fork defined in leanSpec, named after the strawmap fork L*.
- **Interval** - one of the five 800 ms phases of a lean slot at which a node performs fixed duties.
- **Pending pool / counted pool** - the store's `latest_new_aggregated_payloads` (received but not yet counted) and
  `latest_known_aggregated_payloads` (counted by the fork choice).
- **3SF** - 3-slot finality, a protocol with one voting phase per slot that finalizes an honest block within 3 slots.
- **3SF-mini** - Vitalik Buterin's simplified per-slot finality rule used in lean consensus, with justifiable slots
  and a "no justifiable slot in between" finalization test.
- **Justifiable slot** - a slot whose distance from the finalized slot is at most 5, a perfect square or a pronic
  number.
- **Pronic number** - a number of the form x² + x (2, 6, 12, 20, 30, ...).
- **Tally** - the per-target-root bitfield of validators that voted for a target not yet justified.
- **Safe target** - the deepest block that two thirds of the validators named as head in the current slot's
  aggregates, computed at interval 3.
- **`JUSTIFICATION_LOOKBACK_SLOTS`** - the maximum number of blocks (3) a validator's target walk moves back from the
  head toward the safe target.
- **Proposal key / attestation key** - the two independent XMSS keys of a lean validator, used for blocks and for
  votes respectively.
- **Aggregator** - an opt-in node that proves the signatures of its subnet into aggregates and publishes them on the
  `aggregation` topic.
- **pq-devnet-N** - the numbered lean interop devnets, pq-devnet-0 (October 2025) to pq-devnet-5 (from June 2026).

## Sources and further reading

Primary sources

- leanSpec, `main` at commit `0b7d33e` (2026-09-02), https://github.com/leanEthereum/leanSpec - the code of record:
  `src/lean_spec/spec/forks/lstar/` `config.py`, `timeline.py`, `slot.py`, `state_transition.py`, `fork_choice.py`,
  `validator_duties.py`, `block_production.py` and `containers/`. The repository was archived on 29 November 2026
  (commit `657c740`); read its README for the archive notice.
- EthLib, https://github.com/ethereum/EthLib - the Lean 4 library that the archive notice names as the successor;
  check whether it has gained lean-consensus modules since 23 December 2026.
- leanSpec issue #1211, https://github.com/leanEthereum/leanSpec/issues/1211 - the measured finality stalls caused by
  the justifiability ladder; read it for the data and the four open questions.
- `lean_consensus.pdf` (leanSpec repository, February 2026) - the educational companion; rationale for short slots
  (ch. 3.5), explicit intervals (ch. 3.6) and the 3SF-mini target rules (ch. 6.5.3). It describes a devnet-2-era
  version; where it differs from the code, the code is current.
- Vitalik Buterin, 3sf-mini reference code, https://github.com/ethereum/research/tree/master/3sf-mini - the original
  `consensus.py` and `p2p.py` simulation (last change 2025-04-30).
- D'Amato, Saltini, Tran, Zanolini, "3-Slot-Finality: SSF is not about Single Slot", https://ethresear.ch/t/20927 and
  https://arxiv.org/abs/2411.00558 - full 3SF, its extended justification rule and its slot structure.
- EIP-8292, Post-Quantum Attestation Aggregators (Draft), https://eips.ethereum.org/EIPS/eip-8292 - the aggregator role
  and the proving benchmarks quoted in section 29.8.3.
- leanEthereum/pm, https://github.com/leanEthereum/pm - devnet plans and interop-call notes.
- leanXMSS, https://github.com/ethereum/lean-xmss-specs (commit `d0c79c5`, 22 December 2026) - the signature that the
  beacon-chain specification took over from the lean track, in its present form.

Forum posts, blogs and talks

- Justin Drake, "lean Ethereum", https://blog.ethereum.org/2025/07/31/lean-ethereum - the goals in the programme's own
  words.
- Vitalik Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget", https://ethresear.ch/t/22856 -
  the heartbeat idea that lean consensus deferred and PQ-DC picked up.
- Luca Zanolini, "Why Ethereum needs a dynamically available protocol", https://ethresear.ch/t/24418 - the argument for
  an available chain beside a finality gadget.
- ReamLabs, pq-devnet-0 write-up, https://hackmd.io/@reamlabs/ryYUl04Rle - the first interop, seen by a client team.
- https://leanroadmap.org and https://pq.ethereum.org - the research tracks and the official post-quantum roadmap page.
- https://strawmap.org - the draft fork roadmap (revision of 14 December 2026).
- PQ Interop call summaries #28-#49 (February-July 2026), Forkcast - the decisions on Goldfish, slot length and
  devnet scope quoted in this chapter. They are machine-generated summaries; check important claims in the recordings.

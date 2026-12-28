# Chapter 16. The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots

> **In one paragraph.** Every 12 seconds the network must move one block, its blob data and about 24,600 votes
> between about 8,000 consensus-layer nodes, and each of these messages has a deadline inside the slot. This chapter
> treats the slot as a time budget. We draw the time line for today's mainnet (Fulu), for Glamsterdam (Gloas, with
> enshrined proposer-builder separation, on mainnet from 26 January 2027) and for the inclusion lists of FOCIL
> (specified on top of ePBS, but declined for Hegotá on 10 December 2026): who sends what, on which topic, how large,
> by which deadline. Then we do the arithmetic of what limits the budget: hops, per-hop validation, upload speed,
> latency between continents. Chapters 14 and 15 gave the votes their meaning; Chapters 19, 21 and 23 explain the
> topics that carry them; Chapter 31 explains why post-quantum signatures now compete for the same seconds.

**You need:** Chapters 1, 13, 14 and 15. A working idea of gossipsub (Chapter 5, or the first pages of Chapter 19).
**You will meet again:** Chapters 19 and 20 (how a message crosses the mesh), 21 (attestations and aggregation), 23
(blob columns), 28 and 31 (the slot after BLS), 33 (erasure-coded broadcast), 34 and 35 (EIP-8411 over Waggle, and
SEACAST).

## 16.1 Twelve seconds, many deadlines

Chapter 1 followed one block through slot N. Alice proposed at t = 0 s, Bob's home node in Lisbon received the block
at about t = 2 s, Bob voted before t = 4 s, and aggregators published at t = 8 s. That picture hides a hard question.
Suppose a researcher proposes to double the gas limit, or to add a new message, or to make the slot 10 seconds long.
How do you decide whether the network can carry it?

The naive answer is to look at bandwidth. A slot lasts 12 s, the home node has 20 Mbit/s of upload, so it can send
12 × 20 / 8 = 30 MB per slot. Today's average execution block is about 79 KiB compressed. So, the argument goes, there
is room for blocks a hundred times bigger.

This answer is wrong, and the reason is the subject of this chapter. The 12 seconds are not one budget. They are a
**schedule**: a sequence of **deadlines**, fixed times inside the slot by which a given message must have reached most
of the network. Each deadline cuts the slot into phases, and each phase has its own job. The block must reach the
attesters and be checked before they vote. The votes must reach the aggregators before they aggregate. The aggregates
must reach the next proposer before it builds. A byte added to the block is not spread over 12 seconds. It must cross
the network inside the first phase, together with everything else on the **critical path**: the chain of steps that
must finish before a deadline, where any delay moves the deadline's outcome.

So the useful questions are always the same four:

1. Who sends the message, and to whom?
2. On which channel: which gossip topic, which request, which local API?
3. How large is it?
4. By which deadline must it arrive, and what happens if it is late?

We will answer them for three versions of the slot. The first is today's mainnet (Fulu, since 3 December 2025). The
second is Glamsterdam: it runs on the test networks Sepolia (since 6 October 2026) and Hoodi (since 15 December
2026), and it is scheduled for mainnet on 26 January 2027. The third is Glamsterdam with FOCIL's inclusion lists,
which are specified but belong to no scheduled fork (Section 16.7). Then we will ask what limits the budget
physically, and why the proposal to shorten the slot to 10 seconds was declined for the next fork, Hegotá. Section
16.11 looks at the slot of the post-quantum fork Izar. All statements about status are from 23 December 2026.

### 16.1.1 How the specification writes time

Since 2025 the consensus specification does not write deadlines in seconds. It defines the slot length once,
`SLOT_DURATION_MS: 12000`, and every deadline as a fraction of it in **basis points** (bps), where 10,000 bps is the
whole slot. The helper in `specs/phase0/fork-choice.md` turns basis points into milliseconds with rounding:

```python
def get_slot_component_duration_ms(basis_points):
    return ((basis_points * SLOT_DURATION_MS + BASIS_POINTS // 2)
            // BASIS_POINTS)
```

With `ATTESTATION_DUE_BPS: 3333` this gives (3333 × 12000 + 5000) // 10000 = 40,001,000 // 10,000 = 4000 ms. With
`AGGREGATE_DUE_BPS: 6667` it gives 8000 ms. Table 16.1 lists all deadline constants of the mainnet configuration
(`configs/mainnet.yaml`, consensus-specs commit `b756863`, 25 December 2026).

Table 16.1 - Deadline constants, in basis points and in milliseconds at 12 s

| Constant | bps | ms at 12 s | Fork | Meaning |
|---|---|---|---|---|
| `PROPOSER_REORG_CUTOFF_BPS` | 1667 | 2000 | Phase 0 | a proposer may re-org a late head only if it acts this early in its own slot |
| `ATTESTATION_DUE_BPS` | 3333 | 4000 | Phase 0 | latest time to attest |
| `AGGREGATE_DUE_BPS` | 6667 | 8000 | Phase 0 | latest time to publish an aggregate |
| `SYNC_MESSAGE_DUE_BPS` / `CONTRIBUTION_DUE_BPS` | 3333 / 6667 | 4000 / 8000 | Altair | sync committee, same pattern |
| `ATTESTATION_DUE_BPS_GLOAS` | 2500 | 3000 | Gloas | attestation deadline after ePBS |
| `AGGREGATE_DUE_BPS_GLOAS` | 5000 | 6000 | Gloas | aggregate deadline after ePBS |
| `SYNC_MESSAGE_DUE_BPS_GLOAS` / `CONTRIBUTION_DUE_BPS_GLOAS` | 2500 / 5000 | 3000 / 6000 | Gloas | sync committee, moved like the attestation deadlines |
| `PAYLOAD_DUE_BPS` | 5000 | 6000 | Gloas | payload must be seen by this time to count as timely |
| `PAYLOAD_ATTESTATION_DUE_BPS` | 7500 | 9000 | Gloas | payload timeliness votes due |
| `INCLUSION_LIST_DUE_BPS` | 7500 | 9000 | EIP-7805 feature | inclusion lists due (FOCIL) |
| `SLOT_DURATION_MS_EIP8198` | - | 10000 | EIP-8198 feature | the quick-slots experiment: same bps on 10 s |

Two other timing constants matter for gossip. `MAXIMUM_GOSSIP_CLOCK_DISPARITY: 500` ms is how far a peer's clock may
differ from yours before you treat its message as early or late. `MAX_PAYLOAD_SIZE: 10485760` (10 MiB) is the largest
message that gossip or request/response will carry at all.

The inclusion-list deadline sits under the heading `# EIP7805` of the same file, because FOCIL is a feature outside
the scheduled forks. The file has no deadlines for Izar, so the Gloas values stay in force after that fork.

Keep Table 16.1 in view. The rest of the chapter explains why each number is where it is, and why the numbers in
the lower half of the table are different from those in the upper half.

## 16.2 Today's slot (Fulu, mainnet since 3 December 2025)

### 16.2.1 The time line

Figure 16.1 shows slot N on mainnet.

Figure 16.1 - Slot N on mainnet (Fulu), 12 s

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 100}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    section Block
    beacon_block (global)                   :0, 4000
    section Columns
    data_column_sidecar_0..127              :0, 4000
    section Execute
    newPayload (Engine API, local)          :400, 4000
    section Attest
    beacon_attestation_0..63                :400, 4000
    attestation due (4 s)                   :crit, milestone, 4000, 4000
    section Aggregate
    collect, aggregate                      :4000, 8000
    aggregate due (8 s), aggregate topic    :crit, milestone, 8000, 8000
    section Next block
    best aggregates kept                    :8000, 12000
```

The axis shows seconds from the start of the slot. Each bar is the time in which a job happens, and each red diamond
is a deadline. The deadlines and the three phases (0-4 s, 4-8 s, 8-12 s) are exact. Only the starts of the execute
and attest bars, drawn at 0.4 s, are schematic: each node starts these jobs when the block arrives, and that time
differs from node to node. Attestations leave during the whole bar, each one when its validator has the block, and
all of them by 4 s.

The first phase, from 0 s to 4 s, is the critical path. In it, three things must happen in order for Bob's vote
to be for Alice's block: the block and the blob columns that Bob's node needs must arrive; Bob's consensus client must
run the beacon state transition; and Bob's execution client must execute the payload through `engine_newPayloadV4`.
Propagation and execution share one budget. This coupling is the first thing that the next fork removes.

The second phase, from 4 s to 8 s, belongs to aggregation. Attestations travel on 64 subnets; selected
**aggregators**, about 16 per committee, collect them, combine the BLS signatures into one, and publish a
`SignedAggregateAndProof` on the global topic. Chapter 21 explains this machine in full.

The third phase, from 8 s to 12 s, is for the aggregates to reach the next proposer, whose execution client keeps
improving its candidate payload until the consensus client calls `engine_getPayload`.

### 16.2.2 Who sends what

Table 16.2 is the full list for one slot. Sizes marked "about" are derived from the SSZ containers in the
specification, not measured.

Table 16.2 - Messages of one mainnet slot (Fulu)

| When | Who | What | Channel | Size |
|---|---|---|---|---|
| slot N-1 | next proposer's consensus client to its execution client | `engine_forkchoiceUpdatedV3` with `payloadAttributes`: start building | Engine API (local) | small |
| every epoch | validator, through MEV-Boost | `registerValidator` (fee recipient, gas limit) | builder API (HTTP, off-protocol) | small |
| t ≈ 0 s, often later | proposer through MEV-Boost to relays | `getHeader`, then `submitBlindedBlock` | builder API | header and bid |
| t ≈ 0 s and after | proposer or relay | `SignedBeaconBlock` with the full `ExecutionPayload` | `beacon_block` | mean 79.0 KiB compressed execution block (October 2026, 60M gas limit); at most 10 MiB |
| t ≈ 0 s and after | proposer or relay, plus any node that has the blobs in its pool | `DataColumnSidecar` × 128, one cell (2,048 B) plus one 48 B proof per blob | `data_column_sidecar_{0..127}` | about 2.1 KB per blob per column; about 44 KB per column at 21 blobs |
| on receipt | each node, consensus to execution client | `engine_getBlobsV2`, `engine_newPayloadV4` (timeout 8 s), then `engine_forkchoiceUpdatedV3` | Engine API (local) | up to about 5.8 MB of blobs as JSON; the payload |
| by 4 s | 1/32 of all validators | `SingleAttestation` | `beacon_attestation_{0..63}` | about 240 B |
| by 4 s | 512 sync committee members | `SyncCommitteeMessage` | `sync_committee_{0..3}` | small |
| by 8 s | aggregators, about 16 per committee | `SignedAggregateAndProof` | `beacon_aggregate_and_proof` | at most 16,829 B (from the SSZ types) |
| by 8 s | sync aggregators | `SignedContributionAndProof` | `sync_committee_contribution_and_proof` | small |
| 8-12 s | next proposer's execution client, or builders | payload keeps improving until `engine_getPayloadV5` at t = 0 of the next slot | Engine API, relays | - |

The Engine API rows are local calls between the two clients of one node, not network messages. Table 13.6 in
Chapter 13 is the full list of these calls in one slot, with caller, time, request and response sizes, and timeout;
this chapter only places them in the schedule.

> **Example.** How many bytes does one column sidecar carry for the blobs of one block? A cell is 2,048 bytes and
> its proof 48 bytes, so one blob adds 2,096 bytes to each column. At the BPO2 maximum of 21 blobs: 21 × 2,096 =
> 44,016 bytes, about 44 KB per column, before headers. A node that custodies 4 columns receives about 176 KB of
> blob data per full slot. Chapter 23 explains columns, custody and sampling.

### 16.2.3 "On receipt, or at 4 s"

The attestation deadline is a latest time, not a send time. The honest validator guide (`specs/phase0/validator.md`)
says to attest "when either (a) the validator has received a valid block from the expected block proposer for the
assigned `slot` or (b) `get_attestation_due_ms()` milliseconds has transpired since the start of the slot --
whichever comes first". So attestations do not leave in one burst at 4 s. They spread over the first five seconds.
A study of mainnet data in 2024 found that about 80 % of all attestations are seen by second 5, and that 40 % of the
committee weight is reached "somewhere around second 3.8" (Wahrstätter, ethresear.ch 20309).

Why does 40 % matter? Because of **proposer boost**, the fork-choice rule that Chapter 15 explains. A block that
arrives before the attestation deadline is **timely**. The first timely block of the slot gets extra fork-choice
weight equal to `PROPOSER_SCORE_BOOST: 40` per cent of one slot's committee, until the slot ends. A late block gets
no boost, and attesters who did not see it by 4 s vote for its parent. The next proposer may then build on the
parent and orphan the late block (`get_proposer_head`), if the late block has less than 20 % of a committee's weight,
the parent has more than 160 %, and the re-orging proposer itself acts within 2 s of its own slot
(`PROPOSER_REORG_CUTOFF_BPS`). This is the mechanism by which network latency turns into **reorg risk**: the risk
that a block is removed from the chain. It also sets the price of being late, which matters in Section 16.5.

> **Design decision: a 12-second slot cut into thirds**
>
> - **The question.** How long should a slot be, and how should it be divided? Decided for the beacon chain launch
>   in December 2020.
> - **The options.** Shorter slots (the 12-second figure itself goes back to a 2014 post, "Toward a 12-second Block
>   Time", from the proof-of-work era); equal thirds; uneven phases sized to each job; a fixed send time instead of
>   "on receipt or at the deadline".
> - **The choice and the reason.** 12 seconds with deadlines at 1/3 and 2/3: equal phases for block propagation and
>   validation, for attestation collection and aggregation, and for aggregate propagation. Attesters vote on receipt
>   or at 4 s, so that a fast network gives early votes and a slow network still gives votes.
> - **If we had chosen differently.** Equal thirds assume that the three jobs cost the same, which is not true: a
>   researcher later summarised the problem on the client developers' Discord as "the times don't really scale
>   proportionally". After the Merge
>   the first third also had to hold execution of the payload, and after Deneb the blobs, so the first third is the
>   tight one while the last third is mostly waiting. A fixed send time at 4 s would have made every vote late by
>   design and would have created a burst of 24,600 messages in the same 100 ms.
> - **Status.** Mainnet since 1 December 2020. Gloas replaces the thirds with 25 %, 50 % and 75 % (Section 16.6).

## 16.3 What the measurements say

A schedule is only useful if we know how long each step really takes. Three groups of measurements matter.

**Block arrival.** ProbeLab measured block arrival from Ethereum Foundation sentry nodes in Finland, the United States
and Australia on 14-16 June 2024: 98 % of blocks arrived before 4 s, but the worst block in each measurement window
arrived anywhere between 4 s and almost 12 s. Nodes in or near North America and Europe received messages sooner
than the others (ethresear.ch 19982). In a one-day sample of 5 February 2026, ethPandaOps found block delivery at
"p50 = 1.9s, p99.9 = 3.8s", with "99.94% of blocks arriving within 4s".

**Gossip dispersion.** The time from slot start to arrival mixes two things: when the block is released, and how
long gossip takes to spread it. An ethPandaOps study of 50,318 mainnet blocks (25 April to 2 May 2026) separates
them. It takes the first sighting by any sentry as the start, and measures how long the block then needs to reach the
other sentries. The median dispersion was 104 ms for a 9 KB block and 348 ms for a block of about 238 KB; the 99th
percentile was 427 ms and 1,248 ms. The study fits two lines (sizes in KB after Snappy compression):

```text
p50 dispersion  ≈ 132 ms + 0.93 ms/KB × size
p99 dispersion  ≈ 655 ms + 3.66 ms/KB × size
```

Measured from slot start, a 9 KB block reached the median node at 1,505 ms and a 238 KB block at 2,122 ms. Compare
with the dispersion: of about 1.5-2 s from slot start to arrival, only a few hundred milliseconds are gossip. The rest
is release timing: the proposer, the relay or the builder waits before publishing. Section 16.5 explains why.

**Lateness and reorgs.** A study by Decipher of mainnet data from 1 January to 27 August 2025 (ethresear.ch 23018)
found that slots in which the block or the last blob arrived after 3.9 s had a reorg probability of about 26.7 %,
and that blocks larger than 400 kB more often missed 4 s. Across the Pectra fork the median block first-seen time went
from 1,887 ms to 1,832 ms and the reorg rate from 0.1224 % to 0.1121 %.

> **Example.** What would the fitted lines predict for a Glamsterdam-era payload? Take the October 2026 averages at
> a 60M gas limit: a compressed execution block of 79.0 KiB plus a compressed block access list (Section 16.6) of
> 92.1 KiB, together about 171 KiB, or 175 KB. Then p50 ≈ 132 + 0.93 × 175 ≈ 295 ms, and p99 ≈ 655 + 3.66 × 175
> ≈ 1,296 ms. Both fit easily into a few seconds. Now take 2,000 KB, the size one client developer expects for an
> average contended block at a 200M gas limit: p99 ≈ 655 + 3.66 × 2,000 ≈ 7,975 ms. This number is an extrapolation
> far outside the measured range (the largest blocks in the study were about 240 KB), so do not quote it as a
> prediction. It shows only why people worry: the size term, small today, becomes the main term at 200M gas.

> **Common mistake.** "The block reaches everybody in about 300 ms, so the 4 s deadline is ten times too generous."
> The 300 ms is dispersion after the first sighting. Most of the slack before 4 s is not unused: proposers spend it on
> waiting for better bids, and execution on slow nodes spends another part. Faster gossip alone does not move votes
> earlier, because a rational proposer can wait longer (Section 16.5).

## 16.4 How big a block may be

The size of the message on the critical path is set by two different limits: the **gas limit**, which bounds the
work in a block, and byte limits, which bound its size on the wire. They moved separately.

The gas limit rose from 30M to 36M (January 2025), 45M (July 2025; both dates from ethresear.ch 23018) and 60M (by
November 2025, the default of EIP-7935). The exact mainnet dates of these steps were not pinned to block numbers in
our sources.

Glamsterdam brings a larger step. The mainnet configuration contains a `GAS_LIMIT_SCHEDULE` with one entry:
200,000,000 from epoch 505,600, the epoch of the fork. EIP-8261 (Informational) says what an entry means. It is the
default target of the validator clients and a recommended maximum, and it "changes no consensus rules". An operator
can still choose another value, and a block can still change the limit by at most 1/1024 of the limit of its parent.
So the limit does not jump, it climbs. From 60M to 200M it needs about 1,234 blocks, or about 4.1 hours, if every
proposer raises it as far as it can (our arithmetic). Sepolia moved to 200M after its fork on 6 October 2026.

Bytes per gas is the second lever. Before Pectra, cheap calldata allowed execution payloads of up to 7.15 MB at a
30M gas limit, while the average was about 100 KB (EIP-7623). EIP-7623 (Pectra, May 2025) raised the price of
data-heavy transactions with a **calldata floor** of 10 or 40 gas per byte. The worst case at 30M fell to about
0.72 MB for data-heavy blocks and "approximately 1.26MiB" for blocks built from incompressible data. EIP-7976
(Glamsterdam) raises the floor to 64 gas per byte, which would bring the data-heavy worst case at 45M from about
1.07 MB to about 0.67 MB.

Then there is a hard cap. Gossip will not carry any message larger than `MAX_PAYLOAD_SIZE`, 10 MiB. EIP-7934 (Fulu)
explains why that matters: "blocks exceeding 10 MiB are not propagated by the consensus layer's (CL) gossip protocol,
potentially causing network fragmentation or denial-of-service". It caps the RLP-encoded execution block at
`MAX_BLOCK_SIZE - SAFETY_MARGIN` = 10 MiB - 2 MiB = 8 MiB, so that the block, its beacon wrapper and the encoding
overhead always fit.

> **Example.** When does the worst case hit the gossip cap? EIP-7935 says the cap "should not be a factor below 150M
> gas because this is close to where the current worst-case block size of 1.79 MiB would reach the current 10MiB CL
> gossip limit". The 1.79 MiB is a worst case at 30M gas. Scaling linearly: 1.79 MiB × 150 / 30 = 8.95 MiB, just
> under 10 MiB. A 200M gas limit is above this line, which is one reason why EIP-7976 raises the calldata floor in
> the same fork.

Under Gloas the two byte limits measure different messages. A forum analysis of 22 November 2026 (Wahrstätter,
ethresear.ch 26281; status: Proposed) points out that EIP-7934 checks only `rlp(block)`. The Gloas
`SignedExecutionPayloadEnvelope` also carries the block access list and the execution requests (Section 16.6), and
its only size limit is the 10 MiB gossip cap. The largest valid block that the author found at a 60M gas limit and
Glamsterdam pricing is not a calldata block. It combines zero-byte calldata with skipped EIP-7702 authorizations and
reaches 1,892,706 bytes (1.805 MiB). With Glamsterdam pricing the 8 MiB limit can be hit at a gas limit of 266M. That
is above the 200M of the schedule, but not far above it.

The post proposes two repairs. The first is a header check `gas_limit <= MAX_GAS_LIMIT`, with a maximum of 256M. (It
could be about 500M with the higher prices of EIP-8131 and EIP-8279, but both were declined for Hegotá on 17 December
2026, ACDE #251.) The second is an envelope bound derived from the bid,
`max_envelope_size = C + ceil(k * bid.gas_limit / 64)`. For k = 1.25 it gives about 1.12 MiB plus C at 60M, instead
of 10 MiB. Section 16.7.1 shows why the inclusion lists of FOCIL care.

> **Design decision: bound bytes per block before raising the gas limit**
>
> - **The question.** From 2024 the community wanted higher gas limits. Should the byte size of blocks be bounded
>   first, and how?
> - **The options.** Raise the gas limit and trust average sizes; reprice calldata (EIP-7623, then EIP-7976); add a
>   hard byte cap (EIP-7934); move to faster propagation (Section 16.7.2).
> - **The choice and the reason.** All three bounding steps, in sequence: the calldata floor in Pectra, the 8 MiB
>   RLP cap in Fulu, the higher floor in Glamsterdam. The worst case, not the average, decides whether a block fits
>   the first phase of the slot, and an attacker chooses the worst case. In practice the gas-limit steps were limited
>   more by execution time than by propagation; one client developer said "the bottleneck has by far been execution
>   time".
> - **If we had chosen differently.** Without the calldata floor, a 60M block could have carried about 14 MB of zero
>   bytes (7.15 MB at 30M, doubled): more than the 10 MiB gossip cap, so such a block would never propagate, and the
>   chain could split between nodes that received it by other paths and nodes that did not. Without the RLP cap, a
>   block between 8 and 10 MiB would be accepted by execution but might not fit the gossip message with its
>   wrapper. The honest cost: every floor makes some legitimate data-heavy use more expensive.
> - **Status.** EIP-7623 mainnet since Pectra (7 May 2025); EIP-7934 mainnet since Fulu (3 December 2025); EIP-7976
>   and the 200M schedule: Scheduled with Glamsterdam, on mainnet from 26 January 2027.

After the Pectra floor, large blocks (over 400 kB) became rarer and the reorg rate fell by about 10 % (from 0.1224 %
to 0.1121 %, ethresear.ch 23018). Bounding the worst case paid off directly in the schedule.

## 16.5 The second network: MEV-Boost, relays and timing games

### 16.5.1 A private path for most blocks

So far we described the proposer as building its own block. On mainnet this is the exception. In the ethPandaOps
window of April-May 2026, 95 % of blocks came through **MEV-Boost**: a program that runs next to the consensus client
and buys the execution payload from outside **builders** through trusted **relays**. A builder assembles a payload
from public and private transactions and pays the proposer for the right to have it included. A relay is a server
that receives full payloads from builders, checks them, keeps the best bid, and hides the payload from the proposer
until the proposer has signed. Together they form a second network next to the peer-to-peer one: private HTTP
connections between builders, relays and proposers, outside the protocol and outside the consensus specification.

Figure 16.2 - One MEV-Boost block (builder API, off-protocol)

```mermaid
sequenceDiagram
    participant B as builders
    participant R as relay
    participant P as MEV-Boost + proposer
    participant G as gossip
    loop continuously
        B->>R: payloads, bids
    end
    Note over P: t ≈ 0 s or later
    P->>R: getHeader
    R-->>P: best header
    P->>R: submitBlindedBlock
    R->>G: block and blobs
```

Time runs from top to bottom. All arrows except the last one are private HTTP connections; only the last one enters
the peer-to-peer network.

The proposer signs a **blinded block**: a block that contains only the header of the payload. The relay then
"unblinds" it and publishes the full block and blobs to the gossip network itself. MEV-Boost's defaults show the time
budget of this exchange: `timeout_get_header_ms` is 950 ms, the relay `getPayload` timeout (builder API, not the
Engine API) is 4,000 ms, and after `late_in_slot_time_ms`, 2,000 ms into the slot, MEV-Boost skips the relays and lets
the proposer build locally. The builder specifications give a `BUILDER_PROPOSAL_DELAY_TOLERANCE` of 1 s before falling
back to the local build, and a "circuit breaker" that forces local building when the chain is unhealthy.

Two consequences matter for networking. First, the relay, usually a well-connected data-centre machine, is the one
that uploads the block to the mesh. EIP-7870, which recommends hardware for node operators, notes that MEV-Boost
validators need less upload bandwidth because "the relay will do the same". Second, the ethPandaOps study found that
MEV-Boost blocks and locally built blocks disperse identically once they appear: relays show no head start in gossip.

### 16.5.2 Timing games

Here is the source of the 1.5 s of release time in Section 16.3. A builder's bid grows during the slot, because new
transactions and new arbitrage chances keep arriving. A proposer who asks for the header later gets a larger bid.
Using data from the ultra sound relay (about 185,000 slots, more than 150 million bids in 2023), Schwarz-Schilling and
co-authors estimated "a slope with a coefficient of 0.0065 ETH per second, which represents our estimate for the
marginal value of time" ("Time is Money", 2023). A **timing game** is the practice of delaying a block, or the
`getHeader` request, inside the slot to capture this value.

How late can a proposer be? Until the block risks being orphaned. The block must still gather enough attestations
before the 4 s deadline to beat the late-block re-org rule of Section 16.2.3. Wahrstätter found the 40 % mark
"somewhere around second 3.8", and that "an entity with 30% market share can delay 0.8s longer than a 5% entity"
(ethresear.ch 20309, August 2024), about 0.03 s per percentage point of market share. A large operator can wait
longer because its own attesters, who see its block early, already supply part of the needed weight. Timing games
therefore favour large operators.

> **Example.** What is one second worth? At 0.0065 ETH per second, a proposer that waits 1 s earns about 0.0065 ETH
> more per proposal. A single validator proposes rarely: with about 790,000 validators and 7,200 slots a day, it
> proposes on average once every 790,000 / 7,200 ≈ 110 days. For a large operator with 30 % of the stake, the same
> second is worth 0.3 × 7,200 × 0.0065 ≈ 14 ETH per day. (The slope is a 2023 estimate from one relay; today's value
> may differ.)

The practice is now ordinary. MEV-Boost ships an opt-in timing-games mode with per-relay settings such as
`target_first_request_ms`, the time at which the first `getHeader` request is sent, and `frequency_get_header_ms`,
the interval between repeated requests.

> **Design decision: timing games - tolerate, mitigate or redesign**
>
> - **The question.** Proposers delay blocks to earn more. Should the protocol stop them? Debated since 2022.
> - **The options.** (a) Tolerate the practice and size the deadlines for it. (b) Mitigate through client defaults
>   and social pressure, for example by defining honest behaviour as requesting a header at t = 0. (c) Shorten
>   deadlines so that there is less slack to play with. (d) Redesign the slot so that the payload's timing is
>   separated from the vote (ePBS), or remove the value of waiting (MEV burn).
> - **The choice and the reason.** No single choice. Schwarz-Schilling and Neuder (ethresear.ch 17612, December 2023)
>   argued that timing games are "individually rational to play and cause negative externalities": they take value
>   from the next proposer and cause missed slots and wrong head votes, while "the equilibrium where everyone
>   maximally plays timing games is not more favorable to any one validator than if everyone follows the protocol
>   specifications honestly". In practice option (a) won by default, and the reference MEV-Boost now supports
>   timing games directly. ePBS (Section 16.6) moves the game rather than ending it.
> - **If we had chosen differently.** A strict timeliness deadline at, say, 1 s would cut the slack, but every honest
>   block delayed by the network (98 % arrive by 4 s, far fewer by 1 s) would lose its boost, and reorgs would rise
>   for home stakers far from the relays. Tolerating the games also has a measurement cost: they "obfuscated block
>   arrival timing data", so when the blob count was raised the decision had to rely on data from home stakers only
>   (ethresear.ch 21096, November 2024).
> - **Status.** Under debate. Common mainnet behaviour; under ePBS it becomes a builder reveal timing game.

There is a lesson here for every later proposal. Every millisecond that faster propagation saves is a millisecond that
a rational proposer can spend waiting. Faster gossip widens the window for timing games unless the deadlines move as
well. Keep this in mind when you read claims that a new broadcast scheme "makes blocks arrive earlier".

## 16.6 Glamsterdam: enshrined proposer-builder separation (Gloas)

### 16.6.1 The problem ePBS solves

Look again at the first four seconds of Figure 16.1. The heaviest message of the slot, the execution payload, sits
on the critical path, and every attester must both receive it and execute it before voting. Meanwhile the party that
actually built the payload, the builder, is outside the protocol, and the proposer must trust a relay to publish the
payload after the proposer has signed. Two problems, one cause: the payload is inside the beacon block.

**Enshrined proposer-builder separation** (ePBS, EIP-7732) takes it out. The beacon block carries only the builder's
signed promise of a payload, and the builder publishes the payload itself, later, in a separate message. EIP-7732
names both aims: a "trust-free fair exchange between the beacon block proposer and the builder", and "by removing the
full execution payload size from the consensus block, it allows for faster network propagation on the critical path".

### 16.6.2 The new actors and messages

A **builder** in Gloas is a new staked participant. Builders "are tracked in a separate registry in the beacon state,
they do not take part in any committee, ... and can be staked for as little as 1 ETH" (EIP-7732). A builder makes a
**bid**, a `SignedExecutionPayloadBid`: a signed commitment to a payload's `block_hash`, its `blob_kzg_commitments`,
the root of its execution requests, and the `value` it will pay the proposer. The proposer puts one bid into its
beacon block. A proposer that wants to build its own payload puts a bid with `builder_index` set to
`BUILDER_INDEX_SELF_BUILD`.

After the block is out, the builder reveals the payload in a **payload envelope**, `SignedExecutionPayloadEnvelope`,
which holds the payload, the execution requests, the builder index and the beacon block root. The builder also
publishes the blob columns: under Gloas "this becomes a builder's duty", and the `DataColumnSidecar` loses its signed
block header, its KZG commitments and their inclusion proof, because the commitments now come from the bid in the
block.

Who decides whether the builder revealed on time? A new committee. The **Payload Timeliness Committee** (PTC) has
`PTC_SIZE` = 512 seats per slot. They are filled from the attesters of the slot, with a chance that grows with the
effective balance, and one validator can hold more than one seat. Each member sends one `PayloadAttestationMessage`
saying whether it saw the envelope before `PAYLOAD_DUE_BPS` (6 s), and whether the blob data was available. There is
no subnet and no aggregation step for these votes: all of them, up to 512 messages, go on one global topic, and the
next proposer packs up to `MAX_PAYLOAD_ATTESTATIONS` = 4 aggregated `PayloadAttestation`s into its block.

Finally, proposers announce what they want before their slot. A `SignedProposerPreferences` message carries the
`fee_recipient` and the `target_gas_limit` for an upcoming slot. Bids that do not match the preferences are dropped
on gossip; a proposer that sends no preferences "will not accept any trustless bids for that slot".

### 16.6.3 The time line

Figure 16.3 - Slot N under Gloas (ePBS), 12 s. Mainnet from 26 January 2027

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 100}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    section Bids
    execution_payload_bid (from slot N-1)   :-3000, 600
    section Block
    beacon_block (small)                    :0, 3000
    section Attest
    beacon_attestation_*                    :400, 3000
    attestation due (3 s)                   :crit, milestone, 3000, 3000
    section Payload
    execution_payload                       :1000, 6000
    section Columns
    data_column_sidecar_*                   :1000, 6000
    payload due, aggregates due (6 s)       :crit, milestone, 6000, 6000
    section PTC votes
    payload_attestation_message             :6000, 9000
    PTC votes due (9 s)                     :crit, milestone, 9000, 9000
    section Execution
    next proposer, from 6 s                 :6000, 12000
    other nodes, to 3 s of slot N+1         :6000, 15000
```

Read it like Figure 16.1: bars are jobs, red diamonds are deadlines. The deadlines, the block window (0-3 s), the
PTC window (6-9 s) and the two execution windows are exact (Tables 16.1 and 16.4). So is the start of the bids bar:
nodes ignore a bid for slot N before the PTC deadline of slot N-1, which is 9 s into that slot or -3 s on the axis.
The other starts and ends are schematic. The payload and the columns start when the builder sees its bid in a block,
at about 1-3 s (the bars start at the early end), and attesters start when they have the block. Slot N ends at 12 s;
the second execution bar runs on to 3 s of slot N+1, which is 15 s on the axis.

Table 16.3 gives the details.

Table 16.3 - Messages of one Gloas slot (mainnet from 26 January 2027)

| When | Who | What | Topic | Size |
|---|---|---|---|---|
| ahead of the slot | proposer | `SignedProposerPreferences` | `proposer_preferences` | about 172 B |
| from 9 s of slot N-1 | builders | `SignedExecutionPayloadBid` | `execution_payload_bid` | about 330 B + 48 B per blob commitment; at most 196,932 B |
| t = 0 s | proposer | `SignedBeaconBlock` with the bid, up to 4 payload attestations for slot N-1, and `parent_execution_requests` | `beacon_block` | small: no transactions |
| by 3 s | attesters | `SingleAttestation`; `data.index` signals payload status of an older block (1 = FULL, 0 = EMPTY) | `beacon_attestation_{subnet_id}` | about 240 B |
| after its bid is in the block, by 6 s | builder | `SignedExecutionPayloadEnvelope` (payload with block access list) | `execution_payload` | mean 79 KiB block + 92.1 KiB access list, compressed, at 60M gas (October 2026) |
| with the envelope | builder | `DataColumnSidecar` | `data_column_sidecar_{subnet_id}` | about 2.1 KB per blob |
| by 6 s | aggregators | `SignedAggregateAndProof` | `beacon_aggregate_and_proof` | at most 16,829 B |
| by 9 s | PTC members, 512 seats | `PayloadAttestationMessage` | `payload_attestation_message` | about 146 B each, about 75 KB per slot |
| on envelope arrival; result needed by 12 s (next proposer) or 3 s of slot N+1 (others) | all nodes | `engine_newPayloadV5` (timeout 6 s; see Section 13.5.1) | Engine API (local) | the payload |
| repair | any node | `ExecutionPayloadEnvelopesByRange/ByRoot` v1, at most 128 per request | request/response | - |

The "at most" sizes in Tables 16.2 and 16.3 follow from the SSZ types. In Gloas the lists have an open-ended form
("progressive"), and each list type states the largest number of elements it accepts as its `LIMIT`.
`AggregationBits` accepts 2,048 × 64 = 131,072 bits, and `BlobKZGCommitments` accepts 4,096 commitments. A node checks
the limit while it decodes the message, before it reserves memory for the list.

One kind of evidence stops travelling. From 7 January 2027, shortly before Glamsterdam, until Izar, attester slashings
are switched off: a block that contains one is invalid, and nodes ignore the gossip topic (EIP-8560). Section 15.3.3
explains why.

> **Example.** How much does the PTC cost the network? 512 messages × about 146 bytes = 74,752 bytes, about 73 KiB
> per slot, on one global topic that every node receives. Compare with the attestations of the same slot: about
> 24,600 × 240 bytes ≈ 5.9 MB, spread over 64 subnets, so that a node subscribed to two subnets sees about
> 2/64 × 5.9 MB ≈ 184 KB. The PTC adds a fixed, small load to every node, and in exchange it needs no aggregators.

Three changes in this time line matter for the network.

**The critical path is now small.** The beacon block carries no transactions. Before attesting, a node runs only the
consensus state transition: it checks the block and the bid's signature, not the payload. So the attestation
deadline moves from 4 s to 3 s, and the block has less to carry in that time.

**The heavy bytes move behind the vote.** The payload and the columns travel between the time the builder sees its
bid in a block and 6 s. If the block arrives at about 1-3 s, this window is about 3-5 s. The builder, not the
proposer or a relay, uploads the payload to the mesh.

In practice the builder does not reveal the payload as soon as it sees the block. A payload revealed for a block
that is then dropped shows its contents to the next builder, so the builder waits until votes show that the block
will stay. A forum post of 18 November 2026 measured how long that is on mainnet (Kiraly, ethresear.ch 26264, Xatu
data of 200,972 blocks, 21 October to 17 November 2026). About 60 % of blocks reached the median observing node
1.3-2 s into the slot, and about one in five after 3 s. Votes from half the committee were seen about 0.8 s after
the block, and from 67 % after about 1.1 s. The post proposes **pre-seeding**: once a block includes the bid, the
builder sends the payload encrypted under a fresh key, and the reveal shrinks to a signed 32-byte key. On these
traces the median head start for the ciphertext is 0.8 s (reveal after half the votes) to 1.3 s (reveal at 3 s).
The price is that the builder can decide later, so its free option to withhold grows. Status: Proposed (EIPs pull
request #12706, open).

**Execution leaves the critical path.** EIP-7732 gives "the next proposer half a slot (from `PAYLOAD_DUE_BPS` to the
end of the slot) to validate the payload and every other validator three quarters of a slot (until
`ATTESTATION_DUE_BPS_GLOAS` into the next slot)". In numbers: 12 - 6 = 6 s for the next proposer, and 12 - 6 + 3 =
9 s for everyone else. Today all of this must fit in the first 4 s, together with propagation.

The fork choice must now track the payload separately from the block. Each block has a payload status, `FULL`,
`EMPTY` or `PENDING`. For the block of the previous slot, the PTC votes decide between full and empty. Its payload
counts as timely only if the node itself has the payload and more than half of the 512 seats, that is at least 257,
voted that they saw it in time (`PAYLOAD_TIMELY_THRESHOLD_DENOMINATOR` = 2). The same rule holds for its data
(`DATA_AVAILABILITY_THRESHOLD_DENOMINATOR` = 2). The next proposer builds on the full block unless more than 256
seats voted "not timely" or more than 256 voted "not available" (`should_build_on_full`). For older blocks the
attesters decide, with the payload status in `data.index` (Section 14.8.1).

The builder pays the proposer when its payload is included, or anyway if the block got at least 60 % of the same-slot
attestation weight (`BUILDER_PAYMENT_THRESHOLD_NUMERATOR` / `DENOMINATOR` = 6/10). This protects the proposer
against a builder that sees the block and then withholds the payload.

Gossip validation compares the envelope with its block and its bid: builder index, gas limit, `prev_randao`, parent
hash, timestamp, withdrawals, execution-requests root and the builder's signature. The node also computes the block
hash from the content of the payload and compares it with the hash in the bid. It rejects a payload with an empty
transaction, or with more transactions than the gas limit allows at 4,096 gas each (`MIN_TRANSACTION_GAS`). But a node
forwards the envelope before executing it. That is fast, and it leaves a hole: a valid-looking envelope that is
expensive to execute. On a development network in November 2026, malicious payloads caused execution times of up to
12 s (All Core Devs call ACDC #191, as reported in the machine-made summary of the call; not checked against the
transcript).

**First measurements on Hoodi.** Hoodi is the last test network before mainnet; it forked on 15 December 2026. Six
days later Parithosh Jayanthi reported early data in the chat of the testing call. Before the fork about 1.1 % of the
blocks in slot 0 of an epoch were reorged, after it about 3.6 %. "Most of the variance seems to be from nimbus", one
of the consensus clients, and the share of missed blocks did not change (ACDT #108, 21 December 2026, 00:18:24). On
the call he saw no "real cause for concern" for the mainnet date: "Probably just some early noise" (00:10:50).

The same call settled a part of the time budget. A proposer can also ask a builder for a bid directly, over HTTP.
The consensus-client teams agreed on 500 ms as the default time that it waits for the answer (consensus-layer
breakout, 00:09:28 to 00:16:03; one client may keep another value). Nico Flaig had measured on Hoodi. The worst case
was a node in Sydney or New Zealand, "and even there, the 500MS easily fits", if the client opens the connection
before the slot starts. The wait is taken from the 3 s in which the block must reach the attesters. He gave a reason
to keep it short: "with the PQ fork, the blocks become a lot larger, so we really shouldn't spend a lot of time with
the bid timeout" (00:12:51). Section 16.11 has the numbers.

### 16.6.4 Block access lists and the size of the payload

Glamsterdam also adds **block-level access lists** (BALs, EIP-7928): a list, inside the payload, of every account and
storage slot that the block touches, with the values after each transaction. BALs let execution clients execute
transactions in parallel and let syncing nodes apply state changes without executing (Chapters 10 and 12). For this
chapter only one fact matters: the BAL travels inside the `ExecutionPayload`, so it makes the envelope larger.

The EIP's size analysis (1,000 mainnet blocks from October 2026, 60M gas limit, on average 30.3M gas used and 305
transactions) found a mean BAL of 136.6 KiB raw and 92.1 KiB after Snappy compression, with a 99th percentile of
185.1 KiB and a maximum of 234.6 KiB. The compressed BAL is 1.17 times the compressed block (79.0 KiB). So the
envelope carries about 79.0 + 92.1 = 171 KiB on average today.

> **Example.** Scale this to a 200M gas limit. If blocks stay half full, as in the sample, gas used rises from 30.3M
> to 100M. Linear scaling gives 171 KiB × 100 / 30.3 ≈ 565 KiB per envelope. A client developer estimated "2MB" for
> the average block under contention at 200M gas. The two numbers differ by a factor of about 3.5; the difference is
> what one assumes about how full and how data-heavy blocks become. Section 16.8 uses the larger number to find the
> limits.

The Engine API changes with the slot. In Amsterdam, `engine_newPayloadV5` has a timeout of 6 s, matching the new
execution window. `engine_getPayloadV6`, like every other `getPayload` version, has no timeout at all: in October 2026
execution-apis PR #958 removed the timeout definition because "EL should respond immediately, not delay for better
block" (ACDT #102, machine-made summary). Control of the gas limit moves to the consensus layer:
`ProposerPreferences.target_gas_limit` flows into `PayloadAttributesV4.targetGasLimit`.

> **Design decision: enshrine proposer-builder separation**
>
> - **The question.** By 2024 most blocks were built outside the protocol and published by trusted relays. Should the
>   protocol take over the role of the relay? EIP-7732 was created in June 2024.
> - **The options.** (a) Keep MEV-Boost and relays. (b) ePBS with block auctions: the builder commits to one payload
>   hash in the bid (chosen). (c) Slot auctions: the bid does not commit to a payload hash. (d) Execution tickets,
>   which sell the right to build in advance. (e) Enforce builder payments on the execution layer instead of with a
>   stake on the consensus layer.
> - **The choice and the reason.** Block auctions with staked builders, bids on public gossip, and a PTC. The
>   EIP-7732 Motivation argues for the trust-free exchange, for "faster network propagation on the critical path",
>   for moving execution and data availability off the critical path, and for removing "the increased reorg
>   likeliness of including blob transactions": the builder can broadcast column sidecars "even before attestations
>   for the beacon block have been released". Against payments on the execution layer: a balance check is only cheap
>   "if it the first transaction of the block". An off-protocol builder API stays for proposers who prefer trusted
>   payments.
> - **If we had chosen differently.** With (a), the 4 s critical path would keep both the payload transfer and its
>   execution; at a 200M gas limit, with payloads of 0.5-2 MB, that path would be much tighter (Section 16.8), and
>   relays would remain unpaid trusted parties. With (c), the builder could change the payload after the block, which
>   gives more freedom to the builder and less information to the proposer. The honest cost of (b): four new topics,
>   a new committee, a new payload status in the fork choice, and a builder-reveal timing game in place of the
>   proposer's. On Sepolia after the fork only "4-5 active builders" were seen, "large players absent" (ACDE #247).
> - **Status.** Scheduled for mainnet on 26 January 2027, epoch 505,600 (EIP-7732, Last Call). On Sepolia since
>   6 October 2026 and on Hoodi since 15 December 2026, epoch 143,616. The Hoodi fork came later than planned for
>   reasons unrelated to ePBS (gas-repricing EIPs broke contract assumptions).

> **Design decision: Gloas deadlines at 25 %, 50 %, 50 % and 75 %**
>
> - **The question.** With the payload out of the block, how should the slot be divided?
> - **The options.** Keep 1/3 and 2/3 and add the payload phases after them; move the attestation deadline earlier to
>   make room; lengthen the slot.
> - **The choice and the reason.** `ATTESTATION_DUE_BPS_GLOAS` 2500 (3 s), `AGGREGATE_DUE_BPS_GLOAS` 5000 (6 s),
>   `PAYLOAD_DUE_BPS` 5000 (6 s), `PAYLOAD_ATTESTATION_DUE_BPS` 7500 (9 s). The block now needs only a consensus state
>   transition before the vote, so 3 s is enough; the time saved goes to the payload reveal and the PTC vote, and
>   gives execution half or three quarters of a slot.
> - **If we had chosen differently.** With the old 4 s and 8 s deadlines, the payload would be due at 8 s and the PTC
>   at about 10 s, leaving the next proposer about 2 s to execute the parent before building on it. With 3 s, the
>   block itself has 1 s less: 98 % of blocks arrived within 4 s in 2024, and the share within 3 s is lower. Block
>   timeliness for proposer boost is now measured against 3 s, so late-playing proposers lose a second of slack.
>   Aggregation also loses a second: 3 s instead of 4 s between the two deadlines (Chapter 21).
> - **Status.** Scheduled with Gloas for mainnet on 26 January 2027; on Sepolia and Hoodi since their forks.

> **Design decision: forward only the highest bid**
>
> - **The question.** Builders may send many bids per slot, and bids are public gossip. How does the network avoid
>   being flooded?
> - **The options.** Forward every valid bid; forward only bids higher than the best seen for the same slot and
>   parent; require a minimum increment (pull request 5776, 3 %); forward the best bid at fixed intervals; leave the
>   filter to clients (pull request 5774).
> - **The choice and the reason.** The specification forwards a bid only if it is the highest seen per
>   `(slot, parent_block_hash, parent_block_root)`, caps bids per builder at its balance in whole ETH, and says that
>   implementations "SHOULD include DoS prevention measures". A proposer, however, "SHOULD consider higher-value bids
>   from a builder for its block regardless of how many bids it has already seen from that builder for the same slot
>   and parent"; otherwise a builder could show low bids to the proposer and a high bid to everyone else.
> - **If we had chosen differently.** Forwarding every bid would multiply bid traffic by the number of bids per slot;
>   one relay alone received more than 800 bids per slot in 2023, and 800 × about 330 bytes is about 264 KB per node
>   per slot, more than the average payload today. A minimum increment of 3 % limits spam, but a bid that is better
>   by less than 3 % is not forwarded, so the proposer may never see the best offer.
> - **Status.** Scheduled with Gloas. The specification names possible measures against spam and leaves the choice to
>   the clients.

## 16.7 After Glamsterdam: inclusion lists and faster payloads

Two designs would change the network schedule of the slot again. FOCIL adds inclusion lists. Fast payload broadcast
cuts the payload into chunks. Both were candidates for Hegotá, the fork after Glamsterdam, whose consensus-layer half
is Heze. In the process of EIP-7723, an EIP can be Proposed, Considered, Scheduled or Declined for Inclusion (PFI,
CFI, SFI, DFI) in a fork. FOCIL had been Scheduled and fast payload broadcast Considered; on 10 December 2026 both
were Declined. We study them all the same. Both designs are written down, the problems behind them remain, and a
later fork may take them up.

> **Status (23 December 2026).** FOCIL was the consensus-layer headliner of Hegotá. On 3 December 2026, at All Core
> Devs Execution call #250, its champions withdrew it: "Today we have decided to withdraw our support for FOCIL as a
> headliner for Hegota" (Thomas Thiery, for himself and Jihoon Song). The reason was the push for a minimal
> post-quantum fork after the NSA advisory and the joint statement of large US companies. Erigon named open design
> questions and "a big distraction of R&D resources", Nethermind "the complexity is too high at this stage". All six
> execution-layer client teams agreed. On 10 December the consensus-layer call declined it too. "At one time, we
> thought it was the most important thing we should be doing in Ethereum", said Ben Edgington (ACDC #193, 00:33:47).
> The specification is kept in the feature folder `specs/_features/eip7805/`, "built upon Heze", and its champion
> expects to come back to it "after we transition to PQ". Chapter 25 describes the new fork plan.

### 16.7.1 FOCIL: sixteen more senders per slot

The problem is censorship. After ePBS, a few builders build almost every payload. A builder can leave out a
transaction, and the protocol cannot notice. **FOCIL** (fork-choice enforced inclusion lists, EIP-7805) adds a
small committee of ordinary validators that tell the next builder which transactions it must include.

In each slot, `INCLUSION_LIST_COMMITTEE_SIZE` = 16 validators form the **inclusion list committee**. Each member asks
its own execution client for a list of pending transactions (`engine_getInclusionListV1`, timeout 1 s; the list
"SHOULD NOT include any blob transaction"), signs it, and publishes a `SignedInclusionList` on the global
`inclusion_list` topic. The payload of the next slot must contain those transactions, if they are valid and there
is room. A payload that does not is still valid, but the fork choice does not extend it (`should_extend_payload`).

Figure 16.4 - FOCIL on top of ePBS (feature specification `eip7805`), slots N and N+1

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 130}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 2second
    section Slot N
    slot N                                  :0, 12000
    IL members (16), inclusion_list         :0, 9000
    inclusion lists due (9 s)               :crit, milestone, 9000, 9000
    section Builders for N+1
    read ILs, update the payload            :4000, 12000
    bid for N+1, with inclusion_list_bits   :milestone, 12000, 12000
    section Slot N+1
    slot N+1                                :12000, 24000
    block B (bid covers the ILs)            :milestone, 12000, 12000
    payload P (must satisfy the ILs)        :13000, 18000
    engine_newPayloadV6 → inclusionListSatisfied :18000, 24000
```

The axis runs over two slots: slot N from 0 s to 12 s, slot N+1 from 12 s to 24 s. The only deadline, the red
diamond, is the one for the lists: a list counts only if it arrives in slot N before 9 s, so the lists bar covers
0-9 s. The other diamonds are moments: at the start of slot N+1 the block carries the bid, whose bits cover the
lists. The start of the builders' bar at 4 s is schematic: builders update the payload as lists arrive, and after
the deadline they have the last 3 s of slot N. In slot N+1 the payload and its check follow the Gloas schedule of
Figure 16.3, with the same schematic start of the payload; all nodes run the check, and the bar shows the window of
the next proposer (the others have until 3 s of the slot after).

The inclusion lists for slot N are due at `INCLUSION_LIST_DUE_BPS` = 7500, that is 9 s into slot N. The fork-choice
handler `on_inclusion_list` marks a list as timely only if it arrives "in its slot before the deadline". A builder for
slot N+1 sets 16 `inclusion_list_bits` in its bid, one per committee member whose list it honours. A node forwards
the bid only if those bits cover every timely list that the node itself has seen; otherwise it IGNOREs the bid. The
builder passes the lists to its execution client in `PayloadAttributesV5.inclusionListTransactions`, and every node
checks the result through `engine_newPayloadV6`, which returns `PayloadStatusV2.inclusionListSatisfied`.

The sizes are bounded tightly. The transactions of one list may take at most `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST`
= 8,192 bytes, and the whole signed message at most `MAX_SIGNED_INCLUSION_LIST_SIZE` = 41,112 bytes. So the inclusion
lists of one slot carry at most 16 × 8,192 = 131,072 bytes, or 128 KiB, of transactions. Gossip accepts "the first or
second valid message from this validator": a second, different list from the same member is forwarded, so that
everybody can see the equivocation. A node that missed lists can ask for them with `InclusionListsByIndices` v1.

The check behind "the payload must contain those transactions, if there is room" is a check by gas, nonce and
balance. Section 16.4 showed why gas alone is not enough: a transaction may fit by gas and still push the payload
over a byte limit, and then the builder cannot include it. Wahrstätter's post of 22 November 2026 makes this point
for FOCIL. On 2 December 2026 EIP-7805 added a byte check. A missing list transaction is now excused if appending it
would push the payload past `MAX_IL_PAYLOAD_SIZE` = 8 MiB - 2¹² B = 8,384,512 bytes. The EIP calls this check "a
stopgap": it can go once a cap on the gas limit, or a byte budget per transaction, makes every payload fit.

> **Design decision: FOCIL timing on top of ePBS**
>
> - **The question.** EIP-7805 was written in November 2024 for the slot without ePBS. Where do inclusion lists go in
>   the Gloas slot, and how large may they be?
> - **The options.** The EIP's original schedule: lists by 8 s, a view freeze at 9 s, a builder freeze at 11 s, and
>   attesters checking at 4 s of slot N+1. Forward inclusion lists (EIP-7547), which act one slot later. The
>   schedule of the consensus specification (`specs/_features/eip7805/`): lists due at 75 % of slot N, enforced on
>   the bid and the payload of slot N+1.
> - **The choice and the reason.** The specification's schedule. On 28 November 2026 the EIP itself was rebased
>   onto ePBS with the same shape (commit `fbc43ec`). Lists travel from 0 to 9 s of slot N. The builder adds lists
>   and sets `inclusion_list_bits` from 9 to 12 s. The proposer of N+1 picks a bid whose bits cover the lists it
>   saw, and the attesters of N+1 check the payload. Under ePBS the attesters of N+1 no longer see the payload before
>   they vote, so the check moves to the bid (the bits) and to the payload status (`should_extend_payload`). The
>   committee is small and each list is limited to 8 KiB, "thereby tightly bounding bandwidth" (EIP-7805). Forward
>   lists were rejected because FOCIL is meant to be "same-slot".
> - **If we had chosen differently.** A larger committee or larger lists would raise censorship resistance and the
>   load: 64 members with 32 KiB each would be 2 MiB per slot on a global topic that every node receives, about 16
>   times the 128 KiB of today's design. A deadline later than 9 s would leave builders less than 3 s to update the
>   payload for slot N+1. Already at the specified timing, some execution clients rebuilt the payload from scratch on
>   an inclusion-list update at 6 s and missed blocks, where the consensus layer expected append-only updates
>   (ACDC #190).
> - **Status.** Specified, but in no scheduled fork (EIP-7805, Draft; consensus feature `eip7805`). It was Scheduled
>   for Hegotá as the consensus-layer headliner, and "contested" at ACDC #191 (12 November 2026) because its
>   interaction with post-quantum signatures and with decoupled consensus was unclear. Declined for Hegotá on
>   10 December 2026 (ACDC #193).

### 16.7.2 Fast payload broadcast: chunks instead of one large message

Gossipsub forwards a message only after it has received and validated all of it. This is **store-and-forward**: each
hop costs a full transfer of the message, then validation, then the next transfer. The Motivation of EIP-8411 says it
directly: "a peer must download the full message before it can forward any of it, so each hop adds a full transfer,
leading to increased latency proportional to message size multiplied by hop count". A second problem is that a large
message that is already on its way to a peer cannot be cancelled when the peer gets it from someone else.

**Fast execution payload broadcast** (EIP-8411, created 5 September 2026) replaces the topic `execution_payload` with
`execution_payload_chunks`. The builder cuts the serialised envelope into `TOTAL_EXECUTION_PAYLOAD_CHUNKS` = 64
chunks, without padding, each at most `MAX_PAYLOAD_CHUNK_SIZE` = `MAX_PAYLOAD_SIZE` // 64 = 163,840 bytes. It hashes
each chunk with SHA-256, builds a Merkle tree over the 64 hashes, and puts the root, `payload_chunks_root`, into its
bid. Each `PayloadChunk` carries its index, the chunk, and a Merkle proof of depth 6 (2⁶ = 64 leaves).

The fields of `PayloadChunk` (EIP-8411):

| Field | Size | Note |
|---|---|---|
| `payload_chunks_root` | 32 B | committed in the builder's signed bid |
| `index` | 8 B | must be < 64 (REJECT otherwise) |
| `chunk` | ≤ 163,840 B | |
| `chunk_inclusion_proof` | 6 × 32 B = 192 B | |
| `slot` | 8 B | routing hint, not authenticated |
| `beacon_block_root` | 32 B | routing hint, not authenticated |

A node validates a chunk with one Merkle check against a root it has seen in a valid bid. The EIP then says that the
chunk "MUST be forwarded immediately, without waiting for the remaining chunks or for the beacon block". One client
developer noted that this is cheaper than today: "you need to check a Merkle root instead of a signature". The index
check (REJECT if the index is 64 or more) matters more than it looks: `is_valid_merkle_branch` reads only the low 6
bits of the index, so without the check a chunk with index 64 would verify as chunk 0. The number 64 is "not derived
from measurement"; it leaves room for a later erasure-coded version (64 chunks extended to 128). A KZG commitment was
rejected because it would "place proof generation on the builder's critical path". Section 16.8 does the arithmetic of
the gain; Chapter 33 treats erasure-coded broadcast in general.

> **Status (23 December 2026).** EIP-8411 is a Draft and was declined for Hegotá on 10 December 2026 (ACDC #193,
> 00:57:09): its champion, Kamil Salakhiev, had withdrawn support. Three open pull requests propose changes to the text.
> #12535 separates the block access list from the rest of the envelope and places its bytes first in the chunk stream.
> #12671 (a draft) moves the chunks onto a topic of Waggle, a new experimental protocol for pieces, with bitmaps of held
> and requested chunks and fixed push, announce and request rules (Chapter 34, Section 34.4). #12674 (a draft stacked on
> #12671) adds a chunking descriptor and a rate-1/2 Reed-Solomon code, and leaves the schedule to each node (Chapter 35,
> Section 35.13.2). Chapter 35 also describes SEACAST, the dissemination design from which #12674 is adapted.

> **Design decision: chunk the payload now, or wait for data**
>
> - **The question.** Should Hegotá change how the payload crosses the network, before payload propagation has been
>   shown to be a bottleneck? Debated from September 2026.
> - **The options.** (a) Keep whole-message gossip of the envelope. (b) Segment the envelope into Merkle-committed
>   chunks on one topic (EIP-8411, chosen variant). (c) Use gossipsub partial messages (Chapter 20) or one topic per
>   segment. (d) Add Reed-Solomon or RLNC coding at once (Chapter 33).
> - **The choice and the reason.** The EIP authors and their supporters argue from simulation: about 800-900 ms for
>   about 200 KB blocks today, about 4 s to reach 95 % of nodes for 300-500 KB payloads with EIP-7870-class bandwidth,
>   and a "3-4x latency decrease if we send individual chunks" (Discord, 1 October 2026; the simulation itself was not
>   located). The ACDC #190 summary records "3× propagation improvement". A client developer called it "a must have
>   for FOCIL includers" and expected average blocks of about 2 MB at 200M gas. A builder said that faster propagation
>   is critical given "the somewhat squeezed timeframe for execution payload dispersal in Gloas". On the peer-to-peer
>   call of 7 October 2026 Csaba Kiraly argued for "at least the minimum, the segmentation and the batch publishing"
>   (transcript). The only decision in forkcast's record of that call is that Lighthouse would implement EIP-8411
>   whether or not Hegotá includes it; the "consensus to proceed with minimal segmentation and batch publishing" comes
>   from a machine-made summary. ACDC #190 made the EIP Considered for Inclusion on 29 October 2026; ACDC #193
>   declined it on 10 December, after its champion had withdrawn support.
> - **If we had chosen differently.** With (a), the envelope keeps paying a full transfer per hop, which is harmless
>   at 171 KiB and painful at 2 MB (Section 16.8). The opposing side's case for waiting is serious: "we have 0 data so
>   far that shows that payload propagation will be the bottleneck"; "the bottleneck has by far been execution time";
>   the change "feels like a premature optimization", after the large effort of moving from blobs to columns; and if
>   execution proofs come soon, attesters may stop downloading payloads at all. Another participant noted that
>   builders may spend the saved time: "If propagation is fast, they submit later in their window", which is the
>   lesson of Section 16.5 again. Option (d) gives more robustness but adds encoding work on the builder's path.
> - **Status.** Specified as a draft EIP; declined for Hegotá on 10 December 2026, so (a) is what ships with
>   Glamsterdam. Better broadcast is now discussed for the large blocks of Izar too (Section 31.6.4).

### 16.7.3 Execution proofs on the wire

A zero-knowledge proof that a payload executed correctly would let a node check a block in constant time, without
executing it. **Optional execution proofs** (EIP-8025) put such proofs on a global gossip topic, `execution_proof`,
produced by volunteer provers. A node forwards a proof only if it knows the payload, has no valid proof of the same
type for the same block yet, and has not seen an earlier attempt from the same prover. An ENR key `eproof` marks peers
that understand proofs. The EIP bounds a proof at `MAX_PROOF_SIZE` = 409,600 bytes and allows four proofs per payload:
"4 × 400 KiB = 1.6 MiB", which its authors compare with blob traffic. The consensus-specs feature folder uses
4 MiB and calls the value "not definitive"; the two texts disagree. Provers start when the block arrives, so these
proofs land after the slot's deadlines; they are off the critical path by design.

EIP-8025 was Declined for Hegotá on 15 October 2026 (ACDC #189), for lack of support among consensus client teams. A
related draft, Block-in-Blobs (EIP-8142, also declined for Hegotá), would put the transactions and the BAL into blobs,
so that proof-checking nodes that no longer download payloads still have the data available through PeerDAS. Mandatory
proofs need real-time proving; the strawmap places "mandatory 1-of-1 proofs" in the fork K*, late in 2028.

## 16.8 What limits the budget

We now have three schedules. Each phase in them is a promise that some message crosses the network in some number of
seconds. What decides whether such a promise can be kept? Four physical quantities: the latency of one hop, the
number of hops, the validation work per hop, and the time to upload the message.

### 16.8.1 A simple model of one broadcast

Gossipsub (Chapter 19) sends each message along a mesh in which every node has about D = 8 neighbours per topic. A
ProbeLab model of such a mesh with D = 8 and N ≈ 9,000 nodes found that 8,999.68 of 9,000 nodes are reached after 7
rounds: "the Gossipsub diameter of the Ethereum network is seven" (ethresear.ch 21561, January 2025). Each node
also receives about 4.83 duplicate copies on average. So a message crosses about H = 7 hops before nearly everyone has
it. With store-and-forward, each hop costs:

```text
t_hop = L          (one-way latency to the next peer)
      + S / B      (time to upload a message of S bytes at B bit/s)
      + V          (validation before forwarding)

T_broadcast ≈ H × t_hop          (store-and-forward, along the slowest path)
```

This model is crude. It ignores that a node sends to several peers, which share its uplink, and that the fastest
path, not the average one, decides when a node first receives the message. It is good enough to see which term
dominates.

**Latency.** Our reference network assumes 50-100 ms one way between peers and up to 150-200 ms between continents.
Physics sets a floor: light in optical fibre covers about 200 km per millisecond (about two thirds of its speed in
vacuum), and a point on the opposite side of the Earth is about 20,000 km away along the surface, so one way takes
at least 20,000 / 200 = 100 ms, and real cable routes are longer. Seven hops of 75 ms each are about 0.5 s. No
protocol change removes this term; it can only reduce the number of hops. This is the "physical constraints of
round-the-world latencies" that one researcher named as the true lower limit for the slot. It is also why, in the
words of a client developer, "rewards suck in the southern hemisphere": a node far from the bulk of the network sees
every block later and has less time to vote correctly.

**Validation.** A node must validate a gossip message before forwarding it (Chapter 19). For a block this means the
proposer signature and some consistency checks; for a Gloas envelope, checks against the bid; for an EIP-8411 chunk,
one Merkle proof; for an attestation, one BLS signature. Some checks are heavier: verifying the cell proofs of 64
blobs took about 600 ms on one thread and 56 ms on 16 threads in a client test of February 2025, and about 16 ms for
one blob. Per-hop validation is small for most messages today, but it is multiplied by H. It becomes large when
signatures become large, which is the post-quantum problem (Section 16.10).

**Upload.** This is the term that grows with the message. Here the home node matters. EIP-7870 recommends 50 Mbit/s
down and 25 Mbit/s up for an attester (15 Mbit/s up was the minimum tested), and ProbeLab measured a median upload of
about 20 Mbit/s for nodes outside data centres (ethresear.ch 21096, 2024).

### 16.8.2 Worked example: today's block and a 200M-gas payload

> **Example.** Today's block. Take the mean compressed execution block of 79.0 KiB = 80,896 bytes and the home node's
> 20 Mbit/s upload: S / B = 80,896 × 8 / 20,000,000 ≈ 32 ms. With L = 75 ms and V small, t_hop ≈ 110 ms and
> T ≈ 7 × 110 ms ≈ 0.75 s along a path of home nodes. Measured dispersion was 104-348 ms at the median and up to
> about 1.25 s at the 99th percentile (Section 16.3), so the model is of the right size. Latency, not upload,
> dominates: 75 ms against 32 ms per hop.

> **Example.** A 200M-gas payload under Gloas. Take the 2 MB estimate (2,000,000 bytes) and an EIP-7870 attester
> with 25 Mbit/s upload: S / B = 16,000,000 / 25,000,000 = 0.64 s per copy. Store-and-forward over 7 hops:
> T ≈ 7 × (0.075 + 0.64) ≈ 5.0 s. The Gloas window for the payload runs from the moment the builder sees its bid in
> a block (often 1-3 s) to 6 s, so it is about 3-5 s. A path through slow uplinks does not fit. Now upload is the
> main term: 0.64 s against 0.075 s per hop.

Two remarks keep this honest. First, real paths mix nodes. A data-centre node with 1 Gbit/s uploads the same 2 MB in
16 ms, and along a path of such nodes T ≈ 7 × (0.075 + 0.016) ≈ 0.64 s. The question is how many nodes sit only
behind slow paths, and how late they receive the payload. Second, a forwarding node sends to several peers, not one.
Eight copies of 2 MB at 20 Mbit/s keep the home node's uplink busy for 8 × 0.8 s = 6.4 s, longer than the whole
window. IDONTWANT messages (Chapter 20) cancel some duplicates, but a home node cannot be a full relay for multi-MB
payloads in a 3-5 s window.

### 16.8.3 What chunking buys

With chunking, a node forwards each piece as soon as it has checked it. The hops overlap, like stages of a pipeline.
The following is our own extension of the crude model above, not a formula from EIP-8411 or from a measurement. For
a message cut into k chunks, the broadcast time becomes about one full transfer plus H small hops:

```text
T_chunked ≈ S / B + H × (L + S / (k × B) + v)
```

> **Example.** The same 2 MB payload in k = 64 chunks of 31,250 bytes. One chunk at 25 Mbit/s takes
> 250,000 / 25,000,000 = 10 ms. With a Merkle check v of about a millisecond, T ≈ 0.64 + 7 × (0.075 + 0.010)
> ≈ 1.24 s, against about 5.0 s for whole-message gossip: a factor of about 4 in our model. This is of the same size
> as the "3-4x" reduction that EIP-8411 supporters report from simulation (Section 16.7.2), but it is our estimate,
> not a result of that simulation.

Chunking does not reduce the bytes a node must upload: each chunk still goes to several peers. It reduces the time
until the first copies arrive everywhere, and it lets a node stop sending chunks that a peer already has. It also
does nothing for the latency term. With H = 7 and L = 75 ms, about 0.5 s of every broadcast is fixed.

### 16.8.4 The time budget, side by side

Table 16.4 puts the main windows of the schedules next to each other. Its last column is the slot of the post-quantum
fork Izar, which Section 16.11 explains.

Table 16.4 - Main windows of the slot (12 s unless stated)

| Window | Fulu (mainnet) | Gloas (mainnet from 26 January 2027) | Gloas with FOCIL (not scheduled) | EIP-8198, 10 s (declined) | Izar with PQ Orbit (scheduled, no date) |
|---|---|---|---|---|---|
| block to attesters, including what must be checked before voting | 0-4 s: block, columns, execution | 0-3 s: small block, consensus checks only | as Gloas | 0-2.5 s | 0-3 s: block with 0.58 MB of signatures, at most 2.32 MB |
| attestation to aggregate | 4 s | 3 s | 3 s | 2.5 s | no aggregates |
| payload and columns to the PTC | (inside the first window) | about 1-3 s to 6 s | as Gloas | to 5 s | as Gloas |
| execution of the payload | inside 0-4 s | 6 s (next proposer), 9 s (others) | as Gloas | 5 s, 7.5 s | as Gloas |
| PTC votes | - | 6-9 s | 6-9 s | 5-7.5 s | 6-9 s |
| inclusion lists | - | - | until 9 s of slot N | until 7.5 s | - |

Read the first two columns, and you see the direction of the forks: the heavy work moves out of the first window, and
new messages fill the later windows. Izar turns this around in one point, because its block is heavy again. Read the
table row by row, and you see what a shorter slot costs: every window shrinks by the same fraction, but the fixed
costs do not.

## 16.9 How short can the slot be?

### 16.9.1 Why shorter slots

A shorter slot gives users faster confirmation, gives arbitrageurs less time between blocks (which lowers the value
of some MEV), and spreads the same bandwidth over more, smaller blocks. EIP-7782 names this "Bandwidth Smoothing".
It does not raise throughput. As one researcher put it, "shorter slots is not a scaling EIP: reducing slot time implies
to reduce the gas limit and blob count in tandem". At a 60M gas limit and 12 s, the chain processes 60M / 12 = 5M gas
per second; at 10 s, a 50M limit gives the same 5M gas per second.

### 16.9.2 The proposals

**EIP-7782, "Reduce Block Latency"** (Draft, created 5 October 2024), proposes 6-second slots through a `SLOT_SCHEDULE`,
halves the gas limit and the blob target and maximum, and sets the deadlines at "Block proposal at 0 ms /
Attestations at 3000 ms / Aggregates at 4500 ms". Its Motivation includes the network argument: "It is impractical to
increase block sizes beyond 10MiB without substantial networking changes". A specification pull request for 6-second
slots was closed unmerged on 2 June 2026. EIP-7782 is not in the Hegotá lists.

**EIP-8198, "Quick Slots"** (Draft, created 17 March 2026) is more careful. It replaces `SLOT_DURATION_MS` with a
`SLOT_DURATION_SCHEDULE`, whose entries may change only at fork epochs and only to multiples of 1,000 ms. The mainnet
entry at `HEZE_FORK_EPOCH` would be 10,000 ms. Its own motivation: "Nobody knows the safe minimum slot duration with
today's client implementations, and the bottleneck is not picking a number: it is the twelve-second assumption
hardcoded across every consensus and execution client." The EIP adjusts everything that counts in slots:

- Deadlines stay in basis points but are "pinned to the fork", because "propagation, aggregation, and block building
  carry fixed overheads". At 10 s the Gloas fractions give 2.5 s, 5 s, 5 s and 7.5 s.
- `MAXIMUM_GOSSIP_CLOCK_DISPARITY`, `TTFB_TIMEOUT` and `RESP_TIMEOUT` "MUST NOT be rescaled": they describe the
  network, not the slot.
- `EPOCHS_PER_SUBNET_SUBSCRIPTION` stays 256 epochs, so long-lived subnets rotate every 256 × 32 × 10 s = 81,920 s ≈
  22.8 hours instead of 256 × 32 × 12 s = 98,304 s ≈ 27.3 hours.
- Blob retention is redefined in time, `MIN_BLOB_DATA_RETENTION_MS = 1572864000`, about 1,572,864 / 86,400 ≈ 18.2
  days, because rollup challenge windows are measured in days, not slots.
- The execution layer reads the time between headers. The base fee may change by at most `min(slot_duration, 12)/96`
  per block, and the gas target is lowered by 5/6 before the fork (for example 100M to about 83.3M); without that
  coordination, gas per second would overshoot by up to 20 %.

A third option was discussed without an EIP: "quick blocks without quick slots", keeping the 12-second consensus
slot and producing execution blocks more often.

> **Design decision: deadlines in basis points, pinned to the fork**
>
> - **The question.** Should deadlines be written in seconds, in fractions of the slot, or per fork?
> - **The options.** Compile-time presets in seconds (the original form); configuration values in milliseconds;
>   fractions in basis points of `SLOT_DURATION_MS`; basis points that each fork may retune.
> - **The choice and the reason.** Deadlines moved from presets to `config.yaml` because, as a testing engineer put it,
>   "otherwise testing is gonna be very difficult", and then to basis points. EIP-8198 adds the pinning: the
>   fractions belong to a fork, because "propagation, aggregation, and block building carry fixed overheads, so each
>   deadline may need individual tuning when the duration changes".
> - **If we had chosen differently.** With seconds, every slot-length experiment would need new client builds. With
>   fractions that scale automatically, a 6 s slot would cut the aggregation window of Gloas from 3 s to 1.5 s, while
>   the hop latency of 0.5 s per broadcast and the aggregation work stay the same; the fixed costs would take a
>   larger share of each window.
> - **Status.** Basis points in the specifications (mainnet configuration); pinning only in the EIP-8198 feature
>   specification, merged on 25 September 2026.

### 16.9.3 The arguments about the network

The debate of 2025-2026 used the measurements of Section 16.3 and the arithmetic of Section 16.8.

*For a moderate cut.* An analysis of attestation timings for 6-second slots (Silva, ethresear.ch 23016, using August
2025 data) found that block propagation p95 was about 800 ms after the relay published, while block arrival p95 was
3.3 s after the slot start, which "suggests that the start of the slot is not being solely used for block
propagation": timing games, again. Per-subnet attestation arrival p95 averaged 3,590 ms. One researcher argued that
"10s threads a good needle, where it's very very unlikely that we'd regret in the future having moved to 10s in
Hegotá"; another warned that "6 second-slots is possibly too much alongside FOCIL... eight seconds may be more
realistic. Even ten seconds would be a meaningful improvement."

*Against, or for later.* The fixed costs do not shrink: hop latency, the geography of the southern hemisphere, the
work of aggregation. One researcher framed the aggregation question as whether, for each committee, "an aggregate is
available that includes most of the honest attestations". Others asked whether zero-knowledge proving, then
requiring very expensive hardware, should limit slot cuts. And every source on slots well below 10 s ties them to
chunked or coded propagation: "something like 8411 is likely on the critical path of much shorter slots".

### 16.9.4 November 2026: quick slots declined for Hegotá

On 12 November 2026, at All Core Devs Consensus call #191, EIP-8198 moved from Considered to Declined for Inclusion in
Hegotá. Its champion's team withdrew it to concentrate on post-quantum consensus; their public statement was "We will
withdraw quick slots from Hegotá and commit to dedicating our resources to pqai27". The transcript records the network
argument behind it: "If we had 10-second slots, I'm pretty certain that Gasper and PQ would not work with 10
seconds", and, about FOCIL, "with ILs that are kilobytes and several kilobytes, it's very unlikely to be able to be
possible with Gasper. We are already not sure if we can actually make Gasper with 12 seconds."

The argument was about PQ-Gasper, the post-quantum design that was discussed at that time. In short: today's
attestations are signed with BLS, whose 96-byte signatures can be added together cheaply, and aggregation fits in the
3-4 s between the attestation and aggregate deadlines. Post-quantum signatures are much larger and cannot be added. A
leanXMSS signature has 2,264 bytes (the scheme is under audit; Chapter 26, Section 26.8.4). PQ-Gasper combines the
signatures by a proof. For 1,300 signatures, a little less than one committee, the leanVM README of 22 December 2026
reports 0.75 s on a fast laptop (Apple M4 Max). An eight-core desktop needs about 1.0 s (Chapter 27). In the first
PQ-Gasper draft, which kept the Gloas schedule, this proving had to fit into the 3 s between 3 s and 6 s; at 10 s it
would have had 2.5 s. Later drafts stagger the four aggregators of a committee and give each a fixed 20 % of the slot
to prove: 2.4 s at 12 s, 2.0 s at 10 s (Chapters 28 and 31).

PQ Orbit, the design that was scheduled on 22 December 2026, has no aggregation, so this argument does not apply to
it. Another argument takes its place. A block of PQ Orbit carries the signatures themselves, and it must cross the
network in the 3 s before the votes. A shorter slot would cut exactly this window (Section 16.11).

> **Design decision: how far the slot can shrink, and when**
>
> - **The question.** Should Hegotá shorten the slot, and to what?
> - **The options.** (a) 6 s (EIP-7782). (b) 10 s with schedule infrastructure (EIP-8198). (c) Keep 12 s and ship the
>   infrastructure only (the EIP-8198 fallback: a schedule entry of 12 s). (d) Quick blocks without quick slots.
>   (e) Post-quantum consensus first, shorter slots later.
> - **The choice and the reason.** (e). On 26 October 2026 the core developers found "no consensus to merge
>   shorter-slots machinery into Heze main spec"; on 12 November 2026 EIP-8198 was declined for Hegotá. The deciding
>   argument was not payload propagation but the size and aggregation cost of post-quantum signatures, which were
>   expected to need every second of the 12-second slot.
> - **If we had chosen differently.** With (b), every window in Table 16.4 would be 1/6 shorter: the payload window
>   would end at 5 s, the PTC at 7.5 s, and aggregation would have 2.5 s instead of 3 s. That is probably fine for BLS
>   and probably not for post-quantum aggregation. With (a), aggregation would have 1.5 s, and a 2 MB payload could
>   not cross seven store-and-forward hops on home uplinks in the 1.5-3 s left. The honest case for (b): users would
>   have had faster blocks in 2027, and one reply in the public debate argued that "Ethereum cannot win with
>   12-second slots, and it cannot win unless it's post-quantum. We have to find a way to do both."
> - **Status.** EIP-8198: Declined for Hegotá (12 November 2026); its feature specification remains. EIP-7782: not in
>   any fork list. The strawmap of 14 December 2026 places quick slots in the fork K* (late 2028) and further "slot
>   duration decreases" from L* on, towards a north star of "fast L1: finality in seconds". Six weeks earlier it had
>   quick slots one fork sooner, in J*.

## 16.10 Back to the opening question

We started with a naive calculation: 30 MB of upload per slot, so room for blocks a hundred times larger. We can now
say what is wrong with it. The slot is a sequence of windows, and the heavy message must cross the whole network,
about seven hops, inside one window of a few seconds, at the speed of the slowest uplinks on the path, after the
proposer has spent part of the window on timing games. Today's 79 KiB block uses a small part of its window, and
latency, not bandwidth, dominates. A 2 MB payload at 200M gas would use most of the Gloas payload window, and
upload would dominate.

Gloas answers this: it moves the payload and its execution behind the vote and gives each job its own window. The
other designs of this chapter wait. FOCIL would add inclusion lists in a later window. EIP-8411 would pipeline the
hops of the payload. A shorter slot would shrink every window at once, and that is why it has to wait longest: the
next large message on the critical path is not the payload but the signatures of the post-quantum votes.

## 16.11 What changes in the post-quantum era

Almost every message in this chapter carries a BLS signature: blocks, bids, envelopes, attestations, aggregates,
PTC votes, inclusion lists, proposer preferences. BLS uses pairings on an elliptic curve, which a quantum computer
breaks (Chapter 25). The bid and the column sidecars also carry KZG commitments and proofs, which rest on pairings as
well (Chapter 40).

Replacing them changes the sizes in the schedule, not only the cryptography. The fork that does it for the consensus
layer is Izar. Its design, **PQ Orbit** (EIP-8558), was scheduled on 22 December 2026; the fork has no date yet. The
deadlines are those of Gloas: votes at 3 s, payload at 6 s, PTC votes at 9 s. Only the aggregate deadline has no job
any more. Section 31.6 describes the design in full. Here we ask what it does to the windows of this chapter.

- **Attestations.** A BLS signature is 96 bytes; a leanXMSS signature is 2,264 bytes. If every one of about 24,600
  attestations per slot carried one, the attestation traffic of the network would grow from about 24,600 × 240 B ≈
  5.9 MB to 24,600 × (240 - 96 + 2,264) B = 24,600 × 2,408 B ≈ 59.2 MB per slot, ten times as much. PQ Orbit avoids
  this by letting fewer validators vote: at most 8,192 in an epoch, so 256 in a slot. Their votes are 256 × 2,408 =
  616,448 bytes. They use one subnet that every node follows. A node on two of today's 64 subnets receives about 184
  KB of votes per slot (Section 16.6.3), so this is a little more than three times as much.
- **Aggregation.** There is none. Signatures of this kind cannot be added, and nothing is proved. Every node checks
  and counts the single votes, and the proposer of the next slot copies the signatures into its block. The proposer
  has the time from 3 s to 12 s to collect them.
- **The block.** This is the new weight on the critical path. The block of Gloas is small; the block of PQ Orbit
  normally carries 256 × 2,264 = 579,584 bytes of signatures. After missed slots it can carry up to 1,024 signatures,
  which are 2,318,336 bytes. All of this must reach the attesters before they vote at 3 s.
- **The PTC.** The committee shrinks to `PTC_SIZE_IZAR` = 32 seats. Its votes take 32 × (146 - 96 + 2,264) = 32 ×
  2,314 = 74,048 bytes per slot, almost exactly the 74,752 bytes of Gloas. With 512 seats they would take 1,184,768
  bytes, about sixteen times as much. The price is a smaller sample. The votes are also no longer packed into blocks.
- **Per-hop validation.** A node verifies before forwarding. A leanXMSS signature is checked with hashes, which is
  fast: we estimate about 6 ms of one core for all 256 votes of a slot (Section 31.6.4). The problem of PQ Orbit is
  the bytes, not the computation.

> **Example.** Does the block of PQ Orbit fit into its window? We use the model of Section 16.8 with 25 Mbit/s of
> upload, 75 ms per hop and 7 hops, and count only the signatures. The normal block needs 579,584 × 8 / 25,000,000 ≈
> 0.19 s per copy, so T ≈ 7 × (0.075 + 0.185) ≈ 1.8 s. That fits into 3 s if the proposer does not wait long. The
> largest block needs 0.74 s per copy, so T ≈ 7 × (0.075 + 0.742) ≈ 5.7 s. That does not fit. Cut into 64 chunks, the
> same block would need about 1.4 s. As in Section 16.8, this is a crude model of a path of home nodes, not a
> measurement. Section 31.6.4 reports simulations, in which plain gossipsub was indeed too slow for the slowest
> nodes.

How much must a node receive in total? Csaba Kiraly counted one copy of every message that the rules make a node
receive, for a node that samples 8 columns. On mainnet today it is at least 1.26 MB per slot. Under PQ Orbit, with
the larger payloads of a 200M gas limit, it is 2.70 MB (note of 23 December 2026). Gossip delivers several copies, so
the real traffic is a multiple of this.

PQ-Gasper, the design with aggregation, is specified but not scheduled. It may return in a later fork. Its slot looks
different: every validator still votes once per epoch, proofs of 252 KiB replace the BLS aggregates of 493 bytes, and
the aggregates move behind the Gloas deadline, to 7.2-9.0 s, with 2.4 s of proving for each. Chapters 27 and 28
explain why proofs replace addition. In Kiraly's count, made for 736,000 validators, a node receives 9.47 MB per slot
under PQ-Gasper.

So the post-quantum transition spends the same seconds that a shorter slot would take away. In November 2026 this
argument stopped the 10-second slot (Section 16.9.4). Chapter 31 compares PQ Orbit, PQ-Gasper and PQ-DC by these
budgets, and Chapter 33 asks whether erasure-coded broadcast can give some of the seconds back.

## Summary

- A slot is not one budget of 12 seconds but a schedule of deadlines; each heavy message must cross about seven
  gossip hops inside one window of a few seconds.
- Today (Fulu) the block, its blob columns and the execution of the payload all share the first 4 s; attestations
  are due "on receipt or at 4 s", aggregates at 8 s.
- Measurements show that only a few hundred milliseconds of the time to a block's arrival are gossip; most of the
  rest is release delay, because proposers play timing games worth about 0.0065 ETH per second (2023 estimate).
- Block size was bounded before gas limits rose: a calldata floor (Pectra), an 8 MiB RLP cap under the 10 MiB gossip
  limit (Fulu), and a higher floor in Glamsterdam.
- ePBS (Gloas, mainnet on 26 January 2027, on Sepolia and Hoodi already) takes the payload out of the beacon block:
  attest at 3 s, payload and aggregates at 6 s, PTC votes at 9 s, and execution moves off the critical path.
- The gas limit target rises to 200M with the same fork. The limit climbs by at most 1/1024 per block, so this takes
  at least about four hours.
- FOCIL (EIP-7805) adds 16 inclusion lists of at most 8 KiB each, due at 9 s of slot N and enforced on the bid and
  payload of slot N+1. It is specified, but it was declined for Hegotá on 10 December 2026.
- Store-and-forward gossip makes broadcast time grow with size × hops; for a 2 MB payload on 25 Mbit/s uplinks that
  is about 5 s, and chunking (EIP-8411, declined for Hegotá) brings it to about 1.2 s in our model.
- The latency term, about 0.5 s for seven hops, cannot be removed by protocol design, and the speed of light puts
  the far side of the Earth at least 100 ms away.
- Quick slots (EIP-8198, 10 s) were declined for Hegotá on 12 November 2026, because post-quantum signatures were
  expected to need the full 12-second budget; the strawmap places shorter slots in K* and later.
- Under PQ Orbit (Izar, scheduled without a date) the deadlines stay and aggregation disappears. The block carries
  0.58 MB of signatures, at most 2.32 MB, and must reach the attesters before 3 s.

## Check yourself

1. A proposer publishes its block at t = 3.5 s on today's mainnet. Explain, step by step, what can happen to it.
2. Compute the payload window under Gloas if the block reaches the builder at 2.2 s. What changes at a 10 s slot?
3. Why does faster gossip not automatically make attestations earlier?
4. Using the fitted dispersion lines of Section 16.3, compute the p99 dispersion for a 100 KB block. Why must you not
   use the same lines for a 5 MB block?
5. Why did ePBS make it possible to move the attestation deadline from 4 s to 3 s?
6. In the model of Section 16.8, which term dominates for today's block, and which for a 2 MB payload? What does
   chunking change, and what does it not change?
7. What would forwarding every valid builder bid cost, and why must a proposer still accept higher bids from a
   builder it has already heard from?
8. A colleague says: "10-second slots give us 20 % more throughput." Correct the statement.
9. Why do `MAXIMUM_GOSSIP_CLOCK_DISPARITY` and `RESP_TIMEOUT` stay unchanged in EIP-8198, while the deadlines scale?
10. Compute the bytes of PTC votes per slot under PQ Orbit (32 seats, 2,264-byte signatures) and compare them with
    Gloas. What would they be if the committee had kept 512 seats?
11. A block of PQ Orbit follows three missed slots and carries 1,024 signatures. Use the model of Section 16.8
    (25 Mbit/s, 75 ms, 7 hops) to decide whether it reaches the attesters in time. Which two changes would help?

### Answers

1. It arrives after many attesters' 4 s deadline or close to it, so many vote for its parent, and it gets no
   proposer boost if it arrives after 4 s. If it has less than 20 % of a committee's weight, the next proposer may
   re-org it (`get_proposer_head`), provided the parent is strong and that proposer acts within 2 s.
2. From 2.2 s to `PAYLOAD_DUE_BPS` = 6 s: 3.8 s. At 10 s the payload deadline is 5 s, so 2.8 s, and the block itself
   is due by 2.5 s.
3. Because a rational proposer spends saved milliseconds on waiting for higher bids; the deadline, not the gossip
   speed, decides how late it can publish.
4. 655 + 3.66 × 100 = 1,021 ms. The lines were fitted to blocks of up to about 240 KB, and for large messages the
   size-dependent upload term grows in a way the measured range does not show (store-and-forward per hop).
5. The beacon block no longer carries the payload, so before voting a node only receives a small block and runs the
   consensus state transition; payload transfer and execution moved to later windows.
6. Latency (75 ms against 32 ms per hop) for today's block; upload (0.64 s against 0.075 s) for 2 MB. Chunking
   overlaps the hops so the upload is paid about once instead of seven times; it does not reduce the bytes a node
   uploads and does not remove the hop latency.
7. Hundreds of bids per slot at about 330 bytes each, hundreds of KB per node per slot. If the proposer ignored later
   bids, a builder could show low bids to the proposer and a high bid to the rest of the network.
8. Throughput is gas per second. A 10 s slot with the gas limit lowered by 5/6 keeps the same gas per second;
   EIP-8198 coordinates that reduction. Shorter slots give faster confirmation, not more capacity.
9. They describe the network (clock error, round-trip times of requests), which does not change with the slot
   length; deadlines describe phases of the slot.
10. One vote is 146 - 96 + 2,264 = 2,314 bytes, so 32 × 2,314 = 74,048 bytes, almost the same as Gloas's
    512 × 146 = 74,752 bytes. With 512 seats it would be 512 × 2,314 = 1,184,768 bytes, about 16 times Gloas.
11. The signatures are 1,024 × 2,264 = 2,318,336 bytes, or 0.74 s per copy. T ≈ 7 × (0.075 + 0.742) ≈ 5.7 s, but the
    votes are due at 3 s, so it is late on a path of home nodes. Chunking helps: 0.74 + 7 × (0.075 + 0.012 + 0.001) ≈
    1.4 s. Fewer signatures per block help too, at the price of a longer backlog of votes.

## Terms introduced

- **Schedule (of a slot)** - the sequence of deadlines that divides a slot into phases, each with its own job.
- **Deadline** - a fixed time inside the slot by which a message must reach most of the network to count.
- **Critical path** - the chain of steps that must finish before a deadline; a delay in any step delays the outcome.
- **Basis points (bps)** - a deadline written as a fraction of the slot, in units of 1/10,000 (`*_DUE_BPS`).
- **Timely block** - a block of the current slot received before the attestation deadline; it may get proposer boost.
- **Reorg risk** - the probability that a block is later removed from the canonical chain, for example because it
  was late.
- **MEV-Boost** - software next to the consensus client that buys execution payloads from builders through relays.
- **Builder** - a party that assembles execution payloads and pays proposers; under ePBS a staked protocol participant.
- **Relay** - a trusted server in MEV-Boost that holds builders' payloads, serves headers and publishes unblinded
  blocks.
- **Blinded block** - a beacon block signed by the proposer that contains only the header of the payload.
- **Timing game** - delaying a block or a header request inside the slot to capture more MEV.
- **Calldata floor** - a minimum gas price per byte of transaction data that bounds the byte size of blocks (EIP-7623).
- **ePBS (enshrined proposer-builder separation)** - the Gloas design in which the beacon block carries a builder's
  bid and the builder reveals the payload later (EIP-7732).
- **Bid** - a builder's signed commitment to a payload hash, blob commitments, execution requests and a payment.
- **Payload envelope** - the message in which the builder reveals the execution payload under ePBS.
- **Payload Timeliness Committee (PTC)** - the validators of a slot who vote whether the payload and its blob data
  were seen on time: 512 seats in Gloas (`PTC_SIZE`), 32 in Izar (`PTC_SIZE_IZAR`).
- **Payload status** - the fork-choice state of a block's payload: `FULL`, `EMPTY` or `PENDING`.
- **Block-level access list (BAL)** - a list of all accounts and storage slots touched by a block, with post-values,
  carried in the payload (EIP-7928).
- **Pre-seeding** - a proposed ePBS variant in which the builder sends the payload encrypted once the block includes
  its bid, and later reveals only a 32-byte key (ethresear.ch 26264).
- **FOCIL** - fork-choice enforced inclusion lists: a committee forces transactions into the next payload (EIP-7805).
- **Inclusion list committee** - the 16 validators per slot who publish inclusion lists of at most 8 KiB each.
- **Store-and-forward** - forwarding a message only after receiving and validating all of it.
- **Fast execution payload broadcast** - EIP-8411: the payload is cut into 64 Merkle-committed chunks that are
  forwarded one by one.
- **Optional execution proofs** - zero-knowledge proofs of payload validity gossiped on an opt-in topic (EIP-8025).
- **Gossipsub diameter** - the number of hops a broadcast needs to reach nearly all nodes; about 7 on Ethereum.
- **Quick slots** - EIP-8198: a slot-duration schedule and a cut from 12 s to 10 s.

## Sources and further reading

Primary sources:

- Consensus specifications, https://github.com/ethereum/consensus-specs - `configs/mainnet.yaml` (all `*_DUE_BPS`
  constants), `specs/phase0/fork-choice.md` and `validator.md` (timeliness, proposer boost, attesting rule),
  `specs/gloas/` (ePBS containers, topics, fork choice), `specs/izar/` (PQ Orbit), `specs/_features/eip7805/` (FOCIL,
  "built upon Heze") and `specs/_features/eip8198/`; all at commit `b756863` of 25 December 2026. PQ-Gasper is on the
  branch `pq`, `specs/_features/pq/`, at commit `4aa9b2e` of 15 December 2026.
- Engine API, https://github.com/ethereum/execution-apis - `src/engine/` for method versions and timeouts per fork.
- EIP-7732, ePBS, https://eips.ethereum.org/EIPS/eip-7732 - Motivation and Rationale ("Delayed validation").
- EIP-7928, block-level access lists, https://eips.ethereum.org/EIPS/eip-7928 - with the size analysis at 60M gas.
- EIP-8261, gas limit schedule, https://eips.ethereum.org/EIPS/eip-8261 - what an entry of the schedule means.
- EIP-8560, https://eips.ethereum.org/EIPS/eip-8560 - no attester slashings from 7 January 2027 to Izar.
- EIP-8558, PQ Orbit, https://eips.ethereum.org/EIPS/eip-8558 - the design scheduled for Izar.
- EIP-7805, FOCIL, https://eips.ethereum.org/EIPS/eip-7805 - the timing on ePBS (rebased on 28 November 2026,
  EIPs commit `fbc43ec`), the byte check of 2 December 2026 (`fa75b0d`) and the bandwidth argument.
- EIP-8411, fast execution payload broadcast,
  https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md - chunk format and
  rationale. Open pull requests of autumn 2026: https://github.com/ethereum/EIPs/pull/12535 (block access list first),
  https://github.com/ethereum/EIPs/pull/12671 (over Waggle) and https://github.com/ethereum/EIPs/pull/12674
  (descriptor and Reed-Solomon code).
- EIP-8198, quick slots, https://eips.ethereum.org/EIPS/eip-8198 - the schedule and what must not be rescaled.
- EIP-7782, 6-second slots, https://eips.ethereum.org/EIPS/eip-7782 - the earlier, more radical proposal.
- EIP-7623, https://eips.ethereum.org/EIPS/eip-7623; EIP-7976, https://eips.ethereum.org/EIPS/eip-7976; EIP-7934,
  https://eips.ethereum.org/EIPS/eip-7934; EIP-7935, https://eips.ethereum.org/EIPS/eip-7935 - bounding block size.
- EIP-7870, https://eips.ethereum.org/EIPS/eip-7870 - recommended bandwidth for nodes.
- EIP-8142, Block-in-Blobs, https://eips.ethereum.org/EIPS/eip-8142; EIP-8025 feature specification,
  https://github.com/ethereum/consensus-specs/tree/031e521f0a82b0e475ecfc13f79dd251a6284fc2/specs/_features/eip8025.
- MEV-Boost, https://github.com/PBS-Foundation/mev-boost - default timeouts and the timing-games mode.
- Schwarz-Schilling et al., "Time is Money: Strategic Timing Games in PoS Protocols", https://arxiv.org/abs/2305.09032.

Measurements and forum posts:

- ProbeLab, block propagation latency, https://ethresear.ch/t/19982 - 98 % of blocks before 4 s (2024).
- ProbeLab, gossipsub network diameter, https://ethresear.ch/t/21561 - the seven-hop model.
- ethPandaOps, https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation/ - dispersion versus size.
- ethPandaOps, https://investigations.ethpandaops.io/2026-02/bimodal-aggregate-attestations/ - block delivery times.
- Decipher, post-Pectra effects, https://ethresear.ch/t/23018 - reorg rate and late arrivals.
- Silva, attestation timings in a 6-s slot, https://ethresear.ch/t/23016.
- Wahrstätter, proposer timing games and economies of scale, https://ethresear.ch/t/20309.
- Schwarz-Schilling and Neuder, timing games: implications and mitigations, https://ethresear.ch/t/17612.
- samcm, block arrivals and home stakers, https://ethresear.ch/t/21096.
- Proposer boost, https://ethresear.ch/t/change-fork-choice-rule-to-mitigate-balancing-and-reorging-attacks/11127.
- Tsao, block timelines for MEV-Boost and ePBS, https://ethresear.ch/t/19782.
- Kiraly, segmented payload diffusion,
  https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025; discussion,
  https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613.
- Wahrstätter, what's a block and how big can it get, https://ethresear.ch/t/26281 - the two byte limits and the
  envelope (22 November 2026).
- Kiraly, reveal a key, not a payload, https://ethresear.ch/t/26264 - pre-seeding, with mainnet timing data
  (18 November 2026).
- Kiraly, what a node must receive in a post-quantum slot, https://notes.ethereum.org/@cskiraly/pq-slot-bytes - the
  receive load per slot today, under PQ Orbit and under PQ-Gasper (version of 23 December 2026).
- Glamsterdam on Hoodi postponed, https://blog.ethereum.org/en/2026/10/22/glamsterdam-hoodi-delay.
- Glamsterdam Hoodi testnet reschedule, https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule - Hoodi at
  epoch 143,616 on 15 December 2026.
- All Core Devs calls: Execution #250 of 3 December 2026 (FOCIL withdrawn as headliner) and #251 of 17 December
  (EIP-8131 and EIP-8279 declined); Consensus #193 of 10 December (FOCIL and EIP-8411 declined) and #194 of
  22 December (PQ Orbit scheduled); Testing #108 of 21 December (first data from Hoodi, the 500 ms bid timeout).
  Transcripts and chats: https://forkcast.org and `public/artifacts/` in https://github.com/ethereum/forkcast.
- The strawmap, https://strawmap.org - the multi-fork roadmap (version of 14 December 2026).

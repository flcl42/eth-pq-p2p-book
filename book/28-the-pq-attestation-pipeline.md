# Chapter 28. The attestation pipeline, redesigned

> **In one paragraph.** Chapter 21 followed 24,600 votes per slot from the validators to the next block: subnets,
> aggregators, a global topic, one small attestation in the block. Every stage of that pipeline relied on BLS
> signatures being small, cheap to add and unique. This chapter rebuilds the same pipeline with post-quantum objects:
> votes of about 2.4 kB, proofs of about 250-360 KiB that take about a second to compute. The first post-quantum fork,
> **Izar**, will *not* have this pipeline: it lets only 256 validators vote per slot and needs no aggregation (Section
> 28.1.1). The pipeline with aggregation is what Ethereum needs when all validators are to vote again. We redo the
> arithmetic stage by stage, for the whole network, for one subnet and for the home node, and place each stage on the
> time line of the slot. Then we ask who can aggregate, what happens when aggregators fail, which gossip rules must
> change and which ideas reduce the load. Chapter 31 uses these numbers to compare consensus protocols; here the
> protocol is given, and the network is the question.

**You need:** Chapter 19 (Gossipsub I), Chapter 21 (Attestations on the wire), Chapter 26 (Hash-based signatures),
Chapter 27 (Aggregation without BLS), Chapter 29 (Lean consensus). **You will meet again:** Chapter 30 (Lean
networking), Chapter 31 (Roads to post-quantum finality), Chapter 33 (ethp2p II: erasure-coded broadcast), Chapter 34
(Waggle), Chapter 36 (Post-quantum votes on the wire), Chapter 41 (Migration), Chapter 43 (Open problems).

## 28.1 The problem: the same pipeline, objects a hundred times larger

Chapter 21 ended with a list of ten places where today's attestation pipeline depends on BLS. Read it again as a work
order. Votes are small (item 1). An aggregate does not grow with the number of votes (2). Aggregation costs no time
(3) and no special hardware (4). The proposer merges aggregates by adding them (5). Every node can verify thousands of
votes with one pairing check (6). Aggregators select themselves secretly (7). Redundant aggregators are cheap (8).
Sync committees cost one 160-byte `SyncAggregate` per block (9). And two network rounds of about 4 seconds fit into a
slot because nothing between them takes time (10).

This chapter answers each item. Section 28.10 collects the answers in one table.

The first idea that comes to mind is to keep everything and change only the signature. Call it the naive swap. Take
Chapter 21's design, put a 2,264-byte hash-based signature where the 96-byte BLS signature was, and see what
happens at each stage. This signature is leanXMSS (Chapter 26, Section 26.8.4), in the form that all beacon-chain
specifications use on 23 December 2026. Its public key is 40 bytes. The size is not final: the scheme is under
audit, and its README warns that it "may change for security reasons". Several measurements quoted below were made with
other signature sizes, between 2,404 and 3,072 bytes. Each of them says which size it used.

> **Example.** *The naive swap, stage by stage.* Today a `SingleAttestation` is 240 bytes. With a 2,264-byte
> signature it becomes 240 - 96 + 2,264 = 2,408 bytes. With 64 subnets of 384 votes, one subnet carries
> 384 × 2,408 = 924,672 bytes, about 0.92 MB per slot instead of 92 kB. That is heavy but not absurd. The next stage
> is absurd. Each of about 16 aggregators per committee would have to turn 384 signatures into a proof. With the
> prover of mid-December 2026 on an 8-core desktop (about 1,291 signatures per second, see below), that takes about
> 0.30 s. With the June 2026 prover on the same class of machine (about 307 per second), it takes about 1.25 s.
> And the result is no longer a 555-byte message: it is a proof of about 250 KiB. 1,024 such proofs per slot on the
> global topic are about 1,024 × 250 KiB = 250 MiB, which every node would have to receive, four times over. Then the
> proposer would have to merge 64 of them with recursion instead of adding 64 points.

So the naive swap breaks at the second stage, not the first. This is the main lesson of the chapter, and it is not
obvious at first sight. The cost of post-quantum attestations is not only that votes are 10 times larger. It is that
**aggregates become 470 times larger and take about a second to make**, so that everything designed around cheap,
redundant aggregates must be redesigned.

There are two ways out. One can redesign the aggregation, or one can avoid it by letting fewer validators vote. Ethereum
will do the second first.

### 28.1.1 The pipeline of Izar: no aggregation stage

On 22 December 2026 the developers chose **PQ Orbit** (EIP-8558) for Izar, the first fork with post-quantum signatures
in the consensus layer. Section 31.6 describes it completely. Here we need only its pipeline. In each epoch 8,192
validators vote, so a slot has 256 votes. That is few enough to send and store every signature as it is.

1. **Sign.** Each of the 256 voters signs its vote at an unused leaf of its key.
2. **Gossip.** It publishes a `SingleAttestation` of 2,408 bytes on one topic, `beacon_attestation_0`, before 3 s. Every
   node subscribes to this topic. All votes together are 0.62 MB per slot.
3. **Pack.** The proposer of the next slot groups the votes with equal data and copies the signatures into its block:
   256 × 2,264 = 579,584 bytes. After missed slots a block can carry up to 1,024 signatures, 2.3 MB.

The stages "aggregate", "global topic" and "merge" of Figure 28.1 do not exist. There are no aggregators, and the
aggregate topic is removed. An attestation aggregation timeliness committee (AATC, Section 28.7) is not needed either,
because there is no global proof that a proposer could withhold. Nothing has to be proved between the votes and the
next block. With four copies of each message, the votes and the block cost a home node 4.8 MB of upload per slot, 3.2
Mbit/s (calculator, `--design pq-orbit`).

**Why the rest of the chapter still matters.** PQ Orbit pays for this simplicity with stake: only the core of 7,168
validators counts for finality (Section 31.6.6). It is meant as an interim step "that can ship before proof
aggregation is ready and is to be replaced once it is" (EIP-8558). The replacement needs a pipeline with aggregation.
PQ-Gasper is the most complete specification of one, so this chapter uses it as the reference. It is **Specified, but
in no fork**. The chapter also shows what the developers saw before they decided: which stage of the pipeline is too
heavy, and why.

### 28.1.2 The two tracks with aggregation

The rest of the chapter shows how the specifications with aggregation work, and what it costs. Two tracks of work matter
here, and we keep them apart throughout (Chapter 25 explains why there are two):

- **The lean track** (Chapters 29 and 30): a new chain specified in leanSpec, with 4-second slots of five 800 ms
  intervals and a vote from every validator in every slot. Its devnets pq-devnet-0 to pq-devnet-5 ran the pipeline for
  real from October 2025 (interop calls until July 2026; a shared devnet still in September 2026), with tens of
  validators. Its numbers are *measurements on small networks*. (leanSpec was archived on 29 November 2026 in favour
  of EthLib. What this chapter quotes from it stays true as the record of the lean devnets.)
- **The beacon-chain track** (Chapter 31): two specifications in the branch `pq`, PQ-Gasper and PQ-DC (EIP-8453), for
  today's validator set on 12-second slots. This chapter describes them at commit `4aa9b2e` (15 December 2026). The
  numbers of this track are *arithmetic from constants*. Devnets of the `pq` branch have run with up to 65,536
  validators, a twelfth of mainnet (Section 36.8.9). The first mainnet-scale simulations of the vote stage are the
  subject of Chapter 36.

We use one more tool throughout: a small calculator, `experiments/attestation-bandwidth/`, which multiplies the
constants of each design and reproduces the numbers of Chapters 21 and 31. Every table of load in this chapter comes
from its output.

## 28.2 The new objects and their sizes

### 28.2.1 Three kinds of object

Every attestation pipeline moves three kinds of object: the single **vote**, signed by one validator; the
**aggregate**, which stands for the votes of a group; and the **block-level attestation**, the form in which the
votes are kept on chain. Table 28.1 gives their sizes in each design. Where a size is our own SSZ count, the caption
says so.

Table 28.1 - The objects of the pipeline and their sizes (branch `pq` at commit `4aa9b2e`, 15 December 2026; proof
sizes of the leanVM benchmarks of December 2026; lean devnets as of 2026)

| Object | BLS today (Fulu) | PQ-Gasper (`pq`) | Lean (`lstar`, devnets) | PQ-DC (EIP-8453 in `pq`) |
|---|---|---|---|---|
| Signature | 96 B | 2,264 B (`XMSS_SIGNATURE_SIZE`) | 2,536 B (generation 1) | 2,264 B |
| Single vote, SSZ | 240 B `SingleAttestation` | 2,408 B `SingleAttestation` | 2,672 B `SignedAttestation` | 3,633 B `HeadVoteMessage` (with a 1,320 B `VRFProof`); 2,369 B finality `SingleAttestation` (our count) |
| Aggregate on gossip | 493 B (555 B framed) | about 261 kB (our count: 252 KiB proof + 2,264 B aggregator signature + wrapper and bitfield); proof limit 1 MiB | about 190-236 kB (185-230 KiB proof + data + bitfield); proof limit 512 KiB | finality votes: as PQ-Gasper; head votes: not specified (TODO) |
| Aggregates per slot | about 1,024 (16 per committee, 64 committees) | at most 64 (4 per committee, 16 committees; an aggregator skips a redundant one) | 1 per subnet per vote data (opt-in aggregators) | finality votes: 4 aggregators per committee; head votes: not specified |
| In the block | one 3,310 B attestation for the slot | 16 attestations (bitfields, no signatures) + one proof, at least 358 KiB; limit 1 MiB | one `MultiMessageAggregate` proof, at most 512 KiB, at most 8 vote data | votes and head votes + one proof (TODO) |

Three remarks on the table.

First, **the signature size depends on the instance.** The `pq` branch uses leanXMSS with 2,264-byte signatures and
40-byte keys. The lean specification and its devnets still use the generation-1 leanSig instance with 2,536-byte
signatures and 52-byte keys. EIP-8292 quotes "about 1.17 KiB" for the instance used by the leanVM aggregation engine,
without explaining it. The security level decides much of the size. leanXMSS aims at 160 bits, so every hash value in
the signature has 20 bytes. The same construction at the 128-bit level has 16-byte values and fewer chains, and its
signature is 1,556 bytes. Chapter 26 gives the reasons for the wider values (Section 26.9). For network design, the
difference between a 1.2 kB and a 2.3 kB signature is a factor of about 1.8 in every vote-stage number of this
chapter.

Second, **the proof size depends on the prover version and its settings.** The leanVM README of 22 December 2026
reports 252.2 KiB for 1,300 leanXMSS signatures. The project's benchmark page (commit `f8e8dad18`, 15 December)
reports 358 KiB after merging 16 such proofs. This chapter uses 252 KiB and 358 KiB as its reference sizes. The same
page measures four machines with 8 threads each: 0.94-1.59 s for the 1,300 signatures and 1.19-1.88 s for the merge of
16 proofs. The proof system counts as much as the signature here. In mid-December the prover moved to a 192-bit field
to reach 128-bit soundness, which made proofs larger and proving slower (Chapter 27). In November, with two-layer
signatures and the smaller field, the same benchmark gave 209 KiB for 1,400 signatures and 303 KiB for the merge. The
June 2026 generation-1 prover produced 188-231 KiB for 125 to 1,000 signatures. A lower code rate trades size for
time: in November a leanVM developer said that 128 KiB is possible "if you are fine waiting a bit (300ms) more". The
first call of the post-quantum consensus-layer working group (17 November 2026) assumed **100 KiB per proof**. Keep
that assumption in mind: Section 28.4 shows that it cuts the load of the aggregate stage by more than half.

Third, **the aggregate no longer has a fixed size, but it has a fixed floor.** A BLS aggregate of 384 votes is
493 bytes; an aggregate of 1 vote is 493 bytes minus some bitfield. A proof has a large minimum size: the June 2026
prover needed 188 KiB even for 125 signatures. Divide the 252 KiB proof (258,048 bytes) by a 2,264-byte signature:
258,048 / 2,264 ≈ 114. **Below about 115 signatures, sending the signatures themselves costs fewer bytes than a
proof**, and no proving time at all. (A proof of so few signatures is a little smaller than 252 KiB, so the true
point lies somewhat lower.) For the merged proof of 358 KiB the same division gives about 162 signatures. This
crossover decides several questions below: whether head votes should be proven, how small a committee may be, and
why a lean devnet with 8 votes per subnet spent most of its bandwidth on proofs.

### 28.2.2 The PQ-Gasper aggregate on the wire

The aggregate message of PQ-Gasper keeps the container names of Chapter 21 but changes their contents:

```python
# specs/_features/pq/validator.md, beacon-chain.md (branch pq)
class SignedAggregateAndProof(Container):
    message: AggregateAndProof
    signature: XMSSSignature       # 2,264 B, aggregator, any unused leaf

class AggregateAndProof(Container):
    aggregator_index: ValidatorIndex
    aggregate: Attestation         # bits, data, committee_bits; no sig.
    proof: AttestationProof        # STARK over the committee's signatures
```

The selection proof is gone, because aggregators no longer select themselves (Section 28.6). The aggregate signature
is gone, because the proof replaces it. Our field-by-field count for a committee of 1,537 members:

```text
SignedAggregateAndProof: offset 4 + XMSS signature 2,264           2,268 B
  AggregateAndProof: aggregator_index 8 + two offsets 8                 16 B
    Attestation: offset 4 + data 128 + committee_bits (16 bits) 2      134 B
  aggregation_bits: 1,537 bits + 1 end bit = 1,538 bits                193 B
  proof (AttestationProof is a ByteList, so no extra offset):
    252 KiB (leanVM, 1,300 signatures, December 2026)              258,048 B
                                                                   ---------
SSZ total                                                          260,659 B
```

The calculator of Section 28.4 counts one extra 4-byte offset for the proof, which gives 260,663 bytes. The
difference is 0.002 %, so we use 260,663 bytes in the tables. The proof is 99.0 % of the message. The signature of
the aggregator, which was 96 bytes with BLS, is now about four times as large as the whole BLS aggregate was. The
specification allows a proof of up to `MAX_STARK_PROOF_SIZE` = 1,048,576 bytes (1 MiB), about four times the measured
size. Section 28.8.2 shows what this limit means for the whole message.

> **Design decision: what goes on chain - bitfield plus one proof, or signatures**
>
> - **The question.** In which form are a slot's votes kept in the block? Decided for the lean devnets in devnet-5
>   (spring 2026), for PQ-Gasper in November 2026 and for Izar in December 2026; still open for PQ-DC head votes.
> - **The options.** (a) Raw signatures in the block (lean devnet-1, PQ Orbit). (b) One proof per committee or per
>   vote data, side by side (devnet-3, devnet-4). (c) A bitfield per attestation plus one merged proof for the whole
>   block (devnet-5, PQ-Gasper, PQ-DC). (d) For PQ-DC head votes: a list of voters plus the signatures, unproven.
> - **The choice and the reason.** (c) wherever many signatures are involved. One merged proof keeps the block small
>   and gives every node exactly one proof to verify; the bitfields stay outside the proof because consensus needs
>   exact participation for rewards and fork choice, and the keys are already in the state (Chapter 27). For PQ-DC
>   head votes the branch says: "*TODO*: Specify how the signatures of head votes are proven. For now, the block's
>   `proof` covers them together with the attestations." PQ Orbit takes (a), because 256 signatures are few: 0.58 MB,
>   about twice the size of a proof, and no proving time.
> - **If we had chosen differently.** With (a), a PQ-Gasper block would carry 24,587 × 2,264 bytes ≈ 56 MB of
>   signatures, which is impossible. With (b), 16 proofs of 252 KiB are 3.9 MiB per block instead of about 358 KiB.
>   For PQ-DC head votes the choice is closer. EIP-8453 expects about 512 head votes per slot, about 4.5 times the
>   crossover of Section 28.2.1. Listing 512 signatures costs 512 × 2,264 = 1,159,168 bytes, about 1.16 MB per block,
>   but no proving time. A proof costs about 250 KiB, a saving of about 0.9 MB, plus a proving step between the
>   head-vote deadline and the next block. The block carries the voters' ticket credentials in either case, 512 × (8 +
>   1,320) = 679,936 bytes. (d) is what "solvable with existing schemes today" means in Zanolini's argument (Chapter
>   31). Its cost is the block size.
> - **Status.** (a): Scheduled for Izar (PQ Orbit). (c): Devnet (pq-devnet-5) and Specified in branch `pq`, for
>   PQ-Gasper and for PQ-DC (EIP-8453). Head votes in PQ-DC: open; the TODO above is unchanged at commit `4aa9b2e`.

## 28.3 The stages, one by one

### 28.3.1 The shape of the pipeline

The post-quantum pipeline has the same skeleton as Chapter 21's, with one stage added: votes are signed, gossiped on
subnets, aggregated, *re-aggregated*, and included. Figure 28.1 shows it for PQ-Gasper, with the sizes of one slot.
It describes the rules of the branch `pq` at commit `4aa9b2e` of 15 December 2026. The rules of the aggregate stage are
those of the end of November. Sections 28.3.5, 28.5.1 and 28.8.1 explain the alternatives that were tried before.

Figure 28.1 - The PQ-Gasper attestation pipeline for the votes of slot N (786,795 validators; branch pq, 15 December
2026, with the proof sizes of the December benchmarks)

```mermaid
flowchart TD
    subgraph sS["SIGN"]
        direction LR
        S1["24,587 validators,<br/>one 2,408 B<br/>SingleAttestation each"]
        S2["any unused leaf<br/>(counter)"]
        S1 ~~~ S2
    end
    subgraph sG1["GOSSIP (subnets)"]
        direction LR
        G1["16 subnets<br/>beacon_attestation_<br/>{subnet_id}"]
        G2["1,537 votes = 3.7 MB<br/>per subnet; due at 3 s"]
        G1 ~~~ G2
    end
    subgraph sA["AGGREGATE (leaf proof)"]
        direction LR
        A1["4 aggregators per<br/>committee (64 per slot)"]
        A2["staggered: cut-offs at<br/>4.8 / 5.4 / 6.0 / 6.6 s,<br/>then 2.4 s to prove"]
        A3["the votes collected:<br/>one 252 KiB proof each"]
        A1 ~~~ A2 ~~~ A3
    end
    subgraph sG2["GOSSIP (global)"]
        direction LR
        H1["global topic<br/>beacon_aggregate_<br/>and_proof"]
        H2["up to 64 messages of<br/>about 261 kB (up to<br/>16.7 MB) per slot"]
        H3["sent at 7.2 / 7.8 /<br/>8.4 / 9.0 s unless<br/>redundant; superset<br/>rule on gossip"]
        H1 ~~~ H2 ~~~ H3
    end
    subgraph sR["RE-AGGREGATE (merge)"]
        direction LR
        R1["proposer of slot N+2<br/>(by t = 24 s):<br/>stark_merge_proofs"]
        R2["16 → 1, one proof<br/>of about 358 KiB"]
        R1 ~~~ R2
    end
    subgraph sI["INCLUDE"]
        direction LR
        I1["block N+2:<br/>16 Attestations<br/>(bitfields) + one proof"]
        I2["MIN_ATTESTATION_<br/>INCLUSION_DELAY_PQ = 2"]
        I1 ~~~ I2
    end
    sS --> sG1 --> sA --> sG2 --> sR --> sI
```

Read the picture from the top. Each frame is one stage of the pipeline, and the boxes inside it give the numbers of
that stage for one slot.

Each stage now has a cost in compute as well as in bytes. With BLS only the network stages mattered. Now two stages,
aggregate and re-aggregate, sit on the critical path with seconds of compute each, and the time they use is taken
from the network stages around them. We walk through the stages in order.

### 28.3.2 Stage 1: sign

A validator signs the signing root of its `AttestationData` with its hash-based key. leanXMSS signs messages of
exactly 40 bytes, so the specification pads the 32-byte signing root with 8 zero bytes (`compute_signing_root`). The
padding does not lengthen the vote, because every node computes it. Signing is cheap for the generation-1 scheme: 4.3
ms on an Apple M1 Max, 7.5-9.1 ms on a small cloud machine (leanBench, June 2026); the devnet-1 retrospective reported
5-25 ms. A leanXMSS signature needs about 357,000 Keccak permutations on average (Chapter 26, Section 26.8.4); our
sources give no measured time for it. The network cost of stage 1 is not the signing but the **state** of the key
(Chapter 26). The signer chooses the leaf, and verifiers accept a signature at any leaf. The validator guide says that
a key "MUST NOT sign two different messages at the same leaf". A client SHOULD sign each message at a new leaf, for
example one from a counter (`get_next_xmss_leaf_index`, Chapter 26, Section 26.6), and "record that the leaf is used
before releasing the signature". For the network this has two consequences. A vote that is lost on the network can be
signed again at a new leaf, as long as it is the same vote. A different vote for the same epoch is still slashable, as
with BLS.

This freedom was chosen for exactly this case. An earlier draft gave every target epoch its own leaf. A node then could
never re-sign a lost vote, not even with the same message, because that would have used the one-time key twice.

### 28.3.3 Stage 2: gossip on subnets

The validator publishes its `SingleAttestation` on one of 16 subnets. With one committee per subnet, each subnet
carries 24,587 / 16 ≈ 1,537 votes per slot, 1,537 × 2,408 ≈ 3.7 MB. The subnet validation of the `pq` branch is that
of Chapter 21 with one change that matters for CPU: `[REJECT] The attestation signature is valid` now calls
`xmss_verify`. A node carries one backbone subnet (`SUBNETS_PER_NODE_PQ = 1`; today it is two), so it verifies 1,537
hash-based signatures per slot. At the generation-1 verification times of leanBench (0.4 ms on an M1 Max, 0.8 ms on a
small cloud machine) that is 0.6 to 1.2 seconds of one core per slot. leanXMSS is much cheaper, because it uses
Keccak. Anton Nashatyrev measured its two-layer predecessor, which needs 186 Keccak permutations per verification: a
median of 32 µs on an Apple M3 Max and 31 µs on an M3 Ultra (leanVM commit `e723a8c`, 10 November 2026). The current
signature needs 126 permutations. Scaled by 126 / 186, a check takes about 22 µs, and 1,537 checks about 0.03 s of one
core per slot (our estimate, not a measurement). Verification is parallel, so even the generation-1 figure is a load,
not a wall. For comparison, with BLS Chapter 21 counted 768 verifications of about a millisecond on a node's two
subnets. The gossip simulations of Chapter 36 model 0.4 ms per signature and find that the CPU is not the limit even
at 2 ms. A node checks a vote against the committees in the state of the block it votes for, not of its own head.
Votes are then credited only to their signers.

Who is on a subnet? The backbone rule of Chapter 21 survives with two changes: there are 16 subnets
(`ATTESTATION_SUBNET_COUNT_PQ`), and each node carries one of them. With 8,115 nodes, about 8,115 / 16 ≈ 507 nodes carry
each subnet, twice as many as today's 254. A subnet is therefore harder to eclipse than today's, but each of its members
carries four times more votes per subnet. The reduction from two subnets to one halves the largest
part of a home node's load, as Section 28.4.2 shows.

### 28.3.4 Stage 3: aggregate

Four aggregators per committee collect the votes of their subnet and prove them into one leaf proof. They take turns:
each has its own **cut-off**, the moment at which it stops collecting votes, and its own broadcast time 2.4 s later.
Section 28.5 does the timing, Section 28.6 asks who they are. One point about the proof itself matters here: a proof
can cover **any** subset of the committee, and two proofs with overlapping signers can still be merged (Chapter 27).
So an aggregator does not need all 1,537 votes; it needs enough of them before its cut-off, and every vote that
arrives later is lost to this aggregator. It is not always lost to the slot: a later aggregator of the same committee
may still include it, which is the point of the staggered cut-offs.

The lean devnets showed how much "enough" matters. In pq-devnet-3 (March 2026), aggregates contained a median of 2
signatures where about 13 were expected. The call notes do not give the cause; the likely one is that aggregators
fired at their interval boundary before the votes had arrived. A planning note had proposed a rule to "aggregate
if >X% of committee signatures collected" in interval 2, with whatever is available in interval 3 as a fallback; the
90 % variant was struck from the final pull request. In pq-devnet-5 one client started aggregating "early at
two-thirds attestation threshold". The specification fixes a time, the clients learned to fix a threshold, and the
right rule is a mix of both.

### 28.3.5 Stage 4: gossip on the global topic

The aggregates, at most 64, travel on `beacon_aggregate_and_proof`, which every node reads, as today. This is the
stage where BLS-era habits cost most. Today's topic carries about 1,024 aggregates per slot that repeat each other,
because redundancy was cheap (Chapter 21, Section 21.8.2). With messages of about 261 kB, how many of the four
aggregates of a committee should a node pass on? The `pq` branch has two rules. (A harsher rule was tried for one day in
November; Section 28.8.1 tells why it was removed.)

- **At the receiver:** the topic uses today's **superset rule**. A node ignores an aggregate only if one it has already
  seen for the same committee and vote data contains all of its attesters. Every aggregate that adds a vote spreads.
- **At the sender:** the four aggregators broadcast one after another, 0.6 s apart. An aggregator does not broadcast at
  all if it has already received an aggregate that contains all of its attesters.

So a node receives and forwards between 1 and 4 aggregates per committee. It is 1 when every vote reached the first
aggregator before its cut-off: the later aggregators then hold the same votes or fewer, and stay silent. It is 4
when every later aggregator holds at least one vote that no earlier aggregate contains, for example a vote that
arrived after the earlier cut-offs. Missing a vote does not make an aggregator broadcast.

The first devnets with 16 committees give a measured value between the bounds. With 65,536 validators, on average 1.2
aggregates per committee were sent over gossipsub, and about 2.0 to 2.2 over two variants of a coded broadcast (Kamil
Salakhiev's report on PQ devnets 2 to 4, December 2026; Section 36.8.9). The committees had 128 members and 97 % of the
validators ran on machines with 1 Gbit/s, so mainnet may behave differently. The tables below therefore count 4 per
committee, the upper bound, and give the lower bound of 1 beside it.

### 28.3.6 Stage 5: re-aggregate and include

Which proposer includes the votes of slot N? Today it is the proposer of slot N+1. PQ-Gasper sets
`MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2` (commit `ec4e216`, 18 November 2026). A block includes attestations only from
at least two slots before it, so the first block that can carry slot N's votes is block N+2. The commit message gives
the reason: it "gives the proposer an extra slot to receive aggregates and merge their proofs into the block's proof".
It adds: "Aggregators keep the same deadline, so fork choice sees votes as early as before." Only inclusion moves. The
change has a price in rewards: "The timely head flag now requires an inclusion delay of exactly two slots".

The proposer of slot N+2 takes one aggregate per committee, normally the most complete one, because a block can include
only one aggregate per committee (`validator.md`). It merges them with `stark_merge_proofs` into the block's single
proof. The leanVM benchmark of 15 December 2026 (commit `f8e8dad18`) merges 16 proofs with 8 threads on four machines.
It takes 1.19 s on a 20-core Intel server, 1.28 s on an Apple M4 Max laptop, 1.34 s on the 8-core desktop of Section
28.5 and 1.88 s on a 16-core mini-PC. Each merge needs about 7 GB of memory. The working-group call of 17 November 2026
recorded about 1.3 s on an 8-thread AVX2 machine "in isolation" and estimated 2-3 seconds "under real-world conditions
with other node workloads". Potuz noted in the same call that the proposer must also include votes from earlier slots,
so the real merge is larger than the committee count.

In the lean devnets this was the stage that broke last. The call notes of pq-devnet-5 put the block-level proof at
2.5-2.8 s on 8-core machines and named "recursive proof aggregation during block proposal" as the "root cause of
finality lag". Re-aggregation was the stage with the least slack, because nobody can start it before the aggregates
have arrived, and the block cannot leave before it ends. The two-slot inclusion delay of the `pq` branch is the
direct answer: it buys the proposer a whole extra slot (Section 28.5.1).

> **Design decision: subnet count and committee size**
>
> - **The question.** Into how many committees and subnets should the voters of a slot be split, when every committee
>   needs its own proof? Changed in the `pq` branch on 17 November 2026 by the commit "Reduce attestation committees per
>   slot from 64 to 16".
> - **The options.** (a) Keep 64 committees and 64 subnets. (b) 16 committees on 16 subnets (PQ-Gasper). (c) One
>   committee and one topic (lean specification default, `ATTESTATION_COMMITTEE_COUNT = 1`). (d) A number fixed later
>   (`SUBNET_COMMITTEES` is "TBD" in EIP-8292).
> - **The choice and the reason.** (b). The subnet count had already been cut from 64 to 16 earlier; this commit made
>   the committees match, one per subnet. The summary of the changes posted after the call (pm issue 2310,
>   18 November 2026) says the change will "increase the
>   amount of data propagated on per subnet, but will result in fewer aggregations (300 KiB proofs) in the
>   `beacon_aggregate_and_proof` topic which is a necessary tradeoff". Proofs, not votes, are the scarce resource.
> - **If we had chosen differently.** The numbers below come from the calculator (`--subnets`), with 4 aggregators
>   per committee, 252 KiB proofs and 2,408-byte votes. The proving column uses the 8-core desktop of the December 2026
>   benchmark (8 threads, about 1,291 signatures per second).
>
>   | Subnets | Votes per subnet | Bytes per subnet per slot | Proofs per slot | Proof bytes made per slot | Leaf proving |
>   |---:|---:|---:|---:|---:|---:|
>   | 64 | 384 | 0.92 MB | 256 | 63 MiB | 0.30 s |
>   | 16 | 1,537 | 3.7 MB | 64 | 16 MiB | 1.2 s |
>   | 4 | 6,147 | 14.8 MB | 16 | 3.9 MiB | 4.8 s |
>
>   With 64 subnets the votes are as light per subnet as the naive swap of Section 28.1, but the global topic would
>   carry four times more proofs. The proposer would have to merge 64 proofs instead of 16. One leanVM proof takes at
>   most 24 children (Section 27.5.1), so this needs a second level of merges. With 4 subnets a single
>   subnet would carry about 10 Mbit/s of votes before gossip copies, 39 Mbit/s with four. Proving would take about
>   4.8 s on a desktop, twice the 2.4 s that each aggregator has between its cut-off and its broadcast. The honest case
>   for more subnets: per-subnet traffic is what decides whether home nodes can relay votes at all, and 3.7 MB per
>   subnet is beyond the edge. Simulations of one subnet on gossipsub (Chapter 36, with 2,404-byte signatures, 6 % more
>   than today's size) found that home nodes on the lines of EIP-7870 fail at about 1,600 votes per subnet. They pass at
>   300-400 votes, close to the 384 of the 64-subnet row. The same study concludes that 25,000 votes per slot would
>   need "about 80 subnets".
> - **Status.** 16: Specified in branch `pq` for PQ-Gasper and PQ-DC (EIP-8453). Izar has one subnet for its 256 votes.
>   PQ devnets 2 to 4 rotated the committee count between 1 and 16 to measure this trade-off (`X_COMMITTEE_COUNTS`;
>   Section 36.8.9). Lean: 1 in the specification, 8 in pq-devnet-4, which "fail[ed] with >2 subnets".

## 28.4 Bandwidth: the network, the subnet, the home node

### 28.4.1 The whole slot for the whole network

Table 28.2 is the calculator's output for today's pipeline and for PQ-Gasper, stage by stage. Read "node" as a node
that carries its backbone subnets (two today, one in PQ-Gasper) and reads the global topic, and that uploads about
four copies of every message it carries (the working value of Chapters 19 and 31: the low end of Table 19.3; up to 7-8
in the corrected model). For 2.4 kB votes, the gossip simulations of Chapter 36 measured 4.2-4.6 copies received per
needed vote on the home lines of EIP-7870, and about 5.5 on 100/100 Mbit/s lines. Four is close to the low end.

Table 28.2 - One slot of attestation traffic, BLS today and PQ-Gasper (`experiments/attestation-bandwidth`, 786,795
validators, 8,115 nodes, 4 copies; 2,264-byte signatures and 252 KiB proofs, December 2026; PQ-Gasper aggregates:
all 4 per committee forwarded, the upper bound of the superset rule)

| Stage | Design | Messages | Bytes each | Network, unique | Per subnet | One node, uploaded | Average | Burst | Moved, whole network |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| votes | BLS | 24,587 | 297 | 7.3 MB | 0.11 MB | 0.91 MB | 0.6 Mbit/s | 1.8 Mbit/s in 4 s | 7.4 GB |
| votes | PQ-Gasper | 24,587 | 2,408 | 59.2 MB | 3.7 MB | 14.8 MB | 9.9 Mbit/s | 59 Mbit/s in 2 s | 120 GB |
| aggregates | BLS | 1,024 | 555 | 0.57 MB | - | 2.27 MB | 1.5 Mbit/s | 4.5 Mbit/s in 4 s | 18.4 GB |
| aggregates | PQ-Gasper | up to 64 (4 per committee forwarded) | 260,663 | 16.7 MB | - | 66.7 MB | 44.5 Mbit/s | 178 Mbit/s in 3 s | 542 GB |
| block | BLS | 1 | 3,310 | 3.3 kB | - | 13 kB | - | - | 0.1 GB |
| block | PQ-Gasper | 1 | 371,824 | 0.37 MB | - | 1.5 MB | 1.0 Mbit/s | - | 12 GB |

The BLS rows reproduce Chapter 21 (Tables 21.3 and 21.4). The PQ-Gasper vote row is Chapter 31's: one subnet is
14.8 MB uploaded per slot, 9.9 Mbit/s on average and 59 Mbit/s if it must leave in 2 seconds. The simulations of
Chapter 36 confirm the shape of the vote burst, with 2,404-byte signatures. A node on a 100/100 Mbit/s line that
carries one subnet handed TCP 71 Mbit/s on average in the first second. The aggregate burst assumes that the
aggregates travel in the three seconds after the first broadcast at 7.2 s. Four observations follow.

1. **The whole network moves about 26 times more bytes per slot**: about 674 GB instead of 26 GB (120 + 542 + 12 GB).
   If every committee sends only one aggregate, the lower bound, it is about 268 GB, 10 times more.
2. **The global stage stays the heavier one.** Today the global aggregate stage moves 2.5 times more bytes than the
   subnet stage. In PQ-Gasper a node uploads 14.8 MB of votes. Its aggregate stage lies between 16 × 1 × 260,663 bytes
   × 4 copies ≈ 16.7 MB (one aggregate per committee) and 16 × 4 × 260,663 × 4 ≈ 66.7 MB (all four). At the lower end
   the two stages weigh about the same. Which end a real network sees depends on how many votes arrive after the first
   cut-off.
3. **The proof-size assumption is worth more than half a stage.** With the 100 KiB proofs of the working-group call,
   the aggregate stage drops from 66.7 MB to 26.9 MB per node (calculator, `--proof-kib 100`). The 64 proofs made per
   slot are then exactly 64 × 100 KiB = 6.25 MiB, the call's figure. With the 252 KiB measured in December they are
   15.75 MiB. The call's "main open blocker" is therefore about 2.5 times as large as it was stated, unless the prover
   runs at a lower code rate and pays for smaller proofs with proving time.
4. **Message counts fall while bytes rise.** About 25,600 messages per slot become about 24,650. The cost per message
   (validation, seen-cache entries, `IHAVE` announcements) that Chapter 21 found so expensive for small messages now
   matters less than the cost per byte.

> **Try it.** `experiments/attestation-bandwidth/attestation_bandwidth.py` prints these tables. Its self-test checks
> the output against Chapters 21 and 31.
>
> ```text
> python attestation_bandwidth.py --selftest
> python attestation_bandwidth.py --design pq-gasper --proof-kib 100
> python attestation_bandwidth.py --design pq-gasper --forwarded 1
> ```
>
> The second command prints, as its last line (and 26.88 MB per node in the aggregate row):
>
> ```text
> aggregates forwarded per subnet: 4.00;
> proof bytes produced per slot: 6.25 MiB
> ```
>
> The real output prints these two parts on one line. The third command models the lower bound, one aggregate
> per committee, and prints 16.68 MB per node in the aggregate row. `--best-only` reproduces the abandoned rule of
> Section 28.8.1 (2.08 aggregates per committee, 34.76 MB per node).
>
> The presets use the 2,264-byte signature. `--sig-size N` replaces the signature inside each vote; the
> aggregator's own signature inside an aggregate keeps its size. Change `--validators`, `--sig-size`, `--subnets`,
> `--aggregators` or `--copies` and watch which stage moves.

### 28.4.2 The home node in Lisbon

Now look at one machine: the home node in Lisbon, 100 Mbit/s down and 20 Mbit/s up, with no aggregation duty in
this slot. Table 28.3 adds up its upload for each design.

Table 28.3 - Upload of the home node per slot (4 copies; two backbone subnets with BLS, one in the post-quantum designs;
global topics; calculator output with 2,264-byte signatures and 252 KiB proofs; PQ-DC rows from EIP-8453 in branch `pq`,
our arithmetic; PQ-Gasper rows forward all 4 aggregates per committee unless stated)

| Design | Votes | Aggregates | Block | Total per slot | Average over the slot | Share of a 20 Mbit/s uplink |
|---|---:|---:|---:|---:|---:|---:|
| BLS today | 0.91 MB | 2.27 MB | 0.01 MB | 3.2 MB | 2.1 Mbit/s | 11 % |
| **PQ Orbit (Izar)**, 256 votes | 2.5 MB | - | 2.3 MB | 4.8 MB | 3.2 Mbit/s | 16 % |
| PQ-Gasper, 252 KiB proofs | 14.8 MB | 66.7 MB | 1.5 MB | 83.0 MB | 55.3 Mbit/s | 277 % |
| PQ-Gasper, 252 KiB proofs, 1 aggregate per committee | 14.8 MB | 16.7 MB | 1.5 MB | 33.0 MB | 22.0 Mbit/s | 110 % |
| PQ-Gasper, 100 KiB proofs | 14.8 MB | 26.9 MB | 1.5 MB | 43.2 MB | 28.8 Mbit/s | 144 % |
| PQ-Gasper, 100 KiB proofs, 1 aggregate per committee | 14.8 MB | 6.7 MB | 1.5 MB | 23.0 MB | 15.3 Mbit/s | 77 % |
| PQ-Gasper, 2 copies | 7.4 MB | 33.4 MB | 0.7 MB | 41.5 MB | 27.7 Mbit/s | 138 % |
| PQ-DC head votes only (about 512) | 7.4 MB | - | - | 7.4 MB | 5.0 Mbit/s | 25 % |
| PQ-DC, finality votes relayed raw on one subnet | +58.2 MB | - | - | 65.7 MB | 43.8 Mbit/s | 219 % |
| Lean rules, 4,096 validators, one vote topic (4 s slot) | 43.8 MB | 0.9 MB | 0.9 MB | 45.7 MB | 91 Mbit/s | 457 % |

The table says more than any argument. **The home node cannot relay a PQ-Gasper slot on gossipsub as configured
today.** The votes of its one subnet need 9.9 Mbit/s on average, half of the uplink. Every total with proofs of
252 KiB exceeds the uplink, also in the best case of one aggregate per committee. Only the hopeful combination of
100 KiB proofs and one aggregate per committee stays below it on average. And the averages hide the bursts: 59 Mbit/s
for votes in the two seconds before the deadline, up to 178 Mbit/s for aggregates in the three seconds after the first
broadcast. PQ Orbit fits: its burst of votes is 9.9 Mbit/s, and its difficult moment is the block (Section 31.6.4). A
simulation of one subnet on gossipsub confirms the vote half of this verdict (Chapter 36, with 2,404-byte signatures).
To carry one subnet, a home node needed about 100 Mbit/s down and 75-100 Mbit/s up on an almost loss-free line; even a
1,000/50 line failed narrowly. Three levers move the numbers, and the rest of the chapter is about them: fewer copies
per message (Sections 28.8 and 28.9), fewer subnets per node, and fewer votes per slot (Section 28.9).

The lever "fewer subnets per node" deserves a sentence now. The `pq` branch has pulled it once, from two subnets to
one. The lean specification goes to zero. In lean consensus "attesters do not need to subscribe to
`attestation_{subnet_id}` topic if they are not aggregators, i.e. they only publish into the topic" (devnet-3 plan,
Chapter 30). A home node that only publishes its own vote uploads one 2,408-byte message to its fanout peers (8 by
default), about 19 kB per vote, and carries no subnet at all. The price is that the subnet mesh then consists only of
aggregators and of nodes that choose to relay. Chapter 21 showed that a thin subnet is easier to eclipse; with 507
relaying nodes per subnet PQ-Gasper has some room to shrink that number, a lean devnet with a handful of aggregators
does not. The simulation study of Chapter 36 tested the same avenue ("home nodes outside the subnet meshes"); how many
fast nodes mainnet has to carry the subnets instead is the open input.

The PQ-DC rows show the same choice in a stronger form. Its head votes fit on a home line (5.0 Mbit/s on average, a
quarter of the uplink). Its finality votes do not, if they are relayed like today's attestations. A subnet carries
6,147 votes of 2,369 bytes per slot, 14.6 MB. That is 38.8 Mbit/s for a node that uploads four copies on one subnet.
Chapter 31 concluded that "raw votes travel a short distance to an aggregator and proofs travel the rest of the way".
Table 28.3 is the arithmetic behind that sentence.

> **Common mistake.** "A home node only needs to download 100 Mbit/s, and it has that." In gossip, every byte a
> node receives was uploaded by some other node, and a relaying node uploads several copies of what it receives.
> The uplink, usually five times smaller than the downlink on a consumer line, is the binding limit. Chapter 21 made
> this point for BLS with a factor of ten to spare; post-quantum votes use up the spare and more. The simulations of
> Chapter 36 add two refinements. In bursts a 50 Mbit/s downlink also failed, because its queue dropped packets. And
> a packet loss of 0.05-0.25 % on the access line failed nodes at every speed tested.

### 28.4.3 What the devnets measured

The lean devnets are much smaller than mainnet, but they measured real traffic. In pq-devnet-3 (March 2026) a node
used about 24 Mbit/s "with 13 validators", against a recommended minimum of 50 Mbit/s (EIP-7870). In a 64-node
simulation of pq-devnet-5 with one subnet, the aggregation topic generated "~60 MB/slot per node due to GossipSub
duplicates", and block propagation reached a 95th percentile of about 2 s at a 50 Mbit/s cap. Our calculator gives
about 6 MB per node per slot for the eight proofs of a devnet-4 layout (8 subnets) with four copies, and under 1 MB
for one subnet with one aggregator, the layout of the simulation. The measured 60 MB is at least ten times more.
The sources do not break the 60 MB down. The likely reasons are several partial aggregates per vote data
(devnet-4 asked aggregators to "coalesce compatible partial aggregates before forwarding"), up to D = 8 copies of
each large message, and no rule that stops redundant aggregates. The lesson for the calculator's users is that four
copies is an optimistic average for messages of 200 kB on an untuned gossipsub.

## 28.5 The time budget

### 28.5.1 PQ-Gasper in a 12-second slot

Bytes are one budget; seconds are the other. In PQ-Gasper attestations are due at 25 % of the slot (3 s), as in
Gloas. For aggregates, Gloas has one deadline at 50 % (6 s). PQ-Gasper lets the four aggregators of a committee take
turns instead, in the order of their aggregation committee (commit `4595f0f`, "Stagger aggregators and skip redundant
aggregates", 19 November 2026). Three configuration values set the schedule.

```text
# specs/_features/pq/validator.md (branch pq at 4aa9b2e), "Time parameters"
AGGREGATION_CUTOFF_BPS = 4000   # 40 % of the slot: 4.8 s
AGGREGATE_DUE_BPS_PQ   = 6000   # 60 % of the slot: 7.2 s
AGGREGATOR_DELAY_BPS   =  500   #  5 % of the slot: 0.6 s per position
```

The aggregator at position p (0 to 3) stops collecting at 4.8 + 0.6 × p seconds (`get_aggregation_cutoff_ms`). It
broadcasts at 7.2 + 0.6 × p seconds (`get_aggregate_due_ms`). `AGGREGATE_DUE_BPS_PQ` replaces
`AGGREGATE_DUE_BPS_GLOAS`. The specification prints the result as an example; the columns are its own.

```text
Position  Cut-off  Broadcast  Collects for  Proves for  Until proposal
   0       4.8 s     7.2 s       1.8 s         2.4 s       16.8 s
   1       5.4 s     7.8 s       2.4 s         2.4 s       16.2 s
   2       6.0 s     8.4 s       3.0 s         2.4 s       15.6 s
   3       6.6 s     9.0 s       3.6 s         2.4 s       15.0 s
```

"Collects for" counts from the attestation deadline at 3 s. "Until proposal" counts to the start of slot N+2, 24 s
after the start of slot N, because of the two-slot inclusion delay (Section 28.3.6). The commit gives the reason for
the stagger: it "gives every aggregator the same time to build its proof and lets later aggregators include late
attestations". On the breakout call of 20 November Justin Traglia, who wrote the commit, credited the idea: "I
implemented Potuz's idea of staggered aggregations". Asked on the same call whether aggregators wait for a threshold
of votes, he answered: "At a certain point in time, you just produce an aggregate with what you've seen so far". Figure
28.2 puts the four aggregators of one committee on the time line.

Figure 28.2 - The PQ-Gasper time line for one committee (12 s slot, branch pq at 4aa9b2e, 15 December 2026)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    section Slot N
    block N starts to spread         :milestone, 0, 0
    votes due (2500 bps)             :crit, milestone, 3000, 3000
    block N+1 cannot include slot N  :milestone, 12000, 12000
    section agg. 0
    collect                          :3000, 4800
    prove (2.4 s)                    :4800, 7200
    send, unless redundant           :milestone, 7200, 7200
    section agg. 1
    collect                          :3000, 5400
    prove (2.4 s)                    :5400, 7800
    send, unless redundant           :milestone, 7800, 7800
    section agg. 2
    collect                          :3000, 6000
    prove (2.4 s)                    :6000, 8400
    send, unless redundant           :milestone, 8400, 8400
    section agg. 3
    collect                          :3000, 6600
    prove (2.4 s)                    :6600, 9000
    send, unless redundant           :milestone, 9000, 9000
```

Each aggregator collects from the vote deadline until its cut-off, then proves for 2.4 s, then broadcasts (the
diamond) unless its aggregate is redundant. The cut-offs are 4.8 / 5.4 / 6.0 / 6.6 s (4000 bps + 500 bps per
position); the broadcasts are 7.2 / 7.8 / 8.4 / 9.0 s (6000 bps + 500 bps per position). The first block that can
include the votes of slot N is N+2, at 24 s.

> **Example.** *One aggregator, two machines, four positions.* Take Bob, a validator chosen as one of the four
> aggregators of committee 5 in slot N, on an 8-core desktop of the Hetzner AX42 class. The leanVM benchmark of
> 15 December 2026 (commit `f8e8dad18`) proves 1,300 signatures in 1.007 s on this machine with 8 threads, about 1,291
> signatures per second.
>
> - *Collecting.* The subnet carries 1,537 × 2,408 ≈ 3.70 MB. At 100 Mbit/s (12.5 MB/s) the first copies take about
>   0.30 s of download; in practice they arrive over seconds 1 to 3, as validators see the block. If Bob holds
>   position 0, he stops collecting at 4.8 s, 1.8 s after the attestation deadline; at position 3, at 6.6 s.
> - *Proving.* 1,537 / 1,291 ≈ 1.19 s (our linear scaling from the 1,300 of the benchmark). His window is 2.4 s, so
>   about 1.2 s are left. With the June 2026 prover on 8 physical cores (about 307 per second) proving would take
>   1,537 / 307 ≈ 5.0 s, twice the window.
> - *Checking.* At his broadcast time Bob compares his aggregate with the aggregates of committee 5 that he has
>   received. If one of them contains all of his attesters, he does not send (Section 28.8.1). At position 0 there
>   is nothing to compare yet.
> - *Publishing.* The aggregate is 260,663 bytes (with the 252 KiB reference proof). Sending it to 8 mesh peers is
>   2,085,304 bytes. On Bob's 20 Mbit/s uplink (2.5 MB/s) that takes about 0.83 s; from a data-centre node with
>   1 Gbit/s it takes about 17 ms.
>
> On the home line, at position 0 Bob starts to send at 7.2 s and is done at about 7.2 + 0.83 ≈ 8.0 s. At position 3
> he is done at about 9.0 + 0.83 ≈ 9.8 s. Now move Bob's machine to a data centre. Proving takes the same 1.19 s, and
> the aggregate still waits for its broadcast time. At position 0 it leaves at 7.2 s and is sent by about 7.22 s.

The example shows three things. Proving fits into the 2.4-second window on a good desktop and leaves about half of the
window free; with the June 2026 prover it did not fit. On a home line, **upload time is of the same order as proving
time** (0.83 s against 1.19 s). A faster prover would soon make the uplink the slower part, as Chapter 27 predicted.
And a fast prover does not make its aggregate earlier, because the broadcast time is fixed: speed buys margin, not
time. Before the stagger, the same home aggregator had to collect and prove between 3 s and 6 s. If it waited for the
3-second deadline before proving, it would finish publishing at about 3 + 1.19 + 0.83 ≈ 5.0 s.

How long does a 261 kB message take to reach every node? EIP-8292 sets the target "propagate a roughly 256 KiB proof
in under one second", almost exactly the size of today's leaf proof. A rough check: a gossip message reaches 8,115
nodes in about log₈ 8,115 ≈ 4.3 hops. Each relay must receive the whole message before it can validate it (the proof
is checked as one object) and send it on. A home relay that sends 261 kB to 7 peers needs 7 × 260,663 bytes / 2.5 MB/s
≈ 0.73 s per hop; a data-centre relay needs about 15 ms plus latency. A path through four home relays costs about 2.9
s, three times the target; a path through data-centre relays about 0.4-0.5 s, dominated by the 50-100 ms latency per
hop of the reference network. Gossip takes the fastest path, so the real figure depends on how many well-connected
nodes the mesh contains. This is our estimate. Nobody has measured it on a network of mainnet size.

The PQ devnets of December 2026 give a first measurement on 182 nodes, with proofs of about 175 KB. At 16 committees per
slot, 95 % of the aggregates reached the machines with 1 Gbit/s within 0.5 s over gossipsub. Machines with 50 Mbit/s of
download and 15 Mbit/s of upload needed 12.3 s, which is far too late for the fork choice of the next slot. The best of
the coded protocols tried brought this down to 6.9 s (Section 36.8.9).

Then the proposer. If the proposer of slot N+1 had to include the votes, it would need the aggregates of all 16
committees, and it would have to merge them before it published its block at 12 s. The merge takes 1.3 s in isolation
and an estimated 2-3 s in real conditions (Section 28.3.6). Counting backwards, the aggregates would have to be at
that proposer by about 9-10.5 s. The working-group call summarised the chain: attestation broadcast at 3 s "leaves ~5
seconds for aggregation + global propagation + proposer recursion — very tight". With the two-slot inclusion delay the
including proposer is that of slot N+2, at 24 s. Even the last aggregate, broadcast at 9.0 s, leaves it 15 s for
propagation and the merge.

The deadline that is still tight is the fork choice. Nodes count the votes of slot N when they choose the head for
slot N+1: its proposer at 12 s and its attesters at 15 s. A node on one of the 16 subnets sees those votes raw; for
the other 15 committees it needs the aggregates. The avenues post of the dc-networking study (Chapter 36) names this
critical path: "getting attestations to all nodes by t = 3s of the following slot for fork choice". With aggregates
leaving at 7.2-9.0 s, about 3 to 8 s remain for them to reach every node. A single deadline at 6 s would leave 6 to 9
s: the stagger costs the fork choice 1.2 to 3.0 s (our comparison). Notice one more cost of Gloas: the second half of
the slot is also when the execution payload travels (Chapter 16). The up to 66.7 MB of aggregates of Table 28.2 share
those seconds with the payload.

### 28.5.2 Lean consensus in 800 milliseconds

The lean slot (Chapter 29, Table 29.2) gives the same stages much less time. Votes are signed in interval 1
(0.8-1.6 s), aggregators prove and publish in interval 2 (1.6-2.4 s), and the safe target is computed from the
aggregates at 2.4 s. An aggregator has 800 ms to prove *and* propagate.

The devnets never met this. pq-devnet-4 (spring 2026, 8 subnets, 64 validators) measured a 95th percentile of
aggregation time of 3-4 s "vs 0.8s slot interval", found that "DevNets fail with >2 subnets", called 8-core
aggregators "insufficient" with "16-core minimum recommended", and estimated that a multi-subnet topology "may
require an additional ~1–1.2s aggregation interval". With 8 signatures per subnet, the problem was not the number of
signatures. The generation-1 prover needed 0.35-1.32 s even for 125 signatures (leanBench, June 2026), so a proof of
any size used most of an interval, and the 190 kB result then had to cross the network. pq-devnet-5 moved the
bottleneck to the proposer's block proof (2.5-2.8 s). Zeam proposed 8 intervals of 0.8 s (6.4-second slots), and the
calls decided to raise the slot time, but by late July 2026 no team had implemented a longer slot (Chapter 29).

The lean experience gives one firm rule for the beacon-chain drafts: **a deadline in a specification is a wish
until a network has met it.** The 2.4 seconds that each PQ-Gasper aggregator has for proving are three times the
lean interval. The prover of December is about four times faster than the one of June: about 1,291 against 307
signatures per second on 8 cores. The PQ devnets of December 2026 ran the staggered schedule, but their committees had
at most 128 members when a slot had 16 committees. No devnet has yet proved a committee of 1,537 signatures inside the
window on many different machines.

### 28.5.3 PQ-DC: two clocks

PQ-DC has two pipelines with two clocks (Chapter 31). Head votes are due at 25 % of the slot, like PQ-Gasper's
attestations. EIP-8453 in branch `pq` expects about 512 of them on one global topic (512 tickets, "an expectation, not
a bound"), about 512 × 3,633 ≈ 1.86 MB per slot. They need no proving before a node can count them: each node checks
each signature and the VRF opening of the voter's ticket. Their time budget is the budget of one gossip round. The
Cambridge networking session simulated 1,024 nodes exchanging messages of 1,400 and 1,500 bytes and found that 95 % of
nodes held 90 % of the messages after about 1.7 s. A head vote is 3,633 bytes, about 2.5 times that size, so the
simulation is a lower bound, not a match. The 1,320-byte ticket proof makes up more than a third of the message. With
it, a head vote needs three packets on a 1,500-byte path (Section 28.8.5).

The finality votes have no slot deadline. They must be counted within the round of 8 slots (96 s), and the gadget
only needs two thirds of the weight per height. Their problem is volume, not time (Table 28.3). This is the sense in
which PQ-DC "moves the big broadcast out of the hot path".

> **Design decision: when an aggregator starts proving - at a fixed time or at a threshold**
>
> - **The question.** An aggregator that proves too early misses votes; one that proves too late misses its deadline.
>   What triggers the proof? Debated in the lean devnets (January to July 2026) and settled for the `pq` branch on 19
>   November 2026. The question does not exist in Izar, which has no aggregators.
> - **The options.** (a) A fixed moment for all aggregators: interval 2 in leanSpec, the 6-second aggregate deadline
>   in the first PQ-Gasper draft. (b) A threshold: prove when X % of the committee has arrived, with a fixed fallback
>   time (proposed for devnet-3, the 90 % rule later struck). (c) Early partial proofs plus merging: start at two
>   thirds and merge late votes in a second step (one devnet-5 client). (d) Staggered aggregators: give the four
>   aggregators different fixed cut-offs and broadcast times, so that later ones can include late votes (Potuz's idea,
>   raised in the November calls).
> - **The choice and the reason.** The lean specification uses (a), because it is simple and the same for every
>   client; its clients moved toward (b) and (c) after devnet-3 showed aggregates with a median of 2 signatures. The
>   `pq` branch uses (d) (commit `4595f0f`). Each aggregator stops collecting at 40 % of the slot plus 5 % per
>   position and broadcasts 2.4 s later. Its reason, in the commit message: staggering "gives every aggregator the
>   same time to build its proof and lets later aggregators include late attestations". Each step is still a fixed
>   time, not a threshold, so (d) keeps the simplicity of (a).
> - **If we had chosen differently.** With (a) alone, an aggregator wastes the time between the last vote's arrival
>   and the deadline, and on a slow network it proves a nearly empty set. All four aggregators also see the same votes
>   at the same moment. Their aggregates are then nearly identical but rarely subsets of each other, and all of them
>   spread (Section 28.3.5). With (b), a committee in which a third of the members are offline never reaches a 90 %
>   threshold, so the fallback time decides anyway. (c) costs one merge per extra step (0.16 s for two proofs on an M4
>   Max, 1.2-1.9 s for sixteen; December 2026), and every step adds a gossip hop. An earlier fear about (d) was that
>   the last aggregator would become the only one that matters. The specified version avoids this. Each aggregator
>   proves its own votes and broadcasts unless an aggregate it has received already covers them. A silent last
>   aggregator therefore costs only the votes that arrived after the cut-off before it. The real costs of (d) are time
>   and order. The aggregates leave at 7.2 to 9.0 s instead of 6 s, which takes 1.2 to 3.0 s from the fork choice of
>   slot N+1 (Section 28.5.1). Position 0 has only 1.8 s to collect. And the most complete aggregate usually comes
>   from a late position, whose holder is public in advance (our inference; Section 28.7).
> - **Status.** (d) with fixed times: Specified in the `pq` branch, and run on PQ devnets 2 to 4 (8 to 12 December
>   2026, Section 36.8.9); in no fork. (a): leanSpec. (b), (c): client behaviour in the lean devnets.

## 28.6 Who aggregates

### 28.6.1 Who can be an aggregator: hardware

With BLS any validator can aggregate, because adding 384 points takes milliseconds (Chapter 21). With proofs the
role has a hardware floor. Chapter 27 collected the anchors; for the pipeline they translate into four requirements.

- **Cores.** EIP-8292: "core count, more than clock speed, governs whether an aggregator meets its slot budget". On 8
  threads the prover of December 2026 handles about 1,291 signatures per second. One PQ-Gasper committee then takes
  about 1.2 s of the 2.4 s that each aggregator has. The other machines of the same benchmark need 1.1-1.9 s. The
  devnet-4 recommendation of 16 cores (May 2026) was made with the generation-1 prover.
- **Memory.** About 5 GB peak for 1,300 signatures, and about 7 GB for the merge of 16 proofs (15 December 2026).
- **Download.** A whole subnet in the seconds before the aggregator's cut-off: 3.7 MB, about 15 Mbit/s if it arrives
  within 2 s, more with duplicates.
- **Upload.** A 261 kB aggregate to each mesh peer, as fast as possible after the broadcast time (Section 28.5.1).

A *super-aggregator*, in EIP-8292's term, covers all subnets. For PQ-Gasper that means 59.2 MB of votes in about
2 seconds (about 237 Mbit/s of download for the first copies alone). It also means 24,587 signatures to prove, about
24,587 / 1,291 ≈ 19 s on one 8-core desktop, longer than a slot. A super-aggregator is therefore a data-centre operator
with several machines, which is how the Cambridge session described the builder option: "Multiple instances / nodes can
parallelize aggregation."

> **Example.** *How often does a home staker aggregate in PQ-Gasper?* The four aggregators of a committee are drawn
> from its members by effective balance. In a committee of 1,537 validators with equal balances of 32 ETH, a member
> is chosen with probability about 4 / 1,537 ≈ 0.26 % per epoch. A 32-ETH validator attests once per epoch, so it
> aggregates about once in 384 epochs: about 384 × 6.4 minutes ≈ 41 hours. The duty is rare, but when it comes, the
> machine must deliver a proof within 2.4 seconds of its cut-off. A validator with 64 times the balance is chosen
> about 64 times as often per validator, because the sampling counts stake, not heads.

This is the tension that every design below tries to resolve: the protocol wants many independent aggregators, and
proving wants a few strong ones.

### 28.6.2 How aggregators are chosen in each design

Table 28.4 - Aggregator selection, design by design (23 December 2026; PQ-Gasper and PQ-DC: branch `pq` at `4aa9b2e`)

| Design | Who | How chosen | Known in advance? | How many | Status |
|---|---|---|---|---|---|
| BLS today | any committee member | secret lottery: `is_aggregator` on a BLS signature of the slot | no, until it publishes | random, target 16 per committee | Mainnet |
| PQ Orbit (Izar) | nobody; the proposer copies the signatures | - | - | 0 | Scheduled |
| PQ-Gasper | committee members | sampled by effective balance from the committee, without duplicates; stored in `state.aggregation_committee_window` | yes, about 1-2 epochs ahead | exactly 4 per committee | Specified (branch `pq`) |
| EIP-8292 | any node that opts in; "super-aggregator" for nodes with at least `SUBNET_COMMITTEES * 32 ETH` | self-declared (`is_aggregator` flag); "MUST NOT be gated on a protocol-defined stake threshold" | yes (configuration, node record) | not fixed; "several" recommended | Specified (Draft) |
| Lean devnets | nodes configured by hand | `--is-aggregator` flag, `is_aggregator` ENR entry; "Each attestation subnet must have 1 validator assigned as the aggregator" (devnet-3) | yes | 1 or more per subnet | Devnet |
| PQ-DC | finality votes: committee members; head votes: not specified | finality votes: the aggregation committee, sampled by effective balance, as PQ-Gasper; head votes: "*TODO*: Specify aggregator selection for head votes." | finality votes: yes | finality votes: exactly 4 per committee | Specified (branch `pq`), with TODO |
| Cambridge options | builders; rewarded producers; volunteers advertising capacity in the node record (`sagc`, `pagc`) | market or self-declared | yes | open | Proposed (talk, October 2026) |

Why does PQ-Gasper store the selection in the state? Because the selection must be computable from any state on the
same branch, like the proposer lookahead and the payload timeliness committee of Gloas. The code computes the
aggregation committees for the epoch after next (`get_current_epoch(state) + MIN_SEED_LOOKAHEAD + 1`) at each epoch
transition, so every node knows the four aggregators of every committee about one to two epochs, 6.4 to 12.8
minutes, before they act. Chapter 31 explains why secret self-selection is impossible with hash-based signatures and
weighs sampling against volunteers; we do not repeat that decision here. For the network, the important consequence
is the next one: known aggregators are known targets.

### 28.6.3 How many aggregators per committee

> **Design decision: four aggregators per committee**
>
> - **The question.** How much redundancy should each committee have, when every extra aggregator adds a 261 kB
>   message to the global topic? Chapter 21 showed that today's target of 16 was chosen for redundancy against
>   offline and malicious aggregators. The `pq` branch set `AGGREGATORS_PER_COMMITTEE = 4` on 17 November 2026.
> - **The options.** (a) 16 per committee, as today (a client developer asked in the November call whether this
>   could simply be kept with 16 committees). (b) 4, sampled. (c) 1 per committee. (d) A small number plus an
>   intra-committee merge: the four aggregators merge 4 → 1 before the global topic (raised in the November call).
> - **The choice and the reason.** (b). The summary of the specification changes (pm issue 2310) describes it as
>   "*exactly* four aggregators, rather than a random number that is some[times zero]". Four is the smallest number
>   that still tolerates three failures; the cost of each extra aggregate on the global topic decides the upper end.
> - **If we had chosen differently.** Suppose each aggregator is offline with probability p, independently. The
>   probability that all four of a committee are offline is p⁴. With p = 0.05 that is 6.25 × 10⁻⁶, about 0.003
>   committees lost per epoch (512 committees per epoch). With p = 1/3, as in a large outage, it is 1.2 %, about 6.3
>   committees lost per epoch, and 1 - (1 - 0.0123)¹⁶ ≈ 18 % of slots lose at least one committee's votes. With
>   option (a), p = 1/3 gives (1/3)¹⁶ ≈ 2.3 × 10⁻⁸ per committee, negligible, but 256 aggregates of 261 kB per slot
>   would put 67 MB of proofs on the global topic even before copies. With (c), one offline aggregator loses its
>   whole committee: with p = 0.05, about 26 committees per epoch. Option (d) cuts the global topic to 16 proofs.
>   But it adds a merge step (0.6 s for 4 → 1, an assumed figure on a Cambridge slide, not a measurement) to a
>   schedule that gives each aggregator 2.4 s to prove. Note also what independence hides: the four aggregators are
>   public in advance, so an attacker does not need luck, only four targets. An analysis in the dc-networking
>   repository puts numbers on this; an agent wrote it, and its owner has not reviewed it line by line. Silencing one
>   committee takes "at most 4" flooded machines. Halting finality takes "~21 machines flooded at any moment", for an
>   attacker with a full map from validators to IP addresses. Its proposed repair keeps the four: "4 public primaries
>   plus a permissionless fallback that costs bandwidth only when they fail".
> - **Status.** (b) Specified in the `pq` branch and run on PQ devnets 2 to 4; in no fork. The breakout call of 24
>   November 2026 discussed a separate aggregator role (and adding it to EIP-7870) and postponed it: "We're gonna
>   postpone the separate aggregator role" (Kevaundray Wedderburn).

### 28.6.4 Who pays the aggregator

Today aggregation has no explicit reward, because it costs nothing. EIP-8292 keeps this for now and calls it an
open question: "Because post-quantum proving is costly, relying solely on implicit incentives is riskier." The
Cambridge networking talk listed three answers.

- **Builders.** Block builders already run strong machines and see all subnets. They could "self-aggregate
  signatures while building blocks", with the old committee aggregators as a slower fallback path. The talk named
  the flaw itself: proposers select bids by value, "not by the number of signatures proved", so builders have no
  reason to maximise coverage. In the working-group call Potuz proposed that builders provide aggregates as a
  sidecar alongside their bids; several participants objected that relying on builders "is brittle", and the
  agreement was that builder aggregation "could be an optional fallback but must not be the primary path".
- **Aggregation rewards.** Reward the producer whose high-coverage proof is selected.
- **Aggregator attribution.** Every producer of an intermediate or final proof attaches an identifier (for example
  an Ethereum address); identifiers are carried forward through the merges, so that "rewards can then go to all
  contributing aggregators, not only the final producer".

> **Design decision: how aggregators are rewarded**
>
> - **The question.** Proving costs real hardware and seconds of CPU per slot. Should the protocol pay for it, and
>   whom? Open in EIP-8292 (June 2026), discussed at Cambridge (October 2026) and in the call of 17 November 2026.
> - **The options.** (a) No explicit reward, as with BLS today (EIP-8292 as drafted, PQ-Gasper). (b) Builders
>   aggregate as part of block building. (c) A reward for the selected proof. (d) Attribution: every contributor to
>   the final proof is named and paid.
> - **The choice and the reason.** None yet. PQ-Gasper samples aggregators from the validators, who are already
>   paid for attesting and lose rewards if their committee's votes miss the block; this is an implicit incentive.
> - **If we had chosen differently.** With (a), a validator that is chosen once every 41 hours has little reason to
>   buy a 32-core server; it will prove on whatever it has. Of the four aggregators only the fastest needs to be fast
>   enough, but if all four happen to be small machines, none is. With (b), coverage depends on a party that is paid
>   for something else, as the Cambridge talk warned. With (c), only the winner is paid, so the race favours the
>   best-connected data centre and pushes the role toward a few operators. (d) spreads rewards over a tree of
>   contributors but needs identifiers in every proof and a rule that stops a node from attaching its name to work it
>   did not do.
> - **Status.** Under debate. No specification has a reward. Izar needs none, because its proposer does the packing and
>   is paid for including votes.

## 28.7 When aggregators are slow, offline or dishonest

Chapter 21 listed what fails in today's pipeline; the defence against most failures was redundancy, because extra
aggregates cost almost nothing. Without cheap redundancy, each failure needs its own answer. We take them in order of
increasing malice.

**A slow aggregator.** An aggregate that leaves after its broadcast time may still reach the proposer of slot N+2,
which has until 24 s; one that arrives later misses block N+2. Its votes can still be included in a later block,
because a proof can be merged at any time and the vote data do not change. But they lose the timely-head reward,
which now requires an inclusion delay of exactly two slots, and in Gloas they also stop counting for the builder
payment of their slot (Chapter 31). Staggering softens slowness inside the committee: a vote that misses one
aggregator's cut-off can still reach a later one. On gossip the superset rule applies at all times, so a late
aggregate still spreads as long as it adds a vote. In the
lean chain the cost of slowness was much higher. There, the safe target and the fork choice count only aggregates,
so late aggregates meant a stale safe target, scattered targets and finality delays of 20-82 slots in devnet-3 and
gaps of 30-45 minutes in devnet-5 (Chapter 29). A pipeline in which consensus progress depends on proofs inherits
every delay of the prover.

**An offline aggregator.** Section 28.6.3 computed the risk: negligible in normal operation, about one committee in
six slots during an outage of a third of the validators. What is the fallback when all four are gone? In PQ-Gasper
there is none on the aggregate topic: the validation rule `[REJECT] The validator is one of the committee's
aggregators` drops an aggregate from anybody else. The proposer of slot N+2 can still prove the raw votes itself, if
its node carries that subnet and has the time. In the lean specification the aggregate message has no
aggregator field at all (Chapter 30), so **any node may publish an aggregate**: if the configured aggregator is
offline, any capable node can step in. The price of this openness is that the network cannot tell who sent an
aggregate or whether it was allowed to; it relies on the proof to reject forgeries, at about 8 ms of verification
per proof.

**A denial-of-service attack.** Known aggregators are known targets. In PQ-Gasper an attacker learns the four
aggregators of every committee one to two epochs in advance, and in which order they will broadcast. To silence a
committee for one slot, it has to keep four machines busy from the attestation deadline (3 s) to the last broadcast
(9.0 s), about six seconds. To remove only the most complete aggregate, it can aim at the late positions.
Validators do not publish their IP addresses, but Chapter 24 showed that
the address behind a validator can often be found by watching gossip. BLS aggregators were safer here: nobody knew
them until they published. Defences discussed in the sources are indirect: more aggregators per committee, aggregators
in the data centre behind DoS protection, or a public path and a private path in parallel (the BEAMSIM report
proposed a "public" aggregator path advertised in the node record and a "private" path over ordinary gossip, because
of exactly these "privacy and DDoS concerns").

**An aggregator that censors.** An aggregator can leave out the votes of validators it dislikes. Its aggregate is
valid; it is only incomplete. In PQ-Gasper the superset rule works against the censor. An honest aggregate that
contains a vote the censor left out is not covered by the censored aggregate, so it spreads, and the proposer can take
it. The skip rule cannot be turned against honest aggregators either, because an aggregator stays silent only if a
received aggregate contains *all* of its attesters. Censorship succeeds only if all four aggregators of a committee
censor the same votes. The abandoned "only the best" rule of Section 28.8.1 was weaker here. Under it, a censored
aggregate with more attesting balance would have displaced an honest one that held the missing votes. EIP-8292 names
the general risk: "if the available aggregators stall or selectively omit votes, proposers cannot include sufficient
coverage and finality degrades". A related objection came from a consensus client developer in June 2026: "offchain
forkchoice may have a different view than onchain forkchoice and therefore finality because of aggregators only
including some attestations". With BLS, every node on a subnet sees the raw votes and any node could aggregate them;
with proofs, what most nodes learn about the votes is what the aggregators chose to prove.

**A proposer that withholds.** The last step belongs to the proposer. A proposer that omits the proof, or includes a
poor one, delays justification and finality, and nobody can prove that it had a better proof in time. The Cambridge
talk asked whether the protocol needs a committee for exactly this question.

> **Design decision: an attestation aggregation timeliness committee (AATC)**
>
> - **The question.** How can the protocol hold a proposer responsible for including the aggregated votes? Raised as
>   an open question in the "PQ Networking" talk at the Cambridge workshop (October 2026). It concerns only designs
>   with aggregation.
> - **The options.** (a) No rule: the proposer includes what it wants, and loses only its own inclusion rewards. (b)
>   An AATC: a committee that "attests that the global proof was published in time for every potential proposer to
>   include it in the next block". (c) Rely on the fork choice: blocks without the expected votes get less weight.
> - **The choice and the reason.** None yet. The talk states the trade: without an AATC "a proposer can withhold the
>   proof and delay finality"; with it, "a proposer that omits the proof is slashed".
> - **If we had chosen differently.** (a) is today's situation, and it is acceptable today because the 1,024 small
>   aggregates of a slot reach almost every node, so many later proposers can include them. With 64 proofs of 261 kB
>   and one merge per block, a single withholding proposer costs a whole slot of votes and its successor must redo the
>   merge. (b) adds a committee and its own messages to every slot, on a pipeline that is already at its limit, and it
>   is a timeliness vote like the payload timeliness committee of Gloas; it inherits that committee's sampling and DoS
>   questions. It would also inherit the size problem. Branch `pq` cut the payload timeliness committee from 512 to 32
>   members (`PTC_SIZE_PQ`), and Izar has the same size. With 2,264-byte signatures its votes are 32 × 2,314 = 74,048
>   bytes per slot instead of 512 × 2,314 = 1,184,768 bytes (our arithmetic). (c) needs no new message but only
>   discourages, it does not punish.
> - **Status.** Idea (an open question on a workshop slide). No specification contains it. In Izar there is no global
>   proof to withhold; a proposer can leave out signatures, and the next proposer can include them.

**After a reorg.** Today, when a block is reorged away, the next proposer re-includes its attestations from its pool
(Chapter 21). A signature cannot be taken out of a proof. In leanVM a new proof can publish chosen votes of an old one,
but this costs a recursion step, and no consensus draft specifies it (Section 27.5.1). The lean
devnets accepted that block votes count for the head only when the same votes also arrived on gossip, and the
repacking mechanism is still marked "TBD". For PQ-Gasper, a reorged block's votes can be recovered only if their
committee aggregates are still at hand, so nodes must keep the most complete aggregate of each committee for some
slots.

## 28.8 Gossip rules that must change

### 28.8.1 Which aggregates to forward: "only the best", and back

The first rule change is the one that Section 28.4 already used, and it is a good example of a decision that was
specified and reversed within days. In Chapter 21, the aggregate topic dropped an aggregate only if a superset of
its bits had been seen. Two aggregates with different bitfields both spread, even if one covers almost everything.

> **History.** *Four commits in three days.* On 17 November 2026 the `pq` branch replaced the superset rule with a
> simpler and harsher one (commit `2c5edd4`, "Propagate only aggregates with more attesting balance"). About 80 minutes
> later it limited the new rule to the slot of the aggregate (`ee867e9`); the code of that version follows below.
> The node kept a new cache, `seen.best_aggregate_balance`, keyed by
> the vote data root and the committee index. As the call summary put it, "an aggregate with an attestation from a
> single 65 ETH validator is better than an aggregate with attestations from two 32 ETH validators". If the four
> aggregates of a committee arrive in random order, a node forwards on average 1 + 1/2 + 1/3 + 1/4 ≈ 2.08 of them
> (the expected number of new maxima in a random sequence of four), not 4. On 18 November commit `98814e4`, "Go back
> to the superset rule for aggregates", removed the rule and the cache. On 19 November commit `4595f0f` moved the
> limit to the sender.

```python
# specs/_features/pq/p2p-interface.md (branch pq at ee867e9, 17 November
# 2026; removed on 18 November), abridged from
# validate_beacon_aggregate_and_proof_gossip
if is_future_slot(store, Slot(aggregate.data.slot + 1), current_time_ms):
    # [IGNORE] The aggregate has more attesting balance than the best
    # one seen
    if attesting_balance <= best_balance:
        raise GossipIgnore("aggregate does not have more attesting balance")
else:
    # [IGNORE] A valid aggregate with a superset of aggregation bits has
    # not already been seen
    ...
```

The rule of the branch since 18 November is today's rule again, for the whole life of an aggregate.

```python
# specs/_features/pq/p2p-interface.md (branch pq at 4aa9b2e), abridged from
# validate_beacon_aggregate_and_proof_gossip
# [IGNORE] A valid aggregate with a superset of aggregation bits has not
# already been seen
aggregate_bits = tuple(bool(bit) for bit in aggregation_bits)
seen_bits = seen.aggregate_data_roots.get(aggregate_cache_key, set())
if is_non_strict_superset(seen_bits, aggregate_bits):
    raise GossipIgnore("already seen aggregate for this data")
```

The commit message states the property it protects: "every aggregate that adds a vote is still propagated." The
traffic limit now sits with the aggregator, before the aggregate enters the network. An aggregator broadcasts at its
time "only if no aggregate with the same data and committee that it has received includes all of its attesters".

```python
# specs/_features/pq/validator.md (branch pq at 4aa9b2e), abridged
def should_broadcast_aggregate(aggregate, received_aggregates) -> bool:
    received_bits = set()
    for received in received_aggregates:
        if received.data != aggregate.data:
            continue
        if received.committee_bits != aggregate.committee_bits:
            continue
        received_bits.add(tuple(bool(b) for b in received.aggregation_bits))
    aggregate_bits = tuple(bool(b) for b in aggregate.aggregation_bits)
    return not is_non_strict_superset(received_bits, aggregate_bits)
```

The check is the same one that gossip uses to ignore an aggregate, so an aggregator does not send what the network
would drop anyway. Each received aggregate is compared on its own. The specification explains why: "A proposer can
include only one aggregate per committee, so two aggregates that together cover the aggregator's attesters do not
make its aggregate redundant." The specification gives an example: an aggregator in a committee of four whose
aggregate has attesters 0 and 1 (`1100`). It broadcasts if it has received nothing, or `1000`, or `0011`, or both
`1000` and `0100`. It does not broadcast if it has received `1110` or an identical `1100`.

> **Design decision: forward only the best aggregate during the slot**
>
> - **The question.** With aggregates of about 261 kB, which of them should a node pass on? Specified in the `pq`
>   branch on 17 November 2026 and removed on 18 November 2026.
> - **The options.** (a) Today's rule: forward unless a superset was seen. (b) Forward only an aggregate with more
>   attesting balance than the best one seen, during the slot; today's rule afterwards. (c) Forward only the first
>   aggregate per committee. (d) Do not forward aggregates at all; aggregators send them directly to the next
>   proposers or builders.
> - **The choice and the reason.** At the time, (b). The commit of 17 November observed that the aggregators of a
>   committee "overlap heavily but rarely cover one another, and nearly all of them reached every node". It chose
>   balance over a count of attesters "because fork choice weight and rewards scale with effective balance". The
>   machine-made notes of the call of 17 November call the old subset rule "brittle and not worst-case robust".
>   The rule was limited to the slot because afterwards some votes "may already be included on one fork but not
>   another" (commit `ee867e9`).
> - **Why it was removed.** On the breakout call of 18 November Mikhail Kalinin asked about an aggregate with more
>   than half of the committee's bits set: it "outweighs any other potential aggregate from that subnet". Justin
>   Traglia agreed that "the other ones won't make it on-chain, even if they have different attestations in them".
>   Potuz added that the rule "is going to essentially guarantee that some attestations will be not included in the
>   next slot" and would force the next proposer into extra recursion. Later in the call Justin Traglia linked the
>   rule to the inclusion delay: "If we go with the delayed inclusion of attestations, would we revert the… Like, best
>   aggregation… rule changes that I made", and "we'd go back to the superset rule". Near the end he said that he was
>   "leaning towards reverting it, just because I'm unsure if it's actually a good idea". So the transcript shows the
>   objections while the rule was still in the branch. The call was scheduled for 14:00-16:00 UTC; the revert commit
>   is timestamped 16:04 UTC, and the two-slot inclusion delay followed 43 minutes later (`ec4e216`). The commit
>   message itself gives no reason, only the restored property: "every aggregate that adds a vote is still
>   propagated."
> - **If we had chosen differently.** With (a) alone, four aggregates of one committee with slightly different
>   bitfields all spread: 4 × 260,663 bytes per committee, 66.7 MB per node per slot with 4 copies, against 34.8 MB
>   on average for (b). But (b) bought that saving with lost votes, as above. Its worst case was also no better than
>   (a). If the four aggregates arrive in increasing order of balance, a node forwards all four. And an adversarial
>   aggregator who sees the others' results can always publish a slightly better one last. With (c), the fastest
>   aggregate wins even if it covers half the committee, which rewards proving early on few votes (the devnet-3
>   failure). (d) saves the most bandwidth but makes the fork choice of ordinary nodes blind, because PQ-Gasper
>   counts aggregates for LMD-GHOST.
> - **Status.** **Abandoned.** In the `pq` branch from commit `2c5edd4` (17 November 2026) to commit `98814e4`
>   (18 November 2026), about 19 hours; never run on any network. Removed after developers objected on the breakout
>   call of 18 November that a dominant aggregate would keep other votes off the chain (the commit itself states no
>   reason). Replaced by (a) at all times, plus the sender-side rule of the next box (commit `4595f0f`,
>   19 November 2026).

> **Design decision: an aggregator skips a redundant aggregate**
>
> - **The question.** If every aggregate that adds a vote spreads, what stops four nearly identical 261 kB
>   aggregates per committee? Decided in the `pq` branch on 19 November 2026 (commit `4595f0f`).
> - **The options.** (a) Nothing: all four aggregators broadcast at the same time. (b) A receiver-side filter, such
>   as the abandoned balance rule. (c) Staggered aggregators that skip a redundant broadcast: they send one after
>   another, 0.6 s apart, and one that has received an aggregate containing all of its attesters stays silent.
>   (d) A merge inside the committee, 4 → 1, before the global topic.
> - **The choice and the reason.** (c). The commit message says: "Aggregates are large and costly to verify, so this
>   avoids sending ones that would not be propagated anyway". The rule loses no vote. An aggregator stays silent only
>   when a single received aggregate already carries all of its votes.
> - **If we had chosen differently.** With (a), a node uploads 66.7 MB of aggregates per slot with 4 copies, every
>   slot. With (c) it uploads 16.7 MB when all votes reach the first aggregator in time, and up to the same 66.7 MB
>   when each later aggregator adds a late vote. So the traffic grows with lateness, in the slots where the network
>   is already slow (our observation). The skip also works only if the earlier aggregate reaches the later
>   aggregator within 0.6 s. Section 28.5.1 estimated 0.4-2.9 s for a 261 kB message to cross the network. A later
>   aggregator behind slow paths may therefore still send a redundant aggregate. Its peers then ignore it, but the
>   first hop is already paid. (b) saved bytes by dropping votes (previous box). (d) adds a merge step and one more
>   gossip hop to every committee.
> - **Status.** Specified in the `pq` branch, together with the stagger of Section 28.5.3; in no fork. Measured on PQ
>   devnets 2 to 4: with 16 committees of 128 members, 1.2 aggregates per committee were sent over gossipsub, and about
>   2 over the slower coded protocols, where the earlier aggregate often arrived too late (Section 36.8.9).

### 28.8.2 Message size limits

Gossip validation starts with sizes. Today one constant bounds every message: `MAX_PAYLOAD_SIZE` = 10,485,760 bytes
(10 MiB), uncompressed, since PR #4045 of January 2025. That bound is already large enough for a post-quantum block
with its proof. Below it, each message type has a tighter limit of its own, the **type-specific bound**. It follows
from the SSZ types: every list in a message has a maximum length, so a node can compute the largest valid encoding in
advance. It can then reject an oversized message of a known type before it decompresses or validates it.

In the `pq` branch the maximum is now a property of each list type (`LIMIT`), and the SSZ decoder enforces it. The
change came on 8 December 2026 for Gloas and for the features built on it, PQ included (commit `2465d6c`, "Enforce
progressive list limits in SSZ library", pull request #5642). Until then the branch listed such bounds as separate
constants. The commit message gives the reason: "Checking limits after deserialization makes it easier for an attacker
to abuse things (eg forcing a node to allocate a large buffer for something that will be rejected anyway)". Table 28.5
shows what the types allow today.

Table 28.5 - The largest messages that the types of the `pq` branch allow (our count from the list limits at commit
`4aa9b2e`, 15 December 2026)

| Message | Largest size | What decides it |
|---|---:|---|
| `SignedAggregateAndProof` | 1,055,091 B (about 1 MiB) | the proof, at most `MAX_STARK_PROOF_SIZE` = 1,048,576 B |
| `AttesterSlashing` | 2,621,720 B (about 2.5 MiB) | two attestations, each with its own proof and up to 32,768 validator indices |
| `SignedExecutionPayloadBid` | 199,100 B (about 194 KiB) | up to 4,096 blob commitments of 48 bytes, plus one XMSS signature |

A real aggregate of 261 kB uses a quarter of its limit. The block-level proof has the same limit of 1 MiB, almost
three times the measured 358 KiB. The lean specification bounds every proof by its type, `ByteList512KiB`. Potuz warned
what the slashing bound means for blocks: "In the event of slashings, we are looking at CL blocks on the order of MBs."

### 28.8.3 Validity windows and caches

Today a vote is valid for gossip during its own epoch and the next one, because late votes are still useful for
finality. With 2.4 kB votes a long window is expensive: a late vote that nobody will aggregate still crosses the
subnet. A client developer, replying to the call summary of November 2026 (pm issue 2310), suggested "reducing the
period where its valid to gossip attestations - they're currently valid for a long time as gossip and that period
could be adjusted potentially as they wont be effectively aggregated anyway". No draft has changed it yet. In lean
consensus, the seen cache keeps message IDs for `seen_ttl` = 24 s, six slots of 4 s (Chapter 30).

### 28.8.4 Duplicates, IDONTWANT and lazy gossip

Chapter 21 noted that go-libp2p does not send `IDONTWANT` for messages under 1 KB, so today's 240-byte votes never
benefit from it. Every post-quantum vote is above that size, so `IDONTWANT` now applies to every vote. Does it help?
The gossipsub v1.2 proposal claimed "~30% traffic reduction" in simulation. The BEAMSIM study of lean topologies
found that for signatures of about 3 KB, `IDONTWANT` "do[es] not play any significant role": a 3 KB message is sent
in less time than the `IDONTWANT` takes to arrive, so the duplicate is already on its way. The same holds for the
2.4 kB votes of the drafts. For 261 kB proofs the situation is reversed. Sending such a message to one peer takes about
104 ms on a 20 Mbit/s uplink, long enough for an
`IDONTWANT` to stop it. This is why the calculator lets you set the copy factor for the aggregate stage apart from the
vote stage, and why the copy factor of large messages is the most important unknown of Table 28.3.

Lazy gossip changes in the other direction. Chapter 21 found that `IHAVE` announcements cost more than the 555-byte
aggregates they announced, because their cost is per message. With 64 large aggregates per slot instead of 1,024
small ones, `IHAVE` traffic on the global topic falls by a factor of 16; on the subnets it stays per vote, as today,
but is now small relative to 2.4 kB votes. For large messages, announce-and-pull designs become attractive: the draft
gossipsub v2.0 (`IANNOUNCE`/`INEED`) and, in BEAMSIM, an `IHAVESNARK1` bitfield announcement followed by a pull
(Chapter 20 describes these proposals).

### 28.8.5 Packets: the MTU and datagram transport

A 2,408-byte vote does not fit in one packet. The common Ethernet
MTU (maximum transmission unit, the largest packet a link carries) is 1,500 bytes, and IPv6 guarantees only
1,280. Over QUIC streams (the transport of most consensus clients, Chapter 17), this costs little in the normal case:
"QUIC packs bytes, not messages", and a message that straddles two packets does not add a round trip. But when a
packet is lost, "Loss stalls ordered delivery on the same stream": every later vote on that stream waits for the
retransmission.

QUIC also offers **DATAGRAM** frames: unreliable messages without stream ordering, still congestion-controlled. A lost
datagram is simply lost, which gossip can tolerate because every message arrives from several peers. But a datagram
cannot be fragmented, so "The complete encoded message must fit", and the Cambridge talk adds the warning
"Sub-MTU signature ≠ sub-MTU attestation": the attestation data, framing and IP/UDP/QUIC headers must fit too.

Table 28.6 - 1,024-node simulation, 1,400-byte messages, p95 time until 95 % of nodes hold 90 % of messages
(Kamil Salakhiev, "PQ Networking", Cambridge, October 2026)

| Congestion control | Streams, no loss | Datagrams, no loss | Streams, 1 % loss | Datagrams, 1 % loss |
|---|---:|---:|---:|---:|
| CUBIC | 1,698 ms | 1,593 ms | 2,875 ms | 2,784 ms |
| BBRv1 | 1,732 ms | 1,675 ms | 1,987 ms | 1,678 ms |
| BBRv3 | 1,728 ms | 1,650 ms | 1,980 ms | 1,660 ms |

With 1 % loss, datagrams with BBR keep the 95th percentile at about 1.66-1.68 s, against 2.9 s for streams with
CUBIC. The same talk compared 1,400-byte and 1,500-byte messages: "6.7% fewer bytes → 4.6% lower p50 / 1.9% lower
p95", with "No observed latency cliff between these two sizes". Two conclusions follow. Under loss, the transport
matters more than a few bytes of message size. And datagrams require votes that fit in one packet, which a 2,408-byte
vote does not; a "sub-MTU" signature would make it possible. Kamil Salakhiev wrote these results up as "Crossing the
MTU Is Not the Goal" ("no cliff at the MTU"). He posted the note in the chat of the breakout call of 4 December, where
he wrote: "IMO, lets go above 1 MTU".

How small must the signature be? Csaba Kiraly worked it out on 7 December 2026 ("MTU budget"). He counts every header
and frame on the way: IP, TCP or QUIC, the secure channel, gossipsub framing and snappy. He adds an `IDONTWANT` sent
ahead of a large vote and a margin of 64 bytes (room for a QUIC ACK frame and for fields that later forks may add). His
result is the largest signature for a given number of packets, so we can compare it with 2,264 bytes.

- **Two packets, 1,500-byte path.** A PQ-Gasper vote may carry a signature of up to 2,499 bytes. leanXMSS fits, with
  235 bytes to spare.
- **Two packets, narrower path.** On a path of 1,280 bytes, the minimum of IPv6, the limit is 2,079 bytes, and over Tor
  it is 2,063 bytes. leanXMSS is larger than both, so the vote needs three packets there.
- **The EIP-8453 head vote.** It also carries its ticket proof. Kiraly's two-packet limit was 1,582 bytes, with a
  ticket proof of 1,024 bytes. With today's 1,320-byte proof it falls to 1,286 bytes (our arithmetic), so a head vote
  needs three packets even on a 1,500-byte path.
- **One packet.** PQ-Gasper's vote needs a signature of at most 1,071 bytes on every 1,500-byte path (TCP over IPv6 is
  the tightest) or 1,102 bytes on QUIC alone.

Could leanXMSS reach one packet with other parameters? At its security level of 160 bits this is hard. A signature
with v chains and a tree of height 32 has 4 + 20 + 20 × (v + 32) bytes. Longer chains need fewer of them: chains of 8
positions give about 53 chains and 1,724 bytes, chains of 16 positions give 40 chains and 1,464 bytes (our arithmetic;
we found no proposal for these sets). Both miss the limit, and both cost more hashing in verification and in the proof.

The same note adds that on a busy stream votes are packed back to back, "with no step at the MTU". There a vote costs
its bytes, not its packets. One packet matters only for a vote that travels alone or as a datagram.

> **Design decision: votes as QUIC datagrams**
>
> - **The question.** Should individual votes travel as unreliable single-packet datagrams instead of on reliable
>   streams? Raised in the Cambridge "PQ Networking" talk (October 2026); the sub-MTU signature question was raised on
>   ethresear.ch in June 2026 ("whether signatures fit in one MTU").
> - **The options.** (a) Streams, as today. (b) Datagrams for votes, streams for everything else. (c) Datagrams with
>   a stream fallback for messages that do not fit.
> - **The choice and the reason.** None yet. The simulation favours datagrams under loss; the 2,264-byte signature rules
>   them out for now. On 4 December the breakout call preferred a signature above the MTU that
>   aggregates fast to a set of about 1,200 bytes. The later move to 160 bits made the signature larger still.
> - **If we had chosen differently.** With (b) and a 2,408-byte vote, every vote would need application-level
>   fragmentation, and losing either half loses the vote, which doubles the loss rate per message. With a signature of
>   at most about 1,070-1,100 bytes, the vote fits (Kiraly's budget above), and the simulated p95 under 1 % loss
>   improves from 2.9 s to about 1.7 s. The cost is a signature with a lower security level or much more hashing (see
>   the sizes above), and a second delivery path to specify, implement and test in every client.
> - **Status.** Idea. Sub-MTU signatures: held back pending a security proof (lean call notes, July 2026) and not
>   chosen by the beacon-chain drafts. No client uses QUIC datagrams.

### 28.8.6 Bundles and partial messages

**EIP-8334, "Bundled Attestation Propagation"**, carries the attestations of a subnet in bundles that share one copy of
the attestation data. Its text uses Waggle topics (Chapter 34, Section 34.5); an earlier version used gossipsub partial
messages (Chapter 20). The EIP was considered for Hegotá from 29 October 2026 and **declined** on 10 December (ACDC
#193), after its champion withdrew it. It is a draft in an open pull request (ethereum/EIPs
#11905), and it is in no fork.

What would it bring? For BLS votes the shared attestation data are a large part of each message. A networking call noted
that batching 4 votes reduces 960 bytes to 552 bytes. The machine-made summary of ACDC #190 records a simulation of the
partial-messages version with "~50% bandwidth reduction for home nodes under decoupled consensus load". With 2,264-byte
signatures, the shared data are 128 of 2,408 bytes, so bundling saves much less per byte: a bundle of
20 votes takes 144 + 20 × (8 + 2,264) = 45,584 bytes instead of 48,160, a saving of 5.3 % (our arithmetic).
It still saves per-message costs and duplicate copies, and those matter: in the simulations of
Chapter 36, every extra message per slot added 2.8-3.7 kB of other traffic per node.

## 28.9 Options that reduce the load

For PQ-Gasper, Sections 28.4 and 28.5 left the home node over its uplink and the aggregators close to their deadlines.
Every number in those sections is a product of a few factors: votes per slot, bytes per vote, copies per message,
proofs per slot, bytes per proof. Each option below attacks one factor.

### 28.9.1 Fewer votes per slot

The strongest lever is the first factor, because every vote-stage number is proportional to it. It is the lever that
Izar pulls. Table 28.7 shows what the sources propose.

Table 28.7 - Votes per slot and the vote stage, by voting rule (2,408-byte votes on 16 subnets with 2,264-byte
signatures, our arithmetic)

| Voting rule | Votes per slot | Network, unique | Per subnet | Source |
|---|---:|---:|---:|---|
| Lean rules: every validator, every 12 s slot | 786,795 | 1,895 MB | 118 MB | Chapter 29 (with today's validator set) |
| PQ-DC finality votes: once per 8-slot round | 98,349 | 233 MB (2,369 B) | 14.6 MB | EIP-8453 in branch `pq` |
| PQ-Gasper: once per 32-slot epoch | 24,587 | 59.2 MB | 3.7 MB | branch `pq` |
| "128K attester cap" (an old strawmap note): once per epoch | 4,000 | 9.6 MB | 0.60 MB | strawmap of 2 November 2026; not in the one of 14 December |
| PQ-DC head votes (ticket holders) | about 512 (expected) | 1.86 MB (3,633 B) | one topic | EIP-8453 in branch `pq` (1,024 in `pq-dc`) |
| **PQ Orbit**: 8,192 validators per epoch | 256 | 0.62 MB | one topic | `specs/izar/`, Scheduled |
| Heartbeat committee of the June 2026 proposal | 256 | about 0.62 MB | one topic | Discord, June 2026 |

The table shows four different ways to reduce the count. **Rotation** lets each validator vote less often: once per
epoch in Gasper, once per round in PQ-DC; the leanVM benchmark page uses the same idea, 665,600 validators as 32 slots
× 16 subnets × 1,300 signatures. **Sampling** lets a small group speak for everybody on the critical path, the PQ-DC
head vote; in EIP-8453 the group is drawn by a private ticket lottery. **Fewer validators**, by consolidation
(EIP-7251, on mainnet since May 2025) or by a cap. PQ Orbit **combines** them: a cap for the
voters that count (the core), rotation for all others (the orbit), and a higher maximum balance that rewards
consolidation. Chapter 31 discusses the consensus consequences of each; here we note only the network ones. At about
512 or 256 votes per slot, the network can carry the signatures raw. A proof would save only about 0.9 MB for 512
votes and 0.3 MB for 256 (Section 28.2.1). The aggregation stage can then be skipped on the critical path altogether.

> **Design decision: validator-set size and voting frequency**
>
> - **The question.** How many post-quantum signatures must the network carry before each deadline? This is the
>   parameter behind every other number in this chapter. Debated since the "8,192 signatures" proposal of 2023;
>   decided for the first post-quantum fork on 22 December 2026.
> - **The options.** (a) All validators, once per epoch (PQ-Gasper). (b) All validators, every slot (lean rules). (c)
>   A sampled committee on the critical path, everybody else less often (PQ-DC). (d) A smaller validator set, by
>   consolidation or a cap on who may stake. (e) A cap on who votes in an epoch, with rotation for the rest (PQ
>   Orbit).
> - **The choice and the reason.** (e) for Izar, because 256 votes per slot need no aggregation, so the fork does not
>   have to wait for a proof system (Section 31.6.1). The number is the one of 2023: 8,192 signatures per epoch. The
>   lean specification took (b) for devnets of at most 4,096 validators.
> - **If we had chosen differently.** With (a), the load of this chapter would arrive with the first fork. The PQ-DC
>   commit judged it so: "The aggregation load of PQ-Gasper looks infeasible within a slot." (b) at today's validator
>   count would put 1.89 GB of votes into each 12-second slot (Table 28.7), about 1.26 Gbit/s for the unique bytes
>   alone; Chapter 29 computed the same wall for 4-second slots. (d) with a cap of 128,000 would make PQ-Gasper's vote
>   stage six times lighter (0.60 MB per subnet). The gossip simulations of Chapter 36 reach a similar number from the
>   network side: about 300 votes per subnet, which with 16 subnets "means consolidating to about 150k validators". But
>   a cap changes who can stake, which is not a network decision; the strawmap dropped its note about the cap in
>   December and keeps a long-term "return to 1M attesters". (c) moves the volume off the critical path rather than
>   removing it. (e) has its price outside the network: only the stake of the core stands behind finality (Section
>   31.6.6).
> - **Status.** (e) Scheduled for Izar. (a) and (c) are Specified, in no fork, and are candidates for the step after it.
>   Consolidation: Mainnet since Electra (May 2025).

### 28.9.2 Fewer bytes per vote

A smaller signature shrinks every vote-stage number in proportion. With a 1,200-byte signature, a vote is
240 - 96 + 1,200 = 1,344 bytes. The home node's PQ-Gasper subnet would fall from 14.8 MB to 8.3 MB per slot, from
9.9 to 5.5 Mbit/s on average (calculator, `--sig-size 1200`). Sets of about this size were discussed until early
December 2026, with hash values of 16 bytes.

The specifications moved the other way. They accepted a larger signature in exchange for a security level of 160 bits.
The reason is time: contracts, hardware and bridges that cannot be upgraded must stay secure for many years (Chapter
26). At that level a signature with one tree has a floor. Even chains of 16 positions need 1,464 bytes (Section
28.8.5), and every verification and every proof becomes more expensive. So this lever is weak today. It can save at
most a third of the signature, and it costs hashing.

A smaller signature would also not be enough on gossipsub. A simulation used 800 signatures of 2.4 kB as a stand-in for
1,600 of 1.2 kB, the same bytes. Home nodes still failed: 77.9 % and 90.8 % held every signature in the worst slot. In
the words of the study, "The 1.2 kB option also sends more messages, so it would fail by slightly more" (Chapter 36).

### 28.9.3 Fewer copies per message

The copy factor multiplies everything a node uploads. Halving it, from 4 to 2, brings the PQ-Gasper home node from
55.3 to 27.7 Mbit/s (Table 28.3). Lowering the mesh degree is the direct way. In Anton Nashatyrev's simulations,
going from D = 8 to D = 4 halved the copies of a vote (8.7 to 4.4). Kamil Salakhiev reported orally a drop from
4 to 2.5 duplicates. A lower degree for weak nodes was proposed on a dc-networking call in September 2026 and, in
the machine-made summary, left open "pending further security review" (Chapter 36). Three families of ideas aim at
the copy factor without changing the degree.

**Coded dissemination.** Instead of sending a 261 kB proof whole to eight peers, the sender splits it into chunks
with an erasure code and sends different chunks to different peers; a receiver can rebuild the proof from any
sufficient subset, and relays forward chunks before they hold the whole message. Chapter 33 explains the
Reed-Solomon and RLNC strategies of ethp2p. The lean calls asked for exactly this: "Erasure-coded broadcast from
EthP2P research should be integrated for proof propagation", and one team listed "Reed-Solomon propagation for
proofs" as work. Two lean clients ran ethp2p as an extra transport in July 2026, without a benchmark against
gossipsub yet. Coded broadcast helps large messages; for 2.4 kB votes the chunks would be smaller than a packet, and
Chapter 33 shows why it helps little there. Two newer replacements for gossipsub carry the same idea: Waggle, a
pubsub for objects made of pieces (Chapter 34), and SEACAST, which pushes a little and lets receivers ask for the
rest (Chapter 35). On the breakout call of 24 November, Kamil Salakhiev reported orally that, in his simulations
of about 4,000 peers and 32,000 validators, a node received about 1.7 duplicates per message with "Waggle and
chunking", against about 7 with gossipsub; he spoke in the context of chunked proof messages. No write-up of that
measurement was found.

**Set reconciliation.** Two peers that each hold most of a subnet's 1,537 votes do not need to exchange them all;
they need to find the few each one lacks. Set reconciliation protocols (minisketch, rateless IBLT; Chapter 5) send
data proportional to the *difference* between two sets, not to their size. Applied to votes, aggregators or relays
could exchange compact sketches of the votes they hold and then pull only the missing ones. With proofs this fits
especially well, because overlapping proofs can be merged. The sources contain no design for attestations: lean
research lists "set reconciliation" among its peer-to-peer tracks, and ethp2p's design text mentions "bitmap
reconciliation" for committees, but only Reed-Solomon bitmaps are implemented. Status: idea.

**Bundling.** EIP-8334 (Section 28.8.6) reduces per-message costs by carrying several votes in one bundle, sent
over Waggle in its current text.

### 28.9.4 Shorter paths: structured topologies

Gossip reaches everybody in about four hops, and each hop of a large message costs a full transmission time (Section
28.5.1). Structured topologies shorten the path from voter to aggregator. The BEAMSIM study (2025-2026) modelled 8
subnets of 1,024 validators with 3,072-byte signatures, 128 KiB proofs, 1,000 signatures per second of proving and a
50-100 Mbit/s cap. In a **grid** topology, where each node connects to all nodes of its row and column so that any two
nodes are at most two hops apart, the global proof was ready after about 3.2 s, against about 4 s for gossipsub v1.1
at 100 Mbit/s. An "aggregators-only grid", in which non-aggregators send their signatures directly to four
aggregators, reached 2.3 s with 200 Mbit/s and twice the proof-recursion rate (20 instead of 10 proofs per second);
the theoretical floor with the default parameters was 2.07 s. The report also concluded that a subnet should hold at
most about 768 validators (grid) or 512 (gossipsub) for about 2 s of aggregation at 50 Mbit/s, and that the 50 Mbit/s
of EIP-7870 "is not enough for fast signature aggregation". PQ-Gasper's subnets of 1,537 are twice that size. The
gossip simulations of Chapter 36 put the limit for home nodes at a similar order: 300-400 signatures of 2.4 kB per
subnet in a 4-second window. The Cambridge talk's "public aggregation" is a structured topology of another kind:
aggregation subnets that form a tree, joined by volunteers who advertise their capacity in the node record (`sagc` for
signature aggregation, `pagc` for proof aggregation), next to a "private" path in which one strong prover listens to
all subnets. The lean specification stayed on off-the-shelf gossipsub (Chapter 30).

## 28.10 What changes in the post-quantum era: the ten items answered

This whole chapter is about the post-quantum era, so this section does what Chapter 21 asked for: it answers the ten
items of its list, one by one. The table gives the answers of the designs with aggregation. Izar's answer to items 2
to 8 is shorter: there are no aggregates and no aggregators, because 256 signatures per slot fit into a block. Its
answer to item 1 is a vote of 2,408 bytes, and to item 9 the removal of sync committees. To item 10 it is a slot with
one round of votes, due at 3 s and included at 12 s.

Table 28.8 - The ten BLS dependencies of Chapter 21 and their post-quantum answers with aggregation (branch `pq`, 15
December 2026)

| # | Dependency in Chapter 21 | Post-quantum answer | Section | Status |
|---|---|---|---|---|
| 1 | Small votes (240 B) | Votes of 2,408 B; 16 subnets of 1,537; 3.7 MB per subnet; home nodes may stop relaying subnets; a smaller signature would cost security or hashing | 28.3.3, 28.4, 28.9.2 | Specified (`pq`) |
| 2 | Aggregates do not grow (493 B) | Proofs of about 252 KiB, nearly constant in size; a floor of about 115 signatures below which raw signatures are cheaper | 28.2 | Measured (leanVM) |
| 3 | Aggregation takes no time | About 1.1-1.9 s per committee on the 8- to 20-core machines of the December 2026 benchmark (8 threads), inside a fixed 2.4 s window per aggregator; the proposer's merge (1.2-1.9 s measured, 2-3 s estimated in November) now has until slot N+2 | 28.5 | Measured; not met by the lean devnets |
| 4 | Anyone can aggregate | A hardware floor (cores, memory, uplink); 4 sampled aggregators (PQ-Gasper and PQ-DC finality votes), opt-in aggregators (EIP-8292, lean), TODO (PQ-DC head votes) | 28.6 | Specified / Draft / open |
| 5 | Merging by addition | Recursive merge 16 → 1 by the proposer of slot N+2, about 358 KiB; the slowest step in devnet-5, given an extra slot by the two-slot inclusion delay | 28.3.6 | Devnet; Specified |
| 6 | Cheap verification of many signers | Still cheap per proof (about 8 ms for a leaf proof, 12 ms for a merge of two); raw votes on subnets cost about 0.03 s of CPU per slot for a node on one subnet (our estimate for leanXMSS; 0.6-1.2 s with generation-1 times) | 28.3.3 | Measured / estimated |
| 7 | The secret aggregator lottery | Gone; aggregators are public 1-2 epochs in advance, and so are targets | 28.6.2, 28.7 | Specified (`pq`) |
| 8 | Redundancy as defence | 4 instead of about 16 per committee, staggered; an aggregator skips a redundant aggregate; superset rule on gossip ("only the best" forwarding was abandoned after one day); censorship and withholding need new answers (AATC idea) | 28.5.3, 28.6.3, 28.7, 28.8.1 | Specified / Abandoned / Idea |
| 9 | Sync committees for 160 B per block | Removed in all designs (EIP-8390), with the `syncnets` field in the node's metadata and record (`GetMetaData` v4); no replacement yet | Chapter 31 | Scheduled (Izar) |
| 10 | Two 4-second network rounds | Votes due at 3 s, staggered aggregates at 7.2-9.0 s with proving between, inclusion two slots later; lean's 800 ms intervals never met; quick slots declined for Hegotá | 28.5 | Specified (`pq`) |

Two related items from the end of Chapter 21 also changed. The RANDAO reveal, which used the uniqueness of a BLS
signature, is replaced in Izar and in the `pq` branch by a Merkle commitment to per-slot secrets, revealed with a
1,320-byte branch in every block (Chapter 31, Section 31.4.2). The selection proofs of sync committees disappear with
the sync committees.

What remains open on 23 December 2026. None of it blocks Izar; all of it must be answered before a fork can bring back
the votes of all validators.

1. **Whether the PQ-Gasper pipeline fits a 12-second slot on a real network.** PQ devnets 2 to 4 (8 to 12
   December 2026) ran up to 16 committees per slot with 65,536 validators on 182 nodes. The slow home machines
   received the aggregates too late (Section 28.5.1). The vote stage was a twelfth of mainnet's. At mainnet scale the
   evidence is simulation only, for the vote stage (Chapter 36).
2. **Proof size versus proving time.** 100 KiB or 252 KiB per proof is a factor of 2.5 on the global topic and a few
   hundred milliseconds of proving (Section 28.4.1).
3. **The copy factor of large messages** on gossipsub with `IDONTWANT`, and whether coded broadcast replaces gossip
   for proofs (Chapters 33-35). The oral reports are about 7 copies on gossipsub against 1.7 with Waggle and chunking
   (Section 28.9.3). This item also matters for the large blocks of Izar.
4. **How many aggregates per committee a real network sends** under staggering and the skip rule: 1 or 4 changes the
   aggregate stage by a factor of four (Table 28.3). The devnets sent 1.2 to 2.2, but with small committees and fast
   machines.
5. **Who aggregates head votes in PQ-DC**, how finality votes of a round are collected, and how aggregators are paid.
6. **Defences for public aggregators** against denial of service, and for the network against censoring aggregators
   and withholding proposers.
7. **The validator count**, which multiplies every number of this chapter except those of PQ Orbit.

Return to the problem of Section 28.1. The naive swap failed at the aggregate stage: proofs are hundreds of times
larger than BLS aggregates and take about a second to make. PQ-Gasper repairs this with fewer and larger committees,
fewer aggregators that take turns and skip redundant aggregates, one merged proof per block, and an extra slot for the
proposer to make it. The repair works on paper for the aggregators in a data centre. It leaves the home node with a
vote stage that fills half of its uplink, and an aggregate stage between about half and more than twice its uplink.
Two levers remain. The first is fewer votes on the critical path. Izar uses it in the strongest form, with 256 votes
per slot and no aggregation, and pays with stake. PQ-DC uses it by moving most votes to a slower path. The second
lever is fewer copies per byte. It is the argument for a network stack built for large messages: ethp2p (Chapters 32
and 33), Waggle (Chapter 34) and SEACAST (Chapter 35). Chapter 36 reports what simulations found when post-quantum
votes were put on today's gossipsub.

## Summary

- Izar, the first post-quantum fork, has no aggregation stage. PQ Orbit lets 256 validators vote per slot: 0.62 MB of
  votes on one topic, and 0.58 MB of signatures copied into the next block. There are no aggregators and no proofs.
  The rest of this chapter describes the pipeline that is needed when all validators vote again.
- Replacing only the signature breaks the pipeline at the aggregate stage, not the vote stage. Votes grow about 10
  times (240 to 2,408 bytes with the 2,264-byte leanXMSS signature of December 2026). Aggregates grow about 470 times
  (555 bytes to about 261 kB) and take about a second to produce.
- leanXMSS is under audit and not final. Its size follows from a security level of 160 bits. A PQ-Gasper vote takes
  two packets on a 1,500-byte path, a PQ-DC head vote three. The signer picks any unused leaf, so a lost vote can be
  signed again at a new leaf.
- PQ-Gasper (branch `pq`) repairs this with 16 committees on 16 subnets and exactly 4 sampled aggregators per
  committee: at most 64 proofs per slot instead of about 1,024 aggregates. The aggregators are staggered; each has its
  own cut-off (4.8-6.6 s) and 2.4 s to prove before its broadcast (7.2-9.0 s). One merged proof of about 358 KiB per
  block is made by the proposer two slots later (`MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`).
- PQ-Gasper uses today's superset rule on gossip, and an aggregator skips a broadcast that a single received aggregate
  already covers. A stricter rule, "only the best", was abandoned after a day, because a dominant aggregate could keep
  other votes off the chain.
- For the whole network a PQ-Gasper slot moves about 268-674 GB instead of 26 GB. A node carries one subnet and
  uploads four copies: 14.8 MB of votes and 16.7-66.7 MB of aggregates per slot, depending on whether one or all four
  aggregates of each committee are sent.
- The home node on a 20 Mbit/s uplink cannot relay a PQ-Gasper slot on today's gossipsub: about 22-55 Mbit/s on
  average, 59 Mbit/s for votes in the two seconds before the deadline. The votes alone take half of the uplink. A
  simulation of one subnet confirms the vote half of this (Chapter 36). Fewer copies and fewer votes per slot are the
  strong levers.
- The working group's estimate of 6.25 MiB of proofs per slot assumes 100 KiB proofs. With the 252 KiB measured in
  December 2026 the figure is 15.75 MiB.
- In December 2026 an 8-core desktop proves one committee in about 1.2 s, half of the fixed 2.4 s that each aggregator
  has. On a home line, uploading the proof takes about 0.8 s, the same order. A faster prover buys margin, not an
  earlier broadcast. The lean devnets never met their 800 ms aggregation interval (3-4 s at the 95th percentile).
- Aggregators are no longer secret: PQ-Gasper samples them by balance one to two epochs ahead, EIP-8292 lets nodes opt
  in. PQ-DC samples its finality aggregators the same way and leaves those of head votes open. Public aggregators are
  denial-of-service targets, and no draft pays them.
- Failures need explicit answers now: four aggregators tolerate ordinary outages but lose about 18 % of slots to at
  least one silent committee when a third of the validators are offline; censoring aggregators and withholding
  proposers motivate ideas such as an aggregation timeliness committee.
- Gossip must change. Redundant aggregates are stopped at the sender. Type-specific size bounds reach 1-2.5 MiB,
  validity windows may get shorter, and datagram transport would need sub-MTU votes.

## Check yourself

1. Compute the upload of a node that carries **one** PQ-Gasper subnet and uploads **three** copies of each message,
   including aggregates and the block. Does it fit a 20 Mbit/s uplink on average?
2. Explain in two sentences why the naive swap of Section 28.1 fails at the aggregate stage rather than at the vote
   stage.
3. Under the rules of the `pq` branch, when does a node receive only one of the four aggregates of a committee, and
   when all four? Under the abandoned "only the best" rule, why did a node forward 2.08 of them on average, and why
   was the rule dropped?
4. The merged block proof is about 358 KiB. Above how many 2,264-byte signatures is a proof smaller than the raw
   signatures? PQ Orbit has 256 votes per slot. What would a proof save there, and what would it cost?
5. An aggregator runs the June 2026 prover on 4 physical cores (5.63 s per 1,000 signatures). Can it meet the
   PQ-Gasper deadline for one committee?
6. If each aggregator is offline with probability 0.2, independently, how many PQ-Gasper committees per epoch lose
   their aggregate? What does the independence assumption hide?
7. Why does `IDONTWANT` help a 261 kB proof much more than a 2,408-byte vote?
8. In the lean specification any node may publish an aggregate; in PQ-Gasper only the four chosen aggregators may.
   Give one advantage of each rule.
9. Why can today's PQ-Gasper vote not travel as a single QUIC datagram, and what would have to change?
10. Which stages of Figure 28.1 does Izar not have, and why can it leave them out? What does it pay for this?

### Answers

1. Votes: 1,537 × 2,408 B × 3 ≈ 11.10 MB. Aggregates: between 16 × 1 × 260,663 B × 3 ≈ 12.51 MB (one per
   committee) and 16 × 4 × 260,663 B × 3 ≈ 50.05 MB (all four). Block: 371,824 B × 3 ≈ 1.12 MB. Total about 24.7 to
   62.3 MB per slot, × 8 / 12 s ≈ 16.5 to 41.5 Mbit/s. It fits only if every committee sends one aggregate, and then
   only on average, before any burst.
2. A BLS aggregate is constant and free to make, so Chapter 21 could afford 16 aggregators per committee and 1,024
   aggregates per slot. A proof is about 250 KiB and takes about a second, so 1,024 of them would be about 250 MiB per
   slot for every node, and the proposer would have to merge them recursively.
3. One, when every vote reached aggregator 0 before its cut-off at 4.8 s: aggregators 1 to 3 then hold the same
   attesters, have received aggregator 0's aggregate before their own broadcast times, and stay silent. Four, when
   each later aggregator holds at least one vote that the earlier aggregates lack: none of them is covered, so each
   is broadcast and spreads under the superset rule. Under the old rule a node forwarded an aggregate only when it
   beat every earlier one. The expected number of such records in a random order of four distinct values is
   1 + 1/2 + 1/3 + 1/4 ≈ 2.08; in the worst case, increasing order, it is all four. It was dropped because an
   aggregate with most of the stake stopped the others, so votes that only the others held could not reach the
   chain.
4. 358 KiB = 366,592 bytes; 366,592 / 2,264 ≈ 162 signatures. The 256 votes of PQ Orbit are about 1.6 times the
   crossover: raw signatures cost 256 × 2,264 = 579,584 bytes, a proof at most 358 KiB (367 kB). It would save about
   0.2 MB per block. The cost is a proving step between the votes and the block, and a fork that depends on the proof
   system. Izar therefore lists the signatures.
5. 1,000 / 5.63 ≈ 178 signatures per second; 1,537 / 178 ≈ 8.7 s. No: each aggregator has 2.4 s between its
   cut-off and its broadcast, and even the whole span from the attestation deadline to the broadcast of position 0
   is only 7.2 - 3 = 4.2 s.
6. 0.2⁴ = 0.0016 per committee; × 512 committees per epoch ≈ 0.8 committees per epoch. Independence hides that the
   aggregators are public in advance, so an attacker can make all four fail together.
7. A 2.4 kB vote is sent faster than an `IDONTWANT` can arrive, so the duplicate is already on its way. A 261 kB proof
   takes about 104 ms per peer on a 20 Mbit/s uplink, long enough for an `IDONTWANT` to cancel a duplicate.
8. Lean: if the configured aggregator is offline, any capable node can step in. PQ-Gasper: the network knows who may
   publish, so it can reject aggregates from anyone else without verifying a proof, and the topic is bounded at 64
   aggregates per slot.
9. It is 2,408 bytes, above the 1,500-byte Ethernet MTU and the 1,280-byte IPv6 minimum, and a datagram cannot be
   fragmented. By Kiraly's budget, a signature of at most 1,071 bytes (1,102 on QUIC alone) leaves room for the data,
   framing, headers and a margin under a 1,500-byte MTU. At its 160-bit security level leanXMSS cannot get there without
   very long hash chains, so either the vote is split over two datagrams or the signature scheme changes.
10. It has no aggregate stage, no global topic for aggregates and no merge. With 256 votes per slot, the proposer can
    copy all signatures into the next block (0.58 MB). It pays with stake: only the 7,168 validators of the core count
    for finality (Chapter 31, Section 31.6.6).

## Terms introduced

- **Aggregate stage** - the part of an attestation pipeline in which aggregates travel on a global topic to every
  node and to the proposer that includes them.
- **Aggregation cut-off** - in PQ-Gasper, the moment at which an aggregator stops collecting votes: 40 % of the slot
  plus 5 % per position in its aggregation committee (4.8 to 6.6 s in a 12-second slot).
- **Aggregator attribution** - a proposal to tag every intermediate and final proof with the identifiers of its
  producers, so that all contributors can be rewarded.
- **Attestation aggregation timeliness committee (AATC)** - an idea from the Cambridge workshop: a committee that
  attests that the global proof was published in time, so that a proposer who omits it can be punished.
- **Copy factor** - the number of copies of each message that a node uploads (and receives) in gossip; about 4 in the
  arithmetic of this book (the low end of Table 19.3; up to 7-8).
- **Crossover** - the number of signatures above which a proof is smaller than the raw signatures it replaces. It is
  about 115 for a 252 KiB proof and 2,264-byte signatures, and about 162 for a merged proof of 358 KiB.
- **DATAGRAM (QUIC)** - an unreliable, unordered, congestion-controlled QUIC message that must fit in one packet.
- **Grid topology** - an overlay in which every node is connected to all nodes in its row and column, so that any two
  nodes are at most two hops apart.
- **MTU budget** - the largest signature that still lets a vote, with all its headers and framing, travel in a given
  number of packets. Kiraly's note of 7 December 2026 computes it per vote type, transport and path.
- **"Only the best" forwarding** - an abandoned PQ-Gasper gossip rule (branch `pq`, 17-18 November 2026). During its
  slot, a node forwarded an aggregate only if it had more attesting balance than the best one seen for that committee
  and vote data.
- **Private and public aggregation** - two aggregation flows proposed at Cambridge: one strong prover covering all
  subnets, or a tree of aggregation subnets joined by volunteers who advertise capacity in their node records.
- **`PTC_SIZE_PQ`** - the size of the payload timeliness committee in branch `pq`: 32 members, against 512 in Gloas.
  Izar has the same size (`PTC_SIZE_IZAR`).
- **Re-aggregation** - merging several proofs into one by recursion; done by the proposer for the block proof.
- **Redundant aggregate** - in PQ-Gasper, an aggregate whose attesters are all contained in one aggregate with the same
  data and committee that the aggregator has already received; the aggregator does not broadcast it.
- **Staggered aggregators** - aggregators of one committee that stop collecting and broadcast one after another, at
  fixed times 0.6 s apart, so that later ones can include late votes.
- **Super-aggregator** - in EIP-8292, a node with at least `SUBNET_COMMITTEES * 32 ETH` of stake that is expected to
  aggregate all subnets.
- **Superset rule** - the gossip rule by which a node ignores an aggregate only if one already seen for the same
  vote data and committee contains all of its attesters; today's rule, and the rule of the `pq` branch.
- **Type-specific size bound** - a per-message-type limit on the encoded size, checked before decoding and
  validation. It follows from the maximum lengths of the lists in the SSZ type (`LIMIT` in the specification).

## Sources and further reading

- PQ Orbit, the pipeline of Izar: <https://github.com/ethereum/consensus-specs/tree/master/specs/izar> -
  `p2p-interface.md` (one attestation topic) and `validator.md` (how a proposer packs votes). Chapter 31 lists the
  other sources.
- PQ-Gasper specification (branch `pq`): <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> -
  read `p2p-interface.md` (the superset rule, subnet validation), `validator.md` (staggered aggregators,
  `should_broadcast_aggregate`) and `beacon-chain.md` (aggregation committee, `MIN_ATTESTATION_INCLUSION_DELAY_PQ`).
  State described: commit `4aa9b2e` of 15 December 2026. The commit messages of `2c5edd4` and `ee867e9` (17 November;
  the abandoned balance rule), `98814e4` and `ec4e216` (18 November) and `4595f0f` (19 November) give the reasons
  quoted in this chapter.
- Kamil Salakhiev, "Devnets 2-4 networking report" (December 2026): <https://notes.ethereum.org/@kamilsa/rJc7jEKxQg> -
  the first measurements of aggregates with 16 committees per slot. Chapter 36 reports them in full.
- PQ-DC specification, EIP-8453 on branch `pq`:
  <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453> - read the TODOs at the top of
  `beacon-chain.md`, the ticket lottery and `HeadVoteMessage`. The 17 November version (branch `pq-dc`):
  <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq>, copy in
  `sources/raw/consensus-evolution/spec-pq-dc/`.
- EIP-8292, "Post-Quantum Attestation Aggregators" (Draft, 7 June 2026), discussion:
  <https://ethereum-magicians.org/t/eip-8292-pq-attestation-aggregators/28778> - the aggregator role, levels of
  aggregation, targets, hardware envelopes, open questions. Copy in
  `sources/raw/pq-signatures-aggregation/eip-8292.md`.
- leanSpec: <https://github.com/leanEthereum/leanSpec> - `timeline.py` for the five intervals, the aggregation
  containers and the gossip topics.
- leanXMSS: <https://github.com/ethereum/lean-xmss-specs> (commit `d0c79c5`, 22 December 2026) - the signature of the votes:
  specification, costs and the notice that it is under audit.
- leanVM: <https://github.com/leanEthereum/leanVM> - README (22 December 2026) and `doc/site/benchmarks.json` (commit
  `f8e8dad18`, 15 December 2026) for the proof sizes and proving times of this chapter. leanBench:
  <https://github.com/leanEthereum/leanBench> for the June 2026 measurements.
- Csaba Kiraly, "MTU budget" (7 December 2026): <https://notes.ethereum.org/@cskiraly/pq-vote-mtu> - the largest
  signature for one and two packets, per vote type and transport. Copy in `sources/raw/update-2026-12/networking/`.
- Kamil Salakhiev, "Crossing the MTU Is Not the Goal": <https://notes.ethereum.org/@kamilsa/r1dqD6wqMg> - the 1,400-
  and 1,500-byte simulations and the datagram results. Copy in `sources/raw/update-2026-12/networking/`.
- PQ-CL Breakout #7 (4 December 2026): chat, summary and machine-made transcript in the `ethereum/pm` repository,
  `.github/ACDbot/artifacts/pqcl/2026-12-04_007/` - the one-tree signature, the MTU debate and the devnet plan.
- Post-quantum consensus-layer calls, agenda and notes: <https://github.com/ethereum/pm/issues/2310> - the working
  parameters of PQ-Gasper and the 6.25 MiB estimate; call notes in `sources/raw/lean-consensus/pqcl_001_notes.json`.
  Transcripts of breakout calls #2 to #4 (18, 20 and 24 November 2026) are in the forkcast artifacts
  `pqcl/2026-11-18_002` to `pqcl/2026-11-24_004` - the objections to the balance rule, the stagger, PQ devnet-0.
- The dc-networking repository: <https://github.com/ethereum/dc-networking> - the Shadow study of one PQ-Gasper
  subnet, the "avenues" post and the aggregator-selection analysis (Chapter 36 reports the study).
- Kamil Salakhiev, "PQ Networking", Cambridge workshop, October 2026: <https://hackmd.io/@kamilsa/HyhQcqnszl> -
  datagram versus stream simulations, aggregation options, the AATC question. Workshop page:
  <https://consensus.ethereum.foundation/cambridge/>.
- Kamil Salakhiev, BEAMSIM report: <https://hackmd.io/@kamilsa/ry3sOVBLex> - grid versus gossipsub for signature
  aggregation, subnet sizes, the effect of `IDONTWANT`.
- Potuz, "My Thoughts on the PQ Roadmap" (9 November 2026): <https://www.potuz.net/posts/pq/> - load and timing
  estimates for PQ-Gasper.
- Arian Araghi, folding versus full-verifier recursion in leanVM (November 2026): <https://ethresear.ch/t/26227> - the
  cost model for leaf proofs and merges, and the step in proving time that tree shape can avoid.
- PQ public key registry (June 2026): <https://ethresear.ch/t/25040> - with the reply on sub-MTU signatures.
- EIP-8334, "Bundled Attestation Propagation": the text under review is the head of
  <https://github.com/ethereum/EIPs/pull/11905> (commit `f7f0cfb`, 29 October 2026, the Waggle version; copy in
  `sources/raw/waggle/eip-8334-waggle-f7f0cfb.md`); discussion: <https://ethereum-magicians.org/t/29008>. It was
  declined for Hegotá at ACDC #193 (forkcast artifacts `acdc/2026-12-10_193`).
- `experiments/attestation-bandwidth/` - the calculator behind Tables 28.2, 28.3 and 28.7; its README lists every
  input and its source.


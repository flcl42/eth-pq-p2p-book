# Chapter 28. The attestation pipeline, redesigned

> **In one paragraph.** Chapter 21 followed 24,600 votes per slot from the validators to the next block: subnets,
> aggregators, a global topic, one small attestation in the block. Every stage of that pipeline relied on BLS
> signatures being small, cheap to add and unique. This chapter rebuilds the same pipeline with post-quantum objects:
> votes of about 2.5 kB, proofs of about 200-300 KiB that take a second or more to compute. We redo the arithmetic
> stage by stage, for the whole network, for one subnet and for the home node, and place each stage on the time line
> of the slot. Then we ask who can aggregate, what happens when aggregators fail, which gossip rules must change and
> which ideas reduce the load. Chapter 31 uses these numbers to compare consensus protocols; here the protocol is
> given, and the network is the question.

**You need:** Chapter 19 (Gossipsub I), Chapter 21 (Attestations on the wire), Chapter 26 (Hash-based signatures),
Chapter 27 (Aggregation without BLS), Chapter 29 (Lean consensus). **You will meet again:** Chapter 30 (Lean
networking), Chapter 31 (Roads to post-quantum finality), Chapter 33 (ethp2p II: erasure-coded broadcast), Chapter 37
(Migration), Chapter 39 (Open problems).

## 28.1 The problem: the same pipeline, objects a hundred times larger

Chapter 21 ended with a list of ten places where today's attestation pipeline depends on BLS. Read it again as a
work order. Votes are small (item 1). An aggregate does not grow with the number of votes (2). Aggregation costs no
time (3) and no special hardware (4). The proposer merges aggregates by adding them (5). Every node can verify
thousands of votes with one pairing check (6). Aggregators select themselves secretly (7). Redundant aggregators are
cheap (8). Sync committees cost one 160-byte `SyncAggregate` per block (9). And two network rounds of about 4 seconds fit into a slot
because nothing between them takes time (10).

This chapter answers each item. Section 28.10 collects the answers in one table.

The first idea that comes to mind is to keep everything and change only the signature. Call it the naive swap. Take
Chapter 21's design, put a 2,404-byte hash-based signature where the 96-byte BLS signature was, and see what
happens at each stage.

> **Example.** *The naive swap, stage by stage.* Today a `SingleAttestation` is 240 bytes. With a 2,404-byte
> signature it becomes 240 - 96 + 2,404 = 2,548 bytes. With 64 subnets of 384 votes, one subnet carries
> 384 × 2,548 = 978,432 bytes, about 1 MB per slot instead of 92 kB. That is heavy but not absurd. The next stage is
> absurd. Each of about 16 aggregators per committee would have to turn 384 signatures into a proof. With the
> November 2026 prover on an 8-core desktop (about 1,249 signatures per second, Chapter 27), that takes about 0.3 s;
> with the June 2026 prover on the same class of machine (about 307 per second), about 1.25 s. And the result is
> no longer a 555-byte message: it is a proof of about 200 KiB. 1,024 such proofs per slot on the global topic are
> about 1,024 × 200 KiB = 200 MiB, which every node would have to receive, four times over. Then the proposer would
> have to merge 64 of them with recursion instead of adding 64 points.

So the naive swap breaks at the second stage, not the first. This is the main lesson of the chapter, and it is not
obvious at first sight. The cost of post-quantum attestations is not only that votes are 10 times larger. It is that
**aggregates become 400 times larger and take seconds to make**, so that everything designed around cheap, redundant
aggregates must be redesigned. The rest of the chapter shows how the drafts of November 2026 do this, and what it
costs.

Two tracks of work matter here, and we keep them apart throughout (Chapter 25 explains why there are two):

- **The lean track** (Chapters 29 and 30): a new chain specified in leanSpec, with 4-second slots of five 800 ms
  intervals and a vote from every validator in every slot. Its devnets pq-devnet-0 to pq-devnet-5 ran the pipeline for
  real from October 2025 (interop calls until July 2026; a shared devnet still in September 2026), with tens of
  validators. Its numbers are *measurements on small networks*.
- **The beacon-chain track** (Chapter 31): two specification branches of November 2026, PQ-Gasper (branch `pq`) and
  PQ-DC (branch `pq-dc`), for today's validator set on 12-second slots. Its numbers are *arithmetic from constants*,
  because no network has run them yet.

We use one more tool throughout: a small calculator, `experiments/attestation-bandwidth/`, which multiplies the
constants of each design and reproduces the numbers of Chapters 21 and 31. Every table of load in this chapter comes
from its output.

## 28.2 The new objects and their sizes

### 28.2.1 Three kinds of object

Every attestation pipeline moves three kinds of object: the single **vote**, signed by one validator; the
**aggregate**, which stands for the votes of a group; and the **block-level attestation**, the form in which the
votes are kept on chain. Table 28.1 gives their sizes in each design. Where a size is our own SSZ count, the caption
says so.

Table 28.1 - The objects of the pipeline and their sizes (November 2026)

| Object | BLS today (Fulu) | PQ-Gasper (`pq`) | Lean (`lstar`, devnets) | PQ-DC (`pq-dc`) |
|---|---|---|---|---|
| Signature | 96 B | 2,404 B (`XMSS_SIGNATURE_SIZE`) | 2,536 B (generation 1) | 2,404 B |
| Single vote, SSZ | 240 B `SingleAttestation` | 2,548 B `SingleAttestation` | 2,672 B `SignedAttestation` | 2,453 B `HeadVoteMessage`; 2,509 B finality `SingleAttestation` (our count) |
| Aggregate on gossip | 493 B (555 B framed) | about 217 kB (our count: 209 KiB proof + 2,404 B aggregator signature + wrapper and bitfield); limit 1,055,231 B | about 190-236 kB (185-230 KiB proof + data + bitfield); proof limit 512 KiB | not specified (TODO) |
| Aggregates per slot | about 1,024 (16 per committee, 64 committees) | exactly 64 (4 per committee, 16 committees) | 1 per subnet per vote data (opt-in aggregators) | not specified |
| In the block | one 3,310 B attestation for the slot | 16 attestations (bitfields, no signatures) + one proof, at least 303 KiB; limit 1 MiB | one `MultiMessageAggregate` proof, at most 512 KiB, at most 8 vote data | votes and head votes + one proof (TODO) |

Three remarks on the table.

First, **the signature size depends on the instance.** The consensus-specification branches use leanXMSS with
2,404-byte signatures and 32-byte keys. The lean specification and its devnets still use the generation-1 leanSig
instance with 2,536-byte signatures and 52-byte keys. EIP-8292 quotes "about 1.17 KiB" for the instance used by the
leanVM aggregation engine, without explaining it. A smaller "sub-MTU" variant of about 1 KB is held back until its
security proof is done. For network design the difference between 1.2 kB and 2.5 kB is a factor of two in every
vote-stage number of this chapter. We use 2,404 bytes, the value of the beacon-chain drafts.

Second, **the proof size depends on the prover version and its settings.** The November 2026 leanVM produces
209.4 KiB for 1,400 signatures and 303 KiB after merging 16 such proofs (Chapter 27, Tables 27.5 and 27.6). The June
2026 generation-1 prover produced 188-231 KiB for 125 to 1,000 signatures. A lower code rate trades size for time:
a leanVM developer said that 128 KiB is possible "if you are fine waiting a bit (300ms) more". The first call of the
post-quantum consensus-layer working group (17 November 2026) assumed **100 KiB per proof**. Keep that assumption
in mind: Section 28.4 shows that it halves the load of the aggregate stage.

Third, **the aggregate no longer has a fixed size, but it has a fixed floor.** A BLS aggregate of 384 votes is
493 bytes; an aggregate of 1 vote is 493 bytes minus some bitfield. A proof is about 185 KiB even for 125
signatures. Divide a 209 KiB proof (214,016 bytes) by a 2,404-byte signature: 214,016 / 2,404 ≈ 89. **Below about
90 signatures, sending the signatures themselves costs fewer bytes than a proof**, and no proving time at all. This
crossover decides several questions below: whether head votes should be proven, how small a committee may be, and
why a lean devnet with 8 votes per subnet spent most of its bandwidth on proofs.

### 28.2.2 The PQ-Gasper aggregate on the wire

The aggregate message of PQ-Gasper keeps the container names of Chapter 21 but changes their contents:

```python
# specs/_features/pq/validator.md, beacon-chain.md (branch pq)
class SignedAggregateAndProof(Container):
    message: AggregateAndProof
    signature: XMSSSignature       # 2,404 B, aggregator, leaf offset 1

class AggregateAndProof(Container):
    aggregator_index: ValidatorIndex
    aggregate: Attestation         # bits, data, committee_bits; no sig.
    proof: AttestationProof        # STARK over the committee's signatures
```

The selection proof is gone, because aggregators no longer select themselves (Section 28.6). The aggregate signature
is gone, because the proof replaces it. Our field-by-field count for a committee of 1,537 members:

```text
SignedAggregateAndProof: offset 4 + XMSS signature 2,404           2,408 B
  AggregateAndProof: aggregator_index 8 + two offsets 8                 16 B
    Attestation: offset 4 + data 128 + committee_bits (16 bits) 2      134 B
  aggregation_bits: 1,537 bits + 1 end bit = 1,538 bits                193 B
  proof (AttestationProof is a ByteList, so no extra offset):
    209 KiB (leanVM, 1,400 signatures, November 2026)              214,016 B
                                                                   ---------
SSZ total                                                          216,767 B
```

The calculator of Section 28.4 uses 216,771 bytes, because it counts one extra 4-byte offset for the proof. The
difference is 0.002 %, so we keep the calculator's value in the tables. The proof is 98.7 % of the message. The signature of the aggregator, which was 96 bytes with BLS, is now larger
than the whole BLS aggregate was. The specification caps this message at `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ =
1055231` bytes, about 1 MiB, so a proof up to about four times the measured size still fits.

> **Design decision: what goes on chain - bitfield plus one proof, or signatures**
>
> - **The question.** In which form are a slot's votes kept in the block? Decided for the lean devnets in devnet-5
>   (spring 2026) and for the beacon-chain drafts in November 2026; open for PQ-DC head votes.
> - **The options.** (a) Raw signatures in the block (lean devnet-1). (b) One proof per committee or per vote data,
>   side by side (devnet-3, devnet-4). (c) A bitfield per attestation plus one merged proof for the whole block
>   (devnet-5, PQ-Gasper, PQ-DC). (d) For PQ-DC head votes: a list of voters plus the signatures, unproven.
> - **The choice and the reason.** (c) wherever many signatures are involved. One merged proof keeps the block small
>   and gives every node exactly one proof to verify; the bitfields stay outside the proof because consensus needs
>   exact participation for rewards and fork choice, and the keys are already in the state (Chapter 27). For PQ-DC
>   head votes the branch says: "*TODO*: Specify how the signatures of head votes are proven. For now, the block's
>   `proof` covers them together with the attestations."
> - **If we had chosen differently.** With (a), a PQ-Gasper block would carry 24,587 × 2,404 bytes ≈ 59 MB of
>   signatures, which is impossible. With (b), 16 proofs of 209 KiB are 3.3 MiB per block instead of about 303 KiB.
>   For PQ-DC head votes the choice is closer, because 1,024 is only about 11 times the crossover of Section 28.2.1:
>   listing 1,024 signatures costs 1,024 × 2,404 = 2,461,696 bytes, about 2.5 MB per block, but no proving time; a
>   proof costs about 210 KiB but a proving step between the head-vote deadline and the next block. (d) is what
>   "solvable with existing schemes today" means in Zanolini's argument (Chapter 31). Its cost is the block size.
> - **Status.** (c): devnet (pq-devnet-5) and specified in both beacon-chain branches. Head votes in PQ-DC: open.

## 28.3 The stages, one by one

### 28.3.1 The shape of the pipeline

The post-quantum pipeline has the same skeleton as Chapter 21's, with one stage added: votes are signed, gossiped on
subnets, aggregated, *re-aggregated*, and included. Figure 28.1 shows it for PQ-Gasper, with the sizes of one slot.

```text
Figure 28.1 - The PQ-Gasper attestation pipeline in one slot
              (786,795 validators; leanVM sizes of November 2026)

 SIGN          24,587 validators, one 2,548 B SingleAttestation each
   |           (leaf = 32,768 + epoch)
   v
 GOSSIP        16 subnets  beacon_attestation_{subnet_id}
 (subnets)     1,537 votes = 3.9 MB per subnet; due at 3 s
   |
   v
 AGGREGATE     4 aggregators per committee (64 per slot), each proves
 (leaf proof)  1,537 signatures -> one 209 KiB proof
   |
   v
 GOSSIP        global topic beacon_aggregate_and_proof
 (global)      64 messages of about 217 kB = 13.9 MB made per slot;
   |           "only the best" forwarding; due at 6 s
   v
 RE-AGGREGATE  proposer of slot N+1: MergeProofs, 16 -> 1
 (merge)       one proof of about 303 KiB
   |
   v
 INCLUDE       block N+1: 16 Attestations (bitfields) + one proof
```

Each stage now has a cost in compute as well as in bytes. With BLS only the network stages mattered. Now two stages,
aggregate and re-aggregate, sit on the critical path with seconds of compute each, and the time they use is taken
from the network stages around them. We walk through the stages in order.

### 28.3.2 Stage 1: sign

A validator signs `hash_tree_root` of its `AttestationData` with its hash-based key. Signing is cheap: 4.3 ms for a
generation-1 signature on an Apple M1 Max, 7.5-9.1 ms on a small cloud machine (leanBench, June 2026); the devnet-1
retrospective reported 5-25 ms. The network cost of stage 1 is not the signing but the **state** of the key
(Chapter 26). PQ-Gasper gives every epoch its own leaf, so a validator that attests twice in one epoch would reuse a
one-time key. Chapter 31 explains how the leaf map makes this rule identical to the slashing rule. For the network
the consequence is simple: a node must never re-sign a vote, even after a restart, so a vote that is lost on the
network cannot be signed again with a different message.

### 28.3.3 Stage 2: gossip on subnets

The validator publishes its `SingleAttestation` on one of 16 subnets. With one committee per subnet, each subnet
carries 24,587 / 16 ≈ 1,537 votes per slot, 1,537 × 2,548 ≈ 3.9 MB. The subnet validation of the `pq` branch is
that of Chapter 21 with one change that matters for CPU: `[REJECT] The attestation signature is valid` now calls
`xmss.Verify`. A node on the two subnets of its backbone verifies 2 × 1,537 = 3,074 hash-based signatures per slot.
At the generation-1 verification times of leanBench (0.4 ms on an M1 Max, 0.8 ms on a small cloud machine) that is
1.2 to 2.5 seconds of one core per slot. A generation-2 verification costs 186 Keccak permutations; the sources give
no time for it. Verification is parallel, so this is a load, not a wall, but it is new: with BLS, Chapter 21 counted
768 verifications of about a millisecond on the same two subnets.

Who is on a subnet? The backbone rule of Chapter 21 survives with one change: `compute_subscribed_subnet` now
returns a subnet modulo `ATTESTATION_SUBNET_COUNT_PQ = 16`. With 8,115 nodes and two subnets each, about
8,115 × 2 / 16 ≈ 1,014 nodes carry each subnet, four times more than today's 254. A subnet is therefore harder to
eclipse than today's, but each of its members carries four times more votes.

### 28.3.4 Stage 3: aggregate

Four aggregators per committee collect the votes of their subnet and prove them into one leaf proof. Section 28.5
does the timing, Section 28.6 asks who they are. One point about the proof itself matters here: a proof can cover
**any** subset of the committee, and two proofs with overlapping signers can still be merged (Chapter 27). So an
aggregator does not need all 1,537 votes; it needs enough of them before its deadline, and every vote that arrives
later is lost for this slot unless someone else includes it.

The lean devnets showed how much "enough" matters. In pq-devnet-3 (March 2026), aggregates contained a median of 2
signatures where about 13 were expected. The call notes do not give the cause; the likely one is that aggregators
fired at their interval boundary before the votes had arrived. A planning note had proposed a rule to "aggregate if >X% of committee signatures collected" in interval 2,
with whatever is available in interval 3 as a fallback; the 90 % variant was struck from the final pull request.
In pq-devnet-5 one client started aggregating "early at two-thirds attestation threshold". The specification fixes a
time, the clients learned to fix a threshold, and the right rule is a mix of both.

### 28.3.5 Stage 4: gossip on the global topic

The 64 aggregates travel on `beacon_aggregate_and_proof`, which every node reads, as today. This is the stage where
BLS-era habits cost most. Today's topic carries about 1,024 aggregates per slot that repeat each other, because
redundancy was cheap (Chapter 21, Section 21.8.2). With messages of about 217 kB, PQ-Gasper adds a forwarding rule
that Section 28.8 examines: during the slot, a node forwards an aggregate only if it has more attesting balance than
the best one it has seen for that committee and vote data. If the four aggregates of a committee arrive in random
order, a node forwards on average 1 + 1/2 + 1/3 + 1/4 ≈ 2.08 of them (the expected number of new maxima in a random
sequence of four), not 4.

### 28.3.6 Stage 5: re-aggregate and include

The proposer of slot N+1 takes the best aggregate of each committee and merges them with `stark.MergeProofs` into
the block's single proof. The leanVM website measures a 16-to-1 merge at 0.37 s on a 32-core server and 1.33 s on an
8-core desktop (November 2026). The working-group call of 17 November 2026 recorded about 1.3 s on an 8-thread AVX2
machine "in isolation" and estimated 2-3 seconds "under real-world conditions with other node workloads". Potuz noted
in the same call that the proposer must also include votes from earlier slots, so the real merge is larger than the
committee count.

In the lean devnets this was the stage that broke last. The call notes of pq-devnet-5 put the block-level proof at
2.5-2.8 s on 8-core machines and named "recursive proof aggregation during block proposal" as the "root cause of
finality lag". Re-aggregation is the stage with the least slack, because nobody can start it before the aggregates
have arrived, and the block cannot leave before it ends.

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
>   per committee and 209 KiB proofs.
>
>   | Subnets | Votes per subnet | Bytes per subnet per slot | Proofs per slot | Proof bytes made per slot | Leaf proving, 8-core desktop |
>   |---:|---:|---:|---:|---:|---:|
>   | 64 | 384 | 0.98 MB | 256 | 52 MiB | 0.31 s |
>   | 16 | 1,537 | 3.9 MB | 64 | 13 MiB | 1.23 s |
>   | 4 | 6,147 | 15.7 MB | 16 | 3.3 MiB | 4.9 s |
>
>   With 64 subnets the votes are as light per subnet as the naive swap of Section 28.1, but the global topic would
>   carry four times more proofs and the proposer would merge 64 children instead of 16. With 4 subnets a single
>   subnet would carry more than 10 Mbit/s of votes for a node that relays it, and proving would no longer fit
>   between the 3-second and 6-second deadlines on a desktop. The honest case for more subnets: per-subnet traffic
>   is what decides whether home nodes can relay votes at all, and 3.9 MB per subnet is already at the edge
>   (Section 28.4).
> - **Status.** 16: specified in the `pq` and `pq-dc` branches (November 2026). Lean: 1 in the specification, 8 in
>   pq-devnet-4, which "fail[ed] with >2 subnets".

## 28.4 Bandwidth: the network, the subnet, the home node

### 28.4.1 The whole slot for the whole network

Table 28.2 is the calculator's output for today's pipeline and for PQ-Gasper, stage by stage. Read "node" as a node
that carries two backbone subnets and reads the global topic, and that uploads about four copies of every message it
carries (the working value of Chapters 19 and 31: the low end of Table 19.3; up to 7-8 in the corrected model).

Table 28.2 - One slot of attestation traffic, BLS today and PQ-Gasper (`experiments/attestation-bandwidth`, 786,795
validators, 8,115 nodes, 4 copies)

| Stage | Design | Messages | Bytes each | Network, unique | Per subnet | One node, uploaded | Average | Burst | Moved, whole network |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| votes | BLS | 24,587 | 297 | 7.3 MB | 0.11 MB | 0.91 MB | 0.6 Mbit/s | 1.8 Mbit/s in 4 s | 7.4 GB |
| votes | PQ-Gasper | 24,587 | 2,548 | 62.7 MB | 3.9 MB | 31.3 MB | 20.9 Mbit/s | 125 Mbit/s in 2 s | 254 GB |
| aggregates | BLS | 1,024 | 555 | 0.57 MB | - | 2.27 MB | 1.5 Mbit/s | 4.5 Mbit/s in 4 s | 18.4 GB |
| aggregates | PQ-Gasper | 64 (2.08 per committee forwarded) | 216,771 | 13.9 MB | - | 28.9 MB | 19.3 Mbit/s | 77 Mbit/s in 3 s | 235 GB |
| block | BLS | 1 | 3,310 | 3.3 kB | - | 13 kB | - | - | 0.1 GB |
| block | PQ-Gasper | 1 | 315,504 | 0.32 MB | - | 1.3 MB | 0.8 Mbit/s | - | 10 GB |

The BLS rows reproduce Chapter 21 (Tables 21.3 and 21.4). The PQ-Gasper vote row reproduces Chapter 31: one subnet
alone is 15.7 MB uploaded per slot, 10.4 Mbit/s on average and 63 Mbit/s if it must leave in 2 seconds. Table 28.2
shows 31.3 MB because a beacon node carries *two* backbone subnets, not one. Four observations follow.

1. **The whole network moves about 19 times more bytes per slot**: about 499 GB instead of 26 GB.
2. **The two gossip stages swap their weight.** Today the global aggregate stage moves 2.5 times more bytes than the
   subnet stage. In PQ-Gasper they are about equal, even with the "only the best" rule. Without the rule, a node
   would forward all 4 aggregates per committee: 16 × 4 × 216,771 bytes × 4 copies ≈ 55.5 MB per slot.
3. **The proof-size assumption is worth half a stage.** With the 100 KiB proofs of the working-group call, the
   aggregate stage drops from 28.9 MB to 14.0 MB per node (calculator, `--proof-kib 100`), and the 64 proofs made
   per slot are exactly 64 × 100 KiB = 6.25 MiB, the call's figure. With the 209 KiB measured in November they are
   13.1 MiB. The call's "main open blocker" is therefore about twice as large as it was stated, unless the prover runs
   at a lower code rate and pays for smaller proofs with proving time.
4. **Message counts fall while bytes rise.** About 25,600 messages per slot become about 24,650. The cost per
   message (validation, seen-cache entries, `IHAVE` announcements) that Chapter 21 found so expensive for small
   messages now matters less than the cost per byte.

> **Try it.** `experiments/attestation-bandwidth/attestation_bandwidth.py` prints these tables. Its self-test checks
> the output against Chapters 21 and 31.
>
> ```text
> python attestation_bandwidth.py --selftest
> python attestation_bandwidth.py --design pq-gasper --proof-kib 100
> ```
>
> The second command prints, as its last line (and 14.02 MB per node in the aggregate row):
>
> ```text
> aggregates forwarded per subnet: 2.08;
> proof bytes produced per slot: 6.25 MiB
> ```
>
> (The real output prints these two parts on one line.)
>
> Change `--validators`, `--sig-size`, `--subnets`, `--aggregators` or `--copies` and watch which stage moves.

### 28.4.2 The home node in Lisbon

Now look at one machine: the home node in Lisbon, 100 Mbit/s down and 20 Mbit/s up, with no aggregation duty in
this slot. Table 28.3 adds up its upload for each design.

Table 28.3 - Upload of the home node per slot (two backbone subnets, global topics, 4 copies; calculator output)

| Design | Votes | Aggregates | Block | Total per slot | Average over the slot | Share of a 20 Mbit/s uplink |
|---|---:|---:|---:|---:|---:|---:|
| BLS today | 0.91 MB | 2.27 MB | 0.01 MB | 3.2 MB | 2.1 Mbit/s | 11 % |
| PQ-Gasper, 209 KiB proofs | 31.3 MB | 28.9 MB | 1.3 MB | 61.5 MB | 41 Mbit/s | 205 % |
| PQ-Gasper, 100 KiB proofs | 31.3 MB | 14.0 MB | 1.3 MB | 46.6 MB | 31 Mbit/s | 155 % |
| PQ-Gasper, 2 copies | 15.7 MB | 14.5 MB | 0.6 MB | 30.7 MB | 20.5 Mbit/s | 102 % |
| PQ-DC head votes only | 10.1 MB | - | - | 10.1 MB | 6.7 Mbit/s | 34 % |
| PQ-DC, finality votes relayed raw on 2 subnets | +123 MB | - | - | 133 MB | 89 Mbit/s | 445 % |
| Lean rules, 4,096 validators, one vote topic (4 s slot) | 43.8 MB | 0.9 MB | 0.9 MB | 45.7 MB | 91 Mbit/s | 457 % |

The table says more than any argument. **The home node cannot relay a PQ-Gasper slot on gossipsub as configured
today.** Even the averages exceed its uplink, and the averages hide the bursts: 125 Mbit/s for votes in the two
seconds before the deadline, 77 Mbit/s for aggregates in the three seconds after the next one. Three levers move the
numbers, and the rest of the chapter is about them: fewer copies per message (Sections 28.8 and 28.9), fewer subnets
per node, and fewer votes per slot (Section 28.9).

The lever "fewer subnets per node" deserves a sentence now, because the lean specification already pulls it.
In lean consensus "attesters do not need to subscribe to `attestation_{subnet_id}` topic if they are not
aggregators, i.e. they only publish into the topic" (devnet-3 plan, Chapter 30). A home node that only publishes
its own vote uploads one 2,548-byte message to its fanout peers (8 by default), about 20 kB per vote, and carries no subnet at
all. The price is that the subnet mesh then consists only of aggregators and of nodes that choose to relay. Chapter
21 showed that a thin subnet is easier to eclipse; with 1,014 relaying nodes per subnet PQ-Gasper has room to
shrink that number, a lean devnet with a handful of aggregators does not.

The PQ-DC rows show the same choice in a stronger form. Its head votes fit on a home line (6.7 Mbit/s on average).
Its finality votes do not, if they are relayed like today's attestations: 6,147 votes per subnet per slot, 15.4 MB,
which is 82 Mbit/s for a node that uploads four copies on two subnets. Chapter 31 concluded that "raw votes travel a
short distance to an aggregator and proofs travel the rest of the way". Table 28.3 is the arithmetic behind that
sentence.

> **Common mistake.** "A home node only needs to download 100 Mbit/s, and it has that." In gossip, every byte a
> node receives was uploaded by some other node, and a relaying node uploads several copies of what it receives.
> The uplink, usually five times smaller than the downlink on a consumer line, is the binding limit. Chapter 21 made
> this point for BLS with a factor of ten to spare; post-quantum votes use up the spare and more.

### 28.4.3 What the devnets measured

The lean devnets are much smaller than mainnet, but they measured real traffic. In pq-devnet-3 (March 2026) a node
used about 24 Mbit/s "with 13 validators", against a recommended minimum of 50 Mbit/s (EIP-7870). In a 64-node
simulation of pq-devnet-5 with one subnet, the aggregation topic generated "~60 MB/slot per node due to GossipSub
duplicates", and block propagation reached a 95th percentile of about 2 s at a 50 Mbit/s cap. Our calculator gives
about 6 MB per node per slot for the eight proofs of a devnet-4 layout (8 subnets) with four copies, and under 1 MB
for one subnet with one aggregator, the layout of the simulation. The measured 60 MB is at least ten times more.
The sources do not break the 60 MB down. The likely reasons are several partial aggregates per vote data
(devnet-4 asked aggregators to "coalesce compatible partial aggregates before forwarding"), up to D = 8 copies of
each large message, and no "only the best" rule. The lesson for the calculator's users is that four copies is an
optimistic average for messages of 200 kB on an untuned gossipsub.

## 28.5 The time budget

### 28.5.1 PQ-Gasper in a 12-second slot

Bytes are one budget; seconds are the other. PQ-Gasper keeps the Gloas deadlines: attestations due at 25 % of the
slot (3 s), aggregates at 50 % (6 s). Figure 28.2 puts one aggregator and the next proposer on that time line.

```text
Figure 28.2 - The PQ-Gasper time line for one committee (12 s slot)

 t=0 s     1-2 s      3 s        ~4.5-5 s   6 s        ~9-10 s    12 s
 |---------|----------|----------|----------|----------|----------|
 block N   votes      ATTEST.    aggregate  AGGREGATE  proposer   block
 spreads   signed,    DUE        proved,    DUE        holds the  N+1
           3.9 MB on  (2500 bps) uploaded   (5000 bps) best 16    leaves
           subnet                to mesh               aggregates
                      |<-prove ->|<-spread->|          |<-merge ->|
                      0.3-1.2 s  about 1 s             1.3-3 s
                      (Nov 2026) (target)
```

> **Example.** *One aggregator, two machines.* Take Bob, a validator chosen as one of the four aggregators of
> committee 5 in slot N, on an 8-core desktop of the Hetzner AX42 class (1,249 signatures per second, November 2026).
>
> - *Collecting.* The subnet carries 1,537 × 2,548 ≈ 3.92 MB. At 100 Mbit/s (12.5 MB/s) the first copies take about
>   0.31 s of download; in practice they arrive over seconds 1 to 3, as validators see the block.
> - *Proving.* 1,537 / 1,249 ≈ 1.23 s. With the June 2026 prover on 8 physical cores (about 307 per second) it would
>   be 5.0 s, and the 6-second deadline would be missed before anything was sent.
> - *Publishing.* The aggregate is 216,771 bytes. Sending it to 8 mesh peers is 1,734,168 bytes. On Bob's 20 Mbit/s
>   uplink (2.5 MB/s) that takes about 0.69 s; from a data-centre node with 1 Gbit/s it takes about 14 ms.
>
> On the home line, Bob is done at about 3 + 1.23 + 0.69 ≈ 4.9 s, if he waits for the deadline before proving. That
> leaves about 1.1 s for the aggregate to reach the rest of the network by 6 s. In the data centre with a 32-core
> server (5,800 signatures per second), proving takes 1,537 / 5,800 ≈ 0.27 s and publishing 14 ms: done at about
> 3.3 s.

The example shows two things. In November 2026, proving fits in the 3 seconds on a good desktop; in June 2026 it did
not. And on a home line, **upload time is now of the same order as proving time**. Chapter 27 predicted this: as
proving gets faster, the uplink becomes the limit.

How long does a 217 kB message take to reach every node? EIP-8292 sets the target "propagate a roughly 256 KiB proof
in under one second". A rough check: a gossip message reaches 8,115 nodes in about log₈ 8,115 ≈ 4.3 hops. Each relay
must receive the whole message before it can validate it (the proof is checked as one object) and send it on. A
home relay that sends 217 kB to 7 peers needs 7 × 216,771 bytes / 2.5 MB/s ≈ 0.61 s per hop; a data-centre relay
needs about 12 ms plus latency. A path through four home relays costs about 2.4 s; a path through data-centre relays
about 0.4-0.5 s, dominated by the 50-100 ms latency per hop of the reference network. Gossip takes the fastest path,
so the real figure depends on how many well-connected nodes the mesh contains. This is our estimate, not a
measurement; nobody has measured it on mainnet-sized networks.

Then the proposer. It must receive the aggregates of all 16 committees, merge them (1.3 s measured in isolation,
2-3 s estimated in real conditions, Section 28.3.6) and publish block N+1 at 12 s. Counting backwards, the
aggregates must be at the proposer by about 9-10.5 s. The working-group call summarised the whole chain: attestation
broadcast at 3 s "leaves ~5 seconds for aggregation + global propagation + proposer recursion — very tight". Notice
one more cost of Gloas: the second half of the slot is also when the execution payload travels (Chapter 16), so the
28.9 MB of aggregates of Table 28.2 share the same seconds with the payload.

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
until a network has met it.** The 3 seconds of PQ-Gasper are four times the lean interval, and the prover is about
four times faster than in June. Whether that is enough is exactly what the working group wants a devnet for.

### 28.5.3 PQ-DC: two clocks

PQ-DC has two pipelines with two clocks (Chapter 31). Head votes are due at 25 % of the slot, like PQ-Gasper's
attestations, but there are 1,024 of them on one global topic, 2.5 MB per slot, and they need no proving before a
node can count them: each node verifies each signature. Their time budget is the budget of one gossip round. The
Cambridge networking session simulated 1,024 nodes exchanging messages of 1,400 and 1,500 bytes and found that 95 %
of nodes held 90 % of the messages after about 1.7 s. A head vote is 2,453 bytes, almost twice that size, so the
simulation is a lower bound, not a match.

The finality votes have no slot deadline. They must be counted within the round of 8 slots (96 s), and the gadget
only needs two thirds of the weight per height. Their problem is volume, not time (Table 28.3). This is the sense in
which PQ-DC "moves the big broadcast out of the hot path".

> **Design decision: when an aggregator starts proving - at a fixed time or at a threshold**
>
> - **The question.** An aggregator that proves too early misses votes; one that proves too late misses its
>   deadline. What triggers the proof? Debated in the lean devnets (January to July 2026) and again in the
>   working-group call of 17 November 2026.
> - **The options.** (a) A fixed moment: interval 2 in leanSpec, the attestation deadline in PQ-Gasper. (b) A
>   threshold: prove when X % of the committee has arrived, with a fixed fallback time (proposed for devnet-3, the
>   90 % rule later struck). (c) Early partial proofs plus merging: start at two thirds and merge late votes in a
>   second step (one devnet-5 client). (d) Staggered aggregators: give the four aggregators different publication
>   times, so that the last one can include the earlier ones (raised in the November call).
> - **The choice and the reason.** The specifications use (a), because it is simple and the same for every client.
>   Clients moved toward (b) and (c) after devnet-3 showed aggregates with a median of 2 signatures.
> - **If we had chosen differently.** With (a) alone, an aggregator wastes the time between the last vote's arrival
>   and the deadline, and on a slow network it proves a nearly empty set. With (b), a committee in which a third of
>   the members are offline never reaches a 90 % threshold, so the fallback time decides anyway. (c) costs one merge
>   (0.15-1.3 s in November 2026) per extra step, and every step adds a gossip hop. (d) makes the last aggregator the
>   only one that matters, which brings back the single point of failure that four aggregators were meant to remove.
> - **Status.** (a) specified; (b), (c), (d) are client behaviour or ideas.

## 28.6 Who aggregates

### 28.6.1 Who can be an aggregator: hardware

With BLS any validator can aggregate, because adding 384 points takes milliseconds (Chapter 21). With proofs the
role has a hardware floor. Chapter 27 collected the anchors; for the pipeline they translate into four requirements.

- **Cores.** EIP-8292: "core count, more than clock speed, governs whether an aggregator meets its slot budget". On 8
  physical cores the November 2026 prover handles about 1,250 signatures per second, so one PQ-Gasper committee takes
  about 1.2 s; a 32-core server about 0.27 s. The devnet-4 recommendation of 16 cores (May 2026) was made with the
  generation-1 prover.
- **Memory.** 3.1-5.2 GB peak for 1,400 signatures (November 2026), up to about 6.6 GiB for the largest June
  workloads (EIP-8292).
- **Download.** A whole subnet in the seconds before the deadline: 3.9 MB, about 16 Mbit/s if it arrives within 2 s,
  more with duplicates.
- **Upload.** A 217 kB aggregate to each mesh peer, as fast as possible (Section 28.5.1).

A *super-aggregator*, in EIP-8292's term, covers all subnets. For PQ-Gasper that means 62.7 MB of votes in about
2 seconds (about 250 Mbit/s of download for the first copies alone) and 24,587 signatures to prove: about 19.7 s on
one 8-core desktop, 4.2 s on one 32-core server. A super-aggregator is therefore a data-centre operator with several
machines, which is how the Cambridge session described the builder option: "Multiple instances / nodes can
parallelize aggregation."

> **Example.** *How often does a home staker aggregate in PQ-Gasper?* The four aggregators of a committee are drawn
> from its members by effective balance. In a committee of 1,537 validators with equal balances of 32 ETH, a member
> is chosen with probability about 4 / 1,537 ≈ 0.26 % per epoch. A 32-ETH validator attests once per epoch, so it
> aggregates about once in 384 epochs: about 384 × 6.4 minutes ≈ 41 hours. The duty is rare, but when it comes, the
> machine must deliver a proof within about 3 seconds. A validator with 64 times the balance is chosen about 64 times
> as often per validator, because the sampling counts stake, not heads.

This is the tension that every design below tries to resolve: the protocol wants many independent aggregators, and
proving wants a few strong ones.

### 28.6.2 How aggregators are chosen in each design

Table 28.4 - Aggregator selection, design by design (November 2026)

| Design | Who | How chosen | Known in advance? | How many | Status |
|---|---|---|---|---|---|
| BLS today | any committee member | secret lottery: `is_aggregator` on a BLS signature of the slot | no, until it publishes | random, target 16 per committee | Mainnet |
| PQ-Gasper | committee members | sampled by effective balance from the committee, without duplicates; stored in `state.aggregation_committee_window` | yes, about 1-2 epochs ahead | exactly 4 per committee | Specified (branch `pq`) |
| EIP-8292 | any node that opts in; "super-aggregator" for nodes with at least `SUBNET_COMMITTEES * 32 ETH` | self-declared (`is_aggregator` flag); "MUST NOT be gated on a protocol-defined stake threshold" | yes (configuration, node record) | not fixed; "several" recommended | Specified (Draft) |
| Lean devnets | nodes configured by hand | `--is-aggregator` flag, `is_aggregator` ENR entry; "Each attestation subnet must have 1 validator assigned as the aggregator" (devnet-3) | yes | 1 or more per subnet | Devnet |
| PQ-DC | not specified | "*TODO*: Specify aggregator selection for head votes and attestations." | - | - | Specified, with TODO |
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
> - **The question.** How much redundancy should each committee have, when every extra aggregator adds a 217 kB
>   message to the global topic? Chapter 21 showed that today's target of 16 was chosen for redundancy against
>   offline and malicious aggregators. The `pq` branch set `AGGREGATORS_PER_COMMITTEE = 4` on 17 November 2026.
> - **The options.** (a) 16 per committee, as today (a client developer asked in the November call whether this
>   could simply be kept with 16 committees). (b) 4, sampled. (c) 1 per committee. (d) A small number plus an
>   intra-committee merge: the four aggregators merge 4 → 1 before the global topic (raised in the November call).
> - **The choice and the reason.** (b). The summary of the specification changes (pm issue 2310) describes it as
>   "*exactly* four aggregators, rather than a random number that is some[times zero]". Four is the smallest number that still tolerates three failures; the cost of each
>   extra aggregate on the global topic decides the upper end.
> - **If we had chosen differently.** Suppose each aggregator is offline with probability p, independently. The
>   probability that all four of a committee are offline is p⁴. With p = 0.05 that is 6.25 × 10⁻⁶, about 0.003
>   committees lost per epoch (512 committees per epoch). With p = 1/3, as in a large outage, it is 1.2 %, about 6.3
>   committees lost per epoch, and 1 - (1 - 0.0123)¹⁶ ≈ 18 % of slots lose at least one committee's votes. With
>   option (a), p = 1/3 gives (1/3)¹⁶ ≈ 2.3 × 10⁻⁸ per committee, negligible, but 256 aggregates of 217 kB per slot
>   would put 55 MB of proofs on the global topic even before copies. With (c), one offline aggregator loses its
>   whole committee: with p = 0.05, about 26 committees per epoch. Option (d) cuts the global topic to 16 proofs but
>   adds a merge step (0.6 s for 4 → 1, an assumed figure on a Cambridge slide, not a measurement) into the 3 seconds. Note also what independence
>   hides: the four aggregators are public in advance, so an attacker does not need luck, only four targets.
> - **Status.** (b) specified in the `pq` branch, not reviewed. The question of (a) was "noted but not resolved" in
>   the call of 17 November 2026.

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
>   enough, but if all four happen to be small machines, none is. With (b), coverage depends on a party that is paid for something else, as the
>   Cambridge talk warned. With (c), only the winner is paid, so the race favours the best-connected data centre and
>   pushes the role toward a few operators. (d) spreads rewards over a tree of contributors but needs identifiers in
>   every proof and a rule that stops a node from attaching its name to work it did not do.
> - **Status.** Under debate. No draft specifies a reward.

## 28.7 When aggregators are slow, offline or dishonest

Chapter 21 listed what fails in today's pipeline; the defence against most failures was redundancy, because extra
aggregates cost almost nothing. Without cheap redundancy, each failure needs its own answer. We take them in order of
increasing malice.

**A slow aggregator.** An aggregate that is ready after the 6-second deadline may still reach the proposer before it
starts merging; one that arrives later misses block N+1. Its votes can still be included in a later block, because a
proof can be merged at any time and the vote data do not change. But they lose the timely-head reward, and in Gloas
they also stop counting for the builder payment of their slot (Chapter 31). After its slot, the PQ-Gasper gossip rule
changes from "better than the best" to "not a subset of one already seen", so late aggregates still spread. In the
lean chain the cost of slowness was much higher. There, the safe target and the fork choice count only aggregates,
so late aggregates meant a stale safe target, scattered targets and finality delays of 20-82 slots in devnet-3 and
gaps of 30-45 minutes in devnet-5 (Chapter 29). A pipeline in which consensus progress depends on proofs inherits
every delay of the prover.

**An offline aggregator.** Section 28.6.3 computed the risk: negligible in normal operation, about one committee in
six slots during an outage of a third of the validators. What is the fallback when all four are gone? In PQ-Gasper
there is none on the aggregate topic: the validation rule `[REJECT] The validator is one of the committee's
aggregators` drops an aggregate from anybody else. The proposer of the next block can still prove the raw votes
itself, if its node carries that subnet and has the time. In the lean specification the aggregate message has no
aggregator field at all (Chapter 30), so **any node may publish an aggregate**: if the configured aggregator is
offline, any capable node can step in. The price of this openness is that the network cannot tell who sent an
aggregate or whether it was allowed to; it relies on the proof to reject forgeries, at about 4.5 ms of verification
per proof.

**A denial-of-service attack.** Known aggregators are known targets. In PQ-Gasper an attacker learns the four
aggregators of every committee one to two epochs in advance and has to keep four machines busy for about three
seconds to silence a committee for one slot. Validators do not publish their IP addresses, but Chapter 24 showed that
the address behind a validator can often be found by watching gossip. BLS aggregators were safer here: nobody knew
them until they published. Defences discussed in the sources are indirect: more aggregators per committee, aggregators
in the data centre behind DoS protection, or a public path and a private path in parallel (the BEAMSIM report
proposed a "public" aggregator path advertised in the node record and a "private" path over ordinary gossip, because
of exactly these "privacy and DDoS concerns").

**An aggregator that censors.** An aggregator can leave out the votes of validators it dislikes. Its aggregate is
valid; it is only incomplete. In PQ-Gasper the "only the best" rule then works against the censor: an honest
aggregate with more attesting balance replaces it on gossip, and the proposer takes the best. Censorship succeeds
only if all four aggregators of a committee censor the same votes. EIP-8292 names the general risk: "if the available
aggregators stall or selectively omit votes, proposers cannot include sufficient coverage and finality degrades".
A related objection came from a consensus client developer in June 2026: "offchain forkchoice may have a different
view than onchain forkchoice and therefore finality because of aggregators only including some attestations". With
BLS, every node on a subnet sees the raw votes and any node could aggregate them; with proofs, what most nodes learn
about the votes is what the aggregators chose to prove.

**A proposer that withholds.** The last step belongs to the proposer. A proposer that omits the proof, or includes a
poor one, delays justification and finality, and nobody can prove that it had a better proof in time. The Cambridge
talk asked whether the protocol needs a committee for exactly this question.

> **Design decision: an attestation aggregation timeliness committee (AATC)**
>
> - **The question.** How can the protocol hold a proposer responsible for including the aggregated votes? Raised
>   as an open question in the "PQ Networking" talk at the Cambridge workshop (October 2026).
> - **The options.** (a) No rule: the proposer includes what it wants, and loses only its own inclusion rewards.
>   (b) An AATC: a committee that "attests that the global proof was published in time for every potential proposer to
>   include it in the next block". (c) Rely on the fork choice: blocks without the expected votes get less weight.
> - **The choice and the reason.** None yet. The talk states the trade: without an AATC "a proposer can withhold the
>   proof and delay finality"; with it, "a proposer that omits the proof is slashed".
> - **If we had chosen differently.** (a) is today's situation, and it is acceptable today because the 1,024 small
>   aggregates of a slot reach almost every node, so many later proposers can include them. With 64 proofs of 217 kB
>   and one merge per block, a single withholding proposer costs a whole slot of votes and its successor must redo the
>   merge. (b) adds a committee and its own messages to every slot, on a pipeline that is already at its limit, and it
>   is a timeliness vote like the payload timeliness committee of Gloas; it inherits that committee's sampling and DoS
>   questions. (c) needs no new message but only discourages, it does not punish.
> - **Status.** Idea (an open question on a workshop slide). No draft contains it.

**After a reorg.** Today, when a block is reorged away, the next proposer re-includes its attestations from its pool
(Chapter 21). A proof is all-or-nothing: a single vote cannot be taken out of it and repacked (Chapter 27). The lean
devnets accepted that block votes count for the head only when the same votes also arrived on gossip, and the
repacking mechanism is still marked "TBD". For PQ-Gasper, a reorged block's votes can be recovered only if their
committee aggregates are still at hand, so nodes must keep the best aggregate of each committee for some slots.

## 28.8 Gossip rules that must change

### 28.8.1 Forward only the best

The first rule change is the one that Section 28.4 already used. In Chapter 21, the aggregate topic dropped an
aggregate only if a superset of its bits had been seen. Two aggregates with different bitfields both spread, even if
one covers almost everything. PQ-Gasper replaces this during the slot with a simpler and harsher rule:

```python
# specs/_features/pq/p2p-interface.md (branch pq), abridged from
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

The node keeps a new cache, `seen.best_aggregate_balance`, keyed by the vote data root and the committee index. As
the call summary put it, "an aggregate with an attestation from a single 65 ETH validator is better than an aggregate
with attestations from two 32 ETH validators".

> **Design decision: forward only the best aggregate during the slot**
>
> - **The question.** With aggregates of about 217 kB, which of them should a node pass on? Specified in the `pq`
>   branch, November 2026.
> - **The options.** (a) Today's rule: forward unless a superset was seen. (b) Forward only an aggregate with more
>   attesting balance than the best one seen, during the slot; today's rule afterwards (PQ-Gasper). (c) Forward only
>   the first aggregate per committee. (d) Do not forward aggregates at all; aggregators send them directly to the
>   next proposers or builders.
> - **The choice and the reason.** (b). It keeps the property that matters for consensus, the best coverage wins, and
>   it bounds the traffic. The call of 17 November 2026 called the old subset rule "brittle and not worst-case
>   robust".
> - **If we had chosen differently.** With (a), four aggregates of one committee with slightly different bitfields
>   all spread: 4 × 216,771 bytes per committee, 55.5 MB per node per slot with 4 copies instead of 28.9 MB. With (c),
>   the fastest aggregate wins even if it covers half the committee, which rewards proving early on few votes (the
>   devnet-3 failure). (d) saves the most bandwidth but makes the fork choice of ordinary nodes blind, because PQ-Gasper
>   counts aggregates for LMD-GHOST. The honest weakness of (b): its worst case is no better than (a). If the four
>   aggregates arrive in increasing order of balance, a node forwards all four; the average of 2.08 holds only for
>   random order, and an adversarial aggregator who sees the others' results can always publish a slightly better one
>   last.
> - **Status.** Specified (branch `pq`). Not tested on any network.

### 28.8.2 Message size limits

Gossip validation starts with sizes. Today one constant bounds every message: `MAX_PAYLOAD_SIZE` = 10,485,760 bytes
(10 MiB), uncompressed, since PR #4045 of January 2025. That bound is already large enough for a post-quantum block
with its proof. What changes are the **type-specific bounds**, which let a node reject an oversized message of a known
type before it decompresses or validates it. The `pq` branch adds a table that "supersede[s] the Gloas type-specific
SSZ bounds, which were sized for BLS signatures":

Table 28.5 - Type-specific bounds in the `pq` branch (`p2p-interface.md`)

| Constant | Value | What it bounds |
|---|---:|---|
| `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` | 1,055,231 B (about 1 MiB) | aggregate with its proof |
| `MAX_ATTESTER_SLASHING_SIZE_PQ` | 2,621,720 B (about 2.5 MiB) | slashing evidence (two attestations with proofs) |
| `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ` | 199,240 B (about 195 KiB) | builder bid with XMSS signature |

The block-level proof is bounded by `MAX_STARK_PROOF_SIZE = 2**20` bytes, "a placeholder". The lean specification
bounds every proof by its type, `ByteList512KiB`. Potuz warned what the slashing bound means for blocks: "In the
event of slashings, we are looking at CL blocks on the order of MBs."

### 28.8.3 Validity windows and caches

Today a vote is valid for gossip during its own epoch and the next one, because late votes are still useful for
finality. With 2.5 kB votes a long window is expensive: a late vote that nobody will aggregate still crosses the
subnet. A client developer, replying to the call summary of November 2026 (pm issue 2310), suggested "reducing the period where its valid to gossip attestations -
they're currently valid for a long time as gossip and that period could be adjusted potentially as they wont be
effectively aggregated anyway". No draft has changed it yet. In lean consensus, the seen cache keeps message IDs for
`seen_ttl` = 24 s, six slots of 4 s (Chapter 30).

### 28.8.4 Duplicates, IDONTWANT and lazy gossip

Chapter 21 noted that go-libp2p does not send `IDONTWANT` for messages under 1 KB, so today's 240-byte votes never
benefit from it. Every post-quantum vote is above that size, so `IDONTWANT` now applies to every vote. Does it help?
The gossipsub v1.2 proposal claimed "~30% traffic reduction" in simulation. The BEAMSIM study of lean topologies
found that for signatures of about 3 KB, `IDONTWANT` "do[es] not play any significant role": a 3 KB message is sent
in less time than the `IDONTWANT` takes to arrive, so the duplicate is already on its way. For 217 kB proofs the
situation is reversed. Sending such a message to one peer takes about 87 ms on a 20 Mbit/s uplink, long enough for an
`IDONTWANT` to stop it. This is why the calculator lets you set the copy factor for the aggregate stage apart from the
vote stage, and why the copy factor of large messages is the most important unknown of Table 28.3.

Lazy gossip changes in the other direction. Chapter 21 found that `IHAVE` announcements cost more than the 555-byte
aggregates they announced, because their cost is per message. With 64 large aggregates per slot instead of 1,024
small ones, `IHAVE` traffic on the global topic falls by a factor of 16; on the subnets it stays per vote, as today,
but is now small relative to 2.5 kB votes. For large messages, announce-and-pull designs become attractive: the draft
gossipsub v2.0 (`IANNOUNCE`/`INEED`) and, in BEAMSIM, an `IHAVESNARK1` bitfield announcement followed by a pull
(Chapter 20 describes these proposals).

### 28.8.5 Packets: the MTU and datagram transport

A 2,548-byte vote does not fit in one packet. The common Ethernet MTU is 1,500 bytes, and IPv6 guarantees only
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
matters more than a few bytes of message size. And datagrams require votes that fit in one packet, which today's
2,548-byte vote does not; the 1 KB "sub-MTU" signature would make it possible.

> **Design decision: votes as QUIC datagrams**
>
> - **The question.** Should individual votes travel as unreliable single-packet datagrams instead of on reliable
>   streams? Raised in the Cambridge "PQ Networking" talk (October 2026); the sub-MTU signature question was raised on
>   ethresear.ch in June 2026 ("whether signatures fit in one MTU").
> - **The options.** (a) Streams, as today. (b) Datagrams for votes, streams for everything else. (c) Datagrams with
>   a stream fallback for messages that do not fit.
> - **The choice and the reason.** None yet. The simulation favours datagrams under loss; the signature size of the
>   drafts (2,404 bytes) rules them out for now.
> - **If we had chosen differently.** With (b) and a 2,548-byte vote, every vote would need application-level
>   fragmentation, and losing either half loses the vote, which doubles the loss rate per message. With a signature of
>   about 1 KB, the vote fits, and the simulated p95 under 1 % loss improves from 2.9 s to about 1.7 s. The cost is a
>   signature parameter set with less security margin or more proving work, and a second delivery path to specify,
>   implement and test in every client.
> - **Status.** Idea. Sub-MTU signatures: held back pending a security proof (lean call notes, July 2026).

### 28.8.6 Bundles and partial messages

One more change is already scheduled for discussion. **EIP-8334, "Bundled Attestation Propagation"**, broadcasts
attestations "in bundles using gossipsub partial messages" (the extension of Chapter 20 built for data-availability
cells). It was moved to "considered for inclusion" for Hegotá on 29 October 2026, with a simulation that showed
"~50% bandwidth reduction for home nodes under decoupled consensus load", and a networking call noted that batching
4 votes reduces 960 bytes to 552 bytes. Those figures are for BLS votes, where shared attestation data are a large part
of each message. With 2,404-byte signatures, the shared data are 128 of 2,548 bytes, so bundling saves much less per
byte; it still saves per-message costs and duplicate copies.

## 28.9 Options that reduce the load

Sections 28.4 and 28.5 left the home node over its uplink and the aggregators close to their deadlines. Every
number in those sections is a product of a few factors: votes per slot, bytes per vote, copies per message, proofs
per slot, bytes per proof. Each option below attacks one factor.

### 28.9.1 Fewer votes per slot

The strongest lever is the first factor, because every vote-stage number is proportional to it. Table 28.7 shows
what the sources propose.

Table 28.7 - Votes per slot and the vote stage, by voting rule (2,548-byte votes on 16 subnets, our arithmetic)

| Voting rule | Votes per slot | Network, unique | Per subnet | Source |
|---|---:|---:|---:|---|
| Lean rules: every validator, every 12 s slot | 786,795 | 2,005 MB | 125 MB | Chapter 29 (with today's validator set) |
| PQ-DC finality votes: once per 8-slot round | 98,349 | 247 MB (2,509 B) | 15.4 MB | branch `pq-dc` |
| PQ-Gasper: once per 32-slot epoch | 24,587 | 62.7 MB | 3.9 MB | branch `pq` |
| "128K attester cap" (strawmap note): once per epoch | 4,000 | 10.2 MB | 0.64 MB | strawmap, 2 November 2026 |
| PQ-DC head-vote committee | 1,024 | 2.5 MB (2,453 B) | one topic | branch `pq-dc` |
| Heartbeat committee of the June 2026 proposal | 256 | about 0.6 MB | one topic | Discord, June 2026 |

The table shows three different ways to reduce the count. **Rotation** lets each validator vote less often: once per
epoch in Gasper, once per round in PQ-DC; the leanVM benchmark scenario uses the same idea, 716,800 validators as
32 slots × 16 subnets × 1,400 signatures. **Sampling** lets a committee speak for everybody on the critical path, the
PQ-DC head vote. **Fewer validators**, by consolidation (EIP-7251, on mainnet since May 2025, progressing slowly) or by
a cap. Chapter 31 discusses the consensus consequences of each; here we note only the network ones. At 1,024 or 256
votes per slot, the votes are so few that proving them saves little (the crossover of Section 28.2.1 is about 90),
and the aggregation stage can be skipped on the critical path altogether.

> **Design decision: validator-set size and voting frequency**
>
> - **The question.** How many post-quantum signatures must the network carry before each deadline? This is the
>   parameter behind every other number in this chapter. Debated since the "8,192 signatures" proposal of 2023;
>   central to the PQ-Gasper versus PQ-DC debate of November 2026.
> - **The options.** (a) All validators, once per epoch (PQ-Gasper). (b) All validators, every slot (lean rules).
>   (c) A sampled committee on the critical path, everybody else less often (PQ-DC). (d) A smaller validator set,
>   by consolidation or a cap.
> - **The choice and the reason.** The beacon-chain drafts take (a) or (c); the lean specification took (b) for
>   devnets of at most 4,096 validators. The PQ-DC commit gives the reason against (a) at today's scale: "The
>   aggregation load of PQ-Gasper looks infeasible within a slot."
> - **If we had chosen differently.** (b) at today's validator count would put 2 GB of votes into each 12-second slot
>   (Table 28.7), about 1,340 Mbit/s for the unique bytes alone; Chapter 29 computed the same wall for 4-second slots.
>   (d) with a cap of 128,000 would make PQ-Gasper's vote stage six times lighter (0.64 MB per subnet), but a cap
>   changes who can stake, which is not a network decision; the strawmap keeps both the cap note and a long-term
>   "return to 1M attesters". (c) moves the volume off the critical path rather than removing it.
> - **Status.** Under debate (Chapter 31). Consolidation: mainnet since Electra (May 2025).

### 28.9.2 Fewer bytes per vote

A smaller signature shrinks every vote-stage number in proportion. With a 1,200-byte signature (close to the
1.17 KiB instance of EIP-8292), a vote is 240 - 96 + 1,200 = 1,344 bytes, and the home node's two PQ-Gasper subnets
fall from 31.3 MB to 16.5 MB per slot, from 20.9 to 11.0 Mbit/s on average (calculator, `--sig-size 1200`). It would
also make datagram transport possible (Section 28.8.5). The cost lies in the signature scheme (Chapter 26): fewer
hash chains mean more grinding by the signer or less margin, and a smaller signature may cost more to prove.

### 28.9.3 Fewer copies per message

The copy factor multiplies everything a node uploads. Halving it, from 4 to 2, brings the PQ-Gasper home node from 41
to 20.5 Mbit/s (Table 28.3). Three families of ideas aim at it.

**Coded dissemination.** Instead of sending a 217 kB proof whole to eight peers, the sender splits it into chunks
with an erasure code and sends different chunks to different peers; a receiver can rebuild the proof from any
sufficient subset, and relays forward chunks before they hold the whole message. Chapter 33 explains the
Reed-Solomon and RLNC strategies of ethp2p. The lean calls asked for exactly this: "Erasure-coded broadcast from
EthP2P research should be integrated for proof propagation", and one team listed "Reed-Solomon propagation for
proofs" as work. Two lean clients ran ethp2p as an extra transport in July 2026, without a benchmark against
gossipsub yet. Coded broadcast helps large messages; for 2.5 kB votes the chunks would be smaller than a packet, and
Chapter 33 shows why it helps little there.

**Set reconciliation.** Two peers that each hold most of a subnet's 1,537 votes do not need to exchange them all;
they need to find the few each one lacks. Set reconciliation protocols (minisketch, rateless IBLT; Chapter 5) send
data proportional to the *difference* between two sets, not to their size. Applied to votes, aggregators or relays
could exchange compact sketches of the votes they hold and then pull only the missing ones. With proofs this fits
especially well, because overlapping proofs can be merged. The sources contain no design for attestations: lean
research lists "set reconciliation" among its peer-to-peer tracks, and ethp2p's design text mentions "bitmap
reconciliation" for committees, but only Reed-Solomon bitmaps are implemented. Status: idea.

**Bundling.** EIP-8334 (Section 28.8.6) reduces per-message costs by carrying several votes in one partial message.

### 28.9.4 Shorter paths: structured topologies

Gossip reaches everybody in about four hops, and each hop of a large message costs a full transmission time
(Section 28.5.1). Structured topologies shorten the path from voter to aggregator. The BEAMSIM study (2025-2026)
modelled 8 subnets of 1,024 validators with 3,072-byte signatures, 128 KiB proofs, 1,000 signatures per second of
proving and a 50-100 Mbit/s cap. In a **grid** topology, where each node connects to all nodes of its row and column
so that any two nodes are at most two hops apart, the global proof was ready after about 3.2 s, against about 4 s for
gossipsub v1.1 at 100 Mbit/s. An "aggregators-only grid", in which non-aggregators send their signatures directly to
four aggregators, reached 2.3 s with 200 Mbit/s and twice the proof-recursion rate (20 instead of 10 proofs per
second); the theoretical floor with the default parameters was 2.07 s. The
report also concluded that a subnet should hold at most about 768 validators (grid) or 512 (gossipsub) for about 2 s
of aggregation at 50 Mbit/s, and that the 50 Mbit/s of EIP-7870 "is not enough for fast signature aggregation".
PQ-Gasper's subnets of 1,537 are twice that size. The Cambridge talk's "public aggregation" is a structured topology
of another kind: aggregation subnets that form a tree, joined by volunteers who advertise their capacity in the node
record (`sagc` for signature aggregation, `pagc` for proof aggregation), next to a "private" path in which one
strong prover listens to all subnets. The lean specification stayed on off-the-shelf gossipsub (Chapter 30).

## 28.10 What changes in the post-quantum era: the ten items answered

This whole chapter is about the post-quantum era, so this section does what Chapter 21 asked for: it answers the
ten items of its list, one by one.

Table 28.8 - The ten BLS dependencies of Chapter 21 and their post-quantum answers (November 2026)

| # | Dependency in Chapter 21 | Post-quantum answer | Section | Status |
|---|---|---|---|---|
| 1 | Small votes (240 B) | Votes of 2,548 B; 16 subnets of 1,537; 3.9 MB per subnet; home nodes may stop relaying subnets; smaller signatures studied | 28.3.3, 28.4, 28.9.2 | Specified (`pq`) |
| 2 | Aggregates do not grow (493 B) | Proofs of about 209 KiB, nearly constant in size; a floor of about 90 signatures below which raw signatures are cheaper | 28.2 | Measured (leanVM) |
| 3 | Aggregation takes no time | 0.3-1.2 s per committee on 8-32 cores (November 2026), plus 1.3-3 s for the proposer's merge; both on the critical path | 28.5 | Measured; not met by the lean devnets |
| 4 | Anyone can aggregate | A hardware floor (cores, memory, uplink); 4 sampled aggregators (PQ-Gasper), opt-in aggregators (EIP-8292, lean), TODO (PQ-DC) | 28.6 | Specified / Draft / open |
| 5 | Merging by addition | Recursive merge 16 → 1 by the proposer, about 303 KiB, the slowest step in devnet-5 | 28.3.6 | Devnet; Specified |
| 6 | Cheap verification of many signers | Still cheap per proof (4.5-7 ms); but raw votes on subnets now cost about 1.2-2.5 s of CPU per slot for a node on two subnets (generation-1 times) | 28.3.3 | Measured (generation 1) |
| 7 | The secret aggregator lottery | Gone; aggregators are public 1-2 epochs in advance, and so are targets | 28.6.2, 28.7 | Specified (`pq`) |
| 8 | Redundancy as defence | 4 instead of about 16 per committee; "only the best" forwarding; censorship and withholding need new answers (AATC idea) | 28.6.3, 28.7, 28.8.1 | Specified / Idea |
| 9 | Sync committees for 160 B per block | Removed in both branches; no replacement | Chapter 31 | Specified |
| 10 | Two 4-second network rounds | Four steps in 12 s with compute between them; lean's 800 ms intervals never met; quick slots declined for Hegotá | 28.5 | Under debate |

Two related items from the end of Chapter 21 also changed. The RANDAO reveal, which used the uniqueness of a BLS
signature, is replaced in the `pq` branch by a Merkle commitment to per-slot secrets, revealed with a 1,024-byte
branch in every block (Chapter 31, Section 31.4.2). The selection proofs of sync committees disappear with the sync
committees.

What remains open, as of November 2026:

1. **Whether the PQ-Gasper pipeline fits a 12-second slot on a real network.** The working group's plan is to finalise
   a codeable specification and prototype across clients; Francesco D'Amato "called for a large globally distributed
   devnet". No such devnet had run by 18 November 2026.
2. **Proof size versus proving time.** 100 KiB or 209 KiB per proof is a factor of two on the global topic and a
   few hundred milliseconds of proving (Section 28.4.1).
3. **The copy factor of large messages** on gossipsub with `IDONTWANT`, and whether coded broadcast replaces gossip
   for proofs (Chapter 33).
4. **Who aggregates in PQ-DC**, how finality votes of a round are collected, and how aggregators are paid.
5. **Defences for public aggregators** against denial of service, and for the network against censoring aggregators
   and withholding proposers.
6. **The validator count**, which multiplies every number of this chapter.

Return to the problem of Section 28.1. The naive swap failed at the aggregate stage: proofs are hundreds of times
larger than BLS aggregates and take seconds to make. The drafts repair this with fewer and larger committees, fewer
aggregators, a stricter forwarding rule and one merged proof per block. The repair works on paper for the aggregators
in a data centre, and leaves the home node with a vote stage and an aggregate stage that are each about as large as
its uplink. The remaining levers are fewer votes on the critical path, which is the PQ-DC argument of Chapter 31, and
fewer copies per byte, which is the argument for a network stack built for large messages: ethp2p, the subject of
Chapters 32 and 33.

## Summary

- Replacing only the signature breaks the pipeline at the aggregate stage, not the vote stage: votes grow about
  10 times (240 to 2,548 bytes), but aggregates grow about 400 times (555 bytes to about 217 kB) and take seconds to
  produce.
- PQ-Gasper repairs this with 16 committees on 16 subnets, exactly 4 sampled aggregators per committee (64 proofs
  per slot instead of about 1,024 aggregates), "only the best" forwarding on the aggregate topic, and one merged proof
  of about 303 KiB per block.
- For the whole network a PQ-Gasper slot moves about 499 GB instead of 26 GB; the subnet stage and the aggregate stage
  are now of equal weight, about 30 MB each for a node that carries two subnets and uploads four copies.
- The home node on a 20 Mbit/s uplink cannot relay a PQ-Gasper slot on today's gossipsub: about 41 Mbit/s on average,
  125 Mbit/s for votes in the two seconds before the deadline. Fewer copies, fewer relayed subnets, fewer votes per
  slot or smaller signatures are the levers.
- The working group's estimate of 6.25 MiB of proofs per slot assumes 100 KiB proofs; with the 209 KiB measured in
  November 2026 the figure is about 13 MiB.
- In November 2026 an 8-core desktop proves one committee in about 1.2 s and a 32-core server in about 0.3 s, so
  proving fits between the 3-second and 6-second deadlines; on a home line, uploading the proof takes about as long
  as proving it. The lean devnets never met their 800 ms aggregation interval (3-4 s at the 95th percentile).
- Aggregators are no longer secret: PQ-Gasper samples them by balance one to two epochs ahead, EIP-8292 lets nodes
  opt in, PQ-DC leaves the choice open. Public aggregators are denial-of-service targets, and no draft pays them.
- Failures need explicit answers now: four aggregators tolerate ordinary outages but lose about 18 % of slots to at
  least one silent committee when a third of the validators are offline; censoring aggregators and withholding
  proposers motivate ideas such as an aggregation timeliness committee.
- Gossip must change: a best-balance forwarding rule, type-specific size bounds up to about 1 MiB, shorter validity
  windows, and possibly datagram transport, which needs sub-MTU votes.

## Check yourself

1. Compute the upload of a node that carries **one** PQ-Gasper subnet and uploads **three** copies of each message,
   including aggregates and the block. Does it fit a 20 Mbit/s uplink on average?
2. Explain in two sentences why the naive swap of Section 28.1 fails at the aggregate stage rather than at the vote
   stage.
3. Four aggregates of one committee arrive at a node. Why does the node forward 2.08 of them on average under the
   "only the best" rule, and what is the worst case?
4. The merged block proof is about 303 KiB. Above how many 2,404-byte signatures is a proof smaller than the raw
   signatures? Should a head-vote committee of 256 be proven before it goes into the block?
5. An aggregator runs the June 2026 prover on 4 physical cores (5.63 s per 1,000 signatures). Can it meet the
   PQ-Gasper deadline for one committee?
6. If each aggregator is offline with probability 0.2, independently, how many PQ-Gasper committees per epoch lose
   their aggregate? What does the independence assumption hide?
7. Why does `IDONTWANT` help a 217 kB proof much more than a 2,548-byte vote?
8. In the lean specification any node may publish an aggregate; in PQ-Gasper only the four chosen aggregators may.
   Give one advantage of each rule.
9. Why can today's PQ-Gasper vote not travel as a single QUIC datagram, and what would have to change?

### Answers

1. Votes: 1,537 × 2,548 B × 3 ≈ 11.75 MB. Aggregates: 16 × 2.08 × 216,771 B × 3 ≈ 21.7 MB. Block: 315,504 B × 3 ≈
   0.95 MB. Total about 34.4 MB per slot, × 8 / 12 s ≈ 22.9 Mbit/s: just above the uplink, before any burst.
2. A BLS aggregate is constant and free to make, so Chapter 21 could afford 16 aggregators per committee and 1,024
   aggregates per slot. A proof is about 200 KiB and takes seconds, so 1,024 of them would be about 200 MiB per slot
   for every node, and the proposer would have to merge them recursively.
3. The node forwards an aggregate only when it beats every earlier one: the expected number of such records in a
   random order of four distinct values is 1 + 1/2 + 1/3 + 1/4 ≈ 2.08. In the worst case, increasing order, it
   forwards all four.
4. 303 KiB = 310,272 bytes; 310,272 / 2,404 ≈ 129 signatures. A committee of 256 is about twice the crossover:
   raw signatures cost about 615 kB, a proof about 300 KiB but a proving step on the critical path. Bytes favour the
   proof, time favours the list; the branches leave it open.
5. 1,000 / 5.63 ≈ 178 signatures per second; 1,537 / 178 ≈ 8.7 s. No: the window between 3 s and 6 s is 3 seconds,
   before any time for propagation.
6. 0.2⁴ = 0.0016 per committee; × 512 committees per epoch ≈ 0.8 committees per epoch. Independence hides that the
   aggregators are public in advance, so an attacker can make all four fail together.
7. A 2.5 kB vote is sent faster than an `IDONTWANT` can arrive, so the duplicate is already on its way. A 217 kB proof
   takes about 87 ms per peer on a 20 Mbit/s uplink, long enough for an `IDONTWANT` to cancel a duplicate.
8. Lean: if the configured aggregator is offline, any capable node can step in. PQ-Gasper: the network knows who may
   publish, so it can reject aggregates from anyone else without verifying a proof, and the topic is bounded at 64
   aggregates per slot.
9. It is 2,548 bytes, above the 1,500-byte Ethernet MTU and the 1,280-byte IPv6 minimum, and a datagram cannot be
   fragmented. A signature of about 1 KB (with data, framing and headers still under the MTU) would make it fit.

## Terms introduced

- **Aggregate stage** - the part of an attestation pipeline in which aggregates travel on a global topic to every
  node and to the next proposer.
- **Aggregator attribution** - a proposal to tag every intermediate and final proof with the identifiers of its
  producers, so that all contributors can be rewarded.
- **Attestation aggregation timeliness committee (AATC)** - an idea from the Cambridge workshop: a committee that
  attests that the global proof was published in time, so that a proposer who omits it can be punished.
- **Copy factor** - the number of copies of each message that a node uploads (and receives) in gossip; about 4 in the
  arithmetic of this book (the low end of Table 19.3; up to 7-8).
- **Crossover** - the number of signatures above which a proof is smaller than the raw signatures it replaces; about
  90 for a 209 KiB proof and 2,404-byte signatures.
- **DATAGRAM (QUIC)** - an unreliable, unordered, congestion-controlled QUIC message that must fit in one packet.
- **Grid topology** - an overlay in which every node is connected to all nodes in its row and column, so that any two
  nodes are at most two hops apart.
- **"Only the best" forwarding** - the PQ-Gasper gossip rule by which, during its slot, a node forwards an aggregate
  only if it has more attesting balance than the best one seen for that committee and vote data.
- **Private and public aggregation** - two aggregation flows proposed at Cambridge: one strong prover covering all
  subnets, or a tree of aggregation subnets joined by volunteers who advertise capacity in their node records.
- **Re-aggregation** - merging several proofs into one by recursion; done by the proposer for the block proof.
- **Super-aggregator** - in EIP-8292, a node with at least `SUBNET_COMMITTEES * 32 ETH` of stake that is expected to
  aggregate all subnets.
- **Type-specific size bound** - a per-message-type limit on the encoded size, checked before decoding and
  validation, such as `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ`.

## Sources and further reading

- PQ-Gasper specification (branch `pq`): <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> -
  read `p2p-interface.md` (size bounds, the "best aggregate" rule, subnet validation) and the aggregation committee in
  `beacon-chain.md`. Copy in `sources/raw/consensus-evolution/spec-pq-gasper/`.
- PQ-DC specification (branch `pq-dc`): <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> -
  read the TODOs at the top of `beacon-chain.md` and `validator.md`. Copy in `sources/raw/consensus-evolution/spec-pq-dc/`.
- EIP-8292, "Post-Quantum Attestation Aggregators" (Draft, 7 June 2026), discussion:
  <https://ethereum-magicians.org/t/eip-8292-pq-attestation-aggregators/28778> - the aggregator role, levels of
  aggregation, targets, hardware envelopes, open questions. Copy in `sources/raw/pq-signatures-aggregation/eip-8292.md`.
- leanSpec: <https://github.com/leanEthereum/leanSpec> - `timeline.py` for the five intervals, the aggregation
  containers and the gossip topics.
- leanVM: <https://github.com/leanEthereum/leanVM> - README and website benchmarks for proof sizes and proving times;
  leanBench: <https://github.com/leanEthereum/leanBench> for the June 2026 measurements.
- Post-quantum consensus-layer calls, agenda and notes: <https://github.com/ethereum/pm/issues/2310> - the working
  parameters of PQ-Gasper and the 6.25 MiB estimate; call notes in `sources/raw/lean-consensus/pqcl_001_notes.json`.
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
- EIP-8334, "Bundled Attestation Propagation", discussion: <https://ethereum-magicians.org/t/29008>.
- `experiments/attestation-bandwidth/` - the calculator behind Tables 28.2, 28.3 and 28.7; its README lists every
  input and its source.


# attestation-bandwidth: the attestation pipeline as arithmetic

## Question

How many messages and bytes does each stage of an attestation pipeline put on the network in one slot - for the
whole network, for one subnet and for one node - and what upload rate does a node need, on average and in the
burst before a deadline? The script answers this for today's BLS pipeline (Chapter 21), PQ-Gasper and PQ-DC
(Chapter 31), PQ Orbit (Chapter 31, Section 31.6) and the lean devnet layout (Chapters 29, 30), and is the source of the tables in Chapter 28.

## Model

Three stages per slot: (1) votes on subnets or on one global topic, (2) aggregates on a global topic that every
node reads, (3) the attestation bytes of the next block. Each number is a product of the inputs; nothing is
simulated.

- `copies`: copies of each message that a node uploads (and receives). Default 4, the book's working value for a
  gossipsub mesh of degree 8 (Chapter 19).
- A node carries every message of the vote subnets it is on (`node_subnets`, option `--node-subnets`: 2 in the `bls`
  preset, 1 in `pq-gasper` (`SUBNETS_PER_NODE_PQ`) and in `pq-orbit` (`SUBNETS_PER_NODE_IZAR`)) and every message of
  a global topic.
- PQ Orbit (`pq-orbit`, scheduled for Izar): a core of 7,168 and an orbit of 1,024 validators give 256 votes a slot on
  one subnet. There are no aggregates. The block holds the 256 whole signatures of one slot in one `Attestation`. The
  block after a missed slot can hold up to 1,024 signatures (2,318,336 bytes); the preset does not model that. The
  payload timeliness votes (32 of 2,314 bytes) are not counted. `--validators` does not change this preset.
- Burst rate = the stage's node bytes divided by a window in which most of them travel (votes: 2 s before the
  deadline for 12-second slots, as in Chapter 31; 0.8 s for the lean 800 ms intervals).
- Aggregate forwarding (PQ-Gasper): the branch `pq` uses the superset rule (since commit `98814e4`, 2026-11-18), so a
  node forwards every aggregate that adds a vote. The preset counts all 4 aggregates per committee as forwarded, the
  upper bound. Since commit `4595f0f` (2026-11-19) aggregators are staggered and skip a redundant aggregate, so the
  real number lies between 1 and 4; `--forwarded 1` gives the lower bound. `--best-only` models the abandoned
  "only the best" rule of 2026-11-17/18: with A aggregators per committee arriving in random order, a node forwards
  on average H_A aggregates (the expected number of records in a random permutation), H_4 = 2.08.
- Left out: IHAVE/IWANT gossip, IDONTWANT savings, validation time, retransmission, uneven arrival inside the window.
- Sizes: SSZ bytes, plus framing for the BLS preset (297 B and 555 B, as in Chapter 21). The PQ presets use SSZ
  bytes without framing, as Chapter 31 does; framing adds about 57 bytes (about 3 %) per vote.
- Signature size: the PQ presets use the leanXMSS signature at 160 bits, 2,264 bytes (`XMSS_SIGNATURE_SIZE` in the
  branch `pq` since commit `4aa9b2e`, 2026-12-15; scheme of `ethereum/lean-xmss`, commit `d0c79c5`). Earlier drafts
  used 1,556 bytes (7 December: `--sig-size 1556`) and 2,404 bytes (November: `--sig-size 2404`). `--sig-size N`
  replaces the signature inside each vote; the aggregator's own signature inside an aggregate keeps the preset's
  size. The scheme is under audit and may change again (its README: "Under audit ... do not use in production").
- Proof sizes: the reference aggregate proof is 252 KiB = 258,048 B and the merge of 16 aggregates 358 KiB = 366,592 B
  (leanVM benchmarks of 22 December: 252.2 KiB for 1,300 signatures, 358 KiB for the recursion 16 -> 1; the values
  shared by all chapters, note Section 9). The earlier 209 KiB and 303 KiB (17 November) are `--proof-kib 209`.

Presets and where their constants come from:

| Preset | Voters per slot | Vote bytes | Subnets | Aggregators | Proof | Source |
|---|---|---|---|---|---|---|
| `bls` | 786,795 / 32 | 240 SSZ, 297 framed | 64 | 16 per committee | none (96 B signature) | Chapter 21 |
| `pq-gasper` | 786,795 / 32 | 2,408 (1,700 with 1,556-byte signatures, 2,548 with 2,404-byte signatures) | 16 | 4 per committee, all forwarded (superset rule, upper bound) | 252 KiB leaf, 358 KiB block | branch `pq` at `4aa9b2e` (2026-12-15; `b73c695`, 2026-11-26, for the rest); leanVM site, commit `29077b733` (2026-11-17) |
| `pq-orbit` | 8,192 / 32 = 256 | 2,408 | 1 | none | none; 256 signatures in the block | `specs/izar/` of consensus-specs, 2026-12-22 |
| `lean-devnet4` | 64 (every slot, 4 s) | 2,672 | 8 | 1 per subnet | 185 KiB | pq-devnet-4 call notes; leanSpec |
| `lean-limit` | 4,096 (every slot, 4 s) | 2,672 | 1 | 1 | 230 KiB | `VALIDATOR_REGISTRY_LIMIT` |
| `pq-dc-head` | about 512 (expected tickets, at most) | 3,633 | 1 (global `head_vote`) | none | - | EIP-8453 in branch `pq` at `4aa9b2e` |
| `pq-dc-fg` | 786,795 / 8 | 2,369 | 16 | 1 per subnet (**our placeholder**) | 252 KiB | EIP-8453 in branch `pq` (aggregation is a TODO) |

The PQ-Gasper aggregate is our SSZ count: 2,264-byte aggregator signature plus 158 bytes of wrapper and attestation
data (`PQ_GASPER_AGG_FIXED` = 2,422; it was 1,714 with the 1,556-byte signature of 7 December and 2,562 with the
2,404-byte signature of November), plus a 193-byte bitfield for a committee of 1,537, plus the proof: 260,663 bytes
with a 252 KiB proof.

The PQ-DC presets follow EIP-8453 as the branch `pq` has carried it since 2026-11-29 (`specs/_features/eip8453/`).
A head vote is a `HeadVoteMessage`: 8 + 41 + 2,264 + 1,320 = 3,633 bytes, the last 1,320 bytes a `VRFProof` (33 nodes of 40 bytes; 32 x 32 = 1,024 bytes
before). Head
votes come from a private ticket lottery with 512 expected tickets per slot (`HEAD_VOTE_COMMITTEE_SIZE`, "an
expectation, not a bound"); a validator with several tickets casts one vote, so 512 votes is an upper estimate. A
finality vote is a `SingleAttestation` of 8 + 8 + 81 + 2,264 + 8 = 2,369 bytes (2,629 and 1,661 bytes with the
1,556-byte signature of 7 December). The older branch `pq-dc` (2026-11-17)
had a head-vote committee of 1,024 members, votes of 2,453 bytes without a VRF proof and finality votes of 2,509 bytes;
the first version of this calculator printed 2.51 MB per slot for its head votes and 246.76 MB for its finality
votes.

## How to run

```text
python attestation_bandwidth.py --selftest
python attestation_bandwidth.py                          # all presets
python attestation_bandwidth.py --design pq-gasper --proof-kib 100
python attestation_bandwidth.py --design pq-gasper --validators 1000000
python attestation_bandwidth.py --design pq-gasper --copies 2
python attestation_bandwidth.py --design pq-orbit
python attestation_bandwidth.py --design pq-gasper --node-subnets 2 # two subnets per node, as today
python attestation_bandwidth.py --design pq-gasper --forwarded 1    # lower bound: one aggregate per committee
python attestation_bandwidth.py --design pq-gasper --best-only      # the abandoned rule of 2026-11-17/18
python attestation_bandwidth.py --design pq-gasper --sig-size 1556  # votes with the 7 December signature size
python attestation_bandwidth.py --design pq-gasper --sig-size 2404  # votes with the November signature size
```

Other options: `--subnets`, `--node-subnets`, `--aggregators`, `--slot`. All runs take under 0.1 s (measured: 62 ms for all
presets, including the start of Python). Outputs are in `results/`.

## Results

`python attestation_bandwidth.py --selftest` prints `selftest passed`. The self-test checks the PQ Orbit preset (256 votes, 616,448 bytes of votes a slot, a block of 579,765 bytes) and the BLS output against
Tables 21.3 and 21.4 (912 kB and 2,273 kB per slot for the home node, 2.12 Mbit/s, 7.4 GB and 18.4 GB moved
network-wide), the PQ-Gasper output with the current signature (2,408-byte votes, 59.2 MB, 3.70 MB per subnet,
14.80 MB uploaded for one subnet, 9.9 and 59.2 Mbit/s, 260,663-byte aggregates), the same with the 7 December size
(1,700-byte votes, 41.8 MB, 2.6 MB per subnet, 10.45 MB, 7.0 and 41.8 Mbit/s, 215,923-byte aggregates) and with the
November size (62.7 MB, 3.9 MB per subnet, 15.7 MB, 10.5 and 63 Mbit/s), the PQ-DC output (head votes 3,633 bytes,
1.86 MB, 7.44 MB uploaded, 4.96 Mbit/s; finality votes 2,369 bytes, 233 MB and 14.6 MB per subnet; and the 7 December
values 1.35 MB and 163 MB with 2,629- and 1,661-byte votes), the 6.25 MiB of the first post-quantum consensus-layer call (64 proofs of 100 KiB), and the number of
aggregates forwarded per committee (4 by default, 1 with `--forwarded 1`, 2.08 with `--best-only`). With
`--forwarded` or `--best-only` the `note:` line of the PQ-Gasper output names the rule set on the command line, and
with `--sig-size` it names the signature size.

Output of `python attestation_bandwidth.py` (MB = 10⁶ bytes; "node MB" = bytes the node uploads, with copies;
"moved GB" = bytes crossing all links of the network):

```text
== BLS today (Fulu, Chapter 21) ==
validators 786,795, voters/slot 24,587, subnets 64, per subnet 384, aggregators/subnet 16, slot 12 s, copies 4, node carries 2 subnet(s)
note: framed sizes 297 B and 555 B as in Chapter 21
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587       297        7.30       0.11     0.91      0.61        1.8       7.4
2 aggregates     1,024       555        0.57       0.01     2.27      1.52        4.5      18.4
3 block              1     3,310        0.00       0.00     0.01      0.01          -       0.1
one subnet x 4 copies: 0.46 MB/slot, 0.3 Mbit/s avg, 0.9 Mbit/s in 4 s
node total: 3.20 MB/slot, 2.13 Mbit/s avg
aggregates forwarded per subnet: 16.00; proof bytes produced per slot: 0.00 MiB

== PQ-Gasper (branch pq, Chapter 31) ==
validators 786,795, voters/slot 24,587, subnets 16, per subnet 1,537, aggregators/subnet 4, slot 12 s, copies 4, node carries 1 subnet(s)
note: superset rule, all 4 aggregates per committee forwarded (upper bound); signature 2,264 B (pq 4aa9b2e, 2026-12-15); leaf proof 252 KiB, block proof 358 KiB (reference values of the 22 December 2026 note, from the leanVM benchmarks)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587     2,408       59.21       3.70    14.80      9.87       59.2     120.1
2 aggregates        64   260,663       16.68       1.04    66.73     44.49      177.9     541.5
3 block              1   371,824        0.37       0.00     1.49      0.99          -      12.1
one subnet x 4 copies: 14.80 MB/slot, 9.9 Mbit/s avg, 59.2 Mbit/s in 2 s
node total: 83.02 MB/slot, 55.35 Mbit/s avg
aggregates forwarded per subnet: 4.00; proof bytes produced per slot: 15.75 MiB

== PQ Orbit (EIP-8558, scheduled for Izar) ==
validators 8,192, voters/slot 256, subnets 1, per subnet 256, aggregators/subnet 0, slot 12 s, copies 4, node carries 1 subnet(s)
note: core 7,168 + orbit 1,024; every node reads the one subnet; no aggregates; the block holds the 256 signatures of one slot
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes            256     2,408        0.62       0.62     2.47      1.64        9.9      20.0
3 block              1   579,765        0.58       0.00     2.32      1.55          -      18.8
one subnet x 4 copies: 2.47 MB/slot, 1.6 Mbit/s avg, 9.9 Mbit/s in 2 s
node total: 4.78 MB/slot, 3.19 Mbit/s avg

== lean pq-devnet-4 (8 subnets, 64 validators) ==
validators 64, voters/slot 64, subnets 8, per subnet 8, aggregators/subnet 1, slot 4 s, copies 4, node carries 1 subnet(s)
note: 1 validator per node assumed; proof 185 KiB (smallest measured, gen-1)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes             64     2,672        0.17       0.02     0.09      0.17        0.9       0.0
2 aggregates         8   189,578        1.52       0.19     6.07     12.13       60.7       0.4
3 block              1   235,520        0.24       0.00     0.94      1.88          -       0.1
one subnet x 4 copies: 0.09 MB/slot, 0.2 Mbit/s avg, 0.9 Mbit/s in 0.8 s
node total: 7.09 MB/slot, 14.19 Mbit/s avg
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 1.45 MiB

== lean spec limit (4,096 validators, 1 global vote topic) ==
validators 4,096, voters/slot 4,096, subnets 1, per subnet 4,096, aggregators/subnet 1, slot 4 s, copies 4, node carries 1 subnet(s)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes          4,096     2,672       10.94      10.94    43.78     87.56      437.8     179.3
2 aggregates         1   236,169        0.24       0.24     0.94      1.89        9.4       3.9
3 block              1   235,520        0.24       0.00     0.94      1.88          -       3.9
one subnet x 4 copies: 43.78 MB/slot, 87.6 Mbit/s avg, 437.8 Mbit/s in 0.8 s
node total: 45.66 MB/slot, 91.33 Mbit/s avg
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 0.22 MiB

== PQ-DC head votes (EIP-8453, branch pq) ==
validators 512, voters/slot 512, subnets 1, per subnet 512, aggregators/subnet 0, slot 12 s, copies 4, node carries 1 subnet(s)
note: at most about 512 votes (expected tickets) on one global topic, no aggregation stage; block bytes not computed
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes            512     3,633        1.86       1.86     7.44      4.96       29.8      60.4
3 block              1         0        0.00       0.00     0.00      0.00          -       0.0
one subnet x 4 copies: 7.44 MB/slot, 5.0 Mbit/s avg, 29.8 Mbit/s in 2 s
node total: 7.44 MB/slot, 4.96 Mbit/s avg

== PQ-DC finality votes (EIP-8453, branch pq) ==
validators 786,795, voters/slot 98,349, subnets 16, per subnet 6,147, aggregators/subnet 1, slot 12 s, copies 4, node carries 1 subnet(s)
note: no deadline (window = slot); aggregation is a TODO in EIP-8453: 1 aggregate per subnet per slot is OUR placeholder
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         98,349     2,369      232.99      14.56    58.25     38.83       38.8     472.7
2 aggregates        16   261,239        4.18       0.26    16.72     11.15       11.1     135.7
3 block              1   366,592        0.37       0.00     1.47      0.98          -      11.9
one subnet x 4 copies: 58.25 MB/slot, 38.8 Mbit/s avg, 38.8 Mbit/s in 12 s
node total: 76.43 MB/slot, 50.96 Mbit/s avg
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 3.94 MiB
```

What the numbers mean:

- **BLS.** The output reproduces Chapter 21: the home node uploads about 0.9 MB of votes and 2.3 MB of aggregates
  per slot, 2.1 Mbit/s on average. The aggregate stage moves 2.5 times the bytes of the vote stage network-wide.
- **PQ-Gasper.** One subnet, which is what a node carries in the `pq` branch: 14.80 MB uploaded per slot, 9.9 Mbit/s on
  average, 59.2 Mbit/s if the votes must leave in 2 s. With two subnets (`--node-subnets 2`,
  `results/pq_gasper_2subnets.txt`) a node uploads 29.6 MB, 19.7 Mbit/s, 99 % of the home node's 20 Mbit/s uplink, and
  118.4 Mbit/s in 2 s. The aggregate stage is larger than the vote stage (from 1.1 to 4.5 times it, from one to four
  aggregates per committee): with 252 KiB proofs, 64 proofs are 15.75 MiB per slot, not the 6.25 MiB that the call
  estimated with 100 KiB proofs (`results/pq_gasper_100kib.txt`). With all 4 aggregates per committee forwarded, a node
  uploads about 66.7 MB of proofs per slot with 4 copies; with one per committee (`--forwarded 1`), about 16.7 MB. The
  abandoned "only the best" rule (`--best-only`, 2.08 of 4 aggregates per committee on average) gave about 35 MB.
- **PQ Orbit (scheduled for Izar).** 256 votes of 2,408 bytes: 2.47 MB uploaded per slot, 1.6 Mbit/s on average and
  9.9 Mbit/s if the votes leave in 2 s. The block adds 0.58 MB (2.32 MB uploaded). In all 4.78 MB and 3.2 Mbit/s for
  votes and block, against 3.20 MB and 2.1 Mbit/s for votes, aggregates and block today (`results/pq_orbit.txt`).
  Our arithmetic with the calculator's averages; it is not a measurement.
- **Lean devnet-4.** With 64 validators the votes are tiny; the proofs dominate (8 proofs, 6 MB per node per 4 s
  slot with 4 copies). At the specification limit of 4,096 validators on one global vote topic, the votes alone need
  87.6 Mbit/s on average.
- **PQ-DC (EIP-8453).** Head votes: at most about 512 votes of 3,633 bytes, 1.86 MB, 7.44 MB uploaded, 5.0 Mbit/s
  (1.35 MB and 5.38 MB with the 7 December size). Finality votes: 233 MB and 14.6 MB per subnet (163 MB and 10.2 MB with
  the 7 December size); a node on two subnets would upload 116 MB per slot (78 Mbit/s) if raw votes were gossiped like
  today's, which is why they must reach an aggregator in few hops.

## What to try next

- `--copies 2`: the effect of perfect duplicate suppression for large messages (IDONTWANT or coded broadcast). The
  PQ-Gasper vote stage halves to 4.9 Mbit/s (`results/pq_gasper_2copies.txt`).
- `--sig-size 1200` (a sub-MTU signature like the 1.17 KiB instance of EIP-8292, or the sub-MTU leanXMSS set of about
  1,200 bytes discussed on 4 December 2026): votes of 1,344 bytes, the vote stage falls to 56 % of today's 2,408;
  the aggregate stage does not move.
- `--sig-size 1556`: the vote stage of 7 December, 0.71 times today's (`results/pq_gasper_sig1556.txt`);
  `--sig-size 2404`: the November drafts, 1.06 times today's (`results/pq_gasper_sig2404.txt`).
- `--proof-kib 209`: the proof of 17 November instead of the 252 KiB reference; `--proof-kib 100` gives the call's 6.25 MiB.
- `--subnets 64 --design pq-gasper`: votes per subnet fall to 384, but proofs per slot rise to 256.
- `--validators 1000000`: the design assumption; every vote-stage number grows by 27 %.

## Limits

This is arithmetic, not a simulation. It does not model propagation delay, mesh structure, peer scoring, the
order in which aggregates arrive, or the time that proving takes. The copy factor is a single average; real
duplicates depend on message size, IDONTWANT and timing. The PQ-DC finality-vote aggregation is a placeholder,
because EIP-8453 leaves it as a TODO. The PQ-DC head-vote count is the expected number of tickets, not a count of
distinct voters. Lean devnet node counts are assumed (one validator per node).

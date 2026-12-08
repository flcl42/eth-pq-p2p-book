# attestation-bandwidth: the attestation pipeline as arithmetic

## Question

How many messages and bytes does each stage of an attestation pipeline put on the network in one slot - for the
whole network, for one subnet and for one node - and what upload rate does a node need, on average and in the
burst before a deadline? The script answers this for today's BLS pipeline (Chapter 21), PQ-Gasper and PQ-DC
(Chapter 31) and the lean devnet layout (Chapters 29, 30), and is the source of the tables in Chapter 28.

## Model

Three stages per slot: (1) votes on subnets or on one global topic, (2) aggregates on a global topic that every
node reads, (3) the attestation bytes of the next block. Each number is a product of the inputs; nothing is
simulated.

- `copies`: copies of each message that a node uploads (and receives). Default 4, the book's working value for a
  gossipsub mesh of degree 8 (Chapter 19).
- A node carries every message of the vote subnets it is on (`node_subnets`, the backbone: 2 in the beacon-chain
  presets) and every message of a global topic.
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
- Signature size: the PQ presets use the leanXMSS signature of the branch `pq` since commit `67c1688`
  (2026-12-07), 1,556 bytes (`XMSS_SIGNATURE_SIZE`). The November drafts, and the first version of this README, used
  2,404 bytes. `--sig-size N` replaces the signature inside each vote; the aggregator's own signature inside an
  aggregate keeps the preset's size. The leanXMSS parameters are "not the definitive parameter set" (leanVM README,
  7 December 2026), so the size may change again.

Presets and where their constants come from:

| Preset | Voters per slot | Vote bytes | Subnets | Aggregators | Proof | Source |
|---|---|---|---|---|---|---|
| `bls` | 786,795 / 32 | 240 SSZ, 297 framed | 64 | 16 per committee | none (96 B signature) | Chapter 21 |
| `pq-gasper` | 786,795 / 32 | 1,700 (2,548 with 2,404-byte signatures) | 16 | 4 per committee, all forwarded (superset rule, upper bound) | 209 KiB leaf, 303 KiB block | branch `pq` at `67c1688` (2026-12-07; `b73c695`, 2026-11-26, for the rest); leanVM site, commit `29077b733` (2026-11-17) |
| `lean-devnet4` | 64 (every slot, 4 s) | 2,672 | 8 | 1 per subnet | 185 KiB | pq-devnet-4 call notes; leanSpec |
| `lean-limit` | 4,096 (every slot, 4 s) | 2,672 | 1 | 1 | 230 KiB | `VALIDATOR_REGISTRY_LIMIT` |
| `pq-dc-head` | about 512 (expected tickets, at most) | 2,629 | 1 (global `head_vote`) | none | - | EIP-8453 in branch `pq` at `67c1688` |
| `pq-dc-fg` | 786,795 / 8 | 1,661 | 16 | 1 per subnet (**our placeholder**) | 209 KiB | EIP-8453 in branch `pq` (aggregation is a TODO) |

The PQ-Gasper aggregate is our SSZ count: 1,556-byte aggregator signature plus 158 bytes of wrapper and attestation
data (`PQ_GASPER_AGG_FIXED` = 1,714; it was 2,562 with the 2,404-byte signature), plus a 193-byte bitfield for a
committee of 1,537, plus the proof: 215,923 bytes with a 209 KiB proof.

The PQ-DC presets follow EIP-8453 as the branch `pq` has carried it since 2026-11-29 (`specs/_features/eip8453/`).
A head vote is a `HeadVoteMessage`: 8 + 41 + 1,556 + 1,024 = 2,629 bytes, the last 1,024 bytes a `VRFProof`. Head
votes come from a private ticket lottery with 512 expected tickets per slot (`HEAD_VOTE_COMMITTEE_SIZE`, "an
expectation, not a bound"); a validator with several tickets casts one vote, so 512 votes is an upper estimate. A
finality vote is a `SingleAttestation` of 8 + 8 + 81 + 1,556 + 8 = 1,661 bytes. The older branch `pq-dc` (2026-11-17)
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
python attestation_bandwidth.py --design pq-gasper --forwarded 1    # lower bound: one aggregate per committee
python attestation_bandwidth.py --design pq-gasper --best-only      # the abandoned rule of 2026-11-17/18
python attestation_bandwidth.py --design pq-gasper --sig-size 2404  # votes with the November signature size
```

Other options: `--subnets`, `--aggregators`, `--slot`. All runs take under 0.1 s (measured: 62 ms for all
presets, including the start of Python). Outputs are in `results/`.

## Results

`python attestation_bandwidth.py --selftest` prints `selftest passed`. The self-test checks the BLS output against
Tables 21.3 and 21.4 (912 kB and 2,273 kB per slot for the home node, 2.12 Mbit/s, 7.4 GB and 18.4 GB moved
network-wide), the PQ-Gasper output against Chapter 31 and Table 28.2 (1,700-byte votes, 41.8 MB, 2.6 MB per subnet,
10.45 MB uploaded for one subnet, 7.0 and 41.8 Mbit/s, 215,923-byte aggregates), the same with `--sig-size 2404`
against the November figures (62.7 MB, 3.9 MB per subnet, 15.7 MB, 10.5 and 63 Mbit/s), the PQ-DC output against
Chapter 31 (head votes 2,629 bytes, 1.35 MB, 5.38 MB uploaded, 3.59 Mbit/s; finality votes 1,661 bytes, 163 MB and
10.2 MB per subnet), the 6.25 MiB of the first post-quantum consensus-layer call (64 proofs of 100 KiB), and the number of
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
aggregates forwarded per subnet: 16.00; proof bytes produced per slot: 0.00 MiB

== PQ-Gasper (branch pq, Chapter 31) ==
validators 786,795, voters/slot 24,587, subnets 16, per subnet 1,537, aggregators/subnet 4, slot 12 s, copies 4, node carries 2 subnet(s)
note: superset rule, all 4 aggregates per committee forwarded (upper bound); signature 1,556 B (pq 67c1688, 2026-12-07); leaf proof 209 KiB, block proof 303 KiB (leanVM 29077b733, 2026-11-17)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587     1,700       41.80       2.61    20.90     13.93       83.6     169.6
2 aggregates        64   215,923       13.82       0.86    55.28     36.85      147.4     448.6
3 block              1   315,504        0.32       0.00     1.26      0.84          -      10.2
one subnet x 4 copies: 10.45 MB/slot, 7.0 Mbit/s avg, 41.8 Mbit/s in 2 s
aggregates forwarded per subnet: 4.00; proof bytes produced per slot: 13.06 MiB

== lean pq-devnet-4 (8 subnets, 64 validators) ==
validators 64, voters/slot 64, subnets 8, per subnet 8, aggregators/subnet 1, slot 4 s, copies 4, node carries 1 subnet(s)
note: 1 validator per node assumed; proof 185 KiB (smallest measured, gen-1)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes             64     2,672        0.17       0.02     0.09      0.17        0.9       0.0
2 aggregates         8   189,578        1.52       0.19     6.07     12.13       60.7       0.4
3 block              1   235,520        0.24       0.00     0.94      1.88          -       0.1
one subnet x 4 copies: 0.09 MB/slot, 0.2 Mbit/s avg, 0.9 Mbit/s in 0.8 s
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 1.45 MiB

== lean spec limit (4,096 validators, 1 global vote topic) ==
validators 4,096, voters/slot 4,096, subnets 1, per subnet 4,096, aggregators/subnet 1, slot 4 s, copies 4, node carries 1 subnet(s)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes          4,096     2,672       10.94      10.94    43.78     87.56      437.8     179.3
2 aggregates         1   236,169        0.24       0.24     0.94      1.89        9.4       3.9
3 block              1   235,520        0.24       0.00     0.94      1.88          -       3.9
one subnet x 4 copies: 43.78 MB/slot, 87.6 Mbit/s avg, 437.8 Mbit/s in 0.8 s
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 0.22 MiB

== PQ-DC head votes (EIP-8453, branch pq) ==
validators 512, voters/slot 512, subnets 1, per subnet 512, aggregators/subnet 0, slot 12 s, copies 4, node carries 1 subnet(s)
note: at most about 512 votes (expected tickets) on one global topic, no aggregation stage; block bytes not computed
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes            512     2,629        1.35       1.35     5.38      3.59       21.5      43.7
3 block              1         0        0.00       0.00     0.00      0.00          -       0.0
one subnet x 4 copies: 5.38 MB/slot, 3.6 Mbit/s avg, 21.5 Mbit/s in 2 s

== PQ-DC finality votes (EIP-8453, branch pq) ==
validators 786,795, voters/slot 98,349, subnets 16, per subnet 6,147, aggregators/subnet 1, slot 12 s, copies 4, node carries 2 subnet(s)
note: no deadline (window = slot); aggregation is a TODO in EIP-8453: 1 aggregate per subnet per slot is OUR placeholder
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         98,349     1,661      163.36      10.21    81.68     54.45       54.5     662.8
2 aggregates        16   216,499        3.46       0.22    13.86      9.24        9.2     112.4
3 block              1   310,272        0.31       0.00     1.24      0.83          -      10.1
one subnet x 4 copies: 40.84 MB/slot, 27.2 Mbit/s avg, 27.2 Mbit/s in 12 s
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 3.27 MiB
```

What the numbers mean:

- **BLS.** The output reproduces Chapter 21: the home node uploads about 0.9 MB of votes and 2.3 MB of aggregates
  per slot, 2.1 Mbit/s on average. The aggregate stage moves 2.5 times the bytes of the vote stage network-wide.
- **PQ-Gasper.** One subnet alone reproduces Chapter 31 (10.45 MB, 7.0 Mbit/s, 41.8 Mbit/s in 2 s). A node on the
  usual two backbone subnets doubles this: 20.9 MB per slot, 13.9 Mbit/s on average, about 70 % of the home node's
  20 Mbit/s uplink before any aggregate arrives, and 83.6 Mbit/s if the votes must leave in 2 s. With the 2,404-byte
  signatures of November (`results/pq_gasper_sig2404.txt`) the same node uploaded 31.3 MB, 20.9 Mbit/s on average,
  more than the whole uplink. The aggregate stage is now of the same order as the vote stage or larger (between 0.66
  and 2.6 times it, from one to four aggregates per committee): with 209 KiB proofs, 64 proofs are 13.1 MiB per slot,
  not the 6.25 MiB that the call estimated with 100 KiB proofs (`results/pq_gasper_100kib.txt`). With all 4
  aggregates per committee forwarded, a node uploads about 55.3 MB of proofs per slot with 4 copies; with one per
  committee (`--forwarded 1`), about 13.8 MB. The abandoned "only the best" rule (`--best-only`, 2.08 of 4 aggregates
  per committee on average) gave about 29 MB.
- **Lean devnet-4.** With 64 validators the votes are tiny; the proofs dominate (8 proofs, 6 MB per node per 4 s
  slot with 4 copies). At the specification limit of 4,096 validators on one global vote topic, the votes alone need
  87.6 Mbit/s on average.
- **PQ-DC (EIP-8453).** Head votes reproduce Chapter 31 (at most about 512 votes of 2,629 bytes, 1.35 MB, 5.38 MB
  uploaded, 3.6 Mbit/s). Finality votes reproduce 163 MB and 10.2 MB per subnet; a node on two subnets would upload
  82 MB per slot (54 Mbit/s) if raw votes were gossiped like today's, which is why they must reach an aggregator in few
  hops.

## What to try next

- `--copies 2`: the effect of perfect duplicate suppression for large messages (IDONTWANT or coded broadcast). The
  PQ-Gasper vote stage halves to 7.0 Mbit/s for two subnets (`results/pq_gasper_2copies.txt`).
- `--sig-size 1200` (a sub-MTU signature like the 1.17 KiB instance of EIP-8292, or the sub-MTU leanXMSS set of about
  1,200 bytes discussed on 4 December 2026): the vote stage falls by about a fifth against 1,556 bytes; the aggregate
  stage does not move.
- `--sig-size 2404`: the vote stage of the November drafts, 1.5 times today's (`results/pq_gasper_sig2404.txt`).
- `--subnets 64 --design pq-gasper`: votes per subnet fall to 384, but proofs per slot rise to 256.
- `--validators 1000000`: the design assumption; every vote-stage number grows by 27 %.

## Limits

This is arithmetic, not a simulation. It does not model propagation delay, mesh structure, peer scoring, the
order in which aggregates arrive, or the time that proving takes. The copy factor is a single average; real
duplicates depend on message size, IDONTWANT and timing. The PQ-DC finality-vote aggregation is a placeholder,
because EIP-8453 leaves it as a TODO. The PQ-DC head-vote count is the expected number of tickets, not a count of
distinct voters. Lean devnet node counts are assumed (one validator per node).

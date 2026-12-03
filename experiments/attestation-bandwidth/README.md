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
  bytes without framing, as Chapter 31 does; framing adds about 57 bytes (about 2 %) per vote.

Presets and where their constants come from:

| Preset | Voters per slot | Vote bytes | Subnets | Aggregators | Proof | Source |
|---|---|---|---|---|---|---|
| `bls` | 786,795 / 32 | 240 SSZ, 297 framed | 64 | 16 per committee | none (96 B signature) | Chapter 21 |
| `pq-gasper` | 786,795 / 32 | 2,548 | 16 | 4 per committee, all forwarded (superset rule, upper bound) | 209 KiB leaf, 303 KiB block | branch `pq` at `b73c695` (2026-11-26); leanVM site, commit `29077b733` (2026-11-17) |
| `lean-devnet4` | 64 (every slot, 4 s) | 2,672 | 8 | 1 per subnet | 185 KiB | pq-devnet-4 call notes; leanSpec |
| `lean-limit` | 4,096 (every slot, 4 s) | 2,672 | 1 | 1 | 230 KiB | `VALIDATOR_REGISTRY_LIMIT` |
| `pq-dc-head` | 1,024 | 2,453 | 1 (global `head_vote`) | none | - | branch `pq-dc` |
| `pq-dc-fg` | 786,795 / 8 | 2,509 | 16 | 1 per subnet (**our placeholder**) | 209 KiB | branch `pq-dc` (aggregation is a TODO) |

The PQ-Gasper aggregate is our SSZ count: 2,404-byte aggregator signature plus about 158 bytes of wrapper and
attestation data, plus a 193-byte bitfield for a committee of 1,537, plus the proof.

## How to run

```text
python attestation_bandwidth.py --selftest
python attestation_bandwidth.py                          # all presets
python attestation_bandwidth.py --design pq-gasper --proof-kib 100
python attestation_bandwidth.py --design pq-gasper --validators 1000000
python attestation_bandwidth.py --design pq-gasper --copies 2
python attestation_bandwidth.py --design pq-gasper --forwarded 1    # lower bound: one aggregate per committee
python attestation_bandwidth.py --design pq-gasper --best-only      # the abandoned rule of 2026-11-17/18
```

Other options: `--sig-size`, `--subnets`, `--aggregators`, `--slot`. All runs take under 0.1 s (measured: 79 ms for
all presets). Outputs are in `results/`.

## Results

`python attestation_bandwidth.py --selftest` prints `selftest passed`. The self-test checks the BLS output against
Tables 21.3 and 21.4 (912 kB and 2,273 kB per slot for the home node, 2.12 Mbit/s, 7.4 GB and 18.4 GB moved
network-wide), the PQ-Gasper output against Section 31.4.5 (62.7 MB, 3.9 MB per subnet, 15.7 MB uploaded for one
subnet, 10.5 and 63 Mbit/s), the PQ-DC output against Section 31.5.2 (2.5 MB, 10 MB, 6.7 Mbit/s; 246 MB and 15.4 MB
per subnet), the 6.25 MiB of the first post-quantum consensus-layer call (64 proofs of 100 KiB), and the number of
aggregates forwarded per committee (4 by default, 1 with `--forwarded 1`, 2.08 with `--best-only`). With
`--forwarded` or `--best-only` the `note:` line of the PQ-Gasper output names the rule set on the command line.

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
note: superset rule, all 4 aggregates per committee forwarded (upper bound); leaf proof 209 KiB, block proof 303 KiB (leanVM 29077b733, 2026-11-17)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587     2,548       62.65       3.92    31.32     20.88      125.3     254.2
2 aggregates        64   216,771       13.87       0.87    55.49     37.00      148.0     450.3
3 block              1   315,504        0.32       0.00     1.26      0.84          -      10.2
one subnet x 4 copies: 15.66 MB/slot, 10.4 Mbit/s avg, 62.6 Mbit/s in 2 s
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

== PQ-DC head votes (branch pq-dc) ==
validators 1,024, voters/slot 1,024, subnets 1, per subnet 1,024, aggregators/subnet 0, slot 12 s, copies 4, node carries 1 subnet(s)
note: 1,024 votes on one global topic, no aggregation stage; block bytes not computed (HeadVote entries + shared proof)
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes          1,024     2,453        2.51       2.51    10.05      6.70       40.2      81.5
3 block              1         0        0.00       0.00     0.00      0.00          -       0.0
one subnet x 4 copies: 10.05 MB/slot, 6.7 Mbit/s avg, 40.2 Mbit/s in 2 s

== PQ-DC finality votes (branch pq-dc) ==
validators 786,795, voters/slot 98,349, subnets 16, per subnet 6,147, aggregators/subnet 1, slot 12 s, copies 4, node carries 2 subnet(s)
note: no deadline (window = slot); aggregation is a TODO in the branch: 1 aggregate per subnet per slot is OUR placeholder
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         98,349     2,509      246.76      15.42   123.38     82.25       82.3    1001.2
2 aggregates        16   217,347        3.48       0.22    13.91      9.27        9.3     112.9
3 block              1   310,272        0.31       0.00     1.24      0.83          -      10.1
one subnet x 4 copies: 61.69 MB/slot, 41.1 Mbit/s avg, 41.1 Mbit/s in 12 s
aggregates forwarded per subnet: 1.00; proof bytes produced per slot: 3.27 MiB
```

What the numbers mean:

- **BLS.** The output reproduces Chapter 21: the home node uploads about 0.9 MB of votes and 2.3 MB of aggregates
  per slot, 2.1 Mbit/s on average. The aggregate stage moves 2.5 times the bytes of the vote stage network-wide.
- **PQ-Gasper.** One subnet alone reproduces Chapter 31 (15.66 MB, 10.4 Mbit/s, 62.6 Mbit/s in 2 s). A node on the
  usual two backbone subnets doubles this: 31.3 MB per slot, 20.9 Mbit/s on average, more than the home node's
  20 Mbit/s uplink before any aggregate arrives. The aggregate stage is now of the same order as the vote stage
  (between 0.44 and 1.8 times it, from one to four aggregates per committee): with
  209 KiB proofs, 64 proofs are 13.1 MiB per slot, not the 6.25 MiB that the call estimated with 100 KiB proofs
  (`results/pq_gasper_100kib.txt`). With all 4 aggregates per committee forwarded, a node uploads about 55.5 MB of
  proofs per slot with 4 copies; with one per committee (`--forwarded 1`), about 13.9 MB. The abandoned "only the
  best" rule (`--best-only`, 2.08 of 4 aggregates per committee on average) gave about 29 MB.
- **Lean devnet-4.** With 64 validators the votes are tiny; the proofs dominate (8 proofs, 6 MB per node per 4 s
  slot with 4 copies). At the specification limit of 4,096 validators on one global vote topic, the votes alone need
  87.6 Mbit/s on average.
- **PQ-DC.** Head votes reproduce Chapter 31 (2.5 MB, 10 MB uploaded, 6.7 Mbit/s). Finality votes reproduce
  246 MB and 15.4 MB per subnet; a node on two subnets would upload 123 MB per slot (82 Mbit/s) if raw votes were
  gossiped like today's, which is why they must reach an aggregator in few hops.

## What to try next

- `--copies 2`: the effect of perfect duplicate suppression for large messages (IDONTWANT or coded broadcast). The
  PQ-Gasper vote stage halves to 10.4 Mbit/s for two subnets (`results/pq_gasper_2copies.txt`).
- `--sig-size 1200` (a sub-MTU signature like the 1.17 KiB instance of EIP-8292): the vote stage falls by about half.
- `--subnets 64 --design pq-gasper`: votes per subnet fall to 384, but proofs per slot rise to 256.
- `--validators 1000000`: the design assumption; every vote-stage number grows by 27 %.

## Limits

This is arithmetic, not a simulation. It does not model propagation delay, mesh structure, peer scoring, the
order in which aggregates arrive, or the time that proving takes. The copy factor is a single average; real
duplicates depend on message size, IDONTWANT and timing. The PQ-DC finality-vote aggregation is a placeholder,
because the branch leaves it as a TODO. Lean devnet node counts are assumed (one validator per node).

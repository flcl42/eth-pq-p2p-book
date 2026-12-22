# Devnets 2-4 networking report

Between December 8 and 12 ethpandaops launched three devnets, one after another on the same hosts, to test performance of gossipsub vs woof with and without announce & pull mechanisms: https://notes.ethereum.org/@ethpandaops/pq-devnet-2 

This report summarizes the findings.

Network setup:

All three devnets used the same hosts and validator layout. Only the aggregate proof transport changed.

| Devnet | Aggregate proof transport | Genesis (UTC) |
|---|---|---|
| [pq-devnet-2](https://notes.ethereum.org/@ethpandaops/pq-devnet-2) | GossipSub (baseline) | Dec 8, 10:30 |
| [pq-devnet-3](https://notes.ethereum.org/@ethpandaops/pq-devnet-3) | WOOF over Waggle, `PUSH_PHASE` 250 ms, `REQUEST_DELAY` 100 ms | Dec 10, 10:00 |
| [pq-devnet-4](https://notes.ethereum.org/@ethpandaops/pq-devnet-4) | WOOF + announce and pull, `PUSH_PHASE` 0 ms, `REQUEST_DELAY` 0 ms | Dec 12, 09:00 |

**Node classes.** 65,536 validators on 182 validator nodes, plus 7 nodes without validators, 189 beacon nodes in total. Every execution client is geth.

| Class | Nodes | Validators per node | Custody groups | Down / up | Added latency |
|---|:-:|:-:|:-:|:-:|:-:|
| Supernode | 127 | 500 (one node 416) | 128 | 1 Gbit / 1 Gbit | none |
| Large | 30 | 64 | 64 | 100 / 50 Mbit | 15 ± 5 ms |
| Small | 25 | 8 | 8 | 50 / 15 Mbit | 40 ± 10 ms |

**Committee rotation.** Every slot has 2,048 attesters (65,536 validators over 32 slots). `X_COMMITTEE_COUNTS = [1, 2, 4, 8, 16]` splits them into 1, 2, 4, 8 or 16 committees per slot, switching every 8 epochs, so one full cycle takes 40 epochs (about 4.3 hours) and then repeats. Each committee produces its own aggregate proof, so a slot carries 1 to 16 proofs while the number of attestations stays the same. A proof shrinks only from about 213 KB (2,048 signers) to about 175 KB (128 signers), so proof bytes per slot grow about 13× from 1 to 16 committees. All three devnets used the same rotation.

## Number of aggregations per slot

Each committee has 4 aggregators, but an aggregator skips its broadcast if it has already received an aggregate that covers all its attesters. The table shows how many aggregates were actually broadcast per slot (per committee in brackets), averaged over all slots of each run in which every committee published.

| Committees per slot | Max | pq-devnet-2 (GossipSub) | pq-devnet-3 (WOOF) | pq-devnet-4 (WOOF + A&P) |
|:-:|:-:|:-:|:-:|:-:|
| 1 | 4 | 1.5 (1.51) | 1.7 (1.67) | 1.8 (1.79) |
| 2 | 8 | 2.7 (1.36) | 2.9 (1.46) | 3.1 (1.57) |
| 4 | 16 | 4.7 (1.18) | 6.8 (1.70) | 6.4 (1.59) |
| 8 | 32 | 9.3 (1.16) | 15.8 (1.97) | 13.8 (1.72) |
| 16 | 64 | 19.2 (1.20) | 34.4 (2.15) | 32.2 (2.01) |

Aggregators are sampled from each committee by effective balance, and supernodes 96.8% of validators, so supernodes sent 95–96% of all aggregates on every devnet. The four aggregators of a committee broadcast 0.6 s apart, and a later aggregator skips its broadcast only if it already holds an aggregate that covers all its attesters. At 16 committees per slot, supernodes held the first aggregate of a committee within 0.6 s of its broadcast in 97% of cases with GossipSub, but only in 22% with WOOF and 31% with WOOF + announce and pull.

**The devnets did not cover the worst case**, in which all 4 aggregators of every committee broadcast (the Max column), creating much more traffic.

## Aggregate propagation

Time from the first broadcast of a committee's aggregate until a node holds (has verified) an aggregate of that committee: 95th percentile over all committees and nodes of each class, in seconds, supernode / large / small. A node that did not hold an aggregate of the committee within 24 s counts as >24 s; a node counts for an epoch only if it verified at least one aggregate in that epoch, so offline nodes are left out.

| Committees per slot | pq-devnet-2 (GossipSub) | pq-devnet-3 (WOOF) | pq-devnet-4 (WOOF + A&P) |
|:-:|:-:|:-:|:-:|
| 1 | **0.5** / **1.0** / 1.7 | 0.8 / **1.0** / **1.5** | 0.9 / 1.1 / **1.5** |
| 2 | **0.4** / **0.9** / **1.6** | 1.0 / 1.2 / 2.1 | 0.9 / 1.1 / **1.6** |
| 4 | **0.4** / **1.0** / 2.2 | 1.5 / 1.9 / 8.5 | 0.9 / 1.2 / **1.9** |
| 8 | **0.5** / **1.2** / 3.9 | 4.7 / 4.5 / >24 | 1.1 / 1.4 / **2.7** |
| 16 | **0.5** / **1.9** / 12.3 | 6.2 / 8.1 / >24 | 2.9 / 4.3 / **6.9** |

On pq-devnet-3, small nodes held an aggregate within 24 s for 94% of committees at 8 committees per slot and 85% at 16.

The same 95th percentile with Lodestar, Nimbus and Prysm nodes left out as receivers, following a finding by vladimir_ea (their aggregates still count as broadcasts):

| Committees per slot | pq-devnet-2 (GossipSub) | pq-devnet-3 (WOOF) | pq-devnet-4 (WOOF + A&P) |
|:-:|:-:|:-:|:-:|
| 1 | **0.5** / **0.8** / 1.5 | 0.6 / 0.9 / **1.3** | 0.8 / 1.0 / **1.3** |
| 2 | **0.4** / **0.7** / **1.3** | 0.9 / 1.2 / 2.1 | 0.8 / 1.0 / **1.3** |
| 4 | **0.4** / **0.7** / 1.6 | 1.1 / 2.8 / >24 | 0.9 / 1.0 / **1.4** |
| 8 | **0.4** / **0.9** / 3.3 | 1.4 / >24 / >24 | 1.1 / 1.2 / **1.5** |
| 16 | **0.5** / 1.5 / 15.8 | 1.4 / 4.7 / 12.6 | 1.2 / **1.3** / **2.6** |

## Small nodes uplink congestion

Each small node's upload is shaped to 15 Mbit/s. The table shows the share of 1-second intervals in which a small node sent at least 95% of that limit (14.25 Mbit/s), over all 25 small nodes and the whole run.

| Committees per slot | pq-devnet-2 (GossipSub) | pq-devnet-3 (WOOF) | pq-devnet-4 (WOOF + A&P) |
|:-:|:-:|:-:|:-:|
| 1 | 25% | **23%** | 24% |
| 2 | 28% | **25%** | **25%** |
| 4 | 35% | 32% | **27%** |
| 8 | 46% | 51% | **32%** |
| 16 | 51% | 63% | **49%** |

## Small nodes downlink congestion

Each small node's download is shaped to 50 Mbit/s. The table shows the share of 1-second intervals in which a small node received at least 95% of that limit (47.5 Mbit/s), over all 25 small nodes and the whole run.

| Committees per slot | pq-devnet-2 (GossipSub) | pq-devnet-3 (WOOF) | pq-devnet-4 (WOOF + A&P) |
|:-:|:-:|:-:|:-:|
| 1 | **2%** | 3% | 3% |
| 2 | **3%** | 4% | 5% |
| 4 | **4%** | **4%** | 5% |
| 8 | 7% | **5%** | **5%** |
| 16 | 13% | 12% | **8%** |

## Conclusion

Of the three transports as tested, WOOF with announce and pull (pq-devnet-4) is the safest for the network as a whole. At 16 committees per slot it delivered an aggregate to small nodes within 6.9 s at the 95th percentile (GossipSub 12.3 s, WOOF more than 24 s) and left the small nodes' uplink saturated for the smallest share of time (49% of seconds, against 51% and 63%).

GossipSub is the fastest among supernodes (95th percentile 0.5 s against 2.9 s), but its small nodes needed 12.3 s at 16 committees per slot.

WOOF without announce and pull is the least safe: from 2 committees per slot it is slower than GossipSub for every node class, and for small nodes its 95th percentile exceeds 24 s from 8 committees per slot.

---

## Appendix A: Simulations with higher requests per peer

EIP-8529 lets a node keep at most one chunk request per aggregate outstanding to each peer (`MAX_REQUESTS_PER_PEER = 1`). We simulated raising this limit to 16 on supernodes only, while large and small nodes stayed at 1.

The simulation ran in Shadow with 182 hosts in the devnets' class mix (127 supernodes, 30 large and 25 small nodes) on a full mesh. Aggregates used WOOF with announce and pull, announcing to 6 peers every 50 ms. There were 16 committees per slot, each with 4 aggregators publishing 600 ms apart, and every aggregate was a 174.6 KB proof split into 64 chunks. We ran 3 seeds over slots 2–6, giving 240 samples per aggregator position. Proof verification time and attestation traffic were not modelled.

Share of aggregators holding the first aggregator's complete proof by their own publication time:

| Aggregator (deadline) | k = 1 | k = 16 on supernodes |
|:-:|:-:|:-:|
| 2nd (+600 ms) | 30.8% | 51.7% |
| 3rd (+1200 ms) | 97.1% | 97.5% |
| 4th (+1800 ms) | 100% | 99.6% |

## Appendix B: Simulations with erasure coding and withholding peers

We also simulated WOOF with announce and pull with erasure coding. Each proof was extended with Reed-Solomon to 128 chunks of 2,729 B, and any 64 of them rebuild it. Without coding, a node needs all 64 original chunks. A share of the nodes withheld: they announced and requested chunks but never pushed or served any.

The simulation ran 3,712 hosts (2,590 supernodes, 612 large and 510 small nodes), each with 200 random peers, announcing to 6 peers every 50 ms, with 16 committees per slot and 4 aggregators each. It used 1 seed and 2 slots. Withholders were drawn from nodes that did not aggregate, and they are left out of the statistics. Every honest node received every proof, and every coded proof was rebuilt.

Time for each node to receive all 64 proofs of slot 2, p50 / p95 in seconds:

| Node class | Proof | 0% withholders | 1% | 5% | 10% |
|:-:|:-:|:-:|:-:|:-:|:-:|
| Supernode | No coding | 2.91 / 3.43 | 3.16 / 3.63 | 3.50 / 4.11 | 3.83 / 4.60 |
| Supernode | Erasure coding | 2.91 / 3.42 | 3.12 / 3.58 | 3.46 / 4.06 | 3.78 / 4.55 |
| Large | No coding | 3.11 / 3.51 | 3.33 / 3.72 | 3.61 / 4.25 | 3.98 / 4.71 |
| Large | Erasure coding | 3.14 / 3.50 | 3.28 / 3.66 | 3.60 / 4.19 | 3.95 / 4.75 |
| Small | No coding | 3.79 / 5.04 | 3.85 / 4.99 | 4.18 / 5.04 | 4.49 / 5.36 |
| Small | Erasure coding | 3.68 / 4.40 | 3.69 / 4.40 | 3.75 / 4.40 | 3.85 / 4.39 |

Erasure coding keeps small nodes unaffected by withholders: their p95 stays at about 4.4 s from 0% to 10%, against 5.0–5.4 s without coding. Supernodes' and large nodes' p95 rises by about 1.2 s at 10% with or without coding, because their extra delay comes from requests to withholders timing out.


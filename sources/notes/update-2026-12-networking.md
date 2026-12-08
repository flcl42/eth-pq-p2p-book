# Update 2026-12: networking studies (dc-networking, eth-networking-studies, WOOF, the calls of 2 and 4 December)

Research note for the book's December update. Written 2026-12-07 by an agent for the editor. Nothing here has been
reviewed by a person. Facts come from the files named in "Sources"; arithmetic marked "our arithmetic" is ours.
Signature sizes: every source keeps the size it used; "at 1,556 B" uses the table of
`sources/notes/update-2026-12-leanxmss.md` (1,556-byte signature, 1,700-byte PQ-Gasper `SingleAttestation`, 1,606-byte
PTC vote, bundle of 20 votes 31,424 B, proof 204.4 KiB for 1,300 signatures, 279 KiB for recursion 16 to 1) and, for
EIP-8453 messages, our arithmetic: FG `SingleAttestation` 105 + sigma = 1,661 B (2,509 B at 2,404), head vote
1,073 + sigma = 2,629 B (3,477 B at 2,404; it carries a 1,024-byte VRF proof).

## 1. Scope

What changed between the book's baseline (dc-networking `2736814`, 30 November; the WOOF draft fetched 2 December;
the P2P #12 call of 2 December, which Chapter 34 and Chapter 37 already cover) and 7 December 2026, in:

- `ethereum/dc-networking`, `upd-old` `2736814` (30 Nov) to `upd-new` `fe45a63` (7 Dec), 83 commits, read with
  `git show upd-new:<path>` in `sources/_clones/dc-networking`;
- `cskiraly/eth-networking-studies` at `upd-new` `1949be1` (7 Dec), six commits, five new tags;
- notes on notes.ethereum.org by Csaba Kiraly and Kamil Salakhiev, and Sukun Tarachandani's `go-waggle` branch `woof`;
- ethereum/EIPs pull requests #12671, #12674 and #12792 (the last is WOOF, now EIP-8529);
- the ethereum/pm artifacts of P2P networking call #12 (2026-12-02) and PQ-CL breakout #7 (2026-12-04).

Out of scope: the leanXMSS change itself (see `update-2026-12-leanxmss.md`) and the consensus-spec diff (see
`update-2026-12-pq-spec.md`); they are used here only for sizes.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2026-11-26 (01:14 CET) | PQ-Gasper "batch IWANT" study final (committed 1 Dec) | dc-networking `gossipsub/results/pq-gasper-batch-iwant.md` |
| 2026-11-27 | PQ-Gasper "which nodes" runs end; subnet-specs post | dc-networking `gossipsub/results/pq-gasper-which-nodes.md`, `posts/pq-gasper-subnet-specs.md` |
| 2026-11-27 / 12-01 | Woven and voluntary aggregation; multi-subnet aggregation study (V = 800,000) | dc-networking `research/pq-gasper/*.md` |
| 2026-12-01 | dc-networking takes the upstream `pq` branch as its reference ("yes, pick upstream pq branch as reference") | `properties/README.md` |
| 2026-12-02 | P2P #12: no objection to building the proof protocol on Waggle, named WOOF (already in Ch. 34) | pm `p2pnetworking/2026-12-02_012/*` |
| 2026-12-02 | WOOF EIP opened as ethereum/EIPs PR #12792 (commit `5e9964d`), renamed EIP-8529 on 3 Dec | GitHub PR #12792 |
| 2026-12-02 | go-waggle branch `woof`: Pollinate spec (`18c45951`) and woof.go (`a54204a4`) | github.com/sukunrt/go-waggle/tree/woof |
| 2026-12-03 | Yann Vonlanthen's PQ-DC write-up and decisions (32-slot rounds, Option 2, 64 subnets, 4 aggregation subnets) | dc-networking `research/strawman/write-up-*.md`, `README.md` |
| 2026-12-03 | EIP-8529 sets `PUSH_PHASE` to 0 (`1056c93`) and `REQUEST_DELAY` to 0 (`1ba46bf`) | PR #12792 commits |
| 2026-12-03 | Kiraly: WOOF variants report; SW-Pull+2 profile; Wildcomb against #12671; PR #12674 last updated | notes.ethereum.org; PR #12674 |
| 2026-12-03 | Sukun: Pollinate simulation results; `pq-dc-simple.md` | dc-networking `personal/sukun/*` |
| 2026-12-04 | Strawman Shadow runs (agent thread T-01a23e3e); `overview.md`; Pollinate+woof simulations (100 and 200 nodes) | dc-networking `overview.md`, `research/strawman/README.md`, `personal/sukun/pollinate-woof-sims/*` |
| 2026-12-04 | EIP-8529 head `d8b7046` (12:08 UTC; co-author Daniel Knopik added); no later commit by 7 Dec | PR #12792 |
| 2026-12-04 | PQ-CL #7: WOOF spec "frozen" (Kamil), devnet plan, single-layer XMSS for devnet 3, MTU debate | pm `pqcl/2026-12-04_007/*` |
| 2026-12-05 | Kiraly: the full PQ slot over SEACAST (Wavetank); `PTC_SIZE_PQ` 512 to 128 on `pq` | notes.ethereum.org; pq-spec note |
| 2026-12-07 | Kiraly: "The MTU budget for post-quantum votes"; tags `bytes-a-slot`, `vote-mtu` | eth-networking-studies `1949be1` |
| 2026-12-07 | dc-networking `1e2d46a` strips the agent notes from four posts and two results | dc-networking log |
| 2026-12-08 (Tuesday) | Planned: PQ DevNet 2 and two Waggle devnets (Waggle, Waggle announce-pull) | PQ-CL #7 transcript and chat |

## 3. What is new, by source

### 3.1 The PQ-DC strawman (dc-networking `overview.md`, `research/strawman/`)

**Set-up.** The book's Chapter 31 and Chapter 36 describe PQ-DC as EIP-8453 in the `pq-dc` branch: rounds of 8 slots,
16 subnets, finality votes of 2,509 B, about 98,300 per slot. On 3 December Yann Vonlanthen sent a write-up for a
first concrete networking design of PQ-DC, and five agents (Opus 5.5, Amp thread T-01a2394f, reviewed by Fable 5.2 and
Opus 5.5) turned it into a strawman against the reference spec `pq` `c8608e5` (which contains `eip8453`). Yann has not
reviewed the agents' text.

**Who decided what.** Yann's own words, 3 December (quoted in `research/strawman/README.md`):
- "the requirements should be changed because now we're talking about PQ DC, so we're fine with 32-slot rounds,
  especially for the regular path";
- "the fast progress is more like an optimistic thing";
- "We like option 2 - perhaps lets go for that, but with 64 subnets - 256 subnets as future option ... 4 intermediate
  aggregator subnets";
- "I think let's consider the version coupled to slot for now - add slot decoupling in future version";
- "The fast path is essentially everyone ... through a non-spect path".

Everything else is the agents' proposal: the per-validator offsets, k = 3, the woven covers with a uniting merge, the
global topic, the re-merge by past proposers, the step-down rule, and the name "Hum".

**The design (overview.md, 4 Dec, agent-written).**
- 1,000,000 validators; rounds of 32 slots (decided); a cohort of 31,250 validators per slot.
- Votes go out 6 to 10 s into the slot (the 4 s after the support cutoff at 6 s), each at an offset derived from the
  validator index (proposed).
- Leaf aggregators cut off at 18 s; the block of slot s+3 includes the cohort (k = 3, proposed; the reference spec has
  s+1).
- 64 vote subnets (decided; 256 as a future option); each node backs 2; 488 votes per subnet per slot; a node takes
  977 votes per slot, 2.45 MB at 2,509 B (at 1,661 B: 977 x 1,661 = 1.62 MB, our arithmetic).
- 4 aggregation subnets (decided), each with 16 leaf and 4 intermediate aggregators; a global topic for the 16
  intermediate aggregators and the last 8 proposers; past proposer i re-merges aggregation subnet i mod 4 (proposed).
- Aggregator roles: 64 leaf + 16 intermediate = 80 (PQ Gasper: 64); 125,000 signatures proved per slot; 16 merges.
- Final aggregate cap: max(8 x 128 KiB / R, 16 KiB) = 32 KiB at R = 32; at most 16 vote values per block.
- Resilience (aggregators an attacker must silence to lose a third of a slot's votes): proposer unites the four woven
  covers 37; reads all four with aligned covers and the reference merge 24; reads the global topic with two past
  proposers re-merging 24 (21 if the eight re-merge two subnets, 16 if none do); reads one aggregation subnet 4
  intermediate or 6 leaf; PQ Gasper 24.
- Finality, regular path: 774 s at 95 % participation, 1,047 s near 2/3 (Gasper today: 954 s).
- Fast path (outside the spec): with 70 % of stake voting every slot, a height every 2 to 3 slots, finality 54 to 84 s
  ("1 to 1.5 minutes"); floor 4 slots under the source rule. A slot of fast votes is 1,000,000 signatures, 2.4 GB,
  1.6 Gbit/s; the example fast-path subnet is 10 Gbit/s. At 1,556 B: 1.556 GB, about 1.04 Gbit/s (our arithmetic).
- Available chain: 512 head votes with VRF proofs cost 1.8 MB per slot to every node (512 x 3,477 B; at 2,629 B:
  1.35 MB, our arithmetic) and 0.5 MB of credentials in every block. The proposer's last merge waits for the head
  votes; a staking mini PC has 4.5 s to spare, or 0.7 s if that merge costs as much as a merge of 16.
- Round length table (k = 3, 4 s window): R = 8: 1,953 votes per subnet, 28.2 Mbit/s, 256 leaf aggregators, finality
  264 s / 337 s near 2/3. R = 16: 977, 14.1 Mbit/s, 128, 444 / 570 s. R = 32: 488, 7.0 Mbit/s, 64, 774 / 1,047 s.
- Step-down rule (agents' proposal): R = 16 at 500k validators, R = 8 at 250k.

**Decision table of the overview**, as written: round length 32 "decided"; Option 2 with 4 aggregation subnets
"Yann's choice"; woven covers with a uniting merge "the agents' proposal"; 64 vote subnets; attestation broadcast "An
announce-and-request protocol: the paced pull or Pollinate (proposed; the write-up has Pollinate, or tuned
gossipsub)"; aggregation broadcast "WOOF, to be defined, or tuned gossipsub". In Yann's write-up (human):
"Approach: POLLINATE - or tuned gossipsub" for votes and "Approach: WOOF?" for aggregates.

**Paced pull, as the source defines it.** "the slow-dissemination study's configuration with one round per slot":
download budget 5 Mbit/s on EIP-7870 nodes and 50 Mbit/s on 1 Gbit nodes, serving cap 3 Mbit/s on EIP-7870 nodes, and
a node first pushes each of its own votes to 2 partners. Its agent proposed the name "Hum". In the earlier study (2,048
nodes, 96 s rounds) it delivered within 67 s at 1.001 to 1.010 copies. The simulator's source is not committed.

**Pollinate, as its spec defines it** (go-waggle `woof` branch, `pollinate/pollinate.md`, `18c45951`, 2 Dec): "Pollinate
is a protocol to broadcast PQ attestations over a single waggle topic. Informally, nodes share the set of attestations
they have, without forwarding the attestation data itself, with many peers. Peers then pull specific attestations they
want." Every `MD_TICK` a node sends its `available` bitlist to `D_MD` of its announce peers S, earliest-informed
first; every `SYNC_TICK` a `sync_me` request (objectID `0xDF80AD52`) to `D_SYNC` peers; it requests missing
attestations, a request expiring after `REQUEST_TIMEOUT`; at most 2 attestations per message and 2 messages in a
peer's send queue; it forwards to `D_FORWARD` peers if no other peer has the attestation; a publisher sends to
`D_PUBLISH` peers. Wire: `PollinateObjectID{committee_index, data: AttestationData}`, `PollinateMetadata{available:
Bitlist, requests: List[uint16], sync_me: boolean}`, `PollinatePiece{attester_index, signature: XMSSSignature}`.
Recommended: S = 20, `MD_TICK` 50 ms, `D_MD` 10, `SYNC_TICK` 500 ms, `D_SYNC` 1, `REQUEST_TIMEOUT` 500 ms,
`D_FORWARD` 1, `D_PUBLISH` 8; metadata costs about 80 KB/s. The README: "The spec in pollinate.md is human reviewed and
can be implemented. The implementation is completely vibecoded".

**Shadow results of 4 December** (`research/strawman/README.md`, agent thread T-01a23e3e; a draft report on p2psims,
not in the repository; not reviewed by Yann). 2,048 nodes, 20 slots, seed 1: 330 on 50/15, 976 on 50/25, 742 on
1 Gbit. One topic per node carries 977 `SingleAttestation`s of 2,509 B per slot, each sent at 6 s + U[0, 4 s). Pass:
at least 99 % of each class holds every vote, from slot 2, checked 8 s and 12 s after the window opens.

| Run | Class | at 8 s worst / mean | at 12 s worst / mean | copies | block delay |
|---|---|---|---|---|---|
| gossipsub, sends within 4 s | 50/15 | 38.8 / 53.1 % | 60.9 / 78.7 % | 3.95 | p50/p90/p99 +67 / +672 / +1,478 ms |
| | 50/25 | 86.6 / 90.8 % | 92.5 / 95.5 % | | |
| | 1 Gbit | 99.19 / 99.44 % | | | |
| gossipsub, sends over 12 s | 50/15 | 92.7 / 96.0 % | 91.2 / 96.0 % | 4.45 | |
| | 50/25 | 98.66 % | 98.56 % | | |
| paced pull, within 4 s | 50/15 | 94.2 / 96.2 % | 99.70 / 99.92 % | 1.008 | blocks 17 to 133 ms earlier |
| | 50/25 | 98.97 % | 99.69 % | 1.002 | |
| | 1 Gbit | 99.59 % | 99.73 % | 1.001 | |
| paced pull, all within 0.5 s | 50/15 | 89.7 % | 98.48 / 99.46 % | 1.055 | |
| paced pull at 10 Mbit/s budget | 50/15 | 94.5 % | 99.70 % | | |

Gossipsub here already has disciplined IWANT and batch publishing; each node drops about 2,000 queued forwards per
slot, and 18 % of 50/15 node-slots still lack a vote at 20 s. The median 50/15 node holds a slot's votes 6.2 s after
the window opens under paced pull (p99 9.0 s).

Total load, 512 hosts: `AT512-pp4x` (paced pull votes plus 16 leaf proofs, 4 full proofs and 512 head votes on
gossipsub): mean share holding every vote at 12 s 15.6 % (50/15), 49.4 % (50/25), 81.9 % (1 Gbit), worst slot 0 %;
uplinks 13.4 Mbit/s = 89 % (50/15), 20.5 Mbit/s = 82 % (50/25); block delay p99 +10,454 ms (50/15).
`AT512-pp4xf` (leaf proofs on 1 Gbit nodes only): means 48.1 / 89.2 / 99.1 %, worst 20.9 / 53.5 / 84.0 %; uplinks
still 69 to 83 %; delivery fell slot by slot (slots 2-10: 63 / 96 / 100 %; slots 11-19: 33 / 82 / 98 %). A node's
total load is 12.9 to 19.0 MB per slot, 115 to 168 % of a 15 Mbit/s uplink at 2 copies (PQ Gasper: 83 to 213 % on
64 subnets, 149 to 278 % on 16).

**Changes against the reference spec** (README section 3.9, all proposed except where Yann decided):
`SLOTS_PER_ROUND` 8 to 32 (decided); attestation subnets 16 to 64 (decided); vote broadcast gossipsub to
announce-and-request; first inclusion slot s+1 to s+3; `FG_REWARD_WINDOW` 16 to at least R + k (35);
`ROUND_REWARD_FACTOR` 16 to 64; aggregators 4 per committee x 256 committees to 64 leaf + 16 intermediate; merge
concatenation to uniting merge; aggregate topics TODO to 4 aggregation subnets + a global topic;
`TIMEOUT_DELAY_SLOTS` and `MIN_ROUNDS_TO_INACTIVITY_LEAK` (512 slots at R = 32) to review; late single votes no longer
on the gated topics; the fast vote at a free leaf offset (6 or 7). None of this is in a spec branch as of 7 December.
Eleven questions to Yann remain open; Q4 asks "WOOF ... What is it, and who works on it?" (the agents did not know
EIP-8529).

**Sukun's PQ-DC files** (`personal/sukun/`, human unless noted).
- `pq-dc-simple.md` (3 Dec): round 32, head votes not in the block, FG aggregation copied from `pq` (16 committees, 4
  aggregators, delay 2); XMSS 2,404 B, STARK proof about 300 KB, 1,000,000 validators, head-vote committee 1,024, PTC
  512; 19.2 to 33.8 MB unique per slot, 38.5 to 67.5 MB at kappa = 2, 26 to 135 % of a 50 Mbit/s link; nine problems,
  problem 6 "merge fan-in at the limit 16".
- `pq-dc-networking-plan.md` (provisional): eth-slot-sim with PQ sizes; Waggle; EIP-8334 and EIP-8411; DC simulations
  at R = 32; cut the inclusion delay; finality in 8 slots; specs.
- `pq-dc-sim-results.md`: eth-slot-sim on Shadow, go-libp2p-pubsub v0.17.1, 100 nodes; full slots of 16,000
  validators, about 2,000 FC attestations of 2,509 B, 1,024 AC votes of 2,453 B, 512 PTC votes, 32 or 64 aggregates
  of 300,000 B on a global topic: FC aggregate p50 4.0 to 8.2 s, p95 11.7 to 50.7 s. Attestations only (2,000 x
  2,404 B in a burst at 4 s): p99 about 3.9 s.
- `pollinate-sim-results.md` (3 Dec): 100 nodes, 30 peers, 20 supernodes and 80 home nodes, 2,000 attestations of
  2,404 B in a burst at 4 s, QUIC (quic-go v0.60), Pollinate settings as above with send queue 2. Last arrival at
  25/50: Pollinate 2.15 s, gossipsub D = 8 15.10 s, D = 2 9.31 s; at 50/100: 1.40, 4.18, 3.64 s. Bytes: Pollinate 1.3
  to 1.5 times the minimum, gossipsub 4.6 to 8.5 times; a home node sends 5.8 to 5.9 MB.
- `pollinate-woof-sims/README.md` (4 Dec, agent, "Not reviewed by a person"): 100 nodes (21 super, 79 home), 16,000
  validators; votes, AC votes and PTC votes on Pollinate, finality aggregates on woof, block/payload/columns on
  gossipsub. Slot 3 at 25/50: attestations 7.7 MB, p50/p95 764 / 1,539 ms; woof aggregates 18.3 MB, 3,256 / 6,883 ms;
  payload 6.9 MB, 2,866 / 5,460 ms; total 43.8 MB. At 50/100: attestations 6.3 MB, 241 / 511 ms; woof 16.2 MB,
  1,775 / 2,126 ms; total 34.4 MB.
- `pollinate-woof-sims/n200.md` (4 Dec, agent): 200 nodes (36 super, 164 home), 32,000 validators, 2 subnets of 2,000
  attestations, 16 aggregators per subnet. At 25/50: 8,955 of 2,588,990 arrivals missing, all at home aggregators
  outside the subnet that leave at 8.04 s; 95.7 % of attestations in a block; woof 22.4 MB, 3,584 / 9,427 ms; total
  50.0 MB. At 50/100 nothing missing, total 38.5 MB.
- `pq-data-per-slot.md`: votes of 1,500 B, objects of 300 KB; leanVM `29077b733`: aggregating 1,400 XMSS 1.21 s
  (laptop) / 1.12 s (AX42), recursion 16 to 1 1.46 / 1.33 s; `MAX_RECURSIONS` = 16.
- `pq-data-per-topic.md` (pin `pq` `241e84f19`, 29 Nov): `SingleAttestation` 2,509 B, `HeadVoteMessage` 3,477 B, PTC
  vote 2,454 B, aggregate 303,018 B (16 to 64 per slot), block 311,593 to 316,901 B; 20.5 to 35.6 MB unique, 41.0 to
  71.1 MB at kappa = 2. It notes the head-vote committee is 512 in the spec and keeps 1,024.

### 3.2 PQ-Gasper studies (dc-networking `research/pq-gasper/`, `gossipsub/`)

**Multi-subnet aggregation** (`multi-subnet-aggregation.md`, 1 Dec, agent; V = 800,000; `pq` `b73c695`; proof
204 KiB). Floods an attacker needs to halt finality (additions known / unpredictable), and the chance that a slot
has no honest aggregator at 1/3 faulty:

| Layout | Additions | No honest aggregator | Floods |
|---|---|---|---|
| aligned, 16 subnets (spec) | none | 1 in 81 | 24 / 24 |
| | 100 % | 1 in 1,240 | 30 / 52 |
| woven, 64 subnets | none | 1 in 81 | about 35 / 35 |
| | 25 % / 50 % / 100 % | 1 in 160 / 310 / 1,240 | 38/44, 42/49, 47/54 |
| woven, 256 subnets | none | 1 in 81 | about 43 / 43 |
| | 25 % / 50 % / 100 % | 1 in 160 / 310 / 1,240 | 47/48, 49/52, 53/55 |

Grid spans: exactly 37 on 64 subnets, 43 to 47 on 256; random spans at least 30 and 40. Proofs sent: 16 normally, 19
if one aggregator fails, 24 or 34 at a third faulty. Whole slots: 704 floods per epoch. Fewer aggregators: 48 woven
about 24 floods; 32 woven with 2 per vote 14.

**Woven aggregation** (`woven-aggregation.md`, 27 Nov / 1 Dec, agent): spec 24, aligned 24, woven about 35 floods; 684
floods per epoch for the spec against about 1,100 woven; 64 subnets of 391 votes; `SUBNETS_PER_NODE` would be 4; "No
simulation yet".

**Voluntary aggregation** (`voluntary-aggregation.md`, 27 Nov, agent): if every aggregator adds one committee, 3,125
signatures, 1.6 to 2.8 s, no honest aggregator 1 in 1,240; 30 floods if additions are known, 52 if not; backbone
additions 36; at a third faulty the first turn of aggregates proves 83 % of the votes instead of 67 %.

**Aggregator selection** is the same study's subject: the rows above are its result (more aggregators per vote, or
unpredictable extra committees, raise the flood count). No selection rule was adopted.

**Gossipsub, batch IWANT** (`gossipsub/results/pq-gasper-batch-iwant.md`, "Final, Nov 26 01:14 CET", committed 1 Dec;
its agent note removed 7 Dec). Disciplined IWANT after jvm-libp2p `9949de48`: ask one announcer at a time, retry
after 200 ms, park a peer 30 s if it has not delivered within 400 ms. Batch publishing holds a node's signatures until
its last of the slot. With both, 50/15 passes 400 signatures per subnet and 50/25 passes 600; 1,600 fails (15.15 % and
62.86 % [as written]). 1000/50 without access loss passes at 99.69 %; 1000/200 at a fifth of the loss at 99.39 %.
Disciplined IWANT hurts on full uplinks (15.0 % missed against 12.8 %). Batch publishing does nothing measurable for
attestations. Signature 2,404 B; 2,048 nodes.

**Which nodes** (`pq-gasper-which-nodes.md` result and post, 1 Dec; runs ended 27 Nov). Bandwidth per validator
(n x 50/25): with the usual loss no EIP-7870 class passes; on loss-free lines with the changes, nodes pass from 3
validators (150/75). If only 1 Gbit nodes gossip, those 742 pass at 99.46 % and upload 31 Mbit/s instead of 54; the
EIP-7870 nodes then hold no signatures. 512, 1,024 and 2,048 nodes give the same verdicts. In all 45 runs at least
98.4 % of validators sit on nodes that hold every signature; nodes with more than 8 validators hold 97 % of
validators.

**Subnet specs**: the result changed only in wording ("home" to "EIP-7870 nodes"). The post (27 Nov) adds two changes
of set-up: upload 50 Mbit/s instead of 75 to 100, download 100, packet loss about 0.02 % instead of 0.01 %.

**One subnet**: the 1,600-signature subnet remains the unit of the baseline (Ch. 36); the new runs above confirm that
it fails for EIP-7870 classes even with disciplined IWANT and batch publishing. No source with "16/64/80/256 subnets"
or "80 subnets" was found in dc-networking at `fe45a63`.

**Other dc-networking changes.** `design/requirements.md`: the round budget is now Yann's 32-slot decision (the 8-slot
budget kept as history). `properties/aggregation-broadcast.md`: Yann's properties for DC from the P2P #12 chat:
Finality progress ("> 2/3 attestations collected in a round / slot") and Fairness ("as long as one aggregator is
honest, all attestations that were on time are included"); "Yes, I think nodes should also go the regular way"
(2 Dec); subnet count "not a property, but design choice". `research/open_questions.md` Q30: the strawman.
`meetings/*` unchanged.

### 3.3 WOOF as of 7 December

**v1 design: EIP-8529.** The draft the book quotes (notes.ethereum.org, created 23 Nov, fetched 2 Dec) is now
ethereum/EIPs PR #12792, "Add EIP: Fast leanVM Proof Broadcast (WOOF)", file `EIPS/eip-8529.md`, open, head
`d8b7046df4` (4 Dec 12:08 UTC), authors Kamil Salakhiev and Daniel Knopik, `requires: 8450`, `discussions-to: ???`,
Reference Implementation "TBD." Saved as `sources/raw/update-2026-12/networking/EIPs-pr12792_eip-8529-woof_d8b7046df4.md`.
Changes against the book's copy, from the PR's commit list and the text:
- `PUSH_PHASE` 250 ms to **0 ms** (`1056c93`, 3 Dec) and `REQUEST_DELAY` 100 ms to **0 ms** (`1ba46bf`, 3 Dec). New
  note: "With `PUSH_PHASE` and `REQUEST_DELAY` set to `0`, only the aggregator pushes chunks. Every other node announces
  the chunks it holds and requests those it lacks as soon as it learns of them, so the protocol is essentially a
  segmented announce-and-pull protocol." Other values unchanged: `PUSH_PEERS` 2, `ANNOUNCE_INTERVAL` 50 ms,
  `MAX_REQUESTS_PER_PEER` 1, `REQUEST_TIMEOUT` 500 ms, `REQUEST_TIMEOUT_PER_BYTE` 16 us, `TOTAL_PROOF_CHUNKS` 64,
  depth 6, `MAX_PROOF_CHUNK_SIZE` 16,384 B, `MAX_SIGNED_AGGREGATE_HEADER_SIZE` 6,683 B.
- `AttestationProof` serialization defined (no length prefix; no padding; trailing chunks may be empty); PQ fork
  definitions inlined (consensus-specs link dropped); `ValidatorIndex` and `AggregationBits` (`ProgressiveBitList`)
  defined; `Attestation` is a `ProgressiveContainer` without `signature`.
- `metadata.have` may include chunks not announced before (`d71601f`); new REJECT: "No other `AggregateID` with the
  same `slot` and `aggregator_index` has been received from the sender" (`b541c27`).
- The open question "Nodes fetch every aggregate ..." is gone (`e909ecd`); instead "A node MAY stop requesting the
  chunks of an aggregate once it holds a valid aggregate with the same attestation data and committee whose attesters
  include all attesters of the former".
- The text still says `XMSS_SIGNATURE_SIZE` 2404, a header of 2,843 B for a 2,048-member committee, and "A 200,000-byte
  proof split into 64 chunks has chunks of 3,125 bytes, so a signature in every chunk message would add 77% to it."
  At 1,556 B (our arithmetic): header 1,995 B; 1,556 / 3,125 = 50 %. The pq-spec note re-derives the header bound as
  5,835 B (our arithmetic, Chapter 34 method), which makes `max_piece_length` 8 + (4 + 5,835) + (197 + 16,384) =
  22,428 B; EIP-8529 itself still says 6,683 and 23,276.

**The freeze (PQ-CL #7, 4 Dec).** The raw transcript (`transcript.vtt`) has Kamil: "Yes, I freezed the commit for the
Woolf [WOOF]", "we kind of agreed on the scope of ... what set of techniques we will include into Woolf", "I have an
EIP for that ... we can refer to it as a spec for now, because it's quite detailed for the message format and gossip
validation rules. It's not, like, some final thing", "I did not receive any comment regarding changing wire format ...
Nothing critical was found ... Teco [Teku], like, house [Lighthouse?], yeah, they reported they are fine", "If no other
comments changing wire format, yeah, we can freeze ... the Woolf spec, as I wrote in the chat", "hopefully we can have
it ... next Tuesday to test on our DevNet". The corrected transcript and `tldr.json` turn "Woolf" into "Waggle" (the
changelog maps "Woolf" to "Waggle", "WAGO" to "Waggle"), so "Kamil froze Waggle spec commit" in the summary means the
WOOF spec. The commit hash he froze is not in the call's chat or transcript ("as I wrote in the chat" refers to a
channel we could not read). The PR head on 7 Dec is `d8b7046`, unchanged since 4 Dec 12:08 UTC; that is consistent
with the freeze but does not prove which commit was meant.

**Variants and results.**
- go-waggle `woof` (Sukun, "vibe coded", posted in the PQ-CL #7 chat): woof.go `a54204a4` (2 Dec), header limit raised
  to 100 KiB in `4172edd5` (3 Dec). `DefaultConfig`: PushPeers 2, PushPhase 250 ms, AnnounceInterval 50 ms,
  MaxRequestsPerPeer 1, RequestDelay 100 ms, RequestTimeout 500 ms, RequestTimeoutPerByte 16 us, ServeLimit 1,
  MaxBuffered 4 x 64, SendQueueSize 2; `MaxSignedAggregateHeaderSize` 100 KiB; AggregateID 48 B; metadata 16 B. Its
  push and request delays are the pre-3-December values, not EIP-8529's 0/0.
- Kiraly, "WOOF protocol variants" (3 Dec): leansim on Shadow 3.3.0, 928 hosts (168 supernodes at 1 Gbit, the rest
  100/50) and 3,713 hosts (671 supernodes), about 33 peers, 16 committees, proofs of 200,000 B, seed 42 (seed 43 for
  some cells). KW4 = "KW1 with push window 0 and request delay 0", i.e. the EIP-8529 settings; the producer pushes each
  piece to 2 peers. SW profiles cut the proof at 16 KiB into 13 data + 13 parity chunks. SW-Pull+2: no pushes, one ask
  per peer per proof, ask another peer after 400 ms, two spare asks, park after 800 ms.
  p95 ms / MB per host: 1 proof SW-Pull+2 1,185 / 4.35, KW4 1,238 / 3.86; 4 staggered 3,173 / 17.24 against
  3,175 / 15.37. Adversarial (p95 ms): 20 % withholders 1 proof 1,502 against 3,400; 20 % liars 1,633 against 3,650;
  40 % liars 2,608 against 6,875; 4 staggered + 20 % withholders 3,576 against 5,397; 4 together + 20 % withholders
  3,046 against 4,757. Announce and pull (AP-Waggle) 1,976 ms / 3.21 MB; SW-Pull 1,332 / 3.89; SW-Hybrid (fixed) 8
  proofs together 5,236 against KW4 6,856 ms; SW-Hybrid (leansim PR) with 20 % liars 13,594 ms. At 3,713 hosts KW rows
  reproduce Kamil's (KW4 3,262 against his 3,253 ms). "That is why we recommend it" (SW-Pull+2). Caveats: no CPU in
  Shadow; Go host against Rust host; liars that announce only what honest peers announce not run.
- Kiraly, "SEACAST for WOOF: the SW-Pull+2 profile" (first draft, 3 Dec): erasure-coded N = 2K chunks under a signed
  Merkle root, nobody pushes; a spec text in RFC 2119 style.
- Pollinate + woof full-slot simulations (Sukun's agent, 4 Dec): see 3.1.

**Adversarial cases** are only in Kiraly's report (withholders, liars) and in EIP-8529's Security Considerations
(invalid proofs reach most nodes; the aggregator is not penalised; equivocating headers at one leaf).

### 3.4 EIP-8411 over Waggle: Wildcomb against #12671 (Kiraly, 3 Dec)

#12671 (Daniel Knopik, open, head `cb6bac6f5c`, updated 27 Nov): 64 chunks, a node needs all 64; push to 2 peers,
stop 250 ms after the first chunk; announce coalescing 50 ms; request after 100 ms, one request per peer. Wildcomb is
PR #12674 (Kiraly, open, head `92adf680fc`, updated 3 Dec): RS rate 1/2, any half of the chunks; push relation of
about 8 peers, push until 2 of them hold the chunk; heartbeat 700 ms; rarest first. Simulator ec-sim (rust-libp2p,
QUIC, Shadow); 512 nodes with a home builder on 25 Mbit/s uplinks, and the realistic map at 928 and 3,713 nodes;
payload 1 MiB. Median node 29 to 39 % sooner with Wildcomb, p99 0.3 to 0.65 s sooner; bytes #12671 1.5 to 2
payloads, Wildcomb (seacast-rs) 2 to 3; seacast-go pulling only beats #12671 by 0.3 to 0.6 s at 26 to 43 % fewer
bytes. 512 home builder: #12671 1,633 ms / 1.56, Wildcomb 1,067 / 2.03, seacast-go pull 1,049 / 1.15; 928 map:
1,156 / 2.00, 708 / 2.98, 786 / 1.14. seacast-rs departs from the revision (six relation peers on datacenter nodes,
many open requests, pushes rebuilt chunks); reruns over ten seeds announced.

### 3.5 The full PQ slot, bytes a slot, the MTU budget

**Full slot over SEACAST** (Kiraly, `pq-slot-over-seacast`, draft, 5 Dec; tag `fullslot-pq-slot`). Wavetank, 1,000
nodes in five tiers (pools 10 Gbps x 100, VPS 500/500 x 600, home 200/100, 100/50, 50/25 x 100 each), 100 peers,
Prysm gossip settings, 3 seeds x 4 slots. Messages at `pq` `b73c6956b0` sizes: votes 2,548 B, 1,953 in each of 2
subnets, released 3 s, deadline 5 s; aggregates 266,240 B, 16 to 64, 7.2 to 9 s, deadline 12 s (the 12 s is the
author's; "the spec leaves the earliest proposer until 24 s"); block 274,432 B, deadline 3 s; payload 1 MiB at 1 s,
deadline 6 s; 128 columns of 43,008 B; PTC 512 x 2,454 B at 9 s. SEACAST delivered every kind to every tier in time,
in every slot of every seed. Gossipsub by slot 4 at 100/50: votes 4 to 8 % in time, payload 8 to 17 %; at 50/25: block
under 5 %, payload 0 %. Block p99 at 50/25: SEACAST 306 ms, gossipsub 6,311 ms, improved gossipsub 4,221 ms. Bytes for a
home node: SEACAST about 19 to 22 MB against 67 to 157 MB. SEACAST for votes, aggregates and payload alone is enough
at the slow tiers. Pools and VPS at 200/100: SEACAST at least 97.4 %. Wavetank and the seacast-go branches are not
public.

**Bytes a slot** (tag `bytes-a-slot`, 7 Dec; `scripts/traffic.py` read, not executed). Model of "the bytes each actor
must receive in one slot": one copy of every message on every topic its role subscribes to, SSZ bytes before snappy,
framing and duplicates. Variants today (Fulu BPO2, BLS), `pqg` (`pq` at `3105519e7b`) and `pqdc` (EIP-8453 on the same
commit). Defaults: n = 736,480 (mainnet 2026-12-07), sigma 2,404 ("leanVM 0.21: 1,556"), proof 204.4 KiB (1,300
signatures, leanVM README `b813e6792f`), block proof 247.0 KiB, payload 178 KiB, 21 blobs, 2 subnets per node, one
aggregate per committee. Message sizes in its comments: PQ-Gasper vote 2,548 B, PTC vote 2,454, EIP-8453 vote 2,509,
head vote 3,477 at 2,404. It offers `sweep sigma 1000,1556,2404,3000`. The companion note's URL was not found, so no
totals are quoted here.

**The MTU budget** (Kiraly, `pq-vote-mtu`, 7 Dec; tag `vote-mtu`, `1949be1982`). sigma is the free variable. Largest
sigma for one / two packets on 1,500-byte paths (TCP over IPv6 binds) and QUIC (quic-go): PQ-Gasper attestation
1,071 / 2,499 and 1,102 / 2,501; PTC vote 1,159 / 2,587; EIP-8453 FG attestation 1,117 / 2,545; EIP-8453 head vote
154 / 1,582; `pq-dc` head vote 1,178 / 2,606; lean `SignedAttestation` 1,077 / 2,505. PQ-Gasper attestation on a
1,280-byte path 891 / 2,079, over Tor 656 / 2,063. At 1,556 B every vote fits two packets on 1,500-byte paths (943 B
to spare for the attestation, 26 B for the head vote) and never one; at 1,280 B and over Tor the head vote takes
three. At 2,404 B the head vote takes three, and every vote takes three at 1,280 B and over Tor. One-packet edge about
1,204 B; leanXMSS w = 4, h = 32 gives 1,044 B. Margin 64 B. On a busy stream there is no step at the MTU. A
1,300-signature proof is about 148 packets.

**Kamil, "Crossing the MTU Is Not the Goal"** (notes.ethereum.org/@kamilsa/r1dqD6wqMg, reposted in the PQ-CL #7 chat):
`mtu-broadcast`, QUICHE in Shadow, 1,024 nodes, 5 % supernodes at 1 Gbit, the rest 50/50. 1,500 B against 1,400 B:
p50 991 against 945 ms, p95 1,731 against 1,698 ms; "no cliff at the MTU". At 1 % loss BBRv3 with DATAGRAMs p95
1,660 ms against 1,980 ms on a stream.

**PQ-CL #7 on the MTU** (chat, human): Barnabe: "1) single layer 1a) sub-MTU => 25% faster aggregation 1b) sup-MTU =>
50% faster agg 2) double layer" (Tom Wambsgans: "correct"); Kamil: "I think we have ~300bytes overhead on top of
signature", "IMO, lets go above 1 MTU"; owen: "If we can't guarantee it will be 1 MTU then it's not worth giving up
the massive cpu gain" (reactions from Yann, Mikhail, Oisin); Csaba on QUIC: "Yes, it makes, but it is limited effect";
Anton Nashatyrev: "My agent says that crossing 1MTU boundary would cost us roughly 7% in terms of throughput
efficiency" (agent-sourced, no method); Tom: "1450 bytes" as the size above one MTU. The tldr says "~2x faster
aggregation" for the above-MTU option; the chat says 50 %. Oisin's "ipv6 defines 1260 bytes as the minimum mtu" is
wrong (RFC 8200: 1,280).

**Evaluating a change** (Kiraly, draft v02, posted 4 Dec): gates ("It is ready to propose for a fork"), fixed
scenarios, cross-checks, charge CPU, simulation before devnets; for DC, report "how many nodes an attacker must DoS"
to break progress and fairness.

### 3.6 Devnets (PQ-CL #7, 4 Dec)

- Three devnets proposed by Barnabas for Tuesday (8 December 2026, the Tuesday after the Friday call): PQ DevNet 2
  (gossipsub), "PQ DevNet2 waggle", and "Waggle Announce Pool" (Justin Traglia, raw transcript). Mark: "the waggle
  branch pushed ... Plus pulled, or whatever it is, the third one", so "Announce Pool" is most likely "announce-pull"
  (our reading). Kamil: "two Waggle DevNets ... share the same codebase, it's just a different parameter set, because
  in Woolf, yeah, if we just set push window to 0 milliseconds, it's essentially ... Segmented announcement full
  protocol". The tldr's date "Tuesday, December 9, 2026" is wrong: 9 December 2026 is a Wednesday.
- Readiness: Lighthouse image published; Prysm "PQ-Net to Waggle branch" pushed (Manu); "Metrics are merged in
  pq-devnet-1 (and 2) on prysm"; Teku "should have waggle support 'early next week'" (Kamil for Lucas).
- Telemetry: Mark (ethDreamer) needs a second measurement spec to compare gossip and Waggle; action "publish telemetry
  spec v0.6 today; all CL clients upgrade their pq-devnet-2 branch to v0.6 before Tuesday launch" (tldr); "I do need
  all clients to implement 0.6 ... on all DevNets, like, 1, 2, and then the two Waggle ones" (transcript).
- Devnet 3 (Kevaundray, chat): "Single layer XMSS tree with 2^32 lifetime; WOOF v1 (which implies having waggle v1);
  Remove slot-indexed leaves". Timing TBD. Kamil: an attestation protocol on Waggle (Sukun, with Yann) "maybe not for
  the third DevNet, maybe fourth"; Kamil in chat: "we can also do devnet3-waggle devnets with waggle for attestations
  for comparison with gossipsub".
- P2P #12 chat (2 Dec): vlad (Gattaca): "staggering is on pq-devnet-1!"; Kevaundray: 4 aggregators were "chosen so
  that we could do a 4 to 1 in the inner committee"; Mikhail: announce and pull suits the FG, the AC needs low latency;
  Sukun: "22MB in 4s is pretty much full bw utilisation"; vlad: "could we have a single spec for the different
  techniques?". Gattaca's Silver p2p doc (commit `6630f847ba`, 2 Dec) describes its client's gossip path; nothing
  PQ-specific.

## 4. Decision records

**D1. PQ-DC rounds of 32 slots.** Decision: `SLOTS_PER_ROUND` 32 for the PQ-DC networking design. Options considered:
R = 8 (spec), 16, 32 (overview table: 1,953 / 977 / 488 votes per subnet; finality 264 / 444 / 774 s). Why: Yann, 3 Dec,
"we're fine with 32-slot rounds, especially for the regular path"; a 4 s window then carries 7.0 Mbit/s per subnet.
Consequences: finality 774 s at 95 %, 1,047 s near 2/3 (worse than Gasper's 954 s near 2/3); rewards and leak
constants to review; fast path needed for UX. Status: decided by Yann for the design; not in any spec branch
(`pq-dc` and EIP-8453 still 8).

**D2. Coupled to the slot, inclusion at s+3.** Decision: votes coupled to slots for now; first inclusion s+3 (k = 3).
Options: decoupled subrounds; k = 1 (spec), 2, 3. Why: Yann "consider the version coupled to slot for now"; k = 3 gives
leaf aggregators until 18 s (agents). Consequences: `FG_REWARD_WINDOW` at least 35. Status: coupling decided (Yann);
k = 3 proposed (agents).

**D3. Option 2 with 64 vote subnets and 4 aggregation subnets.** Decision: 64 vote subnets (256 later), 4 aggregation
subnets with 16 leaf + 4 intermediate aggregators each, a global topic. Options: 16 subnets as in the spec; 256; other
options of the write-up. Why: Yann "We like option 2 ... with 64 subnets ... 4 intermediate aggregator subnets".
Consequences: 80 aggregator roles; a node takes 977 votes, 2.45 MB per slot. Status: subnets decided (Yann); global topic
and re-merge proposed (agents).

**D4. Woven covers with a uniting merge.** Decision: proposed by the agents. Options: aligned covers with the
reference merge (24 aggregators to silence), woven with uniting merge (37). Why: resilience. Consequences: the merge
rule of the spec changes from concatenation. Status: proposed.

**D5. Votes by announce-and-request (paced pull or Pollinate).** Options: gossipsub (with disciplined IWANT and batch
publishing), paced pull, Pollinate. Why: Shadow, 2,048 nodes: gossipsub 50/15 holds every vote at 12 s in 60.9 %
(worst) of nodes, paced pull 99.70 %, at 1.008 copies against 3.95; Pollinate at 100 nodes 2.15 s against 15.10 s.
Consequences: a new protocol on Waggle; under full slot load nothing passes at 50/15 yet (AT512 runs). Status: proposed
(overview: "the paced pull or Pollinate (proposed; the write-up has Pollinate, or tuned gossipsub)"). PQ-CL #7: not
for devnet 3, "maybe fourth".

**D6. Aggregates by WOOF (or tuned gossipsub) in PQ-DC.** Status: proposed ("WOOF, to be defined, or tuned gossipsub");
Yann's write-up "Approach: WOOF?". Evidence: Sukun's 100/200-node runs (woof p95 6.9 to 9.4 s at 25/50).

**D7. dc-networking reference spec = upstream `pq`.** Decision 1 Dec ("yes, pick upstream pq branch as reference").
Status: in force in the repository.

**D8. WOOF v1 = EIP-8529 with `PUSH_PHASE` 0 and `REQUEST_DELAY` 0.** Decision: Kamil, 3 Dec (commits), frozen 4 Dec
for the devnets "if no other comments changing wire format". Options: push for 250 ms then pull (book's draft); 0/0
(segmented announce and pull, KW4); erasure-coded pull (SW-Pull+2); whole-proof announce and pull. Why: not written in
the EIP; Kiraly's runs show KW4 the strongest of Kamil's variants (1,238 ms p95, 3.86 MB). Consequences: only the
aggregator pushes; withholders and liars slow it 2 to 3 times (Kiraly). Status: Proposed (open PR, Draft); used for
the devnets of 8 December.

**D9. SW-Pull+2 for WOOF.** Recommended by Csaba Kiraly ("That is why we recommend it"). Status: proposal of one
author, not adopted; his own harness's comparison crosses two stacks.

**D10. Proof protocol on Waggle** (P2P #12, 2 Dec): already in Chapter 34; reconfirmed by the devnet plan of 4 Dec.

**D11. Single-layer leanXMSS above one MTU for devnet 3** (PQ-CL #7 tldr decision "Single-layer XMSS tree adopted for
DevNet 3 and forward; double-layer dropped"). Networking input: Kamil's and Kiraly's notes (no cliff at the MTU;
1,556 B needs two packets anyway). Details in the leanxmss note.

## 5. Numbers worth quoting

| Number | Assumptions | Date, source |
|---|---|---|
| Paced pull: 99.70 % of 50/15 nodes (worst slot) hold every vote at 12 s, 1.008 copies; gossipsub 60.9 %, 3.95 copies | 2,048 nodes (330 50/15, 976 50/25, 742 1 Gbit), 977 votes of 2,509 B per node per slot, 6 s + U[0,4 s), seed 1 | 4 Dec, strawman README (agent) |
| Full load AT512: 15.6 % of 50/15 nodes hold every vote at 12 s; uplink 89 % | 512 hosts, paced pull + 16 leaf + 4 full proofs + 512 head votes on gossipsub | 4 Dec, same |
| Node load 12.9 to 19.0 MB per slot = 115 to 168 % of 15 Mbit/s at 2 copies | strawman design, 2,509 B votes | 4 Dec, overview |
| PQ-DC finality 774 s (95 %), 1,047 s (near 2/3); fast path 54 to 84 s | R = 32, k = 3; fast path with 70 % stake | 4 Dec, overview (agent) |
| Pollinate last arrival 2.15 s vs gossipsub D = 8 15.10 s | 100 nodes (80 home 25/50), 2,000 x 2,404 B burst | 3 Dec, Sukun |
| Woven 64 subnets: about 35 floods to halt finality vs 24 for the spec | V = 800,000, 1/3 faulty | 1 Dec, agent |
| Batch IWANT: 50/15 passes 400, 50/25 600 signatures per subnet; 1,600 fails | 2,048 nodes, 2,404 B | 26 Nov, agent note removed 7 Dec |
| WOOF KW4 (= EIP-8529 settings) 1,238 ms p95, 3.86 MB/host; SW-Pull+2 1,185 ms, 4.35 MB | leansim, Shadow 3.3.0, 928 hosts (168 at 1 Gbit, rest 100/50), 16 proofs of 200,000 B, seed 42 | 3 Dec, Kiraly |
| With 20 % withholders: SW-Pull+2 1,502 ms vs KW4 3,400 ms | same | 3 Dec, Kiraly |
| Wildcomb median 29 to 39 % sooner than #12671, 2 to 3 vs 1.5 to 2 payloads | ec-sim, 1 MiB, 512 / 928 / 3,713 nodes | 3 Dec, Kiraly |
| Home node bytes per slot: SEACAST 19 to 22 MB vs gossipsub 67 to 157 MB | Wavetank, 1,000 nodes, five tiers, `pq` `b73c6956b0` sizes (votes 2,548 B, aggregates 266,240 B) | 5 Dec, Kiraly (draft) |
| 1,556 B: every vote fits two packets on 1,500-byte paths, none fits one; edge for one packet about 1,204 B | TCP/IPv6 and quic-go, 64 B margin | 7 Dec, Kiraly |
| 1,500 B vs 1,400 B messages: p95 1,731 vs 1,698 ms, "no cliff" | QUICHE in Shadow, 1,024 nodes | by 4 Dec, Kamil |
| EIP-8529 header 2,843 B (1,995 B at 1,556, our arithmetic); signature in every 3,125 B chunk +77 % (+50 %) | 2,048-member committee, 200,000 B proof | 4 Dec, EIP-8529 at `d8b7046` |

## 6. Stale statements in the book

Grepped: `book/31-*.md`, `33-*.md` to `37-*.md`, `43-open-problems.md`, `44-laboratory.md`, `C-message-catalogues.md`,
`D-parameters.md`. Line numbers as of the working tree of 2026-12-07.

### 6.1 WOOF

| file:line | Now | Source |
|---|---|---|
| 34-waggle.md:1415-1416 | WOOF has a number and is in the EIPs repository's PR queue: EIP-8529, ethereum/EIPs PR #12792, head `d8b7046` (4 Dec), authors Kamil Salakhiev and Daniel Knopik | PR #12792 |
| 34-waggle.md:1484 | "Proposed: a draft EIP outside the EIPs repository" -> Proposed: EIP-8529, open PR #12792 | same |
| 34-waggle.md:1739, 1742 (Table 34.12) | `PUSH_PHASE` 0 ms, `REQUEST_DELAY` 0 ms (since 3 Dec) | EIP-8529 `1056c93`, `1ba46bf` |
| 34-waggle.md:1757-1758, 1767 | push only by the aggregator; requests at once; quote the new note "essentially a segmented announce-and-pull protocol" | EIP-8529 text |
| 34-waggle.md:1816-1848 (sequence diagram and walk-through with `REQUEST_DELAY` to 7.475 etc.) | redo with `REQUEST_DELAY` 0 and no relay pushes | EIP-8529 |
| 34-waggle.md:1967 | the technique set was settled by 3-4 Dec: push window 0 and request delay 0 | EIP-8529 commits; PQ-CL #7 |
| 34-waggle.md:1982 | "(d) has not been run" -> (d) was run as KW4 by Kiraly (928 hosts: 1,238 ms p95, 3.86 MB) and by Kamil (3,713 hosts: 3,253 ms) | Kiraly woof-variants |
| 34-waggle.md:1984-1985 | Status: (d) chosen for WOOF v1 (EIP-8529), frozen for the devnets on 4 Dec | EIP-8529; PQ-CL #7 transcript |
| 34-waggle.md:1991 and Table 34.14 row "Fetching every aggregate" | that open question was removed (`e909ecd`) and replaced by a MAY-stop rule; `discussions-to: ???` and "TBD." still stand | EIP-8529 |
| 34-waggle.md:2047-2049 | the WOOF PR exists (#12792, ethereum/EIPs, not the networking specs repository) | PR #12792 |
| 34-waggle.md:2089 (Table 34.15) | WOOF row: "for 250 ms" -> producer only | EIP-8529 |
| 34-waggle.md:2208-2214, 2238, 2332, 2346 | not "outside the EIPs repository"; techniques decided for v1 | same |
| 36-pq-votes-on-the-wire.md:1416-1419, 1429-1431 | the follow-up decided segmented announce and pull; Status: EIP-8529 (PR #12792) | same |
| 36-pq-votes-on-the-wire.md:1646-1647 | "had not appeared when we checked on 2 December" -> appeared as ethereum/EIPs #12792 (opened 2 Dec) | same |
| 37-choosing-the-broadcast-layer.md:142-170 (37.1.3) | add: on 3-4 Dec WOOF v1 became push window 0 / request delay 0; frozen 4 Dec; devnets 8 Dec | same; PQ-CL #7 |
| 37-choosing-the-broadcast-layer.md:1630 | the "WOOF with a push window of 0 ms" row is answered (KW4 runs) | Kiraly |
| 37-choosing-the-broadcast-layer.md:1636 | votes on Waggle / announce and pull have been run: Pollinate (100 and 200 nodes, Sukun) and paced pull (2,048 nodes, Shadow, strawman) | dc-networking |
| 37-choosing-the-broadcast-layer.md:1637 | "other slot traffic during the proofs" has runs: pollinate-woof-sims, AT512, Kiraly's full slot | same; Kiraly fullslot |
| 43-open-problems.md:302-305, 338-351 | add EIP-8529 and its v1 settings, Kiraly's variants, the devnets of 8 Dec | as above |
| C-message-catalogues.md:372 | "not in the EIPs repository" -> EIP-8529, PR #12792 | PR #12792 |
| D-parameters.md:367 | "one draft EIP outside the EIPs repository" -> EIP-8529 (PR #12792) | same |
| D-parameters.md:398, 410, 413 (Table D.18) | caption: EIP-8529 at `d8b7046`, 4 Dec; `PUSH_PHASE` 0; `REQUEST_DELAY` 0 | same |

### 6.2 PQ-DC and the vote studies

| file:line | Now | Source |
|---|---|---|
| 36-pq-votes-on-the-wire.md:1150 | "simulated no Waggle or SEACAST votes" -> Sukun simulated Pollinate on Waggle (100/200 nodes) and the strawman simulated paced pull (2,048 nodes); still no SEACAST votes in dc-networking (Kiraly's full slot has SEACAST votes) | dc-networking `fe45a63`; Kiraly |
| 36-pq-votes-on-the-wire.md:1197 | "Neither was simulated": for PQ-DC a slower cadence (R = 32) with k = 3 was simulated (strawman Shadow runs) | strawman README |
| 36-pq-votes-on-the-wire.md:1465-1467, 1490 | PQ-DC design now at R = 32 (Yann): 31,250 votes per slot, the same as PQ-Gasper, not four times; head votes 512 (EIP-8453 in `pq`) | overview; traffic.py comment |
| 36-pq-votes-on-the-wire.md:889-893 | add the multi-subnet study (woven 64 subnets: about 35 floods vs 24) and the strawman's 64 subnets | dc-networking |
| 31-roads-to-pq-finality.md:589-595, 854; 43-open-problems.md:66 | "about 98,300 per slot" holds only for R = 8 (spec); the strawman design has R = 32, 31,250 per slot | overview |
| D-parameters.md:40, 323 | `SLOTS_PER_ROUND` 8 is still the spec value; add a note that the PQ-DC networking design uses 32 (decided by Yann 3 Dec, not specified) | strawman README |
| 34-waggle.md:2181 (Table 34.16) and 37:1650-1670 (baseline box) | the plan of 4 Dec runs gossipsub and two Waggle devnets side by side on 8 Dec | PQ-CL #7 |
| 35-informed-diffusion-and-seacast.md:1667 | SEACAST now has a full-slot simulation (Wavetank, 5 Dec, draft) but still no devnet result | Kiraly fullslot |
| 43-open-problems.md:178 | the 1,280-byte statement still holds at 1,556 B; add the MTU budget (two packets for every vote at 1,556 B; one-packet edge about 1,204 B) and "no cliff" results | Kiraly vote-mtu; Kamil |

### 6.3 Places that derive a number from the 2,404-byte signature

Classification: "own" = book's own arithmetic (recompute at 1,556 B per the leanxmss note); "quoted" = a quoted
result or source text (keep with 2,404 B and say so). "fact" = a statement of the size itself (update).

| file:line | Number | Class | At 1,556 B |
|---|---|---|---|
| 31:3, 35, 283, 532 | 2,404 B signature | fact | 1,556 B |
| 31:421-427 | 2,548 B vote; 62.7 MB / 3.9 MB per slot | own | 1,700 B; 41.8 MB; 1,540 x 1,700 = 2.6 MB |
| 31:568-572 | head vote 2,453 B; 1,024 x = 2.5 MB | own | 1,605 B; 1.64 MB (committee now 512 in EIP-8453: 0.82 MB) |
| 31:589-595, 854 | 2,509 B; 247 MB; 15.4 MB per subnet | own | 1,661 B; 163 MB; 10.2 MB |
| 31:796 | "2,404-byte hash-based signatures" | fact | 1,556 |
| 31:838 | 31,250 x 2,548 = 79.6 MB | own | 53.1 MB |
| 33:1143-1144, 1239 | 117 % / 15 % chunk overhead | own | 76 % / 9.5 % |
| 34:1173-1188 (Table 34.8), 2258, 2331, 2368, 2409-2410 | bundle saves about 5 % | own | 31,424 vs 34,000 B, 7.6 % |
| 34:1369 | 216,767 B message, 2,404 B of it | own (proof 209 KiB quoted) | recompute with 1,556 |
| 34:1403, 1554-1556, 1708 | draft quotes (2,404; 2,843 B header) | quoted | EIP-8529 still says 2,404 |
| 34:1547-1574 | header layout sum, Mermaid diagram | own | 1,995 B header |
| 34:1619-1622, 1737; D:407, 416 | 6,683 / 23,276 / 28,211 B | own (draft figure) | pq-spec note: 5,835 B; max_piece 22,428 B (our arithmetic) |
| 34:1957 | leansim used 2,400 B | quoted | keep |
| 34:2273, 2335 | "2,404-byte signature" travels with first chunk | fact | 1,556 |
| 35:1752-1754 | bid signature 0.3 %, per-chunk cost | own | recompute with 1,556 |
| 36:21, 27 | 2,404 B | fact | 1,556 |
| 36:85, 93, 370, 544, 1694 | study's model (1,600 x 2,404; bundles of 16 x 2,404; 800 x 2,404) | quoted | keep |
| 36:108, 846 (Table 36.11) | calculator output at 2,548 B | own | rerun at 1,700 B |
| 36:395 | 300 x 2,404 = 0.72 MB | own | 0.47 MB |
| 36:1120 | bundle of 50 saves 5 % | own | recompute |
| 36:1465-1467, 1756-1757, 1780 | 1,024 x 2,404 = 2.46 MB etc. | own | 1.59 MB (1,024 x 1,556) |
| 37:39, 1807-1808 | 2,548 B; "about tenfold" | own | 1,700 B; about 7 times |
| 37:978, 1233; 44:627 | 2,843 B header | quoted | keep, note 1,995 B at 1,556 |
| 37:1053 | book model table column 2454 | own | rerun |
| 37:1903, 1945 | 2,548 x 8 / 20 Mbit/s = 1.0 ms | own | 0.68 ms |
| 43:62, 66 | 62.7 MB; 2,509 B | own | 41.8 MB; 1,661 B |
| 43:173, 178, 913 | 2,404 B | fact | 1,556 (still above 1,280 and 1,500) |
| 43:394 | bundling saves only about 5 % | own | 7.6 % |
| 44:159, 167 | 2,404 B | fact | 1,556 |
| 44:403 | about 2.5 kB vote | own | 1.7 kB |
| 44:1010-1031 | script outputs at `--sig-size 2404` (2,548 B, 2,605 B, 8.0 MB) | own (book's script) | rerun with 1,556 |
| D:299, 303 | `XMSS_SIGNATURE_SIZE` 2404 | fact | 1556 (pq `67c1688`; PR #5936) |
| D:336 | 62.7 MB, 3.9 MB, 2,509 B | own | 41.8 MB, 2.6 MB, 1,661 B |

### 6.4 Quotes from the calls

- P2P #12 `transcript_corrected.vtt` maps "Seacast" and "seecast" to "zkast" (28 lines) and "WorkL" to "Waggle". The
  book must not take SEACAST quotes from the corrected file.
- PQ-CL #7 `transcript_corrected.vtt` and `tldr.json` map "Woolf" (WOOF) to "Waggle"; quote the raw `transcript.vtt`
  for the freeze.

## 7. Open questions

1. Which commit of EIP-8529 Kamil froze on 4 Dec (we infer `d8b7046`).
2. Whether the second Waggle devnet ("Announce Pool") is the 0/0 parameter set or whole-proof announce and pull; and
   whether the first uses the old 250/100 ms values (go-waggle `woof` defaults still 250/100).
3. Whether Yann accepts the agents' paced pull, woven covers, k = 3, and the global topic; the 11 questions are open.
4. How the strawman's AT512 failure (no class passes at full load) is resolved: fewer proofs on gossipsub, WOOF for
   leaf proofs, or larger links.
5. Whether R = 32 enters EIP-8453 or `pq-dc`.
6. The bytes-a-slot totals per regime (note not found; script not run).
7. Whether WOOF v1 survives Kiraly's adversarial results (KW4 slows 2 to 3 times with withholders or liars).

## 8. Terms (new)

- **PQ-DC strawman** - the first concrete networking design of post-quantum decoupled consensus, written by agents from
  Yann Vonlanthen's write-up of 3 December 2026 (dc-networking `research/strawman/`).
- **Cohort** - the validators of one round that vote in a given slot: 31,250 per slot at 1,000,000 validators and
  32-slot rounds.
- **Leaf / intermediate aggregator** - a leaf aggregator proves votes from a vote subnet; an intermediate aggregator
  merges leaf proofs in one of four aggregation subnets.
- **Aggregation subnet** - a topic on which leaf proofs travel to the intermediate aggregators (4 in the strawman).
- **Woven covers** - an assignment in which each aggregator's committees cut across the others' instead of lining up,
  so an attacker must silence more aggregators to lose a third of the votes.
- **Uniting merge** - a merge that takes the union of overlapping aggregates instead of concatenating them.
- **Voluntary aggregation** - aggregators add extra committees of their own choosing, so an attacker cannot predict all
  of them.
- **Paced pull ("Hum")** - the slow-dissemination study's announce-and-request configuration run once per slot: each
  node pushes its own votes to 2 partners and pulls the rest within a download budget (5 Mbit/s on EIP-7870 nodes).
- **Pollinate** - a protocol on one Waggle topic in which nodes announce bitlists of the PQ attestations they hold to
  many peers and peers pull the ones they lack (go-waggle `pollinate/pollinate.md`).
- **Disciplined IWANT** - asking one announcer at a time for a gossipsub message, with a 200 ms retry and parking of
  peers that do not deliver.
- **Batch publishing** - holding a node's own signatures until its last of the slot and publishing them together.
- **KW4** - Kamil's WOOF variant with push window 0 and request delay 0 (segmented announce and pull).
- **SW-Pull+2** - a SEACAST profile for WOOF: erasure-coded chunks, no pushes, one ask per peer, two spare asks.
- **Withholder / liar** - an adversarial peer that announces chunks but never serves them; a liar also announces every
  chunk.
- **Wildcomb** - Kiraly's schedule for EIP-8411 payload chunks over Waggle (PR #12674): rate-1/2 Reed-Solomon,
  push until 2 relation peers hold a chunk, rarest first.
- **Wavetank** - Kiraly's (not public) simulator used for the full PQ slot.
- **MTU budget** - the largest signature that lets a vote fit in one or two packets on a given path and transport.

## 9. Sources (path at commit, URL, provenance)

Provenance: human = written by a person; agent = says it was written by an agent; agent (note removed) = an agent note
was removed on 7 Dec in `1e2d46a`, the text is still agent-written; machine = transcript or summary made by a tool.

| Source | Where | Provenance |
|---|---|---|
| dc-networking `overview.md` | `fe45a63` | agent ("reworked by an agent ... he has not reviewed this revision") |
| `research/strawman/README.md`, `analysis/*`, `results/*` | `fe45a63` | agent (five Opus 5.5 agents; Yann has not reviewed); analysis/results not read individually |
| `research/strawman/write-up-as-sent.md`, `write-up-updated.md` | `fe45a63` | human (Yann) |
| `research/pq-gasper/multi-subnet-aggregation.md`, `woven-aggregation.md`, `voluntary-aggregation.md` | `fe45a63` | agent |
| `gossipsub/results/pq-gasper-batch-iwant.md`, `pq-gasper-which-nodes.md` | `fe45a63` | agent (note removed) |
| `posts/pq-gasper-on-gossipsub.md`, `-simulated-network.md`, `-subnet-specs.md`, `-which-nodes.md` | `fe45a63` | agent (note removed) |
| `posts/pq-gasper-multi-subnet-aggregation.md` | `fe45a63` | agent |
| `personal/sukun/pq-dc-simple.md`, `pq-dc-networking-plan.md`, `pq-dc-sim-results.md`, `pollinate-sim-results.md`, `pq-data-per-slot.md`, `pq-data-per-topic.md` | `fe45a63` | human (no provenance header) |
| `personal/sukun/pollinate-woof-sims/README.md`, `n200.md` | `fe45a63` | agent ("Not reviewed by a person") |
| `design/requirements.md`, `properties/*`, `research/open_questions.md` | `fe45a63` | human / mixed (quotes of Yann) |
| eth-networking-studies README, `bytes-a-slot/scripts/traffic.py`, `crosscheck.py`, `vote-mtu/*` | `1949be1` | human-signed (Kiraly); not executed |
| WOOF variants, https://notes.ethereum.org/@cskiraly/woof-protocol-variants | raw `cskiraly_woof-protocol-variants.md` | human-signed (Kiraly) |
| SW-Pull+2, https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2 | raw `cskiraly_seacast-for-woof-sw-pull2.md` | human-signed |
| Wildcomb, https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb | raw `cskiraly_eip-8411-wildcomb.md` | human-signed |
| Full slot, https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast | raw `cskiraly_pq-slot-over-seacast.md` | human-signed, draft |
| MTU budget, https://notes.ethereum.org/@cskiraly/pq-vote-mtu | raw `cskiraly_pq-vote-mtu.md` | human-signed |
| Evaluating a change, https://notes.ethereum.org/@cskiraly/evaluating-a-change-to-ethereum-networking | raw `cskiraly_evaluating-a-change-to-ethereum-networking.md` | human-signed, draft v02 |
| Kamil, https://notes.ethereum.org/@kamilsa/r1dqD6wqMg | raw `kamilsa_r1dqD6wqMg.md` | human-signed |
| EIP-8529 (WOOF), https://github.com/ethereum/EIPs/pull/12792 | raw `EIPs-pr12792_eip-8529-woof_d8b7046df4.md` (kamilsa/EIPs at `d8b7046df4`) | human (author commits; one co-authored suggestion) |
| EIPs PR #12671 (`cb6bac6f5c`), #12674 (`92adf680fc`) | GitHub metadata only | human |
| go-waggle `woof`, https://github.com/sukunrt/go-waggle/tree/woof | raw `sukunrt-go-waggle-woof-pollinate_pollinate.md`, `_README.md`, `go-waggle-woof-woof.go.txt` | spec human-reviewed; code "completely vibecoded" |
| Gattaca Silver p2p doc | raw `gattaca-silver-p2p-gossip.md` (`6630f847ba`) | unknown |
| ethDreamer gist 303d9a12 (EIP-8205 in the deposit contract; not networking) | raw `ethDreamer-gist-303d9a12.json` | human |
| pm `p2pnetworking/2026-12-02_012/` chat, tldr, transcripts | pm clone `upd-new` | chat human; transcript and tldr machine |
| pm `pqcl/2026-12-04_007/` chat, tldr, transcripts | pm clone `upd-new` | chat human; transcript and tldr machine (corrections wrong for WOOF) |
| `sources/notes/update-2026-12-leanxmss.md`, `update-2026-12-pq-spec.md` | repository | agent |

## 10. Not verified

- The strawman Shadow runs: the p2psims report and the paced-pull simulator are not in any repository we could read;
  numbers are as the agent README states them.
- Wavetank, the seacast-go branches and the Wildcomb branches are not public; Kiraly's full-slot and Wildcomb numbers
  cannot be re-run.
- The bytes-a-slot note: URL not found (slugs tried: bytes-a-slot, pq-bytes-a-slot, bytes-per-slot,
  pq-bytes-per-slot, bytes-a-slot-pq, pq-slot-bytes, pq-node-floor); `traffic.py` was read, not executed.
- `vote-mtu/measure/out/budget-*.md` not read; the budget numbers come from the note.
- The commit Kamil froze; the Waggle spec (libp2p/specs PR #732) itself was not re-checked for changes after 2 Dec.
- What "Waggle Announce Pool" means (our reading: announce-pull).
- The `analysis/*` and `results/*` files of the strawman were not read one by one.

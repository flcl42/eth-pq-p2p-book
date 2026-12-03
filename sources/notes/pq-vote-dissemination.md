# Can the network carry post-quantum votes? The dc-networking study and the options on the table

## 1. Scope

Research date: 2026-11-27. Covers the `ethereum/dc-networking` repository (shallow clone at commit
`5254f1af3f32d5a7f5599afcec2e7628e2da17c4`, "Merge pull request #1 from yannvon/pq-gasper-gossipsub",
2026-11-25 01:02 +0100, clone in `sources/_clones/dc-networking`), its Shadow simulations of one PQ Gasper
attestation subnet on gossipsub, the "avenues and compromises" discussed for carrying post-quantum (leanXMSS) votes,
the related sources it names (Nashatyrev's jvm-libp2p simulations, Monnot's aggregation model, LeanGossip, Potuz,
pqai27, P2P call #11, PQ breakout calls, ACDC #191 and later), the `pq`/`pq-dc` consensus-specs branches as far as
subnets/committees/aggregation/gossip are concerned, consequences for book chapters 28 and 31, and a verification of
the outside claims in `sources/_work/peer_claims.md`. Raw copies: `sources/raw/dc-networking/`.

Status labels used below: *shipped* (mainnet), *specified* (in a spec branch, not merged), *simulated* (Shadow or
other simulator, no network), *proposed*, *idea*. Nothing in this file is on mainnet or on a devnet: the PQ-Gasper and
PQ-DC branches are unmerged drafts, and every gossipsub-with-PQ-votes number is a simulation.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2025-01-26 | EIP-7870 (hardware and bandwidth recommendations, Living) created: full node 50/15 Mbit/s, attester 50/25, local block builder 100/50 | `sources/raw/dc-networking/eip-7870.md` |
| 2026-07-20 | dc-networking requirements "vetted line-by-line by Yann"; "Propagation path (voters -> aggregators): the standard gossip vertical"; "Aggregation depth: one layer, as today" settled | `requirements.md`, `open_questions.md` (Settled) |
| 2026-07-28 | First dc-networking meeting in the repo: decision to create a separate design repository (machine summary) | `meetings/2026-07-28.md` |
| 2026-08-04 | LeanGossip (Kumar-Manolios, DEBS '26) churn numbers added to open_questions P4 as a performance argument for point-to-point vote delivery | `open_questions.md`, "Future Ideas" P4 |
| 2026-09-22 | dc-networking call: "Mesh size parameter was proposed for reduction to 4 for weak nodes"; "left the proposal open pending further security review" (machine summary) | `meetings/2026-09-22.md` |
| 2026-10-20 | dc-networking call: "deliver the baseline AR design first and defer post-quantum networking considerations" (machine summary) | `meetings/2026-10-20.md` |
| 2026-10-21 | P2P networking call #10: Sukun's decoupled-consensus gossip simulation (500 nodes, 64 subnets, 2,500 BLS-sized votes per subnet), later used to calibrate Monnot's model | `research/pq/README.md`; forkcast `p2p/2026-10-21_010` |
| 2026-11-09 | Potuz, "My Thoughts on the PQ Roadmap": "We need POCs on the CL right now to see whether gossipsub is even viable" | `sources/raw/consensus-evolution/potuz_pq.md` |
| 2026-11-10 | `pq` branch of consensus-specs started (commit `4dabe73`, "Add PQ feature replacing BLS with XMSS signatures") | `sources/_clones/cs-pq` git log |
| 2026-11-12 | ACDC #191: quick slots declined for Hegotá; BLS decoupled consensus dropped (see Decision records for the exact transcript wording) | forkcast `acdc/2026-11-12_191` |
| 2026-11-17 | `pq` branch: `1b246ff` "Reduce attestation committees per slot from 64 to 16"; `e26cc6f` "Select aggregators deterministically with aggregation committees" (exactly 4); `ee867e9` superset rule after the slot | cs-pq git log |
| 2026-11-17 | `pq-dc` branch: terence `bde2349` "Replace PQ-Gasper with decoupled consensus in the PQ specs" ("The aggregation load of PQ-Gasper looks infeasible within a slot"); unchanged as of 2026-11-27 | cs-pq-dc git log |
| 2026-11-17 | First PQ-CL breakout call (forkcast `pqcl/2026-11-17_001`); Yann's dc-networking slide deck "DC networking - PQ" with the avenue buckets "Keep for PQ-DC" / "Revert for PQ-DC" | forkcast; `personal/yann/2026-11-17-pq-overview.html` |
| 2026-11-17 | Shadow study "One PQ Gasper subnet" marked "final, Nov 17 2026, 20:3x CET" (twelve runs) | `results/pq-gasper-one-subnet.md` header |
| 2026-11-18 | `pq` branch: `98814e4` "Go back to the superset rule for aggregates" (balance rule removed); `ec4e216` "Increase the attestation inclusion delay to two slots" | cs-pq git log |
| 2026-11-18 | PQ-CL breakout #2; P2P networking call #11 with "XMSS signatures broadcast simulations (Kamil)" | forkcast `pqcl/2026-11-18_002`, `p2p/2026-11-18_011` |
| 2026-11-19 | `pq` branch: `4595f0f` "Stagger aggregators and skip redundant aggregates" (`AGGREGATION_CUTOFF_BPS` 4000, `AGGREGATE_DUE_BPS_PQ` 6000, `AGGREGATOR_DELAY_BPS` 500); book chapters 28 and 31 written this day | cs-pq git log |
| 2026-11-20 | `pq` branch: `af898d0` adds testing-only `X_MAX_COMMITTEE_COUNT_PER_SLOT` (mainnet 16, unchanged behaviour); PQ-CL breakout #3 | cs-pq; forkcast `pqcl/2026-11-20_003` |
| 2026-11-23/24 | Subnet-specs follow-up runs: 2,048-node runs 23 Nov 01:54-21:45 CET, 1,024-node runs 24 Nov 01:20-14:06 CET | `posts/pq-gasper-subnet-specs.md` "Runs" |
| 2026-11-24 | Posts "Can PQ Gasper run on gossipsub?" and "What a node needs to carry one PQ Gasper subnet" dated "Draft, 2026-11-24"; avenues page moved to `posts/`; PQ-CL breakout #4 | `posts/`; forkcast `pqcl/2026-11-24_004` |
| 2026-11-25 | dc-networking PR #1 (`yannvon/pq-gasper-gossipsub`) merged, commit `5254f1af` (01:02 +0100) | clone |
| 2026-11-26 | ACDC #192; `pq` branch at `b73c695` ("Sign with real XMSS keys in tests", EIP-8483 alignment) | forkcast `acdc/2026-11-26_192`; cs-pq |

## 3. How it works

### 3.1 What dc-networking is and who works on it

- README: "Cross-team tracker for the networking side of decoupled consensus with post-quantum signatures (PQ-DC):
  delivering and aggregating hash-based AC (available-chain) and FG (finality-gadget) votes at validator-set scale."
  (`sources/raw/dc-networking/README.md`)
- Owner of the study: Yann Vonlanthen (merged PR #1 from `yannvon/pq-gasper-gossipsub`). The PQ Gasper posts are written in his voice ("it doesn't seem to me...",
  avenues post). Most research notes carry `provenance: agent` ("Written ... by an agent from the sources Yann
  collected ... Yann has not reviewed the text line by line": `research/pq/README.md`, `design.md`,
  `aggregator-selection.md`). The gossipsub README is also `provenance: agent`. Treat them as reviewed-by-owner only
  where the post says so; the posts are "Draft, 2026-11-24".
- Meeting invitees (2026-10-27 notes; names only): Sukun Tarachandani, Raul Kripalani, Ben Edgington, Roberto Saltini,
  Yann Vonlanthen, Kamil Salakhiev, Francesco D'Amato, Anton Nashatyrev, Mikhail Kalinin, Barnabé Monnot, Csaba Kiraly,
  Kevaundray Wedderburn, two Lambda Class developers. Meeting notes are Google Meet machine summaries plus transcripts
  (the "Summary"/"Decisions" blocks are machine-made).
- Terms as used in the repo:
  - **PQ-DC**: decoupled consensus (EIP-8453: available chain "AC" driven by a small committee's head votes, plus a
    finality gadget "FG" with votes from the whole validator set once per round) with hash-based signatures.
  - **PQ Gasper**: "keeps today's Gasper consensus and replaces BLS attestations with post-quantum signatures"
    (`research/pq-gasper/README.md`); the spec is the `pq` branch.
  - The 2026-11-12 pivot: README "**2026-11-12:** ACDC #191 dropped BLS decoupled consensus; DC work targets PQ from the
    start." `research/pq/README.md` quotes the call as "BLS decoupled Consensus is dead; DC work must proceed as PQ-DC
    only" (this wording matches the forkcast *machine* key-decision record; see Decision record D1 for the transcript).
- Repository layout relevant here: `design/requirements.md` (binding envelope, BLS-era, "PQ rework next"),
  `research/pq/` (PQ-DC arithmetic), `research/pq-gasper/` (PQ Gasper spec reading, aggregator selection, Shadow
  simulations in `gossipsub/`), `posts/` (four shareable write-ups), `benchmarking/` (BLS-only devnets),
  `personal/` (unreviewed scratchpads).

### 3.2 The load model of the PQ Gasper study

From `posts/pq-gasper-on-gossipsub.md` (Setup) and `results/pq-gasper-one-subnet.md` (Setup):

| Parameter | Value in the study | Note |
|---|---|---|
| Validators | 800,000 ("800k validators, PQ Gasper sends 25,000 signatures per slot") | 800,000 / 32 = 25,000 |
| Subnets | 16 (as in the `pq` branch and leanVM's benchmark) | `ATTESTATION_SUBNET_COUNT_PQ = 16` |
| Signatures per subnet per slot | "about 1,600" (800k / 32 / 16 = 1,562.5) | load runs: 200, 300, 400, 600, 800 |
| Signature | 2,404 B leanXMSS ("4 + 1,200 + 1,200"; "Not the definitive parameter set") | `gossipsub/sources.md`; only signature bytes are counted, not the 144 B of indices and `AttestationData` of a `SingleAttestation` |
| Bundling | each publisher "bundles its own into messages of up to 16" (`--batch 16`), sent when its last signature of the bundle is ready | an approximation of EIP-8334-style bundling at source; not the EIP-8334 wire format |
| Messages and bytes per slot (2,048 nodes) | 1,600 sigs: 302 messages, 3.84 MB; 800: 203, 1.92 MB; 600: 172, 1.44 MB; 400: 137, 0.96 MB; 300: 115, 0.72 MB; 200: 90, 0.48 MB | one-subnet study, Load table |
| Who signs | each slot draws signers "at random, with replacement, in proportion to each host's validators"; 97.6 % of signatures come from 1 Gbit hosts (post: "98 %") | churn loses 0-4 signatures per slot |
| Publish time | 4 s + U[0, 0.5 s) into the 12 s slot | today's (pre-Gloas) attestation time, not the `pq` spec's 3 s |
| Deadline | "every node needs every signature 8.0 s into the slot, when aggregation starts" | today's aggregation time; window 3.5-4 s |
| Who needs it | "Every node subscribes to the topic and needs every signature, its own excepted" | every simulated node is in the one subnet |
| Pass rule | from slot 2, at least 99 % of each link class holds every signature at 8.0 s, in every slot, and late first deliveries (8-16 s) do not build up | slots 0-1 are warm-up |

Spec comparison (my reading, `pq` branch at `b73c695`, 2026-11-26): attestations are due at 3 s
(`ATTESTATION_DUE_BPS_GLOAS` = 25 %), and the four aggregators of a committee cut off collection at 4.8 / 5.4 / 6.0 /
6.6 s (`AGGREGATION_CUTOFF_BPS = 4000` plus `AGGREGATOR_DELAY_BPS = 500` per position), i.e. 1.8 to 3.6 s after the
attestation deadline, and broadcast at 7.2 / 7.8 / 8.4 / 9.0 s (`AGGREGATE_DUE_BPS_PQ = 6000`)
(`sources/raw/dc-networking/specs/pq-validator@b73c695.md`, "Construct aggregate" table). The study's 4 s window from
4.0 s to 8.0 s is therefore longer than the 1.8 s the first spec aggregator gets, equal to what the last one gets
(3.6 s from 3 s). The study does not say this; it is my comparison. The study also counts only signature bytes
(2,404 B) where a `SingleAttestation` on the `pq` branch is 2,548 B (Chapter 28's count, consistent with the spec
container: 128 B data + 8 + 8 + 2,404).

The subnet-specs post restates the load: "800k validators ÷ 32 slots ÷ 16 subnets ≈ 1,600 signatures per subnet per
slot. Each is a 2,404 B leanXMSS signature, sent in bundles of up to 16 per publisher. That is about 302 messages and
3.84 MB per slot." With 1,024 nodes "a slot's signatures travel in about 211 messages instead of 302, because each
publisher bundles more of them."

### 3.3 The simulation set-up

Main study (`results/pq-gasper-one-subnet.md`, Setup; `posts/pq-gasper-on-gossipsub.md`, "Setup" and "How the
simulations were run"; `p2psims/README.md`; `sim/README.md`):

- **Simulator:** Shadow 3.3.0, which "runs each node's real binary as a Linux process, and emulates the network and TCP
  under it in simulated time". Patched:
  1. `shadow-3.3-fixes.patch` fixes two Shadow bugs: "Host upload limits are ignored" (`bandwidth_up_bits` filled from
     `bandwidth_down`; a two-host check "client 50 down / 15 up sending 6.7 MB took 1.1 s before the fix and 3.7 s
     after") and "A 65,535-byte cap per `send()`" that stalled Tokio writers for good on fast links.
  2. `shadow-3.3-jitter.patch`: exponential per-packet delay, FIFO per destination.
  3. `shadow-3.3-rtt6.patch` (TCP fidelity, cumulative over rtt..rtt5b): "Linux v6.12 CUBIC with HyStart, window
     validation and slow start after idle (stock Linux)"; Linux's RTT estimator and RTO, Eifel undo, post-RTO window,
     RFC 7323 echo rule. "Slow start, fast recovery and the RTO handling stay Reno's." The post summarises: "TCP: Linux
     6.12's CUBIC with HyStart, its RTT estimate and timeouts, and slow start after idle."
- **Node:** `wbsim`, "a rust-libp2p node (TCP, noise, yamux) on gossipsub 0.49.5" (the crate `libp2p-gossipsub`
  0.49.5; the posts write "rust-libp2p 0.49.5", which is the gossipsub crate version, not the `libp2p` umbrella crate;
  the older WB-PQ runs say "real rust-libp2p 0.56"). IDONTWANT "above 1,000 B". Two gossipsub patches: lazy send-queue
  allocation ("Messages are queued and dropped exactly as before"; avoids 0.55 MiB per peer, 110 MB at 200 peers) and
  per-client IWANT-promise scoring rules. Built with rustc 1.95.0 (`cf2` binary).
- **Scale:** 2,048 hosts × 20 slots (12 s) after 30 s warm-up, seed 1; "2,048 nodes is the largest network that fits
  the simulation machine"; the 1,600 run "stopped after slot 14 at its memory limit" (235 GiB watchdog; memory grows
  ~8 GiB per slot at this load). Machine "p2psims": 96 CPUs, 503 GiB; a 2,048-node run used 48 CPUs, 1.3-2.6 h and up
  to 235 GiB. Twelve runs: six loads, five single-change levers, one diagnostic.
- **Hosts and links:** 2,048 hosts sampled from a mainnet crawl (`data/f9ba162f-nodes.csv`, not published "because it
  maps validators to nodes"; 13,613 rows, 727,723 validators, 10,902 nodes with at least one; 126,255 validators on
  1,639 of the 2,048 sampled hosts). "Hosts with more than 8 validators, plus 20 % of the rest, have 1 Gbit (742 hosts,
  36 %). The others keep EIP-7870 links: 50/25 Mbit/s with validators (976 hosts) and 50/15 without (330 hosts)." The
  36 % 1 Gbit share "is an assumption" (post, Caveats).
- **EIP-7870 numbers** (Living EIP, `sources/raw/dc-networking/eip-7870.md`): Full Node 50 Mbps down / 15 Mbps up,
  4c/8t, 32 GB; Attester 50/25, 8c/16t, 64 GB, "Minimum tested: 15 Mbps (as per ethPandaOps simulations where 40% of
  the network had Gigabit connections and the other 60% had 15 Mbps upload)"; Local Block Builder 100/50, 8c/16t,
  64 GB; Validators using MEV-Boost 50/25. "25 Mbps was chosen as a buffer".
- **Client mix** (Probelab shares): Lighthouse 53 %, D 5/3/10, heartbeat 1 s, 200 peers; Prysm 21 %, 70 peers; Nimbus
  160 peers, Teku 100, Lodestar and other 200; non-Lighthouse D 8/6/12, heartbeat 0.7 s. "Each node runs one client's
  peer target, mesh degree and peer scoring", but every client runs on rust-libp2p 0.49.5's send queues (Caveats).
- **Scoring:** "client-faithful" (`bin/cf2`): slow-peer penalty (Lighthouse and "other" keep rust-libp2p's -10 per
  failed send; others 0), mesh-delivery P3/P3b per client, IWANT promises per client. "The PQ topic is scored as one of
  16 PQ subnets: topic weight 1/16, expected rate = the messages actually published on it (302 per slot at 1,600
  signatures). Mesh-delivery scoring on the PQ topic switches on about 204 s after a node joins its mesh, around
  slot 15." Per-client scoring was read from client source code (`results/gossipsub-scoring-by-client.md`).
- **Realism layer** (`results/realism-calibration.md`, `sim/perturb.py`): WonderNetwork RTTs between 12 cities;
  home access lines drawn independently of speed: fiber 45 % / cable 33 % / DSL 22 %, adding 4 / 8 / 13 ms each way
  and losing 0.05 / 0.1 / 0.25 % of packets per direction (latencies from FCC MBA; loss values "estimates within the
  FCC's 'a few tenths of a percent is common'"); data-centre links lose 0.01 % within a continent and 0.05 % between
  continents; exponential jitter; signature verification 400 µs per signature on 4 workers, three times slower on 20 %
  of home hosts (0.4 ms taken from leanSig benchmarks of 0.19-0.39 ms on one M1 core, "not re-checked"); 30 % of home
  hosts behind NAT ("never discovered, inbound refused"); churn: 30-minute mean connection life, 0.143 restarts per
  day, 0.5 % leave and 0.5 % join.
- **Downlink queue (CoDel):** "Shadow queues a node's incoming packets with CoDel: once packets have waited more than
  10 ms for 100 ms, it drops packets at a rising rate until the wait is short again." 10 ms target ("the RFC suggests
  5 ms"), 100 ms interval, no packet limit, no flow queueing (`codel_queue.rs` L23-L33). "The upload side has no such
  queue: a host's outgoing data waits in its TCP send buffers and is delayed, not dropped."
  (`results/pq-gasper-subnet-specs.md`)
- **TCP gaps:** "The simulated TCP has SACK and a 200 ms minimum RTO but no tail loss probe or RACK, so it repairs losses
  more slowly than Linux, and these results are pessimistic for lossy lines." (subnet-specs study, Result).
  Loss is dropped "each packet independently, and real lines lose packets in bursts".
- **Background traffic:** "blocks, data columns, aggregates and sync-committee messages at mainnet rates; no BLS
  attestations, which PQ Gasper replaces" (`--no-att`); aggregates kept "as a stand-in for the aggregation traffic that
  follows the deadline".
- **Calibration** against today's BLS load (no PQ) at 2,048 hosts with client-default peer counts: block first-seen
  p50/p90/p99 1.84 / 2.88 / 4.48 s against mainnet 2.06 / 3.51 / 4.52 s; attestation after the 4 s mark p50/p95
  0.94 / 1.93 s against 0.83 / 1.96 s; duplicates per block / attestation 3.74 / 2.17 against median 3 / 2. "The
  calibration found the sim's blocks spread faster than mainnet's (about one gossip hop fewer than a ~10k-node
  network)."
- **Not modelled / out of scope:** aggregation and everything after 8.0 s ("Aggregation is not part of the subnet's
  gossip and is not simulated"); a node in several subnets ("Each node joins one subnet"; "The load adds up per subnet
  joined"); networks larger than 2,048 nodes; QUIC (TCP only); Lighthouse's separate control-message queue ("Lighthouse's
  fork keeps control messages in a separate queue, and the non-Rust libraries do not expire queued messages");
  burst loss; TLP/RACK; runs longer than 20 slots; more than one seed per load (main study); nodes with more than 8
  validators on less than 1 Gbit.

### 3.4 Results: completion by load and link class

Main table (`results/pq-gasper-one-subnet.md`, Verdict; worst slot, share of the class holding all signatures at
8.0 s; 2,048 hosts, seed 1):

| Signatures per subnet per slot | 200 | 300 | 400 | 600 | 800 | 1,600 |
|---|---|---|---|---|---|---|
| Messages, MB per slot | 90, 0.48 | 115, 0.72 | 137, 0.96 | 172, 1.44 | 203, 1.92 | 302, 3.84 |
| 50/15 (330 hosts) | pass 100 % | pass 99.1 % | fail 98.5 % | fail 90.3 % | fail 77.9 % | fail 23.3 % |
| 50/25 (976 hosts) | pass 100 % | pass 99.7 % | pass 99.1 % | fail 95.5 % | fail 90.8 % | fail 53.3 % |
| 1 Gbit (742 hosts) | pass 100 % | pass 100 % | pass 100 % | pass 99.9 % | pass 99.6 % | fail, just 98.9 % (slot 2 only) |
| Signatures missing at 8.0 s, 50/15 / 50/25 / 1 Gbit | 0 / 0 / 0 | 0.012 / 0.004 / 0 % | 0.046 / 0.025 / 0 % | 0.40 / 0.19 / 0 % | 1.3 / 0.58 / 0.002 % | 12.8 / 4.1 / 0.020 % |
| Upload handed to TCP, 4-8 s, 50/15 / 50/25 | 34 / 23 % | 46 / 31 % | 56 / 39 % | 72 / 50 % | 84 / 59 % | 115 / 85 % |
| Upload handed to TCP, 4-5 s, 50/15 / 50/25 | 108 / 75 % | 126 / 93 % | 135 / 101 % | 141 / 107 % | 140 / 108 % | 145 / 110 % |
| Download, 4-8 s, 50/15 / 50/25 | 13 / 13 % | 18 / 18 % | 23 / 24 % | 30 / 32 % | 34 / 39 % | 41 / 50 % |
| PQ sends dropped after 1 s in a peer queue, 50/15 / 50/25 / 1 Gbit | 7 / 5 / 2 % | 14 / 11 / 4 % | 22 / 18 / 6 % | 33 / 29 / 12 % | 39 / 38 / 18 % | 49 / 52 / 39 % |
| Last needed signature p90, 50/15 / 50/25 / 1 Gbit | 5.3 / 5.2 / 4.9 s | 5.7 / 5.5 / 5.0 s | 6.1 / 5.7 / 5.1 s | 7.0 / 6.3 / 5.0 s | 8.9 / 7.0 / 5.2 s | 15.4 / 11.4 / 5.4 s |

(The 1,600 column covers slots 2-14 only, because the run hit the memory cap.) "Upload above 100 % means the node
writes more than its uplink carries and its socket buffers fill."

Headline 1,600 run in detail (same file): mean completion 28.5 % (50/15), 55.8 % (50/25), 99.5 % (1 Gbit);
signatures missing at 8.0 / 9.0 s: 12.8 / 9.5 % (204 per node), 4.1 / 2.5 % (65), 0.020 / 0.011 %; signatures held at
6 / 7 / 8 s: 60 / 80 / 87 % (50/15), 76 / 92 / 96 % (50/25), 99.5 / 99.9 / 100 % (1 Gbit); last needed signature p50 /
p90 8.9 / 15.4 s (50/15), 7.6 / 11.4 s (50/25), 5.2 / 5.4 s (1 Gbit); nodes still incomplete at 20 s: 22 %, 5 %, 0;
busiest node upload 171 % (50/15) and 140 % (50/25); "PQ copies received per needed message; IWANT requests per node
and slot: 4.2; 1,140 (50/15), 4.6; 1,035 (50/25), 4.4; 99 (1 Gbit)"; PQ mesh degree at 3.95 s 6.1 (50/15), 6.5 (50/25),
8.1 (1 Gbit). "The same nodes fail: 322 of 330 50/15 hosts and 791 of 976 50/25 hosts are incomplete at least once".

Boundaries in the authors' words: "between 300 and 400 signatures per subnet per slot for 50/15 nodes (0.72-0.96 MB
per slot ...), between 400 and 600 for 50/25 nodes (0.96-1.44 MB) and at about 1,600 for 1 Gbit nodes. A home class
starts to fail once the subnet takes about half of its uplink over 4-8 s: 50/15 nodes pass at 46 % and fail at 56 %,
50/25 nodes pass at 39 % and fail at 50 %. In the first second after publication even a passing class hands its uplink
about as much as it carries (50/15 at 300: 126 %; 50/25 at 400: 101 %)."

Post wording (2026-11-24): "**Not at 1,600 signatures per subnet.** ... In the worst slot, only 23 % of home nodes
without validators and 53 % of home stakers had every signature 4 s after publishing began. Gossipsub delivered to
every class up to 300 signatures per subnet per slot; beyond that, forwarding fills home uplinks." And: "A Gasper
subnet is four to five times what home nodes can carry."

### 3.5 Failure mechanisms and their evidence

The authors' chain of causes (one-subnet study, "What holds back delivery to home nodes"; post section "Home nodes fail
once forwarding takes about half their uplink"):

1. **Forwarding overloads the home uplink.** "Every node in a subnet's mesh forwards each signature to its mesh peers.
   At 1,600, a home node without validators hands TCP 115 % of its uplink over 4-8 s on average, and 171 % at the
   busiest node. A home staker hands it 85 %, and 140 %. Downloads average 41 % and 50 % of the link." Evidence: the
   upload/download rows of the load table; downlink never above 50 %.
2. **ACKs and control messages queue behind data.** "With the uplink full, the node's ACKs and IWANT requests queue
   behind its forwards." IWANTs and IDONTWANTs "share the gossipsub send queue with forwards in rust-libp2p 0.49 (not
   measured separately)". Evidence (diagnostic run, 512 hosts × 8 slots, `--freeride-share 0.3`, 30 % of hosts never
   forward; TCP on paths from 1 Gbit senders, per 1,000 data packets):

   | Path | TCP timeouts | Retransmitted packets | Smoothed RTT minus base RTT p50 / p90 / p99 |
   |---|---|---|---|
   | 1 Gbit -> 50/15 forwarding | 12.9 | 49 | 44 / 179 / 441 ms |
   | 1 Gbit -> 50/15 leaf | 0.41 | 2.7 | 7 / 11 / 24 ms |
   | 1 Gbit -> 50/25 forwarding | 6.7 | 25 | 12 / 49 / 143 ms |
   | 1 Gbit -> 50/25 leaf | 0.41 | 2.6 | 6 / 11 / 26 ms |
   | 1 Gbit -> 1 Gbit | 0.20 | 0.4 | 1 / 3 / 5 ms |

   "The same senders reach a forwarding home node with 16-31× the TCP timeouts of a leaf on the same link."
3. **Expiry of queued forwards.** rust-libp2p 0.49.5 drops "forwards dropped after 1 s in a peer's queue, publishes
   after 5 s". "After the timeouts the senders' windows collapse, their queues to the node back up, and forwards that
   waited 1 s are dropped. Even 1 Gbit nodes drop 39 % of their PQ sends while using 5 % of their uplink." Share of PQ
   sends dropped rises with load from 7 % to 49 % (50/15) and 5 % to 52 % (50/25). Same diagnostic: home leaves miss
   2.2 % / 2.0 % of signatures against 17.3 % / 6.6 % for forwarding home nodes ("3 to 8 times fewer").
4. **Saturated peers dropping forwards** are "the smaller part": leaves with idle uplinks "still miss 2 % and stay at
   74-79 % complete"; home senders reach them with 2.5-3.4 timeouts per 1,000 packets against 0.4 from 1 Gbit senders.
5. **Packet loss on the home access line decides who misses near the boundary.** "At 300 and 400, DSL hosts, about a
   fifth of home hosts, hold 73-92 % of the incomplete home node-slots"; all are complete once loss, churn, NAT and
   slow CPUs are off; "NAT makes no difference and slow CPUs little". The subnet-specs follow-up isolates loss (3.7).
6. **Slow start after idle.** "stock Linux drops a connection's congestion window back to its initial size after it has
   been idle for longer than one retransmission timeout, so each slot's burst starts in slow start on idle
   connections." With `net.ipv4.tcp_slow_start_after_idle=0` at 400: 50/15 passes "by the rule's last node (3 of 330)",
   missing signatures fall about 3× (0.046 -> 0.016 %). "One seed, so this is a margin, not a firm pass."
7. **Peer scoring thins home meshes.** "Lighthouse and the 'other' clients mark slow peers negative when their own sends
   to them fail. 22-26 % of connections to 50/15 nodes are negative from slot 6 (20-23 % to 50/25, 12 % to 1 Gbit), and
   24-46 % of 50/15 nodes have fewer than 6 PQ mesh peers (never 0)." Calibration notes: Lighthouse's slow-peer
   penalty is "-10 per message that rust-libp2p fails to send to a peer, from a full or timed-out queue ... Under PQ
   load, a node's own congested uplink drops forwards and blames the peer. Honest peers go negative, and the heartbeat
   prunes them from the mesh." The authors do not claim scoring is a primary cause at 1,600; they report it as an effect.
8. **CoDel drops on a 50 Mbit/s downlink** (only in the subnet-specs runs with 100 up): see 3.7.

Not a cause: mesh makeup ("50/15 node-slots with every signature had 32.5 % 1 Gbit peers in their PQ mesh, and those
missing some had 36.2 %"); node count ("A home node's upload is set by its mesh degree, not by the node count").

"Levers that should help therefore cut a home node's upload in the 4-8 s window: fewer signature bytes per slot, not
forwarding, a lower mesh degree for home nodes, or uplink queueing that does not hold ACKs and control messages behind
data. TCP without slow start after idle helps at the margin."

### 3.6 Single-change levers at fixed load

| Lever (one change against the load runs) | Load | Effect on home nodes (worst slot) |
|---|---|---|
| 80 % of hosts on 1 Gbit (1,640) instead of 36 % | 1,600 | No rescue: 23.2 % (50/15), 52.9 % (50/25); signatures missing fall ~40 % (12.8 -> 7.3 %, 4.1 -> 2.3 %); 1 Gbit passes 99.8 %; home upload 4-5 s rises (50/15: 145 -> 163 %) |
| No packet loss, churn, NAT or slow CPUs | 400 | 50/15 passes 99.4 % |
| No slow start after idle | 400 | 50/15 passes 99.1 % (3 of 330, last node the rule allows) |
| 512 hosts instead of 2,048 | 400 | Same verdict (50/15 fails, 1 of 86); misses halve (fewer, fuller bundles: 73 messages instead of 137) |
| Today's BLS attestations kept | 300 | 50/15 fails in slot 2 only (98.8 %, 4 of 330); home BLS attestations missing at 8.0 s rise 0.007 -> 0.063 % (50/15); blocks unaffected |
| 800 signatures of 2.4 kB as a stand-in for 1,600 of ~1.2 kB (Potuz's option) | 800 | Fails both home classes (77.9 %, 90.8 %); "its 99 extra messages per slot add about 0.3 MB of control traffic per node in the 4-8 s window"; "The message count changes the margin, not the verdict" |

Post: "**No single setting rescues 1,600**".

### 3.7 What a node needs to carry one subnet (subnet-specs follow-up)

`posts/pq-gasper-subnet-specs.md` (Draft, 2026-11-24) and `results/pq-gasper-subnet-specs.md` ("Final, Nov 23, 2026,
22:10 CET") / `-1024.md`. Same 1,600-signature subnet, same 742 data-centre nodes; all 1,306 home nodes get the link
under test; access-line loss at full, one fifth (0.01 / 0.02 / 0.05 %), or none (`--access-loss-scale`). Pass: at most
1 % of online home nodes miss a signature at 8.0 s in every slot (slots 2-19).

Headline: "**A node needs about 100 Mbit/s of download and 75 to 100 of upload, on a line that loses almost no
packets.**"

Requirement table (post):

| Requirement | Result | What the runs show |
|---|---|---|
| Upload | 75 to 100 Mbit/s | 1,000/75 and 100/100 pass; 1,000/50 fails narrowly (96.2 %) |
| Download | 100 Mbit/s | 100/100 passes with two seeds; 50/100 fails at 77.8 % "because the simulated downlink queue drops packets from the burst" |
| Access line | at most about 0.01 % loss per direction | at 1,000/200, 0.01 % lines pass on 2,048 nodes, one node short in one slot on 1,024; 0.02 %: 96.8 %; 0.05 %: 81.4 % |
| CPU | not the limit on 4 cores | at 2 ms per signature (5× the model) 100/100 still passes; nodes at 6 ms finish by 6.9 s |
| Memory | tens of MiB for gossip | ~90 MiB at 100/100 after 20 slots vs ~61 MiB with 200 signatures |

Loss-free home lines (2,048 nodes, worst slot, incomplete nodes):

| Home link (down/up) | Complete | Missed | Last sig p99 | Upload % (4 s / first s) | Download % (4 s / first s) |
|---|---|---|---|---|---|
| 1,000/100 | 99.7 % (4 of 1,302) | 0.007 % | 5.9 s | 34 / 94 | 4 / 9 |
| 1,000/75 | 99.4 % (8) | 0.006 % | 6.2 s | 42 / 106 | 4 / 8 |
| 100/100 | 99.2 % (11) | 0.013 % | 6.7 s | 33 / 71 | 41 / 60 |
| 100/100, seed 2 | 99.4 % (8 of 1,319) | 0.013 % | 6.7 s | 34 / 73 | 42 / 61 |
| 1,000/50 | 96.2 % (50) | 0.040 % | 7.0 s | 55 / 123 | 4 / 6 |
| 50/100 | 77.8 % (289 of 1,303) | 0.28 % | 9.8 s | 30 / 43 | 64 / 63 |

With the usual access loss no link passes: 1,000/200 77.9 %, 1,000/100 78.8 % (uplinks 13 % and 26 % busy). Switching
access loss off, with latency and jitter kept, takes 1,000/100 from 78.8 % to 99.7 %. By line type at 1,000/200 with
usual loss (node-slots complete, worst slot): fiber 0.05 % 98.2 (97.4), cable 0.1 % 79.0 (73.2), DSL 0.25 % 49.2 (44.1);
with a fifth of the loss: 99.7 (99.3), 98.2 (96.8), 86.2 (81.4). "The same loss costs more on a line with more delay."
"Read the line types as loss and delay levels, not speeds." "The model is probably harsher than real lines."

Burst profile (Mbit/s, mean (p90)): home 100/100 uploads 33 (46) over the 4 s and 71 (110) in the first second,
downloads 41 (65) and 60 (74); data-centre node in that run uploads 56 (80) and 162 (252). "a home node at 100/100
downloads about 21 MB in the 4 s. It receives each message 5.5 times." Data-centre nodes "are 36 % of the nodes and
send 49 % of the upload". "Validators don't change it ... The load is forwarding, so the requirement holds for any node
in the subnet." EIP-7870 comparison: "The subnet asks for twice an attester's download and three to four times its
upload. A local block builder's 100/50 has the download, and its upload is the 50 that fails narrowly."

1,024-node repeat: every verdict the same (e.g. 100/100 99.1 % (6 of 655), 50/15 and 50/25 26 % and 53 %, 80 % on
1 Gbit 22 % and 48 %). Risks named: real lossy lines may do better; download limit "comes from the simulator's queue";
"100/100 is close to the bar"; "The result assumes that 36 % of nodes are on 1 Gbit".

### 3.8 WB-PQ: votes straight to aggregators (the original direct-delivery proposal)

`research/pq-gasper/gossipsub/DESIGN.md`, `results/model.md`, `results/sim.md`, `results/gasper.md`. The gossipsub
README calls it "WB-PQ, the original proposal, where aggregators subscribe to a topic and receive its votes directly
instead of by gossip (Wonderboom-style, close to the direct-to-aggregators avenue in the PQ Gasper avenues post)".

- Follows Wonderboom (arXiv:2602.06655): "votes travel point-to-point along an aggregation tree, not through gossip
  meshes", with one twist: "anyone can subscribe to a topic and become a direct recipient of its votes".
- Example system: 800k validators, 10,000 nodes, 25,000 votes per slot, 64 topics of 391 votes; vote "leanSig
  3,104 B + 168 B data/framing = 3,272 B" (an older, larger instance than 2,404 B); leaf proof 220 KiB, block proof
  256 KiB; tree 64 leaves -> 8 internal -> proposer.
- Subscription: signed `Subscription{node_id, quic_addr, topic_bitfield, epoch, validator_index, sig}` on a global
  registry topic once per epoch, ≈ 3.3 KiB, "backed by a validator key".
- Vote delivery: "The voter picks **K = 16 recipients** among the topic's subscribers by rendezvous hashing (highest
  `H(validator_index, slot, subscriber_id)`)"; pre-opened QUIC connections; one hop. Censorship only if all K are
  adversarial: K = 16 at 33 % adversarial: 2.3 × 10⁻⁸ (0.02 votes per 800k); K = 8 at 33 %: 1.5 × 10⁻⁴ (122 votes).
- Tree: announce-then-pull; each parent pulls "the **largest** aggregate and **one random** one per child"
  (Wonderboom's censorship rule).
- Shadow (312 hosts = one mainnet node's view of 2 subnets of 391 votes, EIP-7870 links: 80 % voters 50/25, 20 %
  1 Gbit; 5 slots, 3 seeds; rust-libp2p 0.56): bytes received per needed vote byte **4.2** for gossip vs **1.02** direct
  (κ = 6.7 when links keep up; 5.9 with one subnet); vote latency p99 2.3-2.6 s gossip vs 0.42 s direct; votes missing
  at the deadline 0.10-0.20 % gossip vs 0 direct ("480 of 480 recipient·slots complete"); rust-libp2p dropped "~700k
  per slot, ~2,300 per node" forwards. At the 8-slot DC cadence (1,560 votes per subnet): gossip "16 %" of votes missing
  (worst aggregator 20-25 %), direct 0, p99 0.43 s.
- Load model at 800k / 32 slots: solo voter uploads 51 KiB once per epoch direct vs 16 MiB per slot each way in gossip
  for 2 subnets; network-wide vote bytes 1.2 GiB direct vs 160 GiB gossip (128×). "Proving is the bottleneck":
  ~250 8-core aggregator machines, 2.5 % of nodes. "Connections are the engineering risk."
- Privacy: "direct sends reveal which node hosts which validator to K aggregators per vote, no worse than today's
  subnet fingerprinting (accepted for phase 1 in requirements.md), but more targeted" (Open questions).
- Gasper variant (`results/gasper.md`, 224 hosts): 32,768 leanSig votes each to all 128 aggregators in 4 s works "with
  margin under 1 s, if two conditions hold": aggregators on fast downlinks (each receives 102 MiB in 4 s, 214 Mbit/s;
  on 50 Mbit/s attester links they "held 0.6-2.6 % of votes"), and no voter over its uplink (409 KiB per validator per
  slot; a 25 Mbit/s node "fine up to ~512 validators"). Aggregates to a hidden proposer: ~120 (builder link) / ~60
  (home) if pushed to a 16-node decoy set, ~8 if flooded.

### 3.9 PQ-DC envelope (requirements, research/pq)

- `design/requirements.md` (BLS-era, "PQ rework next"): V "design for the 10⁶ -> 10⁴ consolidation trajectory"; P
  "~10⁴, roughly stable"; "8-slot rounds are OK (~96 s at 12 s slots); 4-slot rounds are a stretch goal"; "a
  subround's votes are aggregated in the next slot; the vote-start offset X ∈ [0 s, 8 s]"; "2 vote kinds per height:
  AC ... votes and FG ... votes"; FG alphabet `Vote(B)`, `Vote(⊥)`, `SecondVote(B)`; "AC votes come from a small
  committee (PTC-vote-like delivery; P1). FG votes come from the full validator set (P2)"; "Phase-1 wire format:
  BLS12-381; individual vote ≈ 100 B"; "only FG (finality) votes are slashable"; "Low client load is a hard
  constraint, tracked separately for validators and non-validator nodes"; "Phase 1 is explicitly non-private".
- `research/pq/README.md` (2026-11-17, agent): signatures per slot = V / round length. Table:

  | Schedule | V | Signatures per slot | Leaf proofs (1,400 each) | Recursion levels | Signature bytes per slot |
  |---|---:|---:|---:|---:|---:|
  | PQ Gasper, 32-slot epoch | 716,800 | 22,400 | 16 | 1 | 54 MB |
  | PQ-DC, 8-slot round | 716,800 | 89,600 | 64 | 2 | 215 MB |
  | PQ-DC, 4-slot round | 716,800 | 179,200 | 128 | 2 | 431 MB |
  | PQ Gasper, 32-slot epoch | 1,000,000 | 31,250 | 23 | 2 | 75 MB |
  | PQ-DC, 8-slot round | 1,000,000 | 125,000 | 90 | 2 | 301 MB |
  | PQ-DC, 4-slot round | 1,000,000 | 250,000 | 179 | 2 | 601 MB |

  Follow-ups stated there: per node, the subnet count decides (PQ-DC at 716,800 on 64 subnets puts 1,400 votes per
  subnet, ~18-22 Mbit/s received per node with 2 subnets and 4-5 copies; on 16 subnets 72-90 Mbit/s); "64 leaf proofs ×
  209 KiB = 13 MiB per slot" so "A recursion tier has to sit between the subnets and the global topic (64 -> 4 -> 1)",
  reopening "one aggregation layer"; leaf proof plus one recursion step 0.75 s (32-core EPYC) to 2.97 s (8-core Ryzen),
  two levels 1.13-4.48 s, so "Q17's 4 s aggregation phase is tight on the slower machines, and Q19's 2 s final
  aggregation does not fit them"; "AC votes are no longer near-free. 512 × 2,404 B ≈ 1.2 MB per slot, sent 512-to-all:
  3.3-4.1 Mbit/s per node at 4-5 copies"; XMSS statefulness (an AC and an FG vote in one slot need two indices).
- Note on committee size: the repo uses 512 for the AC committee (from the decoupled-consensus ethresear.ch post and
  `research/pq`); the `pq-dc` spec branch sets `HEAD_VOTE_COMMITTEE_SIZE = 1,024` (`beacon-chain.md` L702 at `bde2349`).
  dc-networking's PQ Gasper post says "Only a 512-member committee votes on the chain's critical path."
- `pq-dc` spec facts (`bde2349`, unchanged to 2026-11-27): `SLOTS_PER_ROUND = 8`, `ATTESTATION_COMMITTEES_PER_ROUND =
  2,048` (256 per slot), `HEAD_VOTE_COMMITTEE_SIZE = 1,024`, `ATTESTATION_SUBNET_COUNT_PQ = 16`, new topic
  `attestation_{subnet_id}` ("Each validator may propagate one attestation per round, in the slot of its attestation
  committee"), `head_vote` topic; `head_vote_aggregate` and `attestation_aggregate` are "*TODO*: Specify this topic".
- Q17 ("pipelined 4 s + 4 s units, three per slot, 23 per 8-slot round; unit-size parity with today's attestation
  slot as the load argument (needs ≥ 28.1 % consolidation or equivalent bundling)") is the repo's FG schedule; the
  post uses it: "Finality votes still come from the full validator set, in 4 s units sized like today's attestation
  slot ..., so the same per-subnet limit applies, though a late vote only delays finality."

### 3.10 The `pq` spec as of 2026-11-26 (subnets, committees, aggregation duties, gossip)

Read at `b73c695` (`sources/raw/dc-networking/specs/pq-validator@b73c695.md`, `pq-p2p-interface@b73c695.md`).
Changes since `ee867e9` (2026-11-17, the commit Chapters 28/31 describe) that touch the vote pipeline:

| Item | At `ee867e9` (2026-11-17) | At `b73c695` (2026-11-26) | Commit |
|---|---|---|---|
| Aggregate gossip rule | during the slot: IGNORE unless attesting balance beats the best seen; after the slot: superset rule | superset rule only: "[IGNORE] A valid aggregate with a superset of aggregation bits has not already been seen"; plus first valid aggregate per (target epoch, aggregator) | `98814e4` 2026-11-18: "Gossip no longer compares the attesting balance of aggregates ... every aggregate that adds a vote is still propagated." |
| Inclusion delay | ≥ 1 (head credit at delay 1) | `MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`; "The timely head flag now requires an inclusion delay of exactly two slots" | `ec4e216` 2026-11-18 |
| Aggregator timing | all four broadcast at `AGGREGATE_DUE_BPS_GLOAS` = 50 % (6 s) | staggered by position: `AGGREGATION_CUTOFF_BPS = 4000` (4.8 s), `AGGREGATE_DUE_BPS_PQ = 6000` (7.2 s), `AGGREGATOR_DELAY_BPS = 500` (0.6 s) per position: cutoffs 4.8/5.4/6.0/6.6 s, broadcasts 7.2/7.8/8.4/9.0 s, "Proves for 2.4s", "Until proposal 16.8s ... 15.0s" | `4595f0f` 2026-11-19 ("Stagger aggregators and skip redundant aggregates"; Justin Traglia on PQ-CL #3: "I implemented Potuz's idea of staggered aggregations") |
| Redundant aggregates | always broadcast | broadcast only if `should_broadcast_aggregate`: no single received aggregate with the same data and committee includes all its attesters | `4595f0f` |
| Committees per slot | `MAX_COMMITTEES_PER_SLOT_PQ = 16` | unchanged; adds testing-only config `X_MAX_COMMITTEE_COUNT_PER_SLOT` (mainnet 16) "so a smaller devnet can put its validators into fewer, larger committees" | `af898d0` 2026-11-20 |
| Unchanged | `ATTESTATION_SUBNET_COUNT_PQ = 16`; `AGGREGATORS_PER_COMMITTEE = 4` (balance-weighted, public 1-2 epochs ahead); `XMSS_SIGNATURE_SIZE = 2404`; `SingleAttestation` validated with `xmss_verify` on `beacon_attestation_{subnet_id}`; attestations due at 3 s; `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ = 1055231`; `MAX_STARK_PROOF_SIZE = 2**20` placeholder | | |

The `pq-dc` branch is unchanged since `bde2349` (2026-11-17).

A beacon-chain **PQ devnet-0** (pq branch) was running by PQ-CL call #4 (2026-11-24): Barnabas reported a stall when
"we reached the 4096 slots" and clients had to generate new XMSS keys ("on the host, it sometimes takes up to, like,
2 hours to generate the new set of keys"), a large reorg, and slow recovery; Kamil: "the peak uplink and downlink
bandwidth we have is around 40 megabits"; ethDreamer (Mark): attestations arrived "all the way up to 9 seconds at
first". Size not stated in the excerpts read; on PQ-CL #3 Barnabas said "I think we need, like, 512, just to get the
aggregations to be triggered". (forkcast `pqcl/2026-11-24_004`, `pqcl/2026-11-20_003`.) This devnet is small and does
not test mainnet-scale vote dissemination.

### 3.11 Other simulations and models of PQ vote dissemination

**Anton Nashatyrev, jvm-libp2p `pq-gasper` branch** (`pq-gasper.md`, `pq-gasper-mesh-degree.md`, last commit
`e7b69b84`, 2026-11-17; copies `sources/raw/dc-networking/anton-pq-gasper*.md`):
- Measurements (leanVM `e723a8c`, Keccak, CPU only, 2026-11-10): signature 2,404 B, key 32 B; sign p50 4.5 ms (M3 Max)
  / 2.1 ms (M3 Ultra); **verify p50 32 µs / 31 µs**; leaf aggregation 2,000 signatures ("one of 16 subnets"): 245.8 KiB,
  1.86 s (M3 Max), 1.03 s (M3 Ultra), 8.7 GiB peak; 1,000: 236.8 KiB, 0.96 / 0.56 s; merge 16 × 2,000: 264.3 KiB,
  1.77 / 0.93 s, verify 12.6 ms.
- Simulation "variant A" (`DcPqAttestationRunnerTest`, one cold slot): 1,000 nodes, 1M validators; tiers 100 pools
  (10 Gbit), 600 VPS (500 Mbit), 100 upper home (200/100), 100 mid home (100/50), 100 home (50/25); 31,250 votes of
  2,548 B at 3.0 s on 16 subnets; pools subscribe to all 16, VPS to 2, upper and mid home to 1; "The home tier (50/25
  Mbit) **does not subscribe to any attestation subnet**. It only publishes its own votes and receives the aggregates";
  one 260 KiB aggregate per subnet published at 6.5 s. Result: votes p99 at pools 3.84 s, VPS 4.59 s, upper home 4.74 s,
  mid home 5.61 s; aggregates p99 7.12 s (pools) to 10.14 s (home); "Every node has all 16 aggregates before the slot
  ends; the slowest at 11.05 s."
- Mesh degree D = 4 vs 8 (same setup): copies of each vote received 8.7 -> 4.4; pools inbound per slot 863 -> 441 MB;
  vote p99 4.58 -> 4.48 s; "D = 4 halves the vote traffic at no latency cost in an honest network, and holds up to 70%
  withholding attackers. From 80% attackers it degrades earlier than D = 8" (votes delivered at 80 % attackers 98.7 %
  vs 96.9 %; at 90 % 97.4 % vs 91.8 %).
- Differences from dc-networking: transport is UDP/QUIC in jvm-libp2p, no packet loss or churn stated, home tier does
  not relay at all, votes published at 3.0 s (spec time), one slot per point. The two studies agree that home nodes on
  EIP-7870 links cannot be subnet relays at this load; Anton's design simply removes them.

**Kamil Salakhiev, P2P networking call #11** (2026-11-18, forkcast `p2p/2026-11-18_011`, transcript; excerpt in
`sources/raw/dc-networking/calls/p2p-011-2026-11-18-kamil-xmss-excerpt.txt`): "I run simulations on, like, about,
3,700 hosts with 32K validators" voting per slot; "half of the network runs super nodes, half of the network on regular
nodes, it's not realistic"; regular nodes "uplink, to be 50 megabits, and downlink is 100 megabits. It's a bit more
optimistic than what we have in 7870". Results stated orally: reducing mesh degree from 8 to 4 "number of duplicates on
average decreased from 4 to 2.5"; "I also tried mesh degree 3, but then ... Some peers, they actually stopped receiving
the messages"; on EIP-8334: "with large signatures, this doesn't really save much"; built a 20 ms bundling on top of
8334; a "staggered" turn-taking rule (hash of message and both peer IDs decides who pushes and who waits) took
duplicates "from 2.6 to ... 1.6" with a wait over a second; best: turn-taking with "200 millisecond request delay".
Mikel Cortes (ProbeLab) objected that "reducing the duplicates to almost zero ... it's gonna backfire if you go away
from the happy path". Kamil argued EIP-7870 should be revised: "it was presented 21 months ago" (Nielsen's law
doubling every 21 months). On PQ-CL #3 (2026-11-20) Kamil: gossipsub "Is a really bad fit here ... it's even slower
than just naive announce and pull, at least in my simulations" (aggregate broadcast), and aggregation traffic "sometimes
hit, like, 200, sometimes 300 megabits"; on PQ-CL #4 (2026-11-24): "with Waggle and chunking approach, we receive 1.7
duplicates per message. Comparing to gossip-sub, we receive approximately 7 of them ... around 4,000 peers and 32K
validators". These are oral summaries of slides not in the repository; no write-up was found.

**Barnabé Monnot, pq-aggregation-model** (github.com/barnabemonnot/pq-aggregation-model, single commit `2efd04133`,
2026-10-29; copies `monnot-*` in raw): interactive model (v1, v2) "built iteratively in Slack with Centaur". v2: "signature
dissemination is a bandwidth queue over subnet relays (calibrated against Sukun's decoupled-consensus simulations, P2P
call #10)"; "every subscriber receives (and relays) every signature of the subnets it is in, with `sigDup` copies per
message on average"; "The subnet drains at the node-weighted mean link capacity of its relays: home nodes relay as much
as pro nodes." Defaults (v2/app.js): `N: 1000000, totalNodes: 8000, subsPerNode: 2, sigDup: 2, sigOverheadB: 100,
meshD: 8, sigKiB: 1.2, proofKiB: 230`; tiers "Home 7870" (stake share 10 %, node share 87.5 %, 25 up / 50 down) and
"Pro" (90 %, 12.5 %, 1000/1000). dc-networking: "Our runs measured 3.9-5.1 PQ copies per message with IDONTWANT, so 2
duplicates is optimistic" (`gossipsub/sources.md`).

**LeanGossip** (Ankit Kumar, Panagiotis Manolios, "Lean Gossip: Big Gains From Small Talk", DEBS '26, Lisbon, June 2026,
doi 10.1145/3809481.3812610; excerpt `sources/raw/dc-networking/leangossip-debs2026-excerpts.txt`): own discrete-tick
simulator (Δt = 0.1 s), "Gossipsub v1.0 semantics", 1,000 peers with 40-80 connections, single message size 1.5 KiB
("Aggregated attestation 1536"), Poisson publishing, churn 0-30 %. Findings: "(D=8, Dlazy=3) achieves higher delivery,
equal latency, and less than a third of Ethereum's bandwidth cost" (Ethereum modelled as D=8, Dlazy=8); "gossip-based
recovery - not eager-push redundancy - is the dominant mechanism for reliable dissemination under churn". Table 9,
GS(8,1) vs Floodsub (D=60, Dlazy=0): p99 0.7 / 3.2 / 4.8 / 7.8 s at 0 / 10 / 20 / 30 % churn vs Floodsub 0.3 / 0.3 /
0.3 / 0.4 s, with delivery 100 / 99.6 / 99.3 / 98.8 % vs 100 / 97.6 / 95.9 / 93.5 %. dc-networking's open_questions
P4 cites exactly these p99 values as "pure eager-push stays flat at 0.3-0.4 s", omitting Floodsub's delivery loss; and
its "single +10%-churn steps range ~1.1-8.7×" bandwidth figure was not found in the extracted text (see Not verified).
Relevance: no PQ-sized messages; argues that low D with lean gossip is safe for delivery under churn, which supports
the "lower D" avenue only indirectly.

**Potuz, "My Thoughts on the PQ Roadmap"** (2026-11-09, `sources/raw/consensus-evolution/potuz_pq.md`): "Attestations
will now come with 2KB or 1.2KB signatures ... We broadcast 30K of them at the 3-second mark. These are aggregated, and
then the aggregates, now 300KB, need to reach the proposer on time." "We need POCs on the CL right now to see whether
gossipsub is even viable, or whether we will be forced to move to Waggle or whatever its replacement is." "We need to
verify and audit the simulations, and not just trust the few eyes that have gone over them." "If gossipsub fails, we
need to start prototyping and working right away on erasure coding, or at least chunking." "The final STARK recursion
can take between 2 and 3 seconds"; "Builders could also provide aggregates with their bid as a service." On DC: "we can
get a stable chain by broadcasting 512 votes instead of the current 30K"; exit condition: "if Gasper cannot handle the
attestation load with 12-second slots, and we need to start tweaking slots per epoch, slot duration, or any of those
parameters that will blow up our codebases, I would rather invest in moving to DC at that point and delay the fork."

**pqai27** (Ethlabs, ethereum-magicians topic 30351, copy `sources/raw/consensus-evolution/em_30351_pqai27.md`; also
ethlabs.org/writings/pqai27.html): "**pq decoupled consensus or pq Gasper** is the biggest open question: making the
current consensus protocol, Gasper, post-quantum is plausibly the easier change and scoping work has already started.
But it is less clear how many compromises that takes, and at what point it is easier to switch ..." (line 54); "If
pq-dc is chosen, the CL specs need to be finalized still" (line 64).

### 3.12 Relying on builders (the builders post)

`posts/pq-gasper-builders.md` (Yann, undated; the scripts are in `research/pq-gasper/builders/sim/`): "We keep a very
simple regular path for attestation aggregation, and accept that it may not get a slot's votes to EIP-7870 nodes
before the next block." Design: 16 attestation subnets (~1,500 per slot; "One costs roughly 10-35 Mbit/s of download
averaged over a slot (Anton's simulation, 1M validators). EIP-7870 nodes join none and only publish their own vote");
16 aggregation subnets (209 KiB proofs); 1 global aggregation topic (303 KiB). Problem: fork-choice safety ("the
proposer of slot N+1 could orphan block N by building on N-1. Its block carries a boost worth 40 % of one slot's
stake"). Proposal: "The proposers of the last k slots, say k = 8, may each publish one aggregate per slot, in a new
lightweight global topic, specifically for EIP-7870 nodes"; "spam is bounded at k aggregates per slot: 2.4 MiB for
k = 8, against the 13.1 MiB today's spec allows for the global topic"; "An honest block is never reorged if one proposer
among the last k is honest and can aggregate." Evidence offered: 93.1 % of blocks via MEV-Boost in the week to
18 November; one slot's votes pay the proposer 0.051 ETH, "95 % of winning bids are below that". Disclaimer: "This
write-up does not mean that I believe this is the right path forward." Status: idea; "has no counterpart in the spec"
(`design.md`). The PQ-CL #1 call (per Chapter 28's reading) agreed builder aggregation "could be an optional fallback
but must not be the primary path".

### 3.13 Other dc-networking material (context only)

- `poc/poc.md`: plan "Simulations via Shadow (up to ~4000 nodes, only FF stack)" -> "Prysm on Shadow" -> "Prysm on
  Kurtosis"; meeting with ethPandaOps: "1500ish" nodes, "a cap of 5k nodes", "15k$ per day".
- `benchmarking/devnet-0/description.md` (BLS, first DC devnet 2026-09-05): 120,000 validators, 1,000 nodes (800 home
  nodes with one validator on EIP-7870 links, 200 supernodes at 1 Gbit/s), 6 attestation subnets, 8-slot rounds,
  committee 2,500, 64 aggregators per committee, plus 512 AC votes; learning: "can we adapt EIP 7870 to include per
  validator?".
- `benchmarking/devnet-1/FINDINGS.md` (BLS, 2026-10-08): partial attestations (EIP-8334-style) reduce received
  gossipsub RPC traffic by 42.8 % and queued-to-send traffic by 44.0 % on matched nodes, "while the mean of node-level
  FFG validation-delay p99s rises from 146.7 ms to 1,177.7 ms"; "not an isolated causal estimate or a repeated
  experiment". All benchmarking so far carries BLS votes.
- `research/clients/silver/README.md` (Gattaca's Silver client at `0896b4dd`): wire-compatible with meshsub 1.2/1.3 but
  "drops gossipsub v1.1's mesh-takeover protections"; "'2 Gbit/s of gossip traffic' is most likely a two-host benchmark
  ceiling, not observed traffic. Silver's own figures for a mainnet supernode are about 0.1 Gbit/s on average and
  0.5 Gbit/s in bursts." Relevance: shows client-side gossipsub engineering, not PQ votes.

## 4. Decision records

Verdict vocabulary used by the dc-networking author for all avenues (avenues post): "This is a short list of possible
changes that I think *might* make PQ Gasper work (either on their own, or combined). > Note: I'm not saying any of
these are good (quite the opposite in fact, to me it seems that doing PQ-DC seems preferable), this is purely intended
to understand the trade-offs better." Builders post: "There are several avenues that could make PQ Gasper work, but I
believe most of them are either unrealistic or come with harsh consequences." Yann's slides of 2026-11-17 (personal,
unreviewed) sort the avenues into "Keep for PQ-DC" (new vote broadcast on Waggle; higher bandwidth floor; validator cap
"?"; solo stakers aggregate only "?") and "Revert for PQ-DC" (votes straight to aggregators "?"; builders aggregate;
fewer aggregators; slower finality; longer slots), "question marks are where I'm least sure which side they fall on".

### D1. Decoupled consensus only with post-quantum signatures

- *Decision*: drop BLS decoupled consensus; any DC work targets PQ-DC directly.
- *Options*: (a) ship BLS DC first, PQ later (dc-networking's plan until November: requirements "Phase 1 ships BLS");
  (b) PQ-DC only; (c) PQ-Gasper now, DC later.
- *Why*: ACDC #191 transcript (2026-11-12, ~01:09): Potuz: "it doesn't look like we have any future in which we ship DC
  first, and then we move PQ ... then we should already be specifying DC already in the PQ world". Ben Edgington: "with
  my, conflict of interests hat on, I will say that that was one major outcome of last week, is, I think, BLS,
  decoupled Consensus is dead. And we do need to jump straight to PQ decoupled Consensus, if we're gonna do it at all.
  So, yep, that seems to be a clear outcome." Forkcast `key_decisions.json` (machine-made) records it as "BLS decoupled
  Consensus is dead; DC work must proceed as PQ-DC only" (timestamp 01:09:31). dc-networking quotes the machine
  wording.
- *Consequences*: dc-networking moved BLS material to `bls/`, dropped the I*/J* split in `properties.md`, reopened
  "one aggregation layer" (leaf proofs need a recursion tier, Q21), added Q20-Q25; requirements still BLS-era ("PQ
  rework next").
- *Status*: decided on a call (no EIP or spec text records it); `pq-dc` branch consistent.

### D2. PQ-Gasper or PQ-DC for the first post-quantum fork

- *Decision being debated*: which consensus the first PQ fork carries.
- *Options*: PQ-Gasper (branch `pq`), PQ-DC (branch `pq-dc`), PQ-Gasper as a fallback "in the back pocket".
- *Why*: ACDC #191: Justin Traglia: "spend at least a few weeks working on PQ Gasper before seriously considering PQDC,
  because ... most things that we're gonna do for PQ, Gasper we will also have to do for PQDC"; Mikhail Kalinin: "these
  few weeks of working on PQ Gasper will actually not give us any, strong evidence of whether it's going to be feasible
  or not, and if we take this road, we will probably have to switch to PQDC, being quite deep into the process"; Ben
  Edgington: "keep PQ Gasper in the back pocket as a ... quick route to deployment ... whilst not committing to the
  compromises that it might entail, such as, for example, smaller, machines not being able to do aggregation". pq-dc
  commit (terence): "The aggregation load of PQ-Gasper looks infeasible within a slot." PQ-CL #2 (2026-11-18), Mikhail
  Kalinin: "with decoupled Consensus, we don't have to, you know, compromise bandwidth requirements or whatever. We have
  more freedom." dc-networking avenues post: "to me it seems that doing PQ-DC seems preferable". ACDC #192
  (2026-11-26), Jihoon: "The PQ Consensus, either it be PQGasper or PQDC, is still in the research phase. PQGasper
  raises difficult questions, such as increasing hardware and bandwidth requirements, whether to introduce an aggregate
  role ... On the other hand, PQDC makes it easier to adopt hash-based signature ... we are waiting for its initial
  spec." soispoke (ACDC #192) relays informal timelines: "leanVM production ready ... by maybe July 2027" and "PQCL, with
  aggregation, maybe PQDC, I don't know, by mid-2028".
- *Consequences*: the dc-networking study is the first quantitative input on PQ-Gasper's vote stage; its verdict
  (D3) argues against PQ-Gasper without compromises. PQ-DC carries 4× the per-slot volume (D4) but off the critical
  path.
- *Status*: open as of 2026-11-27 (no decision at ACDC #192; both branches unmerged).

### D3. Can gossipsub carry one PQ-Gasper attestation subnet on home connections?

- *Question*: Potuz's "We need POCs on the CL right now to see whether gossipsub is even viable".
- *Answer from the Shadow study*: "**Not at 1,600 signatures per subnet.**" (post, 2026-11-24). Every link class passes
  up to 300 signatures per subnet per slot; 50/25 passes 400; 1 Gbit passes up to 800 and misses 1,600 only in slot 2.
  Home nodes "fail once forwarding takes about half their uplink". Even with 0 access-line loss, a node needs about
  100/75-100 Mbit/s; with the modelled 0.05-0.25 % access loss no tested link passes.
- *Why it fails* (mechanisms 3.5): forwarding fills the home uplink; ACKs and IWANT/IDONTWANT wait behind data; senders'
  TCP times out (16-31× more timeouts into forwarding than into leaf home nodes); rust-libp2p drops forwards queued
  for more than 1 s (49-52 % of PQ sends at 1,600); slow start after idle; access-line loss repaired slowly.
- *Caveats stated by the authors*: one seed per load; 2,048 nodes only; one subnet per node; no aggregation;
  36 % 1 Gbit share assumed; rust-libp2p queue semantics for every client; simulated TCP without TLP/RACK ("pessimistic
  for lossy lines"); CoDel downlink queue; runs of 20 slots with slowly growing duplicate backlog ("longer runs could
  move the boundaries down"); a larger network "would likely do slightly worse".
- *Status*: simulated (dc-networking, 2026-11-17 to 11-24). Not reviewed by others yet; Potuz asked that simulations be
  "verified and audited".

### D4. Subnet count / signatures per subnet

- *Decision*: `ATTESTATION_SUBNET_COUNT_PQ = 16`, `MAX_COMMITTEES_PER_SLOT_PQ = 16` (spec, `1b246ff`, 2026-11-17).
- *Options*: 64 subnets (today's), 16, ~80 (dc-networking's requirement for ~300 per subnet), 1.
- *Why 16*: proofs per slot scale with committees (PQ-CL #1: "the number of proofs scales of the number of committees
  and not the subnets"; Chapter 28 quotes pm#2310: fewer aggregations "is a necessary tradeoff"). leanVM's benchmark is
  16 × 1,400.
- *dc-networking's argument*: "About 300 signatures per subnet per slot. At 25,000 per slot that is about 80 subnets,
  five times leanVM's 16, so five times as many aggregates to merge. If home nodes keep joining two backbone subnets as
  today, the budget per subnet nearly halves." `research/pq/README.md`: "More subnets move the cost from gossip to
  aggregation: 64 leaf proofs per slot instead of 16."
- *Consequences*: 16 subnets × 1,600 fails home nodes; 80 subnets needs 80 leaf proofs per slot (13 MiB at 64 already
  needs a recursion tier per research/pq) and 5× more merges.
- *Status*: 16 specified (`pq`, `pq-dc`); the 80-subnet alternative is an argument in a post.

### D5. Validator cap or deeper consolidation ("Attester Cap")

- *Option*: fewer signatures per slot via cap or consolidation. Avenues post: "lean harder on consolidation or
  validator capping to have fewer signatures. *Cost:* Could worsen decentralization." Gossipsub post: "With 16
  subnets, it means consolidating to about 150k validators." Without leanVM: "~500 signatures per block ... a
  validator cap of ~16k", or "> 10 hours time to finality" at 1M validators.
- *Measured*: the load sweep (3.4) is the evidence: 300 per subnet passes, 400 is marginal.
- *Status*: idea; slides put it in "Keep for PQ-DC ?". Chapter 28's "128K attester cap" strawmap note gives 250 per
  subnet at 16 subnets.

### D6. Home nodes outside the subnet meshes (two-tier; "solo stakers only subscribe for aggregator duty")

- *Option*: home nodes publish their own votes but do not forward; fast nodes carry subnets and aggregate. Avenues
  post item 2: "Drop the default two-subnet subscription ... *Cost:* changes in security assumptions, given solo
  stakers won't be in the backbone anymore."
- *Measured*: "With 80 % of nodes on 1 Gbit, the 1 Gbit nodes passed 1,600 (99.8 % in the worst slot). How many fast
  nodes mainnet has, and how many subnets each could carry, is untested." Diagnostic leaves (30 % non-forwarders, 512
  nodes) miss 2.0-2.2 % against 6.6-17.3 % for forwarding home nodes (a diagnostic, "not a protocol option").
  Superseded clean-network study: "Two-tier mesh: no-forward leaves (D = 1, 4 local fast peers), fast D_hi 16, fq 3 s,
  bundles of 16 ... pass, confirmed, 4 seeds" at 2,000 signatures on one topic (`superseded/gossip-2000-improvements.md`,
  no loss/churn/scoring, Shadow's original TCP). Anton's variant A takes the same choice (50/25 tier not subscribed) and
  delivers all aggregates by 11.05 s.
- *Consequences*: subnets then consist of fast nodes and aggregators; a thinner backbone is easier to eclipse
  (Chapter 21/28); the share and capacity of fast nodes on mainnet is unknown.
- *Status*: idea / simulated in parts.

### D7. Lower mesh degree on weak nodes (D = 4)

- *Option*: cut the home node's forwarding duty by lowering its mesh degree.
- *Evidence*: dc-networking 2026-09-22 call (machine summary): "Mesh size parameter was proposed for reduction to 4 for
  weak nodes. Security and stability implications of altering the mesh size were debated"; decision "left the proposal
  open pending further security review". One-subnet study lists "a lower mesh degree for home nodes" among levers that
  "should help" (not run at 1,600). Superseded consolidation study (clean network, Shadow's original TCP): H2 (two-tier
  mesh, each EIP-7870 host forwards only in its home subnet with D = 4/2/6) "passes at 400k and at 600k × 1.2 kB, but at
  600k × 3 kB (97.5 %) and 800k × 3 kB (91 %) the 1 Gbit hosts' 5,000-message send queues overflow"; H3 (H2 with
  20,000-message queues on 1 Gbit hosts) "every cell passes on every seed", EIP-7870 hosts uploading 0.5-1.1 Mbit/s
  (`superseded/gossip-consolidation.md`). These predate the realism layer and were superseded. Anton (all nodes D = 4):
  copies 8.7 -> 4.4, no latency cost, weaker above 70 % withholding attackers. Kamil (P2P #11): duplicates 4 -> 2.5, D = 3
  unreliable; concern raised in the PQ networking group that smaller meshes make network splits on the head easier.
  LeanGossip: low D with Dlazy ≤ 3 keeps delivery under churn (1.5 KiB messages).
- *Status*: idea, open pending security review.

### D8. Votes straight to aggregators (WB-PQ / "drop vote privacy")

- *Options*: (a) avenues post: "send attestations directly to ~128 aggregators ... with no gossip in between. *Cost:*
  aggregators learn which IP runs which validator, not permissionless, changes security assumptions"; (b) WB-PQ (the
  "original proposal"): K = 16 recipients per vote chosen by rendezvous hashing among stake-backed subscribers of a
  topic, tree aggregation with best + random pulls; (c) open_questions P4: "send attestation to k potential aggregators,
  with log(k) of them being actual aggregators" (future idea).
- *Measured*: WB-PQ at one-node-view scale (312 hosts, 2 × 391 votes of 3,272 B): κ 1.02 vs 4.2 for gossip; p99 0.42 s;
  0 votes missing vs 0.10-0.20 %; at 8-slot DC cadence 0 vs 16 % missing. Gasper variant: all 32,768 votes to all 128
  aggregators in 2.4-2.9 s (p50) if aggregators have 1 Gbit and no voter exceeds ~512 validators per 25 Mbit/s uplink.
- *Costs*: privacy ("reveal which node hosts which validator to K aggregators per vote, no worse than today's subnet
  fingerprinting ... but more targeted"); "Connections are the engineering risk"; proving "is the bottleneck" (~250
  8-core machines); aggregator registry and Sybil resistance.
- *Status*: proposed (design + simulation in the repo); requirements 2026-07-20 settled "No bespoke path
  (point-to-point-primary stays a future idea, see #11)"; slides: "Revert for PQ-DC ?".

### D9. Rely on builders to aggregate

- See 3.12. Avenues post: "*Cost:* vote inclusion and liveness depend on a few builders (vote censorship, incentives,
  not CROPS)." PQ-CL #4 (2026-11-24) discussed an opt-in aggregator role (Kevaundray Wedderburn: "are we okay with
  defining an aggregator role, and, potentially adding it to 7870?"; Potuz: "if we start making these changes, affecting
  issuance, and changing rewards and penalties and so forth, I feel like we are already in territory that we should be
  moving into DC if this is required"); outcome "We're gonna postpone the separate aggregator role".
- *Status*: idea.

### D10. Raise EIP-7870's floor and scale it per validator

- Avenues post item 3: "Raise the attester bandwidth floor, and make the recommendation grow with the number of
  validators a node runs ... *Cost:* a higher bar for solo stakers." Subnet-specs post quantifies the floor for one
  subnet: ~100 down / 75-100 up on a near loss-free line ("twice an attester's download and three to four times its
  upload"). Kamil (P2P #11): "whether we should reconsider 7870, in my opinion, we should"; Mikel Cortes and others
  asked to include EIP-7870 numbers in simulations. devnet-0 (BLS, Sept 2026) learning: "can we adapt EIP 7870 to
  include per validator?"
- *Caveat*: the subnet-specs result says loss on the access line matters more than speed: at 0.05-0.25 % loss no speed
  passes; only ≈0.01 % lines pass. A higher floor alone does not fix that.
- *Status*: idea; "Keep for PQ-DC" on the slides.

### D11. A new broadcast protocol (Waggle, SEACAST)

- Avenues post item 4: "**Fully new vote broadcast + new payload broadcast, e.g. on waggle** (first-class partial
  messages, EC broadcast, per-topic priority, etc.). *Cost:* a new p2p stack and a hard-fork switch-over, **not clear if
  enough on its own.**" Slides: "Keep for PQ-DC".
- Measured: nothing in dc-networking. Kamil: Waggle + chunking 1.7 duplicates vs ~7 for gossipsub (proofs, oral);
  turn-taking pushes not yet tried on Waggle ("I did not run tests with Waggle here"). Csaba (PQ-CL #3): "Waggle is
  giving a baseline ... you need the application layer protocol on top"; "gossip sub is definitely slower in these large
  messages ... But I didn't learn whether it's enough or not." The study's own mechanism list says what a new protocol
  must fix for votes: per-hop forwarding volume on the home uplink and control messages behind data.
- *Status*: Waggle libp2p/specs PR (see `sources/notes/waggle.md`); for PQ votes: idea.

### D12. Bundling (EIP-8334) and per-message costs

- The study bundles each publisher's own signatures into messages of up to 16 (not EIP-8334's partial-message wire
  format). Per-message control costs matter: "The traffic a node receives in 4-8 s besides PQ messages rises by
  2.8-3.7 kB per extra message per slot"; fewer, fuller bundles at 512 and 1,024 nodes reduced misses. Kamil: with
  2.4 kB signatures EIP-8334's shared-data saving "doesn't really save much". devnet-1 (BLS, 2026-10-08): partial
  attestations cut received gossipsub RPC traffic by 42.8 % but raised FFG validation-delay p99 from 146.7 ms to
  1,177.7 ms (`benchmarking/devnet-1/FINDINGS.md`, "not an isolated causal estimate").
- *Status*: EIP-8334 is a draft PR (ethereum/EIPs#11905); for PQ votes its benefit is per-message, not per-byte.

### D13. Delay vote inclusion to N-2

- Avenues post item 1: "Proposers of slot N include attestations from slot N-2, instead of N-1 ... The critical path
  is now getting attestations to all nodes by t = 3s of the following slot for fork choice ... *Cost:* manageable cost in
  spec changes, but also not a silver bullet".
- *Status*: **specified** in `pq` on 2026-11-18 (`ec4e216`, `MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`). It relaxes the
  aggregate-to-proposer deadline, not the vote-dissemination deadline studied here (fork choice still needs votes).

### D14. Fewer aggregators (16 -> 4)

- Avenues post item 10: "*Cost:* Worse security, worse fairness." `aggregator-selection.md`: draw-4 can be silenced by
  flooding "at most 4" known machines; halting finality needs "~21 machines flooded at any moment" with a full
  validator->IP map; "Fix that keeps the bandwidth win: 4 public primaries plus a permissionless fallback".
- *Status*: specified (`e26cc6f`, 2026-11-17: "exactly four aggregators rather than a random number that is sometimes
  zero").

### D15. Aggregate forwarding and aggregator timing in the `pq` spec

- *Sequence*: 2026-11-17 `2c5edd4`/`ee867e9`: in-slot best-balance rule, superset after the slot; 2026-11-18 `98814e4`:
  back to the superset rule only; 2026-11-19 `4595f0f`: staggered aggregators (0.6 s apart) and "An aggregator
  broadcasts only if no aggregate it has received includes all of its attesters ... Aggregates are large and costly to
  verify, so this avoids sending ones that would not be propagated anyway."
- *Why*: staggering "gives every aggregator the same time to build its proof and lets later aggregators include late
  attestations" (commit message). On PQ-CL #2 Mikhail Kalinin had objected that under the balance rule an aggregate with
  "more than a half bits set" outweighs all others "from that subnet" (PQ-CL #2 transcript ~L821-841).
- *Status*: specified (unmerged branch). Chapters 28/31 describe the superseded best-balance rule.

### D16. Longer slots, slower finality, fewer voters per slot

- Avenues post items 8-9: "Longer time to finality: Fewer voters per slot aka slower FFG cadence. *Cost:* Worse UX,
  also seems dangerous given insecurity of Gasper"; "Longer slots: Go from 12 seconds to say 24 seconds. *Cost:* Worse
  UX, costly on many levels". Potuz's exit condition makes either a trigger for moving to DC. Measured: nothing.
- *Status*: ideas; slides "Revert for PQ-DC".

### D17. Smaller signatures (~1.2 kB)

- Potuz's "2KB or 1.2KB signatures". Study: "800 signatures of 2.4 kB, the same bytes as 1,600 of Potuz's 1.2 kB
  option, fail both home classes (78 % and 91 % complete in the worst slot). The 1.2 kB option also sends more messages,
  so it would fail by slightly more." Anton's caching idea: "The top 1,200 B layer stays the same for 2^16 signatures of
  a validator, so peers can cache it and only 1,204 B per vote need to travel" (not simulated).
- *Status*: signature parameters "not final" (leanXMSS `main.tex`); no decision.

### D18. Transport and queueing fixes

- Levers that help at the margin: TCP without slow start after idle (400 passes by one node); "uplink queueing that does
  not hold ACKs and control messages behind data" (not run; Lighthouse's fork already has a separate control queue).
  None rescues 1,600. *Status*: lever in simulation.

## 5. Numbers worth quoting

| Number | Setup | Source |
|---|---|---|
| 23.3 % (50/15) and 53.3 % (50/25) of home nodes hold all 1,600 signatures at 8.0 s in the worst slot; 1 Gbit 98.9 % (slot 2) | 2,048 hosts, slots 2-14, seed 1, full realism | `results/pq-gasper-one-subnet.md` |
| Pass boundary: 300-400 signatures per subnet per slot (50/15), 400-600 (50/25), ~1,600 (1 Gbit) | same, load sweep 200-1,600 | same |
| Home failure starts when the subnet takes about half the uplink over 4-8 s (50/15: pass 46 %, fail 56 %; 50/25: pass 39 %, fail 50 %) | same | same |
| Upload handed to TCP at 1,600: 115 % (50/15), 85 % (50/25) of uplink over 4-8 s; busiest 171 % / 140 %; downloads 41 % / 50 % | same | same |
| PQ sends dropped after 1 s in a peer queue at 1,600: 49 % (50/15), 52 % (50/25), 39 % (1 Gbit) | same | same |
| PQ copies received per needed message at 1,600: 4.2 / 4.6 / 4.4; IWANTs per node per slot 1,140 / 1,035 / 99 | same | same |
| 16-31× more TCP timeouts on paths into forwarding home nodes than into leaves (12.9 vs 0.41 per 1,000 packets for 50/15) | 512 hosts × 8 slots, 30 % leaves | same |
| 80 % of hosts on 1 Gbit: home worst slot unchanged (23.2 %, 52.9 %); per-signature misses -40 % | 1,600 | same |
| Smallest passing home link: 100/100 (99.2 % and 99.4 %, two seeds); 1,000/75 passes; 1,000/50 96.2 %; 50/100 77.8 % | loss-free access lines, 2,048 nodes | `posts/pq-gasper-subnet-specs.md` |
| Usual access loss (0.05/0.1/0.25 %): no link passes; 1,000/200 77.9 %, 1,000/100 78.8 %; loss off -> 99.7 % | same | same |
| Home node at 100/100: 33 Mbit/s up over 4 s, 71 (p90 110) in the first second; 41 Mbit/s down; ~21 MB downloaded; 5.5 copies per message | same | same |
| CPU: 0.4 ms per verification modelled; 2 ms still passes; slow CPUs bind at ~9 ms (extrapolated) | same | same |
| Memory of simulated gossip node ~90 MiB at 100/100 vs ~61 MiB at 200 signatures | same | same |
| 3.84 MB and 302 messages per slot per subnet (1,600 × 2,404 B, bundles of 16); 211 messages at 1,024 nodes | study load | both studies |
| WB-PQ direct: κ 1.02 vs 4.2 (gossip, 2 subnets) / 5.9 (one subnet) / 6.7 (links keep up); p99 0.42 s vs 2.3-2.6 s; 0 vs 0.10-0.20 % missing; 16 % missing for gossip at 8-slot cadence | 312 hosts, 2 × 391 (or 1,560) votes of 3,272 B, EIP-7870 mix, 3 seeds × 5 slots, rust-libp2p 0.56 | `results/sim.md`, `DESIGN.md` |
| Network-wide vote bytes per slot: 1.2 GiB direct vs 160 GiB gossip (128×) | model, 800k, 32-slot, 3 KiB votes | `results/model.md` |
| leanVM (be190e90a, read 2026-11-27): 1,400-signature aggregation 204 KiB, 0.695-1.267 s (all threads, 4 machines; 0.955 s on 8-core Ryzen 7 PRO 8700GE); recursion 16 -> 1 280 KiB, 0.648-1.273 s | leanvm.org benchmarks.json | `raw/dc-networking/leanvm-benchmarks-be190e90a-2026-11-27.json` |
| leanVM at 035eff47a (cited by dc-networking): 209 KiB, 0.36-1.45 s; 303 KiB, 0.38-1.52 s; earlier 248/358 KiB | read 2026-11-17 | `research/pq/README.md` |
| leanXMSS verify p50 32 µs (M3 Max), 31 µs (M3 Ultra); sign p50 4.5 / 2.1 ms; leaf 2,000 sigs 245.8 KiB in 1.86 / 1.03 s; merge 16 × 2,000 264.3 KiB in 1.77 / 0.93 s | leanVM e723a8c, 2026-11-10 | Anton `pq-gasper.md` |
| Anton variant A: all 16 aggregates at every node by 11.05 s; votes at pools by 4.38 s; D=4 halves vote traffic (copies 8.7 -> 4.4) | 1,000 nodes, 1M validators, home tier not subscribed, one slot | Anton |
| Kamil: duplicates 4 -> 2.5 with D 8 -> 4; turn-taking 2.6 -> 1.6; Waggle + chunking 1.7 vs ~7 (gossipsub) | ~3,700-4,000 hosts, 32K votes per slot, half supernodes, 100/50 regular nodes (oral) | P2P #11, PQ-CL #4 transcripts |
| PQ devnet-0: peak uplink/downlink "around 40 megabits"; attestations "up to 9 seconds at first" | small devnet, oral | PQ-CL #4 |
| PQ-DC signature volume: 89,600 / 125,000 per slot (8-slot rounds at 716,800 / 1M), 179,200 / 250,000 (4-slot) | arithmetic | `research/pq/README.md` |
| AC/head votes: 512 × 2,404 B ≈ 1.2 MB per slot (dc-networking); spec committee 1,024 -> 2.5 MB with 2,453 B messages (Chapter 31) | arithmetic | research/pq; `pq-dc` spec |
| LeanGossip GS(8,1): p99 0.7 / 3.2 / 4.8 / 7.8 s at 0-30 % churn; Floodsub 0.3-0.4 s at 93.5-100 % delivery | 1,000 peers, 1.5 KiB messages | DEBS '26 Table 9 |
| EIP-7870: full node 50/15, attester 50/25 (min tested 15 up), local block builder 100/50 Mbit/s | Living EIP | `raw/dc-networking/eip-7870.md` |

## 6. Open questions and live debates

- **Is the Shadow result right?** Authors list the risks themselves (lossy lines may do better than the model, CoDel
  queue, 100/100 at the bar, 36 % 1 Gbit share, one seed). Potuz wants simulations "verified and audited". No
  independent reproduction exists; the node crawl is unpublished (a file with only the `validator_count` column in the
  same order reproduces configs; sha256 given in `p2psims/README.md`).
- **Simulations or devnets?** PQ-CL #2/#4: Kevaundray Wedderburn asked for "agreement on how we solve networking
  questions"; Justin Traglia: "I don't see how we can do this without devnet testnets"; Csaba: "we should do the
  simulations, we should do the ... devnets"; proposal (PQ-CL #4) to calibrate simulations against 100/200/300-node
  devnets and extrapolate.
- **Which protocol, PQ-Gasper or PQ-DC** (D2), and whether PQ-Gasper would need compromises that "blow up our
  codebases" (Potuz's exit condition).
- **How many fast nodes does mainnet have and how many subnets can each carry** (two-tier avenue untested).
- **Does a lower D on weak nodes open eclipse/split attacks** (pending security review; Mikel Cortes' "happy path"
  warning).
- **EIP-7870 revision**: should the floor rise (Kamil), and can it fix access-line loss (subnet-specs says loss, not
  speed, decides)?
- **Aggregator role / builders** (PQ-CL #4 postponed; builders post; EIP-8292 super-aggregators).
- **Timing mismatch**: the study gives votes 4.0-4.5 s -> 8.0 s; the spec now gives the first aggregator 3 s -> 4.8 s.
  No study covers the spec's schedule.
- **dc-networking Q20-Q25** (`open_questions.md`): Q20 per-node gossip load at PQ-DC volume ("Recalibrate on runs with
  PQ-sized votes"); Q21 aggregation tree (leaf + recursion "0.75-3 s on today's benchmark machines"; reopens one-layer
  decision); Q22 PQ-DC vs PQ Gasper volume ("8-slot rounds carry 4× Gasper. Levers: round length, consolidation, subnet
  count, aggregator-only subnets and the other avenues"); Q23 XMSS key-index budget; Q24 duties without BLS; Q25
  on-chain objects and slashing evidence under PQ. Older open items still relevant: Q5 performance of decoupled FG
  rounds, Q9 back-off, Q11 "point-to-point primary", Q13 privacy, Q15 griefing.
- **PQ-DC aggregation topics** are TODOs in the `pq-dc` spec (`head_vote_aggregate`, `attestation_aggregate`).

## 7. Terms

- **dc-networking** - EF repository tracking networking for decoupled consensus with PQ signatures.
- **PQ-DC** - decoupled consensus (EIP-8453) with hash-based signatures; spec branch `pq-dc`.
- **PQ Gasper / PQ-Gasper** - Gasper with leanXMSS signatures and STARK aggregation; spec branch `pq`.
- **AC / FG** - available chain (head votes of a small committee) / finality gadget (votes of all validators once per
  round) in decoupled consensus.
- **Round, subround, unit** - one full FG voting pass of the validator set (8 slots); one cohort's window; in Q17 a
  4 s vote + 4 s aggregation unit, three per slot.
- **leanXMSS** - the hash-based signature of the beacon-chain drafts: 2,404 B (4 B leaf index + two 1,200 B layers),
  32 B public key, stateful.
- **leanSig** - the earlier/generation-1 hash-based signature family (WB-PQ used a 3,104 B variant).
- **Shadow** - discrete-event network simulator that runs real binaries; v3.3.0 here, patched.
- **wbsim** - the study's rust-libp2p test node (TCP + noise + yamux, gossipsub 0.49.5).
- **Link class** - 50/15 (EIP-7870 full node, no validators), 50/25 (attester), 1 Gbit (data-centre).
- **Pass rule** - at least 99 % of a class holds every signature at 8.0 s in every slot from slot 2, with no build-up of
  late first deliveries.
- **Uplink handed to TCP** - bytes a node writes to its sockets as a share of its uplink; > 100 % means buffers fill.
- **Forward expiry** - rust-libp2p 0.49's drop of queued forwards after 1 s (publishes after 5 s).
- **Slow start after idle** - Linux resets a connection's congestion window to the initial window after an RTO of
  idleness (`net.ipv4.tcp_slow_start_after_idle`).
- **CoDel** - active queue management that drops packets when queueing delay stays above a target (10 ms here) for an
  interval (100 ms).
- **TLP / RACK** - Linux TCP tail loss probe and recent-ACK loss detection; missing in the simulated TCP.
- **Leaf (diagnostic)** - a node that receives but never forwards.
- **Two-tier mesh** - fast nodes form the forwarding mesh; home nodes attach as leaves.
- **WB-PQ** - "Wonderboom-style" direct delivery of votes to K = 16 rendezvous-hashed subscribed recipients plus tree
  aggregation with best + random pulls.
- **Rendezvous hashing** - choose recipients by the highest H(key, candidate) so every party computes the same set.
- **κ (kappa)** - bytes received per needed vote byte.
- **draw-4 / lottery-k** - exactly 4 public RANDAO-drawn aggregators vs a private VRF lottery targeting k.
- **Staggered aggregators** - the `pq` spec rule giving the four aggregators cutoffs 0.6 s apart (4.8-6.6 s) and
  broadcasts 7.2-9.0 s.
- **Superset rule** - gossip ignores an aggregate whose bits are a (non-strict) subset of one already seen.
- **EIP-7870** - Living informational EIP with hardware and bandwidth recommendations.
- **Waggle** - libp2p pub-sub framework proposal for incrementally reconstructed objects (see `notes/waggle.md`).
- **SEACAST** - Csaba Kiraly's large-object broadcast protocol on top of Waggle/gossipsub bindings.
- **PQ devnet-0** - the first devnet of the beacon-chain `pq` branch (November 2026).

## 8. Sources

**Specs and EIPs**
- consensus-specs `pq` branch, `specs/_features/pq/` at `b73c695` (2026-11-26) and `ee867e9` (2026-11-17), clone
  `sources/_clones/cs-pq`; copies `sources/raw/dc-networking/specs/pq-*@b73c695.md`. Subnets, aggregation committees,
  staggered aggregation, gossip validation.
- consensus-specs `pq-dc` branch at `bde2349` (2026-11-17, unchanged), clone `sources/_clones/cs-pq-dc`; copy
  `specs/pq-dc-p2p-interface@bde2349.md`. Head votes, rounds, TODO aggregation topics.
- EIP-7870 (Living), `sources/raw/dc-networking/eip-7870.md`. Bandwidth classes.
- EIP-8081 Hegotá meta (master, read 2026-11-27): EIP-8198 still under "Considered"; EIP-8334 not listed.

**Repositories**
- github.com/ethereum/dc-networking @ `5254f1af` (2026-11-25), Yann Vonlanthen et al. The study, posts, requirements,
  open questions, meetings. Raw copies `sources/raw/dc-networking/*.md`.
- github.com/Nashatyrev/jvm-libp2p branch `pq-gasper` @ `e7b69b84` (2026-11-17), Anton Nashatyrev: `pq-gasper.md`,
  `pq-gasper-mesh-degree.md` (copies `anton-*.md`). Measurements and a 1,000-node simulation with home nodes off subnets.
- github.com/barnabemonnot/pq-aggregation-model @ `2efd04133` (2026-10-29), Barnabé Monnot. Analytical model; defaults
  in `monnot-v2-app.js`.
- leanVM benchmarks, leanvm.org (`benchmarks.json` commit `be190e90a`, read 2026-11-27).

**Forum posts**
- Potuz, "My Thoughts on the PQ Roadmap", potuz.net/posts/pq (2026-11-09); local `sources/raw/consensus-evolution/potuz_pq.md`.
- Ethlabs, "pqai27", ethereum-magicians.org/t/30351; local `em_30351_pqai27.md`.
- Csaba Kiraly, SEACAST ethresear.ch/t/26167 and Shadow cross-check t/26070 (local `sources/raw/ethp2p/external/`), for
  V9.
- devp2p issue #294 "Post-quantum ENR/discv5" (Felix Lange, 2026-11-20); libp2p/specs PR #727 (Noise hybrid), PR #710
  (RFC-0004 ML-DSA keys); rust-libp2p PR #6568 (merged 2026-07-31); go.dev/doc/go1.24. For V10.

**Papers**
- A. Kumar, P. Manolios, "Lean Gossip: Big Gains From Small Talk", DEBS '26, doi 10.1145/3809481.3812610; PDF
  ankitku.github.io/stuff/leangossip-debs2026.pdf; excerpts `leangossip-debs2026-excerpts.txt`.
- Wonderboom, arXiv:2602.06655 (cited by WB-PQ; not read here).

**Call notes and transcripts** (forkcast `public/artifacts/`, clone refreshed to `cc2c0c8`, 2026-11-27; excerpts in
`sources/raw/dc-networking/calls/`)
- ACDC #191 (2026-11-12) and #192 (2026-11-26) transcripts and key_decisions.
- P2P networking call #11 (2026-11-18), Kamil Salakhiev's XMSS broadcast simulations; ethereum-magicians.org/t/30433 is
  its agenda thread (not fetched; transcript used).
- PQ-CL breakout #1-#4 (2026-11-17, 18, 20, 24) transcripts.
- dc-networking `meetings/*.md` (Google Meet machine summaries; 2026-07-28 to 2026-10-27).

**Personal/unreviewed**
- `personal/yann/2026-11-17-pq-overview.html` (slides; text in `personal-yann-2026-11-17-pq-overview.txt`).

## 9. Not verified

- dc-networking's summary of ACDC #191 side positions comes from the Zoom **chat**, not the spoken transcript
  (`acdc/2026-11-12_191/chat.txt`): Ansgar Dietrichs, 00:53:26, as a question: "on the CL side, what are concrete
  implications of 2 vs 3? ... PQDC in 3, choice of PQDC vs PQ Gasper in 2" (confirmed, but a question, not a position);
  "francesco & pari", 01:09:04: "Imo the main thing that needs hard evidence on PQ CL is the signature aggregation"
  (confirmed); Csaba, 01:05:28: "Check SEACAST in the meantime" (confirmed); jtraglia, 00:57:59: "I would prefer to do
  PQ-DC before increasing the slot time." "Kamil Salakhiev's simulations keep 12-second slots" was not found in
  transcript or chat.
- LeanGossip: dc-networking's "single +10%-churn steps range ~1.1-8.7×" bandwidth figure was not found in the extracted
  text; its phrase "pure eager-push stays flat at 0.3-0.4 s" describes Floodsub (D = 60, no gossip), whose delivery
  falls to 93.5 % at 30 % churn.
- Builders post: "One costs roughly 10-35 Mbit/s of download averaged over a slot (Anton's simulation, 1M validators)"
  could not be reproduced from Anton's published tables (pools: 441-863 MB per slot for 16 subnets = 18-36 Mbit/s per
  subnet; mid home 57-98 MB for one subnet = 38-65 Mbit/s).
- The study's post says "98 % of signatures come from 1 Gbit nodes"; the study says 97.6 %.
- Calibration loss values for access lines are "estimates within the FCC's 'a few tenths of a percent is common'", not
  measurements; the 0.4 ms verification time was "not re-checked" (Anton measured 32 µs for leanXMSS).
- Kamil's oral simulation numbers (P2P #11, PQ-CL #3/#4) have no public write-up found.
- PQ devnet-0's size and exact launch date were not found in the excerpts read.
- Chapter 28 says EIP-8334 was "moved to 'considered for inclusion' for Hegotá on 29 October 2026"; the EIP-8081 meta
  EIP at master (2026-11-27) does not list EIP-8334 (it is still an open PR, #11905). Also EIP-8198 is still listed as
  Considered in EIP-8081 although ACDC #191 declined it (meta EIP not yet updated).
- `posts/pq-gasper-on-gossipsub.md` calls the node "rust-libp2p 0.49.5"; 0.49.5 is the `libp2p-gossipsub` crate
  version (the WB-PQ runs report "rust-libp2p 0.56").
- Correction 2026-11-27 (review of Chapter 36): section 3.11 says Anton's transport is "UDP/QUIC"; his notes only show
  "UDP in per slot" in the traffic tables and never name QUIC (`anton-pq-gasper*.md`).
- Correction 2026-11-27 (review of Chapter 36): the row "PQ sends dropped after 1 s in a peer queue" counts the sends
  that nodes *of that class* dropped ("PQ sends this class dropped", "Even 1 Gbit nodes drop 39 % of their PQ sends"),
  not sends addressed to that class.
- Confirmation 2026-11-27: the PQ-CL #4 outcome "We're gonna postpone the separate aggregator role" (D9) is not in the
  excerpt file but is in the full forkcast transcript, `pqcl/2026-11-24_004/transcript_corrected.vtt`, cue 477
  (01:03:17, Kevaundray Wedderburn's closing summary), followed by "Until we potentially actually need it."
- Correction 2026-11-27: the study's 1,600-signature load is 1,600 drawn signers per slot (3,846,400 B), not 1,562.5;
  the 302 messages carry on average 5.3 signatures each, so most messages are not full bundles of 16.

## 10. Verification of outside claims

Claims from `sources/_work/peer_claims.md` (received 2026-11-27). Paths are relative to `sources/_clones/dc-networking/`
at `5254f1af` unless stated.

| Claim | Verdict | What the source says | Source |
|---|---|---|---|
| V1 dc-networking is a cross-team tracker for DC networking with PQ signatures, with Shadow simulations of PQ Gasper on gossipsub | CONFIRMED | "Cross-team tracker for the networking side of decoupled consensus with post-quantum signatures (PQ-DC)"; `research/pq-gasper/gossipsub/`: "Shadow simulations of one PQ Gasper subnet" | `README.md` L3-6 and Layout table |
| V2a leanXMSS 2,404 B (4 B index + two 1,200 B layers), 32 B key | CONFIRMED | "leanXMSS signature: 2,404 bytes (4 + 1,200 + 1,200); public key 32 bytes. 'Not the definitive parameter set.'"; spec `XMSS_SIGNATURE_SIZE = Uint64(2404)`; Anton: "2,404 B (4 + two 1,200 B layers)", key 32 B | `research/pq-gasper/gossipsub/sources.md` (leanVM); `cs-pq` `beacon-chain.md` L401 @b73c695; Anton `pq-gasper.md` |
| V2b 1,400 signatures -> ~204-209 KiB proof in 0.36-1.45 s | PARTLY | 209 KiB, "0.36 s on a 32-core EPYC 9355P to 1.45 s on an 8-core Ryzen 7 PRO 8700GE" at leanVM `035eff47a` (read 2026-11-17). Current site (`be190e90a`, read 2026-11-27): `"aggregation": 204` KiB, full-thread times 0.695-1.267 s on four machines (EPYC no longer listed; Ryzen 7 PRO 8700GE 0.955 s). The range mixes two commits; times 0.36-1.45 s belong to the 209 KiB commit only | `research/pq/README.md` "Sources"; `sources/raw/dc-networking/leanvm-benchmarks-be190e90a-2026-11-27.json` |
| V2c recursion 16 -> 1 gives ~260-303 KiB | PARTLY | 303 KiB at `035eff47a`; 280 KiB at `be190e90a` (`"recursion": 280`); earlier snapshot 358 KiB. No leanVM table gives 260; the closest is Anton's merge 16 × 2,000 = 264.3 KiB (leanVM `e723a8c`, different workload) | same; Anton `pq-gasper.md` "Merges" |
| V3 PQ Gasper 22,400 / 31,250 per slot at 716,800 / 1M | CONFIRMED | Table rows: 716,800 -> 22,400; 1,000,000 -> 31,250 (V/32) | `research/pq/README.md` "Arithmetic" |
| V3 PQ-DC 8-slot 89,600 / 125,000 | CONFIRMED | 716,800 -> 89,600; 1,000,000 -> 125,000 (V/8) | same |
| V3 PQ-DC 4-slot 179,200 / 250,000 | CONFIRMED | 716,800 -> 179,200; 1,000,000 -> 250,000 (V/4) | same |
| V4 800k validators -> ~1,600 signatures per subnet, 16 subnets | CONFIRMED | "800k validators ÷ 32 slots ÷ 16 subnets ≈ 1,600" (exactly 1,562.5) | `posts/pq-gasper-subnet-specs.md` "The subnet" |
| V4 3.84 MB per subnet per slot | CONFIRMED | "302 messages and 3.84 MB per slot" (1,600 × 2,404 B; signature bytes only, no `SingleAttestation` fields) | `results/pq-gasper-one-subnet.md` Setup |
| V4 ~302 bundled messages | CONFIRMED (for 2,048 nodes) | 302 at 2,048 hosts with `--batch 16`; "about 211 messages instead of 302" on 1,024 nodes | same; subnet-specs post "On 1,024 nodes" |
| V4 published 4.0-4.5 s | CONFIRMED as the study's model; differs from the spec | "at 4 s + U[0, 0.5 s)". The `pq` spec has attestations due at 3 s and the first aggregator's cutoff at 4.8 s | study Setup; `cs-pq` `validator.md` "Construct aggregate" @b73c695 |
| V4 every subnet node must hold all by 8.0 s | CONFIRMED (study's pass rule) | "Every node must hold all 1,600 at 8.0 s, when aggregation starts"; pass = ≥ 99 % of each class in every slot from slot 2 | post "Setup"/"Deadline" |
| V4 overall | PARTLY | all numbers are the study's; "PQ Gasper puts ... published 4.0-4.5 s" is the study's pre-Gloas timing, not the spec's | - |
| V5 2,048 real nodes, rust-libp2p 0.49.5 | CONFIRMED with nuance | "2,048 hosts"; "rust-libp2p 0.49.5 with IDONTWANT" (the version is the `libp2p-gossipsub` crate: "wbsim, a rust-libp2p node (TCP, noise, yamux) on gossipsub 0.49.5") | post Setup and "How the simulations were run" |
| V5 mainnet client mix | CONFIRMED | "Lighthouse (53 %, 200 peers, D = 5), Prysm (21 %, 70 peers), and Nimbus, Teku, Lodestar and others (D = 8)" | post Setup |
| V5 EIP-7870 home links | CONFIRMED (home nodes only) | 976 at 50/25, 330 at 50/15; 742 (36 %) on 1 Gbit | post Setup |
| V5 lossy access lines | CONFIRMED | fiber/cable/DSL 0.05 / 0.1 / 0.25 % per direction | subnet-specs post "Lines" |
| V5 CUBIC without RACK/TLP | CONFIRMED | "Linux v6.12 CUBIC with HyStart"; "SACK and a 200 ms minimum RTO but no tail loss probe or RACK" | `results/pq-gasper-subnet-specs.md` Result |
| V5 CoDel downlinks | CONFIRMED | "CoDel (RFC 8289) with a 10 ms target ..., a 100 ms interval and no packet limit" | same, 50/100 section |
| V5 23 % / 53 % complete in worst slot at 1,600 | CONFIRMED | 23.3 % (50/15), 53.3 % (50/25) | `results/pq-gasper-one-subnet.md` Verdict |
| V5 gossipsub passes only up to ~300-400 per subnet | CONFIRMED | every class passes at 300; 50/25 passes 400, 50/15 fails 400 (98.5 %); "between 300 and 400 ... for 50/15 nodes, between 400 and 600 for 50/25" | same |
| V6 home uplinks at 85-115 % over 4-8 s | CONFIRMED | "115 % (50/15)", "85 % (50/25)" handed to TCP over 4-8 s at 1,600 | same, 1,600 table |
| V6 ACKs, IWANTs and IDONTWANTs queue behind forwards | CONFIRMED (IDONTWANT inferred) | "the forwarding node's ACKs wait behind its own forwards (measured as the RTT above), and so do its IWANTs and IDONTWANTs, which share the gossipsub send queue with forwards in rust-libp2p 0.49 (not measured separately)" | same, "What holds back delivery" |
| V6 forwards waiting > 1 s dropped, 39-52 % of sends | CONFIRMED | "PQ sends this class dropped after 1 s in a peer queue: 49 % / 52 % / 39 %" (50/15, 50/25, 1 Gbit, at 1,600) | same |
| V6 losses on access lines turn into TCP timeouts | PARTLY | The study attributes the 16-31× timeouts mainly to the receiver's own saturated uplink (forwarding vs leaf on the same link); access loss decides which nodes miss near the boundary and, in the follow-up, fails nodes at any speed because the simulated TCP "repairs losses more slowly than Linux". It does not state "losses turn into timeouts" | same; subnet-specs |
| V6 slow start after idle restarts each burst at 10 segments | PARTLY | "stock Linux drops a connection's congestion window back to its initial size after it has been idle for longer than one retransmission timeout, so each slot's burst starts in slow start". The initial window of 10 (IW10) is stated for Shadow's TCP in the run registry; the report does not say "10 segments" | one-subnet study; `p2psims/analysis/results-notes.md` L478 |
| V6 peer scoring prunes honest peers of congested nodes | CONFIRMED | "Under PQ load, a node's own congested uplink drops forwards and blames the peer. Honest peers go negative, and the heartbeat prunes them from the mesh"; 22-26 % of connections to 50/15 nodes negative from slot 6 | `results/realism-calibration.md`; one-subnet study "Scoring" |
| V6 even loss-free, ~100/100 Mbit/s for one subnet | CONFIRMED | "about 100 Mbit/s of download and 75 to 100 of upload, on a line that loses almost no packets" | subnet-specs post |
| V6 2-4× the EIP-7870 budgets | PARTLY | Post: "twice an attester's download and three to four times its upload" (attester 50/25). Against the 50/15 full node the upload ratio is 5-6.7×; against 100/50 builder it is 1× down, 1.5-2× up | subnet-specs post; EIP-7870 |
| V6 EIP-7870: 50/15 full node, 50/25 attester, 100/50 builder | CONFIRMED | Full Node 50 Mbps / 15 Mbps; Attester 50/25; Local Block Builder 100/50 | `eip-7870.md` table |
| V6 overall | PARTLY | mechanisms confirmed except the loss->timeout wording and the 2-4× generalisation | - |
| V7 PQ-DC is 4× per slot | CONFIRMED | "An 8-slot round carries **4×** what Gasper's 32-slot epoch carries" | `research/pq/README.md` |
| V7 512-member committee, ~1.2 MB AC votes per slot to everyone | PARTLY | dc-networking: "512 × 2,404 B ≈ 1.2 MB per slot, sent 512-to-all". The `pq-dc` spec sets `HEAD_VOTE_COMMITTEE_SIZE = 1,024` (2.5 MB with 2,453 B `HeadVoteMessage`, Chapter 31); EIP-8453 text "approximately 512" | research/pq README point 4; `cs-pq-dc` `beacon-chain.md` L702 |
| V7 leaf proofs need a recursion tier before a global topic | CONFIRMED | "A recursion tier has to sit between the subnets and the global topic (64 -> 4 -> 1)" | research/pq README point 2 |
| V8 ~300 per subnet: 80 subnets or ~150k validator cap | CONFIRMED | "About 300 signatures per subnet per slot. At 25,000 per slot that is about 80 subnets ... With 16 subnets, it means consolidating to about 150k validators." | gossipsub post "What PQ Gasper on gossipsub would need" |
| V8 home nodes outside subnet meshes (two-tier) | CONFIRMED | "Or home nodes outside the subnet meshes ... With 80 % of nodes on 1 Gbit, the 1 Gbit nodes passed 1,600 (99.8 %)"; "two-tier mesh" is the term of the superseded studies | same; `superseded/gossip-2000-improvements.md` |
| V8 D = 4 on weak nodes | PARTLY | Not an avenue in the posts; proposed on the 2026-09-22 call (machine summary, "left the proposal open pending further security review"); listed as a lever "that should help" but not run in the current study; tested in superseded clean-network runs (H2) and by Anton (all nodes) | `meetings/2026-09-22.md`; one-subnet study; Anton |
| V8 votes straight to aggregators, WB-PQ K = 16 rendezvous-hashed, κ = 1.02, 100 % delivery, reveals validator->IP | PARTLY | WB-PQ facts confirmed ("K = 16 recipients ... by rendezvous hashing"; κ "1.02"; "0 (480 of 480 recipient·slots complete)"; "direct sends reveal which node hosts which validator to K aggregators per vote"), but measured with 3,272 B votes at 2 × 391 per subnet on 312 hosts, not at 1,600 per subnet; the posted avenue is a different variant: "send attestations directly to ~128 aggregators" | `DESIGN.md`; `results/sim.md`; avenues post item 5 |
| V8 builders aggregate; longer slots / slower finality | CONFIRMED | avenues items 6, 8, 9; builders post | `posts/pq-gasper-avenues.md` |
| V8 new vote broadcast on Waggle | CONFIRMED | item 4 "Fully new vote broadcast + new payload broadcast, e.g. on waggle" | same |
| V8 "No single setting rescues 1,600" | CONFIRMED (wording), context differs | It is the heading of the levers section (1 Gbit share, smaller signatures, cleaner network, BLS alongside), not a summary of the avenues | gossipsub post L25 |
| V8 Waggle "keep for PQ-DC" but "not clear if enough on its own" | CONFIRMED | "Keep for PQ-DC: New vote broadcast (waggle)" in Yann's personal, unreviewed slides of 2026-11-17; "**not clear if enough on its own.**" in the avenues post | `personal/yann/2026-11-17-pq-overview.html`; avenues post item 4 |
| V8 overall | PARTLY | - | - |
| V9 whole-message gossipsub: 4.5 s for 99 % of 500 home nodes, 1 MiB | CONFIRMED (SEACAST post, not dc-networking) | "on the all-home network, 99 % of the nodes hold the payload after 0.64 s with SEACAST and 4.5 s with gossipsub, and each node receives 1.3 MiB against 4.2 MiB" (500 nodes, 16 connections, 50/100) | `sources/raw/ethp2p/external/er_26167_seacast.md` L80 |
| V9 3.5 s under Shadow | PARTLY (corrected 2026-11-27: `seacast-informed-diffusion.md`, claim V9, found 3.4735 s in the SEACAST data file `u1/gossipsub_shadow_500.csv` for 500 nodes, 16 connections, 1 MiB; the 3.2 s quoted here is a different run, from post 26070) | The Shadow cross-check gives "4.9 s and 3.2 s medians at 500 nodes and 1 MiB with a home builder" (harness and Shadow); no 3.5 s found | `sources/raw/ethp2p/external/er_26070_eip8411-shadow.md` L53 |
| V9 ~4 copies each | CONFIRMED | 4.2 MiB received per 1 MiB payload (16 connections); "1.7 copies of it instead of 4.4" at ~70 connections in the earlier post | er_26167 L49, L80 |
| V9 overall | PARTLY | - | - |
| V10 TLS 1.3/QUIC hybrid X25519MLKEM768, Go ≥ 1.24 default | CONFIRMED | Go 1.24: "The new post-quantum X25519MLKEM768 key exchange mechanism is now supported and is enabled by default when Config.CurvePreferences is nil" | go.dev/doc/go1.24 |
| V10 rust-libp2p TLS prefers it since #6568 | CONFIRMED | PR "feat: use AWS-LC crypto provider and support PQ key-exchange", merged 2026-07-31: "`prefer-post-quantum` for rustls was enabled, to put X25519MLKEM768 in the first place" | github.com/libp2p/rust-libp2p/pull/6568 |
| V10 Noise hybrid `/noise-mlkem768-hfs/0.1.0` (libp2p/specs#727) | CONFIRMED (open draft) | PR #727 "noise: hybrid post-quantum handshake (X25519 + ML-KEM-768)", open, created 2026-07-06; diff defines `/noise-mlkem768-hfs/0.1.0` | github.com/libp2p/specs/pull/727 |
| V10 libp2p RFC-0004 adds ML-DSA key types | CONFIRMED as a proposal | PR #710 "RFC-0004: ML-DSA Key Support for libp2p Peer Identities", open since 2026-04-11 ("RFC to kick of some discussion") | github.com/libp2p/specs/pull/710 |
| V10 devp2p#294 (Felix Lange): ENR with 32-byte PQ key hash, discv5 over QUIC datagrams with ML-KEM-768 TLS | CONFIRMED (it is an issue, not a PR) | Issue "Post-quantum ENR/discv5" by fjl, 2026-11-20: "replacing the public key contained in the record by the hash of a PQ public key"; example record "[ <32-byte public-key hash>, ..."; "replace the discv5 transport layer with QUIC datagrams and a TLS handshake using ML-KEM-768" | github.com/ethereum/devp2p/issues/294 |
| C4 "download is the bottleneck" is wrong; uplink forwarding load and duplicates; one copy of a 1,600-signature subnet ≈ 7.7 Mbit/s over 4 s | CONFIRMED with caveat | "The cause is the home node's own uplink, not its downlink ... its download averages 41-50 %". 3.84 MB × 8 / 4 s = 7.68 Mbit/s. Caveat: the follow-up shows a 50 Mbit/s downlink also fails (77.8 % at 50/100) because the simulated CoDel queue drops burst packets, and 100 down is needed; "duplicates" is the analyst's word (the study speaks of forwarding to mesh peers; 4.2-5.5 copies per needed message) | one-subnet study Verdict; subnet-specs post |

## 11. Consequences for existing chapters

Reference values (`sources/_work/editor_notes.md`): item 2 (copies: 4 low end, up to 7-8), 9 (PQ-Gasper 62.7 MB per
slot, 3.9 MB per subnet, two subnets per beacon node; PQ-DC 2.5 MB head votes; 64 proofs ≈ 13 MiB with 209 KiB), 10
(2,536 B lean vs 2,404 B `pq` vs ~1.17 KiB EIP-8292), 24 (merge times 0.3/0.6/1.2 s are assumptions).
C = confirms, R = refines, X = contradicts / outdated.

### Chapter 28 (`book/28-the-pq-attestation-pipeline.md`)

| Section, line | Book says | New source says | Type |
|---|---|---|---|
| 28.1, L32-33 | "With a 2,404-byte signature it becomes 240 - 96 + 2,404 = 2,548 bytes." | `pq` @b73c695 still `XMSS_SIGNATURE_SIZE = 2404`; dc-networking uses 2,404 B; it counts signature bytes only (3.84 MB = 1,600 × 2,404) | C |
| 28.2.1, L75-76 (Table 28.1) | 2,404 B (`pq`), 2,536 B (lean), 2,548 B `SingleAttestation` | Confirmed. Note for any reuse of dc-networking's WB-PQ numbers: they use "leanSig 3,104 B + 168 B data/framing = 3,272 B" and "leanVM XMSS 1.17 KiB" (1,198 B), not 2,404 B | C / R |
| 28.2.1, L78 (Table 28.1) | "exactly 64 (4 per committee, 16 committees)" aggregates per slot | Since `4595f0f` (2026-11-19) an aggregator broadcasts "only if no aggregate with the same data and committee that it has received includes all of its attesters": at most 64 | R |
| 28.2.1, L90-92 | leanVM Nov 2026: 209.4 KiB for 1,400, 303 KiB after 16 -> 1 | leanVM `be190e90a` (2026-11-27): 204 KiB and 280 KiB; 0.695-1.267 s / 0.648-1.273 s full threads on four machines (8-core Ryzen 7 PRO 8700GE 0.955 / 1.018 s). Anton (leanVM `e723a8c`): 2,000 signatures 245.8 KiB, 16 × 2,000 264.3 KiB. Cite with commit | R |
| 28.3.1, L168-189 (Fig. 28.1) | "due at 3 s" (votes); aggregates "'only the best' forwarding; due at 6 s"; "proposer of slot N+1"; "block N+1" | Votes still due at 3 s. Aggregates: superset rule (`98814e4`, 2026-11-18); staggered broadcasts at 7.2/7.8/8.4/9.0 s (`4595f0f`); `MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2` (`ec4e216`), so the earliest including block is N+2 | X |
| 28.3.3, L209 | 1,537 votes per subnet, 3.9 MB | dc-networking: ~1,600 per subnet at 800k, 3.84 MB (signature bytes), 302 bundled messages | C |
| 28.3.3, L212-214 | gen-1 verify 0.4-0.8 ms; "A generation-2 verification costs 186 Keccak permutations; the sources give no time for it." | Anton measured leanXMSS (2,404 B, Keccak) verify p50 32 µs (M3 Max) / 31 µs (M3 Ultra), leanVM `e723a8c`. dc-networking models 0.4 ms (from leanSig, "not re-checked") and finds CPU is not the limit even at 2 ms per signature | R |
| 28.3.3, L217-220 | ~1,014 nodes per subnet | dc-networking simulates 2,048 nodes in one subnet ("2,048 hosts stand for one subnet's members"); smaller networks did slightly better | C |
| 28.3.5, L239-245 | "PQ-Gasper adds a forwarding rule ... more attesting balance than the best ... 2.08 of them" | Rule removed 2026-11-18: "Gossip no longer compares the attesting balance of aggregates ... every aggregate that adds a vote is still propagated" | X |
| 28.3.6, L249-251 | "The proposer of slot N+1 takes the best aggregate of each committee" | Earliest proposer is N+2, with "until the start of its slot, 24 seconds into the attestations' slot" | X |
| 28.3.6 box, L261-290 | 16 subnets; "3.9 MB per subnet is already at the edge (Section 28.4)" | Simulation: 1,600 per subnet fails home nodes (23 % / 53 %); every class passes ≤ 300 per subnet (0.72 MB), 50/25 to 400 (0.96 MB): the 64-subnet row (384 votes, 0.98 MB) sits at that boundary. dc-networking: "about 80 subnets" needed at 25,000 per slot | R (strengthens "honest case for more subnets") |
| 28.4.1, L296-298, L1065-1066 | "uploads about four copies of every message" (low end, up to 7-8) | Measured for 2.4 kB votes: 4.2 / 4.6 / 4.4 copies received per needed message at 1,600 (50/15, 50/25, 1 Gbit), 5.5 at 100/100 (5.7 on 1,024 nodes); κ = 4.2-6.7 bytes received per needed byte (WB-PQ runs); Anton 8.7 (D = 8) and 4.4 (D = 4); Kamil ~7 (gossipsub) | C / R |
| 28.4.1, L306 (Table 28.2) | votes: "125 Mbit/s in 2 s" for two subnets | Measured for one subnet at 100/100: 71 Mbit/s mean (p90 110) handed to TCP in the first second; 33 Mbit/s over 4 s. EIP-7870 home nodes hand TCP 110-145 % of their uplink in 4-5 s | R |
| 28.4.2, L350-369 | Lisbon node (100/20) "cannot relay a PQ-Gasper slot on gossipsub as configured today" | Simulation confirms for one subnet: needs ~100 down and 75-100 up on a near loss-free line; 1,000/50 already fails narrowly | C |
| 28.4.2, L371-377 | home node that only publishes its own vote carries no subnet; price: thinner subnet mesh | Same avenue in dc-networking ("home nodes outside the subnet meshes"; 1 Gbit nodes then pass 1,600 at 99.8 % with 80 % of nodes on 1 Gbit; untested how many fast nodes mainnet has) and in Anton's variant A (all aggregates by 11.05 s) | C |
| 28.4.2, L379-383 | PQ-DC finality votes relayed raw do not fit | dc-networking: "the same per-subnet limit applies, though a late vote only delays finality" | C |
| 28.4.2, L385-388 (Common mistake) | "The uplink ... is the binding limit." | True for EIP-7870 links (downloads 41-50 % used). Refinement: a 50 Mbit/s downlink also fails in the follow-up (77.8 % at 50/100) because the simulated CoDel queue drops burst packets, and access-line loss of 0.05-0.25 % fails nodes at any tested speed | R |
| 28.5.1, L407-408 | "PQ-Gasper keeps the Gloas deadlines: attestations due at 25 % of the slot (3 s), aggregates at 50 % (6 s)" | `AGGREGATE_DUE_BPS_GLOAS` replaced by `AGGREGATE_DUE_BPS_PQ = 6000` (7.2 s) + `AGGREGATOR_DELAY_BPS = 500` per position; cutoffs `AGGREGATION_CUTOFF_BPS = 4000` (4.8 s) + 0.6 s per position | X |
| 28.5.1, L410-422 (Fig. 28.2) | timeline 3 s -> prove -> 6 s -> proposer -> 12 s block N+1 | Spec table: position 0 collects 1.8 s, proves 2.4 s, broadcasts 7.2 s, "Until proposal 16.8s"; position 3 broadcasts 9.0 s | X |
| 28.5.1, L424-437 (Bob example) | Bob proves after the 3 s deadline, done ~4.9 s, "1.1 s for the aggregate to reach the rest of the network by 6 s" | Bob would now collect until his position's cutoff (4.8-6.6 s) and broadcast at 7.2-9.0 s | X |
| 28.5.1, L452-457 | proposer must hold aggregates by 9-10.5 s and publish block N+1 at 12 s | inclusion delay 2: the earliest including proposer is N+2 (24 s) | X |
| 28.5.3 box, L491-508 | "(d) Staggered aggregators ... (raised in the November call)"; "Status. (a) specified; (b), (c), (d) are client behaviour or ideas." | (d) specified on 2026-11-19 (`4595f0f`), combined with a fixed cutoff per position and a skip-if-redundant rule; Justin Traglia (PQ-CL #3): "I implemented Potuz's idea of staggered aggregations" | X |
| 28.6.3 box, L566-587 | four aggregators; public targets | `research/pq-gasper/aggregator-selection.md`: draw-4 silenced by flooding "at most 4" machines; "~21 machines flooded at any moment" halt finality with a full validator->IP map; proposed fix "4 public primaries plus a permissionless fallback" | R |
| 28.7, L629-633 | "After its slot, the PQ-Gasper gossip rule changes from 'better than the best' to 'not a subset of one already seen'" | Superset rule throughout since 2026-11-18 | X |
| 28.7, L658-661 | "In PQ-Gasper the 'only the best' rule then works against the censor" | Rule gone; under the superset rule every aggregate that adds a vote propagates (same anti-censorship effect, without the in-slot displacement issue noted in dc-networking `design.md`) | X |
| 28.8.1, L697-740 (section, code, decision box "Status. Specified (branch `pq`)") | "Forward only the best" | Reverted 2026-11-18 (`98814e4`). Only valid as history (in the branch 2026-11-17 to 11-18) | X |
| 28.8.6, L835-841 | EIP-8334 "moved to 'considered for inclusion' for Hegotá on 29 October 2026"; "With 2,404-byte signatures ... bundling saves much less per byte; it still saves per-message costs" | Per-byte claim confirmed (Kamil, P2P #11: "with large signatures, this doesn't really save much"; dc-networking: each extra message costs 2.8-3.7 kB of other traffic per node in 4-8 s). Status: EIP-8081 at master lists no EIP-8334 (open PR #11905); check the source of "considered" | C / check |
| 28.9.1, L861 (Table 28.7) | "128K attester cap": 4,000 votes per slot, 0.64 MB per subnet | dc-networking: "With 16 subnets, it means consolidating to about 150k validators" for ~300 per subnet; consistent | C |
| 28.9.2, L893-897 | 1,200-byte signature halves vote-stage numbers | Simulated proxy (800 × 2.4 kB = 1,600 × 1.2 kB) still fails home nodes (77.9 %, 90.8 %); "The 1.2 kB option also sends more messages, so it would fail by slightly more" | R |
| 28.9.3, L901-902 | halving copies 4 -> 2 | Lower mesh degree halves copies in Anton's runs (8.7 -> 4.4) and Kamil's (4 -> 2.5); dc-networking lists "a lower mesh degree for home nodes" as a lever (not run); D = 4 for weak nodes open pending security review | R |
| 28.9.4, L933-935 | BEAMSIM: subnet ≤ 512 (gossipsub) for ~2 s at 50 Mbit/s; "50 Mbit/s ... is not enough" | dc-networking: boundary 300-400 (50/15) and 400-600 (50/25) per 4 s window with 2.4 kB signatures; consistent order of magnitude | C |
| 28.10, L956 (Table 28.8 item 8) | "'only the best' forwarding" | outdated (superset rule; staggered aggregators; skip redundant) | X |
| 28.10, L967-969 | "No such devnet had run by 18 November 2026." | A small PQ devnet-0 (pq branch) ran by 2026-11-24 (stalled at XMSS key regeneration after 4,096 slots; ~40 Mbit/s peaks). Mainnet-scale evidence is simulation only (dc-networking Shadow, 2,048 nodes) | R |
| 28.10, L972-973 | copy factor of large messages unknown | Still unmeasured for 200 kB aggregates in dc-networking; Kamil reports gossipsub aggregation traffic hitting "200, sometimes 300 megabits" (oral) and ~7 duplicates vs 1.7 for Waggle + chunking | R |
| Summary, L992-994 | "'only the best' forwarding on the aggregate topic" | outdated | X |
| Summary, L997-999 | home node on 20 Mbit/s uplink cannot relay | confirmed by simulation (one subnet needs 75-100 up) | C |
| Summary, L1002-1004 | "proving fits between the 3-second and 6-second deadlines" | spec now gives each aggregator 2.4 s between its cutoff and its broadcast | X |
| Summary, L1010 | "a best-balance forwarding rule" | outdated | X |
| Check yourself Q3, L1019-1020; answer L1039-1041; Terms L1072-1073; Sources L1084-1086 | "only the best" rule | outdated | X |

### Chapter 31 (`book/31-roads-to-pq-finality.md`)

| Section, line | Book says | New source says | Type |
|---|---|---|---|
| 31.1, L20-21 | 786,795 validators -> 24,600 attestations per slot | dc-networking uses 800k -> 25,000 (1,600 per subnet); consistent | C |
| 31.3.1, L133-135 | `HEAD_VOTE_COMMITTEE_SIZE` 1,024 in the drafts; EIP "approximately 512" | dc-networking still computes with 512 ("512 × 2,404 B ≈ 1.2 MB"; post: "Only a 512-member committee votes on the chain's critical path"); `pq-dc` unchanged at 1,024 | C (flag the inconsistency when citing dc-networking) |
| 31.3.3, L241-244 | ACDC #191 "machine-made summary ... records 'BLS decoupled Consensus declared dead'"; "No specification change records this decision" | Transcript confirms: Ben Edgington, "I think, BLS, decoupled Consensus is dead. And we do need to jump straight to PQ decoupled Consensus, if we're gonna do it at all. So, yep, that seems to be a clear outcome."; Potuz: "it doesn't look like we have any future in which we ship DC first, and then we move PQ"; dc-networking records it as settled 2026-11-12 | R (can cite the transcript) |
| 31.4, L249-250 | "this chapter describes its state on 17 November" | Branch moved on (superset rule, inclusion delay 2, staggered aggregators, redundant-aggregate skip, `X_MAX_COMMITTEE_COUNT_PER_SLOT`); head `b73c695` (2026-11-26) | R |
| 31.4.1, L260-262 | "deadlines of Gloas: attestations due at 25 % of the slot (3 s), aggregates at 50 % (6 s)" | aggregates now 60 % + 5 % per position (7.2-9.0 s); collection cutoffs 4.8-6.6 s | X |
| 31.4.4, L333-337 | "Gossip of aggregates: only the best" | reverted 2026-11-18; superset rule; aggregators skip redundant broadcasts | X |
| 31.4.5 Step 1, L388-410 | 3.9 MB per subnet; four copies "lower bounds"; Bob needs 63 Mbit/s up for one subnet in 2 s; "He has 20." | Simulation: one subnet fails 50/15 and 50/25 home nodes (23 %, 53 %); needs ~100/75-100 loss-free; measured copies 4.2-5.5 per message; "A Gasper subnet is four to five times what home nodes can carry" | C / R |
| 31.4.5 Step 2, L412-420 | aggregator works "between the 3-second and the 6-second mark"; leanVM Nov 17: 0.24-1.1 s for 1,400 | Window now staggered (cutoff 4.8-6.6 s, 2.4 s to prove); leanVM `be190e90a`: 0.695-1.267 s for 1,400 on its four current machines | X / R |
| 31.4.5 Step 3, L422-433 | 64 × 209 KiB ≈ 13 MiB; "The 'only the best' forwarding rule exists to cut this down"; "the proposer of the next block merges" | 204 KiB at `be190e90a` (64 × 204 KiB ≈ 12.75 MiB); the cut-down is now the skip-if-redundant rule and staggering; including proposer is N+2 | X / R |
| 31.4.5, L438-447 (Fig. 31.2) | aggregates due 6 s; next block must contain one merged proof | outdated timing (7.2-9.0 s; N+2) | X |
| 31.4.5, L449-451 | "is PQ-Gasper viable?" "is answered by measurement" | First measurement-like answer: dc-networking Shadow, "Not at 1,600 signatures per subnet" for home nodes; passes ≤ 300 | R |
| 31.5.2, L501-511 | head votes 1,024 × 2,453 B ≈ 2.5 MB; 512 -> 1.3 MB | dc-networking's 1.2 MB is 512 × 2,404 B (signature bytes only) | C |
| 31.5.2, L518-530 | finality votes 98,300 per slot (125,000 at 1M) | research/pq: 89,600 at 716,800, 125,000 at 1M; "4× Gasper" | C |
| 31.5.2, L541-545 | "A subnet that carries 10 Mbit/s without pause is not a subnet in which home nodes can relay." | Consistent: home classes fail above 300-400 signatures (0.72-0.96 MB) per 4 s window; post: under DC "the same per-subnet limit applies" | C |
| 31.6, L559-567 | Potuz asks for POCs; "No data from that exploration is public" | dc-networking's study answers the POC question in simulation; Potuz's Devcon exploration still unpublished | R |
| 31.6, L573-577 | working group (PQ-CL #1) | later calls: staggered aggregation adopted in the spec, aggregator role postponed (PQ-CL #4), devnet-0 | R |
| 31.6 box, L589 | "None yet. Both drafts are unmerged branches as of 17 November 2026." | Still none at ACDC #192 (2026-11-26); Jihoon: "still in the research phase"; both branches unmerged | C |
| 31.6 box, L599-605 | "What would settle it": (1) 25,000 messages of 2.5 kB over 16 subnets ...; (3) "under the 'only the best' rule" | (1) now has a Shadow answer for one subnet (fails for EIP-7870 home nodes, passes for 1 Gbit and for loss-free 100/100); (3) rule no longer exists | R / X |
| 31.7, L641 (Table 31.2) | PQ-Gasper: "64 proofs in 3 s, then one merged proof" | up to 64, staggered, 2.4 s proving per aggregator; inclusion at N+2 | X |
| 31.9, L674-679 | decided: "Slots will not become shorter in Hegotá" | consistent with ACDC #191; EIP-8081 at master still lists EIP-8198 as Considered (not updated) | C |
| 31.9, L694-696 | validator count multiplies everything; strawmap cap 128,000 | dc-networking: ~150k validators at 16 subnets is the gossipsub limit for home nodes | R |
| 31.9, L702 | "Neither has been run on a network." | PQ-Gasper: small devnet-0 by 2026-11-24 and a 2,048-node Shadow simulation of one subnet; PQ-DC: neither | R |
| 31.9, L706-708 | "Gossipsub was not designed for either." | quantified by dc-networking; Kamil (PQ-CL #3): gossipsub "Is a really bad fit here"; Csaba: "I didn't learn whether it's enough or not" | C |
| Summary, L712-714 | "64 proofs in the 3 seconds after it" | staggered windows | X |
| Answer 7, L768-770 | home nodes cannot relay 15.4 MB per subnet | consistent | C |
| Sources, L807-809 | "State described here: commit `ee867e91`" | add `b73c695` (2026-11-26) for the changes above | R |

### Editor-notes reference values

- Item 2 (copies): consistent; measured 4.2-5.5 copies for 2.4 kB votes (dc-networking), 8.7 at D = 8 (Anton).
- Item 9 (62.7 MB per slot, 3.9 MB per subnet, two subnets per node): consistent (3.84 MB at 800k, signature bytes); note
  dc-networking simulates one subnet per node and says "The load adds up per subnet joined". 13 MiB for 64 proofs
  becomes ~12.75 MiB with leanVM's current 204 KiB.
- Item 10 (instances): dc-networking's gossipsub study uses 2,404 B; WB-PQ uses 3,104 B (3,272 B on the wire) and 1,198 B
  "leanVM XMSS"; Potuz's 1.2 kB option was proxied by 800 × 2.4 kB.
- Item 24 (merge times as assumptions): WB-PQ's model uses "leanVM 2-to-1 recursion 0.3 s × 3 levels" (`merge_s = 0.3`),
  also an assumption; leanVM README gives 2-to-1 recursion 0.154 s on an M4 Max (`gossipsub/sources.md`).



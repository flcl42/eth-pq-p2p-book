# P2P foundations, attacks on Ethereum's networks, and alternatives used by other systems

## 1. Scope

Background material for "what would have happened if Ethereum had chosen differently": overlay and gossip theory (Kademlia, S/Kademlia, epidemic dissemination, Plumtree/HyParView, floodsub to gossipsub v1.0-v1.3, set reconciliation, erasure coding), the attacks and measurements that shaped Ethereum's discovery and gossip layers (eclipse attacks 2018/2019, gossipsub v1.1 evaluation, validator deanonymisation 2024, timing games), the EIP-7870 bandwidth assumptions, and the networking of other systems (Bitcoin, Solana, Monad, Aptos, CometBFT, and short notes on Polkadot, Avalanche, Near, Celestia). Research date: 2026-11-18. Sources read in full text are excerpted under `sources/raw/p2p-foundations/`. Where a claim rests on a web-search snippet or a secondary summary only, it is marked and listed in section 9.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 1987 (tech report 1989) | Demers et al., "Epidemic Algorithms for Replicated Database Maintenance": anti-entropy, rumor mongering, push vs pull analysis | Xerox PARC CSL-89-1; `raw/p2p-foundations/paper_demers1987_epidemic.md` |
| 2002 | Maymounkov & Mazieres, "Kademlia: A Peer-to-peer Information System Based on the XOR Metric" (IPTPS 2002) | https://www.scs.stanford.edu/~dm/home/papers/kpos.pdf; `raw/p2p-foundations/paper_kademlia2002.md` |
| 2007 | Baumgart & Mies, "S/Kademlia: A Practicable Approach Towards Secure Key-Based Routing" | https://telematics.tm.kit.edu/publications/Files/267/SKademlia_2007.pdf |
| 2007 | Leitao, Pereira, Rodrigues: "Epidemic Broadcast Trees" (Plumtree, SRDS 2007) and "HyParView" (DSN 2007) | `raw/p2p-foundations/paper_plumtree_hyparview.md` |
| 2013 | Decker & Wattenhofer, "Information Propagation in the Bitcoin Network" (IEEE P2P 2013) | https://tik-old.ee.ethz.ch/file/49318d3f56c1d525aabf7fda78b23fc0/P2P2013_041.pdf (downloaded, not excerpted in detail) |
| 2015 | Heilman, Kendler, Zohar, Goldberg, "Eclipse Attacks on Bitcoin's Peer-to-Peer Network" (USENIX Security 2015) | https://www.usenix.org/system/files/conference/usenixsecurity15/sec15-paper-heilman.pdf |
| 2016-04-27 | BIP152 Compact Block Relay assigned (Status: Deployed) | https://github.com/bitcoin/bips/blob/master/bip-0152.mediawiki |
| 2018-01-09 | Marcus, Heilman, Goldberg disclose eclipse attacks on geth via Ethereum bug bounty | `raw/p2p-foundations/attack_marcus2018_eclipse_ethereum.md` |
| 2018-02-14 | geth 1.8.0 ("Iceberg") ships first countermeasures (inbound limit, /24 limits in table, always-seed, lookups on 3 random targets during seeding) | same |
| 2018-06-28 | episub draft (Plumtree + HyParView + GoCast for libp2p), r1 | `_clones/libp2p-specs/pubsub/gossipsub/episub.md` |
| 2019-03-08 | BIP324 (v2 encrypted transport) assigned; later Status: Deployed | https://github.com/bitcoin/bips/blob/master/bip-0324.mediawiki |
| 2019-05/06 | Erlay paper (Naumenko, Maxwell, Wuille, Fedorova, Beschastnikh), arXiv 1905.10518; CCS 2019 | `raw/p2p-foundations/btc_erlay_paper.md` |
| 2019-08-27 | Henningsen et al., "Eclipsing Ethereum Peers with False Friends" (arXiv 1908.10141); fixes in geth 1.9.0 | `raw/p2p-foundations/attack_henningsen2019_false_friends.md` |
| 2019-09-25 | BIP330 (transaction announcement reconciliation, Erlay building block) assigned, Status: Draft | https://github.com/bitcoin/bips/blob/master/bip-0330.mediawiki |
| 2020-07-06 | Vyzovitis et al., "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks" (arXiv 2007.02754, PL-TechRep-2020-002) | `raw/p2p-foundations/attack_gossipsub_v11_evaluation.md` |
| 2020-12-01 | Beacon chain genesis with gossipsub v1.1 (`/meshsub/1.1.0`), discv5, Noise XX over TCP | consensus-specs `specs/phase0/p2p-interface.md` |
| 2022-04-30 | Solana mainnet-beta outage (bot spam ~6M inbound tx/s per Foundation summary); QUIC + stake-weighted QoS announced as mitigation | https://solana.com/news/04-30-22-solana-mainnet-beta-outage-report-mitigation (snippet only) |
| 2022-10-31 | Solana Foundation: QUIC live on most mainnet validators; stake-weighted QoS enabled | https://solana.com/news/network-performance-report-october-2022 (snippet only) |
| 2023-05-15 | Schwarz-Schilling et al., "Time is Money: Strategic Timing Games in PoS Protocols" (arXiv 2305.09032) | `raw/p2p-foundations/attack_timing_games_2023.md` |
| 2024-05-07..10 | Heimbach et al. measurement for validator deanonymisation (4 nodes, 3 days) | `raw/p2p-foundations/attack_deanon_validators_2024.md` |
| 2024-09 (v2 2025-02-01) | "Deanonymizing Ethereum Validators: The P2P Network Has a Privacy Issue" (arXiv 2409.04366) | same |
| 2025-01-26 | EIP-7870 "Hardware and Bandwidth Recommendations" created (Living) | `raw/p2p-foundations/eip-7870.md` |
| 2025-05-19 | Anza announces Alpenglow (Votor + Rotor), whitepaper v1.0; v1.1 2025-07-22; v1.2 2026-07-29 | https://www.anza.xyz/blog/alpenglow-a-new-consensus-for-solana |
| 2025-06-23 | gossipsub v1.3 (Extensions control message) r0, Candidate Recommendation; Partial Messages extension r0 | `_clones/libp2p-specs/pubsub/gossipsub/gossipsub-v1.3.md`, `partial-messages.md` |
| 2026-07-06 | consensus-specs PR #5330 "Mandate QUIC as primary transport" merged | `raw/discord-cl-networking/cs-pr-5330.md` |
| 2026-08-30 | gossipsub v1.2 (IDONTWANT) spec r2 | `_clones/libp2p-specs/pubsub/gossipsub/gossipsub-v1.2.md` |
| 2026-10-21 | Alpenglow (SIMD-0326) reportedly activated on Solana mainnet, epoch 1064 (single secondary source, conflicts with others) | Chainstack docs via search snippet; see section 9 |

## 3. How it works

### 3.1 Overlays: structured vs unstructured

An overlay network is a logical graph of peer connections built on top of IP. Two families matter here:

- **Structured overlays (DHTs)** give every node an identifier in a key space and a routing table organised by distance in that space, so that any key can be located in O(log n) hops. Kademlia is the one Ethereum uses (discv4, discv5) and libp2p uses (`kad-dht`). Structure is what makes eclipse attacks cheap: if the attacker can choose identifiers, it can choose *where* in a victim's table it lands (section 3.7).
- **Unstructured overlays** connect peers (more or less) at random and spread data by flooding or gossip. Bitcoin's address manager plus random outbound connections, Ethereum's devp2p `eth` peer set, and gossipsub meshes are unstructured. Ethereum uses a structured overlay only for *finding* peers; data travels over an unstructured mesh. The consensus-specs rationale states the separation: discv5 "is a standalone protocol, running on UDP on a dedicated port, meant for peer and service discovery only", while libp2p Kademlia DHT "is a fully-fledged DHT protocol/implementations with content routing and storage capabilities, both of which are irrelevant in this context" (`_clones/consensus-specs/specs/phase0/p2p-interface.md`, "Why are we using discv5 and not libp2p Kademlia DHT?", clone at commit 2ea9d96 of 2026-11-17).

### 3.2 Kademlia (Maymounkov & Mazieres 2002)

Source: `raw/p2p-foundations/paper_kademlia2002.md`.

- **IDs**: "Keys are opaque, 160-bit quantities (e.g., the SHA-1 hash of some larger data). Participating computers each have a node ID in the 160-bit key space."
- **XOR metric**: d(x, y) = x XOR y read as an integer. "XOR is symmetric, allowing Kademlia participants to receive lookup queries from precisely the same distribution of nodes contained in their routing tables." It obeys the triangle inequality and is **unidirectional**: "For any given point x and distance Δ > 0, there is exactly one point y such that d(x, y) = Δ. Unidirectionality ensures that all lookups for the same key converge along the same path." Abstract: "every message exchanged conveys or reinforces useful contact information."
- **k-buckets**: for each 0 <= i < 160 a node keeps a list of (IP address, UDP port, node ID) for nodes at distance between 2^i and 2^(i+1). Each list is "kept sorted by time last seen - least-recently seen node at the head"; k is a system-wide replication parameter, "for example k = 20". When a bucket is full the node pings the least-recently-seen entry and evicts it only if it fails to answer: "k-buckets effectively implement a least-recently seen eviction policy, except that live nodes are never removed from the list."
- **Why old nodes are preferred**: from Gnutella trace data (Saroiu et al.), "The longer a node has been up, the more likely it is to remain up another hour. By keeping the oldest live contacts around, k-buckets maximize the probability that the nodes they contain will remain online." Second reason: "they provide resistance to certain DoS attacks. One cannot flush nodes' routing state by flooding the system with new nodes. Kademlia nodes will only insert the new nodes in the k-buckets when old nodes leave the system."
- **RPCs**: PING, STORE, FIND_NODE, FIND_VALUE; every RPC echoes a 160-bit random RPC ID.
- **Lookup**: pick the α closest known nodes, send parallel asynchronous FIND_NODE; "α is a system-wide concurrency parameter, such as 3"; repeat on the k closest nodes heard of; stop when the k closest seen have answered. With α = 1 the lookup resembles Chord's.

**Ethereum's variants** (`raw/discord-discovery-sync/devp2p_discv4.md`, `devp2p_discv5_discv5-theory.md`): 256 buckets indexed by `logdistance(n1, n2) = log2(distance(n1, n2))` over keccak256 of the public key (discv4) or the ENR node ID (discv5); `k = 16`; `α` "typically 3"; discv4 maximum packet size 1280 bytes. discv5 FINDNODE asks for log-distances rather than a target ID, which its rationale ties to goal 1.1.5 "Guard against Kademlia implementation flaws" (`devp2p_discv5_discv5-rationale.md`).

Why Kademlia at all, per discv5 rationale: "We chose Kademlia primarily because the algorithm is simple and understandable while providing a distributed database that scales with the number of participants. Our system also relies on the routing table to allow enumeration and random traversal of the whole network ... Kademlia is often criticized as a naive design with obvious weaknesses. We believe that most issues with simple Kademlia can be overcome by careful programming and the benefits of a simple design outweigh the cost and risks of maintaining a more complex system."

### 3.3 S/Kademlia (Baumgart & Mies 2007)

Source: `raw/p2p-foundations/paper_skademlia2007.md`. Three counter-measures: (1) "limiting free nodeId generation with crypto puzzles": a static puzzle (c1 zero bits) binds the ID to a costly key and a dynamic puzzle (c2 zero bits) whose difficulty "can be modified or extended over time when computational resources become cheaper"; creation costs O(2^c1 + 2^c2), verification O(1). (2) a "reliable sibling broadcast" (each node knows s siblings around its ID) for safe replication. (3) "parallel lookups over multiple disjoint paths": a lookup succeeds if at least one of d paths is adversary-free. Simulation: N = 10,000, s = 16, k = 16, d in {1, 2, 4, 8}, adversarial share raised in 5% steps up to 90%; "by increasing the number of parallel disjoint paths d the fraction of successful lookups can be considerably improved ... the communication overhead increases linearly with d"; shrinking k to 2d lowers success because paths get longer. Exact percentages are only in the paper's figures (not transcribed).

Ethereum declined proof-of-work node IDs: "Nodes on resource-constrained devices such as mobile phones may not be able to solve the computational puzzle in time ... this way of securing the network requires constant adjustments to thresholds and can never beat determined attackers", while noting that ENR identity schemes leave an "escape hatch" to add such constraints later (`devp2p_discv5_discv5-rationale.md`, "Sybil and Eclipse Attacks"). Instead it relies on IP-based limits: "limiting Kademlia table buckets to two nodes from every /24 IP subnetwork and the whole table to 10 nodes per /24 IP subnetwork significantly increases the number of hosts an attacker must control to overtake the routing table. Such limits are effective because IPv4 addresses are a scarce resource"; on not admitting table members from incoming contact "unless the table is well-stocked from outbound queries"; and on liveness checks "on a separate schedule which is independent of incoming requests", favouring "long-lived nodes" (same section). These are exactly the geth fixes that followed the 2018 eclipse paper (section 3.7). Disjoint-path lookups were not adopted.

### 3.4 Epidemic dissemination theory

**Demers et al. 1987** (`raw/p2p-foundations/paper_demers1987_epidemic.md`): anti-entropy can push, pull, or push-pull. "starting with a single infected site this is achieved in expected time proportional to the log of the population size"; for push the time is "log2(n) + ln(n) + O(1) for large n" (citing Pittel). The tail differs: with p_i the probability a site is still susceptible after cycle i, **pull** gives p_{i+1} = p_i^2 ("converges very rapidly to 0 when p_i is small"); **push** gives p_{i+1} = p_i (1 - 1/n)^{n(1 - p_i)}, approximately p_i e^{-1} ("much less rapidly"). Hence "when anti-entropy is used as a backup for some other distribution mechanism such as direct mail, either pull or push-pull is greatly preferable to push". For rumor mongering, residue s and traffic m obey s = e^{-m} for push; pull "does significantly better"; under per-cycle connection limits "pull gets significantly worse, and, paradoxically, push gets significantly better".

Mapping to Ethereum: gossipsub mesh forwarding is eager push; IHAVE/IWANT is lazy push plus pull; req/resp `BeaconBlocksByRoot` and the EL's announce-then-`GetPooledTransactions` are pull. Every modern design pairs a push phase (fast for the bulk) with a pull phase (cheap for the tail).

Fanout vs reliability (HyParView paper, `paper_plumtree_hyparview.md`): with random partial views, for reliability "above 99%, Cyclon requires a fanout of 5; it requires a fanout of 6 to achieve values near 99,9%. Scamp requires a fanout of 6"; in a 10,000-node run "a fanout of 6 [sends] potentially 20.000 extra messages ... than ... a fanout of 4 (log(10.000) = 4). More than 99% of these 20.000 extra messages are redundant". This is the duplicate/reliability trade-off that later motivates IDONTWANT, set reconciliation and coding.

### 3.5 Plumtree, HyParView and episub

- **HyParView**: small symmetric *active view* of size log(n) + c over TCP, used for dissemination; larger *passive view* of size k(log(n) + c) to replace failed active members. "In all our experiments we have used c = 1 and k = 6 ... for a network of 10.000 nodes, the active views are of size 5 and the passive views of size 30." Broadcast "is performed by flooding the graph defined by the active views."
- **Plumtree (Epidemic Broadcast Trees)**: "Tree-based approaches have a small message complexity in steady-state but are very fragile in the presence of faults. Gossip, or epidemic, protocols have a higher message complexity but also offer much higher resilience." Payload goes eagerly along tree edges; other links carry lazy announcements; a missing message causes a GRAFT (repair), a duplicate a PRUNE (optimisation). Metrics: reliability, Relative Message Redundancy (RMR), Last Delivery Hop (LDH). It claims recovery "from failures as large as 80% of total nodes".
- **episub** (libp2p draft r1, 2018-06-28, author vyzo): "implements the Plumtree algorithm ... with membership managed using HyParView and proximity-aware overlay construction based on the scheme proposed in GoCast", "optimized for single source multicast and scenarios with a few fixed sources broadcasting to a large number of clients" (`_clones/libp2p-specs/pubsub/gossipsub/episub.md`). Never deployed in Ethereum; gossipsub kept its control-message names (GRAFT, PRUNE, IHAVE, IWANT).

### 3.6 From floodsub to gossipsub v1.3

Sources: `_clones/libp2p-specs/pubsub/gossipsub/*.md` (clone at c750236, 2026-10-09).

- **floodsub** (2017): "for each incoming message, forward to all known peers in the topic", with a seen-cache. Pros given by the spec: simple, "minimizes latency; messages are delivered across minimum latency paths", robust. Problem: "The outbound degree of the network is unbounded ... the amplification factor is only bounded by the sum of degrees of all nodes in the overlay".
- **gossipsub v1.0 (meshsub)**: per-topic random mesh of degree `D` with bounds `D_low`/`D_high`, maintained with GRAFT/PRUNE in a periodic heartbeat; full messages to mesh peers; IHAVE (message IDs from the last `mcache_gossip` windows) to `D_lazy` non-mesh peers; IWANT to pull. Defaults: `D` 6, `D_low` 4, `D_high` 12, `D_lazy` = D, `heartbeat_interval` 1 s, `fanout_ttl` 60 s, `mcache_len` 5, `mcache_gossip` 3, `seen_ttl` 2 min.
- **Ethereum's values** (phase0 p2p-interface): `D` 8, `D_low` 6, `D_high` 12, `D_lazy` 6, `heartbeat_interval` 0.7 s ("recommended for the beacon chain in the GossipSub evaluation report by Protocol Labs"), `fanout_ttl` 60 s, `mcache_len` 6, `mcache_gossip` 3, `seen_ttl` = `SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2` ms. Protocol ID `/meshsub/1.1.0`. Messages use `StrictNoSign` (no `from`, `seqno`, `signature`, `key`: they would "Expose origin of sender") and a content-based `message-id`.
- **gossipsub v1.1** (security extensions, all backward compatible): explicit peering; PRUNE backoff (recommended 1 minute) and Peer Exchange with signed peer records; **flood publishing** ("prescribed to counter eclipse attacks", own messages go to all peers above `PublishThreshold`); **adaptive gossip** with `GossipFactor` 0.25, so with 3 gossip rounds a peer misses gossip about a message with probability (3/4)^3 = 0.421875; **outbound mesh quotas** `D_out` (< `D_lo`, <= D/2; 2 for D = 6) so "a coordinated inbound attack can never fully take over the mesh"; **peer scoring** `Score(p) = TopicCap(Σ t_i (w1 P1 + w2 P2 + w3 P3 + w3b P3b + w4 P4)) + w5 P5 + w6 P6 + w7 P7` with P1 time in mesh, P2 first message deliveries, P3 mesh delivery rate deficit squared, P3b sticky mesh failure penalty, P4 invalid messages, P5 application score, P6 IP colocation surplus squared, P7 behavioural penalty squared; thresholds 0 (prune), `GossipThreshold`, `PublishThreshold`, `GraylistThreshold`, `AcceptPXThreshold`, `OpportunisticGraftThreshold`; `D_score` best-scoring peers kept on prune; **opportunistic grafting** every ~1 min of 2 peers above the median if the mesh median score is below threshold; spam limits on GRAFT for unknown topics, IWANT retransmissions, IHAVE counts, and probabilistic tracking of promised IWANTs (P7 penalty if not delivered).
- **gossipsub v1.2** (r2 2026-08-30): `IDONTWANT` - on first receipt a node "immediately broadcasts" IDONTWANT(messageId) to mesh peers, possibly before validation; receivers MUST skip those peers when relaying; recommended for large messages only; `max_idontwant_messages` per heartbeat (value "???" in spec; downscoring only if agreed network-wide). Protocol ID `/meshsub/1.2.0`.
- **gossipsub v1.3** (r0 2025-06-23, Candidate Recommendation): an `Extensions` control message in the first RPC, so extensions no longer need new protocol IDs. **Partial Messages** extension (r0 2025-06-23): transmit only missing "message parts" identified by a Group ID; motivated by large messages where a peer lacks only a small part (used for PeerDAS cell-level dissemination work).

### 3.7 Eclipse attacks on Ethereum's discovery and the fixes

**Marcus, Heilman, Goldberg 2018** (`raw/p2p-foundations/attack_marcus2018_eclipse_ethereum.md`, disclosed 2018-01-09):

- Setting (geth before 1.8.0): node ID = 512-bit (64-byte) secp256k1 public key; "an unlimited number of nodes, each with a different node ID, can be run on a single machine that has a single IP address" and generating IDs costs seconds. Two stores: a long-term `db` and a `table` of 256 buckets of k = 16 entries. A node ID with logdist r maps to bucket 256 - r, "the mapping from node IDs to buckets in the table is public" (inherited from Kademlia), and most real nodes fall in the last few buckets: a client that inserted N = 25,000 nodes (roughly the whole network in August 2017) "can expect the table to store only 168 nodes". `maxpeers` = 25 TCP connections; a client initiates at most ½(1 + maxpeers) = 13 outbound; "prior to geth v1.8.0, there was no limit on the number of unsolicited incoming TCP connections, other than maxpeers".
- Attacks: (1) **connection monopolisation**: after a victim restart, fill all `maxpeers` slots with incoming attacker connections. (2) **table poisoning** with crafted IDs per bucket from **two hosts, one IP each** ("we let n = 17 to craft a total of 272 node IDs ... in under 15 minutes on a laptop"), keeping them fresh by pinging every 24 h, then rebooting/waiting for the victim. (3) **time manipulation**: discv4 packets carry an expiration timestamp and are rejected when >20 s old; pushing the victim's clock forward (e.g. NTP attack) makes it reject all honest replies and be forgotten; experiment on a New York datacenter node 2017-08-17..2017-09-04.
- Countermeasures and status in geth 1.8.0 (2018-02-14): **CM1** limit unsolicited inbound connections - *live* (paper: inbound bound defaults to 1/3 maxpeers = 8 as printed, see section 9); **CM2** one-to-one IP/key mapping - *not as proposed*; instead "geth v1.8.0 limits the number of nodes in the same /24 subnet to be two per bucket and 10 for the whole table"; **CM3** secret, salted bucket mapping logdist(s1, SHA3(n, s2)) and **CM4** non-public `lookup(self)` - *not implemented* because they "eliminate the public distance metric that Kademlia leverages" and developers "decided to preserve this feature"; **CM5** always run seeding and **CM6** no bonding on unsolicited ping until `lookup(self)` finishes, plus lookups on three random targets during seeding - *live*; **CM7** nonces instead of timestamps - later realised in discv5 ("The protocol should be independent of the clock", rationale 1.1.7).

**Henningsen, Teunis, Florian, Scheuermann 2019 "False Friends"** (`attack_henningsen2019_false_friends.md`):

- Against geth >= 1.8 (tested v1.8.20): "only need two IP addresses from distinct /24 subnets"; no victim restart needed because "95 % of connections longer than 60 s were shorter than 5.5 d". Mechanism: one Sybil per bucket with an activity pattern that `ReadRandomNodes` favours, plus 5×10^6 pre-computed IDs (2.5 min on four threads; ~35,000 ECDSA keys+hashes/s) so that the attacker always returns the closest IDs during lookups and fills the lookup buffer. Restarted victims: 45 of 50 attacks succeeded within a 24 h cut-off; 75% of successes "completed in just over 60 min". Long-running victim: in two experiments the victim had one honest connection left after 4.875 d and 9.5 d.
- Fixes in geth 1.9.0: total connections raised from 25 to 50 (outbound = maxpeers/3, so 8 to 16); `ReadRandomNodes` samples uniformly from the whole table; inbound attempts from the same IP must wait 30 s; lookup buffer unchanged. Authors' recommendation: "fade out the structured Kademlia-based discovery for a less structured approach, e.g., the addrman used in Bitcoin", subnet limits on inbound, and static trusted peers for high-value nodes.

**Why the structure mattered**: both papers exploit that bucket placement is predictable from a public, freely chosen ID. Bitcoin's addrman (Heilman et al. 2015) hashes addresses with a secret key into buckets, which is CM3; Ethereum kept public placement because discovery uses lookups. discv5 keeps Kademlia but adds a handshake that requires knowing the destination node ID, nonce-based replay protection, ENRs, and the IP-limit guidance above (`devp2p_discv5_discv5-rationale.md` sections 1.1.2, 1.1.7, 1.2.x).

### 3.8 The gossipsub v1.1 attack evaluation (Vyzovitis et al. 2020)

Source: `raw/p2p-foundations/attack_gossipsub_v11_evaluation.md` (arXiv 2007.02754, PL-TechRep-2020-002, July 2020).

- **Attack classes** defined in the paper: Sybil; Eclipse (single target or network-wide); Censorship (Sybils "appear to behave properly" while dropping one target's messages, building score from all other traffic); **Cold Boot** ("honest and Sybil nodes join concurrently when the network bootstraps ... there is no score built up from a warm, honest-only network"); **Flash** and **Covert Flash** ("Sybils connect to the network but behave properly for some period of time (2 min in our experiment) in order to build up score. Then, they execute a coordinated network-wide eclipse attack"); and an "attack at dawn" variant of cold boot for joining nodes.
- **Setup** (Testground on AWS, 1.2 vCPU / 2 GB per container, >5000 VMs overall): 1000 honest nodes (100 publishers, 900 full nodes) and 4000 Sybils; Sybils open 100 connections each, honest nodes up to 20, a 20:1 Sybil:honest connection ratio; 120 messages/s (tested up to 1000/s); success = delivery within the 6 s (Filecoin) / 12 s (ETH2.0) deadline, no loss. Baselines: plain gossipsub v1.0, "Bitcoin's flooding" emulated with 133 connections (125 inbound + 8 outbound), and "ETH1.0's sqrt(N)-degree pubsub protocol" (full blocks to sqrt of peers, about 32 connections for 1k nodes).
- **Results**:
  - Network-wide eclipse on a warm network (attack at t = 60 s): gossipsub v1.1 "totally immune ... maximum message propagation latency is at 178ms ... p99 at 141 ms"; Sybils held "between 2 and 4 connections on average" of the honest meshes. ETH1.0 sqrt(N): "total message propagation of more than 11s with the p99 at 8s"; Bitcoin flooding: CDF above 4 s, p99 3 s.
  - Cold boot (Sybils form meshes first, honest nodes join at 2 min): plain gossipsub "delivers messages with prohibitively long delay (up to 17 s and p99 at 10 s) but also fails to propagate 4% of messages"; v1.1 "100% message propagation ... some messages delayed for up to 1.2 s"; Bitcoin flooding 2.4 s but "1.8M [duplicates], compared to GossipSub's 153k"; ETH1.0 sqrt(N) CDF near 6 s, p99 4 s. Mesh recovered "within 90 heartbeats, i.e., 1.5 m". With default settings p99 205 ms; without opportunistic grafting 269 ms; gossip factor 0.4 reduces the CDF tail to 920 ms (vs 1.235 s).
  - Covert flash: plain gossipsub "message loss and delivery delays of more than 15 s"; Bitcoin and ETH1.0 miss the 6 s deadline, Bitcoin with "3.2M duplicate messages"; v1.1 recovers, p99 197 ms.
  - **Degree sensitivity (Table 4)**: D = 4 / 8 / 16 / 32 gives max latency 245 / 185 / 161 / 160 ms, p99 175 / 139 / 117 / 113 ms, duplicates 100k / 227k / 480k / 995k. Doubling D beyond 8 roughly doubles duplicates for ~25 ms gain; this is the quantitative reason Ethereum uses D = 8.
- Caveats in the paper: only some attacks were presented; colocated Sybils (P6) and spam were tested but "less sophisticated" and not reported in detail.

### 3.9 Validator deanonymisation (Heimbach et al. 2024)

Source: `raw/p2p-foundations/attack_deanon_validators_2024.md` (arXiv 2409.04366v2, 2025-02-01; ETH Zurich, Univ. of Bern, IMDEA). Note: the arXiv title is "... The P2P Network Has a Privacy Issue", not "Privacy Leak".

- **Root cause**: attestations travel on 64 subnets; each node is a long-lived "backbone" for 2 subnets (attnets revamp, `cs-pr-3312-attnets-revamp.md`) and otherwise publishes its own validators' attestations via fanout. "when a peer p sends an attestation created by validator v that falls outside their broadcasting responsibility, we can infer that the attestation was produced by p itself." Repeating this over epochs links validator indices to the peer's IP.
- **Method**: a modified Prysm listener ("RAINBOW") subscribed to all subnets so as to be in many peers' fanouts; heuristics C1-C4 (e.g. "We receive at least every tenth attestation we expect for the validator v from the peer"); verified against entity labels (mevboost.pics, deposit and fee-recipient addresses).
- **Measurement**: 4 nodes (AWS us-east-1, eu-central-1, ap-northeast-2 on r5a.4xlarge with Geth; one bare-metal server in Zurich), 2024-05-07 00:00 UTC to 2024-05-10 00:00 UTC, ~700 GB compressed data. Network coverage: discv5 crawls found on average 16.5K unique IPs (20K node IDs) per day, cumulative 20,240 IPs (28,998 IDs); reachable nodes 8.1K IPs per day, 8,941 IPs (9,468 IDs) total, used as the lower bound of reachable online nodes. Connected to 11,219 unique peers overall, 4,372 with long (>32 epoch) connections.
- **Results**: "we locate more than 15% of Ethereum validators"; one peer hosted "over 19,000 validators"; operators of different staking pools run several pools' validators on one machine. Peers deanonymised: 46.79% Europe, 38.05% North America, 9.95% Asia; United States 33.03% of peers; largest organisation by peers Comcast (residential, 5.97%), then Hetzner, OVH, Amazon; "Around half of the peers we deanonymize are hosted through cloud providers, whereas the other half run through residential ISPs, i.e., home stakers." By validators: 70.90% Europe, Netherlands 12.71%, Amazon 19.07%, "around 90% of the validators are run through cloud providers". 27% of such peers host a single validator, ~11% host at least 100; "50% of nodes hosting validators host less than four".
- **Risks named**: targeted (D)DoS of the next proposer (MEV theft by the following proposer, liveness disruption by repeatedly cutting proposers off).
- **Mitigations discussed**: subscribe to more subnets ("our methodology fails at deanonymizing nodes subscribed to 64 subnets", but this contradicts the purpose of subnets); post-Pectra consolidation (max effective balance 2048 ETH) reduces attestation counts and makes extra subscriptions affordable; multiple nodes per validator client (e.g. Vouch) or separate nodes for attestations and proposals; private peering agreements (k-anonymity); Dandelion/Tor "deemed incompatible with the economic incentives of publishing messages quickly"; secret leader election "might thus be the most promising approach"; DVT. EF awarded a bug bounty.

### 3.10 Timing games and their dependence on propagation

Source: `raw/p2p-foundations/attack_timing_games_2023.md`. Proposers can delay their block as long as it still gathers attestations before the 4 s attestation deadline. Using ultra sound relay data (just under 185,000 slots, slots 5,965,398-6,282,397, >150 million bids, >800 bids per slot) the paper estimates "a slope with a coefficient of 0.0065 ETH per second, which represents our estimate for the marginal value of time"; most bids arrive between 4 s before and 1 s after the slot boundary; winning bids: receivedAt median 157 ms, eligibleAt median 260 ms, signedAt median 774 ms. Conclusion (May 2023): timing games "are worth playing" but "not currently being exploited". The link to networking: every millisecond saved in propagation is a millisecond a rational proposer can spend waiting for higher bids, so faster propagation does not automatically shorten time-to-attestation; it widens the window for timing games unless deadlines move too.

Current propagation (ethPandaOps, `raw/p2p-foundations/ethpandaops_propagation_2026.md`): block delivery p50 1.9 s and p99.9 3.8 s after slot start, 99.94% within 4 s (mainnet, 2026-02-05). Pure gossip dispersion after first sighting: median 104 ms (9 KB) to 348 ms (~238 KB), p99 427 ms to 1248 ms (2026-04-25..05-02, 50,318 blocks). So roughly 1.5-2 s of the time-to-node is release timing (builder/relay/proposer), and only a few hundred ms is gossip.

### 3.11 Set reconciliation

- **Problem**: two peers with sets A and B want A ∪ B with traffic proportional to |A Δ B|, not |A| + |B|. Flooding announcements costs O(nodes × connections) (BIP330: "every 32-byte transaction ID is announced in at least one direction between every pair of connected peers").
- **IBLT** (Invertible Bloom Lookup Table): cells with count, keySum, hashSum; subtract two tables and "peel" pure cells. Probabilistic decoding, needs an estimate of the difference size; minisketch README: "IBLT takes tens of times the bandwidth of libminisketch sketches" at comparable failure probability.
- **PinSketch / minisketch** (BCH-based secure sketches; `raw/p2p-foundations/btc_minisketch_readme.md`): "A sketch of b-bit elements with capacity c can be stored in bc bits"; decoding "Always" succeeds if the difference <= c, complexity O(n^2); "libminisketch is forty-nine times faster than pinsketch" for capacity 4096 with 1024 differences. BIP330 uses 32-bit short IDs in GF(2^32) (polynomial x^32 + x^7 + x^3 + x^2 + 1), salted SipHash of wtxid, sketch extension if decoding fails, messages `sendtxrcncl`, `reqrecon`, `sketch`, `reqsketchext`, `reconcildiff`.
- **Rateless IBLT** (Yang, Gilad, Alizadeh, SIGCOMM 2024, arXiv 2402.02668): no need to know the difference size in advance; "3--4x lower communication cost than non-rateless schemes with similar computation cost" and "2--2000x lower computation cost than schemes with similar communication cost"; applied to Ethereum state sync: "5.6x lower end-to-end completion time and 4.4x lower communication cost compared to the system used in production" (abstract via arXiv page).

### 3.12 Erasure coding and network coding

- **Reed-Solomon**: k data symbols -> n coded symbols; any k recover (MDS). Used by Solana Turbine (32 data + 32 coding shreds per FEC set), Polkadot availability, Ethereum PeerDAS (1-D extension of blobs into 128 columns; see the PeerDAS notes).
- **Fountain codes** (LT, Raptor; RFC 5053 "R10", RFC 6330 RaptorQ): rateless, near-linear-time encode/decode, any slightly more than k symbols recover with high probability. Monad RaptorCast uses "a variant of the Raptor code documented in RFC 5053" (section 3.16).
- **RLNC** (random linear network coding): relays send random linear combinations of what they hold, so intermediate nodes can produce *new* useful symbols without decoding; any k linearly independent combinations recover. potuz, "Faster block/blob propagation in Ethereum", ethresear.ch 21370, 2025-01-07 (`raw/p2p-foundations/er_21370_rlnc_faster_block_propagation.md`): "we can theoretically distribute the block consuming 5% of the bandwidth and with 57% of the number of network hops"; proposal: split into N = 10 chunks and send one coded chunk to ~40 peers instead of the full block to 8; PoC costs: proposer +26 ms single-threaded (<2 ms parallel, Apple M4 Pro), 2.6 ms to verify a chunk, 1.4 ms to decode; gossipsub simulation needs ~7 hops (D = 6) or 6 hops (D = 8) to reach 99% with wasted bandwidth 94,060·B and 100,297·B.
- **Why coding helps the duplicate/latency trade-off**: in gossip, a node can only usefully receive a message once, so redundancy (needed against loss and Byzantine relays) appears as duplicates; with coding each received symbol is useful until k are collected, so redundancy becomes parallelism (download from many peers at once) and per-hop delay drops from "latency + full message / bandwidth" to "latency + chunk / bandwidth". The cost is per-chunk authentication (Merkle proofs per chunk in Turbine/RaptorCast; homomorphic commitments or signatures for RLNC, e.g. ethresear.ch 24072 "Linearly-homomorphic signatures for RLNC", 2026-02-06) and CPU.

### 3.13 NAT traversal, transports and handshakes (summary level)

- **NAT traversal**: discv5 rationale prefers UDP because "UDP is fundamentally easier to work with when it comes to NAT traversal. No explicit hole-punching is required if the NAT setup is capable of full-cone translation" (`devp2p_discv5_discv5-rationale.md`, "Why UDP?"). libp2p offers Circuit Relay v2 (relayed connections), **DCUtR** ("peers start with a relay connection and synchronize directly ... If the hole punching attempt is successful, the peers upgrade their connection to a direct connection"; relays are "expensive to scale and maintain", `_clones/libp2p-specs/relay/DCUtR.md`), and **AutoNAT** v1/v2 (peers dial you back to test reachability; v2 adds amplification-attack prevention). UPnP/NAT-PMP port mapping is implemented by clients (geth `--nat`) rather than specified. Ethereum CL spec: "All listening endpoints must be publicly dialable, and thus not rely on libp2p circuit relay, AutoNAT, or AutoRelay facilities"; nodes behind NAT "MUST have their infrastructure configured to enable inbound traffic" (phase0 p2p-interface, "Transport"). In practice NATed nodes work outbound-only; the 2024 crawl above found ~16.5K IPs per day in discv5 but only ~8.1K reachable.
- **TCP vs UDP vs QUIC** (consensus-specs rationale): QUIC "offers stream-level flow control (thus removing head-of-line blocking), 0-RTT connection establishment, and endpoint migration ... UDP also has better NAT traversal properties than TCP"; and "Provided that we use the same port numbers and encryption mechanisms as HTTP/3, our traffic may be indistinguishable from standard web traffic". On 2026-07-06 PR #5330 made QUIC "the primary transport", with TCP "retained as a fallback" (current text still says "All implementations MUST support the QUIC (UDP) libp2p transport and the TCP libp2p transport"; the PR description says TCP was downgraded to SHOULD - see section 9). Multiplexing: mplex "does not support stream-level congestion control and is subject to head-of-line blocking"; yamux has per-stream flow control; QUIC needs neither.
- **Handshake families**: (1) **ECIES** (RLPx on the EL: secp256k1 ECIES auth/ack, then AES-CTR + keccak MACs; see the EL networking notes, `raw/el-networking/devp2p/rlpx.md`); (2) **Noise** (CL TCP: libp2p-noise `XX` with secp256k1 identities; spec rationale: "Noise handshakes are lightweight and simple to understand, and are used in major cryptographic-centric projects like WireGuard, I2P, and Lightning"); SecIO rejected because "it requires several round trips to be sound, and doesn't support early data (0-RTT data)"; (3) **TLS 1.3** inside QUIC (libp2p TLS spec: self-signed certificate carrying the libp2p key). Other systems: Aptos Noise `IK` (responder static key known in advance from the on-chain validator set), CometBFT a custom Station-to-Station (X25519, ChaCha20-Poly1305, Merlin transcript, Ed25519 signature), Avalanche TLS with node ID = hash of the staking certificate, Bitcoin BIP324 unauthenticated ElligatorSwift-encoded ECDH with ChaCha20-Poly1305 and a pseudorandom bytestream.

### 3.14 Bitcoin

- **Peer discovery without a DHT**: DNS seeds plus `addr`/`addrv2` gossip (BIP155 adds Tor v3, I2P, CJDNS addresses; `raw/p2p-foundations/btc_bip155.md`) into a local address manager. Heilman et al. 2015 showed eclipse attacks on that address manager and proposed the countermeasures (secret-keyed bucketing, test-before-evict, anchors) that Marcus et al. later recommended for Ethereum (CM3). Connection counts used in the Erlay and gossipsub papers: "Private nodes [Max inbound: 0, Max outbound: 8]", "Public nodes [Max inbound: 125, Max outbound: 8]" (`btc_erlay_paper.md`, 2019). Current Bitcoin Core numbers (8 full-relay + 2 block-relay-only outbound) were not re-verified (section 9).
- **Transaction relay**: `inv` (hash) -> `getdata` -> `tx`, with randomised (Poisson) announcement delays against origin inference; Erlay: "Instead of using T_oi = 2 seconds for outbound connections and T_ii = 5 seconds for inbound, Erlay uses T_oi = 1 seconds for outbound". Cost: "Half of the total bandwidth needed to operate a Bitcoin node is currently used to just announce transactions"; at 24 outbound connections tx relay would "exceed 50GB/month".
- **Erlay (BIP330, Draft)**: low-fanout flooding (outbound links only) plus periodic reconciliation with minisketch. Paper: "reduces the bandwidth consumption by 40% assuming current connectivity", "reduces the bandwidth used to announce transactions by 84%", keeps bandwidth "almost constant as the connectivity increases"; latency "increases ... from 3.15s to 5.75s" (2.6 s) to reach all nodes in simulation. Rationale (BIP330): "Increasing the connectivity of the network makes the network more robust to partitioning attacks".
- **Compact blocks (BIP152, Deployed, 2016)**: messages `sendcmpct`, `cmpctblock`, `getblocktxn`, `blocktxn`; 6-byte short IDs = SipHash-2-4 of txid keyed from the header and a nonce, top 2 bytes dropped; coinbase prefilled (prefilled txs SHOULD be <= 10 KB). High-bandwidth mode to up to 3 peers ("Nodes MUST NOT send such sendcmpct messages to more than three peers"), chosen by recent block-delivery performance, gives 0.5 RTT when the mempool has every tx, 1.5 RTT with a `getblocktxn` round; low-bandwidth mode 1.5 RTT / 2.5 RTT. Motivation: block relay spikes cause "buffer bloat [that] can make consumer-grade internet connections temporarily unusable"; latency reduction was explicitly "not" the goal but a side effect. Compact blocks also allow relaying before full validation in high-bandwidth mode (header PoW checked).
- **FIBRE** (Fast Internet Bitcoin Relay Engine, Corallo): UDP + forward error correction over a curated relay network; not re-read (section 9).
- **BIP324 v2 transport (Deployed; replaces BIP151)**: "opportunistic encryption, a mild bandwidth reduction, and the ability to negotiate upgrades". Motivation, verbatim: a "global passive attacker eavesdropping on all Bitcoin P2P connections can trivially identify the source and timing of a transaction"; unauthenticated connections "can be tampered with at a low cost"; the v1 protocol "is self-revealing ... connections start with a fixed sequence of magic bytes". Design choices: **no authentication** ("Due to Bitcoin's permissionless nature, authentication will always be restricted to specific scenarios"; a session ID allows later channel binding), **pseudorandom bytestream** (ElligatorSwift-encoded x-coordinates, encrypted length), **why not Tor/I2P** (separate address space "with a very low cost per address making eclipse attacks cheaper"), **why not TLS or Noise** (no modular separation of authentication, no pseudorandom bytestream, no secp256k1, stream rather than packet interface). Goals include forward secrecy, shapable bytestream, and "Upgradability: ... authentication, PQC handshake upgrade, etc. in the future". Packet AEAD: ChaCha20-Poly1305 with rekeying (FSChaCha20Poly1305).
- **Propagation measurement**: Decker & Wattenhofer 2013 (IEEE P2P) measured block propagation in Bitcoin and its relation to forks (paper downloaded; numbers not transcribed, section 9).

### 3.15 Solana

- **Turbine** (`agave/turbine/src/cluster_nodes.rs`, `shred/wire-format/src/constants.rs`, master branch fetched 2026-11-18): the leader splits each slot's data into shreds of at most `PACKET_DATA_SIZE` (1232-byte UDP payload) grouped in FEC sets of `DATA_SHREDS_PER_FEC_BLOCK = 32` data and 32 coding shreds (Reed-Solomon), authenticated by a Merkle root signed by the leader (Merkle shreds, proof length log2(64) = 6 entries). For every shred, all TVU peers are shuffled with a **stake-weighted** shuffle seeded by `turbine_rng(leader, shred)` (ChaCha8 seeded from slot leader ID, slot, shred index and type, per Anza docs); the leader sends the shred to the root, which sends to layer 1 of `DATA_PLANE_FANOUT = 200` nodes, each of which retransmits to up to 200 nodes of the next layer; `MAX_NUM_TURBINE_HOPS = 4`. "The shuffle is biased towards higher staked nodes, allowing heavier votes to come back to the leader first." Unstaked nodes' position "is not deterministic". Anza docs FEC example: at 15% packet loss a 16:16 scheme gives block success ~0.42, 32:32 ~0.99 (https://docs.anza.xyz/consensus/turbine-block-propagation).
- **Gulf Stream / leader-known forwarding**: transactions are sent directly to the current and upcoming leaders (leader schedule known in advance), not gossiped through a mempool. **QUIC for TPU** plus **stake-weighted QoS** after the 2022 outages: the Foundation's April 30, 2022 outage report lists QUIC, stake-weighted QoS and fee priority as fixes; "a node with 0.5% stake will have the right to transmit at least 0.5% of the packets to the leader"; QUIC live on most mainnet validators by October 2022 (both from search snippets of solana.com, section 9).
- **Alpenglow / Rotor** (Anza blog, 2025-05-19, Kniep, Sliwinski, Wattenhofer): "Rotor features a single layer of relay nodes, as opposed to the multi-layer tree of Turbine"; "each block is erasure-coded into many smaller pieces"; "Rotor utilizes the bandwidth of participating nodes proportionally to their stake ... total available bandwidth is used asymptotically optimally"; "the delay in information dispersal is dominated by network latency"; finality "about 150 ms (median)", sometimes 100 ms, simulated with mainnet stake distribution; "20+20" resilience (20% adversarial + 20% non-responsive stake). SIMD-0326 (Votor) passed governance in Sept 2025 (98.27% of participating stake, per search snippet); mainnet status conflicting (section 9).

### 3.16 Monad RaptorCast

From the official docs (`raw/p2p-foundations/monad_raptorcast_summary.md`): Raptor-code variant of RFC 5053; redundancy factor currently 2.5 (example: 20% loss + 33% faulty -> ~87% extra); MTU 1480, ~1220 bytes payload per chunk; a 2 MB block = 1,640 source chunks, ~4,100 encoded. Two-level tree: leader -> every validator (chunks assigned proportionally to stake) -> every other validator; full nodes served by a second tree rooted at each validator with equal shares. Every chunk is authenticated (one signature per Merkle root over a chunk range); indices limited to 7K. Delivery guaranteed if 2/3 of stake is honest and online; worst-case latency ~2x the longest one-way latency; UDP, one chunk per packet, no retransmission. Rationale: leader upload bandwidth and avoiding multi-hop Byzantine loss.

### 3.17 Permissioned-membership meshes and other designs

- **Aptos** (`raw/p2p-foundations/aptos_network_readme.md`): TCP + Noise IK; "Validators will only allow connections from other validators. Their identity and public key information is provided by the validator-set-discovery protocol ... connects directly to all other validators in order to maintain a full-mesh network"; Validator Full Nodes and Public Full Nodes form separate networks; "This approach should scale up to a few hundred validators before requiring partial membership views, sophisticated failure detectors, or network overlays."
- **CometBFT** (`cometbft_peer.md`, `cometbft_node_types.md`): TCP; Station-to-Station handshake (X25519, ChaCha20-Poly1305 in 1400-byte frames, Merlin transcript added after malleability attacks on <= 0.32; "only the dialer can authenticate the identity of the peer"); peer ID = address of public key; seeds and PEX; validators "should not accept incoming connections" and should sit behind **sentry nodes** that "do not report the validator node's address in the PEX".
- **Avalanche** (`avalanche_network_readme.md`): "All connections are authenticated using TLS. However, there is no reliance on any certificate authorities"; peer identity = leaf-certificate public key; PeerList gossip with Bloom-filter `GetPeerList` sent periodically "to a randomly selected Primary Network validator", salted to prevent griefing.
- **Polkadot** (`polkadot_grid_topology.md`): for approval/statement distribution validators are arranged in a 2-D grid per session: a producer sends to row and column neighbours, a receiver forwards along the other axis, giving "2 unique paths for every validator to reach every other validator in at most 2 hops", plus forwarding to 8 random peers "in case the grid topology isn't working or is being attacked". Requires a known, authenticated validator set (authority discovery).
- **Near** (`near_network.md`, which states it is "somewhat outdated"): a routing table of signed edges maintained by `RoutingTableActor`/`EdgeValidatorActor`; messages can be routed to a target account across hops. TIER1 direct validator connections not confirmed from a primary source here (section 9).
- **Filecoin**: gossipsub v1.1 was co-designed for Filecoin and Ethereum (paper title and 6 s block deadline).
- **Celestia**: light nodes sample shares of a 2-D Reed-Solomon extended data square over libp2p; share exchange evolved from Bitswap/IPLD to custom `shrex` request/response protocols (`shrex/nd` for namespaced data, `shrex/eds` for whole squares), then "Shwap" and a unified shrex (celestia-node release notes v0.20.2 and v0.26.1-mocha, via search snippets; section 9).

### 3.18 Ethereum's networking requirements as stated in primary sources

- **Permissionless, equal-footing nodes**: discv5: "For discovery to work, all nodes must be able to communicate with each other on equal footing" and "the node discovery protocol mandates a single wire protocol to be implemented by everyone" (`devp2p_discv5_discv5-rationale.md`). gossipsub paper: "open blockchain networks ... are 'permissionless' with no central control ... The network is an open, unstructured peer-to-peer (P2P) network and can be joined by any node that claims to run the protocol."
- **Consumer hardware and links**: EIP-7870 sets the benchmark targets (attester 50/25 Mbps down/up, local block builder 100/50, full node 50/15; "Minimum tested: 15 Mbps" from ethPandaOps simulations "where 40% of the network had Gigabit connections and the other 60% had 15 Mbps upload"), and says "benchmarks and decision-making will be made with respect to these recommendations" and that "future EIPs include an assessment of their impact on these hardware recommendations". The deanonymisation paper summarises the constraint: "it is not feasible for every validator to vote ... in every slot or to broadcast each attestation to all nodes ... to enable solo stakers to run their own nodes", and calls extra costs for solo stakers "against the ethos of Ethereum".
- **Many implementations / avoid ossification**: consensus-specs: "Hardcoding design decisions leads to ossification ... Modeling for upgradeability and dynamic transport selection from the get-go lays the foundation for a future-proof stack"; topics carry an encoding suffix "For future extensibility"; all clients must use the same topic because translating relayers would cause "network fragmentation".
- **No stake-weighted networking**: Ethereum's gossip has no stake input. Peer scores are local and behavioural (gossipsub v1.1); the only stake-derived gating is in message validation (e.g. aggregator selection proofs: "without some sort of proof of selection as an aggregator, the global channel can trivially be spammed", phase0 rationale). Contrast Solana (stake-weighted shuffle, stake-weighted QoS), Monad (chunks proportional to stake), Alpenglow (relays by stake), Aptos/Polkadot (membership by validator set).
- **Validator and proposer privacy**: `StrictNoSign` exists to avoid exposing "origin of sender (`from`)"; the 2024 paper shows attestation subnet mechanics still leak; secret leader election is the long-standing remedy discussed (Whisk/SSLE, not shipped).
- **Censorship resistance**: QUIC on HTTP/3 ports "has the potential to award us censorship resistance against deep packet inspection for free"; discv5 goal 1.1.8 "avoid inclusion of obvious markers to prevent naive blocking".

## 4. Decision records

Each record is phrased as a comparison: Ethereum chose X; system Y chose Z.

### DR-1 Discovery: Kademlia-structured discv4/discv5 vs Bitcoin's unstructured addrman

- *Decision*: Ethereum uses a Kademlia table (k = 16, 256 log-distance buckets) for peer discovery on both layers; Bitcoin uses DNS seeds + addr gossip into a secret-keyed address manager.
- *Options considered*: libp2p kad-dht (rejected for CL: content routing/storage "irrelevant"); random-sampling only (discv5 rationale "Why Not Use Only Random Sampling?" - needed for topic discovery); Bitcoin-style addrman (recommended by Henningsen et al.); S/Kademlia crypto puzzles (rejected: phones, arms race).
- *Why*: Kademlia gives enumeration and random walks of the whole network, a notion of "regions of address space" needed for topic discovery, and one simple protocol (discv5 rationale). The geth developers kept the public distance metric "so that it available for use in future versions of the Ethereum protocol" (Marcus et al.).
- *Consequences*: Public, predictable bucket placement enabled two-host eclipse attacks (2018: one IP each; 2019: two /24s). Fixes were IP-diversity limits (2 per bucket and 10 per table per /24), inbound caps, 50 peers, uniform random selection, 30 s same-IP inbound throttle, clock-independent replay protection in discv5. Bitcoin's addrman avoids the predictable-placement class but has its own eclipse history (Heilman 2015) and no capability-based search. Gains for Ethereum: subnet/capability search via ENR fields (`attnets`, `syncnets`, `cgc` custody), shared EL+CL discovery network (larger network "enhances resilience" per consensus-specs). Losses: an attack surface that needed repeated patching and depends on IPv4 scarcity.
- *Status*: shipped (discv4 since 2015, discv5 on CL since 2020, EL migrating).

### DR-2 Dissemination: gossipsub mesh (D = 8) vs flooding (Bitcoin) vs sqrt(N) push (ETH1 devp2p) vs trees (Solana Turbine)

- *Decision*: CL uses gossipsub v1.1 with D = 8, D_low 6, D_high 12, heartbeat 0.7 s.
- *Options considered*: floodsub; ETH1 devp2p "send full block to sqrt(peers), announce to the rest"; episub/Plumtree trees; Bitcoin-style flooding with 133 connections; Turbine-style stake-weighted trees.
- *Why*: phase0 rationale: a fully connected mesh "scales poorly (O(n^2))"; parameters from the Protocol Labs evaluation. Measured (2020 testbed): under a 20:1 Sybil connection ratio gossipsub v1.1 kept p99 141-205 ms with zero loss, while ETH1's sqrt(N) scheme had p99 8 s (eclipse) and Bitcoin flooding p99 3 s with 1.8M-3.2M duplicates vs 153k-223k for gossipsub (corrected 2026-11-19 by the reviewer of Chapter 5: the 230k figure in that evaluation belongs to the eth/1 square-root scheme; also, the phase0 specification cites the evaluation only for the heartbeat, not for all parameters - the paper's own default table has D = 8, 6, 12).
- *Consequences*: D = 4 -> 8 -> 16 trades 245 -> 185 -> 161 ms max latency for 100k -> 227k -> 480k duplicates. Each hop forwards the whole message, so large messages pay "latency + size/bandwidth" per hop (6-7 hops in potuz's simulation); this is what later drove IDONTWANT (v1.2), partial messages, and RLNC/erasure-coded broadcast research. A Turbine-style tree would cut duplicates to near zero and hops to <= 4 but needs a stake-weighted, globally known node ordering and per-shred leader authentication - incompatible with unstaked, privacy-seeking home nodes (DR-4).
- *Status*: shipped (phase0, 2020); v1.2 IDONTWANT in clients; partial messages and coded broadcast under research.

### DR-3 Gossip security: local behavioural peer scoring vs stake-weighted QoS (Solana) vs membership-gated meshes (Aptos, Polkadot)

- *Decision*: Ethereum protects gossip with locally computed scores (P1-P7), flood publishing, outbound quotas, opportunistic grafting, plus application validation (e.g. aggregator selection proofs, slot-range checks with `MAXIMUM_GOSSIP_CLOCK_DISPARITY`).
- *Options considered*: stake-based admission (Solana stake-weighted QoS: 0.5% stake -> at least 0.5% of packets to the leader); validator-only full mesh with Noise IK (Aptos: "scale up to a few hundred validators"); sentries (CometBFT); grid over a known validator set (Polkadot).
- *Why*: Ethereum's nodes are not validators by default, validators do not want their IP linked to their key, and ~1M validator keys cannot form a mesh. Scoring needs no identity.
- *Consequences*: scoring must be tuned per topic and has known gaps (cold boot needs bootstrapper trust, `AcceptPXThreshold`); Sybil cost is bounded by IP diversity (P6) rather than stake. Stake-weighted schemes give strong spam resistance to the leader path but make networking capacity a function of stake (centralising) and require knowing who the stakers are on the network layer (deanonymising).
- *Status*: shipped; scoring parameters set per client.

### DR-4 Leader path: no known-leader forwarding vs Gulf Stream

- *Decision*: Ethereum transactions go through a public mempool gossip (EL `eth` protocol), blocks are gossiped by the proposer; there is no direct-to-leader transaction path. Proposer duties are known one epoch ahead (and validator indices are public), but proposer IPs are meant to be unknown.
- *Options considered*: Solana Gulf Stream (forward to known upcoming leaders); private orderflow (de facto via MEV-Boost builders); secret leader election (Whisk/SSLE).
- *Why*: a direct-to-leader path requires the leader's network address to be known, turning the leader into a DoS target; Heimbach et al. show even attestation mechanics leak IPs (>15% of validators located with 4 nodes in 3 days).
- *Consequences*: Ethereum pays mempool gossip bandwidth and slower inclusion; Solana gains latency but accepted QUIC + stake-weighted QoS after outages (2022). Private orderflow to builders has partly recreated a leader-known path off-protocol.
- *Status*: shipped design; SSLE proposed, not scheduled.

### DR-5 Attestation subnets: fixed 2 backbone subnets per node vs per-validator subscriptions vs all subnets

- *Decision*: since the attnets revamp each node subscribes to 2 long-lived subnets derived from its node ID, independent of how many validators it runs (`cs-pr-3312-attnets-revamp.md`).
- *Options considered*: earlier per-validator random subscriptions (leaked validator counts: "one could estimate lower bounds for how many validators were on a node ... average of 12K nodes ... with 5-6K running at least one validator", cited in Heimbach et al.); subscribe to all 64 (defeats deanonymisation but costs bandwidth).
- *Why*: stability of subnet meshes and lower load.
- *Consequences*: the 2-backbone rule makes a node's own attestations on other subnets stand out, enabling the 2024 deanonymisation. Mitigations cost bandwidth (more subnets) or operational effort (extra nodes, peering).
- *Status*: shipped; privacy issue open.

### DR-6 Transport encryption: authenticated Noise/TLS with persistent node keys vs Bitcoin's unauthenticated BIP324

- *Decision*: Ethereum authenticates every connection to a persistent node key (RLPx ECIES on EL, Noise XX secp256k1 on CL TCP, TLS 1.3 in QUIC).
- *Options considered*: SecIO (rejected: round trips, no 0-RTT, "not considered secure"); plaintext; BIP324-style opportunistic unauthenticated encryption.
- *Why*: Ethereum's peer identity (ENR node ID) is used in discovery and peer scoring; QUIC brings TLS 1.3 natively; Noise has formal analyses.
- *Consequences*: Ethereum gets peer authentication and per-peer scoring but its handshakes are recognisable (fixed RLPx/multistream patterns; discv5 only obfuscates headers); BIP324 trades authentication for a pseudorandom, shapable bytestream and explicitly reserves an upgrade path for a "PQC handshake upgrade". Both families rely on ECDH today, so both need PQ KEMs; persistent identity keys add signatures to Ethereum's PQ work.
- *Status*: shipped; QUIC primary on CL since PR #5330 (merged 2026-07-06).

### DR-7 Announcements: flood hashes (Ethereum EL, Bitcoin today) vs set reconciliation (Erlay)

- *Decision*: Ethereum EL announces transaction hashes to peers and pulls bodies (`NewPooledTransactionHashes`/`GetPooledTransactions`); no reconciliation.
- *Options considered*: Erlay-style low-fanout flooding + minisketch reconciliation; rateless IBLT.
- *Why/Consequences*: Bitcoin numbers show what is at stake: announcements are half of node bandwidth; Erlay saves 40% total (84% of announcement bandwidth) for +2.6 s latency (3.15 -> 5.75 s). Ethereum's 12 s slots and builder competition make +2.6 s latency costly for transactions, but the same idea is attractive for blob/column availability exchange and state sync (rateless IBLT reports 4.4x lower communication for Ethereum state sync).
- *Status*: not adopted in Ethereum; BIP330 still Draft.

### DR-8 Block relay: full-object gossip vs compact blocks (Bitcoin) vs erasure-coded relay (Solana, Monad, Ethereum research)

- *Decision*: CL gossips full SSZ-snappy blocks (rationale: "Entire objects should be sent to get the greatest propagation speeds. If only hashes are sent, then block and attestation propagation is dependent on recursive requests"); blobs since Fulu go as erasure-coded columns (PeerDAS) and the EL `engine_getBlobs` lets nodes reuse mempool blobs.
- *Options considered*: BIP152-style compact blocks referencing mempool txs (0.5 RTT best case); Turbine (32+32 RS shreds, fanout 200, <= 4 hops); RaptorCast (2.5x Raptor, two hops via validators by stake); RLNC (5% bandwidth, 57% hops in theory).
- *Why*: (argument of these notes, not a sourced statement) 95% of blocks in the 2026 ethPandaOps window were MEV-Boost blocks, which can carry private orderflow absent from peers' mempools, so compact-block reconstruction would hit less often than in Bitcoin; meanwhile ethPandaOps shows gossip dispersion is only 104-348 ms median, with release timing dominating time-to-node.
- *Consequences*: full-object gossip costs duplicates (mitigated by IDONTWANT) and per-hop full transfer; coded schemes from Solana/Monad assume a known, stake-weighted relay set. Ethereum's coded-broadcast research (RLNC, ethp2p) tries to get coding gains without stake weighting, at the cost of per-chunk authentication.
- *Status*: full-object gossip shipped; PeerDAS columns shipped (Fulu); coded block broadcast proposed/research.

### DR-9 Reachability: "MUST be publicly dialable" vs relays/hole punching

- *Decision*: CL spec requires public listening endpoints and does not use circuit relay, AutoNAT or AutoRelay ("will be specifically re-examined soon").
- *Options considered*: libp2p Circuit Relay v2 + DCUtR + AutoNAT; UPnP.
- *Why*: relays are "expensive to scale and maintain" and add trust/latency; discovery assumes equal footing.
- *Consequences*: NATed nodes are outbound-only; roughly half of nodes seen in discv5 were not reachable in the 2024 crawl (16.5K IPs/day seen vs 8.1K reachable). Reachable nodes carry the inbound load.
- *Status*: shipped as written; re-examination open.

### DR-10 Data availability networking: subnet gossip + req/resp (PeerDAS) vs Celestia's sampling over request/response

- *Decision*: Ethereum distributes columns by gossip subnets with custody groups and samples via req/resp; Celestia light nodes sample shares of a 2-D RS square over request/response protocols (Bitswap, later shrex/shwap).
- *Consequences*: covered in the PeerDAS notes; here only the contrast: Celestia's light-node sampling depends on enough honest sampling light nodes and on full nodes serving shares, while Ethereum pushes columns to custodians first. Celestia details here rest on release notes (section 9).
- *Status*: both shipped.

## 5. Numbers worth quoting

| Number | Context | Source, date |
|---|---|---|
| k = 20, α = 3, 160-bit IDs | original Kademlia | Maymounkov & Mazieres 2002 |
| k = 16, 256 buckets, α typically 3, 1280-byte packets | Ethereum discv4/discv5 | devp2p specs |
| 2 per bucket, 10 per table per /24 | geth 1.8.0 IP limits | Marcus et al. 2018; discv5 rationale |
| 25 -> 50 peers; outbound = maxpeers/3 (8 -> 16) | geth 1.9.0 after False Friends | Henningsen et al. 2019 |
| 168 nodes | expected table occupancy after inserting 25,000 nodes (Aug 2017 network) | Marcus et al. 2018 |
| 272 crafted IDs in < 15 min on a laptop; 2 hosts | table-poisoning eclipse | Marcus et al. 2018 |
| 5×10^6 IDs in 2.5 min (4 threads), 35,000 keys/s | false friends pre-computation | Henningsen et al. 2019 |
| 45/50 eclipses within 24 h; 75% in ~60 min | restarted geth victims | Henningsen et al. 2019 |
| 95% of connections > 60 s last < 5.5 days | geth connection churn | Henningsen et al. 2019 |
| (3/4)^3 = 0.421875 | probability of missing gossip with GossipFactor 0.25 over 3 rounds | gossipsub v1.1 spec |
| p99 141 ms, max 178 ms, 0 loss | gossipsub v1.1 under network-wide eclipse, 1000 honest + 4000 Sybil | Vyzovitis et al. 2020 |
| p99 8 s; >11 s | ETH1 sqrt(N) under the same attack | same |
| 153k vs 1.8M duplicates | gossipsub vs Bitcoin flooding, cold boot | same |
| D 4/8/16/32 -> p99 175/139/117/113 ms, duplicates 100k/227k/480k/995k | degree sensitivity | same |
| > 15% of validators located; 4 nodes, 3 days, ~700 GB | deanonymisation, 2024-05-07..10 | Heimbach et al. 2024/2025 |
| 8,941 reachable IPs (lower bound); 16.5K IPs/day seen | CL network size, May 2024 | same |
| ~90% of located validators on cloud; ~50% of peers on residential ISPs | hosting | same |
| 19,000+ validators on a single peer | concentration | same |
| 8,115 CL nodes; 9,546 EL nodes | ProbeLab crawl, 2026-11-17 | probelab.io/ethereum |
| p50 1.9 s, p99.9 3.8 s, 99.94% < 4 s | block arrival after slot start, mainnet 2026-02-05 | ethPandaOps 2026-02-06 |
| median 104-348 ms, p99 427-1248 ms | gossip dispersion after first sighting, 9-238 KB blocks, 2026-04-25..05-02 | ethPandaOps 2026-05-06 |
| p50 ≈ 132 + 0.93·KB ms; p99 ≈ 655 + 3.66·KB ms | fitted dispersion vs size | same |
| 95% | share of MEV-Boost blocks in that window | same |
| 0.0065 ETH/s | marginal value of delaying a proposal | Schwarz-Schilling et al. 2023 |
| signedAt median 774 ms | proposer signing time after slot start (ultra sound relay data, 2023) | same |
| 50/15, 50/25, 100/50 Mbps | EIP-7870 full node / attester / local builder down/up | EIP-7870 (created 2025-01-26) |
| 15 Mbps | minimum tested upload (60% of simulated network) | EIP-7870 |
| 5% bandwidth, 57% hops; 26 ms / 2.6 ms / 1.4 ms | RLNC theory and PoC costs | potuz, ethresear.ch 21370, 2025-01-07 |
| 6-7 hops to 99% | gossipsub simulation (D = 8 / 6) | same |
| 40% total, 84% announcement bandwidth saved; +2.6 s (3.15 -> 5.75 s) | Erlay | Naumenko et al. 2019 |
| > 50 GB/month | Bitcoin tx relay at 24 outbound connections | same |
| 6-byte short IDs; HB mode to <= 3 peers; 0.5 / 1.5 / 2.5 RTT | BIP152 | BIP152 |
| 3-4x lower communication; 4.4x lower communication, 5.6x faster for Ethereum state sync | Rateless IBLT | Yang et al. SIGCOMM 2024 |
| 32 + 32 shreds per FEC set; fanout 200; max 4 hops; 1232-byte packets | Solana Turbine | agave master, 2026-11-18 |
| 16:16 -> 0.42, 32:32 -> 0.99 block success at 15% loss | Turbine FEC example | Anza docs |
| 0.5% stake -> >= 0.5% of leader packets | stake-weighted QoS | Solana Foundation 2022 (snippet) |
| ~150 ms median finality (100 ms best); 20+20 | Alpenglow simulation | Anza blog 2025-05-19 |
| 2.5x redundancy; 1,640 -> ~4,100 chunks for 2 MB; 1220 B per chunk | Monad RaptorCast | docs.monad.xyz |
| "a few hundred validators" | Aptos full-mesh scaling limit | aptos-core network README |
| 2 hops, 2 paths + 8 random peers | Polkadot grid topology | polkadot-sdk grid_topology.rs |

## 6. Open questions and live debates (late 2026)

- **Coded block broadcast without stake weighting**: RLNC (potuz 2025; homomorphic signatures 2026-02; "Wen fast payload broadcast? Segment, code, push, pull" ethresear.ch 25913, 2026-09-04) vs gossipsub partial messages vs Turbine/Rotor-style relays. Solana and Monad show coded relay works with a known stake-weighted relay set; whether a permissionless, privacy-preserving version keeps the gains is unsettled.
- **Validator privacy**: no shipped fix for the 2024 deanonymisation; options are more backbone subnets (affordable after consolidation), multi-node setups, peering, SSLE. Interacts with faster slots (less room for Dandelion-style delays).
- **Timing games vs faster propagation**: shaving gossip latency can be absorbed by proposers waiting longer (0.0065 ETH/s in 2023); deadline and fork-choice design (e.g. ePBS, shorter slots) decides who captures saved milliseconds.
- **NAT and reachability**: the CL spec still says relay/AutoNAT use "will be specifically re-examined soon"; about half of discv5-visible nodes are unreachable.
- **Discovery hardening**: discv5 topic discovery (TopDisc) is specified in the rationale but not deployed; ENR-field-based subnet search is what is used. Discovery's Sybil resistance still rests on IPv4 scarcity.
- **QUIC as primary**: merged 2026-07-06; TCP status (MUST vs SHOULD) and mplex deprecation (PR #3866 still open) are being cleaned up.
- **Set reconciliation for blobs/columns and mempool** (rateless IBLT, minisketch): not on Ethereum's roadmap as a spec item; appears in research.
- **PQ**: every handshake family here (ECIES, Noise, TLS 1.3, BIP324) is ECDH-based; BIP324 explicitly reserves a "PQC handshake upgrade"; for Ethereum see the PQ transport notes.

## 7. Terms

- **Overlay**: logical peer graph above IP. **Structured overlay / DHT**: overlay where IDs determine neighbours and routing (Kademlia). **Unstructured overlay**: random neighbours, flooding/gossip.
- **XOR metric**: distance d(x,y) = x XOR y as an integer. **logdistance**: position of the highest differing bit, used as bucket index.
- **k-bucket**: list of up to k contacts at a given distance range, least-recently-seen first. **α**: lookup concurrency.
- **Sybil attack**: creating many identities cheaply. **Eclipse attack**: monopolising all of a victim's connections so it sees only attacker data.
- **Crypto puzzle (S/Kademlia)**: proof-of-work required to mint a node ID. **Disjoint-path lookup**: parallel lookups that share no intermediate nodes.
- **Push / pull / push-pull**: sender-initiated, receiver-initiated, or both, transfer of updates. **Anti-entropy**: periodic full comparison between random pairs. **Rumor mongering**: push until the rumor seems old.
- **Fanout**: number of peers a node forwards to. **RMR, LDH**: Plumtree metrics for redundancy and hop count.
- **Plumtree**: eager-push tree plus lazy-push repair. **HyParView**: active/passive partial-view membership. **episub**: libp2p draft combining them.
- **floodsub / gossipsub (meshsub)**: libp2p pubsub by flooding / by bounded mesh plus gossip. **GRAFT/PRUNE/IHAVE/IWANT/IDONTWANT**: gossipsub control messages. **Flood publishing, opportunistic grafting, outbound mesh quota (D_out), PX (peer exchange), backoff**: v1.1 defences. **Peer score P1-P7**: behavioural score components.
- **Cold boot, covert flash, attack at dawn**: gossipsub attack scenarios where Sybils join at bootstrap, behave until striking, or target joining nodes.
- **Backbone subnet**: one of `SUBNETS_PER_NODE` = 2 long-lived attestation subnets a node relays. **Fanout (gossipsub)**: peers used to publish on a topic one is not subscribed to.
- **Timing game**: delaying a block proposal within protocol deadlines to capture more MEV.
- **Set reconciliation**: computing the symmetric difference of two sets with traffic proportional to its size. **IBLT**: invertible Bloom lookup table. **PinSketch/minisketch**: BCH-based sketches decoding up to capacity c. **Rateless IBLT**: IBLT stream that needs no prior difference estimate.
- **Reed-Solomon**: MDS erasure code. **Fountain (LT/Raptor/RaptorQ) codes**: rateless codes. **RLNC**: random linear network coding, where relays recode without decoding. **FEC set / shred**: Solana's erasure-coding group and packet unit.
- **Compact block**: block announcement carrying short tx IDs (BIP152). **Erlay**: Bitcoin relay with low-fanout flooding plus reconciliation. **BIP324**: Bitcoin v2 encrypted transport. **ElligatorSwift**: encoding making curve points look random.
- **Turbine**: Solana stake-weighted, per-shred randomised broadcast tree. **Gulf Stream**: forwarding txs to known upcoming leaders. **Stake-weighted QoS**: per-stake share of leader ingress. **Rotor**: Alpenglow's single-layer relay dissemination. **RaptorCast**: Monad's two-hop Raptor-coded broadcast.
- **Sentry node**: CometBFT proxy hiding a validator. **Noise IK/XX**: Noise handshake patterns with responder key known in advance / exchanged in the handshake. **STS**: Station-to-Station handshake.
- **DCUtR**: libp2p hole punching coordinated over a relay connection. **AutoNAT**: reachability test by remote dial-back. **Circuit relay**: relayed libp2p connection.
- **Head-of-line blocking**: a lost packet stalling unrelated streams on one ordered byte stream (TCP); QUIC avoids it per stream.

## 8. Sources

### Specs and EIPs
- consensus-specs `specs/phase0/p2p-interface.md` (clone 2ea9d96, 2026-11-17), https://github.com/ethereum/consensus-specs - gossip parameters, transport, design rationale (QUIC, Noise, discv5, gossip).
- consensus-specs PR #5330 "Mandate QUIC as primary transport" (merged 2026-07-06), `raw/discord-cl-networking/cs-pr-5330.md`; PR #3866 "Deprecate mplex" (open), `cs-pr-3866.md`.
- libp2p specs (clone c750236, 2026-10-09): `pubsub/gossipsub/gossipsub-v1.0.md`, `-v1.1.md`, `-v1.2.md` (r2 2026-08-30), `-v1.3.md` (r0 2025-06-23), `partial-messages.md`, `episub.md` (r1 2018-06-28), `relay/DCUtR.md`, `autonat/` - protocol mechanics and defaults.
- devp2p: discv4, discv5 theory/wire/rationale (`raw/discord-discovery-sync/`) - Kademlia constants, Sybil/eclipse guidance, why UDP, why Kademlia.
- EIP-7870 Hardware and Bandwidth Recommendations (Living, created 2025-01-26), `raw/p2p-foundations/eip-7870.md`.
- BIP152 (Deployed), BIP155, BIP324 (Deployed), BIP330 (Draft): `raw/p2p-foundations/btc_bip*.md`.

### Repositories
- anza-xyz/agave `turbine/src/cluster_nodes.rs`, `shred/wire-format/src/constants.rs`, `ledger/src/shred.rs` (master, fetched 2026-11-18) - Turbine constants.
- sipa/minisketch README - PinSketch performance vs IBLT.
- aptos-core `network/README.md`; cometbft `spec/p2p/legacy-docs/peer.md`, `node.md`; avalanchego `network/README.md`; polkadot-sdk `grid_topology.rs`; nearcore `docs/architecture/network.md` - copies in `raw/p2p-foundations/`.

### Forum posts
- potuz, "Faster block/blob propagation in Ethereum", https://ethresear.ch/t/21370 (2025-01-07) - RLNC numbers; `raw/p2p-foundations/er_21370_rlnc_faster_block_propagation.md`.
- ethresear.ch 25913 "Wen fast payload broadcast? Segment, code, push, pull, and everything in between" (2026-09-04); 24072 "Linearly-homomorphic signatures for RLNC" (2026-02-06) - titles only here; covered by the ethp2p notes.

### Papers
- Maymounkov & Mazieres 2002, Kademlia - `paper_kademlia2002.md`.
- Baumgart & Mies 2007, S/Kademlia - `paper_skademlia2007.md`.
- Demers et al. 1987, Epidemic algorithms - `paper_demers1987_epidemic.md`.
- Leitao, Pereira, Rodrigues 2007, Plumtree and HyParView - `paper_plumtree_hyparview.md`.
- Marcus, Heilman, Goldberg 2018, Low-Resource Eclipse Attacks on Ethereum's P2P Network (ePrint 2018/236) - `attack_marcus2018_eclipse_ethereum.md`.
- Henningsen et al. 2019, Eclipsing Ethereum Peers with False Friends (arXiv 1908.10141) - `attack_henningsen2019_false_friends.md`.
- Vyzovitis et al. 2020, GossipSub (arXiv 2007.02754) - `attack_gossipsub_v11_evaluation.md`.
- Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer 2024/2025, Deanonymizing Ethereum Validators (arXiv 2409.04366v2) - `attack_deanon_validators_2024.md`.
- Schwarz-Schilling et al. 2023, Time is Money (arXiv 2305.09032) - `attack_timing_games_2023.md`.
- Naumenko et al. 2019, Erlay (arXiv 1905.10518) - `btc_erlay_paper.md`.
- Yang, Gilad, Alizadeh 2024, Practical Rateless Set Reconciliation (SIGCOMM 2024, arXiv 2402.02668) - abstract only.
- Heilman et al. 2015, Eclipse Attacks on Bitcoin's P2P Network (USENIX Security) and Decker & Wattenhofer 2013 - downloaded to `_work/p2p-foundations/dl/`, not excerpted.

### Blog posts, docs and measurement reports
- ethPandaOps investigations: "Block Size vs. Propagation on Mainnet" (2026-05-06) and "Bimodal Aggregate Attestations" (2026-02-06) - `raw/p2p-foundations/ethpandaops_propagation_2026.md`.
- ProbeLab Ethereum overview, https://probelab.io/ethereum/ (snapshot 2026-11-17) - node counts.
- Anza, "Alpenglow: A new consensus for Solana" (2025-05-19), https://www.anza.xyz/blog/alpenglow-a-new-consensus-for-solana - Rotor description.
- Anza docs, Turbine block propagation, https://docs.anza.xyz/consensus/turbine-block-propagation - tree and FEC example.
- Monad docs, RaptorCast, https://docs.monad.xyz/monad-arch/consensus/raptorcast - `raw/p2p-foundations/monad_raptorcast_summary.md`.
- Solana Foundation, 04-30-22 outage report and October 2022 network performance report (search snippets only).

### Call notes / Discord
- Not used for this topic beyond the PR copies collected for the other notes.

## 9. Not verified

- **Title conflict**: the task brief calls the 2024 paper "... Has a Privacy Leak"; arXiv v2 (2025-02-01) is titled "... Has a Privacy Issue". Authors are Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer.
- **Marcus et al. inbound limit**: the extracted text reads "upper bound on incoming connections, which defaults to 13 maxpeers = 8" (a garbled fraction, most likely 1/3 maxpeers). Henningsen et al. instead describe geth as 8 outbound and 17 inbound of 25 (outbound = maxpeers/3). The two descriptions conflict on whether 8 is the inbound or the outbound cap; check geth 1.8.0 source (`p2p/server.go`, `dialRatio`).
- **QUIC/TCP requirement**: PR #5330 description says TCP was downgraded to SHOULD and mplex to MAY; the spec text in the 2026-11-17 clone says implementations "MUST support the QUIC (UDP) libp2p transport and the TCP libp2p transport" and "Clients that support the TCP transport MUST support mplex". Spec text wins; record the conflict.
- **Kermarrec/Massoulie/Ganesh fanout result** (fanout ln n + c -> reliability e^{-e^{-c}}) and **Karp et al. 2000** push-pull O(log n) rounds / O(n log log n) messages: from general knowledge, not re-read.
- **Solana**: QUIC/stake-weighted QoS facts and the 2022 outage figures rest on search snippets of solana.com; Alpenglow mainnet activation on 2026-10-21 (epoch 1064) rests on one Chainstack page that conflicts with earlier reports; Rotor's exact parameters (Γ, γ, relay sampling) were not read from the whitepaper (PDF not retrievable; v1.2 is a Google Drive link).
- **Bitcoin**: current Bitcoin Core outbound policy (8 full-relay + 2 block-relay-only, anchors) and whether Erlay has been merged into Bitcoin Core by late 2026 were not checked; BIP324 default-on release version not checked; FIBRE details and Decker & Wattenhofer numbers not transcribed.
- **S/Kademlia percentages**: success rates are only in figures; no numbers quoted.
- **Celestia**: shrex/shwap/Bitswap evolution rests on release-note snippets; the light-client honest-minority and selective-share-disclosure assumptions of Al-Bassam/Sonnino/Buterin 2018 were not re-read.
- **Near TIER1 / Sui / Filecoin details**: not verified from primary sources here.
- **Client distribution and geography percentages** (ProbeLab, Migalabs, ethernodes): fetched page showed only top entries (Lighthouse, Geth, United States) without percentages.
- **ethPandaOps node counts** for the 2026 investigations are not stated in the posts.
- The geth 1.8.0 release date is given as February 14, 2018 in the abstract and "February 18" elsewhere in the extracted text of Marcus et al.

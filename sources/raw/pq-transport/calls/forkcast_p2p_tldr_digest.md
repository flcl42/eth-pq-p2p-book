
## p2p/2026-05-20_001  (pm issue 2051, video https://www.youtube.com/watch?v=sxhosPIdzWM)
**P2P Networking #1 - May 20, 2026**
- [client_updates]
  - 00:11:47 Lighthouse: Gloas partial column support nearly complete; pending review
  - 00:33:10 Lighthouse plans to enable partial columns on Hoodi by default (mainnet off); release targeting June
  - 00:27:30 discv5: Besu lacks parallel stack support; Nethermind has it disabled on mainnet; Reth uses wrong port
- [networking_research]
  - 00:37:46 Raúl presented batched/pre-aggregating attestations at source proposal (EIP PR #11589) targeting Hegota
  - 00:44:14 Key mechanism: two-way seal binding prevents permutation attacks; eliminates need for new slashing conditions
  - 00:51:23 Worst-case spam bounded: each validator can act as batcher only once per committee per slot
  - 01:00:27 Post-quantum concern raised: BLS-specific benefits may not carry over; physical consolidation still needed long-term
- [blob_pool]
  - 00:15:03 GetBlobs V3 latency root cause suspected: MMAP/disk-paged values in Billy store (Geth); CPU profile needed to confirm
  - 00:23:37 Sparse blob pool: bitmap endianness ambiguity caused Nethermind and P2P implementation bugs; spec clarification PR merged
- DECISION: 00:34:09 Lighthouse will enable partial columns on Hoodi by default while keeping it disabled on mainnet
- ACTION_ITEM: 00:19:36 Run CPU profile on Geth node during devnet load test to diagnose GetBlobs latency (owner: Marco Munizaga / EthPandaOps)
- ACTION_ITEM: 01:06:11 Review batched attestations EIP PR #11589; cryptographers specifically requested to evaluate (owner: Gottfried Herold / crypto team)
- TARGET: 00:34:48 June 2026 — Lighthouse partial columns release targeting Hoodi deployment

## p2p/2026-06-03_002  (pm issue 2099, video https://www.youtube.com/watch?v=kWLsvi2egJ8)
**P2P Networking #2 - June 3, 2026**
- [client_updates]
  - 00:17:47 Lighthouse: next release adds partial message support for Fulu and disables MPLEX by default
  - 00:20:47 Discovery V5: all clients now passing basic tests; ethrex passing most, coverage being expanded
- [sparse_blob_pool]
  - 00:23:51 EIP-8070 sparse blob pool spec stable; Geth, Nethermind, and ethrex have active implementations
  - 00:25:58 No CL yet supports engine API changes (getBlobsV4 + custody group FCU notification) needed for devnet testing
  - 00:47:22 Atomicity concern raised: hasBlobs and getBlobsV4 are not atomic; Lighthouse confirmed it does not populate 'I have' bitmap from hasBlobs, only the request bitmap
  - 00:49:55 Raúl proposed renaming hasBlobs (e.g., 'lock blobs' or 'prepare blobs') since it carries implicit availability guarantee for current slot
  - 00:56:58 Partial messages spec lacks explicit implementer note about hasBlobs/getBlobsV4 non-atomicity; agreed to add one
- [pq_interop_devnets]
  - 01:01:06 PQ shadow simulation: 32-node devnet stable (~500ms propagation); 64-node shows finalization gaps with 256KB SNARK blocks at 4s slots
  - 01:05:19 Zeam and other clients will add artificial aggregation delay flags to make simulations more realistic
- DECISION: 00:49:30 EL should guarantee blob availability for current slot after hasBlobs returns true; next slot not guaranteed
- DECISION: 00:18:19 Lighthouse will disable MPLEX by default in next release; opt-in flag remains available
- ACTION_ITEM: 01:00:07 Create Sparse Blob Pool coordination channel in Ethereum Discord; CL teams (Prysm, Lighthouse, Teku) ping when getBlobsV4 + FCU custody group notification is ready (owner: Kamil / all CL teams)
- ACTION_ITEM: 00:56:53 Add implementer's note to partial messages spec clarifying hasBlobs and getBlobsV4 are non-atomic (owner: Daniel Knopik / Michael)

## p2p/2026-07-01_003  (pm issue 2129, video https://www.youtube.com/watch?v=-3S0tNAsXnw)
**P2P Networking #3 - July 1, 2026**
- [client_updates]
  - 00:03:06 Lighthouse shipped partial columns enabled by default on Hoodi and Sepolia; ~2.5/6 mesh peers upgraded; bandwidth down to 2 MiB/s, DA latency down to ~1.15s avg
  - 00:11:00 Prysm: Fulu partial column changes merged to release branch; Gloas partial column changes in review this week; targeting Gloas devnet 6 for testing
  - 00:19:08 Teku actively working on PeerDAS with several fix releases; PeerDAS likely in production
- [testing_progress]
  - 00:07:53 Plan to test Gloas partial column changes on Gloas devnet 6 rather than BlobDevNet 0
  - 00:14:35 Sparse blob pool merged in Glamsterdam devnets (Prysm); no EL client has implemented FCU v4 / GetBlobs v4 yet, limiting effective testing
  - 00:18:15 Nethermind has a known bug in GetBlobsV4 (issue #12147); Erigon sparse blob pool PR is open for review and expected to ship soon
- DECISION: 00:08:32 Gloas partial column changes to be tested on Gloas devnet 6, not BlobDevNet 0
- ACTION_ITEM: 00:19:16 Report Nethermind GetBlobsV4 bug to sparse blob pool channel with FLCL tagged (owner: Bosul Mun)

## p2p/2026-07-15_004  (pm issue 2161, video https://www.youtube.com/watch?v=EUGRiY9wRD8)
**P2P Networking #4 - July 15, 2026**
- [client_updates]
  - 00:04:02 Lighthouse: release tomorrow; mainnet traffic halved on nodes running partial-message support (~150/2000 nodes)
  - 00:06:03 Geth: first sparse blob pool PR merged to master; subsequent PRs (tests, protection) pending other clients' implementations
  - 00:07:50 Erigon: switching to sparse blob pool testing; discv5/v4 improved with fork-hash filtering; targeting Glamsterdam devnet 7 enablement next week
- [spread_protocol]
  - 00:11:13 Spread: GossipSub extension providing sender anonymity + lower latency simultaneously via geography-aware cluster routing (Vivaldi coordinates)
  - 00:24:07 Performance-optimized config cuts mean stretch/latency ~20–30% vs GossipSub; tail behavior improved considerably
  - 00:25:16 Privacy-equivalent config holds attacker accuracy ~30% vs GossipSub's 38% at 10% adversarial nodes, while still faster
  - 00:34:28 Key open concern: reduced early fan-out may allow message propagation failures; repropagation fallback exists but censorship resistance not yet analyzed
  - 00:37:05 Raúl: attestation on-chain confirmation provides a natural feedback loop to score peer routes; Spread could leverage this as a simple callback from CL clients
- DECISION: 00:07:34 Sparse blob pool enabled optionally in Glamsterdam devnet 7 (not mandatory)
- ACTION_ITEM: 00:26:45 Review Spread spec PR and implementation PR; provide feedback to authors (owner: CL client teams / P2P researchers)
- ACTION_ITEM: 00:36:54 Measure Spread propagation degradation under malicious (non-forwarding) node scenarios (owner: Spread authors (matheusfranco))
- TARGET: 00:07:11 Sparse blob pool enabled on Glamsterdam devnet 7 — targeting next week
- TARGET: 00:04:11 Lighthouse release — July 16, 2026 (tomorrow)

## p2p/2026-07-29_005  (pm issue 2175, video https://www.youtube.com/watch?v=iOysOKXuD_c)
**P2P Networking #5 - July 29, 2026**
- [client_updates]
  - 00:04:18 Lighthouse: Gloas partial data columns support deployed to PeerDAS devnet-7
  - 00:05:43 Prysm: Gloas support implemented + internal review done; revamping peer scoring for observability
  - 00:07:37 Geth: sparse blob pool merged; bug fixed in Kurtosis cross-client testing with Nethermind
  - 00:10:52 Geth: peer quality protection (builder/pool metrics) merged; V5-only migration Kurtosis testing complete — V4 shutdown feasible
  - 00:11:54 Nethermind: V4+V5 dual activation planned for mainnet; topic-based discovery + bot-node test harness in progress
- [topic_streams_extension]
  - 00:13:14 GossipSub topic streams extension (spec PR #729): each topic gets a long-lived stream; topic name sent once as header, eliminating per-message overhead
  - 00:13:53 Solves head-of-line blocking across topics; works with yamux/MPLEX interleaving and QUIC; backwards-compatible extension
  - 00:18:02 Go implementation complete with Shadow interop test; seeking second implementation for interop validation
- [networking_simulator]
  - 00:30:25 JVM QUIC-based simulator (Anton/Consensys): mainnet-scale gossip simulation — 8,000 nodes, 16,000 messages in ~20 min, ~500 GB RAM
  - 00:33:13 Validated against Shadow with ~1% cumulative error; parallelized via per-component local simulated time
  - 00:38:00 Currently non-deterministic due to Quiche TLS internals; pure-JVM QUIC impl considered for future determinism
- [chainscope]
  - 00:49:04 Chainscope: continuous Ethereum network scanner — 120+ chains, 80K reachable nodes, client distribution, latency, bandwidth, churn, protocol version matrices
  - 01:12:59 Chainscope shows partial messages extension adoption level on mainnet; execution payload envelope protocol already visible
  - 01:16:27 Chainscope public URL coming soon; ping Csaba for early access
- [attestation_bundling]
  - 01:17:30 EIP PR #11905: attestation bundling via partial messages — deduplicates attestation data, ~45-50% bandwidth saving, bundles up to ~10 attestations; no fork required, independently deployable
  - 01:21:42 Daniel (Lighthouse): tree-structured in-network aggregation explored — ~70% bandwidth saving in simulation; compatible with bundling EIP
  - 01:29:42 Raul's EIP-8243 (pre-aggregated attestations at source) discussed as complementary; SEAL mechanism enables privacy-preserving validator channeling
- DECISION: 00:11:23 Geth V4 discovery shutdown considered viable pending broader client V5 migration confirmation
- ACTION_ITEM: 00:29:46 Implement topic streams extension (spec PR #729) for interop testing against Go reference impl (owner: All CL client teams)
- ACTION_ITEM: 01:47:57 Collaborate on attestation bundling EIP (PR #11905) to incorporate in-network aggregation and batching-at-source compatibility (owner: Sukun, Daniel, Raúl)
- TARGET: 01:16:27 Chainscope public URL — within days of July 29, 2026

## p2p/2026-08-12_006  (pm issue 2189, video https://www.youtube.com/watch?v=-428cUZ3Mfo)
**P2P networking #6 - August 12, 2026**
- [client_updates]
  - 00:05:08 Lighthouse: partial data columns for Gloas in final review; sparse blob pool FCU V4 / Get blobs V4 branches ready
  - 00:06:02 Prysm: Gloas partial columns nearly merged to glamsterdam-devnet-7 branch; interop tested on Kurtosis (green)
  - 00:08:57 Prysm bug: when Get blobs V3 and has-blobs both return empty, node must still push request bitmap of all-ones; Lighthouse asked to verify same edge case
  - 00:12:59 Nethermind (chat): snap/2 sparse blob pool on devnets
  - 00:12:59 Besu/Geth (Csaba): sparse blob pool fixes landing today; current impl focuses on first 64 cells — edge cases being resolved with Bosul; expect changes today if testing PeerDAS upper-custody columns
- [eip_proposals_hegota]
  - 00:15:06 New EIP-8C71 (Distributed Block Construction / RowDAS) proposed for Hegota: uses column subnets + bitmaps to reduce supernode CPU load, speed reconstruction, and enable supernode-free reconstruction
- [waggle_protocol]
  - 00:20:25 Waggle: proposed ETH-native gossip PubSub replacing gossip-sub; drops fixed mesh, adds first-class partial messages, EC-broadcast, per-topic QUIC streams with priority (stream.SetPriority); spec at hackmd link shared in chat
  - 00:07:05 Prysm excited about Waggle; willing to co-implement Go library with Sukun; key open questions: client consensus, timeline, hard-fork vs. soft upgrade path
  - 00:38:06 Upgrade path: ENR flag to signal Waggle support; dual gossip-sub + Waggle period risks doubling bandwidth unless gossip-sub mesh size reduced — acknowledged as complex
  - 00:39:57 Csaba: prefer single high-quality implementation tested in distributed settings before interop; favours hard-fork switch-over rather than prolonged dual-stack
  - 00:41:00 QUIC stream priority: no QUIC RFC; most libraries expose HTTP/3 RFC 9218 API (stream.SetPriority); go-quic now supports it; rust QUIC ecosystem already does
- [payload_distribution_and_lindia]
  - 00:43:46 Proposal: distribute execution payloads via column subnets using Merkle-root commitments instead of KZG, enabling partial messages per cell; no EL changes required — CL only
  - 00:46:00 Merkle commitment aligns with Leanda design (ethresear.ch post linked in chat); message format would be identical to future Leanda data-column sidecars, easing future transition
  - 00:49:32 Csaba (chat): Merkle tree does NOT prove RS extension correctness — acceptable for distribution, insufficient for sampling without ZK proof
  - 00:56:26 Leanda snark proofs estimated at 128–512 KB and seconds of compute on 16–32 core machines; builder latency concern if payload committed via snark on slot deadline
- DECISION: 00:39:57 Waggle rollout strategy: build one high-quality implementation first, test extensively in distributed settings, then hard-fork switch-over rather than prolonged dual gossip-sub/Waggle period
- ACTION_ITEM: 00:08:57 All CL teams: verify empty-mempool edge case — push request bitmap of all-ones when Get blobs and has-blobs both return empty (owner: CL client teams (flagged to Lighthouse explicitly))
- ACTION_ITEM: 00:37:11 Engage Waggle spec (hackmd + libp2p specs PR #732); other CL teams (Teku, Nimbus, Lodestar, Grandine) to review and signal interest before next call (owner: All CL client teams)
- ACTION_ITEM: 00:50:42 Kamil to update payload-distribution EIP with Merkle-commitment approach and share slides to group post-call (owner: Kamil Salakhiev)

## p2p/2026-08-26_007  (pm issue 2203, video https://www.youtube.com/watch?v=-pRrQdzmqzM)
**P2P networking #7 - August 26, 2026**
- [client_updates]
  - 00:03:10 Prysm: Gloas partial column work dev-complete; interop tested with Lighthouse; rebasing against other Gloas work this week
  - 00:03:23 Prysm: full peer scoring revamp underway; design doc targeting next P2P call
  - 00:05:12 Lighthouse: considering enabling partial columns on mainnet in next release
  - 00:06:22 Geth: sparse blob pool optimizations — erasure coding speedup 50ms→4ms; serving fixed for custodied columns beyond first 64; protected peer slots now on master
  - 00:10:25 Geth: GoKZG performance PRs in progress (not yet in production); block diffusion design exploration underway (segmentation, erasure coding, push/pull modes)
  - 00:12:24 Geth: security issues from AI audit being documented; peer-forced cell/blob recomputation via repeated GetBlobs identified as attack vector
  - 00:13:40 Nethermind: IPv6 support improvements; sparse blob pool merging to master soon; boot node release targeting next Nethermind release
- [research_gossipsub_dog_liveness]
  - 00:14:57 DOG protocol: adversary with one physical node can disable all forwarding routes network-wide; even without adversary, counterexample shows connectivity not guaranteed
  - 00:18:14 GossipSub: under geometric latency model, ~100 adversary nodes with 80% latency advantage can separate ~40% of nodes; 99% of links vulnerable to targeted removal
  - 00:28:54 GossipSub outbound quota: adversary with 1% of identity pool can eventually take over both outbound mesh slots; iterative attack boosts separation rate further
  - 00:36:18 Latency advantage achievable by skipping signature validation or using direct fibre/low-latency network — wire protocol-compliant but behaviourally distinct
  - 00:43:49 Proposed mitigations: statistical delivery-latency feedback loops; self-health evaluation; attestation on-chain landing rate as outbound mesh quality signal; 'secret buddy' baseline comparison node
- ACTION_ITEM: 00:04:31 Share Prysm peer scoring design doc with P2P working group before next call (owner: Prysm (ashah))
- ACTION_ITEM: 00:11:40 Share fast block diffusion design write-up with interested parties on request (owner: Geth (Csaba))
- ACTION_ITEM: 00:12:58 Publish document summarising AI-audit security issues including peer-forced blob recomputation (owner: Geth (Bosul))

## p2p/2026-09-09_008  (pm issue 2214, video https://www.youtube.com/watch?v=MChUBq0ZT94)
**P2P networking #8 - September 09, 2026**
- [client_updates]
  - 00:06:30 Prysm: partial columns PR for Gloas fully reviewed/tested, awaiting one upstream PR before merge to release branch
  - 00:07:11 Prysm: peer scoring overhaul dev-complete; tested on Hoodi for one week, no regressions; adds per-agent observability and pruning metrics
  - 00:09:52 Lighthouse: fixing incorrectly ordered fields in partial messages; Gloas column gossip limit replacing static 8MB cap with dynamic limit based on blob schedule max
  - 00:14:00 Nethermind: sparse blob pool in master; working on IPv6 support, near completion
- [rowdas_proposal]
  - 00:15:44 RowDAS adds row-based reconstruction duties to PeerDAS: vertical (distributed CPU across supernodes) and horizontal (supernodeless fallback) reconstruction
  - 00:19:38 Each supernode assigned a row duty (no custody requirement); duty-sharded variant skips row topics entirely, using only column topics — simpler first-stage option
  - 00:22:51 KZG reconstruction per blob ~162ms single-core; RowDAS reduces per-node CPU ~2 orders of magnitude; degrades to PeerDAS levels under adversarial conditions
  - 00:23:52 Implemented on Csaba's Prysm branch (on top of partial messages); row-based reconstruction without supernodes confirmed working at 65+ nodes
- [fast_payload_broadcast]
  - 00:47:11 1MB payload over 50 Mbit uplink nodes (min-spec): current gossip-sub delivers last node in ~5s; all segmentation variants (A/B/C) converge near ~1s
  - 00:50:13 Variant A (normal gossip-sub + 32KB segments): 1.7s → 1.0s with batch publishing → further gains with phase-aware forwarding and disciplined pull (one requester per segment)
  - 00:52:09 Merkle commitment in the bid required to authenticate segments without full block; enables immediate per-segment forwarding upon receipt of signed beacon block
  - 01:03:02 ethp2p broadcast already implements chunking, push→pull phase transition, and pluggable nil encoder; Raúl offers to onboard collaborators and align with Csaba's work
- [eip_proposals_hegota]
  - 01:14:44 EIP-8411 (fast payload broadcast): replaces execution-payload topic with execution-payload-chunks; 64 segments, Merkle inclusion proof per chunk, payload-chunks-root added to bid; no erasure coding in v1 for simplicity
  - 01:16:00 EIP-8411 requires consensus change (bid field extension); without it, mixed-mode operation is possible but increases attack surface and buffering burden
- [ethp2p_progress]
  - 01:26:38 Raúl implementing shared QUIC transport for Prysm: single endpoint serves both libp2p and ethp2p streams; stream routing via ALPN negotiation + first-byte slash detection; backwards-compatible with libp2p-only peers
  - 01:44:35 ethp2p payload broadcast branch hooked into Glamsterdam in Prysm; ready for DevNet testing
  - 01:45:19 Raúl previewed unified Ethereum networking specs site aggregating consensus-specs, EIPs, and ethp2p/Waggle specs in one taxonomy; unreleased, targeting this week
  - 01:51:06 ethp2p advantages over libp2p: unidirectional streams, datagrams, zero-RTT, session resumption, per-chunk stream interruption, slot-scoped cache lifetimes; lambdaclass has WIP Rust implementation
- DECISION: 01:16:43 EIP-8411 (fast payload broadcast / execution payload segmentation) submitted for PFI for Hegota; to be discussed at ACDC the following day
- ACTION_ITEM: 00:41:56 Csaba to document partial-messages changes one-by-one for cross-team review and Waggle/ethp2p alignment (owner: Csaba)
- ACTION_ITEM: 01:06:18 Csaba and Raúl to align benchmarks and share code between simulation frameworks (Plisma vs ethp2p) (owner: Csaba, Raúl Kripalani)
- ACTION_ITEM: 01:18:49 Kamil to extend EIP-8411 with chunk-before-bid handling rules and payload-chunks-root field (owner: Kamil Salakhiev)
- TARGET: 01:44:48 ethp2p broadcast integration into Prysm: DevNet testing imminent on Glamsterdam payload broadcast

## p2p/2026-10-07_009  (pm issue 2262, video https://www.youtube.com/watch?v=Av6VvmP6V_k)
**P2P Networking #9 - October 07, 2026**
- [client_updates]
  - 00:18:05 Lighthouse: simplifying networking stack; prototyping EIP-8411 and attestation bundling
  - 00:19:10 Prysm: partial columns merged and enabled by default for Fulu and Gloas; peer scoring/connectivity revamp soaking on mainnet and Hoodi nodes; dashboard demo planned for next call
  - 00:21:01 Lodestar: P2P work to land 1.3; partials to follow, not turned on until after Gloas is live on mainnet
  - 00:22:13 Geth (Csaba): published post on blob pool protection mechanisms (half shipped, half in a PR); sparse blob pool hardening this cycle
- [gloas_sepolia_bandwidth_profile]
  - 00:24:00 Post-Glamsterdam Sepolia bandwidth profile: execution payloads propagate immediately at slot start, not after attestation threshold
  - 00:28:30 Lodestar (no partial columns): data column sidecar bandwidth ~10x higher than Prysm (e.g., ~1 MB vs ~120 KB per block)
  - 00:30:35 Lodestar receiving up to 77 copies of execution payload per message (~150 KB × 61+); likely IDONTWANT bug fixed in recent release — version under investigation
- [service_discovery]
  - 00:32:18 Felix (Geth): topic-based service discovery now in discv5 spec, replacing old unimplemented messages; allows targeted peer search without ENR encoding
  - 00:35:03 Spec considered final; Geth implementation (with Datahop) in progress but not merged; incremental deployment supported — not all nodes need to upgrade simultaneously
  - 00:50:46 Per-node index table is bounded (constant storage overhead); scales with network size; post-quantum ENR growth motivates moving away from full-network crawl assumption
- [dc_simulations_decoupled_consensus]
  - 00:53:43 Sukun: Shadow sims (100 nodes, 20% supernodes) testing decoupled consensus with 8-slot rounds; 2,500 attesters/subnet vs. ~500 today; 500-node Cloud Run sim scheduled for tomorrow
  - 00:56:23 Three strategies under simulation: (1) all FFG votes at slot start, (2) staggered per-second publishing, (3) three committees across slot; goldfish vote latency improves significantly in strategies 2 and 3
  - 00:58:48 Key problem: no cross-topic stream prioritization between goldfish and FFG meshes; QUIC stream priorities only work per-connection
  - 01:00:49 Plan: integrate GossipSub IHAVE/IWANT tracer; also attempt to make X-ray work with Shadow simulations
- [eip_proposals_hegota]
  - 01:10:33 EIP-8411 (Fast Execution Payload Broadcast): PFI for Hegota; splits payload into 64 chunks; reduces propagation latency ~3×; includes consensus change adding chunk root to bid
  - 01:12:28 Lodestar concern: insufficient mainnet data showing propagation problems; risk of scope creep delaying Hegota past June; prefer deferral to I-star if not clearly needed
  - 01:13:51 Counter-arguments: testnets lack realistic builder/home-node/bandwidth conditions; machinery needed regardless for PQ signatures and LeanVM proofs; segmentation is a prerequisite unlock (consensus bid change) for future networking work
  - 01:43:02 Lighthouse committed to implement EIP-8411 regardless of Hegota inclusion, with backward compatibility; Daniel invited other clients to join, noting Prysm sounded interested and a thumbs-up from Vlad (Gattaca)
- DECISION: 01:43:20 Lighthouse will implement EIP-8411 regardless of Hegota fork inclusion, with network backward compatibility
- ACTION_ITEM: 00:31:41 Lodestar: verify IDONTWANT fix is present in Sepolia-targeted release; investigate 60-77 duplicate execution payload copies observed (owner: Lodestar (Matthew Keil / cayman))
- ACTION_ITEM: 01:04:09 Add X-ray support to Shadow simulator; raise PR (owner: Sukun Tarachandani)
- ACTION_ITEM: 01:46:33 Raise EIP-8411 on upcoming ACDC call for broader client alignment (owner: Kamil Salakhiev)
- TARGET: 01:00:49 Decoupled consensus 500-node Cloud Run simulation — October 08, 2026 (tomorrow)

## p2p/2026-10-21_010  (pm issue 2274, video https://www.youtube.com/watch?v=iNig7M-Ay8U)
**P2P networking #10 - October 21, 2026**
- [client_updates]
  - 00:06:00 Lighthouse enabled partial data columns on mainnet by default in Monday's release
  - 00:07:41 Csaba: implemented message validation in go-libp2p at multiple levels; slides forthcoming next call
  - 00:12:00 Geth blsync CL light client updated to be Glamsterdam-compatible with efficiency improvements
- [snap_enr_discussions]
  - 00:14:00 Cross-client ENR analysis: Geth alone publishes a 'snap' key (empty array); no other clients set it; no EIP guidance on value or versioning
  - 00:14:40 Three options proposed: omit snap from ENR entirely; include with supported version; or keep as empty array (Geth current behavior)
  - 00:18:00 Edge cases: Reth skips SNAP 1, will support SNAP 2 in Glamsterdam; Nimbus EL can sync but not serve snap data
- [decoupled_consensus_simulation]
  - 00:20:46 Sukun presented decoupled consensus simulations (Cambridge workshop): decouple LMD-GHOST head vote (Goldfish) from FFG finality vote (Simplex); targets 4x faster finality
  - 00:22:10 Simulation: 500 cloud Prysm-fork nodes, 64 subnets, 2,500 validators/subnet (~25% above mainnet); Scenario 1 (staggered FFG) works but home nodes hit ~40 Mbps peak vs 25 Mbps limit
  - 00:33:00 EIP-8334 (bundle attestations): batching 4 votes reduces 960 bytes → 552 bytes; with partial messages, home node bandwidth drops well below 25 Mbps limit and Goldfish votes are >20% faster at P99
  - 00:37:53 Scenario 3 (3 committees/subnet, fully decoupled finality): works but Goldfish propagation degrades to ~1.2s without topic prioritization; topic priority work (Csaba) could resolve this
  - 00:40:45 Open design question: staggered publishing (Scenario 1) vs. multiple committees per subnet (Scenario 3); need to define desired properties before choosing
- [informed_diffusion_zcast]
  - 00:52:15 Csaba introduced zcast: fast & lean broadcast protocol built on segmentation, erasure coding, controlled I-have/I-want, and sampling; targets payloads and sampled broadcast, drawing its sampling ideas from FullDAS
  - 00:58:30 Benchmark: gossipsub today is far from optimal; zcast achieves sub-700 ms payload propagation with <2x bandwidth overhead even with 50 Mbps home builder uplink
  - 01:04:26 zcast is not designed for attestation aggregation (many-to-one / in-network compute); that remains a separate protocol domain
  - 01:05:43 Implementation: Go on top of go-libp2p/GossipSub + Python executable spec + formal modelling and verification (in progress); runs on Shadow and native QUIC; post on ethresear.ch with full technique breakdown
  - 01:19:50 Byzantine resilience tested up to 50% withholders and active malicious nodes; formal verification work ongoing to close remaining gaps
- DECISION: 00:19:35 No consensus reached on snap ENR entry; issue to remain open for async comment from EL client teams before any PR is merged
- ACTION_ITEM: 00:19:10 Raise snap ENR behavior with Geth team; gather consensus on whether to include snap key and how to value it (owner: Kamil Salakhiev / EL client teams)
- ACTION_ITEM: 00:50:30 Share decoupled consensus simulation slides publicly for broader review (owner: Sukun Tarachandani)
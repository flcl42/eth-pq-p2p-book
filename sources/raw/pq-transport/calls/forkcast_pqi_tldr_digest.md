
## pqi/2026-02-25_028  (pm issue 1938, video https://www.youtube.com/watch?v=Csg2NSpPm6o)
**Post-Quantum (PQ) Interop #28 - February 25, 2026**
- [devnet_3_status]
  - 00:05:03 Zeam and Lantern ready for DevNet-3 interop testing
  - 00:06:36 Ream spec complete, self-finalization tests debugging in progress
  - 00:07:59 5 clients achieved DevNet-3 interop on Partha's local tests
  - 00:08:29 Lantern debugging finalization breaks after slot 30,000 on DevNet-2
- [devnet_4_progress]
  - 00:13:09 Recursive aggregation API complete - no Merkle tree needed
  - 00:18:27 SSZ signature container changed from variable to fixed-size
  - 00:25:24 ZK-friendly encoding needed in LeanSig before DevNet-4 branch
- [cryptography_updates]
  - 00:15:44 Poseidon2 attack paper published; exploring Poseidon1 fallback alternatives
  - 00:22:30 LeanVM ISA modifications improved XMSS/recursion performance by 30%
- [testing_progress]
  - 00:14:03 LeanSpec self-interop passing locally; sync still flaky
  - 00:28:28 DevNet-2 reached 24+ hours continuous finalization milestone
  - 00:29:52 Checkpoint sync working for 5 clients in testing
- [organizational]
  - 00:12:26 DevNet-4 high-level doc to be created by Zeam team
  - 00:31:05 Port Mode schedule preview coming later this week
- DECISION: 00:18:50 Signature container spec changed to fixed-size bytes (not variable-size list)
- DECISION: 00:20:35 Hash tree root of signatures not needed; already handled as bytes
- DECISION: 00:26:50 Use average target sum encoding (not hypercube) for DevNet-4
- ACTION_ITEM: 00:14:26 Update lean-spec to use fixed-size signature container (vector vs list) (owner: Thomas Coratger)
- ACTION_ITEM: 00:27:04 Implement ZK-friendly encoding from paper in LeanSig repository (owner: Benedict Wagner / Emil)
- ACTION_ITEM: 00:29:28 Merge DevNet-3 metrics dashboards into LeanQuickStart (owner: Katya)

## pqi/2026-03-04_029  (pm issue 1953, video https://www.youtube.com/watch?v=bHHQFglWSSw)
**Post-Quantum (PQ) Interop #29 - March 4, 2026**
- [devnet_3_status]
  - 00:00:30 5-client interop achieved: Zeam, Ream, Lantern, Ethlambda, leanSpec
  - 00:00:54 DevNet-3 merged to main in Zeam; ready for long-running testnet
  - 00:04:51 Checkpoint sync issues resolved across clients; further stability testing needed
- [devnet_4_progress]
  - 00:01:30 DevNet-4 spec PR up for review; recursive aggregation via leanMultisig
  - 00:02:15 Blocked on LeanSig ZK-friendly encoding implementation for recursive aggregation
  - 00:13:09 ZK-friendly encoding not yet implemented; timeline uncertain due to workload
- [devnet_5_design]
  - 00:21:55 DevNet-5 proposal: sign both block and proposer attestation using recursive aggregation
  - 00:24:10 Security concern: current proofs are succinct but not zero-knowledge
  - 00:30:52 Alternative: aggregate signatures with different messages per party using Snarks
  - 00:37:21 Consensus: use separate keys for proposer/attester; simplest secure approach
- [infrastructure]
  - 00:16:00 Subnet count hardcoded as 1; needs config-based approach for multi-subnet testing
  - 00:19:45 Plan to scale validators beyond minimal counts for realistic testing
  - 00:48:03 DevNet recovered from 500-slot stall to 2,500 slots via checkpoint sync
- [organizational]
  - 00:04:17 Kamil stepping down as Quadrivium CEO; joining Ethereum Foundation
  - 00:50:30 Fort Mode event April (analogous to Beam Day); focus on consensus research
- DECISION: 00:37:30 DevNet-5 will use separate keys for block proposing and attesting (not ZK approach)
- DECISION: 00:39:43 Short-term: use even/odd XMSS indices; long-term: dual key system with independent lifetimes
- DECISION: 00:46:05 Do not assume zero-knowledge properties for consensus layer design
- ACTION_ITEM: 00:01:21 Review DevNet-4 spec PR and provide feedback (owner: All client teams)
- ACTION_ITEM: 00:16:30 Move subnet count from hardcoded to chain config (owner: Anshal (Zeam))
- ACTION_ITEM: 00:42:17 Spec DevNet-5 with separate proposer/attester keys approach (owner: Spec team)
- TARGET: 00:01:03 End of week - DevNet-4 spec completion target
- TARGET: 00:09:14 This week - Gene team wrapping up DevNet-2 work

## pqi/2026-03-11_030  (pm issue 1962, video https://www.youtube.com/watch?v=vr8nx9FkajQ)
**Post-Quantum (PQ) Interop #30 - March 11, 2026**
- [devnet_3_status]
  - 00:12:05 Finalization spec change PR #443 merged—splits votes across blocks for stability
  - 00:15:21 Long-running devnet stable at 20,000+ slots with Lantern/Qlean/Ethlambda
  - 00:16:36 Signature serialization changed to fixed bytes across all clients
- [devnet_4_progress]
  - 00:26:24 ZK-friendly encoding PR for leanSig nearly ready; blocking DevNet-4 rollout
  - 00:27:08 Recursive aggregation branch for leanMultisig coming after leanSig PR merge
- [devnet_5_design]
  - 00:13:56 DevNet-5 proposing separate keys for proposer/attester to enable independent signing
  - 00:42:47 Multi-message aggregation possible—single proof for multiple attestation data
- [networking_and_scale]
  - 00:28:30 P2P topology for subnets >1 needs definition before scaling validators
  - 00:31:43 Block size concern: multiple proofs per block can reach ~1MB
  - 00:32:15 Erasure-coded broadcast from EthP2P research should be integrated for proof propagation
- [research_updates]
  - 00:24:42 Poseidon-1 optimization: only 1.8x slower than Poseidon-2 in plaintext hashing
  - 00:26:10 Plonky3 v0.5 released with performance improvements
  - 00:27:52 ethproofs call #8 on Poseidon scheduled for March 20th
- DECISION: 00:13:56 DevNet-5 will use 2 keys per validator (proposer + attester) at genesis
- DECISION: 00:16:36 Signature serialization standardized to fixed bytes across all implementations
- ACTION_ITEM: 00:26:44 Merge ZK-friendly encoding PR in leanSig to unblock DevNet-4 (owner: Emil, Benedict)
- ACTION_ITEM: 00:42:47 Explore multi-message aggregation API to reduce block size to single proof (owner: Gajinder, Emil, client teams)
- ACTION_ITEM: 00:36:59 Define P2P topology for subnet scaling and validator distribution (owner: Gajinder, networking teams)
- ACTION_ITEM: 00:54:24 Update API and metrics flags for leanQuickStart refactor (owner: All client teams)
- TARGET: 00:27:52 March 20, 2026 - ethproofs call #8 focused on Poseidon optimizations

## pqi/2026-03-25_033  (pm issue 1983, video https://www.youtube.com/watch?v=DVoenb4w7sI)
**Post-Quantum (PQ) Interop #33 - March 25, 2026**
- [devnet_status]
  - 00:28:15 Devnet-3 stable since March 24; 115+ hours runtime, 100K+ slots finalized
  - 00:34:04 Multiple clients experiencing stalls and checkpoint sync issues requiring investigation
  - 00:35:41 Median 2 signatures aggregated per slot; expected ~13 with current validator count
  - 00:37:39 Finalization delay: 20-82 slots observed vs expected 3-slot finality
  - 00:38:07 Frequent reorgs occurring (0-12 per period) requiring investigation
- [devnet4_progress]
  - 00:20:28 Ream: Key separation PR near completion; Devnet-4 ready end of week
  - 00:26:36 Lantern: Devnet-4 PR449 support complete; additional PRs under review
  - 00:45:14 LeanVM Devnet-4 branch ready: recursive aggregation, Poseidon1, ZK-friendly encoding
- [research_and_spec]
  - 00:42:51 Major Plonky3 PR submitted integrating improvements; Poseidon optimizations merged
  - 00:44:40 Post-quantum pubkey registry research post in preparation; DM for feedback
  - 00:46:35 Good first issues attracting external contributors; Python spec contributions increasing
- [infrastructure_and_metrics]
  - 00:29:31 Observatory tool launched: Jupyter notebooks analyze Prometheus metrics by devnet period
  - 00:38:30 Network usage 24Mbps (13 validators); EIP-7870 recommends 50Mbps minimum
  - 00:49:02 Multi-subnet mesh topology PR incoming; aggregators listen to multiple subnets
  - 01:00:08 Automated interop testing framework available; runs client combinations programmatically
- [organizational]
  - 01:02:09 No call April 1 (EthCC); next call April 8 @ 14:00 UTC
  - 01:02:33 Beast Mode (Saturday) and Fort Mode (Sunday) events in Cannes this weekend
- DECISION: 00:52:00 Defer major spec refactoring until recursive aggregation PRs merged
- ACTION_ITEM: 00:49:02 Review multi-subnet mesh topology PR when posted to leanSpec (owner: All client teams)
- ACTION_ITEM: 00:52:53 Implement recursive aggregation on top of Poseidon1/ZK-encoding PR (owner: Anshal (Zeam))
- ACTION_ITEM: 00:44:40 Review post-quantum pubkey registry research post (DM Thomas for access) (owner: Interested teams)
- TARGET: 01:02:09 April 8, 2026 - Next PQ Interop call (April 1 cancelled for EthCC)
- TARGET: 00:20:28 End of this week - Ream ready for Devnet-4 interop

## pqi/2026-04-08_034  (pm issue 2009, video https://www.youtube.com/watch?v=4HrKcODOWZc)
**Post-Quantum (PQ) Interop #34 - April 8, 2026**
- [fork_status_and_schedule]
  - 00:18:30 Cannes event last week: 2-day execution layer focus, 2-day consensus layer/PQ focus
  - 00:19:02 Feedback from event: DevNet instability due to many joining clients, debugging ongoing
- [testing_progress]
  - 00:20:49 Emphasizing test suites: clients must pass all tests before joining DevNets
  - 00:21:17 Recursive signature aggregation complete; expect more stability, less invasive changes ahead
  - 00:32:05 Merged Poseidon 1, ZK-friendly XMSS encoding, recursive aggregation into spec
- [client_updates]
  - 00:22:02 Lodestar DevNet4 ready; awaiting attestation bounding spec PR merge for full compatibility
  - 00:23:04 Zim: DevNet4 key separation implemented; local finalization working, cross-client testing next
  - 00:27:17 ethlambda: Fixed infinite reprocessing loop, oversized blocks, XMSS window advancement bug
  - 00:33:08 Grandine: Stabilizing DevNet3 with gossip/backfill improvements; reviewing DevNet4 specs
- [documentation]
  - 00:24:54 Hive testing: Adding Zim/Lodestar; coordinating LeanSpec as orchestrator backend with Felix
  - 00:36:25 Test coverage push: Adding justification/finalization vectors; multiple external contributors joining
- [organizational]
  - 00:37:03 Planning tooling for test pass status dashboard across all clients before DevNets
  - 00:41:14 DevNet4 scaling experiments: Current config insufficient for aggregator load; testing alternatives
- DECISION: 00:35:34 PQ features complete; future work focuses on stabilization, performance, maintainability only
- ACTION_ITEM: 00:30:06 Submit finalization test vectors to LeanSpec after justification coverage confirmed (owner: Mihir (Lantern))
- ACTION_ITEM: 00:37:24 Develop test pass status dashboard for client teams pre-DevNet coordination (owner: EF coordination team (Will, Thomas))
- ACTION_ITEM: 00:41:28 Determine optimal DevNet4 configuration; start with 100-validator network then scale (owner: Partha, Panda DevOps)
- TARGET: 00:22:11 This week - DevNet4 client readiness targets across teams
- TARGET: 00:39:47 Next few days - WEIR polynomial commitment integration into Plonky3 completion

## pqi/2026-04-15_035  (pm issue 2013, video https://www.youtube.com/watch?v=ul6VepXd98o)
**Post-Quantum (PQ) Interop #35 - April 15, 2026**
- [client_updates]
  - 00:13:47 Lodestar achieved devnet 4 interop with Lantern and ETH Lambda across multiple subnets
  - 00:15:11 Signature aggregation redesign needed for devnet 5 to support attestation repacking
  - 00:17:52 Lantern finalizing well with Lodestar and Grandine on devnet 4
  - 00:19:22 Reem reports slow proof verification performance; benchmarking requested from other teams
- [testing_progress]
  - 00:32:38 Hive test framework integrating Lodestar, Lantern, Reem, ETH Lambda for RPC compatibility
  - 00:41:28 Hive will test all client pairs for finalization and checkpoint sync compatibility
  - 00:46:27 Devnet 4 running stable with 3 clients, single subnet; multi-subnet testing in progress
- [specification_updates]
  - 00:24:50 Extensive spec test vectors added for edge cases; good first issues opened for contributors
  - 00:26:12 Test duration increased 2-3x due to recursive aggregation overhead in devnet 4
  - 00:27:34 Production test vectors failing; likely need regeneration after post-quantum update
- [research_and_development]
  - 00:28:00 Post-quantum (Plonky3) integration progressing; SUM check optimizations coming
  - 00:29:02 LeanVM now uses single commitment with batched SUM checks; simpler and recursion-friendly
  - 00:47:36 Cryptography event scheduled for Rome in early May
- [organizational]
  - 00:45:27 Metrics PR to be merged by Friday this week for devnet 4 dashboard
- DECISION: 00:15:11 Devnet 5 will aggregate signatures into one per block; repacking mechanism TBD
- DECISION: 00:41:28 Hive will test all client pair combinations for interoperability validation
- DECISION: 00:42:26 Lean spec client will be source of truth for Hive test scenarios
- ACTION_ITEM: 00:19:22 Benchmark proof verification performance and report results (owner: All client teams)
- ACTION_ITEM: 00:38:31 Add Hive test cases as spec test vectors for broader client consumption (owner: Reem team and Thomas)
- ACTION_ITEM: 00:40:09 Share networking/p2p/RPC test cases for inclusion in lean spec (owner: Hive contributors)
- TARGET: 00:45:27 Friday this week - Merge devnet 4 metrics PR
- TARGET: 00:47:36 Early May - Cryptography event in Rome

## pqi/2026-04-22_036  (pm issue 2023, video https://www.youtube.com/watch?v=zw2H-EEYpPw)
**Post-Quantum (PQ) Interop #36 - April 22, 2026**
- [client_updates]
  - 00:13:22 Ream added Q-Lean, Grandine to Hive; integrating test fixtures
  - 00:14:10 Qlean added DevNet 4 metrics, aggregator switch API, validator support
  - 00:14:59 Lantern added aggregator endpoint, DevNet 4 metrics; fixed bug
  - 00:16:05 ethlambda improved aggregator 3X via compilation target change
  - 00:17:05 Gean raised Hive PR; implemented pending attestation buffering
  - 00:18:05 Grandine added Hive support, aggregator toggle API
  - 00:19:00 Zeam integrated Hive into daily CI; working on fork choice pruning issues
- [testing_progress]
  - 00:21:17 Major test vector additions to spec covering networking, SSZ, signatures
  - 00:32:50 Multiple subnets testing prioritized to test all aggregators simultaneously
- [spec_updates]
  - 00:22:11 Fork protocol inherent system proposal for spec modernization under review
  - 00:27:03 Agreement to use single 'Lean Fork' instead of DevNet versioning
  - 00:31:29 Ongoing: Plonky3 sum check optimization, Bitcoin hash function adaptation
  - 00:32:47 Sum check variable reversal improves padding and packing friendliness
- [organizational]
  - 00:35:13 DevNet 5 discussion postponed to next week; focus on DevNet 4 stability
  - 00:39:37 Fort Mode takeaways: increased testing, right-sizing client participation
  - 00:41:25 Fort Mode recordings ready within days with improved audio/captions
- DECISION: 00:27:03 Use 'Lean Fork' naming instead of DevNet 4/5 versioning in spec
- DECISION: 00:36:51 Postpone DevNet 5 discussion to next week; prioritize DevNet 4 stability
- ACTION_ITEM: 00:33:27 Add all new spec test vectors to client test suites (owner: All client teams)
- ACTION_ITEM: 00:35:56 Discuss DevNet 5 feature list async in Telegram DevNet 5 channel (owner: All teams)
- TARGET: 00:35:56 Next week - DevNet 5 features discussion and spec updates
- TARGET: 00:41:25 Next few days - Fort Mode recordings published with improved audio

## pqi/2026-04-29_037  (pm issue 2035, video https://www.youtube.com/watch?v=9LdIXqck0DQ)
**Post-Quantum (PQ) Interop #37 - April 29, 2026**
- [devnet_4_progress]
  - 00:06:18 Multiple subnet testing launched; clients debugging interop issues
  - 00:09:26 Hive testing infrastructure live with client interop matrix visualization
  - 00:12:42 Lean spec test integration coming this week
- [devnet_5_design]
  - 00:23:27 Devnet 5: Fold 8 attestation proofs + block sig into single on-chain proof
  - 00:28:26 Multi-message proof disaggregation confirmed possible; removes binary tree complexity
  - 00:32:02 PQ heartbeat (Goldfish availability protocol) proposed for devnet 5
- [client_updates]
  - 00:06:41 Zeam optimizing aggregator flows for minimal thread locking
  - 00:08:01 Ream: Devnet 3 retired, devnet 5 scaffolding ready
  - 00:14:06 qlean: Debug mode fork of Lean Multisig for low-resource testing
  - 00:19:54 Grandine: Switching CPU tasks from Tokio to dedicated executor
- [specification_updates]
  - 00:40:53 Multi-fork architecture PR ready for review
  - 00:43:00 LeanVM: 25% performance improvement from new memory allocator
- [testing_infrastructure]
  - 00:10:04 Client interop tests show Leem incompatible with Lintern/Kuleen
  - 00:46:39 Grafana Loki logs available at metrics.leanroadmap.org
- DECISION: 00:31:47 Devnet 5: Add PQ heartbeat (Goldfish) + meta-aggregated proofs
- DECISION: 00:29:17 Binary tree propagation design replaced by proof disaggregation approach
- ACTION_ITEM: 00:21:10 Submit bug reports with logs to LeanSpec for spec-level issues (owner: All client teams)
- ACTION_ITEM: 00:40:53 Review multi-fork architecture PR on LeanSpec (owner: All client teams)
- ACTION_ITEM: 00:48:43 Implement Type 1/Type 2 proof disaggregation in Lean Multisig (owner: Lambda team (Emil))
- TARGET: 00:31:02 Next week - Devnet 5 specification and implementation begin
- TARGET: 00:12:42 This week - Lean spec test assets Hive integration

## pqi/2026-05-06_038  (pm issue 2040, video https://www.youtube.com/watch?v=RWmlIA4Gu4I)
**Post-Quantum (PQ) Interop #38 - May 6, 2026**
- [testing_infrastructure]
  - 00:21:41 Hive UI redesigned with grid view for easier test result navigation
  - 00:31:41 Lean spec test vectors integration into Hive in progress
  - 00:56:56 Observatory site running stable for weeks with devnet visualizations
  - 01:09:10 LeanBench benchmark harness automated across GCP instance types
- [performance_benchmarks]
  - 00:32:04 Lean signature performance flat across modern 4+ core CPUs
  - 00:33:08 Aggregation scales linearly to 16 cores; 32+ cores show diminishing returns
  - 00:36:23 XMSS signing optimization dropped time from 200ms to 5ms
  - 00:42:09 1,000 validators achievable in current slot timing; 10,000 possible with adjustments
- [client_progress]
  - 00:16:46 Zeam optimizing aggregator performance and payload re-aggregation API
  - 00:18:25 Goldfish incompatible with 3SF; finality gadget research needed
  - 00:47:03 LeanStart tool enables single-command Kubernetes devnet deployment
  - 00:52:01 Ethlambda added LibP2P Identify Protocol support for Zeam interop
- [devnet_5_scope]
  - 00:58:37 Devnet 5 goal: single recursive proof per block via Type 1/2 aggregation
  - 01:00:08 PQ testing prioritized over consensus mechanism changes
  - 01:05:04 Type 1/2 signature APIs mostly finalized; helper function needed from LeanVM
  - 01:12:23 PQ roadmap acceleration possible; real-world testing urgent priority
- DECISION: 01:06:40 Devnet 5 ships PQ recursive aggregation first; Goldfish consensus optional
- DECISION: 01:13:10 Freeze spec changes after Goldfish integration to focus on stability testing
- ACTION_ITEM: 01:05:04 Raise spec PR for recursive proof aggregation with Type 1/2 signatures (owner: Anshal)
- ACTION_ITEM: 01:08:25 Schedule Goldfish breakout call for finality gadget discussion (owner: Gajinder/All teams)
- TARGET: 01:09:01 End of next week - Goldfish finality gadget breakout session

## pqi/2026-05-13_039  (pm issue 2055, video https://www.youtube.com/watch?v=qoQGBWRP9rQ)
**Post-Quantum (PQ) Interop #39 - May 13, 2026**
- [client_updates]
  - 00:11:17 Zeam: fixing multi-subnet aggregation issues; scaling to 128 validators next
  - 00:12:57 Ream: running bottom-up multi-client devnets; stable to ~4700 slots with 3 clients
  - 00:17:14 Ethlambda: new devnet 5 Docker image coming this week; passing most Hive spec tests
  - 00:19:11 Grandine: CPU issue fix in progress; ~11 Hive tests will intentionally fail (no DB yet)
- [testing_progress]
  - 00:12:57 Ream, Ethlambda, and Gean have integrated HiveSpec test runner; other clients urged to do the same
  - 00:37:50 Multi-subnet devnet running; aggregation not completing within slot interval for some clients (3–4s observed)
- [roadmap_and_priorities]
  - 00:22:06 DevNet 5 spec PR expected imminently; focus is recursive aggregation with single on-chain proof
  - 00:22:19 Decision to hold on switching from 3SF Mini to Goldfish until stability is confirmed
  - 00:23:47 Agreed plan: scale validators first, then integrate execution layer for full validator lifecycle and public devnet
  - 00:33:15 LeanVM DevNet 5 branch on Lin Multisig is usable; currently on Cole Albert field, not Goldilocks (2x+ perf penalty)
- [documentation]
  - 00:34:37 New 'Cryptographic Specs' repo created by Justine Traglia to formally verify cryptography (SSZ, Poseidon, XMSS) in Lean with Python bindings
- DECISION: 00:22:19 Stay on 3SF Mini for now; do not switch to Goldfish until stability is confirmed
- DECISION: 00:23:47 Stabilization phase defined as: scale validators → integrate execution → launch public devnet
- ACTION_ITEM: 00:12:57 All lean clients: integrate HiveSpec spec test runner in Hive (owner: All lean client teams)
- ACTION_ITEM: 00:27:24 Agree async on minimum validator count target before proceeding to execution integration (owner: Thomas Coratger, Gajinder Singh, lean client teams)
- TARGET: 00:12:06 DevNet 5 spec PR to be opened by tomorrow (May 14)

## pqi/2026-05-20_040  (pm issue 2065, video https://www.youtube.com/watch?v=IogrdpVyLzQ)
**Post-Quantum (PQ) Interop #40 - May 20, 2026**
- [devnet_status]
  - 00:17:16 DevNet 5 spec merged: single proof posted per block on-chain
  - 00:19:26 DevNets fail with >2 subnets; P95 aggregation is 4s vs 0.8s slot interval
  - 00:28:50 DevNet 4/5 branch is 3x slower than main branch due to conservative XMSS parameters
  - 00:38:14 8-core aggregator hardware identified as insufficient; 16-core minimum recommended
- [technical_blockers]
  - 00:36:01 Main XMSS branch is faster but uses unproven security parameters; decision deferred
  - 00:38:57 Block production (not just aggregation) suspected as root cause for >2 subnet failures
  - 00:43:03 Multi-subnet topology may require an additional ~1–1.2s aggregation interval
- [client_updates]
  - 00:45:09 Ethlambda has working EL integration via engine API; demo shown running with ethrex, Nethermind, Geth, Erigon, Nimbus, Besu
  - 00:49:01 Ethereum-package updated to support lean clients (lambdaclass/ethereum-package PR #19)
- [research_and_spec]
  - 00:13:24 Plonky3 optimization PRs merged; full benchmarking suite for WEER and new Monolith arithmetization added
  - 00:15:26 Lean spec stabilization underway; discv5 removed; plan to solicit feedback from beacon client teams and EF
  - 00:17:09 Thomas presenting post-quantum consensus for Ethereum at a Zurich research conference this week
- DECISION: 00:17:34 Spec freeze: no major new features added while teams stabilize DevNets
- DECISION: 00:37:10 Keep conservative XMSS parameters for now; revisit main branch only if performance is an absolute blocker
- DECISION: 00:45:58 Stabilization target: finality with 1K validators across clients before advancing the spec
- ACTION_ITEM: 00:47:05 Zeam to upstream aggregate coverage and proposer aggregation metrics to lean spec by tomorrow (owner: Gajinder Singh / Zeam)
- ACTION_ITEM: 00:45:13 Ethlambda to PR block-building improvements to lean spec for cross-team benefit (owner: Mega | Lambda)
- ACTION_ITEM: 00:34:37 Determine minimum hardware spec for aggregators (target: next call) (owner: Emil (T. Wambsgans) / Parthasarathy Ramanujam)
- TARGET: 00:27:41 Tomorrow: Zeam to open PRs for aggregate coverage and proposer aggregation metrics
- TARGET: 00:47:27 1–2 months: lean spec ready for broader review by beacon client teams and EF

## pqi/2026-05-27_041  (pm issue 2081, video https://www.youtube.com/watch?v=bIKIeq-l_HU)
**Post-Quantum (PQ) Interop #41 - May 27, 2026**
- [client_updates]
  - 00:08:17 Zeam: DevNet 5 multi-message aggregation over 9 payloads takes 4–5s; target is <0.5s
  - 00:16:39 Ream: min-signers crash fixed by requiring ≥3 signers; proposes continuing on DevNet 4 until stable
  - 00:19:18 Lantern: new LPPDP and SSZ libraries integrated; Hive gossip tests passing; DevNet 5 support added
  - 00:20:23 Ethlambda: fixed attestation fallback bug; merged block-building algorithm improvement; lean spec PR merged with test vectors
  - 00:22:31 Gean: DevNet 4 consensus stable; async aggregation refactor brings latency in line with other clients
- [testing_progress]
  - 00:29:51 DevNet 4 (8 subnets, 64 validators): finality achieved to slot 56 then lost; P95 aggregation time is 3–4s across clients, target is <1s
  - 00:38:51 Grandine/Qlean/Ream validators on shared servers hitting 3.5GB container memory cap, causing crashes
  - 00:43:09 DevNet 4 is using Multisig library ~2 months old; upcoming breaking-change update expected to significantly boost performance
  - 00:47:14 Decision: focus on DevNet 4 stability before moving to DevNet 5 broader validator scaling
- [infrastructure]
  - 00:41:53 LeanVM on Hetzner AX42U (~$50/month) achieves ~50% of M4 Max performance; custom Rust memory allocator yields additional ~20% gain
  - 00:49:07 Shadow simulation fuzzer in development: randomizes subnets, aggregators, latency, bandwidth, client mix; supports Zeam and Qlean; needs artificial sleep flags from clients to simulate aggregation delay
  - 00:56:27 Shadow sims viable for DevNet 5 interop testing while real aggregation times are being optimized
- [documentation]
  - 00:25:14 lean spec simplification underway: XMSS section simplified, type tests added; logic unchanged
  - 00:27:35 LeanVM Python verifier (1,200 lines, excluding Poseidon/field arithmetic) completed; ZKDSL documentation next
- DECISION: 00:47:14 Deprioritize DevNet 5 work; focus all teams on stabilizing DevNet 4 first
- DECISION: 00:56:27 Use Shadow simulations to progress DevNet 5 interop testing in parallel with real performance work
- ACTION_ITEM: 00:31:09 Agree on common aggregation metric definition; add to lean spec as source of truth (owner: Thomas Coratger + all client teams)
- ACTION_ITEM: 00:54:41 Add configurable artificial-sleep flag for signature aggregation rate to support Shadow simulation (owner: All client teams)
- TARGET: 00:31:47 P95 aggregation time target: <1 second per client on DevNet 4
- TARGET: 00:40:27 Multi-message aggregation (9 payloads) target: <0.4s before DevNet 5 launch

## pqi/2026-06-03_042  (pm issue 2104, video https://www.youtube.com/watch?v=VTVDgZRJ3ao)
**Post-Quantum (PQ) Interop #42 - June 3, 2026**
- [client_updates]
  - 00:08:09 Zeam: DevNet 4 stable for 64 nodes except intermittent snappy P2P encoding error; DevNet 5 interop begun with Ethlambda
  - 00:10:30 Qlean: DevNet 5 image ready; interop confirmed with Ethlambda locally; snappy decoding issue under investigation for DevNet 4
  - 00:13:54 Grandine: Updated tag, profiler started, lean spec PRs 781 and 802 implemented; DevNet 5 testing locally
- [testing_progress]
  - 00:26:03 Snappy decode error on DevNet 4 gossip is non-deterministic; Lantern suspected as source; all teams asked to run isolated two-client tests
  - 00:27:45 Consensus reached to move focus to DevNet 5 rather than wait for full DevNet 4 stabilization
  - 00:43:21 DevNet 5 hardware baseline: 8-core/16 GB per node appears sufficient for regular validators; aggregator nodes may need more
  - 00:41:31 leanMultisig commit hashes: DevNet 4 = f66d4a9 (~10–15% perf gain); DevNet 5 = 8fcbd77; teams must align on correct commit per devnet
- [documentation]
  - 00:18:55 Eth Research post published: 'Exploring the Design Space for a Post-Quantum Public Key Registry for Ethereum Validators' — covers XMSS, Poseidon, KoalaBear, registry design, open questions; intended as EIP discussion starter
  - 00:14:10 lean spec refactor in progress: abbreviations removed, concerns split, folders reorganized, test coverage increased; targeting internal EF presentation by end of month
- [leanvm_updates]
  - 00:17:35 LeanVM: Rayon parallelization library being replaced with custom thread pool to stabilize ZK async memory usage and fix architecture-dependent instabilities
- DECISION: 00:27:45 Move primary DevNet testing focus to DevNet 5; Zeam main branch moving to DevNet 5 spec immediately
- ACTION_ITEM: 00:32:42 Each team run isolated two-client DevNet 4 tests to confirm whether Lantern is sole source of snappy error (owner: All client teams)
- ACTION_ITEM: 00:42:16 Teams align on correct leanMultisig commit hash per devnet (DevNet 4: f66d4a9, DevNet 5: 8fcbd77) — resolve async in group chat (owner: All client teams)
- ACTION_ITEM: 00:24:41 Review and comment on Eth Research post on PQ public key registry (owner: All teams)
- TARGET: 00:35:27 Compile DevNet 4 report with performance metrics before fully closing it out
- TARGET: 00:14:13 lean spec refactor complete for internal EF presentation by end of June

## pqi/2026-06-10_043  (pm issue 2117, video https://www.youtube.com/watch?v=fGbUwP7jQ04)
**Post-Quantum (PQ) Interop #43 - June 10, 2026**
- [testing_progress]
  - 00:10:44 devnet-4 multi-subnet interop abandoned; all teams now focused on devnet-5
  - 00:11:32 Zeam: devnet-5 single-subnet finalization confirmed; 4-subnet runs in progress with late message publishing under investigation
  - 00:12:30 Ream: 24-node/4-aggregator/6-node-per-subnet devnet-4 infra running; memory growth resolved; finalization still bursty
  - 00:31:47 Pata: 32-node Zeam-only 4-subnet devnet-5 run progressing; several issues already reported to teams
- [client_updates]
  - 00:14:00 Qlean: devnet-5 image released; Qlean-to-Qlean finalization not yet achieved
  - 00:15:00 Ethlambda: RocksDB descriptor-limit fix, LeanVM bumped to devnet-4 latest, invalid attestation bit rejection added; EL integration with ethrex ongoing
  - 00:16:14 Gean: LeanVM bump merged; devnet-5 stabilization in progress against Pata's reported issues
  - 00:18:03 Grandine: devnet-5 changes under local testing; image publish imminent
  - 00:14:29 Lantern (chat): devnet-5 image on commit 8fcd; locally updated to 3f2116d; gossip decoding error (reported by Pata) root-cause investigation underway
- [lean_spec_and_leanvm]
  - 00:18:22 lean spec refactored: internal py tests removed, replaced by consumable test vectors with uniform given/when/then structure
  - 00:23:09 CI time cut from ~40 min to ~4 min by mocking proofs/verification in non-crypto tests; real crypto tests isolated to dedicated folder
  - 00:25:50 Monolithic spec.py split into separate files: state transition, fork choice, etc.
  - 00:28:10 LeanVM: ZK allocator now available without manual global-allocator setup; work begun on making LeanVM genuinely ZK
  - 00:27:15 SHA-256 arithmetization for LeanVM underway (grant contributor Onyur); targeting precompile with lookup constraints
- [network_performance]
  - 00:34:21 64-node single-subnet sim: aggregation topic generating ~60 MB/slot per node due to GossipSub duplicates; tuning needed
  - 00:36:04 Block propagation P95 ~2 s at 50 Mbps bandwidth cap (EIP-7870 baseline); slot duration increase (4 s → 6 s) or interval rebalancing proposed
- DECISION: 00:35:42 devnet-4 public interop runs discontinued; devnet-5 is the active target for all multiclient testing
- DECISION: 00:30:58 8-attestation-data entries per block is a maximum, not a requirement; proposers may include fewer to meet proof deadline
- ACTION_ITEM: 00:30:29 All client teams: include aggregator-slot metric from leanMetrics PR #36 in next devnet-5 images (owner: All lean client teams)
- ACTION_ITEM: 00:32:50 Test locally with 12 GB container RAM limit to match devnet server constraints (owner: All lean client teams)
- TARGET: 00:33:47 Lantern devnet-5 image with leanMetrics PR #36 metric — next image release (imminent)

## pqi/2026-06-17_044  (pm issue 2128, video https://www.youtube.com/watch?v=TvxI5kJfx4Y)
**Post-Quantum (PQ) Interop #44 - June 17, 2026**
- [client_updates]
  - 00:10:51 Zeam: proof merging taking too long on normal hardware; i7 (20-core/28-thread) meets 0.4–0.5s target; optimizations and early type-1 aggregation in previous slot being explored
  - 00:15:52 Ream: excessive memory usage (up to 28 GB) on DevNet 4; new allocator, improved pruning, and block processing fixes underway before moving to DevNet 5
  - 00:17:29 Lantern: snappy decoding error root cause found and fixed; block building averages 0.9s (aggregation only, excludes final block proof)
  - 00:21:08 Ethlambda: unified branch sync, fork-choice/finality alignment with lean spec; Gloas prototype started for DevNet 6 proposal
- [testing_progress]
  - 00:24:10 DevNet 5: type-2 final block proof taking 2.5–2.6s on normal machines; exceeds 4s slot budget for 35% of Grandine's builds, causing late proposals and bumpy finalization
  - 00:26:07 Three options discussed to address proof timing: bump machine specs to i7-class, increase slot time to 12s, or optimize type-2 proving; optimization headroom uncertain
  - 00:29:12 Current DevNet 5 branch uses full-size XMSS signatures; smaller XMSS variant in progress may improve proving times
- [documentation]
  - 00:30:36 lean spec simplification nearly complete: unused functions removed, documentation condensed, more tests added; slides being prepared to share with EF this week
  - 00:32:43 Plonky3: multilinear proving system skeleton merged; incremental push toward multilinear backend alongside existing univariate FRI system
- [eip_proposals_devnet6]
  - 00:22:00 Ethlambda proposing Gloas prototype for DevNet 6 consideration
- DECISION: 00:37:30 lean spec PR #791 (optimized block building) will not be merged into spec as-is; clients encouraged to use it as implementation guidance; may be added as a separate named optional function
- ACTION_ITEM: 00:35:10 Client teams review lean spec PR #791 (block building algorithm) for implementation guidance on attestation scoring and proof-aware block construction (owner: All lean client teams)
- ACTION_ITEM: 00:29:53 Post async message to channel for Emil on type-2 proof optimization headroom and slot timing options (owner: Thomas Coratger)

## pqi/2026-06-24_045  (pm issue 2137, video https://www.youtube.com/watch?v=aLL96jApx6A)
**Post-Quantum (PQ) Interop #45 - June 24, 2026**
- [client_updates]
  - 00:16:31 Zeam: 32-node, 4-subnet all-Zeam Shadow network running to finality; QUIC P2P multi-threaded, stabilization expected in 1-2 days
  - 00:23:30 Ream: interoping successfully with Ethlambda on one subnet; plan to add Zeam, Lantern, and Grandine for 24-validator DevNet 5 runs
  - 00:24:09 Lantern: avg Type 2 proof generation ~2.8s on Xeon/8-core; finality gaps when block building exceeds 10s; adding subnets and clients next
  - 00:26:12 Ethlambda: updated attestations to use current head's latest justified as source; added flag to disable Syngate mechanism that caused non-finality; working on pre-build optimization
  - 00:27:58 Gean: stable multi-client runs with no SSZ regressions; Shadow Network Simulator integration in progress
- [testing_progress]
  - 00:40:28 Ethlambda: finality lags observed (~30 slots at a time) with 16 nodes on a 32-thread machine; CPU is the primary bottleneck
  - 00:36:33 Ethlambda confirmed Shadow-compatible; Zeam will begin interop Shadow sims with Ethlambda before next call
  - 00:40:30 Lantern confirmed its new libp2p library is Shadow-compatible; will submit a PR for Shadow simulator support
  - 00:42:04 Root cause of finality lag identified as recursive proof aggregation during block proposal, not XMSS row signatures
- [spec_and_cryptography]
  - 00:30:04 Lean spec cleanup complete; no major changes expected; internal EF spec review meeting planned for next week
  - 00:30:54 Zeam to PR revert of Ethlambda's earlier vote-packing optimization (now redundant after latest-justified store PR merge)
  - 00:31:09 EF team exploring binary fields as proving system to potentially replace Poseidon in the future
  - 00:48:27 Proposed path: increase slot time in spec (from 4s to 6-8s) to unblock scaling on commodity hardware; revisit in a few months as performance improves
- DECISION: 00:20:43 Zeam (Anshal) will PR to revert Ethlambda's earlier vote-packing spec change, as it is now redundant following the latest-justified store PR merge
- DECISION: 00:48:27 Increase DevNet 5 slot time in the lean spec (currently 4s) to resolve proof aggregation bottleneck on commodity hardware; exact value TBD
- ACTION_ITEM: 00:49:12 Post a DevNet 5 issues list to the DevNet 5 channel: include interop blockers, finality problems, validator counts, and proof aggregation status (owner: All client teams)
- ACTION_ITEM: 00:39:00 Client teams wishing to join Shadow sims should implement sleep/simulated-time config at heavy computation points; contact Zeam (Parthasarathy/Kai) for config details (owner: Lantern, Ethlambda, other client teams)
- TARGET: 00:19:34 Zeam: begin multi-client DevNets by end of this week
- TARGET: 00:35:14 Goal: run a month-long stable DevNet with 100+ (ideally 1000+) validators before end of year

## pqi/2026-07-01_046  (pm issue 2147, video https://www.youtube.com/watch?v=x5Z6gtkxnAc)
**Post-Quantum (PQ) Interop #46 - July 1, 2026**
- [devnet_status]
  - 00:49:10 6-client public devnet (32 nodes, 12h run) achieved consistent justification; finality gaps up to 45 min due to divergent recursive aggregation strategies across clients
  - 00:26:47 12 Ethlambda + 12 Ream 24-validator devnet finalized up to 90,000 slots; ~30-slot finalization lag observed
  - 00:49:55 Ream ARM compatibility issue and Zeam/Lantern Ziglip P2P interop bug identified; fix applied, devnet restart underway
- [aggregation_proposals]
  - 00:17:50 Zeam proposes two-level aggregation: Level 1 aggregates raw XMSS only (for safe-target calc); Level 2 aids proposers; removes Type 1 recursive aggregation from proposal pipeline
  - 00:21:30 Zeam proposal increases slot intervals from 5 to 8 (×0.8s = 6.4s slots); 4 intervals reserved for block building and Type 2 aggregation
  - 00:47:16 Ethlambda doc: first two optimizations are client-side only; third changes SignedBlock format and requires spec update if adopted; achieved 200ms publish time with 3 attestations
- [fast_finalization]
  - 00:35:41 Anshal proposes implicit vote propagation: validators who voted for block B implicitly voted for ancestor A; modifies process_attestations to credit ancestor targets, reducing finalization gaps
  - 00:37:48 Memory tradeoff: accumulating implicit votes scales with justifiable slots (bounded ~O(sqrt)) × validator count; block size impact needs evaluation
- [cryptography_binary_fields]
  - 00:43:07 New 'Flock' paper (Starkware + Benedict Bunz/Espresso): binary field proving system, ~600 Blake3 hashes/sec proved, ~2× slowdown vs Poseidon; candidate to replace Poseidon entirely
  - 00:44:58 Thomas working on XMSS circuit throughput in Binius64 repo; Emil working on LeanVM-b (LeanVM with binary fields + Blake3)
- [client_updates]
  - 00:27:55 Lantern: early block-build optimization (build in final interval of previous slot) live in public image; shadow simulator image compatible with Camille's lean shadow fuzzer
  - 00:29:01 Ethlambda: history pruning reworked (statediff + snapshots every 1,000 blocks); P2P ported to Rust; proposal proof computation disabled to reduce latency
  - 00:30:33 Gean: fixed configurable attestation committee count rejection bug; spec synced to lean spec head including attestation source and vote filtering changes
- DECISION: 00:41:03 Spec to remain stable (no new features); only bug fixes and performance improvements targeting DevNet 5 readiness
- DECISION: 00:50:37 Continue long-running multi-client devnets (targeting week+ duration) while testing Zeam and Ethlambda aggregation optimizations in coming weeks
- ACTION_ITEM: 00:51:23 Investigate and update Hive — currently failing due to old spec version (owner: Eric (kolby's team))
- ACTION_ITEM: 00:50:10 Confirm availability of official Ream ARM-compatible image for multi-client devnet (owner: Ream team)
- TARGET: 00:26:13 Zeam: shadow sim analysis with 16–32 node network + Camille's visualization tool — presented next call
- TARGET: 00:46:59 Zeam two-level aggregation proposal: tested and results shared by next call

## pqi/2026-07-08_047  (pm issue 2153, video https://www.youtube.com/watch?v=uBOrCVnzuwY)
**Post-Quantum (PQ) Interop #47 - July 8, 2026**
- [client_updates]
  - 00:06:33 Zeam: new image released; spec fixes pending; new image expected today or tomorrow
  - 00:07:12 Ream: all 3 Ethlambda optimizations implemented and running against Ethlambda on devnet; stable with low head/finalization lag
  - 00:09:17 Lantern: refactoring underway; was tracking stale lean spec commit — now updated; image cache bug fixed (optimizations were not taking effect)
  - 00:10:46 Ethlambda: Grafana metrics made public; block-building fix merged; signature aggregation optimization implemented; passing all Hive spec tests
  - 00:12:15 Grandine: implementing Ethlambda option 1 & 2 optimizations; lean spec fixes in progress; new image + shadow image coming soon
- [testing_progress]
  - 00:19:36 Finalization instability persists: bursts of 30–45+ min without finality despite optimizations; root causes are hardware limits and delayed aggregates
  - 00:21:24 Anchal proposed additive justification workaround (cumulative vote ranges) to reduce finalization lag; trade-off is high memory use during prolonged non-finality
  - 00:18:03 Hetzner doubled prices and denied additional server requests; teams exploring alternative hosting for devnets
- [cryptography]
  - 00:14:49 LeanVM binary fields: >500 XMSS aggregations/second achieved with binary fields
  - 00:15:16 BN254 circuit-based approach in progress for comparison with binary field approach
- [documentation]
  - 00:13:36 SSZ spec extracted from lean spec into standalone repo; under review with consensus spec team (Justin Traglia); to be transferred to official Ethereum GitHub org
- [organizational]
  - 00:23:47 No call next week (travel); sync async; next call in two weeks
- DECISION: 00:23:47 PQ Interop call skipped next week; resumes in two weeks
- ACTION_ITEM: 00:23:27 All teams: sync async on optimizations; next sync call in two weeks (owner: All lean client teams)
- TARGET: 00:06:48 Zeam: new image with spec fixes — today or early tomorrow

## pqi/2026-07-22_048  (pm issue 2169, video https://www.youtube.com/watch?v=qEUHMuTv0NM)
**Post-Quantum (PQ) Interop #48 - July 22, 2026**
- [client_updates]
  - 00:05:34 Zeam: bugs fixed but justification stalls at ~12,000 slots and finalization at ~9,000 slots; P95 block production and aggregation still ~4 seconds across most clients
  - 00:07:06 Ream: finalized to ~44,941 slots on 4-subnet/24-node DevNet with Ethlambda; nodes dying from out-of-memory issues under active investigation
  - 00:10:50 Ethlambda (Lambda CL): aggregation starts early at two-thirds attestation threshold; added ETH P2P as additional transport layer, interoping with Zeam
  - 00:12:49 Gean: fixed indefinite-stall bug in block sync; improved checkpoint sync retry behavior for unavailable sources
- [proving_system_research]
  - 00:15:40 LeanVM binary field version (LeanVMB) in active development using Blake; 2-to-1 recursion currently ~2.5s vs ~500ms on classical LeanVM — ~4x slowdown, improving daily
  - 00:25:06 Smaller sub-MTU XMSS signature branch (~1KB vs ~3KB) exists and is faster to prove; held back pending cryptographic security proof, more acceptable in LeanVMB with Blake
  - 00:35:53 Thomas to ask Emil async about switching DevNet branch to smaller XMSS signatures to assess performance impact
- [devnet_optimizations]
  - 00:28:46 Optimization adoption status: Ream and Ethlambda implemented early block build + removed Type 1 compaction proofs; 8-second slot proposal not implemented by any team
  - 00:32:08 Boma raised unresolved safety concern: Zeam's split-target-vote proposal changes 3-finality-slot source/target semantics; no safety argument documented yet
- [networking]
  - 00:36:52 ETH P2P (ESP2P) explored as gossip replacement for PQ-sized objects; Zeam (Zig) and Ethlambda (Rust) have independent implementations interoping, but no benchmark vs libp2p yet
  - 00:39:22 Teams directed to reach out to Kamil (EF P2P team) for guidance on PQ P2P stack evolution
- [organizational]
  - 00:04:42 After August break, meeting format may shift to bi-weekly presentations (e.g., binary field techniques) with async debugging; no change today
- ACTION_ITEM: 00:35:53 Thomas to post async question to Telegram for Emil: evaluate switching DevNet to smaller XMSS branch of LeanVM (owner: Thomas Coratger / Emil)
- ACTION_ITEM: 00:32:08 Post Zeam split-target-vote HackMD link to Telegram; teams to assess safety implications before implementing (owner: Boma / all lean client teams)
- ACTION_ITEM: 00:39:22 Teams exploring ETH P2P replacement to contact Kamil (EF) for P2P stack guidance (owner: Zeam, Ethlambda, Ream teams)

## pqi/2026-07-29_049  (pm issue 2176, video https://www.youtube.com/watch?v=pIGV-YbCLTE)
**Post-Quantum (PQ) Interop #49 - July 29, 2026**
- [client_updates]
  - 00:17:27 Zeam: multi-client devnet stalled after ~8k slots; delayed aggregated signatures identified as root cause
  - 00:18:51 Ream: aggregation time ~2s vs. Ethlambda's ~500ms; optimizing; integrating LeanVM main branch (not yet interop-tested)
  - 00:19:45 Lantern: syncing issues fixed; LeanVM main branch cuts finality lag from double-digits to ~3 slots behind head
  - 00:20:54 Ethlambda: 64-node devnet with latest LeanVM image shows time-to-finality <20–25 slots; 3% reorg rate remains
  - 00:22:43 Gean: LeanVM signing/aggregation flow integrated on experimental branch; seeking agreed canonical LeanVM version
  - 00:24:37 Grandine: optimization/metrics image released; testing updated LeanVM commit locally for ~3 days; official image planned this week
- [leanvm_and_research]
  - 00:25:38 LeanVM binary field branch (big extension field, small proofs) not yet on main; targeting 3× performance improvement
  - 00:26:34 SSZ spec transferred to ethereum org (github.com/ethereum/ssz-specs); replaces lean spec copy as canonical reference
  - 00:27:53 BNUS project underway: direct circuit interaction (no VM) to iterate proving system faster with binary fields expert
  - 00:30:58 LeanVM main branch uses sub-MTU XMSS (smaller signatures, faster proving); clients must switch signing from lean-sig repo to LeanVM-internal implementation or compatibility will break
  - 00:33:02 bump-arena allocator (setup-prover) improves speed but requires ~16 GB RAM; API low/high memory mode planned
- [organizational]
  - 00:16:24 No calls for the next two weeks; post-holiday cadence/format will be reorganized (more async debugging)
- DECISION: 00:26:34 SSZ specification transferred from lean spec to official Ethereum org repo (ethereum/ssz-specs) as canonical reference
- ACTION_ITEM: 00:31:13 All client teams: migrate to LeanVM main branch XMSS signing (drop lean-sig repo); test single-client devnet first before multi-client interop (owner: All lean client teams)
- ACTION_ITEM: 00:34:22 Add low/high memory mode toggle to LeanVM prover API for bump-arena allocator (owner: Emil (LeanVM / T. Wambsgans))
- TARGET: 00:24:37 Grandine official LeanVM-updated image release — this week
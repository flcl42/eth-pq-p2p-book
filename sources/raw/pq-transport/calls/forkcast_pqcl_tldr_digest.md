
## pqcl/2026-11-17_001  (pm issue 2304, video https://www.youtube.com/watch?v=PLuof56RWao)
**PQ-CL Breakout #1 - November 17, 2026**
- [pq_fork_design]
  - 00:01:49 Pre-registration (EIP-8205-derived): free-of-charge validator key reservation before deposit; prevents race condition without requiring 1 ETH upfront
  - 00:14:33 PQ pre-registration spec PR built on Heze; author offered to rebase on Glamsterdam, which today's material already targets (preference stated at Devcon)
  - 00:29:32 BLS validators unregistered at fork: immediately exited but withdrawal delayed ~8,000 epochs; slashing handled via social consensus only
  - 00:56:57 CL-triggered voluntary exits replaced with EL execution requests to avoid large XMSS signatures on P2P gossip stack
- [pq_aggregation]
  - 01:02:22 Proposal: reduce committees 64→16 (matching subnets); each committee ~4× larger; aggregation cost estimated 2–2.5s to do a 16→1 recursion
  - 01:34:05 64 proofs on global topic (~6.25 MiB/slot) identified as primary bandwidth concern; no clean solution reached; flagged as main open blocker
  - 01:44:47 Direction of travel floated as the first thing to try: 16 subnets / 16 committees / 4 aggregators per committee via RANDAO + balance-weighted look-ahead in beacon state; not settled
  - 01:50:23 If aggregation timing proves infeasible, preference is to skip long-slot workaround and move directly to Decoupled Consensus (DC)
- [proof_of_possession]
  - 00:15:52 XMSS proof of possession verified on EL side only (not stored on-chain); estimated gas cost small (~20–45k); no CL changes needed
  - 00:23:14 Decision: pre-registration authorized by withdrawal credentials only; operator/validator private key signing explicitly rejected
- [client_implementation_status]
  - 01:50:29 Lodestar: LeanVM bindings tested; disposable prototype code exists. ethlambda: LeanVM bindings tested + EIP-8483 on Heze; will rebase on Glamsterdam. Prysm: XMSS signing assembly planned; STARK side TBD
- DECISION: 00:23:14 Pre-registration signed by withdrawal credentials only; validator private key signing rejected
- DECISION: 00:40:44 Unregistered BLS validators exited immediately at PQ fork; withdrawal delayed ~8,000 epochs; no on-chain legacy slashing; social consensus only
- DECISION: 00:56:57 CL-gossipped voluntary exits removed; replaced with EL execution requests
- DECISION: 01:45:36 RANDAO (not VRF) agreed for aggregator selection; committee/subnet/aggregator counts remain open pending bandwidth benchmarks
- ACTION_ITEM: 01:53:18 Benchmark aggregation with EL running side by side, on representative validator hardware rather than in isolation (owner: Tom Wambsgans confirmed; Potuz to bring benchmarks from his validating node)
- ACTION_ITEM: 01:59:32 Stand up a large, globally distributed devnet to validate aggregation viability on real network topology (raised in chat; no owner assigned) (owner: Unassigned)
- TARGET: 01:53:31 Goal for breakout week: produce a codeable PQ Gasper spec draft; daily breakouts continuing
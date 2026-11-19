
## pqts/2026-02-04_001  (pm issue 1889, video https://www.youtube.com/watch?v=kD2XZcwYUgQ)
**PQTS Breakout Room - Kickoff Call - February 04, 2026**
- [post_quantum_context]
  - 00:09:07 Four Ethereum components rely on elliptic curves: execution, consensus, DAS, state
  - 00:12:08 NIST standardization took 2016-2022; implementation still ongoing since 2017
  - 00:13:18 NIST winners: ML-DSA, Falcon (lattice-based), Sphincs+ (hash-based) for signatures
  - 00:14:30 Quantum computing acceleration in 2024 from Google, Microsoft requires action now
- [precompile_proposals]
  - 00:17:04 EIP-8051: ML-DSA precompile, NIST-compliant and Keccak variant, 8M gas target
  - 00:24:07 EIP-8052: Falcon precompile, 1.6M gas using Keccak, smaller signatures than ML-DSA
  - 00:20:42 ML-DSA standardized (FIPS 204); Falcon standardization still in progress
  - 00:22:50 ML-DSA easier to implement, works on hardware wallets; Falcon RAM-intensive
- [account_abstraction_integration]
  - 00:26:53 Demo: ML-DSA transactions working today via 4337 at ~$2 cost on L1
  - 00:28:54 4337 deployment vulnerable to front-running; native AA needed for full security
  - 00:31:41 EIP-8141: Frame transactions enable native AA with flexible signature validation
  - 00:36:19 Frame transactions: verification frame (no gas), execution frame (gas charged)
- [proof_of_seed_emergency_mitigation]
  - 00:39:04 Proof of seed: graceful emergency fallback requiring no prior user action
  - 00:42:28 ZK proof lifts ECDSA to quantum-resistant by proving knowledge of seed
  - 00:44:37 BIP-32/BIP-39: Multiple lifting opportunities from child key to master seed
  - 00:45:52 MPC-in-the-Head proofs fit secure element memory constraints (2KB footprint)
- [cryptographic_agility]
  - 00:49:22 Crypto agility: add/remove algorithms without major protocol changes
  - 00:51:03 Current transactions not crypto-agile: V,R,S values encode specific ECDSA algorithm
  - 00:52:20 Agile design: separate signature from transaction payload, easily swap algorithms
  - 00:56:19 Support multiple PQ schemes simultaneously; add/remove independently over time
- [organizational]
  - 00:15:03 Breakout room scope: execution layer only (transactions); other layers separate efforts
  - 01:04:21 Next call in 2 weeks: multi-signatures, aggregatable signatures, additional topics
- DECISION: 01:00:58 Support multiple PQ signature schemes simultaneously; users choose based on requirements
- DECISION: 00:46:26 Account abstraction is the foundational layer for all PQ transaction work
- ACTION_ITEM: 00:57:10 Integrate cryptographic agility principles with EIP-8141 frame transaction design (owner: Danno, Nico, frame transaction team)
- ACTION_ITEM: 00:49:22 Collaborate on BIP-39 proof of seed implementation between ZKnox and NeverLocal teams (owner: Renaud, Stefano, Fabrizio)
- TARGET: 00:47:18 EthCC - Full proof of seed demonstrator with concrete implementation
- TARGET: 01:04:21 February 18, 2026 - Next PQTS breakout call covering multi-sig and aggregation

## pqts/2026-02-18_002  (pm issue 1916, video https://www.youtube.com/watch?v=QCkLjyTVCT0)
(no tldr.json)

## pqts/2026-03-04_003  (pm issue 1949, video https://www.youtube.com/watch?v=awucKGkiZZI)
**Post Quantum Transaction Signature (PQTS) Breakout #3 - January 2025**
- [ntt_precompile_proposal]
  - 00:11:48 EIP-7885 NTT precompile: 4 opcodes for polynomial multiplication, supports lattice schemes and Stark verification
  - 00:18:30 Falcon verification benchmarked at 400K gas with NTT precompile (down from 1.5M pure Solidity)
  - 00:19:15 Shake precompile combo could achieve ~2K gas for Falcon; calldata cost remains dominant
  - 00:24:18 NTT precompile hardwires 5-6 standard primes; generic primes require expensive lookup table transmission
- [numpy_precompile_alternative]
  - 00:20:10 NVMPI precompile proposed: vectorized modular arithmetic, single opcode with operation parameter
  - 00:22:02 NVMPI more generic (benefits ML/finance/Poseidon) but higher gas cost than NTT
  - 00:46:27 NVMPI uses Barrett multiplication with generic moduli up to 2^32; constants computed on-the-fly
- [implementation_challenges]
  - 00:31:41 14-bit Dilithium/Falcon encoding requires expensive bit manipulation in EVM (~150K gas decompression cost)
  - 00:39:00 Under 200K gas computational floor with NTT+Shake; monolithic NIST precompile significantly cheaper
  - 00:57:10 Data carriage cost dominates: 500-2000 bytes for PQ signatures (5-10x current ECDSA)
- [account_abstraction_synergy]
  - 00:53:38 Native AA with Create2 enables deterministic address derivation from public key hash
  - 00:55:35 AA allows on-chain public key storage, enabling key rotation and reducing calldata transmission
  - 01:01:48 Frame transactions provide signature modularity but need separate composable signature mechanisms
- DECISION: 00:44:36 ZKnox team prioritizing NVMPI precompile development over NTT-specific implementation
- DECISION: 00:46:27 ML-DSA-65 selected as reference over ML-DSA-44 based on Web2 adoption trends
- ACTION_ITEM: 00:48:00 Benchmark NVMPI precompile with Falcon/Poseidon/large ECC and provide gas cost breakdown (owner: Renaud/Simon (ZKnox team))
- ACTION_ITEM: 00:50:15 Collect concrete ML/finance vectorized operation use cases for NVMPI scope definition (owner: Community (post examples to team))
- ACTION_ITEM: 01:02:22 Coordinate with Frame Transaction/AA teams on signature separation and composability requirements (owner: Antonio (next call organizer))
- TARGET: 01:06:00 Next call (2 weeks): Account Abstraction focus with Frame Transaction team participation

## pqts/2026-03-18_004  (pm issue 1968, video https://www.youtube.com/watch?v=0PJUhBAiUXo)
**Post Quantum Transaction Signature (PQTS) Breakout #4 - January 2025**
- [ephemeral_key_rotation]
  - 00:14:36 Ephemeral key rotation via account abstraction: rotate signer per transaction
  - 00:16:08 Attack window reduced to ~12 seconds (or less on L2s)
  - 00:20:58 Implementation deployed on Base Sepolia; adds <100K gas overhead
  - 00:21:45 Live demo available at nicetry.xyz; ERC-7579 modules published
- [frame_transactions]
  - 00:26:05 Frame transactions (EIP-8141): native account abstraction targeting Hegotá
  - 00:28:04 Frames enable protocol introspection; three modes: default, verify, sender
  - 00:35:15 Sender field required in transaction; validation fully user-defined
  - 00:42:19 Per-frame receipts address 4337 UX complaint of jumbled logs
  - 00:58:15 Signature aggregation compatibility: verify frame data aliased for future ZK/aggregation
- [post_quantum_readiness]
  - 00:25:50 Frame transactions agnostic to PQ algorithm; allows user/wallet choice
  - 00:35:15 Falcon supports key recovery mode (ecrecover-like) per Section 3.12
  - 00:59:16 Labrador aggregation for Falcon signatures published today on ethresear.ch
  - 01:00:41 Hegotá opportunity: bundle PQ precompile with frame transactions
- [organizational]
  - 00:14:30 Telegram chat created for ongoing PQTS discussions
  - 01:10:06 Next call in two weeks: hardware wallet focus
- DECISION: 00:37:40 Verify frame data aliased from introspection to enable future aggregation
- DECISION: 00:51:10 Approve opcode restricted to frame.target caller only
- DECISION: 00:51:50 Implicit ordering: sender approval must precede payer approval
- ACTION_ITEM: 00:23:00 Integrate ephemeral rotation with frame transactions design (owner: Matteo, Alessandro, lightclient)
- ACTION_ITEM: 00:46:35 Frame transaction breakout call planned before next ACD (owner: lightclient)
- ACTION_ITEM: 01:02:27 Review EIP-8197 (CADEX) for signature stripping compatibility (owner: Danno, lightclient)
- TARGET: 00:26:05 Frame transactions (EIP-8141) targeting Hegotá fork
- TARGET: 00:49:15 Frame transactions testnet deployment: next few weeks

## pqts/2026-04-01_005  (pm issue 1981, video https://www.youtube.com/watch?v=V59OkKfATng)
**Post Quantum Transaction Signature (PQTS) Breakout #5**
- [bip32_key_derivation]
  - 00:07:03 First BIP32 non-hardened derivation for lattice-based PQ (RaccoonG)
  - 00:12:49 Gaussian distributions enable unlinkable child keys up to ~500k depth
  - 00:21:30 Hash-based signatures cannot support extended public keys (non-hardened paths)
- [hardware_wallet_constraints]
  - 00:31:41 Current Ledger SE: 64KB RAM, 70MHz - tight for PQ schemes
  - 00:34:23 Falcon-512 signing barely fits with OS overhead; Falcon-1024 doesn't run
  - 00:36:50 ML-DSA runs with low-RAM implementation but 5+ second signing time
  - 00:38:42 SLH-DSA signing: 6 minutes at 128-bit security - unacceptable UX
- [next_generation_hardware]
  - 00:40:17 Next-gen SE: 158KB RAM, Keccak IP, ML-KEM/ML-DSA hardware acceleration
  - 00:40:58 No planned HW acceleration for Falcon or SLH-DSA
- [algorithm_viability]
  - 00:41:28 ML-DSA: confirmed next-gen, likely legacy devices (with side-channel protections TBD)
  - 00:42:45 Falcon: feasible next-gen, uncertain legacy due to floating-point masking complexity
  - 00:43:15 SLH-DSA: unlikely for signing on any current/next-gen hardware
- [implementation_approaches]
  - 00:18:29 Ephemeral mode compatible with lattice HD wallets for stateless reusable keys
  - 00:22:02 Few-time signatures (Winternitz) viable for ephemeral use cases
  - 00:51:51 Stateful hash schemes with stateless fallback under Bitcoin community consideration
- ACTION_ITEM: 00:23:33 Offline discussion on BIP85 + few-time signatures for ephemeral keys (owner: Connor (Project 11), Matteo, Stefano)
- ACTION_ITEM: 00:45:01 Begin side-channel countermeasure work for ML-DSA and Falcon (owner: Ledger team)

## pqts/2026-04-15_006  (pm issue 2011, video https://www.youtube.com/watch?v=yAmLfnlnKtw)
**Post Quantum Transaction Signature (PQTS) Breakout #6 - January 2025**
- [protocol_developments]
  - 00:04:01 Frame transaction/native AA no longer headliner for Hegotá fork
  - 00:04:36 NIST released limited-use SLHDSA parameters: 2^24 signatures, ~3-4KB size
- [implementation_updates]
  - 00:06:52 Daisugi testnet live: Erigon node with Falcon/Dilithium/ephemeral ECDSA support
  - 00:14:21 NTT/LEGO approach requires scheme-specific precompiles; abstraction doesn't work well
  - 00:17:41 Direct precompiles much lower gas than NTT, especially Dilithium (~100k difference)
- [hardware_constraints]
  - 00:27:18 NIST SLHDSA-24: ~6 minutes signing time on Ledger hardware wallet
  - 00:38:25 New NIST parameters still impractical: millions of hashes needed per signature
  - 00:39:14 Custom Keccak-based parameters achieve 100-1000x faster signing than NIST proposal
- [strategy_discussion]
  - 00:32:23 Proposed dual approach: ephemeral keys for low-value, Dilithium for high-value transactions
  - 00:36:10 Ephemeral key security concerns: censorship attacks and long mempool times
  - 00:42:48 Formal verification critical for Solidity-based PQ signature contracts
- DECISION: 00:14:36 Lesson learned: NTT/LEGO abstraction approach doesn't work for PQ signatures
- DECISION: 00:43:06 Solidity contracts for PQ verification must be formally verified, not precompiles
- ACTION_ITEM: 00:40:02 Publish EVM-friendly SLHDSA parameter research with Keccak instantiation (owner: Nico C)
- ACTION_ITEM: 00:41:23 Send NIST feedback at tomorrow's workshop on hash function crypto-agility (owner: Ethereum Foundation representatives)
- ACTION_ITEM: 00:50:43 Present full Dilithium ledger integration round-trip demo (owner: Simon ZKNOX (future call))
- TARGET: 00:50:18 Two weeks - Next PQTS breakout with Matteo's ephemeral key updates

## pqts/2026-04-29_007  (pm issue 2032, video https://www.youtube.com/watch?v=rnbBxopGMOI)
**Post Quantum Transaction Signature (PQTS) Breakout #7 - January 2025**
- [ephemeral_keys_implementation]
  - 00:17:04 Riva Labs demo: NiceTry wallet supports ECDSA and WOTS modes with rotation
  - 00:24:41 WOTS mode: 93K gas validation, 460-byte signatures, quantum-safe by design
  - 00:28:19 Live demo: DeFi interaction (Lido staking) working on testnet with key rotation
  - 00:31:25 WOTS backup signers address transaction failure scenarios (wrong nonce, gas limits)
- [sphinx_variants]
  - 00:39:16 NIST published SPHINCS- variant (2^24 signatures) two weeks ago for firmware signing
  - 00:41:27 SPHINCS- SHA-2 variant: 142K gas pure verify, FIPS-compliant path for institutions
  - 00:42:59 Hardware constraint: SPHINCS- requires HSM (1-2 min signing), not hardware wallet compatible
- [jardin_design]
  - 00:44:51 JARDIN: Hybrid stateless/stateful design combining SPHINCS- with FORS few-time signatures
  - 00:46:53 Type 1 (stateless): 400K gas, 6KB signature; Type 2 (stateful): 170K gas, 128 transactions per lane
  - 00:53:19 Ledger implementation working: 3-second compact signing, 45-second stateful signing
  - 00:49:22 FORS prevents catastrophic key reuse from fault injection/state rollback attacks
- [zk_proof_approach]
  - 01:01:11 Longfow ZK proving: 87ms client-side, hides public key via zero-knowledge ECDSA proof
  - 01:03:41 Current implementation: ~2M gas, 20KB proofs; optimizations in progress (column reduction, designated verifier)
  - 01:04:43 EIP-7702 delegation protects assets post-key-exposure by requiring ZK proof for withdrawals
- ACTION_ITEM: 00:59:03 Publish ETH Research posts for SPHINCS- and JARDIN designs (owner: Nico C)
- ACTION_ITEM: 01:08:44 Provide feedback on Mahdi's ZK proof approach via ETH Research thread (owner: All teams)
- TARGET: 01:09:10 Next PQTS breakout call in two weeks

## pqts/2026-05-13_008  (pm issue 2052, video https://www.youtube.com/watch?v=y2JQO17LgHk)
**Post Quantum Transaction Signature (PQTS) Breakout #8**
- [sphincs_plus_hypertree_pruning]
  - 00:07:04 Conduition presented 'hypertree pruning': trades SPHINCS+ signature budget for faster KeyGen/signing, with no verifier changes required
  - 00:14:51 Maximal root-tree pruning yields ~500x faster KeyGen (SLH-DSA-128S); budget drops from 2^64 to 2^55
  - 00:17:23 Balanced pruning (equal pruning across all layers) is optimal for signing speedup; halving keys halves signing and KeyGen time
  - 00:20:59 Key drawbacks: pruned/unpruned keys are incompatible; reuse across pruning modes risks forgery; observable fingerprinting of pruned wallets
  - 00:19:46 Primary use case: constrained hardware wallets (Ledger/Trezor take minutes for SLH-DSA); acceptable budget reduction for low-frequency signers
- [el_cl_pq_algorithm_split]
  - 00:28:22 EL and CL will NOT use the same PQ algorithm: CL can use stateful XMSS; EL requires stateless scheme (SPHINCS+)
- [organizational]
  - 00:25:17 One presentation cancelled/postponed; next call in two weeks
  - 00:25:32 Recommended viewing: Justin Drake and Danbon panels on quantum timelines from ETHPrague and ETH Summit (videos available)
- DECISION: 00:28:22 CL uses stateful XMSS; EL uses stateless SPHINCS+-based scheme — confirmed separate PQ algorithms per layer
- ACTION_ITEM: 00:26:48 Conduition to implement hypertree pruning in software wallet and engage Ledger/Trezor on hardware wallet integration (owner: conduition)

## pqts/2026-05-27_009  (pm issue 2078, video https://www.youtube.com/watch?v=Dziegq_gsZo)
**Post Quantum Transaction Signature (PQTS) #9**
- [scheme_convergence]
  - 00:37:59 Jordan (FORS-based, variable Q) and Riva Labs NiceTry frameworks converging; both use ~2.4–2.6 KB signatures
  - 00:42:56 Q=1 (rotate every tx) proposed as default; Q>1 useful for paymasters/bundlers needing parallel signing
  - 00:20:59 Dilithium preferred for high-value/infrequent txs (hardware wallet + threshold); FORS/SPHINCS-minus for frequent/cheap txs
- [gas_and_parameters]
  - 00:44:17 FORS verify cost: ~35,000 gas; rotation (next address store): ~2,500 gas; params N=16, k=26, depth=5
- [formal_verification]
  - 00:24:35 Alex and Ricardo (ZKnox-adjacent) working on formal verification of signature contracts in Lean via Verity
  - 00:48:46 ZKnox (Reno) interested in formally verifying Dilithium/MLDSA Solidity contract; funding is current blocker
  - 00:52:21 Ricardo targeting Falcon SimpleWallet formal verification proof by end of month
- [upcoming_work]
  - 00:53:16 Call #10: Riva Labs (science laboratories) to demo MPC+Dilithium signing infrastructure
  - 00:53:27 Blog post in progress (Antonio + Toma); draft to be shared in post-quantum transactions chat for feedback
- DECISION: 00:42:56 Q=1 (per-tx key rotation) accepted as valid and likely default for both hardware and browser wallets
- DECISION: 00:46:53 Canonical FORS params tentatively agreed: N=16, k=26, depth=5; ~2.4 KB signature size
- ACTION_ITEM: 00:25:01 Connect Alex/Ricardo with Riva Labs and Jordan teams on Verity-based formal verification (owner: Antonio Sanso)
- ACTION_ITEM: 00:49:34 Engage LFG Labs (Verity team) for Yul/bytecode-to-Lean equivalence proofs (owner: Nicolas Consigny / Riva Labs)
- ACTION_ITEM: 00:53:27 Share blog post draft in post-quantum transactions chat for community feedback (owner: Antonio Sanso)
- TARGET: 00:21:31 Call #10: Riva Labs demo of MPC + Dilithium signing
- TARGET: 00:53:07 End of month: Falcon SimpleWallet formal verification proof (Ricardo)

## pqts/2026-06-10_010  (pm issue 2114, video https://www.youtube.com/watch?v=yhOv9bpbqL8)
**Post Quantum Transaction Signature #10 - (date not specified)**
- [presentations_overview]
  - 00:08:51 Two demos: Riva Labs (post-quantum multisig via SAFE) and Silence Laboratories (threshold MLDSA MPC)
- [riva_labs_ephemeral_keys]
  - 00:11:10 Ephemeral Keys Protocol: rotation every tx, next-signer stored on-chain, SPHINCS+ backup, ERC-4337 AA; multi-chain and multisig now supported
  - 00:15:29 SAFE multisig demo on Sepolia: 2-of-3 setup mixing post-quantum (Riva) and ECDSA signers; no SAFE changes required
  - 00:20:19 Protocol targets ERC standardization; team to draft ERC and share with this call series for community comment
- [silence_labs_mldsa_mpc]
  - 00:30:57 Threshold MLDSA (Dilithium) MPC: 2-of-3 cloud-hosted T-share wallet demo; ~150ms signing; scales to ~10 parties before blow-up
  - 00:32:47 On-chain verification uses ZKnox Dilithium smart contract (EIP-7702 / ERC-4337); signature indistinguishable from single-signer MLDSA on-chain
  - 00:36:11 Protocol adds optional Signer Reveal feature; 3 rounds of off-chain communication required; paper and open-source code pending audit
  - 00:43:19 7702 revert-to-ECDSA attack vector acknowledged; mitigated by EIP-7851 (EOA deactivation) once adopted
- [gas_and_precompile_discussion]
  - 00:41:46 SHAKE-based MLDSA smart contract costs ~5M+ gas; Keccak variant drops to ~3M; MLDSA precompile estimated at ~6,000 gas — not ruled out for execution layer
  - 00:46:08 Reno (ZKnox): MLDSA is already in TLS; hash-based-only path risks non-compliance with HSMs and Web2 infrastructure; challenges consensus-driven direction
- DECISION: 00:51:18 MLDSA precompile for execution layer is not ruled out; door remains open alongside hash-based approach
- ACTION_ITEM: 00:21:55 Draft ERC for Ephemeral Keys Protocol; share with call series for community review (owner: Riva Labs (Antonio Sanso as potential co-author))
- ACTION_ITEM: 00:37:29 Share e-print links for MLDSA-MPC paper and hash-based MPC impossibility result paper (owner: Silence Laboratories (Jay))
- TARGET: 00:24:08 Riva Labs hash-based MPC working demo — ~1 month
- TARGET: 00:37:29 Silence Laboratories MLDSA-MPC academic paper — expected April (to be confirmed)

## pqts/2026-06-24_011  (pm issue 2124, video https://www.youtube.com/watch?v=2NpQMjtVFuo)
**Post Quantum Transaction Signature #11 - Formal Verification**
- [formal_verification_progress]
  - 00:18:39 Ricardo (EPFL student) formally verified Riva Labs' FORS+ verifier contract in Lean4 via EVMYulLean (Nethermind tool), proving correct address recovery for all possible inputs
  - 00:21:39 Proof runs on optimized Yul IR, not EVM bytecode — Solidity compiler backend (Yul→bytecode) remains trusted but unverified
  - 00:26:46 AI used to write Lean4 proofs and reference model; correctness relies on Lean kernel, not AI output. Riva Labs' reference Lean model also AI-assisted from Solidity + FORS+ context
  - 00:44:55 Verity team reportedly achieved full formal refinement of SPHINCS+; separate effort to formally verify SLH-DSA wallet integration is in progress
- [verification_scope_and_limitations]
  - 00:20:09 Contract proves which address signed — validity check (recovered address == expected address) must be done by the calling contract; unforgeability not claimed
  - 00:34:00 keccak assumed correct (long-standing EVM primitive); not formally verified in this work
  - 00:35:09 Ground truth risk: Lean reference model derived from Solidity+AI; manual review needed to confirm it matches NIST/FIPS specification intent
  - 00:46:19 Yoichi: security proof anchoring recover function to hash pre-image hardness would strengthen confidence in Lean spec independent of PDF comparison
  - 00:47:21 Benedikt: CryptHOL framework (Lean4) enables formalizing asymptotic and concrete security proofs for hash-based signatures; security definition itself still needs human review
- DECISION: 00:51:07 Priority: proving security assumptions (ground truth strength) ranked higher than completing Yul→bytecode verification gap
- ACTION_ITEM: 00:50:24 Extend verification to cover EVM bytecode (not just optimized Yul), and add security reduction proof (breaking FORS+ implies breaking keccak pre-image) (owner: Ricardo Perello / Riva Labs)

## pqts/2026-07-22_012  (pm issue 2164, video https://www.youtube.com/watch?v=g1vZjqT4C5A)
**Post Quantum Transaction Signatures (PQTS) Breakout #12 - July 22, 2025**
- [sphincs_parameter_exploration]
  - 00:25:59 RivaLabs presented tunable SPHINCS parameter sets: fast-signing, gas-saver, and standard variants with distinct size/verification/signing tradeoffs
  - 00:28:55 Use budget tunable: NIST standard allows 2^64 signatures; real use cases can target 2^16 (cold storage) to 2^32
  - 00:33:15 Gas-saver variant: ~half the verification cost and signature size of fast-signer, but ~100M hashes to sign; impractical on constrained devices
  - 00:44:36 Antonio noted: aggregation-friendly (fast-verification) parameter set should likely be the default, as fewer verification hashes reduces ZK proof cost
- [account_abstraction_approach]
  - 00:34:47 RivaLabs demo uses ERC-4337 smart accounts to register multiple SPHINCS signers per address; user selects parameter set per transaction at runtime
  - 00:49:25 Public keys stored in smart contract; address has no classical private key — wallet derived via CREATE2 from entropy; BIP44-style derivation per parameter set
  - 01:00:15 Signers can be added/removed post-deploy via smart contract function; no requirement to set up all parameter sets at wallet creation
- [fors_vs_sphincs_tradeoffs]
  - 00:39:15 FORS wins on all axes (speed, size, gas) vs. SPHINCS variants except signature budget: FORS budget ~2^3–2^4; key rotation required every transaction to manage budget
- [erc_drafting]
  - 01:01:10 Antonio will fork the ERC repository and begin drafting a new ERC covering SPHINCS transaction signatures, account abstraction, CREATE2 derivation, and key rotation
- DECISION: 00:23:55 Group maintains hash-based signatures (SPHINCS) as primary target; FORS with ephemeral keys remains a parallel option
- DECISION: 01:01:10 Proceeding to ERC drafting to avoid analysis paralysis; scope covers SPHINCS signing, account abstraction, CREATE2, and key rotation — no EIP/precompile required
- ACTION_ITEM: 01:01:26 Fork ERC repo, draft new ERC for SPHINCS-based PQTS; post link to Telegram channel by Monday (owner: Antonio Sanso)
- TARGET: 01:02:28 ERC draft link posted to Telegram — Monday, July 28, 2025

## pqts/2026-08-19_013  (pm issue 2188, video https://www.youtube.com/watch?v=pvZMN5r7wdc)
**Post Quantum Transaction Signature (PQTS) Breakout #13 - August 19, 2026**
- [circle_pq_transition_concerns]
  - 00:05:47 Circle's primary concern: ecosystem fragmentation across 30 blockchains leading to incompatible PQ signature schemes
  - 00:08:23 Hot wallets sign 30K–70K tx/day; stateful schemes (e.g. XMSS) require key rotation and are operationally unacceptable
  - 00:09:52 SLH-DSA preferred (stateless); 200K gas cost is concern but can be mitigated via ERC-3009 batching
  - 00:15:01 Circle deployed SLH-DSA (SHA-2) precompile on ARC testnet; deferring parameter choices pending Ethereum alignment
- [ec_recover_hotfix_proposal]
  - 00:10:52 Proposal: repurpose EC Recover's V byte as a version number; use R/S (64 bytes) as pointers to PQ pubkey/signature in a registry contract
  - 00:12:44 Maintains existing ABI; deployed contracts accepting ECDSA could transition to PQ without code changes
  - 00:21:01 Frame transactions could carry the PQ signature inline, replacing need to pre-register signatures in a table
- [organizational]
  - 00:27:33 Antonio to present 13-call PQTS recap at next Thursday's ACDE; will note community leaning toward hash-based over lattice/precompile approach
- DECISION: 00:27:59 Community sentiment across 13 PQTS calls has moved away from lattice-based schemes and precompiles toward hash-based (stateless) transaction signatures; no formal protocol decision yet — governance remains with ACDE
- ACTION_ITEM: 00:23:21 Mira to draft EIP formalizing EC Recover hotfix / PQ registry approach, incorporating frame transactions (owner: Mira Belenkiy (Circle Research))
- ACTION_ITEM: 00:27:33 Present PQTS 13-call summary at ACDE; flag shift away from lattice/precompile toward hash-based signatures (owner: Antonio Sanso)
- TARGET: 00:27:33 PQTS recap presentation at ACDE — next Thursday (approx. August 28, 2026)

## pqts/2026-09-02_014  (pm issue 2210, video https://www.youtube.com/watch?v=qXdFNUNqt4Y)
**Post Quantum Transaction Signature (PQTS) Breakout #14 - September 2, 2026**
- [sphincs_parameter_overview]
  - 00:09:23 Lean SPHINCS chosen as PQ replacement for ECDSA; no cryptographic precompiles will be shipped; aligns with hash-based consensus/DA layer direction
  - 00:12:11 Moving away from Poseidon toward Blake/SHA via new 'Flock' system on Banner Fields; specific hash function TBD
  - 00:14:34 NIST April 2026 SPHINCS variant cuts signature from ~8KB to ~4KB but requires 1.45B hashes to sign — impractical for hardware wallets
  - 00:16:14 SPHINCS Minus C12 targets 2^14 signature budget (covers 99.99% of mainnet addresses); signing cost 37K hashes vs. 1.45B; still 47.5s on Ledger Nano S
  - 00:18:03 Riva Labs achieved 1.5s signing on Ledger Nano S Plus (2^24 budget) via offline precomputation of public values + grinding; paper forthcoming
- [pq1_hardware_wallet_demo]
  - 00:21:49 Freedom Factory PQ1 wallet: STM32U585 (Cortex-M33) + NXPSE050 secure element; XOR key split via TrustZone; SPHINCS Minus C10
  - 00:24:43 On-chip signing: ~1.1s; cold boot (with key derivation): ~3s; SHA-256 hardware accelerator on STM32 aids performance
  - 00:25:36 First EVT hardware received; all code open source (WIP); STM32U585 eval board ~$100 total to run today
  - 00:31:44 Targeting Q4 2026 consumer device availability; uses account abstraction (modified base smart account), not native ECDSA replacement
  - 00:32:24 Verification contract in Trail of Bits audit; exploring Lean/eCrypt formal verification via Rust-to-Lean toolchain
- [mldsa_evm_optimization]
  - 00:39:18 Fireblocks (Oren): MLDSA-44 EVM verification reduced from ~8M gas to 1.2M gas (6× improvement); FIPS-compliant, open source, research quality
  - 00:39:56 Key registration (one-time expanded key stored on-chain, ~20KB) costs ~4M gas; full cold verification ~9M gas unoptimized
  - 00:43:14 Main savings: eliminating quadratic memory expansion (~2M gas saved), 256-bit batched lane operations, Yul/assembly rewrites; ~10% further reduction possible
  - 00:46:10 At current gas prices, 1.2M gas verification costs ~$0.22; contract to be published same day or next
  - 00:47:22 Result supports community position against MLDSA precompile for Hegota; pure EVM sufficient at this gas cost
- DECISION: 00:10:49 No cryptographic precompiles (MLDSA, Falcon, etc.) to be shipped; EVM optimization results validate this direction
- DECISION: 00:09:44 Native account abstraction (frame transactions replacing EOA) is SFI for Hegota
- ACTION_ITEM: 00:41:31 Publish optimized MLDSA-44 EVM verification contract to announced repository (owner: Oren (Fireblocks))
- ACTION_ITEM: 00:34:33 Share Lean/eCrypt formal verification progress for SPHINCS firmware with community (owner: Nicola Ceornea (Freedom Factory))
- TARGET: 00:31:44 PQ1 hardware wallet consumer release — Q4 2026
- TARGET: 00:37:11 PQ1 near-final hardware devices ready — ~September 15, 2026
- TARGET: 00:41:31 Optimized MLDSA-44 EVM contract published — September 2–3, 2026

## pqts/2026-09-16_015  (pm issue 2220, video https://www.youtube.com/watch?v=6luxEj07IiI)
**Post Quantum Transaction Signature (PQTS) Breakout #15 - September 16, 2026**
- [zkproof_of_seed_update]
  - 00:05:41 zkBoo runs fully on Ledger Flex in user app space; all 6 HD-wallet statements proved and verified on-device
  - 00:12:58 Hardened child key statement: ~22 MB proof, ~3 hours to stream out at 128-bit post-quantum soundness (438 responses)
  - 00:13:24 Elliptic curve (secp256k1) statements optimized 350x since April; per-response size down 300x to 3 MB; full proof ~1 GB, ~1 week on-device
  - 00:13:39 SP1 lifter: 280K gas for on-chain verification, 356-byte proof, ~now proving time; not post-quantum but proves full-stack feasibility
  - 00:26:46 Flock lifter: 12-second proving, 1.2 MB proof, best performance — on-chain verification gas cost not yet measured; priority for next steps
- [pqts_testnet_demo]
  - 00:37:21 New persistent testnet at daisugi.fyi:3000 launched; non-native account abstraction with SPHINCS verification via zkSNARK verifier
  - 00:39:54 Software wallet SPHINCS signing: ~60 ms; Ledger Flex: ~10–12 s; Trezor Safe 3: faster than Ledger due to higher I/O bandwidth
  - 00:45:08 Signing time increase (1.5 s → 10 s vs. prior demo) due to added Groth16 proof of canonical hypertree grinding; formalization paper upcoming
  - 00:52:50 Stock SPHINCS verifier used on-chain; only signing side changes — software, hardware-constrained, and MPC paths all share the same verifier
  - 00:54:15 MPC implementation complete (Linux servers, any number of parties, zero interactive signing rounds); no public paper yet
- DECISION: 00:37:47 daisugi.fyi:3000 will stay up as the PQTS testnet going forward (an earlier testnet was stood up months ago, then dismissed); signature aggregation with STARK verification is among the experiments planned on it
- ACTION_ITEM: 00:41:00 Giulio to add gas cost breakdown and trace log to daisugi.fyi testnet explorer (owner: Giulio Rebuffo)
- ACTION_ITEM: 00:52:28 Riva Labs / Antonio Sanso to publish paper formalizing SPHINCS signing scheme security and pre-compute design (owner: Riva Labs / Antonio Sanso)
- TARGET: 00:37:47 STARK signature aggregation experiments on daisugi.fyi testnet — next few weeks
- TARGET: 00:52:36 SPHINCS formalization paper — within next few weeks (before or at next PQTS breakout)

## pqts/2026-09-30_016  (pm issue 2236, video https://www.youtube.com/watch?v=hXG-ahMY2oA)
**Post Quantum Transaction Signature (PQTS) Breakout #16 - September 30, 2026**
- [testnet_status]
  - 00:04:49 Testnet v0.1 (ERC-4337 + SPHINCS variant) and v0.2 (ERC-4337 + native frame tx via EIP-8141) already deployed; v0.3 targeting mempool aggregation
  - 00:07:56 EIP-8288 (signature aggregation) is next target; Emil's LeanVM fork is parameterized to match the Lean SPHINCS parameters already shipped on the testnet
  - 00:16:23 Nethermind (and ethrex) to ship embedded LeanVM for native block verification — no precompile or Solidity contract; extends the existing ECDSA verification path
  - 00:32:59 Preliminary aggregation throughput: ~280 signatures/sec with the upstream Lean SPHINCS parameters, ~20/sec with the forked parameters used on the testnet
- [eip_8288_aggregation_design]
  - 00:13:49 Block structure for v0.3: transactions stripped of individual signatures + single constant-size aggregated proof SA produced by LeanVM; size independent of tx count
  - 00:24:15 Targeting EIP-8288 test case 7: the aggregator doubles as block builder and wraps test case 1 with a recursive STARK
  - 00:38:27 Wrapper object, broadcast at the network level, carries the dependency reference plus the actual Lean SPHINCS signature; the VERIFY frame only checks the dependency, decoupled from it
  - 00:51:33 Open problem: how receiving Nethermind/ethrex nodes verify the aggregated LeanVM proof natively without precompile; consensus is native integration required, not yet implemented
- [ethrex_prototype]
  - 00:21:31 lambdaclass ethrex branch eip-8288 has working in-mempool aggregation prototype with LeanVM; benchmarks committed; covers validation and mempool aggregation
- DECISION: 00:48:01 v0.3 testnet will aggregate once per block rather than on a ~1 second interval, as the simplest first end-to-end milestone
- ACTION_ITEM: 00:55:57 Antonio to invite Vitalik / Tomas (EIP-8288 authors) to a future call for design clarification (owner: Antonio Sanso)
- ACTION_ITEM: 00:56:22 Stefano De Angelis (Nethermind) to bring concrete test-case-7 solution proposal to next call (owner: Nethermind / Stefano De Angelis)
- TARGET: 00:07:56 Testnet v0.3 — first end-to-end EIP-8288 aggregation with Nethermind or ethrex (timeline TBD; next call in two weeks)

## pqts/2026-10-28_017  (pm issue 2283, video https://www.youtube.com/watch?v=oFDXXviYdXA)
**Post Quantum Transaction Signature (PQTS) Breakout #17 - October 28, 2026**
- [testnet_update]
  - 00:17:58 Testnet v03 launched on Daisugi (with Nethermind): single tx with STARK proof of 20 SPHINCS signatures under EIP-8288
  - 00:18:28 Post-DevCon testnet planned with EthPandaOps spam tooling for better benchmarks
- [sphincs_parameter_proposals]
  - 00:19:05 sphincs.art tool presented: explores SPHINCS parameter trade-offs (lifetime, shape, hash, FTS type) for Lean SPHINCS
  - 00:20:19 Default lifetime on sphincs.art is 2^30 (~1B signatures); reducing to 2^24 cuts size but raises key-rotation frequency
  - 00:27:52 Pruning improves keygen speed but leaks privacy after ~75 signatures; partial fix requires semi-trusted state, yields ~2,000 private sigs on Ledger
  - 00:25:43 Forest-of-WOTS FTS (Jonas Nick's sig.golf submission, Blockstream) gives >30% signing speedup but is novel, less MPC-friendly, and needs standard-model security proof
  - 00:40:52 Project 11 proposes two parameter sets: both use WOTS/WOTS+C, CAIC hash, lifetime 2^24; optimized for hardware wallets and MPC (SPHINCS G variant)
- [lifetime_and_key_rotation_debate]
  - 00:49:10 Bitcoin SPHINCS (Shrinks) currently at 2^40; Mikhail Kridinov open to lower values; Justin Drake advocates cross-chain alignment
  - 00:57:25 Circle hot wallets sign 30K–70K tx/day (~2^16–2^17); at 2^24 lifetime that is ~1.5 years before rotation
  - 01:02:09 Nico: surveyed 5 major exchanges — all said key rotation is trivially automatable; anything above 2^22–2^23 is sufficient
  - 01:12:31 Justin Drake argues for higher lifetime (2^30): easier UX communication, alignment with Bitcoin/Zcash, and room to reduce later
  - 01:15:38 Chat note: Bitcoin 2^40 accounts for off-chain protocols (e.g., high-volume Lightning nodes), not just on-chain use
- [mpc_and_hardware_wallet_constraints]
  - 00:24:12 WOTS forest is structurally worse for MPC (nearly 100% secret hashes vs ~50% for FORS); not just a compute-power problem
  - 01:06:40 Project 11: going from 2^24 to 2^32 is a make-or-break difference at the MPC layer, and rules out fast SPHINCS-G signing on a Ledger Nano S
  - 01:15:45 Justin Drake: proof-of-grinding via SNARK (host offloads grinding to laptop, proves correctness) expected to improve ~10x in ~12 months
- DECISION: 01:05:11 Adopt sphincs.art parameter set (broadly equivalent to Project 11 proposal) for next testnet upgrade; lifetime left open pending offline discussion — starting conservatively high (2^30–2^32) until field data clarifies rotation needs
- ACTION_ITEM: 00:59:40 Circle (Daniel) to report internally on key-rotation feasibility and return with findings next call (owner: Daniel Cason / Circle)
- ACTION_ITEM: 00:53:29 Emile to add 2^24 lifetime toggle to sphincs.art so parameter sets can be compared directly (owner: Tom Wambsgans (Emile))
- TARGET: 01:13:41 Updated Lean SPHINCS parameters deployed to testnet — within two weeks

## pqts/2026-11-11_018  (pm issue 2298, video https://www.youtube.com/watch?v=1i4dxcHTRA8)
**Post Quantum Transaction Signatures (PQTS) Breakout #18 - November 11, 2026**
- [sphincs_parameters]
  - 00:08:12 Lean SPHINCS lifetime debate still open: 2^30 (Antonio, who would accept starting at 2^24) vs. 2^24 (Matteo Vena / Project 11); Emile stated no strong opinion this call. Antonio: 2^24 = ~16M signatures, enough, but small enough that he doesn't want the anxiety of counting
  - 00:09:30 Matteo warns larger lifetime hurts performance on constrained hardware (MPC, hardware signers); benchmarks and alternative solutions to be published in the coming days or next week
  - 00:12:52 Daisugi testnet live with an intermediate Lean SPHINCS parameter set chosen by Project 11; next deployment will use the sphincs.art parameters agreed 2 weeks ago
- [falcon_research]
  - 00:14:30 Amit presented fixed-point Falcon on Cortex-M4: eliminates floating-point dependency, only 2-bit security loss, ~9.1M cycles for Falcon-512 and ~19.3M for Falcon-1024 (2x Dilithium gap, down from 4x)
  - 00:28:40 Paper submitted to CHES 2027 in mid-October; not yet peer-reviewed; preprint at https://eprint.iacr.org/2026/2431
  - 00:29:29 Group reaffirmed: Ethereum L1 committed to hash-based signatures; Falcon tracked for ecosystem awareness (L2s, account abstraction). Emile noted EIP-8288 would allow Falcon on L1 in future; Solana has committed to Falcon
- DECISION: 00:08:30 No final decision on Lean SPHINCS lifetime parameter; both 2^24 and 2^30 remain under consideration pending benchmarks
- DECISION: 00:29:29 Ethereum L1 PQTS remains committed to hash-based signatures; Falcon tracked for ecosystem awareness only
- ACTION_ITEM: 00:12:52 Coordinate with EthPandaOps to expand Daisugi testnet and deploy sphincs.art parameters with traffic generation (owner: Antonio Sanso / EthPandaOps)
- ACTION_ITEM: 00:12:25 Publish benchmarks and alternative solutions for Lean SPHINCS parameter set trade-offs (owner: Matteo Vena's team)
- TARGET: 00:12:52 Daisugi expanded testnet with sphincs.art parameters — ~2 weeks (next call)
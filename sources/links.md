# Link index: forum posts, Discord links, repositories

Built 2026-11-18. Part A comes from the Discourse JSON APIs of ethresear.ch and ethereum-magicians.org (raw JSON in `sources/_work/forum/`); Part B from `sources/discord/archive/links.tsv`; Part C from the GitHub API (`gh`). Machine-readable versions: `sources/links-forums.tsv`, `sources/links-discord-classified.tsv`.

## Part A - forum posts

462 topics (280 on ethresear.ch, 182 on ethereum-magicians.org). Every topic of the ethresear.ch Networking category (id 27) and of the ethereum-magicians.org `EIPs networking` category (id 64) is included; the rest were found by the keyword searches listed in the brief and kept when the title or tags concern networking, post-quantum cryptography, lean/beam consensus, data-availability networking, mempools, discovery or slot timing. The description is the opening sentence of the topic's first post (text of the post, not written by the indexer). Format: date, title, `@author`, replies, category. Themes are assigned by keyword rules plus manual overrides, so a topic belongs to one theme only. Call-note series that were left out on purpose: FOCIL, ePBS and Encrypt-the-Mempool breakouts and All Core Devs agendas.

### A.1 PQ cryptography and signatures (60)

- 2018-07-24 - [Default post-quantum signature scheme?](https://ethresear.ch/t/2665) - @EricM, 10 replies, ER/Cryptography. Opinions differ about the possibility of practical quantum computers that can easily break elliptic curve cryptography.
- 2022-07-06 - [A hybrid post-quantum digital signature scheme for the EVM](https://ethresear.ch/t/13008) - @nufn, 1 reply, ER/Cryptography. The EVM relies on digital signatures for transactions to be authenticated, which are currently implemented via an elliptic curve (EC) cryptography scheme, ECDSA.
- 2023-02-25 - [Quantum Proof Keypairs with ECDSA + ZK](https://ethresear.ch/t/14901) - @yush_g, 4 replies, ER/zk-s[nt]arks. So far, I’ve only seen solutions on ethresearch to quantum proof Ethereum via new keypair types.
- 2023-05-24 - [What to do with lost coins in post-quantum world?](https://ethresear.ch/t/15703) - @AdamP, 9 replies, ER/Consensus. There is a certain (relatively high) probability that quantum computers capable of breaking the elliptic curve digital signature algorithm will be built within our lifetimes.
- 2024-03-09 - [How to hard-fork to save most users' funds in a quantum emergency](https://ethresear.ch/t/18901) - @vbuterin, 38 replies, ER/Execution Layer Research. Suppose that it is announced tomorrow that quantum computers are available, and bad actors already have access to them and are able to use them to steal users’ funds.
- 2024-04-23 - [EIP-7693: Backward-Compatible Post-Quantum Migration](https://ethereum-magicians.org/t/19769) - @nixxypQCee, 3 replies, EM/EIPs. Discussion thread for Add EIP: Backward-Compatible Post-Quantum Migration · Pull Request #8454 · ethereum/EIPs · GitHub.
- 2024-08-20 - [Tried on-chain verification of post-quantum signature(SPHINCS+)](https://ethereum-magicians.org/t/20840) - @srarcharles, 0 replies, EM/Primordial Soup. using PQC in the Blockchain mitigates risk of Quantum Computers’ attacks.
- 2024-10-08 - [Any Migration Plans for Post-Quantum Cryptographic digital signature?](https://ethereum-magicians.org/t/21293) - @srarcharles, 2 replies, EM/EIPs. Are there any active discussions on post-qunatum migrations?
- 2024-12-18 - [So you wanna Post-Quantum Ethereum transaction signature](https://ethresear.ch/t/21291) - @asanso, 27 replies, ER/Cryptography. 2024 will probably be remembered as one of the years marking the acceleration of the quantum computer menace.
- 2024-12-19 - [Tasklist for post-quantum ETH](https://ethresear.ch/t/21296) - @p_m, 13 replies, ER/Architecture. Cryptographically relevant quantum computer, if built, could enable Shor’s algorithm and Grover’s algorithm.
- 2025-01-20 - [Falcon as an Ethereum Transaction Signature: The Good, the Bad, and the Gnarly](https://ethresear.ch/t/21512) - @asanso, 9 replies, ER/Cryptography. This is Part 2 of a blog series exploring the feasibility of implementing a post-quantum signature scheme for Ethereum.
- 2025-01-22 - [Poqeth: Efficient, post-quantum signature verification on Ethereum](https://ethresear.ch/t/21554) - @seresistvanandras, 0 replies, ER/Cryptography. TL,DR: We anticipate a future with account abstraction and quantum computers.
- 2025-02-17 - [Post quantum TXs in The Verge](https://ethresear.ch/t/21763) - @adria0, 0 replies, ER/Execution Layer Research. This note is a collection of ideas about how to use detached signature transaction format that separates signature data from payloads, enabling Ethereum’s shift from ECDSA to post-quantum schemes like Falcon (what is used as an example here).
- 2025-02-18 - [NTT as PostQuantum and Starks settlements helper precompile](https://ethresear.ch/t/21775) - @rdubois-crypto, 0 replies, ER/Uncategorized. NTT-EIP as a building block for FALCON, DILITHIUM and Stark verifiers
- 2025-02-18 - [The road to Post-Quantum Ethereum transaction is paved with Account Abstraction (AA)](https://ethresear.ch/t/21783) - @asanso, 22 replies, ER/Cryptography. This is Part 3 of our series exploring the feasibility of implementing a post-quantum signature scheme for Ethereum.
- 2025-03-24 - [A short note on Post Quantum Verkle explorations](https://ethresear.ch/t/22001) - @CPerezz, 0 replies, ER/Execution Layer Research. I want to thank @gballet and @ihagopian for helping me understand all Verkle Tree’s tradeoffs and resolving all my doubts.
- 2025-08-18 - [WHIR for Ethereum](https://ethresear.ch/t/22938) - @tcoratger, 1 reply, ER/zk-s[nt]arks. As Ethereum continues to scale, the demands on SNARK proof systems become increasingly sharp: proofs must be tiny, verification must be lightning-fast, and the overall system must remain simple and robust enough to be verifiable on minimal hardware — ideally something as constrained as a Raspberry Pi Pico 2, as Justin Drake recently...
- 2025-10-17 - [EIP-8052: Precompile for Falcon support](https://ethereum-magicians.org/t/25860) - @rdubois-crypto, 8 replies, EM/EIPs. This EIP introduces two precompiles for Falcon-512 signatures.
- 2025-11-19 - [Open question to the core devs about EIP-7932](https://ethereum-magicians.org/t/26636) - @SirSpudlington, 24 replies, EM/Uncategorized. Considering that EIP-6404 may implement native interop to EIP-7932, would it align better with the Ethereum roadmap for EIP-7932 to be a lower scope + setup?
- 2026-01-09 - [Toward Comparable PQ Signature Benchmarks on EVM: Surface Taxonomy + Shared XOF/Test Vector Suite](https://ethereum-magicians.org/t/27408) - @pipavlo82, 21 replies, EM/EIPs interfaces. I think the PQ-on-EVM discussion is currently missing one “boring but decisive” piece: a way to make benchmarks comparable across projects (Falcon vs ML-DSA vs Dilithium) without accidentally measuring different assumptions.
- 2026-01-12 - [Explicit Message Lanes for AA + PQ: Preventing Domain-Separation “Wormholes”](https://ethereum-magicians.org/t/27419) - @pipavlo82, 0 replies, EM/ERCs. As AA + PQ/hybrid signatures become practical deployment targets, we risk domain-separation “wormholes”: replay-by-interpretation across surfaces.
- 2026-01-17 - [Explicit Message Lanes for PQ & Hybrid Signatures (avoiding domain-separation wormholes)](https://ethereum-magicians.org/t/27451) - @pipavlo82, 0 replies, EM/Uncategorized. As Account Abstraction and post-quantum / hybrid signatures begin to coexist on Ethereum, we’re quietly accumulating a new class of failure that is not cryptographic, but semantic.
- 2026-01-21 - [Post Quantum transaction signature (PQTS) Breakout Room - Kickoff Call](https://ethereum-magicians.org/t/27554) - @system, 6 replies, EM/Protocol Calls & happenings. Date: Feb 04, 2026 Time: 15:00 UTC First session of the Post Quantum transaction signature (PQTS) Breakout Room
- 2026-01-25 - [ZK + PQ signatures: should lane/domain binding be a public input?](https://ethereum-magicians.org/t/27587) - @pipavlo82, 0 replies, EM/Uncategorized. As Account Abstraction and post-quantum / hybrid signatures start to coexist on Ethereum, I think we’re quietly accumulating a new class of failure modes.
- 2026-01-27 - [HQRUS: Hash-Based Quantum-Resistant Upgrade Shield](https://ethereum-magicians.org/t/27603) - @lightning-li, 2 replies, EM/EIPs. This EIP proposes Hash-Based Quantum-Resistant Upgrade Shield (HQRUS), a framework designed to establish a proactive security shield for Ethereum accounts before a specific quantum-resistant (QR) signature algorithm is finalized.
- 2026-02-10 - [Post Quantum transaction signature (PQTS) Breakout #2](https://ethereum-magicians.org/t/27699) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, February 18, 2026 at 15:00 UTC (60 minutes)
- 2026-02-26 - [Post Quantum transaction signature (PQTS) Breakout #3](https://ethereum-magicians.org/t/27831) - @system, 3 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, March 04, 2026 at 15:00 UTC (60 minutes)
- 2026-02-26 - [Post Quantum migrations, Crypto-agility and how to prevent EIP-7932 from failing](https://ethereum-magicians.org/t/27836) - @SirSpudlington, 7 replies, EM/EIPs. At the current moment the correct path to post quantum Ethereum transactions looks more like Shibuya Crossing, there are too many proposals all with different ways of doing the same fundamental thing.
- 2026-03-04 - [Achieving Quantum Safety Through Ephemeral Key Pairs and Account Abstraction](https://ethresear.ch/t/24273) - @mvicari, 1 reply, ER/Cryptography. We propose a quantum-safe wallet design that requires no changes to Ethereum’s signature schemes or protocol rules.
- 2026-03-13 - [Post Quantum transaction signature (PQTS) Breakout #4](https://ethereum-magicians.org/t/27981) - @system, 4 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, March 18, 2026 at 15:00 UTC (60 minutes)
- 2026-03-17 - [What if post-quantum Ethereum doesn’t need signatures at all?](https://ethresear.ch/t/24427) - @0xjasonw, 17 replies, ER/zk-s[nt]arks. Current PQC migration plans assume we must verify post-quantum signatures — either on-chain (kilobytes per tx) or inside ZK circuits (millions of constraints).
- 2026-03-19 - [Post-Quantum Threats to Ethereum Privacy](https://ethresear.ch/t/24450) - @namnc, 2 replies, ER/Privacy. For long-lived confidentiality surfaces exposed to harvest-now-decrypt-later, privacy migration is more time-sensitive than authentication migration — nothing can prevent an adversary from decrypting harvested ciphertexts using quantum computers in the future, while signature forgery is at least partially remediable through hard forks...
- 2026-03-23 - [Post Quantum transaction signature (PQTS) Breakout #5](https://ethereum-magicians.org/t/28049) - @system, 2 replies, EM/Protocol Calls & happenings. Lattice HD Wallets: Post-Quantum BIP32 Hierarchical Deterministic Wallets from Lattice Assumptions
- 2026-04-09 - [Post Quantum transaction signature (PQTS) Breakout #6](https://ethereum-magicians.org/t/28190) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, April 15, 2026 at 13:00 UTC (60 minutes)
- 2026-04-22 - [Post Quantum transaction signature (PQTS) Breakout #7](https://ethereum-magicians.org/t/28316) - @system, 2 replies, EM/Protocol Calls & happenings. NiceTry: Ephemeral Keys Architecture for Quantum Safety - Riva Labs
- 2026-05-12 - [Post Quantum transaction signature (PQTS) Breakout #8](https://ethereum-magicians.org/t/28504) - @system, 2 replies, EM/Protocol Calls & happenings. Pruning Hypertrees for the Lax and Lazy - conduition
- 2026-05-19 - [EVM Verification of WHIR over a 31-bit Field](https://ethresear.ch/t/24902) - @alxkzmn, 0 replies, ER/zk-s[nt]arks. We implemented a Solidity verifier for standalone WHIR as a PCS over the 31-bit KoalaBear field.[1] WHIR[2] is a hash-based, transparent IOPP for constrained Reed–Solomon codes that is plausibly post-quantum sound.
- 2026-05-26 - [Post Quantum transaction signature (PQTS) #9](https://ethereum-magicians.org/t/28618) - @system, 4 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, May 27, 2026 at 13:00 UTC (60 minutes)
- 2026-06-09 - [Post Quantum transaction signature #10](https://ethereum-magicians.org/t/28749) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, June 10, 2026 at 13:00 UTC (60 minutes)
- 2026-06-12 - [SPHINCS minus : Efficient Stateless Post-Quantum Signature Verification on the EVM](https://ethresear.ch/t/25165) - @nicocsgy, 0 replies, ER/Cryptography. Quantum computers will eventually break ECDSA, the signature scheme that secures Ethereum and Bitcoin accounts today.
- 2026-06-16 - [Post Quantum transaction signature #11](https://ethereum-magicians.org/t/28806) - @system, 2 replies, EM/Protocol Calls & happenings. FORS contract formal verification - Ricardo Perello
- 2026-07-20 - [Post Quantum transaction signature (PQTS) Breakout #12](https://ethereum-magicians.org/t/29041) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 22, 2026 at 13:00 UTC (60 minutes)
- 2026-07-31 - [EIP-8355: Precompiles for ML-DSA verification](https://ethereum-magicians.org/t/29211) - @shemnon, 19 replies, EM/EIPs. Three precompiles that verify FIPS 204 ML-DSA signatures at NIST security levels II, III, and V (parameter sets ML-DSA-44, 65, and 87).
- 2026-08-12 - [Post Quantum transaction signature (PQTS) Breakout #13](https://ethereum-magicians.org/t/29403) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, August 19, 2026 at 13:00 UTC (60 minutes)
- 2026-08-16 - [Ethereum lessons from a live end-to-end PQ proof-native protocol](https://ethresear.ch/t/25730) - @ignotusnemo, 6 replies, ER/Architecture. There is a lot of discussion here about what an end-to-end post-quantum blockchain stack should eventually look like.
- 2026-08-28 - [Proposed PQ upgrade for ecrecover](https://ethresear.ch/t/25844) - @mirabelenkiy-circle, 11 replies, ER/Cryptography. Many EVM contracts deployed today use to verify ECDSA signatures and are thus vulnerable to quantum attacks.
- 2026-08-31 - [Poseidon2b is secure!](https://ethresear.ch/t/25865) - @ignotusnemo, 4 replies, ER/Cryptography. There is already a topic here claiming that “Poseidon hash for Ethereum is NOT secure!”
- 2026-09-01 - [Post Quantum transaction signature (PQTS) Breakout #14](https://ethereum-magicians.org/t/29552) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, September 02, 2026 at 13:00 UTC (60 minutes)
- 2026-09-14 - [Post Quantum transaction signature (PQTS) Breakout #15](https://ethereum-magicians.org/t/29668) - @system, 2 replies, EM/Protocol Calls & happenings. New Testnet http://daisugi.fyi:3000 - Giulio Rebuffo + Riva Labs
- 2026-09-15 - [Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers](https://ethresear.ch/t/26003) - @pardis-toolabi, 0 replies, ER/Cryptography. A field guide to choosing between lattice and hash-based signatures
- 2026-09-28 - [Post Quantum transaction signature (PQTS) Breakout #16](https://ethereum-magicians.org/t/29791) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, September 30, 2026 at 13:00 UTC (60 minutes)
- 2026-10-08 - [Exposing an ISA for post-quantum proofs on Ethereum](https://ethresear.ch/t/26136) - @soispoke, 3 replies, ER/Cryptography. EIP-8288 lets transactions depend on post-quantum signatures (leanSPHINCS) and STARK proofs (leanSTARK) that are verified outside the EVM.
- 2026-10-23 - [Post Quantum transaction signature (PQTS) Breakout #17](https://ethereum-magicians.org/t/30058) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, October 28, 2026 at 14:00 UTC (60 minutes)
- 2026-10-30 - [Post-quantum signatureless authorization with recursive verification](https://ethresear.ch/t/26196) - @ignotusnemo, 2 replies, ER/Cryptography. Digital signatures control who can spend funds, issue commands and authorize requests.
- 2026-11-02 - [EIP-8483: Post-Quantum Material Registration](https://ethereum-magicians.org/t/30186) - @potuz, 0 replies, EM/EIPs core. This thread is to discuss EIP PQ-Migration
- 2026-11-08 - [Solving PQC Bandwidth via Nybrind Wiesner Money & Lattice HSMs](https://ethresear.ch/t/26229) - @AfeRisT_D, 2 replies, ER/Cryptography. I would like to propose a conceptual hardware framework aimed at solving the PQC migration deadlock regarding network bandwidth and validator node security.
- 2026-11-09 - [Post Quantum transaction signature (PQTS) Breakout #18](https://ethereum-magicians.org/t/30321) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, November 11, 2026 at 14:00 UTC (60 minutes)
- 2026-11-11 - [An Ethlabs view on post-quantum and post-AI timelines: pqai27](https://ethereum-magicians.org/t/30351) - @caspar, 3 replies, EM/Uncategorized. This is Ethlabs’ view on post-quantum and post-AI timelines and how we think Ethereum’s protocol layer should prioritize them, after spending a week with coredevs at Devcon.
- 2026-11-17 - [Thoughts on pqai, Hegota, and FOCIL](https://ethereum-magicians.org/t/30421) - @soispoke, 2 replies, EM/Uncategorized. Let’s accelerate pqai without rushing or stopping everything else.
- 2026-11-18 - [Post Quantum transaction signature (PQTS) Breakout #19](https://ethereum-magicians.org/t/30431) - @system, 0 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, November 25, 2026 at 14:00 UTC (60 minutes)

### A.2 PQ consensus and lean (71)

- 2020-04-12 - [Attestation aggregation heuristics](https://ethresear.ch/t/7265) - @farazdagi, 11 replies, ER/Sharding. Context: I work at Prysmatic Labs, and at the moment looking for ways to improve how attestations are aggregated in Prysm client.
- 2021-12-25 - [Leveraging SNARK proof aggregation to achieve large scale PBFT-based consensus](https://ethresear.ch/t/11588) - @jieyilong, 8 replies, ER/zk-s[nt]arks. PBFT-based consensus protocols provide some good properties such as fast finality over chain-based protocols (e.g.
- 2022-04-14 - [Discussion thread for single-slot finality](https://ethereum-magicians.org/t/8917) - @vbuterin, 6 replies, EM/Primordial Soup. See: Paths toward single-slot finality - HackMD
- 2022-11-16 - [Horn: Collecting signatures for faster finality](https://ethresear.ch/t/14219) - @asn, 0 replies, ER/Consensus. This post proposes Horn, a two-layer signature aggregation protocol which allows the Ethereum consensus layer to aggregate attestations from the entire validator set, every slot, even with 1 million validators.
- 2023-02-28 - [A simple Single Slot Finality protocol](https://ethresear.ch/t/14920) - @fradamt, 0 replies, ER/Consensus. With withdrawals being enabled on mainnet in the upcoming fork, the initial phase of Ethereum’s transition to Proof of Stake, began with the Beacon chain launch and continued with the Merge, is nearly completed.
- 2023-09-22 - [Single Slot Finality](https://ethresear.ch/t/16700) - @niconiconi, 3 replies, ER/Proof-of-Stake. We thank Mary Maller, Zhengfei Zhang, Luke Pearson and Ibrahim Yusufali for their insightful discussion.
- 2023-11-10 - [Signature Merging for Large-Scale Consensus](https://ethresear.ch/t/17386) - @asn, 3 replies, ER/Cryptography. We first present the bitfield merge problem in the context of the Ethereum consensus protocol.
- 2023-11-20 - [Collecting attestations with gossip protocols in a single slot](https://ethresear.ch/t/17470) - @jtapolcai, 0 replies, ER/Consensus. The challenge is to collect cryptographic signatures from close to a million validators distributed worldwide on the network within 12 seconds without requiring high bandwidth internet connections from any of the validator nodes.
- 2023-11-28 - [Flooding Protocol for Collecting Attestations in a Single Slot](https://ethresear.ch/t/17553) - @jtapolcai, 4 replies, ER/Consensus. The challenge is collecting cryptographic signatures from nearly a million validators distributed globally across the network within 12 seconds, without needing high-bandwidth internet connections from any consensus nodes.
- 2024-01-07 - [Single slot finality based on discrete deposits](https://ethresear.ch/t/18199) - @LiveDuo, 2 replies, ER/Proof-of-Stake. A few weeks ago, I’ve read Vitalik’s post on Single Slot Finality (SSF) and left both excited and a little disheartened.
- 2024-06-28 - [Orbit SSF: solo-staking-friendly validator set management for SSF](https://ethresear.ch/t/19928) - @fradamt, 3 replies, ER/11. Much of the post came together during a week of in-person whiteboarding with RIG and wannabe RIGs like myself, Ansgar and Toni.
- 2024-09-20 - [Vorbit SSF with circular and spiral finality: validator selection and distribution](https://ethresear.ch/t/20464) - @aelowsson, 0 replies, ER/Proof-of-Stake. Ethereum will transition to single-slot finality (SSF) to provide fast and strong economic guarantees that transactions included in a block will not revert.
- 2024-11-07 - [Orbit SSF in Practice](https://ethresear.ch/t/20943) - @Giulio2002, 0 replies, ER/Proof-of-Stake. I would like to thank @fradamt and @potuz for their review and insights
- 2024-11-18 - [Proving multi-client Beam chain](https://ethresear.ch/t/21027) - @mratsim, 6 replies, ER/Consensus. I have a couple questions to make sure zkVM teams support the Beam chain proposal as best as possible.
- 2025-01-12 - [Decentralized Attestation Aggregation with Quorum Certification based Single-Slot-Finality](https://ethresear.ch/t/21429) - @AmbitionCX, 0 replies, ER/Consensus. In the current Ethereum consensus protocol, validators responsible for a specific slot are divided into different (maximal 64) committees.
- 2025-01-26 - [Consolidation incentives in Orbit/Vorbit SSF](https://ethresear.ch/t/21593) - @aelowsson, 0 replies, ER/11. A key proposition of Orbit SSF is that validators rotate based on size, such that those with larger balances are active more frequently, while still giving all validators roughly equal yield.
- 2025-01-30 - [Native Rollup for 3SF](https://ethresear.ch/t/21632) - @adust09, 0 replies, ER/Uncategorized. In this proposal, we introduce a new architecture that aims to further improve user experience(UX) by combining Native Rollup with 3-Slot Finality (3SF).
- 2025-02-26 - [Beam call #1](https://ethereum-magicians.org/t/23004) - @system, 0 replies, EM/Protocol Calls & happenings. Prev: Initial Call Meeting Date/Time: Friday 2025/2/14 at 15:00 UTC Meeting Duration: 1.5 hours
- 2025-03-17 - [Beam chain | call #3 | April 4, 2025](https://ethereum-magicians.org/t/23171) - @system, 0 replies, EM/Protocol Calls & happenings. Update: Shorter aggregate signatures and simpler to audit verifiers
- 2025-04-04 - [Beam call 01 (beam teams) | Feb 14, 2025](https://ethereum-magicians.org/t/23381) - @system, 0 replies, EM/Protocol Calls & happenings. Prev: Initial Call Meeting Date/Time: Friday 2025/2/14 at 15:00 UTC Meeting Duration: 1.5 hours
- 2025-04-04 - [Beam call 02 (post-quantum cryptography) | Feb 28, 2025](https://ethereum-magicians.org/t/23382) - @system, 0 replies, EM/Protocol Calls & happenings. Prev: Call #1 Meeting Date/Time: Friday 2025/2/28 at 14:00 UTC Meeting Duration: 1 hour
- 2025-04-04 - [Beam call #2 (post-quantum cryptography) | Feb 28, 2025](https://ethereum-magicians.org/t/23383) - @system, 0 replies, EM/Protocol Calls & happenings. Prev: Call #1 Meeting Date/Time: Friday 2025/2/28 at 14:00 UTC Meeting Duration: 1 hour
- 2025-04-04 - [Beam call #1 (beam teams) | Feb 14, 2025](https://ethereum-magicians.org/t/23384) - @system, 0 replies, EM/Protocol Calls & happenings. Prev: Initial Call Meeting Date/Time: Friday 2025/2/14 at 15:00 UTC Meeting Duration: 1.5 hours
- 2025-04-10 - [Beam call #4 (exit queue) | April 18, 2025](https://ethereum-magicians.org/t/23453) - @system, 0 replies, EM/Protocol Calls & happenings. Facilitator email: ladislaus@ethereum.org // will@ethereum.org Facilitator telegram: @ladislaus0x // @corcoranwill
- 2025-04-10 - [Beam call #5 (APS: attester-proposer separation) | May 2, 2025](https://ethereum-magicians.org/t/23454) - @system, 0 replies, EM/Protocol Calls & happenings. Facilitator email: ladislaus@ethereum.org // will@ethereum.org Facilitator telegram: @ladislaus0x // @corcoranwill
- 2025-04-10 - [Beam call #6 (3SF: 3-slot finality) | May 16, 2025](https://ethereum-magicians.org/t/23455) - @system, 0 replies, EM/Protocol Calls & happenings. Facilitator email: ladislaus@ethereum.org // will@ethereum.org Facilitator telegram: @ladislaus0x // @corcoranwill
- 2025-05-07 - [Lattice-based signature aggregation](https://ethresear.ch/t/22282) - @miha-stopar, 8 replies, ER/Cryptography. This is joint report by David Nevado, Dohoon Kim, and Miha Stopar.
- 2025-05-17 - [Beam call #7 (rainbow staking) | May 30, 2025](https://ethereum-magicians.org/t/24251) - @system, 0 replies, EM/Protocol Calls & happenings. Facilitator email: ladislaus@ethereum.org // will@ethereum.org Facilitator telegram: @ladislaus0x // @corcoranwill
- 2025-07-20 - [Post-Quantum Signature Devnet (aka PQ Devnet) #01 | July 18, 2025](https://ethereum-magicians.org/t/24861) - @system, 0 replies, EM/Protocol Calls & happenings. Technical specifications (signatures, blockchain, networking)
- 2025-07-20 - [Post-Quantum Signature Interop (aka PQ Interop) #01 | July 18, 2025](https://ethereum-magicians.org/t/24862) - @system, 0 replies, EM/Protocol Calls & happenings. Technical specifications (signatures, blockchain, networking)
- 2025-08-01 - [LMD GHOST with ~256 validators and a fast-following finality gadget](https://ethresear.ch/t/22856) - @vbuterin, 20 replies, ER/Uncategorized. Recently, there has been discussion about more aggressive ways to reduce Ethereum’s slot time.
- 2025-08-12 - [Integrating 3SF with ePBS, FOCIL, and PeerDAS](https://ethresear.ch/t/22909) - @luca_zanolini, 0 replies, ER/Proof-of-Stake. In the following, we explore how 3SF can be integrated with ePBS, FOCIL, and PeerDAS.
- 2025-08-24 - [PQ Interop #7, August 27, 2025](https://ethereum-magicians.org/t/25228) - @system, 3 replies, EM/Protocol Calls & happenings. • Spec Finalization - Review spec progress and 3SF mini integration status + confirm dates for M1 and M2 • Python Implementation - Update on SSZ types and remarkalized library setup • Project Board Review - Assign owners and priorities to GitHub project tasks • Signature Container - Confirm variable list approach and finalize...
- 2025-09-02 - [PQ Interop #8, September 3, 2025](https://ethereum-magicians.org/t/25323) - @system, 6 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, September 03, 2025 at 14:00 UTC (60 minutes)
- 2025-09-09 - [PQ Interop #9, September 10, 2025](https://ethereum-magicians.org/t/25400) - @system, 1 reply, EM/Protocol Calls & happenings. leanView related to Build a visualization app for devnet · Issue #40 · leanEthereum/pm · GitHub (Jun)
- 2025-12-11 - [Post Quantum Signature Aggregation: a Folding Approach](https://ethresear.ch/t/23639) - @tcoratger, 0 replies, ER/Cryptography. In Proof-of-Stake systems like Ethereum, digital signatures provide accountability for the hundreds of thousands of validators that secure the network.
- 2026-02-18 - [Post-Quantum (PQ) Interop #28, February 25, 2026](https://ethereum-magicians.org/t/27768) - @system, 2 replies, EM/Protocol Calls & happenings. Devnet-3 : aggregator role separation + subnet aggregation
- 2026-02-27 - [The Real Blocker for Post-Quantum Ethereum Isn’t the Math — It’s Aggregation (and We Don’t Have It Yet)](https://ethereum-magicians.org/t/27839) - @MichaelWinczuk, 1 reply, EM/Primordial Soup. Information Brief: Lattice-Based Post-Quantum Signatures for Ethereum Prepared for the Ethereum Foundation February 2026 (v1.1)
- 2026-02-27 - [Post-Quantum (PQ) Interop #29, March 4, 2026](https://ethereum-magicians.org/t/27849) - @system, 1 reply, EM/Protocol Calls & happenings. Devnet-3 : aggregator role separation + subnet aggregation
- 2026-03-05 - [Post-Quantum (PQ) Interop #30, March 11, 2026](https://ethereum-magicians.org/t/27907) - @system, 2 replies, EM/Protocol Calls & happenings. Devnet-3 : aggregator role separation + subnet aggregation
- 2026-03-17 - [Why Ethereum Needs a Dynamically Available Protocol](https://ethresear.ch/t/24418) - @luca_zanolini, 4 replies, ER/Consensus. Huge thanks to Ben, Francesco, Joachim, Justin, Mikhail, Roberto, Thomas, Vitalik, and Yann for their feedback.
- 2026-03-23 - [Post-Quantum (PQ) Interop #33, March 25, 2026](https://ethereum-magicians.org/t/28054) - @system, 2 replies, EM/Protocol Calls & happenings. Previous call: https://forkcast.org/calls/pqi/031/
- 2026-04-08 - [Post-Quantum (PQ) Interop #34, April 8, 2026](https://ethereum-magicians.org/t/28170) - @system, 2 replies, EM/Protocol Calls & happenings. Devnet-3 : aggregator role separation + subnet aggregation
- 2026-04-09 - [Separator-Based Participation Commitments for Post-Quantum Attestation Aggregation](https://ethresear.ch/t/24622) - @muellerberndt, 0 replies, ER/Consensus. The public Post-quantum Ethereum roadmap points toward larger hash-based validator signatures such as leanXMSS together with proof-based aggregation via leanVM / leanMultisig because post-quantum signatures are too large to rely on BLS-style native aggregation.
- 2026-04-10 - [Post-Quantum (PQ) Interop #35, Apr 15, 2026](https://ethereum-magicians.org/t/28199) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, April 15, 2026 at 14:00 UTC (60 minutes)
- 2026-04-16 - [Post-Quantum (PQ) Interop #36, Apr 22, 2026](https://ethereum-magicians.org/t/28262) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, April 22, 2026 at 14:00 UTC (60 minutes)
- 2026-04-28 - [Post-Quantum (PQ) Interop #37, April 29, 2026](https://ethereum-magicians.org/t/28392) - @system, 2 replies, EM/Protocol Calls & happenings. Previous call: https://forkcast.org/calls/pqi/036/
- 2026-05-05 - [Post-Quantum (PQ) Interop #38, May 6, 2026](https://ethereum-magicians.org/t/28442) - @system, 2 replies, EM/Protocol Calls & happenings. Multifork spec architecture: Multi-fork architecture: roadmap and tracking issue · Issue #686 · leanEthereum/leanSpec · GitHub
- 2026-05-13 - [Post-Quantum (PQ) Interop #39, May 13, 2026](https://ethereum-magicians.org/t/28517) - @system, 2 replies, EM/Protocol Calls & happenings. Specifications for cryptography in Ethereum: https://github.com/ethereum/cryptography-specs
- 2026-05-20 - [RANDAO Breaks at L*: A Post-Quantum VRF for Ethereum](https://ethresear.ch/t/24906) - @arianaraghi, 4 replies, ER/Cryptography. At the L* milestone, BLS keys are retired. The current mechanism fails entirely.
- 2026-05-20 - [Post-Quantum (PQ) Interop #40, May 20, 2026](https://ethereum-magicians.org/t/28576) - @system, 2 replies, EM/Protocol Calls & happenings. devnet5 PR: Aggregated block proof - devnet5 by anshalshukla · Pull Request #717 · leanEthereum/leanSpec · GitHub
- 2026-05-27 - [Post-Quantum (PQ) Interop #41, May 27, 2026](https://ethereum-magicians.org/t/28635) - @system, 3 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, May 27, 2026 at 14:00 UTC (60 minutes)
- 2026-06-03 - [Post-Quantum (PQ) Interop #42, June 3, 2026](https://ethereum-magicians.org/t/28694) - @system, 2 replies, EM/Protocol Calls & happenings. post quantum public key registry post: https://ethresear.ch/t/exploring-the-design-space-for-a-post-quantum-public-key-registry-for-ethereum-validators/25040
- 2026-06-05 - [EIP-8288: Frame type for PQ sig and STARK aggregation](https://ethereum-magicians.org/t/28723) - @vbuterin, 14 replies, EM/EIPs. Adds a frame type for quantum-resistant Signature and STARK Aggregation
- 2026-06-08 - [Post-Quantum VRF for Ethereum - ethresear.ch cross post](https://ethereum-magicians.org/t/28743) - @aryaethn, 0 replies, EM/Magicians. At the L* milestone, BLS keys are retired. The current mechanism fails entirely.
- 2026-06-10 - [Post-Quantum (PQ) Interop #43, June 10, 2026](https://ethereum-magicians.org/t/28761) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, June 10, 2026 at 14:00 UTC (60 minutes)
- 2026-06-12 - [EIP-8292: PQ Attestation Aggregators](https://ethereum-magicians.org/t/28778) - @anshalshukla, 0 replies, EM/EIPs core. Discussion topic for EIP-8292: PQ Attestation Aggregators PR: Add EIP: Post-Quantum(PQ) Attestation Aggregators by anshalshukla · Pull Request #11777 · ethereum/EIPs · GitHub
- 2026-06-17 - [Post-Quantum (PQ) Interop #44, June 17, 2026](https://ethereum-magicians.org/t/28822) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, June 17, 2026 at 14:00 UTC (60 minutes)
- 2026-06-24 - [Post-Quantum (PQ) Interop #45, June 24, 2026](https://ethereum-magicians.org/t/28854) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, June 24, 2026 at 14:00 UTC (60 minutes)
- 2026-07-01 - [Post-Quantum (PQ) Interop #46, July 1, 2026](https://ethereum-magicians.org/t/28905) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 01, 2026 at 14:00 UTC (60 minutes)
- 2026-07-06 - [The Extremely Lean Chain](https://ethresear.ch/t/25369) - @vbuterin, 6 replies, ER/Proof-of-Stake. The goal of this post will be to show how the Ethereum consensus chain, in the context of “Lean” upgrades (single-slot finality, recursive-STARK-based quantum-resistant signature aggregation…) can be designed to aggressively minimize state requirements, by pushing responsibility to stakers to manage and occasionally ZK-prove their state.
- 2026-07-06 - [Lean Execution: a holistic approach to secure, efficient, adaptive, and resourceful execution throughput to scale the world-computer](https://ethresear.ch/t/25374) - @conalloreilly, 0 replies, ER/Sharding. a holistic approach to secure, efficient, adaptive, and resourceful execution throughput to scale the world-computer
- 2026-07-08 - [Post-Quantum (PQ) Interop #47, July 8, 2026](https://ethereum-magicians.org/t/28972) - @system, 3 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 08, 2026 at 14:00 UTC (60 minutes)
- 2026-07-22 - [Post-Quantum (PQ) Interop #48, July 22, 2026](https://ethereum-magicians.org/t/29061) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 22, 2026 at 14:00 UTC (60 minutes)
- 2026-07-29 - [Post-Quantum (PQ) Interop #49, July 29, 2026](https://ethereum-magicians.org/t/29204) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 29, 2026 at 14:00 UTC (60 minutes)
- 2026-08-18 - [Formally Verified Security for PQ-DAS / leanDA](https://ethresear.ch/t/25746) - @b-wagn, 0 replies, ER/Cryptography. The post and a detailed security proof outline was written by the human author, the translation to Lean was done with massive help of AI.
- 2026-09-21 - [Etheorem update: the complete executable consensus specs written in Lean 4](https://ethresear.ch/t/26063) - @leolara, 0 replies, ER/Consensus. In May this year we started working on Etheorem, the complete executable consensus specs in Lean 4
- 2026-11-08 - [Folding vs full-verifier recursion for PQ signature aggregation in leanVM: measurements and negative results](https://ethresear.ch/t/26227) - @arianaraghi, 0 replies, ER/Cryptography. On an 8 GB M2 running leanVM at commit df7d122, hash-based accumulation did not beat leanVM’s full-verifier recursion inside an aggregator.
- 2026-11-12 - [EIP Draft: Run leanVM aggregation in shadow mode alongside BLS until PQ/AI day](https://ethereum-magicians.org/t/30367) - @sauliusgrigaitis, 0 replies, EM/EIPs. This proposal introduces post-quantum signature aggregation with leanVM in shadow mode.
- 2026-11-16 - [Exploring post-quantum signature aggregation for EIP-8288](https://ethresear.ch/t/26261) - @manel1874, 0 replies, ER/Cryptography. Nowadays, the wallet ecosystem contains a plethora of features depending on different security models.
- 2026-11-18 - [EIP-8288: the networking side of recursive aggregation](https://ethresear.ch/t/26263) - @cskiraly, 0 replies, ER/Networking. EIP-8288, by Vitalik Buterin and Thomas Coratger, specifies the Recursive-STARK-based bandwidth-efficient mempool that Vitalik Buterin proposed in an earlier post on this forum.

### A.3 Consensus protocol design (56)

- 2018-04-08 - [Cryptoeconomic signature aggregation](https://ethresear.ch/t/1659) - @JustinDrake, 15 replies, ER/Sharding. We present a signature aggregation scheme intended as a possible alternative to BLS signatures in the context of committee voting, with applications such as committee-based notorisation and fork-free sharding.
- 2018-04-24 - [Another way of understanding what cryptoeconomic aggregated signatures do](https://ethresear.ch/t/1819) - @vbuterin, 1 reply, ER/Cryptography. A cryptoeconomic aggregate signature (CAS) allows a node to make a claim of the form “either this sample of validators all signed off on what I am building, or I am burning my deposit”.
- 2018-04-25 - [Cryptoeconomic aggregate signatures for the main chain](https://ethresear.ch/t/1833) - @vbuterin, 0 replies, ER/Sharding. Cryptoeconomic aggregate signatures (CAS) could be used to reduce forking in RANDAO-based main chains.
- 2018-05-31 - [Pragmatic signature aggregation with BLS](https://ethresear.ch/t/2105) - @JustinDrake, 37 replies, ER/Sharding. We suggest using BLS signature aggregation as a pragmatic medium-term solution to the signature verification bottleneck of sharding and Casper, later replacing it with STARK-based aggregation for quantum security.
- 2018-09-03 - [Precompiled SNARK pairing for BLS signatures?](https://ethresear.ch/t/3196) - @kladkogex, 7 replies, ER/zk-s[nt]arks. We are thinking to implement BLS signature verification using the bn128 Ate pairing verification implemented in SNARK-related precompiled contracts.
- 2018-10-24 - [Fast Multi-Signature Aggregation protocol](https://ethresear.ch/t/3912) - @nikkolasg, 7 replies, ER/Sharding. At Pegasys R&D, we are currently working on a fast multi-signature aggregation protocol at scale in the presence of Byzantine nodes.
- 2018-12-11 - [Signed message accumulator based on BLS signature aggregation](https://ethresear.ch/t/4558) - @irakliy81, 7 replies, ER/Cryptography. It seems to me that BLS signature aggregation can be easily used as a very efficient accumulator of signed messages.
- 2019-03-11 - [Reducing the verification cost of a SNARK through hierarchical aggregation](https://ethresear.ch/t/5128) - @AlexandreBelling, 12 replies, ER/zk-s[nt]arks. Hi all, I have been working for a few month on a scheme named Boojum to reduce the cost of a snark verification.
- 2019-05-03 - [Fast verification of multiple BLS signatures](https://ethresear.ch/t/5407) - @vbuterin, 15 replies, ER/Sharding. Suppose that you received n signatures, S_1 … S_n, where each signature S_i is itself an aggregate signature with pubkeys P_{i,j} and messages M_{i,j} for 1 \le j \le m_i.
- 2019-05-07 - [An off-chain BLS-aggregation scheme which might reduce the casper finalization to <= 1 min](https://ethresear.ch/t/5427) - @lucian, 3 replies, ER/Sharding. Justin’s BLS signature aggregation[1] aggregates the signatures in about 9 minutes.
- 2019-07-23 - [Question of bls signature](https://ethresear.ch/t/5862) - @yyyyyp, 10 replies, ER/Miscellaneous. Can you tell me the progress of BLS signature.Such as the specifics of the BLS’s integration with consensus, the efficiency of the validation of signature aggregation.
- 2020-03-17 - [BLS signatures to overcome data availability issues and exit games in Plasma](https://ethresear.ch/t/7137) - @mharishankar, 2 replies, ER/7. Hi folks, We have developed a mechanism based on BLS signature aggregation to enable Plasma-style smart-contracts, that overcome the data availability problem and avoid exit games.
- 2020-08-15 - [Adding cross-transaction BLS signature aggregation to ethereum](https://ethresear.ch/t/7844) - @vbuterin, 3 replies, ER/Cryptography. BLS signature aggregation is a powerful technology that allows many signatures for many messages signed by many keys to be compressed into a single signature, which can be verified against the entire set of (message, pubkey) pairs that it represents simultaneously.
- 2020-08-31 - [BLS Signatures in Solidity](https://ethresear.ch/t/7919) - @liangcc, 6 replies, ER/Tools. Thank @kilic, @jannikluhn, and @Mikerah for the review and the advice
- 2021-05-31 - [Kate Commitments for aggregated off-chain voting](https://ethresear.ch/t/9682) - @nikeshnazareth, 10 replies, ER/Cryptography. I had an idea for aggregating votes off-chain and validating them on-chain with Kate commitments and BLS signatures.
- 2022-07-12 - [Distributed Validator middlewares and the aggregation duty](https://ethresear.ch/t/13044) - @OisinKyne, 5 replies, ER/Proof-of-Stake. Ethereum’s beacon chain consensus spec has always been very carefully designed to enable multi-party compute solutions, such as distributed validator technology (DVT), without being opinionated as to their implementation architectures.
- 2022-11-11 - [Reorg resilience and security in post-SSF LMD-GHOST](https://ethresear.ch/t/14164) - @fradamt, 2 replies, ER/Consensus. The consensus protocol of Ethereum is a hybrid protocol, combining an “available protocol”, LMD-GHOST, with a finality gadget, Casper-FFG.
- 2023-05-25 - [Why enshrine Proposer-Builder Separation? A viable path to ePBS](https://ethresear.ch/t/15710) - @mikeneuder, 29 replies, ER/Proof-of-Stake. ; Proposer-Builder Separation (PBS) decouples the task of block proposing (done by PoS validators) from block building (done most profitably by MEV searchers).
- 2023-08-03 - [Three dichotomies in ePBS](https://ethresear.ch/t/16267) - @potuz, 2 replies, ER/Proof-of-Stake. It has come to my attention that there are very much contending forces trying to shape the future, or even the existence, of ePBS.
- 2023-08-04 - [Relays in a post-ePBS world](https://ethresear.ch/t/16278) - @mikeneuder, 12 replies, ER/Proof-of-Stake. \cdot by mike, jon, hasu, tomasz, chris, & toni based on discussions with justin, caspar, & stokes august 4, 2023 \cdot tl;dr; Continued ePBS research and the evolving landscape have made it clear that the incentive to use relays will likely remain even if we enshrine a PBS mechanism.
- 2023-09-11 - [Streamlining fast finality](https://ethresear.ch/t/16591) - @fradamt, 0 replies, ER/Consensus. As seen in this previous ethresearch post and in this paper, one way to get an SSF protocol is to modify RLMD-GHOST (a slight variant of LMD-GHOST) by adding one round to it.
- 2023-09-21 - [🛡️ Making PEPC-DVT private with BLS Blinded Multi-Signatures](https://ethresear.ch/t/16692) - @diego, 2 replies, ER/Cryptography. PEPC-DVT can keep the block secret while obtaining signatures from the DVT network, thanks to BLS Blinded Multi-Signatures.
- 2023-12-27 - [Sticking to 8192 signatures per slot post-SSF: how and why](https://ethresear.ch/t/17989) - @vbuterin, 40 replies, ER/Proof-of-Stake. A major difference between Ethereum and most other (finality-bearing) proof of stake systems is that Ethereum tries to support a very high number of validators: we currently have 895,000 validator objects and a naive Zipf’s law analysis implies that this corresponds to tens of thousands of unique invididuals/entities.
- 2024-02-12 - [Minimal ePBS - Beacon Chain Changes](https://ethresear.ch/t/18653) - @terence, 0 replies, ER/10. This document marks the beginning of a series in which I will discuss ePBS and its essential components from the Proof of Stake beacon chain perspective, excluding detailed coverage of the fork choice, networking, validators, and builders, which will be addressed in future posts.
- 2024-02-20 - [ePBS design constraints](https://ethresear.ch/t/18728) - @potuz, 3 replies, ER/Proof-of-Stake. We characterize the problem that enshrining proposer-builder separation into the core Ethereum protocol tries to solve.
- 2024-04-08 - [Block-auction ePBS versus Execution Ticket](https://ethresear.ch/t/19232) - @terence, 0 replies, ER/10. This writeup compares ePBS and ET in their current sppec forms.
- 2024-04-12 - [EIP-7732: Enshrined Proposer-Builder Separation (ePBS)](https://ethereum-magicians.org/t/19634) - @potuz, 3 replies, EM/EIPs core. Creating a topic for discussions EIP-7732
- 2024-04-30 - [Builder Reveal Timing Game in ePBS](https://ethresear.ch/t/19424) - @terence, 0 replies, ER/Uncategorized. This post starts by analyzing the advantages of consensus and execution block timing games both before and after the ePBS setting, focusing on the preparation time available to the next slot’s proposer/builder for the subsequent slot.
- 2024-06-11 - [Block Proposing & Validating Timelines for 1.) MEV-Boost, 2.) ePBS, and 3.) ePBS with MEV-Boost](https://ethresear.ch/t/19782) - @terence, 0 replies, ER/10. This writeup summarizes the timeline differences between ePBS and MEV-Boost using inequalities.
- 2024-07-23 - [Builder Bidding Behaviors in ePBS](https://ethresear.ch/t/20129) - @terence, 16 replies, ER/Economics. Builder bidding strategies in the MEV-Boost world have been studied extensively over some time.
- 2024-07-27 - [ePBS Metagame: SSP peacekeeping and alternative public service](https://ethresear.ch/t/20162) - @maxkoeg, 4 replies, ER/Economics. Alongside Enshrined Proposer-Builder Separation, MEV-Burn is expected to produce a major shift in many on-chain economic and social dynamics.
- 2024-08-23 - [A Note on Equivocation in Slot Auction ePBS](https://ethresear.ch/t/20331) - @Julian, 5 replies, ER/Proof-of-Stake. Whether we want to implement slot auctions into ePBS is an active discussion area, and support for slot auctions was signaled in the seventh ePBS breakout call.
- 2024-09-19 - [Trusted Advantage in Slot Auction ePBS](https://ethresear.ch/t/20456) - @Julian, 2 replies, ER/11. ePBS facilitates the fair exchange between a beacon proposer and a block producer.
- 2024-09-19 - [FOCIL Resource Design Considerations](https://ethresear.ch/t/20457) - @terence, 0 replies, ER/10. This document was motivated by our work on the FOCIL consensus spec, where we realized that the protocol required more thoughtful consideration around resource constraints since certain details were not explicitly specified in the FOCIL Ethereum research post.
- 2024-11-04 - [3-Slot-Finality: SSF is not about "Single" Slot](https://ethresear.ch/t/20927) - @saltiniroberto, 1 reply, ER/Consensus. ; In this post, we introduce 3-Slot Finality (3SF), a protocol designed to finalize blocks proposed by an honest proposer within 3 slots when network latency is bounded by a known value \Delta – even if subsequent proposers might be dishonest – while requiring only one voting phase per slot.
- 2024-11-04 - [EIP-7805: Committee-based, Fork-choice enforced Inclusion Lists (FOCIL)](https://ethereum-magicians.org/t/21578) - @soispoke, 15 replies, EM/EIPs core. Discussion thread for Committee-based, Fork-choice enforced Inclusion Lists (FOCIL) EIP by soispoke · Pull Request #9010· ethereum/EIPs · GitHub
- 2025-03-01 - [Uncouple execution payload from beacon block](https://ethereum-magicians.org/t/23029) - @g11in, 2 replies, EM/EIPs core. Currently the beacon block in ethereum consensus embeds the transactions in field of .
- 2025-03-31 - [Paths to SSF revisited](https://ethresear.ch/t/22052) - @barnabe, 0 replies, ER/11. Our previous post revisited local building, questioning its contribution to network goals such as censorship-resistance, scaling or verifiability.
- 2025-04-25 - [Relay Inclusion Lists](https://ethresear.ch/t/22218) - @kubimens, 8 replies, ER/10. Co-authored by Michael and Kubi (Gattaca). Special thanks to Thomas, Julian, Toni, Ladi, Justin, Auston and Max for their feedback and suggestions.
- 2025-04-27 - [Auditable Builder Bids with Optimistic Attestations in ePBS](https://ethresear.ch/t/22224) - @aelowsson, 1 reply, ER/10. Enshrined proposer–builder separation (ePBS), specified in EIP-7732, is a proposed update to Ethereum that facilitates trustless interaction between builder and beacon proposer.
- 2025-05-26 - [EIP-7805 Fork-Choice Inclusion Lists (FOCIL) as a candidate for Glamsterdam](https://ethereum-magicians.org/t/24342) - @soispoke, 2 replies, EM/EIPs. This document follows a template designed by @timbeiko to propose a headliner for a fork inclusion.
- 2025-07-10 - [ePBS 🤝 FOCIL compatibility](https://ethereum-magicians.org/t/24777) - @soispoke, 0 replies, EM/Magicians. In this short note, we demonstrate that ePBS (EIP-7732) and FOCIL (EIP-7805) can be integrated without conflict.
- 2025-11-19 - [Dynamic Penalties for ePBS](https://ethresear.ch/t/23472) - @jcschlegel, 0 replies, ER/Consensus. We propose dynamic penalties as an improvement of the current ePBS design.
- 2025-12-19 - [FOCIL Readiness for Hegotá](https://ethereum-magicians.org/t/27245) - @jihoonsong, 2 replies, EM/Magicians. FOCIL stands for FOrk Choice–enforced Inclusion Lists and is described in EIP-7805, which is currently considered for inclusion (CFI) in the Hegotá fork.
- 2026-01-20 - [Native DVT for Ethereum staking](https://ethresear.ch/t/23894) - @vbuterin, 19 replies, ER/Proof-of-Stake. Distributed validator technology (DVT) is a way for Ethereum stakers to stake without fully relying on one single node.
- 2026-01-27 - [Hegotá Headliner Proposal: FOCIL, EIP-7805](https://ethereum-magicians.org/t/27604) - @soispoke, 2 replies, EM/Primordial Soup. FOCIL as specified in EIP-7805 stands for FOrk Choice–enforced Inclusion Lists, which is currently considered for inclusion (CFI) in the Hegotá fork.
- 2026-03-16 - [FOCIL 🤝 Native Account Abstraction](https://ethereum-magicians.org/t/27999) - @soispoke, 1 reply, EM/Magicians. FOCIL checks omitted inclusion list (IL) transactions using a cheap nonce/balance proxy against post-state.
- 2026-04-01 - [Same-Slot Decryption for LUCID: Optional N Execution with N+1 Fallback](https://ethresear.ch/t/24576) - @murat, 3 replies, ER/Privacy. Encrypted mempools eliminate toxic mev but introduce a timing problem.
- 2026-04-10 - [EIP-8222: Lean Staking](https://ethereum-magicians.org/t/28196) - @dmpierre, 5 replies, EM/EIPs. Lean Staking is an L1-native, two-phase staking protocol that breaks the public link between Ethereum deposit addresses and consensus layer validator keys.
- 2026-05-18 - [Mini-Blocks: SSV-Backed Sub-Slot Auctions for Ethereum PBS](https://ethresear.ch/t/24898) - @MatheusFranco99, 0 replies, ER/Economics. This work has been done in collaboration with Gal Rogozinski.
- 2026-05-25 - [Formalizing FOCIL in Lean 4](https://ethresear.ch/t/24950) - @rahul, 0 replies, ER/Consensus. FOCIL (EIP-7805) is the censorship-resistance headliner scheduled for Hegotá.
- 2026-06-04 - [EIP-8282: Builder Execution Requests](https://ethereum-magicians.org/t/28699) - @wemeetagain, 0 replies, EM/EIPs. 2026-06-04: initial draft Add EIP: Builder Execution Requests by wemeetagain · Pull Request #11760 · ethereum/EIPs · GitHub
- 2026-08-05 - [EIP-8369: VOPS Profiles for FOCIL Eligibility](https://ethereum-magicians.org/t/29298) - @soispoke, 3 replies, EM/EIPs informational. Discussion topic for EIP-8369: VOPS Profiles for FOCIL Eligibility · Pull Request #12110 · ethereum/EIPs · GitHub
- 2026-08-10 - [EIP-8375: eMBER, ePBS Mandatory Burn of Execution Rewards](https://ethereum-magicians.org/t/29380) - @benaadams, 0 replies, EM/EIPs core. 2026-08-06: Initial draft, EIP-8375 creation PR Add EIP: ePBS Mandatory Burn of Execution Rewards by benaadams · Pull Request #12130 · ethereum/EIPs · GitHub
- 2026-08-24 - [ePBS, distilled](https://ethresear.ch/t/25800) - @mikeneuder, 10 replies, ER/10. Enshrined Proposer-Builder Separation (abbr. ePBS) is complicated; it was already complicated three years ago.
- 2026-11-11 - [Elastic Ethereum](https://ethresear.ch/t/26236) - @cskiraly, 1 reply, ER/Consensus. The following is an opinion post reflecting my vision for a possible design direction for Ethereum, not a concrete design.

### A.4 CL networking and gossipsub (74)

- 2018-03-20 - [Incentivizing a Robust P2P Network/Relay Layer](https://ethresear.ch/t/1438) - @phil, 25 replies, ER/Economics. As part of Project Chicago for Cryptocommodities (https://projectchicago.io/), we intend to analyze a range of blockchain resources and the cryptocommodities that they represent (and therefore the higher-order financial instruments they are able to create).
- 2018-04-13 - [Torus-shaped sharding network](https://ethresear.ch/t/1720) - @jannikluhn, 8 replies, ER/Sharding. Instead of using one network per shard, use a single network, but limit propagation of messages between nodes interested in different shards.
- 2018-05-18 - [Topology on libp2p ( libp2p design )](https://ethresear.ch/t/2028) - @ghasshee, 6 replies, ER/Meta-innovation. Is there any place for discussion or fundamental base knowledge for topology on libp2p, or could I open it here?
- 2018-05-22 - [Network latency based clocks and their limits](https://ethresear.ch/t/2053) - @vbuterin, 9 replies, ER/Sharding. One consistently thorny topic in blockchain design is timing.
- 2018-08-02 - [Discussion: P2P message serialization standard](https://ethresear.ch/t/2781) - @hwwhww, 15 replies, ER/Sharding. In today’s sharding implementers call, thanks PrysmaticLabs for initiating a discussion of conforming sharding P2P messages, we discussed some potential candidates of RLP replacements.
- 2018-08-03 - [Efficient gossiping in the beacon chain](https://ethresear.ch/t/2788) - @jannikluhn, 3 replies, ER/Sharding. We can exploit the fact that messages in the beacon chain are created in constant time intervals to gossip more efficiently (and/or faster).
- 2018-09-24 - [Network Overhead for Ethereum Nodes](https://ethresear.ch/t/3524) - @Levalicious, 1 reply, ER/Networking. Hey Everyone, I was looking for some statistics on the network overhead for individual nodes on the Ethereum network and couldn’t find any info outside of the latency info on ethstats.net.
- 2018-10-28 - [Miner strategies for edge in network propagation?](https://ethresear.ch/t/3975) - @howy1993, 0 replies, ER/Mining. Hey all, I’m a masters in CS student at JHU and would love to be involved with research.
- 2018-11-08 - [Network-adjusted timestamps](https://ethresear.ch/t/4187) - @vbuterin, 6 replies, ER/Proof-of-Stake. One common criticism of many proof of stake algorithms is that they place a large dependence on the requirement that nodes’ local blocks must be roughly synchronized.
- 2019-01-14 - [Whisper-v2 : Request for requirements for ETH2 unified messaging protocol](https://ethresear.ch/t/4808) - @Ethernian, 20 replies, ER/Networking. I have started to evaluate what is going on with whisper and with secure messaging in ethereum in general.
- 2019-02-12 - [State of networks research/SD-WAN for blockchains](https://ethresear.ch/t/4986) - @stephanthecynic, 0 replies, ER/Applications. I have been looking into BloXroute and feel an idea such as that makes sense.
- 2019-02-20 - [Gossipsub may not be the best option for Eth 2](https://ethresear.ch/t/5031) - @jamesray1, 3 replies, ER/Networking. See https://github.com/w3f/messaging/ for an alternative with Whisper v2.0.
- 2019-03-20 - [Report on interoperability between the Ethereum and Secure Scuttlebutt networks](https://ethresear.ch/t/5188) - @peg, 2 replies, ER/Applications. This document follows the groundwork from the ethresearch article ‘Implementing secp256k1 on Secure Scuttlebutt to create cross-platform Ethereum-Scuttlebutt applications’.
- 2019-03-26 - [Forming a new Ring: ETH2.0 Networking Ring](https://ethereum-magicians.org/t/3001) - @mikerah, 3 replies, EM/Primordial Soup. We are finally announcing an ETH2.0 Networking Ring. We will be working on standards and requirements around the needs of ETH2.0.
- 2019-05-19 - [We need to standardize a P2P network for offchain messages](https://ethereum-magicians.org/t/3298) - @vbuterin, 11 replies, EM/Primordial Soup. There’s a lot of important use cases in ethereum applications that demand some kind of p2p broadcast network.
- 2019-07-26 - [The last mile for Ethereum: encrypted transport](https://ethresear.ch/t/5879) - @rumkin, 0 replies, ER/Networking. Today Ethereum users depends on centralized infrastructure while loading clients, communicating with nodes or sending transactions.
- 2019-10-18 - [How can validators in a PoS network efficiently hide their IP addresses](https://ethresear.ch/t/6354) - @mc8864, 5 replies, ER/Privacy. Is it possible for validators in a PoS network to hide their IP addresses without causing issues?
- 2019-11-13 - [Gossipsub Tests](https://ethereum-magicians.org/t/3778) - @cdili, 0 replies, EM/Primordial Soup. The discussion has been on another forum https://community.whiteblock.io/t/gossipsub-tests/17
- 2020-07-03 - [State Network use cases](https://ethresear.ch/t/7634) - @pipermerriam, 8 replies, ER/Execution Layer Research. I’d like to spend a minute to explore the use cases for the “State Network”.
- 2020-10-07 - [RLN Incentives for p2p networks](https://ethresear.ch/t/8085) - @barryWhiteHat, 1 reply, ER/Privacy. Previously we have defined RLN which uses ZKPs to rate limit messages.
- 2021-03-18 - [Scalable gossip for state network](https://ethresear.ch/t/8958) - @pipermerriam, 3 replies, ER/Execution Layer Research. My initial attempts to design gossip for the state network were heavily informed by my previous designs for a new transaction gossip network.
- 2022-01-21 - [Insecura - my consensus for the pyrmont network](https://ethresear.ch/t/11833) - @arnetheduck, 1 reply, ER/Consensus. : this post is based on a note that might be more up to date with regards to the access instructions, as this is part of a testing regime for Nimbus.
- 2023-05-10 - [Removing Unnecessary Stress from Ethereum's P2P Network](https://ethresear.ch/t/15547) - @adiasg, 4 replies, ER/Networking. Ethereum is currently processing 2x the number of messages than are required.
- 2023-06-13 - [Cascading Network Effects on Ethereum's Finality](https://ethresear.ch/t/15871) - @soispoke, 8 replies, ER/Consensus. Assessing Perturbations in the Peer-to-Peer Network
- 2023-07-06 - [Payload-timeliness committee (PTC) – an ePBS design](https://ethresear.ch/t/16054) - @mikeneuder, 6 replies, ER/Proof-of-Stake. payload-timeliness committee (PTC) – a subset of the attestation committee from each slot that votes on the builder’s payload release.
- 2023-11-08 - [Big Block Diffusion and Organic Big Blocks on Ethereum](https://ethresear.ch/t/17346) - @leobago, 1 reply, ER/Sharding. This analysis was done by @cskiraly and @leobago, with the support and feedback from @dryajov, @dankrad, @djrtwo, Andrew Davis, and Sam Calder-Mason.
- 2023-11-17 - [What communication protocols do the eth clients/nodes use for communicating with other eth clients?](https://ethresear.ch/t/17450) - @EggsyOnCode, 2 replies, ER/Networking. Like normally we have HTTP or SSH or other networking protocols dictating how machines communicate via the OSI model; in a similar vein i was wondering how do eth nodes communicate with each other and sync the latest EVM state with the local EVM state stored on their SSDs.
- 2024-02-23 - [Payload boosts in ePBS](https://ethresear.ch/t/18769) - @potuz, 4 replies, ER/Proof-of-Stake. We analyze the security against simple ex/post-anti reorgs and builder reveal/withhold safety for a PTC-based ePBS in the presence of colluding proposers, attesters and builders.
- 2024-03-06 - [Considering Client Diversity through the lens of Network Performance](https://ethresear.ch/t/18885) - @umbnat92, 3 replies, ER/Proof-of-Stake. There’s a lot that’s been said about client diversity in the Ethereum ecosystem.
- 2024-03-31 - [Reduced Attestation Format for gossiping attestations](https://ethresear.ch/t/19157) - @Giulio2002, 2 replies, ER/Networking. At the current state, even after Deneb and the introduction of blobs, Attestations are responsible for 90% of the traffic on the Consensus Layer’s gossip network.
- 2024-03-31 - [EIP-7670: Reduced Attestation Format for gossiping attestations](https://ethereum-magicians.org/t/19458) - @Giulio2002, 0 replies, EM/EIPs. At the current state, even after Deneb and the introduction of blobs, Attestations are responsible for 90% of the traffic on the Consensus Layer’s gossip network.
- 2024-05-30 - [Gossip IWANT/IHAVE Effectiveness in Ethereum's Gossipsusb network](https://ethresear.ch/t/19686) - @yiannisbot, 7 replies, ER/Networking. The ProbeLab team (https://probelab.io) is carrying out a study on the performance of Gossipsub in Ethereum’s P2P network.
- 2024-06-06 - [Gossipsub Network Dynamicity through GRAFTs and PRUNEs](https://ethresear.ch/t/19750) - @yiannisbot, 1 reply, ER/Networking. The ProbeLab team (https://probelab.io ) is carrying out a study on the performance of Gossipsub in Ethereum’s P2P network.
- 2024-06-15 - [IPv6 vs Ethereum?](https://ethresear.ch/t/19829) - @peersky, 2 replies, ER/Networking. I started writing this after a few days of unsuccessful attempts to run solo node behind CGNAT, as just a brainbreeze on whether it could be somehow done differently to ease up solo node setup.
- 2024-06-27 - [Estimating Validator Decentralization Using p2p Data](https://ethresear.ch/t/19920) - @jonasbostoen, 3 replies, ER/Networking. The geographical distribution of a validator set is one of the most critical factors in determining a blockchain’s level of decentralization.
- 2024-06-27 - [Number Duplicate Messages in Ethereum's Gossipsub Network](https://ethresear.ch/t/19921) - @yiannisbot, 4 replies, ER/Networking. The ProbeLab team (probelab.io) is carrying out a study on the performance of Gossipsub in Ethereum’s P2P network.
- 2024-07-05 - [Gossipsub Message Propagation Latency](https://ethresear.ch/t/19982) - @yiannisbot, 0 replies, ER/Networking. The ProbeLab team (probelab.io ) is carrying out a study on the performance of Gossipsub in Ethereum’s P2P network.
- 2024-08-23 - [The Role of the P2P Market in ePBS](https://ethresear.ch/t/20330) - @Julian, 0 replies, ER/Economics. A two-tier auction market: the right resembles the less sophisticated publicly observable P2P market, and the left resembles the more sophisticated private RPC market.
- 2024-10-14 - [Hermes: a monitoring light node for Ethereum's Gossipsub network](https://ethresear.ch/t/20639) - @yiannisbot, 2 replies, ER/Networking. The ProbeLab team is happy to announce Hermes, built primarily by @dennis-tra and @cortze.
- 2024-11-02 - [GossipSub Topic Observation (proposed GossipSub 1.3)](https://ethresear.ch/t/20907) - @pop, 11 replies, ER/Networking. ; topic observation enables the nodes to get notified when there is a new message in a topic without actually receiving the actual message.
- 2024-11-28 - [QUIC Support Among Ethereum Consensus Layer Clients](https://ethresear.ch/t/21102) - @guillaumemichel, 0 replies, ER/Networking. We (ProbeLab) analyzed the adoption of QUIC among Ethereum Consensus Layer (CL) clients using the Nebula Crawler.
- 2025-01-23 - [Gossipsub Network Diameter Estimate](https://ethresear.ch/t/21561) - @guillaumemichel, 1 reply, ER/Networking. The ProbeLab team (probelab.io) has been working extensively on the behaviour of Gossipsub in the Ethereum network (see recent posts).
- 2025-02-24 - [Status Update: `IDONTWANT` Message Adoption on Ethereum Mainnet](https://ethresear.ch/t/21819) - @yiannisbot, 1 reply, ER/Networking. The control message was adopted as part of libp2p’s Gossipsub protocol spec in May 2024 [GH Pull Request].
- 2025-03-08 - [Coordinated dampening of untrusted gossip](https://ethresear.ch/t/21901) - @bowaggoner, 1 reply, ER/Networking. Background. In my understanding, the P2P protocol needs to very carefully limit messages propogated, to avoid DOS.
- 2025-05-02 - [Post-Pectra in Practice: A Public Dashboard for Real-World P2P Metrics](https://ethresear.ch/t/22251) - @jumanzii, 4 replies, ER/Networking. Ethereum’s Pectra upgrade aimed to reduce network overhead (via validator consolidation) while increasing data throughput (via blobs).
- 2025-06-20 - [Impact of IDONTWANT in the number of duplicates](https://ethresear.ch/t/22652) - @cortze, 0 replies, ER/Networking. This work is a follow-up study of the original one we carried out on the number of duplicate messages, before the message primitive was adopted:
- 2025-06-25 - [Behind the Scenes of Ethereum's Pectra Upgrade: A Data-Driven Analysis](https://ethresear.ch/t/22665) - @dennis-tra, 0 replies, ER/Networking. Hard-forks are pivotal moments that redefine the capabilities and efficiency of the network.
- 2025-06-26 - [The paths of least resistance: Introducing WFR-Gossip](https://ethresear.ch/t/22671) - @soispoke, 2 replies, ER/Networking. Classic Gossipsub floods the network with many duplicates, wasting bandwidth.
- 2025-09-04 - [Post-Pectra Effects on Ethereum: Reorg Rate, Propagation, and Block Size](https://ethresear.ch/t/23018) - @wanify, 4 replies, ER/Data Science. This analysis was conducted as part of the Pectra Grants Program by the Decipher Research Team.
- 2025-09-29 - [Toward Semantic Block Chunking](https://ethresear.ch/t/23129) - @Nero_eth, 3 replies, ER/Sharding. As block gas limits increase, the size of Ethereum blocks will inevitably grow.
- 2026-01-16 - [Migration Strategies for EOAs under the Quantum Threat: Breakages, and Open Questions](https://ethresear.ch/t/23864) - @Marcolopeez, 4 replies, ER/Cryptography. Hi all, I’m Marco López (University of Málaga / NICS Lab + Decentralized Security).
- 2026-03-04 - [Majority Fork Protection Through Distributed Validator Technology: A Novel Approach to Network Resilience](https://ethresear.ch/t/24270) - @GalRogozinski, 0 replies, ER/10. A Holesky testnet incident revealed a critical vulnerability in Ethereum’s consensus mechanism: when a supermajority of validators erroneously attest to an invalid chain state due to client bugs, the network enters an irrecoverable state requiring destructive inactivity leaks to restore finality.
- 2026-03-09 - [Binary SSZ Transport for the Engine API: An initial benchmark on a live network with Kurtosis](https://ethresear.ch/t/24324) - @Giulio2002, 0 replies, ER/Execution Layer Research. The SSZ Engine API spec proposes replacing JSON-RPC encoding with binary SSZ (Simple Serialize) for the Ethereum Engine API — the interface between consensus layer (CL) and execution layer (EL) clients.
- 2026-03-24 - [Payload Chunking](https://ethereum-magicians.org/t/28067) - @milos, 2 replies, EM/EIPs core. Multiple similar but different approaches are considered for Payload Chunking.
- 2026-05-12 - [P2P Networking #1, May 20, 2026](https://ethereum-magicians.org/t/28500) - @system, 2 replies, EM/Protocol Calls & happenings. – Cell-level deltas ( @MarcoPolo ) – Sparse blobpool ( @healthykim, @kamilsa ) – Ethp2p updates ( @raulk )
- 2026-06-01 - [P2P Networking #2, June 3, 2026](https://ethereum-magicians.org/t/28674) - @system, 2 replies, EM/Protocol Calls & happenings. – Client updates – cell-level deltas updates – Sparse blobpools state + blob devnets readyness – PQ devnets simulations update
- 2026-06-17 - [P2P Networking #3 July 1, 2026](https://ethereum-magicians.org/t/28823) - @system, 2 replies, EM/Protocol Calls & happenings. – Client updates – Sparse blobpool readiness (Bosul) – Add EIP-8070 engine apis (ForkchoiceUpdatedV4, GetBlobsV4) by healthykim · Pull Request #17051 · OffchainLabs/prysm · GitHub
- 2026-07-14 - [EIP-8334: Bundled Attestation Propagation](https://ethereum-magicians.org/t/29008) - @sukun, 0 replies, EM/EIPs networking. Discussion topic for EIP-8334: Bundled Attestation Propagation A system for broadcasting attestations in bundles using gossipsub partial messages
- 2026-07-15 - [P2P Networking #4 July 15, 2026](https://ethereum-magicians.org/t/29021) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, July 15, 2026 at 15:30 UTC (60 minutes)
- 2026-07-29 - [P2P networking #5, July 29, 2026](https://ethereum-magicians.org/t/29200) - @system, 2 replies, EM/Protocol Calls & happenings. – Clients updates – Topic streams extension (Marco) – Bundling attestations EIP (Sukun) – Networking simulator (Anton) – Chainscope (Csaba)
- 2026-08-12 - [P2P networking #6 August 12, 2026](https://ethereum-magicians.org/t/29404) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, August 12, 2026 at 15:30 UTC (60 minutes)
- 2026-08-26 - [P2P networking #7 August 26, 2026](https://ethereum-magicians.org/t/29518) - @system, 2 replies, EM/Protocol Calls & happenings. – Clients updates – liveness of DOG and GossipSub protocols in an adversarial scenario by Jiaheng Li
- 2026-09-04 - [Wen fast payload broadcast? Segment, code, push, pull, and everything in between](https://ethresear.ch/t/25913) - @cskiraly, 5 replies, ER/Networking. Whole-payload gossip is viable on mainnet today because datacenter builders and nodes carry it — a fact of the deployment, not of the protocol.
- 2026-09-07 - [EIP-8411: Fast Execution Payload Broadcast](https://ethereum-magicians.org/t/29613) - @kamilsa, 1 reply, EM/EIPs networking. Discussion for EIP-8411: Fast Execution Payload Broadcast
- 2026-09-09 - [P2P networking #8 September 09, 2026](https://ethereum-magicians.org/t/29630) - @system, 2 replies, EM/Protocol Calls & happenings. Meeting Time: Wednesday, September 09, 2026 at 15:30 UTC (60 minutes)
- 2026-09-17 - [EIP-8411: what segmented payload diffusion is made of](https://ethresear.ch/t/26025) - @cskiraly, 0 replies, ER/Networking. This post continues Wen fast payload broadcast?, taking its recommended segmented diffusion policy apart, describing each protocol change and measuring its effect.
- 2026-09-23 - [EIP-8411 payload segmentation under the Shadow simulator](https://ethresear.ch/t/26070) - @cskiraly, 0 replies, ER/Networking. A short follow-up to EIP-8411: what segmented payload diffusion is made of; the detailed technical report is here.
- 2026-09-24 - [Snappy with a memory: ~40% less gossip traffic](https://ethresear.ch/t/26078) - @Nashatyrev, 1 reply, ER/Networking. Today every gossip message is compressed with Snappy on its own.
- 2026-10-07 - [P2P networking #9 October 07, 2026](https://ethereum-magicians.org/t/29902) - @system, 2 replies, EM/Protocol Calls & happenings. – Clients updates – Gloas Sepolia bandwidth profile – Service discovery by Felix – DC simulations by Sukun – 8411 discussions (tentatively)
- 2026-10-13 - [Informed Diffusion: making home builders publish fast](https://ethresear.ch/t/26151) - @cskiraly, 0 replies, ER/Networking. This post continues EIP-8411: what segmented payload diffusion is made of (2026), which built segmented payload diffusion up in three tiers, and its cross-check, EIP-8411 payload segmentation under the Shadow simulator (2026).
- 2026-10-14 - [P2P networking #10 October 21, 2026](https://ethereum-magicians.org/t/29970) - @system, 3 replies, EM/Protocol Calls & happenings. – Clients updates – Informed diffusion (Csaba) – Decoupled consensus updates (Sukun) – 8334 discussions – “snap” ENR entry discussions
- 2026-10-21 - [SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model](https://ethresear.ch/t/26167) - @cskiraly, 1 reply, ER/Networking. This post follows Informed Diffusion: making home builders publish fast (2026).
- 2026-10-27 - [Inventory of PQ P2P Migrations in the Consensus Layer](https://ethresear.ch/t/26183) - @adust09, 0 replies, ER/Networking. In this post, we will take stock of the challenges facing PQ P2P in the consensus layer.
- 2026-11-18 - [P2P networking #11 November 18, 2026](https://ethereum-magicians.org/t/30433) - @system, 0 replies, EM/Protocol Calls & happenings. – Clients updates – Networking specs (Felix) – XMSS signatures broadcast simulations (Kamil) – 8411, waggle discussions

### A.5 Data availability networking (85)

- 2018-04-11 - [Blob serialisation](https://ethresear.ch/t/1705) - @JustinDrake, 28 replies, ER/Sharding. We propose a serialisation scheme for blobs in collation bodies.
- 2020-02-17 - [The Data Availability Problem under Stateless Ethereum](https://ethresear.ch/t/6973) - @pipermerriam, 18 replies, ER/Execution Layer Research. This document covers what I have been thinking about as the data availability problem.
- 2022-02-26 - [EIP-4844: Shard Blob Transactions](https://ethereum-magicians.org/t/8430) - @protolambda, 44 replies, EM/EIPs core. Sharding design with tight beacon and shard block integration
- 2022-08-04 - [A Universal Verification Equation for Data Availability Sampling](https://ethresear.ch/t/13240) - @asn, 0 replies, ER/Cryptography. In this work we demonstrate how to do amortized verification of multiple KZG multiproofs in the context of Data Availability Sampling.
- 2023-08-02 - [Nuances of data recoverability in data availability sampling](https://ethresear.ch/t/16256) - @vbuterin, 2 replies, ER/Sharding. Ethereum plans to use data availability sampling to expand the amount of data space available to rollups.
- 2023-09-04 - [PeerDAS -- a simpler DAS approach using battle-tested p2p components](https://ethresear.ch/t/16541) - @djrtwo, 9 replies, ER/Networking. This is an sketch representing the general direction of PeerDAS.
- 2023-10-23 - [SubnetDAS - an intermediate DAS approach](https://ethresear.ch/t/17169) - @fradamt, 8 replies, ER/Sharding. This is a subnet-based DAS proposal, meant to bridge the gap between EIP-4844 and full Danksharding, much like peerDAS.
- 2023-12-28 - [From 4844 to Danksharding: a path to scaling Ethereum DA](https://ethresear.ch/t/18046) - @fradamt, 5 replies, ER/Networking. This post stems from ongoing discussions between many researchers and client devs on the approach to scaling of the DA layer beyond EIP-4844, and is meant to summarize and make accessible some of the prevailing ideas.
- 2024-01-19 - [EIP-7594: PeerDAS - Peer Data Availability Sampling](https://ethereum-magicians.org/t/18215) - @hwwang, 2 replies, EM/EIPs networking. EIP draft: Add EIP: PeerDAS - Peer Data Availability Sampling by hwwhww · Pull Request #8105 · ethereum/EIPs · GitHub
- 2024-03-12 - [LossyDAS: Lossy, Incremental, and Diagonal Sampling for Data Availability](https://ethresear.ch/t/18963) - @cskiraly, 2 replies, ER/Sharding. The aim of this post is to share some of our DAS related findings with the community.
- 2024-04-29 - [Enabling light node to verify a field element from its column in peer das](https://ethresear.ch/t/19411) - @Athos, 0 replies, ER/Sharding. When we finally implements 2D PeerDAS, blob data will be formatted into a data matrix, where each element (aka cell) of the matrix is an array of field elements, with 64 field elements in each array.
- 2024-05-11 - [FullDAS: towards massive scalability with 32MB blocks and beyond](https://ethresear.ch/t/19529) - @cskiraly, 2 replies, ER/Sharding. Danksharding was planned for 32MB blocks, but our current networking stack can’t handle that, becoming the bottleneck.
- 2024-05-17 - [DAS fork-choice](https://ethresear.ch/t/19578) - @fradamt, 1 reply, ER/Consensus. The goal of this document is to deepen our understanding of the interactions between the fork-choice and the data availability layer after introduction of data availability sampling (DAS), with the aim of mitigating potential attacks that arise.
- 2024-06-12 - [PeerDAS breakout #1, June 11 2024](https://ethereum-magicians.org/t/20275) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #1 · Issue #1059 · ethereum/pm · GitHub
- 2024-06-27 - [PeerDAS breakout #2, June 25 2024](https://ethereum-magicians.org/t/20399) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #2 · Issue #1070 · ethereum/pm · GitHub
- 2024-07-06 - [PeerDAS breakout #3, July 9 2024](https://ethereum-magicians.org/t/20482) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #3 · Issue #1093 · ethereum/pm · GitHub
- 2024-07-24 - [PeerDAS breakout #4, July 23 2024](https://ethereum-magicians.org/t/20629) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #4 · Issue #1103 · ethereum/pm · GitHub
- 2024-08-03 - [PeerDAS breakout #5, August 5 2024](https://ethereum-magicians.org/t/20706) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #5 · Issue #1114 · ethereum/pm · GitHub
- 2024-08-20 - [PeerDAS breakout #6, August 20 2024](https://ethereum-magicians.org/t/20838) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #6 · Issue #1136 · ethereum/pm · GitHub
- 2024-08-25 - [PeerDAS breakout #7, September 3 2024](https://ethereum-magicians.org/t/20891) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #7 · Issue #1139 · ethereum/pm · GitHub
- 2024-08-30 - [PeerDas Documentation](https://ethresear.ch/t/20361) - @arantxazapico, 1 reply, ER/Sharding. The long-term vision of the Ethereum community includes a comprehensive data availability protocol using polynomial commitments and tensor codes.
- 2024-09-07 - [PeerDAS breakout #8, September 17 2024](https://ethereum-magicians.org/t/20985) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #8 · Issue #1145 · ethereum/pm · GitHub
- 2024-09-13 - [PANDAS: A Practical Approach for Next-Generation Data Availability Sampling](https://ethresear.ch/t/20426) - @oascigil, 10 replies, ER/Sharding. PANDAS: A Practical Approach for Next-Generation Data Availability Sampling
- 2024-09-19 - [PeerDAS breakout #9, October 1 2024](https://ethereum-magicians.org/t/21134) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #9 · Issue #1155 · ethereum/pm · GitHub
- 2024-10-04 - [Number of peers you need for peer sampling in PeerDAS (EIP-7594)](https://ethresear.ch/t/20562) - @pop, 2 replies, ER/Networking. This post will tell you the expected number of peers each node must connect to in order to cover all the columns to do peer sampling successfully.
- 2024-10-11 - [PeerDAS breakout #10, October 15 2024](https://ethereum-magicians.org/t/21353) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #10 · Issue #1179 · ethereum/pm · GitHub
- 2024-10-16 - [PeerDAS breakout #11, October 29 2024](https://ethereum-magicians.org/t/21383) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #11 · Issue #1183 · ethereum/pm · GitHub
- 2024-11-02 - [Full DAS Sampling Analysis](https://ethresear.ch/t/20912) - @leobago, 0 replies, ER/Sharding. This work was done by the Codex team, and we would like to thank @dankrad, @matt, @Nashatyrev, @oascigil, @fradamt, @pop and @srene for their feedback and contributions to this work.
- 2024-11-02 - [PeerDAS breakout #12, November 26 2024](https://ethereum-magicians.org/t/21542) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #12 · Issue #1193 · ethereum/pm · GitHub
- 2024-11-05 - [PeerDAS with significantly less bandwidth consumption](https://ethresear.ch/t/20932) - @pop, 13 replies, ER/Networking. ; this proposal reduces the bandwidth consumption of PeerDAS by 56.2%
- 2024-11-27 - [Block Arrivals, Home Stakers & Bumping the blob count](https://ethresear.ch/t/21096) - @samcm, 5 replies, ER/Sharding. Timing games have historically made it hard to predict a safe blob count bump
- 2024-12-02 - [Bandwidth Availability in Ethereum: Regional Differences and Network Impacts](https://ethresear.ch/t/21138) - @cortze, 4 replies, ER/Networking. This study was done by @cortze and @yiannisbot from the ProbeLab team (probelab.io), with the feedback of the EF and the PeerDAS community.
- 2024-12-11 - [PeerDAS breakout #13, December 10, 2024](https://ethereum-magicians.org/t/22157) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #13 · Issue #1202 · ethereum/pm · GitHub
- 2025-01-03 - [Faster block/blob propagation in Ethereum](https://ethresear.ch/t/21370) - @potuz, 54 replies, ER/Networking. We propose a change on the way we broadcast and transfer blocks and blobs in the P2P network, by using random linear network coding.
- 2025-01-07 - [PeerDAS breakout #14, January 7, 2025](https://ethereum-magicians.org/t/22438) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #14 · Issue #1236 · ethereum/pm · GitHub
- 2025-01-09 - [PeerDAS breakout #15, January 21, 2025](https://ethereum-magicians.org/t/22465) - @abcoathup, 1 reply, EM/Protocol Calls & happenings. PeerDAS Breakout Room #15 · Issue #1240 · ethereum/pm · GitHub
- 2025-01-22 - [Blob-Parameter-Only (BPO) forks](https://ethereum-magicians.org/t/22623) - @protolambda, 10 replies, EM/Primordial Soup. a framework to safely and continuously scale blobs via Blob-Parameter-Only (BPO) forks
- 2025-01-28 - [PeerDAS breakout #16, February 4, 2025](https://ethereum-magicians.org/t/22699) - @abcoathup, 0 replies, EM/Protocol Calls & happenings. PeerDAS Breakout Room #16 · Issue #1259 · ethereum/pm · GitHub
- 2025-02-10 - [Improving DAS performance with GossipSub Batch Publishing](https://ethresear.ch/t/21713) - @cskiraly, 10 replies, ER/Networking. We can achieve significantly lower latencies in DAS by applying chunk/peer scheduling techniques compared to using “standard” GossipSub.
- 2025-02-16 - [The Unreasonable Effectiveness of Relay-Based DAS](https://ethresear.ch/t/21758) - @meridian, 3 replies, ER/Networking. The Unreasonable Effectiveness of Relay-Based DAS Changes from Original Proposal Benefits
- 2025-03-07 - [Doubling the blob count with Gossipsub v2.0](https://ethresear.ch/t/21893) - @pop, 12 replies, ER/Networking. ; with gossipsub v2.0, we can double the blob count from whatever is specified in Pectra
- 2025-03-21 - [z_PeerDAS: Z-Order Mapped PeerDAS](https://ethereum-magicians.org/t/23229) - @sbacha, 1 reply, EM/EIPs networking. ZORDD changes the data dissemination method and the peer selection logic by creating a stronger correlation between network topology and eventual data custody responsibilities.
- 2025-03-26 - [EIP-7918: Blob base fee bounded by execution cost](https://ethereum-magicians.org/t/23271) - @aelowsson, 43 replies, EM/EIPs core. Relevant background on the current auction design: Data Always, Wahrstätter, Crapis, Heimbach and Milionis.
- 2025-03-31 - [PeerDAS Breakout Call #23, Apr 1, 2025](https://ethereum-magicians.org/t/23329) - @system, 0 replies, EM/Protocol Calls & happenings. Apr 1 (Tues), 2025, 14:00 UTC Duration: 60 minutes Zoom link Ethereum Protocol Call calendar Notes Previous call Homepage: DAS.wtf
- 2025-04-03 - [PeerDAS Breakout Call #24, Apr 8, 2025](https://ethereum-magicians.org/t/23367) - @system, 0 replies, EM/Protocol Calls & happenings. Apr 8 (Tues), 2025, 10:00 UTC Duration: 60 minutes Zoom link Ethereum Protocol Call calendar Notes Previous call Homepage: DAS.wtf Facilitator email: will@ethreum.org Facilitator Telegram: @corcoranwill
- 2025-04-05 - [PeerDAS Breakout Room #22 | March 25, 2025](https://ethereum-magicians.org/t/23390) - @system, 0 replies, EM/Protocol Calls & happenings. Date/Time: Mar 25 (Tues), 2025, 10:00 UTC Duration: 60 minutes Zoom link Ethereum Protocol Call calendar Notes Previous call
- 2025-04-05 - [PeerDAS Breakout Call #23 | Apr 1, 2025](https://ethereum-magicians.org/t/23391) - @system, 0 replies, EM/Protocol Calls & happenings. Apr 1 (Tues), 2025, 14:00 UTC Duration: 60 minutes Zoom link Ethereum Protocol Call calendar Notes Previous call Homepage: DAS.wtf
- 2025-04-08 - [PeerDAS Breakout Room - Call #25 | April 15, 2025](https://ethereum-magicians.org/t/23433) - @system, 0 replies, EM/Protocol Calls & happenings. A. Client Updates B.
- 2025-04-09 - [PPPT: Fighting the GossipSub Overhead with Push-Pull Phase Transition](https://ethresear.ch/t/22118) - @cskiraly, 4 replies, ER/Networking. In our previous post we have introduced Batch Publishing, showing significant latency improvements in DAS dispersal, fighting the bandwidth bottleneck at the publisher.
- 2025-04-14 - [Theoretical blob transaction hit rate based on the EL mempool](https://ethresear.ch/t/22147) - @cortze, 6 replies, ER/Networking. Ethereum is looking to scale up its blob throughput through PeerDAS, a promising step that could enable significantly higher blob counts without requiring every node to download and process all data themselves.
- 2025-04-20 - [PeerDAS Breakout Room - Call #26 | April 22, 2025](https://ethereum-magicians.org/t/23642) - @system, 2 replies, EM/Protocol Calls & happenings. A. Client Updates B.
- 2025-04-27 - [PeerDAS Breakout Room - Call #27 | April 29, 2025](https://ethereum-magicians.org/t/23887) - @system, 0 replies, EM/Protocol Calls & happenings. A. Client Updates B.
- 2025-04-30 - [PeerDAS Breakout Room - Call #28 | May 06, 2025](https://ethereum-magicians.org/t/23944) - @system, 0 replies, EM/Protocol Calls & happenings. A. Client Updates B.
- 2025-05-09 - [Improving column propagation with cell-centric erasure/network coding](https://ethresear.ch/t/22298) - @fradamt, 3 replies, ER/Networking. The Fusaka fork will introduce 1D, column-based data availability sampling, where each sample is a column made up of cells and proofs from all blobs.
- 2025-05-13 - [Robust Distributed Arrays -- Probably Secure Networking for DAS](https://ethresear.ch/t/22328) - @b-wagn, 0 replies, ER/Networking. Data Availability Sampling (DAS) is a central component of Ethereum’s roadmap.
- 2025-05-13 - [Is Data Available in the EL Mempool?](https://ethresear.ch/t/22329) - @cskiraly, 2 replies, ER/Networking. With the increase of blob count in Pectra, and the upcoming introduction of DAS in Fusaka, more attention had been drawn to the role of the EL mempool in blob diffusion and to the availability of blobs in the mempool.
- 2025-05-27 - [Empirical blob sidecar hit rate based on local EL's mempool](https://ethresear.ch/t/22475) - @cortze, 0 replies, ER/Networking. This study was done by @cortze and @yiannisbot from the ProbeLab team (probelab.io), with the feedback of the EF and the PeerDAS community.
- 2025-05-27 - [Accelerating blob scaling with FullDASv2 (with getBlobs, mempool encoding, and possibly RLC)](https://ethresear.ch/t/22477) - @cskiraly, 0 replies, ER/Networking. FullDAS is a 2D erasure code based DAS construct with cell-level messaging, aiming to scale blob count to the 200+ range.
- 2025-06-04 - [A new design for DAS and Sharded Blob Mempools](https://ethresear.ch/t/22537) - @leobago, 2 replies, ER/Sharding. This article proposes a novel design for data availability sampling (DAS) and sharded blob mempools, aimed at enhancing scalability while keeping decentralization.
- 2025-06-14 - [On the future of the blob mempool](https://ethresear.ch/t/22613) - @mikeneuder, 5 replies, ER/Uncategorized. 1. The blobpool today 1.1.
- 2025-06-20 - [Alternative DAS concept based on RLNC](https://ethresear.ch/t/22651) - @Nashatyrev, 2 replies, ER/Sharding. The present DAS approach for Ethereum is based on Reed-Solomon erasure coding + KZG commitments.
- 2025-07-07 - [Blob Notaries: a distributed blob publishing design to scale DA](https://ethresear.ch/t/22709) - @merklefruit, 0 replies, ER/Sharding. Or, how to separate blob data dissemination from consensus in Ethereum.
- 2025-07-17 - [Revisiting Secure DAS in One and Two Dimensions](https://ethresear.ch/t/22762) - @b-wagn, 0 replies, ER/Sharding. With the Fusaka upgrade, Ethereum will introduce a data availability sampling (DAS) mechanism called PeerDAS.
- 2025-09-01 - [Payload Chunking](https://ethresear.ch/t/23008) - @Nero_eth, 8 replies, ER/Sharding. Split an EL block (=payload) into multiple mini‑blocks (“chunks”) of fixed gas budget (e.g. ) that propagate independently as side cars.
- 2025-09-03 - [Gossipsub's Partial Messages Extension and Cell Level dissemination](https://ethresear.ch/t/23017) - @MarcoPolo, 2 replies, ER/Networking. or how to make blob propagation faster and more efficient
- 2025-10-15 - [Blob retrieval guarantee post Fusaka](https://ethereum-magicians.org/t/25822) - @koenmtb1, 12 replies, EM/Uncategorized. On behalf of Aztec, I’d like to bring up a point around blob retrieval.
- 2025-10-23 - [Variants of Mempool Tickets](https://ethresear.ch/t/23338) - @Julian, 2 replies, ER/Economics. This post is a summary of discussions at a recent Robust Incentives Group meeting with input from all RIG members and Francesco.
- 2025-12-17 - [EIP-8077: Nonce Gap Simulation Report](https://ethresear.ch/t/23687) - @leobago, 0 replies, ER/Sharding. This report presents the results of a Monte Carlo simulation analyzing the frequency of nonce gaps in a sharded blob mempool environment.
- 2026-01-05 - [Block & Blob Propagation with PeerDAS](https://ethresear.ch/t/23801) - @jonasbostoen, 1 reply, ER/Networking. ; This article analyzes various key Ethereum network metrics to measure the impact of PeerDAS and increasing blob counts.
- 2026-01-12 - [Using Rateless Coding for DAS](https://ethresear.ch/t/23839) - @MoritzGrundei, 3 replies, ER/Sharding. We want to motivate the usage of rateless codes, particularly Random Linear Network Coding (RLNC) through an on demand sampling approach instead of sampling from a fixed coded set as done in prevailing DAS methods like Celestia, SPAR, or Peer/Full DAS from the perspective of sampling efficiency.
- 2026-01-29 - [EIP-8142: Block-in-Blobs (BiB)](https://ethereum-magicians.org/t/27621) - @kevaundray, 0 replies, EM/EIPs. Put the execution-payload data (currently defined to only be the list of RLP encoded transactions) into blob data
- 2026-02-04 - [Hegota Headliner: Partial Reconstruction and 2D PeerDAS](https://ethereum-magicians.org/t/27652) - @leobago, 1 reply, EM/Primordial Soup. This Headliner proposes advancing Hegota’s Data Availability Sampling (DAS) architecture by enabling row-level data dissemination and partial reconstruction via cell-level messaging and two-dimensional (2D) PeerDAS.
- 2026-02-06 - [Linearly-homomorphic signatures for RLNC](https://ethresear.ch/t/24072) - @arantxazapico, 2 replies, ER/Cryptography. We thank Gottfried Herold for dicussion and feedback.
- 2026-02-06 - [EIP-8136: Cell-Level Deltas for Data Column Broadcast](https://ethereum-magicians.org/t/27675) - @MarcoPolo, 0 replies, EM/EIPs networking. Discussion topic for EIP-8136: Optimization for disseminating only previously unseen cells to the network for PeerDAS.
- 2026-02-18 - [RLNC Optimizations](https://ethresear.ch/t/24149) - @GottfriedHerold, 2 replies, ER/Networking. This is part of a 3-part series of blog posts related to RLNC, that discuss
- 2026-02-25 - [Scaling the DA layer with Blob Streaming](https://ethresear.ch/t/24202) - @QED, 0 replies, ER/Sharding. We propose blob streaming: enshrining continuous, sampled pre-propagation of blob data as a first-class in-protocol mechanism, alongside the existing critical-path blob lane.
- 2026-03-23 - [Why a Variable Payload Deadline Only Helps by ~6%](https://ethresear.ch/t/24488) - @Nero_eth, 0 replies, ER/Proof-of-Stake. Under EIP-7732, the builder submits a payload, it propagates through the network, the PTC votes on availability, and validators execute it before the next slot.
- 2026-04-07 - [Blocks Are Dead. Long Live Blobs](https://ethresear.ch/t/24611) - @Nero_eth, 5 replies, ER/zk-s[nt]arks. With zkEVM coming, validators will no longer need to execute transactions to verify blocks: a succinct proof will be enough.
- 2026-04-11 - [Alternatives to 2D Reed-Solomon Codes in DAS](https://ethresear.ch/t/24639) - @birenjith, 0 replies, ER/Sharding. In this post, we describe how block circulant (BC) codes can serve as an alternative to one-dimensional (1D) and two-dimensional (2D) Reed–Solomon (RS) codes in the Ethereum PeerDAS protocol.
- 2026-05-21 - [EIP-8256: Blob streaming](https://ethereum-magicians.org/t/28586) - @mariosioannou-create, 1 reply, EM/EIPs. Discussion topic for EIP-8256 : Initial commit: Add EIP: Blob Streaming by bharath-123 · Pull Request #11610 · ethereum/EIPs · GitHub
- 2026-05-27 - [PeerDAS - 30% acceleration for 4x less memory usage](https://ethresear.ch/t/24978) - @mratsim, 0 replies, ER/Consensus. Following a grant from the Ethereum Foundation I have recently added PeerDAS support to Constantine.
- 2026-08-06 - [LeanDA: Design and Benchmark](https://ethresear.ch/t/25642) - @LongMeng, 0 replies, ER/Sharding. Ethereum uses data availability sampling (DAS) to let validators check the availability of large blob data by sampling a small number of random positions from an erasure-coded object, rather than downloading the whole payload.
- 2026-09-03 - [RowDAS (EIP-8371): Distributed Blob Reconstruction, measured](https://ethresear.ch/t/25897) - @cskiraly, 0 replies, ER/Networking. RowDAS (EIP-8371) fixes the part of PeerDAS that does not scale: reconstruction is not distributed — it falls on high-custody nodes (any node holding at least 64 of the 128 columns), and each of them repeats the full work alone.
- 2026-09-03 - [EIP-8408: eth/73 - Indexed Cell Requests](https://ethereum-magicians.org/t/29575) - @vbhattaccmu, 0 replies, EM/EIPs networking. EIP 8408 proposes indexed mask encoding for heterogeneous and messages while preserving the existing shared mask encoding for uniform requests.
- 2026-11-01 - [EIP-8479: Post-Quantum PeerDAS and Variable-Size Blobs](https://ethereum-magicians.org/t/30167) - @frisitano, 0 replies, EM/EIPs. This EIP introduces a post-quantum data-availability construction for PeerDAS.

### A.6 EL networking, mempool and sync (74)

- 2019-01-18 - [Random critique of EIP-706 (DEVp2p snappy compression)](https://ethereum-magicians.org/t/2469) - @veox, 2 replies, EM/Primordial Soup. Here’s what I’m guessing digging into EIP-706, mostly after a few days playing with .
- 2019-03-20 - [DevP2P modular layer stack proposal](https://ethereum-magicians.org/t/2948) - @ferranbt, 0 replies, EM/Ethereum 1.x Ring. I made a proposal for a new devp2p stack. This approach follows the abstraction layers model where each layer of the stack is independent from each other.
- 2019-04-12 - [A cross-protocol, cross-implementation standard for server capacity management and flow control](https://ethereum-magicians.org/t/3123) - @FrankSzendzielarz, 0 replies, EM/Primordial Soup. After reviewing PIP and LES flow control mechanisms and new proposals for managing server capacity, and after discussions with @zsfelfoldi, I realized a number of things:
- 2019-04-23 - [Red Queen's: New Sync Proposal](https://ethresear.ch/t/5351) - @yperbasis, 2 replies, ER/Execution Layer Research. As part of Ethereum 1x efforts, we want to tackle the issue of the growing blockchain state.
- 2019-05-31 - [BlockQuick - Secure super light client for Ethereum](https://ethereum-magicians.org/t/3335) - @dominic, 0 replies, EM/Primordial Soup. We released our research results earlier this week. A new super light client protocol, decentralized and eclipse resistant.
- 2019-06-24 - [State Providers, Relayers - Bring Back the Mempool](https://ethresear.ch/t/5647) - @villanuevawill, 10 replies, ER/Sharded Execution. @matt : An Optimistic Generic Gas Market Executor for Phase 2 @vbuterin: Phase 2 Proposal 2 @vbuterin: One fee market EE to rule them all
- 2019-12-05 - [Remaining Questions on State Providers and Stateless Networks in Eth2](https://ethresear.ch/t/6585) - @villanuevawill, 7 replies, ER/Sharded Execution. State Providers, Relayers - Bring Back the Mempool @adlerjohn: Relay Networks and Fee Markets in Eth 2.0 @vbuterin: Eth2 shard chain simplification proposal
- 2020-03-03 - [A "DH7" style argument for incentives in a stateless network](https://ethresear.ch/t/7071) - @pipermerriam, 0 replies, ER/Execution Layer Research. For the purposes of this document we will be exploring the idea of a network dominated by stateless clients which run on lightweight hardware and retain very little state.
- 2020-03-20 - ["Merry Go Round" sync](https://ethresear.ch/t/7158) - @pipermerriam, 3 replies, ER/Execution Layer Research. Here I propose a new approach to syncing the Ethereum state data that I’m tentatively naming: “Merry-Go-Round Sync”, or MGR sync.
- 2020-04-16 - [Faster block propagation via packet-level witness chunking](https://ethresear.ch/t/7287) - @lithp, 0 replies, ER/Execution Layer Research. Stateless Ethereum involves greatly increasing the block size.
- 2020-09-13 - [EIP-2976: eth/##: Typed Transactions over Gossip](https://ethereum-magicians.org/t/4610) - @MicahZoltu, 0 replies, EM/EIPs networking. Adds support for transmission of typed transactions over devp2p.
- 2020-09-29 - [State of block header sync in light clients](https://ethresear.ch/t/8047) - @sinamahmoodi, 12 replies, ER/Execution Layer Research. There’s desire for more client diversity in the Ethereum ecosystem.
- 2020-12-08 - ["Peep an EIP" Discussion about EIP-778 with Felix Lange](https://ethereum-magicians.org/t/5010) - @jpitts, 0 replies, EM/EIPs. Discussion about EIP-778 w/ Felix Lange, facilitated by Pooja Ranjan.
- 2021-02-12 - [Scalable Transaction Gossip](https://ethresear.ch/t/8660) - @pipermerriam, 2 replies, ER/Execution Layer Research. I’m working on designs for a transaction gossip network which is conducive to participation by lightweight clients.
- 2021-02-15 - [Private mempools](https://ethereum-magicians.org/t/5353) - @tasd, 1 reply, EM/Uncategorized. How do people feel about the existence of private mempools like taichi.network?
- 2021-04-30 - [Quadratic Mempool Service](https://ethereum-magicians.org/t/6120) - @EdPantal, 0 replies, EM/Primordial Soup. Quadratic resource management is so powerful, fair and trustless, in combination with reflective L1 mempool modeling perhaps with oracles, service fee challenges could be tamed.
- 2021-10-20 - [Beacon Chain Light Client Networking](https://ethresear.ch/t/11063) - @jinfwhuang, 0 replies, ER/Uncategorized. A beacon chain light client is classified by what APIs it could expose.
- 2021-11-10 - [EIP-4444: Bound Historical Data in Execution Clients](https://ethereum-magicians.org/t/7450) - @matt, 45 replies, EM/EIPs networking. Discussion thread for EIP-4444.
- 2022-04-11 - [EIP-4938: Removal of GetNodeData](https://ethereum-magicians.org/t/8893) - @fjl, 2 replies, EM/EIPs networking. This is the discussion thread for EIP-4938.
- 2022-04-21 - [I have written a short writeup of how geth's network processing works and I'm looking for someone to verify that it is indeed correct](https://ethereum-magicians.org/t/8994) - @mtrycz, 0 replies, EM/Uncategorized. Hi all! I have been directed here from reddit, after asking this question there.
- 2022-10-18 - [EIP-5793: eth/68 Add transaction type to tx announcement](https://ethereum-magicians.org/t/11364) - @MariusVanDerWijden, 3 replies, EM/EIPs networking. Discussion for Add EIP-5793: eth/68: Add transaction type to tx announcement by MariusVanDerWijden · Pull Request #5793 · ethereum/EIPs · GitHub here please
- 2022-12-13 - [EIP-6122: Forkid checks based on timestamps](https://ethereum-magicians.org/t/12130) - @MariusVanDerWijden, 1 reply, EM/EIPs networking.
- 2022-12-13 - [EIP-2481: eth/66 request identifiers](https://ethereum-magicians.org/t/12132) - @MariusVanDerWijden, 0 replies, EM/EIPs networking. Discussion for eth/66 here pls
- 2023-09-28 - [Where is the Alt mempool?](https://ethresear.ch/t/16786) - @Raghavendra-PegaSys, 0 replies, ER/Uncategorized. Looks like the only way currently available is to connect to advertised Bundlers and send userops to them, and there appears to be NO way where we can post userOps and allow Bundlers to compete and pick up.
- 2023-10-21 - [EIP-7542: eth/70 - available-blocks-extended protocol](https://ethereum-magicians.org/t/16188) - @smartprogrammer, 11 replies, EM/EIPs networking. Discussion thread for EIP-7542: eth/70 - available-blocks-extended protocol
- 2023-10-26 - [RFC: Deep dive into snap sync for rollups](https://ethresear.ch/t/17204) - @Perseverance, 2 replies, ER/Layer 2. This is an exploration of the various ideas and concepts around improving the time for rollup nodes to initially synchronise their state to the latest state of the rollup.
- 2023-12-17 - [Distributing Ethereum State over Portal Network](https://ethresear.ch/t/17882) - @morph-dev, 2 replies, ER/Data Structure. To avoid confusion between different types of nodes, I will use following notation:
- 2024-02-28 - [EIP-7639: Cease serving history before PoS](https://ethereum-magicians.org/t/18991) - @matt, 0 replies, EM/EIPs networking. This EIP proposes that execution layer clients stop server historical data from before the merge over p2p.
- 2024-02-29 - [EIP-7642: eth/69 - Drop pre-merge fields from eth protocol](https://ethereum-magicians.org/t/19005) - @SamWilsn, 1 reply, EM/EIPs networking.
- 2024-04-19 - [Portal Network & Verkle](https://ethresear.ch/t/19339) - @morph-dev, 0 replies, ER/Data Structure. The goal of this research is to describe how Verkle trie (see EIP-6800) can be efficiently stored in a Portal Network.
- 2024-05-16 - [Distributed storage and cryptographically secured retrieval of SSZ objects for Portal Network](https://ethresear.ch/t/19575) - @pipermerriam, 1 reply, ER/Execution Layer Research. In our research into how to efficiently store Ethereum’s state data in an archival format similar to Erigon’s reverse diff based approach we found a novel way to store large SSZ objects in a DHT such that:
- 2024-06-07 - [EIP-7719: P2P History Network](https://ethereum-magicians.org/t/20231) - @KolbyML, 0 replies, EM/EIPs. This EIP formalizes the usage of Portal’s History network for inclusion in Ethereum.
- 2024-06-19 - [Fork-Choice enforced Inclusion Lists (FOCIL): A simple committee-based inclusion list proposal](https://ethresear.ch/t/19870) - @soispoke, 13 replies, ER/10. This design came together during a small, week long, in-person gathering in Berlin with RIG and friends to discuss censorship resistance, issuance, and Attester-Proposer-Builder-Consensus-Execution-[insert here] Separation.
- 2024-07-02 - [Ethereum Node Message Propagation Bandwidth Consumption](https://ethresear.ch/t/19952) - @yiannisbot, 3 replies, ER/Networking. The ProbeLab team (probelab.io ) is carrying out a study on the performance of Gossipsub in Ethereum’s P2P network.
- 2024-09-30 - [FOCIL CL & EL workflow](https://ethresear.ch/t/20526) - @soispoke, 2 replies, ER/10. Fork-Choice enforced Inclusion Lists (FOCIL) is a mechanism designed to enhance Ethereum’s censorship resistance and chain neutrality properties by enforcing timely transaction inclusion.
- 2025-02-11 - [The Road Towards a Distributed Encrypted Mempool on Ethereum](https://ethresear.ch/t/21717) - @and882, 0 replies, ER/Uncategorized. Ethereum’s promise of decentralization, fairness, and security is challenged by issues like censorship, front-running, and builder centralization, making the case for encrypted mempools stronger than ever.
- 2025-02-26 - [Smart Account Encrypted Mempools](https://ethresear.ch/t/21834) - @Marchhill, 9 replies, ER/Uncategorized. This post explores the concept of using smart accounts to validate that encrypted mempool rules are followed.
- 2025-03-11 - [MEV: Scalable fair-ordered DAG Mempool (DAGPool)](https://ethresear.ch/t/21931) - @chiro-hiro, 2 replies, ER/Security. We introduce DAGPool - a new DAG mempool protocol that leverages the gossip-DAG data structure to achieve scalability, order fairness, and censorship-resistant.
- 2025-03-27 - [Expanding Mempool Perspectives](https://ethresear.ch/t/22022) - @Nero_eth, 2 replies, ER/Uncategorized. Ethereum might have been overindexing on “local builders” for censorship resistance.
- 2025-04-10 - [An Anti-Collusion Mechanism for Threshold Encrypted Mempools](https://ethresear.ch/t/22129) - @and882, 2 replies, ER/Uncategorized. Encrypted mempools are a promising approach to prevent the malicious extraction of maximal extractable value (MEV) in public blockchains such as Ethereum.
- 2025-04-29 - [A pragmatic path towards Validity-Only Partial Statelessness (VOPS)](https://ethresear.ch/t/22236) - @soispoke, 14 replies, ER/Execution Layer Research. Ethereum has long pursued the goal of stateless validation: enabling participants to verify blocks without needing to store the entire state of the chain.
- 2025-06-22 - [Using Portal network protocol for history-expiry](https://ethresear.ch/t/22658) - @morph-dev, 3 replies, ER/Execution Layer Research. The Finalized Chain History is the subnetwork build on top of Portal wire protocol.
- 2025-06-24 - [EIP-7975: eth/70 - partial block receipt lists](https://ethereum-magicians.org/t/24658) - @fjl, 2 replies, EM/EIPs networking. This is the discussion thread for EIP-7975 - eth/70 - partial block receipt lists.
- 2025-08-15 - [EIP-8005: Encrypted Transaction Envelope (ETE) Typed Transaction](https://ethereum-magicians.org/t/25110) - @lengyeltyler, 5 replies, EM/EIPs core. This thread is for discussion of EIP-8005: Encrypted Transaction Envelope (ETE) Typed Transaction.
- 2025-10-27 - [Selecting Optimal Outbound Neighbors (SOON) for fast, bandwidth‑efficient propagation in P2P networks](https://ethresear.ch/t/23358) - @soispoke, 0 replies, ER/Networking. Ethereum’s P2P layer currently forwards messages such as blocks, attestations, and blobs to randomly selected peers, considering latency only weakly through peer scoring.
- 2025-10-27 - [Hybrid Encrypted Mempools](https://ethresear.ch/t/23360) - @Julian, 0 replies, ER/Cryptography. We thank Anders Elowsson, Terence Tsao, Luis Bezzenberger, and Jannik Luhn for feedback and comments.
- 2025-10-30 - [EIP-8070: Sparse Blobpool](https://ethereum-magicians.org/t/26023) - @raul, 3 replies, EM/EIPs core. Introduce custody-aligned sampling in the EL blobpool to vacate bandwidth.
- 2025-11-03 - [The Future of State, Part 1: OOPSIE - A new type of Snap Sync-based wallet/lightclient](https://ethresear.ch/t/23395) - @CPerezz, 10 replies, ER/Execution Layer Research. OOPSIE (Opt-in Ownership of Partial State of Interest, Exclusively) turns wallets into tiny, proof-aware state clients: snap-sync-first-first reads, user-owned range sets, authenticity badges (data marked as authenticated via MPT proof), and finalized pre-sign checks—faster UX, better privacy, and fewer RPC crutches.
- 2025-11-10 - [EIP-8077: eth/XX - announce transactions with nonce](https://ethereum-magicians.org/t/26505) - @cskiraly, 3 replies, EM/EIPs networking. Discussion for Add EIP: eth/XX - announce transactions with nonce by cskiraly · Pull Request #10745 · ethereum/EIPs · GitHub
- 2025-12-02 - [EIP-8094: eth/vhash - Blob-Aware Mempool](https://ethereum-magicians.org/t/26834) - @cskiraly, 1 reply, EM/EIPs networking. Discussion topic for EIP-8094: eth/vhash - Blob-Aware Mempool
- 2025-12-17 - [Universal Enshrined Encrypted Mempool EIP](https://ethresear.ch/t/23685) - @jannikluhn, 21 replies, ER/Proof-of-Stake. This thread is for discussing the EIP to add a scheme agnostic encrypted mempool to Ethereum (number pending).
- 2025-12-17 - [EIP-8105: Universal Enshrined Encrypted Mempool](https://ethereum-magicians.org/t/27201) - @jannikluhn, 2 replies, EM/EIPs core. Opening this thread is to discuss the Universal Enshrined Encrypted Mempool EIP (number pending).
- 2026-01-12 - [Recursive-STARK-based bandwidth-efficient mempool](https://ethresear.ch/t/23838) - @vbuterin, 1 reply, ER/Networking. Suppose you have a large number of objects that can be sent by users, that all (if valid) need to be broadcasted so that they can be discovered and included by some final builder node.
- 2026-01-16 - [Hegotá Headliner Proposal: EIP-8105 Universal Enshrined Encrypted Mempool (EEM)](https://ethereum-magicians.org/t/27448) - @jannikluhn, 2 replies, EM/Primordial Soup. EIP-8105 (ethresear.ch thread, GitHub PR) introduces the Universal Enshrined Encrypted Mempool (EEM) as an optional, protocol-level feature.
- 2026-02-05 - [LUCID: Encrypted mempool with distributed payload propagation](https://ethresear.ch/t/24042) - @aelowsson, 2 replies, ER/Execution Layer Research. This post introduces LUCID, an encrypted mempool design that bridges the gap between includer and proposer, while adhering to existing Ethereum mechanisms such as ePBS, BALs, and auditable builder bids (ABBs).
- 2026-02-05 - [Hegota Headliner: LUCID encrypted mempool](https://ethereum-magicians.org/t/27658) - @jflo, 5 replies, EM/Primordial Soup. FOCIL promotes censorship resistance (CR) by letting includers propagate inclusion lists (ILs) of transactions that must be included in the next slot.
- 2026-02-12 - [EIP-8159: eth/71 - Block Access List Exchange](https://ethereum-magicians.org/t/27725) - @Nerolation, 2 replies, EM/EIPs networking. Discussion topic for EIP-8159: eth/71 - Block Access List Exchange
- 2026-03-04 - [EL-CL Monitoring Dashboards: A Study with Nimbus](https://ethresear.ch/t/24282) - @Lau, 0 replies, ER/Data Science. StereumLabs, in collaboration with MigaLabs, has led the development of a comprehensive suite of Grafana dashboards designed to monitor metrics across multiple Consensus and Execution clients.
- 2026-03-09 - [GhostPool: Hiding Identity-Critical Metadata in Encrypted Mempool Admission](https://ethresear.ch/t/24327) - @wonj1012, 0 replies, ER/Execution Layer Research. Encrypted mempools hide transaction contents before inclusion, but they generally do not hide identity-critical admission metadata.
- 2026-03-10 - [Snap v2: Replacing Trie Healing with BALs](https://ethresear.ch/t/24333) - @Nero_eth, 0 replies, ER/Execution Layer Research. Snap sync () dramatically improved node sync when it launched in Geth v1.10.0.
- 2026-03-17 - [Exploring Signature-Free Post-Quantum RLPx Handshake](https://ethresear.ch/t/24413) - @manel1874, 1 reply, ER/Cryptography. This note collects ideas on how to design a signature-free authenticated key exchange (AKE) for the execution-layer P2P stack.
- 2026-03-18 - [Revisiting Falcon signature aggregation for PQ mempools](https://ethresear.ch/t/24431) - @b-wagn, 3 replies, ER/Cryptography. This post compares the size of signatures and aggregates for transactions using Falcon signatures (as defined in the Falcon specification), under different assumptions about key recovery and aggregation.
- 2026-03-18 - [EIP-8184: LUCID encrypted mempool](https://ethereum-magicians.org/t/28017) - @aelowsson, 2 replies, EM/EIPs core. Discussion topic for EIP-8184: LUCID encrypted mempool (PR).
- 2026-04-23 - [EIP-8237: Independent CL/EL Sync](https://ethereum-magicians.org/t/28331) - @potuz, 9 replies, EM/EIPs. The acccumulator should use previous withdrawals instead of current block withdrawals
- 2026-05-12 - [EL peer composition drifts on a fixed software baseline: two-week comparison on a 36-node fleet](https://ethresear.ch/t/24857) - @stefa2k, 0 replies, ER/Networking. In a recent fleet analysis (docs.stereumlabs.com/blog/ec-p2p-peering-behavior-analysis) we observed that DevP2P peer composition on a Besu node was ~75% Reth despite Reth’s ~12% aggregate network share.
- 2026-06-16 - [A Criticism of LUCID and Encryption-Scheme-Agnostic Encrypted Mempool Designs](https://ethresear.ch/t/25210) - @GottfriedHerold, 5 replies, ER/Uncategorized. EIP-8184 (LUCID) is a recent proposal for an encrypted mempool design.
- 2026-06-16 - [Encrypt The Mempool! - Provide feedback on the draft EIPs (8105 & 8184)](https://ethereum-magicians.org/t/28804) - @jannikluhn, 5 replies, EM/EIPs core. This topic is for submitting claims to the Encrypt The Mempool! bounty on POIDH
- 2026-08-04 - [EIP-8361: Transaction Validity Proofs](https://ethereum-magicians.org/t/29265) - @marchhill, 0 replies, EM/EIPs networking. Discussion topic for Add EIP: Transaction Validity Proofs by Marchhill · Pull Request #12075 · ethereum/EIPs · GitHub
- 2026-08-27 - [Sordino: a trust-minimized encrypted mempool for the OP Stack (working prototype, seeking feedback)](https://ethereum-magicians.org/t/29529) - @mythran, 1 reply, EM/Primordial Soup. Sordino is an EVM-native encrypted mempool for the OP Stack.
- 2026-09-07 - [Order-dependence as the classifying dimension for frame-transaction mempool admission](https://ethresear.ch/t/25934) - @AnkushinDaniil, 0 replies, ER/Execution Layer Research. The mempool-admission rules being layered onto frame transactions share a single implicit classifier: whether a validity check reads order-dependent state.
- 2026-09-18 - [Towards Encrypted Mempools from Threshold IBE without Batching](https://ethresear.ch/t/26040) - @GottfriedHerold, 5 replies, ER/Cryptography. We sketch an encrypted mempool for Ethereum that requires threshold IBE without batch decryption.
- 2026-10-10 - [EIP-8437: eth/73 - Proof wrapper propagation](https://ethereum-magicians.org/t/29934) - @marchhill, 1 reply, EM/Uncategorized. Discussion thread for Add EIP: eth/73 - Proof wrapper propagation by Marchhill · Pull Request #12423 · ethereum/EIPs · GitHub
- 2026-10-22 - [Reveal optionality in encrypted mempools: how big is the sender’s free option, and a post-quantum way to remove it](https://ethresear.ch/t/26169) - @arianaraghi, 1 reply, ER/Cryptography. I’ve been wondering how much the “free option” in encrypted mempools is actually worth, and what happens if you try to take it away.
- 2026-11-18 - [Add EIP: eth/74 - STARK Proof Exchange](https://ethereum-magicians.org/t/30430) - @Nerolation, 0 replies, EM/EIPs networking. Discussion topic for EIP-8247

### A.7 Discovery (12)

- 2018-11-02 - [Kademlia leads to network partition for Ethereum in theory](https://ethresear.ch/t/4088) - @ChengWang, 8 replies, ER/Security. Hello guys! As far as I know, Ethereum uses a variant of Kademlia protocol.
- 2020-05-20 - [Comparing discovery advertisement features by efficiency: ENR attributes and topic advertisement](https://ethresear.ch/t/7448) - @zilm, 0 replies, ER/Networking. Ongoing development of the Ethereum network, both 1.x and 2.0 requires specialization of peers and introducing a set of different peer roles and responsibilities.
- 2021-03-24 - [State Network DHT - Development Update #2](https://ethresear.ch/t/9005) - @pipermerriam, 12 replies, ER/Execution Layer Research. Another development update for the ongoing work to build out the State Network DHT for on-demand retrieval of the Ethereum State.
- 2022-11-16 - [Using Kademlia (Kad) for processing transactions; libp2p RPC for Ethereum clients?](https://ethereum-magicians.org/t/11764) - @rook, 0 replies, EM/Primordial Soup. As it stands, Ethereum nodes will reach out to the Kademlia DHT (Kad) for syncing block data: (To what extend does Ethereum benefit from Kademlia? - Consensus - Ethereum Research).
- 2023-01-10 - [Execution & Consensus Client Bootnodes](https://ethresear.ch/t/14588) - @pcaversaccio, 47 replies, ER/Architecture. Having looked in depth at the dependency of bootnodes, I would like to express my concerns about the centralisation and reliance on third-party cloud services that current bootnodes exhibit.
- 2023-11-23 - [Nebula - A novel discv5 DHT crawler](https://ethresear.ch/t/17488) - @dennis-tra, 2 replies, ER/Networking. I’m Dennis from the network measurement and protocol benchmarking team ProbeLab that spun out of Protocol Labs.
- 2024-02-20 - [Scalability limitations of Kademlia DHTs when Enabling Data Availability Sampling in Ethereum](https://ethresear.ch/t/18732) - @leobago, 0 replies, ER/Sharding. This is a summary of our paper on “Scalability limitations of Kademlia DHTs when Enabling Data Availability Sampling in Ethereum”
- 2024-02-25 - [EIP-7636: Extension of EIP-778 for "client" ENR Entry](https://ethereum-magicians.org/t/18935) - @JKinc, 6 replies, EM/EIPs networking. The Ethereum network consists of nodes running various client implementations.
- 2024-06-06 - [EIP-7718: Portal Wire Protocol a framework for discv5](https://ethereum-magicians.org/t/20230) - @KolbyML, 0 replies, EM/EIPs. This Post is a draft, but the core subject matter is likely to remain unchanged
- 2024-08-15 - [Ethereum discv5 DHT Network Health Weekly Reports](https://ethresear.ch/t/20282) - @yiannisbot, 0 replies, ER/Networking. The ProbeLab team has developed and deployed infrastructure to monitor several critical metrics for Ethereum’s CL discv5 DHT network.
- 2024-11-12 - [Crawling the Ethereum discv5 network - fast](https://ethresear.ch/t/20962) - @cskiraly, 0 replies, ER/Networking. In this post we introduce FastEthereumCrawler, a new crawler for the Node Discovery v5 (discv5) network used by Ethereum, the Portal Network, and a few others, allowing the crawling of large portions of the network in less than a minute.
- 2026-05-22 - [AetherWeave: stake-backed peer discovery for Ethereum](https://ethresear.ch/t/24927) - @kalpturer, 5 replies, ER/Networking. . Ethereum’s consensus layer makes identities expensive, but its peer-discovery layer still treats network identities as cheap.

### A.8 Privacy and attacks (24)

- 2019-02-18 - [Semaphore RLN, rate limiting nullifier for spam prevention in anonymous p2p setting](https://ethresear.ch/t/5009) - @barryWhiteHat, 7 replies, ER/zk-s[nt]arks. Using semaphore we use nullifiers to limit the rate at which someone can signal.
- 2019-11-07 - [Considerations for Network-level Validator Privacy in Proof of Stake](https://ethresear.ch/t/6422) - @Mikerah, 2 replies, ER/Privacy. In this post, I outline various considerations regarding network-level validator privacy and things to take into account before settling on any particular methods/strategy.
- 2020-03-27 - [Exploring a hybrid networking architecture for improved validator privacy in ETH2.0](https://ethresear.ch/t/7207) - @Mikerah, 6 replies, ER/Networking. We explore how a hybrid p2p and client-server network might improve validator privacy in ETH2.0.
- 2020-06-16 - [Packetology: Validator Privacy](https://ethresear.ch/t/7547) - @jrhea, 12 replies, ER/Networking. The Eth2 community has long speculated that validator privacy will be an issue.
- 2020-06-18 - [Packetology: Eth2 Testnet Block Propagation Analysis](https://ethresear.ch/t/7561) - @jrhea, 6 replies, ER/Networking. The purpose of this post is to present a view of the gossip data that I collected while monitoring the Witti testnet.
- 2020-06-29 - [De-anonymization using time sync vulnerabilities](https://ethresear.ch/t/7610) - @ericsson49, 0 replies, ER/Consensus. This is a follow up of Time as a Public Service in Byzantine context, Time attacks and security models and Sensor Fusion for BFT Clock Sync.
- 2020-08-29 - [A random graph model for Ethereum?](https://ethresear.ch/t/7916) - @newptcai, 0 replies, ER/Networking. I recently read this paper Low-Resource Eclipse Attacks on Ethereum’s Peer-to-Peer Network which explains how Ethereum nodes discover and connect to other nodes.
- 2021-07-25 - [Attacking Gasper without adversarial network delay](https://ethresear.ch/t/10187) - @jneu, 3 replies, ER/10. This attack was subsequently published in: “Three Attacks on Proof-of-Stake Ethereum”
- 2021-09-09 - [Private message sharing for ETH2 validators](https://ethresear.ch/t/10664) - @blagoj, 13 replies, ER/zk-s[nt]arks. Blagoj and Barry WhiteHat. Onur implemented the RLN construct.
- 2022-01-13 - [Whisk: A practical shuffle-based SSLE protocol for Ethereum](https://ethresear.ch/t/11763) - @asn, 21 replies, ER/Consensus. EDIT (01/08/2023): Remove any mention of permutation commitments (we don’t need them) EDIT (01/08/2023): Replace Feistelshuffle with the simplified shuffling strategy
- 2022-07-14 - [How I learned to stop worrying about the DoS and love the chain](https://ethereum-magicians.org/t/9941) - @asn, 2 replies, EM/Primordial Soup. This post is about validator privacy in the Ethereum proof-of-stake world.
- 2022-08-12 - [Full nodes behind TOR and other proxies](https://ethresear.ch/t/13357) - @p_m, 1 reply, ER/Networking. Currently it’s impossible to run full node behind censorship-resistant proxies such as tor.
- 2022-11-07 - [A Tor-based Validator Anonymity Approach (incl. comparison to Dandelion)](https://ethresear.ch/t/14134) - @kaiserd, 10 replies, ER/Privacy. This post proposes a Tor-based approach for relatively easy-to-deploy validator anonymity, with a focus on protecting the next epoch’s validator from DoS attacks.
- 2023-04-18 - [Equivocation attacks in mev-boost and ePBS](https://ethresear.ch/t/15338) - @mikeneuder, 0 replies, ER/Proof-of-Stake. cross posted at Equivocation attacks in mev-boost and ePBS - HackMD
- 2024-05-13 - [Sandwitch attacks on ePBS](https://ethresear.ch/t/19538) - @potuz, 2 replies, ER/Consensus. In this quick note we analyze the special case of ex-anti and sandwitch attacks on ePBS vs the current implementation.
- 2024-07-02 - [Fork Choice Attacks and Protections in EPBS](https://ethresear.ch/t/19951) - @terence, 2 replies, ER/Proof-of-Stake. This post explores fork choice attacks through the perspective of ePBS, focusing on the new fork choice boost parameters and the rationale behind their design.
- 2024-09-20 - [Privacy Problems in the P2P Network and What They Tell Us](https://ethresear.ch/t/20463) - @liobaheimbach, 0 replies, ER/Networking. Preprint: [2409.04366] Deanonymizing Ethereum Validators: The P2P Network Has a Privacy Issue
- 2024-11-07 - [Improving connectivity and preventing censorship in networks](https://ethresear.ch/t/20942) - @Uptrenda, 0 replies, ER/Networking. Imagine if you could easily run a blockchain node and anyone could connect.
- 2024-11-20 - [Transport privacy exploration of the Validator-Relayer Builder API](https://ethresear.ch/t/21050) - @QYu, 0 replies, ER/Privacy. The availability of metadata from the networking layer of Ethereum, particularly in Proposer-Builder Separation (PBS)-enabled environments poses real and immediate privacy risks.
- 2026-07-02 - [SPREAD: Extending GossipSub with Efficient Anonymous Dissemination](https://ethresear.ch/t/25343) - @MatheusFranco99, 4 replies, ER/Networking. A draft spec was proposed to (PR #726). A reference implementation is open for (PR #717).
- 2026-09-08 - [Mempool Account Transaction Capacity from Historical Activity (MATCHA)](https://ethresear.ch/t/25949) - @soispoke, 12 replies, ER/Execution Layer Research. Frame Transactions (EIP-8141) allow applications to define their own validation and gas payment logic.
- 2026-09-24 - [CHAMP: Hardening the Mempool with CHain-Anchored, Multi-dimensional Peer Protection](https://ethresear.ch/t/26074) - @cskiraly, 0 replies, ER/Execution Layer Research. Clients keep their peer set fresh with random churn — periodically dropping random peers.
- 2026-10-05 - [Accountability for Encrypted Mempools](https://ethresear.ch/t/26123) - @arantxazapico, 0 replies, ER/Cryptography. The prevalence of sandwich attacks on Ethereum highlights a fundamental vulnerability in public mempools: because pending transactions are visible to all participants before inclusion, block proposers and searchers can strategically reorder them to extract value.
- 2026-11-06 - [How large can EIP-8141's validation budget be? A mempool DoS benchmark](https://ethresear.ch/t/26224) - @deanstef, 0 replies, ER/Execution Layer Research. EIP-8141 caps unpaid validation at = 100k; too low for a Groth16 privacy transfer or post-quantum signatures.

### A.9 Slot timing (6)

- 2024-08-14 - [On Attestations, Block Propagation, and Timing Games](https://ethresear.ch/t/20272) - @Nero_eth, 5 replies, ER/Proof-of-Stake. In the following research piece, I want to show the evolution of proposer timing games and analyze their impact on attesters.
- 2025-06-20 - [EIP-7782: The case for 2x shorter slot times in Glamsterdam](https://ethereum-magicians.org/t/24616) - @barnabe, 4 replies, EM/EIPs. Shorter slot times make Ethereum a better confirmation engine, which is arguably one of its main value propositions for apps and rollups settling on Ethereum L1.
- 2026-02-10 - [The Case for ⚡️🎰 Quick Slots in Hegota](https://ethereum-magicians.org/t/27708) - @CarlBeek, 7 replies, EM/EIPs core. We are proposing shorter slots for Hegota as it will significantly improve the UX of Ethereum.
- 2026-03-23 - [EIP-8198 - Quick Slots ⚡️🎰](https://ethereum-magicians.org/t/28057) - @CarlBeek, 5 replies, EM/EIPs. 2026-02-10: EthMagicians thread on Quick Slots in Hegota
- 2026-03-28 - [Effects of Latency Reduction on Staking Revenue](https://ethresear.ch/t/24528) - @MoritzGrundei, 0 replies, ER/Economics. Cross posted on Optimizing an $100B Market: Effects of Latency Reduction on ETH Staking Revenue
- 2026-07-01 - [Is the slot-0 reorg cost fixable? EPBs attestation deadline study](https://ethresear.ch/t/25338) - @CPerezz, 2 replies, ER/Consensus. Glamsterdam has to pick where the attestation deadline sits — second 2, 3, or 4 of the slot — and the epoch boundary is the reason that choice is hard.

## Part B - most-posted Discord links per channel

Source: `sources/discord/archive/links.tsv` (rows are distinct combinations of URL, channel, thread, date and author, so a URL repeated by the same person on the same day counts once). URL fragments and trailing slashes are removed before counting. Scope: the 18 channels named in the brief plus any URL from any other channel containing ethp2p, leanSpec, leanEthereum, pq-devnet, post-quantum, gossipsub, libp2p, devp2p or discv5. Top 40 per channel by number of posts, ties broken by earliest date; the full list is in `sources/links-discord-classified.tsv`.

### #post-quantum (198 distinct URLs, 239 posts)

1. 5x, first 2025-08-19, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/9/files
2. 4x, first 2025-08-27, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/18
3. 3x, first 2025-08-13, GitHub PR - https://github.com/ethpandaops/eth-beacon-genesis/pull/36
4. 3x, first 2025-08-19, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/9
5. 3x, first 2025-08-28, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/19
6. 3x, first 2025-08-28, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/20
7. 3x, first 2025-09-16, GitHub issue - https://github.com/ethereum/pm/issues/1728
8. 2x, first 2025-08-06, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/5
9. 2x, first 2025-08-13, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/8
10. 2x, first 2025-08-19, GitHub file (code) - https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs
11. 2x, first 2025-08-20, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/11
12. 2x, first 2025-08-25, GitHub file (code) - https://github.com/b-wagn/hypercube-hashsig-parameters/blob/9b08163f7e916ddbd8676d4d49e60438c891862f/hypercube.py
13. 2x, first 2025-08-25, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/15
14. 2x, first 2025-08-30, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/24
15. 2x, first 2025-08-31, GitHub PR - https://github.com/g11tech/leanSpec/pull/1
16. 2x, first 2025-08-31, spec/doc file - https://github.com/leanEthereum/leanSpec/tree/main/docs
17. 2x, first 2025-09-03, HackMD/notes - https://hackmd.io/@kamilsa/ry3sOVBLex
18. 2x, first 2025-09-04, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/15/commits/f6f9d2773900ba7dea3ffb559956ddf280f98971
19. 2x, first 2025-09-08, GitHub PR - https://github.com/leanEthereum/leanSpec/pull/36
20. 2x, first 2025-10-01, GitHub PR - https://github.com/leanEthereum/leanMetrics/pull/4
21. 2x, first 2025-10-03, GitHub other (actions) - https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18087107869/job/51459998960
22. 2x, first 2025-11-05, video/call - https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1
23. 2x, first 2025-11-15, telegram - https://t.me/+jC1NjvzXTekwYWFh
24. 2x, first 2025-12-01, GitHub PR - https://github.com/leanEthereum/leanMetrics/pull/6
25. 2x, first 2025-12-04, GitHub file (code) - https://github.com/blockblaz/lean-quickstart/blob/main/client-cmds/lantern-cmd.sh
26. 2x, first 2025-12-09, GitHub other (user/org) - https://github.com/ch4r10t33r
27. 2x, first 2025-12-09, GitHub other (user/org) - https://github.com/ch4r10t33r.keys
28. 2x, first 2025-12-15, GitHub issue - https://github.com/leanEthereum/pm/issues/50
29. 2x, first 2025-12-19, calendar/scheduling - https://luma.com/fort_mode
30. 2x, first 2026-02-15, other - https://www.preprints.org/manuscript/202510.1649
31. 2x, first 2026-06-24, tweet - https://x.com/EliBenSasson/status/1332057814131494917?s=20
32. 1x, first 2025-07-25, spec/doc file - https://github.com/leanEthereum/pm/blob/main/pq-interop/pq-interop-pm.md
33. 1x, first 2025-08-06, spec/doc file - https://eips.ethereum.org/EIPS/eip-7932
34. 1x, first 2025-08-06, GitHub issue - https://github.com/ethereum/pm/issues/1448
35. 1x, first 2025-08-06, video/call - https://youtu.be/Eft4K0lGdBo?feature=shared
36. 1x, first 2025-08-07, spec/doc file - https://eips.ethereum.org/EIPS/eip-6404
37. 1x, first 2025-08-07, spec/doc file - https://eips.ethereum.org/EIPS/eip-6493
38. 1x, first 2025-08-07, spec/doc file - https://eips.ethereum.org/EIPS/eip-7919
39. 1x, first 2025-08-07, forum post - https://ethereum-magicians.org/t/glamsterdam-headliner-proposal-pureth/24459
40. 1x, first 2025-08-07, spec/doc file - https://github.com/SirSpudlington/EIPs/blob/4cbe572922fe6aa20b07c8a04e28c4c6f5a8a4f0/EIPS/eip-7932.md

### #networking (171 distinct URLs, 187 posts)

1. 4x, first 2020-04-07, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md
2. 3x, first 2020-05-13, spec/doc file - https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md
3. 2x, first 2020-03-23, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/master/specs/phase0/p2p-interface.md
4. 2x, first 2020-03-25, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/v011x/specs/phase0/p2p-interface.md
5. 2x, first 2020-05-07, other - http://eth2.info
6. 2x, first 2020-07-23, GitHub issue - https://github.com/ethereum/eth2.0-specs/issues/1981
7. 2x, first 2020-07-23, GitHub PR - https://github.com/libp2p/go-libp2p-pubsub/pull/359
8. 2x, first 2021-08-24, GitHub PR - https://github.com/libp2p/specs/pull/349
9. 2x, first 2021-08-24, GitHub PR - https://github.com/libp2p/specs/pull/353
10. 2x, first 2022-08-17, forum post - https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763
11. 2x, first 2023-10-25, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/300df874d789eba38fe652d270c8998c8759937c/params/bootnodes.go
12. 2x, first 2024-03-31, HackMD/notes - https://hackmd.io/@n0ble/eip7549_onchain_aggregates
13. 2x, first 2025-03-12, dashboard/tool - https://probelab.io/ethereum/keydensity
14. 1x, first 2019-12-04, video/call - https://ethereumfoundation.zoom.us/j/497474289
15. 1x, first 2019-12-04, GitHub issue - https://github.com/ethereum/eth2.0-pm/issues/106
16. 1x, first 2019-12-11, spec/doc file - https://github.com/ethereum/devp2p/blob/master/caps/eth.md
17. 1x, first 2019-12-16, GitHub file (code) - https://github.com/ethereumjs/ethereumjs-devp2p/blob/master/src/rlpx/peer.js
18. 1x, first 2019-12-17, spec/doc file - https://eips.ethereum.org/EIPS/eip-2124
19. 1x, first 2019-12-17, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/dev/specs/networking/p2p-interface.md
20. 1x, first 2019-12-17, GitHub issue - https://github.com/ethereum/eth2.0-specs/issues/1531
21. 1x, first 2019-12-17, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1534
22. 1x, first 2019-12-17, HackMD/notes - https://hackmd.io/@jgm/SJGg_VLCS
23. 1x, first 2019-12-19, GitHub issue - https://github.com/ethereum/eth2.0-pm/issues/116
24. 1x, first 2019-12-20, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1549
25. 1x, first 2020-01-25, tweet - https://twitter.com/sarah_edo/status/712482904090128387
26. 1x, first 2020-01-25, other - https://xkcd.com/2259
27. 1x, first 2020-01-31, other - https://community.whiteblock.io/t/testing-gossipsub-with-genesis-the-results/81
28. 1x, first 2020-01-31, GitHub repository - https://github.com/whiteblock/gossipsub-testing
29. 1x, first 2020-01-31, blog - https://medium.com/whiteblock/testing-gossipsub-with-genesis-6f89e845b7c1
30. 1x, first 2020-02-04, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1606
31. 1x, first 2020-02-04, spec/doc file - https://github.com/google/snappy/blob/master/framing_format.txt
32. 1x, first 2020-02-07, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1607
33. 1x, first 2020-02-08, spec/doc file - https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1344.md
34. 1x, first 2020-02-17, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1624
35. 1x, first 2020-03-04, video/call - https://ethereumfoundation.zoom.us/j/332459229
36. 1x, first 2020-03-04, GitHub other (gist) - https://gist.github.com/dryajov/91300c9c02fc48a1c0ff29708e562369
37. 1x, first 2020-03-04, GitHub repository - https://github.com/protolambda/rumor
38. 1x, first 2020-03-15, GitHub repository - https://github.com/protolambda/pyrum
39. 1x, first 2020-03-19, GitHub issue - https://github.com/ethereum/eth2.0-specs/issues/1637
40. 1x, first 2020-03-25, HackMD/notes - https://hackmd.io/@benjaminion/rkEn7C_88

### #el-networking (36 distinct URLs, 40 posts)

1. 4x, first 2025-12-02, HackMD/notes - https://notes.ethereum.org/@cskiraly/el-discovery-v5-tracker
2. 2x, first 2025-12-11, GitHub issue - https://github.com/erigontech/erigon/issues/18195
3. 1x, first 2025-10-06, discord - https://discord.com/channels/595666850260713488/688075293562503241/1405833836691980451
4. 1x, first 2025-10-13, GitHub issue - https://github.com/hyperledger/besu/issues/4089
5. 1x, first 2025-11-28, spec/doc file - https://eips.ethereum.org/EIPS/eip-7975
6. 1x, first 2025-12-02, spec/doc file - https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8077.md
7. 1x, first 2025-12-02, GitHub PR - https://github.com/ethereum/EIPs/pull/10853
8. 1x, first 2026-02-12, dashboard/tool - https://etherscan.io/block/24436065
9. 1x, first 2026-02-12, dashboard/tool - https://etherscan.io/block/24441313
10. 1x, first 2026-02-12, dashboard/tool - https://etherscan.io/tx/0x6bf963808d27c2ed3b2fa08452ed5ceb95682a26707af0e524a67776a2e45ec1
11. 1x, first 2026-02-12, GitHub other (gist) - https://gist.github.com/flcl42/059a88f80eb5774db18bbe1008cdcb90
12. 1x, first 2026-03-04, spec/doc file - https://github.com/eth-clients/mainnet/blob/main/metadata/bootstrap_nodes.yaml
13. 1x, first 2026-03-09, spec/doc file - https://github.com/nerolation/EIPs/blob/toni/snap-2/EIPS/eip-9999.md
14. 1x, first 2026-03-10, forum post - https://ethresear.ch/t/snap-v2-replacing-trie-healing-with-bals/24333
15. 1x, first 2026-03-30, HackMD/notes - https://hackmd.io/@bosulmun/HyifHDRcZl
16. 1x, first 2026-04-23, spec/doc file - https://eips.ethereum.org/EIPS/eip-8070
17. 1x, first 2026-04-23, GitHub PR - https://github.com/ethereum/execution-apis/pull/774
18. 1x, first 2026-04-23, GitHub PR - https://github.com/ethereum/hive/pull/1442
19. 1x, first 2026-04-23, GitHub issue - https://github.com/ethereum/pm/issues/2015
20. 1x, first 2026-04-23, GitHub PR - https://github.com/paradigmxyz/reth/pull/23686
21. 1x, first 2026-05-11, GitHub PR - https://github.com/ethereum/devp2p/pull/269
22. 1x, first 2026-05-12, GitHub PR - https://github.com/ethereum/devp2p/pull/264
23. 1x, first 2026-05-20, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/918d46b942b9d9f2a13c02cf12a651ba9ccae879/p2p/discover/v4_udp.go
24. 1x, first 2026-05-20, GitHub PR - https://github.com/ethereum/hive/pull/1501
25. 1x, first 2026-05-20, HackMD/notes - https://notes.ethereum.org/B5LLNkLHTUWUP7rWlJJi9Q
26. 1x, first 2026-05-21, GitHub PR - https://github.com/ethereum/hive/pull/1503
27. 1x, first 2026-06-03, GitHub PR - https://github.com/NethermindEth/nethermind/pull/11728
28. 1x, first 2026-06-17, GitHub PR - https://github.com/besu-eth/besu/pull/10624
29. 1x, first 2026-06-17, GitHub PR - https://github.com/ethereum/hive/pull/1546
30. 1x, first 2026-07-29, GitHub PR - https://github.com/NethermindEth/nethermind/pull/12601
31. 1x, first 2026-07-29, GitHub PR - https://github.com/ethpandaops/ethereum-package/pull/1460
32. 1x, first 2026-07-29, GitHub PR - https://github.com/status-im/nimbus-eth1/pull/4476
33. 1x, first 2026-07-29, GitHub PR - https://github.com/status-im/nimbus-eth1/pull/4582
34. 1x, first 2026-09-18, GitHub PR - https://github.com/eth-clients/mainnet/pull/15
35. 1x, first 2026-09-24, forum post - https://ethresear.ch/t/champ-hardening-the-mempool-with-chain-anchored-multi-dimensional-peer-protection/26074
36. 1x, first 2026-10-07, GitHub PR - https://github.com/besu-eth/besu/pull/11344

### #libp2p (8 distinct URLs, 9 posts)

1. 2x, first 2019-07-17, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1281
2. 1x, first 2019-08-02, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1328
3. 1x, first 2019-10-23, other - https://community.whiteblock.io/t/gossipsub-tests/17
4. 1x, first 2019-10-23, GitHub repository - https://github.com/whiteblock/gossipsub-testing
5. 1x, first 2019-10-29, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/1457
6. 1x, first 2019-11-26, other - https://community.whiteblock.io/t/gossipsub-tests/17/29
7. 1x, first 2020-08-06, spec/doc file - https://github.com/libp2p/gossipsub-hardening/blob/master/README-shared-environment.md
8. 1x, first 2021-07-26, spec/doc file - https://github.com/ethereum/devp2p/blob/master/discv4.md

### #discv5-focus (40 distinct URLs, 49 posts)

1. 4x, first 2020-09-16, GitHub PR - https://github.com/ethereum/devp2p/pull/157
2. 3x, first 2020-05-20, GitHub issue - https://github.com/ethereum/devp2p/issues/152
3. 3x, first 2021-02-03, spec/doc file - https://github.com/eth2-clients/eth2-mainnet/blob/master/bootnodes.txt
4. 2x, first 2020-02-27, GitHub repository - https://github.com/PegaSysEng/discovery
5. 2x, first 2020-10-03, GitHub issue - https://github.com/ethereum/devp2p/issues/163
6. 1x, first 2020-02-27, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md
7. 1x, first 2020-02-27, GitHub repository - https://github.com/protolambda/rumor
8. 1x, first 2020-02-27, GitHub repository - https://github.com/zilm13/discv5
9. 1x, first 2020-02-27, other - https://our.status.im/nimbus-status-update-february-so-far
10. 1x, first 2020-02-28, spec/doc file - https://github.com/eth2-clients/eth2-testnets/blob/master/nimbus/testnet1/bootstrap_nodes.txt
11. 1x, first 2020-02-28, GitHub issue - https://github.com/golang/go/issues/34189
12. 1x, first 2020-05-20, GitHub issue - https://github.com/ethereum/devp2p/issues/131
13. 1x, first 2020-05-29, other - https://docs.rs/multiaddr/0.3.1/multiaddr/enum.AddrComponent.html
14. 1x, first 2020-05-30, forum post - https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337
15. 1x, first 2020-05-30, GitHub repository - https://github.com/ethereum/alexandria
16. 1x, first 2020-06-16, GitHub issue - https://github.com/status-im/nim-eth/issues/250
17. 1x, first 2020-07-29, spec/doc file - https://github.com/goerli/medalla/blob/master/medalla/bootnodes.txt
18. 1x, first 2020-08-28, GitHub issue - https://github.com/ethereum/devp2p/issues/136
19. 1x, first 2020-08-28, paper - https://ieeexplore.ieee.org/document/8647195
20. 1x, first 2020-09-23, GitHub PR - https://github.com/ethereum/ddht/pull/92
21. 1x, first 2020-09-23, GitHub file (code) - https://github.com/fjl/go-ethereum/tree/p2p-discover-v5-new-format
22. 1x, first 2020-09-30, spec/doc file - https://github.com/fjl/devp2p/blob/discv5-v1-update/discv5/discv5-wire-test-vectors.md
23. 1x, first 2020-10-04, GitHub PR - https://github.com/fjl/go-ethereum/pull/7
24. 1x, first 2020-10-05, GitHub issue - https://github.com/cburgdorf/rusty-rlp/issues/16
25. 1x, first 2020-10-05, GitHub repository - https://github.com/fjl/discv5-interop
26. 1x, first 2020-10-05, GitHub file (code) - https://github.com/fjl/go-ethereum/blob/p2p-discover-v5-new-format/cmd/devp2p/internal/v5test/discv5tests.go
27. 1x, first 2020-10-08, spec/doc file - https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md
28. 1x, first 2020-10-15, other - https://enr-viewer.com
29. 1x, first 2020-10-15, GitHub repository - https://github.com/protolambda/discv5-catdog
30. 1x, first 2020-10-30, GitHub file (code) - https://github.com/ethereum/ddht/blob/59dff07bcd6efc40b92c11a30d686c6730108d5c/ddht/v5_1/packets.py
31. 1x, first 2021-01-29, GitHub PR - https://github.com/eth2-clients/eth2-mainnet/pull/4
32. 1x, first 2021-02-17, GitHub repository - https://github.com/sigp/discv5
33. 1x, first 2021-02-27, spec/doc file - https://github.com/ethereum/devp2p/blob/master/discv5/discv5.md
34. 1x, first 2021-02-27, GitHub file (code) - https://github.com/ethereum/go-ethereum/tree/master/p2p/discover
35. 1x, first 2021-02-27, other - https://pkg.go.dev/github.com/ethereum/go-ethereum@v1.9.25/p2p/discv5
36. 1x, first 2021-03-01, other - https://www.bittorrent.org/beps/bep_0029.html
37. 1x, first 2021-05-18, GitHub PR - https://github.com/eth2-clients/eth2-mainnet/pull/5
38. 1x, first 2021-05-18, GitHub file (code) - https://github.com/eth2-clients/eth2-testnets/tree/master/shared/mainnet
39. 1x, first 2021-06-26, GitHub repository - https://github.com/datahop/p2p-service-discovery
40. 1x, first 2021-07-16, spec/doc file - https://github.com/status-im/nim-eth/blob/master/doc/discv5.md

### #sparse-blobpool (14 distinct URLs, 15 posts)

1. 2x, first 2026-06-29, GitHub PR - https://github.com/OffchainLabs/prysm/pull/17051
2. 1x, first 2026-06-03, spec/doc file - https://eips.ethereum.org/EIPS/eip-8070
3. 1x, first 2026-06-08, GitHub file (code) - https://github.com/healthykim/go-ethereum/tree/bs/cell-blobpool/sparse-v2
4. 1x, first 2026-06-08, GitHub PR - https://github.com/lambdaclass/ethrex/pull/6776
5. 1x, first 2026-06-08, other - https://hub.docker.com/repository/docker/bosulmun/geth-sbp/general
6. 1x, first 2026-06-09, GitHub PR - https://github.com/ethereum/execution-apis/pull/796
7. 1x, first 2026-06-09, GitHub other (actions) - https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/27197055692
8. 1x, first 2026-06-16, GitHub PR - https://github.com/status-im/nimbus-eth2/pull/8066
9. 1x, first 2026-07-01, GitHub issue - https://github.com/NethermindEth/nethermind/issues/12147
10. 1x, first 2026-07-30, GitHub PR - https://github.com/ethereum/execution-specs/pull/2948
11. 1x, first 2026-07-30, GitHub PR - https://github.com/sigp/lighthouse/pull/9438
12. 1x, first 2026-08-10, GitHub PR - https://github.com/ethereum/execution-specs/pull/3344
13. 1x, first 2026-08-10, GitHub PR - https://github.com/ethereum/execution-specs/pull/3346~~
14. 1x, first 2026-08-11, GitHub PR - https://github.com/ethereum/execution-specs/pull/3359

### #cell-level-deltas (60 distinct URLs, 69 posts)

1. 4x, first 2026-04-30, GitHub PR - https://github.com/ethereum/go-ethereum/pull/34859
2. 3x, first 2026-05-07, discord - https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598
3. 2x, first 2026-04-20, GitHub file (code) - https://github.com/MarcoPolo/prysm/blob/e8480a86afbf850505f5e023754b7266257d3175/beacon-chain/p2p/pubsub.go
4. 2x, first 2026-05-01, dashboard/tool - https://dora.blob-devnet-0.ethpandaops.io/slots
5. 2x, first 2026-06-18, spec/doc file - https://github.com/ethereum/consensus-specs/blob/master/specs/gloas/partial-columns/p2p-interface.md
6. 2x, first 2026-07-09, GitHub PR - https://github.com/OffchainLabs/prysm/pull/17065
7. 1x, first 2026-04-20, GitHub file (code) - https://github.com/MarcoPolo/prysm/blob/e8480a86afbf850505f5e023754b7266257d3175/beacon-chain/sync/subscriber.go
8. 1x, first 2026-04-20, GitHub PR - https://github.com/ethereum/consensus-specs/pull/4558
9. 1x, first 2026-04-20, GitHub PR - https://github.com/ethereum/consensus-specs/pull/5141
10. 1x, first 2026-04-20, GitHub file (code) - https://github.com/libp2p/go-libp2p-pubsub/blob/5cde33c38137d80c2d7cf3c2a5152ce7e7e05f49/pubsub.go
11. 1x, first 2026-04-21, GitHub PR - https://github.com/ethereum/consensus-specs/pull/4645
12. 1x, first 2026-04-21, dashboard/tool - https://grafana.observability.ethpandaops.io/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=now-12h&to=now&timezone=browser
13. 1x, first 2026-04-23, GitHub issue - https://github.com/ethereum/consensus-specs/issues/4611
14. 1x, first 2026-04-28, dashboard/tool - https://dora.blob-devnet-0.ethpandaops.io/clients/consensus
15. 1x, first 2026-04-28, GitHub commit/compare - https://github.com/OffchainLabs/prysm/commit/e28374e26f38439c69c32a27fdf22681045f6efe
16. 1x, first 2026-04-28, GitHub PR - https://github.com/ethereum/beacon-metrics/pull/21/changes
17. 1x, first 2026-04-29, GitHub repository - https://github.com/ethpandaops/brakebear
18. 1x, first 2026-04-30, GitHub PR - https://github.com/ethereum/execution-apis/pull/774
19. 1x, first 2026-05-01, HackMD/notes - https://hackmd.io/gXPFY4lmQ_OXmjvs37O9eg
20. 1x, first 2026-05-04, dashboard/tool - http://149.248.12.203:3000/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=2000-01-01T00:00:00.000Z&to=2000-01-01T00:40:00.000Z&timezone=browser
21. 1x, first 2026-05-06, dashboard/tool - https://grafana.observability.ethpandaops.io/d/bfbnwkabmnoxsb/marco-cell-level-deltas-devnet-dashboard?orgId=1&from=now-6h&to=now&timezone=browser&viewPanel=panel-11
22. 1x, first 2026-05-06, dashboard/tool - https://grafana.observability.ethpandaops.io/explore?schemaVersion=1&panes=%7B%22m0l%22%3A%7B%22datasource%22%3A%22UhcO3vy7z%22%2C%22queries%22%3A%5B%7B%22refId%22%3A%22A%22%2C%22expr%22%3A%22histogram_quantile%28%5Cn++0.50%2C%5Cn++sum+by+%28network%2Cexecution_client%2C+le%29+%28%5Cn++++rate%28beacon_engine_getBlobsV2_request_duration_seconds_bucket%7Bexecution_client%3D%5C%22geth%5C%22%7D%5B5m%5D%29%5Cn++%29%5Cn%29%22%2C%22range%22%3Atrue%2C%22instant%22%3Atrue%2C%22datasource%22%3A%7B%22type%22%3A%22prometheus%22%2C%22uid%22%3A%22UhcO3vy7z%22%7D%2C%22editorMode%22%3A%22code%22%2C%22legendFormat%22%3A%22V2+%7B%7Bnetwork%7D%7D+%7B%7Bexecution_client%7D%7D%22%7D%2C%7B%22refId%22%3A%22B%22%2C%22expr%22%3A%22histogram_quantile%28%5Cn++0.50%2C%5Cn++sum+by+%28network%2Cexecution_client%2C+le%29+%28%5Cn++++rate%28beacon_engine_getBlobsV3_request_duration_seconds_bucket%7Bexecution_client%3D%5C%22geth%5C%22%7D%5B5m%5D%29%5Cn++%29%5Cn%29%22%2C%22range%22%3Atrue%2C%22instant%22%3Atrue%2C%22datasource%22%3A%7B%22type%22%3A%22prometheus%22%2C%22uid%22%3A%22UhcO3vy7z%22%7D%2C%22editorMode%22%3A%22code%22%2C%22legendFormat%22%3A%22V3+%7B%7Bnetwork%7D%7D++%7B%7Bexecution_client%7D%7D%22%7D%5D%2C%22range%22%3A%7B%22from%22%3A%22now-3h%22%2C%22to%22%3A%22now%22%7D%7D%7D&orgId=1
23. 1x, first 2026-05-08, GitHub PR - https://github.com/ethereum/consensus-specs/pull/5226
24. 1x, first 2026-05-08, other - https://hub.docker.com/r/ethpandaops/geth/tags?name=has-blobs
25. 1x, first 2026-05-11, spec/doc file - https://github.com/ethpandaops/blob-devnets/blob/master/ansible/inventories/devnet-0/group_vars/all/images.yaml
26. 1x, first 2026-05-11, spec/doc file - https://github.com/ethpandaops/blob-devnets/blob/master/ansible/inventories/devnet-0/group_vars/geth.yaml
27. 1x, first 2026-05-11, gif/meme - https://klipy.com/gifs/uno-uno-reverse-4--k01KRB0Y5ZBRZ3BP8KCE18XHN54
28. 1x, first 2026-05-12, dashboard/tool - https://dora.hoodi.ethpandaops.io/blobs
29. 1x, first 2026-05-12, dashboard/tool - https://dora.hoodi.ethpandaops.io/validators/activity
30. 1x, first 2026-05-12, GitHub PR - https://github.com/ethereum/go-ethereum/pull/34948
31. 1x, first 2026-05-12, dashboard/tool - https://grafana.observability.ethpandaops.io/explore?schemaVersion=1&panes=%7B%22jzw%22:%7B%22datasource%22:%22aew9v3da583cwa%22,%22queries%22:%5B%7B%22refId%22:%22A%22,%22datasource%22:%7B%22type%22:%22tempo%22,%22uid%22:%22aew9v3da583cwa%22%7D,%22queryType%22:%22traceqlSearch%22,%22limit%22:20,%22tableType%22:%22traces%22,%22metricsQueryType%22:%22range%22,%22filters%22:%5B%7B%22id%22:%22c7b7c52d%22,%22operator%22:%22%3D%22,%22scope%22:%22resource%22,%22tag%22:%22service.instance.id%22,%22value%22:%5B%22blob-devnet-0-lighthouse-geth-super-2%22%5D,%22valueType%22:%22string%22%7D,%7B%22id%22:%22service-name%22,%22tag%22:%22service.name%22,%22operator%22:%22%3D%22,%22scope%22:%22resource%22,%22value%22:%5B%22geth%22%5D,%22valueType%22:%22string%22%7D,%7B%22id%22:%22span-name%22,%22tag%22:%22name%22,%22operator%22:%22%3D%22,%22scope%22:%22span%22,%22value%22:%5B%5D,%22valueType%22:%22string%22%7D%5D%7D%5D,%22range%22:%7B%22from%22:%22now-1h%22,%22to%22:%22now%22%7D%7D,%22uew%22:%7B%22datasource%22:%22aew9v3da583cwa%22,%22queries%22:%5B%7B%22query%22:%22f456b7e4344c9fae44774c22cc1fd165%22,%22queryType%22:%22traceql%22,%22refId%22:%22A%22,%22limit%22:20,%22tableType%22:%22traces%22,%22metricsQueryType%22:%22range%22%7D%5D,%22range%22:%7B%22from%22:%221778586632704%22,%22to%22:%221778590232704%22%7D%7D%7D&orgId=1
32. 1x, first 2026-05-13, dashboard/tool - https://dora.blob-devnet-0.ethpandaops.io/validators/summary
33. 1x, first 2026-05-13, GitHub PR - https://github.com/ethereum/consensus-specs/pull/5246
34. 1x, first 2026-05-13, spec/doc file - https://github.com/jtraglia/consensus-specs/blob/7d9a1482b14107305c6d7fd8d0948995c6b947fd/specs/fulu/partial-columns/p2p-interface.md
35. 1x, first 2026-05-13, spec/doc file - https://github.com/jtraglia/consensus-specs/blob/7d9a1482b14107305c6d7fd8d0948995c6b947fd/tests/core/pyspec/eth_consensus_specs/test/fulu/networking/test_gossip_partial_data_column_sidecar.py
36. 1x, first 2026-05-14, GitHub PR - https://github.com/OffchainLabs/prysm/pull/16774
37. 1x, first 2026-05-27, GitHub PR - https://github.com/OffchainLabs/prysm/pull/16844
38. 1x, first 2026-05-28, dashboard/tool - https://dora.blob-devnet-0.ethpandaops.io
39. 1x, first 2026-05-28, GitHub issue - https://github.com/OffchainLabs/prysm/issues/16844
40. 1x, first 2026-05-28, GitHub PR - https://github.com/sigp/lighthouse/pull/9361

### #data-availability-sampling (115 distinct URLs, 134 posts)

1. 8x, first 2024-06-25, docs/sheets - https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing
2. 3x, first 2024-07-25, GitHub PR - https://github.com/ethereum/execution-apis/pull/559
3. 2x, first 2022-06-21, spec/doc file - https://github.com/ethereum/requests-for-proposals/blob/master/open-rfps/das.md
4. 2x, first 2022-09-07, HackMD/notes - https://notes.ethereum.org/@dankrad/new_sharding
5. 2x, first 2024-04-19, forum post - https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046
6. 2x, first 2024-05-07, HackMD/notes - https://notes.ethereum.org/@fradamt/das-fork-choice
7. 2x, first 2024-05-28, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3779
8. 2x, first 2024-05-28, HackMD/notes - https://hackmd.io/@fradamt/peerdas-fc2
9. 2x, first 2024-06-11, docs/sheets - https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit
10. 2x, first 2024-07-03, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3832
11. 2x, first 2024-07-25, forum post - https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921
12. 2x, first 2024-07-25, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md?plain=1
13. 1x, first 2022-08-10, tweet - https://twitter.com/theo_diamandis/status/1557411932407140352?s=20&t=ji4Dr9NUTC0IfbJdQL9lrw
14. 1x, first 2022-08-26, GitHub PR - https://github.com/ethereum/EIPs/pull/5353
15. 1x, first 2022-09-07, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/validator.md
16. 1x, first 2022-09-07, HackMD/notes - https://notes.ethereum.org/@djrtwo/das-building-blocks
17. 1x, first 2022-09-07, HackMD/notes - https://notes.ethereum.org/@vbuterin/proto_danksharding_faq
18. 1x, first 2022-09-10, blog - https://blog.acolyer.org/2014/12/16/f4-facebooks-warm-blob-storage-system
19. 1x, first 2022-09-10, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/validator.md
20. 1x, first 2022-09-16, forum other - https://ethresear.ch
21. 1x, first 2022-09-24, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/beacon-chain.md
22. 1x, first 2022-12-03, HackMD/notes - https://hackmd.io/@nWQbi7_nQnWPS0Xt_GbOVQ/HyHiEpD8j
23. 1x, first 2023-05-04, docs/sheets - https://docs.google.com/document/d/1fyBaSMTJMZ5AEoSDQiAeISXmWs3UKkH7ywwJs28Gfeg/edit?usp=sharing
24. 1x, first 2023-05-05, video/call - https://www.youtube.com/watch?v=M-xkP4FzYMQ
25. 1x, first 2023-05-06, paper - https://ieeexplore.ieee.org/document/9813897
26. 1x, first 2023-05-07, HackMD/notes - https://notes.ethereum.org/@Tz0EM_X0TUmpskrCBcYOPA/H13GjHrN3
27. 1x, first 2023-05-10, GitHub file (code) - https://github.com/sigp/discv5/blob/d2b39db63dcafd241f459ea7a780b059481d584b/src/config.rs
28. 1x, first 2023-05-10, GitHub file (code) - https://github.com/sigp/discv5/blob/d2b39db63dcafd241f459ea7a780b059481d584b/src/query_pool/peers/closest.rs
29. 1x, first 2023-05-10, paper - https://pdos.csail.mit.edu/~petar/papers/maymounkov-kademlia-lncs.pdf
30. 1x, first 2023-05-18, GitHub file (code) - https://github.com/sigp/discv5/blob/269b7f0fc73f85484b0c08929a8e7540ab5de20f/src/config.rs
31. 1x, first 2023-05-18, GitHub commit/compare - https://github.com/sigp/discv5/commit/82c11b261fc65f0962f79612393a8ce2a4ccb01d
32. 1x, first 2023-06-28, other - https://docs.passport.gitcoin.co
33. 1x, first 2023-06-28, video/call - https://www.youtube.com/watch?v=PlDOjDu-mpU
34. 1x, first 2024-04-11, tweet - https://twitter.com/Codex_storage/status/1772684951244382688?t=EqKNJh5Xj2CmGiDD9uFQ4A&s=19
35. 1x, first 2024-05-02, HackMD/notes - https://notes.ethereum.org/@ethpandaops/peerdas-devnet-0
36. 1x, first 2024-05-21, HackMD/notes - https://notes.ethereum.org/@fradamt/peer-das-design-interop
37. 1x, first 2024-05-28, HackMD/notes - https://notes.ethereum.org/P1iDee8lTwyAtHpZwd8LMw?view
38. 1x, first 2024-06-04, GitHub issue - https://github.com/ethereum/pm/issues/1059
39. 1x, first 2024-06-11, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3794
40. 1x, first 2024-06-11, GitHub issue - https://github.com/ethereum/pm/issues/1070

### #shorter-slot-times (19 distinct URLs, 19 posts)

1. 1x, first 2025-06-30, HackMD/notes - https://hackmd.io/@tchain/att-arrival-timing
2. 1x, first 2025-07-15, tweet - https://x.com/ChodoKamil/status/1945154735058657357
3. 1x, first 2025-07-17, other - https://ethpandaops.io/data/xatu
4. 1x, first 2025-07-25, discord - https://discord.com/channels/595666850260713488/1390657392991015035/1390691282757619803
5. 1x, first 2025-07-25, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3510
6. 1x, first 2025-07-29, discord - https://discord.com/channels/595666850260713488/1388254528457015317/1398325889615270041
7. 1x, first 2025-07-29, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3510/files
8. 1x, first 2025-08-08, docs/sheets - https://www.notion.so/efdn/Attestation-propagation-networking-perspective-247d9895554180d2991fd8602d5bb472
9. 1x, first 2025-09-04, forum post - https://ethresear.ch/t/an-analysis-of-attestation-timings-in-a-6-s-slot/23016
10. 1x, first 2026-03-02, GitHub PR - https://github.com/ethereum/consensus-specs/pull/4484
11. 1x, first 2026-03-02, HackMD/notes - https://notes.ethereum.org/@miloss/Prototyping_EIP-7782
12. 1x, first 2026-08-08, forum post - https://ethresear.ch/t/decoupling-throughput-from-local-building/22004
13. 1x, first 2026-08-12, tweet - https://x.com/SourcifyEth/status/2086740760008012030
14. 1x, first 2026-09-16, tweet - https://x.com/barnabemonnot/status/2099473589200171353
15. 1x, first 2026-09-16, tweet - https://x.com/barnabemonnot/status/2100140221371187350
16. 1x, first 2026-09-18, other - https://ethlabs.org/writings/quick-slots-ecosystem.html
17. 1x, first 2026-09-19, blog - https://www.potuz.net/posts/quick-blocks
18. 1x, first 2026-09-25, GitHub PR - https://github.com/ethereum/consensus-specs/pull/5592
19. 1x, first 2026-09-29, GitHub PR - https://github.com/OffchainLabs/prysm/pull/17260

### #8198-quick-slots (4 distinct URLs, 4 posts)

1. 1x, first 2026-10-09, GitHub PR - https://github.com/ChainSafe/lodestar/pull/9933
2. 1x, first 2026-10-09, GitHub PR - https://github.com/OffchainLabs/prysm/pull/17260
3. 1x, first 2026-10-09, GitHub file (code) - https://github.com/eserilev/lighthouse/tree/eip8198-slot-duration-schedule
4. 1x, first 2026-10-09, GitHub PR - https://github.com/ethereum/consensus-specs/pull/5718/changes

### #8411-fast-payloads (3 distinct URLs, 3 posts)

1. 1x, first 2026-10-01, discord - https://discord.com/channels/595666850260713488/1554561056255377418/1555173554608406600
2. 1x, first 2026-10-01, dashboard/tool - https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation
3. 1x, first 2026-10-06, GitHub issue - https://github.com/ethereum/pm/issues/2262

### #sync (19 distinct URLs, 21 posts)

1. 3x, first 2020-03-28, HackMD/notes - https://notes.ethereum.org/n2bIgRe5SReOM7BZle4jaQ
2. 1x, first 2020-03-20, forum post - https://ethresear.ch/t/merry-go-round-sync/7158
3. 1x, first 2020-03-20, forum post - https://ethresear.ch/t/merry-go-round-sync/7158/3
4. 1x, first 2020-03-25, spec/doc file - https://github.com/ethereum/devp2p/blob/8679dbd339ad0dcad6929b37be0e7eede7b3d1cd/caps/snap.md
5. 1x, first 2020-04-21, forum post - https://ethresear.ch/t/merry-go-round-sync/7158/4
6. 1x, first 2020-04-21, other - https://webrtc.github.io/samples/src/content/datachannel/filetransfer
7. 1x, first 2020-04-22, HackMD/notes - https://notes.ethereum.org/@afhGjrKfTKmksTOtqhB9RQ/HyW2vY6uL
8. 1x, first 2020-05-15, forum other - https://ethresear.ch/uploads/default/original/2X/6/623b715d0c15a89296778365ab45ccd84f4fc78e.png
9. 1x, first 2020-05-15, GitHub issue - https://github.com/ethereum/trinity/issues/854
10. 1x, first 2020-11-13, GitHub PR - https://github.com/openethereum/openethereum/pull/14
11. 1x, first 2020-11-13, GitHub PR - https://github.com/openethereum/openethereum/pull/38
12. 1x, first 2020-11-13, GitHub PR - https://github.com/openethereum/openethereum/pull/81
13. 1x, first 2020-11-13, dashboard/tool - https://hivetests.ethdevops.io
14. 1x, first 2021-02-20, dashboard/tool - https://etherscan.io/chartsync/chainarchive
15. 1x, first 2021-03-29, GitHub file (code) - https://github.com/ethereum/trinity/blob/b83677e491ece266e5b719c8e017a78e0be8d8fa/trinity/sync/beam/state.py
16. 1x, first 2021-03-29, GitHub PR - https://github.com/ethereumjs/ethereumjs-monorepo/pull/1171
17. 1x, first 2021-04-24, other - https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients
18. 1x, first 2021-04-27, GitHub repository - https://github.com/zsfelfoldi/incentives
19. 1x, first 2021-04-27, video/call - https://www.youtube.com/watch?v=ipoApuPzjm0

### #snap-sync (13 distinct URLs, 19 posts)

1. 4x, first 2022-08-30, spec/doc file - https://github.com/ethereum/devp2p/blob/master/caps/snap.md
2. 3x, first 2022-09-26, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/snap/handler.go
3. 2x, first 2023-09-25, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/c3742a9ae0822e220868a04c62ecb93305e9ed57/eth/protocols/snap/handler.go
4. 1x, first 2022-08-31, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/d10c28030944d1c32febba3f45ae8c175ab34063/trie/proof.go
5. 1x, first 2023-09-19, spec/doc file - https://github.com/ethereum/devp2p/blob/master/caps/snap.md?plain=1
6. 1x, first 2023-09-19, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/master/cmd/devp2p/rlpxcmd.go
7. 1x, first 2023-10-08, dashboard/tool - https://hivetests.ethdevops.io/suite.html?suiteid=1696153349-5fc711e3ab9c02568fcd45fb956bd219.json&suitename=snap
8. 1x, first 2023-11-03, GitHub file (code) - https://github.com/hyperledger/besu/blob/main/ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/EthProtocolConfiguration.java
9. 1x, first 2024-02-16, GitHub PR - https://github.com/NethermindEth/nethermind/pull/6722
10. 1x, first 2024-03-01, tweet - https://twitter.com/NethermindEth/status/1763559297613439203?t=DxPKli0hdZUwd2PkbV6QNQ&s=19
11. 1x, first 2024-03-06, dashboard/tool - https://hivetests.ethdevops.io/suite.html?suiteid=1709755346-51b88b8cf4088be172aae7a9c281c7f4.json&suitename=sync
12. 1x, first 2024-04-04, GitHub other (releases) - https://github.com/hyperledger/besu/releases/tag/24.4.0-RC2
13. 1x, first 2024-04-29, GitHub other (releases) - https://github.com/NethermindEth/nethermind/releases/tag/1.26.0

### #accessible-gossip (4 distinct URLs, 4 posts)

1. 1x, first 2021-02-12, HackMD/notes - https://notes.ethereum.org/YtI7e-R5RSK13cklq8j3Ug?view
2. 1x, first 2021-03-09, GitHub file (code) - https://github.com/ChainSafe/discv5/blob/671a9ac8ec59ba9ad6dcce566036ce4758fe50a7/src/transport/udp.ts
3. 1x, first 2021-03-09, GitHub issue - https://github.com/ChainSafe/discv5/issues/8
4. 1x, first 2021-04-03, spec/doc file - https://tools.ietf.org/html/rfc5128

### #portal-network (150 distinct URLs, 200 posts)

1. 18x, first 2021-04-27, video/call - https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09
2. 10x, first 2021-02-02, video/call - https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09
3. 5x, first 2021-08-09, HackMD/notes - https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g
4. 4x, first 2021-05-04, spec/doc file - https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md
5. 4x, first 2021-07-22, HackMD/notes - https://notes.ethereum.org/h58LZcqqRRuarxx4etOnGQ
6. 3x, first 2021-03-09, HackMD/notes - https://notes.ethereum.org/kva0bUSARI-I2VLx4eb6mw
7. 2x, first 2021-01-05, spec/doc file - https://github.com/ethereum/devp2p/blob/master/caps/snap.md
8. 2x, first 2021-01-26, other - https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients
9. 2x, first 2021-02-25, other - https://www.bittorrent.org/beps/bep_0029.html
10. 2x, first 2021-03-01, GitHub PR - https://github.com/ethereum/stateless-ethereum-specs/pull/54
11. 2x, first 2021-03-03, GitHub other (wiki) - https://github.com/ethereum/stateless-ethereum-specs/wiki/Glossary
12. 2x, first 2021-06-01, spec/doc file - https://github.com/ethereum/stateless-ethereum-specs/blob/master/state-network.md
13. 2x, first 2021-06-09, GitHub PR - https://github.com/carver/trin/pull/33
14. 2x, first 2021-06-22, other - https://our.status.im/nimbus-fluffly
15. 2x, first 2021-07-08, GitHub file (code) - https://github.com/pipermerriam/ddht/blob/0d943f564d6102aabf7d5fd499251b002c7401ee/ddht/tools/exfiltration.py
16. 2x, first 2021-07-14, HackMD/notes - https://notes.ethereum.org/tPzmxQD_S3S3uvtpUSA0-g
17. 2x, first 2021-08-10, HackMD/notes - https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g?view
18. 2x, first 2021-09-07, GitHub file (code) - https://github.com/ethereum/ddht/blob/master/ddht/v5_1/alexandria/network.py
19. 1x, first 2021-01-12, other - https://docs.nethermind.io/nethermind/ethereum-client/metrics/modules/store
20. 1x, first 2021-01-12, GitHub file (code) - https://github.com/ethereum/trinity/blob/65609f8fda7d880c0efe859ea84a7d0935c02edb/trinity/sync/beam/importer.py
21. 1x, first 2021-01-26, other - https://txstateaccess.herokuapp.com
22. 1x, first 2021-01-26, other - https://www.google.com/url?q=https://consensysmesh.zoom.us/my/rdrost&sa=D&source=calendar&ust=1612100268106000&usg=AOvVaw1p0VfrTLQa8uoSFm9PeC6F
23. 1x, first 2021-01-27, video/call - https://consensysmesh.zoom.us/rec/share/k942Ns_Q0dyNZ1rBktYU9kcWfyAvHAcRfSxf6VL61v7ZJwsJ52og7CfIU3eTWsGV.sjH_gMYvOOSPlZVB
24. 1x, first 2021-01-27, GitHub other (gist) - https://gist.github.com/pipermerriam/c93a2975fb91d35b12003a87b5443a9c
25. 1x, first 2021-02-02, forum post - https://ethresear.ch/t/alternative-bounded-state-friendly-address-scheme/8602/8
26. 1x, first 2021-02-02, HackMD/notes - https://notes.ethereum.org/@lithp/HymFXB8gu
27. 1x, first 2021-02-04, GitHub file (code) - https://github.com/lithp/turbo-api-examples/blob/master/cmd/accesses/main.go
28. 1x, first 2021-02-20, other - https://besu.hyperledger.org/en/stable/Reference/API-Methods
29. 1x, first 2021-02-20, GitHub other (gist) - https://gist.github.com/ryanschneider/804786dae0507a42f3b9cf49f640ed23
30. 1x, first 2021-02-22, GitHub file (code) - https://github.com/ethereum/research/blob/master/generic_in_place_tree/tree.py
31. 1x, first 2021-02-24, spec/doc file - https://eips.ethereum.org/EIPS/eip-2930
32. 1x, first 2021-02-24, other - https://mikemol.github.io/graphviz/dot/2018/02/27/graphviz-dot-basics-pt-2.html
33. 1x, first 2021-02-24, HackMD/notes - https://notes.ethereum.org/@lithp/r1NB6M4Gu
34. 1x, first 2021-02-24, HackMD/notes - https://notes.ethereum.org/Fhh0MKOCRgyDdNcw6a9h6w
35. 1x, first 2021-02-25, other - https://www.bittorrent.org/beps/bep_0003.html
36. 1x, first 2021-03-09, spec/doc file - https://github.com/libp2p/specs/tree/master/pubsub/gossipsub
37. 1x, first 2021-03-17, paper - https://www.cc.gatech.edu/projects/disl/GeoGrid/files/reliable-peer-to-peer.pdf
38. 1x, first 2021-03-18, forum post - https://ethresear.ch/t/scalable-gossip-for-state-network/8958
39. 1x, first 2021-03-24, forum post - https://ethresear.ch/t/state-network-dht-development-update-2/9005
40. 1x, first 2021-03-30, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/a465f21deb5df945ff629b87d3b1de229cbceb3f/specs/altair/sync-protocol.md

### #history-expiry (141 distinct URLs, 173 posts)

1. 4x, first 2024-11-25, spec/doc file - https://eips.ethereum.org/EIPS/eip-7639
2. 4x, first 2025-01-13, GitHub PR - https://github.com/ethereum/EIPs/pull/9237
3. 3x, first 2023-12-07, GitHub PR - https://github.com/ethereum/go-ethereum/pull/26621
4. 3x, first 2024-12-05, HackMD/notes - https://notes.ethereum.org/M41Oj3WyRVSC36Rr0c-Tjg
5. 3x, first 2024-12-10, spec/doc file - https://eips.ethereum.org/EIPS/eip-7801
6. 3x, first 2025-02-07, GitHub PR - https://github.com/ethereum/EIPs/pull/9331
7. 3x, first 2025-03-19, GitHub repository - https://github.com/eth-clients/e2store-format-specs
8. 3x, first 2025-03-27, other - https://eth-clients.github.io/history-endpoints
9. 3x, first 2026-04-07, GitHub PR - https://github.com/eth-clients/e2store-format-specs/pull/16
10. 2x, first 2024-02-16, HackMD/notes - https://notes.ethereum.org/@Kolby-ML/HJ-9D5aYp
11. 2x, first 2024-02-22, forum post - https://ethereum-magicians.org/t/eip-4444-bound-historical-data-in-execution-clients/7450/36
12. 2x, first 2024-05-17, spec/doc file - https://github.com/ethereum/portal-network-specs/blob/master/history-network.md
13. 2x, first 2024-05-23, HackMD/notes - https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/BkgzJ3EmR
14. 2x, first 2024-05-23, HackMD/notes - https://notes.ethereum.org/@rudolf/4444-breakout
15. 2x, first 2024-06-12, forum post - https://ethresear.ch/t/torrents-and-eip-4444/19788
16. 2x, first 2024-06-19, GitHub repository - https://github.com/eth-clients/checkpoint-sync-endpoints
17. 2x, first 2024-11-20, HackMD/notes - https://hackmd.io/Dobc38YVQ1qmbbyI6LcFqA
18. 2x, first 2024-12-06, GitHub PR - https://github.com/ethereum/EIPs/pull/9099/files
19. 2x, first 2025-04-07, GitHub issue - https://github.com/ethereum/pm/issues/1427
20. 2x, first 2025-04-17, GitHub PR - https://github.com/ethereum/devp2p/pull/262
21. 2x, first 2026-04-08, dashboard/tool - https://data.ethpandaops.io/erae/mainnet
22. 1x, first 2022-03-21, video/call - https://youtu.be/SfDC_qUZaos
23. 1x, first 2022-05-23, blog - https://blog.ethereum.org/2014/11/25/proof-stake-learned-love-weak-subjectivity
24. 1x, first 2022-05-23, HackMD/notes - https://notes.ethereum.org/@adiasg/weak-subjectvity-eth2
25. 1x, first 2022-05-30, discord - https://discord.com/channels/595666850260713488/953349957400821860/980546961897836564
26. 1x, first 2022-06-22, GitHub repository - https://github.com/henridf/eip44s-proto
27. 1x, first 2022-06-22, GitHub issue - https://github.com/henridf/eip44s-proto/issues/1
28. 1x, first 2022-08-12, tweet - https://twitter.com/ReginaHarsanyi/status/1558090443996397570?s=20&t=atA_TD8EIfO0E1pr5qSCsg
29. 1x, first 2023-04-06, dashboard/tool - http://glados.ethportal.net/content
30. 1x, first 2023-05-25, spec/doc file - https://github.com/ethereum/glados/blob/master/DATABASES.md
31. 1x, first 2023-11-20, GitHub issue - https://github.com/ethereum/pm/issues/883
32. 1x, first 2024-01-08, spec/doc file - https://github.com/google/snappy/blob/main/framing_format.txt
33. 1x, first 2024-01-08, spec/doc file - https://github.com/status-im/nimbus-eth2/blob/613f4a9a50c9c4bd8568844eaffb3ac15d067e56/docs/e2store.md
34. 1x, first 2024-01-24, discord - https://discord.com/channels/595666850260713488/739145593762611250/1193308803396026528
35. 1x, first 2024-01-24, GitHub issue - https://github.com/ledgerwatch/erigon/issues/8159
36. 1x, first 2024-01-24, GitHub issue - https://github.com/paradigmxyz/reth/issues/853
37. 1x, first 2024-01-25, dashboard/tool - https://etherscan.io/block/2284956
38. 1x, first 2024-01-25, GitHub PR - https://github.com/INFURA/go-ethlibs/pull/63
39. 1x, first 2024-01-25, other - https://replit.com/@ryanleeschneider/TrieTest
40. 1x, first 2024-01-31, docs/sheets - https://drive.google.com/drive/folders/1D-GXfX0lRFURzLBwMWfDt5xizbxQJSyy?usp=sharing

### #light-clients (276 distinct URLs, 377 posts)

1. 13x, first 2021-10-13, spec/doc file - https://ethereum.github.io/beacon-APIs
2. 7x, first 2022-01-29, GitHub PR - https://github.com/ethereum/consensus-specs/pull/2802
3. 7x, first 2022-11-09, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md
4. 5x, first 2022-10-14, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md
5. 5x, first 2022-11-09, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md
6. 5x, first 2022-11-22, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3078
7. 4x, first 2020-11-16, GitHub PR - https://github.com/ethereum/eth2.0-specs/pull/2130
8. 4x, first 2022-04-24, GitHub PR - https://github.com/ethereum/beacon-APIs/pull/181
9. 4x, first 2022-12-11, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3151
10. 4x, first 2023-03-16, spec/doc file - https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev
11. 4x, first 2023-07-25, other - https://eth-light.xyz
12. 3x, first 2021-10-13, HackMD/notes - https://hackmd.io/hsCz1G3BTyiwwJtjT4pe2Q?view
13. 3x, first 2021-10-20, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md
14. 3x, first 2022-04-05, spec/doc file - https://github.com/ethereum/annotated-spec/blob/master/altair/sync-protocol.md
15. 3x, first 2022-05-09, GitHub PR - https://github.com/ethereum/consensus-specs/pull/2805
16. 3x, first 2022-10-17, other - https://lightclients.xyz
17. 3x, first 2022-10-27, other - https://nimbus.guide/el-light-client.html
18. 3x, first 2022-10-28, GitHub repository - https://github.com/lightclients/kevlar
19. 3x, first 2022-10-31, GitHub commit/compare - https://github.com/etan-status/consensus-specs/commit/lc-eph
20. 3x, first 2022-11-11, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/light-client.md
21. 3x, first 2023-02-07, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/p2p-interface.md
22. 3x, first 2023-04-12, GitHub issue - https://github.com/ethereum/consensus-specs/issues/3321
23. 2x, first 2020-12-17, spec/doc file - https://github.com/ethereum/eth2.0-specs/blob/94ca95f7f0e4f488ca2edf2025a0377319c4e395/specs/phase1/validator.md
24. 2x, first 2021-10-23, GitHub file (code) - https://github.com/ChainSafe/lodestar/tree/master/packages/light-client
25. 2x, first 2021-10-23, spec/doc file - https://github.com/ethereum-cdap/cohort-one/blob/master/notes/Light-Clients-R&D.md
26. 2x, first 2021-10-29, video/call - https://us02web.zoom.us/j/85600576409?pwd=RTlTdi8yWmxXYjJwOEo1bEFZZDhCQT09
27. 2x, first 2021-11-08, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/sync-protocol.md
28. 2x, first 2021-11-17, GitHub file (code) - https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/api.go
29. 2x, first 2022-09-22, GitHub PR - https://github.com/ethereum/beacon-APIs/pull/247
30. 2x, first 2022-10-22, GitHub file (code) - https://github.com/ethereum/beacon-APIs/tree/master/apis/beacon/light_client
31. 2x, first 2022-10-31, other - https://ethereum.org/en/developers/docs/nodes-and-clients
32. 2x, first 2022-10-31, GitHub commit/compare - https://github.com/etan-status/consensus-specs/commit/lc-slashing
33. 2x, first 2022-10-31, GitHub PR - https://github.com/ethereum/execution-apis/pull/318
34. 2x, first 2022-11-07, GitHub repository - https://github.com/a16z/helios
35. 2x, first 2022-11-11, GitHub file (code) - https://github.com/status-im/nimbus-eth2/blob/stable/beacon_chain/consensus_object_pools/blockchain_dag_light_client.nim
36. 2x, first 2022-11-23, forum post - https://ethereum-magicians.org/t/eip-4895-beacon-chain-withdrawals-as-system-level-operations/8568/28?u=etan-status
37. 2x, first 2023-01-13, spec/doc file - https://github.com/ethereum/beacon-APIs/blob/master/apis/eventstream/index.yaml
38. 2x, first 2023-02-23, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md
39. 2x, first 2023-10-20, GitHub repository - https://github.com/Consensys/discovery
40. 2x, first 2023-11-15, other - https://app.streameth.org/devconnect/light_client_summit

### #peerdas-testing (437 distinct URLs, 574 posts)

1. 7x, first 2024-10-15, GitHub PR - https://github.com/ethereum/beacon-metrics/pull/14
2. 6x, first 2024-06-28, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md
3. 6x, first 2024-08-07, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/configs/mainnet.yaml
4. 6x, first 2025-03-11, docs/sheets - https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?tab=t.0
5. 5x, first 2024-06-18, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3772
6. 5x, first 2025-03-11, GitHub PR - https://github.com/ethereum/execution-apis/pull/630/files
7. 5x, first 2025-03-13, HackMD/notes - https://notes.ethereum.org/@ethpandaops/peerdas-devnet-6
8. 5x, first 2025-03-21, GitHub PR - https://github.com/ethereum/consensus-specs/pull/4183
9. 5x, first 2025-05-01, HackMD/notes - https://notes.ethereum.org/@ethpandaops/peerdas-devnet-7
10. 4x, first 2024-08-12, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3832
11. 4x, first 2024-08-12, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3870
12. 4x, first 2024-08-12, HackMD/notes - https://notes.ethereum.org/@ethpandaops/peerdas-devnet-2
13. 4x, first 2025-01-06, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md
14. 4x, first 2025-03-11, GitHub file (code) - https://github.com/MariusVanDerWijden/go-ethereum/tree/engine-getblobs-v2
15. 4x, first 2025-03-24, GitHub PR - https://github.com/ethereum/execution-apis/pull/630
16. 4x, first 2025-04-17, GitHub PR - https://github.com/ethereum/consensus-specs/pull/4277
17. 3x, first 2024-06-18, GitHub file (code) - https://github.com/Nashatyrev/teku/tree/das
18. 3x, first 2024-07-31, spec/doc file - https://ethereum.github.io/beacon-APIs
19. 3x, first 2024-08-22, GitHub file (code) - https://github.com/prysmaticlabs/prysm/tree/peerDAS
20. 3x, first 2024-09-10, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/das-core.md
21. 3x, first 2024-09-10, spec/doc file - https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/fork-choice.md
22. 3x, first 2025-01-21, docs/sheets - https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing
23. 3x, first 2025-01-28, HackMD/notes - https://notes.ethereum.org/@ethpandaops/peerdas-devnet-4
24. 3x, first 2025-03-13, GitHub file (code) - https://github.com/jimmygchen/go-ethereum/blob/engine-getblobs-v2/eth/catalyst/api.go
25. 3x, first 2025-03-27, GitHub issue - https://github.com/ethereum/pm/issues/1415
26. 3x, first 2025-04-14, GitHub issue - https://github.com/ethereum/pm/issues/1441
27. 3x, first 2025-04-21, GitHub issue - https://github.com/ethereum/pm/issues/1491
28. 3x, first 2025-04-23, dashboard/tool - http://138.199.172.61:8082
29. 2x, first 2024-07-09, other - https://bootnode-1.peerdas-devnet-1.ethpandaops.io/meta/api/v1/inventory.json
30. 2x, first 2024-08-12, GitHub issue - https://github.com/ethereum/consensus-specs/issues/3876
31. 2x, first 2024-08-16, GitHub other - https://github.com/ethereum/consensus-specs/blame/dev/specs/_features/eip7594/fork-choice.md
32. 2x, first 2024-08-23, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3897
33. 2x, first 2024-09-10, forum post - https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046
34. 2x, first 2024-09-12, HackMD/notes - https://hackmd.io/@jimmygchen/r1m3moJ60
35. 2x, first 2024-09-18, spec/doc file - https://github.com/KatyaRyazantseva/beacon-metrics/blob/master/metrics.md
36. 2x, first 2024-09-19, GitHub file (code) - https://github.com/hangleang/grandine/tree/fix/negotiation-timeout
37. 2x, first 2024-09-20, GitHub PR - https://github.com/ethereum/beacon-metrics/pull/13
38. 2x, first 2024-09-24, other - https://config.peerdas-devnet-2.ethpandaops.io/api/v1/nodes/inventory
39. 2x, first 2024-09-24, GitHub PR - https://github.com/ethereum/consensus-specs/pull/3767
40. 2x, first 2024-10-01, GitHub file (code) - https://github.com/prysmaticlabs/prysm/blob/96f4b7d8cb178a1457311fe24b7d38f5782cbb72/consensus-types/blocks/kzg.go

### Other channels, URL matched a keyword (84 distinct URLs, 132 posts)

1. 15x, first 2020-07-09, spec/doc file, #allcoredevs, #execution-dev, #future-eoa - https://github.com/ethereum/devp2p/blob/master/caps/eth.md
2. 7x, first 2020-10-16, GitHub repository, #allcoredevs, #protocol-fellowship, #witnesses - https://github.com/ethereum/devp2p
3. 6x, first 2020-12-15, spec/doc file, #pectra-public, #allcoredevs, #chain-history - https://github.com/ethereum/devp2p/blob/master/caps/snap.md
4. 5x, first 2020-11-13, spec/doc file, #education-materials, #allcoredevs, #breakout-room - https://github.com/ethereum/devp2p/blob/master/rlpx.md
5. 4x, first 2020-07-08, spec/doc file, #allcoredevs, #execution-dev, #future-eoa - https://github.com/ethereum/devp2p/blob/master/caps/les.md
6. 4x, first 2025-06-16, spec/doc file, #gas-limit-testing, #portal-dev - https://github.com/ethereum/devp2p/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/eth.md
7. 3x, first 2021-04-07, spec/doc file, #witnesses, #gas-limit-testing - https://github.com/ethereum/devp2p/blob/master/caps/wit.md
8. 3x, first 2023-04-15, spec/doc file, #allcoredevs, #consensus-dev - https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md
9. 3x, first 2026-01-13, GitHub PR, #block-access-lists - https://github.com/ethereum/devp2p/pull/264
10. 2x, first 2020-07-10, GitHub PR, #allcoredevs, #client-development - https://github.com/ethereum/devp2p/pull/145
11. 2x, first 2020-07-29, GitHub PR, #chain-history - https://github.com/ethereum/devp2p/pull/157
12. 2x, first 2020-10-16, GitHub PR, #witnesses - https://github.com/ethereum/devp2p/pull/167
13. 2x, first 2021-04-10, GitHub PR, #typed-transactions - https://github.com/ethereum/devp2p/pull/177
14. 2x, first 2023-03-16, spec/doc file, #consensus-dev, #cryptography - https://github.com/ethereum/devp2p/blob/master/discv5/discv5-wire-test-vectors.md
15. 2x, first 2026-08-03, dashboard/tool, #epbs - https://data.ethpandaops.io/xatu/mainnet/databases/default/libp2p_gossipsub_beacon_attestation/2026/8/1/20.parquet
16. 2x, first 2026-08-31, spec/doc file, #interop-🌃 - https://github.com/ethereum/devp2p/blob/2c19a28b25c29487773ad6b07243e290fa8d65ec/caps/eth.md?plain=1
17. 1x, first 2019-10-23, other, #consensus-dev - https://community.whiteblock.io/t/gossipsub-tests/17
18. 1x, first 2019-10-23, GitHub repository, #consensus-dev - https://github.com/whiteblock/gossipsub-testing
19. 1x, first 2020-01-24, spec/doc file, #consensus-dev - https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md
20. 1x, first 2020-01-24, spec/doc file, #consensus-dev - https://github.com/ethereum/devp2p/blob/master/discv5/discv5-wire.md
21. 1x, first 2020-01-24, GitHub file (code), #consensus-dev - https://github.com/ethereum/trinity/tree/7224a5a8da41e77d36c03f7e5f5e6a7b6771fa5f/p2p/discv5
22. 1x, first 2020-05-18, spec/doc file, #witti - https://github.com/libp2p/specs/tree/master/identify
23. 1x, first 2020-06-08, other, #apis - https://docs.libp2p.io/concepts/peer-id
24. 1x, first 2020-06-08, GitHub file (code), #apis - https://github.com/libp2p/jvm-libp2p/blob/626765e312fdacdbb2bbc49eb269c126b18d14db/src/main/kotlin/io/libp2p/core/PeerId.kt
25. 1x, first 2020-06-08, spec/doc file, #apis - https://github.com/libp2p/specs/blob/master/peer-ids/peer-ids.md
26. 1x, first 2020-06-28, GitHub issue, #altona - https://github.com/libp2p/rust-libp2p/issues/1631
27. 1x, first 2020-07-08, GitHub file (code), #altona - https://github.com/sigp/discv5/blob/a653fc1a3bade8ed96bff152e73ee5beb64daf86/src/discv5.rs
28. 1x, first 2020-07-22, GitHub issue, #chain-history - https://github.com/ethereum/devp2p/issues?q=is%3Aissue+is%3Aopen+discv5
29. 1x, first 2021-02-10, spec/doc file, #witnesses - https://github.com/ethereum/devp2p/blob/328fe83deee15b35b14ab4b005575370eff578f3/caps/wit.md
30. 1x, first 2021-04-10, GitHub issue, #typed-transactions - https://github.com/ethereum/devp2p/issues/139
31. 1x, first 2021-05-19, spec/doc file, #infrastructure - https://github.com/ethereum/devp2p/blob/master/README.md
32. 1x, first 2021-07-01, GitHub repository, #protocol-fellowship - https://github.com/libp2p/cpp-libp2p
33. 1x, first 2021-07-07, spec/doc file, #education-materials - https://github.com/ethereum/devp2p/blob/master/discv5/discv5-rationale.md
34. 1x, first 2021-09-16, docs/sheets, #protocol-fellowship - https://rebel-bronze-539.notion.site/The-Devp2p-Guidebook-WIP-17f5805c9efc46edadc39f2b5a316d7a
35. 1x, first 2021-12-03, spec/doc file, #allcoredevs - https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md
36. 1x, first 2021-12-03, spec/doc file, #allcoredevs - https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.0.md
37. 1x, first 2022-05-02, spec/doc file, #cl-testing - https://github.com/ethereum/EIPs/blob/d896145678bd65d3eafd8749690c1b5228875c39/EIPS/eip-3675.md
38. 1x, first 2022-07-07, GitHub file (code), #execution-dev - https://github.com/ethereum/go-ethereum/blob/01e5e9c2c3fa1cf7a9747148dca22d59ff9839b6/cmd/devp2p/nodesetcmd.go
39. 1x, first 2022-09-12, spec/doc file, #pectra-public - https://eips.ethereum.org/EIPS/eip-3675
40. 1x, first 2022-09-18, other, #sharded-data - https://docs.rs/libp2p/latest/libp2p/core/upgrade/enum.NegotiationError.html

## Part C - repositories

178 repositories. Description, language and last push date come from the GitHub API on 2026-11-18. `Discord Nx` is the number of posts in the Part B scope that link to the repository (any path inside it). Archived repositories are marked.

### C.1 Specifications and spec test suites (15)

- [ethereum/consensus-specs](https://github.com/ethereum/consensus-specs) - Ethereum Consensus Specifications (Python; last push 2026-11-17; Discord 262x)
- [ethereum/execution-apis](https://github.com/ethereum/execution-apis) - Collection of APIs provided by Ethereum execution layer clients  (Io; last push 2026-11-17; Discord 22x)
- [ethereum/devp2p](https://github.com/ethereum/devp2p) - Ethereum peer-to-peer networking specifications (JavaScript; last push 2026-10-30; Discord 106x)
- [ethereum/EIPs](https://github.com/ethereum/EIPs) - The Ethereum Improvement Proposal repository (Python; last push 2026-11-17; Discord 39x)
- [ethereum/beacon-APIs](https://github.com/ethereum/beacon-APIs) - Collection of RESTful APIs provided by Ethereum Beacon nodes (HTML; last push 2026-10-28; Discord 26x)
- [libp2p/specs](https://github.com/libp2p/specs) - Technical specifications for the libp2p networking stack (n/a; last push 2026-10-09; Discord 22x)
- [ethereum/builder-specs](https://github.com/ethereum/builder-specs) - Specification for the external block builders. (HTML; last push 2026-10-20; Discord 4x)
- [ethereum/execution-specs](https://github.com/ethereum/execution-specs) - Specification for the Execution Layer. Tracking network upgrades. (Python; last push 2026-11-18; Discord 6x)
- [ethereum/portal-network-specs](https://github.com/ethereum/portal-network-specs) - Official repository for specifications for the Portal Network (JavaScript; last push 2026-10-23; Discord 8x)
- [ethereum/consensus-spec-tests](https://github.com/ethereum/consensus-spec-tests) - Common tests for the Ethereum proof-of-stake consensus layer (n/a; last push 2025-10-21; Discord 2x) [archived]
- [eth-clients/e2store-format-specs](https://github.com/eth-clients/e2store-format-specs) - A collection of formats built on top of e2store (n/a; last push 2026-11-05; Discord 10x)
- [ethereum/annotated-spec](https://github.com/ethereum/annotated-spec) - Vitalik's annotated eth2 spec. Not intended to be "the" annotated spec; other documents like Ben Edgington's https://benjaminion.xyz/eth2-annotated-spec/ also exist. This one is intended to focus more on design rationale. (n/a; last push 2024-07-03; Discord 5x)
- [ethereum/beacon-metrics](https://github.com/ethereum/beacon-metrics) - Informative spec for beacon node metrics (n/a; last push 2026-06-26; Discord 10x)
- [ethereum/requests-for-proposals](https://github.com/ethereum/requests-for-proposals) - no description (n/a; last push 2025-02-21; Discord 2x)
- [ethereum/RIPs](https://github.com/ethereum/RIPs) - The Ethereum Rollup Improvement Proposal repository  (Solidity; last push 2025-08-09; Discord 0x)

### C.2 Lean Ethereum, post-quantum cryptography and ethp2p (25)

- [leanEthereum/leanSpec](https://github.com/leanEthereum/leanSpec) - Lean Ethereum protocol specifications and test vector generation framework. (Python; last push 2026-09-02; Discord 58x)
- [leanEthereum/leanSig](https://github.com/leanEthereum/leanSig) - Rust implementation of the current leanSig proposal. (Rust; last push 2026-04-29; Discord 1x)
- [leanEthereum/leanVM](https://github.com/leanEthereum/leanVM) - Minimal zkVM for Ethereum. (Lean; last push 2026-11-18; Discord 2x)
- [leanEthereum/leanMetrics](https://github.com/leanEthereum/leanMetrics) - no description (n/a; last push 2026-08-06; Discord 7x)
- [leanEthereum/pm](https://github.com/leanEthereum/pm) - Project Management: Meeting notes and agenda items (n/a; last push 2026-04-16; Discord 10x)
- [blockblaz/lean-quickstart](https://github.com/blockblaz/lean-quickstart) - a utility to quickly spin up a localnet of lean (multi-client) nodes (Shell; last push 2026-07-21; Discord 6x)
- [ethp2p/ethp2p](https://github.com/ethp2p/ethp2p) - ethp2p is a next-generation p2p networking stack purpose-built for Ethereum (Go; last push 2026-10-21; Discord 0x)
- [blockblaz/zig-ethp2p](https://github.com/blockblaz/zig-ethp2p) - Zig implementation of ethp2p, the next-generation p2p networking stack purpose-built for Ethereum (Zig; last push 2026-07-14; Discord 0x)
- [lambdaclass/ethp2p-rs](https://github.com/lambdaclass/ethp2p-rs) - Implementation of ethp2p in Rust (Rust; last push 2026-07-24; Discord 0x)
- [ethp2p/dasmon](https://github.com/ethp2p/dasmon) - Live custody monitoring engine for PeerDAS [beta] (Go; last push 2025-12-04; Discord 0x)
- [b-wagn/hash-sig](https://github.com/b-wagn/hash-sig) - Prototype Rust implementation of hash-based signatures. See https://eprint.iacr.org/2025/055.pdf (Rust; last push 2025-12-18; Discord 7x)
- [b-wagn/hashsig-parameters](https://github.com/b-wagn/hashsig-parameters) - Scripts to estimate and set parameters for hash-based signatures. (Python; last push 2025-06-05; Discord 2x)
- [b-wagn/hypercube-hashsig-parameters](https://github.com/b-wagn/hypercube-hashsig-parameters) - Scripts to estimate parameters for XMSS-like signatures using novel encodings inspired by https://eprint.iacr.org/2025/889.pdf (Python; last push 2025-07-23; Discord 2x)
- [ReamLabs/pq-devnet-package](https://github.com/ReamLabs/pq-devnet-package) - Running a local PQ devnet for lean Ethereum development. (Starlark; last push 2025-11-12; Discord 0x)
- [ReamLabs/ream-field-notes](https://github.com/ReamLabs/ream-field-notes) - Two years of measurements and mistakes from building a post-quantum Ethereum consensus client. (TypeScript; last push 2026-09-30; Discord 0x)
- [ReamLabs/lean-spec-tests](https://github.com/ReamLabs/lean-spec-tests) - Common tests for the Lean Consensus Client (n/a; last push 2026-06-06; Discord 0x)
- [paschal533/pq-discovery-artifacts](https://github.com/paschal533/pq-discovery-artifacts) - Measurement data, analysis code and harnesses for a study of post-quantum identity on discv5 peer discovery, Ethereum, Waku and Codex (Python; last push 2026-09-16; Discord 0x)
- [kamilsa/lean-shadow-fuzzer](https://github.com/kamilsa/lean-shadow-fuzzer) - Lean ethereum clients fuzzing under shadow framework (Python; last push 2026-09-14; Discord 0x)
- [blockblaz/leanpoint](https://github.com/blockblaz/leanpoint) - Lean Ethereum's equivalent checkpointz tool (wip) (Zig; last push 2026-05-13; Discord 0x)
- [leanEthereum/axiom](https://github.com/leanEthereum/axiom) - A Rust consensus client for Lean Ethereum research (Rust; last push 2026-10-28; Discord 0x)
- [syjn99/leanView](https://github.com/syjn99/leanView) - PQ Devnet Visualizer for Lean Ethereum. (Go; last push 2025-09-10; Discord 1x)
- [g11tech/leanSpec](https://github.com/g11tech/leanSpec) - no description (n/a; last push 2025-10-25; Discord 2x)
- [NyxFoundation/formal-leanSpec](https://github.com/NyxFoundation/formal-leanSpec) - no description (Lean; last push 2026-07-30; Discord 0x)
- [crate-crypto/rust-eth-kzg](https://github.com/crate-crypto/rust-eth-kzg) - no description (Rust; last push 2025-10-27; Discord 1x)
- [ethereum/c-kzg-4844](https://github.com/ethereum/c-kzg-4844) - A minimal implementation of the Polynomial Commitments API for EIP-4844 and EIP-7594, written in C. (C; last push 2026-11-01; Discord 3x)

### C.3 Execution-layer clients (9)

- [ethereum/go-ethereum](https://github.com/ethereum/go-ethereum) - Go implementation of the Ethereum protocol (Go; last push 2026-11-17; Discord 36x)
- [paradigmxyz/reth](https://github.com/paradigmxyz/reth) - Modular, contributor-friendly and blazing-fast implementation of the Ethereum protocol, in Rust (Rust; last push 2026-11-18; Discord 2x)
- [NethermindEth/nethermind](https://github.com/NethermindEth/nethermind) - A robust, high-performance execution client for Ethereum node operators. (C#; last push 2026-11-18; Discord 9x)
- [besu-eth/besu](https://github.com/besu-eth/besu) - An enterprise-grade Java-based, Apache 2.0 licensed Ethereum client https://github.com/besu-eth/besu/wiki (Java; last push 2026-11-18; Discord 3x)
- [erigontech/erigon](https://github.com/erigontech/erigon) - Ethereum implementation on the efficiency frontier  (Go; last push 2026-11-18; Discord 3x)
- [status-im/nimbus-eth1](https://github.com/status-im/nimbus-eth1) - Nimbus: an Ethereum Execution Client for Resource-Restricted Devices (Nim; last push 2026-11-18; Discord 6x)
- [ethereumjs/ethereumjs-monorepo](https://github.com/ethereumjs/ethereumjs-monorepo) - Ethereum L1 Protocol Stack and EVM in TypeScript (TypeScript; last push 2026-11-12; Discord 5x)
- [ethereum/trin](https://github.com/ethereum/trin) - An Ethereum portal client: a json-rpc server with nearly instant sync, and low CPU & storage usage (Rust; last push 2025-09-23; Discord 8x)
- [alt-research/eth2030](https://github.com/alt-research/eth2030) - Ethereum execution client targeting the 2030 roadmap. 50 packages, 18K+ tests, 58 EIPs, 100% EF conformance. (Go; last push 2026-11-18; Discord 0x)

### C.4 Consensus-layer clients (8)

- [sigp/lighthouse](https://github.com/sigp/lighthouse) - Ethereum consensus client in Rust (Rust; last push 2026-11-18; Discord 22x)
- [OffchainLabs/prysm](https://github.com/OffchainLabs/prysm) - Go implementation of Ethereum proof of stake (Go; last push 2026-11-18; Discord 19x)
- [Consensys-Incorporated/teku](https://github.com/Consensys-Incorporated/teku) - 🚀 Open-source Ethereum consensus client written in Java (Java; last push 2026-11-18; Discord 0x)
- [status-im/nimbus-eth2](https://github.com/status-im/nimbus-eth2) - Nim implementation of the Ethereum Beacon Chain (Nim; last push 2026-11-18; Discord 14x)
- [ChainSafe/lodestar](https://github.com/ChainSafe/lodestar) - 🌟 Ethereum Consensus client for the Zig and TypeScript ecosystem (TypeScript; last push 2026-11-18; Discord 10x)
- [grandinetech/grandine](https://github.com/grandinetech/grandine) - High performance Ethereum consensus client (Rust; last push 2026-11-18; Discord 3x)
- [sigp/anchor](https://github.com/sigp/anchor) - Rust implementation of the SSV protocol (Rust; last push 2026-10-27; Discord 0x)
- [ethpandaops/checkpointz](https://github.com/ethpandaops/checkpointz) - An Ethereum beacon chain checkpoint sync provider (Go; last push 2026-11-18; Discord 2x)

### C.5 Lean consensus clients (pq-devnets) (11)

- [ReamLabs/ream](https://github.com/ReamLabs/ream) - ream: an Ethereum Lean client written in Rust (Rust; last push 2026-10-26; Discord 3x)
- [blockblaz/zeam](https://github.com/blockblaz/zeam) - Ethereum Lean client in Zig (wip) (Zig; last push 2026-07-23; Discord 3x)
- [lambdaclass/ethlambda](https://github.com/lambdaclass/ethlambda) - A minimalist and fast Ethereum Consensus client by LambdaClass, with support for both Beacon Chain and Lean Chain (Rust; last push 2026-11-18; Discord 0x)
- [geanlabs/gean](https://github.com/geanlabs/gean) - Lean consensus client for Ethereum node operators (Go; last push 2026-11-13; Discord 0x)
- [devlongs/gean](https://github.com/devlongs/gean) - Gean is an Ethereum lean consensus client written in Go (wip) (Go; last push 2026-01-13; Discord 0x)
- [qdrvm/qlean-mini](https://github.com/qdrvm/qlean-mini) - Lean Ethereum PQ devnet client implementation in C++ (C++; last push 2026-07-20; Discord 2x)
- [nleanEth/nlean](https://github.com/nleanEth/nlean) - Lean Ethereum consensus client written in .NET (C#; last push 2026-05-18; Discord 0x)
- [bitminetech/lantern-lean](https://github.com/bitminetech/lantern-lean) - C implementation of Lean consensus for post-quantum Ethereum. (C; last push 2026-10-08; Discord 0x) [archived]
- [bitminetech/c-lean-libp2p](https://github.com/bitminetech/c-lean-libp2p) - C implementation of minimal Libp2p for post-quantum Ethereum. (C; last push 2026-09-05; Discord 0x) [archived]
- [malik672/Peam](https://github.com/malik672/Peam) - Minimal, fast Lean Consensus client (Rust; last push 2026-05-29; Discord 0x)
- [smart-byte/leani](https://github.com/smart-byte/leani) - Lean Ethereum indexing node with minimal storage and hardware requirements. No archive node, no API key. (Rust; last push 2026-11-18; Discord 0x)

### C.6 Networking libraries: libp2p, gossipsub, QUIC (23)

- [libp2p/go-libp2p](https://github.com/libp2p/go-libp2p) - libp2p implementation in Go (Go; last push 2026-11-14; Discord 2x)
- [libp2p/rust-libp2p](https://github.com/libp2p/rust-libp2p) - The Rust Implementation of the libp2p networking stack.  (Rust; last push 2026-11-16; Discord 4x)
- [iftech/nim-libp2p](https://github.com/iftech/nim-libp2p) - libp2p implementation in Nim (Nim; last push 2026-11-18; Discord 0x)
- [libp2p/js-libp2p](https://github.com/libp2p/js-libp2p) - A JavaScript Implementation of libp2p networking stack. (TypeScript; last push 2026-11-16; Discord 0x)
- [NethermindEth/dotnet-libp2p](https://github.com/NethermindEth/dotnet-libp2p) - A libp2p implementation for .NET in C#. (C#; last push 2026-11-18; Discord 0x)
- [libp2p/jvm-libp2p](https://github.com/libp2p/jvm-libp2p) - a libp2p implementation for the JVM, written in Kotlin 🔥 (Kotlin; last push 2026-10-23; Discord 3x)
- [libp2p/cpp-libp2p](https://github.com/libp2p/cpp-libp2p) - C++17 implementation of libp2p (C++; last push 2026-07-21; Discord 2x)
- [libp2p/py-libp2p](https://github.com/libp2p/py-libp2p) - The Python implementation of the libp2p networking stack 🐍 [under development] (Python; last push 2026-11-16; Discord 0x)
- [libp2p/go-libp2p-pubsub](https://github.com/libp2p/go-libp2p-pubsub) - The PubSub implementation for go-libp2p (Go; last push 2026-11-18; Discord 8x)
- [libp2p/go-libp2p-kad-dht](https://github.com/libp2p/go-libp2p-kad-dht) - A Kademlia DHT implementation on go-libp2p (Go; last push 2026-11-14; Discord 0x)
- [libp2p/gossipsub-hardening](https://github.com/libp2p/gossipsub-hardening) - testground plans for evaluating gossipsub under attack scenarios (Python; last push 2025-05-01; Discord 1x)
- [libp2p/rust-yamux](https://github.com/libp2p/rust-yamux) - Multiplexer over reliable, ordered connections. (Rust; last push 2026-11-17; Discord 0x)
- [libp2p/go-yamux](https://github.com/libp2p/go-yamux) - no description (Go; last push 2026-03-19; Discord 0x)
- [libp2p/go-msgio](https://github.com/libp2p/go-msgio) - simple package to r/w length-delimited slices. (Go; last push 2025-08-21; Discord 0x)
- [libp2p/libp2p](https://github.com/libp2p/libp2p) - A modular and extensible networking stack which solves many challenges of peer-to-peer applications. (n/a; last push 2026-05-14; Discord 0x)
- [ChainSafe/js-libp2p-gossipsub](https://github.com/ChainSafe/js-libp2p-gossipsub) - TypeScript implementation of Gossipsub (TypeScript; last push 2026-07-22; Discord 0x) [archived]
- [zen-eth/eth-p2p-z](https://github.com/zen-eth/eth-p2p-z) - Ethereum p2p implementation in Zig (Zig; last push 2026-07-27; Discord 0x)
- [quic-go/quic-go](https://github.com/quic-go/quic-go) - A production-ready QUIC implementation in pure Go (Go; last push 2026-11-16; Discord 0x)
- [quinn-rs/quinn](https://github.com/quinn-rs/quinn) - Async-friendly QUIC implementation in Rust (Rust; last push 2026-11-16; Discord 0x)
- [cloudflare/quiche](https://github.com/cloudflare/quiche) - 🥧 Savoury implementation of the QUIC transport protocol and HTTP/3 (Rust; last push 2026-11-18; Discord 0x)
- [aws/s2n-quic](https://github.com/aws/s2n-quic) - An implementation of the IETF QUIC protocol (Rust; last push 2026-11-18; Discord 0x)
- [microsoft/msquic](https://github.com/microsoft/msquic) - Cross-platform, C implementation of the IETF QUIC protocol, exposed to C, C++, C# and Rust. (C; last push 2026-11-18; Discord 0x)
- [google/snappy](https://github.com/google/snappy) - A fast compressor/decompressor (C++; last push 2026-10-23; Discord 2x)

### C.7 Discovery (discv5, ENR, DHT) implementations and tools (16)

- [sigp/discv5](https://github.com/sigp/discv5) - Rust implementation of Discovery v5 (Rust; last push 2026-09-23; Discord 10x)
- [ChainSafe/discv5](https://github.com/ChainSafe/discv5) - A Typescript implementation of the Discv5 protocol (TypeScript; last push 2026-08-11; Discord 2x)
- [Pier-Two/Lantern.Discv5](https://github.com/Pier-Two/Lantern.Discv5) - A .NET implementation of the Discv5 protocol. (C#; last push 2026-01-13; Discord 1x)
- [zigstack/zig-discv5](https://github.com/zigstack/zig-discv5) - Pure Zig Ethereum Node Discovery v5 (discv5) (Zig; last push 2026-05-10; Discord 0x)
- [AgeManning/discv5-cli](https://github.com/AgeManning/discv5-cli) - Simple discv5 server (Rust; last push 2026-04-03; Discord 0x)
- [ackintosh/discv5-testground](https://github.com/ackintosh/discv5-testground) - Testground plans for discv5. (Rust; last push 2024-03-11; Discord 0x)
- [MysticRyuujin/enrscout](https://github.com/MysticRyuujin/enrscout) - An open Ethereum network explorer and crawler for the devp2p discovery network (discv5 + discv4, IPv4 + IPv6). (Go; last push 2026-11-18; Discord 0x)
- [ethereum/ddht](https://github.com/ethereum/ddht) - Python implementation of Discovery V5 Protocol (Python; last push 2022-03-01; Discord 8x)
- [carver/trin](https://github.com/carver/trin) - An Ethereum portal client: a json-rpc server with nearly instant sync, and low CPU & storage usage (n/a; last push 2025-05-28; Discord 7x)
- [status-im/nim-eth](https://github.com/status-im/nim-eth) - Common utilities for Ethereum (Nim; last push 2026-11-14; Discord 3x)
- [Consensys-Incorporated/discovery](https://github.com/Consensys-Incorporated/discovery) - Java implementation of Discovery v5 (Java; last push 2026-10-21; Discord 0x)
- [ethereum/glados](https://github.com/ethereum/glados) - Portal network monitoring application. (Rust; last push 2025-10-16; Discord 1x)
- [ethereumjs/ultralight](https://github.com/ethereumjs/ultralight) - Ethereum Portal Network TypeScript implementation (TypeScript; last push 2025-10-30; Discord 1x)
- [optimism-java/shisui](https://github.com/optimism-java/shisui) - Ethereum Portal Network Client written in Go (Go; last push 2025-06-01; Discord 1x)
- [emhane/nat_hole_punch](https://github.com/emhane/nat_hole_punch) - NAT hole punching in discv5 (Rust; last push 2023-04-30; Discord 0x)
- [fjl/discv5-streams](https://github.com/fjl/discv5-streams) - data transfer via discv5 (Go; last push 2023-05-15; Discord 0x)

### C.8 Testing, simulation and devnet tooling (25)

- [ethereum/hive](https://github.com/ethereum/hive) - Ethereum end-to-end test harness (Go; last push 2026-11-10; Discord 6x)
- [shadow/shadow](https://github.com/shadow/shadow) - Shadow is a discrete-event network simulator that directly executes real application code, enabling you to simulate distributed systems with thousands of network-connected processes in realistic and scalable private network experiments using your laptop, desktop, or server running Linux. (Rust; last push 2026-11-16; Discord 0x)
- [testground/testground](https://github.com/testground/testground) - 🧪 A platform for testing, benchmarking, and simulating distributed and p2p systems at scale. (Go; last push 2024-05-24; Discord 1x)
- [libp2p/test-plans](https://github.com/libp2p/test-plans) - Interoperability tests for libp2p (TypeScript; last push 2026-11-15; Discord 2x)
- [libp2p/unified-testing](https://github.com/libp2p/unified-testing) - Unified interoperability and scaling testing, observability framework for libp2p, ethp2p implementations (Shell; last push 2026-11-17; Discord 0x)
- [ethpandaops/ethereum-package](https://github.com/ethpandaops/ethereum-package) - A Kurtosis package that deploys a private, portable, and modular Ethereum devnet (Starlark; last push 2026-11-16; Discord 14x)
- [kurtosis-tech/kurtosis](https://github.com/kurtosis-tech/kurtosis) - A platform for packaging and launching blockchain infra. Think docker compose for blockchain (Go; last push 2026-11-13; Discord 2x)
- [ethpandaops/dora](https://github.com/ethpandaops/dora) - Dora the Explorer is a lightweight slot explorer for the ethereum beaconchain (Go; last push 2026-11-18; Discord 1x)
- [ethpandaops/assertoor](https://github.com/ethpandaops/assertoor) - Ethereum Testnet Testing Tool (Go; last push 2026-11-16; Discord 0x)
- [ethpandaops/spamoor](https://github.com/ethpandaops/spamoor) - A powerful Ethereum transaction generator for testnets (Go; last push 2026-11-18; Discord 2x)
- [ethpandaops/peerdas-devnets](https://github.com/ethpandaops/peerdas-devnets) - no description (HCL; last push 2025-05-30; Discord 6x) [archived]
- [ethpandaops/blob-devnets](https://github.com/ethpandaops/blob-devnets) - no description (HCL; last push 2026-10-23; Discord 2x)
- [ethpandaops/eth-beacon-genesis](https://github.com/ethpandaops/eth-beacon-genesis) - Genesis state generator for ethereum beacon chains (Go; last push 2026-11-01; Discord 4x)
- [ethpandaops/eth-client-docker-image-builder](https://github.com/ethpandaops/eth-client-docker-image-builder) - automates some docker builds for ethereum clients (Shell; last push 2026-11-09; Discord 22x)
- [ethpandaops/ethcore](https://github.com/ethpandaops/ethcore) - 🌏 Go library for Ethereum network interactions - consensus/execution layers, node discovery, and network analysis tools (Go; last push 2026-11-13; Discord 2x)
- [ethpandaops/kurtosis-sync-test](https://github.com/ethpandaops/kurtosis-sync-test) - no description (Shell; last push 2026-03-19; Discord 1x)
- [sunnyside-io/ethereum-devnets](https://github.com/sunnyside-io/ethereum-devnets) - no description (HCL; last push 2025-06-10; Discord 0x)
- [sigp/gossipsub-testground](https://github.com/sigp/gossipsub-testground) - Testground plans for gossipsub (Rust; last push 2024-04-09; Discord 0x)
- [whiteblock/gossipsub-testing](https://github.com/whiteblock/gossipsub-testing) - Gossipsub tests (Jupyter Notebook; last push 2022-06-22; Discord 3x)
- [whiteblock/gossipsub-tests](https://github.com/whiteblock/gossipsub-tests) - Test repo for the libp2p gossipsub implementation. (Dockerfile; last push 2019-04-23; Discord 0x)
- [AgnopraxLab/D2PFuzz](https://github.com/AgnopraxLab/D2PFuzz) -  D2PFuzz, Fuzzer tool for analyze devp2p protocol (Go; last push 2025-10-19; Discord 0x)
- [ferencberes/ethp2psim](https://github.com/ferencberes/ethp2psim) - Ethereum P2P network privacy simulator (Python; last push 2023-06-28; Discord 0x)
- [noot/try-dandelion](https://github.com/noot/try-dandelion) - dandelion++ gossipsub simulator (Go; last push 2022-09-18; Discord 0x)
- [protolambda/rumor](https://github.com/protolambda/rumor) - Interact with Eth2 network components (Go; last push 2021-01-16; Discord 2x) [archived]
- [EchoAlice/das-playground](https://github.com/EchoAlice/das-playground) - Where I create DAS Nodes that utilize a Secure Kademlia DHT Discv5 overlay (Rust; last push 2023-05-05; Discord 0x)

### C.9 Crawlers, measurement and monitoring (12)

- [dennis-tra/nebula](https://github.com/dennis-tra/nebula) - 🌌  An agnostic network crawler exposing comprehensive peer information and network topology information. (Go; last push 2026-10-06; Discord 0x)
- [probe-lab/hermes](https://github.com/probe-lab/hermes) - A Gossipsub listener and tracer. (Go; last push 2026-02-13; Discord 0x)
- [probe-lab/eth-das-guardian](https://github.com/probe-lab/eth-das-guardian) - CLI to asses the Ethereum PeerDAS column custody of nodes (Go; last push 2026-02-13; Discord 0x)
- [migalabs/armiarma](https://github.com/migalabs/armiarma) - Armiarma is a Libp2p open-network crawler with a current focus on Ethereum's CL network (Go; last push 2026-01-18; Discord 0x)
- [ethpandaops/xatu](https://github.com/ethpandaops/xatu) - Ethereum network monitoring with collection clients and a centralized server for data pipelining. (Go; last push 2026-11-16; Discord 0x)
- [ChainSafe/nodewatch-api](https://github.com/ChainSafe/nodewatch-api) - A devp2p crawler targeted at Eth2 nodes (Go; last push 2024-01-24; Discord 0x)
- [cskiraly/fast-ethereum-crawler](https://github.com/cskiraly/fast-ethereum-crawler) - A Fast Ethereum Crawler based on the Nim Discovery v5 implementation (Python; last push 2026-05-01; Discord 0x)
- [biafra23/ethp2p-crawl](https://github.com/biafra23/ethp2p-crawl) - Crawler for devp2p and libp2p (Rust; last push 2026-10-08; Discord 0x)
- [biafra23/myotis](https://github.com/biafra23/myotis) - Trustless Ethereum wallet engine — answers wallet requests with cryptographically verified data straight from Ethereum's P2P networks, no RPC provider in the loop. Runs on Android, iOS, and desktop. (Rust; last push 2026-11-18; Discord 1x)
- [lsankar4033/stethoscope](https://github.com/lsankar4033/stethoscope) - Making sure Eth2 clients are breathing properly (network testing) (Python; last push 2021-03-26; Discord 2x)
- [netbound/p2pflow](https://github.com/netbound/p2pflow) - Ethereum p2p traffic analysis with eBPF (C; last push 2021-12-20; Discord 0x)
- [probe-lab/website](https://github.com/probe-lab/website) - no description (HTML; last push 2025-12-03; Discord 0x) [archived]

### C.10 Light clients and portal network (5)

- [a16z/helios](https://github.com/a16z/helios) - A fast, secure, and portable multichain light client for Ethereum (Rust; last push 2026-11-10; Discord 2x)
- [commonprefix/kevlar](https://github.com/commonprefix/kevlar) - Light client-based RPC Proxy for PoS Ethereum (TypeScript; last push 2024-12-03; Discord 0x)
- [ChainSafe/eth2-light-client-demo](https://github.com/ChainSafe/eth2-light-client-demo) - no description (TypeScript; last push 2024-03-18; Discord 2x)
- [shresthagrawal/poc-superlight-client](https://github.com/shresthagrawal/poc-superlight-client) - POC construction of superlight client for Ethereum Proof of Stake using interactive bisection games  (Jupyter Notebook; last push 2023-06-22; Discord 0x)
- [metacraft-labs/DendrETH](https://github.com/metacraft-labs/DendrETH) - A smart contract implementation of the Ethereum light client sync protocol (Rust; last push 2026-11-04; Discord 2x)

### C.11 Other repositories posted in the Discord (2+ posts, incl. forks and archived) (29)

- [ethereum/pm](https://github.com/ethereum/pm) - Project Management: Meeting notes and agenda items (Python; last push 2026-11-18; Discord 68x)
- [hangleang/grandine](https://github.com/hangleang/grandine) - High performance Ethereum consensus client (Rust; last push 2026-11-06; Discord 9x)
- [MariusVanDerWijden/go-ethereum](https://github.com/MariusVanDerWijden/go-ethereum) - Official Go implementation of the Ethereum protocol (Go; last push 2026-11-04; Discord 6x)
- [eth-clients/eth2-mainnet](https://github.com/eth-clients/eth2-mainnet) - Mainnet Eth2 metadata (Python; last push 2021-05-26; Discord 0x) [archived]
- [etan-status/consensus-specs](https://github.com/etan-status/consensus-specs) - Ethereum Proof-of-Stake Consensus Specifications (Python; last push 2026-11-12; Discord 5x)
- [jimmygchen/go-ethereum](https://github.com/jimmygchen/go-ethereum) - Official Go implementation of the Ethereum protocol (n/a; last push 2025-03-12; Discord 5x)
- [ethereum/trinity](https://github.com/ethereum/trinity) - The Trinity client for the Ethereum network (Python; last push 2021-07-01; Discord 4x) [archived]
- [Nashatyrev/teku](https://github.com/Nashatyrev/teku) - Java Implementation of the Ethereum 2.0 Beacon Chain (Java; last push 2026-09-25; Discord 4x)
- [zilm13/teku](https://github.com/zilm13/teku) - Java Implementation of the Ethereum 2.0 Beacon Chain (Java; last push 2026-11-17; Discord 4x)
- [MarcoPolo/prysm](https://github.com/MarcoPolo/prysm) - Go implementation of Ethereum proof of stake (Go; last push 2026-03-12; Discord 3x)
- [jtraglia/consensus-specs](https://github.com/jtraglia/consensus-specs) - Ethereum Proof-of-Stake Consensus Specifications (Python; last push 2026-11-13; Discord 3x)
- [fjl/go-ethereum](https://github.com/fjl/go-ethereum) - Work fork of go-ethereum. (Go; last push 2026-11-02; Discord 3x)
- [eth-protocol-fellows/cohort-one](https://github.com/eth-protocol-fellows/cohort-one) - Repository for the second cohort of the apprenticeship program (n/a; last push 2024-04-07; Discord 0x)
- [ethereum/eth2.0-pm](https://github.com/ethereum/eth2.0-pm) - ETH2.0 project management (Python; last push 2021-11-17; Discord 3x) [archived]
- [openethereum/openethereum](https://github.com/openethereum/openethereum) - (deprecated) The fast, light, and robust client for the Ethereum mainnet.  (Rust; last push 2022-05-23; Discord 3x) [archived]
- [mratsim/constantine](https://github.com/mratsim/constantine) - Constantine: modular, high-performance, zero-dependency  cryptography stack for verifiable computation, proof systems and blockchain protocols. (Nim; last push 2026-11-13; Discord 2x)
- [eth-clients/eth2-networks](https://github.com/eth-clients/eth2-networks) - Eth2 testnet metadata files (Python; last push 2024-05-22; Discord 0x) [archived]
- [eth-clients/mainnet](https://github.com/eth-clients/mainnet) - Configuration data for the Ethereum Mainnet (Python; last push 2026-10-12; Discord 2x)
- [eth-clients/checkpoint-sync-endpoints](https://github.com/eth-clients/checkpoint-sync-endpoints) - A community maintained list of public Beacon Chain checkpoint sync endpoints  (HTML; last push 2026-09-04; Discord 2x)
- [ChainSafe/ssz](https://github.com/ChainSafe/ssz) - Typescript implementation of Simple Serialize (SSZ) (TypeScript; last push 2026-10-19; Discord 2x)
- [ChainSafe/eth2.0-spec-tests](https://github.com/ChainSafe/eth2.0-spec-tests) - Common tests for all Eth2.0 implementations  (n/a; last push 2021-04-07; Discord 2x)
- [status-im/nim-ssz-serialization](https://github.com/status-im/nim-ssz-serialization) - Nim implementation of Simple Serialize (SSZ) serialization and merkleization (Nim; last push 2026-10-23; Discord 2x)
- [KatyaRyazantseva/beacon-metrics](https://github.com/KatyaRyazantseva/beacon-metrics) - Informative spec for beacon node metrics (n/a; last push 2025-10-01; Discord 2x)
- [crate-crypto/go-eth-kzg](https://github.com/crate-crypto/go-eth-kzg) - no description (Go; last push 2026-03-17; Discord 2x)
- [pipermerriam/ddht](https://github.com/pipermerriam/ddht) - Python implementation of Discovery V5 Protocol (Python; last push 2021-03-09; Discord 2x)
- [ethereum/research](https://github.com/ethereum/research) - no description (Python; last push 2025-10-18; Discord 2x)
- [near/NEPs](https://github.com/near/NEPs) - The Near Enhancement Proposals repository (n/a; last push 2026-11-03; Discord 2x)
- [quilt/trin](https://github.com/quilt/trin) - An Ethereum portal client: a json-rpc server with nearly instant sync, and low CPU & storage usage (Rust; last push 2021-07-01; Discord 2x)
- [ziglang/zig](https://github.com/ziglang/zig) - Moved to Codeberg (Zig; last push 2025-11-27; Discord 2x)


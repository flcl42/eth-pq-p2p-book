# Update note: forum posts and ecosystem documents, 18 November to 7 December 2026

## 1. Scope

What the forums (ethresear.ch, Ethereum Magicians) and a few ecosystem documents published between 18 November and
7 December 2026 change or add for the book, which was last updated on 2026-12-03. Researched on 2026-12-07 from the
topics themselves (copies in `sources/raw/update-2026-12/forums/`), the EIPs and ERCs repositories, the leanSpec
clone (`sources/_clones/lean/leanSpec`, tag `upd-new`), the GitHub API for `ethereum/EthLib`, `ObolNetwork/pqdv` and
`valargroup/bonsai`, and the arXiv API (copies and extracts in `sources/raw/update-2026-12/ecosystem/`). This is an
update note, not a topic note: each item says where it belongs and what an author must add. The book is NOT yet
updated from this note. The leanXMSS one-tree change of 5 December is in the separate note
`sources/notes/update-2026-12-leanxmss.md` and is not repeated here.

Already covered, skipped (one line each):

- ethresear.ch 26264 "Reveal a key, not a payload" is cited in `sources/notes/seacast-informed-diffusion.md` (line 995)
  but only by title; its mechanism and numbers are not in the book, so it is recorded below (Section 3.4).
- Ethereum Magicians 30430 "eth/74 - STARK Proof Exchange": the topic was opened on 2026-11-18 for EIP-8247 (EIPs PR
  #12551), the pull request that the book already describes as merged EIP-8512 (Chapter 10, Section 10.13). The topic
  has one post and no discussion; nothing changed except that it records the old number 8247. Nothing to add.

## 2. Timeline

| Date (UTC) | Event | Source |
|---|---|---|
| 2026-11-18 | Kiraly, "Reveal a key, not a payload" (pre-seeded encrypted ePBS payloads); replies with mainnet and Sepolia data 19 Nov, simulation 23 Nov | ethresear.ch 26264 |
| 2026-11-19 | ProbeLab announces Sonar, an on-demand probe of one node | ethresear.ch 26268 |
| 2026-11-19 | arXiv 2611.25663 (Jin, Liao, Chen, Li, Liu) v1, "Correctable Enrollment and One-Transaction Seed Proofs..."; v2 2026-11-22 | arXiv API |
| 2026-11-22 | Wahrstätter (Nero_eth), "What's a block, and how big can it get?" | ethresear.ch 26281 |
| 2026-11-23 | Lara, "EthCLLib: a Lean 4 framework for the Ethereum consensus specs" (Etheorem) | ethresear.ch 26283 |
| 2026-11-24 | Wagner, "Post-quantum DAS with improved provable security" | ethresear.ch 26285 |
| 2026-11-24 | ERC-8517 created (PQ validator seed derivation); PR #12713 (EIP-8518, eth/76) opened | ERCs repo; EIPs PR #12713 |
| 2026-11-25 | Song, "FOCIL and Ethereum's PQ transition" | ethresear.ch 26292 |
| 2026-11-25 | EIP-8504 (proof frames for leanSPHINCS) specification "has landed" in PR #12672 (still open on 7 Dec) | Magicians 30448 #4 |
| 2026-11-25 | arXiv 2611.34229 (Mikhaiel, Ghadafi) | arXiv API |
| 2026-11-25 | Ethlabs (caspar), "Ethlabs' position on Glamsterdam": ship Glamsterdam as is, keep EIP-8037 | Magicians 30518 |
| 2026-11-26 | Song, "A better pipeline toward PQ and censorship resistant Ethereum": keep FOCIL in Hegotá, PQ-DC in parallel, PQ preregistration first | Magicians 30522 |
| 2026-11-27 | LambdaClass (ilitteri), "Paths to post-quantum execution in Hegotá: an experimental comparison" | ethresear.ch 26304 |
| 2026-11-27 | ERC-8519 topic (PQ validator and builder keystore); ethpandaops pq-devnet-1 runs the consensus-specs `pq` branch from this date (per Obol) | Magicians 30525; Obol pqdv README |
| 2026-11-29 | leanSpec archived: commit `657c740` "docs: archive the repository and point to EthLib (#1215)" (Thomas Coratger); GitHub shows `archived: true` | leanSpec clone tag `upd-new`; GitHub API |
| 2026-11-30 | EIP-8526 "SSZ Keccak Merkleization" merged as Draft (PR #12774) | EIPs repo |
| 2026-11-30 | PR #12713 (EIP-8518, eth/76) closed unmerged by its author; PR #12712 also closed | GitHub API |
| 2026-12-01 | Buterin, "Some non-consensus optimistic predictions on the future of FHE ... given recent lattice news" | ethresear.ch 26316 |
| 2026-12-01 | PR #12784 "Update EIP-8437: eth/75 aggregate-only propagation" and PR #12787 "Update EIP-8288: aggregate leanSPHINCS proof frames" opened (Marchhill) | GitHub API |
| 2026-12-01 | Bonsai repository `valargroup/bonsai` created (page bonsai.zakura.com) | GitHub API |
| 2026-12-02/03 | Sorensen and dmpierre, "Quantum Recoverability, Formally Verified in Lean" | ethresear.ch 26324 |
| 2026-12-03 | EIP-8530 "Post-Quantum Consensus Signatures" (Traglia, Kalinin, Wedderburn, Potuz), Draft, merged; discussion opens | EIPs repo; Magicians 30592 |
| 2026-12-03 | PR #12803 "Update EIP-8141: set a key for the default code" (Wahrstätter's set-key) | GitHub API |
| 2026-12-04 | EthLib removes leanXMSS (`ad4e2343`, #5461) and leanSPHINCS (`037d772f`, #5460): "The leanVM formalization ... now lives in leanEthereum/leanVM" | GitHub API |
| 2026-12-04 | EIP-8531 (EL-triggered voluntary exits, PR #12807) and "Finality participation cap" (PR #12809) topics | Magicians 30603, 30606 |
| 2026-12-04 | Traglia on 30592: "We will not use a lattice-based signature scheme in the consensus layer" | Magicians 30592 #8 |
| 2026-12-05 | PR #12714 merged: EIP-8141 now has `PROOF` frames, protocol verifiers and `HASCLAIM`; signature list removed | GitHub API; EIP-8141 at master |
| 2026-12-05 | bernalli, "A standalone SLH-DSA verifier and a dormant post-quantum reserve" (glaux) | ethresear.ch 26347 |
| 2026-12-05 | EIP-8800 (SLH-DSA precompiles), ERC-8801 (PQ account; announces 8802-8804) by quantova-inc; ERC-8810 (recovery registry) by z0r0z | Magicians 30620, 30621, 30626 |
| 2026-12-06 | Pérez (CPerezz), "A plausible, much faster path towards PQ-EL key rotation exists" | ethresear.ch 26356 |
| 2026-12-06 | Sahay, "In-place account migration leaves ECDSA authority alive" | ethresear.ch 26358 |
| 2026-12-07 | Obol `pqdv` commit `ea41e3d7` "Track the December pq spec: single-layer leanXMSS, signer-chosen leaves, pruned keys" | GitHub API |

## 3. Items, by chapter

Status words follow `book/STYLE.md` section 8. "Proposed" for forum posts and open pull requests; "Specified" for
merged Draft EIPs and ERCs. Nothing below is Scheduled unless stated.

### 3.1 Chapter 40 (post-quantum data availability)

**Wagner, "Post-quantum DAS with improved provable security", ethresear.ch 26285, 2026-11-24.** Status: Proposed
(forum post with a Lean formalisation, branch `tighterscheme` of `b-wagn/fv-pq-da`).

- The earlier proof (topic 25746, which Chapter 40.3.2 cites) gives
  Pr[break code-binding] <= eps_ks + eps_pb + sqrt((Q+2)(eps_pb' + delta + 1/|L|)). With a hash for which eps_pb' is
  about (Q/2^128)^2, the square-root term is about Q·sqrt(Q+2)/2^128, and "the bound becomes vacuous at roughly
  Q = 2^85.3 rather than the desired Q = 2^128". The loss comes from rewinding (forking lemma): the SNARK witness is
  extracted after the Fiat-Shamir challenge L = H(com_VC) is fixed. A reply in 25746 showed the loose bound "is somewhat
  necessary for this scheme, as long as one only assumes position-binding".
- The fix: a second argument of knowledge pi_0 proves only that the prover knows c with com_VC = VC.Com(ck, c), and
  goes into the hash: L = H(com_VC, pi_0); then pi proves Check(L, c) = 1. Commitment = (com_VC, pi_0, pi).
- New bound: eps_ks,0 + eps_ks + eps_pb + eps_pb' + (Q+1)·delta. No square root; Q multiplies only the statistical term
  delta, which "one can easily make ... sufficiently small", for example with a larger extension field for the
  code-checker challenges. "With 128 bit secure vector commitments, code checkers and SNARKs, we may get close to 128
  bits of security for code-binding."
- Cost: the prover computes two SNARKs instead of one. The author also recalls the "naive scheme" that proves exact
  Reed-Solomon membership without Fiat-Shamir: no square-root loss, but also slower.
- Lean theorems: `tightScheme_perfectlyComplete`, `tightScheme_positionBinding`, `tightScheme_codeBinding_posBinding`.
  Limits, as stated: classical random-oracle model only, building blocks abstract, no quantum-ROM bound, and the step
  from erasure-code commitment to a full DAS scheme is not formalised.
- Where: Chapter 40, Section 40.3.2 (after the paragraph on Wagner's first proof), the decision material of 40.3, and
  the status box near line 769; Chapter 43, Section 43.4.3, item "Security analysis".
- For the author: "The first machine-checked proof bounds the attacker's advantage with a square root, so for a
  128-bit hash it says nothing beyond about 2^85 hash queries. Wagner's November variant hashes a second proof into
  the challenge and removes the square root, at the price of a second SNARK per commitment; whether EIP-8479 should
  pay that price is open."

### 3.2 Chapter 39 (post-quantum transactions)

**EIP-8141 now carries proof frames (PR #12714, merged 2026-12-05).** Status: Specified (EIP-8141 Draft text at
`master`, copy `sources/raw/update-2026-12/ecosystem/eip-8141-2026-12-07.md`). This is the largest change for
Chapter 39 and it came from a pull request, not a forum topic; LambdaClass's 26304 calls it alternative A2.

- A frame with mode `PROOF` (mode 3) asserts a claim `(verifier, key, msg)`; `data = key (32 bytes) || msg (32 bytes)
  || proof`; a zero `msg` stands for `compute_sig_hash(tx)`. Proof frames come first; `HASCLAIM` (`0xb4`, 3 gas) tests
  for a claim; "No frame can read the `data` of a proof frame: only its verifier receives the proof." Flag
  `PROOF_COMMIT_FLAG` = `0x8`.
- Three **protocol verifiers**, reserved claim-only addresses, "provisional devnet assignments":
  `SECP256K1_VERIFIER` `0x81a1` (3,000 gas), `P256_VERIFIER` `0x81a2` (6,900), `LEANSPHINCS_VERIFIER` `0x81a3`
  (13,200; key = 32-byte public key, proof = 7,740-byte signature; input length 7,804). The rationale: 515 Keccak-f
  permutations at 25.5 gas each = 13,132.5, rounded up to 13,200. Contract verifiers run in a "pure context".
- Rationale section "Proof frames instead of a signature list": the separate `[scheme, signer, msg, signature]` list
  is gone; the default code of a code-less account now checks for the claim `(SECP256K1_VERIFIER, address,
  sig_hash)`.
- Consequence: the book's Table 39.2 (schemes `0x0` `ARBITRARY` ... `0x3` `LEANSPHINCS` via open PR #12616, 12,600
  gas) describes a structure that EIP-8141 no longer has (see Section 6). PR #12616 and PR #12668 are still open on
  2026-12-07 but target the removed list.

**LambdaClass, "Paths to post-quantum execution in Hegotá: an experimental comparison", ethresear.ch 26304,
2026-11-27 (ilitteri).** Status: Proposed (experiment on prototypes; report and release v1.0.0 at
`lambdaclass/pq-hegota-comparison`, commit `1ecc9b6`).

- Four designs for native leanSPHINCS (7,740 B) in Hegotá, all implemented in ethrex (EL) and ethlambda (CL) on the
  `bogota-devnet-2` baseline: A1 EIP-8504 (non-executable PROOF frame with 96-byte dependency triples, signature beside
  the transaction); A2 inline PROOF frames (PR #12714, since merged); A3 an extended signature list (Wahrstätter's
  HackMD note); A4 declarative claims and a versioned `claim_witnesses` field with `HASCLAIM` (kevaundray PR #7).
  Milestones: M1 native verification; M2 one builder-made recursive proof per block; M3a leanPCS; M3b mempool
  aggregation.
- M1, single-signature transfers, 200M gas, fullest block (measured): peer form 7,921-8,073 B per transaction against
  182 B for the secp256k1 baseline; 383 (A1), 385 (A2), 383 (A3), 270 (A4, stopped by its 2 MiB witness bound at 9.0 %
  of block gas) transfers per block against 7,677; blocks 2.0-2.9 MiB. "The signature dominates network traffic:
  7,740 bytes out of roughly 8 KB per transaction." Native verification about 95-98 µs per signature.
- M2: 2,989-3,591 transfers per block for A1/A3/A4 (A2 stays at 385 because its 7,740 elided bytes still count 495,360
  gas against the calldata floor); aggregate proofs 290,680-322,088 B; but block building 7.6-9.3 s at the fullest
  block (0.97 s for A2's 385). "Total P2P bytes of included txs": 27.26 MiB for a 1.02 MiB A1 block, because builder
  aggregation leaves the mempool form unchanged.
- Prover: about 383-423 signatures/s (AMD Ryzen 9 9950X3D, leanVM `92a97c9`); 256 signatures fit a 1 s proving budget,
  512 a 2 s budget; 4,096 take 10.595 s; peak RSS 4.17-4.69 GiB. Size crossover (aggregate smaller than raw signatures)
  at 17-35 signatures depending on WHIR rate; a single-signature block grows from about 8.6 KB to over 200 KB when
  aggregated; at 512 signatures the aggregate is about 314 KB against 3.96 MB raw (rate 1/2), 170 KB at rate 1/16 with
  proving time 2.51 s rising to 24.01 s. Parallel native verification of 256 signatures: about 1.3 ms on 32 threads,
  against 9.13 ms to verify one proof.
- Their position: "Hegotá should make PQ authorization available without waiting for production-ready aggregation";
  consider optional or hybrid builder aggregation; transaction identity must survive witness elision (their A2 M2
  prototype changes the transaction hash; the pinned A2 text leaves that rule open).
- Where: Chapter 39, the sections on block capacity and on the choice of transaction architecture, and Section 39.x
  "numbers" tables; Chapter 43, Section 43.5.1.
- For the author: "Measured on one client, an 8 KB leanSPHINCS transaction caps a 200M-gas block near 385 transfers
  without aggregation; with a builder proof it reaches about 3,500, but the proof takes seconds, so aggregation, not
  bandwidth, is the binding constraint, and the peers still carry every raw signature."

**EIP-8504 "Proof frames for leanSPHINCS signatures" (Magicians 30448; EIPs PR #12672, open).** Status: Proposed. The
specification landed in the PR on 2026-11-25: a non-executable frame using EIP-8288's `DEP_VERIFY_FRAME_MODE` and its
96-byte `(scheme, data_hash, verification_key_hash)` triples, the signature travelling beside the transaction in a
wrapper, block witness list plus header commitment, gas for witness verification and size. Open: the `eth` messages
for wrappers ("not specified yet", implemented in ethrex `pq-el-devnet-0`) and all provisional values. ilitteri:
"a frame valid under this EIP is byte-identical under 8288"; "a later scheme is one new id enabled by a fork". Since
PR #12714 merged a different proof-frame design into EIP-8141 itself, EIP-8504's relation to 8141 needs re-checking
(not stated by any source yet). Where: Chapter 39, one paragraph beside the proof-frame text.

**Song, "FOCIL and Ethereum's PQ transition", ethresear.ch 26292, 2026-11-25.** Status: Proposed (back-of-envelope).

- With the 8 KiB transaction-byte limit per inclusion list, one IL fits one leanSPHINCS transaction (7,740 B). With
  aggregation, an IL could carry a recursive proof; "freeing 300 kB of space would allow around 38 transactions
  carrying a leanSPHINCS signature".
- Download rates for 16 ILs: 1 s window 1.08 Mbit/s (BLS), 1.36 (leanXMSS), 42.88 (IL with recursive proof); 2 s:
  0.54 / 0.68 / 21.44; 3 s: 0.36 / 0.45 / 14.29. Comparison: 826 attestation aggregates per slot (mainnet median and
  mean 826 over three months; nominal 1,024) of 506 B each = 418 kB, 0.84 Mbit/s over Fulu's 4 s, 0.56 over Gloas's 6 s.
  Execution payload at 200M gas: ECDSA median 530.1 kB; leanSPHINCS without aggregation 1,398.3 kB; with aggregation
  746.8 kB.
- ILs with recursive proofs within 3 s "seems difficult"; ideas: delay IL enforcement by one slot (2.86-3.30 Mbit/s
  over 13-15 s) or cut the IL committee from 16 to 8. Equivocation proof of two `SignedInclusionListHeader` saves up to
  616 kB. The author notes the math ignores gossipsub duplication.
- Where: Chapter 39 (FOCIL paragraph near line 884) and Chapter 43, Section 43.2.7 item "FOCIL in Hegotá".

**Song, "A better pipeline toward PQ and censorship resistant Ethereum", Magicians 30522, 2026-11-26.** Status:
Proposed (position). Places PQ consensus "in the research phase"; PQ Gasper's devnet is "already up and running" but
"poses difficult questions" (hardware, aggregator role, p2p changes, sync committee removal); "January is a plausible
target for Glamsterdam"; PQ preregistration "can ship shortly after Glamsterdam as a CL-only fork, say in April";
proposes "keep FOCIL in Hegotá and develop PQ DC in parallel". Reply (chugarchugarr) lists acceptance criteria and
cites leanVM issue #787 / consensus-specs issue #5829 (a verification-semantics discrepancy). Where: Chapter 43,
Section 43.2.1 and 43.2.7, as one more position.

### 3.3 Chapter 41 (migration) and Chapter 39 (accounts)

**Pérez, "A plausible, much faster path towards PQ-EL key rotation exists", ethresear.ch 26356, 2026-12-06.**
Status: Proposed (position of one EIP-8298 co-author; "It isn't a position of the EIP's authors").

- Compares SETCODEFROM (EIP-8298) with Wahrstätter's **set-key** (EIPs PR #12803, "Update EIP-8141: set a key for the
  default code", opened 2026-12-03): one frame transaction of four frames signed by both keys; the default code stores
  a key ID in storage and writes a 23-byte "default-code indicator" into the account's code, which locks the old key out
  of ordinary transactions (EIP-3607) and of EIP-7702 delegations. The key can later be replaced by any scheme with a
  verifier, so "keyed" does not by itself mean post-quantum.
- Both roads leave `ecrecover`-based contracts accepting the old key; EIP-8151 closes that, "being considered for
  Hegotá, it isn't scheduled, and I don't expect it to make this fork".
- His reason to reconsider: set-key "stays inside EIP-8141" while SETCODEFROM "reaches the EVM, the block format, sync
  and code storage"; the 7 December testing-call agenda has an item to consider removing all non-PQ EIPs from the EL
  devnet. Costs he lists: the protocol owns wallet logic; two kinds of account remain; "it's sticky"; copies stay
  priced by the byte. Data: 95.5 % of 23,971,596 contracts created in a year were byte-identical copies; 89 % of those
  are 45-byte proxies; under EIP-8037 one 64 KiB copy would cost 100 million gas, about 12,000 gas with SETCODEFROM.
- EIP-7851 extension (PR #12797) was closed by Wahrstätter on 2026-12-05 "in favour of set-key".
- Where: Chapter 41 (EOA migration) and Chapter 39, the list at lines 295-305.

**Sahay, "In-place account migration leaves ECDSA authority alive", ethresear.ch 26358, 2026-12-06.** Status:
Proposed (measurement, snapshot of 6-7 December 2026).

- Method: `eth_call` with state overrides, signer code empty (control) versus one-byte `STOP` (test), plus a corrupted
  signature as negative control. Of 406 permit-capable tokens among the 3,000 most-transferred, 359 accept a valid ECDSA
  permit from an account with code: $96.2B of market cap (93 % excluding USDC); 21 refuse (USDC $45.8B is most of that);
  26 inconclusive. Seaport 1.5 and 1.6 and Safe 1.3.0 and 1.4.1 accept; Permit2 refuses.
- Top-100 holders of 99 honouring tokens: plain accounts with exposed keys hold $31.6B; the top 1,000 such accounts hold
  $30.2B. Only 15 of the 359 honouring tokens contain an ERC-1271 selector, so under EIP-8151 the other 344 ($92.3B)
  would offer a migrated account no permit path, only `approve`.
- Where: Chapter 41 (why a key-switch alone does not end ECDSA authority), Chapter 43.5 as a measured fact.
- For the author: "Moving an account to code does not retire its old key inside contracts that call `ecrecover`
  themselves; a December 2026 probe found that most permit tokens by value behave that way."

**bernalli, "A standalone SLH-DSA verifier and a dormant post-quantum reserve", ethresear.ch 26347, 2026-12-05.**
Status: Proposed (unaudited reference code, glaux v0.1.1, local test bench only). `GlauxSlhVerifier`: 2,058-byte
runtime, verifies Pure SLH-DSA-SHA2-128s (FIPS 205; public key 32 B, signature 7,856 B) using the SHA-256 precompile,
tested against NIST ACVP vectors; one `verifyPure` call took at least 812,127 gas. Accounts commit 0-4 SLH-DSA key
fingerprints into their CREATE2 address; two reserve keys can sign `MIGRA`, which switches that network's copy to
post-quantum authorisation irreversibly. Transport limit: two compact entries are 15,778 B, above ERC-7562's 8,192-byte
limit for a whole user operation. Where: Chapter 41, one paragraph among account-level escape hatches; Chapter 39 for
the gas figure against EIP-8800.

**Sorensen and dmpierre, "Quantum Recoverability, Formally Verified in Lean", ethresear.ch 26324, 2026-12-02/03.**
Status: Proposed (Zcash work; Ethereum relevance argued). Implements Zcash ZIP 2005's recovery statement as an SP1
RISC-V guest reusing the Orchard crates: 17M cycles cut to 1.33M with precompiles, about 100 s to prove on a 2023 M2
Pro; the guest bytecode (41,783 RV64IM instructions, of which the statement is about 1.4k) is verified in Lean
against a formalised ZIP, taking `rustc` and LLVM out of the trusted base; more than 333k lines of Lean. A reply drafts
a recovery statement for classical ERC-5564 stealth addresses. Where: Chapter 41, one sentence on "recovery by proof"
next to the seed-proof designs (see arXiv 2611.25663 below). Marginal for a networking book.

**arXiv 2611.25663, "Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration",
Xin Jin, Maximillian Liao, Handong Chen, Yi Nancy Li, Junyu Liu; v1 2026-11-19, v2 2026-11-22 (title changed from
"Transition").** Status: Proposed (paper; abstract only read). Claims from the abstract: accounts exposed by their own
transactions hold 54.6 % of execution-layer ETH; owners enroll PQ keys with their existing signatures before ECDSA is
retired, and a zero-knowledge proof of the BIP-39 seed can correct an enrollment until a common deadline; unenrolled
accounts stay frozen and recoverable by seed proof; validators switch to hash-based keys first. Seed proof: three-layer
recursive hash-based STARK, about 190 KB, fits one transaction, verifies in 38 ms, median 111 s to generate on a laptop;
four aggregate into one. Ten-node simulation: 4.45 million accounts with at least 0.1 ETH migrate in 29.4 days if all
enroll before ECDSA retirement, 235 days if all recover afterwards in batches of four; in a mass enrollment, an
enrollment waits a median 19.1 minutes in the public mempool, "longer than published estimates for a fast quantum
computer to extract its key". Implemented in go-ethereum and "a Lean consensus client"; code
`github.com/DaseinDa/ethereum-pq-transition`. Where: Chapter 41 (migration throughput is set by block space) and the
mempool-exposure argument.

**arXiv 2611.34229, "Evaluating Post-Quantum and Hybrid Signatures for Blockchains: Performance, Storage and Ledger
Growth", Anthony Mikhaiel, Essam Ghadafi; 2026-11-25.** Status: Proposed (paper; abstract only). 13 configurations
(ECDSA, ML-DSA-44/65/87, Falcon-512/1024, SLH-DSA-SHA2-128s, six ECDSA hybrids) in a simulated framework, projected onto
Bitcoin, Ethereum, Solana, BNB Smart Chain, TRON. Falcon-512 verifies in 30.1 µs against 32.8 µs for ECDSA; had the
histories used Falcon-512, ledgers would be 79-229 % larger; ECDSA+Falcon-512 about doubles Falcon's verification cost.
Conclusion: "storage overhead may pose a greater challenge than signature verification costs". Where: Chapter 39, one
sentence; it does not study hash-based aggregation, so it does not bear on leanSPHINCS directly.

**Other account items (one line each).**

- EIP-8800 "Precompiles for SLH-DSA Verification" (Magicians 30620, quantova-inc, 2026-12-05): three precompiles for
  SLH-DSA-SHA2-128s/192s/256s (32/48/64-byte keys; 7,856/16,224/29,792-byte signatures), input `pubkey ++ signature ++
  message`; reviewers found its address `0x14` collides with EIP-8355's `VERIFY_MLDSA87` and that its listed "reject
  categories" do not exist in FIPS 205. Proposed.
- ERC-8801 "Post-Quantum Account" (Magicians 30621): an ERC-4337/7702 account with a one-byte scheme registry calling
  EIP-8355 (ML-DSA) or EIP-8800; reviewers note a 7702-delegated EOA keeps full ECDSA authority. Proposed.
- ERC-8802 (same account for off-chain typed data), ERC-8803 (encryption), ERC-8804 (scheme discovery; its
  `isPostQuantum()` returns true unconditionally in the reference code): announced in 30621 only. Proposed.
- ERC-8810 "Post-Quantum Recovery Registry" (Magicians 30626, z0r0z, 2026-12-05): commit now to `keccak256(alg || pk)`
  (EIP-7932 algorithm type); first entry final against ECDSA; corrections by a sealed hash secret revealed after seven
  days; deployed on mainnet at `0x0000000000002128fD14004c9f5EA831e93f2022`, no owner. Calls itself "the account-side
  counterpart of EIP-8483". Proposed (the contract is live; no fork reads it).

### 3.4 Chapters 16, 35 and 37 (payload propagation)

**Kiraly, "Reveal a key, not a payload", ethresear.ch 26264, 2026-11-18, with replies of 19 and 23 November.** Status:
Proposed (forum post; EIPs PR #12706 "Add EIP: Pre-seeded Encrypted Execution Payloads", open).

- Mechanism: at bid time the builder compresses and encrypts the payload under a fresh key and erasure-codes the
  ciphertext; the bid commits to the ciphertext chunk root and a hash of the key; once a valid block includes the bid,
  chunks travel on their own topic; at the reveal only a signed 32-byte key travels; a PTC member votes present if the
  key and enough ciphertext arrived before the deadline and decrypt to a valid envelope.
- Mainnet data (Xatu, 200,972 canonical blocks, 21 October to 17 November, about 147 sentries): about 60 % of blocks
  reach the median sentry 1.3-2 s into the slot, about one in five after 3 s; votes from half the committee about 0.8 s
  after the block reaches the median sentry, 67 % after 1.1 s. Median head start 0.8 s (reveal at half the votes), 1.3 s
  (reveal at 3 s), 1.7 s (3.4 s). Sepolia (5 tracers): median first-to-third lag rises from about 45 ms (16-32 KiB) to
  about 115-135 ms (above 256 KiB); PTC messages (about 146 B) 35 ms.
- Simulation (SEACAST executable spec, 500 home nodes, 70 peers): gain about 0.4 s for 1 MiB at 50 Mbps; up to about
  0.8 s (half-votes rule) or 1.2-1.6 s (fixed reveal). On 6 s slots, share of nodes holding the payload by the 3 s
  deadline: 2.5 / 12 / 1.8 % sent at reveal against 74 / 79 / 73 % pre-seeded (1 MiB at 10 Mbps, 2 MiB at 20, 4 MiB at
  50).
- Cost: the builder's free option to withhold grows (latest reveal moves by about the transfer time minus the key's
  0.11 s spread); ciphertext capped at about 12 MB; encrypted blob columns would fail KZG checks, so blobs need another
  answer.
- Where: Chapter 16 (Gloas payload timing), Chapter 35 (SEACAST uses), Chapter 37 or 43.3.3 (payload propagation).

**Wahrstätter, "What's a block, and how big can it get?", ethresear.ch 26281, 2026-11-22.** Status: Proposed
(analysis). Two byte limits: EIP-7934 caps `rlp(block)` at 8 MiB; the CL caps every gossip message at 10 MiB, and the
Gloas `SignedExecutionPayloadEnvelope` (which also carries the BAL and execution requests) is limited only by that.
Largest valid block found under Glamsterdam pricing at 60M gas: zero-byte calldata plus skipped EIP-7702
authorizations, 1,892,706 bytes (1.805 MiB). The 8 MiB EL limit can be hit at a 266M gas limit (Glamsterdam pricing);
with EIP-8131 alone the 10 MiB CL limit breaks first, at 339M; with EIP-8131 and EIP-8279, 514M (EL) and 585M (CL).
Why it matters: FOCIL's "could have been appended" check is by gas and breaks once a byte limit can bind. Proposal: ship
8131 and 8279 together, add a header check `gas_limit <= MAX_GAS_LIMIT` (about 500M with that pricing, 256M without),
and let the CL bound envelopes by `max_envelope_size = C + ceil(k * bid.gas_limit / 64)` (k about 1.15-1.25; about
1.12 MiB plus C at 60M instead of 10 MiB). Where: Chapter 16, Section near line 259 (the 10 MiB cap and EIP-7934).

### 3.5 Chapters 21, 26, 27, 28, 31 and 41 (consensus signatures, validators, keys)

**EIP-8530 "Post-Quantum Consensus Signatures", Draft, created 2026-12-03 (Traglia, Kalinin, Wedderburn, Potuz);
requires 7732, 8025, 8205, 8483; discussion Magicians 30592.** Status: Specified (merged Draft); it is the EIP form of
the consensus-specs `pq` branch (PQ-Gasper) that Chapters 31 and 41 describe. Abstract: "replaces ... BLS ... with ...
XMSS for consensus signatures ... STARK proofs replace aggregate signatures. Before the fork, validators and builders
submit their XMSS keys through EIP-8483 ... those that did not are exited." Discussion points worth recording:

- Traglia (#8, 2026-12-04): "No. We will not use a lattice-based signature scheme in the consensus layer. We did
  consider using a hybrid approach with leanSPHINCS ... and leanXMSS ... but leanSPHINCS aggregates (with STARK proofs)
  were slower to produce & larger than leanXMSS. Dealing with a stateful signature scheme will be manageable." This is
  a primary-source statement of the stateful-for-validators decision (Chapter 26 decision box near line 1927).
- Deposit front-running (#2, #5): without deposit signatures, a 1 ETH deposit with the attacker's withdrawal
  credentials can claim a new key; Traglia: "after the PQ migration fork, validators/builders must preregister
  otherwise an attacker could front-run their initial deposit. I haven't thought much about making it mandatory."
  This answers part of the "front-running TODO" of Chapter 41 (Table near line 672) without closing it.
- Fork boundary (#3, #6, #11): the first PQ block could not build on a full pre-fork parent; fixed by consensus-specs
  commit `0ee8a0e`; registrations in the last pre-fork payload are still not processed (open).
- Withdrawability floor (#7): only unregistered validators get `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` (2^14
  epochs, about 73 days); a registered offender becomes withdrawable after `MIN_VALIDATOR_WITHDRAWABILITY_DELAY` (about
  27 hours). Traglia: "Maybe. Let me think more about it."
- Where: Chapter 31 (name the EIP), Chapter 41 (front-running and boundary items), Chapter 26 (the quote), Appendix B.

**EIP-8531 "EL-Triggered Validator Voluntary Exits" (Magicians 30603, frisitano, PR #12807, 2026-12-04; number
provisional).** Status: Proposed. Replaces the CL `SignedVoluntaryExit` operation and its gossip topic with an EL system
contract that verifies an XMSS exit authorization (anyone can submit it, paying gas and a request fee) and queues the
public key; no signed earliest-valid epoch. Open: presigned exits, "generic reserved-leaf XMSS verification" and EIP-8483
integration. Where: Chapter 41 and Chapter C (one gossip topic fewer if adopted).

**"Finality participation cap" (Magicians 30606, aelowsson, PR #12809, 2026-12-04; EIP-0000).** Status: Proposed.
Builds on PQ Decoupled Consensus (eip8453 spec at `66f143ec87`): only the validators with the largest effective balances
up to a cap cast finality attestations; others keep proposals, head votes and custody; entries to the finality set are
charged to a separate churn balance replenished by the activation churn limit. Review (Zealynx): consolidations bring
stake into the set without touching `finality_balance_to_consume` (about 671 ETH per epoch against 256 ETH of finality
churn at 44M ETH). Where: Chapter 31 (PQ-DC load), Chapter 43, Section 43.2.5 (size of the validator set): this is a
written proposal for that open problem.

**ERC-8517 "Post-Quantum Validator Seed Derivation" (Magicians 30516, Manu Nalepa, created 2026-11-24, merged Draft).**
Status: Specified. HMAC-SHA512 hardened derivation at `m/5326/3600/<chain_id>/<role>/<account>`; HKDF expands the
account seed into the leanXMSS seed and the VRF-tree seed. The `chain_id` and `role` levels were added on 2026-11-26
after Zealynx pointed out that the same leanXMSS key in two roles or on two chains "signs different messages at the same
leaves ... with leanXMSS it becomes a forgery". Remaining hole: shadow forks keep their parent's chain ID. Where:
Chapter 26 (state management of stateful keys) and Chapter 41.

**ERC-8519 "Post-Quantum Validator and Builder Keystore" (Magicians 30525, Manu Nalepa, 2026-11-27, merged Draft).**
Status: Specified. Reviews: the checksum does not cover `pubkey`; the "signing history" rule has no format (suggests an
EIP-3076-style interchange listing used leaves); and (douglasborthwick-cry, 2026-12-03) EthLib's VRF tree
(`VRF_TREE_HEIGHT = 32`, prefixed leaves) differs from the `pq` branch's (`VRF_TREE_DEPTH = 31`, leaves
`keccak256(b"VRF_LEAF" + secret + uint_to_bytes(index))`), so a root built the EthLib way "cannot pass
`is_valid_vrf_proof`" and the `pq` validator guide says the root cannot be changed. Where: Chapter 26/41, one paragraph
on key tooling.

**Obol, "pqdv: post-quantum distributed validators" (`github.com/ObolNetwork/pqdv`, README at commit `ea41e3d7`,
2026-12-07).** Status: Proposed (research document of a staking-infrastructure company; copy
`sources/raw/update-2026-12/ecosystem/obol-pqdv-README.md`).

- Threshold signing: PRAWNS (Boneh, Bünz, Justin D., Litchev, Nazirkhanova, ePrint 2026/2142) precomputes every
  chain value at key generation, masked by a threshold PRF; signers send PRF shares; the combiner outputs an ordinary
  leanXMSS signature, so aggregation and verification are unchanged. Needs `t > (n + f)/2`. Randomizer
  rho = threshold-PRF(key, message) + i; grinding about 2^20 Keccak permutations, 0.12 s on five cores.
- Key generation cannot avoid MPC: "hashing in the clear provably leaks enough for a minority to forge" (Kondi, Kumar,
  ePrint 2026/2194). MPC traffic 40-80 GB per bottom tree (65,536 one-time keys) per operator, from
  `han0110/threshold-lean-xmss`.
- "What we ask of Ethereum" (Section 7), with status as Obol records it on 7 December:
  1. Dense leaf allocation, one leaf per signature made: "verifiers no longer check leaves, and signers choose them" in
     the `pq` branch (granted). About 1.3 trees' worth of one-time keys per key per year, against about 322 for the old
     8 leaves per slot.
  2. Pruned keys (unused leaves arbitrary): granted, "a 3-year DV key is ~165-330 GB of MPC per operator, not 2^32
     leaves".
  3. A path to a new key (rotation): open; under PQ-Gasper an operator change or key expiry means a new validator plus
     consolidation, "~$300-450 per key in forgone rewards".
  4. Leaf-protection rules that fit threshold signers (consensus-specs #5964 and #5951): open.
  5. An ERC for DV leaf allocation: Obol's to write.
- Cost table for a 3-of-4 cluster with 150 keys, MPC upload per node: two layers, leaves per duty, finality every
  6.4 min: 2-4 Mbps; every 12 s: 61-122 Mbps; "8 fixed leaves per slot (the `pq` branch today)": 490-980 Mbps. EIP-7870's
  attester node has about 10 Mbps upload to spare. Single layer at height 32 with a pruned 3-year range: the key's
  next period must be built before it registers. "Faster finality is the cost driver"; "a bigger maximum balance is the
  lever".
- VRF tree: every leaf hashes a secret, so a threshold-built tree is MPC per leaf; the `pq` branch's one-leaf-per-slot
  tree would cost 0.6-3.9 TB per validator per node for 51 years; Obol plans to share the VRF seed among operators (no
  MPC, but any operator can predict openings).
- Registration timing: Obol expects the EIP-8483 contract "at least ~2 months, and possibly ~9 months" before the CL
  reads registrations; "EIP-8483 looks set to supersede EIP-8450".
- Where: Chapter 26 (after the PRAWNS sketch near line 727, a short section "distributed validators"), Chapter 41
  (registration window), Chapter 43, a new item under 43.2.7 or 43.2.4 (rotation and leaf rules for threshold signers).
- For the author: "Distributed validators survive the switch only if the protocol lets signers spend leaves densely,
  accepts pruned keys and offers a way to change keys; in December 2026 the `pq` branch has granted the first two."

### 3.6 Chapter 26 (stateless signatures): Bonsai

**Bonsai (`ZPQ-B2SB-160`), Valar Group, proposed for Zcash transparent outputs; page `bonsai.zakura.com` (also linked
as `bonsai.valargroup.dev`), repository `valargroup/bonsai` created 2026-12-01.** Status: Proposed ("The construction has
not had an independent cryptographic review"). Copies: `sources/raw/update-2026-12/ecosystem/bonsai.txt`,
`bonsai-README.md`.

| | Bonsai (README, version 0.4) | leanSPHINCS (stateless note §3.11) | SLH-DSA-SHA2-192s (FIPS 205) |
|---|---|---|---|
| Security target | 160 bits classical ("Hash width ... 160 bits") | (q+c)/2^127; about 64 quantum bits targeted | category 3 |
| Hash | BLAKE2s-256 and BLAKE2b-512 truncated to 20 bytes | Keccak-256 truncated to 16 bytes | SHA-256 / SHA-512 |
| FORS | 18 trees of height 10, zero grinding bits | k = 24, a = 10 | - |
| Hypertree | 3 layers, heights 16, 8, 8 from the top | 3 layers, 8/8/10 | - |
| One-time signature | WOTS+C, 53 chains of 7 steps, digit sum 232, no checksum chains | WOTS+C, 64 chains, w = 2 bits, T = 128 | WOTS+ with checksum |
| Public key | 40 B | 32 B | 48 B |
| Signature | 7,812 B | 7,740 B | 16,224 B |
| Lifetime at the target | about 2^21.48 (regular, pruned) and 2^28.78 (custody, unpruned) | 2^30 | 2^64 |

- Pruning: "A technique called hypertree pruning lets a wallet limit itself to fewer keys, giving faster key
  generation and signing at the expense of lifetime. It needs no change to the chain, and verifier costs stay the same."
  A hardware wallet prepares 512 one-time keys, a custody signer 65,536; both produce signatures for the same verifier.
- Ledger Nano S Plus: the page reports 90th-percentile signing 12.12 s (regular); the README (newer firmware) reports
  median key setup 9.56 s, median signing 8.38 s, p90 9.46 s. Verifier work "4.0x less than SHA2-192s".
- Why 160 bits: Bitcoin-mining-based estimate that $10 billion per year buys about 2^95.6 SHA-2 invocations; with a
  100,000-fold cost improvement and a $1 trillion yearly budget, about 2^118.9 per year, which leaves "128-bit security
  feeling unsatisfactory once a cryptanalytic buffer is considered".
- Its own comparison: "leanSPHINCS is built for Ethereum, where signatures are aggregated into one proof and never sent
  to the chain on their own. Zcash relays every signature, so signature size matters more"; leanSPHINCS is listed as
  "128-bit hashes. Below our security requirement" and "Tuned for aggregation".
- Bonsai is outside FIPS 205 (BLAKE2; WOTS+C). Like leanSPHINCS it takes WOTS+C from SPHINCS+C; unlike the SP 800-230
  draft it does not keep NIST's hash functions.
- Where: Chapter 26, Section 26.11.2 (the smaller stateless sets), a row in the size-against-lifetime table and one
  paragraph: a second chain chose a similar size at a higher security target by trading lifetime and using pruning.
- Date: the brief says "proposed on 3 December"; the sources read show a repository created on 1 December and do not
  show a date of proposal (Section 10).

### 3.7 Chapters 25 and 38 (lattice assumptions)

**Buterin, "Some non-consensus optimistic predictions on the future of FHE ... given recent lattice news",
ethresear.ch 26316, 2026-12-01.** Status: the post reports a result; the result itself was not read (Section 10). What
it says about the lattice results, quoted: "Yesterday, we saw some for now galactic, but nevertheless serious quantum
attacks on many types of lattice assumptions. Specifically, ring LWE, and its generalization module LWE, get hit, but
regular LWE remaind untouched. From the FHE perspective, all the efficient algos (BFV, CKKS...) are hit, but the
super-inefficient one (GSW) relies only on plain LWE." The link points to `github.com/anthropics/formal-math/tree/main/
lattices`. A reply (siriusthemaster) draws the KEM consequence: plain-LWE FrodoKEM as a second suite next to
ML-KEM-768 (FrodoKEM-640: 9,616-byte public keys, 9,752-byte ciphertexts). Buterin's short-term advice: "use
conservative algos over conservative params". ML-KEM and ML-DSA are module-LWE schemes, so the statement touches
Chapter 38's hybrid Noise and TLS handshakes (X25519MLKEM768) and ML-DSA peer identities, and Chapter 25's description of
lattice security. Hybrid handshakes stay secure against a classical attacker, and against a quantum attacker only as long
as the module-LWE attack stays "galactic". Where: Chapter 25 (Section near line 291), Chapter 38 (near line 201),
Chapter 43, Section 43.6.1/43.6.3.

### 3.8 Chapters 29, 30 and 43 (specifications)

**leanSpec archived; EthLib named as successor.** Status: fact. leanSpec commit `657c740` (2026-11-29, Thomas
Coratger, "docs: archive the repository and point to EthLib (#1215)") adds to the README: "This repository is archived
and no longer maintained. The Lean Ethereum specifications continue in [EthLib](https://github.com/ethereum/EthLib),
the Lean 4 specification library of Ethereum. Please open new issues and pull requests there." GitHub reports
`leanEthereum/leanSpec` `archived: true`, last push 2026-11-29.

**What EthLib is.** `github.com/ethereum/EthLib`, language Lean, description "Formally verified Ethereum primitives,
written in Lean.", created 2024-08-26, default branch `master`, very active (pushes on 2026-12-07). README: "EthLib is
intended to be the shared home for Ethereum definitions and proofs ... Some of these primitives can also be used by
Ethereum clients via bindings." Layers: Base, Cryptography (Keccak, SHA-256, secp256k1, P-256, BN254, BLS12-381 with
validator key derivation, KZG, ...), Serialization (RLP, SSZ), Networking (ENR, Snappy, gossip topics and message IDs,
discv5, req/resp `ssz_snappy`, discv4, RLPx, devp2p), Execution, Consensus (beacon chain through Gloas, inclusion
lists, PTC, gossip, req/resp), Engine API. In the `master` tree on 2026-12-07 there are no lean-consensus (`lstar`,
3SF-mini) modules and, since 2026-12-04, no leanXMSS or leanSPHINCS modules: commits `ad4e2343` and `037d772f` removed
them because "The leanVM formalization ... now lives in leanEthereum/leanVM". So "continue in EthLib" does not mean the
`lstar` specification is in EthLib today (path listing only; Section 10).

**EthCLLib is a different thing.** ethresear.ch 26283 (Leo Lara, 2026-11-23) describes **EthCLLib**, the Lean 4
framework of the **Etheorem** project (`github.com/etheorem/etheorem`, started June 2026), in which the beacon-chain
forks Fulu, Gloas and Heze are written as diffs (`fork Gloas from Fulu`, `inherit`, overrides) and pass the pyspec
vectors; generic over preset, hash, BLS/KZG backend and effect monad; `CLUint64` faults like pyspec `uint64`; 19 spec
functions characterised and 58 touched of 625. It is not EthLib and is not connected to leanSpec. Do not conflate the
two. Status: Proposed (research framework). Where: Chapter 43, Section 43.10.4, one row; Chapter 3 or 7 if the book
mentions executable specifications.

**ERC/EIP references to EthLib now point at removed code.** EIP-8504's Magicians summary (2026-11-25) cites "the
current EthLib specification" of leanSPHINCS; PR #12616 cites "the Cryptography/Sphincs module of the ethereum/EthLib
repository at commit 03b7e4dd"; Obol notes "EIP-8450 is a Draft pinned to EthLib's Lean leanXMSS"; ERC-8519's VRF tree
follows EthLib. All four now reference modules removed from EthLib on 2026-12-04 (they remain at the pinned commits).
This answers the open question in `sources/notes/stateless-hash-signatures.md` line 758 ("whether the normative
reference is leanVM or EthLib"): as of 2026-12-07 the hash-based schemes live only in leanVM.

### 3.9 Chapter 10 (eth protocol): eth/76

**EIP-8518 "eth/76 - Aggregated Proof Propagation" (Magicians 30502, marchhill, 2026-11-26).** What changed since the
book: the pull request (#12713, retitled "eth/76 - Mempool Aggregation Transport") was **closed unmerged by its author
on 2026-11-30**; its companion #12712 (narrowing EIP-8437) was also closed. On 2026-12-01 the author opened PR #12784,
"Update EIP-8437: eth/75 aggregate-only propagation" ("Make EIP-8437 an aggregate-only mempool transport over eth/74.
Complete transactions use ordinary gossip; builder aggregation needs no wrapper messages"; branch name
`eip8518-aggregate-only`), and PR #12787, "Update EIP-8288: aggregate leanSPHINCS proof frames" (adapts EIP-8288 to the
merged EIP-8141 proof frames; "Blocks and mempool aggregates may strip those proofs to `[claim, proof_length]`"). The
only forum review (Zealynx, 2026-11-27) found that a held mode-0 wrapper lets a peer skip fetching a mode-1 aggregate
of the same transactions, so "the aggregate stops at the first peer that already had the direct witnesses". Status:
EIP-8518 Abandoned as a separate EIP (absorbed into open PR #12784, Proposed). EIP-8479 remains the only eth/76
candidate. Where: Chapter 10, Section 10.13 and its status box; Appendix C line 883; Chapter 43, Section 43.5.1.

### 3.10 Other items

- **EIP-8526 "SSZ Keccak Merkleization"** (Magicians 30554; Kissling, Adams, Choudhuri, Wedderburn; merged Draft
  2026-11-30). Status: Specified. A `hash` keyword on SSZ composite types (`Container(hash=Hasher.keccak256)`) so EL
  structures can use SSZ with Keccak-256; tree shape and generalized indices unchanged. Motivation cites "PQAI #1"
  (2026-11-24): EF researchers "recommend Keccak-256 for Ethereum's hash-based cryptography, and for SSZ once it is
  introduced on the execution layer". Review: the test vector never pads, and a proof's gindex does not say which hash
  each level uses. Where: Chapter 3 (SSZ), one paragraph.
- **ProbeLab, "Probing Ethereum nodes using Sonar"** (ethresear.ch 26268, srene, 2026-11-19). Status: a public tool in
  beta (not a protocol). Takes an ENR, peer ID or enode; looks the node up over discv5; dials every advertised address
  (IPv4/IPv6, TCP/QUIC separately); runs libp2p identify or the devp2p hello; for CL nodes exchanges Status and MetaData
  and compares `attnets`, `syncnets` and custody group count with the ENR; reads the node's discv5 routing table
  bucket by bucket and reports how many crawled nodes know it; checks beacon API and metrics ports (for example 5052 and
  5054 for Lighthouse, 4000 gRPC for Prysm). ProbeLab crawls discv5 every two hours. Single vantage point. Where:
  Chapter 24, Section 24.8 (how the networks are measured), and Chapter 44 (laboratory) as a tool.
- **Ethlabs' position on Glamsterdam** (Magicians 30518, caspar, 2026-11-25). Recommends shipping Glamsterdam "as is",
  keeping EIP-8037; "Any change to the fork adds months at this point". Relevant to the book only through the Hegotá
  timing and through EIP-8141's state-gas budgets raised in the replies (EIP-1930 revived). Status: position. Where:
  Chapter 43, Section 43.12, at most one sentence.

## 4. Decision records

**D-1. Stateful leanXMSS, not stateless leanSPHINCS or lattices, for consensus signatures.**
- *Decision*: EIP-8530 uses XMSS (leanXMSS) with STARK aggregation.
- *Options*: lattice schemes; a hybrid of leanSPHINCS and leanXMSS; leanXMSS alone.
- *Why*: Traglia, Magicians 30592 #8: lattices excluded outright; "leanSPHINCS aggregates (with STARK proofs) were
  slower to produce & larger than leanXMSS. Dealing with a stateful signature scheme will be manageable."
- *Consequences*: key-state tooling becomes protocol-critical (ERC-8517 role and chain levels; ERC-8519 signing
  history; Obol's leaf-protection asks).
- *Status*: Specified (EIP-8530 Draft).

**D-2. How post-quantum transaction signatures enter EIP-8141.**
- *Decision*: on 2026-12-05 EIP-8141 merged inline `PROOF` frames with claim-only protocol verifiers (PR #12714).
- *Options*: A1 EIP-8504 dependency frames with segregated witnesses; A2 inline proof frames (chosen into the Draft);
  A3 extended signature list; A4 declarative claims with a versioned witness container (26304).
- *Why*: EIP-8141 rationale: proof frames "provide the same inputs without a second list and also cover bespoke
  signature schemes and proof systems such as STARKs". LambdaClass measured A2 with the smallest M1 and cumulative EL
  code churn and no CL or Engine API change in M1, but a transaction hash that changes when proofs are stripped in
  their prototype.
- *Consequences*: transaction identity across witness elision must be defined (26304 §5); EIP-8288 is being adapted
  (PR #12787); eth/75 is being reshaped (PR #12784).
- *Status*: Specified (Draft); none scheduled.

**D-3. How an EOA retires its ECDSA key in Hegotá.**
- *Decision being debated*: SETCODEFROM (EIP-8298) or set-key (PR #12803) in Hegotá.
- *Options*: SETCODEFROM (account becomes a contract); set-key (protocol default code with a stored key); EIP-7851
  extension (closed by its author 2026-12-05); none, plus EIP-8151 for `ecrecover`.
- *Why*: Pérez (26356): set-key is "the simplest thing on the table, and the fastest to implement and ship inside
  frames", but leaves "a wallet in the client, and a pointer that stays" and "another generation of legacy accounts"
  (Ben Adams). Sahay (26358) measured that either road leaves most permit tokens accepting the old key unless EIP-8151
  ships, and that EIP-8151 then removes the permit path for 344 tokens.
- *Status*: Proposed (both); EIP-8151 and EIP-8298 Considered for Inclusion (book, ACDE #247).

**D-4. Tight or cheap PQ-DAS commitment.**
- *Decision being debated*: keep the one-SNARK LeanDA scheme (proved bound vacuous near 2^85 queries) or add a second
  SNARK for a near-128-bit bound (26285).
- *Status*: Proposed; "depends on how big the efficiency impact would be" (Wagner).

## 5. Numbers worth quoting

| Number | What | Source |
|---|---|---|
| Q ≈ 2^85.3 | where the original LeanDA code-binding bound becomes vacuous with a 128-bit hash | ethresear.ch 26285 |
| 383-385 / 270 | leanSPHINCS transfers per 200M-gas block without aggregation (A1-A3 / A4) | ethresear.ch 26304 |
| 2,989-3,591 | transfers per block with builder aggregation (A1, A3, A4), building 7.6-9.3 s | 26304 |
| ~400 signatures/s | leanVM prover rate on a Ryzen 9 9950X3D; 256 in 1 s, 512 in 2 s | 26304 |
| 27.26 MiB | peer-form bytes of the transactions in one 1.02 MiB aggregated A1 block | 26304 |
| 13,200 gas | `LEANSPHINCS_VERIFIER` (515 permutations x 25.5 gas, rounded) | EIP-8141 at master, 2026-12-07 |
| 42.88 Mbit/s | 16 ILs with recursive proofs in a 1 s window | ethresear.ch 26292 |
| 1,892,706 B | largest valid 60M-gas block under Glamsterdam pricing | ethresear.ch 26281 |
| 266M / 339M gas | gas limits at which the 8 MiB EL / 10 MiB CL limits can break (Glamsterdam / +EIP-8131) | 26281 |
| 74-79 % vs 2-12 % | share of nodes holding a 1-4 MiB payload by the 3 s deadline on 6 s slots, pre-seeded vs sent at reveal | ethresear.ch 26264 #5 |
| 359 of 406 | permit tokens accepting ECDSA from an account with code ($96.2B) | ethresear.ch 26358 |
| 812,127 gas | one SLH-DSA-SHA2-128s verification in Solidity (glaux) | ethresear.ch 26347 |
| 190 KB, 38 ms, 111 s | seed proof size, verification, median proving time | arXiv 2611.25663 |
| 29.4 / 235 days | migration of 4.45M accounts by enrollment / by post-retirement recovery | arXiv 2611.25663 |
| 79-229 % | ledger growth had histories used Falcon-512 | arXiv 2611.34229 |
| 490-980 Mbps vs 2-4 Mbps | DV MPC upload per node, 150 keys, `pq` branch 8 leaves per slot vs dense leaves at today's finality | Obol pqdv README |
| 7,812 B, 160 bits, 2^21.48 | Bonsai signature, target, regular-key lifetime | Bonsai README |

## 6. Stale statements in the book

Line numbers as of 2026-12-07.

| File, line | Statement now | What it must say |
|---|---|---|
| `book/40-pq-data-availability.md` 257-262 | Wagner's Lean proof shows the scheme is position- and code-binding (limits: abstract scheme, last step unformalised) | Add: the proved bound has a square-root loss and is vacuous at about 2^85.3 queries for a 128-bit hash; Wagner's 24 November variant (26285) adds a second SNARK hashed into the challenge and proves a bound close to 128 bits in Lean, at the cost of a second SNARK |
| `book/40-pq-data-availability.md` 769-770 | status box: "machine-checked security proof of the abstract scheme" | add "(loose bound; a tighter variant was proposed on 2026-11-24, ethresear.ch 26285)" |
| `book/43-open-problems.md` 527 | "Security analysis: the formal proof covers the abstract scheme, not the recursion path or an implementation" | add the bound's looseness and the two-SNARK proposal as a position |
| `book/29-lean-consensus.md` 40-50 | leanSpec "defines the protocol"; "The leanSpec `main` branch has not changed since 2 September 2026; nobody has said whether this freeze is permanent" | leanSpec was archived on 2026-11-29 (commit `657c740`); its README points to EthLib (`ethereum/EthLib`, Lean 4); as of 2026-12-07 EthLib holds no `lstar` modules, so the frozen leanSpec commit `0b7d33e` remains the last text of lean consensus |
| `book/30-lean-networking.md` 77-78 | "The specification is leanSpec ..., whose `main` branch has not changed since ..." | same correction: archived 2026-11-29 |
| `book/43-open-problems.md` 880 | Table 43.4: leanSpec "quiet since 2026-09-02" | "archived 2026-11-29; points to `github.com/ethereum/EthLib`"; add rows for EthLib (Lean primitives and beacon-chain definitions) and, if wanted, Etheorem (EthCLLib) |
| `book/43-open-problems.md` 185-186 | "one instance written into both leanSpec and the consensus-specs branches" | leanSpec is archived; the instance now has to be written into leanVM and the consensus-specs branches |
| `book/39-pq-transactions.md` 214-232 | Table 39.2: EIP-8141 signature schemes `0x0` `ARBITRARY` ... `0x3` `LEANSPHINCS` (PR #12616, 12,600 gas) | EIP-8141 (Draft, PR #12714 merged 2026-12-05) has no signature list; it has `PROOF` frames and protocol verifiers `SECP256K1_VERIFIER` 0x81a1 (3,000), `P256_VERIFIER` 0x81a2 (6,900), `LEANSPHINCS_VERIFIER` 0x81a3 (13,200 gas), plus `HASCLAIM`; addresses provisional |
| `book/39-pq-transactions.md` 34, 95, 103, 221, 331, 435, 1040 | leanSPHINCS "PR #12616", 12,600 gas, "open pull request (Proposed)" | the scheme is now in EIP-8141's Draft text as `LEANSPHINCS_VERIFIER` at 13,200 gas (Specified); PR #12616 is still open but targets the removed list |
| `book/39-pq-transactions.md` 287-290, 842-843 | choice between PR #12616 and PR #12668 (`ARBITRARY`) | `ARBITRARY` no longer exists in EIP-8141; the equivalent is a contract verifier in a proof frame (pure context) |
| `book/39-pq-transactions.md` 302 | "an open pull request (#12600) proposes a permanent opt-out from delegation" | merged 2026-11-27 as EIP-8476 (Draft); add set-key (PR #12803) and the closed EIP-7851 extension (PR #12797) |
| `book/43-open-problems.md` 575-578 | "Scheme" item: PR #12616 vs PR #12668, `MAX_VERIFY_GAS` | rewrite from the merged proof frames; the open question is now inline versus segregated witnesses and transaction identity (26304) |
| `book/10-eth-protocol.md` 963-972, 987-989, 1118, 3953-3954 | PR #12712 "would narrow EIP-8437"; "eth/76: claimed twice", EIP-8518 (PR #12713) a candidate | both PRs closed 2026-11-30; EIP-8518's content moved into open PR #12784 (EIP-8437 as aggregate-only eth/75); EIP-8479 is the only eth/76 candidate |
| `book/C-message-catalogues.md` 883 | "a provisional eth/76 that EIP-8518 (unmerged pull request #12713) also claims" | PR #12713 closed 2026-11-30 |
| `book/43-open-problems.md` 565-572 | wire protocol chain eth/73 to eth/76 | update as above (PR #12784, #12787) |
| `book/43-open-problems.md` 191-207 (43.2.5) | size of the validator set as an open problem | add: a written proposal now exists for PQ-DC, the finality participation cap (EIPs PR #12809, 2026-12-04, Proposed) |
| `book/43-open-problems.md` 251-255 | key registry: EIP-8483; open items | add EIP-8530 (Draft, 2026-12-03) as the specification that consumes EIP-8483 registrations; preregistration "must" be used to avoid deposit front-running but is not mandatory yet (Traglia, 30592 #5) |
| `book/41-migration.md` 672 | "the front-running TODO" | the EIP-8530 discussion (30592 #2, #5) confirms the hole and proposes mandatory preregistration or a refund via EIP-8365; still open |
| `book/31-roads-to-pq-finality.md` 265 and the PQ-Gasper description | the `pq` branch without an EIP number | name EIP-8530 "Post-Quantum Consensus Signatures" (Draft, 2026-12-03) as the EIP form of the `pq` branch |
| `book/26-hash-based-signatures.md` 2356 | open item "distributed validators" | add Obol's pqdv analysis: PRAWNS threshold signing works; key generation needs MPC; dense leaves and pruned keys granted in the `pq` branch; rotation and threshold-friendly leaf rules open |
| `book/25-the-quantum-threat.md` 291-294 | lattice schemes "are built on mathematical problems for which no quantum algorithm like Shor's is known" | add: on 30 November 2026 quantum attacks on ring-LWE and module-LWE were reported, "for now galactic" (Buterin, ethresear.ch 26316); plain LWE untouched; ML-KEM and ML-DSA are module-LWE. Verify the underlying result before writing (Section 10) |
| `book/38-pq-channels-and-identity.md` 201 | "If a classical attack on it appeared, a pure ML-KEM handshake would ..." | add the reported (galactic) quantum attack on module-LWE and the argument for hybrids and suite agility (FrodoKEM as a plain-LWE backup) |
| `book/43-open-problems.md` 249-250 | FOCIL in Hegotá "contested" | add Song's positions (26292, 30522): FOCIL with leanXMSS fits; ILs with recursive proofs need a one-slot enforcement delay or 8 includers |
| `book/16-the-slot-as-a-schedule.md` 259 | 10 MiB gossip cap and EIP-7934 | add 26281: the Gloas envelope (with BAL and requests) is limited only by 10 MiB; with EIP-8131 alone the CL limit breaks first (339M gas); proposed `MAX_GAS_LIMIT` and an envelope bound derived from the bid's gas limit |
| `book/B-timeline.md` (after line 348) | ends at 2026-11-18 for these tracks | add the dated rows of Section 2 that the chapters adopt |

## 7. Open questions

- Will EIP-8504 be withdrawn, rebased on the merged proof frames, or kept as the dependency-declaration path of EIP-8288
  (PR #12787 adapts 8288 to proof frames instead)? No source says yet.
- Which design retires EOA keys in Hegotá (SETCODEFROM, set-key, or neither), and does EIP-8151 ship with it? The
  testing call of 7 December had an item on removing non-PQ EIPs from the EL devnet (26356); its outcome is not read.
- Is preregistration mandatory after the EIP-8530 fork, and do registered validators get the same withdrawability floor
  as unregistered ones (30592 #5, #9)?
- Where will the lean-consensus (`lstar`) text live now that leanSpec is archived and EthLib has no such modules?
- Does EIP-8479 adopt Wagner's two-SNARK construction, and what does the second SNARK cost inside leanVM?
- How serious are the reported ring/module-LWE quantum attacks, and do the hybrid-KEM drafts for libp2p Noise and RLPx
  add a plain-LWE suite?
- Will the `pq` branch adopt a VRF-tree definition that matches ERC-8519/EthLib, and threshold-friendly leaf rules
  (#5964, #5951)?

## 8. Terms (new ones only)

- **Proof frame** - an EIP-8141 frame of mode `PROOF` that asserts a claim `(verifier, key, msg)` and carries the
  proof only its verifier reads.
- **Protocol verifier** - a reserved claim-only address whose verification clients run natively (secp256k1, P-256,
  leanSPHINCS in EIP-8141).
- **`HASCLAIM`** - EIP-8141 opcode `0xb4` that tests whether the transaction proved a given claim.
- **Set-key / keyed account** - PR #12803: an EOA stores a key ID and a 23-byte default-code indicator, so the protocol's
  default code authenticates it with that key instead of ECDSA.
- **Code-binding** (already in Chapter 40) - see there; new here: **code checker**, the probabilistic Reed-Solomon
  membership test whose challenge is derived by Fiat-Shamir.
- **Pre-seeding** - sending the encrypted payload before the builder's reveal, so the reveal is only a key.
- **Dense leaf allocation** - a stateful-signature signer uses leaves in order, one per signature, instead of a fixed
  leaf per slot.
- **Pruned key** - a hash-based key built over a chosen range of leaves (XMSS) or a slice of the top tree (Bonsai's
  hypertree pruning); unused parts are arbitrary, verifiers unchanged.
- **PRAWNS** - threshold hash-based signing from threshold PRFs (ePrint 2026/2142); output is a standard signature.
- **Finality set** - in the finality participation cap proposal, the largest-balance validators that cast finality
  votes.
- **Quantum recoverability** - guaranteeing that owners can recover classically secured funds after a CRQC appears,
  through a statement proved under a post-quantum proof system.

## 9. Sources

Forum posts (copies under `sources/raw/update-2026-12/forums/`, file names `ethresear-<id>.md`, `magicians-<id>.md`):

- https://ethresear.ch/t/26285 - Wagner, PQ-DAS with improved provable security, 2026-11-24 - the tighter bound.
- https://ethresear.ch/t/26292 - Song, FOCIL and Ethereum's PQ transition, 2026-11-25 - IL bandwidth tables.
- https://ethresear.ch/t/26304 - ilitteri (LambdaClass), Paths to PQ execution in Hegotá, 2026-11-27 - four designs measured.
- https://ethresear.ch/t/26356 - CPerezz, faster path to PQ-EL key rotation, 2026-12-06 - set-key versus SETCODEFROM.
- https://ethresear.ch/t/26347 - bernalli, standalone SLH-DSA verifier, 2026-12-05 - gas and transport limits.
- https://ethresear.ch/t/26358 - VanshSahay, in-place migration leaves ECDSA alive, 2026-12-06 - permit measurement.
- https://ethresear.ch/t/26324 - dhsorens and dmpierre, Quantum Recoverability in Lean, 2026-12-02/03.
- https://ethresear.ch/t/26316 - vbuterin, FHE predictions given lattice news, 2026-12-01 - the lattice statement.
- https://ethresear.ch/t/26264 - cskiraly, Reveal a key, not a payload, 2026-11-18 - pre-seeding with data.
- https://ethresear.ch/t/26268 - srene (ProbeLab), Sonar, 2026-11-19 - node probe.
- https://ethresear.ch/t/26281 - Nero_eth, What's a block, 2026-11-22 - worst-case sizes.
- https://ethresear.ch/t/26283 - leolara, EthCLLib, 2026-11-23 - Etheorem framework.
- https://ethereum-magicians.org/t/30592 (EIP-8530), 30448 (EIP-8504), 30502 (EIP-8518), 30430 (eth/74), 30554
  (EIP-8526), 30516 (ERC-8517), 30525 (ERC-8519), 30603 (EIP-8531), 30606 (finality participation cap), 30620
  (EIP-8800), 30621 (ERC-8801), 30626 (ERC-8810), 30522 (pipeline), 30518 (Ethlabs on Glamsterdam).

Specs, EIPs and pull requests:

- EIP-8530 at EIPs `master` (copy `sources/raw/update-2026-12/ecosystem/eip-8530.md`).
- EIP-8141 at EIPs `master` on 2026-12-07 (copy `.../ecosystem/eip-8141-2026-12-07.md`); PR #12714 merged 2026-12-05.
- EIP-8526, ERC-8517 at their repositories' `master`.
- EIPs PRs #12672 (8504, open), #12713 (8518, closed 2026-11-30), #12712 (closed), #12784 and #12787 (open, 2026-12-01),
  #12803 (set-key, open), #12797 (closed 2026-12-05), #12600 (merged 2026-11-27 as EIP-8476), #12616 and #12668 (open),
  #12706 (pre-seeding, open), #12807 and #12809 (open), #12686 (open) - state read with `gh pr view` on 2026-12-07.

Repositories:

- `sources/_clones/lean/leanSpec`, tag `upd-new` = `657c740` (2026-11-29) - the archive notice.
- https://github.com/ethereum/EthLib (`master`, README copy `.../ecosystem/ethlib-README.md`; commits `ad4e2343`,
  `037d772f` of 2026-12-04; tree listing via GitHub API).
- https://github.com/ObolNetwork/pqdv, README at `ea41e3d7` (copy `.../ecosystem/obol-pqdv-README.md`).
- https://github.com/valargroup/bonsai, README (copy `.../ecosystem/bonsai-README.md`).
- https://github.com/lambdaclass/pq-hegota-comparison (not cloned; numbers from the forum post).

Other pages (URL, date, quotations only):

- https://bonsai.zakura.com/ - read 2026-12-07, text extract `.../ecosystem/bonsai.txt`. "Bonsai is a 160-bit secure
  SPHINCS variant whose parameters are chosen jointly for blockchain use"; "Signature size 7,812 bytes".
- https://arxiv.org/abs/2611.25663 - abstract via arXiv API, read 2026-12-07 (`.../ecosystem/arxiv-2611.25663.txt`).
- https://arxiv.org/abs/2611.34229 - abstract via arXiv API, read 2026-12-07 (`.../ecosystem/arxiv-2611.34229.txt`).

## 10. Not verified

- The lattice result behind 26316 (`github.com/anthropics/formal-math/tree/main/lattices`) was not read; everything in
  Section 3.7 rests on Buterin's description and one reply. Do not state the attack's complexity or scope beyond his
  words.
- Bonsai's date of proposal (3 December in the brief) is not shown by the page or README; the repository was created on
  2026-12-01. The page and the README give different Ledger timings (page: p90 12.12 s; README: p90 9.46 s, newer
  firmware); the page's tables are rendered by script and were not all read.
- EthLib contents were checked by path names in the GitHub tree (no `lstar`, `xmss`, `sphincs` paths), not by reading
  files. Whether lean consensus will be added to EthLib is not stated anywhere.
- The arXiv items were read as abstracts only; their claims are the authors'. The identifier format 2611.34229 has a
  five-digit sequence number, as arXiv returns it.
- Obol's statements about the `pq` branch (dense leaves, pruned keys, pq-devnet-1 since 2026-11-27) were not checked
  against the branch itself here; the separate leanXMSS note covers the branch at `67c1688`.
- Status of EIP-8800 and ERCs 8801-8804, 8810 in the repositories: no merged file found on 2026-12-07 (EIPs and ERCs
  `master` return 404); the pull request numbers were not looked up.
- 26324: Discourse shows the first post at 2026-12-03 10:18 UTC and replies from 2026-12-02 (the first post was
  probably edited); the brief's 2 December is taken as the creation date.
- 26304's numbers come from prototypes on one client and one host, with each alternative's provisional gas schedule;
  the authors state an independent reproduction is outstanding.

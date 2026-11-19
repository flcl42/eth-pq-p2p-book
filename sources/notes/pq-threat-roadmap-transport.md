# The quantum threat to Ethereum and the PQ migration outside consensus signatures

## 1. Scope

Covers: what a quantum computer breaks in Ethereum and what it only weakens; the EF post-quantum roadmap as of
November 2026 (pq.ethereum.org, strawmap.org, forkcast PQ call series, all PQ-related EIPs and open EIP PRs);
transport security and node identity (RLPx, discv4/discv5, ENR, libp2p Noise/TLS/QUIC); PQ transaction signatures and
accounts (frame transactions, leanSPHINCS, precompile proposals, in-mempool STARK aggregation and its networking cost);
data availability (KZG replacement, LeanDA / PQ PeerDAS); network-layer privacy only briefly. Consensus signatures
(leanXMSS, aggregation, PQ key registry) are covered elsewhere and appear only as context.
Research date: 2026-11-18. Primary copies are under `sources/raw/pq-transport/` (abbreviated `raw/` below).

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2018-07-24 | "Default post-quantum signature scheme?" thread (early ethresear.ch discussion) | https://ethresear.ch/t/2665 |
| 2023-07-03 | EIP-7619 Falcon-512 precompile created (first PQ precompile EIP) | raw/eips/eip-7619.md |
| 2024-03-09 | Vitalik, "How to hard-fork to save most users' funds in a quantum emergency" | https://ethresear.ch/t/18901 , raw/er_18901.md |
| 2024-12-18/19 | "So you wanna Post-Quantum Ethereum transaction signature" (Sanso); "Tasklist for post-quantum ETH" | https://ethresear.ch/t/21291 , https://ethresear.ch/t/21296 |
| 2025-01-20 | "Falcon as an Ethereum Transaction Signature: the Good, the Bad, and the Gnarly" | https://ethresear.ch/t/21512 |
| 2025-02-12 | EIP-7885 NTT precompile created | raw/eips/eip-7885.md |
| 2025-02-17/18 | "Post quantum TXs in The Verge" (detached signatures, adria0); "The road to PQ tx is paved with AA" | https://ethresear.ch/t/21763 , https://ethresear.ch/t/21783 |
| 2025-04-12 | EIP-7932 Secondary Signature Algorithms created | raw/eips/eip-7932.md |
| 2025-04-22 | PSE blog "Towards a Quantum-Safe P2P for Ethereum" (first EF-adjacent survey of PQ P2P) | raw/pse_towards_a_quantum-safe_p2p_for_ethereum.md |
| 2025-10-15/17 | EIP-8051 (ML-DSA) and EIP-8052 (Falcon) precompiles created | raw/eips/eip-8051.md, eip-8052.md |
| 2025-12-18 | EIPs PR #10660 merged: EIP-7619 and EIP-8051 added to Glamsterdam meta (EIP-7773) as proposed; they are absent from the current EIP-7773 text | https://github.com/ethereum/EIPs/pull/10660 |
| Jan 2026 | Strawmap originates at an EF workshop; EF PQ team (Protocol cluster) maintains pq.ethereum.org | `_work/pqt/strawmap.txt` (FAQ), raw/pq-ethereum-org.txt |
| 2026-01-12 | Vitalik, "Recursive-STARK-based bandwidth-efficient mempool" | https://ethresear.ch/t/23838 , raw/er_23838.md |
| 2026-01-29 | EIP-8141 Frame Transaction created | raw/eips/eip-8141.md |
| 2026-02-04 | PQTS (Post Quantum Transaction Signatures) breakout series starts (#1) | raw/calls/forkcast_pqts_tldr_digest.md |
| 2026-03-17 | Tectonic Labs, "Exploring Signature-Free Post-Quantum RLPx Handshake" | https://ethresear.ch/t/24413 , raw/er_24413_pq_rlpx_handshake.md |
| 2026-04-15 | PQTS #6: frame transactions no longer Hegotá headliner (later reversed to SFI) | pqts digest |
| 2026-05-13 | PQTS #8: EL and CL will use different PQ schemes (CL stateful XMSS, EL stateless SPHINCS-type) | pqts digest |
| 2026-06-03 | EIP-8288 In-mempool signature and proof aggregation (Buterin, Coratger) | raw/eips/eip-8288.md |
| 2026-06-14 | libp2p/specs#723 and rust-libp2p#6481: hybrid PQ Noise handshake proposal | raw/libp2p/ |
| 2026-06-27 | pq.ethereum.org "Last updated" date | raw/pq-ethereum-org.txt |
| 2026-07-27 | rust-libp2p PR #6568 merged (kamilsa): AWS-LC crypto provider, PQ key exchange for TLS/QUIC | raw/libp2p/rust-libp2p-pr-6568-awslc-pq-kex.md |
| 2026-08-06 | ethresear.ch "LeanDA: Design and Benchmark" | https://ethresear.ch/t/25642 , raw/er_25642.md |
| 2026-08-19 | PQTS #13: "community sentiment ... moved away from lattice-based schemes and precompiles toward hash-based (stateless)" | pqts digest |
| 2026-08-27 | ACDE #244: EIP-8141 Frames Scheduled for Inclusion (SFI) in Hegotá | forkcast acde/2026-08-27_244 tldr |
| 2026-09-02 | PQTS #14: "Lean SPHINCS chosen as PQ replacement for ECDSA; no cryptographic precompiles will be shipped" | pqts digest |
| 2026-09-26 | EIP-8425 Quantum Freeze and Account Recovery merged as Draft | raw/eips/eip-8425.md |
| 2026-10-06 | Glamsterdam activated on Sepolia (Hoodi 2026-10-26; mainnet not yet scheduled) | EIP-7773 activation table |
| 2026-10-08 | ACDE #247: EIP-8355 ML-DSA precompile Declined for Inclusion (DFI) in Hegotá; EIP-8151 + EIP-8298 CFI as "PQ EOA migration path" | forkcast acde/2026-10-08_247 |
| 2026-10-10..12 | 2nd PQ Research Workshop, Cambridge (sig.golf, leanSPHINCS, leanDA talks) | raw/pq-ethereum-org-cambridge.txt |
| 2026-10-28 | PQTS #17: daisugi testnet v0.3 – one tx with a STARK over 20 SPHINCS signatures under EIP-8288 | pqts digest |
| 2026-11-01 | EIPs PR #12604 "Post-Quantum PeerDAS and Variable-Size Blobs" opened (frisitano) | https://github.com/ethereum/EIPs/pull/12604 |
| 2026-11-02 | strawmap.org drawing updated (PQ items in Hegotá, I*, J*) | raw/strawmap-2026-11-02.png |
| 2026-11-04 | EIPs PR #12616 adds `LEANSPHINCS` (scheme 0x3, 7,740-byte signature, 12,600 gas) to EIP-8141 | https://github.com/ethereum/EIPs/pull/12616 |
| 2026-11-12 | ACDC #191: PQ declared the collective focus; "~80% of CL network already uses hybrid key exchange via go-libp2p"; Felix (Geth) working on EL networking PQ; EIP-8483 PQ material registration PFI for Hegotá | forkcast acdc/2026-11-12_191 |
| 2026-11-17 | PQ-CL Breakout #1 | raw/calls/forkcast_pqcl_tldr_digest.md |
| 2026-11-18 | Kiraly, "EIP-8288: the networking side of recursive aggregation" (simulations) | https://ethresear.ch/t/26263 , raw/er_26263.md |

## 3. How it works

### 3.1 The threat in plain terms

**Shor's algorithm** finds the period of a function in polynomial time on a fault-tolerant quantum computer. That solves
integer factoring (RSA) and discrete logarithms in any group, including elliptic-curve groups. Every public-key primitive
whose security is "hard to get the secret from the public value" over a group therefore breaks completely: from a public
key the attacker computes the private key. **Grover's algorithm** gives only a quadratic speed-up for unstructured search:
a 2^n brute force becomes ~2^(n/2) quantum steps, and those steps are sequential and hard to parallelise. Hash functions
and symmetric ciphers are therefore weakened, not broken; doubling security margins is the standard response. The PSE survey
summarises: EC is "Broken" (ECIES, ECDH AKE, pairings, BLS aggregation, KZG, Groth16), hashes "Diminished — hash sizes must
be doubled (per Grover)" (raw/pse_towards_a_quantum-safe_p2p_for_ethereum.md, 2025-04-22).

**What breaks in Ethereum (Shor):**

| Primitive | Where used | Effect of a CRQC |
|---|---|---|
| ECDSA over secp256k1 | EOA transactions, `ecrecover` (0x01), EIP-7702 authorisations | Private key recoverable from any revealed public key (every EOA that has sent a tx). The address `keccak(pub)[12:]` stays hiding until the first signature (raw/er_18901.md) |
| BLS12-381 signatures | validator attestations and blocks, deposits, `0x00` withdrawal credentials, RANDAO reveal | Validator key recovery; RANDAO predictability (EIP-8321: "a quantum computer can recover a validator's key and predict its future reveals") |
| KZG over BLS12-381 | EIP-4844 blob commitments, PeerDAS cell proofs | Binding rests on elliptic-curve assumptions plus a trusted setup; a CRQC breaks them, so cell proofs and DAS soundness fail (EIP-8479 draft motivation, raw/eip-pr-12604-pq-peerdas.diff) |
| secp256k1 ECDH / ECIES | RLPx handshake (devp2p `rlpx.md`), discv5 handshake | Session keys derivable from recorded handshakes (retroactive decryption) and node impersonation |
| secp256k1 ECDSA node identity | discv4 packet signatures, ENR `v4` identity scheme signature, discv5 `id-signature` | Forged ENRs and discovery packets under any node ID |
| X25519 + identity signatures | libp2p Noise XX (CL), libp2p TLS 1.3 (QUIC) | Recorded sessions decryptable unless a hybrid KEM is used; peer identity forgeable |
| BN254 pairings | Groth16/PLONK verifiers of rollups and privacy apps | Proof forgery |

**What only weakens (Grover):** Keccak-256/SHA-256 (preimage ~2^128 quantum work), AES and ChaCha20 session ciphers
(RLPx uses AES-256-CTR, Noise uses ChaCha20-Poly1305, both 256-bit keys). Hash-based schemes (XMSS, SPHINCS+, FORS, WOTS,
Merkle commitments, STARK/WHIR/FRI proofs) are the basis of the strawmap north star "post quantum L1: centuries-long
cryptographic security, via hash-based schemes" (`sources/_work/pqt/strawmap.txt`).

**Two different threats:**
- *Harvest now, decrypt later (HNDL)* — confidentiality. An adversary records encrypted traffic today and decrypts it once a
  CRQC exists. pq.ethereum.org FAQ: "In blockchains, this risk mainly affects confidentiality, not ownership ... recording
  transactions today does not enable retroactive theft of funds" (raw/pq-ethereum-org.txt). For the p2p layer the secrets are
  metadata: which peer first relayed which transaction, validator-to-IP linkage, subnet subscriptions. PSE (2025): forward
  secrecy "does not seem to be a problem at the P2P layer". libp2p/specs#723 (2026-06) takes the opposite engineering view:
  classical X25519 Noise sessions are "open to harvest-now-decrypt-later", so add a hybrid KEM now while keeping classical
  authentication, because authentication "cannot be broken retroactively" (raw/libp2p/specs-issue-723-hybrid-pq-noise.md).
- *Forgery* — authenticity. Requires a CRQC at the time of the attack; past signatures stay valid. Affects EOAs with exposed
  public keys, validators, node identities. pq.ethereum.org: "The realistic failure mode is stolen funds and impersonation,
  not rewriting finalized history."

**Risk ordering (EF PQ team, pq.ethereum.org FAQ):** (1) EOAs, (2) high-value operational keys (exchanges, bridges, custody
hot wallets), (3) governance and upgrade keys, (4) validator keys. Long-dormant exposure on Ethereum is "closer to 0.1%"
of supply (EF estimate) versus ~5% for Bitcoin's early address formats, which makes "do nothing" about abandoned coins more
viable on Ethereum.

**Resource estimates.**
- RSA-2048: Gidney, arXiv 2505.15917 (May 2025): "less than a week by a quantum computer with less than a million noisy
  qubits", assuming a square grid with nearest-neighbour connections, uniform gate error 0.1%, surface-code cycle 1 µs and
  control reaction time 10 µs; down from 20 million qubits / 8 hours in Gidney+Ekerå 2019. The savings come from approximate
  residue arithmetic, yoked surface codes and magic-state cultivation (raw/threat/gidney_2025_rsa2048_abs.txt).
- secp256k1 ECDLP-256: the Google Quantum AI whitepaper co-authored with EF (and Stanford) researchers, "Securing Elliptic
  Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations" (March 2026, linked from
  pq.ethereum.org) is reported to give two circuits: ≤1,200 logical qubits with 90M Toffoli gates, or ≤1,450 logical qubits
  with 70M Toffoli gates; under 500,000 physical qubits; about 9 minutes on a hypothetical fast-clock machine; ~20x fewer
  physical qubits than Litinski 2023 (~9M, photonic). **Snippet-only** (secondary coverage such as
  https://postquantum.com/security-pqc/google-quantum-bitcoin-ecdlp/); the PDF itself was not read (section 9).
- Elliptic curves need far fewer logical qubits than RSA of equal classical strength, which is why ECC, i.e. all of
  Ethereum's public-key cryptography, falls first.

**Timelines.**
- pq.ethereum.org FAQ (June 2026): "Most engineering roadmaps place cryptographic relevance in the early-to-mid 2030s";
  "Even if a cryptographically relevant machine is 8–12 years away, preparation must happen now"; "L1 protocol upgrades
  could be completed by 2029, with full execution-layer migration taking additional years beyond that."
- ACDC #191 (2026-11-12), Will Corcoran reporting on the Cambridge workshop: "a year ago ... widely held consensus amongst
  quantum experts was Q-Day would be here in 2032. 12 months later, consensus was 2029" (forkcast
  `acdc/2026-11-12_191/transcript_corrected.vtt`, ~00:24:38). A second-hand summary of sentiment, not a survey.
- Justin Drake: "at least a 10% chance" of secp256k1 key recovery from an exposed public key by 2032 (snippet-only, press
  coverage of the Google paper).
- NIST IR 8547 "Transition to Post-Quantum Cryptography Standards": initial public draft 2024-11-12, **final published
  2026-10-27**, citing Executive Order 14412 and OMB M-26-15 (raw/threat/nist_ir8547_final_page.txt). The draft's schedule
  (quantum-vulnerable algorithms at 112-bit security deprecated after 2030, all disallowed after 2035) was not re-checked
  against the final text (section 9).

**Vitalik's quantum-emergency hard fork** (ethresear.ch/t/18901, 2024-03-09; raw/er_18901.md). Most private keys are
themselves outputs of hashes (BIP-32 from a seed, brainwallet KDFs), and hashes survive. Proposed recovery fork:
1. revert all blocks after the first block where large-scale theft is clear;
2. disable traditional EOA transactions;
3. add a smart-contract-wallet transaction type (e.g. RIP-7560) if not already present;
4. add a tx type or opcode taking a STARK that proves knowledge of a private preimage `x`, a hash function id
   `1 <= i < k` from an approved list, and an address `A` with `keccak(priv_to_pub(hashes[i](x)))[12:] = A`; the STARK's
   public input includes the hash of new validation code, which becomes the account's code.
Batch the STARKs as a STARK-of-STARKs because each user's `x` must stay private from the aggregator. The "proof of seed"
work in the PQTS calls (MPC-in-the-head / zkBoo on a Ledger, SP1 and "Flock" lifters) implements this idea (PQTS #1, #15).
EIP-8425 "Quantum Freeze and Account Recovery" (2026-09-26) formalises it: from `QUANTUM_FREEZE_TIME` secp256k1 sender
signatures and EIP-7702 ECDSA authorisations are invalid and the `ecRecover` precompile is removed; recovery via a
commitment registered before `SAFE_RECOVERY_TIME` or a proof of knowledge of the original seed; recovery "installs a
quantum-resistant wallet at the same account address"; algorithms TBD (raw/eips/eip-8425.md).

### 3.2 The roadmap as of November 2026

**Organisation.** pq.ethereum.org is "maintained by the Post-Quantum team within the Ethereum Foundation's Protocol
cluster" (last updated 2026-06-27). The site has two pages (`/`, `/cambridge/`; sitemap checked 2026-11-18) and no blog.
It lists leanSpec, leanSig, leanMultisig, the hash-based multi-signature paper (eprint 2025/055), the Google×EF ECC
whitepaper and three YouTube playlists ("PQ transaction signatures", "PQ interop", "lean Ethereum"). Its layer plans:
- Execution: "quantum-safe authentication through account abstraction, without a disruptive 'flag day'", "a vector math
  precompile", "gradual, opt-in migration". PQ sig precompiles (J*) → PQ transactions → PQ sig aggregation (M*).
- Consensus: leanXMSS + SNARK aggregation in leanVM. PQ key registry (I*) → PQ attestations + real-time CL proofs (L*) →
  full PQ consensus.
- Data: leanVM (L*) → PQ blobs (M*).

**strawmap.org (drawing updated 2026-11-02; raw/strawmap-2026-11-02.png).** Maintained by EF Architecture (Justin Drake,
Thomas Thiery, Toni Wahrstätter, Vitalik Buterin); seven forks by 2029 at "one fork every six months"; columns
Glamsterdam, Hegotá (2027), I* (2028), J* (2028-29), K* (2029), L* (2029-30), longer term. The north star "post quantum
L1 — hash-based" now sits in the **J*** column. PQ boxes and their links (extracted from the SVG export):
- Hegotá CL: "post quantum registrations" → ethresear.ch/t/25040 (PQ public key registry design space).
- Hegotá EL: "frame transactions" (SFI) → EIP-8141; "keyed nonces & recent roots" (CFI) → EIP-8250, EIP-8272.
- I* cross-layer: "leanVM PQ proofs" → github.com/leanEthereum/leanVM.
- I* EL: "leanSPHINCS PQ transactions" (EIP) → EIP-8288.
- J* CL headliner: "leanXMSS PQ attestations" → leanSpec `crypto/xmss`.
- J* DL headliner: "leanDA PQ sampling" → ethresear.ch/t/25642.
- J* EL headliner: "leanPCS frames" (EIP) → EIP-8288.
- L*: "ethp2p unification" → netspecs.ethp2p.dev; "real-time cl-asm proofs"; "remove blob transactions".
**Conflict:** pq.ethereum.org (June) has PQ sig precompiles in J* and PQ attestations in L*; the November strawmap has no
PQ precompile at all, leanSPHINCS transactions in I*, PQ attestations and leanDA in J*. The strawmap is newer and agrees
with the PQTS and ACDE decisions (no precompiles, hash-based). Treat pq.ethereum.org's fork table as stale.

**Fork status (EIP-8081 Hegotá meta, EIPs master of 2026-11-17).** Scheduled: EIP-7805 FOCIL, EIP-8141 Frame Transaction.
Considered: EIP-8151, EIP-8250, EIP-8272, EIP-8298, EIP-8077 and others. Proposed: EIP-8365, EIP-8205, EIP-8142 and others.
Declined: EIP-8355 (ML-DSA precompiles), EIP-8321 (Hash-Chain RANDAO), EIP-8182, EIP-8371. EIP-8483 (PQ material
registration; EIPs PR #12609, still open) was PFI'd at ACDC #191 after the proposal window had closed. Glamsterdam
(EIP-7773) contains no PQ item; it activated on Sepolia (epoch 353024, 2026-10-06) and Hoodi (epoch 132352, 2026-10-26);
mainnet TBD.

**forkcast.org call series related to PQ** (`sources/_clones/ethereum_forkcast/src/data/callSeries.ts`; digests in
raw/calls/):
- `pqts` "Post Quantum Transaction Signatures": 18 calls, 2026-02-04 (#1) to 2026-11-11 (#18), biweekly, run by Antonio
  Sanso; scope "execution layer only (transactions)". Per-call summary in 3.4.
- `pqi` "PQ Interop": lean-consensus client interop; forkcast has #28 (2026-02-25) to #49 (2026-07-29), weekly; devnets 3–5
  (recursive aggregation, aggregator hardware, subnets). Network items: "discv5 removed" from the lean spec during
  stabilisation (#40, 2026-05-20); 64-node sim "aggregation topic generating ~60 MB/slot per node due to GossipSub
  duplicates" and "Block propagation P95 ~2 s at 50 Mbps" (#43, 2026-06-10); DevNet-5 slot time to be raised because
  recursive aggregation during proposal is the bottleneck (#45, 2026-06-24).
- `pqcl` "PQ-CL Breakout": #1 on 2026-11-17: pre-registration authorised by withdrawal credentials only; unregistered BLS
  validators exited at the PQ fork; CL-gossiped voluntary exits replaced by EL execution requests "to avoid large XMSS
  signatures on P2P gossip stack"; "64 proofs on global topic (~6.25 MiB/slot)" is the main open bandwidth blocker; RANDAO
  (not a VRF) for aggregator selection.
- `p2p` "P2P Networking": 10 calls 2026-05-20 to 2026-10-21. PQ appears as motivation in #9 (2026-10-07): "post-quantum ENR
  growth motivates moving away from full-network crawl assumption" (topic-based discv5 service discovery).
- `aa` "Frame Transaction Breakout" (2026-04-22..09-01) and `etm` "Encrypt The Mempool" touch PQ indirectly.
- ACD calls: ACDE #244 (2026-08-27) EIP-8141 SFI for Hegotá; ACDE #247 (2026-10-08) EIP-8355 DFI ("no consensus on lattice
  schemes; zkEVM cost concerns; hash-based approach preferred") and EIP-8151 + EIP-8298 CFI as the "PQ EOA migration path";
  ACDC #191 (2026-11-12): PQ as collective focus after Glamsterdam, "BLS decoupled Consensus declared dead", LeanVM
  production-readiness target January 2027 with audits from 2027-02-01, EIP-8198 Quick Slots withdrawn "to prioritize PQ".

### 3.3 Transport security and node identity

**Today's handshakes (classical).**
- *RLPx* (devp2p `rlpx.md`, EIP-8 framing): `auth = auth-size || ecies.encrypt(recipient-pubk, auth-body || auth-padding)`;
  `auth-body = [sig (65), initiator-pubk (64), initiator-nonce (32), auth-vsn, ...]`; ECIES adds an ephemeral public key
  (65), IV (16) and MAC (32) = 113 bytes; padding is arbitrary (≥100 bytes recommended by EIP-8). `ack-body =
  [recipient-ephemeral-pubk (64), recipient-nonce (32), ack-vsn]`. Tectonic's figure counts auth 385–485 B, ack 312–412 B,
  total 697–897 B in 2 messages (1 RTT) (raw/er_24413_img/fig4_rlpx.png). Keys: `ephemeral-key = ecdh(e_i, e_r)`,
  `shared-secret = keccak256(ephemeral-key || keccak256(nonce || initiator-nonce))`, then `aes-secret`, `mac-secret`.
  Security properties per the post: forward secrecy yes; **initiator explicit** authentication (in devp2p `rlpx.md` the
  `sig` is made with the initiator's ephemeral key over `static-shared-secret ^ initiator-nonce`, binding static key,
  ephemeral key and nonce; the post's figure simplifies this to `ECDSA_sign(i_sk, keccak256(e_i_pk || nonce_i))`),
  **recipient only implicit** ("the initiator does not check whether the recipient was
  able to decrypt the initiator's ephemeral public key").
- *discv5* (raw/discord-discovery-sync/devp2p_discv5_discv5-wire.md): max packet 1280 bytes; handshake `authdata =
  src-id || sig-size || eph-key-size || id-signature || eph-pubkey || record`, `authdata-size = 34 + sig-size +
  eph-key-size + len(record)`, `sig-size = 64`, `eph-key-size = 33` for identity scheme "v4"; ENR max 300 bytes
  (EIP-778). Session keys from ECDH between the ephemeral key and the recipient's static key; the id-signature proves the
  initiator's static key.
- *discv4*: every packet `hash (32) || signature (65) || packet-type (1) || packet-data` signed with ECDSA
  (raw/er_24413_img/fig1or2_discv4_b.png).
- *libp2p Noise XX* (CL over TCP): `Noise_XX_25519_ChaChaPoly_SHA256`; three messages (1.5 RTT); identity is a separate
  secp256k1 key whose signature over the Noise static key travels in the handshake payload.
- *libp2p TLS 1.3 / QUIC* (CL over QUIC; lean clients): libp2p-specific self-signed certificate carrying the identity key
  and signature in an extension. Lean devnet0 spec: "Transport: QUIC on IPv4, secured by TLS 1.3 with `secp256k1`
  identities"; ENR MUST carry the 33-byte compressed `secp256k1` key and MAY carry a `quic` port
  (raw/discord-post-quantum/leanSpec/networking-devnet0-4b750f2.md).

**What is already PQ-hybrid (key exchange only).**
- go-libp2p's TLS (Go `crypto/tls`, TLS 1.3 minimum; `p2p/security/tls/crypto.go` sets no `CurvePreferences`) therefore
  inherits Go's default groups; rust-libp2p PR #6568 (kamilsa, merged 2026-07-31) states "go-libp2p's tls implementation
  advertises hybrid X25519MLKEM768 key exchange in client hello" and switches rust-libp2p's TLS/QUIC to rustls with the
  AWS-LC provider and `prefer-post-quantum`, "while keeping interoperability with X25519"
  (raw/libp2p/rust-libp2p-pr-6568-awslc-pq-kex.md).
- ACDC #191 (2026-11-12): Kamil Salakhiev: "on the CL side, basically, approximately 80% of the network already uses
  post-quantum TLS ... go-libp2p has ... hybrid key exchange already enabled, and in rust-libp2p, at least I submitted a
  pull request, I'm not sure if Lighthouse is using that." Felix (Geth): working on converting the EL networking layer;
  "it goes a bit beyond also just configuring the TLS differently ... node identities and ... discovery protocol"; priority
  lower than user accounts and validators. The 80% figure is an oral estimate; TCP+Noise connections are not hybrid, so it
  can only apply to QUIC/TLS connections from go-libp2p (Prysm) peers (section 9).
- Noise: libp2p/specs#723 (2026-06-14, royzah) proposes a separately negotiated protocol `/noise-mlkem768-hfs/0.1.0`
  with suite `Noise_XXhfs_25519+ML-KEM-768_ChaChaPoly_SHA256` (Noise "Hybrid Forward Secrecy": ML-KEM-768 mixed into the
  chaining key next to the X25519 DHs); identity payload and signature unchanged; advertised before `/noise` so mixed
  fleets fall back; open questions: protocol id, HFS token placement and KDF order with KATs, 768-only or 512/768/1024.
  Draft spec PR libp2p/specs#727. Reference implementation rust-libp2p#6481 (open, off-by-default `mlkem-hfs` feature,
  needs mcginty/snow#210). Its test pins "message A's size (1,216 bytes for hybrid, 32 for classical)". A reviewer notes
  that a competing construction (`clatter`'s `Noise_hybridXX...`) would not interoperate because the protocol name feeds
  the handshake hash (raw/libp2p/rust-libp2p-pr-6481-pq-noise.md).
- Nothing PQ exists in devp2p (RLPx, discv4, discv5, ENR) as of 2026-11-18 (devp2p clone; ACDC #191 statement by Felix).

**Why PQ identity is the hard part.** PQ signatures do not fit Ethereum's UDP discovery:
- ENR limit 300 bytes. Falcon-512 pk 897 + sig 666 ≈ 1.5 kB ("~1.4 KB; may exceed UDP frame limits", PSE); ML-DSA-44 pk
  1312 + sig 2420 = 3732 B; leanSPHINCS pk 32 B but signature 7,740 B (EIP-8141 PR #12616). None fits 300 B; none fits a
  1280-byte discv5 packet together with other content. A `NODES` response carries several ENRs and would overflow.
- PSE's drop-in estimates: discv5 handshake FN-DSA + ML-KEM "1.5 roundtrips (2.3 KB + 3.2 KB + 1.5 KB)"; RLPx "2 × FN-DSA +
  ML-KEM + 2 × ML-KEM ... ~20 KB additional overhead"; libp2p "Post-Quantum Noise (?)". Their conclusion: "Discv5 over UDP
  appears impractical due to oversized ENRs and fragmented handshakes"; "Transitioning to QUIC combined with a PQ-Noise
  approach ... appears promising as a replacement for RLPx"; they forked rust-libp2p to prefer a Kyber KEM and found KEM key
  exchange "does not significantly degrade communication"; authentication and node-ID generation "require further in-depth
  research but are not immediately urgent".
- P2P call #9 (2026-10-07): "post-quantum ENR growth motivates moving away from full-network crawl assumption".

**Tectonic Labs: signature-free PQ RLPx** (Santos and Ferrin, ethresear.ch/t/24413, 2026-03-17; figures in
raw/er_24413_img/). Idea: bind node identity to a KEM key, use KEMs for both key exchange and authentication, drop
signatures from the EL p2p layer.
- Node ID: `nodeId = Keccak512(ID-HASH-DOMAIN || pk_KEM)` (64 bytes, replacing `Keccak512(x || y)` of the secp256k1
  key); hashing keeps the ID small for UDP regardless of KEM.
- Discovery (discv4 as the example): replace the 65-byte signature by a hash commitment:
  `packet-header = hash (32) || nodeId (64) || packet-type (1)` = 97 bytes, `hash = Keccak256(nodeId || packet-type ||
  packet-data)`; ENRRequest/ENRResponse dropped. Discovery loses authentication ("Anyone can forge a discovery packet
  claiming any nodeId"); argued acceptable because Sybil IDs are already free and the RLPx handshake verifies that the
  peer owns the `nodeId` learned in discovery.
- KEM = X-Wing (X25519 + ML-KEM-768, eprint 2024/039): pk 1,216 B, ciphertext 1,120 B.
- **Protocol 1, implicit AKE (3 messages):** `init = r_pk` (1,216); `auth = i_pk || ctxt_i || nonce_i` (2,368);
  `ack = ctxt_r || nonce_r` (figure says 1,153; fields sum to 1,152); `ephemeral-key = k_i || k_r`; total 4,737 B.
  No forward secrecy (secrets encapsulated to long-term keys), implicit authentication only. One more round than RLPx
  because the initiator must first obtain the recipient's public key.
- **Protocol 2, explicit AKE (4 messages)** following NIST SP 800-227 Fig. 11: initiator generates an ephemeral KEM pair;
  `auth = i_pk || e_i_pk || ctxt_i || nonce_i`; recipient encapsulates to `i_pk` and to `e_i_pk`, sends
  `ack = ctxt_r || e_ctxt_r || tag_r || nonce_r` with `tag_r = HMAC-Keccak256(k_i, [i_id, r_id, r_pk, auth])`;
  `ephemeral-key = keccak256(k_i || k_r || e_k_r)`, then RLPx-style `shared-secret/aes-secret/mac-secret`; key
  confirmation `conf = tag_i = HMAC-Keccak256(mac-secret, [i_id, r_id, r_pk, auth, ack])`. Figure sizes: init 1,216, auth
  3,552, ack 2,528, conf 256, total 7,552 B. Forward secrecy and explicit authentication for both sides. "Protocol 2 ...
  offers the most balanced trade-off."
- **Protocol 3, explicit DAKE** (double-KEM "Maul", Beguinet et al. eprint 2025/1755, DAKE2 Category 3: ct 1,440 B, pk
  1,240 B): init 1,240, auth 3,952, ack 1,728, conf 256, total 7,176 B; "Quantum only" (not hybrid). Maul has no
  implementation; they benchmarked Rebar (RKEM, eprint 2025/1758): KeyGen 135.09 µs vs 15.22 µs for 2×ML-KEM-512 (8.9x),
  Encaps 159.01 vs 16.85 µs (9.4x), Decaps 172.86 vs 19.85 µs (8.7x). Rejected: savings "relatively modest" for a one-time
  handshake, no mature implementation, ~9x compute.
- **Erratum raised on the thread** (suhabae, 2026-08-18, unanswered as of 2026-11-18): with full 1,216-byte X-Wing keys
  `auth` is 3,584 B, not 3,552; HMAC-Keccak256 tags are 32 bytes, not 256 (the figure appears to count bits); corrected
  Protocol 2 = init 1,216 + auth 3,584 + ack 2,304 + conf 32 = **7,136 B**. The same bits/bytes slip affects Protocol 3's
  conf and ack (corrected: ack 1,504, conf 32, total ≈6,728 B by the same arithmetic; my calculation, not in the thread).

**Byte-size comparison of handshakes and keys** (sizes in bytes; sources in the last column; "computed" means derived
here from spec field sizes, not measured).

| Handshake / object | Messages (RTT) | Initiator → | ← Responder | Further | Total | Source |
|---|---|---|---|---|---|---|
| RLPx today (secp256k1 ECIES, EIP-8 padding) | 2 (1) | auth 385–485 | ack 312–412 | — | 697–897 | er_24413 fig. 4 |
| discv5 handshake packet today | part of 1.5-RTT WHOAREYOU flow | authdata 34+64+33 (+ENR ≤300) = 131–431 | WHOAREYOU authdata 24 | — | packet ≤1280 | discv5-wire.md |
| Tectonic P1 implicit AKE (X-Wing) | 3 | auth 2,368 | init 1,216; ack 1,152 | — | 4,737 (fig.) | er_24413 fig. 5 |
| Tectonic P2 explicit AKE (X-Wing) | 4 (≈2) | auth 3,552 (3,584 corrected) | init 1,216; ack 2,528 (2,304 corr.) | conf 256 (32 corr.) | 7,552 (7,136 corr.) | er_24413 fig. 6, #2 |
| Tectonic P3 explicit DAKE (Maul, Cat. 3) | 4 | auth 3,952 | init 1,240; ack 1,728 | conf 256 | 7,176 (fig.) | er_24413 fig. 7 |
| PSE drop-in discv5 (FN-DSA + ML-KEM) | 3 (1.5) | 2,300 | 3,200 | 1,500 | ≈7,000 | PSE 2025 |
| PSE drop-in RLPx (2×FN-DSA + 3×ML-KEM) | — | — | — | — | "~20 KB additional" | PSE 2025 |
| libp2p Noise XX, X25519 + secp256k1 identity | 3 (1.5) | msg1 32 | msg2 ≈32+48+payload+16 | msg3 ≈48+payload+16 | ≈420–430 (payload ≈110–120: protobuf secp256k1 key + DER sig) | computed |
| libp2p Noise XXhfs + ML-KEM-768 (proposed) | 3 (1.5) | msg1 32+1,184 = 1,216 | msg2 + 1,088 KEM ct (+16 tag) | unchanged | ≈ classical + 2,288 | specs#723, rust-libp2p#6481 test, computed |
| TLS 1.3 key_share X25519 | — | 32 | 32 | — | 64 | RFC 8446 |
| TLS 1.3 key_share X25519MLKEM768 | — | 1,216 (1,184 ML-KEM ek + 32) | 1,120 (1,088 ct + 32) | — | 2,336 | IETF hybrid draft; consistent with X-Wing sizes in er_24413 |

Key and signature sizes used above (FIPS 203/204 values as restated in EIPs and posts):

| Object | Public key | Signature / ciphertext | Source |
|---|---|---|---|
| secp256k1 ECDSA | 33 compressed / 64 raw (RLPx) / 65 uncompressed | 65 (r,s,v) | rlpx.md, EIP-8141 |
| X25519 | 32 | — | — |
| ML-KEM-512 / 768 / 1024 | 800 / 1,184 / 1,568 | ct 768 / 1,088 / 1,568; shared secret 32 | FIPS 203 (not re-fetched) |
| X-Wing (X25519+ML-KEM-768) | 1,216 | ct 1,120 | er_24413 |
| ML-DSA-44 / 65 / 87 | 1,312 / 1,952 / 2,592 | 2,420 / 3,309 / 4,627 | EIP-8355 Sizes table |
| ML-DSA-44 expanded key (EIP-8051 format) | 20,512 (Â 16,384 + tr 32 + t1-NTT 4,096) | 2,420 | EIP-8051 |
| Falcon-512 | 896 (EIP-8052) / 897 with header (PSE) | 666 padded (40 salt + 626) | EIP-8052 |
| leanSPHINCS (PR #12616 parameters) | 32 (16-byte root + 16-byte parameter) | 7,740 | EIP-8141 PR #12616 |
| leanSPHINCS (leanVM `990b935` parameters) | — | 4,276 | er_26263 |
| WOTS (Riva Labs ephemeral mode) | — | 460 | PQTS #7 |
| FORS (canonical params N=16, k=26, depth=5) | — | ~2,400 | PQTS #9 |
| leanVM recursive STARK proof | — | 224–262 KiB | er_26263 |

### 3.4 Transactions and accounts

**Migration path chosen: account abstraction, then hash-based signatures, then aggregation.**
- PQTS #1 (2026-02-04) DECISION: "Account abstraction is the foundational layer for all PQ transaction work"; "Support
  multiple PQ signature schemes simultaneously". 4337 demos of ML-DSA cost ~$2 on L1 but are front-runnable; native AA
  needed.
- EIP-8141 Frame Transaction (`FRAME_TX_TYPE = 0x06`; Hegotá SFI). Payload `[chain_id, nonce, sender, frames,
  signatures, fees, blob_versioned_hashes]`, `frames = [[mode, flags, target, limits, value, data], ...]`, `signatures =
  [[scheme, signer, msg, signature], ...]`. Modes `DEFAULT 0`, `VERIFY 1`, `SENDER 2`. Signature schemes `ARBITRARY 0x0`
  (100 gas), `SECP256K1 0x1` (65 B, 2,800 gas), `P256 0x2` (128 B, 6,700 gas). "Accounts are unlinked from their ECDSA
  keys, allowing native key rotation." Raw bytes of protocol-validated schemes are "intentionally not introspectable by EVM
  code to allow future aggregation schemes"; `ARBITRARY` bytes are readable via `SIGDATACOPY` and "cannot be aggregated in
  the future". The signature hash elides raw signature bytes and commits to their length. Public mempool: validation prefix
  bounded by `MAX_VERIFY_GAS = 100_000` and `MAX_VERIFY_STATE_GAS = 500_000`; ERC-7562-inspired rules without staking.
- Open PRs on EIP-8141 (Nov 2026): #12616 (lightclient, 2026-11-04) adds `LEANSPHINCS = 0x3`: `signer` = 32-byte public
  key (not an address: "an address would save only 12 bytes while reducing the binding ... to 160 bits"), 7,740-byte
  signature, 12,600 gas = 492 Keccak-f[1600] permutations × 25.5 gas rounded up; stateless (no index, multi-device,
  restorable); only Keccak-256; specified in ethereum/EthLib `Cryptography/Sphincs` at commit `03b7e4dd`; limit 2^30
  signatures per key (FORS instances reused; the protocol does not count). #12668 (nerolation) instead shows SPHINCS
  accounts working via `ARBITRARY` + `SIGDATACOPY` with no new scheme. #12617 excludes calldata cost from
  `MAX_VERIFY_GAS` (otherwise PQ signatures exceed 100k "just from their size"). #12644 raises `MAX_VERIFY_GAS` to
  300,000: EVM hash-based verifiers need 101k–223k (SPHINCS- sets 101k/112k, SLH-DSA-SHA2-128-24 145–155k, vanilla
  SPHINCS+ 2^20 209–223k), a Groth16 privacy pool 233–236k.
- Companion EIPs: EIP-8250 keyed nonces, EIP-8272 recent roots (both CFI for Hegotá); EIP-8151 restricts `ecRecover` to
  accounts with empty code or a 7702 delegation indicator and EIP-8298 `SETCODEFROM` (both CFI, "PQ EOA migration path",
  ACDE #247); EIP-7702 is Final but its delegated EOAs keep the ECDSA key as a back door ("7702 revert-to-ECDSA attack
  vector", PQTS #10), hence EIP-7851 deactivation (declined for Hegotá), open PR #12600 permanent opt-out, EIP-8164
  `0xef0101` native ML-DSA-44 key delegation, EIP-8425 freeze. EIP-7701 native AA is Withdrawn; EIP-8130 Keystore Accounts
  (Coinbase) is a competing AA design; ACDE #244 records a 8141/8130 collaboration.

**Scheme choice: from precompiles to hash-based.** Sequence in the PQTS calls (raw/calls/forkcast_pqts_tldr_digest.md):
- #1: EIP-8051 ML-DSA (Keccak variant) and EIP-8052 Falcon presented; ML-DSA easier on hardware wallets, Falcon RAM-heavy.
- #3 (2026-03-04): EIP-7885 NTT precompile brings Falcon from 1.5M to 400k gas; "calldata cost remains dominant"; ZKnox
  prefers a generic vector-math precompile (NVMPI); ML-DSA-65 chosen as reference.
- #5 (2026-04-01): Ledger SE 64 KB RAM, 70 MHz: Falcon-512 barely fits, ML-DSA 5+ s, SLH-DSA 6 minutes.
- #6: NIST limited-use SLH-DSA parameters (2^24 signatures, ~3–4 KB); "NTT/LEGO abstraction approach doesn't work".
- #7: Riva Labs WOTS ephemeral keys 93k gas, 460 B; JARDIN hybrid (stateless 400k gas / 6 KB; stateful 170k gas).
- #8 (2026-05-13) DECISION: CL stateful XMSS, EL stateless SPHINCS+-based.
- #9: FORS ~35k gas verify, N=16, k=26, depth=5, ~2.4 KB.
- #10: threshold ML-DSA MPC (Silence Labs); ML-DSA precompile "not ruled out"; ZKnox argues ML-DSA is in TLS/HSMs.
- #13 (2026-08-19): Circle signs 30k–70k tx/day, rejects stateful schemes, prefers SLH-DSA; ecrecover "hotfix" idea (V byte
  as version, R/S as registry pointers; ethresear.ch/t/25844); "community sentiment ... moved away from lattice-based
  schemes and precompiles toward hash-based".
- #14 (2026-09-02) DECISION: "No cryptographic precompiles (MLDSA, Falcon, etc.) to be shipped"; "Lean SPHINCS chosen";
  Fireblocks ML-DSA-44 in pure EVM 1.2M gas (from ~8M), key registration ~4M gas (~20 KB expanded key).
- #16–#17: daisugi testnet v0.1 (4337 + SPHINCS), v0.2 (EIP-8141 frames), v0.3 (EIP-8288 aggregation of 20 SPHINCS
  signatures in one STARK, with Nethermind); aggregation throughput ~280 sig/s (upstream leanSPHINCS params) vs ~20/s
  (testnet params); sphincs.art parameter tool; lifetime 2^24 vs 2^30 debate.
- #18 (2026-11-11): lifetime still open; "Ethereum L1 PQTS remains committed to hash-based signatures; Falcon tracked for
  ecosystem awareness only"; Solana committed to Falcon.

**Size and gas effects.** A 7,740-byte signature at EIP-8141's calldata floor of 64 gas/byte makes a plain transfer about
0.53M gas; a 60M-gas block holds about 113 such transfers versus a median of ~390 transactions in ≥95%-full mainnet blocks
(Kiraly, er_26263, 2026-11-18). "On chain, a signature costs more to carry than to check": 12,600 gas to verify versus
~495k gas of calldata. EIP-8288 motivation: hash-based signatures "~2-3 kB and ~150,000 to 200,000 gas to verify"
in contract code; STARKs 128–512 kB, "many millions of gas".

**EIP-8288 in-mempool aggregation** (Buterin, Coratger, 2026-06-03; raw/eips/eip-8288.md). Origin: Vitalik's
"Recursive-STARK-based bandwidth-efficient mempool" (2026-01-12): nodes accept objects with direct proofs, and every tick
(e.g. 500 ms) produce one recursive STARK over all still-valid objects, forwarding objects without proofs plus the STARK;
overhead "128 kB * 8 / 0.5 = 2 MB/sec" per node with 8 peers, constant in the number of objects. Spec:
- New frame mode `DEP_VERIFY_FRAME_MODE = 4`; payload `96*k` bytes of `(scheme, data_hash, verification_key_hash)`
  triples (scheme byte at offset 31); `LEANSPHINCS_SCHEME 0x10`, `LEANSTARK_SCHEME 0x11` (reserved until
  `get_deps_hash` is defined); a zero `data_hash` means "this transaction's signature hash"; ≤256 triples per frame.
- Block header gains `recursive_stark = [stark_proof, block_deps_hash]`, verified against fixed `AGGREGATED_VK`.
- Gas: `LEANSPHINCS_VERIFICATION_GAS 3000`, `LEANSTARK_VERIFICATION_GAS 30000`; each triple also pays
  `LEANSTARK_VERIFICATION_GAS` for its share of the block proof (Kiraly: "a 96-byte reference and ... a fixed 33,000 gas").
- Mempool wrapper `[transactions, mode, content]`: mode 0 direct proofs (users), mode 1 one recursive STARK (nodes);
  already-sent transactions replaced by hashes; `AGGREGATION_INTERVAL 1000 ms`; caps `MAX_SIGS_PER_TX 16`,
  `MAX_STARKS_PER_TX 1`, `MAX_LEANSIG_DEPS_PER_WRAPPER 16`, `MAX_LEANSTARK_DEPS_PER_WRAPPER 1`. Fold priority: own previous
  aggregate, removals, peers' aggregates by number of new txs, users' txs by priority fee. Mode 0 concatenation is smaller
  than a proof "up to about a hundred leanSPHINCS signatures".
- FOCIL: inclusion lists become `[transactions, recursive_stark]`; mempool node, IL creator and builder do "exactly the
  same task".
- Rationale for a frame mode rather than an opcode: a mempool must know all dependencies before execution and validate
  them in parallel with EVM execution.
- Wire protocol: EIPs PR #12423 "eth/73 - Proof wrapper propagation" (EIP-8437 per Kiraly; Marchhill, 2026-10-05):
  announcements carry wrapper mode, length, hash and two Keccak digests of coverage; canonical wrappers ≤2 MiB; `compact`
  fetch flag. Related open PRs: #12590 (split pools across wrappers; ≤256 deps incl. ≤16 STARKs per wrapper and block),
  #12595 (proof reuse), #12479 (closed, block proof in body), #12664 (batched `LEANSTARK_SCHEME` claims), #12323/#12417
  (circuit properties, digest binding).

**Networking cost of EIP-8288** (Kiraly, ethresear.ch/t/26263, 2026-11-18, discrete-event simulator
github.com/cskiraly/stark-mempool-sim; raw/er_26263.md). Reference: 1,000 nodes, 6 peers, 25 Mbit/s uplink, 100 ms
links; proving prices from leanVM `990b935` scaled to M4 Max: 2→1 fold 303 ms (871 ms on 4 Ryzen cores), 25.9 ms per
proof + 108.2 ms per nested proof + 1.667 ms per leanSPHINCS signature; proof 224–262 KiB; verify 9.2 ms. Findings:
- Without aggregation, PQ signatures fit today's load: at 15 tx/s non-builder nodes upload ≈0.4 Mbit/s (2,560 B sigs) or
  ≈1 Mbit/s (7,740 B sigs). Geth pushes txs ≤4,096 B to ⌈√peers⌉ peers (8 of 50) and announces larger ones; its legacy
  pool refuses txs over 128 KiB, so 256 KiB privacy witnesses cannot travel as transactions today.
- Pushed proofs cost `peers × proof size ÷ interval` regardless of load: 11–13 Mbit/s at 6 peers, 15–17 at 8; 10.5 Mbit/s
  even at 2 tx/s. Coverage-announce-and-fetch (design 4) cut upload to 7.9–8.1 Mbit/s at 15 tx/s and 2.4 at 2 tx/s.
- A seven-proof merge takes 783 ms (fast prover) or 2,252 ms (4 Ryzen cores) of the 1,000 ms interval; on 4 cores the
  EIP's tick held no privacy load. A 2,000 ms tick gave the same inclusion with half the CPU.
- Asks: EIP-8288 should fix the number of peers proofs are pushed to and say which prover the interval assumes; EIP-8437
  should say when to fetch proofs and raw transactions.

### 3.5 Data availability

- Today: EIP-4844 blob = 4096 field elements × 32 B = 128 KiB; 48-byte KZG commitment and proofs; PeerDAS (Fulu) 128
  columns, cell = 64 field elements = 2,048 B of the extended blob, one 48-byte KZG proof per cell (consensus-specs; not
  re-read here). KZG relies on elliptic-curve assumptions and a trusted setup, so it is not PQ (EIP-8479 motivation).
- **LeanDA** (Meng, Wagner, Kadianakis, Risitano; ethresear.ch/t/25642; raw/er_25642.md): "encode + prove" DAS. Rows
  (blobs) RS-encoded at rate 1/2 over the KoalaBear quintic extension; cells hashed with Poseidon; row digests and per-column
  Merkle trees; `root = H(root_row, root_col)`; a LeanVM (WHIR-based) proof that every row is an RS codeword, via a
  Fiat–Shamir barycentric check `A_i(p) = B_i(p/ω)`. Samples are columns with Merkle paths. FRIDA and ZODA were set aside
  because they lack *repairability* (reconstructed symbols must verify against the possibly malicious commitment).
  Benchmarks (i9-14900, 50 Mbit/s modelled links): LeanVM proving ≈0.9 MiB/s (best 907 KiB/s, `b4-c64-r14-w1`), full DAS
  throughput ≈530–620 KiB/s; EPYC 9V74 +30%. Bottleneck: Poseidon calls and extension-field ops. Distributed proving per row
  pays only if the row proof is under ≈278 KiB (2x blobs) or ≈588 KiB (4x).
- **EIP-8479 "Post-Quantum PeerDAS and Variable-Size Blobs"** (EIPs PR #12604, Risitano, Coratger, Wambsgans, Wagner;
  draft created 2026-10-26; raw/eip-pr-12604-pq-peerdas.diff). Replaces KZG with Keccak Merkle commitments plus a LeanDA
  STARK proving the RS encoding and Merkle derivation; keeps column custody, sampling, subnets and recovery thresholds.
  Constants: `NUMBER_OF_COLUMNS 128`, `PQ_VERSION 0x02`, `MIN_BLOB_BYTES 2048`, `MAX_BLOB_BYTES 524288`, `MAX_CELL_BYTES
  4096`, `MAX_BLOBS_PER_TX 6`, `MAX_BLOB_BYTES_PER_TX 786432`, `MERKLE_DEPTH 7`, `HASH_BYTES 32`, `FIXED_MERKLE_BYTES_SIZE
  4064` (127 internal nodes), `FULL_BLOB_GAS 135136`, `LEANDA_SCHEME 0x12` (an EIP-8288 dependency). Blob-carrying txs
  become EIP-8141 frame transactions with `blob_commitments = [blob_merkle_root, blob_byte_length]`; "a proof producer"
  generates the LeanDA proof, which EIP-8288 folds into the block's recursive STARK. Network changes: per-cell
  authentication path 7 × 32 = 224 B replaces the 48-byte KZG proof; `eth/73` `Cells` response carries
  `authentication_paths`, omitted when ≥64 cells of a blob are returned (receiver reconstructs and checks the root);
  `engine_getBlobsV5` returns `BlobCellsAndPathsV1`; `DataColumnSidecar` and EIP-8136 `PartialDataColumnSidecar` replace
  `kzg_proofs` with `authentication_paths`. Blob gas = byte length + 4,064.
- Roadmap: strawmap J* "leanDA PQ sampling" headliner; pq.ethereum.org M* "PQ blobs". Cambridge talk "leanDA and da.fast"
  (Risitano, 2026-10-12). Formal security: ethresear.ch/t/25746 "Formally Verified Security for PQ-DAS".

### 3.6 Privacy at the network layer (brief)

PQ does not change the deanonymisation picture by itself: IP-level linkage of validators and transaction origins comes from
traffic analysis of gossip timing, not from breaking crypto. HNDL only adds that recorded encrypted sessions could later be
decrypted, which reveals message-to-peer mappings that an on-path observer of plaintext gossip already sees. Relevant
material in this repository: ethresear.ch/t/24450 "Post-Quantum Threats to Ethereum Privacy" (2026-03-19, raw/er_24450.md)
and PSE "post-quantum threats to Ethereum privacy" (raw/pse_post-quantum-threats-to-ethereum-privacy.md) — both mostly about
on-chain privacy (stealth addresses, shielded pools) rather than p2p; Logos mixnet / Tor-push RFCs in
`C:\Temp\ethp2p-research\rfc\`; EIP-8222 Lean Staking (unlinking EL deposit address from CL key via a LeanVM proof).
Hash-based mixnet constructions (e.g. Sphinx packets) still use DH for per-hop keys and would need KEM-based variants.
Validator IP deanonymisation studies and Dandelion/Tor proposals were not re-researched here (section 9).

### 3.7 All PQ-related EIPs (ethereum/EIPs master at commit 3db38a3, 2026-11-17, plus open PRs)

Found by grepping `EIPS/*.md` for quantum, post-quantum, Falcon, ML-DSA, Dilithium, SPHINCS, SLH-DSA, XMSS, hash-based,
lattice, and by `gh search prs` on ethereum/EIPs and ethereum/ERCs. Hegotá status from EIP-8081. Copies in raw/eips/.

| EIP | Title | Status | Created | PQ relevance / summary | Hegotá |
|---|---|---|---|---|---|
| 7619 | Precompile Falcon512 generic verifier | Draft | 2023-07-03 | First Falcon-512 precompile proposal (NIST level I) | proposed for Glamsterdam Dec 2025 (PR #10660); not in current meta |
| 7885 | Precompile for NTT operations | Draft | 2025-02-12 | NTT/InvNTT precompile for lattice schemes and STARK verification; PQTS #3: Falcon 1.5M → 400k gas | — |
| 7932 | Secondary Signature Algorithms | Draft | 2025-04-12 | Registry of `ALG_TYPE`s + `SIGRECOVER` precompile at `0x12`, base gas 3,000; 8051 (`0xD1`) and 8052 (`0xFA`) define entries | — |
| 8051 | Precompile for ML-DSA signature verification | Draft | 2025-10-15 | `VERIFY_MLDSA` 0x12 and `VERIFY_MLDSA_ETH` 0x13 (Keccak-PRNG, t1 in NTT domain), 4,500 gas each; expanded pk 20,512 B, sig 2,420 B | proposed for Glamsterdam Dec 2025; not in current meta |
| 8052 | Precompile for Falcon support | Draft | 2025-10-17 | `FALCON_HASH_TO_POINT_SHAKE256` / `_KECCAKPRNG` (1,000 gas) + `FALCON_CORE` (2,000 gas) = 3,000; sig 666 B, pk 896 B; addresses TBD | — |
| 8355 | Precompiles for ML-DSA Verification | Draft | 2026-07-30 | `VERIFY_MLDSA44/65/87` at 0x12/0x13/0x14, FIPS 204 encodings, input `pubkey ++ signature ++ message`; base gas 6,500 / 9,000 / 13,500 + 6/word | **Declined** (ACDE #247) |
| 8141 | Frame Transaction | Draft | 2026-01-29 | Native AA, "native off-ramp" from EC to PQ; tx type 0x06; signature schemes list; LEANSPHINCS proposed in PR #12616 | **Scheduled** |
| 8250 | Keyed Nonces for Frame Transactions | Draft | — | Parallel nonce keys; privacy apps sharing one sender | Considered |
| 8272 | Recent Roots for Frame Transactions | Draft | — | Canonical VERIFY frame checking recent roots | Considered |
| 8288 | In-mempool signature and proof aggregation | Draft | 2026-06-03 | `DEP_VERIFY_FRAME_MODE` 4; block-level recursive STARK; mempool wrappers; FOCIL integration | strawmap I*/J* |
| 8130 | Keystore Accounts | Draft | 2025-10-14 | Account actors bound to authenticator contracts (PQ authenticators possible); competing/complementary AA | — |
| 8151 | Account Code Restricted ecRecover | Draft | 2026-02-09 | `ecRecover` returns empty for accounts whose code is not empty/7702 indicator, so migrated accounts' ECDSA keys stop authorising | Considered |
| 8298 | SETCODEFROM Code Reuse Instruction | Draft | 2026-06-11 | Paired with 8151 as PQ EOA migration path (ACDE #247) | Considered |
| 8164 | Native Key Delegation for EOAs | Draft | 2026-02-17 | `0xef0101` designator embedding an ML-DSA-44 key (was Ed25519 until PR #11511); ECDSA key permanently inert | — |
| 8197 | Cryptographically Agile Transactions (CATX) | Draft | 2025-03-04 | `[payload_type, payload_body, (sig_type, sig_body)+]`; chained signature hashes; enables signature stripping/aggregation (Tectonic) | — |
| 8202 | Scheme-Agile Transactions | Draft | 2026-03-22 | Tx type 0x05 with authorisations + extensions; schemes secp256k1 and ephemeral (Merkle-committed one-time) secp256k1 | — |
| 8425 | Quantum Freeze and Account Recovery | Draft | 2026-09-27 | `QUANTUM_FREEZE_TIME`, `SAFE_RECOVERY_TIME`; disables ECDSA senders and `ecRecover`; commitment- or seed-proof recovery | — |
| 8182 | Private ETH and ERC-20 Transfers | Review | 2026-03-03 | Shielded pool; mentions PQ spend authorisation options | Declined |
| 8184 | LUCID encrypted mempool | Draft | 2026-03-04 | Scheme-agnostic encrypted mempool; PQ decryption schemes possible | strawmap longer term |
| 8222 | Lean Staking | Draft | 2026-04-09 | Two-phase staking with validator unlinkability via LeanVM proofs; "can be post-quantum secure" | — |
| 8292 | Post-Quantum Attestation Aggregators | Draft | 2026-06-07 | Aggregator role for PQ consensus (context only) | — |
| 8310 | Post-Quantum Keystore for Stateful Keys | Draft | 2026-06-19 | ERC-2335 extension for XMSS keys with state management (context) | — |
| 8321 | Hash-Chain RANDAO | Draft | 2026-07-05 | Replace BLS RANDAO reveal by hash-chain commit-reveal | Declined |
| 8365 | Disallow new 0x00 validators | Draft | 2026-07-18 | Stage 1 of BLS withdrawal-credential deprecation | Proposed |
| 8433 | Retire 0x00 Validators | Draft | 2026-09-28 | Stage 2: capped-rate exit of 0x00 validators | — |
| 8450 | Post-Quantum Consensus Key Registry | Draft | 2026-10-15 | leanXMSS key + VRF root registration in beacon state (context) | — |
| 7864 / 8297 | Unified / Partitioned Binary Tree | Draft | 2025-01-20 / 2026-06-11 | Hash-based state commitments (PQ-friendly state proofs) | 8297 strawmap I* |
| 4844, 2982, 7688, 7919, 8081, 101, 86, 1011, 2938, 6051, 7591, 7819, 7939 | — | various | — | Mention quantum only in passing (keyword hits) | — |

Open PRs (not merged as of 2026-11-18): #12604 EIP-8479 Post-Quantum PeerDAS and Variable-Size Blobs; #12609 EIP-8483
Post-Quantum Material Registration (PFI Hegotá); #12423 EIP-8437 eth/73 proof wrapper propagation; #12664 Batched Generic
Proof Dependencies; #12616 / #12668 / #12617 / #12644 EIP-8141 leanSPHINCS, SPHINCS via ARBITRARY, MAX_VERIFY_GAS changes;
#12590, #12595, #12323 EIP-8288 updates; #12222 Keystore Signatures for Execution Txs (EIP-8388, Coinbase); #12235
Post-quantum-ready deposit contract (Wedderburn); #11480 Hash-Committed Account (EIP-8215); #11515 ECRECOVER Native Key
Awareness (companion to 8164); #12600 Permanent EOA Delegation Opt-Out (EIP-8476); #12099 Balance sunset for retired BLS
validators; #11431 EIP-8175 add Falcon-512; #9273 RE-EN quantum-resistant encryption. ERCs: #1684 PQ Key Registry, #1932 PQ
Anchored Key-Binding, #2059 Hybrid PQ stealth address scheme (merged), #2071 Quantum Bridge Shield, #2172 Hash-Based Key
Derivation from BIP-39; ERC-8403 "an account as one hash, and post-quantum keys" (ethresear.ch/t/26147).

## 4. Decision records

**D1. Ethereum L1 transactions use stateless hash-based signatures (leanSPHINCS), not lattice schemes.**
- Options: Falcon-512 (EIP-7619/8052), ML-DSA (EIP-8051/8355), SLH-DSA (NIST), custom SPHINCS variants (SPHINCS-, JARDIN,
  leanSPHINCS), FORS/WOTS ephemeral keys, stateful XMSS.
- Why: one hash-based family across CL, EL and DA ("aligns with hash-based consensus/DA layer direction", PQTS #14);
  conservative assumptions (hash only); aggregation inside leanVM is cheap for Keccak/Poseidon hashes; precompiles add
  zkEVM proving cost (ACDE #247 "zkEVM cost concerns"). Stateful XMSS is unacceptable for hot wallets signing 30k–70k
  tx/day (Circle, PQTS #13) and for multi-device users, so EL is stateless while CL uses stateful XMSS (PQTS #8). Against:
  ZKnox and others argue ML-DSA is already in TLS, HSMs and cloud KMS and a hash-only path "risks non-compliance with HSMs
  and Web2 infrastructure" (PQTS #10); EIP-8355 motivation makes the same case. SLH-DSA signing on a Ledger takes minutes
  (PQTS #5, #6), mitigated by custom parameters, precomputation and grinding (1.5 s on Nano S Plus, PQTS #14).
- Consequences: 7,740-byte signatures (PR #12616 parameters) — ~120x ECDSA — pushing the design towards aggregation
  (EIP-8288). Lifetime parameter (2^24 vs 2^30 signatures per key) unresolved.
- Status: rough consensus in PQTS (#14, #18); strawmap I* "leanSPHINCS PQ transactions"; not yet in any fork.

**D2. No PQ signature precompiles; verify in EVM or natively, then aggregate.**
- Options: dedicated precompiles (7619, 8051, 8052, 8355), generic NTT/vector-math precompile (7885, "NVMPI"), pure EVM,
  native protocol verification (EIP-8141 scheme entry), aggregation (EIP-8288).
- Why: PQTS #6: "NTT/LEGO abstraction approach doesn't work for PQ signatures"; PQTS #14: Fireblocks pure-EVM ML-DSA-44 at
  1.2M gas "supports community position against MLDSA precompile"; calldata, not verification, dominates cost (PQTS #3).
- Consequences: high per-tx gas until aggregation ships; L2s and other chains may still adopt Falcon/ML-DSA (Solana chose
  Falcon, PQTS #18); pq.ethereum.org text ("vector math precompile", "PQ sig precompiles (J*)") is now out of date.
- Status: EIP-8355 Declined for Hegotá (2026-10-08); others inactive drafts.

**D3. Account abstraction (frame transactions) as the migration vehicle, no flag day.**
- Options: new signature-agile tx types (EIP-7932, 8197 CATX, 8202), native key delegation for EOAs (8164), ERC-4337
  smart accounts, RIP-7560/EIP-7701 native AA (withdrawn), EIP-8130 Keystore, EIP-8141 frames.
- Why: crypto agility — accounts can change validation logic without protocol changes; frames give native key rotation and
  keep protocol-validated signature bytes non-introspectable so they can be aggregated later (EIP-8141 rationale; PQTS #4
  decision "Verify frame data aliased ... to enable future aggregation").
- Consequences: EOAs migrated via 7702 keep a live ECDSA key unless deactivated (EIP-8151, opt-out PR #12600, freeze
  EIP-8425); public mempool validation budget (`MAX_VERIFY_GAS`) must grow for PQ verifiers (PR #12644, ethresear.ch/t/26224).
- Status: EIP-8141 Scheduled for Hegotá (ACDE #244, 2026-08-27; it had been dropped as headliner in April, PQTS #6).

**D4. Signatures leave the block: in-mempool recursive STARK aggregation (EIP-8288).**
- Options: carry signatures in calldata; detached signatures stripped after zk block validation (adria0, ethresear.ch/t/21763;
  EIP-8197); lattice aggregation (Falcon+LaBRADOR, ethresear.ch/t/24431); builder-only aggregation; mempool-wide recursive
  aggregation.
- Why: STARK witnesses (128–512 kB) cannot be gossiped per transaction; constant per-peer overhead independent of load
  (ethresear.ch/t/23838); one proof per block; FOCIL-compatible.
- Consequences: the mempool becomes a proving network; standing upload of 11–13 Mbit/s per node with 6 push peers; interval
  depends on prover speed (Kiraly). Wire protocol (EIP-8437) still being designed.
- Status: Draft; prototypes in ethrex and Nethermind; daisugi testnet v0.3 (one STARK over 20 signatures, PQTS #17).

**D5. PQ for p2p transport: hybrid KEM for confidentiality first; identity later; different paths for CL and EL.**
- Options: (a) do nothing until a CRQC is near (PSE: FS "does not seem to be a problem at the P2P layer"); (b) hybrid key
  exchange only (TLS X25519MLKEM768 defaults; Noise XXhfs) keeping classical identities; (c) drop-in PQ signatures for
  identities (Falcon/ML-DSA; PSE estimates ~20 KB RLPx overhead, UDP overflow); (d) KEM-authenticated, signature-free
  handshakes (Tectonic P1–P3); (e) move EL to QUIC + PQ Noise (PSE).
- Why: HNDL affects only confidentiality, which hybrid KEX fixes cheaply (+~2.3 kB per handshake); authentication cannot be
  broken retroactively, so classical identities are acceptable until near Q-day (specs#723 argument). Identity is harder
  because ENR (300 B) and discovery packets (1280 B) cannot carry PQ signatures.
- Consequences: CL QUIC connections from go-libp2p (and rust-libp2p after #6568) already negotiate X25519MLKEM768 when both
  sides support it; Noise/TCP and all of devp2p remain classical; discovery redesign (hash commitments, topic discovery,
  no full crawl) becomes necessary.
- Status: TLS hybrid shipped via library defaults; Noise HFS proposed (specs#723/#727, rust-libp2p#6481 open); EL work led
  by Felix (Geth), "to present soon" (ACDC #191); Tectonic proposal un-adopted research.

**D6. In a KEM-based RLPx, use the explicit AKE (Protocol 2) rather than implicit AKE or double-KEM.**
- Options: P1 implicit (4.7 kB, 3 msgs, no FS), P2 explicit (≈7.1–7.6 kB, 4 msgs, FS + mutual explicit auth), P3 DAKE
  (≈6.7–7.2 kB, quantum-only, no implementation).
- Why: P2 has all desired properties with standard hybrid KEMs; extra RTT acceptable for long-lived peer connections;
  P3's savings modest given ~9x compute and immaturity (er_24413).
- Status: proposal (March 2026), no EIP; size figures contain an unacknowledged bits/bytes error.

**D7. Discovery without signatures.**
- Options: PQ-signed packets/ENRs (do not fit), fragmentation, hash commitments with identity checked at handshake
  (Tectonic), moving discovery to QUIC/TCP, topic-based discovery reducing crawls.
- Why (Tectonic): forging discovery IDs is already free (Sybil, Marcus et al. 2018), real authentication happens in the
  handshake. Consequence: discovery-level eclipse/poisoning defences must rely on handshake verification and peer scoring.
- Status: idea in discussion.

**D8. DA: replace KZG by Merkle commitments + a STARK of correct encoding (LeanDA), keep PeerDAS structure.**
- Options: KZG (not PQ), FRIDA (FRI-based), ZODA, encode+prove with Merkle + SNARK (LeanDA), 2D/row schemes.
- Why: repairability — reconstructed cells must verify against the commitment, which FRIDA/ZODA lack (er_25642); keeping
  128 columns, custody and sampling minimises network change (EIP-8479).
- Consequences: cell proofs grow from 48 B to 224 B (Merkle path depth 7); proving cost moves to "a proof producer"
  (≈0.9 MiB/s proving throughput on a desktop CPU), aggregated through EIP-8288; blob-carrying txs must become frame txs;
  variable-size blobs 2 KiB–512 KiB.
- Status: EIP draft PR #12604 (2026-11-01); strawmap J* headliner.

**D9. Emergency preparedness: freeze plus recovery rather than rollback alone.**
- Options: Vitalik 2024 rollback + STARK proof of seed; scheduled `QUANTUM_FREEZE_TIME` (EIP-8425); pre-registered recovery
  commitments; do nothing for dormant coins.
- Why: preparing rules in advance "reduces the implementation work needed during an emergency"; Ethereum's dormant exposure
  (~0.1%) is small.
- Status: EIP-8425 Draft; proof-of-seed provers demonstrated (PQTS #15) but heavy (22 MB–1 GB on-device proofs).

## 5. Numbers worth quoting

| Number | Context | Source, date |
|---|---|---|
| < 1M noisy qubits, < 1 week | RSA-2048 factoring estimate (0.1% gate error, 1 µs cycle) | Gidney arXiv 2505.15917, May 2025 |
| ≤1,200 logical qubits / 90M Toffoli or ≤1,450 / 70M; < 500k physical | secp256k1 ECDLP circuits (snippet-only) | Google Quantum AI × EF whitepaper, Mar 2026 |
| 2032 → 2029 | Cambridge-workshop "consensus" Q-day shift in one year | ACDC #191, 2026-11-12 |
| early-to-mid 2030s; L1 upgrades by 2029 | EF PQ team assessment | pq.ethereum.org, 2026-06-27 |
| ~0.1% vs ~5% | dormant exposed supply, Ethereum vs Bitcoin | pq.ethereum.org |
| 697–897 B | RLPx handshake today | er_24413 |
| 4,737 / 7,552 (7,136 corrected) / 7,176 B | Tectonic P1 / P2 / P3 handshakes | er_24413 |
| 1,216 vs 32 B | first Noise message hybrid vs classical | rust-libp2p#6481 |
| 1,216 / 1,120 B | X25519MLKEM768 client/server key shares (= X-Wing pk/ct) | er_24413, TLS hybrid draft |
| 300 B / 1,280 B | ENR max / discv5 packet max | EIP-778, discv5-wire |
| ~80% | share of CL network said to use PQ (hybrid) TLS | ACDC #191 (oral) |
| 7,740 B, 12,600 gas, 492 Keccak-f | leanSPHINCS signature in EIP-8141 PR #12616 | 2026-11-04 |
| 4,276 B | leanSPHINCS signature in leanVM `990b935` | er_26263 |
| 2,420 / 3,309 / 4,627 B | ML-DSA-44/65/87 signatures | EIP-8355 |
| 666 B / 896 B | Falcon-512 sig / pk | EIP-8052 |
| 1.2M gas | ML-DSA-44 pure-EVM verify (Fireblocks) | PQTS #14, 2026-09-02 |
| 400k gas | Falcon with NTT precompile (from 1.5M) | PQTS #3, 2026-03-04 |
| 93k gas, 460 B | WOTS ephemeral-key validation | PQTS #7 |
| ~35k gas | FORS verify | PQTS #9 |
| 101k–223k gas | EVM SPHINCS-family verifiers | EIPs PR #12644 |
| ~0.53M gas; ~113 tx per 60M block | plain transfer with 7,740 B signature at 64 gas/B | er_26263 |
| 2 MB/s | 128 kB STARK × 8 peers / 0.5 s | er_23838, 2026-01-12 |
| 11–13 Mbit/s (6 peers), 7.9–8.1 (fetch) | EIP-8288 standing upload per node at 15 tx/s | er_26263, 2026-11-18 |
| 303 ms / 871 ms | leanVM 2→1 fold, M4 Max / 4 Ryzen cores | er_26263 |
| 224–262 KiB | leanVM recursive proof size | er_26263 |
| ~280 sig/s | leanSPHINCS aggregation throughput (upstream params) | PQTS #16 |
| ≈0.9 MiB/s; 530–620 KiB/s | LeanDA proving / full DAS throughput, i9-14900 | er_25642 |
| 48 B → 224 B | per-cell proof, KZG → Merkle path (depth 7) | EIP-8479 draft |
| ~6.25 MiB/slot | 64 aggregation proofs on a global topic (PQ-CL) | PQCL #1, 2026-11-17 |
| ~60 MB/slot/node | gossipsub duplicate traffic on aggregation topic, 64-node sim | PQI #43, 2026-06-10 |
| 135.09 / 159.01 / 172.86 µs | Rebar RKEM keygen/encaps/decaps (≈9x 2×ML-KEM-512) | er_24413 |

## 6. Open questions and live debates

- **leanSPHINCS lifetime** 2^24 vs 2^30 signatures per key: Project 11 / Matteo Vena (hardware wallets, MPC; 2^32 "rules
  out fast SPHINCS-G signing on a Ledger Nano S") vs Justin Drake / Antonio Sanso (UX, cross-chain alignment with Bitcoin's
  2^40, room to lower later); exchanges say rotation is automatable above 2^22–2^23 (PQTS #17, #18).
- **Protocol scheme vs ARBITRARY**: add `LEANSPHINCS` as a protocol-validated EIP-8141 scheme (PR #12616, aggregatable) or
  let accounts verify SPHINCS in EVM via `ARBITRARY` (PR #12668); `MAX_VERIFY_GAS` 100k vs 300k and whether calldata counts.
- **Lattice vs hash**: ZKnox, Circle (SLH-DSA), Fireblocks, ML-DSA EIP authors argue for standards/HSM compatibility;
  "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers" (ethresear.ch/t/26003).
- **EIP-8288 networking**: number of push peers, push vs fetch, interval vs prover, who aggregates, per-wrapper caps (16
  STARKs per block would cap privacy txs at ~1.3/s), proof reuse (Kiraly; PR #12423/#12590/#12595).
- **EL p2p PQ**: node identity type (KEM-hash IDs vs PQ signatures), discovery redesign, whether RLPx is replaced by
  QUIC+Noise or upgraded; Felix (Geth) presentation pending (ACDC #191). Priority contested: Kamil says not urgent for EL,
  Felix says lower than accounts/validators but in progress.
- **libp2p Noise HFS interop**: protocol id, HFS token placement/KDF order, ML-KEM-768 only, versus competing
  `Noise_hybridXX`; whether PQ static-key authentication is needed (specs#723).
- **PQ CL bandwidth**: 6.25 MiB/slot of aggregation proofs; committee/subnet/aggregator counts; PQ Gasper vs PQ decoupled
  consensus (PQCL #1, ACDC #191).
- **DA proving role**: who runs the LeanDA "proof producer" (blob submitter, mempool aggregator, builder); distributed per-row
  proving thresholds; blob gas formula.
- **Freeze policy**: whether and when to set `QUANTUM_FREEZE_TIME`; recovery algorithms TBD (EIP-8425).

## 7. Terms

- **CRQC** — cryptographically relevant quantum computer: one able to run Shor against 256-bit ECC or RSA-2048.
- **Q-day** — the date a CRQC becomes available to an attacker.
- **HNDL** — harvest now, decrypt later: record ciphertext now, decrypt after Q-day; a confidentiality threat.
- **KEM** — key encapsulation mechanism: `Encaps(pk) → (ct, k)`, `Decaps(sk, ct) → k`; replaces Diffie–Hellman in PQ.
- **ML-KEM (FIPS 203)** — NIST lattice KEM (Kyber); levels 512/768/1024.
- **X25519MLKEM768 / X-Wing** — hybrid KEMs combining X25519 and ML-KEM-768; secure if either holds.
- **ML-DSA (FIPS 204)** — NIST lattice signature (Dilithium). **FN-DSA / Falcon** — NTRU-lattice signature, smaller,
  floating-point signing. **SLH-DSA (FIPS 205)** — stateless hash-based signature (SPHINCS+).
- **XMSS / leanXMSS** — stateful hash-based signature; reusing a one-time leaf breaks security.
- **SPHINCS+ / leanSPHINCS** — stateless hash-based signature built from a hypertree of one-time signatures and FORS;
  leanSPHINCS is the Keccak-based Ethereum parameterisation.
- **FORS** — Forest Of Random Subsets, a few-time signature used at the bottom of SPHINCS.
- **WOTS** — Winternitz one-time signature.
- **Signature lifetime** — maximum number of signatures a stateless hash-based key is parameterised for (e.g. 2^24, 2^30).
- **Hypertree pruning / grinding** — techniques trading signature budget or signer work for faster signing.
- **Frame transaction** — EIP-8141 tx type made of frames (VERIFY/SENDER/DEFAULT) that define validation and payment in EVM.
- **Validation prefix / MAX_VERIFY_GAS** — frames up to payer approval; the gas a mempool node will spend validating them.
- **Dependency frame / recursive STARK / wrapper** — EIP-8288 objects: declared (scheme, data_hash, vk_hash) triples, the
  block-level proof that they hold, and the mempool message carrying txs plus proofs.
- **leanVM / leanMultisig** — EF minimal zkVM and hash-based aggregation system used for signatures, DA and mempool proofs.
- **Implicit / explicit key authentication** — only the right peer *could* derive the key vs proof that it *did* (key
  confirmation).
- **AKE / DAKE / double-KEM** — authenticated key exchange; deniable/double-KEM variant encapsulating to two keys at once.
- **Noise XX / HFS** — Noise pattern with mutual static-key transmission; Hybrid Forward Secrecy adds a KEM to the chain.
- **ENR** — Ethereum Node Record (EIP-778), signed key/value record ≤300 bytes.
- **discv4 / discv5** — UDP discovery protocols (discv5 packets ≤1280 bytes).
- **RLPx** — devp2p encrypted TCP transport with ECIES handshake.
- **KZG** — pairing-based polynomial commitment with trusted setup, used for blobs/cells.
- **LeanDA / PQ-DAS** — hash-commitment + STARK data availability construction replacing KZG.
- **Repairability** — DAS property that reconstructed symbols verify against the commitment.
- **Proof of seed / lifter** — ZK proof of knowledge of the BIP-32/39 seed behind an exposed ECDSA key, used for recovery.
- **SFI / CFI / PFI / DFI** — Scheduled / Considered / Proposed / Declined for Inclusion (EIP-7723).
- **I*, J*, K*, L*, M*** — placeholder names of forks after Hegotá in the strawmap.

## 8. Sources

**Specs and EIPs**
- EIPs listed in 3.7, ethereum/EIPs commit 3db38a3 (2026-11-17); copies raw/eips/*.md. Key: EIP-8141, 8288, 8355, 8051,
  8052, 7932, 8425, 8081 (Hegotá meta), 7773 (Glamsterdam meta).
- EIPs PR #12604 (EIP-8479 PQ PeerDAS), diff raw/eip-pr-12604-pq-peerdas.diff — the only concrete PQ DA spec.
- EIPs PR #12616 (leanSPHINCS in 8141), #12668, #12617, #12644, #12423, #12609 — https://github.com/ethereum/EIPs/pulls.
- devp2p `rlpx.md`, `discv5/discv5-wire.md`, `enr.md` — raw/discord-discovery-sync/ and sources/_clones/devp2p.
- leanSpec networking devnet0 — raw/discord-post-quantum/leanSpec/networking-devnet0-4b750f2.md (QUIC/TLS + secp256k1).
- NIST IR 8547 page (final 2026-10-27) — raw/threat/nist_ir8547_final_page.txt.

**Repositories**
- ethereum/forkcast (call artifacts) — sources/_clones/ethereum_forkcast/public/artifacts/{pqts,pqi,pqcl,p2p,acde,acdc}.
- libp2p/specs#723 and rust-libp2p #6481, #6568 — raw/libp2p/.
- cskiraly/stark-mempool-sim (netsim/v2) — simulator behind er_26263.
- LongMeng-Crypto/PQ-DAS — LeanDA implementation.

**Forum posts (ethresear.ch)** — copies raw/er_<id>.md
- 18901 Vitalik, quantum-emergency hard fork (2024-03-09).
- 24413 Santos & Ferrin, signature-free PQ RLPx (2026-03-17) + figures raw/er_24413_img/.
- 23838 Vitalik, recursive-STARK mempool (2026-01-12).
- 26263 Kiraly, EIP-8288 networking simulations (2026-11-18).
- 25642 Meng et al., LeanDA design and benchmark; 25746 PQ-DAS formal security.
- 21291, 21512, 21763, 21783, 23864, 24273, 24427, 24431, 24526, 24754, 25165, 25844, 26003, 26136, 26147, 26196, 26224,
  26261 — PQ transaction designs, ephemeral keys, aggregation, validation budget (saved, skimmed).
- 24450 PQ threats to privacy; 26183 inventory of PQ P2P migrations in the CL (copy of consensus-evolution file).

**Blog posts and talks**
- pq.ethereum.org and /cambridge/ (2026-06-27 / workshop 2026-10-10..12) — raw/pq-ethereum-org*.txt.
- strawmap.org text and drawing (2026-11-02) — sources/_work/pqt/strawmap.txt, raw/strawmap-2026-11-02.png.
- PSE, "Towards a Quantum-Safe P2P for Ethereum" (Bienvenido, Du, 2025-04-22) — raw/pse_towards_a_quantum-safe_p2p_for_ethereum.md.
- PSE, "Post-quantum threats to Ethereum privacy" — raw/pse_post-quantum-threats-to-ethereum-privacy.md.
- Gidney 2025 abstract — raw/threat/gidney_2025_rsa2048_abs.txt.

**Call notes** (forkcast tl;dr digests generated from artifacts; raw/calls/)
- forkcast_pqts_tldr_digest.md (PQTS #1–#18), forkcast_pqi_tldr_digest.md (#28–#49), forkcast_pqcl_tldr_digest.md
  (#1), forkcast_p2p_tldr_digest.md (#1–#10). ACDE #244, #247 and ACDC #191 tl;dr/transcripts in the forkcast clone.

**Discord** — `sources/discord/archive/post-quantum.md` (2025-07-25..2026-09-30) not mined for this file (section 9).

## 9. Not verified

- Google×EF ECC whitepaper numbers (1,200/1,450 logical qubits, <500k physical, 9 minutes, 20x) and Justin Drake's "10%
  by 2032" come from secondary coverage only; the PDF was not read.
- NIST IR 8547 final deprecation table (2030/2035) not read; only the draft schedule is known from memory.
- FIPS 203 ML-KEM sizes and TLS hybrid codepoint/RFC status (X25519MLKEM768 = 0x11EC) not re-fetched; byte counts are
  consistent with X-Wing sizes stated in er_24413. Browser/OpenSSL/rustls/quic-go/quinn/msquic deployment status of hybrid
  KEX was not researched; Go's default (X25519MLKEM768 since Go 1.24) is asserted by rust-libp2p PR #6568, not by Go docs.
- "~80% of CL network uses PQ TLS" (ACDC #191) is an oral estimate; Noise-over-TCP connections are not hybrid, so the
  real share of hybrid-protected CL connections is unknown.
- Noise XX byte totals are computed, not measured; payload size depends on protobuf encoding and muxer extensions.
- Tectonic figure sizes conflict with the field sizes (3,552 vs 3,584 auth; 256-byte vs 32-byte tags; 1,153 vs 1,152 ack);
  the authors have not answered the correction (post #2, 2026-08-18).
- forkcast tl;dr titles for PQTS #3, #4, #6, #7 say "January 2025" and #12 says "July 22, 2025"; the artifact folder dates
  (2026) are authoritative. tl;dr files are AI-generated summaries of transcripts; key items (ACDC #191 TLS exchange,
  Q-day 2029 remark) were checked against the transcript, others were not.
- EIP-8479: whether `blob_byte_length` counts the original or the RS-extended data is not explicit in the parts read.
- Glamsterdam PR #10660 added EIP-7619/8051 as proposed in Dec 2025; when and why they were removed from EIP-7773 was not
  traced.
- EF PQ team formation date (January 2026 per the brief) not confirmed from a primary source; pq.ethereum.org only names the
  team, and the strawmap FAQ dates the strawmap's origin to a January 2026 EF workshop.
- Validator IP deanonymisation results, Dandelion/mixnet/Tor proposals and sig.golf (leanEthereum/sig.golf-dev) were not
  researched in this pass (sig.golf appears only as a Cambridge workshop session and as the source of Jonas Nick's
  Forest-of-WOTS submission, PQTS #17).
- Discord post-quantum channel and ethereum-magicians threads were not mined.

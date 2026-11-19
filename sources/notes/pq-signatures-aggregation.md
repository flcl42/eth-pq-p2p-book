# Post-quantum signatures for Ethereum consensus and their aggregation

## 1. Scope

What replaces BLS in Ethereum consensus (hash-based "leanXMSS"/"leanSig" synchronized signatures), how many of them are compressed into one proof (leanVM, formerly leanMultisig), the aggregation topology on the network (subnets, aggregators, recursion, proposer block proof), the alternatives (lattice aggregation, folding/accumulation, stateless SPHINCS-type, ephemeral BLS, fewer signers) and the PQ validator key registry. Research date: 2026-11-18. Primary sources are the leanEthereum repositories cloned that day (`sources/_clones/lean/`), EIP-8292, EIP-8288, ethresear.ch posts and the Eth R&D Discord archive. Copies of the key sources are in `sources/raw/pq-signatures-aggregation/`.

Important framing for the reader: as of November 2026 there are **two generations** of the stack in the sources, and they disagree on numbers:

- **Generation 1 (devnets, leanSpec, leanSig, EIP-8292, registry post 25040):** generalized XMSS over the 31-bit KoalaBear prime field, Poseidon (Poseidon2 until spring 2026, then Poseidon1), one Merkle tree of height 32, public key 52 bytes, signature 2,536 bytes (leanSpec) or 3,112 bytes (registry post, older 64-chain parameters); aggregation by leanMultisig/leanVM over KoalaBear with WHIR.
- **Generation 2 (leanVM main since Sept-Nov 2026):** "leanXMSS" over **Keccak-256**, two XMSS layers of height 16, public key **32 bytes**, signature **2,404 bytes**; leanVM proves over **binary fields** (GF(2^64), with a degree-2 tower to GF(2^128); earlier a GF(2^192) challenge field) with WHIR/Ligerito, Keccak proven by GKR. leanSpec (last commit 2026-09-02) has not yet adopted it. The leanVM README says "**This is not the definitive parameter set.**"

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2023-11-10 | "Signature Merging for Large-Scale Consensus" (ethresear.ch 17386): early estimate ~300 KB STARK for 10k hash-based signatures | `raw/.../er_17386_signature-merging.md` |
| 2025-01-14 | ePrint 2025/055 "Hash-Based Multi-Signatures for Post-Quantum Ethereum" (Drake, Khovratovich, Kudinov, Wagner): generalized XMSS from incomparable encodings, synchronized signatures; last revision 2025-09-12 | https://eprint.iacr.org/2025/055 |
| 2025-05-07 | "Lattice-based signature aggregation" (Nevado, Kim, Stopar; ethresear.ch 22282): LaBRADOR aggregates 10k Falcon-512 into 74.07 KB, 5.95 s prove, 2.65 s verify | https://ethresear.ch/t/22282 |
| 2025-05-19 | ePrint 2025/889 "At the Top of the Hypercube" (Khovratovich, Kudinov, Wagner): better size/time trade-offs, top-layer encodings | https://eprint.iacr.org/2025/889 |
| 2025-07-16 | Repository leanEthereum/leanMultisig created (later renamed leanVM) | `gh api repos/leanEthereum/leanMultisig` |
| 2025-07-21 | ePrint 2025/1332 "Technical Note: LeanSig for Post-Quantum Ethereum" | https://eprint.iacr.org/2025/1332 |
| 2025-07-25 | #post-quantum Discord channel opens for the PQ-interop devnets | `discord/archive/post-quantum.md` 2025-07-25 |
| 2025-08-14 | Discord: lifetime debate; 2^32 chosen as max lifetime for the spec, validators may pick shorter activation windows; "keygen: 3.5h on a 10-core Macbook Pro for 8 years of lifetime" (quoted) | `post-quantum.md` 2025-08-14 (Benewagner, tcoratger, barnabasbusa) |
| 2025-08-29 | leanMultisig: code copied from Whirlaway zkVM; 2025-09-02 "XMSS aggregation pass" | leanVM commits f52cc848, 5992e37f |
| 2025-10-09/11 | Discord: Aggregate/Merge model explained; target "1000 signatures aggregated per second", needed 6x improvement at the time (tcoratger) | `post-quantum.md` 2025-10-11 |
| 2025-10-24 | pq-devnet-0 wrapped up (Ream, Zeam, Qlean); no aggregation yet | `post-quantum.md` 2025-10-24 |
| 2025-12-03 | pq-devnet-2 plan: ~400 validators, sized from leanMultisig README throughput | `post-quantum.md` 2025-12-03 (unnawut) |
| 2025-12-11 | "Post Quantum Signature Aggregation: a Folding Approach" (Coratger, Setty; ethresear.ch 23639): Path A (zkVM recursion) vs Path B (folding/accumulation), no numbers | https://ethresear.ch/t/23639 |
| 2026-02-04 | leanMultisig "Compression everywhere (Poseidon2)" | commit bd820d82 |
| 2026-02-18 | ePrint 2026/306 "Skipping Class: Algebraic Attacks exploiting weak matrices and operation modes of Poseidon2(b)" | https://eprint.iacr.org/2026/306 |
| 2026-03-27 to 04-02 | leanMultisig switches Poseidon2 -> Poseidon1 (commits abccdf8c, d7ab7597); leanSig README now says "using Poseidon1" | leanVM commit log; `raw/.../leanSig_README.md` |
| 2026-04-09 | "Separator-Based Participation Commitments" (ethresear.ch 24622) | https://ethresear.ch/t/24622 |
| 2026-05-04 | Discord: potuz proposes temporary BLS keys refreshed by a PQ signature; Justin Drake: ephemeral keys interfere with slashing, re-registration is expensive | `cryptography.md` 2026-05-04 |
| 2026-05-29 | Rename leanMultisig -> leanVM | commit dc51aba1 |
| 2026-06-01/05 | "Exploring the Design Space for a Post-Quantum Public Key Registry for Ethereum Validators" (ethresear.ch 25040) | https://ethresear.ch/t/25040 |
| 2026-06-03 | EIP-8288 (Buterin, Coratger) "In-mempool signature and proof aggregation" (EL, leanSPHINCS) created | `raw/.../eip-8288.md` |
| 2026-06-07 | EIP-8292 "Post-Quantum Attestation Aggregators" created (Draft) | `raw/.../eip-8292.md` |
| 2026-06-09 to 06-18 | leanBench runs on GCP c4 machines (devnet5 leanVM pin 9d53d2db) | `raw/.../leanBench_results_summary_2026-06.txt` |
| 2026-06-24/29 | Discord: aggregate size answer "≈256 KiB ... 128 KiB if you wait 300 ms more"; potuz objects to the aggregator role; Goldfish "heartbeat committee" of ~256 validators mentioned | `post-quantum.md` 2026-06-24 (emile17, potuz, tcoratger) |
| 2026-06-27 | pq.ethereum.org FAQ last update; roadmap I* PQ key registry -> L* PQ attestations + leanVM -> later full PQ consensus | `raw/.../pq.ethereum.org_home_2026-06-27.txt` |
| 2026-06-30 | leanVM-b (binary-field rewrite) repo created | `gh api repos/leanEthereum/leanVM-b` |
| 2026-09-02 | Last leanSpec commit seen (KoalaBear/Poseidon1 XMSS, lstar fork) | `_clones/lean/leanSpec` HEAD 0b7d33ec |
| 2026-09-03 | leanVM-b merged back into leanVM: "leanVM now uses binary fields by default" (BLAKE2s hash at that time) | leanVM-b README; commit 00f3f046 |
| 2026-09-23 | "Post-Poseidon: Hash Function Variants for Ethereum" (ethresear.ch 26071) | https://ethresear.ch/t/26071 |
| 2026-10-15 | leanSPHINCS: "forest of WOTS" idea from a sig.golf submission | commit 680c9c1c |
| 2026-10-23 | leanVM "Replace BLAKE2S by KECCAK-256" (#636) | commit 4af2cddd |
| 2026-11-08 | leanVM "never serialize the claims alongside the proof, since in practice Ethereum uses bitvectors" | commit log 2026-11-08 |
| 2026-11-09 | "Folding vs full-verifier recursion for PQ signature aggregation in leanVM: measurements and negative results" (ethresear.ch 26227) | https://ethresear.ch/t/26227 |
| 2026-11-13 | leanVM "128 bits field (#751)" | commit log |
| 2026-11-17 | leanVM website benchmarks: 16 subnets x 1,400 leanXMSS, 16->1 recursion | `raw/.../leanVM_site_benchmarks_2026-11-17.json` |
| 2026-11-18 | Kiraly: "EIP-8288: the networking side of recursive aggregation" (ethresear.ch 26263) | https://ethresear.ch/t/26263 |

Status summary: nothing here is on mainnet. Generation-1 signatures and aggregation run in the pq-devnets (lean consensus clients, leanSpec "lstar" fork). EIP-8292 and the registry are drafts/proposals. The roadmap places the key registry at fork I* and PQ attestations with leanVM at L* (pq.ethereum.org, June 2026).

## 3. How it works

### 3.1 From zero: one-time signatures

**Lamport.** Secret key: 2 x 256 random strings; public key: their hashes. To sign a 256-bit digest, reveal for each bit the preimage selected by that bit. One key signs one message; two signatures on different messages reveal both preimages of some bits and allow forgery. (Textbook; no Ethereum source needed.)

**Winternitz (WOTS).** Replace bits by digits in base w. For each digit position i, keep a hash chain: secret start `C_{i,0}`, `C_{i,j+1} = H(C_{i,j})`, public end `C_{i,w-1}`. To sign digit `x_i`, reveal `C_{i,x_i}`; the verifier hashes forward `w-1-x_i` times and compares with the end. Problem: anyone can hash forward, i.e. increase a digit. Classic fix: append a **checksum** `sum(w-1-x_i)` encoded in extra chains; increasing any message digit decreases the checksum, which would require inverting the hash. Registry post 25040 explains the same with a 4-chain example (original vector 2,3,3,1 sum 9; forging chain 0 to 3 forces another chain down, impossible).

**Target-sum / incomparable encodings (the Ethereum variant).** Instead of a checksum, accept only codewords whose digits sum to a fixed target T. Two distinct codewords with the same sum are *incomparable*: each has a digit smaller than the other's, so values revealed for one never sign another. The signer re-randomizes the message hash until the digits hit the target ("grinding"). This removes the checksum chains and, if T is set above the mean, shortens verification. Source: ePrint 2025/055 (incomparable encodings), leanXMSS spec §WOTS+C "Codewords ... This replaces the Winternitz checksum" (`raw/.../leanXMSS_spec_draft_2026-11.tex`), registry post 25040.

- leanSpec/leanSig gen-1: 46 chains, base 8 (digits 0..7), target sum 200. Uniform mean would be 46 x 3.5 = 161; "a higher target sum means fewer hash evaluations at verification — here, 46 × 7 - 200 = 122 chain hashes in total, versus 161 if the target sat at the mean" (25040). Up to `MAX_TRIES = 100_000` encoding attempts. The message hash uses the **aborting hypercube** construction (ePrint 2026/016 "Aborting Random Oracles", §6.1): each KoalaBear element is split into Z=8 base-8 digits using `Q * BASE^Z = P - 1` (Q=127); the value P-1 is rejected (probability ~4.7e-10). Source: `leanSpec/src/lean_spec/spec/crypto/xmss/encoding.py`, `constants.py`.
- leanXMSS gen-2 (WOTS+C): v=58 chains of 4 positions (digits 0..3), target T=106, 16-byte digest; a codeword requires digits 58..63 to be zero and the sum to be 106; probability of a codeword ≈ 2^-20, so signing tries ≈ 2^20 randomizers (one Keccak-f permutation each), capped at `A_max = 2^32`; verification walks `3v - T = 68` chain steps per layer. Source: leanXMSS spec §3-5.

### 3.2 Many-time: Merkle tree of one-time keys (XMSS) and "synchronized" signatures

XMSS puts the public keys (leaves) of 2^h one-time keys under a Merkle tree; the root is the long-term public key. A signature = leaf index + OTS signature + authentication path (h sibling hashes). Verifier recomputes the leaf from the OTS signature and walks the path to the root.

**Synchronized / stateful in Ethereum.** The leaf index is the slot (gen-1 "epoch", renamed `leaf_index` in leanVM 2026-09-29). Because a validator must sign at most one attestation per slot anyway (double voting is slashable), the protocol clock replaces the error-prone signer state of generic XMSS. leanVM doc §1: "using each Ethereum epoch as the nonce, statefulness is no longer an issue when attesting: double signing is already a slashable offense". Registry post: "validators are required to sign exactly once per epoch. This strict timeline allows us to bypass the significant verification overhead of fully stateless schemes (like SPHINCS+, which requires roughly 10x more hashes at verification)". EIP-8288 rationale contrasts "counter-based stateful signatures (leanXMSS) that the consensus layer can use because it needs to enforce one-signature-per-slot anyway".

**What "stateful" means operationally.**
- Each (key, leaf index) pair must sign at most one message. leanSig README: "each pair of secret key and epoch must not be used twice as input to `sign`". leanXMSS spec: "**A leaf index must never sign two different messages**: their two codewords would reveal every chain at the smaller of their two positions." Signing the same message again at the same index is deterministic and returns the same signature (harmless), but the security theorem does not cover it.
- Reusing a slot with a different message breaks the key (anyone can then forge at that leaf), in addition to being a slashable double vote.
- Because proposers and attesters sign in the same slot, leanSpec gives each validator **two keys**: `attestation_public_key: Bytes52` and `proposal_public_key: Bytes52` (`leanSpec/.../lstar/containers/validator.py`). Discord 2025-08-21: "the solution to that could be a second key to sign that" (proposal). Test keys ship both (`leansig-test-keys/prod_scheme/*.json` keys `attestation_keypair`, `proposal_keypair`).
- **Exhaustion:** a key has a finite activation window; outside it no valid signature exists. Registry post: "once a validator exhausts their available leaves, they simply lose the ability to produce valid signatures"; no protocol bounds are recorded. A reply (TMerlini, 2026-08-19) notes exhaustion does not handle compromise; a separate revocation path would be needed.
- **Key generation / memory:** top-bottom split. The 2^32 tree is cut into a top tree of height 16 and 2^16 bottom trees of height 16. The signer keeps the top tree plus a sliding window of two bottom trees (current and next); each bottom tree covers 65,536 slots (~9 days at 12 s; registry post). leanSig: `sk.advance_preparation()` must be called "as soon as half of the current prepared interval has passed". Activation slots aligned to 65,536-slot boundaries. Only secret: a 32-byte PRF seed (SHAKE128 in gen-1; Keccak-derived `S = H("leanXMSS" || S_0)` in gen-2). Cached trees are public data.
- **Sizes of stored key material:** gen-1 prod test key: public key 52 bytes, secret key (with prepared trees) ~8.39 MB hex-decoded (16,781,192 hex chars per keypair, `leansig-test-keys/prod_scheme/0.json`). Registry post: "operational key file ... around tens of megabytes".
- **Key generation time:** gen-1: registry post "on the order of hours on a modern multi-core machine (e.g., 8-16 cores)"; Discord 2025-08-14 "keygen: 3.5h on a 10-core Macbook Pro for 8 years of lifetime"; lifetime 2^10 took 12 s with 71 KB secret key (boma_naps, older parameters). Gen-2 leanXMSS: key generation builds only the top tree (`212 * 2^16 - 1` Keccak-f permutations ≈ 1.4e7, seconds), each bottom tree is built when first used: "Key generation builds the top tree, and the signer builds each bottom tree when it first signs in it" (leanXMSS spec §5).

### 3.3 Gen-1 parameters (leanSpec PROD_CONFIG = leanSig `SIGAbortingTargetSumLifetime32Dim46Base8`)

From `leanSpec/src/lean_spec/spec/crypto/xmss/constants.py` (commit 0b7d33ec, 2026-09-02) and `leanSig/src/signature/generalized_xmss/instantiations_aborting.rs`:

| Constant | Value |
|---|---|
| Field | KoalaBear, `P = 2**31 - 2**24 + 1`, `P_BYTES = 4` |
| Hash | Poseidon1 (Hades design, ePrint 2019/458) over KoalaBear, widths 16 (chains) and 24 (tree, message sponge); compression mode `Truncate(Permute(x)+x)` |
| `LOG_LIFETIME` | 32 (must be even: top/bottom split) |
| `DIMENSION` (v) | 46 |
| `BASE` | 8 |
| `Z`, `Q` | 8, 127 (`Q * BASE^Z == P - 1`) |
| `TARGET_SUM` | 200 |
| `MAX_TRIES` | 100_000 |
| `PARAMETER_LENGTH` | 5 field elements (20 bytes) |
| `TWEAK_LENGTH_FIELD_ELEMENTS` | 2 |
| `MESSAGE_LENGTH_FIELD_ELEMENTS` | 9 |
| `RAND_LENGTH_FIELD_ELEMENTS` | 7 (28 bytes) |
| `HASH_LENGTH_FIELD_ELEMENTS` | 8 (32 bytes, ~248 bits) |
| `CAPACITY` | 9 |
| Tweak prefixes | chain `0x00`, tree `0x01`, message `0x02` |
| PRF key | 32 bytes |

Sizes computed by `SIGNATURE_LENGTH_BYTES`: path 32 x 8 x 4 = 1,024 B; rho 7 x 4 = 28 B; chain values 46 x 8 x 4 = 1,472 B; 3 SSZ offsets = 12 B; **total 2,536 bytes**. Public key = root (8 FE) + parameter (5 FE) = **52 bytes** (SSZ `Bytes52`). SSZ `Signature` container: `path`, `rho`, `hashes`, with a validator pinning list lengths to exactly LOG_LIFETIME siblings and DIMENSION hashes (prevents malleable encodings).

Older leanSig instantiations (original paper, `instantiations_poseidon.rs`): lifetimes 2^18 and 2^20, target-sum encodings with w = 1, 2, 4, 8 bits (155, 78, 39, 20 chunks), hash length 7 FE. The registry post (2026-06) describes 64 chains of 32-byte values (2,048 B) and a 3,112-byte signature while its parameter table says 46 chains; 3,112 B matches the earlier "Dimension 64, Base 8" top-level instantiation discussed on Discord 2025-08-20. Conflict recorded in §9.

### 3.4 Gen-2: leanXMSS over Keccak (leanVM main, Nov 2026)

From `leanVM/doc/lean_xmss/main.tex` ("leanXMSS for Ethereum PQ-Consensus, specification draft"):

- Two layers of XMSS (RFC 8391) of height h=16 over WOTS+C one-time keys; top tree root is the public key; key b of the top tree signs the root of bottom tree b; leaf index `idx < 2^32`, bottom tree `b = floor(idx/2^16)`.
- Hash: Keccak-256 (Ethereum padding byte 0x01, not FIPS 0x06); tweakable hash `Th(P, A, M) = H_0(P || A || M)`, first 16 bytes of output; 16-byte public parameter P, 16-byte address A (type, layer, indices).
- Parameters: v=58, T=106, h=16, A_max=2^32. Message m is 32 bytes.
- **Public key 32 bytes** (root || P, 16+16). **Signature 2,404 bytes** = 4 (index) + 1,200 (bottom layer) + 1,200 (top layer); each layer is `16(1+v+h) = 1200` bytes (randomizer, 58 chain values, 16 path nodes).
- **Verification: 186 Keccak-f[1600] permutations** (per layer 1 digest + 68 chain steps + 8 leaf + 16 path = 93).
- Signing: ≈2^20 trials per signature amortized (top layer ground once per bottom tree); tree build `212 * 2^h - 1` permutations.
- Security: classical bound `(q + 2^10) * 2^-127` proved in Lean 4 (VCVio), random-permutation model for Keccak-f; ~127.2 bits shown tight by an explicit attack; quantum security "expect about 64 quantum bits, NIST category 1", not proved ("This remains a conjecture").
- Threshold signing sketch (PRAWNS-style): public data 48 bytes per chain = 182 MB per bottom tree, 7.3 GB per year of 12 s slots; MPC alternative ~55 GB sent per operator per bottom tree (70 KB/s).
- The 1.17 KiB figure in EIP-8292 ("the instance currently used by the leanVM aggregation engine is about 1.17 KiB") matches one 1,200-byte layer, i.e. likely a single-layer instance used by leanVM at the time (June 2026); not confirmed.

leanSPHINCS (for EL accounts, EIP-8288; also aggregated by leanVM): SLH-DSA-like on Keccak-256 with WOTS+C, three-layer hypertree, public key 32 bytes, **signature 7,740 bytes**, verification 515 Keccak-f permutations, lifetime 2^30 signatures per key, NIST level 1 target (`leanVM/doc/lean_sphincs/main.tex`). sig.golf (leanSPHINCS competition, not yet open) scores "signature bytes times worst-case verification work" with 32-byte public keys, security 124 bits at 2^20 signatures and 100 bits at 2^32, signing ≤1.5 s, keygen ≤60 s (`sig.golf-dev/README.md`). ots.golf scores one-time-signature verification cost.

### 3.5 Size and time comparison table

Sizes are exact where a source is given. Timings are only those found in fetched sources; blanks mean no primary measurement was read in this research (see §9). "Agg" = can many signatures over one message be combined natively.

| Scheme | Public key | Signature | Sign time | Verify time | Security | Agg | Source |
|---|---|---|---|---|---|---|---|
| ECDSA secp256k1 (Ethereum tx) | 33 B compressed / 64 B raw (address = 20 B hash) | 65 B (r, s, v) | - | - | ~128-bit classical, 0 PQ | no | Ethereum yellow paper (not re-fetched) |
| Ed25519 | 32 B | 64 B | - | - | ~128-bit classical, 0 PQ | no | RFC 8032; 64 B also quoted in ethresear.ch 26003 |
| BLS12-381 (Ethereum min-pubkey) | 48 B | 96 B; aggregate also 96 B | - | aggregate of 10k: "~1ms (essentially two pairings)", aggregation "10ms (just 10k G_1 additions)" (asn, estimate) | ~128-bit classical (estimates lower), 0 PQ | yes, point addition + pairing | EIP-8292 Motivation; ethresear.ch 22282 reply #3 |
| ML-DSA-44 (FIPS 204) | 1,312 B | 2,420 B | - | - | NIST cat. 2 | no | ethresear.ch 26003 table (links FIPS 204) |
| ML-DSA-65 (FIPS 204) | 1,952 B | 3,309 B | - | - | NIST cat. 3 | no | FIPS 204 Table 2 (not re-fetched, §9) |
| FN-DSA/Falcon-512 (draft FIPS 206) | 897 B | 666 B | - | - | NIST cat. 1 | no (LaBRADOR proof: 74 KB for 10k) | ethresear.ch 26003; 22282 |
| SLH-DSA-128s (FIPS 205) | 32 B | 7,856 B | "slower than Ed25519 by four orders of magnitude" | - | NIST cat. 1 | no | ethresear.ch 26003 |
| SLH-DSA-128f (FIPS 205) | 32 B | 17,088 B | - | - | NIST cat. 1 | no | FIPS 205 Table 2 (not re-fetched, §9) |
| XMSS RFC 8391 SHA2_10_256 | 64 B (root+seed) | 2,500 B | - | - | 256-bit hash | no | RFC 8391 (not re-fetched, §9) |
| leanSig gen-1 (KoalaBear, Poseidon1, 2^32, v=46, w=8) | 52 B | 2,536 B | 4.3 ms (M1 Max), 7.5-9.1 ms (GCP n1-standard-4) | 0.4 ms (M1 Max), 0.8 ms (n1-standard-4) | target ~128-bit classical / 64-bit quantum | via SNARK | leanSpec constants.py; leanBench results 2026-06 |
| leanSig as described in registry post | 52 B | 3,112 B | - | - | same | via SNARK | ethresear.ch 25040 |
| leanXMSS gen-2 (Keccak-256, 2x16 layers, v=58) | 32 B | 2,404 B | about 2^20 Keccak-f trials amortized | 186 Keccak-f permutations | 127-bit classical proved; ~64-bit quantum conjectured | via SNARK | leanVM/doc/lean_xmss |
| leanSPHINCS (Keccak, stateless, 2^30 sigs) | 32 B | 7,740 B | - | 515 Keccak-f permutations | NIST cat. 1 target | via SNARK | leanVM/doc/lean_sphincs |
| leanVM aggregate (any number of leanXMSS) | bitfield + registry keys | 209 KiB (1,400 sigs, rate 1/4); 303 KiB after 16-to-1 recursion | 0.24-1.15 s prove (machine-dependent) | 4.5-7 ms | 125-bit ROM / 62-bit QROM soundness (README) | recursive | leanVM README, site benchmarks |

### 3.6 Why BLS aggregation is cheap and hash-based signatures cannot be aggregated algebraically

BLS (folding post 23639, EIP-8292): signature `s_i = sk_i * H(m)`; aggregate = sum of curve points; verification of n signers on one message: build `sum pk_i` from the bitfield (n cheap additions), then one pairing equation `e(sum s_i, g) = e(H(m), sum pk_i)` (two pairings). The aggregate is 96 bytes regardless of n; the beacon chain carries `aggregation_bits` (one bit per committee member) next to it. Anyone can aggregate, non-interactively, and aggregates combine further by adding points when bitfields do not overlap.

Hash-based signatures have no algebraic structure: a signature is a set of hash preimages plus Merkle paths, checked only by recomputing hashes. No operation maps two signatures into one shorter object that is still verifiable. EIP-8292: "there is no cheap way to combine many signatures into one short object ... N signatures cost roughly N times as much." The generic compression is a succinct proof of "valid signatures exist for these (public key, message) pairs". Registry post: with ~1 million validators each sending ~3.1 KiB, aggregators would need "3 GiB per slot".

### 3.7 SNARK-based aggregation: what is proven and how

**Statement, gen-1 (leanSpec `lstar/containers/aggregation.py`).** `SingleMessageAggregate(participants: AggregationBits, proof: ByteList512KiB)`. `aggregate(children, raw_xmss, message, slot)` proves every raw `(validator_index, public_key, signature)` is a valid XMSS signature on `message` at leaf `slot`, and every child proof verifies; the output covers the union of participants. "The message and slot stay outside the proof. The verifier rederives them from the block body." The verifier supplies the public keys of exactly the validators set in the bitfield, in order, from the state registry ("compact public-key-free representation"). `MultiMessageAggregate(proof)` merges single-message proofs over distinct messages into one block proof; `split_by_message` recovers a component. `LOG_INVERSE_RATE = 2` in production (code rate 1/4), 1 in tests. Size cap 512 KiB.

**Statement, gen-2 (leanVM doc §10 "Ethereum use cases").** A claim is a `(public key, message)` pair. A node publishes a subset of the claims supported by its raw signatures and verified children (default: sorted, deduplicated union). The VM public input is the Keccak-256 hash of: 32-byte Fiat-Shamir IV, 32-byte leanXMSS claim-list digest, 32-byte leanSPHINCS claim-list digest, 32-byte DA digest, and a deferred bytecode-evaluation claim. Each list digest hashes the sorted claims at 64 bytes per pair. Coverage is enforced with write-once memory: each published claim is supported by a direct check or a verified child. Recursion defers one evaluation of the bytecode multilinear; only the root's claim is checked natively. leanVM commit 2026-11-08: claims are never serialized with the proof "since in practice Ethereum uses bitvectors to communicate the validator pubkeys".

**Proving system.**
- Gen-1 leanMultisig: minimal Cairo-inspired zkVM; SuperSpartan with AIR optimizations, Logup for buses, WHIR multilinear PCS (ePrint 2024/1586) with polynomial stacking; KoalaBear base field with degree-5 extension; Poseidon precompile proven with GKR; "123 bits of provable security" (registry post). Limits: "capping leanVM at roughly 16M cycles and 2M Poseidons to prevent Logup multiplicity overflows" (registry post); EIP-8288 cites "the `2**24` trace length limit inherent to KoalaBear".
- Gen-2 leanVM (Nov 2026): fields `K = GF(2)[x]/(x^64+x^4+x^3+x+1)` and `E = K[y]/(y^2+xy+1)` (128-bit; one VM word = one E element); WHIR in Ligerito form with affine combiners (ePrint 2026/2863); Keccak-256 as the only hash, proven by GKR (Hashcaster 2); Binius-style ring switching; "125-bit ROM (62-bit QROM) soundness", "no proximity gap conjecture", Lean 4 formal verification in progress; two Rust provers (stable, experimental) that output identical proofs. ISA tables: XOR, MUL, SET, DEREF, JUMP, KECCAK. "leanVM is not (yet) production ready." Proofs are not zero-knowledge.

**Recursion.** One guest program (`guests/lean_ethereum.py`, self-referential, compiled to a fixed point) verifies raw signatures, blob encodings and child proofs of itself. Any aggregates can be merged (overlap allowed), including aggregates over different messages (Discord 2026-06-24, emile17). A single vote cannot be extracted from an aggregate and repacked; the whole child proof must be recursed (Discord 2025-10-09, tcoratger). With BLS, repacking also takes the whole aggregate (potuz, same thread).

### 3.8 Benchmarks (prover time, proof size, verifier time)

leanVM README (M4 Max, 12P+4E cores, 48 GB, CPU only; read 2026-11-18, experimental prover):

| Workload | Cycles | Proof | Prove | Peak RAM | Verify |
|---|---|---|---|---|---|
| 1,400 leanXMSS, rate 1/4 | 1,147,761 | 209.4 KiB | 0.885 s (1,581 sig/s) | 5.0 GiB | 4.522 ms |
| 500 leanSPHINCS, rate 1/2 | 2,757,351 | 294.1 KiB | 0.986 s (507 sig/s) | 4.6 GiB | 5.341 ms |
| 2-to-1 recursion over 1,400-sig leaves (leaf rate 1/4, rate 1/2) | 431,087 | 270.5 KiB | 0.146 s | 0.9 GiB | 6.921 ms |
| 32 blobs LeanDA | 2,602,234 | 289.8 KiB | 0.643 s | 4.3 GiB | 5.466 ms |

leanVM website benchmark (`doc/site/benchmarks.json`, commit 29077b733, 2026-11-17), scenario "16 subnets, 1,400 leanXMSS each; Aggregation, one proof per subnet; Recursion 16 -> 1, one proof per slot; 716,800 validators = 32 slots x 16 subnets x 1,400 signatures". Proof sizes: aggregation 209 KiB, recursion 303 KiB. Times (s) / peak RAM (GB) at 4 threads, 8 threads, all threads:

| Machine | Aggregation 4 / 8 / full | Recursion 16->1 4 / 8 / full |
|---|---|---|
| Apple M4 Max (16 cores) | 1.149 / 0.817 / 0.748 (5.0-5.2 GB) | 1.229 / 0.894 / 0.829 |
| Hetzner AX42, Ryzen 7 PRO 8700GE (8c/16t, AVX-512) | 1.754 / 1.124 / 1.121 (3.4-3.5 GB) | 1.945 / 1.322 / 1.333 |
| Hetzner EX63, Core Ultra 7 265 (20 cores, AVX2) | 1.978 / 1.134 / 0.871 | 2.257 / 1.358 / 1.047 |
| AMD EPYC 9355P (32c/64t) | 1.077 / 0.567 / 0.242 | 1.245 / 0.706 / 0.366 |

leanBench (gen-1 KoalaBear leanVM, devnet5 pin 9d53d2db, rate 1/4, GCP Granite Rapids, June 2026; tree times include the leaves; `raw/.../leanBench_results_summary_2026-06.txt`). p50 prove time:

| Machine | 125 | 250 | 500 | 1000 | 2x500 tree | 8x500 tree |
|---|---|---|---|---|---|---|
| c4-standard-4 (2 cores) | 1.32 s | 2.46 s | 4.86 s | 9.93 s | 12.4 s | 50.4 s |
| c4-standard-8 (4 cores) | 0.76 s | 1.41 s | 2.76 s | 5.63 s | 7.19 s | 29.1 s |
| c4-standard-16 (8 cores) | 0.45 s | 0.87 s | 1.67 s | 3.26 s | 4.29 s | 17.2 s |
| c4-standard-32 (16 cores) | 0.35 s | 0.63 s | 1.20 s | 2.44 s | 3.20 s | 12.5 s |
| Proof size | 188 KiB | 196 KiB | 208 KiB | 230 KiB | 197 KiB root | 230 KiB root |

On c4-standard-16 the recursion-only cost of 2x500 is about 4.29 - 2 x 1.67 = 0.95 s. Older pins were much slower (n1-standard-4, devnet4/5 pin b00d6ba3, 2026-06-09: 125 sigs 8.1 s, 500 sigs 33.2 s). leanBench machine tiers: c4-standard-8 "Full Node tier", c4-standard-16 "Attester tier" (EIP-7870-anchored, `scripts/cloud/remote_bench.py`). EIP-8292 quotes the same suite: 1,000 signatures in ~11.0 s (2 cores), ~3.7 s (8 cores), ~2.6 s (16 cores); proof ~185 KiB (125) to ~227 KiB (1000); memory ~1.5 to ~6.6 GiB.

Measured cost anatomy (ethresear.ch 26227, leanVM df7d122, binary field, Keccak, M2 8 GB): leaf of N signatures ≈ 18.5k + 805.7 N cycles, 186.5 Keccak calls per signature; 1,500 signatures = 1,227,023 cycles, 265.1 KiB proof; merge of n children ≈ 19.4k + 186.8k n cycles; inside a merge one child's WHIR opening is 55% of its cost. A 250-signature leaf proves in ~1.0 s on the M2. Proving time jumps 1.4-1.8x when the committed size crosses 2^25 to 2^26 words; 5 leaves x 300 beats 6 x 250 (deadline 2.24 s vs 3.11 s).

Proof size vs rate (Discord 2026-06-24, emile17): "≈ 256 KiB. If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB"; size grows as O(log n log log n). Registry post: "a 2-to-1 recursive proof takes less than a second ... roughly 128 KiB to 350 KiB depending on the PCS rate".

Lattice comparison (ethresear.ch 22282, single thread i5-11400H): LaBRADOR + Falcon-512, 10,000 signatures: 74.07 KB proof, 5.96 s prove, 2.65 s verify (3,000 sigs: 77.83 KB, 1.69 s, 0.77 s). Hash-based comparator in the same post (8,192 sigs, 4 threads, 2025): 1.7 MB proof, 5 s prove, 106 ms verify.

### 3.9 Aggregation topology on the network

**Today's BLS pipeline (for comparison).** Validators are split into committees per slot; each attester publishes its single-signature attestation on one of 64 `beacon_attestation_{subnet_id}` gossip subnets; a few committee members selected by a secret signature-based selection proof aggregate (point addition, cheap) and publish `aggregate_and_proof` on a global topic; the proposer packs aggregates (96 B signature + bitfield each) into the block (EIP-8292 "Not the same as today's committee aggregator"; folding post 23639). Aggregation is cheap enough that it is a randomly assigned duty of ordinary validators.

**PQ pipeline in leanSpec (gen-1 devnets).**
- Gossip topics: `/leanconsensus/{network_name}/{topic_name}/ssz_snappy` with topic names `block`, `attestation_{subnet_id}`, `aggregation` (`leanSpec/src/lean_spec/node/networking/gossipsub/topic.py`). ENR `attnets` with 64 bits.
- Subnet assignment: `validator_index.compute_subnet_id(ATTESTATION_COMMITTEE_COUNT)` (modulo); `ATTESTATION_COMMITTEE_COUNT = 1` in the current config, so all votes share one subnet in devnets.
- Slot: `SECONDS_PER_SLOT = 4`, `INTERVALS_PER_SLOT = 5` (800 ms each). Interval 0: block arrives, pending votes accepted; attesters vote early in the slot; **interval 2: aggregators bundle the slot's votes into proofs and broadcast them**; interval 3: safe target update (fast confirmation); interval 4: accept remaining votes (`lstar/timeline.py`). So an aggregator has roughly one interval (0.8 s) of budget before interval 3 in this design.
- Aggregator role: a static node flag `--is-aggregator` with optional `--aggregate-subnet-ids`; it must also run validators (`cli/bootstrap.py`). No protocol selection.
- Aggregation algorithm (`lstar/aggregation.py`): for each `AttestationData` with fresh evidence: (1) greedy set cover over existing proofs, new payloads before known payloads, ties broken by encoded bytes for determinism; (2) fill with raw gossip signatures of uncovered validators, sorted by index; (3) prove one `SingleMessageAggregate` covering all; skip if no raw signature and fewer than two children. Output gossiped as `SignedAggregatedAttestation(data, proof)`.
- Block: `BlockBody.attestations` carries `AggregatedAttestation(aggregation_bits, data)`; signatures are folded into one `SignedBlock.proof: MultiMessageAggregate` covering all attestations **and** the proposer's signature over the block root. `MAX_ATTESTATIONS_DATA = 8` distinct attestation messages per block. `VALIDATOR_REGISTRY_LIMIT = 2**12` (4,096) in devnets.

**EIP-8292 (Draft, 2026-06-07).** Validators partitioned across `SUBNET_COMMITTEES` (TBD) gossip subnets. Any node MAY opt in as aggregator (not stake-gated, not secretly selected); it MUST subscribe to at least one subnet and, per distinct attestation message, prove the signatures into one aggregate and gossip it on the aggregation topic within leanSpec's aggregation interval. A node with stake at least `SUBNET_COMMITTEES * 32 ETH` SHOULD be a **super-aggregator** covering all subnets (analogy with PeerDAS super-nodes). Levels: leaf aggregation (aggregator), recursive aggregation of partial aggregates of the same message (aggregator), block-level merge across up to `MAX_ATTESTATIONS_DATA = 8` messages (proposer). Targets: proof hard bound 512 KiB, typical 185-230 KiB, "propagate a roughly 256 KiB proof in under one second". No explicit rewards yet.

**Scale assumed by leanVM benchmarks (Nov 2026).** 716,800 validators = 32 slots x 16 subnets x 1,400 signatures: every validator votes once per 32 slots (an epoch-style rotation), 22,400 signatures per slot, 16 subnet aggregators each proving 1,400 signatures (209 KiB proof), then one 16-to-1 recursion per slot (303 KiB). On a 32-core EPYC both steps take 0.24 s + 0.37 s; on an 8-core Ryzen 1.12 s + 1.33 s.

**Gossiped sizes at each stage (combining sources).**
- Raw vote: attestation data + 2,536 B (gen-1) or 2,404 B (gen-2) signature. Per subnet of 1,400 voters: ~3.4-3.6 MB of raw signatures per slot reaching the aggregator(s).
- Subnet aggregate: ~190-230 KiB (gen-1, rate 1/4) or 209 KiB (gen-2) plus the bitfield (one bit per validator: 1,400 bits = 175 B per subnet; 1M validators = 125 KB if global).
- Recursive/slot aggregate: 270-303 KiB; block proof one `MultiMessageAggregate` ≤ 512 KiB.
- Discord 2026-06-24 (potuz): "the proposer will be able to pack 31K attestations, evenly split among 8 different heads, with the proof to verify them in 256KBytes, is this the expectation?"; answer: yes, aggregates can be merged further.

**Time budget.** leanSpec: aggregation at interval 2 of a 4 s slot. EIP-8292: aggregation must finish within the slot's aggregation interval; proving latency, not size, sets the hardware floor. Arian Araghi (26227) assumed 1, 2 or 4 s intervals and 512 or 1,500 signatures per aggregator and asked leanSpec to fix them. Recursion depth in published designs: leaf + one recursion level (subnet -> slot) + proposer merge; leanBench measures fan-in 2/4/8.

**Hardware assumptions.** EIP-8292: aggregators at least at the EIP-7870 full-node baseline; measured envelopes 2.6 s (16 cores) to 11 s (2 cores) for 1,000 signatures (gen-1). tcoratger (Discord 2026-06-29): aggregation is "CPU based and so the aggregator role just requires you to buy a laptop". Validators only verify: ~4.5-7 ms per proof.

### 3.10 PQ validator key registry (ethresear.ch 25040, June 2026)

Authors: Coratger, Wambsgans, Ladislaus, Thiery, Drake. Why: generating XMSS keys requires validators to touch cold storage; doing it early avoids a rush; "the Public Key Registry fork will occur first ... followed by the actual signature switch several forks later". pq.ethereum.org puts the registry at fork **I***, PQ attestations at **L***.

Proposed mechanics:
- New CL operation, e.g. `PostQuantumRegistration`, binding a 52-byte XMSS public key to a validator index. Authorization: L1 signature from the withdrawal address for `0x01`/`0x02` credentials; signature by the current BLS key for legacy `0x00`. Plus a **proof of possession** = one valid XMSS signature over the registration payload, to catch broken keygen years before use.
- Per-block cap, e.g. `MAX_PQ_REGISTRATIONS_PER_BLOCK = 16`; registrations wait in a gossip pool like other operations.
- Sequence/version number to allow rotation; incentives for early registration (priority in PQ activation queue or reward multiplier); near the deadline an inactivity leak or forced exit for unregistered validators.
- **Hash agility**: either tag each key with a hash-function id, or require keys for 2-3 hashes up front (e.g. Poseidon1, BLAKE3, SHA-256) and register the concatenation (104-156 bytes).
- 1M validators x 52 B ≈ 52 MiB of state.
Replies: potuz (2026-06-03): register hashed keys now with existing tooling and decide the scheme later; 71104: a CRQC recovers BLS secret keys from public keys, field choice matters for uniform keys; uink45: smart-contract withdrawal addresses cannot sign; asn (from Gotti and Benedikt): drop the per-validator public parameter by using `H(validator_index)` or moving it into the signature; b-wagn (2026-06-22): the real question is whether signatures fit in one MTU (sub-MTU parameter note https://notes.ethereum.org/@b-wagn/r1kf3JEbGx), he prefers conservative parameters; TMerlini: exhaustion does not revoke compromised keys; chugarchugarr (2026-09-07): let the current withdrawal authority advance a monotonic registry generation, using EIP-7002-style execution requests so contracts can authorize.
Note that gen-2 leanXMSS changes the registered object to a 32-byte key with a 16-byte public parameter, which is one reason hash agility matters.

## 4. Decision records

**D1. Hash-based signatures (XMSS family) for validators, not lattices.**
- Options: lattice (ML-DSA, Falcon with LaBRADOR aggregation), hash-based stateful (XMSS), hash-based stateless (SPHINCS+), isogeny/multivariate.
- Why: registry post: hash-based signatures "stand out due to their conceptual simplicity, ease of implementation, and reliance on highly conservative ... assumptions"; lattice parameter selection "is highly complex, and their security proofs often rely on techniques with uncertain implications in a post-quantum setting". Folding post: lattice assumptions carry "an element of long-term risk", citing improved hybrid attacks (ePrint 2025/1910). Lattice aggregation verify time 2.65 s for 10k Falcon is "the biggest obstacle" (22282) and longer than a slot. ethresear.ch 26003 (Sept 2026) summarises: "the broader internet is converging on lattices, Ethereum on hashes"; small 32-byte hash public keys matter when keys live in state and signatures are aggregated anyway.
- Consequences: no native aggregation, so a SNARK and an aggregator role are required; signatures 2.4-3.1 KB.
- Status: chosen direction for devnets and roadmap; tcoratger (25040 #4): "even the signature scheme itself is not 100% confirmed".

**D2. Stateful/synchronized XMSS keyed by slot, not stateless SPHINCS+.**
- Options: XMSS with leaf = slot; SPHINCS+/SLH-DSA (stateless); separate keys per duty.
- Why: one signature per slot is already enforced (slashing), so the state problem disappears; SPHINCS+ "requires roughly 10x more hashes at verification" (25040). Gen-2 numbers: 186 vs 515 Keccak-f permutations, 2,404 vs 7,740 bytes.
- Consequences: separate proposal and attestation keys; finite lifetime; keygen hours (gen-1); validator that signs two messages in one slot loses key security. EL accounts take the stateless leanSPHINCS path (EIP-8288) because users have no slot clock.
- Status: specified in leanSpec (gen-1) and leanVM docs (gen-2).

**D3. Lifetime 2^32 with top/bottom trees.**
- Options: 2^18, 2^20, 2^24-2^27 (Discord estimate for production with 4 s slots), 2^32.
- Why: 2^32 lets every validator pick its own activation window; signature path length is fixed (32 nodes) regardless; top-bottom split keeps memory O(sqrt(lifetime)). Registry post: 2^32 slots ≈ 1,632 years at 12 s.
- Status: leanSpec `LOG_LIFETIME = 32`; leanXMSS 2 x 16 layers (same 2^32 leaves but a signature per layer).

**D4. Target-sum (incomparable) encoding instead of WOTS checksum; target above the mean.**
- Why: removes checksum chains, fewer chain hashes to verify (122 vs 161 in gen-1), cheaper inside the SNARK; signer pays grinding. Gen-2 WOTS+C uses a counter-based randomizer so each trial is exactly one permutation.
- Status: specified.

**D5. Hash function: Poseidon2 -> Poseidon1 (KoalaBear) -> Keccak-256 (binary-field leanVM).**
- Options: Poseidon2, Poseidon1, SHA-256, BLAKE2s/BLAKE3, Keccak-256, Monolith.
- Why: algebraic hashes are cheap to prove but "recent cryptanalysis ... (ePrint 2026/306) are forcing us to reconsider relying solely on Poseidon2" (25040, June 2026). leanMultisig moved to Poseidon1 in March-April 2026. In Sept 2026 leanVM moved to binary fields, first with BLAKE2s, then (2026-10-23) to Keccak-256, proven by GKR; README security list: "a traditional hash function (Keccak-256)". EIP-8288 (June) still says BLAKE2s now, "BLAKE3 the leading choice to replace it". Keccak-256 is already Ethereum's hash.
- Consequences: leanSpec (KoalaBear/Poseidon1) and leanVM (Keccak) diverge; public key size changes from 52 to 32 bytes; devnet test keys become obsolete; registry must be hash-agile.
- Status: leanVM main uses Keccak; leanSpec not updated as of its 2026-09-02 commit; open.

**D6. Field: KoalaBear vs Goldilocks vs binary towers.**
- Arguments for KoalaBear (25040): 4-byte elements pack in SIMD, cube S-box (gcd(3, p-1) = 1), 2-adicity 24 sufficient with WHIR. Against: Logup overflow caps (16M cycles, 2M Poseidons); Goldilocks would be ~2x slower. Binary fields with GKR-proven Keccak removed the need for an algebraic hash and reached higher throughput (README: 1,581 leanXMSS/s on M4 Max vs ~1k/s quoted in the registry post).
- Status: leanVM uses GF(2^64)/GF(2^128) since Sept-Nov 2026.

**D7. Aggregation by full-verifier recursion in a minimal zkVM (Path A), not folding/accumulation (Path B).**
- Options: zkVM recursion (leanVM); lattice folding (Neo); hash-based split accumulation (WARP, Arc).
- Why: 23639 lays out the trade-off: Path B is faster per merge but needs a final decider and moves witness data availability into P2P ("pushes complexity out of the cryptographic core and into the P2P protocol layer"); Path A is general (also verifies leanSPHINCS, LeanDA, any STARK). Measurements (26227, Nov 2026): folding leanXMSS verification directly is ~450x slower; folding the leanVM step relation 4.7x slower per witness element; accumulating WHIR claims spends 57k cycles to save 46k; an accumulator would gossip ~1 GiB witness instead of a 265 KiB proof.
- Status: Path A in use; Path B open but disfavoured by data.

**D8. Opt-in aggregator role, separate from proposers (EIP-8292).**
- Options: every validator/committee member aggregates (BLS style); proposer aggregates everything; opt-in heavier nodes; no aggregators (potuz's ephemeral BLS keys).
- Why: proving is too heavy for home stakers on the critical path; verification stays cheap for all. Mitigations: multiple aggregators, soft targets on proof size/time.
- Objections: potuz (Discord 2026-06-24/29): dislikes "the whole finality gadget ... gatekeeped by a smaller set of aggregators" and that off-chain fork choice may differ from on-chain inclusion. Justin Drake (2026-05-04): ephemeral BLS keys conflict with slashing and need frequent re-registration.
- Status: Draft EIP; static flag in devnets; incentives open.

**D9. Signer identity by bitfield + registry, not in the proof.**
- Why: CL needs exact participation for rewards, fork choice and slashing; bitfields are compact (1 bit/validator) and keys come from state. leanVM drops serialized claims (2026-11-08).
- Status: specified (leanSpec `AggregationBits`).

**D10. At most 8 distinct attestation messages per block and one block-level proof.**
- `MAX_ATTESTATIONS_DATA = 8`; the block proof also covers the proposer signature (leanSpec `SignedBlock.proof`). Status: leanSpec lstar.

**D11. Reduce the number of signatures instead (alternatives).**
- One vote per validator per 32 slots (leanVM benchmark scenario), heartbeat committee of ~256 validators driving the non-finalized chain under Goldfish (Discord 2026-06-24; "2Kb x 256 = ~0.5Mb" without aggregation), validator set bounds (Discord channel `validator-set-bounds`). Status: ideas in discussion.

## 5. Numbers worth quoting

- leanSig gen-1: pk 52 B, sig 2,536 B, sign 4.3 ms / verify 0.4 ms on M1 Max (leanBench 2026-06-11).
- leanXMSS gen-2: pk 32 B, sig 2,404 B, verify 186 Keccak-f, signing ≈2^20 trials (leanVM doc, Nov 2026).
- leanSPHINCS: pk 32 B, sig 7,740 B, verify 515 Keccak-f, 2^30 signatures.
- Aggregation 1,400 leanXMSS: 0.885 s, 209.4 KiB, verify 4.5 ms (M4 Max, README 2026-11-18); 0.242 s on EPYC 9355P full threads.
- 16-to-1 recursion: 0.37-1.33 s depending on machine, 303 KiB (site benchmarks 2026-11-17).
- 2-to-1 recursion: 0.146 s, 270.5 KiB, verify 6.9 ms (README).
- Gen-1 1,000 sigs: 2.44 s (16 cores) to 9.93 s (2 cores), 229-231 KiB (leanBench 2026-06-18).
- Network target: ~256 KiB aggregate propagated in < 1 s (EIP-8292).
- Proof size cap 512 KiB (`ByteList512KiB`).
- 716,800 validators = 32 x 16 x 1,400 (leanVM site).
- Registry: 52 MiB for 1M keys; `MAX_PQ_REGISTRATIONS_PER_BLOCK = 16` (proposal).
- Raw signature bandwidth without aggregation: >3 GiB per slot for 1M validators (25040).
- LaBRADOR Falcon-512 10k: 74.07 KB, 5.96 s, verify 2.65 s (22282, 2025-05).
- BLS 10k: 96 B, ~10 ms aggregate, ~1 ms verify (asn estimate, 22282).
- Merge node mu-25 -> mu-26 time jump 1.4-1.8x (26227).

## 6. Open questions and live debates (late 2026)

1. **Which parameter set ships**: KoalaBear/Poseidon1 leanSig (leanSpec, devnets) vs Keccak/binary leanXMSS (leanVM). leanVM: "This is not the definitive parameter set."
2. **Hash function** (Poseidon vs Keccak/BLAKE3/SHA): 25040 open question 1; 26071 "Post-Poseidon" post; EIP-8288 assumes BLAKE2s -> BLAKE3.
3. **Sub-MTU signatures** and conservative vs optimistic parameters (b-wagn, 25040 #12). Gen-2 2,404 B is still above a 1,280-byte IPv6 minimum MTU; one gen-1 commit was named "Xmss sub mtu ipv6 (#189)" (2026-05-03).
4. **Number of subnets** (`SUBNET_COMMITTEES` TBD in EIP-8292), signatures per aggregator, aggregation interval and recursion depth (26227 asks leanSpec; leanBench topology explorer https://bench.leanroadmap.org/topology.html).
5. **Aggregator incentives and centralization** (EIP-8292 open questions; potuz objections).
6. **Path A vs Path B** (folding) for intra-aggregator merges; 26227 says no gain today.
7. **Security level**: EIP-8292 says leanVM gives "roughly 124-bit classical and 62-bit quantum security, short of the NIST Level 1 target"; README now claims 125-bit ROM / 62-bit QROM.
8. **Registry**: authorization for contract withdrawal addresses, rotation/revocation, hash agility, BLS-to-PQ migration timing and whether both schemes run in parallel (25040 open questions 2-4).
9. **Ephemeral BLS** or other aggregator-free designs (potuz) vs XMSS+SNARK.
10. Optimal aggregation-tree construction listed as open in the survey "From Aggregate Signatures to Aggregate Proofs" (https://hackmd.io/@goatresearch/H1G2tOCwGx, Aug 2026; not read).

## 7. Terms

- **OTS (one-time signature)**: key that may sign one message (Lamport, Winternitz).
- **WOTS / WOTS+ / WOTS+C**: Winternitz OTS with hash chains; "+" adds keyed/tweaked hashing; "C" uses a counter/randomizer so the encoded digest meets a constraint instead of a checksum.
- **Hash chain**: repeated hashing from a secret start to a public end; revealing position j proves knowledge of the earlier positions.
- **Target-sum encoding / incomparable encoding**: valid codewords have digits summing to a fixed T, so no codeword dominates another.
- **Aborting hypercube / aborting random oracle**: message hash that rejects rare outputs so digits are exactly uniform (ePrint 2026/016).
- **Tweakable hash**: hash with a public parameter and a position-dependent tweak/address so every call is domain-separated.
- **XMSS**: Merkle tree whose leaves are OTS public keys; root = public key.
- **Synchronized signature**: many-time signature where each signature is bound to an externally known epoch/slot, used once.
- **Lifetime / activation window**: number of leaves (2^32) / sub-range a key is prepared for.
- **Top-bottom tree**: split of a 2^32 tree into a 2^16-leaf top tree and 2^16 bottom trees.
- **leanSig**: Rust implementation of generalized XMSS (gen-1). **leanXMSS**: name of the consensus scheme; in leanVM it denotes the Keccak two-layer version.
- **leanSPHINCS**: stateless SLH-DSA-like scheme on Keccak for accounts.
- **leanVM (ex-leanMultisig)**: minimal zkVM/recursive SNARK for signature and DA aggregation.
- **WHIR**: Reed-Solomon proximity test / multilinear PCS with fast verification (ePrint 2024/1586). **Ligerito**: PCS (ePrint 2025/1187), WHIR variant used by leanVM.
- **GKR**: interactive proof for layered circuits; used to prove Keccak/Poseidon batches.
- **Logup**: lookup/bus argument.
- **Rate (log inverse rate)**: Reed-Solomon code rate; lower rate = smaller proof, slower prover.
- **Aggregate / Merge**: leaf proof over raw signatures / recursive proof over proofs.
- **Single-message / multi-message aggregate**: proof over one AttestationData / block proof over several.
- **Aggregator, super-aggregator**: opt-in prover node; node with ≥ SUBNET_COMMITTEES x 32 ETH expected to cover all subnets.
- **Folding / split accumulation (Neo, WARP, Arc)**: combine statements without full verification; needs a final decider SNARK.
- **Proof of possession**: signature proving control of a registered key.
- **KoalaBear**: prime 2^31 - 2^24 + 1. **Binary tower field**: GF(2^64) and its extensions.

## 8. Sources

Specs and EIPs
- EIP-8292 "Post-Quantum Attestation Aggregators", Shukla et al., 2026-06-07, Draft. Aggregator role, targets, open questions. `raw/.../eip-8292.md`
- EIP-8288 "In-mempool signature and proof aggregation", Buterin, Coratger, 2026-06-03, Draft. EL use of leanSPHINCS and recursive STARKs; rationale comparing CL and EL. `raw/.../eip-8288.md`
- leanSpec (commit 0b7d33ec, 2026-09-02): `spec/crypto/xmss/*`, `spec/forks/lstar/{aggregation,timeline,config}.py`, `containers/{aggregation,validator,block}.py`, `node/networking/gossipsub/topic.py`. Copies in `raw/.../leanSpec_*.txt`.
- leanXMSS specification draft, leanVM `doc/lean_xmss/main.tex` (Nov 2026). `raw/.../leanXMSS_spec_draft_2026-11.tex`
- leanSPHINCS spec, leanVM `doc/lean_sphincs/main.tex`.
- leanVM document §1, §10 (`raw/.../leanVM_doc_01-introduction.tex`, `leanVM_doc_10-ethereum.tex`).

Repositories
- https://github.com/leanEthereum/leanVM (ex-leanMultisig): README benchmarks, AGENTS.md, commit history (1,703 commits, `_work/pqsig/leanvm_commits.txt`). `raw/.../leanVM_README_2026-11-18.md`, `leanVM_site_benchmarks_2026-11-17.json`
- https://github.com/leanEthereum/leanSig: README, parameter instantiations. `raw/.../leanSig_README.md`
- https://github.com/leanEthereum/leanBench: benchmark harness and June 2026 results. `raw/.../leanBench_results_summary_2026-06.txt`
- https://github.com/leanEthereum/leansig-test-keys: prod keys (52 B pk, ~8.4 MB sk with trees).
- https://github.com/leanEthereum/leanVM-b: binary-field rewrite, merged 2026-09-03.
- sig.golf-dev, ots.golf-dev: competitions for stateless signature and OTS verification cost.
- multilinear-toolkit, fiat-shamir: gen-1 WHIR/sumcheck libraries (not analysed).

Forum posts (ethresear.ch), saved in `raw/pq-signatures-aggregation/er_*.md`
- 25040 PQ Public Key Registry, Coratger et al., 2026-06-05, with replies to 2026-09-07. Key registry, gen-1 parameters, hash/field debates.
- 23639 Folding Approach, Coratger and Setty, 2025-12-11. Path A vs B.
- 26227 Folding vs full-verifier recursion in leanVM, Araghi, 2026-11-09. Measurements, cost model.
- 22282 Lattice-based signature aggregation, Nevado, Kim, Stopar, 2025-05-07. LaBRADOR numbers.
- 26003 Lattice or hash-based, Toolabi, 2026-09-16. NIST sizes, expert views.
- 26263 EIP-8288 networking side, Kiraly, 2026-11-18. Simulation of recursive aggregation gossip (EL, but same mechanics).
- 26261 PQ signature aggregation for EIP-8288, Santos, 2026-11-16. Falcon/ML-DSA/Raccoon inside leanVM.
- 24622 Separator-based participation commitments, Mueller, 2026-04-09.
- 24427 zkMAC "PQ Ethereum without signatures", 2026-03-17 (not read in detail).
- 26071 Post-Poseidon hash variants, 2026-09-23 (not read in detail).
- 26136 ISA for PQ proofs, 2026-10-08 (not read in detail).
- 17386 Signature merging, 2023-11; 21291 PQ tx signatures, 2024-12; 21554 poqeth (saved, not read); 25730 live PQ protocol (saved, not read).

Papers (abstracts in `raw/.../eprint_abstracts.txt`)
- 2025/055 Hash-Based Multi-Signatures for PQ Ethereum (Drake, Khovratovich, Kudinov, Wagner).
- 2025/889 At the Top of the Hypercube (Khovratovich, Kudinov, Wagner).
- 2025/1332 Technical Note: LeanSig for PQ Ethereum.
- 2026/016 Aborting Random Oracles (Herold, Khovratovich, Kudinov, Tessaro, Wagner).
- 2026/306 Skipping Class: algebraic attacks on Poseidon2(b) (Merz, Rodríguez García).
- 2024/1586 WHIR; 2025/1187 Ligerito; 2026/2863 Affine Combiners; 2026/1329 Flock.
- 2023/323 Poseidon2; 2022/778 SPHINCS+C; 2024/311 Aggregating Falcon with LaBRADOR; 2025/294 Neo; 2025/753 WARP; 2024/1731 Arc.

Blog/sites
- https://pq.ethereum.org (FAQ updated 2026-06-27): roadmap I*/J*/L*/M*. `raw/.../pq.ethereum.org_home_2026-06-27.txt`

Discord (`sources/discord/archive/`)
- `post-quantum.md`: 2025-08-14 lifetime/keygen; 2025-08-21 second key for proposals; 2025-10-09/11 Aggregate/Merge and 1000 sig/s target; 2025-12-03 devnet-2 sizing; 2026-06-24..07-01 proof size, aggregator objections, ephemeral keys.
- `cryptography.md` 2026-05-04: potuz / Justin Drake on temporary BLS keys.

## 9. Not verified

- NIST/RFC sizes for ML-DSA-65 (1,952/3,309), SLH-DSA-128f (17,088), XMSS SHA2_10_256 (2,500 B), ECDSA/Ed25519 sizes were written from the standards' well-known tables, not re-fetched in this session; ML-DSA-44, SLH-DSA-128s and Falcon-512 rest on ethresear.ch 26003, which links the standards. Sign/verify timings for NIST schemes were not collected.
- Registry post (25040) gives a 3,112-byte signature with 64 chains while its own table lists 46 chains (leanSpec computes 2,536 B for 46 chains). Its 3,112 B likely reflects the older "Dimension 64, Base 8" instantiation.
- EIP-8292's "about 1.17 KiB" signature for the leanVM engine is not explained; it equals one 1,200-byte leanXMSS layer only approximately.
- EIP-8292 says leanVM gives ~124-bit classical security; the current README says 125-bit ROM. Different versions.
- 26227 could not reproduce the README's 2-to-1 recursion cycle count (542,049 vs 438,675 measured).
- Gen-2 key generation time was derived from the spec's permutation count, not measured.
- leanSpec has no protocol-level aggregator selection or subnet count yet; `ATTESTATION_COMMITTEE_COUNT = 1`. Whether lean consensus keeps 4 s slots is outside this file.
- The EF "design study" by Coratger and Setty cited in 26227 is the 23639 post; no separate document found.
- Papers 2025/055, 2025/889, 2025/1332 were read only at abstract level in this session; parameter numbers come from code and specs, not from the papers' tables.

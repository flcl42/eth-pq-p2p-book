# Update note: leanXMSS and leanSPHINCS at 160 bits (state on 22 December 2026)

## 1. Scope and sources

What changed in Ethereum's two hash-based signatures since the book's state of 7 December 2026. Read from:

- `sources/_clones/lean-sphincs` (https://github.com/ethereum/lean-sphincs), commit `c0a5af0`, 22 December 2026;
- `sources/_clones/lean-xmss` (https://github.com/ethereum/lean-xmss), commit `d0c79c5`, 22 December 2026;
- https://sphincs.art/ and its data file https://sphincs.art/data.json (last changed 14 December 2026, 20:33 UTC);
- `sources/_clones/EIPs`, `cs-pq`, `lean/leanVM`, `pm`: tag `upd-new` = the state of 7 December that the book describes,
  tag `upd-1222` = the state of 22 December. Read with `git -C <clone> show upd-1222:<path>`;
- forum threads saved in `sources/raw/update-2026-12-22/forum/` (each file starts with its URL).

**Status of both schemes: Specified, under audit, not final.** Both READMEs say: "**Under audit.** The scheme is
currently undergoing an audit and may change for security reasons. Do not use in production." EIP-8141 says of its
pinned leanSPHINCS: "Its parameters may change before activation".

**The normative text is now Lean code**, not a PDF: `formal/Scheme/Spec.lean` in each repository. leanVM keeps
implementations only (its README points to the two repositories). The Python files `evm/sphincs.py` and `evm/xmss.py`
and the EVM verifiers `evm/asm/main.eas` are reference implementations.

## 2. Timeline

| Date | leanSPHINCS | leanXMSS | Source |
|---|---|---|---|
| until 7 Dec | leanVM draft: n = 16, 7,740 B, limit 2^30 | leanVM draft: n = 16, 64 chains, 1,556 B | book |
| 7 Dec | repository `ethereum/lean-sphincs` starts: n = 18 bytes, hypertree 22+6+6, 143 bits | repository `ethereum/lean-xmss` created | first commits |
| 9 Dec | n = 18, FORS 16 × 10, hypertree 18+5+5, v = 36, w = 16, T = 340: 5,646 B, key 36 B, 143 bits, 340,000 / 32,610,000 signatures | `pq` branch commit `764c4c7` adopts 144 bits | README history; cs-pq log |
| 10 Dec | | v = 72, w = 4, T = 147, h = 32: 1,894 B, key 36 B, message 36 B, 143 bits, 103 Keccak-256 calls | README history |
| 11 Dec | EIP-8141 follows `ethereum/lean-sphincs` (commit `2a8d5a4`); leanVM `ae8153db` "144-bit leanXMSS and leanSPHINCS" | the leaf index leaves the signature (1,890 B, commit `8bb05c9`) | logs |
| 14 Dec | **n = 20** (commit `b8baf1b`, "Move leanSPHINCS to 20-byte hashes with FORS 17×10"): 6,772 B | **n = 20** (commit `5856693`): v = 80, T = 160; the leaf index returns into the signature (commit `54eee48`): 2,264 B | logs |
| 14 Dec | ACDT #107: "we're moving from 144 to 160 bits of security, and this will sort of be the new standard for the Ethereum protocol" (Kevaundray Wedderburn, transcript) | same | pm clone |
| 15 Dec | leanVM `f8e8dad1` "leanXMSS and leanSPHINCS at 160 bits" | `pq` branch commit `4aa9b2e`: `XMSS_SIGNATURE_SIZE` = 2264, 40-byte keys and messages | logs |
| 17 Dec | the Solidity verifier is replaced by one in Geas EVM assembly; quantum theorems added | leaf index big-endian; keys pruned to the leaves 0 to 2^b - 1 | logs |
| 18 Dec | wallet key derivation from a BIP-39 phrase | quantum theorems added | logs |
| 20-21 Dec | EIP-8141: `LEANSPHINCS_VERIFIER` takes a 40-byte key, a 40-byte message, a 6,772-byte signature, 23,500 gas | | EIPs log (#12932) |

The scheme rules of leanSPHINCS have not changed since `b8baf1b` (14 December). EIP-8141 pins commit `27c690a`.

## 3. What the two schemes share

- **n = 20 bytes** for every hash value, secret, tree node and randomizer.
- **Tweakable hash**: Th(P, A, x) = the first 20 bytes of Keccak-256(P ‖ A ‖ x). Keccak-256 is Ethereum's (padding byte 0x01).
- **Address A, 22 bytes**: the compressed address `ADRSc` of FIPS 205, Section 11.2: layer (1 byte), tree (8), type (1),
  key pair (4), word 2 (4), word 3 (4), all big-endian. leanXMSS uses layer 0 and tree 0 always.
- **Secrets come from SHAKE256, never from Keccak-256**: `secrets(count, A)` = SHAKE256(P ‖ A ‖ S) read to count × 20 bytes
  and cut into 20-byte pieces. One call gives all chain starts of one one-time key.
- **Public key, 40 bytes**: P (20) ‖ root (20). (The 7 December drafts of leanXMSS had root ‖ P.)
- **Secret key**: a 32-byte seed S. **Message**: exactly 40 bytes.
- **Message frame**, 20 bytes, FIPS 205's way to bind a context: 0x00 ‖ 0x12 ‖ context of 18 bytes. The context is
  `leanSPHINCS:160-v1`, or `leanXMSS:160-v1` followed by three zero bytes.
- **Randomizer search**: R is 20 bytes. The signer starts at a value derived from its secret, the message and (leanXMSS)
  the leaf, and counts upwards, so signing is deterministic. Every search stops after 2^32 attempts.
- **Permutation count of an input of L bytes**: ⌊L/136⌋ + 1. SHAKE256 output of B bytes: ⌈B/136⌉ permutations (the inputs
  used here fit one block).

Address types: 0 CHAIN, 1 WOTS_PK, 2 TREE, 3 FORS_TREE, 4 FORS_ROOTS, 5 WOTS_PRF, 6 FORS_PRF (these are FIPS 205's), and
7 ENCODING, 8 SURROGATE, 9 KEYS (new). leanXMSS uses 0, 1, 2, 5, 8, 9.

## 4. leanXMSS, exactly

Parameters: v = 80 chains, w = 4 positions (0 to 3), digit sum T = 160, one Merkle tree of height h = 32.

Addresses, written A(type, keypair, word2, word3) with layer 0 and tree 0; e is the leaf index.

- **Key generation** for the leaves 0 to 2^b - 1, 0 ≤ b ≤ 32: SHAKE256("leanXMSS" ‖ 4 zero bytes ‖ BE32(0) ‖
  BE32(2^b - 1) ‖ A(9,0,0,0) ‖ S), 52 bytes of output: P (20), then prf (32), the randomizer's secret. Note that P depends on b.
- **One-time key at leaf e**: starts = secrets(80, A(5, e, 0, 0)). Step j of chain i: Th(P, A(0, e, i, j), value), j = 0, 1, 2.
  Leaf = Th(P, A(1, e, 0, 0), end_0 ‖ ... ‖ end_79).
- **Tree**: node j of level z = Th(P, A(2, 0, z, j), left ‖ right).
- **Pruned key** (b < 32): at each level z from b to 31, the right sibling (node 1 of level z), whose subtree the key does
  not have, is replaced by a **surrogate** = the 20 bytes secrets(1, A(8, 0, z, 1)). The verifier cannot see the difference.
- **Digits**: d = Keccak-256(R ‖ P ‖ root ‖ FRAME ‖ m ‖ BE32(e)); the 80 digits are the first 20 bytes read two bits at a
  time, highest bits of each byte first. A codeword has digit sum 160.
- **Signing at leaf e < 2^b**: R_0 = first 20 bytes of Keccak-256(prf ‖ P ‖ FRAME ‖ m ‖ BE32(e)); R = R_0 + c for the least
  c ≥ 0 whose digits sum to 160 (a 160-bit big-endian counter that wraps); y_i = chain i after x_i steps.
- **Signature**: BE32(e) ‖ R ‖ y_0..y_79 ‖ π_0..π_31 = 4 + 20 + 1,600 + 640 = **2,264 bytes**. Offsets: 0-3, 4-23,
  24-1,623, 1,624-2,263.
- **Verification**: check lengths; compute the digits; reject unless the sum is 160; walk each chain from x_i to 3; hash the
  80 ends into the leaf; climb 32 levels (bit z of e = 1 means the sibling is on the left); compare with the root.

Costs in Keccak permutations (all reproduced by our arithmetic, equal to `formal/Statements/Costs.lean`):

| Step | Input | Count |
|---|---|---|
| Verify: digest | 20+20+20+20+40+4 = 124 B | 1 |
| Verify: chain steps | 20+22+20 = 62 B each | 3 × 80 - 160 = 80 |
| Verify: leaf | 20+22+1,600 = 1,642 B | 13 (one Keccak-256 call) |
| Verify: path | 20+22+40 = 82 B each | 32 |
| **Verify, total** | | **126 permutations, 114 Keccak-256 calls** |
| One one-time key | 12 (1,600 B of SHAKE256) + 240 + 13 | 265 |
| Key generation, b = 32 | 266 × 2^32 | 1,142,461,300,736 ≈ 2^40.06; at 2^28 a second about 71 minutes, at 2^29 about 35 (our arithmetic; rates are assumptions) |
| Key generation, pruned | 266 × 2^b + 2 × (32 - b) | b = 20: 278,921,240, about 1 s at 2^28 a second |
| Signing, outside the search | 1 + 12 + 160 + 2^10 × 265 + 1,023 | 272,556 |
| Randomizer search | codeword probability 2^-16.36 | about 84,352 tries on average |
| Signing, average / proved ceiling | | about 356,900 / 9,627,535 (failure probability (q+1)/2^160) |

- **The signer's cache**: the key object keeps the levels from 10 up; the levels below are rebuilt for each signature from
  2^10 one-time keys (272,383 permutations). For b = 32 the kept levels are 2^23 - 1 nodes = 167,772,140 bytes ≈ 160 MiB.
- **EVM verifier**: 780 bytes of code, about 19,800 gas (warm call, 19,799 to 19,845 measured), 2,596 bytes of calldata.
- **Pruning rule changed**: only the leaves 0 to 2^b - 1. The 7 December draft allowed any range [a, b].
- **One key per seed**: "never call `keygen` twice with one seed, not even with two different `b`". To get more leaves,
  generate a new key from a new seed. The theorems say nothing about two keys from one seed; no attack is known.

## 5. leanSPHINCS, exactly

Parameters: FORS with k = 17 trees of height a = 10; hypertree of three layers with heights, bottom to top, 5, 5 and 20
(h = 30); WOTS+C with v = 40 chains, w = 16 positions, digit sum T = 375.

Two **profiles** (a "pruning profile" is chosen at key generation and changes the public key):

| Profile | Leaves of the top tree that exist | Signing requests per key | Key generation | Average signature | Cache |
|---|---|---|---|---|---|
| standard | the first 2^10 | 130,687 | 628,748 permutations | 84,884 | 41 KiB |
| automated | all 2^20 | 33,981,680 | 643,825,664 permutations | 83,861 | 40 MiB |

- **Key generation**: SHAKE256("leanSPHINCS" ‖ 8 zero bytes ‖ byte b ‖ A(0,0,9,0,0,0) ‖ S), 52 bytes: P (20), prf (32).
  Then the top tree (layer 2, tree 0) over its first 2^b one-time keys. In the standard profile the ten levels above are
  closed with ten surrogates, secrets(10, A(2,0,8,0,0,0)), each used as the right sibling. (Address order here: layer,
  tree, type, key pair, word 2, word 3.)
- **Message digest**: Keccak-256(R ‖ P ‖ root ‖ FRAME ‖ m), 120 bytes of input, one permutation. Bytes 0-21 (176 bits) give
  the 17 FORS indices of 10 bits, highest bits first (170 bits; the last 6 are not used). Bytes 22-25 mod 2^25, then byte
  26 mod 2^5, give the 30-bit index of the FORS key: top-tree leaf (20 bits), middle leaf (5), bottom leaf (5).
- **Randomizer**: R_0 = first 20 bytes of Keccak-256(prf ‖ P ‖ FRAME ‖ m), then R_0 + 1, ... until the top-tree leaf is one
  that exists. Standard: 1 in 1,024, so 1,024 tries on average. Automated: the first R always works.
- **FORS**: leaf j of tree c = Th(P, A(0, tree, 3, leaf, 0, c·2^10 + j), secret); 1,024 secrets of one tree come from one
  SHAKE256 call; node i of level z has word 2 = z and word 3 = c·2^(10-z) + i. The FORS key = Th(P, A(0,tree,4,leaf,0,0),
  17 roots).
- **WOTS+C at (layer, tree, leaf)**: signs a 20-byte value M (the FORS key, or the root of the tree below). The digits
  are the first 40 hex digits of Keccak-256(P ‖ A(layer, tree, 7, leaf, 0, 0) ‖ M ‖ BE32(counter)); the signer takes
  the least counter whose digits sum to 375 (probability 1/2,017). There is no checksum chain: the fixed sum replaces it.
- **Signature**: R (20) ‖ FORS 17 × (secret + 10 siblings) = 3,740 ‖ bottom layer 4 + 800 + 100 = 904 ‖ middle layer 904
  ‖ top layer 4 + 800 + 400 = 1,204 = **6,772 bytes**. Offsets: 0-19, 20-3,759, 3,760-4,663, 4,664-5,567, 5,568-6,771.

| Verification step | Count |
|---|---|
| Message digest | 1 |
| FORS: 17 × (1 leaf + 10 nodes) + roots (20+22+340 = 382 B: 3) | 190 |
| WOTS+C, each layer: 1 encoding + (40 × 15 - 375 = 225) steps + 7 for the leaf (842 B) = 233 | 699 |
| Paths: 5 + 5 + 20 | 30 |
| **Total** | **920 permutations, 900 Keccak-256 calls** |

- One one-time key: 6 (800 B of SHAKE256) + 600 + 7 = 613. Standard key generation: 1,024 × 613 + 1,023 + 1 + 2 + 10 = 628,748.
- Signing: 1 + 1,024 + 37,369 (FORS) + 39,294 (two trees of 32 one-time keys rebuilt) + 7,195 (three WOTS+C signatures with
  about 2,017 tries each) ≈ 84,884. Proved ceilings: 355,857 (standard), 365,904 (automated).
- **Hardware wallets**: at 5,800 permutations a second (Ledger Nano S+, "measured" in data.json) key generation takes
  628,748 / 5,800 ≈ 108 s and a signature 84,884 / 5,800 ≈ 14.6 s. Trezor Safe 3: 14,400 a second, so about 44 s and 5.9 s.
- **EVM verifier**: about 80,800 gas (80,783 to 80,861 measured, warm call), 7,108 bytes of calldata. The page sphincs.art
  still shows 91,330 gas of execution and 6,980 bytes of calldata for the earlier Solidity verifier.
- **Wallet seed**: `wallet/key-derivation.md` derives S from a BIP-39 phrase of 24 words with HMAC-SHA512 only, master key
  string `leanSPHINCS seed`, path m/44'/1272979177'/account'/0'/index', every step hardened. A restored phrase does not
  restore the signature count, so after a restore the wallet moves to the next index. Outside the audit's scope.

## 6. Security claims (what is proved, and in which model)

All theorems are in the **random permutation model**: Keccak-f[1600] is replaced by a random permutation π, and work is
counted in calls of π and its inverse. "k bits" means: for every q ≥ 1, an attacker that does work q forges with
probability at most q/2^k. Machine-checked in Lean 4. Nothing is proved about Keccak-f[1600] itself.

| Claim | leanXMSS | leanSPHINCS standard / automated |
|---|---|---|
| One user, strong unforgeability | 159 bits | 159 / 159 bits |
| Up to 2^10, 2^20, 2^30, 2^40 users | 158 bits for up to 2^40 | 154, 148, 144, 140 / 155, 151, 147, 144 bits |
| Quantum, one user: forging probability ≤ 1/2 | depth q ≤ 2^40 and P·q ≤ 2^109 | q ≤ 2^40 and P·q ≤ 2^108 / 2^107 |
| Quantum, up to 2^40 users | q ≤ 2^40 and P·q ≤ 2^109 | P·q ≤ 2^91 / 2^94 |
| Finding a seed for a public key | - | 236 bits, no limit on signatures |

- P is the number of parallel quantum queries per round, q the number of rounds ("depth").
- The user counts are a different counting mode (signing requests are charged), so 154 for "up to 2^10" is not a loss
  against 159 in the same unit.
- **Above the leanSPHINCS limit** security falls slowly. data.json estimates, "from the best known attack (not proved)",
  128 bits at 3,875,911 (standard) and 1,818,003,893 (automated) signatures. The post of 14 December: "if you exceed the lifetime by an
  entire 10x, security only drops from ~160 bits to ~144 bits".
- **Not claimed**: BUFF properties. "an attacker can use a collision search to break MBS (one of the BUFF properties) with
  effort significantly below 2^100" (leanSPHINCS). So a signature must not be used as an identifier of a message.
- leanSPHINCS has no protection against a signer that exceeds its limit: "Neither the verifier nor the protocol enforces it."
- **Hashing down defeats the width**: the canonical signing hash of EIP-8141 is 40 bytes of SHAKE256, for 160 bits of
  collision resistance. The `pq` branch instead pads a 32-byte signing root with 8 zero bytes to 40 (`compute_signing_root`),
  so a vote's message keeps the 128-bit collision resistance of its 32-byte root.
- An address of 20 bytes stays at 80 bits of collision resistance (Tom Wambsgans, PQ-CL breakout #10, 15 December: "even if
  you hash those 40 bytes to a 40 bytes address, you don't get 160 bits of collision resistance, you only get 80 bits").

## 7. Decision records

**Why 160 bits** (post "Why 160 bits should be Ethereum's long-term security level", Vitalik Buterin, 14 December 2026,
https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775).
- Reason to exceed 128: "the need to be really sure about security for a long period of time, in the face of great
  uncertainty about AI cryptanalysis capabilities on hashes", because locked contracts, hardware and bridges cannot be upgraded.
- Reason against 144: "Going to 144 bits is too small, going to 160 bits is a significant gain that is worth it": the
  32-byte width is in many places, so the change is paid once.
- Reason against 192: "Diminishing returns", and "Going above 160 bits will require changing the address format".
- Price: "either O(λ) or O(λ²)", 1.25 times or 1.5625 times; signatures and STARKs are quadratic.
- Consequence: a long-term commitment to move every other part of Ethereum to 160 bits; leanVM went to a 192-bit field
  (commit `c2ca69cb`, 13 December); its README claims 128-bit soundness for its proofs, so an aggregate is still 128-bit.

**17 or 18 FORS trees, and the hypertree 20+5+5** (thread
https://ethereum-magicians.org/t/notes-on-comparison-between-leansphincs-vs-bonsai-vs-shrincs/30776 and
https://ethresear.ch/t/160-bit-leansphincs-parameter-cliffs-17-vs-18-fors-trees-16-6-6-hypertrees-and-the-5x-calldata-floor-overhang/26451).
- Chosen: 17 trees, small lower trees (2^5), a large top tree. Small lower trees make signing cheap, because the signer
  rebuilds them; the large top tree gives the lifetime back but makes the automated key generation long.
- Proposed instead: 18 trees with 16+6+6: 6,952 B (+2.66 %), full key generation 16 times cheaper, twice the lifetime in the
  pruned profile, slower signing. A measurement by the proposer, not checked by us. Open on 22 December.
- "compute is cheapest, data bandwidth is medium and permanent storage is most expensive, so we make more tradeoffs to
  save data at the expense of compute than Zcash does."

**Pruning** ("an idea from Conduition", https://github.com/conduition/hypertree-pruning-paper). The signer builds only 2^10
of the 2^20 top leaves and searches for an R whose digest lands there. An attacker's guess must land there too, so
the search is worth 10 bits: "at a cost of ~1000 extra hashes ... you get a size gain equivalent to shaving off 10 bits
of security, without losing those 10 bits". The price is fewer FORS keys, so a lower limit (130,687).

**One standard key is enough for whom?** 130,687 signatures are 100 a day for about 3.6 years (our arithmetic). The
audit asks: "Is the signature scheme ... a good fit for the intended use, transaction signing on Ethereum?"

**leanXMSS: 80 chains of 4, T = 160.** Digits of 2 bits keep verification short (80 steps); w = 16 would halve the chain
bytes but multiply the steps. The repository gives no comparison; our reading.

**The leaf index inside or outside the signature.** Taken out on 11 December (`8bb05c9`, "verify: take leaf index
explicitly"), put back on 14 December (`54eee48`). No reason in the commit titles.

## 8. Benchmarks (leanVM README at `upd-1222`, M4 Max MacBook Pro, CPU only)

| Run | 7 December (`upd-new`) | 22 December (`upd-1222`) |
|---|---|---|
| 1,300 leanXMSS signatures | 204.4 KiB, 0.382 s, 2.715 GiB, 3,399.74/s, verify 5.163 ms | 252.2 KiB, 0.746 s, 4.769 GiB, 1,742.96/s, verify 7.804 ms |
| 500 leanSPHINCS signatures | 282.9 KiB, 0.723 s, 5.437 GiB, 691.462/s, verify 6.173 ms | 362.0 KiB, 1.238 s, 7.389 GiB, 403.884/s, verify 8.312 ms |
| 32 blobs | 288.6 KiB, 0.56 s, 7.142 MiB/s, verify 6.03 ms | 339.5 KiB, 0.693 s, 5.774 MiB/s, verify 8.242 ms |
| Recursion 2 → 1, leaves of 1,300 | 247.0 KiB, 0.118 s, 0.685 GiB, verify 7.913 ms | 321.4 KiB, 0.158 s, 1.065 GiB, verify 12.327 ms |
| Keccak GKR, 2^20 permutations | 890,745/s | 700,527/s |

The README's summary table rounds to 1750/s, 390/s, 5.5 MiB/s, 155 ms, 700K/s. Two causes at once: the signatures cost more
(126 permutations against 100, 920 against 515) and the proof system moved to a 192-bit field and 128-bit soundness
(before: "125-bit ROM (62-bit QROM)"). `doc/site/benchmarks.json` (commit `f8e8dad18`): proof 251 KiB (1,300 signatures),
358 KiB (recursion 16 → 1); aggregation with 4 / 8 threads 2.467 / 1.588 s (ASUS NUC 14 Pro), 2.148 / 1.121 s (M4 Max),
1.508 / 1.007 s (Hetzner AX42), 1.585 / 0.944 s (Hetzner EX63), about 5 GB of memory; recursion 16 → 1: 2.798 / 1.878,
2.356 / 1.281, 1.838 / 1.335, 1.869 / 1.186 s, about 7 GB.

## 9. One set of recomputed numbers for the book (our arithmetic)

leanXMSS signature 2,264 B, key 40 B; leanSPHINCS signature 6,772 B, key 40 B.

| Quantity | with 1,556 B (7 Dec) | with 2,264 B (now) |
|---|---|---|
| Against BLS (96 B) | 16.2 times | 2,264 / 96 ≈ 23.6 times |
| Key + signature | 1,588 B | 2,304 B |
| `SingleAttestation`, 144 + signature | 1,700 B | 2,408 B |
| 24,600 signatures a slot | 38,277,600 B ≈ 38.3 MB | 55,694,400 B ≈ 55.7 MB |
| 24,587 signatures a slot | 38,257,372 B | 55,664,968 B ≈ 55.7 MB |
| 24,600 whole votes a slot | 41,820,000 B ≈ 41.8 MB | 59,236,800 B ≈ 59.2 MB |
| 786,795 signatures (an epoch) | ≈ 1.22 GB | 1,781,303,880 B ≈ 1.78 GB |
| PTC vote, 50 + signature | 1,606 B | 2,314 B; 32 members (new `PTC_SIZE_PQ`): 74,048 B; 128: 296,192 B; 512: 1,184,768 B |
| 256 / 1,024 / 1,300 / 1,600 / 2,048 signatures | 398,336 / 1,593,344 / 2,022,800 / 2,489,600 / 3,186,688 B | 579,584 / 2,318,336 / 2,943,200 / 3,622,400 / 4,636,672 B |
| Proof equals raw signatures at | 135 (204.4 KiB); 184 (279 KiB) | 252.2 KiB / 2,264 ≈ 114; 358 KiB / 2,264 ≈ 162 |
| Bundle of 20 votes | 31,424 against 34,000 B, 7.6 % | 144 + 20 × (8 + 2,264) = 45,584 against 48,160 B, 5.3 % saved |
| Signature on a 2 KiB / 16 KiB chunk | 76 % / 9.5 % | 110.5 % / 13.8 % |
| Packets for one vote | 2 | 2 on a path of 1,500 B (limit 2,499 B for two packets, model of Chapter 28), 3 on a path of 1,280 B (limit 2,079 B) |
| Verification | 100 permutations | 126 permutations |

| Quantity | leanSPHINCS 7,740 B (7 Dec) | leanSPHINCS 6,772 B (now) |
|---|---|---|
| Against ECDSA (65 B) | about 119 times | about 104 times |
| Verification | 515 permutations | 920 permutations |
| Gas in EIP-8141 | 13,200 | 23,500 (920 × 25.5 = 23,460, rounded up) |
| Signatures per key | 2^30 | 130,687 or 33,981,680 |

**Shared reference values for all chapters** (added on 22 December, checked in `cs-pq` at `upd-1222`):

| Quantity | Old in the book | Use now |
|---|---|---|
| Reference proof of one aggregate | 209 KiB = 214,016 B (17 Nov., 1,400 old signatures) | **252 KiB = 258,048 B** (README of 22 Dec.: 252.2 KiB for 1,300 signatures); 64 chunks of 4,032 B |
| Merge of 16 aggregates | 303 KiB (17 Nov.), 279 KiB (Dec.) | **358 KiB = 366,592 B** (`doc/site/benchmarks.json`, commit `f8e8dad18`) |
| 64 proofs in a slot | 64 × 214,016 = 13.7 MB | 64 × 258,048 = 16,515,072 B ≈ 16.5 MB (15.75 MiB) |
| `VRFProof` (RANDAO reveal) | 32 × 32 = 1,024 B | `VRF_TREE_DEPTH` 32, 33 × 40 = **1,320 B** |
| PQ-DC `HeadVoteMessage` | 2,629 B | 8 + 41 + 2,264 + 1,320 = **3,633 B**, three packets; 512 of them 1,860,096 B ≈ 1.86 MB a slot |
| PQ-DC finality `SingleAttestation` | 1,661 B | 105 + 2,264 = **2,369 B** |
| `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` and two more size limits | 1,054,383 B and others | removed on 8 December (commit `2465d6c`, consensus-specs pull request #5642): the limits are in the SSZ list types; `MAX_STARK_PROOF_SIZE` = 1,048,576 stays |

Rule: the new values are the current ones. Quoted measurements and simulations keep the size they were made with, and the
text says which. The 1,556- and 7,740-byte drafts become dated history, told in full only in Chapter 26.

## 10. Not verified, or open

- The audit is running; both READMEs warn of changes. The choice between 17 and 18 FORS trees is still discussed.
- EIP-8288 (aggregation of leanSPHINCS) and EIP-8530 still describe 32-byte keys (`PK.seed (16 bytes) || PK.root (16 bytes)`);
  EIP-8141 notes that EIP-8288's "32-byte fields cannot hold the 40-byte leanSPHINCS key and message".
- EIP-8558 (PQ Orbit) still counts with the 144-bit set (1,894 B, 36-byte keys).
- The `pq` branch describes `XMSSPubkey` as "the Merkle root followed by the public parameter" (commit `4aa9b2e`). The
  specification of leanXMSS says the opposite order: P first, then the root. The specification is the normative text.
- The cache of the standard profile is 41,140 bytes: about 41 kB, or 40 KiB. The README writes "41 KiB".
- Hardware-wallet rates come from data.json, which marks two of them "measured"; we did not measure.
- Call quotations come from machine-made transcripts.

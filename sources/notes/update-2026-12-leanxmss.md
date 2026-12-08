# Update note: leanXMSS becomes one tree (state on 2026-12-07)

## 1. Scope

What changed in leanXMSS and in leanVM's published numbers between the copy the book was written from
(leanVM `fa4b4393`, 2026-11-18, tag `upd-old` in `sources/_clones/lean/leanVM`) and `b813e679`, 2026-12-07 (tag
`upd-new`). Read from the repository itself: `doc/lean_xmss/main.tex`, `README.md`, `doc/site/benchmarks.json`,
commit messages. Researched on 2026-12-07. The book is NOT yet updated from this note.

Status of everything below: **Specified** (draft). The README still says of the leanXMSS parameters: "**This is not
the definitive parameter set.**" The PQ-CL breakout of 4 December asked for final parameters within about a week.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2026-11-20 to 11-25 | Two-layer keys get caches (`3c489567`, `5b43139d`, `3d84ffc3`), faster key generation and signing (`fef5de50`). Obsolete after 5 December. | leanVM log |
| 2026-12-04 | PQ-CL Breakout #7 decides: single-layer XMSS for devnet 3 and after, two layers dropped. | `pm` clone, `pqcl/2026-12-04_007/tldr.json` (machine summary; transcript not yet read line by line) |
| 2026-12-05 | leanVM `2af6d8f4` "feat(protocol): leanXMSS is one tree of height 32 (#1019)". `PROTOCOL_VERSION` 3. | leanVM |
| 2026-12-05 | `25c1c68b` benchmarks: 1,300 signatures on the one-tree leanXMSS. `efe5a080` proofs as bytes with pruned Merkle openings, `PROTOCOL_VERSION` 4. | leanVM |
| 2026-12-06 | bindings 0.22.0 (`9d84a9bf`); `deb6d326` checks the deferred bytecode value last (16 more bytes of proof). | leanVM |
| 2026-12-07 | consensus-specs branch `pq`, `67c1688`: `XMSS_SIGNATURE_SIZE` 2404 -> 1556 (py-lean-pq 0.22.0). | `sources/_clones/cs-pq` |

## 3. What changed (old -> new)

Commit message of `2af6d8f4`: "leanXMSS is now one XMSS tree of height 32 over WOTS+C keys with 64 chains and target
sum 133, where it was two layers of height 16. A signature is 1556 bytes and a verification 100 Keccak permutations."

| Item | November draft (book) | 7 December (`doc/lean_xmss/main.tex` at `upd-new`) |
|---|---|---|
| Shape | two layers of Merkle trees of height 16 | one Merkle tree of height h = 32 |
| Leaf indices | 2^32 | 2^32 |
| Chains per one-time key, v | 58 | 64, positions 0 to 3 |
| Sum of a codeword's digits, T | 106 | 133 |
| Digits | 64 base-4 digits, x_58..x_63 = 0 | x_i = floor(LE^-1(D) / 4^i) mod 4 for i < 64; no zero digits required |
| Codeword probability p | about 2^-20 | [z^T](1+z+z^2+z^3)^v / 2^128 ≈ 2^-17.1 |
| Randomizer trials, at most | 2^32 | 2^32; all fail with probability below exp(-2^14) |
| Signature | 4 + 1,200 + 1,200 = 2,404 B | LE32(idx) ‖ rho ‖ y_0..y_63 ‖ pi_0..pi_31 = 4 + 16·(1 + 64 + 32) = 4 + 16 + 1,024 + 512 = 1,556 B |
| Public key | root ‖ P, 32 B | root ‖ P, 32 B |
| Secret key | 32-byte seed S_0 | 32-byte seed S_0 |
| Verification | 93 per layer, 186 permutations | 1 (digest) + 3v − T = 59 (chains) + 8 (leaf) + 32 (path) = 100 permutations |
| Leaf hash input | 16 + 16 + 58·16 = 960 B | 16 + 16 + 64·16 = 1,056 B, floor(1056/136) + 1 = 8 permutations |
| One one-time key | 29 + 174 + 8 = 211 permutations | 32 (chain starts) + 3v = 192 (chain steps) + 8 (leaf) = 232 |
| Key generation | 212·2^16 − 1 = 13,893,631 (top tree); each bottom tree the same, when first used | 233·2^32 + 1 ≈ 2^39.9 permutations, once: "62 minutes at 2^28 permutations per second" |
| Signing a second layer | top key signs the bottom tree's root | none |
| Security statement | 127 bits classical, proved in Lean | win probability at most (q + 2^10 − 1)/2^127; end statement `LeanXmssStronglyUnforgeable`; tightness attack about 2^127.2; quantum security "about 64 quantum bits, NIST category 1" expected, "This remains a conjecture" |

Unchanged: S = Keccak-256("leanXMSS" ‖ S_0); Th(P, A, M) = first 16 bytes of Keccak-256(P ‖ A ‖ M) with Ethereum's
padding; H_0 and H_1 are the first and last 16 bytes; chain starts C[i][0] = H_(i mod 2)(P ‖ A_prf(e, floor(i/2)) ‖ S);
chain steps C[i][m+1] = Th(P, A_chain(e, m), C[i][m] ‖ LE128(i)); leaf = Th(P, A_leaf(e), C[0][3] ‖ … ‖ C[63][3]);
R_0 = Th(P, A_rnd(e), S ‖ M); rho_c = LE128((LE^-1(R_0) + c) mod 2^128); D_c = Th(P, A_msg(e), M ‖ rho_c), one
80-byte block, one permutation a trial; signing is deterministic; "A leaf index must never sign two different
messages".

Changed formulas:

- **Public parameter.** P = Th(0^128, A_param, S ‖ LE32(0) ‖ LE32(2^32 − 1)): the two words are the first and last
  leaf index of the key (before: P = Th(0^128, A_param, S)).
- **Tree.** X[λ][j] = Th(P, A_node(λ, j), X[λ−1][2j] ‖ X[λ−1][2j+1]) for 1 ≤ λ ≤ 32; root X[32][0]; path
  pi_λ = X[λ][floor(e/2^λ) xor 1].
- **Addresses** (no layer field any more): enc(τ, μ, hi, lo) = LE32(lo) ‖ LE24(hi) ‖ LE8(τ + 32μ) ‖ 0^64;
  A_prf(e, j) = enc(0, 0, j, e); A_chain(e, μ) = enc(1, μ, 0, e); A_leaf(e) = enc(2, 0, 0, e);
  A_node(λ, j) = enc(3, 0, λ, j); A_param = enc(5, 0, 0, 0); A_rnd(e) = enc(7, 0, 0, e); A_msg(e) = enc(12, 0, 0, e).
- **Signer's cache.** "A signer that keeps the nodes from level c up recomputes the rest of a path from 2^c keys, in
  fewer than 233·2^c permutations."
- **Pruned keys** (new section): a key over a range [a, b] of leaf indices only, "for testnets and custom setups such
  as distributed validators, whose operators hold the key by threshold and compute it in MPC". Its
  P = Th(0^128, A_param, S ‖ LE32(a) ‖ LE32(b)); a leaf or node above no key of the range is a "random surrogate
  node" Th(P, enc(6, 0, λ, j), S). Verification is unchanged. A pruned key has another public key than the full key
  of the same seed.

## 4. Decision record

Read first-hand in the transcript of PQ-CL breakout #7, 4 December 2026 (`sources/_clones/pm`, tag `upd-new`,
`.github/ACDbot/artifacts/pqcl/2026-12-04_007/transcript_corrected.vtt`). The transcript is machine-made: quote it
as "the call's transcript" and repair only obvious mis-hearings (shown in square brackets below). The speaker shown
as "Tom Wambsgans" is the author of leanVM; others on the call address him as Emile.

- *Decision*: one tree of height 32 instead of two layers of height 16 (call of 4 December; specification commit
  `2af6d8f4` of 5 December; `pq` branch `67c1688` of 7 December).
- *Options on the table* (leanVM author): "either we get sub-[MTU] signature, like, the signature is 1,200 bytes,
  and 25% faster aggregation of the XMSS. Or, we have a slightly bigger than MTU, like, I don't know, 1,500 bytes
  signature. And the aggregation throughput is almost 2x faster for XMSS." Keeping two layers would need "the
  non-trivial ... way of pre-gossiping and pre-aggregating the top part of the two-layer XMSS"; a consensus
  researcher added that caching the top layer is "probably not gonna be easy to do on the networking layer".
- *Why one tree*: aggregation speed. "if you don't care about MTU, like, you just do single-layer XMSS with the
  current [WOTS] parameters, you get almost 2x aggregation improvement for XMSS." Our arithmetic agrees: a
  verification is 100 permutations instead of 186.
- *Why above one packet*: the question was put as "are we more network bottlenecked or compute bottlenecked?".
  A networking researcher: "in most of the scenarios, it doesn't really matter if we have slightly larger or slightly
  below MTU signatures", because QUIC streams ignore message boundaries; it matters for QUIC datagrams. He also
  counted 1,200 bytes plus about 300 bytes of attestation fields plus QUIC overhead: "it might actually go above
  [MTU] anyways". Another networking researcher: "MTU is not a fixed number on the internet". Outcome (a client
  developer): "take the one that's above 1MTU"; and "have one that's below MTU, and then we can give that to the
  networking folks". So a second, sub-MTU parameter set of about 1,200 bytes may still appear.
- *Lifetime*: unchanged, "in both cases" 2^32 leaves.
- *The price, key generation for distributed validators*: with a threshold (MPC) key generation, "if you want to
  attest for 3 years, you need 15 days of key gen at 50 megabits per link" (for a future faster slot); with today's
  slot and epoch times "[key-generating] one DVT key takes approximately one day" for three years. A key may cover
  only a part of the tree: "You can prune whatever you want. Like, if you want to [keygen] for 2 to the 20, no
  worries, it will work." The distributed-validator developer accepted the single layer: "it's not like life or death
  for us, to go one layer", provided re-keying becomes cheap later (today a re-key means a new deposit through the
  activation queue and about 27 hours of lost rewards on the rest of the stake).
- *Leaf rule, decided in the same discussion*: "for attestation, I believe we shouldn't enforce the index." /
  "Okay, makes sense. Yeah, I think then we should just remove it." Reason given: a fixed layout wastes leaves that a
  distributed validator must generate in MPC; clients keep a safe default ("the DVTs can do whatever they want",
  "Sophisticated enough to use a counter"). The argument for the old rule, also stated on the call: if the protocol
  allows leaf 0 only for slot 0, a leaf that leaked by double signing can forge only messages of that slot.
- *Deadline*: "for the next week, we need to have already the signature scheme decided ... this decision affects the
  contract that we're gonna deploy, which needs to be audited". Target for the new scheme: PQ devnet 3, not devnet 2.
- *Consequences* (our arithmetic): key generation rises from 13.9 million permutations to about 2^39.9 (about 72,000
  times more); the signer needs a cache of upper levels or recomputes 233·2^c permutations for a path; distributed
  validators need the pruned key or pay MPC cost for each one-time key. The book's Chapter 26 box "two layers or one
  tree" described the opposite choice and its reason (fast key generation); that reason lost against aggregation
  speed.
- *Status*: Specified (leanVM main; `pq` branch since 7 December). Not final.

## 5. Numbers worth quoting

leanVM README, machine "M4 Max MacBook Pro (12 performance cores, 4 efficiency cores, 48GB RAM, CPU only)":

| Run | at `upd-old` (18 Nov) | at `upd-new` (7 Dec) |
|---|---|---|
| leanXMSS aggregation | 1,400 signatures: 1,147,761 cycles, KECCAK 2^17.994, proof 209.4 KiB, 0.885 s, 4.995 GiB, 1,581.591 signatures/s, verifying 4.522 ms | 1,300 signatures: 693,523 cycles, KECCAK 2^16.995, proof 204.4 KiB, 0.382 s, 2.715 GiB, 3,399.74 signatures/s, verifying 5.163 ms |
| leanSPHINCS aggregation, 500 signatures | 294.1 KiB, 0.986 s, 4.574 GiB, 507.34 signatures/s, verifying 5.341 ms | 282.9 KiB, 0.723 s, 5.437 GiB, 691.462 signatures/s, verifying 6.173 ms |
| Data availability, 32 blobs | 289.8 KiB, 0.643 s, 49.757 blobs/s (6.22 MiB/s), verifying 5.466 ms | 288.6 KiB, 0.56 s, 57.137 blobs/s (7.142 MiB/s), verifying 6.03 ms |
| Recursion 2 -> 1 | leaves of 1,400: 270.5 KiB, 0.146 s, verifying 6.921 ms | leaves of 1,300: 247.0 KiB, 0.118 s, 0.685 GiB, verifying 7.913 ms |
| Keccak GKR, 2^20 permutations | 833,488 permutations/s | 890,745 permutations/s, proof 279.9 KiB |

Our arithmetic for the change of 1,400 to 1,300: 1,300 × 100 = 130,000 ≤ 2^17 = 131,072 and 1,400 × 186 = 260,400 ≤
2^18 = 262,144, which agrees with the KECCAK row counts above. The repository does not state this reason.

`doc/site/benchmarks.json` at commit `2af6d8f49`: proof 205 KiB (aggregation of 1,300), 279 KiB (recursion 16 -> 1;
before: 209 and 303). Aggregation time with 4 / 8 threads: ASUS NUC 14 Pro (Core Ultra 7 155H) 1.173 / 0.787 s;
MacBook Pro M4 Max 1.075 / 0.575 s; Hetzner AX42 (Ryzen 7 PRO 8700GE) 0.740 / 0.499 s; Hetzner EX63 (Core Ultra 7
265) 0.801 / 0.479 s; memory 2.6 to 2.8 GB. Recursion 16 -> 1: 1.915 / 1.320 s, 1.642 / 0.900 s, 1.279 / 0.920 s,
1.334 / 0.843 s; about 4 GB. The site's layout: "665,600 validators = 32 slots × 16 subnets × 1,300 signatures".

Other: leanSPHINCS specification changed only in wording (order of deriving SK.prf and PK.seed); a VRF key is now
the whole tree of 2^31 slots by default (`2d6d8724`); bindings aggregate through a `leanvm-sidecar` process
(`dbd30ec2`); guest limits in `formal/LIMITATIONS.md`: 16 children, 2^17 claims, 2,048 leanXMSS and 512 leanSPHINCS
signatures.

### One set of recomputed numbers for the book (our arithmetic, signature 1,556 B)

| Quantity | with 2,404 B | with 1,556 B |
|---|---|---|
| Signature against BLS (96 B) | about 25 times | 1,556 / 96 ≈ 16.2 times |
| Key + signature | 2,436 B | 1,588 B |
| `SingleAttestation` 240 − 96 + sig | 2,548 B | 1,700 B |
| 24,600 signatures a slot | 59,138,400 B ≈ 59 MB | 38,277,600 B ≈ 38.3 MB |
| 24,587 signatures a slot | 59,107,148 B | 38,257,372 B ≈ 38.3 MB |
| 24,600 whole votes a slot | ≈ 62.7 MB | 24,600 × 1,700 = 41,820,000 B ≈ 41.8 MB |
| 786,795 signatures | ≈ 1.89 GB | 1,224,253,020 B ≈ 1.22 GB |
| PTC vote 146 − 96 + sig | 2,454 B | 1,606 B; 128 members (new `PTC_SIZE_PQ`): 205,568 B; 512 members: 822,272 B |
| 256 / 1,024 / 1,300 / 1,600 signatures | 615,424 / 2,461,696 / 3,125,200 / 3,846,400 B | 398,336 / 1,593,344 / 2,022,800 / 2,489,600 B |
| Proof equals raw signatures at | 209.4 KiB / 2,404 ≈ 89 | 204.4 KiB = 209,306 B / 1,556 ≈ 135; 279 KiB = 285,696 B / 1,556 ≈ 184 |
| Bundle of 20 votes | 48,384 against 50,960 B, 5 % saved | 144 + 20 × (8 + 1,556) = 31,424 against 20 × 1,700 = 34,000 B, 7.6 % saved |
| Signature on a 2 KiB / 16 KiB chunk | 117 % / 15 % | 76 % / 9.5 % |
| One packet | above 1,280 and 1,500 B | 1,556 B is still above 1,500 B: a vote needs two packets |

Rule for authors: recompute the book's own arithmetic with 1,556 B and say "since 7 December 2026; 2,404 B in the
November drafts". Keep every quoted measurement or simulation with the size it was made with, and say so.

## 6. Stale statements in the book

`python <scratch>/footprint.py book` counted the lines that carry the old facts on 2026-12-07: "2,404" 166 lines in
30 files (most in 26, 28, 34, 27, 36, 25), "186" 27, two-layer wording 68 (35 in Chapter 26), "2^20" trials 33,
"13,893,631" 2, leaf rule 10. Find them with:
`grep -n -E "2,404|2404|\b186\b|58 chains|two layers|bottom tree|top tree|13,893,631|1,200 bytes" book/NN-*.md`.
Places that need rewriting, not replacing: Chapter 26 Sections 26.7.4 and 26.8 (the scheme, its decision boxes, the
Mermaid field layout); `book/STYLE.md` section 6 (its example diagram shows the two-layer signature);
`book/D-parameters.md` Table D.14; `experiments/hash-sigs/compare.py` row "leanXMSS gen-2" and its README;
`book/figures/leanxmss-keys.svg` with `tools/draw_leanxmss.py` (a poster of the two-layer design, drawn 6 December).

## 7. Open questions

- Will the parameters change again before the deposit contract audit (a sub-MTU set of about 1,200 bytes was the
  alternative)?
- How do validators generate a 2^39.9-permutation key in practice (the spec's 62 minutes assume 2^28 permutations per
  second), and how do distributed validators do it?
- EthLib's leanXMSS test vectors were removed "until EthLib has the scheme".

## 8. Sources

- `sources/_clones/lean/leanVM`, tags `upd-old` (`fa4b4393`) and `upd-new` (`b813e679`): `doc/lean_xmss/main.tex`,
  `README.md`, `doc/site/benchmarks.json`, `doc/leanvm/body/10-ethereum.tex`, `doc/lean_sphincs/main.tex`,
  `formal/LIMITATIONS.md`; commits named above.
- `sources/_clones/cs-pq`, tag `upd-new` (`67c1688`): `specs/_features/pq/beacon-chain.md`, `presets/mainnet/pq.yaml`.
- The November specification: `sources/raw/pq-signatures-aggregation/leanXMSS_spec_draft_2026-11.tex`.

## 9. Not verified

- The call's transcript is machine-made; names and some words are mis-heard. The quotations in section 4 were read
  in it directly, not in the summary.
- The reason for 1,300 signatures in the benchmark is our arithmetic.
- Key-generation times for distributed validators are spoken estimates from the call, not measurements we can check.

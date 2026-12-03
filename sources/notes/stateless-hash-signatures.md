# Stateless and stateful hash-based signatures: SPHINCS, SPHINCS+, SLH-DSA, XMSS, LMS, and smaller successors

## 1. Scope

This note covers the following:

- The SPHINCS family, from SPHINCS (2015) through SPHINCS+ (2017–2022) to NIST's SLH-DSA (FIPS 205, August 2024).
- NIST's draft parameter sets for limited use (SP 800-230 ipd, April 2026).
- The standardised stateful schemes: XMSS/XMSS^MT (RFC 8391) and LMS/HSS (RFC 8554), both approved in NIST SP 800-208, and their place in CNSA 2.0.
- Research on smaller stateless signatures: Gravity-SPHINCS, PORS and Octopus, SPHINCS+C, SPHINCS-α, PORS+FP and its 2026 successors, and Bitcoin's Kudinov–Nick report and SHRINCS.
- Ethereum's leanSPHINCS as it stands on 2026-12-02.

The note is written for book Chapter 26 (`book/26-hash-based-signatures.md`). It also feeds Chapters 25 and 38.

Research date: **2026-12-02**. Every number below comes from a source opened on that date. The copies are in `sources/raw/hash-signatures/`, and file names are given in brackets, for example [fips205]. Numbers I derived with my own arithmetic are marked **(own calc.)**. The scripts are not part of the repository; the formulas are given inline so that anyone can redo the arithmetic.

Raw files (all under `sources/raw/hash-signatures/`):

| Tag | File |
|---|---|
| [fips205] | `fips205_slh-dsa_excerpts.txt` |
| [spx31] | `sphincsplus_v3.1_spec_excerpts.txt` |
| [sphincs15] | `sphincs2015_eurocrypt_excerpts.txt` |
| [sp230] | `nist_sp800-230_ipd.txt` |
| [sp230c] | `nist_sp800-230_ipd_public_comments_excerpts.txt` |
| [sp208] | `nist_sp800-208_excerpts.txt` |
| [rfc8391] | `rfc8391_xmss_excerpts.txt` |
| [rfc8554] | `rfc8554_lms_hss_excerpts.txt` |
| [cnsa] | `nsa_cnsa2_faq_v2.1_excerpts.txt` |
| [eprint] | `eprint_abstracts.txt` (16 abstract pages) |
| [kn-post] | `bitcoindev_kudinov_nick_2025-12_hash_signatures_post.txt` |
| [delving2158] | `delving_2158_shrincs_thread.md` |
| [shrincs-bip] | `shrincs_bip_SHRINCS.md_excerpts.txt` |
| [bs-report] | `blockstream_sphincs_parameters_report.txt` |
| [bip360] | `bip-0360_p2mr_excerpts.txt` |
| [leanS] | `leanSPHINCS_spec_3af32c7.tex` |
| [leanS-hist] | `leanSPHINCS_history_and_eip8141_prs.txt` |
| [openssl] | `openssl_NEWS_excerpts.txt` |
| [qrl-pors] | `qrllib_and_porsfp_readmes.txt` |

**One framing point for the chapter author.** Three different things are all loosely called "XMSS":

1. the XMSS of RFC 8391 and SP 800-208;
2. the XMSS layers inside SLH-DSA, which FIPS 205 footnote 2 says are *not* the RFC 8391 / SP 800-208 versions [fips205];
3. Ethereum's leanXMSS (generalised XMSS with incomparable encodings, synchronised to slots), covered in `sources/notes/pq-signatures-aggregation.md`.

The three are not interoperable, and their sizes are not comparable without saying which one is meant.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 1979 | Lamport one-time signatures (reference [30] of the SPHINCS paper) | [sphincs15] |
| 2011 | XMSS published at PQCrypto 2011 (named so in the XMSS-T and SPHINCS-α abstracts) | [eprint] 2015/1256, 2022/059 |
| 2013 | WOTS+ (Africacrypt 2013, per the SPHINCS-α abstract) | [eprint] 2022/059 |
| 2014-10-10 | ePrint 2014/795 "SPHINCS: practical stateless hash-based signatures" received (Bernstein, Hopwood, Hülsing, Lange, Niederhagen, Papachristodoulou, Schneider, Schwabe, Wilcox-O'Hearn); revised 2015-02-02 | [eprint], [sphincs15] |
| 2015 (April) | SPHINCS published at EUROCRYPT 2015 | [eprint] 2014/795 |
| 2016-01-02 | ePrint 2015/1256 "Mitigating Multi-Target Attacks in Hash-based Signatures" (Hülsing, Rijneveld, Song): XMSS-T, PKC 2016 | [eprint] |
| 2017-09-25 | ePrint 2017/933 "Improving Stateless Hash-Based Signatures" (Aumasson, Endignoux): PORS, Octopus, Gravity-SPHINCS; CT-RSA 2018 | [eprint] |
| 2018-01-29 | ePrint 2018/102 "Grafting Trees: a Fault Attack against the SPHINCS framework" (Castelnovi, Martinelli, Prest); PQCrypto 2018 | [eprint] |
| 2018-05 | RFC 8391 "XMSS: eXtended Merkle Signature Scheme" (Huelsing, Butin, Gazdag, Rijneveld, Mohaisen), IRTF, Category: Informational | [rfc8391] |
| 2018-07-13 | ePrint 2018/674 "Practical Fault Injection Attacks on SPHINCS" (Genêt, Kannwischer, Pelletier, McLauchlan) | [eprint] |
| 2019-04 | RFC 8554 "Leighton-Micali Hash-Based Signatures" (McGrew, Curcio, Fluhrer), IRTF CFRG, Category: Informational | [rfc8554] |
| 2019-09-25 | ePrint 2019/1086 "The SPHINCS+ Signature Framework" (Bernstein, Hülsing, Kölbl, Niederhagen, Rijneveld, Schwabe), CCS 2019: introduces FORS and tweakable hash functions | [eprint] |
| 2020 | Kudinov, Kiktenko and Fedorov point out a flaw in the tight SPHINCS+ proof | [eprint] 2022/346 |
| 2020-10 | NIST SP 800-208 "Recommendation for Stateful Hash-Based Signature Schemes" (Cooper, Apon, Dang, Davidson, Dworkin, Miller) approves LMS/HSS and XMSS/XMSS^MT | [sp208] |
| 2021-11-02 | SPHINCS+ team announces a recovered tight proof | [spx31] §9 |
| 2022-03-14 | ePrint 2022/346 "Recovering the tight security proof of SPHINCS+" (Hülsing, Kudinov) | [eprint] |
| 2022-06-10 | SPHINCS+ submission v3.1 (the basis of FIPS 205) | [spx31], [fips205] |
| 2022-06-16 | ePrint 2022/778 "SPHINCS+C: Compressing SPHINCS+ With (Almost) No Cost" (Kudinov, Hülsing, Ronen, Yogev) | [eprint] |
| 2022-08-15 | ePrint 2022/1061 "Breaking Category Five SPHINCS+ with SHA-256" (Perlner, Kelsey, Cooper), PQCrypto 2022 | [eprint] |
| 2022-12-14 | ePrint 2022/1725 "A note on SPHINCS+ parameter sets" (Kölbl, Philipoom): fewer than 2^64 signatures, OpenTitan case study | [eprint] |
| 2023 | SPHINCS-α (Zhang, Cui, Yu; ePrint 2022/059) at CRYPTO 2023 | [eprint] |
| 2023-08-24 | FIPS 205 initial public draft | [fips205] |
| 2024-01-05 | ePrint 2024/018 "Smaller Sphincs+" (Fluhrer, Dang) | [eprint] |
| **2024-08-13** | **FIPS 205 "Stateless Hash-Based Digital Signature Standard" published and effective** | [fips205] |
| 2024-10-21 | BIP-360 v0.3.0 replaces XMSS with Dilithium as a PQ option | [bip360] |
| 2024-12 | NSA CNSA 2.0 FAQ v2.1: LMS and XMSS for software and firmware signing; SLH-DSA not approved for NSS | [cnsa] |
| 2025-04-08 | OpenSSL 3.5.0 adds ML-KEM, ML-DSA and SLH-DSA | [openssl] |
| 2025-10-01 | OpenSSL 3.6.0 adds LMS signature verification "as per [SP 800-208]" | [openssl] |
| 2025-11-10 | ePrint 2025/2069 "Shorter Hash-Based Signatures Using Forced Pruning" (Abri, Katz): PORS+FP | [eprint] |
| 2025-12-05 | ePrint 2025/2203 "Hash-based Signature Schemes for Bitcoin" (Kudinov, Nick) received; approved 2025-12-08 | [eprint] |
| 2025-12-08 | Kudinov and Nick announce the report on bitcoindev: 4,036 B at 2^40, 3,440 B at 2^30, 3,128 B at 2^20 | [kn-post] |
| 2025-12-11 | Delving Bitcoin topic 2158: SHRINCS (stateful unbalanced XMSS plus stateless fallback) | [delving2158] |
| 2026-02-10 | BIP-360 v0.11.0: renamed to Pay-to-Merkle-Root (P2MR); no PQ signature scheme is included | [bip360] |
| **2026-04-13** | **NIST SP 800-230 ipd "Additional SLH-DSA Parameter Sets for Limited-Signature Use Cases" (Dang, Moody): six sets limited to 2^24 signatures** | [sp230] |
| 2026-06-12 | SP 800-230 comment deadline; the compilation of 18 comments is posted on 2026-07-01 | [sp230], [sp230c] |
| 2026-06-17 | Abri–Katz revised; "Published by the IACR in CRYPTO 2026" | [eprint] |
| 2026-06-27 | ePrint 2026/1328 "Shorter Hash-based Signatures via Bucket Thinning" (Ren, Zhang, Yu): BPORS+FP | [eprint] |
| 2026-10-06 | ePrint 2026/2374 "Shorter Few-Time Signatures from Hash Chains and Blockwise Forced Pruning" (Wang, Liu, Cui, Hu, Yu): BPORS-C+BFP | [eprint] |
| 2026-10-29 | leanVM `990b935`: leanSPHINCS is 4,276 B, 267 Keccak-f permutations, "up to 1.3B signatures", few-time layer "not FORS but a two-level forest of small WOTS keys" | [leanS-hist] |
| 2026-11-04 | leanVM `1753fde3` "new sphincs parameters (#655)": FORS plus a three-layer hypertree, 7,740 B, 492 permutations, 2^30. EIPs PR #12616 opened the same day ("Update EIP-8141: add lean sphincs") | [leanS-hist] |
| 2026-11-08 | leanVM `5e3ade21` "leanSphincs closer to FIPS205 (#662)": 7,740 B, **515** permutations | [leanS-hist] |
| 2026-11-10 | EIPs PR #12644 "Update EIP-8141: raise MAX_VERIFY_GAS to 300_000" opened | [leanS-hist] |
| 2026-11-23 | leanVM README benchmark update: 500 leanSPHINCS signatures aggregated in 0.722 s (was 0.986 s) | [leanS-hist] |
| 2026-11-24 | SHRINCS security analysis posted (121.4–122.7 bits classical; three conjectures) | [delving2158] #23 |
| 2026-11-25 | PQTS Breakout #19 (ethereum/pm issue #2312). No PQTS call was held between 2026-11-27 and 2026-12-02; the series is bi-weekly | `gh issue view 2312 -R ethereum/pm` |
| 2026-11-29 | leanVM `2729b13` documentation change only: the context string `leanSPHINCS` enters R, and verification does not check it | [leanS-hist] |
| 2026-11-30 | `SHRINCS/shrincs-bip` SHRINCS.md at `ab78e53e`: stateless path is SLH-DSA (h=45, d=5, k=10, a=13, w=16), 5,777 B | [shrincs-bip] |
| 2026-12-02 | SP 800-230 is still an initial public draft (the CSRC `/final` and `/2pd` pages return 404). EIPs PRs #12616 and #12644 are both OPEN | [sp230]; `gh pr view` |

Not verified today, and therefore kept out of the table: the dates of the SPHINCS+ submission to NIST round 1 and of NIST's selection of SPHINCS+ in 2022. See Section 9.

## 3. How it works

### 3.1 The building blocks, from zero

**One-time signature (OTS).** A key pair that may sign exactly one message.

- **Lamport (1979):** reveal one of two secrets per message bit.
- **Winternitz (WOTS, WOTS+):** split the message digest into base-w digits and walk a hash chain for each digit.

FIPS 205's WOTS+ has these parameters [fips205]:

| Quantity | Definition | Value when lg_w = 4 |
|---|---|---|
| w | 2^lg_w | 16 |
| len1 | ⌈8n / lg_w⌉ (message chains) | 2n |
| len2 | ⌊log2(len1·(w−1)) / lg_w⌋ + 1 (checksum chains) | 3, for every n in FIPS 205 |
| len | len1 + len2 | 2n + 3: 35 for n = 16, 51 for n = 24, 67 for n = 32 |

A WOTS+ signature is len·n bytes. The checksum stops an attacker from moving digits *up* a chain: raising any message digit lowers the checksum, and the checksum chains cannot be walked backwards.

**WOTS+C (Kudinov–Hülsing–Ronen–Yogev, ePrint 2022/778).** The signer grinds a counter until the digit sum equals a fixed target. The checksum chains are then unnecessary, which makes the signature smaller and verification cheaper. The abstract says: "there are predefined specific subsets of messages for which the WOTS+ and FORS signatures … can be compressed … We sign a hash of the message concatenated with a counter that was chosen such that the hashed value is in the subset" [eprint].

The constant-sum WOTS of SPHINCS-α (ePrint 2022/059) is a related idea. Its abstract claims that constant-sum WOTS+ is "size-optimal not only under Winternitz's OTS framework, but also among all tree-based OTS designs" [eprint].

**Few-time signature (FTS).** A key that may sign a few messages, losing security gradually with each use.

- **HORS:** reveal k of t secrets chosen by the digest.
- **HORST:** HORS with a Merkle tree over the t secrets, so that the public key is one root. Used in SPHINCS-256.
- **PORS:** HORS where the k indices are drawn without repetition by a PRNG (Gravity-SPHINCS).
- **FORS:** "Forest Of Random Subsets", k separate trees of t = 2^a leaves, with one leaf revealed per tree (SPHINCS+, SLH-DSA).

**Merkle tree / XMSS layer.** A binary hash tree over 2^h' OTS public keys. A signature carries the OTS signature and h' authentication-path nodes. One FIPS 205 XMSS signature is (h' + len)·n bytes [fips205].

**Hypertree (HT).** d layers of XMSS trees. Each tree's root is signed by a WOTS+ key in a leaf of a tree one layer up, and the single top root is the public key. The total height is h = d·h'. An HT signature is (h + d·len)·n bytes [fips205].

**Tweakable hash.** Every hash call takes a public seed PK.seed, a 32-byte address ADRS that names the call's position, and the input. FIPS 205 §11.1 gives the SHAKE instantiation [fips205]:

```text
F(PK.seed, ADRS, M1)  = SHAKE256(PK.seed || ADRS || M1, 8n)
H(PK.seed, ADRS, M2)  = SHAKE256(PK.seed || ADRS || M2, 8n)
Tl(PK.seed, ADRS, Ml) = SHAKE256(PK.seed || ADRS || Ml, 8n)
PRF(PK.seed, SK.seed, ADRS) = SHAKE256(PK.seed || ADRS || SK.seed, 8n)
PRFmsg(SK.prf, opt_rand, M) = SHAKE256(SK.prf || opt_rand || M, 8n)
Hmsg(R, PK.seed, PK.root, M) = SHAKE256(R || PK.seed || PK.root || M, 8m)
```

The SHA2 sets work differently:

- They use a 22-byte compressed address ADRSc: layer 1 byte, tree address 8 bytes, type 1 byte, plus the last 12 bytes [fips205 §11.2].
- At category 1, Hmsg = MGF1-SHA-256(R || PK.seed || SHA-256(R || PK.seed || PK.root || M), m) [fips205 §11.2.1].
- At categories 3 and 5, FIPS 205 uses SHA-512 for Hmsg, PRFmsg, H and Tl. This is the fix after Antonov's observation and the Perlner–Kelsey–Cooper attack (Section 3.7) [fips205, changes list].

**ADRS types** (FIPS 205 §4.2) [fips205]:

| Type | Name | Used for |
|---|---|---|
| 0 | WOTS_HASH | chain steps |
| 1 | WOTS_PK | compressing a WOTS+ public key |
| 2 | TREE | XMSS internal nodes |
| 3 | FORS_TREE | FORS tree nodes |
| 4 | FORS_ROOTS | compressing the k FORS roots |
| 5 | WOTS_PRF | WOTS+ secret generation |
| 6 | FORS_PRF | FORS secret generation |

Types 5 and 6 are new in FIPS 205 compared with SPHINCS+ v3 [fips205]. leanSPHINCS keeps types 0–6 and adds a type 7 for its WOTS+C encoding [leanS].

**Simple versus robust.** In SPHINCS+, the "robust" tweakable hashes XOR the input with bitmasks generated from PK.seed and ADRS. The "simple" ones skip the masks: "For the 'simple' instances, we take an approach inspired by the LMS proposal …" and "The 'simple' instances are faster as they omit the calls to the …" [spx31 §7]. The simple variant was added in round 2 [spx31 changes list]. FIPS 205 approves only 12 parameter sets, all of them "simple" [fips205].

### 3.2 FORS in detail, and the security-degradation formula

A FORS key is k trees, each with t = 2^a secret leaves. The first ⌈k·a/8⌉ bytes of the digest, md, are split into k a-bit indices, and the signer reveals in tree i the leaf selected by index i, together with its a-node authentication path.

- FORS signature: k·(1 + a)·n bytes [fips205 Figure 17].
- FORS public key: Tk applied to the k roots, under a FORS_ROOTS address. The verifier recomputes it from the signature (fors_pkFromSig, Algorithm 17) [fips205].

**Why reuse is tolerable.** Each message selects one FORS key out of 2^h, and the selection is random. A key that has already signed γ messages has revealed up to γ leaves per tree. A forger succeeds against that key only if every one of the k indices of a new digest lands on an already-revealed leaf. For one instance, that happens with probability (1 − (1 − 1/t)^γ)^k.

The SPHINCS+ v3.1 specification [spx31 §9] sums this over the number of times γ that the attacked instance has been used after q signatures:

```text
b = −log2( 1/2^(8n) + Σ_γ (1 − (1 − 1/t)^γ)^k · C(q, γ) · (1 − 1/2^h)^(q−γ) · 2^(−hγ) )
```

The quantum version takes half of this. The v3.1 worked example (t = 2^14, k = 22, h = 64, q = 2^64; this is the 256s FORS shape) gives a sum of about 2^−256.01, with most of the mass at γ = 7–13 [spx31].

**Single-instance degradation, worked examples (own calc.).** The formula is −k·log2(1 − (1 − 1/t)^γ) bits:

| Parameters | γ = 1 | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|---|
| 128s FORS (a = 12, k = 14) | 168.0 | 154.0 | 140.0 | 126.0 | 112.0 | 98.1 | 84.2 |
| SP 800-230 128-24 FORS (a = 24, k = 6) | 144.0 | 138.0 | 132.0 | 126.0 | 120.0 | – | 108.0 |
| leanSPHINCS FORS (a = 10, k = 24) | 240.0 | 216.0 | 192.1 | 168.1 | 144.3 | 120.5 | – |

Each doubling of γ costs about k bits while γ ≪ t. So few large trees (small k) degrade slowly per use, and many small trees degrade quickly.

**Whole-scheme degradation against the number of signatures q (own calc.).** I evaluated the sum term of the formula above, without the 2^(−8n) floor, approximating the binomial by a Poisson with mean q/2^h. Figures are bits:

| Set (h, a, k) | 2^20 | 2^24 | 2^30 | 2^40 | 2^50 | 2^60 | 2^64 | 2^68 | 2^72 |
|---|---|---|---|---|---|---|---|---|---|
| 128s (63, 12, 14) | 211 | 207 | 201 | 191 | ~180 | 155.5 | **133.7** | 94.8 | 43.0 |
| 128f (66, 6, 33) | 244 | 240 | 234 | 218 | ~196 | 158.6 | 131.4 | 86.2 | 18.8 |
| 192s (63, 14, 17) | 281 | 277 | 271 | 261 | ~248 | 219.2 | 193.9 | 148.2 | 85.0 |
| 256s (64, 14, 22) | 352 | 348 | 342 | 332 | ~315 | 282.6 | 256.0 | 207.3 | 131.0 |
| SP 800-230 128-24 (22, 24, 6) | 142.1 | **128.6** | 95.9 | 36.1 | ~0 | 0 | 0 | 0 | 0 |
| SHRINCS stateless (45, 13, 10) | 155 | 151 | 145 | **130.2** | ~78 | 0.3 | 0 | 0 | 0 |
| leanSPHINCS FORS (26, 10, 24) | 219.6 | 197.7 | **129.8** | 0 | 0 | 0 | 0 | 0 | 0 |

The 2^50 column is interpolated from my 2^48 and 2^52 values. Checks against the published figures:

- 128s at 2^64 gives 133.7, matching the bitsec value of 133 in SPHINCS+ v3.1 Table 3. 192s gives 193.9 against Table 3's 193 [spx31].
- 128-24 at 2^24 gives 128.6. This matches NSA's comment that the SP 800-230 sets "hit the target exactly" [sp230c].
- At 2^27 the value is 113.4, consistent with Cisco/Fluhrer's comment that 128-24 can be "overused" to 2^27.25 signatures while keeping 112 bits [sp230c].
- The leanSPHINCS row covers only the FORS/hypertree term. The leanSPHINCS spec states its own target, (q + c)/2^127, with a Lean proof for q_s = 1,182,000,000 ≈ 2^30.14 [leanS].

Read the table this way. The standard sets lose security smoothly past 2^64: 128s is still near 95 bits at 2^68.

**Correction (2026-12-02, after `experiments/hash-sigs/sphincs.py`, table 5g).** An earlier version of this paragraph said that the 2^24 and 2^30 sets "fall off a cliff" past their limit. Counted in doublings past each set's own limit, that is true only for leanSPHINCS. 128-24 loses 5 to 6 bits per doubling (128.6 at the limit, 107.7 after four doublings), which is less than 128s loses (133.7 at the limit, 94.8 after four doublings: 8 to 13 bits per doubling). SHRINCS loses 2.5 to 4 bits per doubling (130.2 → 117.7 after four). The leanSPHINCS FORS and hypertree term loses 18 to 21 bits per doubling (129.8 → 51.1 after four doublings). The difference between the standard and the reduced sets is the margin, not the slope: 128s at its limit is in practice never reached (2^64 signatures), while a busy signer can pass 2^24 or 2^30. That is why NSA asks for a cushion and SP 800-208-style counting [sp230c].

### 3.3 How R and the digest select the indices (FIPS 205 Algorithm 19)

The digest bytes are split as follows (lines 6–10) [fips205]:

```text
m = ⌈k·a/8⌉ + ⌈(h − h/d)/8⌉ + ⌈h/(8d)⌉
digest = Hmsg(R, PK.seed, PK.root, M)              (m bytes)
md        = first ⌈k·a/8⌉ bytes                     -> k FORS leaf indices
idx_tree  = next ⌈(h − h/d)/8⌉ bytes mod 2^(h − h/d) -> which bottom-layer XMSS tree
idx_leaf  = next ⌈h/(8d)⌉ bytes mod 2^(h/d)          -> which leaf in that tree, i.e. which FORS key
```

The FORS key is therefore chosen by the hash of the message and R. The signer has no counter and keeps no state; the verifier recomputes the same choice from R, which travels in the signature. In SPHINCS+ this is called "verifiable index selection": the message digest is now computed as (md || idx) = H_msg(R, PK, M), with R = PRF_msg(SK.prf, OptRand, M) [spx31 changes list].

### 3.4 Keys

- Private key: (SK.seed, SK.prf, PK.seed, PK.root), 4n bytes. Public key: (PK.seed, PK.root), 2n bytes [fips205 Algorithm 18].
- SK.seed, SK.prf and PK.seed "shall be generated using an approved random bit generator … at least 8n bits of security strength" [fips205 Algorithm 21].
- Key generation computes only the top-layer XMSS tree: PK.root = xmss_node(SK.seed, 0, h', PK.seed, ADRS) with the layer set to d − 1 [fips205 Algorithm 18].
- Sizes: public key 32/48/64 bytes and private key 64/96/128 bytes for n = 16/24/32 [spx31 Table 8].

### 3.5 Signing and verification, step by step

**Signing (FIPS 205 Algorithm 19, slh_sign_internal)** [fips205]:

1. ADRS ← 32 zero bytes.
2. opt_rand ← addrnd for the hedged variant, or opt_rand ← PK.seed for the deterministic variant.
3. R ← PRFmsg(SK.prf, opt_rand, M); the signature starts with R.
4. digest ← Hmsg(R, PK.seed, PK.root, M).
5. Split the digest into md, idx_tree and idx_leaf (Section 3.3).
6. Set the ADRS tree address to idx_tree, the type to FORS_TREE and the key-pair address to idx_leaf.
7. SIG_FORS ← fors_sign(md, SK.seed, PK.seed, ADRS); append it.
8. PK_FORS ← fors_pkFromSig(SIG_FORS, md, PK.seed, ADRS).
9. SIG_HT ← ht_sign(PK_FORS, SK.seed, PK.seed, idx_tree, idx_leaf); append it.
10. Return SIG = R || SIG_FORS || SIG_HT.

**Verification (Algorithm 20, slh_verify_internal)** [fips205]:

1. Reject unless |SIG| = (1 + k(1 + a) + h + d·len)·n.
2. Parse R = SIG[0:n], then SIG_FORS, then SIG_HT.
3. digest ← Hmsg(R, PK.seed, PK.root, M); split it as in signing.
4. Set the ADRS as in signing, and compute PK_FORS ← fors_pkFromSig(SIG_FORS, md, PK.seed, ADRS).
5. Return ht_verify(PK_FORS, SIG_HT, PK.seed, idx_tree, idx_leaf, PK.root). This climbs d layers: at each layer it recovers a WOTS+ public key from its signature, hashes it into a leaf, follows h' path nodes to a root, and that root becomes the message of the next layer. The final root must equal PK.root.

**External interface.** slh_sign(M, ctx, SK) prefixes M' = toByte(0, 1) || toByte(|ctx|, 1) || ctx || M, with ctx at most 255 bytes. hash_slh_sign (HashSLH-DSA) uses the prefix byte 1 plus a DER-encoded hash OID. Separating pure signing from pre-hash signing is new since the initial public draft (Algorithms 22–25) [fips205].

**Hedged versus deterministic.** "The hedged variant is the default and should be used on platforms where side-channel attacks are a concern … The deterministic variant is available for platforms where a random bit generator is not available" [fips205 §9.2]. SPHINCS+ v3.1 explains why R is not simply random: a truly random R would make signing depend on the quality of the randomness, so the PRF keeps the scheme secure even if opt_rand is bad [spx31 §8].

### 3.6 The FIPS 205 parameter sets

FIPS 205 Table 2 [fips205]. Each row exists as a SHA2 set and a SHAKE set, for 12 sets in total. The bitsec column is SPHINCS+ v3.1 Table 3 [spx31].

| Set | n | h | d | h' | a | k | lg_w | m | Category | pk B | sig B | bitsec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SLH-DSA-*-128s | 16 | 63 | 7 | 9 | 12 | 14 | 4 | 30 | 1 | 32 | **7,856** | 133 |
| SLH-DSA-*-128f | 16 | 66 | 22 | 3 | 6 | 33 | 4 | 34 | 1 | 32 | 17,088 | 128 |
| SLH-DSA-*-192s | 24 | 63 | 7 | 9 | 14 | 17 | 4 | 39 | 3 | 48 | 16,224 | 193 |
| SLH-DSA-*-192f | 24 | 66 | 22 | 3 | 8 | 33 | 4 | 42 | 3 | 48 | 35,664 | 194 |
| SLH-DSA-*-256s | 32 | 64 | 8 | 8 | 14 | 22 | 4 | 47 | 5 | 64 | 29,792 | 255 |
| SLH-DSA-*-256f | 32 | 68 | 17 | 4 | 9 | 35 | 4 | 49 | 5 | 64 | 49,856 | 255 |

**Size formula.** sig = n·(1 + k(1 + a) + h + d·len) [fips205 Figure 17 / Algorithm 20, line 1].

**Worked derivation for SLH-DSA-128s (own calc.).**

1. n = 16, lg_w = 4, so w = 16.
2. len1 = 32, len2 = ⌊log2(32·15)/4⌋ + 1 = ⌊8.91/4⌋ + 1 = 3, so len = 35.
3. R = 1 block.
4. FORS = 14 × (1 + 12) = 182 blocks.
5. HT = 63 path nodes + 7 × 35 WOTS values = 63 + 245 = 308 blocks.
6. Total 1 + 182 + 308 = 491 blocks × 16 B = **7,856 B**. In bytes: 16 + 2,912 + 4,928.

The same formula reproduces all 12 FIPS 205 sizes, the three SP 800-230 sizes (3,856 / 7,752 / 14,944) and SHRINCS's 5,776 (own calc.).

**Digest length check (own calc.).** For 128s, m = ⌈14·12/8⌉ + ⌈54/8⌉ + ⌈9/8⌉ = 21 + 7 + 2 = 30, which matches the table.

**Signature limit.** "2^64 signatures" per key. FIPS 205 footnote 22: at 10^10 signatures per second, 2^64 signatures take more than 58 years [fips205]. The key holds 2^63, 2^64, 2^66 or 2^68 FORS keys, with d ∈ {7, 8, 17, 22} [fips205].

**Message binding.** Finding an Hmsg collision costs about 2^((h + k·a)/2) [fips205 footnote 23]. For every set except 128f this is below the claimed category [fips205]. My arithmetic: (63 + 168)/2 = 115.5 for 128s and (66 + 198)/2 = 132 for 128f. So SLH-DSA is not collision-resilient in this sense; only the signer can exploit such a collision.

**Hash-call counts.** These come from the SPHINCS+ v3.1 Table 1 formulas [spx31]:

- Key generation: F = 2^h'·w·len, H = 2^h' − 1, PRF = 2^h'·len, T = 2^h'.
- Signing: F = kt + d·2^h'·w·len, H = k(t − 1) + d(2^h' − 1), PRF = kt + d·2^h'·len, T = d·2^h'.
- Verification: F = k + d·w·len (worst case), H = k·log t + h, T = d.

Totals (own calc., summing all call types):

| Set | Key generation | Signing | Verification (worst) |
|---|---|---|---|
| 128s | ~306k | ~2.31M | ≤4,172 |
| 128f | ~4.8k | ~111k | ≤12,639 |
| 192s | ~445k | ~3.95M | ≤6,037 |
| 256s | ~292k | ~3.42M | ≤8,978 |
| SP 800-230 128-24 | ~1.43 billion | ~1.74 billion | ≤445 |

**Correction (2026-12-02, after `experiments/hash-sigs/sphincs.py`, tables 2a and 3b).** The totals above are upper bounds, because Table 1 of the SPHINCS+ specification counts w calls of F per chain where a chain needs w − 1. Exact counts for the FIPS 205 structure, checked against running code for 128s: key generation 287,743, signing 2,186,223, verification 3,929 in the worst case (2,159 for the measured message). For 128-24 the exact formulas give 1,149,239,295 for key generation and 1,451,229,181 for signing, of which FORS is 301,989,884. That 1.45 billion agrees with the figure reported in PQTS #14 and is close to Fluhrer's 1,460M, so the "different accounting" listed under Not verified is mostly this overcount. Use the exact counts.

Cisco/Fluhrer's comment counts 128-24 signing as 302M (FORS) + 1,158M (the single h' = 22 tree) = 1,460M hashes. With the tree fully cached it is 302M, and verification is 311 hashes [sp230c]. The Blockstream report counts SHA-256 *compressions*, a different unit: 128s key generation 292,351, signing 2,218,200, verification 2,193 on average and 3,893 in the worst case [bs-report].

**Benchmarks** (SPHINCS+ v3.1 §10). Platform: "one core of a 3.1 GHz Intel Xeon E3-1220 (Haswell)", TurboBoost off, gcc 7.5 -O3 [spx31]. The table rows were re-extracted with `pdftotext -raw`; the layout extraction scrambles them.

| Set | Implementation | Key generation (cycles) | Signing (cycles) | Verification (cycles) |
|---|---|---|---|---|
| SHA2-128s-simple | reference | 358,061,994 | 2,721,595,944 | 2,712,044 |
| SHAKE-128s-simple | reference | 616,484,336 | 4,682,570,992 | 4,764,084 |
| SHA2-128s-simple | AVX2 | 84,964,790 | 644,740,090 | 861,478 |
| SHA2-128f-simple | AVX2 | 1,334,220 | 33,651,546 | 2,150,290 |
| SHAKE-128s-simple | AVX2 | 143,900,796 | 1,102,470,520 | 1,189,102 |

At 3.1 GHz, 644.7M cycles is about 0.21 s per 128s signature with AVX2, and the reference SHA2 implementation needs about 0.88 s (own calc.).

**SPHINCS-256 (2015)** [sphincs15]:

- Parameters: n = 256 bits, m = 512, h = 60, d = 12, w = 16, HORST t = 2^16, k = 32, ℓ = 67, x = 6.
- Sizes: signature **41,000 B**, public key 1,056 B, private key 1,088 B.
- Hashes: BLAKE-256/512, ChaCha12, and the ChaCha permutation for F and H.
- Speed on a Xeon E3-1275 (Haswell): signing 51,636,372 cycles, verification 1,451,004, key generation 3,237,260; more than 200 signatures per second on 4 cores at 3.5 GHz.
- Design arguments in the paper:
  - Goldreich's stateless tree would be above 1 MB.
  - Switching from HORS to HORST shrinks the few-time part from 2 MB to 16 KB.
  - With random leaves, a height-128 tree instead of 256 gives roughly a 2^−30 chance of OTS reuse within 2^50 signatures.
- Security analysis at q = 2^50:
  - a HORST key used 6 times has probability about 2^−9.5, with attack cost 2^269 classical and 2^134 quantum;
  - γ = 9 gives 2^125.3 at probability below 2^−48;
  - signing 2^50 messages at 2^20 signatures per second "takes over 30 years".

### 3.7 Attacks and their fixes

**Fault attacks.**

- *Grafting Trees* (Castelnovi–Martinelli–Prest, ePrint 2018/102, PQCrypto 2018) is "the first fault attack against the framework underlying SPHINCS, Gravity-SPHINCS and SPHINCS+". It "allows to forge any message signature at the cost of a single faulted message", and "the faulted signatures remain valid, which renders our attack both stealthy and practical" [eprint]. The mechanism (described here from the abstract and FIPS 205's citation, not from the paper body): a fault while a non-top layer is computed makes a WOTS+ key sign a second, wrong subtree root; two signatures by one OTS key let the attacker graft their own subtree.
- *Practical Fault Injection Attacks on SPHINCS* (Genêt, Kannwischer, Pelletier, McLauchlan, ePrint 2018/674) mounts it with "a simple voltage glitch injection" on an Arduino Due (ARM Cortex-M3). It collected enough faulty signatures "to create a universal forgery within seconds". The attack "also applies to stateful schemes" (XMSS, LMS); "caching one-time signatures can entirely prevent the attack for stateful schemes", while protecting stateless schemes "is more challenging" [eprint].
- Later work cited by FIPS 205: Amiet et al. 2020, "FPGA-based SPHINCS+ Implementations: Mind the Glitch" (DSD 2020, pp. 229–237), and Genêt 2023, "On Protecting SPHINCS+ Against Fault Attacks" (TCHES 2023(2):80–114) [fips205 refs 20–21]. I did not open either paper.
- SP 800-208 ties its rule that each tree root is signed only once to fault attacks (refs [9], [10] there) [sp208].
- SPHINCS+ v3.1 §9.4 names randomisation through OptRand as an additional line of defence against DPA and faults [spx31].

**Side channels.** Kannwischer, Genêt, Butin, Krämer and Buchmann, "Differential Power Analysis of XMSS and SPHINCS", COSADE 2018, pp. 168–188 [fips205 ref 17].

**Category-5 SHA-256 attack.** Perlner, Kelsey and Cooper, ePrint 2022/1061, PQCrypto 2022 (pp. 501–522 per FIPS 205 ref [35]). Antonov's observation showed that SHA-256-based tweakable hashing "did not have DM-SPR at NIST category five". The paper turns that into "a complete forgery attack that reduces the concrete classical security of these parameter sets by approximately 40 bits", by applying Antonov's technique to WOTS+ public keys and building "a slightly altered version of the original hypertree" [eprint]. FIPS 205's fix is SHA-512 for H, Tl, Hmsg and PRFmsg at categories 3 and 5 [fips205].

**Multi-target attacks.**

- Hülsing, Rijneveld and Song (PKC 2016) note that earlier schemes faced "a loss of security, linear in performance parameters like the total tree height". They fix this with XMSS-T, whose keyed, address-separated hashing gives tight security. The technique "also appl[ies] directly to … SPHINCS" [eprint].
- In SPHINCS+, PK.seed and ADRS in every call are the countermeasure, and FIPS 205 adds PK.seed to PRF "against multi-key attacks" [fips205].
- RFC 8391 does the same with keys and bitmasks derived from the public seed and the address [rfc8391].
- RFC 8554 puts the 16-byte identifier I and the node and leaf numbers into every hash. The Fluhrer17 corollary bounds the success probability below 2^−129 for an attacker making 2^120 compressions against 2^64 keys [rfc8554].

**Tight-proof flaw.** "In 2020, Kudinov, Kiktenko, and Fedorov pointed out a flaw in the tight security proof of the SPHINCS+ construction." Hülsing and Kudinov (ePrint 2022/346) give a new proof through "WOTS-TW", recovering "almost the same bound … with only a factor w loss" [eprint].

In 2026-11 the SHRINCS analysis found a further accounting issue. The tight theorem "states its hash-function terms at the running time of the forger, but its reductions build the whole virtual hypertree. At the h = 63 parameter sets of FIPS 205 this is more than 2^72 hash evaluations. If we charge this work, it alone sets a security bound at about 2^−52." The authors repair it with a "collection oracle" [delving2158 #23]. This is a draft that has not been peer reviewed.

**Reusing one XMSS or LMS leaf.** The reference is Groot Bruinderink and Hülsing, "'Oops, I Did It Again' – Security of One-Time Signatures Under Two-Message Attacks", SAC 2017 [fips205 ref 22; sp208 ref 13]. SP 800-208's rules are a response to it:

- the leaf index must be updated in non-volatile memory *before* the signature is exported;
- private keys must not be exported "even in encrypted form";
- signing must happen in a FIPS 140 Level 3 or higher module [sp208].

RFC 8554 §9.2 warns that writes through OS and disk caches (O_SYNC) can silently lose the state update [rfc8554].

### 3.8 The stateful standards: XMSS / XMSS^MT and LMS / HSS

**RFC 8391 (May 2018, IRTF, Informational)** [rfc8391]:

- XMSS signature = 4-byte index || n-byte randomness r || WOTS+ signature (len·n) || h path nodes, so |Sig| = 4 + n + len·n + h·n.
- XMSS^MT uses a ⌈h/8⌉-byte index and d layers.
- The rationale fixes w = 16. The public key and the index enter the hash key against multi-target attacks.

Selected parameter sets [rfc8391 Tables 3 and 5]:

| Parameter set | Signature (B) | Note |
|---|---|---|
| XMSS-SHA2_10_256 | 2,500 | keygen 1,238,016, sign 5,725, verify 1,149 calls |
| XMSS-SHA2_16_256 | 2,692 | |
| XMSS-SHA2_20_256 | 2,820 | keygen about 1,268×10^6, sign 11,455, verify 1,159 calls |
| XMSSMT-SHA2_20/2_256 | 4,963 | |
| XMSSMT-SHA2_20/4_256 | 9,251 | |
| XMSSMT-SHA2_40/2_256 | 5,605 | |
| XMSSMT-SHA2_40/4_256 | 9,893 | |
| XMSSMT-SHA2_40/8_256 | 18,469 | |
| XMSSMT-SHA2_60/3_256 | 8,392 | 2^60 signatures |
| XMSSMT-SHA2_60/6_256 | 14,824 | |
| XMSSMT-SHA2_60/12_256 | 27,688 | |

Check (own calc.): 4 + 32 + 67·32 + 10·32 = 2,500, and 8 + 32 + 3·2,144 + 60·32 = 8,392.

**RFC 8554 (April 2019, IRTF CFRG, Informational)** [rfc8554]:

- LM-OTS signature = 4 + n·(p + 1) with n = 32:

  | Type | p | Signature (B) |
  |---|---|---|
  | W1 | 265 | 8,516 |
  | W2 | 133 | 4,292 |
  | W4 | 67 | 2,180 |
  | W8 | 34 | 1,124 |

- LMS tree heights 5, 10, 15, 20 and 25; HSS allows L = 1–8 levels.
- Table 3 (W8, 3.3 GHz Xeon):

  | Configuration | Signature (B) | Key generation |
  |---|---|---|
  | single tree, h = 15 | 1,616 | 6 s |
  | single tree, h = 20 | 1,776 | 3 min |
  | single tree, h = 25 | 1,936 | 1.5 h |
  | two levels, 20/10 | 3,332 | |
  | two levels, 25/15 | 3,652 | "34 years" of signing at 1,000 signatures per second |

  Signing takes about 4 ms and verification about 2.6 ms.
- Check (own calc.): HSS(L = 1, h = 20, W8) = 4 (Nspk) + 4 (q) + 1,124 (LM-OTS) + 4 (type) + 20·32 = 1,776.

**NIST SP 800-208 (October 2020)** [sp208]:

- Approves LMS/HSS and XMSS/XMSS^MT with SHA-256, SHA-256/192, SHAKE256/256 and SHAKE256/192. A 192-bit output gives 2^96 collision resistance.
- Limits: HSS up to 8 levels, XMSS^MT up to 12; LMS heights 5, 10, 15, 20 and 25.
- Requires signing in hardware modules at FIPS 140 Level 3 or higher with a non-modifiable operational environment.
- Forbids private-key export, requires the leaf index to be written to non-volatile memory before the signature is released, signs each tree root only once, and recommends monotonic counters.
- Gives a worked distributed example: XMSSMT-SHA2_20/2_256 spread over two modules with 10 bottom trees each.
- Scope, quoted: "Stateful HBS schemes are not suitable for general use because they require careful state management that is often difficult to assure … stateful HBS schemes are primarily intended for applications with the following characteristics: 1) it is necessary to implement a digital signature scheme in the near future; 2) the implementation will have a long lifetime; and 3) it would not be practical to transition to a different digital signature scheme once the implementation has been deployed. An application that may fit this profile is the authentication of firmware updates for constrained devices."

**CNSA 2.0 (NSA FAQ v2.1, December 2024)** [cnsa]:

- LMS and XMSS are approved for software and firmware signing ("All parameters approved"), and LMS SHA-256/192 is recommended.
- **HSS and XMSS^MT are not allowed.**
- Signing and the state must be held in hardware.
- "SLH-DSA … is not part of CNSA and is not approved for any use in NSS." ML-DSA-87 is approved for any use.
- Dates: new acquisitions from 2027-01-01; phase-out by 2030-12-31; mandated by 2031-12-31; all NSS quantum-resistant by 2035.
- NSA's comment on SP 800-230 is consistent: "we do not have a use case for SLH-DSA" [sp230c].

**How these differ from Ethereum's generalised XMSS (leanXMSS).** The stateful standards keep state as a counter on the signer's storage, which SP 800-208 polices with hardware and ordering rules. Ethereum's validator signatures bind leaf i to slot or epoch i, so the "state" is the clock, and reusing a leaf is double signing, which is already slashable (Chapter 26 §26.6–26.7; see `sources/notes/pq-signatures-aggregation.md`). leanXMSS also uses a target-sum (incomparable) encoding instead of the WOTS+ checksum, and a 32-byte public key: the leanVM bindings READMEs at `3af32c76` say "signatures are 2404 (leanXMSS) or 7740 (leanSPHINCS) bytes" [leanS-hist]. None of the leanXMSS parameter sets is in RFC 8391, RFC 8554 or SP 800-208.

### 3.9 Smaller stateless signatures (2017–2026)

| Work | Idea | Headline number | Status | Source |
|---|---|---|---|---|
| Gravity-SPHINCS (Aumasson, Endignoux, ePrint 2017/933) | PORS (HORS without index repetition), secret-key caching, batch signing, mask-less hashing, **Octopus** (removing redundant authentication-path nodes) | ~30 KB instead of SPHINCS's 41 KB; keys 32/64 B instead of ~1 KB | CT-RSA 2018; round-1 NIST candidate (not verified) | [eprint] |
| SPHINCS+ / FORS (ePrint 2019/1086) | FORS + tweakable hashes | 128s 7,856 B | standardised in FIPS 205 | [eprint], [fips205] |
| SPHINCS+C (Kudinov, Hülsing, Ronen, Yogev, ePrint 2022/778) | WOTS+C and FORS+C: grind a counter so that the digest lands in a compressible subset | 128s: 7,856 → **6,304 B** (~20%) "while still reducing the signer's running time" | ePrint says "Preprint"; Abri–Katz cite it as "Oakland 2023" | [eprint] |
| SPHINCS-α (Zhang, Cui, Yu, ePrint 2022/059) | constant-sum WOTS+ | "improvement in both sign time and signature size" | CRYPTO 2023 | [eprint] |
| Kölbl–Philipoom (ePrint 2022/1725) | SLH-DSA-compatible sets with fewer than 2^64 signatures; "security degrades slowly if one exceeds the limits" | OpenTitan firmware case study | preprint | [eprint] |
| Fluhrer–Dang, "Smaller Sphincs+" (ePrint 2024/018) | a simpler formula for security against the number of signatures; parameter search | (basis of SP 800-230, inferred from authorship) | preprint | [eprint] |
| NIST SP 800-230 ipd | six sets, limit 2^24, hypertree caching allowed | 128-24: **3,856 B** | draft (2026-04-13) | [sp230] |
| Abri–Katz PORS+FP (ePrint 2025/2069) | forced pruning applied to PORS | "can improve upon SPHINCS+C … in all respects", up to 20% smaller than the Fluhrer–Dang sets | CRYPTO 2026 | [eprint] |
| Ren–Zhang–Yu BPORS+FP (ePrint 2026/1328) | bucket thinning: PORS child keys under a FORS-like outer layer | on the SP 800-230 sets: −22% to −26% total (PORS+FP: −10% to −14%) | preprint | [eprint] |
| Wang–Liu–Cui–Hu–Yu BPORS-C+BFP (ePrint 2026/2374) | short hash chains at the leaves, blockwise pruning budgets | −8.3% to −18.1% on six standard settings; −32.5% to −36.5% on three limited-use settings | preprint | [eprint] |
| Kudinov–Nick (ePrint 2025/2203) | SPHINCS+C, TL-WOTS-TW and PORS+FP with lower limits | **4,036 B at 2^40, 3,440 B at 2^30, 3,128 B at 2^20** | preprint | [eprint], [kn-post] |

**SP 800-230 ipd parameter sets** [sp230]. Each has a SHA2 and a SHAKE version.

| Set | n | h | d | h' | a | k | lg_w | m | Category | pk B | sig B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SLH-DSA-*-128-24 | 16 | 22 | 1 | 22 | 24 | 6 | 2 | 21 | 1 | 32 | 3,856 |
| SLH-DSA-*-192-24 | 24 | 21 | 1 | 21 | 25 | 9 | 3 | 32 | 3 | 48 | 7,752 |
| SLH-DSA-*-256-24 | 32 | 21 | 1 | 21 | 25 | 12 | 2 | 41 | 5 | 64 | 14,944 |

Points to note about these sets:

- d = 1: one XMSS tree of height 21–22, with no hypertree.
- lg_w = 2 or 3: shorter chains and more of them.
- Few, very tall FORS trees (a = 24–25).
- The document states: "a strict limit of 2^24 signatures per signing key … not approved for general-purpose use" and "an implementation may optionally cache some specific levels … or the whole hypertree" [sp230].

The public comments on SP 800-230 [sp230c]:

- **NSA:** no use case; asks for a cushion and for SP 800-208-like restrictions; wants caching removed.
- **Cisco (Fluhrer):** the cost figures above. Alternative sets: L1 h = 28, a = 21, k = 6, w = 2 → 3,664 B; L3 7,104 B; L5 13,952 B.
- **AWS:** degradation is gradual. **Google:** firmware boot time. **PQShield:** 2^24 is a lot, and about 400 B could be saved at 2^10. **MTG:** asks for 2^16. **Bank of America:** 8,388,607 xmss_node calls at key generation.

**PORS+FP tool README example** (not a standard set): n = 16, w = 16, h = 12, d = 2, t = 512, k = 17, q = 1,024, m_max = 118 → 3,492 B (−13.7%), 131.4 bits, expected 1,574 grinding trials, verification 728 calls [qrl-pors].

### 3.10 Bitcoin

- **Kudinov–Nick** [kn-post]:
  - "Standard SPHINCS+ signatures are almost 8KB. … SPHINCS+ is designed to support up to 2^64 signatures. We argue that this bound can be set lower for Bitcoin use-cases."
  - With WOTS+C, FORS+C and PORS+FP: 4,036 B at 2^40, 3,440 B at 2^30, 3,128 B at 2^20.
  - The public key "can be around 256 bits"; "ML-DSA pk+sig size is at least 3732 bytes".
  - Argues that NIST Level 1 is enough: "Quantum attacks require not just O(2^64) operations but approximately 2^78 Toffoli depth".
  - HD wallets: "public child key derivation does not seem to be efficiently achievable", while hardened derivation is possible.
  - Multi-signatures and threshold signatures give little gain or need a trusted dealer.
  - Open questions posed: performance on low-power devices; "Should multiple schemes with different signature limits be standardized?"; "Is there value in supporting stateful schemes alongside stateless ones?"
- **SHRINCS** [delving2158]:
  - pk = H(pk1, pk2), combining a stateful key and a stateless key.
  - "Restore(seed)" sets the state to LOST, after which the device signs only statelessly.
  - The stateful part is an *unbalanced* XMSS: the q-th one-time key sits at depth q, so a signature is 292 B (WOTS+C) + 16q B of path. The original intact-state formula is min(292 + 16q, s_l) + 16.
  - The topic title advertises "324-byte" signatures.
  - SHRINCS-L performance on Liquid (2026-03-16), a static master seed with an id (2026-06-29), the security analysis (2026-11-24) and SeedSigner board timings (2026-11-25):

    | | Pi Zero 2 W | Pi Zero | ESP32-P4 | ESP32-S3 | RP2350 |
    |---|---|---|---|---|---|
    | Stateless signing (s) | 1.93 | 3.91 | 4.89 | 5.79 | 7.71 |

    Signing is "21 to 22% less time than SLH-DSA-SHA2-128s".
- **SHRINCS spec at `ab78e53e` (2026-11-30)** [shrincs-bip]:
  - public key 48 B (pk_seed, sl_root, sf_root);
  - stateful signature 548–4,619 B (an FXMSS signature plus a randomiser and an index), always below the stateless size so that the two kinds are distinguishable by length;
  - stateless signature 5,777 B = 1 indicator byte + 5,776 B SLH-DSA with h = 45, d = 5, h' = 9, k = 10, a = 13, lg_w = 4, SHA-256, budget 2^40;
  - stateless signing 1,707,229 SHA-256 compressions on average;
  - stateless verification 467–2,792 compressions.
- **Blockstream SPHINCS-Parameters report** (commit b84af7a, 2026-12-01) [bs-report]:

  | | Baseline 128s | Candidate 1 | Candidate 2 |
  |---|---|---|---|
  | (h, d, k, a, w) | (63, 7, 14, 12, 16) | (45, 5, 10, 13, 16) | (45, 5, 8, 16, 16) |
  | Size (B) | 7,856 | 5,776 | 5,712 |
  | Key generation (compressions) | 292,351 | 292,351 | 292,351 |
  | Signing (compressions) | 2,218,200 | 1,707,229 | 3,034,335 |
  | Verification (compressions) | 2,193 | 1,578 | 1,574 |

  The filter coefficients are X_size = 0.74, X_kg = 2.0, X_sg = 2.0, X_sv = 0.8 and X_cb = 1.0. The report notes that "even a hardware wallet takes 2–3 seconds to produce an SLH-DSA signature" and that pruning (conduition's blog) can cut signing cost further.
- **SHRINCS security analysis** [delving2158 #23]: 121.4–122.7 bits classical for the proposed parameters. Quantum bounds reach 1 at 2^58.0–2^59.2 hash queries. The results rest on three conjectures:
  1. an SM-DSPR bound;
  2. that the collection-oracle lemma transfers from ideal to concrete hash functions;
  3. that the WOTS+C counter search "always succeeds within its 2^16 counters".
- **BIP-360** is now "Pay-to-Merkle-Root (P2MR)", Draft v0.12.1 (last commit 2026-08-03). It defines an output type without any PQ signature scheme. Its changelog records XMSS → Dilithium (0.3.0, 2024-10-21), SQIsign removed (0.6.0), three algorithms reduced to two (0.8.0), P2QRH → P2TSH (0.10.0) and P2TSH → P2MR (0.11.0, 2026-02-10) [bip360]. No BIP number is assigned to SHRINCS [shrincs-bip].

### 3.11 Ethereum: leanSPHINCS on 2026-12-02

**Specification at leanVM `3af32c76`** (`doc/lean_sphincs/main.tex`, last changed in `2729b13`, 2026-11-29) [leanS]:

- "LeanSPHINCS is inspired by SLH-DSA: it runs on Keccak-256, with WOTS+C one-time signatures and a three-layer hypertree. It follows FIPS 205 except where Section 2 says otherwise."
- Hash: Keccak-256 (Ethereum padding byte 0x01), truncated to n = 16 bytes.
- Parameters: h = 26, d = 3 with layer heights 8/8/10, FORS k = 24, a = 10, m = 34; WOTS+C with w = 2 bits, v = 64 chains, target sum T = 128, C_max = 2^32.
- Keys: public key 32 B (PK.seed, PK.root); secret SK.seed 32 B.
- Signature 16 + 4,224 + 3,084 + 416 = **7,740 B**:
  - R: 16 B;
  - FORS: 24 × 11 × 16 = 4,224 B;
  - WOTS+C: 3 × (64 × 16 + 4) = 3,084 B;
  - paths: 26 × 16 = 416 B.
- Verification 2 + 264 + 4 + 3 + 216 + 26 = **515 Keccak-f permutations**, constant.
- Key generation 271,361 permutations; signing about 5.25 × 10^5 permutations expected. The encoding success probability is p ≥ 2^−13.85, about 14,670 tries per layer.
- Lifetime **2^30**: "Signing is stateless and deterministic. A key signs at most 2^30 messages." Signing mode is deterministic only (opt_rand = PK.seed); H_msg is MGF1 over Keccak.
- Security target (q + c)/2^127 for q_s = 2^30, with the Lean theorem at q_s = 1,182,000,000. About 64 quantum bits are targeted, not proved.

Comparing my FIPS 205-style formula with the leanSPHINCS layout: standard WOTS+ with lg_w = 2 would give len = 68 and 7,920 B. WOTS+C drops the four checksum chains for a 4-byte counter per layer, which is what gives 7,740 B (own calc.).

**History of leanSPHINCS in leanVM** [leanS-hist]:

| Commit | Date | Size | Verification | Lifetime | Structure |
|---|---|---|---|---|---|
| `990b935` | 2026-10-29 | 4,276 B | 267 permutations | "up to 1.3B signatures" | "shape of SLH-DSA-128-24, a single Merkle tree of one-time keys, each signing one few-time key"; few-time layer "not FORS but a two-level forest of small WOTS keys, an idea inspired by sig.golf"; key pruning after conduition |
| `1753fde3` (#655) | 2026-11-04 | 7,740 B | 492 | 2^30, "proved up to 1.18B" | FORS + three-layer hypertree |
| `5e3ade21` (#662, "closer to FIPS205") | 2026-11-08 | 7,740 B | 515 | 2^30 | the current structure |

At HEAD, every binding and test uses 7,740 B; the 4,276-byte code is gone [leanS-hist].

**leanVM README benchmark** (M4 Max MacBook Pro, CPU only; commit `f9182f4f`, 2026-11-23) [leanS-hist]:

| | Proving time | Rate | Proof size | Verification |
|---|---|---|---|---|
| 500 leanSPHINCS, current | 0.722 s | 692.09 signatures/s | 285.6 KiB | 6.046 ms |
| 500 leanSPHINCS, before 2026-11-23 | 0.986 s | 507.34 signatures/s | 294.1 KiB | 5.341 ms |
| 1,400 leanXMSS, current | 0.702 s | 1,994 signatures/s | 203.6 KiB | 5.416 ms |
| 1,400 leanXMSS, before 2026-11-23 | 0.885 s | – | 209.4 KiB | 4.522 ms |

The verification times of the last three rows were added on 2026-12-02 from the README history in the clone (`git log -p origin/main -- README.md`). The commit `f9182f4f` is dated 2026-11-23 22:27 -0500, which is 2026-11-24 in UTC. Two later README commits (`db770635`, `2f228686`) do not touch these figures.

**FIPS 205 and SP 800-230.** The FIPS 205 text of 2024-08-13 already points forward to SP 800-230: its footnote 20 says "SP 800-230 [24] specifies additional parameter sets that are approved for use", and reference [24] is marked "Forthcoming". This is the 2024 text, not a later revision. On 2026-12-02 SP 800-230 is still an initial public draft, so the footnote describes an intention.

**Cisco's proposed sets** (public comment on SP 800-230) have d = 1 in all three; "w = 2/3" in the comment means lg_w (with w = 2 the size would be 4,752 B, not 3,664); n is inferred from the security level.

**EIPs PR #12616** "Update EIP-8141: add lean sphincs" (opened 2026-11-04, **OPEN** on 2026-12-02; the body says "Just sketching out …") [leanS-hist]:

- Adds `LEANSPHINCS` = `0x3` with a 7,740-byte signature and 12,600 gas.
- Gas: "Verification takes a constant 492 Keccak-f[1600] permutations … 25.5 gas … rounds the resulting 12,546 gas up to 12,600." The 492 matches spec `1753fde3`, not the current 515.
- Normative reference: "the Cryptography/Sphincs module of the ethereum/EthLib repository at commit 03b7e4dd…", not leanVM.
- Public key = "16-byte root … followed by its 16-byte public parameter".
- "A leanSPHINCS key is specified for at most 2^30 signatures … The protocol does not count signatures: a high-volume signer … must count its own and move to a new key before reaching the limit."

**EIPs PR #12644** "raise MAX_VERIFY_GAS to 300_000" (opened 2026-11-10, **OPEN**) [leanS-hist]. Measured EVM verifiers: 101k and 112k gas for two compact SPHINCS- sets; 145k–155k for SLH-DSA-SHA2-128-24 (20 signatures); 209k–223k for "a vanilla SPHINCS+ set with 2^20 signatures". The "standard SLH-DSA-128s set is not covered: we have not measured it, and it is expected to be above 300k."

**Calls.** The last PQTS breakout was #19 on 2026-11-25 (issue #2312, closed 2026-11-26). There was no call between 2026-11-27 and 2026-12-02, so there is no new call evidence on the lifetime question.

**sig.golf.** `leanEthereum/sig.golf-dev` HEAD is `7baf855` (2026-09-22), unchanged. The rules: 32-byte public keys; "124 bits at up to 2^20 requests and 100 bits at up to 2^32"; scoring by "signature bytes times worst-case verification work"; "Submissions are not open"; the service "is not deployed yet".

### 3.12 Other deployments (one line each, only what was verified)

- OpenSSL 3.5.0 (2025-04-08): "Support for PQC algorithms (ML-KEM, ML-DSA and SLH-DSA)". OpenSSL 3.6.0 (2025-10-01): "Added LMS signature verification support as per [SP 800-208]", in both the FIPS and default providers [openssl].
- QRL (since December 2016): "QRL's stateful XMSS and `XmssFast` implementations using WOTS+". "The XMSS parameters selected for QRL predate NIST's standardization in SP 800-208 … The formats and parameter choices implemented here are QRL-specific" [qrl-pors].
- OpenSSH, TLS, and HSM support for LMS/XMSS: not verified today (Section 9).

### 3.13 Size against signature limit (published parameter sets only)

| Limit | Stateless scheme (published) | Signature (B) | Source | Stateful contrast |
|---|---|---|---|---|
| 2^64 | SLH-DSA-128s / 128f | 7,856 / 17,088 | [fips205] | – |
| 2^64 | SPHINCS+C (128-bit) | 6,304 | [eprint] 2022/778 | – |
| 2^60 | – | – | – | XMSSMT-SHA2_60/3_256: 8,392 [rfc8391] |
| 2^50 (analysis point) | SPHINCS-256 (h = 60) | 41,000 | [sphincs15] | – |
| 2^40 | SHRINCS stateless / Blockstream Candidate 1 | 5,776 (+1 indicator = 5,777) | [shrincs-bip], [bs-report] | – |
| 2^40 | Blockstream Candidate 2 | 5,712 | [bs-report] | – |
| 2^40 | Kudinov–Nick, optimised | 4,036 | [kn-post] | – |
| 2^30 | leanSPHINCS (Keccak, WOTS+C) | 7,740 | [leanS] | – |
| ≈2^30.3 ("up to 1.3B") | leanSPHINCS at `990b935` (WOTS forest) | 4,276 | [leanS-hist] | – |
| 2^30 | Kudinov–Nick, optimised | 3,440 | [kn-post] | – |
| 2^24 | SP 800-230 ipd 128-24 | 3,856 | [sp230] | – |
| 2^24 (proposal) | Cisco/Fluhrer L1 alternative | 3,664 | [sp230c] | – |
| 2^20 | Kudinov–Nick, optimised | 3,128 | [kn-post] | XMSS-SHA2_20_256: 2,820; HSS(L = 1) LMS h20 W8: 1,776 |
| 2^10 | PORS+FP tool example (not a standard) | 3,492 | [qrl-pors] | XMSS-SHA2_10_256: 2,500; SHRINCS stateful first signature: 548 [shrincs-bip] |

Lowering the limit from 2^64 to 2^24 roughly halves the size (7,856 → 3,856). Below about 2^30, further savings come mostly from new few-time schemes (WOTS+C, PORS+FP), not from the limit itself.

## 4. Decision records

### 4.1 FORS replaces HORST

- **Decision:** SPHINCS+ uses FORS (k trees of 2^a leaves, one leaf revealed per tree) instead of SPHINCS-256's HORST (one tree of t leaves, k revealed).
- **Options considered:** HORS; HORST (SPHINCS 2015); PORS (index selection without repetition, Gravity-SPHINCS); Octopus (shared authentication paths, Gravity-SPHINCS); FORS.
- **Why:** In HORST, repeated indices weaken a signature: a "weak message" whose k indices collide needs only one secret revealed, which lowers security. FORS gives each index its own tree, so every signature reveals exactly k leaves. Octopus was rejected because FORS matches Octopus's worst case with simpler code [spx31 §8]. FORS was introduced together with tweakable hashes in the CCS 2019 paper [eprint 2019/1086].
- **Consequences:** Single-instance security is now an exact function of (k, a, γ) (Section 3.2), and the whole family of later work (FORS+C, PORS+FP, BPORS+FP) is tuning of this layer. Abri–Katz (2025/2069) return to PORS and show that forced pruning beats SPHINCS+C "in all respects"; this partly reopens the PORS-against-FORS question [eprint].
- **Status:** standardised (FIPS 205); successors proposed.

### 4.2 A random, verifiable index rather than a counter

- **Decision:** The FORS key is chosen by (md || idx) = H_msg(R, PK, M), with R = PRF_msg(SK.prf, OptRand, M). The index is not transmitted.
- **Options considered:**
  - a counter (stateful: XMSS, LMS);
  - a pseudorandom index sent in the signature (SPHINCS 2015, where it is part of the signature);
  - a truly random R.
- **Why:** The index costs no bytes. Because the index depends on the message digest, an attacker cannot aim many messages at one chosen FORS instance, which "allows to tighten HORST security" [spx31 changes list]. The PRF keeps signing safe against bad randomness, since a truly random R would make signing vulnerable to it [spx31 §8].
- **Consequences:**
  - No state, so restoring a backup is safe.
  - Security depends on how often instances collide, and therefore on the total number of signatures; this is the reason for the signature limit.
  - Deterministic signing became possible, which leanSPHINCS uses exclusively, while FIPS 205 makes hedged signing the default.
  - Fault attacks become easier: with deterministic signing, an attacker can make the signer recompute the same tree with a fault [eprint 2018/102, 2018/674; spx31 §9.4].
- **Status:** standardised.

### 4.3 A hypertree rather than one big tree

- **Decision:** d layers of height h' = h/d.
- **Options considered:**
  - Goldreich's binary tree of OTS keys: over 1 MB [sphincs15];
  - one tree of random leaves: "a height of about twice the security level would be necessary" [spx31 §8];
  - merging the top z layers (discarded) [spx31 §8];
  - d = 1 with caching (SP 800-230).
- **Why:** Signing time grows with d·2^h', and size grows with d·len·n. SPHINCS used a few-time layer to cut the needed height by a factor of about 4 [spx31 §8]. The "s" and "f" sets are two points on this curve: 128s (d = 7, h' = 9) gives 7,856 B and about 2.3M hashes to sign; 128f (d = 22, h' = 3) gives 17,088 B and about 111k (Section 3.6).
- **Consequences:** At 2^24, NIST chose d = 1 with h' = 22, which makes signing cost over a billion hashes unless the tree is cached. NSA objected to the caching [sp230], [sp230c].
- **Status:** standardised; d = 1 is in draft.

### 4.4 The 2^64 signature limit

- **Decision:** FIPS 205 sets keep their security target up to 2^64 signatures per key.
- **Options considered:** lower limits for limited use (2^24 in SP 800-230; 2^16 asked for by MTG; 2^10 discussed by PQShield [sp230c]; 2^40 for Bitcoin; 2^24 or 2^30 for Ethereum).
- **Why:** 2^64 is effectively unlimited: "10^10 signatures per second … over 58 years" [fips205 footnote 22]. The degradation past the limit is gradual (Section 3.2). That NIST's 2016 call for proposals demanded 2^64 is commonly said but was **not verified** today.
- **Consequences:** About half of a 128s signature pays for headroom that most users never need. Kudinov–Nick, SP 800-230, SHRINCS and leanSPHINCS all lower the limit.
- **Status:** standardised; lower limits in draft (SP 800-230) or proposed.

### 4.5 Only "simple", only 12 of 36 sets

- **Decision:** FIPS 205 approves 12 sets: SHA2 and SHAKE × {128, 192, 256} × {s, f}, all "simple". Haraka and "robust" were dropped [fips205].
- **Options considered:** "robust" (bitmasked) tweakable hashes, the Haraka instantiation.
- **Why:** "Simple" is faster [spx31 §7]. NIST's own reason for dropping robust and Haraka was not found in the excerpts I read (**not verified**).
- **Consequences:** Security of "simple" rests on modelling the hash as a random oracle.
- **Status:** standardised.

### 4.6 SHA-512 at categories 3 and 5

- **Decision:** In the SHA2 sets at categories 3 and 5, H, Tl, H_msg and PRF_msg use SHA-512 [fips205].
- **Why:** Antonov's observation and the Perlner–Kelsey–Cooper forgery (about 40 bits lost at category 5) [eprint 2022/1061; fips205 refs 33–35].
- **Status:** standardised.

### 4.7 Why NIST standardised both stateful and stateless schemes

- **Decision:** SP 800-208 (stateful, October 2020) came first, and FIPS 205 (stateless, August 2024) came later.
- **Why (SP 800-208's words):** stateful schemes are "not suitable for general use" but fit cases where a signature scheme is needed "in the near future", "will have a long lifetime", and cannot be changed after deployment, with firmware updates for constrained devices as the example [sp208]. FIPS 205 is the general-purpose hash-based option and says its WOTS+/XMSS are not the SP 800-208 ones [fips205].
- **Consequences:** CNSA 2.0 takes only the stateful side, LMS and XMSS without the multi-tree variants, and approves no use of SLH-DSA in NSS [cnsa]. Library support shows the same split: OpenSSL ships SLH-DSA signing (3.5) but only LMS *verification* (3.6) [openssl].
- **Status:** both standardised.

### 4.8 Bitcoin: stateful fast path with a stateless fallback (SHRINCS)

- **Decision (proposed):** One public key commits to both a stateful unbalanced-XMSS key and a stateless SLH-DSA key. A device whose state is intact signs statefully (548 B and up). A restored device signs statelessly (5,777 B).
- **Options considered:** pure SLH-DSA; smaller SPHINCS variants (Kudinov–Nick); pure stateful schemes; lattice schemes (BIP-360 at earlier versions).
- **Why:** "SHRINCS provides the efficiency of stateful signatures during normal operation while maintaining the robustness of stateless signatures as a fallback". The authors expect "average q for regular Bitcoin wallets is between 1 and 2" [delving2158].
- **Consequences:** A joint security proof is required because both paths share one hash function. The draft analysis found the SPHINCS+ reduction-cost issue along the way [delving2158 #23].
- **Status:** draft specification (`shrincs-bip`), no BIP number. BIP-360 (P2MR) specifies no signature scheme.

### 4.9 Ethereum: stateful for validators, stateless for accounts (new evidence only)

- **Decision:** Unchanged since the earlier notes and Chapters 26 and 38: leanXMSS for validators and leanSPHINCS for accounts.
- **New evidence 2026-11-27 to 2026-12-02:** none from calls (no PQTS call). In code, only leanVM `2729b13` (documentation on context binding). The one substantive recent change predates the window: leanSPHINCS moved to a FIPS 205-like structure on 2026-11-04 and 2026-11-08, abandoning the 4,276-byte WOTS-forest design of `990b935` [leanS-hist].
- **Status:** leanSPHINCS is specified in leanVM. EIPs PR #12616 is open, and its gas figure (492 permutations) predates the current spec (515).

### 4.10 leanSPHINCS: from a WOTS forest to FIPS 205 shape

- **Decision:** Replace the few-time "two-level forest of small WOTS keys" (4,276 B, 267 permutations) with FORS and a three-layer hypertree (7,740 B, 515 permutations), "closer to FIPS205".
- **Options considered:** the earlier single-tree design shaped like SLH-DSA-128-24 with a WOTS-forest few-time layer; FIPS 205 structure with Keccak and WOTS+C.
- **Why:** Not stated in the commit titles beyond "new sphincs parameters" and "closer to FIPS205". The reasons were not found (**not verified**).
- **Consequences:** The signature grows by about 81% (4,276 → 7,740 B), and verification goes from 267 to 515 permutations (own calc.). Chapter 38's tables that use the 4,276-byte instance describe a design that is no longer in leanVM.
- **Status:** specified in leanVM `doc/lean_sphincs`, and "This is not the definitive parameter set" (README).

## 5. Numbers worth quoting

| Number | What | Source |
|---|---|---|
| 7,856 B | SLH-DSA-128s signature; 32 B public key, 64 B private key | [fips205] Table 2; [spx31] Table 8 |
| 17,088 / 16,224 / 35,664 / 29,792 / 49,856 B | 128f / 192s / 192f / 256s / 256f | [fips205] |
| 491 × 16 | 128s = 16·(1 + 14·13 + 63 + 7·35) | own calc. |
| 2^64; 58 years | signature limit; 2^64 at 10^10 per second | [fips205] fn. 22 |
| 0.21 s / 0.88 s | 128s signing at 3.1 GHz, SHA2 AVX2 / reference (644.7M / 2,721.6M cycles) | [spx31] Tables 4 and 6; own calc. |
| 861,478 cycles | 128s verification, SHA2 AVX2 | [spx31] Table 6 |
| 41,000 B | SPHINCS-256 signature (2015) | [sphincs15] |
| ~30 KB | Gravity-SPHINCS signature | [eprint] 2017/933 |
| 6,304 B | SPHINCS+C at 128-bit (−20%) | [eprint] 2022/778 |
| 3,856 B | SP 800-230 ipd SLH-DSA-*-128-24 at 2^24 | [sp230] |
| 1,460M / 302M / 311 | 128-24 signing hashes uncached / cached / verification | [sp230c] (Fluhrer) |
| 2^27.25 | 128-24 can be overused to here and still keep 112 bits | [sp230c]; my value at 2^27 is 113.4 |
| ~40 bits | security lost by category-5 SHA-256 SPHINCS+ | [eprint] 2022/1061 |
| 1 faulted signature | enough for a universal forgery (Grafting Trees) | [eprint] 2018/102 |
| 2,500 / 2,820 B | XMSS-SHA2_10_256 / _20_256 | [rfc8391] |
| 8,392 B | XMSSMT-SHA2_60/3_256 (2^60 signatures, stateful) | [rfc8391] |
| 1,776 B; 3 min | LMS h = 20 W8 HSS signature; key generation | [rfc8554] |
| 34 years | LMS 25/15 at 1,000 signatures per second | [rfc8554] |
| 2027-01-01 / 2030-12-31 / 2031-12-31 / 2035 | CNSA 2.0 milestones | [cnsa] |
| 4,036 / 3,440 / 3,128 B | Kudinov–Nick at 2^40 / 2^30 / 2^20 | [kn-post] |
| 5,777 B; 548–4,619 B | SHRINCS stateless; stateful | [shrincs-bip] |
| 1.93–7.71 s | SHRINCS stateless signing on SeedSigner-class boards | [delving2158] #24 |
| 121.4–122.7 bits | SHRINCS classical bound, draft | [delving2158] #23 |
| ~2^−52 | bound implied by charging the SPHINCS+ reduction's own hypertree work at h = 63 | [delving2158] #23 |
| 7,740 B; 515 permutations; 2^30 | leanSPHINCS at HEAD | [leanS] |
| 4,224 / 3,084 / 416 / 16 B | leanSPHINCS FORS / WOTS+C / paths / R | [leanS] |
| 271,361; ~5.25 × 10^5 | leanSPHINCS key-generation and signing permutations | [leanS] |
| 4,276 B; 267 permutations; 1.3B | leanSPHINCS at `990b935` (2026-10-29) | [leanS-hist] |
| 492 → 12,600 gas | PR #12616 pricing (spec `1753fde3`) | [leanS-hist] |
| 0.722 s / 692 per s | 500 leanSPHINCS aggregated, M4 Max, 2026-11-23 | [leanS-hist] |
| 145k–155k gas | SLH-DSA-SHA2-128-24 verifier in EVM | PR #12644 [leanS-hist] |
| −22% to −26% | BPORS+FP on the SP 800-230 sets | [eprint] 2026/1328 |
| −32.5% to −36.5% | BPORS-C+BFP on limited-use settings | [eprint] 2026/2374 |

## 6. Open questions and live debates (late 2026)

- **Will SP 800-230 be finalised, and with which changes?** Commenters ask for a cushion above 2^24 (NSA), no caching (NSA), 2^16 sets (MTG) or 2^10 sets (PQShield), and different shapes (Cisco: 3,664 B at L1). As of 2026-12-02 only the ipd exists [sp230], [sp230c].
- **Will forced pruning replace FORS in a standard?** PORS+FP is at CRYPTO 2026; its bucket-thinned successors are preprints from June and October 2026 [eprint].
- **Proof quality.** The tight proof was repaired in 2022 [eprint 2022/346]. The 2026 SHRINCS analysis argues that the repaired theorem does not charge the reduction's own work (about 2^−52 if charged) and proposes a fix, still unreviewed [delving2158].
- **Bitcoin:** whether to standardise several signature limits, and whether to admit stateful schemes (Kudinov–Nick's three questions [kn-post]); SHRINCS has no BIP number; BIP-360 is now only an output type.
- **Ethereum:**
  - the leanSPHINCS lifetime, 2^24 against 2^30 (no new call evidence since PQTS #19, 2026-11-25);
  - whether PR #12616's 12,600 gas is updated to the 515-permutation spec (by the PR's own rule, 515 × 25.5 = 13,132.5, which rounded up to the next 100 would be 13,200; own calc.);
  - whether the normative reference is leanVM or EthLib;
  - whether sig.golf opens.
- **Fault protection for stateless signing** remains "more challenging" than for stateful schemes [eprint 2018/674]. Hedged signing is the FIPS 205 default, but leanSPHINCS is deterministic only [leanS].

## 7. Terms

- **SPHINCS / SPHINCS+ / SLH-DSA**: the 2015 stateless scheme with HORST; its 2017–2022 successor with FORS and tweakable hashes; the NIST standard (FIPS 205) based on SPHINCS+ v3.1.
- **Stateless / stateful**: a stateless signer keeps nothing between signatures. A stateful signer must record which one-time keys it has used, and reusing one breaks security.
- **One-time signature (OTS)**: a key that may sign once (Lamport, WOTS, WOTS+, WOTS+C).
- **WOTS+**: Winternitz OTS with hash chains of length w; len1 message chains plus len2 checksum chains.
- **WOTS+C**: WOTS+ where the signer grinds a counter until the digit sum hits a target, removing the checksum chains.
- **Few-time signature (FTS)**: a key that may sign several messages with slowly degrading security (HORS, HORST, PORS, FORS).
- **HORS / HORST / PORS / FORS**: reveal k of t secrets / the same with one Merkle tree / with indices drawn without repetition / with k separate trees of 2^a leaves.
- **Forced pruning (FP)**: grinding the message randomness until the revealed set needs few authentication nodes, so the signature is shorter (PORS+FP).
- **Octopus**: an algorithm that sends the minimal set of authentication nodes for several leaves of one tree.
- **Hypertree**: d layers of XMSS trees, each signing the root of the tree below.
- **h, d, h', a, k, w, n, m**: total height, layers, layer height, FORS tree height, number of FORS trees, Winternitz base, hash output bytes, digest bytes.
- **Tweakable hash**: a hash with a public parameter and a tweak (ADRS) giving domain separation per call.
- **ADRS / ADRSc**: the 32-byte address in every SLH-DSA hash call (7 types); its 22-byte compressed form for SHA2.
- **Simple / robust**: tweakable hashes without / with bitmasks; only simple is in FIPS 205.
- **Hedged / deterministic signing**: R derived with fresh randomness / with PK.seed in place of the randomness.
- **Pure / pre-hash (HashSLH-DSA)**: signing M with a context string / signing a hash of M with the hash OID.
- **Signature limit (lifetime)**: the number of signatures per key up to which the stated security holds.
- **Multi-target attack**: attacking many hash instances at once; countered by keying every call with the public seed and the address.
- **ITSR (interleaved target subset resilience)**: the message-hash property that protects FORS.
- **XMSS / XMSS^MT**: RFC 8391 stateful Merkle scheme / its multi-tree form.
- **LMS / HSS / LM-OTS**: RFC 8554 Leighton–Micali tree / hierarchical multi-tree / its OTS.
- **SP 800-208**: NIST's approval of LMS/HSS and XMSS/XMSS^MT with state and hardware rules.
- **SP 800-230**: NIST's draft of additional SLH-DSA sets limited to 2^24 signatures.
- **CNSA 2.0**: NSA's algorithm suite for national security systems.
- **SHRINCS**: a Bitcoin proposal combining stateful unbalanced XMSS with a stateless SLH-DSA fallback under one key.
- **UXMSS / FXMSS**: the unbalanced XMSS of SHRINCS / the stateful tree named in the SHRINCS spec.
- **P2MR**: Pay-to-Merkle-Root, the current form of BIP-360.
- **leanSPHINCS**: Ethereum's Keccak-based, FIPS 205-like stateless scheme for accounts (7,740 B, 2^30).
- **sig.golf**: the planned leanEthereum competition for stateless signature schemes.

## 8. Sources

**Specifications and standards**

- NIST FIPS 205, Stateless Hash-Based Digital Signature Standard, 2024-08-13. https://doi.org/10.6028/NIST.FIPS.205 [fips205]. The algorithms, parameter sets and change list.
- SPHINCS+ submission v3.1, 2022-06-10. https://sphincs.org/data/sphincs+-r3.1-specification.pdf [spx31]. Rationale, call-count formulas, security formula, benchmarks.
- NIST SP 800-230 ipd, 2026-04-13. https://csrc.nist.gov/pubs/sp/800/230/ipd [sp230]. The 2^24 sets.
- SP 800-230 ipd public comments, posted 2026-07-01 [sp230c]. NSA, Cisco, AWS, Google, PQShield, MTG, Bank of America.
- NIST SP 800-208, October 2020. https://doi.org/10.6028/NIST.SP.800-208 [sp208]. Stateful approval, state and hardware rules.
- RFC 8391, XMSS, May 2018. https://www.rfc-editor.org/rfc/rfc8391 [rfc8391].
- RFC 8554, LMS/HSS, April 2019. https://www.rfc-editor.org/rfc/rfc8554 [rfc8554].
- NSA CNSA 2.0 FAQ v2.1, December 2024 (read via web.archive.org because media.defense.gov returned 403) [cnsa].
- BIP-360 (P2MR), bitcoin/bips master at e7263a4c [bip360].
- SHRINCS/shrincs-bip SHRINCS.md at ab78e53e [shrincs-bip].
- EIPs PR #12616 and #12644 (ethereum/EIPs), state on 2026-12-02 [leanS-hist].

**Repositories**

- leanEthereum/leanVM at 3af32c76: `doc/lean_sphincs/main.tex` [leanS]; the history of 990b935, 1753fde3 and 5e3ade21; README benchmarks [leanS-hist].
- BlockstreamResearch/SPHINCS-Parameters at b84af7a [bs-report]. The model and candidate selection for SHRINCS.
- leanEthereum/sig.golf-dev at 7baf855. Competition rules.
- openssl/openssl NEWS.md [openssl]; theQRL/qrllib README; MehdiAbri/PORS-FP README [qrl-pors].

**Forum posts and mailing lists**

- bitcoindev, "Hash-Based Signatures for Bitcoin's Post-Quantum Future", Kudinov and Nick, 2025-12-08, plus a reply by Nick on 2025-12-16 [kn-post].
- Delving Bitcoin 2158, "SHRINCS: 324-byte stateful post-quantum signatures with static backups", 24 posts, 2025-12-11 to 2026-11-25 [delving2158].

**Papers** (all abstracts are in [eprint])

- SPHINCS (2014/795, EUROCRYPT 2015), full PDF from sphincs.cr.yp.to [sphincs15]
- XMSS-T (2015/1256, PKC 2016)
- Gravity-SPHINCS (2017/933, CT-RSA 2018)
- Grafting Trees (2018/102, PQCrypto 2018)
- Practical fault injection (2018/674)
- SPHINCS+ framework (2019/1086, CCS 2019)
- SPHINCS-α (2022/059, CRYPTO 2023)
- Tight-proof recovery (2022/346)
- SPHINCS+C (2022/778)
- Category-5 attack (2022/1061, PQCrypto 2022)
- Kölbl–Philipoom (2022/1725)
- Smaller Sphincs+ (2024/018)
- PORS+FP (2025/2069, CRYPTO 2026)
- Kudinov–Nick (2025/2203)
- BPORS+FP (2026/1328)
- BPORS-C+BFP (2026/2374)

**Call notes**

- ethereum/pm issue #2312, PQTS Breakout #19, 2026-11-25. Agenda only; it confirms the date and that no later call was held.

## 9. Not verified

**Paper bodies and dates**

- The body of ePrint 2025/2203 (Kudinov–Nick): the PDF was blocked by Cloudflare. Its exact parameter tuples and signing costs for the 4,036 / 3,440 / 3,128 B sets come only from the authors' mailing-list summary.
- Genêt 2023 (TCHES) and Amiet et al. 2020: known only from FIPS 205's reference list. Their countermeasures are not described here.
- The date of the SPHINCS+ round-1 submission (2017) and of NIST's 2022 selection of SPHINCS+ were not opened today. Neither was the claim that NIST's call for proposals required 2^64 signatures.
- NIST's stated reason for dropping "robust" and Haraka from FIPS 205.
- Gravity-SPHINCS as a round-1 NIST candidate.
- That SPHINCS+C appeared at IEEE S&P (Oakland) 2023: the ePrint page says "Preprint", and only the Abri–Katz abstract calls it "Oakland 2023".

**Deployments and NSA material**

- The CNSA 2.0 algorithms sheet line "support and prefer by 2025, exclusively by 2030" for software and firmware signing: the CSA PDF could not be retrieved, so only the FAQ dates are given.
- OpenSSH, TLS (IETF drafts) and HSM vendor support for SLH-DSA, LMS or XMSS.

**Other sources not opened**

- conduition's hypertree-pruning blog (cited by the Blockstream report and leanSPHINCS `990b935`), the SHRIMPS thread (Delving 2355), the NIST 2025 presentation "sphincs-smaller-parameter-sets", chrisfenner/slh-dsa-rls, sphincs.art, and the kdmukai benchmark site.

**Source conflicts, recorded**

- SHRINCS: the Delving title says "324-byte" stateful signatures, while the current spec's minimum stateful signature is 548 B. The spec wins, and the design changed in between.
- leanSPHINCS gas: PR #12616 prices 492 permutations, while the leanVM spec at HEAD says 515. This is a version difference (1753fde3 → 5e3ade21), not a difference in accounting.
- 128-24 signing cost: the book (via PQTS #14) says 1.45 billion hashes, Fluhrer's NIST comment says 1,460M, and my Table 1 total (all call types, including PRF) is about 1.74 billion. These are different accounting conventions.
- SPHINCS+ v3.1 Table 3 bitsec (128s: 133; 128f: 128) and my evaluation of the same formula (133.7; 131.4 without the 2^(−8n) floor) agree for 128s and 192s. For 128f, the published 128 is consistent only if the floor term is included. I could not tell which convention the table uses.

## 10. Other explanations of the same ground (opened 2026-12-03)

A web search on 2026-12-03 looked for texts that explain hash-based signatures as Chapter 26 does. None covers the chapter as a whole. These were opened, and the chapter lists them under "Other explanations of the same ground". What was read on each page:

- Matthew Green, "Hash-based Signatures: An illustrated Primer", blog "A Few Thoughts on Cryptographic Engineering", published 2018-04-07 (page metadata). The text names Lamport (34 times), Merkle (21), Winternitz (10) and SPHINCS (2); it does not name XMSS, HORS or "stateless". https://blog.cryptographyengineering.com/2018/04/07/hash-based-signatures-an-illustrated-primer/
- David Wong, "Hash-Based Signatures", four parts on cryptologie.net: Part I "One-Time Signatures (OTS)", 2015-12-04, with sections Lamport, Winternitz OTS (WOTS), Variant of Winternitz OTS, Winternitz OTS+ (WOTS+), Other OTS; Part II "Few-Times Signatures", 2015-12-07, section HORS; Part III "Many-times Signatures", 2015-12-07, sections Dumb trees, Merkle trees; Part IV "XMSS and SPHINCS", 2015-12-08. https://cryptologie.net/posts/hash-based-signatures-part-i-one-time-signatures-ots/ and https://cryptologie.net/posts/hash-based-signatures-part-iv-xmss-and-sphincs/
- Bartosz Naskręcki, "Chapter 47: Hash-Based Signatures — From Lamport to SLH-DSA", in "Post-Quantum Cryptography — UAM Course Companion", copyright 2026; the footer says "co-generated with" an AI model. Sections 47.1 to 47.10 (Lamport, WOTS+, Merkle trees, XMSS and LMS, SPHINCS+ / SLH-DSA, the state-reuse catastrophe demonstrated, exercises); about 5,000 words. Its table gives SLH-DSA-SHA2-128f 17 088 B and SLH-DSA-SHA2-128s 7 856 B, as FIPS 205 does. Other numbers were not compared. https://bnaskrecki.faculty.wmi.amu.edu.pl/phys-crypto/book/w6_hash_based/ch47_hash_signatures.html
- LambdaClass, "Ethereum Signature Schemes Explained: ECDSA, BLS, XMSS, and Post-Quantum leanSig with Rust Code Examples", published 2026-02-09 (page metadata). Parts: I ECDSA (with the nonce reuse attack), II BLS (aggregation, rogue key attack), III XMSS (WOTS+, hash chains, the key reuse attack, the checksum), IV Lean Ethereum (leanSig, leanMultisig). Its figures: leanSig "supports a key lifetime of 8 years", signature size "~3kB" in a table of targets and "~2.5 KB" in a diagram, aggregate proof "~100 KB (constant size!)". https://blog.lambdaclass.com/ethereum-signature-schemes-explained-ecdsa-bls-xmss-and-post-quantum-leansig-with-rust-code-examples/
- Maja Lie, Ben Marsh, "Domain Specific Post Quantum Signatures for Blockchains", arXiv 2609.24689, 2026-09-21; about 21,000 words. Evaluates ML-DSA, SLH-DSA, Falcon/FN-DSA, HAWK, MAYO, SNOVA, UOV/QR-UOV, FAEST, SQIsign, LaBRADOR Falcon, Squirrel, Chipmunk and DKKW/LeanSig; case studies Bitcoin (7.1), Ethereum (7.2), Sei Giga (7.3). Section 5.13: "Per validator vote signatures are in the 2 to 5 KB range. Aggregate quorum certificates are parameter dependent and are better described as tens of kilobytes than as 2 to 5 KB objects." The second figure is far below the leanVM proofs that Chapter 27 reports (about 200 to 300 KiB); the first agrees with Chapter 26. https://arxiv.org/abs/2609.24689 (full text read at https://arxiv.org/html/2609.24689v1)
- "From Aggregate Signatures to Aggregate Proofs: A Survey of Ethereum's Post-Quantum Consensus", "Survey report · 2026-08-26 · corpus cutoff 2026-08-26", 7,815 words; already a source of Chapter 27. The words subnet, PQ-Gasper, PQ-DC, Waggle, SEACAST and ethp2p do not occur in it. https://hackmd.io/@goatresearch/H1G2tOCwGx

Found by the search but not opened (the pages need JavaScript), so not cited: CertiK, "Post-Quantum Signatures", Parts 2 and 3.

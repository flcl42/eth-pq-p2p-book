# The hash functions in full: SHA-2, Keccak, SHA-3 and their use in Ethereum

## 1. Scope

This note covers the following:

- SHA-2 (SHA-224, SHA-256, SHA-384, SHA-512, SHA-512/t) as defined in FIPS 180-4: padding, functions, constants,
  initial values, the Merkle-Damgård chain and the Davies-Meyer compression function.
- Length extension, HMAC (RFC 2104) and HKDF (RFC 5869).
- Keccak, SHA-3 and SHAKE (FIPS 202), the SP 800-185 functions and RFC 9861 (TurboSHAKE, KangarooTwelve).
- The history: MD4 and MD5, SHA-0 and SHA-1, FIPS 180-2, the SHA-3 competition (2007-2012), the 2013 capacity
  dispute, FIPS 202 (2015).
- Security: generic bounds, generic attacks on Merkle-Damgård, reduced-round attacks to December 2026.
- Cost: call counts, eBASH cycles per byte, hardware instructions, gas.
- Ethereum: where each function is used, and the history of the consensus layer's hash (2018-2019, 2026).

The note is written for book Chapter 45 (`book/45-hash-functions-in-full.md`). Research dates: 2026-12-08 to
2026-12-10. The copies are in `sources/raw/hash-functions/`, file names in brackets, for example [fips202]. Every
excerpt file starts with `Source:`, `URL:` and `Fetched:` lines. The experiment in `experiments/hash-functions/`
produced all worked examples; its output is in `experiments/hash-functions/results/`.

Raw files (all under `sources/raw/hash-functions/`; the tag is the file name without `_excerpts.txt`):

| Tag | Content |
|---|---|
| [fips180-4] | FIPS 180-4, August 2015 |
| [nist-fips180-2] | FIPS 180-2 CSRC page: published 1 August 2002, Change Notice 1 of 25 February 2004, withdrawn 31 October 2008 |
| [fips202] | FIPS 202, August 2015, incl. Table 4 (strengths) and Appendix B.2 |
| [nist-draft-fips202-2014] | draft FIPS 202, May 2014 |
| [sp800-185] | SP 800-185, December 2016 |
| [rfc2104], [rfc5869], [rfc6234], [rfc9861], [rfc6150], [rfc6151], [rfc6194] | RFCs |
| [nistir7896] | NIST IR 7896, November 2012 |
| [nist-sha3-selection-2012], [nist-sha3-project-and-standardization] | NIST announcement and project pages |
| [nist-kelsey-2013] | Kelsey CHES 2013 slides and e-mail of 1 November 2013 |
| [nist-retires-sha1-2022] | NIST news, 15 December 2022 |
| [keccak-reference-3.0], [keccak-team_submission-v3-change-history], [keccak-team_note-on-parameters-2010], [csf-0.1], [sponge-indifferentiability-2008] | Keccak team documents |
| [keccak-team_specs-summary], [keccak-team_2013-capacity], [keccak-team_third-party], [keccak-team_crunchy-contest], [keccak-team_sw-performance] | Keccak team web pages |
| [eprint-YYYY-NNN] | ePrint abstracts: 2004/304, 2011/286, 2017/190, 2019/147, 2020/014, 2022/184, 2024/349, 2024/1136, 2025/439, 2026/232, 2026/353, 2026/1080, 2026/1120, 2026/2090, 2026/2107, 2026/2671, 2026/2867, 2026/2913, 2026/3041 |
| [joux-2004], [wang-yin-yu-2005], [hac-chap9] | Springer abstract pages; HAC chapter 9 |
| [ethereum-yellowpaper] | Yellow Paper, Shanghai version efc5f9a |
| [intel-sha-extensions-whitepaper-2013], [arm-acle-feature-macros], [arm-neon-intrinsics-sha] | instruction sets |
| [ebash-cycles-per-byte] | eBASH, page version 2026-12-03 |
| [consensus-specs_hash-history] | consensus-specs issues 151, 218, 612 and PRs 11, 227, 779, 5555 (GitHub API), with PR 11's diff and merge status |
| [solidity-050-breaking-changes], [noise-framework] | Solidity docs; Noise revision 34 |

Ethereum specifications were read in the snapshots of `sources/_clones/` (go-ethereum `6fe8b63` of 2026-11-27,
consensus-specs `02c6914` of 2026-12-05, devp2p, libp2p-specs, EIPs); file paths are given in Section 3.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 1992 | MD5 published | [rfc6151] |
| 1993 | SHA-0; withdrawn 1996 | [rfc6194] |
| 1995 | SHA-1 (FIPS 180-1); RFC 6194 says "first published in 1996", other sources 1995 | [rfc6194], NIST news [nist-retires-sha1-2022] |
| February 1997 | RFC 2104, HMAC | [rfc2104] |
| 1 August 2002 | FIPS 180-2: SHA-256, SHA-384, SHA-512 | [nist-fips180-2] |
| 25 February 2004 | FIPS 180-2 Change Notice 1 | [nist-fips180-2] |
| 2004 | Joux multicollisions (CRYPTO 2004); Kelsey-Schneier second preimages (ePrint 2004/304) | [joux-2004], [eprint-2004-304] |
| 2005 | Wang, Yin, Yu: SHA-1 collisions below 2^69 | [wang-yin-yu-2005] |
| 2 November 2007 | SHA-3 competition opens | [nist-sha3-project-and-standardization] |
| 2008 | Sponge indifferentiability (EUROCRYPT 2008) | [sponge-indifferentiability-2008] |
| 31 October 2008 | 64 submissions; FIPS 180-2 withdrawn, superseded by FIPS 180-3 | [nist-sha3-project-and-standardization], [nist-fips180-2] |
| September 2009 | Keccak-f[1600] rounds raised from 18 to 24 | [keccak-team_note-on-parameters-2010] |
| 9 December 2010 | five finalists | [nist-sha3-project-and-standardization] |
| January 2011 | Keccak submission version 3; reference 3.0 | [keccak-team_submission-v3-change-history], [keccak-reference-3.0] |
| 2 October 2012 | Keccak selected | [nist-sha3-selection-2012] |
| November 2012 | NIST IR 7896 | [nistir7896] |
| February to August 2013 | NIST capacity proposal (CT-RSA, Eurocrypt, CHES) | [keccak-team_2013-capacity], [nist-kelsey-2013] |
| 30 September, 4 October 2013 | Keccak team posts: c = 512 proposal; "Yes, this is Keccak!" | [keccak-team_2013-capacity] |
| 1 November 2013 | Kelsey e-mail: back to c = 2n, Sakura padding | [nist-kelsey-2013] |
| 28 May 2014 | draft FIPS 202 | [nist-draft-fips202-2014] |
| 30 July 2015 | Ethereum launch | book Appendix B |
| 5 August 2015 | FIPS 202 | [fips202] |
| December 2016 | SP 800-185 | [sp800-185] |
| February 2017 | SHAttered, first SHA-1 collision | [eprint-2017-190] |
| 27 September 2018 | consensus-specs PR 11: `hash(x) := BLAKE2b-512(x)[0:32]` | [consensus-specs_hash-history] |
| 4 December 2018 | PR 227: Keccak-256 | [consensus-specs_hash-history] |
| 12 February 2019 | issue 612: switch to SHA-256 | [consensus-specs_hash-history] |
| 26 March 2019 | PR 779 merged: SHA-256 | [consensus-specs_hash-history] |
| January 2020 | SHA-1 is a Shambles (chosen prefix) | [eprint-2020-014] |
| 1 December 2020 | beacon chain genesis | book Appendix B |
| 15 December 2022 | NIST retires SHA-1 by 31 December 2030 | [nist-retires-sha1-2022] |
| October 2025 | RFC 9861 | [rfc9861] |
| 2026 | SHA-2: 35-step practical, 37- and 38-step theoretical collisions; 46/47-step preimages | ePrints 2026/1080, 232, 1120, 353 |
| 24 August 2026 | PR 5555: `hash` renamed `sha256` (BLAKE3 in EIP-8321) | [consensus-specs_hash-history] |
| 30 November 2026 | EIP-8526 (SSZ Keccak Merkleization) Draft | EIPs clone |

## 3. How it works (pointers; the chapter has the full treatment)

- SHA-2: [fips180-4] Sections 4.1.2-4.1.3 (functions), 4.2.2-4.2.3 (K), 5.1 (padding), 5.3 (initial values, 5.3.6
  for SHA-512/t), 6.2-6.7 (computation). The experiment derives K and H(0) from cube and square roots with exact
  integer roots (`constants.py`) and asserts equality with the tables.
- Keccak: [fips202] Section 3 (state, the five steps, Algorithms 1-7), 4 (sponge), 5.1 (pad10*1), 6 (instances),
  Appendix B.2 (byte-level padding: 0x86, 0x0680, 0x06...80; 0x9F, 0x1F80). The rho rule and the purpose of each step:
  [keccak-reference-3.0] Sections 2.3 and 4.4.1.
- Suffixes and their purposes: [fips202] Section 6.1 ("supports domain separation"); [keccak-team_2013-capacity]
  ("domain separation ... even if they share the same capacity", "tree hashing in the future").
- Ethereum uses (verified in the clones): go-ethereum `crypto/crypto.go` (`PubkeyToAddress`, `CreateAddress`),
  `core/types/block.go`, `core/types/transaction.go`, `core/vm/opcodes.go` (`KECCAK256 OpCode = 0x20`),
  `params/protocol_params.go` (Keccak256Gas 30, Keccak256WordGas 6, Sha256BaseGas 60, Sha256PerWordGas 12,
  Ripemd160 600/120), `accounts/abi/method.go` and `event.go`, `trie/secure_trie.go`, `p2p/rlpx/rlpx.go`;
  consensus-specs `specs/phase0/beacon-chain.md` (`sha256`, BLS ciphersuite), `specs/phase0/validator.md`
  (withdrawal credentials), `specs/deneb/beacon-chain.md` (versioned hash), `specs/altair/p2p-interface.md`
  (message-id); devp2p `rlpx.md`, `discv4.md`, `enr.md`, `discv5/discv5-theory.md`; libp2p-specs `noise/README.md`,
  `peer-ids/peer-ids.md` (identity multihash up to 42 bytes); EIPs 152, 1014, 1052, 1803, 7904, 8321, 8526.

## 4. Decision records

1. **SHA-2 keeps Merkle-Damgård and Davies-Meyer (2002).** No design rationale found in [fips180-4], [rfc6234] or
   [nist-fips180-2]. Generic attacks on the chain were published after SHA-2 ([joux-2004], [eprint-2004-304]).
2. **Keccak for SHA-3 (2012).** [nistir7896]: "security, performance, and the desire for SHA-3 to complement the
   existing SHA-2 algorithms"; "relies on completely different architectural principles from those of SHA-2".
3. **24 rounds (September 2009).** [keccak-team_note-on-parameters-2010]: 16-round structural distinguisher;
   "about twice as many rounds as strictly required". [keccak-reference-3.0] 4.4.1: zero-sums of Aumasson and Meier,
   "from 12 + ℓ to 12 + 2ℓ".
4. **Domain suffix in SHA-3 (2013-2014).** [fips202] 6.1; [keccak-team_2013-capacity]; [nist-kelsey-2013] (Sakura).
5. **Capacity c = 2d (2013).** [keccak-team_2013-capacity] (c = 256/512 proposal, "waste of resources", c = 512
   compromise); [nist-kelsey-2013] (return to c = 2n; "drop-in replacements"; "many people have objected").
6. **Keccak-256 with the submitted padding for Ethereum (before July 2015).** [ethereum-yellowpaper] states the
   choice ("version 3 of the winning entry ... rather than the final SHA-3 specification"). **Reason not found.**
7. **SHA-256 for the consensus layer (March 2019).** [consensus-specs_hash-history]: issue 612 (interoperability,
   "~50% faster", costs: gas, length extension, "minor weakness"), PR 779 ("de facto blockchain standard", BLS
   standardisation, Boneh's comment), Drake's "SHA2 only needs to survive another 5-10 years".

## 5. Numbers worth quoting

- SHA-256("abc") = ba7816bf...f20015ad; SHA-512("abc") = ddaf35a1...a54ca49f; Keccak-256("") = c5d24601...5d85a470;
  SHA3-256("") = a7ffc6f8...80f8434a; Keccak-256("abc") = 4e03657a...a12d6c45; selector of
  `transfer(address,uint256)` = a9059cbb (experiment, `results/`).
- Calls: 64 B → 2 SHA-256 compressions, 1 Keccak permutation; 1,556 B → 25 and 12; 1 MiB → 16,385 and 7,711; leanXMSS
  verification 100 permutations, 201 compressions if SHA-256 were used (experiment, `results/call_counts.txt`).
- eBASH medians, cycles/byte (2026-12-03): Zen 5 SHA-256 2.03, SHA3-256 6.46; Cortex-A76 2.03, 7.58; Tiger Lake
  2.21, 5.50 [ebash-cycles-per-byte].
- Experiment, hashlib on one AMD machine, 8 December 2026: sha256 2,749 MB/s, sha3_256 817 MB/s.
- Gas: KECCAK256 30 + 6/word; SHA256 precompile 60 + 12/word; EIP-7904 proposes 12 + 3.
- Best attacks (December 2026): SHA-256 collisions 35 steps practical [eprint-2026-1080], 38 theoretical at 2^104.3
  [eprint-2026-1120]; preimages 47 [eprint-2026-353]; SHA-512 collisions 39 at 2^178; Keccak collisions 5 rounds
  practical [eprint-2019-147], 6 theoretical (2^123.5 SHAKE128 [eprint-2022-184], 2^232.29 SHAKE256
  [eprint-2024-1136]); preimages 5 rounds [eprint-2025-439]; zero-sum distinguisher on 24 rounds at "something like
  2^1575 queries" [keccak-reference-3.0].

## 6. Open questions and live debates (late 2026)

- Unreviewed preprints: an actual 38-step SHA-256 collision [eprint-2026-2913]; a 39-step SHA-256 collision below the
  birthday bound [eprint-2026-2867]; a practical 6-round collision for SHAKE128 truncated to 160 bits
  [eprint-2026-2107].
- EIP-8526 (Draft) would let SSZ types choose Keccak-256; it still says "the `hash` function", renamed `sha256` by
  PR 5555.

## 7. Terms

See the chapter's "Terms introduced": compression function, Merkle-Damgård construction, Davies-Meyer, length
extension, HMAC, HKDF, sponge, rate (sponge), capacity (sponge), lane, pad10*1, domain suffix, XOF, security
strength, security margin, semi-free-start collision.

## 8. Sources

Every URL cited by Chapter 45:

- https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf
- https://csrc.nist.gov/pubs/fips/180-2/upd1/final
- https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.202.pdf
- https://csrc.nist.gov/CSRC/media//Publications/fips/202/final/documents/fips_202_draft.pdf
- https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-185.pdf
- https://www.rfc-editor.org/rfc/rfc2104.txt
- https://www.rfc-editor.org/rfc/rfc5869.txt
- https://www.rfc-editor.org/rfc/rfc6234.txt
- https://www.rfc-editor.org/rfc/rfc9861.txt
- https://www.rfc-editor.org/rfc/rfc6150.txt
- https://www.rfc-editor.org/rfc/rfc6151.txt
- https://www.rfc-editor.org/rfc/rfc6194.txt
- https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7896.pdf
- https://csrc.nist.gov/CSRC/media/Projects/Hash-Functions/documents/sha-3_selection_announcement.pdf
- https://csrc.nist.gov/projects/hash-functions/sha-3-project
- https://csrc.nist.gov/CSRC/media/Projects/Hash-Functions/documents/kelsey-email-moving-forward-110113.pdf
- https://www.nist.gov/news-events/news/2022/12/nist-retires-sha-1-cryptographic-algorithm
- https://keccak.team/files/Keccak-reference-3.0.pdf
- https://keccak.team/files/Keccak-submission-3.pdf
- https://keccak.team/files/NoteOnKeccakParametersAndUsage.pdf
- https://keccak.team/files/CSF-0.1.pdf
- https://keccak.team/files/SpongeIndifferentiability.pdf
- https://keccak.team/keccak_specs_summary.html
- https://keccak.team/2013/
- https://keccak.team/third_party.html
- https://keccak.team/crunchy_contest.html
- https://keccak.team/sw_performance.html
- https://link.springer.com/chapter/10.1007/978-3-540-28628-8_19
- https://eprint.iacr.org/2004/304
- https://link.springer.com/chapter/10.1007/11535218_2
- https://eprint.iacr.org/2017/190
- https://eprint.iacr.org/2020/014
- https://eprint.iacr.org/2011/286
- https://eprint.iacr.org/2024/349
- https://eprint.iacr.org/2026/232
- https://eprint.iacr.org/2026/353
- https://eprint.iacr.org/2026/1080
- https://eprint.iacr.org/2026/1120
- https://eprint.iacr.org/2026/2867
- https://eprint.iacr.org/2026/2913
- https://eprint.iacr.org/2019/147
- https://eprint.iacr.org/2022/184
- https://eprint.iacr.org/2024/1136
- https://eprint.iacr.org/2025/439
- https://eprint.iacr.org/2026/2090
- https://eprint.iacr.org/2026/2107
- https://cacr.uwaterloo.ca/hac/about/chap9.pdf
- https://www.intel.com/content/dam/develop/external/us/en/documents/intel-sha-extensions-white-paper-402097.pdf
- https://arm-software.github.io/acle/main/acle.html
- https://arm-software.github.io/acle/neon_intrinsics/advsimd.html
- https://bench.cr.yp.to/results-hash.html
- https://ethereum.github.io/yellowpaper/paper.pdf
- https://github.com/ethereum/consensus-specs/issues/612
- https://github.com/ethereum/consensus-specs/pull/779
- https://github.com/ethereum/consensus-specs/pull/227
- https://github.com/ethereum/consensus-specs/issues/218
- https://github.com/ethereum/consensus-specs/issues/151
- https://github.com/ethereum/consensus-specs/pull/11
- https://github.com/ethereum/consensus-specs/pull/5555
- https://docs.soliditylang.org/en/latest/050-breaking-changes.html
- https://noiseprotocol.org/noise.html

Also read but not cited: ePrint 2026/2671 (Keccak "bridges") https://eprint.iacr.org/2026/2671 and 2026/3041
(internal differential collisions, journal version) https://eprint.iacr.org/2026/3041.

## 9. Not verified

- The reason Ethereum chose Keccak-256, and the submitted version rather than the draft FIPS 202: not found.
- The NSA's design rationale for SHA-2: not found.
- The step counts of the biclique preimage attacks (ePrint 2011/286): not taken from the abstract.
- The Keccak version 2 document of 2009: not retrieved.
- Test vectors for TurboSHAKE and KangarooTwelve: not retrieved, so the experiment does not implement them.
- Which processors implement the Intel SHA Extensions, and which instructions eBASH's implementations use: not in the
  sources; the chapter labels its inference.
- The quantum collision bound 2^(d/3): stated as the textbook figure; the paper was not read.
- Venues of the 2026 SHA-2 ePrints: the excerpts have no publication info, except that ePrint 2026/1120 mentions
  "At CRYPTO 2026, Li et al. proposed collision attacks up to 37-step SHA-2". The chapter cites ePrint numbers only.
- When FIPS 180-4 first replaced FIPS 180-3: not in the sources read.
- SHA-1's date: 1995 (FIPS 180-1, NIST) against RFC 6194's "first published in 1996"; the chapter uses 1995.
- Arm ACLE: prose says SHA-512/SHA-3 instructions "from Armv8.2-A"; the feature table says "Arm v8.4-A, optional
  Armv8.2-A, Armv8.3-A". The chapter gives both.

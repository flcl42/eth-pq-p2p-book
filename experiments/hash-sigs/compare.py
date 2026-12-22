"""Size comparison and the 'no aggregation' demo.

Prints three clearly separated tables:
  1. TOY parameter sets from this folder (sizes computed from the code, SHA-256 with n = 32 bytes).
  2. REFERENCE values of deployed / standardised schemes (one marked table below, with its source and whether the
     value was checked against the source document on 2026-11-18).
  3. REAL leanSig / leanXMSS / leanSPHINCS values, copied from sources/notes/pq-signatures-aggregation.md, from
     sources/notes/update-2026-12-leanxmss.md (the drafts of 5 and 7 December 2026, marked "replaced") and from
     sources/notes/update-2026-12-22-signatures.md (the two schemes at 160 bits, the current rows; the
     implementation that checks them is lean160.py). Only the two starred columns are computed here.
Then it signs and verifies 1,000 toy XMSS signatures and sets the byte count and time next to BLS aggregation and
SNARK (leanVM) aggregation figures, which are arithmetic / quoted, not run here (leanVM figures: LEANVM_README_NOV
for the two-layer leanXMSS of November 2026, LEANVM_README_DEC7 for the 7 December drafts, LEANVM_README for the
schemes at 160 bits).
"""
from __future__ import annotations

import argparse
import random
import time

import lamport
import target_sum
import wots
import xmss
from common import table, tee

# ---------------------------------------------------------------------------------------------------------------
# REFERENCE VALUES (bytes).  Checked = compared with the standard's own document on 2026-11-18 (fetched with curl);
# SLH-DSA-128s on 2026-12-02 against the text of FIPS 205 Table 2 in sources/raw/hash-signatures/ (see sphincs.py).
# ---------------------------------------------------------------------------------------------------------------
REFERENCE = [
    # name,                     sig B,   pk B,  source,                                          checked?
    ("ECDSA secp256k1",          "64-65", 33,   "SEC 2 curve; Ethereum r,s(,v) encoding",          "no (value from brief)"),
    ("BLS12-381 (min-pk)",       96,      48,   "IETF draft-irtf-cfrg-bls-signature, as in Eth CL", "no (value from brief)"),
    ("ML-DSA-44",                2420,    1312, "FIPS 204, Table 2",                                "yes (FIPS 204 PDF)"),
    ("Falcon-512 (FN-DSA)",      666,     897,  "Falcon specification, falcon-sign.info table",    "yes (falcon-sign.info)"),
    ("SLH-DSA-128s",             7856,    32,   "FIPS 205, Table 2",                                "yes (FIPS 205 text, 2026-12-02)"),
]

# ---------------------------------------------------------------------------------------------------------------
# REAL leanSig values, copied from sources/notes/pq-signatures-aggregation.md (sections 3.3-3.5, 3.8, 5).
# The last row is the one-tree leanXMSS of leanVM commit 2af6d8f4 (2026-12-05), from
# sources/notes/update-2026-12-leanxmss.md and the specification itself
# (sources/raw/update-2026-12/leanxmss/leanXMSS_spec_2026-12-07.tex).  The row before it is the two-layer draft of
# November 2026 that it replaced (sources/raw/pq-signatures-aggregation/leanXMSS_spec_draft_2026-11.tex).
# The base of the November row is "-" because its codewords also need six zero digits, so the uniform-digit
# formula of the "tries" column does not apply to it (the specification gives about 2^20 trials).
# ---------------------------------------------------------------------------------------------------------------
LEANSIG = [
    # name, lifetime, chains v, base, target T, pk B, sig B, note
    ("leanSig gen-1 (leanSpec PROD, KoalaBear/Poseidon1)", "2^32", 46, 8, 200, 52, 2536,
     "path 1,024 + rho 28 + 46 chains 1,472 + 12 SSZ"),
    ("leanSig as in registry post (older Dim64 Base8)", "2^32", 64, 8, 375, 52, 3112,
     "1,024 + 28 + 2,048 = 3,100; +12 SSZ offsets? (inferred); T from discord notes"),
    ("leanXMSS gen-2, Nov 2026 draft (Keccak-256, 2 x 16 layers) [replaced]", "2^32", 58, "-", 106, 32, 2404,
     "4 + 2 x 1,200 (16-byte hashes); replaced on 2026-12-05"),
    ("leanXMSS gen-2, 5 Dec 2026 (Keccak-256, one tree of h = 32) [replaced]", "2^32", 64, 4, 133, 32, 1556,
     "4 + rho 16 + 64 chains 1,024 + path 512; replaced on 2026-12-14"),
    ("leanXMSS gen-2, 22 Dec 2026 (160 bits, pruned key 2^b leaves) [current]", "2^32", 80, 4, 160, 40, 2264,
     "4 + R 20 + 80 chains 1,600 + path 640 (20-byte hashes); under audit"),
    ("leanSPHINCS, 7 Dec 2026 draft (16-byte hashes, FORS 24 x 2^10) [replaced]", "2^30", 64, 4, "-", 32, 7740,
     "16 + 24 x 11 x 16 + 3 layers (4 + 64 x 16) + 26 x 16; replaced on 2026-12-14"),
    ("leanSPHINCS, 22 Dec 2026 (160 bits, FORS 17 x 2^10, standard profile) [current]", "130,687", 40, 16, 375, 40,
     6772, "20 + 3,740 FORS + 3 layers (4 + 800) + 30 x 20 path nodes; under audit; automated profile: 33,981,680"),
]

# Shapes of the leanXMSS rows above: index into LEANSIG -> (chains v, target sum T, tree height h, layers, n, address).
# leanxmss_costs() recomputes the signature size and the verification cost from them; selftest.py compares the
# results with the values that the specifications state (2,404 B and 186; 1,556 B and 100; 2,264 B and 126).
# n is the hash value in bytes; "address" is the bytes of the address in the leaf hash (the drafts: P and the
# address filled 2 x 16 bytes; at 160 bits: P 20 bytes and the 22-byte address of FIPS 205).
LEANXMSS_SHAPES = {2: (58, 106, 16, 2, 16, 16), 3: (64, 133, 32, 1, 16, 16), 4: (80, 160, 32, 1, 20, 22)}
LEANXMSS_SPEC = "lean-xmss d0c79c5 formal/Scheme/Spec.lean (2026-12-22); drafts: leanVM 2af6d8f4 (2026-12-05)"
# leanSPHINCS rows: index into LEANSIG -> (chains v, positions w, target T, FORS trees k, FORS height a, layer heights)
LEANSPHINCS_SHAPES = {6: (40, 16, 375, 17, 10, (5, 5, 20))}


def leanxmss_costs(v: int, T: int, h: int, layers: int, n: int = 16, address: int = 16) -> tuple[int, int]:
    """Signature bytes and verification cost (Keccak-f permutations) of a leanXMSS-shaped scheme.

    Signature: a 4-byte leaf index, then per layer a randomiser, v chain values and h path nodes of n bytes.
    Verification per layer: 1 permutation for the digest, 3v - T chain steps (chains of 4 positions), the leaf
    hash over P, the address and the v chain ends (a k-byte input costs k // 136 + 1 permutations), and h nodes.
    """
    sig = 4 + layers * n * (1 + v + h)
    leaf = (n + address + v * n) // 136 + 1
    return sig, layers * (1 + (3 * v - T) + leaf + h)


def leansphincs_costs(v: int, w: int, T: int, k: int, a: int, heights: tuple[int, ...], n: int = 20,
                      address: int = 22) -> tuple[int, int]:
    """Signature bytes and verification cost (Keccak-f permutations) of leanSPHINCS at 160 bits.

    Signature: R, k FORS trees of (secret + a nodes), and per layer a 4-byte counter, v chain values and the path.
    Verification: 1 digest; FORS k (a + 1) hashes and one hash of the k roots; per layer 1 + (v (w - 1) - T) + the
    leaf hash (P, address and v ends) + its path nodes.  A k-byte input costs k // 136 + 1 permutations.
    """
    sig = n + k * (a + 1) * n + sum(4 + v * n + h * n for h in heights)
    fors = k * (a + 1) + (n + address + k * n) // 136 + 1
    layer = 1 + (v * (w - 1) - T) + (n + address + v * n) // 136 + 1
    return sig, 1 + fors + len(heights) * layer + sum(heights)


# leanVM README benchmarks (M4 Max MacBook Pro, CPU only, experimental prover), read in sources/_clones/lean/leanVM
# with `git show <commit>:README.md` and `git log -p -- README.md`.
# November 2026 (two-layer leanXMSS): figures last changed by commit f9182f4f "benchmarks" (2026-11-23 22:27 -0500).
#   Before f9182f4f: leanXMSS 209.4 KiB, 0.885 s, verify 4.522 ms; leanSPHINCS 294.1 KiB, 0.986 s, verify 5.341 ms.
# December 2026 (one-tree leanXMSS, specification commit 2af6d8f4): the README at b813e679 (2026-12-07, tag upd-new).
#   Its times come from commit 25c1c68b "benchmarks: 1,300 signatures on the one-tree leanXMSS" and its proof sizes
#   from efe5a080 "proofs as bytes, with pruned Merkle openings" (both 2026-12-05): leanXMSS 1,300 signatures,
#   204.4 KiB, 0.382 s, 3,399.74 signatures/s, verify 5.163 ms; leanSPHINCS 500 signatures, 282.9 KiB, 0.723 s,
#   verify 6.173 ms.
# December 22, 2026 (leanXMSS and leanSPHINCS at 160 bits): the README at 652b0d5b (tag upd-1222): leanXMSS 1,300
#   signatures, 252.2 KiB, 0.746 s, 1,742.96 signatures/s, verify 7.804 ms; leanSPHINCS 500 signatures, 362.0 KiB, 1.238 s,
#   403.884 signatures/s, verify 8.312 ms (the proof system also moved to a 192-bit field and 128-bit soundness).
LEANVM_README_NOV = "leanVM README f9182f4f (2026-11-23)"
LEANVM_README_DEC7 = "leanVM README b813e679 (2026-12-07)"
LEANVM_README = "leanVM README 652b0d5b (2026-12-22)"


def toy_rows() -> list[list]:
    r = lamport.size_report()
    rows = [[r["scheme"], "one-time", r["sig"], f"{r['pk']} (hash of {r['pk_full']})"]]
    for w in (2, 4, 8):
        p = wots.Params(w=w)
        rows.append([f"WOTS w={w} + checksum ({p.L} chains)", "one-time", p.sig_bytes, f"32 (hash of {p.L * 32})"])
    for w, v in ((2, 128), (4, 64), (8, 32)):
        p = target_sum.Params(w, v, v * ((1 << w) - 1) // 2)
        rows.append([f"target-sum w={w}, v={v}, T={p.T} (+16 B salt)", "one-time", p.sig_bytes, 32])
    for h in (10, 20, 32):
        rows.append([f"XMSS-like h={h}, WOTS w=4", f"2^{h}", 4 + wots.Params(4).sig_bytes + 32 * h, 32])
    rows.append(["XMSS-like h=32, target-sum w=4 v=64", "2^32", 4 + target_sum.Params(4, 64, 480).sig_bytes + 32 * 32, 32])
    return rows


def aggregation_demo(count: int, seed: int) -> list[list]:
    p = wots.Params(w=4)
    t0 = time.perf_counter()
    signer = xmss.XMSS(10, p, random.Random(seed).randbytes(32))
    t_keygen = time.perf_counter() - t0
    msgs = [f"attestation {k}".encode() for k in range(count)]
    sigs = [signer.sign(m) for m in msgs]
    t0 = time.perf_counter()
    ok = all(xmss.verify(signer.root, 10, p, m, s) for m, s in zip(msgs, sigs))
    t_verify = time.perf_counter() - t0
    assert ok
    toy_bytes = count * signer.sig_bytes()
    bitfield = (count + 7) // 8
    return [
        [f"{count} toy XMSS sigs (h=10, w=4, one signer)", f"{toy_bytes:,}", f"{t_verify:.2f} s measured "
         f"(Python; keygen {t_keygen:.1f} s)", "every signature sent and checked"],
        [f"{count} leanSig gen-1 sigs, unaggregated", f"{count * 2536:,}", "0.4-0.8 ms each in notes -> 0.4-0.8 s",
         "arithmetic: 1,000 x 2,536 B"],
        [f"{count} leanXMSS (22 Dec) sigs, unaggregated", f"{count * 2264:,}", "126 permutations each",
         "arithmetic: 1,000 x 2,264 B"],
        [f"{count} BLS sigs, aggregated", f"{96 + bitfield:,}", "~2 pairings + key additions (~1 ms, estimate)",
         "96 B aggregate + 1-bit-per-signer bitfield"],
        [f"{count} leanSig gen-1, SNARK aggregate", "229-231 KiB + bitfield", "proving 2.44-9.93 s; verify n/a in notes",
         "leanBench 2026-06 (notes s.5)"],
        ["1,400 leanXMSS gen-2 (Nov), leanVM aggregate", "203.6 KiB + bitfield", "proving 0.702 s; verify 5.4 ms",
         LEANVM_README_NOV],
        ["1,300 leanXMSS (7 Dec draft, replaced), leanVM", "204.4 KiB + bitfield", "proving 0.382 s; verify 5.2 ms",
         LEANVM_README_DEC7],
        ["500 leanSPHINCS (7 Dec draft, replaced), leanVM", "282.9 KiB + bitfield", "proving 0.723 s; verify 6.2 ms",
         LEANVM_README_DEC7],
        ["1,300 leanXMSS (22 Dec, 160 bits), leanVM", "252.2 KiB + bitfield", "proving 0.746 s; verify 7.8 ms",
         LEANVM_README],
        ["500 leanSPHINCS (22 Dec, 160 bits), leanVM", "362.0 KiB + bitfield", "proving 1.238 s; verify 8.3 ms",
         LEANVM_README],
    ]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--count", type=int, default=1000)
    a = ap.parse_args()
    with tee("compare"):
        table(["TOY scheme (SHA-256, n = 32 B, this folder)", "signatures per key", "sig B", "pk B"], toy_rows(),
              "1. Toy parameter sets (computed by this code; NOT secure parameter choices)")
        table(["reference scheme", "sig B", "pk B", "source", "checked against source"],
              [list(r) for r in REFERENCE], "2. Reference values (classical and NIST post-quantum)")
        rows = []
        for k, (name, life, v, base, T, pk, sig, note) in enumerate(LEANSIG):
            if isinstance(base, int) and isinstance(T, int):
                prob = target_sum.p_target(v, base.bit_length() - 1, T)
                tries = f"{1 / prob:,.0f}" if 1 / prob < 1e6 else f"{1 / prob:.1e} (so not uniform)"
            else:
                tries = "-"
            if k in LEANXMSS_SHAPES:
                verify = leanxmss_costs(*LEANXMSS_SHAPES[k])[1]
            elif k in LEANSPHINCS_SHAPES:
                verify = leansphincs_costs(*LEANSPHINCS_SHAPES[k])[1]
            else:
                verify = "515 (draft, quoted)" if k == 5 else "-"
            rows.append([name, life, v, base, T, pk, sig, tries, verify, note])
        table(["REAL scheme (from the notes in sources/notes/)", "lifetime", "v", "base", "T", "pk B",
               "sig B", "tries if digits uniform*", "verify Keccak-f**", "size breakdown"], rows,
              "3. Real leanSig, leanXMSS and leanSPHINCS parameter sets (copied from the notes; current rows: "
              f"{LEANXMSS_SPEC}; lean-sphincs c0a5af0; * and ** computed here)")
        table(["what is sent / checked", "bytes on the wire", "verification", "basis"],
              aggregation_demo(a.count, a.seed), f"4. Why hash-based signatures do not aggregate: {a.count} signers")


if __name__ == "__main__":
    main()

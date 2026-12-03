"""Size comparison and the 'no aggregation' demo.

Prints three clearly separated tables:
  1. TOY parameter sets from this folder (sizes computed from the code, SHA-256 with n = 32 bytes).
  2. REFERENCE values of deployed / standardised schemes (one marked table below, with its source and whether the
     value was checked against the source document on 2026-11-18).
  3. REAL leanSig / leanXMSS values, copied from sources/notes/pq-signatures-aggregation.md (not computed here).
Then it signs and verifies 1,000 toy XMSS signatures and sets the byte count and time next to BLS aggregation and
SNARK (leanVM) aggregation figures, which are arithmetic / quoted, not run here (leanVM figures: LEANVM_README).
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
# ---------------------------------------------------------------------------------------------------------------
LEANSIG = [
    # name, lifetime, chains v, base, target T, pk B, sig B, note
    ("leanSig gen-1 (leanSpec PROD, KoalaBear/Poseidon1)", "2^32", 46, 8, 200, 52, 2536,
     "path 1,024 + rho 28 + 46 chains 1,472 + 12 SSZ"),
    ("leanSig as in registry post (older Dim64 Base8)", "2^32", 64, 8, 375, 52, 3112,
     "1,024 + 28 + 2,048 = 3,100; +12 SSZ offsets? (inferred); T from discord notes"),
    ("leanXMSS gen-2 (Keccak-256, 2 x 16 layers)", "2^32", 58, "-", 106, 32, 2404,
     "4 + 2 x 1,200 (16-byte hashes); 'not the definitive parameter set'"),
]


# leanVM README benchmarks (M4 Max MacBook Pro, CPU only, experimental prover).  Read with `git log -p -- README.md`
# in sources/_clones/lean/leanVM at origin/main 3af32c76 (2026-12-02); the figures were last changed by commit
# f9182f4f "benchmarks" (2026-11-23 22:27 -0500); later README commits (db770635, 2f228686) do not touch them.
# Before f9182f4f: leanXMSS 209.4 KiB, 0.885 s, verify 4.522 ms; leanSPHINCS 294.1 KiB, 0.986 s, verify 5.341 ms.
LEANVM_README = "leanVM README f9182f4f (2026-11-23)"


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
        [f"{count} BLS sigs, aggregated", f"{96 + bitfield:,}", "~2 pairings + key additions (~1 ms, estimate)",
         "96 B aggregate + 1-bit-per-signer bitfield"],
        [f"{count} leanSig gen-1, SNARK aggregate", "229-231 KiB + bitfield", "proving 2.44-9.93 s; verify n/a in notes",
         "leanBench 2026-06 (notes s.5)"],
        ["1,400 leanXMSS gen-2, leanVM aggregate", "203.6 KiB + bitfield", "proving 0.702 s; verify 5.4 ms",
         LEANVM_README],
        ["500 leanSPHINCS, leanVM aggregate", "285.6 KiB + bitfield", "proving 0.722 s; verify 6.0 ms",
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
        for name, life, v, base, T, pk, sig, note in LEANSIG:
            if isinstance(base, int):
                prob = target_sum.p_target(v, base.bit_length() - 1, T)
                tries = f"{1 / prob:,.0f}" if 1 / prob < 1e6 else f"{1 / prob:.1e} (so not uniform)"
            else:
                tries = "-"
            rows.append([name, life, v, base, T, pk, sig, tries, note])
        table(["REAL scheme (from sources/notes/pq-signatures-aggregation.md)", "lifetime", "v", "base", "T", "pk B",
               "sig B", "tries if digits uniform*", "size breakdown"], rows,
              "3. Real leanSig parameter sets (copied from the notes; * last-but-one column computed here)")
        table(["what is sent / checked", "bytes on the wire", "verification", "basis"],
              aggregation_demo(a.count, a.seed), f"4. Why hash-based signatures do not aggregate: {a.count} signers")


if __name__ == "__main__":
    main()

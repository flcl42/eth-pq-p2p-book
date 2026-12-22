"""How many compression-function or permutation calls an input of a given size costs.

SHA-256: ceil((len + 9) / 64) compressions (one 0x80 byte and an 8-byte length must fit).
SHA-512: ceil((len + 17) / 128) compressions (one 0x80 byte and a 16-byte length).
Keccak sponge with rate r bytes: floor(len / r) + 1 permutations to absorb (at least one padding byte),
plus one permutation for every further r bytes of output.

Every count in the table is computed twice: by the formula, and by running the implementation in this
folder with a counter (the 1 MiB row only with --full, because pure Python is slow).

The last tables count the hash calls of a leanXMSS verification (126 permutations) and of a leanSPHINCS
verification (920), both at 160 bits as of 22 December 2026, per hash input; selftest.py checks them against
the counts of our implementation in ../hash-sigs/lean160.py.

Run `python call_counts.py [--full]`: results/call_counts.txt.
"""
from __future__ import annotations

import sys

from common import Report, utf8_stdout
import keccak
import sha2


def sha2_calls(alg: sha2.Sha2, n: int, run: bool) -> int:
    formula = alg.blocks_needed(n)
    if run:
        tr = sha2.Trace()
        alg.hash(b"\x00" * n, tr)
        assert len(tr.blocks) == formula
    return formula


def sponge_calls(rate: int, n: int, out_len: int, run: bool) -> int:
    formula = keccak.permutations_needed(n, rate, out_len)
    if run:
        _, calls = keccak.sponge(b"\x00" * n, rate, 0x01, out_len)
        assert calls == formula
    return formula


def main() -> None:
    utf8_stdout()
    full = "--full" in sys.argv
    out = Report("call_counts")
    out("Calls per input size (formula; checked by running the code with a counter)")
    out()
    inputs = [
        (0, "empty"),
        (32, "one hash"),
        (55, "SHA-256 max 1 b."),
        (56, "SHA-256 2 blocks"),
        (62, "lean* chain step"),
        (64, "two hashes"),
        (124, "leanXMSS digest"),
        (135, "Keccak max 1 b."),
        (136, "one Keccak rate"),
        (842, "leanSPHINCS leaf"),
        (1642, "leanXMSS leaf"),
        (2264, "leanXMSS sig."),
        (1048576, "1 MiB"),
    ]
    out("      bytes  SHA-256  SHA-512  Keccak-256  SHA3-512  SHAKE128  input")
    out("                               r=136       r=72      r=168")
    for n, label in inputs:
        run = full or n < 100000
        a = sha2_calls(sha2.SHA256, n, run)
        b = sha2_calls(sha2.SHA512, n, run)
        c = sponge_calls(136, n, 32, run)
        d = sponge_calls(72, n, 64, run)
        e = sponge_calls(168, n, 32, run)
        out(f"  {n:9,d} {a:8,d} {b:8,d} {c:11,d} {d:9,d} {e:9,d} {label}")
    out()
    out("Long output from SHAKE128 (rate 168 bytes), input of 32 bytes")
    out("  output bytes  permutations")
    for o in (32, 168, 169, 336, 1000):
        out(f"  {o:12,d}  {sponge_calls(168, 32, o, True):12,d}")
    out()
    out("SHAKE256 (rate 136 bytes) in leanXMSS and leanSPHINCS at 160 bits: secrets and keys")
    out("  what is read                          input B  output B  permutations")
    for label, n, o, want in (("key: P and prf (52 B)", 74, 52, 1),
                              ("one-time key, leanXMSS: 80 secrets", 74, 1600, 12),
                              ("one-time key, leanSPHINCS: 40 secrets", 74, 800, 6),
                              ("surrogates of the standard profile: 10", 74, 200, 2),
                              ("one FORS tree: 1,024 secrets", 74, 20480, 151),
                              ("signing hash of EIP-8141 (40 B)", 100, 40, 1)):
        c = sponge_calls(136, n, o, True)
        assert c == want, (label, c)
        out(f"  {label:<36} {n:7,d}  {o:8,d}  {c:12,d}")
    out("  (the input 74 B = P 20, or a 20 B label for keys, + address 22 + seed 32; the 100 B is an example:")
    out("   one permutation absorbs up to 135 bytes, and 40 bytes of output need no further one)")
    out()
    out("leanXMSS verification (Chapter 26.8.4, lean-xmss d0c79c5), counted per hash input")
    tot = {}
    for scheme, rows, want in (
            ("leanXMSS", [("message digest", 124, 1), ("chain steps", 62, 80), ("leaf", 1642, 1),
                          ("path nodes", 82, 32)], 126),
            ("leanSPHINCS", [("message digest", 120, 1), ("FORS leaves", 62, 17), ("FORS nodes", 82, 170),
                             ("FORS roots", 382, 1), ("WOTS+C digits", 66, 3), ("chain steps", 62, 675),
                             ("WOTS+C leaves", 842, 3), ("path nodes", 82, 30)], 920)):
        if scheme == "leanSPHINCS":
            out()
            out("leanSPHINCS verification (Chapter 26.11.2, lean-sphincs c0a5af0): 3 layers, 17 FORS trees")
        tot_k = tot_s = calls = 0
        out("  part             input B  calls  Keccak-256  SHA-256 (if used instead)")
        for name, n, times in rows:
            k = times * keccak.permutations_needed(n, 136, 32)
            s256 = times * sha2.SHA256.blocks_needed(n)
            tot_k += k
            tot_s += s256
            calls += times
            out(f"  {name:<15}  {n:7,d}  {times:5d}  {k:10d}  {s256:7d}")
        out(f"  total            {'':7}  {calls:5d}  {tot_k:10d}  {tot_s:7d}")
        assert tot_k == want
        tot[scheme] = (tot_k, calls)
    out(f"  (a chain step of leanXMSS is 3 x 80 - 160 = 80; of leanSPHINCS 3 x (40 x 15 - 375) = 675)")
    out()
    out("A binary Merkle tree over N leaves of 32 bytes: N - 1 node hashes of 64 B")
    out("         N   SHA-256 compressions   Keccak-256 permutations")
    for k in (1, 4, 10, 20):
        nodes = 2 ** k - 1
        out(f"  {2 ** k:8,d}   {nodes * sha2.SHA256.blocks_needed(64):20,d}   "
            f"{nodes * keccak.permutations_needed(64, 136, 32):23,d}")
    print(f"saved {out.save()}")


if __name__ == "__main__":
    main()

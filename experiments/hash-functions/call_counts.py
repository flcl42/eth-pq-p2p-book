"""How many compression-function or permutation calls an input of a given size costs.

SHA-256: ceil((len + 9) / 64) compressions (one 0x80 byte and an 8-byte length must fit).
SHA-512: ceil((len + 17) / 128) compressions (one 0x80 byte and a 16-byte length).
Keccak sponge with rate r bytes: floor(len / r) + 1 permutations to absorb (at least one padding byte),
plus one permutation for every further r bytes of output.

Every count in the table is computed twice: by the formula, and by running the implementation in this
folder with a counter (the 1 MiB row only with --full, because pure Python is slow).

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
        (64, "two hashes"),
        (80, "leanXMSS digest"),
        (135, "Keccak max 1 b."),
        (136, "one Keccak rate"),
        (1056, "leanXMSS leaf"),
        (1556, "leanXMSS sig."),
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
    out("leanXMSS verification (Chapter 26.8.4), counted per hash input")
    rows = [("message digest", 80, 1), ("chain steps", 64, 59), ("leaf", 1056, 1), ("path nodes", 64, 32)]
    tot_k = tot_s = 0
    out("  part             input B  calls  Keccak-256  SHA-256 (if used instead)")
    for name, n, times in rows:
        k = times * keccak.permutations_needed(n, 136, 32)
        s = times * sha2.SHA256.blocks_needed(n)
        tot_k += k
        tot_s += s
        out(f"  {name:<15}  {n:7,d}  {times:5d}  {k:10d}  {s:7d}")
    out(f"  total                             {tot_k:10d}  {tot_s:7d}")
    assert tot_k == 100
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

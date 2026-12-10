"""Rough speeds: the pure-Python code of this folder against Python's hashlib (OpenSSL, compiled C).

The pure-Python numbers are teaching numbers only. They are about a thousand times slower than real
implementations and say nothing about the relative speed of SHA-256 and Keccak in a client. The hashlib
numbers are one machine on one day, without any claim about which CPU instructions OpenSSL used.

Run `python speed.py`: results/speed.txt.
"""
from __future__ import annotations

import datetime
import hashlib
import platform
import ssl
import time

from common import Report, utf8_stdout
import keccak
import sha2


def best_of(fn, repeat: int = 3) -> float:
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


def main() -> None:
    utf8_stdout()
    out = Report("speed")
    out(f"date {datetime.date.today().isoformat()}; Python {platform.python_version()}; {ssl.OPENSSL_VERSION}")
    out(f"machine: {platform.platform()}")
    out(f"processor string: '{platform.processor()}'")
    out()
    n = 64 * 1024
    data = bytes(range(256)) * (n // 256)
    out(f"pure Python (this folder), {n // 1024} KiB input, best of 3 runs")
    out("  function     calls   seconds   us per call   MB/s")
    for name, fn, calls in (
        ("SHA-256", lambda: sha2.SHA256.hash(data), sha2.SHA256.blocks_needed(n)),
        ("SHA-512", lambda: sha2.SHA512.hash(data), sha2.SHA512.blocks_needed(n)),
        ("Keccak-256", lambda: keccak.keccak256(data), keccak.permutations_needed(n, 136, 32)),
    ):
        s = best_of(fn)
        out(f"  {name:<10}  {calls:6d}  {s:8.3f}  {1e6 * s / calls:12.1f}  {n / s / 1e6:5.2f}")
    out()
    big = bytes(16 * 1024 * 1024)
    out("hashlib (OpenSSL, C), 16 MiB input, best of 3 runs")
    out("  function     seconds   MB/s")
    for name in ("sha256", "sha512", "sha3_256", "sha3_512", "blake2b"):
        s = best_of(lambda: hashlib.new(name, big).digest())
        out(f"  {name:<10}  {s:8.4f}  {len(big) / s / 1e6:6.0f}")
    out()
    out("short inputs through hashlib: 100,000 hashes of 64 bytes")
    out("  function     us per hash")
    small = bytes(64)
    for name in ("sha256", "sha3_256"):
        ctor = getattr(hashlib, name)
        s = best_of(lambda: [ctor(small).digest() for _ in range(100000)])
        out(f"  {name:<10}  {1e6 * s / 100000:10.3f}")
    print(f"saved {out.save()}")


if __name__ == "__main__":
    main()

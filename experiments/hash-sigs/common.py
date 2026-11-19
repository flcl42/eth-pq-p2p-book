"""Shared helpers for the hash-based signature toys.

Everything is built from ONE primitive: SHA-256 from the Python standard library, truncated to n bytes.
A global counter records every hash call, so each scheme can report its exact cost in hash evaluations
(the honest unit for hash-based signatures; wall-clock time in Python is ~100x slower than optimised code).

TEACHING TOYS ONLY. These modules are not constant-time, not side-channel safe, not reviewed, and some demos
deliberately use tiny message digests (e.g. 32 bits) so that attacks finish in seconds. Do not use for anything real.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"

_calls = 0


def H(*parts: bytes, n: int = 32) -> bytes:
    """SHA-256 of the concatenated parts, truncated to n bytes. Counted."""
    global _calls
    _calls += 1
    return hashlib.sha256(b"".join(parts)).digest()[:n]


def hash_calls() -> int:
    return _calls


def reset_calls() -> None:
    global _calls
    _calls = 0


def u32(x: int) -> bytes:
    return x.to_bytes(4, "big")


def prf(seed: bytes, *labels: int, n: int = 32) -> bytes:
    """Pseudo-random function: derives secret values from a short seed (so the private key is just the seed)."""
    return H(b"PRF", seed, *(u32(x) for x in labels), n=n)


def chain(x: bytes, start: int, steps: int, key_id: int, chain_id: int, n: int) -> bytes:
    """Walk a hash chain: apply H `steps` times, starting at position `start`.
    The position, chain and key are hashed in (a 'tweak'), so equal values in different places never collide."""
    for pos in range(start, start + steps):
        x = H(b"C", u32(key_id), u32(chain_id), u32(pos), x, n=n)
    return x


def digest_int(msg: bytes, bits: int, salt: bytes = b"") -> int:
    """Message digest as an integer of `bits` bits (top bits of SHA-256, or of SHA-256 iterated if bits > 256)."""
    out, ctr = b"", 0
    while len(out) * 8 < bits:
        out += H(b"M", u32(ctr), salt, msg)
        ctr += 1
    return int.from_bytes(out, "big") >> (len(out) * 8 - bits)


def to_digits(value: int, count: int, w: int) -> list[int]:
    """Split an integer into `count` chunks of w bits (most significant first) -> base-2^w digits."""
    mask = (1 << w) - 1
    return [(value >> (w * (count - 1 - i))) & mask for i in range(count)]


@contextlib.contextmanager
def tee(name: str):
    """Print to the console AND save the same text to results/<name>.txt."""
    buf = io.StringIO()

    class _Tee(io.TextIOBase):
        def write(self, s: str) -> int:
            sys.__stdout__.write(s)
            buf.write(s)
            return len(s)

    old = sys.stdout
    sys.stdout = _Tee()
    try:
        yield
    finally:
        sys.stdout = old
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{name}.txt").write_text(buf.getvalue(), encoding="utf-8")


def table(headers: list[str], rows: list[list], title: str = "") -> None:
    """Print an aligned plain-text table."""
    cells = [[str(h) for h in headers]] + [[str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in cells) for i in range(len(headers))]
    if title:
        print(title)
    for k, r in enumerate(cells):
        print("  ".join(c.rjust(wd) for c, wd in zip(r, widths)))
        if k == 0:
            print("  ".join("-" * wd for wd in widths))
    print()

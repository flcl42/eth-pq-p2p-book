"""Small helpers shared by the hash-function experiment.

Everything here is plain Python 3 with the standard library. Words are Python integers
that we keep inside 32 or 64 bits with a mask after every operation.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def rotr(x: int, n: int, bits: int) -> int:
    """Rotate the bits-wide word x right by n positions (bits that fall off come back on the left)."""
    mask = (1 << bits) - 1
    return ((x >> n) | (x << (bits - n))) & mask


def rotl(x: int, n: int, bits: int) -> int:
    """Rotate the bits-wide word x left by n positions."""
    n %= bits
    mask = (1 << bits) - 1
    return ((x << n) | (x >> (bits - n))) & mask if n else x


def primes(count: int) -> list[int]:
    """The first `count` prime numbers, by trial division (count is at most 80 here)."""
    found: list[int] = []
    candidate = 2
    while len(found) < count:
        if all(candidate % p for p in found if p * p <= candidate):
            found.append(candidate)
        candidate += 1
    return found


def iroot(n: int, k: int) -> int:
    """The integer k-th root: the largest r with r**k <= n (Newton's method on integers, exact)."""
    if n < 2:
        return n
    r = 1 << ((n.bit_length() + k - 1) // k)  # a start value that is too large
    while True:
        s = ((k - 1) * r + n // r ** (k - 1)) // k
        if s >= r:
            break
        r = s
    while r ** k > n:
        r -= 1
    while (r + 1) ** k <= n:
        r += 1
    return r


def hexbytes(data: bytes, group: int = 1) -> str:
    """Bytes as hex, a space after every `group` bytes."""
    h = data.hex()
    step = 2 * group
    return " ".join(h[i:i + step] for i in range(0, len(h), step))


def hexlines(data: bytes, per_line: int = 16, indent: str = "  ") -> list[str]:
    """Bytes as lines of hex with the offset of the first byte of each line."""
    out = []
    for off in range(0, len(data), per_line):
        out.append(f"{indent}{off:4d}: {hexbytes(data[off:off + per_line])}")
    return out


class Report:
    """Collects printed lines, prints them, and saves them to results/<name>.txt on save()."""

    def __init__(self, name: str):
        self.name = name
        self.lines: list[str] = []

    def __call__(self, line: str = "") -> None:
        self.lines.append(line)
        print(line)

    def save(self) -> Path:
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / f"{self.name}.txt"
        path.write_text("\n".join(self.lines) + "\n", encoding="utf-8", newline="\n")
        return path


def utf8_stdout() -> None:
    """Make printing of non-ASCII characters safe on a Windows console."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass

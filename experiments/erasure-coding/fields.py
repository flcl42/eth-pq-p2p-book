"""Finite fields and a small output helper shared by the erasure-coding experiments.

Two kinds of field are used:

* GF(p) for a small prime p (GF(17) in the hand-checkable example): plain Python ints, "mod p".
* GF(2^m) for m = 8 (bytes) and m = 1 (bits). Addition is XOR in both. Multiplication in GF(2^8)
  uses the reducing polynomial x^8 + x^4 + x^3 + x^2 + 1 (0x11D, the usual Reed-Solomon choice),
  with generator 2, through a full 256 x 256 lookup table so that numpy can multiply whole arrays.

GF(2) trick used by RLNC: a payload byte is 8 independent GF(2) symbols. Multiplying a byte array
by a GF(2) coefficient c in {0, 1} is therefore just integer `c * byte`, and adding is XOR, so the
same decoder code works for both fields as long as the field supplies `scale(coeffs, data)`.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

RESULTS_DIR = Path(__file__).resolve().parent / "results"


# ---------------------------------------------------------------- GF(p), small prime, for hand checks
def inv_mod(a: int, p: int) -> int:
    """Multiplicative inverse in GF(p) (Fermat: a^(p-2))."""
    if a % p == 0:
        raise ZeroDivisionError("0 has no inverse")
    return pow(a, p - 2, p)


# ---------------------------------------------------------------- GF(2^m), m in {1, 8}
class BinaryField:
    """GF(2) (m=1) or GF(2^8) (m=8). Elements are numpy uint8 values."""

    def __init__(self, m: int) -> None:
        if m == 1:
            self.q = 2
            self.name = "GF(2)"
            self.inv_table = np.array([0, 1], dtype=np.uint8)
            self.mul_table = None  # scale() uses integer multiply by 0/1
        elif m == 8:
            self.q = 256
            self.name = "GF(2^8)"
            exp = [0] * 512
            log = [0] * 256
            x = 1
            for i in range(255):
                exp[i] = x
                log[x] = i
                x <<= 1
                if x & 0x100:
                    x ^= 0x11D
            for i in range(255, 512):
                exp[i] = exp[i - 255]
            table = np.zeros((256, 256), dtype=np.uint8)
            for a in range(1, 256):
                for b in range(1, 256):
                    table[a, b] = exp[log[a] + log[b]]
            self.mul_table = table
            inv = np.zeros(256, dtype=np.uint8)
            for a in range(1, 256):
                inv[a] = exp[255 - log[a]]
            self.inv_table = inv
        else:
            raise ValueError("only m = 1 or m = 8 are implemented")

    def mul(self, a: int, b: int) -> int:
        if self.q == 2:
            return int(a) & int(b)
        return int(self.mul_table[a, b])

    def inv(self, a: int) -> int:
        if a == 0:
            raise ZeroDivisionError("0 has no inverse")
        return int(self.inv_table[a])

    def scale(self, coeffs: np.ndarray, data: np.ndarray) -> np.ndarray:
        """Element-wise coeffs * data with broadcasting (coefficients are field elements;
        for GF(2) the data may be packed bytes, see module docstring)."""
        if self.q == 2:
            return (coeffs * data).astype(np.uint8)
        return self.mul_table[coeffs, data]

    def lincomb(self, coeffs: np.ndarray, rows: np.ndarray) -> np.ndarray:
        """sum_i coeffs[i] * rows[i]  (sum = XOR). rows has shape (r, L)."""
        if len(coeffs) == 0:
            return np.zeros(rows.shape[1], dtype=np.uint8)
        return np.bitwise_xor.reduce(self.scale(np.asarray(coeffs, dtype=np.uint8)[:, None], rows), axis=0)

    def random_elements(self, rng: np.random.Generator, shape) -> np.ndarray:
        return rng.integers(0, self.q, size=shape, dtype=np.uint8)


GF2 = BinaryField(1)
GF256 = BinaryField(8)


# ---------------------------------------------------------------- output helper
class Report:
    """Print lines and keep them, so a script can also save exactly what it printed."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def __call__(self, text: str = "") -> None:
        print(text, flush=True)
        self.lines.append(text)

    def table(self, header: list[str], rows: list[list], csv_name: str | None = None) -> None:
        cells = [[str(h) for h in header]] + [[str(c) for c in r] for r in rows]
        widths = [max(len(r[i]) for r in cells) for i in range(len(header))]
        for j, r in enumerate(cells):
            self("  ".join(c.rjust(w) for c, w in zip(r, widths)))
            if j == 0:
                self("  ".join("-" * w for w in widths))
        if csv_name:
            RESULTS_DIR.mkdir(exist_ok=True)
            (RESULTS_DIR / csv_name).write_text("\n".join(",".join(r) for r in cells) + "\n", encoding="utf-8")

    def save(self, name: str) -> None:
        RESULTS_DIR.mkdir(exist_ok=True)
        (RESULTS_DIR / name).write_text("\n".join(self.lines) + "\n", encoding="utf-8")

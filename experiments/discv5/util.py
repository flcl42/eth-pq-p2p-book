"""Shared helpers: import paths to the sibling experiments, hex printing, the report writer.

Reused from the other experiments of the book (pure standard-library Python):
  * experiments/hash-functions: sha2.py (SHA-256), keccak.py (Keccak-256), hmac_hkdf.py (HMAC, HKDF);
  * experiments/wire-formats: rlp.py (RLP encoding and decoding).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
EXPERIMENTS = HERE.parent

for sibling in ("hash-functions", "wire-formats"):
    path = str(EXPERIMENTS / sibling)
    if path not in sys.path:
        sys.path.append(path)

import hmac_hkdf  # noqa: E402  (hash-functions)
import keccak  # noqa: E402  (hash-functions)
import rlp  # noqa: E402  (wire-formats)
import sha2  # noqa: E402  (hash-functions)


def sha256(data: bytes) -> bytes:
    return sha2.SHA256.hash(data)


def keccak256(data: bytes) -> bytes:
    return keccak.keccak256(data)


def hkdf_extract(salt: bytes, ikm: bytes) -> bytes:
    return hmac_hkdf.hkdf_extract(sha2.SHA256, salt, ikm)


def hkdf_expand(prk: bytes, info: bytes, length: int) -> bytes:
    return hmac_hkdf.hkdf_expand(sha2.SHA256, prk, info, length)


def h(b: bytes) -> str:
    return b.hex()


def short(b: bytes, n: int = 4) -> str:
    """First and last n bytes, for tables: 'aaaa8419...56a69fbb'."""
    if len(b) <= 2 * n:
        return b.hex()
    return b[:n].hex() + "..." + b[-n:].hex()


def hexlines(data: bytes, start: int = 0, per_line: int = 16, indent: str = "  ") -> list[str]:
    """Hex lines with the packet offset of the first byte of each line (fits 78 columns)."""
    out = []
    for off in range(0, len(data), per_line):
        chunk = data[off:off + per_line]
        out.append(f"{indent}{start + off:4d}: {chunk.hex()}")
    return out


def int_from_rlp(b: bytes) -> int:
    return int.from_bytes(b, "big") if b else 0


WIDTH = 78  # the book's limit for lines in code blocks


def wrap(line: str, width: int = WIDTH, cont: int | None = None) -> list[str]:
    """Keep result lines within 78 columns so that they can be quoted verbatim in the book.

    A long hex value moves to its own lines (32 bytes per line); other long lines break at a space."""
    if len(line) <= width:
        return [line]
    lead = len(line) - len(line.lstrip())
    words = line.split(" ")
    hexes = [w for w in words if len(w) > 64 and all(c in "0123456789abcdef" for c in w)]
    if hexes:
        token = max(hexes, key=len)
        start = line.index(token)
        head, rest = line[:start].rstrip(), line[start + len(token):].strip()
        indent = " " * (lead + 4)
        out = [head] if head.strip() else []
        out += [indent + token[i:i + 64] for i in range(0, len(token), 64)]
        if rest:
            out += wrap(indent + rest, width)
        return out
    cut = line.rfind(" ", lead + 1, width)
    if cut <= lead:
        return [line]
    # continuation lines keep one indent: 4 more than the first line of the paragraph
    ind = lead + 4 if cont is None else cont
    return [line[:cut]] + wrap(" " * ind + line[cut + 1:].lstrip(), width, ind)


class Report:
    """Collects printed lines, prints them, and saves them to results/<name>.txt on save().

    Lines longer than 78 columns are wrapped at their longest hex value (see wrap)."""

    def __init__(self, name: str, echo: bool = True):
        self.name = name
        self.echo = echo
        self.lines: list[str] = []

    def __call__(self, line: str = "") -> None:
        for part in wrap(line):
            self.lines.append(part)
            if self.echo:
                print(part)

    def save(self) -> Path:
        RESULTS.mkdir(exist_ok=True)
        path = RESULTS / f"{self.name}.txt"
        path.write_text("\n".join(self.lines) + "\n", encoding="utf-8", newline="\n")
        return path


def utf8_stdout() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass

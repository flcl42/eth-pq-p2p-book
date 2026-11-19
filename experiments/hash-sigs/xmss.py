"""Merkle tree of one-time keys: an XMSS-like stateful many-time signature.

Model
  * 2^h WOTS key pairs (wots.py), all derived from ONE 32-byte seed with a PRF (so the private key is small).
  * Leaf i = WOTS public key i (an n-byte hash).  A binary Merkle tree over the leaves; public key = the root.
  * Signature = leaf index i (4 B) + WOTS signature with key i + authentication path (h sibling hashes).
    Size = 4 + WOTS signature + h * n bytes.  Verify: recover WOTS pk from the signature, hash up the path, compare root.
  * STATEFUL: the signer must keep a counter and never use a leaf twice.  Restoring an old backup of the counter
    makes it reuse a leaf, and two WOTS signatures with the same key let an attacker forge (demonstrated with a
    TOY 32-bit digest so the search takes seconds).
  * Simplifications vs real XMSS (RFC 8391) / leanSig: no public seed or bitmasks, simple tweaks, the whole tree is
    kept in memory (real signers use tree-traversal algorithms), SHA-256 instead of Poseidon2.
Teaching toy, not a secure implementation.
"""
from __future__ import annotations

import argparse
import math
import random
import time

from common import H, hash_calls, reset_calls, table, tee, u32
import wots


def node(level: int, index: int, left: bytes, right: bytes, n: int) -> bytes:
    return H(b"N", u32(level), u32(index), left, right, n=n)


class XMSS:
    def __init__(self, h: int, p: wots.Params, seed: bytes):
        self.h, self.p, self.seed = h, p, seed
        self.next_index = 0                       # <- the state that must never go backwards
        level = [wots.keygen(p, seed, i) for i in range(2 ** h)]
        self.levels = [level]
        for lvl in range(1, h + 1):
            level = [node(lvl, j, level[2 * j], level[2 * j + 1], p.n) for j in range(len(level) // 2)]
            self.levels.append(level)
        self.root = level[0]

    def auth_path(self, i: int) -> list[bytes]:
        return [self.levels[lvl][(i >> lvl) ^ 1] for lvl in range(self.h)]

    def sign(self, msg: bytes):
        i = self.next_index
        if i >= 2 ** self.h:
            raise RuntimeError("key exhausted: all one-time keys used")
        self.next_index += 1                      # update state BEFORE releasing the signature
        return i, wots.sign(self.p, self.seed, msg, i), self.auth_path(i)

    def sig_bytes(self) -> int:
        return 4 + self.p.sig_bytes + self.h * self.p.n


def root_from_sig(h: int, p: wots.Params, msg: bytes, sig, digits=None) -> bytes:
    i, ots, path = sig
    x = wots.pk_from_sig(p, msg, ots, i, digits)
    for lvl, sib in enumerate(path):
        j = i >> lvl
        x = node(lvl + 1, j >> 1, sib, x, p.n) if j & 1 else node(lvl + 1, j >> 1, x, sib, p.n)
    return x


def verify(root: bytes, h: int, p: wots.Params, msg: bytes, sig) -> bool:
    return 0 <= sig[0] < 2 ** h and len(sig[2]) == h and root_from_sig(h, p, msg, sig) == root


def rollback_demo(seed: int, max_tries: int) -> list:
    """Sign, back up the state, sign, restore the backup, sign again -> the same leaf is used twice -> forge."""
    p = wots.Params(w=4, bits=32)                 # TOY 32-bit digest
    signer = XMSS(4, p, random.Random(seed).randbytes(32))
    for k in range(3):
        signer.sign(f"vote slot {k}".encode())
    backup = signer.next_index                    # operator copies the key file
    sig_a = signer.sign(b"vote slot 3, head A")
    signer.next_index = backup                    # machine dies, key file restored from backup
    sig_b = signer.sign(b"vote slot 4, head B")
    assert sig_a[0] == sig_b[0]
    cw_a, cw_b = wots.codeword(p, b"vote slot 3, head A"), wots.codeword(p, b"vote slot 4, head B")
    low = [min(x, y) for x, y in zip(cw_a, cw_b)]             # lowest chain position the attacker has seen
    vals = [sa if x <= y else sb for sa, sb, x, y in zip(sig_a[1], sig_b[1], cw_a, cw_b)]
    found = wots.find_dominating(p, low, f"attacker (seed {seed})", max_tries, p.L)
    if not found:
        return [sig_a[0], f">{max_tries}", "-", "-"]
    msg, cw, tries = found
    forged_ots, back = wots.advance(p, vals, low, cw, sig_a[0])
    ok = verify(signer.root, 4, p, msg, (sig_a[0], forged_ots, sig_a[2]))
    return [sig_a[0], tries, msg.decode(), "yes" if ok and back == 0 else "NO"]


def full_digest_bound(seed: int) -> float:
    """For real 256-bit digests (w=4): log2 of an UPPER bound on the per-message forgery probability after one
    leaf reuse (product over the 64 message chains; the checksum chains only make it harder)."""
    p = wots.Params(w=4)
    rng = random.Random(seed)
    a, b = (wots.codeword(p, rng.randbytes(16))[:p.len1] for _ in range(2))
    return sum(math.log2((p.base - min(x, y)) / p.base) for x, y in zip(a, b))


def human(seconds: float) -> str:
    for unit, s in (("y", 365.25 * 86400), ("d", 86400), ("h", 3600), ("min", 60)):
        if seconds >= s:
            return f"{seconds / s:,.1f} {unit}"
    return f"{seconds:.1f} s"


def mib_or_gib(nbytes: int) -> str:
    return f"{nbytes / 2 ** 30:,.1f} GiB" if nbytes >= 2 ** 29 else f"{nbytes / 2 ** 20:.2f} MiB"


def keygen_timing(max_h: int) -> tuple[list[list], float]:
    p = wots.Params(w=4)
    rows, per_leaf = [], 0.0
    for h in range(8, max_h + 1, 2):
        reset_calls(); t0 = time.perf_counter()
        XMSS(h, p, bytes(32))
        dt = time.perf_counter() - t0
        per_leaf = dt / 2 ** h
        rows.append([h, f"{2 ** h:,}", f"{hash_calls():,}", f"{dt:.2f} s (measured)"])
    calls_per_leaf = hash_calls() / 2 ** max_h
    for h in (20, 24, 28, 32):
        rows.append([h, f"{2 ** h:,}", f"{calls_per_leaf * 2 ** h:,.3g}", f"{human(per_leaf * 2 ** h)} (extrapolated)"])
    return rows, per_leaf


def selftest() -> None:
    p = wots.Params(w=4)
    t = XMSS(3, p, b"x" * 32)
    sigs = [t.sign(f"m{k}".encode()) for k in range(8)]
    assert [s[0] for s in sigs] == list(range(8)), "indices advance"
    assert all(verify(t.root, 3, p, f"m{k}".encode(), s) for k, s in enumerate(sigs)), "round trips"
    assert not verify(t.root, 3, p, b"m1", sigs[0]), "wrong message"
    i, ots, path = sigs[2]
    assert not verify(t.root, 3, p, b"m2", (3, ots, path)), "wrong index"
    assert not verify(t.root, 3, p, b"m2", (i, ots, [bytes(32)] + path[1:])), "tampered path"
    try:
        t.sign(b"one too many"); raise AssertionError("exhaustion not detected")
    except RuntimeError:
        pass
    assert t.sig_bytes() == 4 + 2144 + 3 * 32
    assert rollback_demo(3, 2 ** 21)[3] == "yes", "rollback forgery"
    print("xmss selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-h", type=int, default=16, help="largest tree height to generate for the timing table")
    ap.add_argument("--quick", action="store_true", help="timing table only up to h = 12")
    ap.add_argument("--max-tries", type=int, default=2 ** 21)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    p = wots.Params(w=4)
    with tee("xmss_quick" if a.quick else "xmss"):
        table(["h", "leaves", "WOTS sig B", "auth path B", "total sig B", "pk B"],
              [[h, f"{2 ** h:,}", p.sig_bytes, h * p.n, 4 + p.sig_bytes + h * p.n, p.n] for h in (10, 16, 20, 32)],
              "Sizes with WOTS w=4, n=32 (signature = 4 B index + WOTS + h*n path)")
        table(["reused leaf", "attacker tries", "forged message", "forgery verifies under root"],
              [rollback_demo(a.seed, a.max_tries)],
              "State rollback: backup restored -> leaf reused -> forgery (TOY 32-bit digest, h=4, w=4)")
        print(f"Same situation with the real 256-bit digest: per-message forgery probability <= "
              f"2^{full_digest_bound(a.seed):.1f} (upper bound, message chains only)\n")
        rows = []
        for h in (10, 12, 16, 20, 24, 28, 32):
            rows.append([h, f"{2 ** h:,}"] + [human(2 ** h * s) for s in (12, 6, 4)]
                        + [mib_or_gib((2 ** (h + 1) - 1) * p.n)])
        table(["h", "signatures", "12 s slots", "6 s slots", "4 s slots", "full tree in RAM"], rows,
              "Key lifetime with one signature per slot")
        trows, per_leaf = keygen_timing(12 if a.quick else a.max_h)
        table(["h", "leaves", "hash calls", "toy key generation time"], trows,
              f"Toy key generation (Python + hashlib SHA-256, WOTS w=4): {per_leaf * 1e3:.2f} ms per leaf")


if __name__ == "__main__":
    main()

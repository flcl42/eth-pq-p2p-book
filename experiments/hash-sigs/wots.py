"""Winternitz one-time signature (WOTS) with the classic checksum.

Model
  * Cut the message digest into len1 chunks of w bits: digits d_i in 0..2^w-1 (base = 2^w).
  * One hash chain per digit: secret s_i (from a PRF of the seed) -> H -> H -> ... (base-1 steps) -> public end p_i.
  * Sign: publish the chain value after d_i steps.  Verify: walk the remaining base-1-d_i steps and compare with p_i.
  * Problem: anyone can walk a chain FORWARD, so from a signature on digits d an attacker gets a valid signature on
    any digits d' >= d (componentwise).  Fix: append a checksum C = sum(base-1-d_i), written as len2 more base-2^w
    digits with their own chains.  Raising any message digit lowers C, which would need a chain walked BACKWARD
    (inverting H).  The demo performs the forgery with the checksum switched off and shows it fail with it on.
  * Public key = H(all chain ends) (n bytes); a signature is L = len1 + len2 chain values of n bytes.
  * Size/time trade-off: larger w -> fewer chains (smaller signature) but 2^w-1 steps per chain (more hashing).
Teaching toy: the forgery demo uses a 32-bit digest so that the brute-force search takes seconds.
"""
from __future__ import annotations

import argparse
import math
import random
import time
from dataclasses import dataclass

from common import H, chain, digest_int, hash_calls, prf, reset_calls, table, tee, to_digits


@dataclass(frozen=True)
class Params:
    w: int                 # bits per chunk; base = 2^w
    n: int = 32            # bytes per hash value
    bits: int = 256        # message digest bits
    checksum: bool = True

    @property
    def base(self) -> int:
        return 1 << self.w

    @property
    def len1(self) -> int:
        return math.ceil(self.bits / self.w)

    @property
    def len2(self) -> int:
        if not self.checksum:
            return 0
        max_sum, digits = self.len1 * (self.base - 1), 1
        while self.base ** digits <= max_sum:
            digits += 1
        return digits

    @property
    def L(self) -> int:
        return self.len1 + self.len2

    @property
    def sig_bytes(self) -> int:
        return self.L * self.n


def codeword(p: Params, msg: bytes) -> list[int]:
    """Message digits followed by checksum digits (if enabled)."""
    d = to_digits(digest_int(msg, p.len1 * p.w), p.len1, p.w)
    if p.checksum:
        d += to_digits(sum(p.base - 1 - x for x in d), p.len2, p.w)
    return d


def keygen(p: Params, seed: bytes, key_id: int = 0) -> bytes:
    ends = [chain(prf(seed, key_id, i, n=p.n), 0, p.base - 1, key_id, i, p.n) for i in range(p.L)]
    return H(b"P", *ends, n=p.n)


def sign(p: Params, seed: bytes, msg: bytes, key_id: int = 0) -> list[bytes]:
    return [chain(prf(seed, key_id, i, n=p.n), 0, d, key_id, i, p.n) for i, d in enumerate(codeword(p, msg))]


def pk_from_sig(p: Params, msg: bytes, sig: list[bytes], key_id: int = 0, digits: list[int] | None = None) -> bytes:
    d = codeword(p, msg) if digits is None else digits
    return H(b"P", *(chain(s, x, p.base - 1 - x, key_id, i, p.n) for i, (s, x) in enumerate(zip(sig, d))), n=p.n)


def verify(p: Params, pk: bytes, msg: bytes, sig: list[bytes], key_id: int = 0) -> bool:
    return len(sig) == p.L and pk_from_sig(p, msg, sig, key_id) == pk


def advance(p: Params, sig: list[bytes], have: list[int], want: list[int], key_id: int = 0) -> tuple[list[bytes], int]:
    """Attacker: walk each chain forward from position have[i] to want[i]. Where want < have this is impossible
    (it would need a preimage), so the old value is kept - the signature will then not verify.
    Returns (forged signature, number of chains that would need a backward step)."""
    out, backward = [], 0
    for i, (s, h, t) in enumerate(zip(sig, have, want)):
        if t >= h:
            out.append(chain(s, h, t - h, key_id, i, p.n))
        else:
            out.append(s)
            backward += 1
    return out, backward


def find_dominating(p: Params, target: list[int], prefix: str, max_tries: int, upto: int):
    """Search messages whose first `upto` digits are all >= target's. Returns (msg, digits, tries) or None."""
    for k in range(max_tries):
        msg = f"{prefix} #{k}".encode()
        d = codeword(p, msg)
        if all(a >= b for a, b in zip(d[:upto], target[:upto])):
            return msg, d, k + 1
    return None


def cost_row(p: Params, samples: int = 50) -> list:
    seed = bytes(32)
    reset_calls(); t0 = time.perf_counter(); pk = keygen(p, seed); kg_t = time.perf_counter() - t0; kg = hash_calls()
    s_calls = v_calls = 0
    t_s = t_v = 0.0
    for k in range(samples):
        msg = f"cost sample {k}".encode()
        reset_calls(); t0 = time.perf_counter(); sig = sign(p, seed, msg); t_s += time.perf_counter() - t0
        s_calls += hash_calls()
        reset_calls(); t0 = time.perf_counter(); assert verify(p, pk, msg, sig); t_v += time.perf_counter() - t0
        v_calls += hash_calls()
    return [p.w, p.base, p.len1, p.len2, p.L, p.sig_bytes, kg, round(s_calls / samples), round(v_calls / samples),
            f"{kg_t * 1e3:.1f}", f"{t_s / samples * 1e3:.2f}", f"{t_v / samples * 1e3:.2f}"]


def forgery_row(w: int, seed: int, max_tries: int) -> list:
    rng = random.Random(seed)
    s1, s2 = rng.randbytes(32), rng.randbytes(32)
    victim_msg = f"honest vote (seed {seed})".encode()
    # (a) no checksum
    p0 = Params(w=w, bits=32, checksum=False)
    pk0 = keygen(p0, s1)
    d0 = codeword(p0, victim_msg)
    prob = math.prod((p0.base - x) / p0.base for x in d0)
    found = find_dominating(p0, d0, f"attacker (seed {seed})", max_tries, p0.len1)
    if not found:
        return [w, p0.L, f"{prob:.2e}", f">{max_tries}", "-", "-", "-"]
    msg, d, tries = found
    forged0, _ = advance(p0, sign(p0, s1, victim_msg), d0, d)
    ok0 = verify(p0, pk0, msg, forged0)
    # (b) same attack with the checksum on (fresh key, same victim message, same attacker message)
    p1 = Params(w=w, bits=32, checksum=True)
    pk1 = keygen(p1, s2)
    forged1, backward = advance(p1, sign(p1, s2, victim_msg), codeword(p1, victim_msg), codeword(p1, msg))
    ok1 = verify(p1, pk1, msg, forged1)
    return [w, p0.L, f"{prob:.2e}", tries, "yes" if ok0 else "NO", p1.L, backward, "yes" if ok1 else "no"]


def selftest() -> None:
    for w in (2, 4, 8):
        p = Params(w=w)
        pk = keygen(p, b"k" * 32, 3)
        sig = sign(p, b"k" * 32, b"m1", 3)
        assert verify(p, pk, b"m1", sig, 3), "round trip"
        assert not verify(p, pk, b"m2", sig, 3), "wrong message"
        assert not verify(p, pk, b"m1", sig, 4), "wrong key id (tweak)"
        bad = list(sig); bad[0] = bytes(32)
        assert not verify(p, pk, b"m1", bad, 3), "tampered"
        # checksum property: raising any message digit lowers the checksum
        d = codeword(p, b"m1")
        assert sum(p.base - 1 - x for x in d[:p.len1]) == int("".join(f"{x:0{w}b}" for x in d[p.len1:]), 2)
    assert (Params(4).len1, Params(4).len2) == (64, 3) and Params(8).L == 34 and Params(2).L == 133
    for w in (4, 8):  # forgery works without checksum, fails with it
        row = forgery_row(w, 7, 2 ** 20)
        assert row[4] == "yes" and row[6] >= 1 and row[7] == "no", row
    print("wots selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-tries", type=int, default=2 ** 21)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    with tee("wots"):
        table(["w", "base", "len1", "len2", "chains L", "sig B", "keygen H", "sign H", "verify H",
               "keygen ms", "sign ms", "verify ms"],
              [cost_row(Params(w=w)) for w in (2, 4, 8)],
              "WOTS with checksum, 256-bit digest, n = 32 bytes (pk = 32 B hash of chain ends); "
              "sign/verify = mean of 50 messages")
        table(["w", "chains (no cs)", "P(forge)/try", "tries", "forgery verifies", "chains (cs)",
               "cs chains needing backward step", "forgery verifies (cs)"],
              [forgery_row(w, a.seed, a.max_tries) for w in (2, 4, 8)],
              "Forgery from ONE signature, TOY 32-bit digest: without checksum vs with checksum")


if __name__ == "__main__":
    main()

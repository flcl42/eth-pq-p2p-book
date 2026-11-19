"""Target-sum Winternitz: WOTS without checksum chains.

Model
  * v chains of base 2^w, NO checksum chains.  The signer picks a salt (randomness), computes digits
    d = base-2^w digits of H(salt || msg), and accepts the salt only if sum(d) == T (a fixed target).
    Otherwise it tries the next salt.  The signature is (salt, the v chain values at positions d_i).
  * Why no checksum is needed: a forger who walks chains forward gets digits d' >= d.  If d' != d then
    sum(d') > T and the verifier rejects.  A fixed sum does the checksum's job for free.
  * Cost: signing walks exactly T chain steps, verifying exactly v*(2^w-1) - T steps, for EVERY message
    (classic WOTS varies from message to message).  The price is the retries: expected 1 / P(sum == T).
    T above the mean makes verification cheaper and signing slower (more retries); this is the knob.
  * This is the idea behind the encoding of Ethereum's leanSig.  leanSig maps messages onto the top layers of a
    hypercube instead of using uniform digits (see the README); here digits are uniform, which is simpler.
Teaching toy: salts are derived deterministically from the seed and the message so runs are reproducible.
"""
from __future__ import annotations

import argparse
import random
import time
from dataclasses import dataclass

from common import H, chain, digest_int, hash_calls, prf, reset_calls, table, tee, to_digits, u32
import wots


@dataclass(frozen=True)
class Params:
    w: int
    v: int                 # number of chains (digest bits = v * w)
    T: int                 # target sum
    n: int = 32
    salt_bytes: int = 16

    @property
    def base(self) -> int:
        return 1 << self.w

    @property
    def sig_bytes(self) -> int:
        return self.salt_bytes + self.v * self.n


def sum_distribution(v: int, base: int) -> list[int]:
    """counts[s] = number of digit vectors (v digits in 0..base-1) with sum s.  Exact integers."""
    counts = [1]
    for _ in range(v):
        new = [0] * (len(counts) + base - 1)
        for s, c in enumerate(counts):
            for d in range(base):
                new[s + d] += c
        counts = new
    return counts


def p_target(v: int, w: int, T: int) -> float:
    counts = sum_distribution(v, 1 << w)
    return counts[T] / (1 << w) ** v if 0 <= T < len(counts) else 0.0


def digits(p: Params, msg: bytes, salt: bytes) -> list[int]:
    return to_digits(digest_int(msg, p.v * p.w, salt), p.v, p.w)


def keygen(p: Params, seed: bytes, key_id: int = 0) -> bytes:
    ends = [chain(prf(seed, key_id, i, n=p.n), 0, p.base - 1, key_id, i, p.n) for i in range(p.v)]
    return H(b"P", *ends, n=p.n)


def find_salt(p: Params, seed: bytes, msg: bytes) -> tuple[bytes, list[int], int]:
    r = 0
    while True:
        salt = H(b"R", seed, u32(r), msg, n=p.salt_bytes)
        d = digits(p, msg, salt)
        r += 1
        if sum(d) == p.T:
            return salt, d, r


def sign(p: Params, seed: bytes, msg: bytes, key_id: int = 0):
    salt, d, tries = find_salt(p, seed, msg)
    chains = [chain(prf(seed, key_id, i, n=p.n), 0, x, key_id, i, p.n) for i, x in enumerate(d)]
    return (salt, chains), tries


def verify(p: Params, pk: bytes, msg: bytes, sig, key_id: int = 0) -> bool:
    salt, chains = sig
    d = digits(p, msg, salt)
    if sum(d) != p.T or len(chains) != p.v:
        return False
    ends = [chain(s, x, p.base - 1 - x, key_id, i, p.n) for i, (s, x) in enumerate(zip(chains, d))]
    return H(b"P", *ends, n=p.n) == pk


def target_row(w: int, v: int, T: int, seed: bytes, budget: int) -> list:
    p = Params(w, v, T)
    prob = p_target(v, w, T)
    sigs = max(10, min(100, int(budget * prob)))
    tries = 0
    t0 = time.perf_counter()
    for k in range(sigs):
        tries += find_salt(p, seed, f"msg {k}".encode())[2]
    dt = (time.perf_counter() - t0) / sigs
    return [T, f"{prob:.2e}", f"{1 / prob:,.0f}", f"{tries / sigs:,.0f}", sigs, f"{dt * 1e3:.1f}",
            T, v * (p.base - 1) - T]


def constant_verify_demo(seed: bytes, samples: int = 50) -> list[list]:
    """Hash calls of verification across messages: classic WOTS varies, target-sum is constant."""
    rows = []
    pw = wots.Params(w=4)
    pk = wots.keygen(pw, seed)
    calls = []
    for k in range(samples):
        sig = wots.sign(pw, seed, f"m{k}".encode())
        reset_calls(); wots.verify(pw, pk, f"m{k}".encode(), sig); calls.append(hash_calls())
    rows.append([f"classic WOTS w=4 (67 chains)", min(calls), max(calls), f"{sum(calls) / samples:.0f}", pw.sig_bytes])
    pt = Params(4, 64, 480)
    pk = keygen(pt, seed)
    calls = []
    for k in range(samples):
        sig, _ = sign(pt, seed, f"m{k}".encode())
        reset_calls(); assert verify(pt, pk, f"m{k}".encode(), sig); calls.append(hash_calls())
    rows.append([f"target-sum w=4, v=64, T=480", min(calls), max(calls), f"{sum(calls) / samples:.0f}", pt.sig_bytes])
    return rows


def forgery_demo(seed: bytes, tries: int) -> list:
    """TOY 32-bit digest (w=4, v=8, T=60): count attacker encodings that dominate the victim's digits."""
    p = Params(4, 8, 60)
    pk = keygen(p, seed)
    victim = b"honest vote"
    (salt, chains), _ = sign(p, seed, victim)
    d0 = digits(p, victim, salt)
    dominate = dominate_and_sum = 0
    example = None
    for k in range(tries):
        msg = f"attacker #{k}".encode()
        d = digits(p, msg, b"")
        if all(a >= b for a, b in zip(d, d0)):
            dominate += 1
            if sum(d) == p.T:
                dominate_and_sum += 1
            elif example is None:
                forged = [chain(s, a, b - a, 0, i, p.n) for i, (s, a, b) in enumerate(zip(chains, d0, d))]
                example = verify(p, pk, msg, (b"", forged))
    return [tries, dominate, dominate_and_sum, "no" if example is False else str(example)]


def selftest() -> None:
    assert sum(sum_distribution(5, 4)) == 4 ** 5 and sum_distribution(2, 2) == [1, 2, 1]
    p = Params(4, 64, 480)
    pk = keygen(p, b"z" * 32)
    sig, _ = sign(p, b"z" * 32, b"m1")
    assert verify(p, pk, b"m1", sig) and not verify(p, pk, b"m2", sig), "round trip / wrong message"
    salt, ch = sig
    assert not verify(p, pk, b"m1", (bytes(16), ch)), "changed salt must fail"
    bad = list(ch); bad[1] = bytes(32)
    assert not verify(p, pk, b"m1", (salt, bad)), "tampered chain must fail"
    r = forgery_demo(b"z" * 32, 50000)
    assert r[1] > 0 and r[2] == 0 and r[3] == "no", r
    print("target_sum selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--budget", type=int, default=300_000, help="approx. encoding attempts per table row")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    seed = random.Random(a.seed).randbytes(32)
    with tee("target_sum"):
        table(["T", "P(sum=T)", "expected tries", "measured tries", "sigs", "ms/sig (encoding only)",
               "sign chain steps", "verify chain steps"],
              [target_row(4, 64, T, seed, a.budget) for T in (480, 500, 520, 540, 560, 580)],
              "Target sum, w=4 (base 16), v=64 chains, uniform digits: mean sum = 480, max = 960")
        rows = []
        for w, v in ((2, 128), (4, 64), (8, 32)):
            T = v * ((1 << w) - 1) // 2
            p = Params(w, v, T)
            rows.append([w, v, T, f"{1 / p_target(v, w, T):.0f}", p.sig_bytes, wots.Params(w=w).sig_bytes,
                         v * (p.base - 1) - T])
        table(["w", "chains v", "T (mean)", "expected tries", "sig B (16 B salt)", "classic WOTS sig B",
               "verify chain steps"], rows, "Target sum at the mean, vs classic WOTS with checksum (n = 32 B)")
        table(["scheme", "verify H min", "verify H max", "verify H mean", "sig B"], constant_verify_demo(seed),
              "Verification hash calls over 50 messages")
        table(["attacker tries", "digits dominate victim", "dominate AND sum = T", "forged sig verifies"],
              [forgery_demo(seed, 300_000)],
              "Forward-walking forgery against target sum, TOY 32-bit digest (w=4, v=8, T=60)")


if __name__ == "__main__":
    main()

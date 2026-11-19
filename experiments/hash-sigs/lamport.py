"""Lamport one-time signature (1979) - the simplest hash-based signature.

Model
  * Message digest: d = top `bits` bits of SHA-256(msg) (256 by default; the key-reuse demo also uses a toy 32-bit
    digest so the attack finishes in a second).
  * Secret key: two random n-byte values per digest bit, sk[i][0] and sk[i][1] (derived from a 32-byte seed by a PRF).
  * Public key: their hashes pk[i][b] = H(sk[i][b]).  Signature: for each bit i reveal sk[i][d_i].
  * Verify: hash each revealed value and compare with pk[i][d_i].
Security rests only on the one-wayness of H - but each key may sign ONE message. Every signature reveals half of the
secrets; two signatures on different messages reveal both secrets wherever the digests differ, and an attacker can
then sign any message whose digest matches the victim digests on the remaining positions.
Teaching toy: no side-channel protection, toy digest sizes in the demo.
"""
from __future__ import annotations

import argparse
import random
import time

from common import H, digest_int, hash_calls, prf, reset_calls, table, tee, to_digits


def keygen(seed: bytes, bits: int = 256, n: int = 32):
    sk = [[prf(seed, i, b, n=n) for b in (0, 1)] for i in range(bits)]
    pk = [[H(b"L", x, n=n) for x in pair] for pair in sk]
    return sk, pk


def sign(sk, msg: bytes, bits: int = 256) -> list[bytes]:
    d = to_digits(digest_int(msg, bits), bits, 1)
    return [sk[i][b] for i, b in enumerate(d)]


def verify(pk, msg: bytes, sig: list[bytes], bits: int = 256, n: int = 32) -> bool:
    d = to_digits(digest_int(msg, bits), bits, 1)
    return len(sig) == bits and all(H(b"L", s, n=n) == pk[i][b] for i, (s, b) in enumerate(zip(sig, d)))


def collect(observed: list[tuple[bytes, list[bytes]]], bits: int):
    """What an eavesdropper learns from several signatures made with the same key: known[i][b] = secret or None."""
    known = [[None, None] for _ in range(bits)]
    for msg, sig in observed:
        for i, b in enumerate(to_digits(digest_int(msg, bits), bits, 1)):
            known[i][b] = sig[i]
    return known


def forge(known, prefix: str, bits: int, max_tries: int):
    """Try messages 'prefix #k' until every needed secret is known. Returns (msg, sig, tries) or None."""
    for k in range(max_tries):
        msg = f"{prefix} #{k}".encode()
        d = to_digits(digest_int(msg, bits), bits, 1)
        if all(known[i][b] is not None for i, b in enumerate(d)):
            return msg, [known[i][b] for i, b in enumerate(d)], k + 1
    return None


def fixed_positions(known) -> int:
    """Positions where only one secret is known: a forged digest must match the victims there."""
    return sum(1 for pair in known if (pair[0] is None) != (pair[1] is None))


def size_report(n: int = 32, bits: int = 256) -> dict:
    seed = bytes(32)
    reset_calls(); sk, pk = keygen(seed, bits, n); kg = hash_calls()
    reset_calls(); sig = sign(sk, b"hello", bits); sg = hash_calls()
    reset_calls(); assert verify(pk, b"hello", sig, bits, n); vf = hash_calls()
    return dict(scheme=f"Lamport ({bits}-bit digest, n={n})", sig=bits * n, pk_full=2 * bits * n, pk=n,
                keygen=kg, sign=sg, verify=vf)


def key_reuse_demo(seed: int, bits: int, counts: list[int], max_tries: int) -> list[list]:
    rng = random.Random(seed)
    sk, pk = keygen(rng.randbytes(32), bits)
    rows, observed = [], []
    for k in range(1, max(counts) + 1):
        msg = f"honest vote {k} (seed {seed})".encode()
        observed.append((msg, sign(sk, msg, bits)))
        if k not in counts:
            continue
        known = collect(observed, bits)
        f = fixed_positions(known)
        both = sum(1 for p in known if None not in p)
        if 2 ** f <= max_tries:
            t0 = time.perf_counter()
            res = forge(known, f"attacker: pay Mallory 1000 ETH (seed {seed})", bits, max_tries)
            dt = time.perf_counter() - t0
            if res:
                ok = verify(pk, res[0], res[1], bits)
                rows.append([k, both, f, f"2^-{f}", res[2], f"{dt:.2f}", "yes" if ok else "NO"])
            else:
                rows.append([k, both, f, f"2^-{f}", f">{max_tries}", f"{dt:.2f}", "not found"])
        else:
            rows.append([k, both, f, f"2^-{f}", "skipped", "-", "infeasible here"])
    return rows


def selftest() -> None:
    sk, pk = keygen(b"s" * 32, 256)
    sig = sign(sk, b"m1")
    assert verify(pk, b"m1", sig), "round trip"
    assert not verify(pk, b"m2", sig), "other message must fail"
    bad = list(sig); bad[7] = bytes(32)
    assert not verify(pk, b"m1", bad), "tampered signature must fail"
    # one signature on a 32-bit toy digest: nothing extra is known, forging a NEW message must fail
    sk32, pk32 = keygen(b"t" * 32, 32)
    known = collect([(b"m1", sign(sk32, b"m1", 32))], 32)
    assert fixed_positions(known) == 32 and forge(known, "x", 32, 20000) is None
    # two signatures on the toy digest: forgery must succeed and verify
    known = collect([(m, sign(sk32, m, 32)) for m in (b"m1", b"m2")], 32)
    res = forge(known, "x", 32, 2 ** 22)
    assert res and verify(pk32, res[0], res[1], 32), "forgery after key reuse"
    print("lamport selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-tries", type=int, default=2 ** 21)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    with tee("lamport"):
        r = size_report()
        table(["scheme", "sig B", "pk B (all hashes)", "pk B (hashed)", "keygen H", "sign H", "verify H"],
              [[r["scheme"], r["sig"], r["pk_full"], r["pk"], r["keygen"], r["sign"], r["verify"]]],
              "Lamport sizes and hash calls (sign = 1 hash for the digest, it only reveals stored secrets; keygen includes 512 PRF calls)")
        hdr = ["sigs seen", "both known", "fixed bits f", "P(random msg forgeable)", "tries", "seconds", "forgery verifies"]
        table(hdr, key_reuse_demo(a.seed, 256, [1, 2, 3, 4, 5, 6, 7, 8], a.max_tries),
              f"Key reuse, full 256-bit digest: attacker tries messages until the digest fits (cap {a.max_tries} tries)")
        table(hdr, key_reuse_demo(a.seed, 24, [1, 2, 3], a.max_tries),
              "Key reuse, TOY 24-bit digest: two signatures already make forgery practical")


if __name__ == "__main__":
    main()

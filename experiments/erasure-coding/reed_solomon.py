"""Part 1 - Reed-Solomon erasure coding as polynomial evaluation.

Model
-----
k data symbols are read as the values p(0), p(1), ..., p(k-1) of the unique polynomial p of degree < k
through them. The code word is p evaluated at n = 2k points 0..n-1, so the first k symbols ARE the data
("systematic") and the other k are parity. Any k of the n values determine p again (Lagrange
interpolation), hence the data. With only k-1 values every possible value of a missing data symbol is
still consistent with some polynomial of degree < k, so k-1 symbols say nothing at all about it.

Two versions:
  * a tiny hand-checkable one over GF(17), k = 3, printed step by step;
  * a byte-oriented one over GF(2^8): a buffer is cut into k "shards" (like cells/columns), every byte
    position is its own code word, and the same Lagrange weights are applied to whole shards with numpy.

Simplifications: no error correction (only erasures: we know which symbols are missing), O(k^2)
Lagrange instead of FFTs, GF(2^8) limits n to 256 points. Ethereum blobs use the BLS12-381 scalar
field, evaluation on roots of unity, and KZG proofs per cell; none of that is reproduced here.

Run:  python reed_solomon.py [--seed 1] [--selftest]
"""
from __future__ import annotations

import argparse
import time

import numpy as np

from fields import GF256, BinaryField, Report, inv_mod


class NotEnoughSymbols(ValueError):
    pass


# ------------------------------------------------------------------ GF(p) hand example helpers
def poly_mul_linear(poly: list[int], root: int, p: int) -> list[int]:
    """(poly) * (x - root), coefficients lowest degree first."""
    out = [0] * (len(poly) + 1)
    for i, c in enumerate(poly):
        out[i + 1] = (out[i + 1] + c) % p
        out[i] = (out[i] - c * root) % p
    return out


def interpolate_coeffs(xs: list[int], ys: list[int], p: int) -> list[int]:
    """Coefficients of the polynomial of degree < len(xs) through the points, over GF(p)."""
    result = [0] * len(xs)
    for j, (xj, yj) in enumerate(zip(xs, ys)):
        basis, denom = [1], 1
        for m, xm in enumerate(xs):
            if m != j:
                basis = poly_mul_linear(basis, xm, p)
                denom = denom * (xj - xm) % p
        scale = yj * inv_mod(denom, p) % p
        for i, c in enumerate(basis):
            result[i] = (result[i] + c * scale) % p
    return result


def evaluate(coeffs: list[int], x: int, p: int) -> int:
    return sum(c * pow(x, i, p) for i, c in enumerate(coeffs)) % p


def lagrange_weights_mod_p(xs: list[int], x_target: int, p: int) -> list[tuple[int, int, int]]:
    """For each known point j: (numerator, denominator, weight) of L_j(x_target) over GF(p)."""
    out = []
    for j, xj in enumerate(xs):
        num, den = 1, 1
        for m, xm in enumerate(xs):
            if m != j:
                num = num * (x_target - xm) % p
                den = den * (xj - xm) % p
        out.append((num, den, num * inv_mod(den, p) % p))
    return out


def hand_example(rep: Report, p: int = 17, data: tuple[int, ...] = (5, 11, 2)) -> dict:
    k, n = len(data), 2 * len(data)
    rep(f"=== Part 1a: Reed-Solomon by hand over GF({p}), k = {k}, n = {n} ===")
    rep(f"Data symbols d = {list(data)} are read as p(0), p(1), p(2).")
    coeffs = interpolate_coeffs(list(range(k)), list(data), p)
    terms = " + ".join(f"{c}*x^{i}" if i else f"{c}" for i, c in enumerate(coeffs))
    rep(f"Interpolating polynomial: p(x) = {terms}   (mod {p})")
    code = [evaluate(coeffs, x, p) for x in range(n)]
    for x in range(n):
        parts = " + ".join(f"{c}*{x}^{i}" if i else f"{c}" for i, c in enumerate(coeffs))
        kind = "data  " if x < k else "parity"
        raw = sum(c * x**i for i, c in enumerate(coeffs))
        rep(f"  {kind} p({x}) = {parts} = {raw} = {code[x]} (mod {p})")
    rep(f"Code word (n = {n} symbols): {code}")

    keep = [1, 3, 5]
    rep("")
    rep(f"Erase symbols at x = 0, 2, 4; keep x = {keep} with values {[code[x] for x in keep]}.")
    rep("Recover p(t) = sum_j y_j * L_j(t), with L_j(t) = prod_{m != j} (t - x_m) / (x_j - x_m):")
    recovered = {}
    for t in (0, 2):
        w = lagrange_weights_mod_p(keep, t, p)
        total = 0
        for (num, den, wt), xj in zip(w, keep):
            rep(f"  t={t}: L at x={xj}: {num}/{den} = {num} * {inv_mod(den, p)} = {wt} (mod {p});"
                f"  y*L = {code[xj]}*{wt} = {code[xj] * wt % p}")
            total = (total + code[xj] * wt) % p
        rep(f"  => p({t}) = {total}   (original data symbol d[{t}] = {data[t]})")
        recovered[t] = total

    rep("")
    two = [1, 3]
    rep(f"With only k-1 = 2 symbols (x = {two}) the data is NOT determined: every value of p(0) fits.")
    fits = []
    for v in range(p):
        c = interpolate_coeffs([0] + two, [v] + [code[x] for x in two], p)
        fits.append([evaluate(c, x, p) for x in range(k)])
    for row in fits[:3]:
        rep(f"  candidate data {row} -> consistent with p(1) = {code[1]}, p(3) = {code[3]}")
    rep(f"  ... all {p} candidates for d[0] are consistent, so 2 symbols carry no information about it.")
    return {"code": code, "recovered": recovered, "coeffs": coeffs, "candidates": fits}


# ------------------------------------------------------------------ GF(2^8) shards
def lagrange_weights(xs: list[int], x_target: int, field: BinaryField = GF256) -> np.ndarray:
    """Weights w_j with p(x_target) = sum_j w_j * p(xs[j]). In GF(2^m), subtraction is XOR."""
    w = np.zeros(len(xs), dtype=np.uint8)
    for j, xj in enumerate(xs):
        num, den = 1, 1
        for m, xm in enumerate(xs):
            if m != j:
                num = field.mul(num, x_target ^ xm)
                den = field.mul(den, xj ^ xm)
        w[j] = field.mul(num, field.inv(den))
    return w


def rs_encode(data_shards: np.ndarray, n: int) -> np.ndarray:
    """data_shards: (k, L) uint8. Returns (n, L): rows 0..k-1 are the data, rows k..n-1 parity."""
    k = data_shards.shape[0]
    if not k <= n <= 256:
        raise ValueError("need k <= n <= 256 in GF(2^8)")
    out = np.empty((n, data_shards.shape[1]), dtype=np.uint8)
    out[:k] = data_shards
    xs = list(range(k))
    for x in range(k, n):
        out[x] = GF256.lincomb(lagrange_weights(xs, x), data_shards)
    return out


def rs_decode(indices: list[int], shards: np.ndarray, k: int) -> np.ndarray:
    """Rebuild the k data shards from received shards (row i of `shards` is code symbol indices[i])."""
    first = {}
    for pos, idx in enumerate(indices):
        first.setdefault(int(idx), pos)
    if len(first) < k:
        raise NotEnoughSymbols(f"only {len(first)} distinct symbols, need k = {k}")
    xs = sorted(first)[:k]
    known = shards[[first[x] for x in xs]]
    data = np.empty((k, shards.shape[1]), dtype=np.uint8)
    for t in range(k):
        data[t] = shards[first[t]] if t in first else GF256.lincomb(lagrange_weights(xs, t), known)
    return data


def buffer_to_shards(buf: bytes, k: int) -> np.ndarray:
    shard_len = -(-len(buf) // k)
    arr = np.zeros(k * shard_len, dtype=np.uint8)
    arr[: len(buf)] = np.frombuffer(buf, dtype=np.uint8)
    return arr.reshape(k, shard_len)


def byte_demo(rep: Report, rng: np.random.Generator) -> None:
    k, n, cell = 64, 128, 2048
    rep("")
    rep(f"=== Part 1b: GF(2^8) on a real buffer, blob-shaped: k = {k} data cells of {cell} bytes, n = {n} ===")
    buf = rng.bytes(k * cell)
    shards = buffer_to_shards(buf, k)
    code = rs_encode(shards, n)
    assert np.array_equal(code[:k], shards), "code must be systematic"
    keep = sorted(rng.choice(n, size=k, replace=False).tolist())
    lost_data = sum(1 for i in range(k) if i not in keep)
    rebuilt = rs_decode(keep, code[keep], k)
    ok = rebuilt.tobytes()[: len(buf)] == buf
    rep(f"Buffer {len(buf):,} bytes -> {n} cells ({n * cell:,} bytes). Kept a random half: {k} cells,"
        f" of which {k - lost_data} data and {len(keep) - (k - lost_data)} parity ({lost_data} data cells lost).")
    rep(f"Rebuilt buffer identical to original: {ok}")
    try:
        rs_decode(keep[:-1], code[keep[:-1]], k)
        rep("63 cells: decoded (unexpected!)")
    except NotEnoughSymbols as e:
        rep(f"With 63 cells the decoder refuses: {e}")

    rep("")
    rep("Speed of this Python/numpy toy (1 MiB buffer, n = 2k, decode from parity only = worst case):")
    rows = []
    mib = 1 << 20
    for kk in (16, 64, 128):
        sh = buffer_to_shards(rng.bytes(mib), kk)
        t0 = time.perf_counter()
        cw = rs_encode(sh, 2 * kk)
        t1 = time.perf_counter()
        par = list(range(kk, 2 * kk))
        back = rs_decode(par, cw[par], kk)
        t2 = time.perf_counter()
        assert np.array_equal(back, sh)
        rows.append([kk, f"{t1 - t0:.3f}", f"{1 / (t1 - t0):.1f}", f"{t2 - t1:.3f}", f"{1 / (t2 - t1):.1f}"])
    rep.table(["k", "encode s/MiB", "encode MiB/s", "decode s/MiB", "decode MiB/s"], rows)
    rep("(Timings are machine-dependent; SIMD libraries are orders of magnitude faster.)")


# ------------------------------------------------------------------ self-test
def selftest(seed: int) -> None:
    rng = np.random.default_rng(seed)
    # field axioms on random samples
    a = rng.integers(1, 256, 2000)
    b = rng.integers(0, 256, 2000)
    c = rng.integers(0, 256, 2000)
    assert all(GF256.mul(int(x), GF256.inv(int(x))) == 1 for x in range(1, 256))
    assert np.array_equal(GF256.mul_table[a, b ^ c], GF256.mul_table[a, b] ^ GF256.mul_table[a, c])
    assert GF256.mul(2, 128) == 0x1D  # x * x^7 = x^8 = x^4+x^3+x^2+1
    # hand example: known answers (checked by hand)
    r = hand_example(_Silent(), 17, (5, 11, 2))
    assert r["coeffs"] == [5, 5, 1], r["coeffs"]  # p(x) = 5 + 5x + x^2 mod 17 (solve by hand)
    assert r["code"] == [5, 11, 2, 12, 7, 4], r["code"]  # 29, 41, 55 mod 17
    assert r["recovered"] == {0: 5, 2: 2}
    assert len({tuple(x) for x in r["candidates"]}) == 17
    # GF(2^8) round trips with random erasures
    for k in (1, 2, 3, 5, 16, 64, 128):
        n = 2 * k
        data = rng.integers(0, 256, (k, 37), dtype=np.uint8)
        code = rs_encode(data, n)
        assert np.array_equal(code[:k], data)
        for _ in range(5):
            keep = rng.choice(n, size=k, replace=False).tolist()
            assert np.array_equal(rs_decode(keep, code[keep], k), data)
        # duplicates do not count, fewer than k distinct must fail
        dup = keep[:-1] + [keep[0]] if k > 1 else []
        try:
            rs_decode(dup, code[dup], k)
            raise AssertionError("decoded with k-1 distinct symbols")
        except NotEnoughSymbols:
            pass
    # n = 4k also works
    data = rng.integers(0, 256, (8, 5), dtype=np.uint8)
    code = rs_encode(data, 32)
    keep = rng.choice(32, size=8, replace=False).tolist()
    assert np.array_equal(rs_decode(keep, code[keep], 8), data)
    print("reed_solomon selftest: OK")


class _Silent(Report):
    def __init__(self) -> None:
        self.lines = []

    def __call__(self, text: str = "") -> None:
        self.lines.append(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(args.seed)
        return
    rep = Report()
    hand_example(rep)
    byte_demo(rep, np.random.default_rng(args.seed))
    rep.save("reed_solomon.txt")


if __name__ == "__main__":
    main()

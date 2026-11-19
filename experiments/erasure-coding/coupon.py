"""Part 2 - Why coding beats plain chunking: the coupon-collector effect.

Model
-----
A message is split into k pieces. A receiver gets pieces from many peers that do not coordinate, so
each arriving piece is an independent uniform random draw:
  (a) plain chunks: a draw is one of the k chunks; all k distinct chunks are needed;
  (b) Reed-Solomon n = 2k: a draw is one of the n code symbols; any k distinct ones are enough;
  (c) Reed-Solomon n = 4k: same with n = 4k;
  (d) RLNC over GF(2^8): every draw is a fresh random combination; k independent ones are enough;
  (e) RLNC over GF(2) for comparison.
We count arrivals until the message can be rebuilt. (a)-(c) are simulated by literally drawing
indices; (d)-(e) by real Gaussian elimination (rlnc.IncrementalDecoder) on random coefficient vectors.

Exact values: all five are a chain "state i -> i+1 with probability a_i", with
  a_i = (k-i)/k (plain), (n-i)/n (RS), 1 - q^(i-k) (RLNC),
so E[T] = sum_i 1/a_i:   plain k*H_k;  RS n*(H_n - H_{n-k});  RLNC sum_{j=1..k} 1/(1 - q^-j).
The exact 95th percentile is computed from the same chain by dynamic programming.

Simplifications: no bandwidth or timing; duplicates cost a full chunk each; peers are infinitely many
(draws with replacement); coefficient-vector overhead of RLNC is not counted.

Run:  python coupon.py [--seed 1] [--trials 2000] [--quick] [--selftest]
"""
from __future__ import annotations

import argparse

import numpy as np

from fields import GF2, GF256, Report
from rlnc import chunks_until_decodable

KS = [8, 16, 32, 64, 128]
SCHEMES = ["plain k-of-k", "RS n=2k", "RS n=4k", "RLNC GF(2^8)", "RLNC GF(2)"]


def advance_probs(scheme: str, k: int) -> np.ndarray:
    i = np.arange(k, dtype=float)
    if scheme == "plain k-of-k":
        return (k - i) / k
    if scheme.startswith("RS"):
        n = (2 if "2k" in scheme else 4) * k
        return (n - i) / n
    q = 256 if "2^8" in scheme else 2
    return 1 - q ** (i - k)


def exact_mean(scheme: str, k: int) -> float:
    return float(np.sum(1 / advance_probs(scheme, k)))


def exact_quantile(scheme: str, k: int, quantile: float = 0.95) -> int:
    """Smallest t with P(T <= t) >= quantile, by stepping the state distribution forward."""
    a = advance_probs(scheme, k)
    dist = np.zeros(k + 1)
    dist[0] = 1.0
    t = 0
    while dist[k] < quantile:
        moved = dist[:k] * a
        dist[:k] -= moved
        dist[1:] += moved
        t += 1
    return t


def draws_until_k_distinct(n: int, k: int, rng: np.random.Generator) -> int:
    """Draw uniform indices from range(n) until k distinct have been seen; return the number of draws."""
    length = int(2 * n * (np.log(n) + 2)) + 10
    while True:
        draws = rng.integers(0, n, size=length)
        _, first = np.unique(draws, return_index=True)
        if len(first) >= k:
            return int(np.sort(first)[k - 1]) + 1
        length *= 2  # rare: not enough draws, try again with a longer sequence


def simulate(scheme: str, k: int, trials: int, rng: np.random.Generator) -> np.ndarray:
    if scheme == "plain k-of-k":
        return np.array([draws_until_k_distinct(k, k, rng) for _ in range(trials)])
    if scheme.startswith("RS"):
        n = (2 if "2k" in scheme else 4) * k
        return np.array([draws_until_k_distinct(n, k, rng) for _ in range(trials)])
    field = GF256 if "2^8" in scheme else GF2
    return np.array([chunks_until_decodable(field, k, rng) for _ in range(trials)])


def run(rep: Report, trials: int, seed: int) -> None:
    rep(f"=== Part 2: pieces that must arrive before the message can be rebuilt ({trials} trials each) ===")
    rows = []
    for k in KS:
        for s_id, scheme in enumerate(SCHEMES):
            t = simulate(scheme, k, trials, np.random.default_rng([seed, s_id, k]))
            m = exact_mean(scheme, k)
            rows.append([k, scheme, f"{t.mean():.1f}", f"{m:.1f}", f"{np.percentile(t, 95):.0f}",
                         exact_quantile(scheme, k), f"{m / k:.3f}", f"{m - k:.3f}"])
    rep.table(["k", "scheme", "mean sim", "mean exact", "p95 sim", "p95 exact", "mean/k", "mean-k"], rows,
              "coupon.csv")
    rep("")
    rep("Large-k limits of mean/k: plain ~ ln k + 0.577; RS n=2k -> 2 ln 2 = 1.386; "
        "RS n=4k -> 4 ln(4/3) = 1.151;")
    rep("RLNC: mean - k -> sum_j 1/(q^j - 1) = 0.0039 for GF(2^8), 1.6067 for GF(2) (large k), almost independent of k.")


def selftest(seed: int) -> None:
    rng = np.random.default_rng(seed)
    # exact means against closed forms
    h = lambda m: sum(1 / j for j in range(1, m + 1))  # noqa: E731
    for k in KS:
        assert abs(exact_mean("plain k-of-k", k) - k * h(k)) < 1e-9
        assert abs(exact_mean("RS n=2k", k) - 2 * k * (h(2 * k) - h(k))) < 1e-9
        assert abs(exact_mean("RS n=4k", k) - 4 * k * (h(4 * k) - h(3 * k))) < 1e-9
    assert abs(exact_mean("plain k-of-k", 1) - 1) < 1e-12 and exact_quantile("plain k-of-k", 1) == 1
    # k = 2 plain: T = 1 + Geometric(1/2): P(T <= 3) = 0.75, P(T <= 6) = 0.96875
    assert exact_quantile("plain k-of-k", 2, 0.75) == 3 and exact_quantile("plain k-of-k", 2, 0.95) == 6
    # simulation agrees with the exact mean (5 standard errors)
    for scheme in SCHEMES:
        t = simulate(scheme, 16, 2000, rng)
        assert abs(t.mean() - exact_mean(scheme, 16)) < 5 * t.std() / np.sqrt(len(t)) + 0.01, scheme
        assert t.min() >= 16
    print("coupon selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--quick", action="store_true", help="300 trials")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(args.seed)
        return
    rep = Report()
    run(rep, 300 if args.quick else args.trials, args.seed)
    rep.save("coupon_quick.txt" if args.quick else "coupon.txt")


if __name__ == "__main__":
    main()

"""Part 4 - Data-availability sampling (DAS) probabilities, PeerDAS-shaped (EIP-7594 parameters).

Model
-----
The extended data has N = 128 columns; any 64 rebuild everything (Reed-Solomon, rate 1/2). A
publisher who wants the data to be unrecoverable must withhold at least 65 columns, so the most it
can publish is A = 63. A node samples s distinct columns uniformly at random and accepts if all its
samples are answered. It is fooled iff all s samples fall into the published 63:
    P_fool(s) = C(63, s) / C(128, s)      (hypergeometric; close to (63/128)^s ~ 0.49^s).

Network view: M nodes sample independently. If the attacker publishes one fixed set of 63 columns to
everybody (as happens when a column is gossiped on its subnet), the number of fooled nodes is
Binomial(M, P_fool). An attacker that knows which columns each node samples (in PeerDAS they follow
from the public node ID) may choose the 63 columns to fool as many as possible; we bound that from
below with a greedy attacker and from above with a union bound over all C(128, 63) sets.

Custody view: a node custodies c of 128 custody groups chosen from its node ID by the spec function
get_custody_groups (re-implemented below with hashlib). With 128 groups each group is one column.
We ask how many random peers are needed so that every column is held by at least one peer, exactly
by inclusion-exclusion and by simulation with random node IDs.

Simplifications: no timing, no partial answers, honest nodes always answer, node IDs uniform at
random, peers are a random sample of the network.

Run:  python das_sampling.py [--seed 1] [--quick] [--selftest]
"""
from __future__ import annotations

import argparse
import hashlib
import math
from fractions import Fraction

import numpy as np

from fields import Report

N_COLUMNS = 128
NEEDED = 64
MAX_PUBLISHED = NEEDED - 1  # 63: publishing one more makes the data recoverable


def p_fool(s: int, published: int = MAX_PUBLISHED, n: int = N_COLUMNS) -> float:
    return math.comb(published, s) / math.comb(n, s)


def min_samples(target: float) -> int:
    s = 1
    while p_fool(s) >= target:
        s += 1
    return s


def simulate_fool(s: int, trials: int, rng: np.random.Generator) -> float:
    """Columns 0..62 are published (WLOG); a node is fooled if all its s distinct samples are < 63."""
    fooled, done = 0, 0
    while done < trials:
        batch = min(20000, trials - done)
        samples = np.argsort(rng.random((batch, N_COLUMNS)), axis=1)[:, :s]
        fooled += int(np.all(samples < MAX_PUBLISHED, axis=1).sum())
        done += batch
    return fooled / trials


def sampling_table(rep: Report, trials: int, rng: np.random.Generator) -> None:
    rep("=== Part 4a: one node, s distinct samples out of 128, attacker publishes 63 (data unrecoverable) ===")
    rows = []
    for s in range(1, 21):
        sim = simulate_fool(s, trials, rng)
        rows.append([s, f"{p_fool(s):.3e}", f"{(MAX_PUBLISHED / N_COLUMNS) ** s:.3e}", f"{sim:.3e}",
                     f"{1 / p_fool(s):,.0f}"])
    rep.table(["s", "P(fooled) exact", "(63/128)^s", f"sim ({trials:,})", "1 in ..."], rows, "das_single_node.csv")
    rep("")
    for target in (1e-3, 1e-6, 1e-9):
        s = min_samples(target)
        rep(f"P(fooled) < {target:g} needs s >= {s} samples (P = {p_fool(s):.2e}; s-1 gives {p_fool(s - 1):.2e})")
    rep(f"Fulu SAMPLES_PER_SLOT = 8: P(fooled) = {p_fool(8):.2e} = 1 in {1 / p_fool(8):,.0f}")


def log_binom_tail(m: int, p: float) -> np.ndarray:
    """log P(Binomial(m, p) >= t) for t = 0..m."""
    t = np.arange(m + 1)
    lg = np.array([math.lgamma(i + 1) for i in range(m + 1)])
    log_pmf = lg[m] - lg - lg[::-1] + t * math.log(p) + (m - t) * math.log1p(-p)
    return np.logaddexp.accumulate(log_pmf[::-1])[::-1]


def union_bound_max_fooled(m: int, s: int, eps: float = 1e-6) -> int:
    """Smallest t such that P(some 63-column set fools >= t of the m nodes) <= eps (union bound)."""
    log_sets = math.lgamma(N_COLUMNS + 1) - math.lgamma(MAX_PUBLISHED + 1) - math.lgamma(N_COLUMNS - MAX_PUBLISHED + 1)
    tail = log_binom_tail(m, p_fool(s))
    ok = np.flatnonzero(log_sets + tail <= math.log(eps))
    return int(ok[0])


def greedy_attack(samples: np.ndarray) -> tuple[int, int]:
    """samples: (M, 128) bool. The attacker repeatedly satisfies the node that needs the fewest new
    columns, as long as it stays at <= 63 released columns. Returns (#fooled nodes, #released columns)."""
    released = np.zeros(N_COLUMNS, dtype=bool)
    while True:
        missing = (samples & ~released).sum(axis=1)
        room = MAX_PUBLISHED - int(released.sum())
        candidates = np.flatnonzero((missing > 0) & (missing <= room))
        if candidates.size == 0:
            break
        best = candidates[np.argmin(missing[candidates])]
        released |= samples[best]
    fooled = int(((samples & ~released).sum(axis=1) == 0).sum())
    return fooled, int(released.sum())


def random_sample_matrix(m: int, s: int, rng: np.random.Generator) -> np.ndarray:
    cols = np.argsort(rng.random((m, N_COLUMNS)), axis=1)[:, :s]
    mat = np.zeros((m, N_COLUMNS), dtype=bool)
    np.put_along_axis(mat, cols, True, axis=1)
    return mat


def network_table(rep: Report, rng: np.random.Generator, m: int = 10_000) -> None:
    rep("")
    rep(f"=== Part 4b: network view, M = {m:,} nodes, attacker never releases more than 63 columns ===")
    rows = []
    for s in (2, 4, 8, 12, 16):
        greedy, used = greedy_attack(random_sample_matrix(m, s, rng))
        rows.append([s, f"{m * p_fool(s):.1f}", greedy, union_bound_max_fooled(m, s),
                     f"{100 * union_bound_max_fooled(m, s) / m:.2f}%"])
    rep.table(["s", "fixed set: mean fooled", "greedy targeted: fooled", "upper bound (p<1e-6)", "bound as % of M"],
              rows, "das_network.csv")
    rep("")
    rep("Columns the attacker must publish (to everyone) so that a given fraction of nodes is fooled on average:")
    rows = []
    for s in (2, 4, 8, 16):
        row = [s]
        for frac in (0.01, 0.10, 0.50, 0.90):
            a = next(a for a in range(s, N_COLUMNS + 1) if p_fool(s, a) >= frac)
            row.append(f"{a}{' (recoverable)' if a >= NEEDED else ''}")
        rows.append(row)
    rep.table(["s", "1% fooled", "10% fooled", "50% fooled", "90% fooled"], rows)


# ------------------------------------------------------------------ custody
def get_custody_groups(node_id: int, custody_group_count: int, groups: int = N_COLUMNS) -> list[int]:
    """Re-implementation of Fulu das-core get_custody_groups (sha256 of the little-endian uint256 id)."""
    if custody_group_count == groups:
        return list(range(groups))
    current, out = node_id, []
    while len(out) < custody_group_count:
        digest = hashlib.sha256(current.to_bytes(32, "little")).digest()
        g = int.from_bytes(digest[:8], "little") % groups
        if g not in out:
            out.append(g)
        current = 0 if current == 2**256 - 1 else current + 1
    return sorted(out)


def p_all_covered(c: int, peers: int, n: int = N_COLUMNS) -> float:
    """Exact P(every one of n columns is custodied by >= 1 of `peers` peers, each with a uniform c-subset)."""
    den = math.comb(n, c) ** peers
    num = sum((-1) ** j * math.comb(n, j) * math.comb(n - j, c) ** peers for j in range(0, n - c + 1))
    return float(Fraction(num, den))


def peers_needed(c: int, target: float = 0.99) -> int:
    lo, hi = 1, 1
    while p_all_covered(c, hi) < target:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if p_all_covered(c, mid) >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


def simulate_cover(c: int, peers: int, trials: int, rng: np.random.Generator) -> float:
    ok = 0
    for _ in range(trials):
        covered = set()
        for _ in range(peers):
            node_id = int.from_bytes(rng.bytes(32), "little")
            covered.update(get_custody_groups(node_id, c))
        ok += len(covered) == N_COLUMNS
    return ok / trials


def custody_table(rep: Report, trials: int, rng: np.random.Generator) -> None:
    rep("")
    rep("=== Part 4c: custody - peers needed so that all 128 columns are held by >= 1 peer ===")
    rows = []
    for c in (4, 8, 16, 64):
        m = peers_needed(c)
        sim = simulate_cover(c, m, trials, rng)
        rows.append([c, m, f"{p_all_covered(c, m):.4f}", f"{p_all_covered(c, m - 1):.4f}", f"{sim:.3f}",
                     f"{p_all_covered(c, 100):.4g}",
                     f"{128 / c * (math.log(128) + 4.6):.0f}"])
    rep.table(["c", "peers for 99%", "P at that", "P one fewer", f"sim ({trials})", "P with 100 peers",
               "rule of thumb"], rows, "das_custody.csv")
    rep("rule of thumb: (128/c) * (ln 128 + ln 100) - the coupon-collector estimate for a 1% miss chance.")


def selftest(seed: int) -> None:
    rng = np.random.default_rng(seed)
    assert abs(p_fool(1) - 63 / 128) < 1e-15
    assert abs(p_fool(2) - (63 * 62) / (128 * 127)) < 1e-15
    assert p_fool(64) == 0.0
    for s in (1, 2, 3, 5):
        sim = simulate_fool(s, 100_000, rng)
        sd = math.sqrt(p_fool(s) * (1 - p_fool(s)) / 100_000)
        assert abs(sim - p_fool(s)) < 5 * sd, (s, sim, p_fool(s))
    # inclusion-exclusion: trivial cases and simulation
    assert p_all_covered(128, 1) == 1.0 and p_all_covered(4, 31) == 0.0
    assert abs(p_all_covered(64, 2) - 1 / math.comb(128, 64)) < 1e-30  # second peer must take the complement
    sim = simulate_cover(16, 40, 400, rng)
    exact = p_all_covered(16, 40)
    assert abs(sim - exact) < 5 * math.sqrt(exact * (1 - exact) / 400) + 0.01, (sim, exact)
    # custody function: distinct, sorted, stable prefix property (more custody extends the list)
    g4 = get_custody_groups(12345, 4)
    g8 = get_custody_groups(12345, 8)
    assert len(set(g8)) == 8 and set(g4) <= set(g8) and g8 == sorted(g8)
    # greedy attacker never exceeds 63 columns; union bound is above the fixed-set mean
    mat = random_sample_matrix(2000, 8, rng)
    fooled, used = greedy_attack(mat)
    assert used <= MAX_PUBLISHED and fooled >= 1
    assert union_bound_max_fooled(2000, 8) > 2000 * p_fool(8)
    print("das_sampling selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(args.seed)
        return
    rng = np.random.default_rng(args.seed)
    rep = Report()
    sampling_table(rep, 20_000 if args.quick else 200_000, rng)
    network_table(rep, rng)
    custody_table(rep, 100 if args.quick else 1000, rng)
    rep.save("das_sampling_quick.txt" if args.quick else "das_sampling.txt")


if __name__ == "__main__":
    main()

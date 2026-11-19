"""Part 3 - Random linear network coding (RLNC) over GF(2^8) and GF(2).

Model
-----
The message is cut into k chunks (rows of a k x L byte matrix D). A coded chunk is a random
coefficient vector c (k field elements, uniform, the zero vector allowed) plus the payload c . D.
A receiver keeps the coefficient vectors it has seen in reduced row-echelon form (Gaussian
elimination, done incrementally as chunks arrive). A chunk is "innovative" if it raises the rank.
At rank k the payload part of the echelon form IS the message.

Re-coding: a relay that holds only r < k coded chunks cannot decode, but it can send a fresh random
combination of what it holds. Its coefficient vector is the same combination of its stored vectors,
so receivers can use it exactly like a chunk from the source. A Reed-Solomon relay holding r < k
symbols can only forward copies of those r symbols.

GF(2): coefficients are bits; a payload byte holds 8 independent GF(2) symbols, so "c * payload" is
"payload if c = 1 else 0" and addition is XOR (see fields.py).

Simplifications: coefficient vectors are sent in full (k bytes or k bits per chunk) and not counted
as overhead below; no generations/sparse codes; Python/numpy, not SIMD.

Run:  python rlnc.py [--seed 1] [--trials 2000] [--quick] [--selftest]
"""
from __future__ import annotations

import argparse
import time

import numpy as np

from fields import GF2, GF256, BinaryField, Report


class IncrementalDecoder:
    """Keeps received rows [coefficients | payload] in reduced row-echelon form."""

    def __init__(self, field: BinaryField, k: int, payload_len: int = 0) -> None:
        self.field, self.k = field, k
        self.rows = np.zeros((k, k + payload_len), dtype=np.uint8)
        self.pivots: list[int] = []

    @property
    def rank(self) -> int:
        return len(self.pivots)

    def add(self, coeffs: np.ndarray, payload: np.ndarray | None = None) -> bool:
        """Insert one coded chunk. Returns True if it was innovative (rank went up)."""
        if self.rank == self.k:
            return False
        v = coeffs.astype(np.uint8) if payload is None else np.concatenate([coeffs, payload]).astype(np.uint8)
        r = self.rank
        if r:
            # every stored row has a 1 in its own pivot column and 0 in the other pivot columns,
            # so subtracting v[pivot_j] * row_j for all j at once clears all pivot columns of v
            v ^= self.field.lincomb(v[self.pivots], self.rows[:r])
        nonzero = np.flatnonzero(v[: self.k])
        if nonzero.size == 0:
            return False
        p = int(nonzero[0])
        v = self.field.scale(np.uint8(self.field.inv(int(v[p]))), v)
        if r:
            # clear the new pivot column from the existing rows
            self.rows[:r] ^= self.field.scale(self.rows[:r, p][:, None], v[None, :])
        self.rows[r] = v
        self.pivots.append(p)
        return True

    def message(self) -> np.ndarray:
        assert self.rank == self.k, "not decodable yet"
        order = np.argsort(self.pivots)
        return self.rows[order, self.k:]


def encode_chunk(field: BinaryField, data: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    coeffs = field.random_elements(rng, data.shape[0])
    return coeffs, field.lincomb(coeffs, data)


def recode(field: BinaryField, held_coeffs: np.ndarray, held_payloads: np.ndarray,
           rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """A relay mixes the r chunks it holds into a new one, without decoding."""
    beta = field.random_elements(rng, held_coeffs.shape[0])
    return field.lincomb(beta, held_coeffs), field.lincomb(beta, held_payloads)


def chunks_until_decodable(field: BinaryField, k: int, rng: np.random.Generator) -> int:
    """Count fresh random coefficient vectors until rank k (payload irrelevant for the count)."""
    dec = IncrementalDecoder(field, k)
    count = 0
    while dec.rank < k:
        dec.add(field.random_elements(rng, k))
        count += 1
    return count


# ------------------------------------------------------------------ exact formulas
def prob_full_rank(q: int, k: int) -> float:
    """P(k uniform random vectors in GF(q)^k are independent) = prod_{j=1..k} (1 - q^-j)."""
    return float(np.prod([1 - q ** (-j) for j in range(1, k + 1)]))


def expected_chunks(q: int, k: int) -> float:
    """At rank i a fresh random vector is innovative with prob 1 - q^(i-k); sum of geometric means."""
    return sum(1 / (1 - q ** (-j)) for j in range(1, k + 1))


# ------------------------------------------------------------------ experiments
def decodability_table(rep: Report, trials: int, seed: int, ks: list[int]) -> None:
    rep("=== Part 3a: are k random combinations already decodable? ===")
    rows = []
    for field in (GF2, GF256):
        for k in ks:
            rng = np.random.default_rng([seed, field.q, k])
            counts = np.array([chunks_until_decodable(field, k, rng) for _ in range(trials)])
            extra = counts - k
            rows.append([field.name, k, trials, f"{np.mean(extra == 0):.4f}", f"{prob_full_rank(field.q, k):.4f}",
                         f"{extra.mean():.3f}", f"{expected_chunks(field.q, k) - k:.3f}",
                         f"{np.mean(extra >= 3):.4f}", int(extra.max())])
    rep.table(["field", "k", "trials", "P(dec@k) sim", "exact", "mean extra sim", "exact",
               "P(extra>=3) sim", "max extra"], rows, "rlnc_decodability.csv")


def roundtrip_demo(rep: Report, seed: int) -> None:
    rng = np.random.default_rng([seed, 7])
    k, size = 16, 4096
    data = rng.integers(0, 256, (k, size // k), dtype=np.uint8)
    rep("")
    rep(f"Round trip: {size} random bytes, k = {k} chunks of {size // k} bytes")
    for field in (GF256, GF2):
        dec = IncrementalDecoder(field, k, data.shape[1])
        sent = 0
        while dec.rank < k:
            dec.add(*encode_chunk(field, data, rng))
            sent += 1
        rep(f"  {field.name}: decoded after {sent} chunks, payload identical: {np.array_equal(dec.message(), data)}")


def relay_scenario(rep: Report, trials: int, seed: int, k: int = 16, relays: int = 4, r: int = 6,
                   max_pulls: int = 400) -> None:
    """Source sends r chunks to each of `relays` relays and goes offline. A receiver then pulls one
    chunk at a time from a uniformly random relay until it can decode (or gives up)."""
    rep("")
    rep(f"=== Part 3b: relays that hold r = {r} < k = {k} chunks; {relays} relays, source offline ===")
    schemes = ["RS n=2k, relay forwards stored symbol", "RLNC, relay forwards stored chunk",
               "RLNC, relay RE-CODES (fresh mix)"]
    stats = {s: {"decodable": 0, "pulls": [], "useful": 0, "total": 0} for s in schemes}
    rng = np.random.default_rng([seed, 99, relays])
    for _ in range(trials):
        # Reed-Solomon: each relay got r distinct random symbols out of n = 2k
        held_rs = [rng.choice(2 * k, size=r, replace=False) for _ in range(relays)]
        # RLNC: each relay got r random combinations (coefficients only; payload follows the same algebra)
        held_lc = [GF256.random_elements(rng, (r, k)) for _ in range(relays)]
        for s in schemes:
            dec = IncrementalDecoder(GF256, k) if "RLNC" in s else None
            seen: set[int] = set()
            pulls = 0
            done = False
            while pulls < max_pulls and not done:
                j = rng.integers(relays)
                pulls += 1
                if s.startswith("RS"):
                    sym = int(held_rs[j][rng.integers(r)])
                    useful = sym not in seen
                    seen.add(sym)
                    done = len(seen) >= k
                else:
                    if "RE-CODES" in s:
                        vec = GF256.lincomb(GF256.random_elements(rng, r), held_lc[j])
                    else:
                        vec = held_lc[j][rng.integers(r)]
                    useful = dec.add(vec)
                    done = dec.rank == k
                stats[s]["useful"] += useful
                stats[s]["total"] += 1
            if done:
                stats[s]["decodable"] += 1
                stats[s]["pulls"].append(pulls)
    rows = []
    for s in schemes:
        st = stats[s]
        mean = f"{np.mean(st['pulls']):.1f}" if st["pulls"] else "-"
        p95 = f"{np.percentile(st['pulls'], 95):.0f}" if st["pulls"] else "-"
        rows.append([s, f"{st['decodable'] / trials:.3f}", mean, p95])
    rep.table(["scheme", "P(decode)", "mean pulls", "p95 pulls"], rows, "rlnc_relays.csv")
    rep(f"(pulls counted only for trials that decoded within {max_pulls} pulls; {trials} trials)")

    if relays != 4:
        return
    # tiny printed example of re-coding
    rng = np.random.default_rng([seed, 5])
    held = GF256.random_elements(rng, (3, 6))
    new = GF256.lincomb(np.array([7, 1, 200], dtype=np.uint8), held)
    rep("")
    rep("Example (k = 6, relay holds r = 3 coefficient vectors, hex):")
    for i, row in enumerate(held):
        rep(f"  held[{i}] = {' '.join(f'{b:02x}' for b in row)}")
    rep(f"  new = 07*held[0] + 01*held[1] + c8*held[2] = {' '.join(f'{b:02x}' for b in new)}")


def timing(rep: Report, seed: int, k: int = 32) -> None:
    rep("")
    rep(f"=== Part 3c: speed of this Python/numpy toy, 1 MiB message, k = {k} ===")
    rng = np.random.default_rng([seed, 3])
    mib = 1 << 20
    data = rng.integers(0, 256, (k, mib // k), dtype=np.uint8)
    rows = []
    for field in (GF256, GF2):
        t0 = time.perf_counter()
        chunks = [encode_chunk(field, data, rng) for _ in range(k + 8)]
        t1 = time.perf_counter()
        dec = IncrementalDecoder(field, k, data.shape[1])
        for c, p in chunks:
            dec.add(c, p)
            if dec.rank == k:
                break
        t2 = time.perf_counter()
        assert np.array_equal(dec.message(), data)
        enc_s = (t1 - t0) / (k + 8) * k  # time to produce k coded chunks = 1 MiB of coded data
        rows.append([field.name, f"{enc_s:.3f}", f"{1 / enc_s:.1f}", f"{t2 - t1:.3f}", f"{1 / (t2 - t1):.1f}"])
    rep.table(["field", "encode s/MiB", "encode MiB/s", "decode s/MiB", "decode MiB/s"], rows)
    rep("(Machine-dependent. Real SIMD implementations are orders of magnitude faster.)")


# ------------------------------------------------------------------ self-test
def selftest(seed: int) -> None:
    rng = np.random.default_rng(seed)
    for field in (GF2, GF256):
        for k in (1, 4, 16, 40):
            data = rng.integers(0, 256, (k, 50), dtype=np.uint8)
            dec = IncrementalDecoder(field, k, 50)
            while dec.rank < k:
                dec.add(*encode_chunk(field, data, rng))
            assert np.array_equal(dec.message(), data), (field.name, k)
            # rank check: at full rank the coefficient part of the echelon form must be the identity
            assert np.array_equal(dec.rows[np.argsort(dec.pivots), :k], np.eye(k, dtype=np.uint8))
        # duplicates and zero vector are not innovative
        dec = IncrementalDecoder(field, 5)
        v = np.array([1, 0, 1, 1, 0], dtype=np.uint8)
        assert dec.add(v) and not dec.add(v.copy()) and not dec.add(np.zeros(5, np.uint8))
        assert dec.rank == 1
    # recoded chunks decode correctly and never exceed the relay's rank
    k, r = 12, 5
    data = rng.integers(0, 256, (k, 30), dtype=np.uint8)
    for field in (GF2, GF256):
        relays = []
        for _ in range(4):
            cs = [encode_chunk(field, data, rng) for _ in range(r)]
            relays.append((np.array([c for c, _ in cs]), np.array([p for _, p in cs])))
        only_one = IncrementalDecoder(field, k)
        for _ in range(50):
            only_one.add(recode(field, *relays[0], rng)[0])
        assert only_one.rank <= r
        dec = IncrementalDecoder(field, k, 30)
        for _ in range(500):
            if dec.rank == k:
                break
            dec.add(*recode(field, *relays[rng.integers(4)], rng))
        assert dec.rank == k and np.array_equal(dec.message(), data), field.name
    # simulation vs exact formula (loose bounds)
    for field, k in ((GF2, 16), (GF256, 16)):
        counts = np.array([chunks_until_decodable(field, k, rng) for _ in range(3000)])
        assert abs(np.mean(counts == k) - prob_full_rank(field.q, k)) < 0.03
        assert abs(counts.mean() - expected_chunks(field.q, k)) < 0.1
    assert abs(prob_full_rank(2, 64) - 0.288788) < 1e-5
    print("rlnc selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--quick", action="store_true", help="fewer trials")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(args.seed)
        return
    trials = 300 if args.quick else args.trials
    rep = Report()
    decodability_table(rep, trials, args.seed, [8, 16, 32, 64])
    roundtrip_demo(rep, args.seed)
    for relays in (3, 4):
        relay_scenario(rep, trials // 2, args.seed, relays=relays)
    timing(rep, args.seed)
    rep.save("rlnc_quick.txt" if args.quick else "rlnc.txt")


if __name__ == "__main__":
    main()

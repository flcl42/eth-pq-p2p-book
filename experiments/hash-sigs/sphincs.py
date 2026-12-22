"""Stateless hash-based signatures: FORS, a SPHINCS-like hypertree, and the arithmetic of SLH-DSA (FIPS 205).

Five parts, each printing titled tables:
  1. Why a random leaf is not enough: a stateless signer that picks a random leaf of a Merkle tree of one-time keys
     reuses a leaf with the birthday probability.  Exact expression 1 - prod_{i<q}(1 - i/2^h), checked by simulation.
  2. FORS, the few-time signature of SPHINCS+ / SLH-DSA: k trees of height a over secrets derived from a seed.
     Key generation, signing, verification, counted hash calls; then the "few-time" property: an attacker who has
     seen q signatures from one FORS key tries messages until all k indices were already revealed (TOY parameters).
  3. A small SPHINCS-like scheme end to end: FORS at the bottom, d layers of Merkle trees of height h' over
     Winternitz keys, the FORS instance chosen by a digest of (R, public key, message), everything derived from one
     seed, no state.  Run with a TOY shape and with the shape of SLH-DSA-128s.
  4. Where the bytes of SLH-DSA come from: a size calculator, checked against all 12 FIPS 205 sets and other
     published sets.
  5. Security against the number of signatures q: the formula of SPHINCS+ v3.1 Section 9, evaluated in log space,
     also for leanSPHINCS at 160 bits (5h, 5i: its real load, 2^20 or 2^30 FORS instances, and the landing condition).

Model and simplifications against FIPS 205 (SLH-DSA), on purpose:
  * One primitive: SHA-256 (hashlib) truncated to n bytes, counted by common.H.  FIPS 205 instantiates F, H, T_l,
    PRF, PRF_msg and H_msg separately with SHAKE256, or with SHA-256 / SHA-512, MGF1 and HMAC.
  * Addresses: every tree and chain hash starts with a 22-byte address laid out like FIPS 205's compressed ADRSc
    (layer 1 B, tree 8 B, type 1 B, key pair 4 B, chain or height 4 B, hash or index 4 B; same 7 type numbers).
    There is NO PK.seed in any hash and no padding block, so nothing protects against multi-key attacks.
  * WOTS: the chain lengths len1, len2 are FIPS 205's (wots.Params, lg_w = 4 by default); the checksum is not
    shifted as in line 6 of FIPS 205's wots_sign; the public key is one hash of all chain ends (FIPS 205: T_len, same idea).
  * Keys: the private key is ONE 32-byte seed; SK.prf is a hash of it (FIPS 205: SK.seed, SK.prf, PK.seed are three
    independent random values, 4n bytes with PK.root).  The public key is the n-byte root only (FIPS 205: 2n bytes).
  * Signing is deterministic only (FIPS 205's default is hedged); no context string, no pre-hash variant.
  * H_msg: SHA-256 of (counter, R, root, message), as many blocks as needed, then exactly k*a + h bits are used
    (FIPS 205 takes whole bytes: m = ceil(ka/8) + ceil((h-h')/8) + ceil(h'/8) bytes).
  * Key generation builds only the top tree, signing rebuilds the d trees on the path and the k FORS trees, as
    FIPS 205 does without caching.  Counts are exact for THIS code.  FIPS 205 builds the same trees, so its key
    generation count is the same (2^h' WOTS keys + 2^h' - 1 nodes); its signing count differs by a few calls
    (it builds 2^h' - 1 WOTS keys per layer and walks the signing key's chains in wots_sign and pkFromSig, while
    this code builds all 2^h' keys and picks the signature on the way; we also spend one call deriving SK.prf).
TEACHING TOY ONLY: not constant-time, not side-channel or fault protected, not interoperable with FIPS 205, not
reviewed.  Never use it to protect anything.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import math
import random
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

import wots
from common import H, digest_int, hash_calls, reset_calls, table, tee, to_digits, u32

LN2 = math.log(2)


def p2(x: int) -> str:
    return f"2^{x}"


def short_e(x: float) -> str:
    """1.5e+06 -> 1.5e6 (narrow table cells)."""
    m, e = f"{x:.1e}".split("e")
    return f"{m}e{int(e)}"


# =================================================================================================================
# Part 1. Why a random leaf is not enough: the exact birthday probability
# =================================================================================================================
_BERNOULLI: list[Fraction] = []


def bernoulli(m: int) -> list[Fraction]:
    """Bernoulli numbers B_0..B_m (with B_1 = -1/2), exact fractions, from sum_{i<=j} C(j+1, i) B_i = 0."""
    while len(_BERNOULLI) <= m:
        j = len(_BERNOULLI)
        _BERNOULLI.append(Fraction(1) if j == 0 else
                          -sum(math.comb(j + 1, i) * _BERNOULLI[i] for i in range(j)) / (j + 1))
    return _BERNOULLI[:m + 1]


def power_sum(m: int, q: int) -> Fraction:
    """sum_{i=0}^{q-1} i^m, exactly (Faulhaber's formula; an integer, returned as a Fraction)."""
    B = bernoulli(m)
    return sum(math.comb(m + 1, j) * B[j] * q ** (m + 1 - j) for j in range(m + 1)) / (m + 1)


def ln_all_distinct(q: int, N: int) -> float:
    """ln P(q leaves drawn uniformly from N are all different) = sum_{i<q} ln(1 - i/N): the EXACT birthday
    expression, evaluated three ways depending on size (no q^2/2N approximation anywhere):
      q > N           pigeonhole: probability 0 -> -inf.
      q <= 2^16       the sum itself, term by term (log1p keeps tiny i/N exact), added with math.fsum.
      q/N <= 2^-8     ln(1-x) = -sum_m x^m/m, and sum_{i<q} i^m is an exact integer (Faulhaber), so every term of
                      the series is an exact fraction; each term is at most q/N <= 2^-8 times the previous one,
                      and we stop when a term is below 2^-80 of the running sum.
      otherwise       ln(N! / ((N-q)! N^q)) with lgamma: only reached when q > 2^16 and q > N/256, i.e. when
                      ln P <= -2^24 or so; it only fixes the exponent x in '1 - 2^-x'."""
    if q > N:
        return -math.inf
    if q <= 2 ** 16:
        return math.fsum(math.log1p(-i / N) for i in range(q))
    if q * 2 ** 8 <= N:
        total = Fraction(0)
        for m in range(1, 80):
            term = power_sum(m, q) / (m * Fraction(N) ** m)
            total += term
            if term * 2 ** 80 < total:
                break
        return -float(total)
    return math.lgamma(N + 1) - math.lgamma(N - q + 1) - q * math.log(N)


def collision_probability(q: int, N: int) -> float:
    return 1.0 if q > N else -math.expm1(ln_all_distinct(q, N))


def fmt_collision(q: int, N: int) -> str:
    if q > N:
        return "1 (q>N)"
    ln_none = ln_all_distinct(q, N)
    p = -math.expm1(ln_none)
    if p < 1e-3:
        return f"2^{math.log2(p):.1f}"
    if p <= 0.999:
        return f"{p:.3f}"
    x = -ln_none / LN2                      # 1 - p = 2^-x
    return f"1-2^-{x:.0f}" if x < 1e4 else f"1-2^-{short_e(x)}"


def birthday_rows(heights: list[int], log_qs: list[int]) -> list[list]:
    return [[p2(lq)] + [fmt_collision(2 ** lq, 2 ** h) for h in heights] for lq in log_qs]


def approximation_rows(cases: list[tuple[int, int]]) -> list[list]:
    rows = []
    for h, lq in cases:
        q, N = 2 ** lq, 2 ** h
        exact = collision_probability(q, N)
        x = q * (q - 1) / (2 * N)
        rows.append([h, p2(lq), f"{exact:.6g}", f"{-math.expm1(-x):.6g}", f"{x:.6g}"])
    return rows


def simulate_random_leaves(h: int, qs: list[int], runs: int, seed: int) -> list[list]:
    """Stateless signer picking uniform random leaves of a toy tree of 2^h leaves: share of runs with a reuse."""
    rng = random.Random(seed)
    N, rows = 2 ** h, []
    for q in qs:
        hits = sum(1 for _ in range(runs) if len({rng.randrange(N) for _ in range(q)}) < q)
        p = collision_probability(q, N)
        sd = math.sqrt(p * (1 - p) / runs)
        rows.append([q, runs, f"{hits / runs:.4f}", f"{p:.4f}", f"{(hits / runs - p) / sd:+.1f}"])
    return rows


# =================================================================================================================
# Addresses (simplified FIPS 205 ADRSc) and the WOTS / Merkle building blocks
# =================================================================================================================
WOTS_HASH, WOTS_PK, TREE, FORS_TREE, FORS_ROOTS, WOTS_PRF, FORS_PRF = range(7)   # FIPS 205 Section 4.2 types


def adrs(layer: int, tree: int, kind: int, keypair: int = 0, word1: int = 0, word2: int = 0) -> bytes:
    """22 bytes laid out like FIPS 205's compressed address ADRSc: layer (1), tree (8), type (1), key pair (4),
    chain address or tree height (4), hash address or tree index (4).  Every hash input starts with one, so no two
    hash calls in one key share an input (but there is no PK.seed: different keys are not separated)."""
    return bytes([layer]) + tree.to_bytes(8, "big") + bytes([kind]) + u32(keypair) + u32(word1) + u32(word2)


def wots_params(n: int, lg_w: int) -> wots.Params:
    """wots.Params gives FIPS 205's len1 = ceil(8n/lg_w) and len2 (its loop is FIPS 205 Algorithm 1)."""
    return wots.Params(w=lg_w, n=n, bits=8 * n)


def wots_digits(p: wots.Params, value: bytes) -> list[int]:
    """Base-w digits of an n-byte value (most significant first) followed by the checksum digits."""
    d = to_digits(int.from_bytes(value, "big"), p.len1, p.w)
    return d + to_digits(sum(p.base - 1 - x for x in d), p.len2, p.w)


def wots_leaf(p: wots.Params, seed: bytes, layer: int, tree: int, leaf: int, digits: list[int] | None = None):
    """WOTS public key of key pair `leaf` of XMSS tree (layer, tree): len PRF calls, len*(w-1) chain steps and one
    compression, len*w + 1 hash calls.  If `digits` is given, the chain values at those positions are collected on
    the way: that IS the WOTS signature, so signing costs no extra hashes.  Returns (pk, signature or None)."""
    ends, sig = [], []
    for i in range(p.L):
        x = H(b"PRF", seed, adrs(layer, tree, WOTS_PRF, leaf, i), n=p.n)
        base = adrs(layer, tree, WOTS_HASH, leaf, i)[:-4]
        for pos in range(p.base - 1):
            if digits is not None and pos == digits[i]:
                sig.append(x)
            x = H(base, u32(pos), x, n=p.n)
        if digits is not None and digits[i] == p.base - 1:
            sig.append(x)
        ends.append(x)
    return H(adrs(layer, tree, WOTS_PK, leaf), *ends, n=p.n), (sig if digits is not None else None)


def wots_pk_from_sig(p: wots.Params, sig: list[bytes], digits: list[int], layer: int, tree: int, leaf: int) -> bytes:
    """Walk each chain from its signed position to the end (w-1-d_i steps), then compress."""
    ends = []
    for i, (x, d) in enumerate(zip(sig, digits)):
        base = adrs(layer, tree, WOTS_HASH, leaf, i)[:-4]
        for pos in range(d, p.base - 1):
            x = H(base, u32(pos), x, n=p.n)
        ends.append(x)
    return H(adrs(layer, tree, WOTS_PK, leaf), *ends, n=p.n)


def merkle_levels(leaves: list[bytes], node_hash) -> list[list[bytes]]:
    levels = [leaves]
    while len(levels[-1]) > 1:
        lv, z = levels[-1], len(levels)
        levels.append([node_hash(z, j, lv[2 * j], lv[2 * j + 1]) for j in range(len(lv) // 2)])
    return levels


def auth_path(levels: list[list[bytes]], i: int) -> list[bytes]:
    return [levels[z][(i >> z) ^ 1] for z in range(len(levels) - 1)]


def climb(x: bytes, i: int, path: list[bytes], node_hash) -> bytes:
    """Root from a leaf value, its index and its authentication path (one hash per level)."""
    for z, sib in enumerate(path):
        j = i >> z
        x = node_hash(z + 1, j >> 1, sib, x) if j & 1 else node_hash(z + 1, j >> 1, x, sib)
    return x


# =================================================================================================================
# Part 2. FORS: Forest Of Random Subsets
# =================================================================================================================
@dataclass(frozen=True)
class ForsParams:
    k: int          # number of trees
    a: int          # height of each tree; t = 2^a leaves
    n: int = 16     # bytes per hash value

    @property
    def t(self) -> int:
        return 1 << self.a

    @property
    def sig_bytes(self) -> int:
        return self.k * (self.a + 1) * self.n


def fors_indices(p: ForsParams, md: int) -> list[int]:
    """Cut the k*a-bit message digest into k indices of a bits: one leaf per tree."""
    return to_digits(md, p.k, p.a)


def fors_node_hash(p: ForsParams, tree: int, kp: int, i: int):
    """Node hash of FORS tree i: the address carries the height z and a global index i*2^(a-z) + j (FIPS 205)."""
    return lambda z, j, left, right: H(adrs(0, tree, FORS_TREE, kp, z, (i << (p.a - z)) + j), left, right, n=p.n)


def fors_secret(p: ForsParams, seed: bytes, tree: int, kp: int, g: int) -> bytes:
    return H(b"PRF", seed, adrs(0, tree, FORS_PRF, kp, 0, g), n=p.n)


def fors_leaf(p: ForsParams, tree: int, kp: int, g: int, secret: bytes) -> bytes:
    return H(adrs(0, tree, FORS_TREE, kp, 0, g), secret, n=p.n)


def fors_build(p: ForsParams, seed: bytes, tree: int, kp: int, i: int):
    """Secrets and Merkle levels of FORS tree i of instance (tree, kp): t PRF + t leaf hashes + (t-1) nodes."""
    secrets = [fors_secret(p, seed, tree, kp, i * p.t + j) for j in range(p.t)]
    leaves = [fors_leaf(p, tree, kp, i * p.t + j, s) for j, s in enumerate(secrets)]
    return secrets, merkle_levels(leaves, fors_node_hash(p, tree, kp, i))


def fors_compress(p: ForsParams, tree: int, kp: int, roots: list[bytes]) -> bytes:
    return H(adrs(0, tree, FORS_ROOTS, kp), *roots, n=p.n)


def fors_keygen(p: ForsParams, seed: bytes, tree: int = 0, kp: int = 0) -> bytes:
    """FORS public key = one hash of the k roots: k*(3t - 1) + 1 hash calls."""
    return fors_compress(p, tree, kp, [fors_build(p, seed, tree, kp, i)[1][-1][0] for i in range(p.k)])


def fors_sign(p: ForsParams, seed: bytes, md: int, tree: int = 0, kp: int = 0):
    """Reveal in tree i the secret at index i of the digest plus its a-node path.  Returns (signature, public key):
    the signature is k pairs (secret, path), k*(a+1)*n bytes.  k*(3t - 1) + 1 hash calls (the trees are rebuilt)."""
    sig, roots = [], []
    for i, idx in enumerate(fors_indices(p, md)):
        secrets, levels = fors_build(p, seed, tree, kp, i)
        sig.append((secrets[idx], auth_path(levels, idx)))
        roots.append(levels[-1][0])
    return sig, fors_compress(p, tree, kp, roots)


def fors_pk_from_sig(p: ForsParams, sig, md: int, tree: int = 0, kp: int = 0) -> bytes:
    """k leaf hashes + k*a path hashes + 1 compression = k*(a+1) + 1 hash calls."""
    roots = []
    for i, ((secret, path), idx) in enumerate(zip(sig, fors_indices(p, md))):
        roots.append(climb(fors_leaf(p, tree, kp, i * p.t + idx, secret), idx, path, fors_node_hash(p, tree, kp, i)))
    return fors_compress(p, tree, kp, roots)


def fors_digest(p: ForsParams, msg: bytes) -> int:
    return digest_int(msg, p.k * p.a)        # ceil(k*a/256) hash calls; the standalone demo has no randomiser


def fors_verify(p: ForsParams, pk: bytes, msg: bytes, sig) -> bool:
    return (len(sig) == p.k and all(len(path) == p.a for _, path in sig)
            and fors_pk_from_sig(p, sig, fors_digest(p, msg)) == pk)


def fors_formulas(p: ForsParams) -> tuple[int, int, int]:
    D = math.ceil(p.k * p.a / 256)
    trees = p.k * (3 * p.t - 1)
    return trees + 1, D + trees + 1, D + p.k * (p.a + 1) + 1


def fors_cost_row(name: str, p: ForsParams, run: bool) -> list:
    kg_f, sg_f, vf_f = fors_formulas(p)
    if not run:
        return [name, p.k, p.a, p.sig_bytes, f"{kg_f:,}", f"{sg_f:,}", f"{vf_f:,}", "formula only"]
    seed = bytes(32)
    reset_calls(); pk = fors_keygen(p, seed); kg = hash_calls()
    reset_calls(); sig, pk2 = fors_sign(p, seed, fors_digest(p, b"cost")); sg = hash_calls()
    reset_calls(); ok = fors_verify(p, pk, b"cost", sig); vf = hash_calls()
    assert ok and pk2 == pk
    same = (kg, sg, vf) == (kg_f, sg_f, vf_f)
    return [name, p.k, p.a, p.sig_bytes, f"{kg:,}", f"{sg:,}", f"{vf:,}", "= formula" if same else "MISMATCH"]


def fors_success_per_try(p: ForsParams, q: int) -> float:
    """Average chance that a fresh digest only hits revealed leaves after q signatures: (1 - (1 - 2^-a)^q)^k."""
    return (-math.expm1(q * math.log1p(-1 / p.t))) ** p.k


def fors_bits(a: int, k: int, gamma: int) -> float:
    """-log2 of the same probability, computed in log space (no underflow for big k*a)."""
    return -k * math.log2(-math.expm1(gamma * math.log1p(-2.0 ** -a)))


def fors_forgery_demo(p: ForsParams, seed: int, qs: list[int], max_runs: int, budget: int) -> list[list]:
    """For each q: `runs` independent attacks on ONE FORS key.  In each, q honest messages are signed; the attacker
    keeps every revealed (tree, leaf) -> (secret, path) and tries messages until all k indices are revealed ones."""
    key = random.Random(seed).randbytes(32)
    pk = fors_keygen(p, key)
    rows = []
    for q in qs:
        p_formula = fors_success_per_try(p, q)
        runs = max(1, min(max_runs, int(budget * p_formula)))
        p_sets, expected, tries_total, verified = [], [], 0, 0
        for r in range(runs):
            seen: dict[tuple[int, int], tuple] = {}
            for j in range(q):
                msg = f"honest message {j} (q {q}, run {r}, seed {seed})".encode()
                md = fors_digest(p, msg)
                sig, _ = fors_sign(p, key, md)
                for i, idx in enumerate(fors_indices(p, md)):
                    seen[(i, idx)] = sig[i]
            revealed = Counter(i for i, _ in seen)
            p_actual = math.prod(revealed[i] / p.t for i in range(p.k))
            p_sets.append(p_actual)
            expected.append(1 / p_actual)
            for tries in range(1, int(50 / p_actual) + 2):
                msg = f"attacker: pay Mallory {tries} ETH (q {q}, run {r}, seed {seed})".encode()
                idx = fors_indices(p, fors_digest(p, msg))
                if all((i, x) in seen for i, x in enumerate(idx)):
                    forged = [seen[(i, x)] for i, x in enumerate(idx)]
                    verified += fors_verify(p, pk, msg, forged)
                    tries_total += tries
                    break
            else:
                raise RuntimeError("forgery search exhausted (probability e^-50)")
        rows.append([q, runs, f"2^{math.log2(p_formula):.1f}", f"2^{math.log2(sum(p_sets) / runs):.1f}",
                     f"{sum(expected) / runs:,.0f}", f"{tries_total / runs:,.0f}", f"{verified}/{runs}"])
    return rows


# =================================================================================================================
# Part 3. A SPHINCS-like stateless scheme: FORS + hypertree, everything from one seed
# =================================================================================================================
@dataclass(frozen=True)
class SpxParams:
    name: str
    n: int      # bytes per hash value
    d: int      # layers of the hypertree
    hp: int     # height h' of each XMSS tree
    a: int      # FORS tree height
    k: int      # FORS trees
    lg_w: int = 4

    @property
    def h(self) -> int:
        return self.d * self.hp

    @property
    def wp(self) -> wots.Params:
        return wots_params(self.n, self.lg_w)

    @property
    def fors(self) -> ForsParams:
        return ForsParams(self.k, self.a, self.n)

    @property
    def digest_bits(self) -> int:
        return self.k * self.a + self.h

    @property
    def sig_bytes(self) -> int:
        return self.n + self.fors.sig_bytes + self.d * (self.wp.L + self.hp) * self.n


TOY = SpxParams("toy", n=16, d=3, hp=4, a=6, k=8)                        # 2^12 FORS instances
SHAPE_128S = SpxParams("128s shape", n=16, d=7, hp=9, a=12, k=14)        # the shape of SLH-DSA-128s


def xmss_node_hash(n: int, layer: int, tree: int):
    return lambda z, j, left, right: H(adrs(layer, tree, TREE, 0, z, j), left, right, n=n)


def xmss_build(P: SpxParams, seed: bytes, layer: int, tree: int, sign_leaf: int = -1, digits=None):
    """All 2^h' WOTS public keys and the Merkle levels of XMSS tree (layer, tree); the WOTS key `sign_leaf` also
    signs `digits` on the way.  Cost: 2^h' * (len*w + 1) + 2^h' - 1 hash calls, whether it signs or not."""
    leaves, sig = [], None
    for leaf in range(2 ** P.hp):
        pk, s = wots_leaf(P.wp, seed, layer, tree, leaf, digits if leaf == sign_leaf else None)
        leaves.append(pk)
        sig = s if leaf == sign_leaf else sig
    return merkle_levels(leaves, xmss_node_hash(P.n, layer, tree)), sig


def keygen(P: SpxParams, seed: bytes) -> bytes:
    """Public key = root of the single top-layer tree (FIPS 205 Algorithm 18 also builds only that tree)."""
    return xmss_build(P, seed, P.d - 1, 0)[0][-1][0]


def select(P: SpxParams, R: bytes, pk: bytes, msg: bytes) -> tuple[int, int, int]:
    """H_msg(R, pk, M) -> (FORS digest md, idx_tree, idx_leaf).  The FORS instance is (idx_tree, idx_leaf): chosen
    by the hash, so the signer needs no counter, and the verifier recomputes the same choice from R."""
    x = digest_int(msg, P.digest_bits, salt=R + pk)
    idx = x & ((1 << P.h) - 1)
    return x >> P.h, idx >> P.hp, idx & ((1 << P.hp) - 1)


def sign(P: SpxParams, seed: bytes, pk: bytes, msg: bytes) -> bytes:
    """Stateless, deterministic: a function of (seed, message) only.  pk is the root, recomputable from the seed
    (FIPS 205 keeps PK.root in the private key for the same reason).  Returns the serialised signature
    R || FORS (k x (secret || a path nodes)) || d x (len WOTS values || h' path nodes)."""
    sk_prf = H(b"SK.prf", seed, n=32)
    R = H(b"PRF_msg", sk_prf, msg, n=P.n)                  # deterministic variant: no fresh randomness
    md, tree, leaf = select(P, R, pk, msg)
    fsig, node = fors_sign(P.fors, seed, md, tree, leaf)
    out = [R] + [b"".join([s] + path) for s, path in fsig]
    for layer in range(P.d):
        levels, wsig = xmss_build(P, seed, layer, tree, leaf, wots_digits(P.wp, node))
        out += wsig + auth_path(levels, leaf)
        node = levels[-1][0]                               # this root is the message of the layer above
        leaf, tree = tree & ((1 << P.hp) - 1), tree >> P.hp
    assert node == pk, "top root must be the public key"
    return b"".join(out)


def verify_count(P: SpxParams, pk: bytes, msg: bytes, sig: bytes) -> tuple[bool, int]:
    """Returns (valid, sum of all signed WOTS digits); the digit sum fixes the exact verification cost."""
    if len(sig) != P.sig_bytes:
        return False, 0
    n, a = P.n, P.a
    vals = [sig[i:i + n] for i in range(0, len(sig), n)]
    R, pos = vals[0], 1
    fsig = []
    for _ in range(P.k):
        fsig.append((vals[pos], vals[pos + 1:pos + 1 + a]))
        pos += a + 1
    md, tree, leaf = select(P, R, pk, msg)
    node = fors_pk_from_sig(P.fors, fsig, md, tree, leaf)
    digit_sum = 0
    for layer in range(P.d):
        digits = wots_digits(P.wp, node)
        digit_sum += sum(digits)
        wsig, path = vals[pos:pos + P.wp.L], vals[pos + P.wp.L:pos + P.wp.L + P.hp]
        pos += P.wp.L + P.hp
        wpk = wots_pk_from_sig(P.wp, wsig, digits, layer, tree, leaf)
        node = climb(wpk, leaf, path, xmss_node_hash(n, layer, tree))
        leaf, tree = tree & ((1 << P.hp) - 1), tree >> P.hp
    return node == pk, digit_sum


def verify(P: SpxParams, pk: bytes, msg: bytes, sig: bytes) -> bool:
    return verify_count(P, pk, msg, sig)[0]


def formulas(P: SpxParams) -> dict:
    """Hash calls predicted for this code.  w = 2^lg_w, len = len1 + len2, t = 2^a, D = digest blocks."""
    w, L, t = P.wp.base, P.wp.L, P.fors.t
    D = math.ceil(P.digest_bits / 256)
    tree = 2 ** P.hp * (L * w + 1) + 2 ** P.hp - 1         # one XMSS tree: all WOTS keys + internal nodes
    return dict(tree=tree, keygen=tree,
                sign=2 + D + P.k * (3 * t - 1) + 1 + P.d * tree,
                verify_worst=D + P.k * (P.a + 1) + 1 + P.d * (L * (w - 1) + 1 + P.hp))


def layout_rows(shapes: list[SpxParams]) -> list[list]:
    rows = [["R (randomiser)", "n"] + [s.n for s in shapes],
            ["FORS: k x (secret + a path nodes)", "k(a+1)n"] + [f"{s.fors.sig_bytes:,}" for s in shapes],
            ["hypertree: d x len WOTS values", "d len n"] + [f"{s.d * s.wp.L * s.n:,}" for s in shapes],
            ["hypertree: d x h' path nodes", "h n"] + [f"{s.h * s.n:,}" for s in shapes],
            ["signature total", ""] + [f"{s.sig_bytes:,}" for s in shapes],
            ["public key (root only; FIPS: 2n)", "n"] + [s.n for s in shapes],
            ["private key (one seed; FIPS: 4n)", "32"] + [32 for s in shapes]]
    return rows


def cost_rows(shapes: list[SpxParams], seed: bytes) -> tuple[list[list], list[str]]:
    """Measured hash calls next to the formula, for key generation, signing and verification of one message."""
    rows, notes = [], []
    for s in shapes:
        f = formulas(s)
        reset_calls(); t0 = time.perf_counter(); pk = keygen(s, seed); t_kg = time.perf_counter() - t0
        kg = hash_calls()
        reset_calls(); t0 = time.perf_counter(); sig = sign(s, seed, pk, b"one message"); t_sg = time.perf_counter() - t0
        sg = hash_calls()
        reset_calls(); t0 = time.perf_counter(); ok, S = verify_count(s, pk, b"one message", sig)
        t_vf = time.perf_counter() - t0
        vf = hash_calls()
        assert ok and len(sig) == s.sig_bytes
        rows += [[s.name, "keygen", f"{kg:,}", f"{f['keygen']:,}", "yes" if kg == f["keygen"] else "NO", f"{t_kg:.2f}"],
                 [s.name, "sign", f"{sg:,}", f"{f['sign']:,}", "yes" if sg == f["sign"] else "NO", f"{t_sg:.2f}"],
                 [s.name, "verify", f"{vf:,}", f"{f['verify_worst'] - S:,}", "yes" if vf == f["verify_worst"] - S
                  else "NO", f"{t_vf:.3f}"]]
        notes.append(f"{s.name}: verify worst case {f['verify_worst']:,} (S = 0); this message: S = {S}")
    return rows, notes


def _process_job(job):
    """Runs in a separate Python process: derives everything from the seed, signs, returns. No shared state."""
    P, seed, msgs = job
    pk = keygen(P, seed)
    return pk, [sign(P, seed, pk, m) for m in msgs]


def two_process_rows(P: SpxParams, seed: bytes) -> tuple[list[list], bool]:
    jobs = [(P, seed, [b"pay Alice 1 ETH", b"vote yes on slot 7"]),
            (P, seed, [b"pay Bob 2 ETH", b"vote yes on slot 7"])]
    with concurrent.futures.ProcessPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(_process_job, jobs))
    pk_a, pk_b = results[0][0], results[1][0]
    rows = []
    for name, (pk, sigs), job in zip(("A", "B"), results, jobs):
        for m, s in zip(job[2], sigs):
            R = s[:P.n]
            _, tree, leaf = select(P, R, pk_a, m)
            rows.append([name, m.decode(), f"({tree}, {leaf})", len(s), hashlib.sha256(s).hexdigest()[:12],
                         "yes" if verify(P, pk_a, m, s) else "NO"])
    same = results[0][1][1] == results[1][1][1]
    return rows, pk_a == pk_b and same


def flip(sig: bytes, i: int) -> bytes:
    return sig[:i] + bytes([sig[i] ^ 1]) + sig[i + 1:]


def tamper_rows(P: SpxParams, seed: bytes) -> list[list]:
    pk = keygen(P, seed)
    msg = b"pay Alice 1 ETH"
    sig = sign(P, seed, pk, msg)
    n, F, L = P.n, P.fors.sig_bytes, P.wp.L
    other_pk = keygen(P, bytes(32 - 1) + b"\x01")
    cases = [("original message and signature", msg, sig, pk),
             ("message changed (1 -> 2 ETH)", b"pay Alice 2 ETH", sig, pk),
             ("one bit flipped in R", msg, flip(sig, 0), pk),
             ("... in a FORS secret (tree 0)", msg, flip(sig, n), pk),
             ("... in a FORS path node (tree 0)", msg, flip(sig, 2 * n), pk),
             ("... in a WOTS value (layer 0)", msg, flip(sig, n + F), pk),
             ("... in a path node (layer 0)", msg, flip(sig, n + F + L * n), pk),
             ("... in the last path node (top)", msg, flip(sig, len(sig) - 1), pk),
             ("signature one byte longer", msg, sig + b"\x00", pk),
             ("checked against another key", msg, sig, other_pk)]
    return [[name, "yes" if verify(P, k, m, s) else "no"] for name, m, s, k in cases]


def instance_reuse_rows(P: SpxParams, seed: bytes, qs: list[int]) -> list[list]:
    """Only R and H_msg are needed to see which FORS instance each message would use (3 hash calls each)."""
    pk = keygen(P, seed)
    sk_prf = H(b"SK.prf", seed, n=32)
    N, uses, rows = 2 ** P.h, Counter(), []
    for j in range(1, max(qs) + 1):
        msg = f"message {j}".encode()
        _, tree, leaf = select(P, H(b"PRF_msg", sk_prf, msg, n=P.n), pk, msg)
        uses[(tree, leaf)] += 1
        if j in qs:
            reused = j - len(uses)
            expected = j - N * -math.expm1(j * math.log1p(-1 / N))
            g = max(uses.values())
            rows.append([j, len(uses), reused, f"{expected:.1f}", g, f"{fors_bits(P.a, P.k, g):.1f}"])
    return rows


# =================================================================================================================
# Part 4. Where the bytes of SLH-DSA come from
# =================================================================================================================
def wots_len(n: int, lg_w: int) -> tuple[int, int]:
    """FIPS 205 Equations 5.2 and 5.3, in integer arithmetic: floor(log2 x) = x.bit_length() - 1."""
    len1 = -(-8 * n // lg_w)
    len2 = ((len1 * ((1 << lg_w) - 1)).bit_length() - 1) // lg_w + 1
    return len1, len2


@dataclass(frozen=True)
class SizeSet:
    name: str
    n: int
    h: int
    d: int
    a: int
    k: int
    lg_w: int
    m_pub: int | None       # published digest length m (bytes), None if not published
    sig_pub: int            # published signature size (bytes)
    variant: str = "fips"   # 'fips' | 'wots+c' (leanSPHINCS) | 'horst' (SPHINCS-256, 2015)
    h0: int = 0             # bottom-layer height if the layers differ (leanSPHINCS); 0 = h/d
    source: str = ""

    @property
    def len(self) -> int:
        if self.variant == "wots+c":
            return 8 * self.n // self.lg_w           # v chains, no checksum chains
        return sum(wots_len(self.n, self.lg_w))

    @property
    def m(self) -> int | None:
        if self.variant == "horst":
            return None
        hb = self.h0 or self.h // self.d
        return -(-self.k * self.a // 8) + -(-(self.h - hb) // 8) + -(-hb // 8)

    def parts(self) -> dict:
        n, L = self.n, self.len
        if self.variant == "horst":                  # SPHINCS-256: HORST with x = 6 (Octopus-like top 2^x nodes)
            x = 6
            return dict(R=n, index=-(-self.h // 8), fts=(self.k * (self.a - x + 1) + 2 ** x) * n,
                        wots=self.d * L * n, paths=self.h * n)
        if self.variant == "wots+c":                 # leanSPHINCS: 4-byte counter per layer, no checksum chains
            return dict(R=n, fts=self.k * (self.a + 1) * n, wots=self.d * (4 + L * n), paths=self.h * n)
        return dict(R=n, fts=self.k * (self.a + 1) * n, wots=self.d * L * n, paths=self.h * n)

    @property
    def sig(self) -> int:
        return sum(self.parts().values())


def _fips(name, n, h, d, a, k, m, sig, src="FIPS 205 Table 2"):
    return [SizeSet(f"SLH-DSA-{fam}-{name}", n, h, d, a, k, 4, m, sig, source=src) for fam in ("SHA2", "SHAKE")]


def _sp230(name, n, h, d, a, k, lg_w, m, sig):
    return [SizeSet(f"SLH-DSA-{fam}-{name}", n, h, d, a, k, lg_w, m, sig, source="SP 800-230 ipd Table 1")
            for fam in ("SHA2", "SHAKE")]


# Parameters and published sizes: sources/notes/stateless-hash-signatures.md Sections 3.6, 3.9-3.11, checked here
# against the raw copies in sources/raw/hash-signatures/ (file names in the `source` field / README).
FIPS205 = (_fips("128s", 16, 63, 7, 12, 14, 30, 7856) + _fips("128f", 16, 66, 22, 6, 33, 34, 17088)
           + _fips("192s", 24, 63, 7, 14, 17, 39, 16224) + _fips("192f", 24, 66, 22, 8, 33, 42, 35664)
           + _fips("256s", 32, 64, 8, 14, 22, 47, 29792) + _fips("256f", 32, 68, 17, 9, 35, 49, 49856))
SP800_230 = (_sp230("128-24", 16, 22, 1, 24, 6, 2, 21, 3856) + _sp230("192-24", 24, 21, 1, 25, 9, 3, 32, 7752)
             + _sp230("256-24", 32, 21, 1, 25, 12, 2, 41, 14944))
OTHER_SETS = [
    # Fluhrer (Cisco) public comment on SP 800-230: "h=28 d=1 a=21 k=6 w=2" etc.; 'w' there is lg_w (FIPS names);
    # n is not written in the comment, it follows from the security level (L1/L3/L5 -> 16/24/32).
    SizeSet("Cisco L1 (comment)", 16, 28, 1, 21, 6, 2, None, 3664, source="sp800-230 comments, Fluhrer"),
    SizeSet("Cisco L3 (comment)", 24, 28, 1, 24, 8, 3, None, 7104, source="sp800-230 comments, Fluhrer"),
    SizeSet("Cisco L5 (comment)", 32, 27, 1, 24, 11, 2, None, 13952, source="sp800-230 comments, Fluhrer"),
    SizeSet("SHRINCS = BS cand. 1", 16, 45, 5, 13, 10, 4, 24, 5776, source="shrincs-bip ab78e53e; bs-report"),
    # Blockstream report candidate 2 (45, 5, 8, 16, 16): n = 16 because hash and sub-algorithms are those of 128s
    SizeSet("Blockstream cand. 2", 16, 45, 5, 16, 8, 4, None, 5712, source="bs-report b84af7a"),
    # leanSPHINCS at 160 bits: n = 20, FORS 17 x 2^10, hypertree 5 + 5 + 20, WOTS+C 40 chains of 16 (lg_w = 4); m = 27 is
    # the 27 digest bytes of Spec.lean's `digest` (22 for the FORS indices, 4 + 1 for the 30-bit leaf index)
    SizeSet("leanSPHINCS", 20, 30, 3, 10, 17, 4, 27, 6772, "wots+c", h0=5, source="lean-sphincs c0a5af0 Spec.lean"),
    # the 7 December draft that it replaced (kept to show what changed): n = 16, FORS 24 x 2^10, layers 8 + 8 + 10, 64 chains of 4
    SizeSet("leanSPHINCS 7 Dec (replaced)", 16, 26, 3, 10, 24, 2, 34, 7740, "wots+c", h0=8,
            source="leanVM 3af32c76 spec"),
    SizeSet("SPHINCS-256 (2015)", 32, 60, 12, 16, 32, 4, None, 41000, "horst", source="EUROCRYPT 2015 Table 1"),
]
ALL_SETS = FIPS205 + SP800_230 + OTHER_SETS


def size_rows(sets: list[SizeSet]) -> list[list]:
    rows = []
    for s in sets:
        ok = s.sig == s.sig_pub and (s.m_pub is None or s.m == s.m_pub)
        rows.append([s.name, s.n, s.h, s.d, s.a, s.k, s.lg_w, s.len, "-" if s.m is None else s.m,
                     f"{s.sig:,}", f"{s.sig_pub:,}", "yes" if ok else "NO"])
    return rows


def breakdown_rows(s: SizeSet) -> list[list]:
    len1, len2 = wots_len(s.n, s.lg_w)
    n, total = s.n, s.sig
    items = [("R, randomiser", "1", 1),
             ("FORS secrets", f"k = {s.k}", s.k),
             ("FORS auth paths", f"k x a = {s.k} x {s.a}", s.k * s.a),
             ("WOTS+ message chains", f"d x len1 = {s.d} x {len1}", s.d * len1),
             ("WOTS+ checksum chains", f"d x len2 = {s.d} x {len2}", s.d * len2),
             ("XMSS auth paths", f"h = d x h' = {s.d} x {s.h // s.d}", s.h)]
    rows = [[name, how, cnt, f"{cnt * n:,}", f"{100 * cnt * n / total:.1f}%"] for name, how, cnt in items]
    rows.append(["total", "", sum(c for *_, c in items), f"{total:,}", "100.0%"])
    return rows


# =================================================================================================================
# Part 5. Security against the number of signatures q (SPHINCS+ v3.1 Section 9)
# =================================================================================================================
def _sum_log1p(g: int, q: int) -> float:
    """S(g) = sum_{j<g} ln(1 - j/q).  Exact loop for g <= 4096; otherwise the first three terms of
    -sum_m (1/m) sum_j (j/q)^m with exact power sums, whose truncation error is below g*(g/q)^4 (asserted tiny)."""
    if g <= 4096:
        return math.fsum(math.log1p(-j / q) for j in range(g))
    assert g * 2 ** 12 <= q
    s1, s2, s3 = g * (g - 1) // 2, (g - 1) * g * (2 * g - 1) // 6, (g * (g - 1) // 2) ** 2
    return -(s1 / q + s2 / (2 * q * q) + s3 / (3 * q ** 3))


def forgery_log_terms(q: int, h: int, a: int, k: int, linear: bool = False) -> tuple[int, list[float]]:
    """Natural logs of the terms of
          sum_{gamma>=1} (1 - (1 - 1/t)^gamma)^k * C(q, gamma) * (1 - 2^-h)^(q - gamma) * 2^(-h gamma),
    the chance that a new digest only hits FORS leaves already revealed by q signatures (t = 2^a).
    LOG SPACE, why and how: the terms reach 2^-300 and below, and C(2^72, gamma) is far beyond a float, so every
    term is kept as its natural logarithm and the terms are added with log-sum-exp; nothing underflows.
        ln C(q, g) + g ln 2^-h = g ln(lambda) - ln g! + S(g),  lambda = q/2^h (exact: q and 2^-h are powers of 2),
        S(g) = sum_{j<g} ln(1 - j/q) (accumulated with log1p),  ln (1-2^-h)^(q-g) = (q-g) log1p(-2^-h),
        ln (1 - (1-1/t)^g)^k = k ln(-expm1(g log1p(-1/t))).
    Rewriting ln C this way avoids lgamma(2^72), whose rounding error alone would be about 10^7.
    The terms are log-concave in gamma (both factors are), so the sum starts 60 standard deviations below lambda and
    stops once the terms have fallen 200 nats (288 bits) below the largest one.  Returns (first gamma, log terms).
    linear=True replaces 1 - (1-1/t)^gamma by min(1, gamma/t), the approximation SPHINCS+ v3.1 suggests."""
    lam = math.ldexp(q, -h)
    lp, lt = math.log1p(-2.0 ** -h), math.log1p(-1 / 2 ** a)
    g = max(1, int(lam - 60 * math.sqrt(lam) - 60))
    g0, S, logs, best = g, _sum_log1p(g, q), [], -math.inf
    while g <= q:
        hit = math.log(min(1.0, g / 2 ** a)) if linear else math.log(-math.expm1(g * lt))
        term = k * hit + g * math.log(lam) - math.lgamma(g + 1) + S + (q - g) * lp
        logs.append(term)
        best = max(best, term)
        if term < best - 200:
            break
        S += math.log1p(-g / q)
        g += 1
    return g0, logs


def logsumexp(xs: list[float]) -> float:
    m = max(xs)
    return m + math.log(math.fsum(math.exp(x - m) for x in xs))


MAX_LAMBDA = 2 ** 22      # beyond this the sum would need millions of terms; such points are reported as 'n/c'


def security_bits(q: int, h: int, a: int, k: int, n: int | None = None, linear: bool = False) -> float:
    """b = -log2(2^-8n + sum ...) with the 2^-8n term if n is given, else -log2(sum) alone (the note's convention)."""
    if math.ldexp(q, -h) > MAX_LAMBDA:
        return math.nan
    ln_sum = logsumexp(forgery_log_terms(q, h, a, k, linear)[1])
    if n is None:
        return -ln_sum / LN2
    return -logsumexp([ln_sum, -8 * n * LN2]) / LN2


def main_gammas(q: int, h: int, a: int, k: int) -> str:
    """The gamma range carrying the central 90% of the sum: how often the attacked FORS key has signed."""
    g0, logs = forgery_log_terms(q, h, a, k)
    m = max(logs)
    w = [math.exp(x - m) for x in logs]
    total, acc, lo, hi = sum(w), 0.0, None, None
    for i, x in enumerate(w):
        acc += x
        if lo is None and acc >= 0.05 * total:
            lo = g0 + i
        if hi is None and acc >= 0.95 * total:
            hi = g0 + i
            break
    return f"{lo}" if lo == hi else f"{lo}-{hi}"


def security_rows(h: int, a: int, k: int, n: int, log_qs: list[int]) -> list[list]:
    rows = []
    for lq in log_qs:
        q = 2 ** lq
        b, bf = security_bits(q, h, a, k), security_bits(q, h, a, k, n)
        rows.append([p2(lq), p2(lq - h), f"{b:.1f}", f"{bf:.1f}", f"{b / 2:.1f}", main_gammas(q, h, a, k)])
    return rows


def overuse_log2q(h: int, a: int, k: int, target: float) -> float:
    """log2 of the number of signatures at which security_bits falls to `target` (bisection on log2 q)."""
    lo, hi = 1.0, 90.0
    for _ in range(50):
        mid = (lo + hi) / 2
        b = security_bits(round(2 ** mid), h, a, k)
        if not math.isnan(b) and b > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# Values quoted in sources/notes/stateless-hash-signatures.md Section 3.2 (bits; the '~' 2^50 column is left out).
NOTE_Q = [20, 24, 30, 40, 60, 64, 68, 72]
NOTE_WHOLE = [
    ("128s", (63, 12, 14), [211, 207, 201, 191, 155.5, 133.7, 94.8, 43.0]),
    ("128f", (66, 6, 33), [244, 240, 234, 218, 158.6, 131.4, 86.2, 18.8]),
    ("192s", (63, 14, 17), [281, 277, 271, 261, 219.2, 193.9, 148.2, 85.0]),
    ("256s", (64, 14, 22), [352, 348, 342, 332, 282.6, 256.0, 207.3, 131.0]),
    ("SP800-230 128-24", (22, 24, 6), [142.1, 128.6, 95.9, 36.1, 0, 0, 0, 0]),
    ("SHRINCS stateless", (45, 13, 10), [155, 151, 145, 130.2, 0.3, 0, 0, 0]),
    ("leanSPHINCS 7 Dec FORS", (26, 10, 24), [219.6, 197.7, 129.8, 0, 0, 0, 0, 0]),
]
NOTE_GAMMAS = [1, 2, 4, 8, 16, 32, 64]
NOTE_SINGLE = [
    ("128s FORS", (12, 14), [168.0, 154.0, 140.0, 126.0, 112.0, 98.1, 84.2]),
    ("128-24 FORS", (24, 6), [144.0, 138.0, 132.0, 126.0, 120.0, None, 108.0]),
    ("leanSPHINCS 7 Dec FORS", (10, 24), [240.0, 216.0, 192.1, 168.1, 144.3, 120.5, None]),
]
# SPHINCS+ v3.1 Table 3 'bitsec' at q = 2^64: (name, n, h, a, k, published)
SPX_BITSEC = [("128s", 16, 63, 12, 14, 133), ("128f", 16, 66, 6, 33, 128), ("192s", 24, 63, 14, 17, 193),
              ("192f", 24, 66, 8, 33, 194), ("256s", 32, 64, 14, 22, 255), ("256f", 32, 68, 9, 35, 255)]
# Stated signature limits (log2): (name, limit, h, a, k); leanSPHINCS: FORS/hypertree term only
PAST_LIMIT = [("128s", 64, 63, 12, 14), ("128-24", 24, 22, 24, 6),
              ("SHRINCS", 40, 45, 13, 10), ("leanSPHINCS 7 Dec", 30, 26, 10, 24)]
# Fluhrer's comment on SP 800-230: log2 q at which security falls to the given level: (name, h, a, k, level, quoted)
FLUHRER_OVERUSE = [("128-24", 22, 24, 6, 112, 27.25), ("Cisco L1", 28, 21, 6, 112, 29.68),
                   ("192-24", 21, 25, 9, 128, 31.77), ("Cisco L3", 28, 24, 8, 128, 35.98),
                   ("256-24", 21, 25, 12, 192, 29.98), ("Cisco L5", 27, 24, 11, 192, 33.47)]


def reproduces(computed: float, quoted: float) -> bool:
    """Integer quotes: within 0.5 bit; quotes with one decimal: within 0.1 bit."""
    tol = 0.5 if float(quoted).is_integer() and quoted >= 100 else 0.1
    return abs(computed - quoted) <= tol


# ---------------------------------------------------------------------------------------------------------------
# leanSPHINCS at 160 bits (lean-sphincs c0a5af0, 22 December 2026): security past the limit with the real load.
#   FORS: k = 17 trees of 2^10.  A key keeps the first 2^b leaves of the top tree (standard b = 10, automated b = 20);
#   the signer's search makes every signing request land on one of the 2^b x 2^5 x 2^5 = 2^(b+10) FORS instances
#   that exist, uniformly.  So q signing requests are spread over 2^h instances with h = b + 10 (20 or 30).
#   The attacker's digest is uniform over all 2^30 instances, but only a digest that lands on an instance that
#   exists can be completed (the other top leaves hold surrogates: nobody can sign there).  Per try the success
#   probability is therefore  2^h / 2^30 x E[(1 - (1 - 2^-a)^gamma)^k],  gamma ~ Binomial(q, 2^-h).  The
#   expectation is exactly what security_bits() sums, so  bits = security_bits(q, h, a, k) + (30 - h):  the
#   search is "worth" 30 - h = 20 - b bits (10 for the standard profile, 0 for the automated one).
#   Only this term (the generic FORS-reuse attack) is modelled; the proved one-user bound is 159 bits.
# ---------------------------------------------------------------------------------------------------------------
LEAN160 = {"standard": (130_687, 10), "automated": (33_981_680, 20)}      # signing requests per key, b
LEAN160_K, LEAN160_A = 17, 10
LEAN160_PUBLIC = {"standard": 3_875_911, "automated": 1_818_003_893}       # sphincs.art data.json: 128 bits at ...
LEAN160_X10 = 144                                                          # post of 14 December: "~144 bits" at 10x


def lean160_bits(q: int, profile: str) -> float:
    """Bits of the generic FORS-reuse attack after q signing requests of one leanSPHINCS key (see above)."""
    _, b = LEAN160[profile]
    return security_bits(q, b + 10, LEAN160_A, LEAN160_K) + (20 - b)


def lean160_last_q_above(profile: str, level: float = 128.0) -> int:
    """The largest q at which lean160_bits(q) >= level (bisection on integers: the bits fall as q grows)."""
    lo, hi = LEAN160[profile][0], 1 << 40
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if lean160_bits(mid, profile) >= level:
            lo = mid
        else:
            hi = mid
    return lo


def lean160_rows(multiples: list[int]) -> list[list]:
    rows = []
    for profile, (limit, b) in LEAN160.items():
        rows.append([f"{profile}, FORS term"] + [f"{lean160_bits(limit * x, profile):.1f}" for x in multiples])
    for profile, (limit, b) in LEAN160.items():      # with the proved one-user bound of 159 bits added as a probability
        rows.append([f"{profile}, + 2^-159"] + [
            f"{-logsumexp([-lean160_bits(limit * x, profile) * LN2, -159 * LN2]) / LN2:.1f}" for x in multiples])
    rows.append(["7 Dec draft (replaced), limit 2^30"] + [f"{security_bits(2 ** 30 * x, 26, 10, 24):.1f}"
                                                        for x in multiples])
    return rows


def note_check_rows() -> tuple[list[list], list[str]]:
    rows, misses = [], []
    for name, (h, a, k), quoted in NOTE_WHOLE:
        cells = [name]
        for lq, qv in zip(NOTE_Q, quoted):
            b = security_bits(2 ** lq, h, a, k)
            if math.isnan(b):
                cells.append("n/c")
            else:
                ok = reproduces(b, qv)
                cells.append(f"{b:.1f}" + ("" if ok else "*"))
                if not ok:
                    misses.append(f"{name} at 2^{lq}: note {qv}, computed {b:.2f}")
        rows.append(cells)
    return rows, misses


def single_check_rows() -> tuple[list[list], list[str]]:
    rows, misses = [], []
    for name, (a, k), quoted in NOTE_SINGLE:
        cells = [name]
        for g, qv in zip(NOTE_GAMMAS, quoted):
            b = fors_bits(a, k, g)
            mark = "" if qv is None or abs(b - qv) <= 0.05 else "*"
            if mark:
                misses.append(f"{name} gamma={g}: note {qv}, computed {b:.2f}")
            cells.append(f"{b:.1f}{mark}")
        rows.append(cells)
    return rows, misses


# =================================================================================================================
# Self-test
# =================================================================================================================
def selftest() -> None:
    # Part 4: every computed size and digest length must equal the published value
    for s in ALL_SETS:
        assert s.sig == s.sig_pub, (s.name, s.sig, s.sig_pub)
        assert s.m_pub is None or s.m == s.m_pub, (s.name, s.m, s.m_pub)
        if s.variant != "horst":   # Equation 5.3 (integer form) = Algorithm 1 (the loop in wots.Params)
            assert wots_len(s.n, s.lg_w)[1] == wots_params(s.n, s.lg_w).len2
    assert len(FIPS205) == 12 and breakdown_rows(FIPS205[0])[-1][2] * 16 == 7856
    # Part 1: exact birthday values, and the three evaluation branches agree where they overlap
    assert collision_probability(2, 1024) == 1 / 1024 and collision_probability(1025, 1024) == 1.0
    N, q = 2 ** 40, 2 ** 16
    direct = math.fsum(math.log1p(-i / N) for i in range(q))
    series = -float(sum(power_sum(m, q) / (m * Fraction(N) ** m) for m in range(1, 12)))
    assert abs(direct - series) <= 1e-12 * abs(direct)
    N, q = 2 ** 20, 2 ** 14
    lg = math.lgamma(N + 1) - math.lgamma(N - q + 1) - q * math.log(N)
    assert abs(ln_all_distinct(q, N) - lg) <= 1e-9 * abs(lg)
    assert power_sum(3, 10) == sum(i ** 3 for i in range(10))
    # Part 2: FORS round trip, tampering, formulas, few-time forgery
    p = ForsParams(k=5, a=4)
    pk = fors_keygen(p, b"f" * 32)
    sig, pk2 = fors_sign(p, b"f" * 32, fors_digest(p, b"m1"))
    assert pk2 == pk and fors_verify(p, pk, b"m1", sig) and not fors_verify(p, pk, b"m2", sig)
    bad = list(sig); bad[0] = (bytes(16), bad[0][1])
    assert not fors_verify(p, pk, b"m1", bad)
    assert fors_cost_row("t", p, True)[-1] == "= formula" and fors_cost_row("t", ForsParams(3, 6), True)[-1] == "= formula"
    rows = fors_forgery_demo(p, 3, [4, 8], 3, 10 ** 6)
    assert all(r[-1] == f"{r[1]}/{r[1]}" for r in rows), rows
    # Part 3: small SPHINCS-like round trip, determinism, tampering, exact hash counts
    P = SpxParams("selftest", n=16, d=2, hp=3, a=4, k=5)
    seed = b"s" * 32
    reset_calls(); pk = keygen(P, seed); assert hash_calls() == formulas(P)["keygen"]
    reset_calls(); sig = sign(P, seed, pk, b"m"); assert hash_calls() == formulas(P)["sign"]
    reset_calls(); ok, S = verify_count(P, pk, b"m", sig)
    assert ok and hash_calls() == formulas(P)["verify_worst"] - S and len(sig) == P.sig_bytes
    assert sign(P, seed, keygen(P, seed), b"m") == sig, "stateless and deterministic"
    assert not verify(P, pk, b"m'", sig) and not verify(P, pk, b"m", sig[:-1])
    assert all(not verify(P, pk, b"m", flip(sig, i)) for i in range(0, len(sig), 7))
    assert all(r[1] == "no" for r in tamper_rows(P, seed)[1:]) and tamper_rows(P, seed)[0][1] == "yes"
    assert SHAPE_128S.sig_bytes == 7856 and TOY.sig_bytes == 2784
    # Part 5: log-space sum equals a direct evaluation where floats suffice; quoted anchor values
    h, a, k, q = 10, 4, 3, 2 ** 9
    direct = sum((1 - (1 - 1 / 2 ** a) ** g) ** k * math.comb(q, g) * (1 - 2 ** -h) ** (q - g) * 2.0 ** (-h * g)
                 for g in range(1, q + 1))
    assert abs(security_bits(q, h, a, k) + math.log2(direct)) < 1e-9
    assert abs(security_bits(2 ** 64, 64, 14, 22) - 256.01) < 0.01       # SPHINCS+ v3.1 Section 9 example
    assert abs(security_bits(2 ** 64, 63, 12, 14) - 133.7) < 0.05       # note: 133.7 (128s at 2^64)
    assert abs(security_bits(2 ** 24, 22, 24, 6) - 128.6) < 0.05        # note: 128.6 (128-24 at 2^24)
    assert fors_bits(12, 14, 1) == 168.0
    # SPHINCS+ v3.1 Table 3 bitsec = floor of the 'linear' value (found with this script, see README)
    assert all(math.floor(security_bits(2 ** 64, h, a, k, linear=True)) == pub for _, _, h, a, k, pub in SPX_BITSEC)
    # leanSPHINCS at 160 bits: the sizes of Spec.lean, and the two public statements of sphincs.art
    cur = next(x for x in OTHER_SETS if x.name == "leanSPHINCS")
    assert cur.sig == 6772 and cur.m == 27 and cur.len == 40 and cur.parts() == dict(R=20, fts=3740, wots=2412, paths=600)
    assert next(x for x in OTHER_SETS if x.name.startswith("leanSPHINCS 7 Dec")).sig == 7740
    for profile, public in LEAN160_PUBLIC.items():      # data.json: 128 bits at exactly these numbers of signatures
        assert lean160_bits(public, profile) >= 128 > lean160_bits(public + 1, profile), profile
        assert lean160_last_q_above(profile) == public
    assert abs(lean160_bits(10 * 130_687, "standard") - 141.47) < 0.01       # 10 times the limit
    assert abs(lean160_bits(10 * 33_981_680, "automated") - 144.38) < 0.01
    print("sphincs selftest: OK")


# =================================================================================================================
# Main
# =================================================================================================================
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--quick", action="store_true", help="fewer simulation runs, no 128s-shape run in part 3")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    t_start = time.perf_counter()
    seed_bytes = random.Random(a.seed).randbytes(32)
    with tee("sphincs_quick" if a.quick else "sphincs"):
        print(f"sphincs.py --seed {a.seed}{' --quick' if a.quick else ''} (TEACHING TOY: SHA-256 only, "
              f"simplified addresses)\n")
        # ---- Part 1
        heights = [20, 32, 64, 128, 256]
        table(["q"] + [f"h={h}" for h in heights], birthday_rows(heights, [10, 16, 20, 24, 30, 32, 40, 50, 64]),
              "1a. Random leaf, no state: P(two of q signatures use the same leaf)\n"
              "    exact 1 - prod_{i<q}(1 - i/2^h); '1-2^-x': no reuse has chance 2^-x")
        table(["h", "q", "exact", "1-exp(-q(q-1)/2N)", "q(q-1)/2N"],
              approximation_rows([(20, 8), (20, 10), (20, 11), (20, 12), (32, 16), (32, 17), (64, 32),
                                  (128, 50)]),
              "1b. Exact value against the two usual approximations (N = 2^h)")
        runs = 1000 if a.quick else 4000
        table(["q", "runs", "measured share", "exact P", "(meas-P)/sigma"],
              simulate_random_leaves(10, [8, 16, 24, 32, 40, 48, 64, 80], runs, a.seed),
              f"1c. Simulation: random leaves of a TOY tree of 2^10 leaves, {runs} runs per q")
        # ---- Part 2
        toy_fors = ForsParams(k=5, a=4)
        table(["FORS shape", "k", "a", "sig B", "keygen H", "sign H", "verify H", "check"],
              [fors_cost_row("TOY", toy_fors, True),
               fors_cost_row("128s", ForsParams(14, 12), True),
               fors_cost_row("SHRINCS", ForsParams(10, 13), True),
               fors_cost_row("leanSPHINCS", ForsParams(17, 10, n=20), True),
               fors_cost_row("leanSPHINCS 7 Dec (replaced)", ForsParams(24, 10), True),
               fors_cost_row("128-24", ForsParams(6, 24), False)],
              "2a. FORS cost (n = 16): sig = k(a+1)n; keygen k(3t-1)+1, sign\n"
              "    D+k(3t-1)+1, verify D+k(a+1)+1 hash calls (t = 2^a, D = 1 digest)")
        table(["q", "runs", "P/try formula", "P/try seen", "expected tries", "measured tries", "verifies"],
              fors_forgery_demo(toy_fors, a.seed, [1, 2, 3, 4, 6, 8, 16], 20, 300_000 if a.quick else 3_000_000),
              "2b. Few-time: forging after q signatures by ONE FORS key, TOY k=5, a=4\n"
              "    formula (1-(1-2^-a)^q)^k; 'seen': mean over runs of prod(revealed/t);\n"
              "    expected tries = mean of 1/(that product); tries and runs averaged")
        table(["FORS shape", "a", "k"] + [f"g={g}" for g in NOTE_GAMMAS],
              [[nm, aa, kk] + [f"{fors_bits(aa, kk, g):.1f}" for g in NOTE_GAMMAS]
               for nm, aa, kk in (("TOY", 4, 5), ("128s", 12, 14), ("128-24", 24, 6), ("SHRINCS", 13, 10),
                                  ("leanSPHINCS", 10, 17), ("leanSPHINCS 7 Dec (replaced)", 10, 24))],
              "2c. Same formula for real shapes: bits = -log2 P/try after g uses of one key")
        # ---- Part 3
        shapes = [TOY] if a.quick else [TOY, SHAPE_128S]
        table(["part", "formula"] + [f"{s.name} B" for s in shapes], layout_rows(shapes),
              "3a. Signature layout.  toy: n=16 d=3 h'=4 (h=12) a=6 k=8 lg_w=4 len=35;\n"
              "    128s shape: n=16 d=7 h'=9 (h=63) a=12 k=14 lg_w=4 len=35")
        rows, notes = cost_rows(shapes, seed_bytes)
        table(["shape", "operation", "measured H", "formula", "equal", "seconds"], rows,
              "3b. Hash calls of this code against the formulas (one message)\n"
              "    keygen = T = 2^h'(len w + 1) + 2^h' - 1 (one XMSS tree)\n"
              "    sign   = 2 + D + k(3t - 1) + 1 + d T   (R, digest, FORS, d trees)\n"
              "    verify = D + k(a+1) + 1 + d(len(w-1) + 1 + h') - S\n"
              "    (S = sum of the signed WOTS digits, read from the signature)")
        for line in notes:
            print(line)
        print()
        rows, same = two_process_rows(TOY, seed_bytes)
        table(["process", "message", "FORS (tree, leaf)", "sig B", "SHA-256(sig)", "verifies"], rows,
              "3c. Two separate OS processes, same seed, no state, no coordination (toy)")
        print(f"Same public key in A and B, identical signatures on the shared message: "
              f"{'yes' if same else 'NO'}\n")
        table(["test (toy, message 'pay Alice 1 ETH')", "verifies"], tamper_rows(TOY, seed_bytes),
              "3d. Changed message or changed signature")
        table(["messages", "instances", "on a reused one", "expected", "max uses g", "bits at g"],
              instance_reuse_rows(TOY, seed_bytes, [64, 256, 1024, 4096, 16384]),
              "3e. Instance reuse in the toy (2^12 FORS instances): reuse is normal,\n"
              "    FORS absorbs it.  'on a reused one': messages whose instance had\n"
              "    signed before; 'bits at g' = 2c's formula for the most-used key")
        # ---- Part 4
        table(["set", "n", "h", "d", "a", "k", "lgw", "len", "m", "sig B", "pub. B", "ok"], size_rows(ALL_SETS),
              "4a. Size calculator: sig = n(1 + k(a+1) + h + d len), len = len1 + len2,\n"
              "    len1 = ceil(8n/lg_w), len2 = floor(log2(len1(w-1))/lg_w) + 1.\n"
              "    leanSPHINCS: WOTS+C, len = v = 8n/lg_w chains + 4-byte counter per layer;\n"
              "    SPHINCS-256: HORST, (k(a-6+1) + 2^6 + d len + h + 1)n + ceil(h/8)")
        table(["part of SLH-DSA-SHA2-128s", "count", "values", "bytes", "share"], breakdown_rows(FIPS205[0]),
              "4b. Where the 7,856 bytes of SLH-DSA-SHA2-128s come from (n = 16)\n"
              "    len1 = ceil(128/4) = 32; len2 = floor(log2(32 x 15)/4) + 1 = 3")
        # ---- Part 5
        table(["q", "q/2^h", "bits", "+2^-8n", "quantum", "main g"],
              security_rows(63, 12, 14, 16, [10, 20, 24, 30, 40, 50, 56, 60, 62, 64, 66, 68, 70, 72]),
              "5a. SLH-DSA-128s (h=63, a=12, k=14, n=16), stated limit 2^64.\n"
              "    bits = -log2 sum_g (1-(1-1/t)^g)^k C(q,g) (1-2^-h)^(q-g) 2^-hg;\n"
              "    '+2^-8n' adds the 2^-128 term; quantum = half; main g = the uses\n"
              "    of the attacked FORS key that carry 90% of the sum")
        table(["q", "q/2^h", "bits", "+2^-8n", "quantum", "main g"],
              security_rows(22, 24, 6, 16, [10, 16, 20, 22, 24, 25, 26, 27, 28, 30, 32, 36, 40]),
              "5b. SP 800-230 ipd SLH-DSA-*-128-24 (h=22, a=24, k=6, n=16), limit 2^24")
        rows = []
        for name, h, aa, kk, level, quoted in FLUHRER_OVERUSE:
            x = overuse_log2q(h, aa, kk, level)
            rows.append([name, level, f"{x:.2f}", f"{quoted:.2f}", f"{x - quoted:+.2f}"])
        table(["set", "level", "log2 q (ours)", "Fluhrer", "diff"], rows,
              "5c. 'Overuse': log2 of the q at which the bits fall to a level")
        rows, misses = note_check_rows()
        table(["set (h, a, k)"] + [p2(x) for x in NOTE_Q], rows,
              "5d. Note Section 3.2 table recomputed (exact binomial, log space).\n"
              "    '*' = differs from the note; n/c = not computed (q/2^h > 2^22)")
        srows, smisses = single_check_rows()
        table(["single FORS key"] + [f"g={g}" for g in NOTE_GAMMAS], srows,
              "5e. Note Section 3.2 single-key table recomputed ('*' = differs)")
        for line in misses + smisses:
            print("differs from the note: " + line)
        if not (misses or smisses):
            print("every value of the two note tables is reproduced (n/c cells excepted)")
        print()
        rows = [[nm, pub, f"{security_bits(2 ** 64, h, aa, kk):.2f}", f"{security_bits(2 ** 64, h, aa, kk, n):.2f}",
                 f"{security_bits(2 ** 64, h, aa, kk, linear=True):.3f}"] for nm, n, h, aa, kk, pub in SPX_BITSEC]
        table(["SPHINCS+ set", "Table 3", "sum only", "with 2^-8n", "linear, sum"], rows,
              "5f. SPHINCS+ v3.1 Table 3 'bitsec' at q = 2^64, three conventions\n"
              "    'linear': 1-(1-1/t)^g replaced by g/t, as the spec suggests")
        same = all(math.floor(security_bits(2 ** 64, h, aa, kk, linear=True)) == pub
                   for _, _, h, aa, kk, pub in SPX_BITSEC)
        print(f"Table 3 = 'linear, sum' rounded DOWN, for all six sets: {'yes' if same else 'no'}")
        print(f"SPHINCS+ v3.1 Section 9 example (t=2^14, k=22, h=64, q=2^64):\n"
              f"  sum = 2^-{security_bits(2 ** 64, 64, 14, 22):.2f} (spec: 2^-256.01), main g = "
              f"{main_gammas(2 ** 64, 64, 14, 22)} (spec: 7-13)\n")
        steps = [0, 1, 2, 3, 4, 6, 8]
        rows = [[nm, p2(lim)] + [f"{security_bits(2 ** (lim + x), h, aa, kk):.1f}" for x in steps]
                for nm, lim, h, aa, kk in PAST_LIMIT]
        table(["set", "limit"] + [f"+{x}" for x in steps], rows,
              "5g. Past the stated limit: bits after +x doublings of q (sum only)")
        mult = [1, 2, 4, 8, 10, 16, 32, 64]
        table(["key (limit signing requests)"] + [f"x{x}" for x in mult], lean160_rows(mult),
              "5h. leanSPHINCS at 160 bits (k = 17, a = 10): bits after x times the stated limit\n"
              "    standard: limit 130,687, 2^20 FORS instances, the landing condition adds 10 bits\n"
              "    automated: limit 33,981,680, 2^30 FORS instances; '+ 2^-159': the one-user bound added")
        rows = []
        for profile, public in LEAN160_PUBLIC.items():
            limit, b = LEAN160[profile]
            q128 = lean160_last_q_above(profile)
            rows.append([profile, f"{limit:,}", f"{public:,}", f"{q128:,}", f"{q128 / limit:.2f}",
                         f"{lean160_bits(10 * limit, profile):.2f}", f"{LEAN160_X10}"])
        table(["profile", "limit", "sphincs.art: 128 bits at", "ours: last q with >= 128", "x limit",
               "ours at 10 x limit", "post: ~"], rows,
              "5i. Our model against the two public statements (sphincs.art data.json; post of 14 December 2026)")
        print(f"Total run time {time.perf_counter() - t_start:.1f} s (wall clock; hash counts are exact)")


if __name__ == "__main__":
    main()

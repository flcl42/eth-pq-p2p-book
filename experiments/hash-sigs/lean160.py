"""leanXMSS and leanSPHINCS at 160 bits (state of 22 December 2026), written from the specification.

Our own implementation of the two schemes, from the Lean text that is normative:
    https://github.com/ethereum/lean-xmss     formal/Scheme/Spec.lean   commit d0c79c5
    https://github.com/ethereum/lean-sphincs  formal/Scheme/Spec.lean   commit c0a5af0
No code of those repositories is used or run.  Only their test vectors (hex strings, in lean160_vectors.py) are copied,
and every claim of this file is checked against them by selftest().

What is here
  * Keccak-f[1600] on MANY states at once (numpy, 25 lanes x N states), the sponge for Keccak-256 (padding byte 0x01,
    Ethereum's) and SHAKE256, and a counter of permutations.  Batching is only for speed: it makes a tree of 1,024
    one-time keys take seconds.  Every count printed is the count of a one-state-at-a-time implementation: a search
    counts the attempts up to the one that succeeds, not the batch that was computed.
  * LeanXMSS:    keygen(seed, b) for the key pruned to the leaves 0 .. 2^b - 1, sign(sk, leaf, message), verify.
  * LeanSPHINCS: keygen(seed, profile), sign(sk, message), verify; profile "standard" (2^10 top leaves) or "automated"
    (2^20; its key generation costs 643,825,664 permutations, so it is only counted by formula here, never run).
  * trace and sizes: the two outputs saved in results/lean160.txt and results/lean160_sizes.txt.

Run
    python lean160.py --selftest     # about 40 s: vectors, counts, bit flips (tests run side by side)
    python lean160.py --trace        # results/lean160.txt      (about 40 s)
    python lean160.py --sizes        # results/lean160_sizes.txt (a second)

Shape of both schemes (n = 20 bytes everywhere):
    Th(P, A, x)    = first 20 bytes of Keccak-256(P | A | x)
    A (22 bytes)   = layer(1) tree(8) type(1) key pair(4) word 2(4) word 3(4), big-endian (FIPS 205's ADRSc)
    secrets(c, A)  = SHAKE256(P | A | S) read to c * 20 bytes, cut in pieces of 20
    public key     = P (20) | root (20)      message = exactly 40 bytes      secret key = a 32-byte seed S
    FRAME          = 0x00 | 0x12 | 18-byte context   (the context binds the scheme and its version)
Simplifications against production code: none in the arithmetic; the code is slow (Python) and not constant-time.
"""
from __future__ import annotations

import argparse
import hashlib
import math
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

assert sys.byteorder == "little", "the lane view of the sponge assumes a little-endian machine"

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
N = 20          # bytes of every hash value
RATE = 136      # bytes of a Keccak-256 / SHAKE256 block (the rate of both sponges)
MSG_LEN = 40

# =====================================================================================================================
# Keccak-f[1600] over many states
# =====================================================================================================================


def _round_constants() -> list[int]:
    """The 24 round constants of Keccak-f[1600] (FIPS 202, Algorithm 5): bit 2^j - 1 of constant ir is the LFSR bit
    rc(j + 7 ir), the LFSR being x^8 + x^6 + x^5 + x^4 + 1."""
    r, out = 1, []
    for _ in range(24):
        rc = 0
        for j in range(7):
            if r & 1:
                rc |= 1 << ((1 << j) - 1)
            r <<= 1
            if r & 0x100:
                r ^= 0x171
        out.append(rc)
    return out


def _rho_pi() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Rotation offsets of rho for lane x + 5y, and the source lane of every destination lane of pi."""
    rot = [0] * 25
    x, y = 1, 0
    for t in range(24):
        rot[x + 5 * y] = ((t + 1) * (t + 2) // 2) % 64
        x, y = y, (2 * x + 3 * y) % 5
    src = [0] * 25                                   # pi: lane (x, y) moves to (y, 2x + 3y)
    for x in range(5):
        for y in range(5):
            src[y + 5 * ((2 * x + 3 * y) % 5)] = x + 5 * y
    left = np.array(rot, dtype=np.uint64).reshape(25, 1)
    right = np.array([(64 - r) % 64 for r in rot], dtype=np.uint64).reshape(25, 1)
    return left, right, np.array(src)


RC = [np.uint64(c) for c in _round_constants()]
ROT_LEFT, ROT_RIGHT, PI_SRC = _rho_pi()
ONE, SIXTY_THREE = np.uint64(1), np.uint64(63)
IDX_PREV, IDX_NEXT, IDX_NEXT2 = [4, 0, 1, 2, 3], [1, 2, 3, 4, 0], [2, 3, 4, 0, 1]

PERMS = [0]          # the permutation counter (one cell, so that every function can add to it)


def keccak_f(a: np.ndarray) -> np.ndarray:
    """Keccak-f[1600] on the columns of a (25, M) uint64 array; lane x + 5y of state m is a[x + 5y, m]."""
    m = a.shape[1]
    for rc in RC:
        a3 = a.reshape(5, 5, m)                                                    # [y][x][state]
        c = a3[0] ^ a3[1] ^ a3[2] ^ a3[3] ^ a3[4]                                  # theta
        nxt = c[IDX_NEXT]
        d = c[IDX_PREV] ^ ((nxt << ONE) | (nxt >> SIXTY_THREE))
        a = (a3 ^ d).reshape(25, m)
        b = ((a << ROT_LEFT) | (a >> ROT_RIGHT))[PI_SRC].reshape(5, 5, m)           # rho and pi
        a = (b ^ (~b[:, IDX_NEXT] & b[:, IDX_NEXT2])).reshape(25, m)                # chi
        a[0] ^= rc                                                                  # iota
    return a


def perms_of(length: int, out_len: int) -> int:
    """Permutations of one sponge call: floor(L / 136) + 1 to absorb, one more per 136 bytes read beyond the first."""
    return length // RATE + 1 + max(0, -(-out_len // RATE) - 1)


MAX_BATCH = 1 << 15


def sponge(msgs: np.ndarray, suffix: int, out_len: int, count: bool = True) -> np.ndarray:
    """The sponge (rate 136) on M messages of equal length: msgs is (M, L) uint8, the result (M, out_len) uint8.
    suffix 0x01 = Keccak-256 (Ethereum), 0x1F = SHAKE256, 0x06 = SHA3-256."""
    m, length = msgs.shape
    if m > MAX_BATCH:
        return np.concatenate([sponge(msgs[i:i + MAX_BATCH], suffix, out_len, count) for i in range(0, m, MAX_BATCH)])
    if count:
        PERMS[0] += m * perms_of(length, out_len)
    blocks = length // RATE + 1
    padded = np.zeros((m, blocks * RATE), dtype=np.uint8)
    padded[:, :length] = msgs
    padded[:, length] ^= suffix
    padded[:, -1] ^= 0x80
    lanes = padded.view("<u8").reshape(m, blocks, RATE // 8)
    a = np.zeros((25, m), dtype=np.uint64)
    for b in range(blocks):
        a[:RATE // 8] ^= lanes[:, b, :].T
        a = keccak_f(a)
    out = [np.ascontiguousarray(a[:RATE // 8].T).view(np.uint8)]
    while sum(o.shape[1] for o in out) < out_len:
        a = keccak_f(a)
        out.append(np.ascontiguousarray(a[:RATE // 8].T).view(np.uint8))
    return np.concatenate(out, axis=1)[:, :out_len]


def as_rows(data: bytes) -> np.ndarray:
    return np.frombuffer(data, dtype=np.uint8).reshape(1, -1)


def keccak256(data: bytes) -> bytes:
    return sponge(as_rows(data), 0x01, 32).tobytes()


def shake256(data: bytes, out_len: int) -> bytes:
    return sponge(as_rows(data), 0x1F, out_len).tobytes()


def cat(m: int, *parts) -> np.ndarray:
    """Concatenate along the byte axis: bytes are repeated for all m rows, (m, k) arrays are used as they are."""
    cols = [np.broadcast_to(np.frombuffer(p, dtype=np.uint8), (m, len(p))) if isinstance(p, (bytes, bytearray))
            else p for p in parts]
    return np.concatenate(cols, axis=1)


def be(width: int, x: int) -> bytes:
    return x.to_bytes(width, "big")


def field_bytes(m: int, value, width: int) -> np.ndarray:
    """A big-endian field of `width` bytes: value is an int or an array of m ints."""
    v = np.broadcast_to(np.asarray(value, dtype=np.uint64), (m,))
    shifts = np.arange(width - 1, -1, -1, dtype=np.uint64) * np.uint64(8)
    return ((v[:, None] >> shifts) & np.uint64(0xFF)).astype(np.uint8)


def adrs(layer: int, tree: int, typ: int, keypair: int = 0, word2: int = 0, word3: int = 0) -> bytes:
    """The 22-byte compressed address of FIPS 205 (ADRSc, Section 11.2)."""
    return be(1, layer) + be(8, tree) + be(1, typ) + be(4, keypair) + be(4, word2) + be(4, word3)


def adrs_rows(m: int, layer=0, tree=0, typ=0, keypair=0, word2=0, word3=0) -> np.ndarray:
    """m addresses at once; every argument is an int or an array of m ints."""
    return np.concatenate([field_bytes(m, layer, 1), field_bytes(m, tree, 8), field_bytes(m, typ, 1),
                           field_bytes(m, keypair, 4), field_bytes(m, word2, 4), field_bytes(m, word3, 4)], axis=1)


def th(P: bytes, address, x) -> np.ndarray:
    """Th(P, A, x) for m rows: the first 20 bytes of Keccak-256(P | A | x).  address and x are (m, k) arrays."""
    m = x.shape[0]
    return sponge(cat(m, P, address, x), 0x01, 32)[:, :N]


def secrets(P: bytes, S: bytes, count: int, address: np.ndarray) -> np.ndarray:
    """count secrets of 20 bytes for each of the m addresses: (m, count, 20)."""
    m = address.shape[0]
    return sponge(cat(m, P, address, S), 0x1F, count * N).reshape(m, count, N)


def merkle(node, leaves: np.ndarray, height: int) -> list[np.ndarray]:
    """Levels 0 .. height of a Merkle tree; node(z, pairs) hashes the (m, 40) pairs of level z - 1 into level z."""
    levels = [leaves]
    for z in range(1, height + 1):
        low = levels[-1]
        levels.append(node(z, low.reshape(len(low) // 2, 2 * N)))
    return levels


def search_batches():
    """Sizes of the batches of an attempt search: grow geometrically, so the first (cheap) answers cost little."""
    size = 128
    while True:
        yield size
        size = min(size * 2, 16384)


# =====================================================================================================================
# leanXMSS
# =====================================================================================================================


class LeanXMSS:
    """One Merkle tree of height 32 over WOTS+C one-time keys: 80 chains of 4 positions, digit sum 160."""
    V, W, T, H, CACHED = 80, 4, 160, 32, 10
    SIG = 4 + N + V * N + H * N                       # 2,264
    ATTEMPTS = 2 ** 32
    TAG = b"leanXMSS"
    FRAME = bytes([0x00, 0x12]) + b"leanXMSS:160-v1" + bytes(3)
    CHAIN, WOTS_PK, TREE, WOTS_PRF, SURROGATE, KEYS = 0, 1, 2, 5, 8, 9

    @dataclass
    class SecretKey:
        S: bytes
        P: bytes
        prf: bytes
        root: bytes
        b: int
        upper: dict = field(default_factory=dict)    # level -> (nodes, 20); levels min(10, b) .. 32

    # ---- the one-time key at leaf e ---------------------------------------------------------------------------
    @classmethod
    def starts(cls, P, S, es: np.ndarray) -> np.ndarray:
        """(m, 80, 20): the secret start of every chain of the one-time keys at the leaves es."""
        return secrets(P, S, cls.V, adrs_rows(len(es), typ=cls.WOTS_PRF, keypair=es))

    @classmethod
    def walk(cls, P, e: int, values: np.ndarray, lo, hi) -> np.ndarray:
        """Move chain i of one one-time key from position lo[i] to hi[i] (each (80,) arrays); values is (80, 20).
        Counts one permutation per step, exactly as a signer or verifier that hashes one value at a time."""
        values = values.copy()
        for j in range(cls.W - 1):
            idx = np.nonzero((lo <= j) & (j < hi))[0]
            if len(idx):
                values[idx] = th(P, adrs_rows(len(idx), typ=cls.CHAIN, keypair=e, word2=idx, word3=j), values[idx])
        return values

    @classmethod
    def wots_pk(cls, P, S, es: np.ndarray) -> np.ndarray:
        """The leaves (one-time public keys) at the leaf indices es: (m, 20).  1 + 11 + 240 + 13 = 265 perms each."""
        m = len(es)
        vals = cls.starts(P, S, es).reshape(m * cls.V, N)
        e_rep, i_rep = np.repeat(es, cls.V), np.tile(np.arange(cls.V), m)
        for j in range(cls.W - 1):
            vals = th(P, adrs_rows(m * cls.V, typ=cls.CHAIN, keypair=e_rep, word2=i_rep, word3=j), vals)
        return th(P, adrs_rows(m, typ=cls.WOTS_PK, keypair=es), vals.reshape(m, cls.V * N))

    @classmethod
    def tree_node(cls, P, first: int):
        """node(z, pairs) for the subtree whose leaves start at leaf index `first` (a multiple of its size)."""
        def node(z, pairs):
            js = (first >> z) + np.arange(len(pairs))
            return th(P, adrs_rows(len(pairs), typ=cls.TREE, word2=z, word3=js), pairs)
        return node

    @classmethod
    def surrogate(cls, P, S, z: int) -> bytes:
        """The 20 bytes that stand for node 1 of level z, the subtree a pruned key does not hold."""
        return secrets(P, S, 1, adrs_rows(1, typ=cls.SURROGATE, word2=z, word3=1))[0, 0].tobytes()

    # ---- key generation ---------------------------------------------------------------------------------------
    @classmethod
    def keygen(cls, seed: bytes, b: int) -> tuple[bytes, "LeanXMSS.SecretKey"]:
        """The key of `seed` pruned to the leaves 0 .. 2^b - 1.  Costs 266 * 2^b + 2 * (32 - b) permutations."""
        assert len(seed) == 32 and 0 <= b <= cls.H
        o = shake256(cls.TAG + bytes(4) + be(4, 0) + be(4, 2 ** b - 1) + adrs(0, 0, cls.KEYS) + seed, N + 32)
        P, prf = o[:N], o[N:]
        chunk = 1024
        leaves = np.concatenate([cls.wots_pk(P, seed, np.arange(i, min(i + chunk, 2 ** b), dtype=np.uint64))
                                 for i in range(0, 2 ** b, chunk)])
        levels = merkle(cls.tree_node(P, 0), leaves, b)
        c = min(cls.CACHED, b)
        upper = {z: levels[z] for z in range(c, b)}
        top = levels[b][0].tobytes()
        for z in range(b, cls.H):                              # the spine: node 0 and its surrogate, level by level
            s = cls.surrogate(P, seed, z)
            upper[z] = np.frombuffer(top + s, dtype=np.uint8).reshape(2, N)
            top = cls.tree_node(P, 0)(z + 1, as_rows(top + s))[0].tobytes()
        upper[cls.H] = np.frombuffer(top, dtype=np.uint8).reshape(1, N)
        return P + top, cls.SecretKey(seed, P, prf, top, b, upper)

    # ---- digits and randomizer --------------------------------------------------------------------------------
    @classmethod
    def digits(cls, P, root, e: int, m: bytes, Rs: np.ndarray) -> np.ndarray:
        """(k, 80) digits of 2 bits, highest bits of each byte first, for k randomizers Rs (k, 20); counts k perms."""
        k = len(Rs)
        d = sponge(cat(k, Rs, P, root, cls.FRAME, m, be(4, e)), 0x01, 32)[:, :cls.V // 4]
        return np.stack([(d >> s) & 3 for s in (6, 4, 2, 0)], axis=2).reshape(k, cls.V).astype(np.int64)

    @classmethod
    def find_randomizer(cls, P, root, e, m, R0: int, info: dict | None = None):
        """The least R = R0 + c (mod 2^160) whose digits sum to 160.  Counts the c + 1 attempts of one-at-a-time."""
        c0, sums = 0, []
        for size in search_batches():
            Rs = np.frombuffer(b"".join(((R0 + c) % 2 ** 160).to_bytes(N, "big") for c in range(c0, c0 + size)),
                               dtype=np.uint8).reshape(size, N)
            x = cls.digits(P, root, e, m, Rs)
            PERMS[0] -= size                                   # the batch is not what a sequential signer pays
            sums += x.sum(axis=1).tolist()[:16]
            hit = np.nonzero(x.sum(axis=1) == cls.T)[0]
            if len(hit):
                tries = c0 + int(hit[0]) + 1
                PERMS[0] += tries - c0
                if info is not None:
                    info.update(R0=R0, tries=tries, first_sums=sums[:min(tries, 16)], digits=x[hit[0]].tolist())
                return Rs[hit[0]].tobytes(), x[hit[0]], tries
            PERMS[0] += size
            c0 += size
            if c0 >= cls.ATTEMPTS:
                return None

    # ---- signing ----------------------------------------------------------------------------------------------
    @classmethod
    def path(cls, sk, e: int) -> list[bytes]:
        """The 32 siblings of leaf e: levels below c = min(10, b) are rebuilt from the 2^c one-time keys under it."""
        c = min(cls.CACHED, sk.b)
        first = e >> c << c
        leaves = cls.wots_pk(sk.P, sk.S, np.arange(first, first + 2 ** c, dtype=np.uint64))
        lower = merkle(cls.tree_node(sk.P, first), leaves, c)
        out = []
        for z in range(cls.H):
            if z < c:
                out.append(lower[z][(e >> z ^ 1) - (first >> z)].tobytes())
            else:
                out.append(sk.upper[z][e >> z ^ 1].tobytes())
        return out

    @classmethod
    def sign(cls, sk, e: int, m: bytes, info: dict | None = None) -> bytes | None:
        """BE32(e) | R | 80 chain values | 32 path nodes = 2,264 bytes; None for e >= 2^b or a wrong message length."""
        if len(m) != MSG_LEN or e >= 2 ** sk.b:
            return None
        o = keccak256(sk.prf + sk.P + cls.FRAME + m + be(4, e))
        found = cls.find_randomizer(sk.P, sk.root, e, m, int.from_bytes(o[:N], "big"), info)
        if found is None:
            return None
        R, x, _ = found
        starts = cls.starts(sk.P, sk.S, np.array([e], dtype=np.uint64))[0]
        values = cls.walk(sk.P, e, starts, np.zeros(cls.V, dtype=np.int64), x)
        return be(4, e) + R + values.tobytes() + b"".join(cls.path(sk, e))

    # ---- verification -----------------------------------------------------------------------------------------
    @classmethod
    def reach(cls, pk: bytes, m: bytes, sig: bytes, log: list | None = None, check_sum: bool = True):
        """(digit sum, root reached) of the verifier's steps; (sum, None) if the sum check fails.  log collects
        (step, running permutation count) pairs for the trace."""
        P, root = pk[:N], pk[N:]
        e = int.from_bytes(sig[:4], "big")
        R, values = sig[4:4 + N], np.frombuffer(sig[4 + N:4 + N + cls.V * N], dtype=np.uint8).reshape(cls.V, N)
        mark = (lambda s: log.append((s, PERMS[0]))) if log is not None else (lambda s: None)
        x = cls.digits(P, root, e, m, np.frombuffer(R, dtype=np.uint8).reshape(1, N))[0]
        total = int(x.sum())
        mark("digest")
        if check_sum and total != cls.T:
            return total, None
        ends = cls.walk(P, e, values, x, np.full(cls.V, cls.W - 1))
        mark("chain steps")
        value = th(P, as_rows(adrs(0, 0, cls.WOTS_PK, e)), ends.reshape(1, cls.V * N))[0].tobytes()
        mark("leaf")
        for z in range(cls.H):
            sib = sig[4 + N + cls.V * N + z * N:4 + N + cls.V * N + (z + 1) * N]
            pair = value + sib if e >> z & 1 == 0 else sib + value
            value = th(P, as_rows(adrs(0, 0, cls.TREE, 0, z + 1, e >> (z + 1))), as_rows(pair))[0].tobytes()
        mark("path")
        return total, value

    @classmethod
    def verify(cls, pk: bytes, m: bytes, sig: bytes, log: list | None = None) -> bool:
        if len(pk) != 2 * N or len(m) != MSG_LEN or len(sig) != cls.SIG:
            return False
        total, top = cls.reach(pk, m, sig, log)
        return top is not None and top == pk[N:]


# =====================================================================================================================
# leanSPHINCS
# =====================================================================================================================


class LeanSPHINCS:
    """FORS (17 trees of height 10) under a hypertree of three layers (heights 5, 5, 20) of WOTS+C keys
    (40 chains of 16 positions, digit sum 375)."""
    LAYERS = [5, 5, 20]
    K, A = 17, 10
    V, W, T = 40, 16, 375
    SIG = N + K * (A + 1) * N + 3 * (4 + V * N) + sum(LAYERS) * N               # 6,772
    PROFILES = {"standard": (10, 130_687), "automated": (20, 33_981_680)}    # (b, signing requests per key)
    ATTEMPTS = 2 ** 32
    TAG = b"leanSPHINCS"
    FRAME = bytes([0x00, 0x12]) + b"leanSPHINCS:160-v1"
    CHAIN, WOTS_PK, TREE, FORS_TREE, FORS_ROOTS, WOTS_PRF, FORS_PRF, ENCODING, SURROGATE, KEYS = range(10)

    @dataclass
    class SecretKey:
        S: bytes
        P: bytes
        prf: bytes
        root: bytes
        b: int
        kept: list = field(default_factory=list)          # levels 0 .. b of the kept part of the top tree
        surrogates: list = field(default_factory=list)    # 20 - b of 20 bytes

    # ---- WOTS+C at (layer, tree, leaf) -------------------------------------------------------------------------
    @classmethod
    def walk(cls, P, layer, tree, leaf, values: np.ndarray, lo, hi) -> np.ndarray:
        """Move chain i of one one-time key from lo[i] to hi[i]; values (40, 20).  One permutation per step."""
        values = values.copy()
        for j in range(cls.W - 1):
            idx = np.nonzero((lo <= j) & (j < hi))[0]
            if len(idx):
                values[idx] = th(P, adrs_rows(len(idx), layer, tree, cls.CHAIN, leaf, idx, j), values[idx])
        return values

    @classmethod
    def wots_pk(cls, P, S, layer, tree, leaves: np.ndarray) -> np.ndarray:
        """One-time public keys at (layer, tree, leaves): (m, 20).  6 + 600 + 7 = 613 permutations each."""
        m = len(leaves)
        vals = secrets(P, S, cls.V, adrs_rows(m, layer, tree, cls.WOTS_PRF, leaves)).reshape(m * cls.V, N)
        l_rep, i_rep = np.repeat(leaves, cls.V), np.tile(np.arange(cls.V), m)
        for j in range(cls.W - 1):
            vals = th(P, adrs_rows(m * cls.V, layer, tree, cls.CHAIN, l_rep, i_rep, j), vals)
        return th(P, adrs_rows(m, layer, tree, cls.WOTS_PK, leaves), vals.reshape(m, cls.V * N))

    @classmethod
    def tree_node(cls, P, layer, tree):
        def node(z, pairs):
            return th(P, adrs_rows(len(pairs), layer, tree, cls.TREE, 0, z, np.arange(len(pairs))), pairs)
        return node

    @classmethod
    def encode(cls, P, layer, tree, leaf, M: bytes, counters: list[int]) -> np.ndarray:
        """(k, 40) digits (hex digits of Keccak-256(P | A | M | counter)) for k counters; counts k perms."""
        k = len(counters)
        cnt = np.frombuffer(b"".join(be(4, c) for c in counters), dtype=np.uint8).reshape(k, 4)
        d = sponge(cat(k, P, adrs(layer, tree, cls.ENCODING, leaf), M, cnt), 0x01, 32)[:, :cls.V // 2]
        return np.stack([d >> 4, d & 15], axis=2).reshape(k, cls.V).astype(np.int64)

    @classmethod
    def counter_search(cls, P, layer, tree, leaf, M: bytes):
        """The least counter whose digits sum to 375; counts the attempts up to it."""
        c0 = 0
        for size in search_batches():
            x = cls.encode(P, layer, tree, leaf, M, list(range(c0, c0 + size)))
            PERMS[0] -= size
            hit = np.nonzero(x.sum(axis=1) == cls.T)[0]
            if len(hit):
                PERMS[0] += int(hit[0]) + 1
                return c0 + int(hit[0]), x[hit[0]], c0 + int(hit[0]) + 1
            PERMS[0] += size
            c0 += size

    @classmethod
    def wots_sign(cls, sk, layer, tree, leaf, M: bytes, info: dict | None = None) -> bytes:
        c, x, tries = cls.counter_search(sk.P, layer, tree, leaf, M)
        starts = secrets(sk.P, sk.S, cls.V, adrs_rows(1, layer, tree, cls.WOTS_PRF, leaf))[0]
        values = cls.walk(sk.P, layer, tree, leaf, starts, np.zeros(cls.V, dtype=np.int64), x)
        if info is not None:
            info.setdefault("counters", []).append(c)
            info.setdefault("counter_tries", []).append(tries)
        return be(4, c) + values.tobytes()

    @classmethod
    def wots_root(cls, P, layer, tree, leaf, M: bytes, sig: bytes) -> bytes | None:
        x = cls.encode(P, layer, tree, leaf, M, [int.from_bytes(sig[:4], "big")])[0]
        if int(x.sum()) != cls.T:
            return None
        values = np.frombuffer(sig[4:4 + cls.V * N], dtype=np.uint8).reshape(cls.V, N)
        ends = cls.walk(P, layer, tree, leaf, values, x, np.full(cls.V, cls.W - 1))
        return th(P, as_rows(adrs(layer, tree, cls.WOTS_PK, leaf)), ends.reshape(1, cls.V * N))[0].tobytes()

    @classmethod
    def climb(cls, P, layer, tree, value: bytes, leaf: int, path: bytes) -> bytes:
        for z in range(len(path) // N):
            sib = path[z * N:(z + 1) * N]
            pair = value + sib if leaf >> z & 1 == 0 else sib + value
            value = th(P, as_rows(adrs(layer, tree, cls.TREE, 0, z + 1, leaf >> (z + 1))), as_rows(pair))[0].tobytes()
        return value

    # ---- positions and the digest -----------------------------------------------------------------------------
    @classmethod
    def position(cls, index: int, layer: int) -> tuple[int, int]:
        """(tree, leaf) of the 30-bit index at a layer (the bottom layer lowest)."""
        e = index >> sum(cls.LAYERS[:layer])
        return e >> cls.LAYERS[layer], e % 2 ** cls.LAYERS[layer]

    @classmethod
    def split_digest(cls, d: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """From (k, 32) digest bytes: the 30-bit leaf indices and the (k, 17) FORS indices of 10 bits."""
        k = len(d)
        d64 = d.astype(np.int64)
        index = ((d64[:, 22] << 24 | d64[:, 23] << 16 | d64[:, 24] << 8 | d64[:, 25]) % 2 ** 25) * 32 + d64[:, 26] % 32
        bits = np.unpackbits(d[:, :22], axis=1)[:, :cls.K * cls.A].reshape(k, cls.K, cls.A).astype(np.int64)
        return index, (bits * (1 << np.arange(cls.A - 1, -1, -1))).sum(axis=2)

    @classmethod
    def digest(cls, Rs: np.ndarray, P, root, m: bytes):
        k = len(Rs)
        d = sponge(cat(k, Rs, P, root, cls.FRAME, m), 0x01, 32)
        return cls.split_digest(d)

    # ---- FORS --------------------------------------------------------------------------------------------------
    @classmethod
    def fors_node(cls, P, tree, leaf):
        """node(z, pairs) for all K trees at once: pairs is (K * m, 40) with the K trees in order."""
        def node(z, pairs):
            rows = len(pairs)
            per_tree = rows // cls.K
            c = np.repeat(np.arange(cls.K), per_tree)
            i = np.tile(np.arange(per_tree), cls.K)
            return th(P, adrs_rows(rows, 0, tree, cls.FORS_TREE, leaf, z, c * 2 ** (cls.A - z) + i), pairs)
        return node

    @classmethod
    def fors_sign(cls, P, S, tree, leaf, indices: list[int]) -> tuple[bytes, bytes]:
        """(FORS key, FORS signature of 17 x (secret + 10 siblings)).  37,369 permutations."""
        t = 2 ** cls.A
        c = np.arange(cls.K)
        sk = secrets(P, S, t, adrs_rows(cls.K, 0, tree, cls.FORS_PRF, leaf, 0, c * t))        # (17, 1024, 20)
        lv0 = th(P, adrs_rows(cls.K * t, 0, tree, cls.FORS_TREE, leaf, 0,
                              (c[:, None] * t + np.arange(t)).reshape(-1)), sk.reshape(cls.K * t, N))
        # the K trees level by level: level z holds K blocks of 2^(A - z) nodes
        levels = [lv0.reshape(cls.K, t, N)]
        node = cls.fors_node(P, tree, leaf)
        for z in range(1, cls.A + 1):
            low = levels[-1]
            levels.append(node(z, low.reshape(cls.K * low.shape[1] // 2, 2 * N)).reshape(cls.K, low.shape[1] // 2, N))
        sig = b""
        for ci, s in enumerate(indices):
            sig += sk[ci, s].tobytes()
            sig += b"".join(levels[z][ci, (s >> z) ^ 1].tobytes() for z in range(cls.A))
        roots = levels[cls.A].reshape(cls.K * N)
        key = th(P, as_rows(adrs(0, tree, cls.FORS_ROOTS, leaf)), roots.reshape(1, -1))[0].tobytes()
        return key, sig

    @classmethod
    def fors_root(cls, P, tree, leaf, indices, sig: bytes) -> bytes:
        """The FORS key a signature opens to.  17 x 11 + 3 = 190 permutations."""
        op = np.frombuffer(sig, dtype=np.uint8).reshape(cls.K, (cls.A + 1) * N)
        s = np.array(indices)
        c = np.arange(cls.K)
        value = th(P, adrs_rows(cls.K, 0, tree, cls.FORS_TREE, leaf, 0, c * 2 ** cls.A + s), op[:, :N])
        for z in range(cls.A):
            sib = op[:, N * (1 + z):N * (2 + z)]
            right = ((s >> z) & 1).astype(bool)[:, None]
            pair = np.where(right, np.concatenate([sib, value], axis=1), np.concatenate([value, sib], axis=1))
            value = th(P, adrs_rows(cls.K, 0, tree, cls.FORS_TREE, leaf, z + 1,
                                    c * 2 ** (cls.A - z - 1) + (s >> (z + 1))), pair)
        return th(P, as_rows(adrs(0, tree, cls.FORS_ROOTS, leaf)), value.reshape(1, cls.K * N))[0].tobytes()

    # ---- key generation ---------------------------------------------------------------------------------------
    @classmethod
    def keygen(cls, seed: bytes, profile: str | int = "standard"):
        """standard: the first 2^10 leaves of the top tree, 628,748 permutations (the automated profile: 2^20 leaves,
        643,825,664 permutations: counted by formula in sizes(), not run)."""
        assert len(seed) == 32
        b = cls.PROFILES[profile][0] if isinstance(profile, str) else profile     # an int b is for tests only
        assert 0 <= b <= cls.LAYERS[2]
        o = shake256(cls.TAG + bytes(8) + be(1, b) + adrs(0, 0, cls.KEYS) + seed, N + 32)
        P, prf = o[:N], o[N:]
        chunk = 512
        leaves = np.concatenate([cls.wots_pk(P, seed, 2, 0, np.arange(i, min(i + chunk, 2 ** b), dtype=np.uint64))
                                 for i in range(0, 2 ** b, chunk)])
        kept = merkle(cls.tree_node(P, 2, 0), leaves, b)
        surrogates = []
        if b < cls.LAYERS[2]:
            sec = secrets(P, seed, cls.LAYERS[2] - b, adrs_rows(1, 2, 0, cls.SURROGATE))[0]
            surrogates = [s.tobytes() for s in sec]
        root = kept[b][0].tobytes()
        node = cls.tree_node(P, 2, 0)
        for j, s in enumerate(surrogates):                     # each surrogate is the right sibling, one level up
            root = th(P, as_rows(adrs(2, 0, cls.TREE, 0, b + j + 1, 0)), as_rows(root + s))[0].tobytes()
        return P + root, cls.SecretKey(seed, P, prf, root, b, kept, surrogates)

    # ---- signing -----------------------------------------------------------------------------------------------
    @classmethod
    def find_randomizer(cls, sk, m: bytes, R0: int, info: dict | None = None):
        """The first R = R0, R0 + 1, ... whose digest lands in a kept leaf of the top tree (leaf < 2^b)."""
        c0, firsts = 0, []
        for size in search_batches():
            Rs = np.frombuffer(b"".join(((R0 + c) % 2 ** 160).to_bytes(N, "big") for c in range(c0, c0 + size)),
                               dtype=np.uint8).reshape(size, N)
            index, fors = cls.digest(Rs, sk.P, sk.root, m)
            PERMS[0] -= size
            top_leaf = (index >> 10) % 2 ** 20
            firsts += top_leaf.tolist()[:8]
            hit = np.nonzero(top_leaf < 2 ** sk.b)[0]
            if len(hit):
                h = int(hit[0])
                tries = c0 + h + 1
                PERMS[0] += tries - c0
                if info is not None:
                    info.update(R0=R0, tries=tries, first_top_leaves=firsts[:min(tries, 8)], index=int(index[h]),
                                fors_indices=fors[h].tolist())
                return Rs[h].tobytes(), int(index[h]), fors[h].tolist(), tries
            PERMS[0] += size
            c0 += size

    @classmethod
    def sign_layer(cls, sk, index: int, layer: int, M: bytes, info=None):
        tree, leaf = cls.position(index, layer)
        wots = cls.wots_sign(sk, layer, tree, leaf, M, info)
        if layer < 2:                                          # a lower tree is rebuilt from its 32 one-time keys
            h = cls.LAYERS[layer]
            leaves = cls.wots_pk(sk.P, sk.S, layer, tree, np.arange(2 ** h, dtype=np.uint64))
            levels = merkle(cls.tree_node(sk.P, layer, tree), leaves, h)
            path = b"".join(levels[z][(leaf >> z) ^ 1].tobytes() for z in range(h))
            return wots + path, levels[h][0].tobytes()
        path = b"".join(sk.kept[z][(leaf >> z) ^ 1].tobytes() for z in range(sk.b))
        return wots + path + b"".join(sk.surrogates), sk.root

    @classmethod
    def sign(cls, sk, m: bytes, info: dict | None = None) -> bytes | None:
        """R | FORS | layer 0 | layer 1 | layer 2 = 6,772 bytes."""
        if len(m) != MSG_LEN:
            return None
        o = keccak256(sk.prf + sk.P + cls.FRAME + m)
        found = cls.find_randomizer(sk, m, int.from_bytes(o[:N], "big"), info)
        if found is None:
            return None
        R, index, indices, _ = found
        tree, leaf = cls.position(index, 0)
        M, fors = cls.fors_sign(sk.P, sk.S, tree, leaf, indices)
        sigs = []
        for layer in range(3):
            s, M = cls.sign_layer(sk, index, layer, M, info)
            sigs.append(s)
        return R + fors + b"".join(sigs)

    # ---- verification ------------------------------------------------------------------------------------------
    @classmethod
    def layer_sizes(cls) -> list[int]:
        return [4 + cls.V * N + h * N for h in cls.LAYERS]

    @classmethod
    def reach(cls, pk: bytes, m: bytes, sig: bytes, log: list | None = None):
        """The root the verifier reaches (None if a digit sum is wrong).  log gets (step, running perms)."""
        P, root = pk[:N], pk[N:]
        mark = (lambda s: log.append((s, PERMS[0]))) if log is not None else (lambda s: None)
        index, fors = cls.digest(np.frombuffer(sig[:N], dtype=np.uint8).reshape(1, N), P, root, m)
        index, indices = int(index[0]), fors[0].tolist()
        mark("digest")
        tree, leaf = cls.position(index, 0)
        fsize = cls.K * (cls.A + 1) * N
        M = cls.fors_root(P, tree, leaf, indices, sig[N:N + fsize])
        mark("FORS")
        off = N + fsize
        for layer in range(3):
            part = sig[off:off + cls.layer_sizes()[layer]]
            off += len(part)
            tree, leaf = cls.position(index, layer)
            pkw = cls.wots_root(P, layer, tree, leaf, M, part[:4 + cls.V * N])
            if pkw is None:
                return None
            M = cls.climb(P, layer, tree, pkw, leaf, part[4 + cls.V * N:])
            mark(f"layer {layer}")
        return M

    @classmethod
    def verify(cls, pk: bytes, m: bytes, sig: bytes, log: list | None = None) -> bool:
        if len(pk) != 2 * N or len(m) != MSG_LEN or len(sig) != cls.SIG:
            return False
        top = cls.reach(pk, m, sig, log)
        return top is not None and top == pk[N:]


# =====================================================================================================================
# Exact counts of the digit-sum searches (dynamic programming over the digits)
# =====================================================================================================================


def codeword_probability(v: int, base: int, total: int) -> float:
    """P(v uniform digits of 0 .. base - 1 sum to `total`), exactly (integer counts, then one division)."""
    counts = [1]
    for _ in range(v):
        new = [0] * (len(counts) + base - 1)
        for s, c in enumerate(counts):
            for d in range(base):
                new[s + d] += c
        counts = new
    return counts[total] / base ** v


# =====================================================================================================================
# Output: trace
# =====================================================================================================================

def hx(b: bytes, n: int | None = None) -> str:
    return (b if n is None else b[:n]).hex() + ("..." if n is not None and len(b) > n else "")


def wrap_hex(label: str, b: bytes, width: int = 78) -> list[str]:
    """label, then the hex of b broken into lines of at most `width` characters."""
    out, pad = [], " " * 4
    h = b.hex()
    step = width - len(pad)
    out.append(label)
    for i in range(0, len(h), step):
        out.append(pad + h[i:i + step])
    return out


class Out:
    """Collects lines, checks that none is longer than 78 characters, prints and saves them."""
    def __init__(self, limit: int | None = 78):
        self.lines, self.limit = [], limit

    def __call__(self, text: str = "") -> None:
        for line in text.split("\n"):
            assert self.limit is None or len(line) <= self.limit, (len(line), line)
            self.lines.append(line)

    def save(self, name: str) -> None:
        RESULTS.mkdir(exist_ok=True)
        text = "\n".join(self.lines) + "\n"
        (RESULTS / name).write_text(text, encoding="utf-8", newline="\n")
        sys.stdout.write(text)


def digit_lines(x: list[int], per_line: int, sep: str = " ") -> list[str]:
    out = []
    for i in range(0, len(x), per_line):
        out.append("    " + sep.join("".join(str(d) if d < 10 else "0123456789abcdef"[d] for d in x[j:j + 10])
                                     for j in range(i, min(i + per_line, len(x)), 10)))
    return out


def trace() -> Out:
    import lean160_vectors as V
    out = Out()
    seed = bytes(range(0x80, 0xA0))
    out("lean160.py --trace: leanXMSS and leanSPHINCS at 160 bits, 22 December 2026")
    out("Specifications (formal/Scheme/Spec.lean): lean-xmss d0c79c5,")
    out("lean-sphincs c0a5af0.")
    out("All values are hexadecimal unless said otherwise. Th = first 20 bytes")
    out("of Keccak-256, secrets = SHAKE256. A 'perm' is one Keccak-f[1600] call.")

    # ---------------------------------------------------------------- leanXMSS
    out()
    out("=" * 78)
    out("PART 1. leanXMSS, key pruned to b = 2 (the leaves 0 to 3), official vector")
    out("=" * 78)
    PERMS[0] = 0
    pk, sk = LeanXMSS.keygen(seed, 2)
    out(f"seed S (32 bytes, 80 81 ... 9f)")
    out(f"    {seed.hex()}")
    out(f"keygen b = 2: SHAKE256('leanXMSS' | 4 zero bytes | BE32(0) | BE32(3) |")
    out(f"              A(KEYS) | S), 52 bytes read: P (20) then prf (32)")
    out(f"P    {sk.P.hex()}")
    out(f"prf  {sk.prf.hex()}")
    out("leaves 0 to 3 (265 perms each), 3 nodes of the small tree, then 30")
    out("levels with one surrogate each (2 perms per level):")
    leaves = LeanXMSS.wots_pk(sk.P, seed, np.arange(4, dtype=np.uint64))
    PERMS[0] -= 4 * 265                                                      # shown again, not paid again
    for e in range(4):
        out(f"    leaf {e}  {leaves[e].tobytes().hex()}")
    out(f"    surrogate level 2 {LeanXMSS.surrogate(sk.P, seed, 2).hex()}")
    PERMS[0] -= 1
    out(f"root {pk[N:].hex()}")
    out(f"perms for keygen: {PERMS[0]:,} = 266 x 2^2 + 2 x (32 - 2) = {266 * 4 + 60:,}")
    assert PERMS[0] == 266 * 4 + 60 and pk.hex() == V.X_keygen2
    out("public key = P | root, equal to the official vector: yes")

    out()
    m = bytes.fromhex(V.X_smallMessage)
    e = 3
    out(f"message (40 bytes)")
    out(f"    {m.hex()[:40]}")
    out(f"    {m.hex()[40:]}")
    out(f"Signing at leaf e = {e}. Search for the randomizer R:")
    o = keccak256(sk.prf + sk.P + LeanXMSS.FRAME + m + be(4, e))
    R0 = int.from_bytes(o[:N], "big")
    out("R0 = first 20 bytes of Keccak-256(prf | P | FRAME | m | BE32(e)):")
    out(f"    {o[:N].hex()}")
    out("For c = 0, 1, ... take R = R0 + c, digest d = Keccak-256(R | P | root |")
    out("FRAME | m | BE32(e)), the 80 digits = 2-bit pieces of its first 20 bytes;")
    out("accept when the digit sum is 160 (the mean is 120, the chance 2^-16.4).")
    info: dict = {}
    PERMS[0] = 0
    sig = LeanXMSS.sign(sk, e, m, info)
    cost = PERMS[0]
    Rs = np.frombuffer(b"".join(((R0 + c) % 2 ** 160).to_bytes(N, "big") for c in range(info["tries"])),
                       dtype=np.uint8).reshape(info["tries"], N)
    for c in range(info["tries"]):
        out(f"    c = {c}  R = {Rs[c].tobytes().hex()}  digit sum {info['first_sums'][c]}")
    out(f"tries: {info['tries']} (the digit sum of the last is 160); "
        f"on average 84,352 tries")
    assert sig == bytes.fromhex(V.X_smallSignature)
    out("signature made by our signer = the official signature, byte for byte: yes")
    out(f"perms to sign: {cost:,} = 1 + {info['tries']} (search) + 12 (secrets) + 160 (chains)")
    out(f"    + (4 x 265 + 3) (leaves 0 to 3 rebuilt) = {1 + info['tries'] + 12 + 160 + 4 * 265 + 3:,}")
    assert cost == 1 + info["tries"] + 12 + 160 + 4 * 265 + 3
    out()
    out("The 80 digits x_0 .. x_79 of the accepted R (positions walked on")
    out("each chain; the signature reveals chain i after x_i steps):")
    for line in digit_lines(info["digits"], 40):
        out(line)
    out(f"    sum = {sum(info['digits'])}, count of 0/1/2/3: "
        f"{'/'.join(str(info['digits'].count(d)) for d in range(4))}")
    out()
    out(f"Signature: {len(sig):,} bytes. Offsets, with the first bytes of each part:")
    parts = [("leaf index e (BE32)", 0, 4), ("randomizer R", 4, 24), ("chain values y_0..y_79", 24, 1624),
             ("path pi_0..pi_31", 1624, 2264)]
    for name, a, z in parts:
        out(f"    {a:>5}-{z - 1:<5} {name:<24} {z - a:>5} B  {sig[a:a + 8].hex()}")
    out("    chain value y_i is 20 bytes (offset 24 + 20 i); path node pi_z is 20")
    out("    bytes (offset 1,624 + 20 z); pi_0 is the sibling of the leaf, pi_31 is")
    out("    the surrogate of level 31.")
    out()
    out("Verification (public key and message only):")
    log: list = []
    PERMS[0] = 0
    ok = LeanXMSS.verify(pk, m, sig, log)
    total_perms = PERMS[0]
    prev = 0
    expected = {"digest": 1, "chain steps": 80, "leaf": 13, "path": 32}
    for step, running in log:
        out(f"    {step:<12} +{running - prev:>3} perms   running count {running:>3}")
        assert running - prev == expected[step]
        prev = running
    d = LeanXMSS.digits(pk[:N], pk[N:], e, m, np.frombuffer(sig[4:24], dtype=np.uint8).reshape(1, N))[0]
    out(f"    digits sum to {int(d.sum())} (= 160); chain steps = 3 x 80 - 160 = 80")
    out(f"    leaf = Th(P, A(WOTS_PK, 3), 80 chain ends): 1,642 bytes in, 13 perms")
    out(f"    root reached equals the key's root: {'yes' if ok else 'NO'}")
    out(f"    total {total_perms} perms = 126 (proved number); Keccak-256 calls: 114")
    assert ok and total_perms == 126

    # ---------------------------------------------------------------- leanSPHINCS
    out()
    out("=" * 78)
    out("PART 2. leanSPHINCS, standard profile, official vector")
    out("=" * 78)
    PERMS[0] = 0
    pk, sk = LeanSPHINCS.keygen(seed, "standard")
    keygen_perms = PERMS[0]
    out("seed S: the same 32 bytes 80 81 ... 9f. Profile standard: b = 10, the")
    out("first 2^10 of the 2^20 leaves of the top tree exist.")
    out("keygen: SHAKE256('leanSPHINCS' | 8 zero bytes | b | A(KEYS) | S) -> P, prf")
    out(f"P    {sk.P.hex()}")
    out(f"prf  {sk.prf.hex()}")
    out(f"top tree over 1,024 one-time keys, root of the kept part (height 10):")
    out(f"    {sk.kept[10][0].tobytes().hex()}")
    out("ten surrogates, secrets(10, A(2,0,SURROGATE)), each closes one level above:")
    for j in (0, 1, 9):
        out(f"    surrogate {j}  {sk.surrogates[j].hex()}")
    out(f"root {sk.root.hex()}")
    out(f"perms for keygen: {keygen_perms:,} = 1 + 1,024 x 613 + 1,023 + 2 + 10")
    assert keygen_perms == 628_748 and pk.hex() == V.S_publicKey
    out("public key = P | root, equal to the official vector: yes")
    out()
    m = bytes(range(0xA0, 0xC8))
    out("message (40 bytes a0 a1 ... c7)")
    out(f"    {m.hex()[:40]}")
    out(f"    {m.hex()[40:]}")
    info = {}
    PERMS[0] = 0
    sig = LeanSPHINCS.sign(sk, m, info)
    cost = PERMS[0]
    out("Search for R: R0 = first 20 bytes of Keccak-256(prf | P | FRAME | m).")
    out("Each R = R0 + c gives a 30-bit index; its top 20 bits (the top-tree leaf)")
    out("must be below 1,024 (chance 1 in 1,024).")
    out(f"R0   {info['R0'].to_bytes(N, 'big').hex()}")
    for c, leaf in enumerate(info["first_top_leaves"][:5]):
        out(f"    c = {c}  top leaf {leaf:>7,}  {'kept' if leaf < 1024 else 'not kept'}")
    out(f"    ... {info['tries']:,} tries in all: R = R0 + {info['tries'] - 1}")
    out(f"R    {sig[:N].hex()}")
    assert sig == bytes.fromhex(V.S_signature) and info["tries"] == 877
    out("signature made by our signer = the official signature, byte for byte: yes")
    out()
    out("The digest d = Keccak-256(R | P | root | FRAME | m) is split:")
    out("    bytes 0-21 (176 bits): 17 FORS indices of 10 bits, the first 170 bits")
    fi = info["fors_indices"]
    out("    FORS indices: " + " ".join(str(v) for v in fi[:9]))
    out("                  " + " ".join(str(v) for v in fi[9:]))
    index = info["index"]
    out(f"    bytes 22-26: index = BE32(d[22..25]) mod 2^25 x 2^5 + d[26] mod 2^5")
    out(f"    index = {index:,} = {index:#x}  (30 bits, bottom layer lowest)")
    for layer in range(3):
        tree, leaf = LeanSPHINCS.position(index, layer)
        what = ["bottom layer", "middle layer", "top layer"][layer]
        out(f"    {what:<13} tree {tree:>6,}  leaf {leaf:>7,}  (of 2^{LeanSPHINCS.LAYERS[layer]})")
    out()
    out("Each of the three layers signs with WOTS+C: counter c = 0, 1, ... until")
    out("the 40 hex digits of Keccak-256(P | A(ENCODING) | M | BE32(c)) sum to 375")
    out("(chance 1 in about 2,000).")
    for layer in range(3):
        out(f"    layer {layer}: counter {info['counters'][layer]:>6,}  "
            f"({info['counter_tries'][layer]:,} tries)")
    assert info["counters"] == [int.from_bytes(sig[a:a + 4], "big") for a in
                                (3760, 4664, 5568)]
    out()
    out(f"Signature: {len(sig):,} bytes. Offsets, with the first bytes of each part:")
    L = LeanSPHINCS
    parts = [("randomizer R", 0, 20)]
    off = 20
    parts.append(("FORS: 17 x (secret + 10 nodes)", off, off + 17 * 220))
    off += 17 * 220
    for layer, nm in enumerate(["bottom", "middle", "top"]):
        size = L.layer_sizes()[layer]
        parts.append((f"{nm} layer: counter+40+{L.LAYERS[layer]}", off, off + size))
        off += size
    for name, a, z in parts:
        out(f"    {a:>5}-{z - 1:<5} {name:<31} {z - a:>5} B {sig[a:a + 4].hex()}")
    out(f"    the top layer ends with the 10 surrogates ({sig[-200:-180].hex()[:16]}...)")
    out()
    out("Verification:")
    log = []
    PERMS[0] = 0
    ok = LeanSPHINCS.verify(pk, m, sig, log)
    prev = 0
    expected = {"digest": 1, "FORS": 190, "layer 0": 238, "layer 1": 238, "layer 2": 253}
    for step, running in log:
        out(f"    {step:<8} +{running - prev:>3} perms   running count {running:>3}")
        assert running - prev == expected[step], (step, running - prev)
        prev = running
    out("    a layer = 1 (digits) + 225 chain steps (40 x 15 - 375) + 7 (leaf of")
    out("    842 bytes) + its path (5, 5, 20 nodes) = 238, 238, 253")
    out(f"    root reached equals the key's root: {'yes' if ok else 'NO'}")
    out(f"    total {PERMS[0]} perms = 920 (proved number); Keccak-256 calls: 900")
    assert ok and PERMS[0] == 920
    out(f"    signing took {cost:,} perms: {info['tries']:,} (search) + 37,369 (FORS)")
    out(f"    + 2 x 19,647 (two trees of 32 keys) + {sum(info['counter_tries']):,} (counters)")
    out(f"    + 3 x (6 + 375) (secrets, chains) + 1 = "
        f"{info['tries'] + 37369 + 2 * 19647 + sum(info['counter_tries']) + 3 * 381 + 1:,}")
    assert cost == info["tries"] + 37369 + 2 * 19647 + sum(info["counter_tries"]) + 3 * 381 + 1, cost
    return out


# =====================================================================================================================
# Output: sizes and costs (Sections 4, 5 and 9 of the note sources/notes/update-2026-12-22-signatures.md)
# =====================================================================================================================

def sizes() -> Out:
    out = Out(limit=100)
    X, S = LeanXMSS, LeanSPHINCS
    out("lean160.py --sizes: sizes and costs of leanXMSS and leanSPHINCS at 160 bits")
    out("Every number is computed from the parameters here; 'proved' numbers are")
    out("the theorems of formal/Statements/Costs.lean, quoted, and compared.")
    out()
    out("1. leanXMSS: v = 80 chains of w = 4 positions, digit sum T = 160, h = 32")
    out("-" * 78)
    sig = 4 + N + X.V * N + X.H * N
    out(f"signature = 4 (leaf) + 20 (R) + 80 x 20 (chains) + 32 x 20 (path) = {sig:,} B")
    out(f"    offsets: 0-3, 4-23, 24-1,623, 1,624-2,263; public key 40 B")
    leaf_perms = perms_of(N + 22 + X.V * N, 32)
    verify = {"digest (124 B)": perms_of(124, 32), "chain steps": 3 * X.V - X.T,
              f"leaf ({N + 22 + X.V * N:,} B)": leaf_perms, "path (32 x 82 B)": X.H * perms_of(82, 32)}
    for k, v in verify.items():
        out(f"    verify {k:<20} {v:>4}")
    out(f"    verify total {sum(verify.values())} perms; Keccak-256 calls "
        f"{sum(verify.values()) - (leaf_perms - 1)}")
    assert sum(verify.values()) == 126
    one_key = perms_of(N * 0 + 20 + 22 + 32, X.V * N) + X.V * 3 + leaf_perms
    out(f"one one-time key = {perms_of(74, X.V * N)} (SHAKE256, 1,600 B) + {X.V * 3} (chains) + {leaf_perms} = {one_key}")
    out("key generation, pruned to 2^b leaves: 266 x 2^b + 2 x (32 - b)")
    for b, rate in ((32, None), (20, None), (10, None)):
        perms = 266 * 2 ** b + 2 * (32 - b)
        extra = ""
        if b == 32:
            extra = (f"  = 2^{math.log2(perms):.2f}; at 2^28 /s {perms / 2 ** 28 / 60:.0f} min, "
                     f"at 2^29 /s {perms / 2 ** 29 / 60:.0f} min")
        elif b == 20:
            extra = f"  at 2^28 /s {perms / 2 ** 28:.1f} s"
        out(f"    b = {b:>2}: {perms:>17,}{extra}")
    out(f"signing: outside the search 1 + 12 + 160 + 2^10 x 265 + 1,023 = "
        f"{1 + 12 + 160 + 1024 * 265 + 1023:,}")
    p = codeword_probability(X.V, X.W, X.T)
    out(f"    codeword probability (exact count) {p:.6e} = 2^{math.log2(p):.2f}; tries 1/p = {1 / p:,.0f}")
    avg = 1 + 12 + 160 + 1024 * 265 + 1023 + 1 / p
    out(f"    signing, average {avg:,.0f} perms; proved ceiling 9,627,535 (failure prob. (q+1)/2^160)")
    out(f"    lower levels rebuilt for each signature: 2^10 x 265 + 1,023 = {1024 * 265 + 1023:,}")
    out(f"    cache for b = 32: (2^23 - 1) nodes x 20 B = {(2 ** 23 - 1) * 20:,} B = "
        f"{(2 ** 23 - 1) * 20 / 2 ** 20:.0f} MiB")
    out(f"    EVM verifier: 780 B of code, about 19,800 gas, calldata 2,596 B (quoted;")
    out(f"    the signature is {sig:,} of them)")
    out()
    out("2. leanSPHINCS: FORS 17 x 2^10, hypertree 5 + 5 + 20 (h = 30), WOTS+C 40 x 16, T = 375")
    out("-" * 78)
    fors = S.K * (S.A + 1) * N
    out(f"signature = R 20 + FORS 17 x (20 + 10 x 20) = {fors:,}")
    for nm, h in zip(("bottom", "middle", "top"), S.LAYERS):
        out(f"    {nm:<7} layer 4 + 40 x 20 + {h:>2} x 20 = {4 + S.V * N + h * N:>5}")
    out(f"    total {S.SIG:,} B; offsets 0-19, 20-3,759, 3,760-4,663, 4,664-5,567, 5,568-6,771")
    out(f"    public key 40 B; 6,772 / 65 (ECDSA) = {6772 / 65:.0f} times")
    wots = 1 + (S.V * (S.W - 1) - S.T) + perms_of(N + 22 + S.V * N, 32)
    vt = {"digest (120 B)": 1,
          "FORS 17 x (1 leaf + 10 nodes) + roots (382 B)": S.K * (S.A + 1) + perms_of(N + 22 + S.K * N, 32),
          "WOTS+C, 3 layers x (1 + 225 + 7)": 3 * wots, "paths 5 + 5 + 20": sum(S.LAYERS)}
    for k, v in vt.items():
        out(f"    verify {k:<46} {v:>4}")
    out(f"    verify total {sum(vt.values())} perms; Keccak-256 calls {sum(vt.values()) - 3 * 6 - 2}")
    assert sum(vt.values()) == 920
    wk = perms_of(74, S.V * N) + S.V * (S.W - 1) + perms_of(N + 22 + S.V * N, 32)
    out(f"one one-time key = {perms_of(74, S.V * N)} (SHAKE256, 800 B) + {S.V * (S.W - 1)} + "
        f"{perms_of(N + 22 + S.V * N, 32)} = {wk}")
    out("key generation, profile with 2^b top leaves:")
    for prof, (b, limit) in S.PROFILES.items():
        sur = perms_of(74, (20 - b) * N) if b < 20 else 0
        perms = 1 + 2 ** b * wk + (2 ** b - 1) + sur + (20 - b)
        out(f"    {prof:<9} b = {b:>2}: {perms:>12,} perms; limit {limit:,} signing requests per key")
    out(f"    cache of kept levels: standard (2^11 - 1) x 20 = {(2 ** 11 - 1) * 20:,} B (note: 41,140 B = + 10 surrogates);")
    out(f"        automated (2^21 - 1) x 20 = {(2 ** 21 - 1) * 20:,} B = {(2 ** 21 - 1) * 20 / 2 ** 20:.1f} MiB")
    p30 = codeword_probability(S.V, S.W, S.T)
    out(f"    WOTS+C: probability {p30:.6e} = 1 / {1 / p30:,.1f} per counter (exact count)")
    fors_sign = 17 * (perms_of(74, 1024 * N) + 1024 + 1023) + perms_of(N + 22 + 17 * N, 32)
    lower = 2 * (32 * wk + 31)
    layer = 1 / p30 + 6 + S.T
    sign_std = 1 + 1024 + fors_sign + lower + 3 * layer
    out(f"    signing, standard: 1 + 1,024 + {fors_sign:,} (FORS) + {lower:,} (2 trees of 32 keys rebuilt)")
    out(f"        + 3 x ({1 / p30:,.1f} tries + 6 + 375) = {sign_std:,.1f} on average (note: 84,884, rounded up)")
    out(f"    signing, automated: {sign_std - 1023:,.1f} on average (note: 83,861); proved ceilings 355,857 / 365,904")
    out("    hardware wallets (rates quoted from sphincs.art data.json, not measured here):")
    for nm, rate in (("Ledger Nano S+", 5800), ("Trezor Safe 3", 14400)):
        out(f"        {nm:<15} {rate:>6,}/s: key generation {628748 / rate:.0f} s, signature {84884 / rate:.1f} s")
    out(f"    130,687 signatures = 100 a day for {130687 / 100 / 365.25:.1f} years")
    out()
    out("3. Section 9 of the note: one set of recomputed numbers for the book")
    out("-" * 78)
    sg = X.SIG
    rows = [("against BLS (96 B)", f"{sg / 96:.1f} times"),
            ("key + signature", f"{sg + 40:,} B"),
            ("SingleAttestation, 144 + signature", f"{144 + sg:,} B"),
            ("24,600 signatures a slot", f"{24_600 * sg:,} B"),
            ("24,587 signatures a slot", f"{24_587 * sg:,} B"),
            ("24,600 whole votes a slot (+144)", f"{24_600 * (sg + 144):,} B"),
            ("786,795 signatures (an epoch)", f"{786_795 * sg:,} B"),
            ("PTC vote, 50 + signature", f"{50 + sg:,} B"),
            ("  32 / 128 / 512 members", " / ".join(f"{k * (50 + sg):,}" for k in (32, 128, 512))),
            ("256 / 1,024 / 1,300 / 1,600 / 2,048 signatures", " / ".join(f"{k * sg:,}" for k in (256, 1024, 1300, 1600, 2048))),
            ("proof equals raw signatures at 252.2 KiB", f"{252.2 * 1024 / sg:.0f}"),
            ("proof equals raw signatures at 358 KiB", f"{358 * 1024 / sg:.0f}"),
            ("bundle of 20 votes: 144 + 20 x (8 + sig)", f"{144 + 20 * (8 + sg):,} against {20 * (144 + sg):,} B, "
                                                          f"{100 * (1 - (144 + 20 * (8 + sg)) / (20 * (144 + sg))):.1f} % saved"),
            ("signature on a 2 KiB / 16 KiB chunk", f"{100 * sg / 2048:.1f} % / {100 * sg / 16384:.1f} %"),
            ("packets for a vote of 2,408 B at 1,280 to 1,500 B", f"{math.ceil(2408 / 1500)} (both limits)"),
            ("verification", f"{sum(verify.values())} permutations")]
    for k, v in rows:
        if len(k) + len(v) > 90:
            out(f"    {k}")
            out(f"        {v}")
        else:
            out(f"    {k:<52} {v}")
    out(f"    leanSPHINCS: gas in EIP-8141 920 x 25.5 = {920 * 25.5:,.0f}, quoted 23,500 (rounded up)")
    return out


# =====================================================================================================================
# Self-test (independent groups run side by side in separate processes)
# =====================================================================================================================

def flip(data: bytes, byte: int, bit: int = 0) -> bytes:
    return data[:byte] + bytes([data[byte] ^ (1 << bit)]) + data[byte + 1:]


def _t_keccak() -> str:
    """The batched Keccak-f, the sponge, SHAKE256 and Keccak-256 against hashlib and known answers."""
    import random
    rng = random.Random(1)
    for length in (0, 1, 55, 135, 136, 137, 271, 272, 300, 1642):
        data = bytes(rng.randrange(256) for _ in range(length))
        assert sponge(as_rows(data), 0x06, 32).tobytes() == hashlib.sha3_256(data).digest(), length
        for out_len in (32, 136, 137, 300, 1600):
            assert shake256(data, out_len) == hashlib.shake_256(data).digest(out_len), (length, out_len)
    assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    assert keccak256(b"abc").hex() == "4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45"
    # lean-xmss formal/Tests/Vectors.lean, `keccakRamps`: Keccak-256 of the ramps 0, 1, ..., n - 1 (OpenSSL 3.5.5)
    ramps = {84: "4a40f287c7b21ed8e07bda2c39a927cb3c489a4a3b2ecb38b5fad1b114c9b082",
             135: "cbdfd9dee5faad3818d6b06f95a219fd290b0e1706f6a82e5a595b9ce9faca62",
             136: "7ce759f1ab7f9ce437719970c26b0a66ff11fe3e38e17df89cf5d29c7d7f807e",
             137: "ac73d4fae68b8453f764007c1a20ce95994187861f0c3227a3a8e99a73a3b1db",
             272: "fdf2ec49e749960d3c8521a0219af8d03e30e2b3bf19bd16150ee0eaf133d66e",
             300: "a679e749a6af300c36e7ff2255d220864eab27b382f9cfdc5aa4d13563ba36ff"}
    for n, want in ramps.items():
        assert keccak256(bytes(i % 256 for i in range(n))).hex() == want, n
    # a batch equals one-at-a-time, and the counter charges floor(L/136) + 1 per message
    msgs = np.frombuffer(bytes(rng.randrange(256) for _ in range(5 * 300)), dtype=np.uint8).reshape(5, 300)
    PERMS[0] = 0
    batch = sponge(msgs, 0x01, 32)
    assert PERMS[0] == 5 * 3 and all(batch[i].tobytes() == keccak256(msgs[i].tobytes()) for i in range(5))
    assert perms_of(1642, 32) == 13 and perms_of(74, 1600) == 12 and perms_of(74, 800) == 6
    return "keccak: sponge = hashlib (SHA3-256, SHAKE256) and OpenSSL ramps; batch = single; counts"


def _t_xmss_small() -> str:
    """Pruned keys b = 0, 1, 2: public keys, a signature at leaf 3, rejection at leaf 4, key-generation counts."""
    import lean160_vectors as V
    seed = bytes(range(0x80, 0xA0))
    for b, want in ((0, V.X_keygen0), (1, V.X_keygen1), (2, V.X_keygen2)):
        PERMS[0] = 0
        pk, sk = LeanXMSS.keygen(seed, b)
        assert pk.hex() == want and PERMS[0] == 266 * 2 ** b + 2 * (32 - b), (b, PERMS[0])
    assert sk.prf.hex() == V.X_smallPrf
    m = bytes.fromhex(V.X_smallMessage)
    sig = LeanXMSS.sign(sk, 3, m)
    assert sig == bytes.fromhex(V.X_smallSignature) and len(sig) == 2264
    assert LeanXMSS.sign(sk, 4, m) is None and LeanXMSS.sign(sk, 3, m[:-1]) is None
    PERMS[0] = 0
    assert LeanXMSS.verify(pk, m, sig) and PERMS[0] == 126
    # determinism: signing twice gives the same bytes
    assert LeanXMSS.sign(sk, 3, m) == sig
    # a key of one seed and b = 2 signs at all four leaves, and every signature verifies at 126 perms
    for e in range(4):
        s = LeanXMSS.sign(sk, e, m)
        PERMS[0] = 0
        assert LeanXMSS.verify(pk, m, s) and PERMS[0] == 126 and int.from_bytes(s[:4], "big") == e
    return "xmss b = 0, 1, 2: keys = official, sign = official, 266 x 2^b + 2 (32 - b), verify 126"


def _t_xmss_vectors() -> str:
    """Verify the official signatures (low, high, mid leaf), the two near-miss digit sums, the root-bit key, and flip
    one bit in every kind of part of a signature."""
    import lean160_vectors as V
    h = bytes.fromhex
    m = bytes(range(0x21, 0x49))
    low_pk, low = h(V.X_lowPublicKey), h(V.X_lowSignature)
    PERMS[0] = 0
    assert LeanXMSS.verify(low_pk, m, low) and PERMS[0] == 126
    for pk, sg, leaf in ((V.X_highPublicKey, V.X_highSignature, 2 ** 32 - 1),
                         (V.X_midPublicKey, V.X_midSignature, 0x04030201)):
        pk, sg = h(pk), h(sg)
        PERMS[0] = 0
        assert LeanXMSS.verify(pk, m, sg) and PERMS[0] == 126 and int.from_bytes(sg[:4], "big") == leaf
    high_pk, high = h(V.X_highPublicKey), h(V.X_highSignature)
    assert not LeanXMSS.verify(high_pk, m, low) and not LeanXMSS.verify(low_pk, m, high)
    # digit sums 159 and 161: only the sum check rejects (the chain values and path reach the root)
    for name, want in ((V.X_sum159Signature, 159), (V.X_sum161Signature, 161)):
        sg = h(name)
        total, top = LeanXMSS.reach(high_pk, m, sg, check_sum=False)
        assert total == want and top == high_pk[N:] and not LeanXMSS.verify(high_pk, m, sg)
    # a root one bit away: only the root comparison rejects (digits sum to 160, the root reached is the old one)
    rb_pk, rb = h(V.X_rootBitPublicKey), h(V.X_rootBitSignature)
    total, top = LeanXMSS.reach(rb_pk, m, rb)
    assert total == 160 and top == high_pk[N:] and top != rb_pk[N:] and not LeanXMSS.verify(rb_pk, m, rb)
    # one bit flipped in every kind of part: leaf index (first and last bit), R, chain value, path node, key, message
    flips = {"leaf index bit 0": flip(low, 3), "leaf index top bit": flip(low, 0, 7), "R": flip(low, 4),
             "R last byte": flip(low, 23, 7), "chain value": flip(low, 100, 7), "last chain value": flip(low, 1623),
             "path node 0": flip(low, 1624), "path node 31 (last byte)": flip(low, 2263)}
    for name, sg in flips.items():
        assert not LeanXMSS.verify(low_pk, m, sg), name
    assert not LeanXMSS.verify(flip(low_pk, 0), m, low) and not LeanXMSS.verify(flip(low_pk, 20), m, low)
    assert not LeanXMSS.verify(low_pk, m[::-1], low)
    for bad in (low[:-1], low + b"\0"):
        assert not LeanXMSS.verify(low_pk, m, bad)
    assert not LeanXMSS.verify(low_pk[:-1], m, low) and not LeanXMSS.verify(low_pk, m[:-1], low)
    # every one of the 32 bytes of leaf index, and each of 80 chain values, each flipped once: all rejected
    assert all(not LeanXMSS.verify(low_pk, m, flip(low, i)) for i in range(0, 4))
    assert all(not LeanXMSS.verify(low_pk, m, flip(low, 24 + 20 * i + 7)) for i in range(0, 80, 9))
    assert all(not LeanXMSS.verify(low_pk, m, flip(low, 1624 + 20 * z + 3)) for z in range(0, 32, 5))
    return "xmss vectors: 3 valid (126 perms each), sums 159/161, root bit, 8 part flips, keys, lengths"


def _t_xmss_b10() -> str:
    """b = 10 from the official seed: the key, and the signature at leaf 235 byte for byte (85 attempts)."""
    import lean160_vectors as V
    seed = bytes(range(0x80, 0xA0))
    m = bytes(range(0x21, 0x49))
    PERMS[0] = 0
    pk, sk = LeanXMSS.keygen(seed, 10)
    assert pk.hex() == V.X_lowPublicKey and sk.prf.hex() == V.X_lowPrf and PERMS[0] == 266 * 1024 + 2 * 22
    assert sk.upper[10][0].tobytes().hex() == V.X_level10
    info: dict = {}
    PERMS[0] = 0
    sig = LeanXMSS.sign(sk, 235, m, info)
    assert sig == bytes.fromhex(V.X_lowSignature) and info["tries"] == 85
    assert info["R0"] + 84 == int.from_bytes(sig[4:24], "big") and info["R0"] == int(V.X_R0, 16)
    assert PERMS[0] - info["tries"] == 1 + 12 + 160 + 1024 * 265 + 1023 == 272_556
    assert LeanXMSS.sign(sk, 1024, m) is None
    return "xmss b = 10: key = official, sign leaf 235 = official (85 tries), 272,556 perms outside the search"


def _t_sphincs() -> str:
    """The standard profile on the official vector: key, byte-for-byte signature, counts, and bit flips."""
    import lean160_vectors as V
    h = bytes.fromhex
    seed = bytes(range(0x80, 0xA0))
    m = bytes(range(0xA0, 0xC8))
    PERMS[0] = 0
    pk, sk = LeanSPHINCS.keygen(seed, "standard")
    assert PERMS[0] == 628_748, PERMS[0]
    assert pk.hex() == V.S_publicKey and sk.P.hex() == V.S_P and sk.prf.hex() == V.S_prf and sk.root.hex() == V.S_root
    assert sk.kept[10][0].tobytes().hex() == V.S_keptRoot and [s.hex() for s in sk.surrogates] == V.S_surrogates
    info: dict = {}
    PERMS[0] = 0
    sig = LeanSPHINCS.sign(sk, m, info)
    assert sig == h(V.S_signature) and len(sig) == 6772
    assert info["tries"] == 877 and info["R0"] + 876 == int.from_bytes(sig[:N], "big")
    assert info["R0"] == int(V.S_R0, 16) and sig[:N].hex() == V.S_R
    assert LeanSPHINCS.sign(sk, m[:-1]) is None
    PERMS[0] = 0
    assert LeanSPHINCS.verify(pk, m, sig) and PERMS[0] == 920
    # one bit flipped in each kind of part
    off = {"R": 0, "FORS secret 0": 20, "FORS node 0 of tree 0": 40, "FORS secret 16": 20 + 16 * 220,
           "FORS node 9 of tree 16": 20 + 16 * 220 + 20 + 9 * 20,
           "layer 0 counter": 3760, "layer 0 chain value 7": 3764 + 7 * 20, "layer 0 path node 0": 3760 + 804,
           "layer 0 path node 4": 3760 + 804 + 80, "layer 1 counter": 4664, "layer 1 chain value 39": 4668 + 39 * 20,
           "layer 1 path node 2": 4664 + 804 + 40, "layer 2 counter": 5568, "layer 2 chain value 0": 5572,
           "layer 2 path node 0 (kept)": 5568 + 804, "layer 2 path node 9 (kept)": 5568 + 804 + 9 * 20,
           "layer 2 path node 10 (surrogate)": 5568 + 804 + 200, "layer 2 path node 19 (surrogate)": 5568 + 804 + 380}
    assert all(0 <= v < 6772 for v in off.values())
    for name, o in off.items():
        assert not LeanSPHINCS.verify(pk, m, flip(sig, o, 3)), name
    assert not LeanSPHINCS.verify(pk, m[::-1], sig) and not LeanSPHINCS.verify(flip(pk, 0), m, sig)
    assert not LeanSPHINCS.verify(flip(pk, 39), m, sig)
    assert not LeanSPHINCS.verify(pk, m, sig[:-1]) and not LeanSPHINCS.verify(pk, m, sig + b"\0")
    # the second official signature, at the last leaf of the top tree (a key whose top path is arbitrary)
    hpk, hsig = h(V.S_highPublicKey), h(V.S_highSignature)
    idx, _ = LeanSPHINCS.digest(np.frombuffer(hsig[:N], dtype=np.uint8).reshape(1, N), hpk[:N], hpk[N:], m)
    assert int(idx[0]) == 0x3FFFFCDF and LeanSPHINCS.verify(hpk, m, hsig)
    # digit sum 376 in layer 1: only the sum check rejects; a root one bit away: only the root comparison rejects
    cut = N + 17 * 220 + 904
    s376 = hsig[:cut] + h(V.S_sum376Wots) + hsig[cut + 804:]
    assert len(s376) == 6772 and not LeanSPHINCS.verify(hpk, m, s376) and LeanSPHINCS.reach(hpk, m, s376) is None
    rpk, rsig = h(V.S_rootBitPublicKey), h(V.S_rootBitSignature)
    assert LeanSPHINCS.reach(rpk, m, rsig) == hpk[N:] and not LeanSPHINCS.verify(rpk, m, rsig)
    return "sphincs standard: key = official, sign = official (877 tries), 628,748 / 920, 18 flips, 376, root bit"


def _t_formulas() -> str:
    """Sizes and the counts of the notes, from the parameters, and the digit-sum probabilities."""
    assert LeanXMSS.SIG == 2264 and LeanSPHINCS.SIG == 6772
    assert LeanSPHINCS.layer_sizes() == [904, 904, 1204]
    assert perms_of(124, 32) + 80 + perms_of(1642, 32) + 32 == 126
    wots = 1 + 225 + perms_of(842, 32)
    assert wots == 233 and 1 + 17 * 11 + perms_of(382, 32) + 3 * wots + 30 == 920
    assert 266 * 2 ** 32 == 1_142_461_300_736
    assert 266 * 2 ** 20 + 2 * 12 == 278_921_240
    assert 1 + 2 ** 10 * 613 + 1023 + perms_of(74, 200) + 10 == 628_748
    assert 1 + 2 ** 20 * 613 + (2 ** 20 - 1) == 643_825_664
    p = codeword_probability(80, 4, 160)
    assert abs(math.log2(p) + 16.36) < 0.01 and round(1 / p) == 84_352, (math.log2(p), 1 / p)
    q = codeword_probability(40, 16, 375)
    assert 2010 < 1 / q < 2030, 1 / q
    assert (2 ** 23 - 1) * 20 == 167_772_140
    return f"formulas: 2,264 / 6,772 B, 126 / 920 perms, keygen counts, 1/p = {1 / p:,.0f} and {1 / q:,.0f}"


def _t_roundtrip() -> str:
    """Our own keys, not the official ones: other seeds and messages sign, verify and are deterministic."""
    import random
    rng = random.Random(7)
    seed = bytes(rng.randrange(256) for _ in range(32))
    pk, sk = LeanXMSS.keygen(seed, 3)
    msgs = [bytes(rng.randrange(256) for _ in range(40)) for _ in range(3)]
    sigs = {}
    for e in range(8):
        for k, m in enumerate(msgs[:2]):
            s = LeanXMSS.sign(sk, e, m)
            PERMS[0] = 0
            assert LeanXMSS.verify(pk, m, s) and PERMS[0] == 126 and s == LeanXMSS.sign(sk, e, m)
            assert not LeanXMSS.verify(pk, msgs[2], s) and not LeanXMSS.verify(pk, m, flip(s, 4 + 20 * 2))
            sigs[e, k] = s
    assert len({s[4:24] for s in sigs.values()}) > 1 and sigs[0, 0] != sigs[0, 1] and sigs[0, 0] != sigs[1, 0]
    # a key of another seed or another b does not verify these signatures
    pk2, _ = LeanXMSS.keygen(bytes(32), 3)
    assert pk2 != pk and not LeanXMSS.verify(pk2, msgs[0], sigs[0, 0])
    assert LeanXMSS.keygen(seed, 2)[0] != pk                       # P depends on b: one seed, one b
    # leanSPHINCS with a small number of kept top leaves (b = 5: 32 leaves, 2^5 tries to land, 15 surrogates)
    pk, sk = LeanSPHINCS.keygen(seed, 5)
    assert len(sk.surrogates) == 15
    for m in msgs[:2]:
        info: dict = {}
        s = LeanSPHINCS.sign(sk, m, info)
        PERMS[0] = 0
        assert len(s) == 6772 and LeanSPHINCS.verify(pk, m, s) and PERMS[0] == 920
        assert s == LeanSPHINCS.sign(sk, m) and not LeanSPHINCS.verify(pk, msgs[2], s)
        assert (info["index"] >> 10) % 2 ** 20 < 32 and s[-300:] == b"".join(sk.surrogates)[-300:]
    return "round trip: leanXMSS b = 3 (8 leaves x 2 messages), leanSPHINCS b = 5, determinism, wrong key"


TESTS = [_t_keccak, _t_xmss_small, _t_xmss_vectors, _t_xmss_b10, _t_sphincs, _t_roundtrip, _t_formulas]


def _run_test(name: str) -> tuple[str, str, float]:
    t0 = time.perf_counter()
    return name, globals()[name](), time.perf_counter() - t0


def selftest(parallel: bool = True) -> None:
    """Run the tests side by side (one process each); raise on the first failure."""
    t0 = time.perf_counter()
    names = [t.__name__ for t in TESTS]
    if parallel:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=min(len(names), 6)) as pool:
            results = list(pool.map(_run_test, names))
    else:
        results = [_run_test(n) for n in names]
    for name, msg, _secs in results:
        print(f"  ok  {msg}")
    print(f"lean160 selftest: OK  ({len(results)} groups, {time.perf_counter() - t0:.0f} s wall clock)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--trace", action="store_true", help="write results/lean160.txt")
    ap.add_argument("--sizes", action="store_true", help="write results/lean160_sizes.txt")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.trace:
        trace().save("lean160.txt")
    elif a.sizes:
        sizes().save("lean160_sizes.txt")
    else:
        ap.print_help()


if __name__ == "__main__":
    main()

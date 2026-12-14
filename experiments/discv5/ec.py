"""secp256k1 for the discv5 "v4" identity scheme: keys, ECDH, ECDSA signing and verification.

Curve: y^2 = x^3 + 7 over the prime field p = 2^256 - 2^32 - 977, base point G of prime order n.

What discv5 uses (discv5-theory.md, "Identity-Specific Cryptography in the Handshake"):
  * public keys travel compressed: 33 bytes, prefix 02 (even y) or 03 (odd y), then x;
  * ecdh(pubkey, privkey) is the shared point privkey * pubkey, also written in compressed form
    (33 bytes), which is the input key material of HKDF;
  * id-signature = ECDSA over sha256(id-signature-input), sent as 64 bytes r || s.
  * the node ID is keccak256(x || y) of the 64-byte uncompressed public key (ENR "v4" scheme).

Signing uses deterministic nonces (RFC 6979 with HMAC-SHA256) and the low-s rule, which is what
the libsecp256k1 library behind go-ethereum does; with these two choices the specification's
id-signature test vector is reproduced bit for bit.

Affine coordinates and modular inverses by pow(): short and slow (a few ms per operation).
Teaching code, not constant-time: never use it for secrets.
"""
from __future__ import annotations

import hashlib
import hmac

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

Point = tuple[int, int] | None  # None is the point at infinity


def on_curve(pt: Point) -> bool:
    if pt is None:
        return True
    x, y = pt
    return (y * y - x * x * x - 7) % P == 0


def point_add(a: Point, b: Point) -> Point:
    if a is None:
        return b
    if b is None:
        return a
    (x1, y1), (x2, y2) = a, b
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if a == b:
        lam = 3 * x1 * x1 * pow(2 * y1, -1, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return x3, (lam * (x1 - x3) - y1) % P


def point_mul(k: int, pt: Point) -> Point:
    result: Point = None
    addend = pt
    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return result


def compress(pt: Point) -> bytes:
    assert pt is not None
    x, y = pt
    return bytes([2 + (y & 1)]) + x.to_bytes(32, "big")


def decompress(pub33: bytes) -> tuple[int, int]:
    """p = 3 mod 4, so a square root of a is a^((p+1)/4)."""
    if len(pub33) != 33 or pub33[0] not in (2, 3):
        raise ValueError("not a compressed secp256k1 key")
    x = int.from_bytes(pub33[1:], "big")
    rhs = (x ** 3 + 7) % P
    y = pow(rhs, (P + 1) // 4, P)
    if y * y % P != rhs:
        raise ValueError("x is not on the curve")
    if y & 1 != pub33[0] - 2:
        y = P - y
    return x, y


def uncompressed64(pt: Point) -> bytes:
    assert pt is not None
    return pt[0].to_bytes(32, "big") + pt[1].to_bytes(32, "big")


def pubkey(priv: int) -> tuple[int, int]:
    pt = point_mul(priv, G)
    assert pt is not None
    return pt


def ecdh(pub33: bytes, priv: int) -> bytes:
    """discv5's ecdh(): the compressed 33-byte encoding of priv * pub."""
    return compress(point_mul(priv, decompress(pub33)))


def rfc6979_nonce(priv: int, h: bytes) -> int:
    """RFC 6979 Section 3.2 with HMAC-SHA256 (qlen = hlen = 256 bits)."""
    x = priv.to_bytes(32, "big")
    h1 = (int.from_bytes(h, "big") % N).to_bytes(32, "big")
    v, k = b"\x01" * 32, b"\x00" * 32
    k = hmac.new(k, v + b"\x00" + x + h1, hashlib.sha256).digest()
    v = hmac.new(k, v, hashlib.sha256).digest()
    k = hmac.new(k, v + b"\x01" + x + h1, hashlib.sha256).digest()
    v = hmac.new(k, v, hashlib.sha256).digest()
    while True:
        v = hmac.new(k, v, hashlib.sha256).digest()
        cand = int.from_bytes(v, "big")
        if 1 <= cand < N:
            return cand
        k = hmac.new(k, v + b"\x00", hashlib.sha256).digest()
        v = hmac.new(k, v, hashlib.sha256).digest()


def sign(priv: int, h: bytes) -> bytes:
    """ECDSA over a 32-byte hash; returns r || s with s <= n/2 (low-s)."""
    z = int.from_bytes(h, "big")
    k = rfc6979_nonce(priv, h)
    pt = point_mul(k, G)
    assert pt is not None
    r = pt[0] % N
    s = pow(k, -1, N) * (z + r * priv) % N
    if s > N // 2:
        s = N - s
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def verify(h: bytes, sig64: bytes, pub: tuple[int, int]) -> bool:
    if len(sig64) != 64:
        return False
    r, s = int.from_bytes(sig64[:32], "big"), int.from_bytes(sig64[32:], "big")
    if not (1 <= r < N and 1 <= s < N):
        return False
    z = int.from_bytes(h, "big")
    w = pow(s, -1, N)
    pt = point_add(point_mul(z * w % N, G), point_mul(r * w % N, pub))
    return pt is not None and pt[0] % N == r


def selftest() -> list[str]:
    out = []
    assert on_curve(G) and point_mul(N, G) is None
    # 2G, a published value (SEC 2 / many references).
    two_g = point_mul(2, G)
    assert two_g is not None
    assert hex(two_g[0]) == "0xc6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5"
    out.append("G is on the curve, n*G = infinity, 2G.x = c6047f94...5c709ee5")
    for priv in (1, 2, 12345, N - 1):
        pt = pubkey(priv)
        assert decompress(compress(pt)) == pt
    out.append("compress/decompress round trip for 4 keys")
    a, b = 0x1234, 0xABCDEF
    assert ecdh(compress(pubkey(b)), a) == ecdh(compress(pubkey(a)), b)
    out.append("ECDH is symmetric: ecdh(B_pub, a) = ecdh(A_pub, b)")
    h = hashlib.sha256(b"discv5").digest()
    sig = sign(a, h)
    assert verify(h, sig, pubkey(a)) and not verify(h, sig, pubkey(b))
    assert not verify(hashlib.sha256(b"other").digest(), sig, pubkey(a))
    out.append("ECDSA sign/verify; wrong key and wrong message rejected")
    return out


if __name__ == "__main__":
    for line in selftest():
        print(line)
    print("ec selftest: OK")

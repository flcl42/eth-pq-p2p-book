"""The length-extension attack on SHA-256 and SHA-512, and why HMAC, truncation, double hashing and the
sponge stop it.

Roles:
  Alice and Bob share a secret key k (16 bytes here). Bob runs a service.
  Alice sends Bob a request m together with tag = SHA-256(k || m), a naive message authentication code.
  Mallory sees m and the tag on the wire. She does not know k, but she knows (or guesses) its length.
  Mallory wants Bob to accept a longer request m' = m || glue || extra with a valid tag.

The attack works because the SHA-256 digest IS the whole chaining value after the last block: Mallory
loads the eight digest words as the state, and continues to compress, with a length field that counts
the bytes of k || m || glue || extra. She never needs k.

Run `python length_extension.py`: results/length_extension.txt.
"""
from __future__ import annotations

import hashlib

from common import Report, hexlines, utf8_stdout
import hmac_hkdf
import keccak
import sha2

KEY = hashlib.sha256(b"length-extension demo secret, seed 1").digest()[:16]  # Bob's and Alice's secret
M = b"to=bob&amount=100"
EXTRA = b"&amount=1000000"


def forge(alg: sha2.Sha2, tag: bytes, key_len: int, m: bytes, extra: bytes) -> tuple[bytes, bytes]:
    """Mallory's computation: returns (m', tag') without the key."""
    glue = alg.padding(key_len + len(m))  # the padding Bob's hash appended after k || m
    m_forged = m + glue + extra
    state = alg.state_of_digest(tag)
    prior = key_len + len(m) + len(glue)  # a whole number of blocks
    tag_forged = alg.digest_of_state(alg.hash_state(extra, H=state, prior_len=prior))
    return m_forged, tag_forged


def main() -> None:
    utf8_stdout()
    out = Report("length_extension")
    out("Length extension against tag = SHA-256(k || m)")
    out()
    out(f"secret k (Alice and Bob only): {len(KEY)} bytes")
    out(f"m (sent by Alice, seen by Mallory): {M!r}, {len(M)} bytes")
    tag = sha2.SHA256.hash(KEY + M)
    out("tag = SHA-256(k || m) (seen by Mallory):")
    out(f"  {tag.hex()}")
    out()
    out("Step 1. Mallory guesses len(k) = 16 and computes the glue padding")
    out("  for 16 + 17 = 33 bytes:")
    glue = sha2.SHA256.padding(len(KEY) + len(M))
    out(f"  glue = 80, {len(glue) - 9} zero bytes, then 33 * 8 = 264 bits = 0x108 in 8 bytes")
    out(f"  glue ({len(glue)} bytes):")
    for line in hexlines(glue):
        out(line)
    out("Step 2. She loads the 8 words of the tag as the chaining value:")
    st = sha2.SHA256.state_of_digest(tag)
    out("  " + " ".join(f"{v:08x}" for v in st))
    out(f"Step 3. She compresses one more block holding extra = {EXTRA!r}")
    out(f"  and a length field that counts 64 + {len(EXTRA)} = {64 + len(EXTRA)} bytes "
        f"= {8 * (64 + len(EXTRA))} bits.")
    m2, tag2 = forge(sha2.SHA256, tag, len(KEY), M, EXTRA)
    out("  forged tag:")
    out(f"  {tag2.hex()}")
    out(f"Step 4. She sends m' ({len(m2)} bytes):")
    for line in hexlines(m2):
        out(line)
    check = sha2.SHA256.hash(KEY + m2)
    out("Step 5. Bob computes SHA-256(k || m') with the key:")
    out(f"  {check.hex()}")
    out(f"  equal to Mallory's tag: {check == tag2}  -> Bob accepts amount=1000000")
    out(f"  (cross-check with hashlib: {hashlib.sha256(KEY + m2).digest() == tag2})")
    out()
    out("The same attempt against other constructions (Mallory has only m and the tag):")
    rows = []
    m2_512, t2_512 = forge(sha2.SHA512, sha2.SHA512.hash(KEY + M), len(KEY), M, EXTRA)
    rows.append(("SHA-512(k || m)", sha2.SHA512.hash(KEY + m2_512) == t2_512, "digest = whole state"))
    # HMAC: Mallory can extend the inner or outer hash, but Bob recomputes HMAC with the key
    t = hmac_hkdf.hmac(sha2.SHA256, KEY, M)
    m2h, t2h = forge(sha2.SHA256, t, 64 + 32, b"", EXTRA)  # her best guess: extend the outer hash
    rows.append(("HMAC-SHA256(k, m)", hmac_hkdf.hmac(sha2.SHA256, KEY, M + m2h) == t2h,
                 "outer hash hides inner state"))
    # double hashing: SHA-256(SHA-256(k || m))
    t = sha2.SHA256.hash(sha2.SHA256.hash(KEY + M))
    m2d, t2d = forge(sha2.SHA256, t, len(KEY), M, EXTRA)
    rows.append(("SHA-256(SHA-256(k || m))", sha2.SHA256.hash(sha2.SHA256.hash(KEY + m2d)) == t2d,
                 "outer input is a digest"))
    # truncation: SHA-512/256 releases 4 of the 8 words; the other 256 bits must be guessed
    t = sha2.SHA512_256.hash(KEY + M)
    guess = t + b"\x00" * 32  # Mallory guesses the hidden half as zeros
    m2t, t2t_full = forge(sha2.SHA512, guess, len(KEY), M, EXTRA)
    t2t = t2t_full[:32]
    rows.append(("SHA-512/256(k || m)", sha2.SHA512_256.hash(KEY + m2t) == t2t,
                 "256 state bits are not output"))
    # the sponge: the digest is 32 of 200 state bytes; the 64-byte capacity is never output
    t = keccak.keccak256(KEY + M)
    pad = keccak.pad(len(KEY) + len(M), 136, 0x01)
    m2k = M + pad + EXTRA
    A = keccak.bytes_to_lanes(t + b"\x00" * 168)  # guess: the unseen 168 bytes are zero
    block = EXTRA + keccak.pad(len(EXTRA), 136, 0x01)
    A = keccak.KECCAK_F1600.permute([a ^ b for a, b in zip(A, keccak.bytes_to_lanes(block + b"\x00" * 64))])
    t2k = keccak.lanes_to_bytes(A)[:32]
    rows.append(("Keccak-256(k || m)", keccak.keccak256(KEY + m2k) == t2k, "512 capacity bits hidden"))
    out("  construction                accepted  why")
    for name, ok, why in rows:
        out(f"  {name:<26}  {str(ok):<8}  {why}")
    print(f"saved {out.save()}")


if __name__ == "__main__":
    main()

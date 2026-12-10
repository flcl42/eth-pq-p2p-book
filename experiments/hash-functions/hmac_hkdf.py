"""HMAC (RFC 2104, FIPS 198-1) and HKDF (RFC 5869) over the SHA-2 functions of sha2.py.

HMAC(K, m) = H( (K0 XOR opad) || H( (K0 XOR ipad) || m ) )
  K0   = K padded with zero bytes to the block size B (64 bytes for SHA-256); a key longer than B is
         first replaced by H(K)
  ipad = the byte 0x36 repeated B times, opad = the byte 0x5c repeated B times

HKDF-Extract(salt, IKM) = HMAC(salt, IKM) = PRK
HKDF-Expand(PRK, info, L): T(0) = empty, T(i) = HMAC(PRK, T(i-1) || info || i) with i as one byte;
  OKM = the first L bytes of T(1) || T(2) || ...

Run `python hmac_hkdf.py` for the worked HMAC-SHA256 example and RFC 5869 test case 1:
results/hmac.txt.
"""
from __future__ import annotations

from common import Report, hexlines, utf8_stdout
import sha2


def hmac(alg: sha2.Sha2, key: bytes, message: bytes, trace: dict | None = None) -> bytes:
    B = alg.block_bytes
    if len(key) > B:
        key = alg.hash(key)
    k0 = key + b"\x00" * (B - len(key))
    inner_key = bytes(k ^ 0x36 for k in k0)
    outer_key = bytes(k ^ 0x5C for k in k0)
    inner = alg.hash(inner_key + message)
    tag = alg.hash(outer_key + inner)
    if trace is not None:
        trace.update(k0=k0, inner_key=inner_key, outer_key=outer_key, inner=inner, tag=tag,
                     inner_blocks=alg.blocks_needed(B + len(message)),
                     outer_blocks=alg.blocks_needed(B + alg.digest_bytes))
    return tag


def hkdf_extract(alg: sha2.Sha2, salt: bytes, ikm: bytes) -> bytes:
    if not salt:
        salt = b"\x00" * alg.digest_bytes
    return hmac(alg, salt, ikm)


def hkdf_expand(alg: sha2.Sha2, prk: bytes, info: bytes, length: int) -> bytes:
    assert length <= 255 * alg.digest_bytes
    t, okm, i = b"", b"", 1
    while len(okm) < length:
        t = hmac(alg, prk, t + info + bytes([i]))
        okm += t
        i += 1
    return okm[:length]


# RFC 5869 Appendix A.1, Test Case 1 (SHA-256)
RFC5869_TC1 = dict(
    ikm=bytes([0x0B] * 22),
    salt=bytes(range(0x00, 0x0D)),
    info=bytes(range(0xF0, 0xFA)),
    L=42,
    prk="077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5",
    okm="3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865",
)


def main() -> None:
    utf8_stdout()
    out = Report("hmac")
    key, msg = b"key", b"The quick brown fox jumps over the lazy dog"
    tr: dict = {}
    tag = hmac(sha2.SHA256, key, msg, tr)
    out(f"HMAC-SHA256(key={key!r},")
    out(f"            message={msg!r})")
    out(f"  message length {len(msg)} bytes; block size B = 64 bytes")
    out()
    out("K0 = key padded with zeros to 64 bytes:")
    for line in hexlines(tr["k0"]):
        out(line)
    out("K0 XOR ipad (0x36 in every byte):")
    for line in hexlines(tr["inner_key"]):
        out(line)
    out("K0 XOR opad (0x5c in every byte):")
    for line in hexlines(tr["outer_key"]):
        out(line)
    out()
    out(f"inner = SHA-256((K0 XOR ipad) || message), {64 + len(msg)} bytes in, "
        f"{tr['inner_blocks']} compressions:")
    out(f"  {tr['inner'].hex()}")
    out(f"tag = SHA-256((K0 XOR opad) || inner), 96 bytes in, {tr['outer_blocks']} compressions:")
    out(f"  {tag.hex()}")
    out(f"compressions in total: {tr['inner_blocks'] + tr['outer_blocks']} "
        f"(2 depend only on the key and can be computed once)")
    out()
    tc = RFC5869_TC1
    prk = hkdf_extract(sha2.SHA256, tc["salt"], tc["ikm"])
    okm = hkdf_expand(sha2.SHA256, prk, tc["info"], tc["L"])
    out("HKDF-SHA256, RFC 5869 Test Case 1")
    out(f"  IKM  = {tc['ikm'].hex()}")
    out(f"  salt = {tc['salt'].hex()}")
    out(f"  info = {tc['info'].hex()}")
    out(f"  L    = {tc['L']}")
    out(f"  PRK  = {prk.hex()}")
    out(f"  OKM  = {okm[:32].hex()}")
    out(f"         {okm[32:].hex()}")
    out(f"  equal to the RFC: PRK {prk.hex() == tc['prk']}, OKM {okm.hex() == tc['okm']}")
    print(f"saved {out.save()}")


if __name__ == "__main__":
    main()

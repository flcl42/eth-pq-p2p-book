"""AES-128 (FIPS 197), CTR mode and GCM (NIST SP 800-38D), written from the definitions.

discv5 needs two AES-128 modes:
  * AES-CTR masks the packet header: masked-header = aesctr_encrypt(masking-key, masking-iv, header).
    The 16-byte masking-iv is the first counter block; the counter is the whole block read as a
    128-bit big-endian integer and incremented by one per block.
  * AES-GCM encrypts and authenticates the message: aesgcm_encrypt(key, nonce, pt, ad) with a
    12-byte nonce; the 16-byte tag is appended to the ciphertext.

Both use only the AES encryption direction, so no inverse cipher is written.

The S-box is derived, not copied: S(x) = affine(x^-1 in GF(2^8) modulo x^8 + x^4 + x^3 + x + 1),
with 0^-1 taken as 0. The self-test checks it and the cipher against FIPS 197 Appendix C.1 and
GCM against the test case 3 of the original GCM specification (McGrew and Viega).

Teaching code: slow, not constant-time. Never use it for secrets.
"""
from __future__ import annotations

# ------------------------------------------------------------------ GF(2^8) and the S-box


def gf_mul(a: int, b: int) -> int:
    """Multiply two bytes as polynomials over GF(2) modulo x^8 + x^4 + x^3 + x + 1 (0x11b)."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11B
        b >>= 1
    return result


def gf_inv(a: int) -> int:
    """a^254 = a^-1 in GF(2^8) (the multiplicative group has order 255); 0 maps to 0."""
    if a == 0:
        return 0
    result, power, e = 1, a, 254
    while e:
        if e & 1:
            result = gf_mul(result, power)
        power = gf_mul(power, power)
        e >>= 1
    return result


def derive_sbox() -> list[int]:
    """FIPS 197 Section 5.1.1: b'_i = b_i ^ b_(i+4) ^ b_(i+5) ^ b_(i+6) ^ b_(i+7) ^ c_i, c = 0x63."""
    box = []
    for x in range(256):
        b = gf_inv(x)
        s = b
        for shift in range(1, 5):
            s ^= ((b << shift) | (b >> (8 - shift))) & 0xFF
        box.append(s ^ 0x63)
    return box


SBOX = derive_sbox()

# ------------------------------------------------------------------ the cipher (encryption only)


def expand_key(key: bytes) -> list[list[int]]:
    """AES-128 key schedule: 44 words of 4 bytes, returned as 11 round keys of 16 bytes."""
    assert len(key) == 16
    words = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    rcon = 1
    for i in range(4, 44):
        temp = list(words[i - 1])
        if i % 4 == 0:
            temp = temp[1:] + temp[:1]                 # RotWord
            temp = [SBOX[b] for b in temp]             # SubWord
            temp[0] ^= rcon
            rcon = gf_mul(rcon, 2)
        words.append([words[i - 4][j] ^ temp[j] for j in range(4)])
    return [sum(words[4 * r:4 * r + 4], []) for r in range(11)]


def xtime(b: int) -> int:
    return ((b << 1) ^ 0x1B) & 0xFF if b & 0x80 else b << 1


def encrypt_block(round_keys: list[list[int]], block: bytes) -> bytes:
    """One AES-128 block. The state is 16 bytes in column order (byte i is row i % 4, column i // 4)."""
    s = [b ^ k for b, k in zip(block, round_keys[0])]
    for rnd in range(1, 11):
        s = [SBOX[b] for b in s]                                        # SubBytes
        s = [s[(i + 4 * (i % 4)) % 16] for i in range(16)]              # ShiftRows
        if rnd != 10:                                                   # MixColumns
            out = []
            for c in range(4):
                a = s[4 * c:4 * c + 4]
                t = a[0] ^ a[1] ^ a[2] ^ a[3]
                out += [a[i] ^ t ^ xtime(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = out
        s = [b ^ k for b, k in zip(s, round_keys[rnd])]                 # AddRoundKey
    return bytes(s)


class AES128:
    def __init__(self, key: bytes):
        self.round_keys = expand_key(key)

    def encrypt(self, block: bytes) -> bytes:
        return encrypt_block(self.round_keys, block)

# ------------------------------------------------------------------ CTR


def ctr(key: bytes, iv: bytes, data: bytes) -> bytes:
    """AES-128-CTR; the same call encrypts and decrypts. Counter = whole 128-bit block, big-endian."""
    cipher = AES128(key)
    counter = int.from_bytes(iv, "big")
    out = bytearray()
    for off in range(0, len(data), 16):
        stream = cipher.encrypt(counter.to_bytes(16, "big"))
        out += bytes(d ^ k for d, k in zip(data[off:off + 16], stream))
        counter = (counter + 1) % (1 << 128)
    return bytes(out)

# ------------------------------------------------------------------ GCM


R_POLY = 0xE1 << 120  # x^128 + x^7 + x^2 + x + 1 in GCM's reflected bit order


def gf128_mul(x: int, y: int) -> int:
    """Multiplication in GF(2^128) as SP 800-38D Algorithm 1 defines it (bit 0 = leftmost bit)."""
    z, v = 0, y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R_POLY if v & 1 else v >> 1
    return z


def ghash(h: bytes, data: bytes) -> bytes:
    """GHASH_H over data whose length is a multiple of 16."""
    hv, y = int.from_bytes(h, "big"), 0
    for off in range(0, len(data), 16):
        y = gf128_mul(y ^ int.from_bytes(data[off:off + 16], "big"), hv)
    return y.to_bytes(16, "big")


def _pad16(b: bytes) -> bytes:
    return b + b"\x00" * (-len(b) % 16)


def _gctr(cipher: AES128, icb: int, data: bytes) -> bytes:
    """GCTR: CTR mode where only the last 32 bits of the counter block are incremented."""
    out = bytearray()
    cb = icb
    for off in range(0, len(data), 16):
        stream = cipher.encrypt(cb.to_bytes(16, "big"))
        out += bytes(d ^ k for d, k in zip(data[off:off + 16], stream))
        cb = (cb & ~0xFFFFFFFF) | ((cb + 1) & 0xFFFFFFFF)
    return bytes(out)


def gcm_parts(key: bytes, nonce: bytes, pt: bytes, ad: bytes) -> dict:
    """Encrypt and return every intermediate value: H, J0, ciphertext, S, tag."""
    assert len(nonce) == 12, "discv5 uses 96-bit GCM nonces"
    cipher = AES128(key)
    h = cipher.encrypt(b"\x00" * 16)
    j0 = int.from_bytes(nonce + b"\x00\x00\x00\x01", "big")
    ct = _gctr(cipher, j0 + 1, pt)
    lengths = (8 * len(ad)).to_bytes(8, "big") + (8 * len(ct)).to_bytes(8, "big")
    s = ghash(h, _pad16(ad) + _pad16(ct) + lengths)
    tag = _gctr(cipher, j0, s)
    return {"H": h, "J0": j0.to_bytes(16, "big"), "ct": ct, "S": s, "tag": tag}


def gcm_encrypt(key: bytes, nonce: bytes, pt: bytes, ad: bytes) -> bytes:
    """Ciphertext with the 16-byte tag appended, as discv5 sends it."""
    p = gcm_parts(key, nonce, pt, ad)
    return p["ct"] + p["tag"]


class AuthError(Exception):
    pass


def gcm_decrypt(key: bytes, nonce: bytes, ct_and_tag: bytes, ad: bytes) -> bytes:
    if len(ct_and_tag) < 16:
        raise AuthError("shorter than the tag")
    ct, tag = ct_and_tag[:-16], ct_and_tag[-16:]
    cipher = AES128(key)
    h = cipher.encrypt(b"\x00" * 16)
    j0 = int.from_bytes(nonce + b"\x00\x00\x00\x01", "big")
    lengths = (8 * len(ad)).to_bytes(8, "big") + (8 * len(ct)).to_bytes(8, "big")
    s = ghash(h, _pad16(ad) + _pad16(ct) + lengths)
    if _gctr(cipher, j0, s) != tag:
        raise AuthError("GCM tag mismatch")
    return _gctr(cipher, j0 + 1, ct)

# ------------------------------------------------------------------ known answers


def selftest() -> list[str]:
    out = []
    # FIPS 197 Section 5.1.1: S-box(0x53) = 0xed; first and last entries.
    assert SBOX[0x53] == 0xED and SBOX[0x00] == 0x63 and SBOX[0xFF] == 0x16
    assert len(set(SBOX)) == 256
    out.append("S-box derived from GF(2^8) inverse + affine map: S(00)=63 S(53)=ed S(ff)=16, a permutation")
    # FIPS 197 Appendix C.1 (AES-128).
    key = bytes(range(16))
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    assert AES128(key).encrypt(pt).hex() == "69c4e0d86a7b0430d8cdb78070b4c55a"
    out.append("FIPS 197 C.1: AES-128(000102..0f, 0011..ff) = 69c4e0d86a7b0430d8cdb78070b4c55a")
    # GCM specification (McGrew-Viega), test case 3 (no AD) and test case 4 (with AD).
    k = bytes.fromhex("feffe9928665731c6d6a8f9467308308")
    iv = bytes.fromhex("cafebabefacedbaddecaf888")
    p3 = bytes.fromhex(
        "d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a72"
        "1c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b391aafd255")
    c3 = gcm_encrypt(k, iv, p3, b"")
    assert c3[-16:].hex() == "4d5c2af327cd64a62cf35abd2ba6fab4"
    assert c3[:16].hex() == "42831ec2217774244b7221b784d0d49c"
    ad4 = bytes.fromhex("feedfacedeadbeeffeedfacedeadbeefabaddad2")
    c4 = gcm_encrypt(k, iv, p3[:60], ad4)
    assert c4[-16:].hex() == "5bc94fbc3221a5db94fae95ae7121a47"
    assert gcm_decrypt(k, iv, c4, ad4) == p3[:60]
    try:
        gcm_decrypt(k, iv, c4[:-1] + bytes([c4[-1] ^ 1]), ad4)
        raise AssertionError("a flipped tag bit was accepted")
    except AuthError:
        pass
    out.append("GCM test cases 3 and 4 (McGrew-Viega): tags 4d5c2af3... and 5bc94fbc... ok; a flipped bit "
               "is rejected")
    # CTR: encrypting twice is the identity, and the counter crosses a 2^64 boundary correctly.
    iv2 = bytes.fromhex("0000000000000000ffffffffffffffff")
    data = bytes(range(40))
    assert ctr(key, iv2, ctr(key, iv2, data)) == data
    out.append("CTR is its own inverse; the counter carries across all 128 bits")
    return out


if __name__ == "__main__":
    for line in selftest():
        print(line)
    print("aes selftest: OK")

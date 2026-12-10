"""The constants of SHA-2 and Keccak, derived from first principles and checked against the published tables.

SHA-2 (FIPS 180-4, Sections 4.2 and 5.3):
  K   = the first 32 (SHA-256) or 64 (SHA-512) bits of the fractional parts of the cube roots of the first
        64 (SHA-256) or 80 (SHA-512) prime numbers;
  H0  = the first 32 or 64 bits of the fractional parts of the square roots of the first 8 primes;
  SHA-224 and SHA-384 take the square roots of the 9th to 16th primes (SHA-224: the second 32 bits);
  SHA-512/t computes its initial value with SHA-512 itself (FIPS 180-4, Section 5.3.6).
  We compute every root with integer arithmetic only: floor(frac(p^(1/k)) * 2^w) equals
  floor((p * 2^(k*w))^(1/k)) mod 2^w, and an integer k-th root is exact. No floating point is used.

Keccak (FIPS 202, Sections 3.2.2 and 3.2.5):
  rotation offsets of rho: start at (x, y) = (1, 0); for t = 0 .. 23 the lane (x, y) gets the offset
        (t + 1)(t + 2) / 2 mod w, then (x, y) becomes (y, (2x + 3y) mod 5);
  round constants of iota: bit 2^j - 1 of RC[i] is rc(j + 7i), j = 0 .. 6, where rc is the output of the
        linear feedback shift register (LFSR) with the polynomial x^8 + x^6 + x^5 + x^4 + 1.

Run `python constants.py` to see the derivation for the first values, saved to results/constants.txt.
"""
from __future__ import annotations

from common import Report, iroot, primes, utf8_stdout

# ---------------------------------------------------------------------------------------------
# Published tables (FIPS 180-4 Sections 4.2.2, 4.2.3, 5.3; FIPS 202 Table 2; Keccak team summary)
# ---------------------------------------------------------------------------------------------
TABLE_K256 = [int(v, 16) for v in """
428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5
d807aa98 12835b01 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174
e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc 76f988da
983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967
27b70a85 2e1b2138 4d2c6dfc 53380d13 650a7354 766a0abb 81c2c92e 92722c85
a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070
19a4c116 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3
748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb bef9a3f7 c67178f2
""".split()]

TABLE_K512 = [int(v, 16) for v in """
428a2f98d728ae22 7137449123ef65cd b5c0fbcfec4d3b2f e9b5dba58189dbbc
3956c25bf348b538 59f111f1b605d019 923f82a4af194f9b ab1c5ed5da6d8118
d807aa98a3030242 12835b0145706fbe 243185be4ee4b28c 550c7dc3d5ffb4e2
72be5d74f27b896f 80deb1fe3b1696b1 9bdc06a725c71235 c19bf174cf692694
e49b69c19ef14ad2 efbe4786384f25e3 0fc19dc68b8cd5b5 240ca1cc77ac9c65
2de92c6f592b0275 4a7484aa6ea6e483 5cb0a9dcbd41fbd4 76f988da831153b5
983e5152ee66dfab a831c66d2db43210 b00327c898fb213f bf597fc7beef0ee4
c6e00bf33da88fc2 d5a79147930aa725 06ca6351e003826f 142929670a0e6e70
27b70a8546d22ffc 2e1b21385c26c926 4d2c6dfc5ac42aed 53380d139d95b3df
650a73548baf63de 766a0abb3c77b2a8 81c2c92e47edaee6 92722c851482353b
a2bfe8a14cf10364 a81a664bbc423001 c24b8b70d0f89791 c76c51a30654be30
d192e819d6ef5218 d69906245565a910 f40e35855771202a 106aa07032bbd1b8
19a4c116b8d2d0c8 1e376c085141ab53 2748774cdf8eeb99 34b0bcb5e19b48a8
391c0cb3c5c95a63 4ed8aa4ae3418acb 5b9cca4f7763e373 682e6ff3d6b2b8a3
748f82ee5defb2fc 78a5636f43172f60 84c87814a1f0ab72 8cc702081a6439ec
90befffa23631e28 a4506cebde82bde9 bef9a3f7b2c67915 c67178f2e372532b
ca273eceea26619c d186b8c721c0c207 eada7dd6cde0eb1e f57d4f7fee6ed178
06f067aa72176fba 0a637dc5a2c898a6 113f9804bef90dae 1b710b35131c471b
28db77f523047d84 32caab7b40c72493 3c9ebe0a15c9bebc 431d67c49c100d4c
4cc5d4becb3e42b6 597f299cfc657e2a 5fcb6fab3ad6faec 6c44198c4a475817
""".split()]

TABLE_H = {
    "SHA-256": [int(v, 16) for v in "6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19".split()],
    "SHA-224": [int(v, 16) for v in "c1059ed8 367cd507 3070dd17 f70e5939 ffc00b31 68581511 64f98fa7 befa4fa4".split()],
    "SHA-512": [int(v, 16) for v in """6a09e667f3bcc908 bb67ae8584caa73b 3c6ef372fe94f82b a54ff53a5f1d36f1
                510e527fade682d1 9b05688c2b3e6c1f 1f83d9abfb41bd6b 5be0cd19137e2179""".split()],
    "SHA-384": [int(v, 16) for v in """cbbb9d5dc1059ed8 629a292a367cd507 9159015a3070dd17 152fecd8f70e5939
                67332667ffc00b31 8eb44a8768581511 db0c2e0d64f98fa7 47b5481dbefa4fa4""".split()],
    "SHA-512/224": [int(v, 16) for v in """8c3d37c819544da2 73e1996689dcd4d6 1dfab7ae32ff9c82 679dd514582f9fcf
                0f6d2b697bd44da8 77e36f7304c48942 3f9d85a86a1d36c8 1112e6ad91d692a1""".split()],
    "SHA-512/256": [int(v, 16) for v in """22312194fc2bf72c 9f555fa3c84c64c2 2393b86b6f53b151 963877195940eabd
                96283ee2a88effe3 be5e1e2553863992 2b0199fc2c85b8aa 0eb72ddc81c52ca2""".split()],
}

TABLE_RC = [int(v, 16) for v in """
0000000000000001 0000000000008082 800000000000808a 8000000080008000
000000000000808b 0000000080000001 8000000080008081 8000000000008009
000000000000008a 0000000000000088 0000000080008009 000000008000000a
000000008000808b 800000000000008b 8000000000008089 8000000000008003
8000000000008002 8000000000000080 000000000000800a 800000008000000a
8000000080008081 8000000000008080 0000000080000001 8000000080008008
""".split()]

# rotation offsets r[x][y] of rho for w = 64 (FIPS 202 Table 2, Keccak team summary)
TABLE_RHO = {
    (0, 0): 0, (1, 0): 1, (2, 0): 62, (3, 0): 28, (4, 0): 27,
    (0, 1): 36, (1, 1): 44, (2, 1): 6, (3, 1): 55, (4, 1): 20,
    (0, 2): 3, (1, 2): 10, (2, 2): 43, (3, 2): 25, (4, 2): 39,
    (0, 3): 41, (1, 3): 45, (2, 3): 15, (3, 3): 21, (4, 3): 8,
    (0, 4): 18, (1, 4): 2, (2, 4): 61, (3, 4): 56, (4, 4): 14,
}


# ---------------------------------------------------------------------------------------------
# SHA-2 constants from roots of primes
# ---------------------------------------------------------------------------------------------
def frac_root_bits(p: int, k: int, w: int) -> int:
    """The first w bits of the fractional part of the k-th root of p, as an integer (exact)."""
    return iroot(p << (k * w), k) & ((1 << w) - 1)


def derive_k(word: int, count: int) -> list[int]:
    return [frac_root_bits(p, 3, word) for p in primes(count)]


def derive_h(word: int, first: int = 0, skip_bits: int = 0) -> list[int]:
    """Square roots of the primes number first+1 .. first+8; skip_bits drops leading fraction bits."""
    ps = primes(first + 8)[first:]
    return [frac_root_bits(p, 2, word + skip_bits) & ((1 << word) - 1) for p in ps]


def derive_sha512t_iv(t: int) -> list[int]:
    """FIPS 180-4 Section 5.3.6: SHA-512 with the IV XOR a5a5...a5, applied to the ASCII string 'SHA-512/t'."""
    import sha2  # local import: sha2 imports this module for its constants
    iv = [h ^ 0xA5A5A5A5A5A5A5A5 for h in TABLE_H["SHA-512"]]
    state = sha2.SHA512.hash_state(f"SHA-512/{t}".encode(), iv)
    return state


# ---------------------------------------------------------------------------------------------
# Keccak constants
# ---------------------------------------------------------------------------------------------
def rc_bit(t: int) -> int:
    """FIPS 202 Algorithm 5: output bit number t of the LFSR x^8 + x^6 + x^5 + x^4 + 1."""
    if t % 255 == 0:
        return 1
    r = [1, 0, 0, 0, 0, 0, 0, 0]  # R = 10000000, R[0] first
    for _ in range(t % 255):
        r = [0] + r  # R = 0 || R (9 bits)
        r[0] ^= r[8]
        r[4] ^= r[8]
        r[5] ^= r[8]
        r[6] ^= r[8]
        r = r[:8]  # Trunc_8
    return r[0]


def derive_rc(rounds: int = 24, w: int = 64) -> list[int]:
    """Round constants RC[i]: bit 2^j - 1 is rc(j + 7i) for j = 0 .. l, where w = 2^l."""
    ell = w.bit_length() - 1
    out = []
    for i in range(rounds):
        value = 0
        for j in range(ell + 1):
            value |= rc_bit(j + 7 * i) << ((1 << j) - 1)
        out.append(value)
    return out


def derive_rho(w: int = 64) -> dict[tuple[int, int], int]:
    """Rotation offsets: walk (x, y) -> (y, 2x + 3y mod 5) from (1, 0); step t gets (t+1)(t+2)/2 mod w."""
    offsets = {(0, 0): 0}
    x, y = 1, 0
    for t in range(24):
        offsets[(x, y)] = ((t + 1) * (t + 2) // 2) % w
        x, y = y, (2 * x + 3 * y) % 5
    return offsets


def rho_walk() -> list[tuple[int, int, int, int]]:
    """The 24 steps of the rho walk as (t, x, y, triangular number before mod 64)."""
    out = []
    x, y = 1, 0
    for t in range(24):
        out.append((t, x, y, (t + 1) * (t + 2) // 2))
        x, y = y, (2 * x + 3 * y) % 5
    return out


def check_all() -> None:
    """Assert that every derived constant equals the published table."""
    assert derive_k(32, 64) == TABLE_K256, "SHA-256 K"
    assert derive_k(64, 80) == TABLE_K512, "SHA-512 K"
    assert derive_h(32) == TABLE_H["SHA-256"], "SHA-256 H0"
    assert derive_h(64) == TABLE_H["SHA-512"], "SHA-512 H0"
    assert derive_h(64, first=8) == TABLE_H["SHA-384"], "SHA-384 H0"
    assert derive_h(32, first=8, skip_bits=32) == TABLE_H["SHA-224"], "SHA-224 H0"
    assert derive_sha512t_iv(224) == TABLE_H["SHA-512/224"], "SHA-512/224 H0"
    assert derive_sha512t_iv(256) == TABLE_H["SHA-512/256"], "SHA-512/256 H0"
    assert derive_rc() == TABLE_RC, "Keccak RC"
    assert derive_rho() == TABLE_RHO, "Keccak rho offsets"
    # the first 64 SHA-512 constants start with the SHA-256 constants (same primes, more bits)
    assert all(k512 >> 32 == k256 for k512, k256 in zip(TABLE_K512, TABLE_K256))
    # SHA-224's initial value is the low half of SHA-384's (same primes 23 .. 53, bits 33 .. 64)
    assert [h & 0xFFFFFFFF for h in TABLE_H["SHA-384"]] == TABLE_H["SHA-224"]


def main() -> None:
    utf8_stdout()
    out = Report("constants")
    check_all()
    out("Derivation of the constants (integer arithmetic; asserted equal to the tables)")
    out()
    out("1. SHA-256 K[0] from the first prime p = 2 (cube root, first 32 fraction bits)")
    p = 2
    n = p << 96
    r = iroot(n, 3)
    out(f"   p * 2^96              = 2^97 = {n}")
    out(f"   floor(cube root)      = {r}")
    out(f"   in hex                = 0x{r:x}")
    out(f"   integer part          = {r >> 32}  (the cube root of 2 is 1.2599...)")
    out(f"   fraction, 32 bits     = 0x{r & 0xFFFFFFFF:08x}  = K[0] of SHA-256")
    out(f"   check: 0x{r & 0xFFFFFFFF:08x} / 2^32 = {(r & 0xFFFFFFFF) / 2**32:.10f} = frac(2^(1/3))")
    out()
    out("2. SHA-256 H0[0] from p = 2 (square root, first 32 fraction bits)")
    n = p << 64
    r = iroot(n, 2)
    out(f"   floor(sqrt(2 * 2^64)) = {r} = 0x{r:x}")
    out(f"   fraction, 32 bits     = 0x{r & 0xFFFFFFFF:08x}  = H0[0] of SHA-256 (sqrt 2 = 1.4142...)")
    out()
    out("3. The primes used")
    ps = primes(80)
    out("   first 8 (SHA-256/512 H0): " + " ".join(map(str, ps[:8])))
    out("   9th-16th (SHA-224/384 H0): " + " ".join(map(str, ps[8:16])))
    out(f"   64th prime = {ps[63]} (last of SHA-256 K), 80th = {ps[79]} (last of SHA-512 K)")
    out()
    out("4. K[0..7] of SHA-256 and SHA-512 (the 64-bit values extend the 32-bit ones)")
    for i in range(8):
        out(f"   p={ps[i]:2d}  K256=0x{TABLE_K256[i]:08x}  K512=0x{TABLE_K512[i]:016x}")
    out()
    out("5. SHA-512/t initial values (FIPS 180-4 5.3.6)")
    out("   IV'' = SHA-512 H0 XOR a5a5a5a5a5a5a5a5; H0(t) = SHA-512 of 'SHA-512/t'")
    for t in (224, 256):
        iv = derive_sha512t_iv(t)
        out(f"   t={t}: " + " ".join(f"{v:016x}" for v in iv[:2]) + " ...")
    out()
    out("6. Keccak rho offsets: the walk (x,y) -> (y, 2x+3y mod 5) from (1,0)")
    out("    t  (x,y)  (t+1)(t+2)/2  mod 64")
    for t, x, y, tri in rho_walk():
        out(f"   {t:2d}  ({x},{y})  {tri:12d}  {tri % 64:6d}")
    out()
    out("   offsets r[x,y] (rows y = 0..4, columns x = 0..4)")
    rho = derive_rho()
    for y in range(5):
        out(f"   y={y}: " + " ".join(f"{rho[(x, y)]:3d}" for x in range(5)))
    out()
    out("7. Keccak round constants from the LFSR x^8 + x^6 + x^5 + x^4 + 1")
    bits = "".join(str(rc_bit(t)) for t in range(28))
    out(f"   rc(0..27) = {bits[:7]} {bits[7:14]} {bits[14:21]} {bits[21:28]}")
    out("   RC[i] puts rc(7i + j) at bit 2^j - 1 (bits 0, 1, 3, 7, 15, 31, 63)")
    for i, rc in enumerate(derive_rc()):
        chosen = "".join(str(rc_bit(j + 7 * i)) for j in range(7))
        out(f"   RC[{i:2d}] = 0x{rc:016x}   rc({7 * i:3d}..{7 * i + 6:3d}) = {chosen}")
    out()
    out("8. The full derived tables (each row starts with its first index)")
    out("   SHA-224/SHA-256 K[0..63], cube roots of the first 64 primes:")
    k256 = derive_k(32, 64)
    for i in range(0, 64, 8):
        out(f"   {i:2d}: " + " ".join(f"{v:08x}" for v in k256[i:i + 8]))
    out("   SHA-384/SHA-512 K[0..79], cube roots of the first 80 primes:")
    k512 = derive_k(64, 80)
    for i in range(0, 80, 4):
        out(f"   {i:2d}: " + " ".join(f"{v:016x}" for v in k512[i:i + 4]))
    out("   initial values H(0), words H0..H7 (rows start at H0 and H4):")
    ivs = {
        "SHA-256": derive_h(32),
        "SHA-224": derive_h(32, first=8, skip_bits=32),
        "SHA-512": derive_h(64),
        "SHA-384": derive_h(64, 8),
        "SHA-512/224": derive_sha512t_iv(224),
        "SHA-512/256": derive_sha512t_iv(256),
    }
    for name, iv in ivs.items():
        assert iv == TABLE_H[name], name
        width = 8 if name in ("SHA-256", "SHA-224") else 16
        out(f"   {name}")
        for i in range(0, 8, 4):
            out(f"     {i}: " + " ".join(f"{v:0{width}x}" for v in iv[i:i + 4]))
    out()
    out("all derived constants equal the published tables: OK")
    print(f"saved {out.save()}")


if __name__ == "__main__":
    main()

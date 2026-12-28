"""All self-tests of the hash-function experiment.

1. Every derived constant equals the published table (constants.check_all).
2. SHA-224/256/384/512, SHA-512/224 and SHA-512/256 equal hashlib for every input length 0 .. 300 bytes
   (this covers the padding edge cases 55/56/63/64/119/120 for SHA-256 and 111/112/127/128 for SHA-512)
   and for 40 random inputs of up to 5,000 bytes.
3. SHA3-224/256/384/512 and SHAKE128/256 equal hashlib for every length 0 .. 400 bytes (around every rate:
   144, 136, 104, 72, 168) and for random inputs; SHAKE with long outputs.
4. The original Keccak-256, which hashlib does not have, gives the published vectors, and the Solidity
   selector of transfer(address,uint256) is a9059cbb.
5. The lane-level Keccak-p equals the naive bit-level implementation of the FIPS 202 formulas for every
   width b = 25 .. 1600, full rounds and reduced rounds, on random states.
6. chi is a permutation of the 32 values of one 5-bit row; cSHAKE with empty N and S equals SHAKE.
7. HMAC equals Python's hmac module for keys shorter than, equal to and longer than the block size;
   HKDF gives RFC 5869 Test Case 1.
8. The length-extension forgery verifies against SHA-256 and SHA-512 and fails against HMAC, truncation,
   double hashing and Keccak-256 (length_extension.py).
9. Call-count formulas equal the counted calls.
10. The numpy sponge of ../hash-sigs/lean160.py (our implementation of leanXMSS and leanSPHINCS) equals this folder's
    Keccak-256 and SHAKE256 and counts the same permutations; a leanXMSS verification (the official vector of
    lean-xmss d0c79c5) costs 126 permutations and a leanSPHINCS verification (lean-sphincs c0a5af0) 920, the numbers
    of call_counts.py.

Run `python selftest.py` (about 6 s); output also in results/selftest.txt.
"""
from __future__ import annotations

import hashlib
import hmac as std_hmac
import random
import sys
from pathlib import Path

from common import Report, utf8_stdout
import constants
import hmac_hkdf
import keccak
import length_extension as le
import reduced_steps
import sha2

HASHLIB_SHA2 = {"SHA-224": "sha224", "SHA-256": "sha256", "SHA-384": "sha384", "SHA-512": "sha512",
                "SHA-512/224": "sha512_224", "SHA-512/256": "sha512_256"}
SHA3 = [("sha3_224", keccak.sha3_224), ("sha3_256", keccak.sha3_256), ("sha3_384", keccak.sha3_384),
        ("sha3_512", keccak.sha3_512)]


def main() -> None:
    utf8_stdout()
    out = Report("selftest")
    rng = random.Random(1)
    randoms = [rng.randbytes(rng.randrange(0, 5001)) for _ in range(40)]

    constants.check_all()
    out("constants derived from roots of primes, the LFSR and the rho walk: OK")

    count = 0
    for alg in sha2.ALL:
        ref = HASHLIB_SHA2[alg.name]
        for n in range(301):
            m = bytes((7 * i + n) & 0xFF for i in range(n))
            assert alg.hash(m) == hashlib.new(ref, m).digest(), (alg.name, n)
            count += 1
        for m in randoms:
            assert alg.hash(m) == hashlib.new(ref, m).digest(), (alg.name, len(m))
            count += 1
    out(f"SHA-2 family = hashlib, lengths 0..300 + 40 random: {count} comparisons OK")

    count = 0
    for n in range(401):
        m = bytes((11 * i + n) & 0xFF for i in range(n))
        for name, fn in SHA3:
            assert fn(m) == getattr(hashlib, name)(m).digest(), (name, n)
            count += 1
        assert keccak.shake128(m, 32) == hashlib.shake_128(m).digest(32), n
        assert keccak.shake256(m, 64) == hashlib.shake_256(m).digest(64), n
        count += 2
    for m in randoms[:10]:
        for name, fn in SHA3:
            assert fn(m) == getattr(hashlib, name)(m).digest()
            count += 1
        assert keccak.shake128(m, 500) == hashlib.shake_128(m).digest(500)
        assert keccak.shake256(m, 500) == hashlib.shake_256(m).digest(500)
        count += 2
    out(f"SHA-3, SHAKE = hashlib, lengths 0..400 + random: {count} comparisons OK")

    assert keccak.keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
    assert keccak.keccak256(b"abc").hex() == "4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45"
    assert keccak.selector("transfer(address,uint256)").hex() == "a9059cbb"
    assert keccak.keccak256(b"") != keccak.sha3_256(b"")
    out("Keccak-256 vectors ('' and 'abc') and the selector a9059cbb: OK")

    for b in (25, 50, 100, 200, 400, 800, 1600):
        p = keccak.KeccakP(b)
        for rounds in sorted({1, 2, p.full_rounds}):
            q = keccak.KeccakP(b, rounds)
            for _ in range(3 if b < 1600 else 1):
                A = [rng.getrandbits(p.w) for _ in range(25)]
                bits = keccak.keccak_p_bits(keccak.lanes_to_bits(A, p.w), b, rounds)
                assert keccak.bits_to_lanes(bits, p.w) == q.permute(A), (b, rounds)
    out("lane-level Keccak-p equals the bit-level FIPS 202 formulas, all 7 widths: OK")

    outs = set()
    for v in range(32):
        bits = [(v >> i) & 1 for i in range(5)]
        outs.add(tuple(bits[i] ^ ((bits[(i + 1) % 5] ^ 1) & bits[(i + 2) % 5]) for i in range(5)))
    assert len(outs) == 32
    assert keccak.cshake128(b"abc", 32) == hashlib.shake_128(b"abc").digest(32)
    assert keccak.cshake128(b"abc", 32, b"", b"x") != hashlib.shake_128(b"abc").digest(32)
    out("chi is a bijection on 5-bit rows; cSHAKE(N='', S='') = SHAKE: OK")

    for klen in (0, 3, 32, 63, 64, 65, 100, 200):
        key = rng.randbytes(klen)
        for m in (b"", b"abc", randoms[0]):
            for alg, name in ((sha2.SHA256, "sha256"), (sha2.SHA512, "sha512"), (sha2.SHA384, "sha384")):
                assert hmac_hkdf.hmac(alg, key, m) == std_hmac.new(key, m, name).digest()
    tc = hmac_hkdf.RFC5869_TC1
    prk = hmac_hkdf.hkdf_extract(sha2.SHA256, tc["salt"], tc["ikm"])
    assert prk.hex() == tc["prk"]
    assert hmac_hkdf.hkdf_expand(sha2.SHA256, prk, tc["info"], tc["L"]).hex() == tc["okm"]
    out("HMAC = Python's hmac (SHA-256/384/512, 8 key lengths); HKDF RFC 5869 TC1: OK")

    tag = sha2.SHA256.hash(le.KEY + le.M)
    m2, t2 = le.forge(sha2.SHA256, tag, len(le.KEY), le.M, le.EXTRA)
    assert hashlib.sha256(le.KEY + m2).digest() == t2
    tag = sha2.SHA512.hash(le.KEY + le.M)
    m2, t2 = le.forge(sha2.SHA512, tag, len(le.KEY), le.M, le.EXTRA)
    assert hashlib.sha512(le.KEY + m2).digest() == t2
    out("length extension forges SHA-256(k||m) and SHA-512(k||m) without k: OK")

    reduced_steps.check()
    out("published semi-free-start collisions for 41 and 42 steps of SHA-256 (ePrint 2026/3565): OK")

    for n in list(range(0, 300)) + [1056, 1556]:
        for alg in (sha2.SHA256, sha2.SHA512):
            tr = sha2.Trace()
            alg.hash(bytes(n), tr)
            assert len(tr.blocks) == alg.blocks_needed(n)
        for rate in (72, 136, 168):
            assert keccak.sponge(bytes(n), rate, 0x06, 32)[1] == keccak.permutations_needed(n, rate, 32)
    out("call-count formulas equal counted calls (0..299, 1,056 and 1,556 bytes): OK")

    # the two signature schemes at 160 bits: lean160.py works on many states at once with numpy; here it is held
    # against this folder's scalar Keccak and counted against the call-count formulas
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hash-sigs"))
    import lean160
    import lean160_vectors as V
    for n in (0, 20, 62, 74, 120, 124, 135, 136, 137, 382, 842, 1642, 2264):
        m = bytes((5 * i + n) & 0xFF for i in range(n))
        assert lean160.keccak256(m) == keccak.keccak256(m), n
        for o in (32, 40, 52, 200, 800, 1600):
            assert lean160.shake256(m, o) == keccak.shake256(m, o), (n, o)
        assert lean160.perms_of(n, 32) == keccak.permutations_needed(n, 136, 32)
        assert lean160.perms_of(n, 1600) == keccak.permutations_needed(n, 136, 1600)
    xm = bytes(range(0x21, 0x49))
    lean160.PERMS[0] = 0
    assert lean160.LeanXMSS.verify(bytes.fromhex(V.X_lowPublicKey), xm, bytes.fromhex(V.X_lowSignature))
    assert lean160.PERMS[0] == 126
    sm = bytes(range(0xA0, 0xC8))
    lean160.PERMS[0] = 0
    assert lean160.LeanSPHINCS.verify(bytes.fromhex(V.S_publicKey), sm, bytes.fromhex(V.S_signature))
    assert lean160.PERMS[0] == 920
    out("lean160.py: Keccak-256 and SHAKE256 = this folder's; official leanXMSS and leanSPHINCS signatures verify")
    out("at 126 and 920 permutations, the totals of call_counts.py: OK")
    out("all selftests: OK")
    out.save()


if __name__ == "__main__":
    main()

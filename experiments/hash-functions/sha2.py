"""SHA-224, SHA-256, SHA-384, SHA-512, SHA-512/224 and SHA-512/256, written from FIPS 180-4.

One generic class covers the family. A member is fixed by: the word size w (32 or 64 bits), the number of
rounds (64 or 80), the round constants K, the initial value H0, the rotation amounts of the four functions
Sigma0, Sigma1, sigma0, sigma1, and the digest length. Byte order is big-endian everywhere: a word is read
from bytes most significant byte first, and the length field is a big-endian integer.

Optional tracing records every intermediate value: the padded message, the message schedule W, the
eight working variables after every round, the parts of T1 and T2 in round 0, and the chaining value
after each block.

Run `python sha2.py` for the worked examples: results/sha256_abc.txt, results/sha512_abc.txt and
results/padding.txt.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from common import Report, hexlines, rotr, utf8_stdout
import constants as C


@dataclass
class Trace:
    padded: bytes = b""
    blocks: list[dict] = field(default_factory=list)


@dataclass(frozen=True)
class Sha2:
    name: str
    word: int  # 32 or 64
    rounds: int  # 64 or 80
    K: tuple[int, ...]
    H0: tuple[int, ...]
    big_sigma0: tuple[int, int, int]  # three rotations
    big_sigma1: tuple[int, int, int]
    small_sigma0: tuple[int, int, int]  # two rotations and one shift
    small_sigma1: tuple[int, int, int]
    digest_bytes: int

    @property
    def block_bytes(self) -> int:
        return 16 * self.word // 8  # 16 words: 64 or 128 bytes

    @property
    def length_bytes(self) -> int:
        return 2 * self.word // 8  # a 64-bit or a 128-bit length field

    @property
    def mask(self) -> int:
        return (1 << self.word) - 1

    # --- the six logical functions (FIPS 180-4 4.1.2 and 4.1.3) ---------------------------------
    def ch(self, x: int, y: int, z: int) -> int:
        return (x & y) ^ (~x & z & self.mask)

    def maj(self, x: int, y: int, z: int) -> int:
        return (x & y) ^ (x & z) ^ (y & z)

    def S0(self, x: int) -> int:
        a, b, c = self.big_sigma0
        return rotr(x, a, self.word) ^ rotr(x, b, self.word) ^ rotr(x, c, self.word)

    def S1(self, x: int) -> int:
        a, b, c = self.big_sigma1
        return rotr(x, a, self.word) ^ rotr(x, b, self.word) ^ rotr(x, c, self.word)

    def s0(self, x: int) -> int:
        a, b, c = self.small_sigma0
        return rotr(x, a, self.word) ^ rotr(x, b, self.word) ^ (x >> c)

    def s1(self, x: int) -> int:
        a, b, c = self.small_sigma1
        return rotr(x, a, self.word) ^ rotr(x, b, self.word) ^ (x >> c)

    # --- padding (FIPS 180-4 5.1) -----------------------------------------------------------------
    def padding(self, message_len: int) -> bytes:
        """The bytes appended to a message of message_len bytes: 0x80, zero bytes, the bit length."""
        zeros = (self.block_bytes - self.length_bytes - 1 - message_len) % self.block_bytes
        bit_len = 8 * message_len
        return b"\x80" + b"\x00" * zeros + bit_len.to_bytes(self.length_bytes, "big")

    def pad(self, message: bytes) -> bytes:
        return message + self.padding(len(message))

    def blocks_needed(self, message_len: int) -> int:
        """Compression calls for a message of message_len bytes: ceil((len + 1 + length field) / block)."""
        return -(-(message_len + 1 + self.length_bytes) // self.block_bytes)

    # --- the compression function -----------------------------------------------------------------
    def schedule(self, block: bytes) -> list[int]:
        wb = self.word // 8
        W = [int.from_bytes(block[i * wb:(i + 1) * wb], "big") for i in range(16)]
        for t in range(16, self.rounds):
            W.append((self.s1(W[t - 2]) + W[t - 7] + self.s0(W[t - 15]) + W[t - 16]) & self.mask)
        return W

    def compress(self, H: list[int], block: bytes, trace: dict | None = None) -> list[int]:
        W = self.schedule(block)
        a, b, c, d, e, f, g, h = H
        rows = []
        for t in range(self.rounds):
            t1 = (h + self.S1(e) + self.ch(e, f, g) + self.K[t] + W[t]) & self.mask
            t2 = (self.S0(a) + self.maj(a, b, c)) & self.mask
            if trace is not None and t == 0:
                trace["round0"] = {
                    "h": h, "S1(e)": self.S1(e), "Ch(e,f,g)": self.ch(e, f, g), "K[0]": self.K[0],
                    "W[0]": W[0], "T1": t1, "S0(a)": self.S0(a), "Maj(a,b,c)": self.maj(a, b, c), "T2": t2,
                }
            h, g, f, e, d, c, b, a = g, f, e, (d + t1) & self.mask, c, b, a, (t1 + t2) & self.mask
            rows.append((a, b, c, d, e, f, g, h))
        out = [(x + y) & self.mask for x, y in zip(H, (a, b, c, d, e, f, g, h))]  # feed-forward
        if trace is not None:
            trace.update({"H_in": list(H), "W": W, "rows": rows, "H_out": out})
        return out

    # --- whole messages ----------------------------------------------------------------------------
    def hash_state(self, message: bytes, H: list[int] | tuple[int, ...] | None = None,
                   prior_len: int = 0, trace: Trace | None = None) -> list[int]:
        """Pad and compress. H and prior_len let a caller continue from a known chaining value, as if
        prior_len bytes (a multiple of the block size) had already been processed: the length field then
        counts prior_len + len(message) bytes. This is what the length-extension attack needs."""
        assert prior_len % self.block_bytes == 0
        state = list(self.H0 if H is None else H)
        padded = message + self.padding(prior_len + len(message))
        if trace is not None:
            trace.padded = padded
        for off in range(0, len(padded), self.block_bytes):
            record = {} if trace is not None else None
            state = self.compress(state, padded[off:off + self.block_bytes], record)
            if trace is not None:
                trace.blocks.append(record)
        return state

    def digest_of_state(self, state: list[int]) -> bytes:
        raw = b"".join(v.to_bytes(self.word // 8, "big") for v in state)
        return raw[:self.digest_bytes]

    def hash(self, message: bytes, trace: Trace | None = None) -> bytes:
        return self.digest_of_state(self.hash_state(message, trace=trace))

    def state_of_digest(self, digest: bytes) -> list[int]:
        """Read a full-length digest back as the eight chaining words (only possible without truncation)."""
        wb = self.word // 8
        assert len(digest) == 8 * wb, "a truncated digest does not give the whole state"
        return [int.from_bytes(digest[i * wb:(i + 1) * wb], "big") for i in range(8)]


_R256 = dict(big_sigma0=(2, 13, 22), big_sigma1=(6, 11, 25), small_sigma0=(7, 18, 3), small_sigma1=(17, 19, 10))
_R512 = dict(big_sigma0=(28, 34, 39), big_sigma1=(14, 18, 41), small_sigma0=(1, 8, 7), small_sigma1=(19, 61, 6))

SHA256 = Sha2("SHA-256", 32, 64, tuple(C.TABLE_K256), tuple(C.TABLE_H["SHA-256"]), digest_bytes=32, **_R256)
SHA224 = Sha2("SHA-224", 32, 64, tuple(C.TABLE_K256), tuple(C.TABLE_H["SHA-224"]), digest_bytes=28, **_R256)
SHA512 = Sha2("SHA-512", 64, 80, tuple(C.TABLE_K512), tuple(C.TABLE_H["SHA-512"]), digest_bytes=64, **_R512)
SHA384 = Sha2("SHA-384", 64, 80, tuple(C.TABLE_K512), tuple(C.TABLE_H["SHA-384"]), digest_bytes=48, **_R512)
SHA512_224 = Sha2("SHA-512/224", 64, 80, tuple(C.TABLE_K512), tuple(C.TABLE_H["SHA-512/224"]),
                  digest_bytes=28, **_R512)
SHA512_256 = Sha2("SHA-512/256", 64, 80, tuple(C.TABLE_K512), tuple(C.TABLE_H["SHA-512/256"]),
                  digest_bytes=32, **_R512)
ALL = [SHA224, SHA256, SHA384, SHA512, SHA512_224, SHA512_256]


def sha256(m: bytes) -> bytes:
    return SHA256.hash(m)


# ---------------------------------------------------------------------------------------------
# worked examples
# ---------------------------------------------------------------------------------------------
def words(values, w: int) -> str:
    return " ".join(f"{v:0{w // 4}x}" for v in values)


def trace_report(alg: Sha2, message: bytes, name: str, rounds_shown: set[int] | None = None) -> None:
    out = Report(name)
    tr = Trace()
    digest = alg.hash(message, tr)
    hexw = alg.word // 4
    out(f"{alg.name}({message!r}): full trace")
    out()
    out(f"message: {len(message)} bytes = {8 * len(message)} bits: {message.hex()}")
    out(f"padded:  {len(tr.padded)} bytes = {len(tr.padded) // alg.block_bytes} block(s) of {alg.block_bytes} bytes")
    out(f"         0x80 at byte {len(message)}, length field = last {alg.length_bytes} bytes (big-endian bits)")
    for line in hexlines(tr.padded, 16 if alg.word == 32 else 16):
        out(line)
    out()
    for b, blk in enumerate(tr.blocks):
        per = 8 if alg.word == 32 else 4
        out(f"block {b}: message schedule W[0..{alg.rounds - 1}], {per} words per line,")
        out("  each line starting with the index of its first word")
        for i in range(0, alg.rounds, per):
            out(f"  {i:2d}: {words(blk['W'][i:i + per], alg.word)}")
        out()
        out(f"block {b}: initial working variables a..h = chaining value H")
        if alg.word == 32:
            out("  " + words(blk["H_in"], 32))
        else:
            out("        " + words(blk["H_in"][:4], 64))
            out("        " + words(blk["H_in"][4:], 64))
        out()
        r0 = blk["round0"]
        out(f"block {b}: round t = 0 in detail (mod 2^{alg.word})")
        for key in ("h", "S1(e)", "Ch(e,f,g)", "K[0]", "W[0]"):
            out(f"  {key:<10} = {r0[key]:0{hexw}x}")
        out(f"  T1 = h + S1(e) + Ch(e,f,g) + K[0] + W[0] = {r0['T1']:0{hexw}x}")
        for key in ("S0(a)", "Maj(a,b,c)"):
            out(f"  {key:<10} = {r0[key]:0{hexw}x}")
        out(f"  T2 = S0(a) + Maj(a,b,c)                 = {r0['T2']:0{hexw}x}")
        out(f"  new a = T1 + T2 = {(r0['T1'] + r0['T2']) & alg.mask:0{hexw}x}; "
            f"new e = d + T1 = {(blk['H_in'][3] + r0['T1']) & alg.mask:0{hexw}x}")
        if alg.word == 32 and b == 0:
            a, bb, c, d, e, f, g, h = blk["H_in"]
            out()
            out("  the parts of round 0, bit operations on 32-bit words:")
            for n in alg.big_sigma1:
                out(f"    ROTR{n:<2}(e = {e:08x}) = {rotr(e, n, 32):08x}")
            out(f"    S1(e) = XOR of the three             = {alg.S1(e):08x}")
            out(f"    e AND f       = {e & f:08x}")
            out(f"    (NOT e) AND g = {~e & g & alg.mask:08x}")
            out(f"    Ch(e,f,g)     = XOR of the two       = {alg.ch(e, f, g):08x}")
            for n in alg.big_sigma0:
                out(f"    ROTR{n:<2}(a = {a:08x}) = {rotr(a, n, 32):08x}")
            out(f"    S0(a) = XOR of the three             = {alg.S0(a):08x}")
            out(f"    Maj(a,b,c): bitwise majority of {a:08x} {bb:08x} {c:08x} = {alg.maj(a, bb, c):08x}")
            out("    T1 as a sum of integers:")
            out(f"      {h} + {alg.S1(e)} + {alg.ch(e, f, g)} + {alg.K[0]} + {blk['W'][0]}")
            total = h + alg.S1(e) + alg.ch(e, f, g) + alg.K[0] + blk["W"][0]
            out(f"      = {total} = 0x{total:x}; mod 2^32 -> 0x{total & alg.mask:08x}")
            W = blk["W"]
            out()
            out("  schedule word W[17] = s1(W[15]) + W[10] + s0(W[2]) + W[1]:")
            for n in alg.small_sigma1[:2]:
                out(f"    ROTR{n}(W[15] = {W[15]:08x}) = {rotr(W[15], n, 32):08x}")
            out(f"    SHR{alg.small_sigma1[2]}(W[15]) = {W[15] >> alg.small_sigma1[2]:08x}")
            out(f"    s1(W[15]) = {alg.s1(W[15]):08x}; W[10] = {W[10]:08x}")
            out(f"    s0(W[2])  = {alg.s0(W[2]):08x}; W[1]  = {W[1]:08x}")
            out(f"    W[17] = {W[17]:08x}")
            out("  schedule word W[18] = s1(W[16]) + W[11] + s0(W[3]) + W[2]:")
            for n in alg.small_sigma1[:2]:
                out(f"    ROTR{n}(W[16] = {W[16]:08x}) = {rotr(W[16], n, 32):08x}")
            out(f"    SHR{alg.small_sigma1[2]}(W[16]) = {W[16] >> alg.small_sigma1[2]:08x}")
            out(f"    s1(W[16]) = {alg.s1(W[16]):08x} = W[18] (the other three terms are 0)")
        out()
        out(f"block {b}: working variables after round t (a b c d e f g h)"
            + ("" if alg.word == 32 else "; a..d, then e..h"))
        for t, row in enumerate(blk["rows"]):
            if rounds_shown is None or t in rounds_shown:
                if alg.word == 32:
                    out(f"  t={t:2d} {words(row, 32)}")
                else:
                    out(f"  t={t:2d} {words(row[:4], 64)}")
                    out(f"       {words(row[4:], 64)}")
        out()
        out(f"block {b}: feed-forward H_i = H_(i-1) + (a..h after the last round)")
        for i in range(8):
            last = blk["rows"][-1][i]
            out(f"  {'abcdefgh'[i]}: {blk['H_in'][i]:0{hexw}x} + {last:0{hexw}x} = {blk['H_out'][i]:0{hexw}x}")
        out()
    out(f"digest ({alg.digest_bytes} bytes):")
    for i in range(0, len(digest), 32):
        out(f"  {digest[i:i + 32].hex()}")
    print(f"saved {out.save()}")


def padding_report() -> None:
    out = Report("padding")
    out("SHA-256 padding: blocks and padding bytes by message length (block = 64 bytes)")
    out("  len  blocks  0x00 bytes  padded len  last 9 bytes of the padded message")
    for n in (0, 1, 3, 55, 56, 63, 64, 65, 119, 120):
        p = SHA256.padding(n)
        padded = b"\x61" * n + p
        assert len(padded) == 64 * SHA256.blocks_needed(n)
        out(f"  {n:3d}  {len(padded) // 64:6d}  {len(p) - 9:10d}  {len(padded):10d}  {padded[-9:].hex(' ')}")
    out()
    out("SHA-512 padding (block = 128 bytes, 16-byte length field)")
    out("  len  blocks  0x00 bytes  padded len")
    for n in (0, 3, 111, 112, 127, 128):
        p = SHA512.padding(n)
        out(f"  {n:3d}  {(n + len(p)) // 128:6d}  {len(p) - 17:10d}  {n + len(p):10d}")
    out()
    out("The 55-byte and 56-byte messages in full (message bytes shown as 61 = 'a')")
    for n in (55, 56):
        padded = b"a" * n + SHA256.padding(n)
        out(f"  {n} bytes -> {len(padded)} bytes")
        for line in hexlines(padded, 16, "    "):
            out(line)
    print(f"saved {out.save()}")


def chain_report() -> None:
    """A two-block message: only the chaining values, to show the Merkle-Damgard chain."""
    out = Report("sha256_two_blocks")
    m = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
    tr = Trace()
    digest = SHA256.hash(m, tr)
    out(f"SHA-256 of the {len(m)}-byte message")
    out(f"  {m.decode()!r}")
    out(f"padded to {len(tr.padded)} bytes = {len(tr.blocks)} blocks; the 0x80 byte is byte {len(m)},")
    out("so it no longer leaves room for the 8-byte length in block 0")
    for line in hexlines(tr.padded):
        out(line)
    out()
    out("H0 (initial value):")
    out("  " + words(tr.blocks[0]["H_in"], 32))
    for i, blk in enumerate(tr.blocks):
        out(f"H{i + 1} = compress(H{i}, block {i}):")
        out("  " + words(blk["H_out"], 32))
    out()
    out("digest = H2:")
    out(f"  {digest.hex()}")
    print(f"saved {out.save()}")


def main() -> None:
    utf8_stdout()
    chain_report()
    trace_report(SHA256, b"abc", "sha256_abc")
    trace_report(SHA512, b"abc", "sha512_abc", rounds_shown={0, 1, 2, 3, 78, 79})
    padding_report()


if __name__ == "__main__":
    main()

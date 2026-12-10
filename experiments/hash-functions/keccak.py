"""Keccak-p[b, nr] for every width b = 25, 50, 100, 200, 400, 800, 1600, the sponge, and the instances
Keccak-256 (Ethereum), Keccak-512, SHA3-224/256/384/512, SHAKE128/256 and cSHAKE128/256, written from
FIPS 202 and NIST SP 800-185.

Conventions (FIPS 202 Section 3.1):
  * The state is 5 x 5 lanes of w = b / 25 bits. Lane (x, y) has x, y = 0 .. 4; x is the column, y the row.
    We keep the state as a list A of 25 integers with A[x + 5*y] = lane (x, y).
  * Bit z of lane (x, y) is bit number w*(5y + x) + z of the state string. For b = 1600 this means: lane
    (x, y) is the 8 bytes at offset 8*(x + 5y) of the byte string, read LITTLE-endian (the first byte holds
    bits z = 0 .. 7). Inside a byte, the first bit of the bit string is the least significant bit.
  * Indices x and y are taken mod 5 everywhere, z mod w.

The sponge works on byte strings. The domain bits of each instance and the first bit of the padding are
combined into one "suffix" byte (the Keccak team calls it the delimited suffix): 0x01 for the original
Keccak, 0x06 for SHA-3, 0x1F for SHAKE, 0x04 for cSHAKE. The last padding bit is 0x80 in the last byte of
the block. When both fall into the same byte, that byte is suffix | 0x80 (0x81, 0x86, 0x9F, 0x84).

A second, deliberately naive implementation (`keccak_p_bits`) follows the bit formulas of FIPS 202 Section
3.2 literally, on a list of 1600 (or b) bits. selftest.py checks that both agree for every width.

Run `python keccak.py` for the worked examples: results/keccak256_empty.txt, results/keccak256_abc.txt and
results/keccak_widths.txt.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from common import Report, hexlines, rotl, utf8_stdout
import constants as C


@dataclass
class Trace:
    """Filled by a traced permutation: the state after each step of round 0 and after every round."""
    start: list[int] = field(default_factory=list)
    round0: dict[str, list[int]] = field(default_factory=dict)
    theta_cd: tuple[list[int], list[int]] = ((), ())  # type: ignore[assignment]
    after_round: list[list[int]] = field(default_factory=list)


class KeccakP:
    """Keccak-p[b, nr]; Keccak-f[b] is Keccak-p[b, 12 + 2l]."""

    def __init__(self, b: int = 1600, rounds: int | None = None):
        assert b in (25, 50, 100, 200, 400, 800, 1600)
        self.b = b
        self.w = b // 25
        self.ell = self.w.bit_length() - 1
        self.full_rounds = 12 + 2 * self.ell
        self.rounds = self.full_rounds if rounds is None else rounds
        self.mask = (1 << self.w) - 1
        self.rho = C.derive_rho(self.w)
        # the round constants of the full rounds; Keccak-p[b, nr] uses the LAST nr of them
        self.rc = C.derive_rc(self.full_rounds, self.w)

    # --- the five step mappings (FIPS 202 Section 3.2) ----------------------------------------------
    def theta(self, A: list[int]) -> tuple[list[int], list[int], list[int]]:
        Cx = [A[x] ^ A[x + 5] ^ A[x + 10] ^ A[x + 15] ^ A[x + 20] for x in range(5)]
        Dx = [Cx[(x - 1) % 5] ^ rotl(Cx[(x + 1) % 5], 1, self.w) for x in range(5)]
        return [A[i] ^ Dx[i % 5] for i in range(25)], Cx, Dx

    def rho_step(self, A: list[int]) -> list[int]:
        return [rotl(A[x + 5 * y], self.rho[(x, y)], self.w) for y in range(5) for x in range(5)]

    def pi(self, A: list[int]) -> list[int]:
        # A'[x, y] = A[(x + 3y) mod 5, x]
        return [A[((x + 3 * y) % 5) + 5 * x] for y in range(5) for x in range(5)]

    def chi(self, A: list[int]) -> list[int]:
        out = []
        for y in range(5):
            for x in range(5):
                a = A[x + 5 * y]
                b = A[(x + 1) % 5 + 5 * y]
                c = A[(x + 2) % 5 + 5 * y]
                out.append(a ^ ((~b & self.mask) & c))
        return out

    def iota(self, A: list[int], ir: int) -> list[int]:
        out = list(A)
        out[0] ^= self.rc[ir]
        return out

    def round(self, A: list[int], ir: int) -> list[int]:
        A, _, _ = self.theta(A)
        return self.iota(self.chi(self.pi(self.rho_step(A))), ir)

    def permute(self, A: list[int], trace: Trace | None = None) -> list[int]:
        first = self.full_rounds - self.rounds
        if trace is not None:
            trace.start = list(A)
        for ir in range(first, self.full_rounds):
            if trace is not None and ir == first:
                t, cx, dx = self.theta(A)
                r = self.rho_step(t)
                p = self.pi(r)
                c = self.chi(p)
                i = self.iota(c, ir)
                trace.theta_cd = (cx, dx)
                trace.round0 = {"theta": t, "rho": r, "pi": p, "chi": c, "iota": i}
                A = i
            else:
                A = self.round(A, ir)
            if trace is not None:
                trace.after_round.append(list(A))
        return A


KECCAK_F1600 = KeccakP(1600)


# ---------------------------------------------------------------------------------------------
# The naive bit-level reference, straight from the formulas of FIPS 202 Section 3.2
# ---------------------------------------------------------------------------------------------
def keccak_p_bits(S: list[int], b: int, nr: int) -> list[int]:
    w = b // 25
    ell = w.bit_length() - 1

    def get(A, x, y, z):
        return A[w * (5 * (y % 5) + (x % 5)) + (z % w)]

    for ir in range(12 + 2 * ell - nr, 12 + 2 * ell):
        A = S
        # theta
        Cb = [[get(A, x, 0, z) ^ get(A, x, 1, z) ^ get(A, x, 2, z) ^ get(A, x, 3, z) ^ get(A, x, 4, z)
               for z in range(w)] for x in range(5)]
        Db = [[Cb[(x - 1) % 5][z] ^ Cb[(x + 1) % 5][(z - 1) % w] for z in range(w)] for x in range(5)]
        A1 = [0] * b
        for y in range(5):
            for x in range(5):
                for z in range(w):
                    A1[w * (5 * y + x) + z] = get(A, x, y, z) ^ Db[x][z]
        # rho (Algorithm 2): offsets (t+1)(t+2)/2 along the walk
        A2 = [0] * b
        for z in range(w):
            A2[z] = A1[z]
        x, y = 1, 0
        for t in range(24):
            for z in range(w):
                A2[w * (5 * y + x) + z] = get(A1, x, y, z - (t + 1) * (t + 2) // 2)
            x, y = y, (2 * x + 3 * y) % 5
        # pi
        A3 = [0] * b
        for y in range(5):
            for x in range(5):
                for z in range(w):
                    A3[w * (5 * y + x) + z] = get(A2, x + 3 * y, x, z)
        # chi
        A4 = [0] * b
        for y in range(5):
            for x in range(5):
                for z in range(w):
                    A4[w * (5 * y + x) + z] = get(A3, x, y, z) ^ ((get(A3, x + 1, y, z) ^ 1) & get(A3, x + 2, y, z))
        # iota
        RC = [0] * w
        for j in range(ell + 1):
            RC[(1 << j) - 1] = C.rc_bit(j + 7 * ir)
        for z in range(w):
            A4[z] ^= RC[z]
        S = A4
    return S


def lanes_to_bits(A: list[int], w: int) -> list[int]:
    return [(A[i] >> z) & 1 for i in range(25) for z in range(w)]


def bits_to_lanes(S: list[int], w: int) -> list[int]:
    return [sum(S[w * i + z] << z for z in range(w)) for i in range(25)]


# ---------------------------------------------------------------------------------------------
# The sponge on bytes, for b = 1600
# ---------------------------------------------------------------------------------------------
def bytes_to_lanes(block: bytes) -> list[int]:
    """200 bytes -> 25 lanes; lane (x, y) = bytes 8(x+5y) .. 8(x+5y)+7, little-endian."""
    return [int.from_bytes(block[8 * i:8 * i + 8], "little") for i in range(25)]


def lanes_to_bytes(A: list[int]) -> bytes:
    return b"".join(v.to_bytes(8, "little") for v in A)


def pad(message_len: int, rate: int, suffix: int) -> bytes:
    """pad10*1 with the domain bits in front, on bytes: suffix byte, zero bytes, final 0x80."""
    q = rate - (message_len % rate)  # 1 .. rate padding bytes
    if q == 1:
        return bytes([suffix | 0x80])
    return bytes([suffix]) + b"\x00" * (q - 2) + b"\x80"


@dataclass
class SpongeTrace:
    padded: bytes = b""
    blocks: list[bytes] = field(default_factory=list)
    perm_traces: list[Trace] = field(default_factory=list)
    squeezes: int = 0


def sponge(message: bytes, rate: int, suffix: int, out_len: int, perm: KeccakP = KECCAK_F1600,
           trace: SpongeTrace | None = None) -> tuple[bytes, int]:
    """Absorb the padded message rate bytes at a time, then squeeze out_len bytes.
    Returns (output, number of permutation calls)."""
    assert perm.b == 1600 and 0 < rate < 200
    padded = message + pad(len(message), rate, suffix)
    A = [0] * 25
    calls = 0
    if trace is not None:
        trace.padded = padded
    for off in range(0, len(padded), rate):
        block = padded[off:off + rate]
        B = bytes_to_lanes(block + b"\x00" * (200 - rate))  # the capacity part gets zeros
        A = [a ^ b for a, b in zip(A, B)]
        t = Trace() if trace is not None else None
        A = perm.permute(A, t)
        calls += 1
        if trace is not None:
            trace.blocks.append(block)
            trace.perm_traces.append(t)
    out = b""
    while True:
        out += lanes_to_bytes(A)[:rate]
        if len(out) >= out_len:
            break
        A = perm.permute(A)
        calls += 1
        if trace is not None:
            trace.squeezes += 1
    return out[:out_len], calls


def permutations_needed(message_len: int, rate: int, out_len: int) -> int:
    """floor(len / rate) + 1 absorbing calls, plus one call for each further rate bytes of output."""
    return message_len // rate + 1 + (out_len - 1) // rate


# ---------------------------------------------------------------------------------------------
# The instances
# ---------------------------------------------------------------------------------------------
def keccak(c_bits: int, out_bits: int, suffix: int):
    rate = 200 - c_bits // 8

    def f(message: bytes) -> bytes:
        return sponge(message, rate, suffix, out_bits // 8)[0]
    return f


keccak224 = keccak(448, 224, 0x01)
keccak256 = keccak(512, 256, 0x01)  # Ethereum's Keccak-256 (the "KEC" of the Yellow Paper)
keccak384 = keccak(768, 384, 0x01)
keccak512 = keccak(1024, 512, 0x01)
sha3_224 = keccak(448, 224, 0x06)
sha3_256 = keccak(512, 256, 0x06)
sha3_384 = keccak(768, 384, 0x06)
sha3_512 = keccak(1024, 512, 0x06)


def shake128(message: bytes, out_len: int) -> bytes:
    return sponge(message, 168, 0x1F, out_len)[0]


def shake256(message: bytes, out_len: int) -> bytes:
    return sponge(message, 136, 0x1F, out_len)[0]


# SP 800-185 encodings for cSHAKE
def left_encode(x: int) -> bytes:
    n = max(1, (x.bit_length() + 7) // 8)
    return bytes([n]) + x.to_bytes(n, "big")


def encode_string(s: bytes) -> bytes:
    return left_encode(8 * len(s)) + s


def bytepad(x: bytes, w: int) -> bytes:
    z = left_encode(w) + x
    return z + b"\x00" * ((-len(z)) % w)


def cshake(message: bytes, out_len: int, rate: int, function_name: bytes = b"", customization: bytes = b"") -> bytes:
    if not function_name and not customization:
        return sponge(message, rate, 0x1F, out_len)[0]  # SP 800-185: then cSHAKE is SHAKE
    prefix = bytepad(encode_string(function_name) + encode_string(customization), rate)
    return sponge(prefix + message, rate, 0x04, out_len)[0]


def cshake128(m: bytes, out_len: int, n: bytes = b"", s: bytes = b"") -> bytes:
    return cshake(m, out_len, 168, n, s)


def cshake256(m: bytes, out_len: int, n: bytes = b"", s: bytes = b"") -> bytes:
    return cshake(m, out_len, 136, n, s)


def selector(signature: str) -> bytes:
    """The Solidity function selector: the first 4 bytes of Keccak-256 of the canonical signature."""
    return keccak256(signature.encode())[:4]


# ---------------------------------------------------------------------------------------------
# worked examples
# ---------------------------------------------------------------------------------------------
def state_lines(A: list[int]) -> list[str]:
    """25 lanes as 10 lines: row y, lanes x = 0, 1, 2 on the first line and x = 3, 4 on the second."""
    out = []
    for y in range(5):
        row = [f"{A[x + 5 * y]:016x}" for x in range(5)]
        out.append(f"  y={y}  x=0..2  {' '.join(row[:3])}")
        out.append(f"       x=3..4  {' '.join(row[3:])}")
    return out


def trace_report(message: bytes, name: str, label: str) -> None:
    out = Report(name)
    st = SpongeTrace()
    digest, calls = sponge(message, 136, 0x01, 32, trace=st)
    out(f"Keccak-256({label}): rate 136 bytes, capacity 64 bytes, suffix 0x01, full trace")
    out()
    out(f"message: {len(message)} bytes: {message.hex() or '(empty)'}")
    out(f"padded:  {len(st.padded)} bytes = {len(st.blocks)} block(s) of 136 bytes")
    nz = [(i, v) for i, v in enumerate(st.padded) if v]
    out("non-zero bytes of the padded block (offset: value):")
    out("  " + "  ".join(f"{i}: {v:02x}" for i, v in nz))
    out()
    A0 = bytes_to_lanes(st.blocks[0] + b"\x00" * 64)
    out("the block as lanes: lane (x,y) = bytes 8(x+5y) .. 8(x+5y)+7, little-endian;")
    out("lanes 17..24 (x+5y >= 17) are the capacity and stay zero when absorbing")
    for i, v in enumerate(A0):
        if v:
            x, y = i % 5, i // 5
            out(f"  lane {i:2d} (x={x},y={y}), bytes {8 * i}..{8 * i + 7}: "
                f"{st.blocks[0][8 * i:8 * i + 8].hex(' ')}")
            out(f"     read little-endian: 0x{v:016x}")
    out()
    t = st.perm_traces[0]
    out("state before the permutation (zero state XOR the block):")
    for line in state_lines(t.start):
        out(line)
    out()
    cx, dx = t.theta_cd
    out("round 0, theta: column parities C[x] and D[x] = C[x-1] XOR rotl(C[x+1], 1)")
    for x in range(5):
        out(f"  x={x}: C = {cx[x]:016x}   D = {dx[x]:016x}")
    for step in ("theta", "rho", "pi", "chi", "iota"):
        out()
        extra = f" (RC[0] = 0x{KECCAK_F1600.rc[0]:016x} XORed into lane (0,0))" if step == "iota" else ""
        out(f"round 0, after {step}{extra}:")
        for line in state_lines(t.round0[step]):
            out(line)
    out()
    out("after round 1:")
    for line in state_lines(t.after_round[1]):
        out(line)
    out()
    out("after round 23 (the end of Keccak-f[1600]):")
    for line in state_lines(t.after_round[23]):
        out(line)
    out()
    final = t.after_round[23]
    out("squeeze: the first 32 bytes of the state = lanes 0..3, little-endian")
    for i in range(4):
        out(f"  lane {i} = 0x{final[i]:016x} -> bytes {final[i].to_bytes(8, 'little').hex(' ')}")
    out()
    out("Keccak-256 digest:")
    out(f"  {digest.hex()}")
    out(f"permutation calls: {calls}")
    sha3 = sha3_256(message)
    out()
    out("for comparison, SHA3-256 (suffix 0x06) of the same input:")
    out(f"  {sha3.hex()}")
    print(f"saved {out.save()}")


def widths_report() -> None:
    out = Report("keccak_widths")
    out("The seven Keccak-f permutations: b = 25 w, w = 2^l, rounds = 12 + 2 l")
    out("     b    w  l  rounds  first RC of the full rounds (hex, w bits)")
    for b in (25, 50, 100, 200, 400, 800, 1600):
        p = KeccakP(b)
        out(f"  {b:4d}  {p.w:3d}  {p.ell}  {p.full_rounds:6d}  " + " ".join(f"{v:x}" for v in p.rc[:4]) + " ...")
    out()
    out("rho offsets mod w for each width (lane order x+5y = 0..24)")
    for b in (25, 50, 100, 200, 400, 800, 1600):
        p = KeccakP(b)
        out(f"  w={p.w:2d}: " + " ".join(str(p.rho[(i % 5, i // 5)]) for i in range(25)))
    out()
    out("Keccak-f[200] applied to the all-zero state (lanes of 8 bits, hex):")
    p = KeccakP(200)
    out("  " + " ".join(f"{v:02x}" for v in p.permute([0] * 25)))
    out("Keccak-f[1600] applied to the all-zero state, first 4 lanes:")
    out("  " + " ".join(f"{v:016x}" for v in KECCAK_F1600.permute([0] * 25)[:4]))
    out()
    out("chi on one row of 5 bits is a permutation of the 32 row values:")
    rows = []
    for v in range(32):
        bits = [(v >> i) & 1 for i in range(5)]
        o = sum((bits[i] ^ ((bits[(i + 1) % 5] ^ 1) & bits[(i + 2) % 5])) << i for i in range(5))
        rows.append(o)
    out(f"  distinct outputs: {len(set(rows))} of 32")
    out("  " + " ".join(f"{o:02d}" for o in rows[:16]))
    out("  " + " ".join(f"{o:02d}" for o in rows[16:]))
    print(f"saved {out.save()}")


def padding_report() -> None:
    out = Report("keccak_padding")
    out("Sponge padding on bytes: domain bits + pad10*1 (rate r bytes)")
    out("  instance     suffix  rate  len   padding bytes (first ... last)       blocks")
    cases = [("Keccak-256", 0x01, 136), ("SHA3-256", 0x06, 136), ("SHAKE128", 0x1F, 168),
             ("cSHAKE128", 0x04, 168)]
    for name, suffix, rate in cases:
        for n in (0, rate - 2, rate - 1, rate):
            p = pad(n, rate, suffix)
            shown = p.hex(" ") if len(p) <= 3 else f"{p[0]:02x} 00 x {len(p) - 2} {p[-1]:02x}"
            out(f"  {name:<11}  0x{suffix:02x}  {rate:5d}  {n:3d}   {shown:<35} {(n + len(p)) // rate}")
    out()
    out("the bits of the suffix byte, least significant bit first (FIPS 202 bit order):")
    for name, suffix, bits in (("Keccak", 0x01, "1"), ("SHA-3", 0x06, "01 1"), ("SHAKE", 0x1F, "1111 1"),
                               ("cSHAKE", 0x04, "00 1")):
        lsb = "".join(str((suffix >> i) & 1) for i in range(8))
        out(f"  {name:<7} 0x{suffix:02x} = bits {lsb}  (domain bits + first pad bit: {bits})")
    print(f"saved {out.save()}")


def main() -> None:
    utf8_stdout()
    padding_report()
    trace_report(b"", "keccak256_empty", '""')
    trace_report(b"abc", "keccak256_abc", '"abc"')
    widths_report()


if __name__ == "__main__":
    main()

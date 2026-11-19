"""SSZ (Simple Serialize) - the consensus layer's encoding and Merkle hashing, byte by byte.

Serialisation (what goes on the wire, before snappy compression):
  * uintN: N/8 bytes little-endian.  boolean: 1 byte.  Vector/Bytes32/Bitvector: fixed size.
  * Container: a FIXED PART (each fixed-size field inline, each variable-size field replaced by a
    4-byte little-endian OFFSET), followed by a VARIABLE PART (the variable fields, in order).
    Offsets count from the start of the container, so a reader can jump to any field.
  * List[T, N]: elements concatenated (offsets first if T is variable-size); no length prefix -
    the length follows from the byte count. Bitlist: bits little-endian plus a final 1 "delimiter" bit.

hash_tree_root (the identity of an object, used for signing and Merkle proofs):
  * pack basic values into 32-byte chunks, or use each element's / field's root as a chunk;
  * pad the chunk count to the next power of two (to the LIMIT for lists/bitlists) with zero chunks;
  * hash pairs with SHA-256 up to a single root; for lists and bitlists, mix in the length:
    root = sha256(merkle_root || uint256_le(length)).

Simplifications: no unions, progressive types or stable containers; deserialisation checks are the
basic ones (offset order and bounds). Values are plain Python: int, bool, bytes, list[bool] for bits,
list for vectors/lists, dict for containers.

Run:  python ssz.py            (annotated examples + Merkle tree)
      python ssz.py --selftest (known answers + internal consistency)
"""
from __future__ import annotations

import argparse
from hashlib import sha256

ZERO_HASHES = [bytes(32)]
for _ in range(64):
    ZERO_HASHES.append(sha256(ZERO_HASHES[-1] * 2).digest())


def next_pow2(n: int) -> int:
    return 1 if n <= 1 else 1 << (n - 1).bit_length()


def merkleize(chunks: list[bytes], limit: int | None = None) -> bytes:
    """Root of a binary tree over chunks, padded with zero chunks to next_pow2(limit or len)."""
    width = next_pow2(limit if limit is not None else len(chunks))
    assert len(chunks) <= width, "more chunks than the limit"
    depth = width.bit_length() - 1
    layer = list(chunks)
    for d in range(depth):
        if len(layer) % 2:
            layer.append(ZERO_HASHES[d])  # zero subtree of height d
        layer = [sha256(layer[i] + layer[i + 1]).digest() for i in range(0, len(layer), 2)]
    return layer[0] if layer else ZERO_HASHES[depth]


def mix_in_length(root: bytes, length: int) -> bytes:
    return sha256(root + length.to_bytes(32, "little")).digest()


def pack(data: bytes) -> list[bytes]:
    """Split bytes into 32-byte chunks, right-padding the last one with zeros."""
    return [data[i : i + 32].ljust(32, b"\0") for i in range(0, len(data), 32)] or []


# ------------------------------------------------------------------ types
class SSZType:
    fixed = True
    size = 0  # serialized size of fixed-size types

    def serialize(self, v) -> bytes: ...
    def deserialize(self, b: bytes): ...
    def root(self, v) -> bytes: ...


class Uint(SSZType):
    def __init__(self, bits: int):
        self.size, self.name = bits // 8, f"uint{bits}"

    def serialize(self, v: int) -> bytes:
        return int(v).to_bytes(self.size, "little")

    def deserialize(self, b: bytes) -> int:
        assert len(b) == self.size
        return int.from_bytes(b, "little")

    def root(self, v) -> bytes:
        return self.serialize(v).ljust(32, b"\0")


class Boolean(Uint):
    def __init__(self):
        self.size, self.name = 1, "boolean"

    def deserialize(self, b: bytes) -> bool:
        assert b in (b"\0", b"\1")
        return b == b"\1"


class ByteVector(SSZType):
    def __init__(self, n: int):
        self.size, self.name = n, f"Bytes{n}"

    def serialize(self, v: bytes) -> bytes:
        assert len(v) == self.size
        return bytes(v)

    def deserialize(self, b: bytes) -> bytes:
        assert len(b) == self.size
        return bytes(b)

    def root(self, v) -> bytes:
        return merkleize(pack(self.serialize(v)))


class Bitvector(SSZType):
    def __init__(self, n: int):
        self.n, self.size, self.name = n, (n + 7) // 8, f"Bitvector[{n}]"

    def serialize(self, bits: list[bool]) -> bytes:
        assert len(bits) == self.n
        return bits_to_bytes(bits)

    def deserialize(self, b: bytes) -> list[bool]:
        return bytes_to_bits(b)[: self.n]

    def root(self, v) -> bytes:
        return merkleize(pack(self.serialize(v)), limit=(self.n + 255) // 256)


class Bitlist(SSZType):
    fixed = False

    def __init__(self, limit: int):
        self.limit, self.name = limit, f"Bitlist[{limit}]"

    def serialize(self, bits: list[bool]) -> bytes:
        assert len(bits) <= self.limit
        return bits_to_bytes(list(bits) + [True])  # delimiter bit marks the length

    def deserialize(self, b: bytes) -> list[bool]:
        bits = bytes_to_bits(b)
        last = max(i for i, x in enumerate(bits) if x)  # the delimiter
        return bits[:last]

    def root(self, v) -> bytes:
        data = bits_to_bytes(v) if v else b""
        return mix_in_length(merkleize(pack(data), limit=(self.limit + 255) // 256), len(v))


class Vector(SSZType):
    def __init__(self, elem: SSZType, n: int):
        self.elem, self.n, self.name = elem, n, f"Vector[{elem.name}, {n}]"
        self.fixed = elem.fixed
        self.size = elem.size * n if elem.fixed else 0

    def serialize(self, v: list) -> bytes:
        assert len(v) == self.n
        return serialize_sequence([self.elem] * self.n, v)

    def deserialize(self, b: bytes) -> list:
        return deserialize_sequence([self.elem] * self.n, b)

    def root(self, v) -> bytes:
        if isinstance(self.elem, Uint):
            return merkleize(pack(self.serialize(v)), limit=(self.n * self.elem.size + 31) // 32)
        return merkleize([self.elem.root(x) for x in v], limit=self.n)


class List(SSZType):
    fixed = False

    def __init__(self, elem: SSZType, limit: int):
        self.elem, self.limit, self.name = elem, limit, f"List[{elem.name}, {limit}]"

    def serialize(self, v: list) -> bytes:
        assert len(v) <= self.limit
        return serialize_sequence([self.elem] * len(v), v)

    def deserialize(self, b: bytes) -> list:
        if self.elem.fixed:
            n = len(b) // self.elem.size
        else:
            n = int.from_bytes(b[:4], "little") // 4 if b else 0
        return deserialize_sequence([self.elem] * n, b)

    def root(self, v) -> bytes:
        if isinstance(self.elem, Uint):
            chunks, limit = pack(self.serialize(v)), (self.limit * self.elem.size + 31) // 32
        else:
            chunks, limit = [self.elem.root(x) for x in v], self.limit
        return mix_in_length(merkleize(chunks, limit=limit), len(v))


class ByteList(List):
    def __init__(self, limit: int):
        super().__init__(Uint(8), limit)
        self.name = f"ByteList[{limit}]"

    def serialize(self, v: bytes) -> bytes:
        return bytes(v)

    def deserialize(self, b: bytes) -> bytes:
        return bytes(b)


class Container(SSZType):
    def __init__(self, name: str, fields: list[tuple[str, SSZType]]):
        self.name, self.fields = name, fields
        self.fixed = all(t.fixed for _, t in fields)
        self.size = sum(t.size for _, t in fields) if self.fixed else 0

    def serialize(self, v: dict) -> bytes:
        return serialize_sequence([t for _, t in self.fields], [v[n] for n, _ in self.fields])

    def deserialize(self, b: bytes) -> dict:
        vals = deserialize_sequence([t for _, t in self.fields], b)
        return {n: x for (n, _), x in zip(self.fields, vals)}

    def field_roots(self, v: dict) -> list[bytes]:
        return [t.root(v[n]) for n, t in self.fields]

    def root(self, v) -> bytes:
        return merkleize(self.field_roots(v))


# ------------------------------------------------------------------ helpers
def bits_to_bytes(bits: list[bool]) -> bytes:
    out = bytearray((len(bits) + 7) // 8)
    for i, bit in enumerate(bits):
        if bit:
            out[i // 8] |= 1 << (i % 8)  # bit i lives in byte i//8, little-endian within the byte
    return bytes(out)


def bytes_to_bits(b: bytes) -> list[bool]:
    return [bool(b[i // 8] >> (i % 8) & 1) for i in range(len(b) * 8)]


def serialize_sequence(types: list[SSZType], values: list) -> bytes:
    """Fixed part (values or 4-byte offsets) followed by the variable part."""
    fixed_len = sum(t.size if t.fixed else 4 for t in types)
    fixed, variable = [], []
    offset = fixed_len
    for t, v in zip(types, values):
        if t.fixed:
            fixed.append(t.serialize(v))
        else:
            data = t.serialize(v)
            fixed.append(offset.to_bytes(4, "little"))
            variable.append(data)
            offset += len(data)
    return b"".join(fixed) + b"".join(variable)


def layout(types: list[SSZType], b: bytes) -> list[tuple[int, int, int | None]]:
    """For each element: (start, end, offset_position or None). Checks the offsets."""
    pos, spans, var = 0, [], []
    for t in types:
        if t.fixed:
            spans.append([pos, pos + t.size, None])
            pos += t.size
        else:
            off = int.from_bytes(b[pos : pos + 4], "little")
            spans.append([off, None, pos])
            var.append(len(spans) - 1)
            pos += 4
    for k, i in enumerate(var):
        spans[i][1] = spans[var[k + 1]][0] if k + 1 < len(var) else len(b)
    starts = [spans[i][0] for i in var]
    assert not var or starts[0] == pos, "first offset must point just past the fixed part"
    assert starts == sorted(starts) and all(s <= len(b) for s in starts), "bad offsets"
    if not var:
        assert pos == len(b), "wrong length for a fixed-size object"
    return [tuple(s) for s in spans]


def deserialize_sequence(types: list[SSZType], b: bytes) -> list:
    return [t.deserialize(b[s:e]) for t, (s, e, _) in zip(types, layout(types, b))]


def hash_tree_root(t: SSZType, v) -> bytes:
    return t.root(v)


# ------------------------------------------------------------------ Merkle proofs
def field_proof(c: Container, v: dict, name: str) -> tuple[int, list[bytes]]:
    """Generalized index and sibling branch (leaf to root) proving field `name` of container c."""
    leaves = c.field_roots(v)
    width = next_pow2(len(leaves))
    leaves += [bytes(32)] * (width - len(leaves))
    index = [n for n, _ in c.fields].index(name)
    gindex = width + index
    branch, layer, i = [], leaves, index
    while len(layer) > 1:
        branch.append(layer[i ^ 1])
        layer = [sha256(layer[k] + layer[k + 1]).digest() for k in range(0, len(layer), 2)]
        i //= 2
    return gindex, branch


def verify_proof(leaf: bytes, gindex: int, branch: list[bytes], root: bytes) -> bool:
    node = leaf
    for sibling in branch:
        node = sha256(sibling + node).digest() if gindex & 1 else sha256(node + sibling).digest()
        gindex //= 2
    return gindex == 1 and node == root


# ------------------------------------------------------------------ consensus types used here
uint8, uint64, boolean = Uint(8), Uint(64), Boolean()
Bytes4, Bytes32, Bytes96 = ByteVector(4), ByteVector(32), ByteVector(96)
Root = Bytes32
Checkpoint = Container("Checkpoint", [("epoch", uint64), ("root", Root)])
AttestationData = Container("AttestationData", [
    ("slot", uint64), ("index", uint64), ("beacon_block_root", Root),
    ("source", Checkpoint), ("target", Checkpoint)])
# Electra Attestation: MAX_VALIDATORS_PER_COMMITTEE * MAX_COMMITTEES_PER_SLOT = 2048 * 64
Attestation = Container("Attestation", [
    ("aggregation_bits", Bitlist(2048 * 64)), ("data", AttestationData),
    ("signature", Bytes96), ("committee_bits", Bitvector(64))])
SingleAttestation = Container("SingleAttestation", [  # Electra gossip on beacon_attestation_{subnet}
    ("committee_index", uint64), ("attester_index", uint64), ("data", AttestationData), ("signature", Bytes96)])
StatusV2 = Container("StatusV2", [  # Fulu req/resp Status v2
    ("fork_digest", Bytes4), ("finalized_root", Root), ("finalized_epoch", uint64),
    ("head_root", Root), ("head_slot", uint64), ("earliest_available_slot", uint64)])
ForkData = Container("ForkData", [("current_version", Bytes4), ("genesis_validators_root", Root)])
ENRForkID = Container("ENRForkID", [
    ("fork_digest", Bytes4), ("next_fork_version", Bytes4), ("next_fork_epoch", uint64)])


def h(tag: str) -> bytes:
    """Deterministic placeholder 32-byte value (sha256 of a label) for example roots."""
    return sha256(tag.encode()).digest()


def sample_objects() -> dict[str, tuple[Container, dict]]:
    """Example values (placeholder roots; plausible mainnet-sized numbers)."""
    cp_src = {"epoch": 420_000, "root": h("source")}
    cp_tgt = {"epoch": 420_001, "root": h("target")}
    data = {"slot": 13_440_032, "index": 0, "beacon_block_root": h("head"), "source": cp_src, "target": cp_tgt}
    bits = [i % 3 == 0 for i in range(500)]  # 500-member committee, every third validator voted
    att = {"aggregation_bits": bits, "data": data, "signature": bytes([0xB0]) + bytes(95),
           "committee_bits": [i == 5 for i in range(64)]}
    status = {"fork_digest": bytes.fromhex("cb0d1acc"), "finalized_root": h("fin"), "finalized_epoch": 419_998,
              "head_root": h("head"), "head_slot": 13_440_032, "earliest_available_slot": 13_000_000}
    return {"Checkpoint": (Checkpoint, cp_src), "AttestationData": (AttestationData, data),
            "Attestation": (Attestation, att), "StatusV2": (StatusV2, status)}


# ------------------------------------------------------------------ explain mode
def short(b: bytes, n: int = 8) -> str:
    return b.hex(" ") if len(b) <= n else b[:n].hex(" ") + f" .. ({len(b)} B)"


def explain(c: Container, v: dict, out=print) -> None:
    b = c.serialize(v)
    types = [t for _, t in c.fields]
    spans = layout(types, b)
    fixed_len = sum(t.size if t.fixed else 4 for t in types)
    out(f"{c.name}: {len(b)} bytes = fixed part {fixed_len} B + variable part {len(b) - fixed_len} B")
    out(f"  {'off':>4}  {'field':<24} {'type':<22} bytes")
    for (name, t), (s, e, off_pos) in zip(c.fields, spans):
        if off_pos is None:
            out(f"  {s:4d}  {name:<24} {t.name:<22} {short(b[s:e])}")
        else:
            out(f"  {off_pos:4d}  {name:<24} {'offset (uint32 LE)':<22} {b[off_pos:off_pos+4].hex(' ')} -> {s}")
    for (name, t), (s, e, off_pos) in zip(c.fields, spans):
        if off_pos is not None:
            out(f"  {s:4d}  {name + ' [var]':<24} {t.name:<22} {short(b[s:e])}")


def draw_tree(c: Container, v: dict, out=print) -> None:
    """Text drawing of the Merkle tree whose leaves are the field roots (first 4 bytes shown)."""
    leaves = c.field_roots(v)
    width = next_pow2(len(leaves))
    names = [n for n, _ in c.fields] + ["(zero pad)"] * (width - len(leaves))
    layers = [leaves + [bytes(32)] * (width - len(leaves))]
    while len(layers[-1]) > 1:
        prev = layers[-1]
        layers.append([sha256(prev[i] + prev[i + 1]).digest() for i in range(0, len(prev), 2)])
    out(f"hash_tree_root({c.name}) - generalized index g: node g has children 2g and 2g+1")
    for depth, layer in enumerate(reversed(layers)):
        first = 1 << depth
        row = "  ".join(f"g{first + i}:{x[:4].hex()}" for i, x in enumerate(layer))
        out(f"  depth {depth}: {row}")
    for i, (n, leaf) in enumerate(zip(names, layers[0])):
        out(f"  leaf g{width + i:<3} {n:<20} {leaf.hex()}")


def run_examples() -> None:
    objs = sample_objects()
    for name in ("Checkpoint", "AttestationData", "Attestation", "StatusV2"):
        c, v = objs[name]
        print()
        explain(c, v)
        print(f"  hash_tree_root = {c.root(v).hex()}")
    print()
    c, v = objs["AttestationData"]
    draw_tree(c, v)
    g, branch = field_proof(c, v, "target")
    print(f"  proof of 'target': gindex {g}, {len(branch)} sibling hashes ({32 * len(branch)} B), "
          f"verifies: {verify_proof(c.fields[4][1].root(v['target']), g, branch, c.root(v))}")
    print()
    c, v = objs["Checkpoint"]
    draw_tree(c, v)


# ------------------------------------------------------------------ self-test
def selftest() -> None:
    # 1. Known answers that need no external file
    assert ZERO_HASHES[1].hex() == "f5a5fd42d16a20302798ef6ed309979b43003d2320d9f0e8ea9831a92759fb4b"
    assert Checkpoint.root({"epoch": 0, "root": bytes(32)}) == ZERO_HASHES[1]  # two zero chunks
    # mainnet phase0 fork digest (b5303f2a, the digest every phase0 mainnet node advertised)
    gvr = bytes.fromhex("4b363db94e286120d76eb905340fdd4e54bfe9f06bf33ff6cf5ad27f511bfe95")
    assert ForkData.root({"current_version": bytes(4), "genesis_validators_root": gvr})[:4].hex() == "b5303f2a"
    # 2. Serialisation rules
    assert uint64.serialize(0x0102) == bytes.fromhex("0201000000000000")  # little-endian
    assert Bitlist(8).serialize([True, False, True]) == bytes([0b1101])  # bits 1,0,1 + delimiter
    assert Bitlist(8).serialize([]) == b"\x01"
    assert Bitlist(16).serialize([False] * 8) == bytes([0x00, 0x01])  # delimiter spills to a new byte
    assert Bitvector(4).serialize([False, True, False, False]) == b"\x02"
    lst = List(uint64, 4)  # limit 4 uint64 = 1 chunk: root = mix(chunk, len)
    assert lst.root([1, 2]) == mix_in_length(uint64.serialize(1) + uint64.serialize(2) + bytes(16), 2)
    assert List(uint64, 1024).root([]) == mix_in_length(ZERO_HASHES[8], 0)  # 1024*8/32 = 256 chunks
    # 3. Round trips and offset structure for every sample object
    for name, (c, v) in sample_objects().items():
        b = c.serialize(v)
        assert c.deserialize(b) == v, name
        g, branch = field_proof(c, v, c.fields[-1][0])
        assert verify_proof(c.fields[-1][1].root(v[c.fields[-1][0]]), g, branch, c.root(v))
    c, v = sample_objects()["Attestation"]
    b = c.serialize(v)
    assert int.from_bytes(b[:4], "little") == 4 + 128 + 96 + 8 == 236  # offset of aggregation_bits
    assert len(b) == 236 + (500 + 1 + 7) // 8
    assert AttestationData.size == 128 and StatusV2.size == 92 and ENRForkID.size == 16
    # 3b. Independent check of the zero-subtree shortcut: naive full padding to 512 chunks
    bits = v["aggregation_bits"]
    layer = pack(bits_to_bytes(bits)) + [bytes(32)] * (512 - len(pack(bits_to_bytes(bits))))
    while len(layer) > 1:
        layer = [sha256(layer[i] + layer[i + 1]).digest() for i in range(0, len(layer), 2)]
    assert mix_in_length(layer[0], len(bits)) == c.fields[0][1].root(bits)
    # 4. A wrong offset must be rejected
    bad = (1).to_bytes(4, "little") + b[4:]
    try:
        c.deserialize(bad)
        rejected = False
    except AssertionError:
        rejected = True
    assert rejected, "bad offset accepted"
    print("ssz selftest OK: zero-hash/Checkpoint/ForkData known answers, phase0 mainnet digest b5303f2a, "
          "bit packing, list mix-in, naive-vs-shortcut Merkle root, 4 round trips + Merkle proofs, offset rejection")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest() if a.selftest else run_examples()

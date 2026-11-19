"""Snappy as used by `ssz_snappy`: a minimal block compressor/decompressor and the framing format.

Consensus-layer messages are SSZ bytes compressed with snappy (phase0 p2p-interface.md):
  * gossip: snappy BLOCK format - varint(uncompressed length) then a sequence of elements;
  * req/resp: varint(SSZ length) then snappy FRAMES (stream identifier + chunks with CRC32C),
    responses preceded by a 1-byte result code.

Block format (google/snappy format_description.txt). Each element starts with a tag byte whose
low two bits give its kind:
  00 literal  : length-1 in the upper 6 bits (60..63 = length-1 follows in 1..4 LE bytes), then bytes
  01 copy, 1-byte offset : length 4..11 in bits 2-4, offset = bits 5-7 << 8 | next byte
  10 copy, 2-byte offset : length 1..64 in the upper 6 bits, then offset (uint16 LE)
  11 copy, 4-byte offset : like 10 with a uint32 offset
Framing format (framing_format.txt): chunk = type (1 B) + length (3 B LE) + data. Stream identifier
ff 06 00 00 "sNaPpY"; type 00 = compressed chunk, 01 = uncompressed chunk; both start with a masked
CRC32C of the uncompressed data; at most 65,536 uncompressed bytes per chunk.

Simplification: the compressor is a short greedy matcher (4-byte hash, copies with 2-byte offsets),
so its output is valid snappy but usually a little larger than Google's implementation would give.
There are no published snappy vectors in the cloned sources; the self-test checks CRC32C against
its standard check value, decodes hand-assembled streams, and round-trips data.

Run:  python snappy.py            (annotated gossip and req/resp encodings of a StatusV2)
      python snappy.py --selftest
"""
from __future__ import annotations

import argparse
from hashlib import sha256

# ------------------------------------------------------------------ varint and CRC32C
def uvarint(n: int) -> bytes:
    out = bytearray()
    while True:
        byte, n = n & 0x7F, n >> 7
        out.append(byte | (0x80 if n else 0))
        if not n:
            return bytes(out)


def read_uvarint(b: bytes, pos: int = 0) -> tuple[int, int]:
    n = shift = 0
    while True:
        byte = b[pos]
        n |= (byte & 0x7F) << shift
        pos, shift = pos + 1, shift + 7
        if byte < 0x80:
            return n, pos


CRC32C_TABLE = []
for i in range(256):
    c = i
    for _ in range(8):
        c = (c >> 1) ^ 0x82F63B78 if c & 1 else c >> 1  # Castagnoli polynomial, reflected
    CRC32C_TABLE.append(c)


def crc32c(data: bytes) -> int:
    crc = 0xFFFFFFFF
    for byte in data:
        crc = CRC32C_TABLE[(crc ^ byte) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def masked_crc(data: bytes) -> int:
    c = crc32c(data)
    return (((c >> 15) | (c << 17)) + 0xA282EAD8) & 0xFFFFFFFF


# ------------------------------------------------------------------ block format
def literal(data: bytes) -> bytes:
    n = len(data) - 1
    if n < 60:
        return bytes([n << 2]) + data
    nbytes = (n.bit_length() + 7) // 8
    return bytes([(59 + nbytes) << 2]) + n.to_bytes(nbytes, "little") + data


def compress(data: bytes) -> bytes:
    """Greedy: remember the last position of every 4-byte sequence; emit literal + copy."""
    out, table, pos, lit_start = bytearray(uvarint(len(data))), {}, 0, 0
    while pos + 4 <= len(data):
        key = data[pos : pos + 4]
        cand = table.get(key)
        table[key] = pos
        if cand is None or pos - cand > 0xFFFF:
            pos += 1
            continue
        length = 4
        while pos + length < len(data) and length < 64 and data[cand + length] == data[pos + length]:
            length += 1
        if lit_start < pos:
            out += literal(data[lit_start:pos])
        out += bytes([((length - 1) << 2) | 0b10]) + (pos - cand).to_bytes(2, "little")
        pos += length
        lit_start = pos
    if lit_start < len(data):
        out += literal(data[lit_start:])
    return bytes(out)


def decompress(b: bytes, trace: list | None = None) -> bytes:
    """Decode a snappy block. If trace is a list, append one description per element."""
    n, pos = read_uvarint(b)
    if trace is not None:
        trace.append((0, b[:pos], f"varint: uncompressed length {n}"))
    out = bytearray()
    while pos < len(b):
        start, tag = pos, b[pos]
        kind = tag & 3
        if kind == 0:
            length = (tag >> 2) + 1
            pos += 1
            if length > 60:
                extra = length - 60
                length = int.from_bytes(b[pos : pos + extra], "little") + 1
                pos += extra
            out += b[pos : pos + length]
            desc = f"literal, {length} B"
            pos += length
        else:
            if kind == 1:
                length, offset = ((tag >> 2) & 7) + 4, ((tag >> 5) << 8) | b[pos + 1]
                pos += 2
            else:
                width = 2 if kind == 2 else 4
                length, offset = (tag >> 2) + 1, int.from_bytes(b[pos + 1 : pos + 1 + width], "little")
                pos += 1 + width
            if not 0 < offset <= len(out):
                raise ValueError("copy offset outside the output")
            for _ in range(length):  # byte by byte: overlapping copies repeat a pattern
                out.append(out[-offset])
            desc = f"copy {length} B from {offset} B back"
        if trace is not None:
            trace.append((start, b[start:pos], desc))
    if len(out) != n:
        raise ValueError("length mismatch")
    return bytes(out)


# ------------------------------------------------------------------ framing format
STREAM_ID = b"\xff\x06\x00\x00sNaPpY"


def frame(data: bytes) -> bytes:
    out = bytearray(STREAM_ID)
    for i in range(0, max(len(data), 1), 65536):
        chunk = data[i : i + 65536]
        comp = compress(chunk)  # a compressed chunk holds a complete block, varint preamble included
        kind, body = (0x00, comp) if len(comp) < len(chunk) else (0x01, chunk)
        payload = masked_crc(chunk).to_bytes(4, "little") + body
        out += bytes([kind]) + len(payload).to_bytes(3, "little") + payload
    return bytes(out)


def unframe(b: bytes, trace: list | None = None) -> bytes:
    assert b.startswith(STREAM_ID), "missing stream identifier"
    if trace is not None:
        trace.append((0, STREAM_ID, 'stream identifier: type ff, length 6, "sNaPpY"'))
    pos, out = len(STREAM_ID), bytearray()
    while pos < len(b):
        kind, length = b[pos], int.from_bytes(b[pos + 1 : pos + 4], "little")
        crc, body = int.from_bytes(b[pos + 4 : pos + 8], "little"), b[pos + 8 : pos + 4 + length]
        data = decompress(body) if kind == 0x00 else body
        assert kind in (0, 1) and masked_crc(data) == crc, "bad chunk"
        if trace is not None:
            name = "compressed" if kind == 0 else "uncompressed"
            trace.append((pos, b[pos : pos + 8], f"{name} chunk: type {kind:02x}, length {length}, masked CRC32C {crc:08x}"))
        out += data
        pos += 4 + length
    return bytes(out)


# ------------------------------------------------------------------ demo
def print_trace(trace, base: int = 0) -> None:
    for off, raw, desc in trace:
        shown = raw.hex(" ") if len(raw) <= 10 else raw[:10].hex(" ") + " .."
        print(f"  {base + off:4d}  {shown:<32} {desc}")


def run_examples() -> None:
    from ssz import sample_objects, StatusV2, SingleAttestation
    data = sample_objects()["AttestationData"][1]
    single = SingleAttestation.serialize({"committee_index": 5, "attester_index": 1_234_567, "data": data,
                                          "signature": b"".join(sha256(bytes([i])).digest() for i in range(3))})  # 96 random-looking B
    topic = b"/eth2/8c9f62fe/beacon_attestation_17/ssz_snappy"
    block = compress(single)
    print(f"== Gossip: SingleAttestation as a snappy BLOCK ({len(single)} B SSZ -> {len(block)} B)")
    print(f"  topic {topic.decode()}")
    tr: list = []
    decompress(block, tr)
    print_trace(tr)
    msg_id = sha256(bytes.fromhex("01000000") + len(topic).to_bytes(8, "little") + topic + single).digest()[:20]
    print("  message-id = SHA256(MESSAGE_DOMAIN_VALID_SNAPPY || le64(len(topic)) || topic || ssz)[:20] (Altair+)")
    print(f"             = {msg_id.hex()}")

    ssz_bytes = StatusV2.serialize(sample_objects()["StatusV2"][1])

    resp = b"\x00" + uvarint(len(ssz_bytes)) + frame(ssz_bytes)
    print(f"\n== Req/resp response chunk for Status: result + varint + snappy FRAMES ({len(resp)} B on the wire)")
    print(f"     0  {resp[:1].hex():<32} result code 0 = success")
    print(f"     1  {uvarint(len(ssz_bytes)).hex(' '):<32} varint: SSZ length {len(ssz_bytes)}")
    tr = []
    unframe(resp[1 + len(uvarint(len(ssz_bytes))) :], tr)
    print_trace(tr, base=1 + len(uvarint(len(ssz_bytes))))

    print("\n== Compression on typical payloads (this simple compressor)")
    print(f"  {'payload':<46} {'raw':>7} {'block':>7} {'framed':>7}")
    zeros = bytes(4096)
    rnd = sha256(b"seed").digest()
    noise = b"".join(sha256(rnd + i.to_bytes(4, "little")).digest() for i in range(128))
    cases = [("StatusV2 (92 B, mostly hashes)", ssz_bytes),
             ("SingleAttestation (240 B)", single),
             ("Attestation (299 B, bitlist + sparse sig)", sample_objects()["Attestation"][0].serialize(
                 sample_objects()["Attestation"][1])),
             ("4096 zero bytes (empty block fields)", zeros),
             ("4096 random bytes (hashes, signatures, blobs)", noise)]
    for name, data in cases:
        print(f"  {name:<46} {len(data):>7} {len(compress(data)):>7} {len(frame(data)):>7}")


# ------------------------------------------------------------------ self-test
def selftest() -> None:
    assert crc32c(b"123456789") == 0xE3069283  # standard CRC-32C check value
    assert uvarint(300) == b"\xac\x02" and read_uvarint(b"\xac\x02") == (300, 2)
    # Hand-assembled block: "abcd" literal + copy(len 8, offset 4) -> "abcdabcdabcd"
    assert decompress(bytes([12, 3 << 2]) + b"abcd" + bytes([((8 - 4) << 2) | 1, 4])) == b"abcd" * 3
    # Same with a 2-byte-offset copy, and a long literal (61 B uses the 1-extra-byte form)
    assert decompress(bytes([12, 3 << 2]) + b"abcd" + bytes([(7 << 2) | 2, 4, 0])) == b"abcd" * 3
    long_lit = bytes(range(61))
    assert decompress(uvarint(61) + bytes([60 << 2, 60]) + long_lit) == long_lit
    assert literal(long_lit)[:2] == bytes([60 << 2, 60])
    for data in [b"", b"x", b"hello hello hello hello", bytes(100_000), bytes(range(256)) * 300]:
        assert decompress(compress(data)) == data
        assert unframe(frame(data)) == data
    assert len(compress(bytes(4096))) < 300
    print("snappy selftest OK: CRC32C check value, varint, hand-assembled literal/copy elements, "
          "round trips (block and framed, up to 100 kB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest() if a.selftest else run_examples()

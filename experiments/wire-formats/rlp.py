"""RLP (Recursive Length Prefix) - the execution layer's wire encoding, byte by byte.

RLP knows only two kinds of value: a byte string and a list of values. Everything else
(integers, addresses, hashes, structs) must first be turned into one of those two.
Integers become big-endian byte strings without leading zeros (0 -> empty string).

The first byte of every item says what follows (the five length-prefix cases):

    0x00..0x7f  one byte, its own encoding           (single byte < 0x80)
    0x80..0xb7  string of 0..55 bytes                 prefix = 0x80 + length
    0xb8..0xbf  string of 56+ bytes                   prefix = 0xb7 + len(length), then length (big-endian)
    0xc0..0xf7  list whose payload is 0..55 bytes     prefix = 0xc0 + payload length
    0xf8..0xff  list whose payload is 56+ bytes       prefix = 0xf7 + len(length), then length

Simplifications: the decoder returns bytes and lists only (a schema is needed to know that
some byte string is "really" an integer); it rejects non-canonical encodings, as clients do.

Run:  python rlp.py            (annotated examples)
      python rlp.py --selftest (known-answer tests from vectors/rlp_vectors.json)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

Item = bytes | int | str | list  # what the encoder accepts
HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- encoder
def to_bytes(value: bytes | int | str) -> bytes:
    """Integers -> minimal big-endian bytes (0 -> b''); text -> UTF-8."""
    if isinstance(value, int):
        if value < 0:
            raise ValueError("RLP integers are unsigned")
        return value.to_bytes((value.bit_length() + 7) // 8, "big")
    if isinstance(value, str):
        return value.encode()
    return bytes(value)


def length_prefix(length: int, short_base: int) -> bytes:
    """short_base = 0x80 for strings, 0xc0 for lists."""
    if length <= 55:
        return bytes([short_base + length])
    len_bytes = to_bytes(length)
    return bytes([short_base + 55 + len(len_bytes)]) + len_bytes


def encode(item: Item) -> bytes:
    if isinstance(item, list):
        payload = b"".join(encode(x) for x in item)
        return length_prefix(len(payload), 0xC0) + payload
    data = to_bytes(item)
    if len(data) == 1 and data[0] < 0x80:
        return data
    return length_prefix(len(data), 0x80) + data


# ---------------------------------------------------------------- decoder
def read_header(buf: bytes, pos: int) -> tuple[bool, int, int, str]:
    """Return (is_list, payload_start, payload_length, case_name) for the item at pos."""
    b = buf[pos]
    if b < 0x80:
        return False, pos, 1, "single byte"
    if b <= 0xB7:
        return False, pos + 1, b - 0x80, "short string"
    if b <= 0xBF:
        n = b - 0xB7
        length = int.from_bytes(buf[pos + 1 : pos + 1 + n], "big")
        if buf[pos + 1] == 0 or length <= 55:
            raise ValueError("non-canonical long string length")
        return False, pos + 1 + n, length, "long string"
    if b <= 0xF7:
        return True, pos + 1, b - 0xC0, "short list"
    n = b - 0xF7
    length = int.from_bytes(buf[pos + 1 : pos + 1 + n], "big")
    if buf[pos + 1] == 0 or length <= 55:
        raise ValueError("non-canonical long list length")
    return True, pos + 1 + n, length, "long list"


def decode_at(buf: bytes, pos: int) -> tuple[bytes | list, int]:
    """Decode one item starting at pos; return (value, position after the item)."""
    is_list, start, length, case = read_header(buf, pos)
    end = start + length
    if end > len(buf):
        raise ValueError("item runs past end of input")
    if not is_list:
        value = buf[start:end]
        if case == "short string" and length == 1 and value[0] < 0x80:
            raise ValueError("single byte < 0x80 must not have a prefix")
        return value, end
    items, p = [], start
    while p < end:
        x, p = decode_at(buf, p)
        items.append(x)
    if p != end:
        raise ValueError("list payload length mismatch")
    return items, end


def decode(buf: bytes) -> bytes | list:
    value, end = decode_at(buf, 0)
    if end != len(buf):
        raise ValueError(f"{len(buf) - end} trailing bytes")
    return value


# ---------------------------------------------------------------- explain mode
def show_value(data: bytes) -> str:
    if data and all(32 <= c < 127 for c in data) and len(data) > 1:
        return f'"{data.decode()}"'
    if len(data) <= 8:
        if not data:
            return "empty (= int 0)"
        n = int.from_bytes(data, "big")
        return f"int {n}" if len(data) == 1 else f"int {n} (0x{data.hex()})"
    return f"{len(data)} bytes"


def prefix_rule(case: str, header: bytes, length: int) -> str:
    if case in ("short string", "short list"):
        base = 0x80 if case == "short string" else 0xC0
        return f"0x{header[0]:02x} = 0x{base:02x}+{length}"
    base = 0xB7 if case == "long string" else 0xF7
    n = len(header) - 1
    return f"0x{header[0]:02x} = 0x{base:02x}+{n} length bytes, length {length}"


def explain(buf: bytes, pos: int = 0, depth: int = 0, spec=None, out=print) -> int:
    """Print one annotated line per item. spec names the item: "name" or ("name", [child specs])."""
    name, kids = (spec, None) if spec is None or isinstance(spec, str) else spec
    label = f"{name}: " if name else ""
    indent = "  " * depth
    is_list, start, length, case = read_header(buf, pos)
    header = buf[pos:start]
    if is_list:
        out(f"{pos:5d}  {header.hex(' '):<26} {indent}{label}list ({case}, {prefix_rule(case, header, length)} B payload)")
        p, i = start, 0
        while p < start + length:
            p = explain(buf, p, depth + 1, kids[i] if kids and i < len(kids) else None, out)
            i += 1
        return p
    payload = buf[start : start + length]
    if case == "single byte":
        out(f"{pos:5d}  {payload.hex():<26} {indent}{label}{show_value(payload)}  (byte < 0x80 is its own encoding)")
    else:
        shown = payload.hex(" ") if length <= 5 else payload[:5].hex(" ") + " .."
        out(f"{pos:5d}  {'[' + header.hex(' ') + '] ' + shown:<26} {indent}{label}{show_value(payload)}  "
            f"({case}, prefix {prefix_rule(case, header, length)})")
    return start + length


def demo_hello() -> tuple[list, list]:
    """devp2p Hello: [protocolVersion, clientId, [[cap, version], ...], listenPort, nodeKey(64 B)]."""
    node_key = bytes(range(64))  # placeholder 64-byte public key (x || y)
    msg = [5, "Geth/v1.16.0-stable/linux-amd64/go1.24", [["eth", 68], ["eth", 69], ["snap", 1]], 0, node_key]
    cap = ("cap", ["name", "version"])
    names = ("Hello", ["protocolVersion", "clientId", ("capabilities", [cap] * 3),
                       "listenPort (0 = unused)", "nodeKey (secp256k1 pubkey x||y)"])
    return msg, names


def demo_status() -> tuple[list, list]:
    """eth/69 Status: [version, networkid, genesis, forkid=[hash, next], earliest, latest, latestHash]."""
    genesis = bytes.fromhex("d4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3")  # mainnet
    latest_hash = bytes.fromhex("aa" * 32)  # placeholder head hash; forkid = mainnet after BPO2 (EIP-7607)
    msg = [69, 1, genesis, [bytes.fromhex("07c9462e"), 0], 0, 23_800_000, latest_hash]
    names = ("Status", ["version", "networkid", "genesis", ("forkid", ["fork-hash", "fork-next"]),
                        "earliest", "latest", "latestHash"])
    return msg, names


def run_examples() -> None:
    examples: list[tuple[str, Item, list | None]] = [
        ("integer 0", 0, None), ("integer 15", 15, None), ("integer 127", 127, None),
        ("integer 128", 128, None), ("integer 1024", 1024, None),
        ("55-byte string (last short string)", "Lorem ipsum dolor sit amet, consectetur adipisicing eli", None),
        ("56-byte string (first long string)", "Lorem ipsum dolor sit amet, consectetur adipisicing elit", None),
        ("nested list [[], [[]], [[], [[]]]]", [[], [[]], [[], [[]]]], None),
    ]
    examples.append(("devp2p Hello-like list",) + demo_hello())
    examples.append(("eth/69 Status-like list (placeholder head)",) + demo_status())
    for title, value, names in examples:
        enc = encode(value)
        print(f"\n== {title}: {len(enc)} bytes\n  off  [prefix] payload bytes   meaning")
        explain(enc, spec=names)


# ---------------------------------------------------------------- self-test
def from_json(x):
    return [from_json(y) for y in x] if isinstance(x, list) else x


def as_decoded(x) -> bytes | list:
    """What decode() should return for a JSON input value."""
    return [as_decoded(y) for y in x] if isinstance(x, list) else to_bytes(x)


def selftest() -> None:
    vectors = json.loads((HERE / "vectors" / "rlp_vectors.json").read_text())["vectors"]
    for v in vectors:
        enc = encode(from_json(v["in"]))
        assert enc.hex() == v["out"], (v["in"], enc.hex())
        assert decode(enc) == as_decoded(v["in"])
    # 32 nested lists -> two-byte list length (from the same leanSpec test file)
    assert encode([["asdf", "qwer", "zxcv"]] * 32)[:3] == bytes.fromhex("f90200")
    # EIP-2124 forkid RLP vectors
    assert encode([bytes(4), 0]).hex() == "c6840000000080"
    assert encode([bytes.fromhex("deadbeef"), 0xBADDCAFE]).hex() == "ca84deadbeef84baddcafe"
    assert encode([b"\xff" * 4, 2**64 - 1]).hex() == "ce84ffffffff88ffffffffffffffff"
    # Canonical-form checks: the decoder must reject these
    for bad in ["8100", "8105", "b80100", "c3", "f80100", "0000"]:
        try:
            decode(bytes.fromhex(bad))
        except (ValueError, IndexError):
            continue
        raise AssertionError(f"accepted non-canonical {bad}")
    for msg in (demo_hello()[0], demo_status()[0]):
        assert decode(encode(msg)) == as_decoded(msg)
    print(f"rlp selftest OK: {len(vectors)} RLP vectors + 3 EIP-2124 forkid encodings + 6 rejection cases")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--hex", help="explain an arbitrary RLP hex string")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.hex:
        explain(bytes.fromhex(a.hex.removeprefix("0x")))
    else:
        run_examples()

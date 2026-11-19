"""Ethereum Node Records (EIP-778): decode, identify, verify - and what post-quantum keys would cost.

An ENR is the RLP list [signature, seq, k1, v1, k2, v2, ...] with keys sorted, written as text
"enr:" + base64url(RLP) without padding. Identity scheme "v4":
  * secp256k1 = 33-byte compressed public key; signature = 64-byte r||s ECDSA over
    keccak256(RLP([seq, k1, v1, ...])) (the same list without the signature);
  * node ID = keccak256(64-byte uncompressed public key x||y).
Consensus clients add: eth2 = SSZ ENRForkID (16 B), attnets = Bitvector[64], syncnets =
Bitvector[4], cgc = custody group count (Fulu), nfd = next fork digest (Fulu), quic = UDP port.
The maximum encoded size of a record is 300 bytes (EIP-778, devp2p enr.md).

Implementation notes: secp256k1 point decompression and ECDSA verification are written in pure
Python (affine coordinates, modular inverses via pow) - slow but short, and only for public data.
Keccak-256 comes from pycryptodome (Crypto.Hash.keccak).

Run:  python enr.py            (EIP-778 example + mainnet consensus bootnodes + PQ size table)
      python enr.py --selftest
      python enr.py enr:-IS4Q...   (decode any record)
"""
from __future__ import annotations

import argparse
import base64
import ipaddress
import re
import sys
from pathlib import Path

import rlp
from ssz import ENRForkID, Bitvector

try:
    from Crypto.Hash import keccak
except ImportError:
    sys.exit("This script needs pycryptodome for Keccak-256: pip install pycryptodome")

HERE = Path(__file__).resolve().parent
MAX_RECORD = 300

# ------------------------------------------------------------------ secp256k1 (pure Python)
P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def keccak256(data: bytes) -> bytes:
    return keccak.new(digest_bits=256, data=data).digest()


def decompress(pub33: bytes) -> tuple[int, int]:
    """y^2 = x^3 + 7 mod p; p = 3 mod 4, so sqrt(a) = a^((p+1)/4). Prefix 02/03 = parity of y."""
    x = int.from_bytes(pub33[1:], "big")
    y = pow((x**3 + 7) % P, (P + 1) // 4, P)
    if y * y % P != (x**3 + 7) % P:
        raise ValueError("x is not on the curve")
    if y % 2 != pub33[0] - 2:
        y = P - y
    return x, y


def point_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    if a == b:
        lam = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return x, (lam * (a[0] - x) - a[1]) % P


def point_mul(k: int, pt):
    result = None
    while k:
        if k & 1:
            result = point_add(result, pt)
        pt = point_add(pt, pt)
        k >>= 1
    return result


def ecdsa_verify(msg_hash: bytes, sig64: bytes, pub) -> bool:
    r, s = int.from_bytes(sig64[:32], "big"), int.from_bytes(sig64[32:], "big")
    if not (1 <= r < N and 1 <= s < N):
        return False
    w = pow(s, -1, N)
    z = int.from_bytes(msg_hash, "big")
    pt = point_add(point_mul(z * w % N, G), point_mul(r * w % N, pub))
    return pt is not None and pt[0] % N == r


# ------------------------------------------------------------------ record decoding
def text_to_rlp(text: str) -> bytes:
    body = text.strip().removeprefix("enr:")
    return base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))


def decode_record(text: str) -> dict:
    raw = text_to_rlp(text)
    items = rlp.decode(raw)
    sig, seq, kv = items[0], items[1], items[2:]
    keys = [k.decode() for k in kv[0::2]]
    assert keys == sorted(keys) and len(set(keys)) == len(keys), "keys must be sorted and unique"
    pairs = dict(zip(keys, kv[1::2]))
    rec = {"raw": raw, "size": len(raw), "signature": sig, "seq": int.from_bytes(seq, "big"), "pairs": pairs}
    if pairs.get("id") == b"v4" and "secp256k1" in pairs:
        x, y = decompress(pairs["secp256k1"])
        rec["node_id"] = keccak256(x.to_bytes(32, "big") + y.to_bytes(32, "big"))
        content = rlp.encode([seq] + kv)  # the signed content: the record without its signature
        rec["sig_ok"] = ecdsa_verify(keccak256(content), sig, (x, y))
    return rec


def show_field(key: str, v: bytes) -> str:
    """Human-readable value of a known ENR key."""
    if key in ("ip",):
        return str(ipaddress.IPv4Address(v))
    if key == "ip6":
        return str(ipaddress.IPv6Address(v))
    if key in ("tcp", "udp", "tcp6", "udp6", "quic", "quic6", "cgc"):
        return str(int.from_bytes(v, "big"))
    if key == "eth2":
        f = ENRForkID.deserialize(v)
        nfe = f["next_fork_epoch"]
        return (f"ENRForkID(fork_digest={f['fork_digest'].hex()}, next_fork_version={f['next_fork_version'].hex()}, "
                f"next_fork_epoch={'FAR_FUTURE' if nfe == 2**64 - 1 else nfe})")
    if key in ("attnets", "syncnets"):
        bits = Bitvector(64 if key == "attnets" else 4).deserialize(v)
        on = [i for i, b in enumerate(bits) if b]
        return f"0x{v.hex()} -> subscribed subnets {on if on else 'none'}"
    if key == "nfd":
        return f"next fork digest {v.hex()}"
    if key == "eth":  # EL: RLP [[fork_hash, fork_next]]
        return f"EIP-2124 forkid {v.hex()}"
    if key == "secp256k1":
        return f"{v.hex()} (compressed, {len(v)} B)"
    try:
        return f'"{v.decode()}"' if v.isascii() and v.decode().isprintable() else v.hex()
    except UnicodeDecodeError:
        return v.hex()


def print_record(text: str, origin: str = "") -> dict:
    rec = decode_record(text)
    print(f"\n{origin}\n  text: {text[:60]}... ({len(text)} chars)")
    print(f"  RLP size {rec['size']} B (limit {MAX_RECORD} B, {MAX_RECORD - rec['size']} B spare)   seq = {rec['seq']}")
    print(f"  signature: {rec['signature'][:8].hex()}... ({len(rec['signature'])} B)   valid: {rec.get('sig_ok')}")
    for k, v in rec["pairs"].items():
        enc_len = len(rlp.encode(k)) + len(rlp.encode(v))
        print(f"  {k:<10} {enc_len:3d} B  {show_field(k, v)}")
    if "node_id" in rec:
        print(f"  node ID = keccak256(uncompressed pubkey) = {rec['node_id'].hex()}")
    return rec


def load_bootnodes() -> list[tuple[str, str]]:
    """(enr text, origin comment) from the saved eth-clients/mainnet bootstrap_nodes.yaml."""
    out, team = [], ""
    for line in (HERE / "vectors" / "mainnet_cl_bootnodes.yaml").read_text().splitlines():
        if m := re.match(r"# (.+?)'s bootnodes", line) or re.match(r"# (EF) bootnodes", line):
            team = m.group(1)
        if m := re.match(r"- (enr:[A-Za-z0-9_\-]+)\s*(?:#\s*(.*))?", line):
            out.append((m.group(1), f"{team}: {m.group(2) or ''}".strip()))
    return out


# ------------------------------------------------------------------ post-quantum size calculation
PQ_SCHEMES = [("secp256k1 (today)", 33, 64), ("Falcon-512", 897, 666), ("ML-DSA-44 (FIPS 204)", 1312, 2420)]


def resized_record(rec: dict, key_len: int, sig_len: int) -> int:
    """Re-encode the record with a key and signature of the given sizes (same keys otherwise)."""
    kv = []
    for k, v in rec["pairs"].items():
        kv += [k, bytes(key_len) if k == "secp256k1" else v]
    return len(rlp.encode([bytes(sig_len), rec["seq"]] + kv))


def synthetic_fulu_record(rec: dict) -> dict:
    """A bootnode record extended with the fields a current Fulu beacon node publishes (values
    illustrative: digest 8c9f62fe = mainnet after BPO2, no next fork, CUSTODY_REQUIREMENT 4 groups).
    Not signed - only its size is used."""
    pairs = dict(rec["pairs"])
    pairs["eth2"] = ENRForkID.serialize({"fork_digest": bytes.fromhex("8c9f62fe"),
                                         "next_fork_version": bytes.fromhex("06000000"), "next_fork_epoch": 2**64 - 1})
    pairs["attnets"], pairs["syncnets"] = bytes.fromhex("0000000000000600"), bytes(1)
    pairs["cgc"], pairs["nfd"], pairs["quic"] = bytes([4]), bytes(4), (9001).to_bytes(2, "big")
    pairs = dict(sorted(pairs.items()))
    kv = [x for k, v in pairs.items() for x in (k, v)]
    raw = rlp.encode([rec["signature"], rec["seq"]] + kv)
    return {**rec, "pairs": pairs, "raw": raw, "size": len(raw)}


def pq_table(records: list[tuple[str, dict]]) -> None:
    print(f"\n== Record size if the identity key and signature were post-quantum (limit {MAX_RECORD} B, "
          f"discv5 packet limit 1280 B)")
    print(f"  {'record':<34}" + "".join(f"{name:>22}" for name, _, _ in PQ_SCHEMES))
    print(f"  {'(key B / signature B)':<34}" + "".join(f"{f'{k} / {s}':>22}" for _, k, s in PQ_SCHEMES))
    for label, rec in records:
        sizes = [resized_record(rec, k, s) for _, k, s in PQ_SCHEMES]
        print(f"  {label:<34}" + "".join(f"{f'{x} B ({x / MAX_RECORD:.1f}x)':>22}" for x in sizes))


# ------------------------------------------------------------------ main
def run_examples() -> None:
    eip = (HERE / "vectors" / "enr_eip778.txt").read_text().split()[-1]
    examples = [("EIP-778 test vector", decode_record(eip))]
    print_record(eip, "== EIP-778 example record (sources/_clones/EIPs/EIPS/eip-778.md)")
    boot = load_bootnodes()
    print(f"\n== {len(boot)} mainnet consensus-layer bootnode records (eth-clients/mainnet bootstrap_nodes.yaml)")
    print(f"  {'origin':<52} {'size':>5} {'seq':>12}  sig  keys")
    sizes = []
    for text, origin in boot:
        rec = decode_record(text)
        sizes.append(rec["size"])
        print(f"  {origin[:52]:<52} {rec['size']:>5} {rec['seq']:>12}  {'ok ' if rec['sig_ok'] else 'BAD'}  "
              f"{','.join(rec['pairs'])}")
    print(f"  sizes: min {min(sizes)} B, max {max(sizes)} B, mean {sum(sizes) / len(sizes):.0f} B; "
          f"all signatures valid: {all(decode_record(t)['sig_ok'] for t, _ in boot)}")
    picks = {"Lighthouse": None, "Nimbus": None, "EF": None}
    for text, origin in boot:
        for team in picks:
            if origin.startswith(team) and picks[team] is None:
                picks[team] = (text, origin)
    for team, (text, origin) in picks.items():
        rec = print_record(text, f"== Detail: {origin}")
        examples.append((f"{team} bootnode", rec))
    biggest = max(boot, key=lambda t: decode_record(t[0])["size"])
    fulu = synthetic_fulu_record(examples[1][1])
    print("\n== Synthetic record: Lighthouse bootnode + eth2/attnets/syncnets/cgc/nfd/quic of a Fulu node: "
          f"{fulu['size']} B")
    for k, v in fulu["pairs"].items():
        print(f"  {k:<10} {len(rlp.encode(k)) + len(rlp.encode(v)):3d} B  {show_field(k, v)}")
    examples.append(("synthetic full Fulu node record", fulu))
    examples.append((f"largest bootnode ({decode_record(biggest[0])['size']} B)", decode_record(biggest[0])))
    pq_table(examples)


def selftest() -> None:
    eip = (HERE / "vectors" / "enr_eip778.txt").read_text().split()[-1]
    rec = decode_record(eip)
    assert rec["node_id"].hex() == "a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7"
    assert rec["seq"] == 1 and rec["sig_ok"] is True
    assert show_field("ip", rec["pairs"]["ip"]) == "127.0.0.1" and show_field("udp", rec["pairs"]["udp"]) == "30303"
    # The private key published in EIP-778 must give the record's public key (checks point_mul/compression)
    priv = int("b71c71a67e1177ad4e901695e1b4b9ee17ae16c6668d313eac2f96dbcda3f291", 16)
    x, y = point_mul(priv, G)
    assert bytes([2 + y % 2]) + x.to_bytes(32, "big") == rec["pairs"]["secp256k1"]
    # A flipped bit in the content must break the signature
    tampered = rlp.decode(rec["raw"])
    tampered[1] = b"\x02"  # seq 1 -> 2 without re-signing
    t_text = "enr:" + base64.urlsafe_b64encode(rlp.encode(tampered)).decode().rstrip("=")
    assert decode_record(t_text)["sig_ok"] is False
    boot = load_bootnodes()
    assert len(boot) == 18 and all(decode_record(t)["sig_ok"] for t, _ in boot)
    assert all(decode_record(t)["size"] <= MAX_RECORD for t, _ in boot)
    # Resizing with today's sizes must reproduce the real record size
    assert resized_record(rec, 33, 64) == rec["size"]
    print(f"enr selftest OK: EIP-778 node ID, seq, ip/udp, key from published private key, signature valid, "
          f"tampered record rejected, {len(boot)} mainnet bootnode signatures valid and <= 300 B")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("record", nargs="?", help="an enr:... text to decode")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.record:
        print_record(a.record, "== record")
    else:
        run_examples()

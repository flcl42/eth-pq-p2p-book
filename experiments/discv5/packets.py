"""discv5 v5.1 packets, byte by byte: decode and verify the specification's wire test vectors.

Source of the vectors: discovery/discv5/discv5-wire-test-vectors.md in ethereum/network-specs
(formerly ethereum/devp2p), commit 9a2eb4d of 11 December 2026. The hex strings below are copied
from that file; nothing is fetched at run time.

The packet (discv5-wire.md):

    packet        = masking-iv || masked-header || message
    masked-header = aesctr_encrypt(masking-key, masking-iv, header),  masking-key = dest-id[:16]
    header        = static-header || authdata
    static-header = "discv5" || version (2) || flag (1) || nonce (12) || authdata-size (2)  = 23 bytes
    message       = aesgcm_encrypt(key, nonce, message-type || rlp(message-data), masking-iv || header)

    flag 0 (ordinary)  authdata = src-id                                           32 bytes
    flag 1 (WHOAREYOU) authdata = id-nonce (16) || enr-seq (8)                      24 bytes, no message
    flag 2 (handshake) authdata = src-id || sig-size || eph-key-size || id-signature || eph-pubkey
                                  || record                       34 + 64 + 33 + len(record) bytes

The handshake (discv5-theory.md):

    challenge-data = masking-iv || static-header || authdata        of the WHOAREYOU packet
    secret         = ecdh(dest-pubkey, ephemeral-key)                33 bytes, compressed point
    prk            = HKDF-Extract(salt = challenge-data, IKM = secret)
    key-data       = HKDF-Expand(prk, "discovery v5 key agreement" || node-id-A || node-id-B, 32)
    initiator-key  = key-data[:16]          recipient-key = key-data[16:]
    id-signature   = sign(sha256("discovery v5 identity proof" || challenge-data
                                 || ephemeral-pubkey || node-id-B))

Run:  python packets.py     prints every breakdown and writes results/packet_*.txt, crypto.txt,
                            sizes.txt
      python packets.py --selftest
"""
from __future__ import annotations

import argparse

import aes
import ec
from util import (Report, h, hexlines, hkdf_expand, hkdf_extract, int_from_rlp, keccak256, rlp,
                  sha256, short, utf8_stdout)

# ------------------------------------------------------------------ the test vectors (copied)

NODE_A_KEY = 0xEEF77ACB6C6A6EEBC5B363A475AC583EC7ECCDB42B6481424C60F59AA326547F
NODE_B_KEY = 0x66FB62BFBD66B9177A138C1E5CDDBE4F7C30C343E94E68DF8769459CB1CDE628
SRC_ID = bytes.fromhex("aaaa8419e9f49d0083561b48287df592939a8d19947d8c0ef88f2a4856a69fbb")
DEST_ID = bytes.fromhex("bbbb9d047f0488c0b5a93c1c3f2d8bafc7c8ff337024a55434a0d0555de64db9")

PING_PACKET = bytes.fromhex(
    "00000000000000000000000000000000088b3d4342774649325f313964a39e55"
    "ea96c005ad52be8c7560413a7008f16c9e6d2f43bbea8814a546b7409ce783d3"
    "4c4f53245d08dab84102ed931f66d1492acb308fa1c6715b9d139b81acbdcc")
PING_READ_KEY = bytes(16)

WHOAREYOU_PACKET = bytes.fromhex(
    "00000000000000000000000000000000088b3d434277464933a1ccc59f5967ad"
    "1d6035f15e528627dde75cd68292f9e6c27d6b66c8100a873fcbaed4e16b8d")
WHOAREYOU_CHALLENGE = bytes.fromhex(
    "000000000000000000000000000000006469736376350001010102030405060708090a0b0c00180102030405060708"
    "090a0b0c0d0e0f100000000000000000")

EPH_KEY = 0x0288EF00023598499CB6C940146D050D2B1FB914198C327F76AAD590BEAD68B6
EPH_PUB = bytes.fromhex("039a003ba6517b473fa0cd74aefe99dadfdb34627f90fec6362df85803908f53a5")

HANDSHAKE_PACKET = bytes.fromhex(
    "00000000000000000000000000000000088b3d4342774649305f313964a39e55"
    "ea96c005ad521d8c7560413a7008f16c9e6d2f43bbea8814a546b7409ce783d3"
    "4c4f53245d08da4bb252012b2cba3f4f374a90a75cff91f142fa9be3e0a5f3ef"
    "268ccb9065aeecfd67a999e7fdc137e062b2ec4a0eb92947f0d9a74bfbf44dfb"
    "a776b21301f8b65efd5796706adff216ab862a9186875f9494150c4ae06fa4d1"
    "f0396c93f215fa4ef524f1eadf5f0f4126b79336671cbcf7a885b1f8bd2a5d83"
    "9cf8")
HANDSHAKE_CHALLENGE = bytes.fromhex(
    "000000000000000000000000000000006469736376350001010102030405060708090a0b0c00180102030405060708"
    "090a0b0c0d0e0f100000000000000001")
HANDSHAKE_READ_KEY = bytes.fromhex("4f9fac6de7567d1e3b1241dffe90f662")

HANDSHAKE_ENR_PACKET = bytes.fromhex(
    "00000000000000000000000000000000088b3d4342774649305f313964a39e55"
    "ea96c005ad539c8c7560413a7008f16c9e6d2f43bbea8814a546b7409ce783d3"
    "4c4f53245d08da4bb23698868350aaad22e3ab8dd034f548a1c43cd246be9856"
    "2fafa0a1fa86d8e7a3b95ae78cc2b988ded6a5b59eb83ad58097252188b902b2"
    "1481e30e5e285f19735796706adff216ab862a9186875f9494150c4ae06fa4d1"
    "f0396c93f215fa4ef524e0ed04c3c21e39b1868e1ca8105e585ec17315e755e6"
    "cfc4dd6cb7fd8e1a1f55e49b4b5eb024221482105346f3c82b15fdaae36a3bb1"
    "2a494683b4a3c7f2ae41306252fed84785e2bbff3b022812d0882f06978df84a"
    "80d443972213342d04b9048fc3b1d5fcb1df0f822152eced6da4d3f6df27e70e"
    "4539717307a0208cd208d65093ccab5aa596a34d7511401987662d8cf62b1394"
    "71")
HANDSHAKE_ENR_CHALLENGE = WHOAREYOU_CHALLENGE
HANDSHAKE_ENR_READ_KEY = bytes.fromhex("53b1c075f41876423154e157470c2f48")

# Cryptographic primitive vectors.
ECDH_PUB = bytes.fromhex("039961e4c2356d61bedb83052c115d311acb3a96f5777296dcf297351130266231")
ECDH_PRIV = 0xFB757DC581730490A1D7A00DEEA65E9B1936924CAAEA8F44D476014856B68736
ECDH_SHARED = bytes.fromhex("033b11a2a1f214567e1537ce5e509ffd9b21373247f2a3ff6841f4976f53165e7e")
KDF_DEST_PUB = bytes.fromhex("0317931e6e0840220642f230037d285d122bc59063221ef3226b1f403ddc69ca91")
KDF_INITIATOR = bytes.fromhex("dccc82d81bd610f4f76d3ebe97a40571")
KDF_RECIPIENT = bytes.fromhex("ac74bb8773749920b0d3a8881c173ec5")
IDSIG = bytes.fromhex(
    "94852a1e2318c4e5e9d422c98eaf19d1d90d876b29cd06ca7cb7546d0fff7b48"
    "4fe86c09a064fe72bdbef73ba8e9c34df0cd2b53e9d65528c2c7f336d5dfc6e6")
GCM_KEY = bytes.fromhex("9f2d77db7004bf8a1a85107ac686990b")
GCM_NONCE = bytes.fromhex("27b5af763c446acd2749fe8e")
GCM_PT = bytes.fromhex("01c20101")
GCM_AD = bytes.fromhex("93a7400fa0d6a694ebc24d5cf570f65d04215b6ac00757875e3f3a5f42107903")
GCM_CT = bytes.fromhex("a5d12a2d94b8ccb3ba55558229867dc13bfa3648")

# ------------------------------------------------------------------ constants of the format

PROTOCOL_ID = b"discv5"
VERSION = 1
STATIC_HEADER_SIZE = 23
MIN_PACKET = 63
MAX_PACKET = 1280
TAG_SIZE = 16
KDF_INFO = b"discovery v5 key agreement"
IDSIG_PREFIX = b"discovery v5 identity proof"
FLAG_NAMES = {0: "ordinary message", 1: "WHOAREYOU", 2: "handshake message"}
MESSAGE_NAMES = {1: "PING", 2: "PONG", 3: "FINDNODE", 4: "NODES", 5: "TALKREQ", 6: "TALKRESP",
                 7: "REGTOPIC", 8: "REGCONFIRMATION", 9: "TOPICQUERY", 10: "TOPICNODES"}

# ------------------------------------------------------------------ primitives of the protocol


def node_id(priv: int) -> bytes:
    """ENR "v4" node ID: keccak256 of the 64-byte uncompressed public key."""
    return keccak256(ec.uncompressed64(ec.pubkey(priv)))


def node_id_from_pub33(pub33: bytes) -> bytes:
    return keccak256(ec.uncompressed64(ec.decompress(pub33)))


def derive_keys(secret: bytes, challenge: bytes, id_a: bytes, id_b: bytes) -> dict:
    prk = hkdf_extract(challenge, secret)
    key_data = hkdf_expand(prk, KDF_INFO + id_a + id_b, 32)
    return {"prk": prk, "key_data": key_data, "initiator": key_data[:16], "recipient": key_data[16:]}


def id_signature_input(challenge: bytes, eph_pub: bytes, id_b: bytes) -> bytes:
    return IDSIG_PREFIX + challenge + eph_pub + id_b


def id_sign(priv: int, challenge: bytes, eph_pub: bytes, id_b: bytes) -> bytes:
    return ec.sign(priv, sha256(id_signature_input(challenge, eph_pub, id_b)))


def id_verify(pub: tuple[int, int], sig: bytes, challenge: bytes, eph_pub: bytes, id_b: bytes) -> bool:
    return ec.verify(sha256(id_signature_input(challenge, eph_pub, id_b)), sig, pub)

# ------------------------------------------------------------------ decoding


class PacketError(Exception):
    pass


def unmask(packet: bytes, dest_id: bytes) -> dict:
    """Undo the header masking. Needs only the destination node ID, which is public."""
    if len(packet) < MIN_PACKET:
        raise PacketError(f"packet of {len(packet)} bytes is below the minimum {MIN_PACKET}")
    if len(packet) > MAX_PACKET:
        raise PacketError(f"packet of {len(packet)} bytes is above the maximum {MAX_PACKET}")
    iv = packet[:16]
    key = dest_id[:16]
    static = aes.ctr(key, iv, packet[16:16 + STATIC_HEADER_SIZE])
    if static[:6] != PROTOCOL_ID:
        raise PacketError("protocol-id mismatch: not a discv5 packet for this node")
    version = int.from_bytes(static[6:8], "big")
    flag = static[8]
    nonce = static[9:21]
    authdata_size = int.from_bytes(static[21:23], "big")
    end = 16 + STATIC_HEADER_SIZE + authdata_size
    if end > len(packet):
        raise PacketError("authdata-size runs past the end of the packet")
    # CTR is a stream: unmask header || authdata in one call from the same IV.
    header = aes.ctr(key, iv, packet[16:end])
    return {"iv": iv, "masking_key": key, "static": header[:STATIC_HEADER_SIZE], "version": version,
            "flag": flag, "nonce": nonce, "authdata_size": authdata_size,
            "authdata": header[STATIC_HEADER_SIZE:], "header": header, "masked": packet[16:end],
            "message": packet[end:], "message_offset": end}


def parse_authdata(flag: int, authdata: bytes) -> dict:
    if flag == 0:
        if len(authdata) != 32:
            raise PacketError("ordinary packet authdata must be 32 bytes")
        return {"src_id": authdata}
    if flag == 1:
        if len(authdata) != 24:
            raise PacketError("WHOAREYOU authdata must be 24 bytes")
        return {"id_nonce": authdata[:16], "enr_seq": int.from_bytes(authdata[16:], "big")}
    if flag == 2:
        src_id, sig_size, key_size = authdata[:32], authdata[32], authdata[33]
        pos = 34
        sig = authdata[pos:pos + sig_size]
        pos += sig_size
        eph = authdata[pos:pos + key_size]
        pos += key_size
        return {"src_id": src_id, "sig_size": sig_size, "eph_key_size": key_size, "id_signature": sig,
                "eph_pubkey": eph, "record": authdata[pos:], "record_offset": pos}
    raise PacketError(f"unknown flag {flag}")


def decrypt_message(p: dict, key: bytes) -> tuple[int, list]:
    ad = p["iv"] + p["header"]
    pt = aes.gcm_decrypt(key, p["nonce"], p["message"], ad)
    return pt[0], rlp.decode(pt[1:])

# ------------------------------------------------------------------ encoding


def encode_packet(dest_id: bytes, iv: bytes, flag: int, nonce: bytes, authdata: bytes,
                  key: bytes | None = None, message_pt: bytes | None = None) -> bytes:
    static = PROTOCOL_ID + VERSION.to_bytes(2, "big") + bytes([flag]) + nonce + \
        len(authdata).to_bytes(2, "big")
    header = static + authdata
    masked = aes.ctr(dest_id[:16], iv, header)
    message = b""
    if key is not None and message_pt is not None:
        message = aes.gcm_encrypt(key, nonce, message_pt, iv + header)
    return iv + masked + message


def handshake_authdata(src_id: bytes, sig: bytes, eph_pub: bytes, record: bytes) -> bytes:
    return src_id + bytes([len(sig), len(eph_pub)]) + sig + eph_pub + record

# ------------------------------------------------------------------ ENR (EIP-778) for the handshake


def decode_enr(raw: bytes) -> dict:
    items = rlp.decode(raw)
    assert isinstance(items, list) and len(items) >= 2 and len(items) % 2 == 0
    sig, seq = items[0], int_from_rlp(items[1])
    pairs = {items[i].decode(): items[i + 1] for i in range(2, len(items), 2)}
    content = rlp.encode(items[1:])
    pub = ec.decompress(pairs["secp256k1"])
    ok = ec.verify(keccak256(content), sig, pub)
    return {"raw": raw, "signature": sig, "seq": seq, "pairs": pairs, "valid": ok,
            "node_id": keccak256(ec.uncompressed64(pub)), "content_hash": keccak256(content)}


def enr_field_text(key: str, v: bytes) -> str:
    if key == "ip" and len(v) == 4:
        return ".".join(str(b) for b in v)
    if key in ("udp", "tcp", "udp6", "tcp6", "quic", "td", "ng"):
        return str(int_from_rlp(v))
    if key == "id":
        return v.decode()
    return v.hex()


def build_enr(priv: int, seq: int, pairs: dict[str, bytes]) -> bytes:
    """Sign an ENR with deterministic ECDSA; keys sorted, as EIP-778 requires."""
    keys = sorted(pairs)
    content: list = [seq]
    for k in keys:
        content += [k.encode(), pairs[k]]
    sig = ec.sign(priv, keccak256(rlp.encode(content)))
    return rlp.encode([sig] + content)

# ------------------------------------------------------------------ reports

def val(out: Report, label: str, b: bytes, indent: int = 8) -> None:
    """label and hex on one line if it fits in 78 columns, else the hex below, 32 bytes a line."""
    line = f"{label} {b.hex()}"
    if len(line) <= 78:
        out(line)
        return
    out(label)
    for off in range(0, len(b), 32):
        out(" " * indent + b[off:off + 32].hex())


def header_rows(out: Report, p: dict) -> None:
    s = p["static"]
    out("  unmasked static header (23 bytes):")
    out("   off len field")
    out(f"    16   6 protocol-id    {s[:6].hex()} = \"{s[:6].decode()}\"")
    out(f"    22   2 version        {s[6:8].hex()} = {p['version']}")
    out(f"    24   1 flag           {s[8:9].hex()} = {p['flag']} ({FLAG_NAMES.get(p['flag'], '?')})")
    out(f"    25  12 nonce          {p['nonce'].hex()}")
    out(f"    37   2 authdata-size  {s[21:23].hex()} = {p['authdata_size']}")


def report_ping() -> dict:
    out = Report("packet_ping")
    out("Ordinary message packet (flag 0): PING from A to B")
    out(f"(test vector of discv5-wire-test-vectors.md), {len(PING_PACKET)} bytes:")
    for line in hexlines(PING_PACKET):
        out(line)
    p = unmask(PING_PACKET, DEST_ID)
    out("")
    out(f"  masking-iv   bytes 0-15    {p['iv'].hex()}")
    out(f"  masking-key  dest-id[:16]  {p['masking_key'].hex()}")
    out(f"  masked header, bytes 16-{p['message_offset'] - 1} ({len(p['masked'])} bytes), unmasked "
        "with AES-CTR:")
    header_rows(out, p)
    a = parse_authdata(p["flag"], p["authdata"])
    out("    39  32 authdata = src-id")
    out(f"            {a['src_id'].hex()}")
    out(f"  message, bytes {p['message_offset']}-{len(PING_PACKET) - 1} ({len(p['message'])} bytes = "
        f"{len(p['message']) - TAG_SIZE} ciphertext + {TAG_SIZE} tag):")
    out(f"            {p['message'].hex()}")
    out("")
    out(f"  GCM key = read-key {PING_READ_KEY.hex()} (the vector's stand-in")
    out("  for a session key); nonce = the header nonce; associated data =")
    out(f"  masking-iv || header ({len(p['iv'] + p['header'])} bytes)")
    mtype, data = decrypt_message(p, PING_READ_KEY)
    body = rlp.encode(data)
    out(f"  plaintext {bytes([mtype]).hex()} {body.hex()}")
    out(f"    message-type {mtype:#04x} = {MESSAGE_NAMES[mtype]}; rlp list {body[:1].hex()} of "
        f"{len(body) - 1} bytes:")
    out(f"    req-id {rlp.encode(data[0]).hex()} = {data[0].hex()}, enr-seq "
        f"{rlp.encode(data[1]).hex()} = {int_from_rlp(data[1])}")
    out("")
    out("  size: 16 (iv) + 23 (static header) + 32 (authdata) + 8 (plaintext)")
    out(f"        + 16 (tag) = {16 + 23 + 32 + 8 + 16}")
    assert data[0] == bytes.fromhex("00000001") and int_from_rlp(data[1]) == 2
    re = encode_packet(DEST_ID, p["iv"], 0, p["nonce"], a["src_id"], PING_READ_KEY, bytes([mtype]) + body)
    assert re == PING_PACKET
    out("  re-encoding the decoded fields gives the vector byte for byte")
    out.save()
    return p


def report_whoareyou() -> dict:
    out = Report("packet_whoareyou")
    out("WHOAREYOU packet (flag 1): B challenges A")
    out(f"(test vector), {len(WHOAREYOU_PACKET)} bytes, which is also the minimum packet size:")
    for line in hexlines(WHOAREYOU_PACKET):
        out(line)
    p = unmask(WHOAREYOU_PACKET, DEST_ID)
    out("")
    out(f"  masking-iv   {p['iv'].hex()}")
    header_rows(out, p)
    a = parse_authdata(1, p["authdata"])
    out(f"    39  16 id-nonce       {a['id_nonce'].hex()}")
    out(f"    55   8 enr-seq        {p['authdata'][16:].hex()} = {a['enr_seq']}")
    out(f"  message: {len(p['message'])} bytes (WHOAREYOU carries none)")
    out("")
    challenge = p["iv"] + p["header"]
    out("  challenge-data = masking-iv || static-header || authdata, unmasked:")
    for line in hexlines(challenge, indent="    "):
        out(line)
    assert challenge == WHOAREYOU_CHALLENGE
    out("  = whoareyou.challenge-data of the vector")
    out("  In a live exchange the nonce repeats the nonce of the packet that B could")
    out("  not decrypt. The vectors are independent of each other, so this nonce")
    out("  differs from the PING vector's. enr-seq 0 says that B holds no record of A,")
    out("  so A must send its record.")
    re = encode_packet(DEST_ID, p["iv"], 1, p["nonce"], p["authdata"])
    assert re == WHOAREYOU_PACKET
    out("  re-encoding gives the vector byte for byte")
    out.save()
    return p


def report_handshake(name: str, packet: bytes, challenge: bytes, read_key: bytes, title: str) -> dict:
    out = Report(name)
    out(title)
    out(f"(test vector), {len(packet)} bytes:")
    for line in hexlines(packet):
        out(line)
    p = unmask(packet, DEST_ID)
    a = parse_authdata(2, p["authdata"])
    out("")
    out(f"  masking-iv   {p['iv'].hex()}")
    header_rows(out, p)
    out(f"  authdata, {p['authdata_size']} bytes = 34 + {a['sig_size']} + {a['eph_key_size']} + "
        f"{len(a['record'])} (record):")
    out("    39  32 src-id")
    out(f"            {a['src_id'].hex()}")
    out(f"    71   1 sig-size       {a['sig_size']}")
    out(f"    72   1 eph-key-size   {a['eph_key_size']}")
    out("    73  64 id-signature (r || s)")
    out(f"            {a['id_signature'][:32].hex()}")
    out(f"            {a['id_signature'][32:].hex()}")
    out("   137  33 eph-pubkey")
    out(f"            {a['eph_pubkey'][:32].hex()}")
    out(f"            {a['eph_pubkey'][32:].hex()}")
    rec_off = 39 + a["record_offset"]
    if a["record"]:
        out(f"   {rec_off:3d} {len(a['record']):3d} record (ENR, RLP):")
        for line in hexlines(a["record"], rec_off, indent="        "):
            out(line)
    else:
        out(f"   {rec_off:3d}   0 record: omitted, B's enr-seq was current")
    out(f"  message, bytes {p['message_offset']}-{len(packet) - 1} ({len(p['message'])} bytes)")
    out("")
    out("Node B (recipient) processes the packet:")
    out(f"  1. unmask with dest-id[:16] = {DEST_ID[:16].hex()}; flag 2")
    out("  2. take challenge-data from the WHOAREYOU that B sent (63 bytes),")
    out(f"     ending in enr-seq {challenge[-8:].hex()}")
    secret_b = ec.ecdh(a["eph_pubkey"], NODE_B_KEY)
    val(out, "  3. secret = ecdh(eph-pubkey, node-b-key) =", secret_b)
    keys = derive_keys(secret_b, challenge, a["src_id"], DEST_ID)
    val(out, "  4. prk = HKDF-Extract(salt = challenge-data, IKM = secret) =", keys["prk"])
    out("     key-data = HKDF-Expand(prk, \"discovery v5 key agreement\"")
    out("                || src-id || dest-id, 32) =")
    out(f"        {keys['key_data'].hex()}")
    out(f"     initiator-key = {keys['initiator'].hex()}  A writes, B reads")
    out(f"     recipient-key = {keys['recipient'].hex()}  B writes, A reads")
    assert keys["initiator"] == read_key
    out(f"     initiator-key = the vector's read-key {read_key.hex()}")
    a_pub = ec.pubkey(NODE_A_KEY)
    if a["record"]:
        enr = decode_enr(a["record"])
        out(f"  5. the record: seq {enr['seq']}, " +
            ", ".join(f"{k}={enr_field_text(k, v)}" for k, v in enr["pairs"].items() if k != "secp256k1"))
        val(out, "     secp256k1 =", enr["pairs"]["secp256k1"])
        out(f"     record signature valid: {enr['valid']}; keccak256(key) = "
            f"{short(enr['node_id'])} = src-id")
        assert enr["valid"] and enr["node_id"] == a["src_id"]
        a_pub = ec.decompress(enr["pairs"]["secp256k1"])
    else:
        out("  5. no record in the packet: B uses the record of A it already holds")
        out("     (seq 1, which is why its WHOAREYOU carried enr-seq 1)")
    sig_input = id_signature_input(challenge, a["eph_pubkey"], DEST_ID)
    ok = id_verify(a_pub, a["id_signature"], challenge, a["eph_pubkey"], DEST_ID)
    out("  6. id-signature-input = \"discovery v5 identity proof\" || challenge-data")
    out(f"     || eph-pubkey || node-id-B = 27 + 63 + 33 + 32 = {len(sig_input)} bytes")
    val(out, "     sha256 =", sha256(sig_input))
    out(f"     the id-signature verifies with A's public key: {ok}")
    assert ok
    mtype, data = decrypt_message(p, keys["initiator"])
    out(f"  7. AES-GCM with initiator-key opens the message: {MESSAGE_NAMES[mtype]}, "
        f"req-id {data[0].hex()},")
    out(f"     enr-seq {int_from_rlp(data[1])}")
    out("")
    secret_a = ec.ecdh(ec.compress(ec.pubkey(NODE_B_KEY)), EPH_KEY)
    assert secret_a == secret_b and ec.compress(ec.pubkey(EPH_KEY)) == EPH_PUB == a["eph_pubkey"]
    out("Node A (initiator) computed the same values from its side:")
    out("  eph-pubkey = ephemeral-key * G (matches the packet)")
    out("  secret = ecdh(B's public key, ephemeral-key) = the same 33 bytes")
    sig_a = id_sign(NODE_A_KEY, challenge, EPH_PUB, DEST_ID)
    same = sig_a == a["id_signature"]
    out(f"  id-signature with node-a-key (RFC 6979, low s) = the packet's: {same}")
    pt = bytes([mtype]) + rlp.encode(data)
    re = encode_packet(DEST_ID, p["iv"], 2, p["nonce"],
                       handshake_authdata(SRC_ID, sig_a, EPH_PUB, a["record"]), keys["initiator"], pt)
    out(f"  re-encoding from A's inputs gives the vector byte for byte: {re == packet}")
    assert same and re == packet
    out.save()
    return {"p": p, "a": a, "keys": keys}


def report_crypto() -> None:
    out = Report("crypto")
    out("Cryptographic primitive vectors of discv5-wire-test-vectors.md")
    out("")
    shared = ec.ecdh(ECDH_PUB, ECDH_PRIV)
    out("ECDH")
    val(out, "  public-key   ", ECDH_PUB)
    val(out, "  secret-key   ", ECDH_PRIV.to_bytes(32, "big"))
    val(out, "  shared-secret", shared)
    out(f"  matches the vector: {shared == ECDH_SHARED} (compressed point: 03 = odd y, then x)")
    assert shared == ECDH_SHARED
    out("")
    out("Key derivation")
    secret = ec.ecdh(KDF_DEST_PUB, ECDH_PRIV)
    keys = derive_keys(secret, WHOAREYOU_CHALLENGE, SRC_ID, DEST_ID)
    val(out, "  secret = ecdh(dest-pubkey, ephemeral-key) =", secret)
    val(out, "  prk          ", keys["prk"])
    out(f"  info         \"discovery v5 key agreement\" || node-id-a || node-id-b, "
        f"{len(KDF_INFO) + 64} bytes")
    out(f"  initiator-key {keys['initiator'].hex()} matches: {keys['initiator'] == KDF_INITIATOR}")
    out(f"  recipient-key {keys['recipient'].hex()} matches: {keys['recipient'] == KDF_RECIPIENT}")
    assert keys["initiator"] == KDF_INITIATOR and keys["recipient"] == KDF_RECIPIENT
    out("")
    out("ID nonce signing")
    sig = id_sign(ECDH_PRIV, WHOAREYOU_CHALLENGE, ECDH_PUB, DEST_ID)
    val(out, "  computed", sig)
    out(f"  equal to the vector: {sig == IDSIG}; the vector verifies: "
        f"{id_verify(ec.pubkey(ECDH_PRIV), IDSIG, WHOAREYOU_CHALLENGE, ECDH_PUB, DEST_ID)}")
    assert sig == IDSIG
    out("")
    out("AES-GCM")
    parts = aes.gcm_parts(GCM_KEY, GCM_NONCE, GCM_PT, GCM_AD)
    out(f"  key {GCM_KEY.hex()}  nonce {GCM_NONCE.hex()}")
    out(f"  pt  {GCM_PT.hex()} = PING: type 01, rlp list [req-id 01, enr-seq 01]")
    out(f"  H   = AES(key, 0^128)          {parts['H'].hex()}")
    out(f"  J0  = nonce || 00000001        {parts['J0'].hex()}")
    out(f"  ciphertext (4 bytes)           {parts['ct'].hex()}")
    out(f"  S   = GHASH_H(ad, ct, lengths) {parts['S'].hex()}")
    out(f"  tag = AES(key, J0) xor S       {parts['tag'].hex()}")
    ct = parts["ct"] + parts["tag"]
    out(f"  ct || tag = {ct.hex()}")
    out(f"  matches the vector: {ct == GCM_CT}")
    assert ct == GCM_CT
    out.save()


def report_sizes(hs: dict, hs_enr: dict) -> None:
    out = Report("sizes")
    out("Packet sizes of one handshake (test vectors) and the 1280-byte limit")
    out("")
    rows = [("PING, ordinary (flag 0)", len(PING_PACKET)),
            ("WHOAREYOU (flag 1)", len(WHOAREYOU_PACKET)),
            ("PING in handshake, no record", len(HANDSHAKE_PACKET)),
            ("PING in handshake, with record", len(HANDSHAKE_ENR_PACKET))]
    for name, n in rows:
        out(f"  {name:34s} {n:5d} bytes")
    rec = len(hs_enr["a"]["record"])
    out(f"  record inside the last packet      {rec:5d} bytes")
    out("")
    out("Fixed overhead of an ordinary packet: 16 (iv) + 23 (static) + 32 (src-id)")
    out("  + 16 (tag) = 87 bytes")
    out("Handshake authdata with v4 keys: 34 + 64 + 33 = 131 bytes, plus the record")
    out("")
    budget = MAX_PACKET - 87 - 1  # minus the message-type byte
    out(f"Room for NODES message-data: 1280 - 87 - 1 (message-type) = {budget} bytes")
    for n_records in range(1, 6):
        # A maximal record is an RLP list of 300 bytes in all: header f9 01 29 + 297 bytes.
        inner = (b"\xf9\x01\x29" + bytes(297)) * n_records
        # message-data = [req-id (8 bytes), total, [ENR, ...]]
        body = rlp.encode(bytes(8)) + rlp.encode(n_records) + _list_header(len(inner)) + inner
        total = len(_list_header(len(body)) + body)
        fits = "fits" if total <= budget else "too big"
        out(f"  {n_records} records of 300 bytes: message-data {total:5d} bytes -> {fits}")
    out("At most 3 maximal records fit in one NODES packet, so 16 maximal records")
    out("take 6 packets (16 / 3, rounded up).")
    out.save()


def _list_header(length: int) -> bytes:
    if length <= 55:
        return bytes([0xC0 + length])
    n = (length.bit_length() + 7) // 8
    return bytes([0xF7 + n]) + length.to_bytes(n, "big")


def eavesdropper_view() -> None:
    out = Report("eavesdropper")
    out("What an on-path observer who knows B's node ID (from B's public ENR) reads")
    out("")
    for name, packet in (("PING", PING_PACKET), ("WHOAREYOU", WHOAREYOU_PACKET),
                         ("handshake+ENR", HANDSHAKE_ENR_PACKET)):
        p = unmask(packet, DEST_ID)
        fields = parse_authdata(p["flag"], p["authdata"])
        visible = [f"flag {p['flag']}"]
        if "src_id" in fields:
            visible.append(f"src-id {short(fields['src_id'])}")
        if "enr_seq" in fields:
            visible.append(f"enr-seq {fields['enr_seq']}")
        if fields.get("record"):
            keys = "/".join(decode_enr(fields["record"])["pairs"])
            visible.append(f"record ({len(fields['record'])} bytes: {keys})")
        out(f"  {name:14s} " + ", ".join(visible))
    out("")
    out("The message stays secret without the session key. An observer who does not")
    out("know B's node ID gets random-looking bytes:")
    try:
        unmask(PING_PACKET, bytes(32))
        out("  ... unexpectedly worked")
    except PacketError as e:
        out(f"  unmasking with a wrong ID fails: {e}")
    out.save()


TITLE_HS = "Handshake message packet (flag 2) without record: PING from A, test vector"
TITLE_HS_ENR = "Handshake message packet (flag 2) with record: PING from A, test vector"


def run() -> None:
    report_ping()
    print()
    report_whoareyou()
    print()
    hs = report_handshake("packet_handshake", HANDSHAKE_PACKET, HANDSHAKE_CHALLENGE, HANDSHAKE_READ_KEY,
                          TITLE_HS)
    print()
    hs_enr = report_handshake("packet_handshake_enr", HANDSHAKE_ENR_PACKET, HANDSHAKE_ENR_CHALLENGE,
                              HANDSHAKE_ENR_READ_KEY, TITLE_HS_ENR)
    print()
    report_crypto()
    print()
    report_sizes(hs, hs_enr)
    print()
    eavesdropper_view()


def selftest() -> list[str]:
    out = []
    assert node_id(NODE_A_KEY) == SRC_ID and node_id(NODE_B_KEY) == DEST_ID
    out.append("node IDs: keccak256(pubkey(node-a-key)) = aaaa8419..., node-b-key -> bbbb9d04...")
    for fn in (report_ping, report_whoareyou):
        _silent(fn)
    _silent(lambda: report_handshake("packet_handshake", HANDSHAKE_PACKET, HANDSHAKE_CHALLENGE,
                                     HANDSHAKE_READ_KEY, TITLE_HS))
    _silent(lambda: report_handshake("packet_handshake_enr", HANDSHAKE_ENR_PACKET, HANDSHAKE_ENR_CHALLENGE,
                                     HANDSHAKE_ENR_READ_KEY, TITLE_HS_ENR))
    out.append("4 packet vectors decoded, decrypted and re-encoded byte for byte (95, 63, 194, 321 bytes)")
    _silent(report_crypto)
    out.append("ECDH, key derivation, ID signature (reproduced exactly) and AES-GCM vectors match")
    # Negative checks: a tampered header byte breaks GCM; a short packet is refused.
    bad = bytearray(PING_PACKET)
    bad[30] ^= 1
    p = unmask(bytes(bad), DEST_ID)
    try:
        decrypt_message(p, PING_READ_KEY)
        raise AssertionError("tampered header accepted")
    except aes.AuthError:
        pass
    try:
        unmask(PING_PACKET[:62], DEST_ID)
        raise AssertionError("62-byte packet accepted")
    except PacketError:
        pass
    sig_bad = bytearray(IDSIG)
    sig_bad[5] ^= 1
    assert not id_verify(ec.pubkey(ECDH_PRIV), bytes(sig_bad), WHOAREYOU_CHALLENGE, ECDH_PUB, DEST_ID)
    out.append("a flipped header bit fails GCM (the header is associated data); 62 bytes refused; "
               "a flipped signature bit fails")
    return out


def _silent(fn) -> None:
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        fn()


def main() -> None:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        for line in selftest():
            print(line)
        print("packets selftest: OK")
    else:
        run()


if __name__ == "__main__":
    main()

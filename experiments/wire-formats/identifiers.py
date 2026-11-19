"""Distances and network identifiers: who is "close", and who is on "my" chain.

1. XOR log-distance (discv4/discv5 Kademlia): distance(a, b) = bit length of (a XOR b), 0..256.
   Half of all node IDs are at distance 256 from you, a quarter at 255, and so on.
2. Execution-layer fork identifier (EIP-2124, EIP-6122): FORK_HASH = CRC32(genesis_hash ||
   uint64_be(f1) || uint64_be(f2) ...) over the forks already passed (block numbers first, then
   timestamps), FORK_NEXT = next scheduled fork or 0. Sent as RLP [hash, next] in eth Status and
   as the `eth` ENR entry. Includes the EIP-2124 validation rules.
3. Consensus-layer fork digest: compute_fork_data_root(version, genesis_validators_root)[:4], and
   from Fulu on (EIP-7892) XOR-ed with sha256(uint64_le(epoch) || uint64_le(max_blobs)) of the
   active blob schedule entry, so that blob-parameter-only (BPO) forks get their own digest. The
   digest appears in every gossip topic (/eth2/<digest>/<name>/ssz_snappy), in Status and in the ENR.

Run:  python identifiers.py            (tables)
      python identifiers.py --selftest (EIP-2124/6122/7607 and consensus-specs Fulu vectors)
"""
from __future__ import annotations

import argparse
import json
import zlib
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from ssz import ForkData

HERE = Path(__file__).resolve().parent
FORKID = json.loads((HERE / "vectors" / "forkid_vectors.json").read_text())
CL = json.loads((HERE / "vectors" / "cl_mainnet_forks.json").read_text())


# ------------------------------------------------------------------ 1. XOR log-distance
def log_distance(a: bytes, b: bytes) -> int:
    return (int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).bit_length()


# ------------------------------------------------------------------ 2. EIP-2124 fork identifier
def fork_points(blocks: list[int], times: list[int]) -> list[int]:
    """Distinct non-zero fork activation points, block numbers first, then timestamps (EIP-6122)."""
    return sorted(set(b for b in blocks if b)) + sorted(set(t for t in times if t))


def fork_id(genesis: bytes, blocks: list[int], times: list[int], head: int, head_time: int) -> tuple[int, int]:
    """Return (FORK_HASH as int, FORK_NEXT) for a node whose head is (head block, head time)."""
    crc = zlib.crc32(genesis)  # IEEE CRC32, as in EIP-2124
    for b in sorted(set(x for x in blocks if x)):
        if head >= b:
            crc = zlib.crc32(b.to_bytes(8, "big"), crc)
        else:
            return crc, b
    for t in sorted(set(x for x in times if x)):
        if head_time >= t:
            crc = zlib.crc32(t.to_bytes(8, "big"), crc)
        else:
            return crc, t
    return crc, 0


def validate_fork_id(genesis: bytes, blocks: list[int], head: int, remote_hash: int, remote_next: int) -> str:
    """EIP-2124 validation rules (block-number forks only, as in the EIP's test suite)."""
    forks = fork_points(blocks, [])
    sums = [zlib.crc32(genesis)]
    for f in forks:
        sums.append(zlib.crc32(f.to_bytes(8, "big"), sums[-1]))
    passed = sum(1 for f in forks if head >= f)  # sums[passed] is our current FORK_HASH
    if remote_hash == sums[passed]:  # rule 1: same fork state
        if remote_next and head >= remote_next:
            return "local incompatible or stale"  # remote expects a fork we passed without it
        return "ok"
    for i in range(passed):  # rule 2: remote is behind us (subset)
        if remote_hash == sums[i]:
            return "ok" if forks[i] == remote_next else "remote stale"
    if remote_hash in sums[passed + 1 :]:  # rule 3: remote is ahead (superset we know of)
        return "ok"
    return "local incompatible or stale"  # rule 4


# ------------------------------------------------------------------ 3. consensus-layer fork digest
def fork_data_root(version: bytes, gvr: bytes) -> bytes:
    return ForkData.root({"current_version": version, "genesis_validators_root": gvr})


def bpo_mask(epoch: int, max_blobs: int) -> bytes:
    return sha256(epoch.to_bytes(8, "little") + max_blobs.to_bytes(8, "little")).digest()


def blob_parameters(epoch: int, schedule: list[tuple[int, int]], electra: tuple[int, int]) -> tuple[int, int]:
    for e, m in sorted(schedule, reverse=True):
        if epoch >= e:
            return e, m
    return electra  # (ELECTRA_FORK_EPOCH, MAX_BLOBS_PER_BLOCK_ELECTRA)


def fork_digest(version: bytes, gvr: bytes, epoch: int, fulu_epoch: int,
                schedule: list[tuple[int, int]], electra: tuple[int, int]) -> bytes:
    base = fork_data_root(version, gvr)
    if epoch < fulu_epoch:
        return base[:4]
    mask = bpo_mask(*blob_parameters(epoch, schedule, electra))
    return bytes(x ^ y for x, y in zip(base, mask))[:4]


def mainnet_schedule():
    forks = CL["forks"]
    electra = next(f["epoch"] for f in forks if f["name"] == "electra"), CL["max_blobs_per_block_electra"]
    fulu = next(f["epoch"] for f in forks if f["name"] == "fulu")
    schedule = [(b["epoch"], b["max_blobs_per_block"]) for b in CL["blob_schedule"]]
    return forks, fulu, schedule, electra


def epoch_time(epoch: int) -> int:
    return CL["genesis_time"] + epoch * CL["slots_per_epoch"] * CL["slot_duration_ms"] // 1000


def parse_utc(text: str) -> int:
    t = text.replace("Sept", "Sep").replace(" UTC", "")
    for fmt in ("%b %d, %Y, %I:%M:%S%p", "%B %d, %Y, %I:%M:%S%p"):
        try:
            return int(datetime.strptime(t, fmt).replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            pass
    raise ValueError(text)


def mainnet_digest_rows() -> list[tuple[str, int, str, str, str]]:
    """(name, epoch, version, digest, observed) for every mainnet CL fork and BPO fork."""
    forks, fulu, schedule, electra = mainnet_schedule()
    gvr = bytes.fromhex(CL["genesis_validators_root"])
    rows, version = [], b""
    events = [(f["epoch"], f["name"], bytes.fromhex(f["version"]), f.get("observed_digest", "")) for f in forks]
    events += [(b["epoch"], f"BPO {i + 1} ({b['max_blobs_per_block']} blobs)", None, b.get("observed_digest", ""))
               for i, b in enumerate(CL["blob_schedule"])]
    for epoch, name, v, observed in sorted(events, key=lambda e: e[0]):
        version = v or version  # a BPO fork keeps the current fork version
        d = fork_digest(version, gvr, epoch, fulu, schedule, electra)
        rows.append((name, epoch, version.hex(), d.hex(), observed))
    return rows


def mainnet_el_times() -> list[tuple[str, int]]:
    """Mainnet EL timestamp forks = CL fork epochs from Capella on (Shanghai, Cancun, Prague, Osaka, BPOs)."""
    names = {"capella": "Shanghai", "deneb": "Cancun", "electra": "Prague", "fulu": "Osaka"}
    out = [(names[f["name"]], epoch_time(f["epoch"])) for f in CL["forks"] if f["name"] in names]
    out += [(f"BPO{i + 1}", epoch_time(b["epoch"])) for i, b in enumerate(CL["blob_schedule"])]
    return out


# ------------------------------------------------------------------ demo
def run_examples() -> None:
    print("== 1. XOR log-distance (discv5) between example node IDs")
    me = bytes.fromhex("a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7")  # EIP-778 example
    for other_hex, note in [
        ("a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f6", "differs only in the last bit"),
        ("a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7", "same ID"),
        ("2448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7", "differs in the first bit"),
        ("a548f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7", "differs in bit 8 from the top"),
    ]:
        print(f"  d = {log_distance(me, bytes.fromhex(other_hex)):3d}   {note}")
    print("  share of a uniformly random ID space at distance d: 1/2 at 256, 1/4 at 255, 1/2^k at 257-k")
    print("  with 10,000 nodes the closest one is expected at about d = 256 - log2(10000) = 242.7")

    print("\n== 2. EIP-2124 fork identifier, mainnet (CRC32 over genesis hash and passed forks)")
    c = FORKID["chains"]["mainnet"]
    genesis = bytes.fromhex(c["genesis"])
    blocks = c["blocks"] + FORKID["mainnet_blocks_after_petersburg"]
    times = [t for _, t in mainnet_el_times()]
    names = ["Homestead", "DAO", "Tangerine", "Spurious", "Byzantium", "Petersburg", "Istanbul", "MuirGlacier",
             "Berlin", "London", "ArrowGlacier", "GrayGlacier"] + [n for n, _ in mainnet_el_times()]
    print(f"  {'fork':<13} {'activation':>12}  {'FORK_HASH':<10} FORK_NEXT   RLP([hash, next])")
    print(f"  {'(genesis)':<13} {0:>12}  {fork_id(genesis, blocks, times, 0, 0)[0]:08x}")
    points = fork_points(blocks, times)
    for name, p in zip(names, points):
        head, ht = (p, 0) if p < 10**9 else (10**9, p)
        hsh, nxt = fork_id(genesis, blocks, times, head, ht)
        from rlp import encode
        print(f"  {name:<13} {p:>12}  {hsh:08x}   {nxt:<11} {encode([hsh.to_bytes(4, 'big'), nxt]).hex()}")
    print("  (Paris/the Merge is not in the list: it was triggered by total difficulty, not by a block number)")

    print("\n== 3. Consensus-layer fork digests, mainnet")
    print(f"  genesis_validators_root = {CL['genesis_validators_root']}")
    print(f"  {'fork':<20} {'epoch':>7} {'version':<9} {'digest':<9} {'observed':<9} gossip topic for blocks")
    for name, epoch, version, digest, observed in mainnet_digest_rows():
        print(f"  {name:<20} {epoch:>7} {version:<9} {digest:<9} {observed or '-':<9} /eth2/{digest}/beacon_block/ssz_snappy")
    forks, fulu, schedule, electra = mainnet_schedule()
    gvr = bytes.fromhex(CL["genesis_validators_root"])
    base = fork_data_root(bytes.fromhex("06000000"), gvr)
    print("\n  Fulu rule (EIP-7892): digest = (fork_data_root XOR sha256(le64(epoch) || le64(max_blobs)))[:4]")
    print(f"    fork_data_root(06000000, gvr) = {base.hex()}  (unmasked prefix {base[:4].hex()})")
    for label, params in [("Fulu (Electra blob params)", electra), ("BPO 1", schedule[0]), ("BPO 2", schedule[1])]:
        m = bpo_mask(*params)
        digest = bytes(x ^ y for x, y in zip(base, m))[:4].hex()
        print(f"    {label:<27} mask = sha256(le64({params[0]}) || le64({params[1]:>2})) = {m[:4].hex()}..  -> {digest}")
    print(f"  Prysm bootnodes advertise eth2 digest f5a5fd42 = fork_data_root(00000000, zero root)[:4]: "
          f"{fork_data_root(bytes(4), bytes(32))[:4].hex()}")


# ------------------------------------------------------------------ self-test
def selftest() -> None:
    n = 0
    # EIP-2124 / EIP-6122 fork-id tables
    for chain, cases in FORKID["cases"].items():
        c = FORKID["chains"][chain]
        for head, ht, want_hash, want_next in cases:
            got = fork_id(bytes.fromhex(c["genesis"]), c["blocks"], c.get("times", []), head, ht)
            assert got == (int(want_hash, 16), want_next), (chain, head, got)
            n += 1
    # EIP-2124 validation rules
    c = FORKID["chains"]["mainnet"]
    for head, rhash, rnext, want in FORKID["validation"]:
        rnext = 2**64 - 1 if rnext == -1 else rnext
        assert validate_fork_id(bytes.fromhex(c["genesis"]), c["blocks"], head, int(rhash, 16), rnext) == want
    # Mainnet EL timestamps derived from CL epochs match the dates in mainnet.yaml comments ...
    utc = {f["epoch"]: f["utc"] for f in CL["forks"] + CL["blob_schedule"] if "utc" in f}
    for epoch, text in utc.items():
        assert epoch_time(epoch) == parse_utc(text), (epoch, text)
    # ... and give the Fork IDs published in EIP-7607 (Osaka, BPO1, BPO2)
    genesis = bytes.fromhex(c["genesis"])
    blocks = c["blocks"] + FORKID["mainnet_blocks_after_petersburg"]
    times = [t for _, t in mainnet_el_times()]
    for name, t, want in FORKID["eip7607_mainnet"]:
        assert t in times, name
        assert f"{fork_id(genesis, blocks, times, 10**9, t)[0]:08x}" == want, name
    # consensus-specs Fulu compute_fork_digest test
    sched = [tuple(x) for x in CL["fulu_test_blob_schedule"]]
    for epoch, version, root_byte, want in CL["fulu_test_cases"]:
        d = fork_digest(bytes.fromhex(version), bytes([root_byte]) * 32, epoch, 0, sched, (0, 9))
        assert d.hex() == want, (epoch, version, root_byte, d.hex())
    # Mainnet digests: phase0 well-known value and the three observed digests in the notes
    rows = mainnet_digest_rows()
    assert rows[0][3] == "b5303f2a"
    fulu = next(f for f in CL["forks"] if f["name"] == "fulu")
    gvr = bytes.fromhex(CL["genesis_validators_root"])  # forgetting the Fulu mask gives this:
    assert fork_data_root(bytes.fromhex(fulu["version"]), gvr)[:4].hex() == fulu["unmasked_base"]
    observed = [(r[3], r[4]) for r in rows if r[4]]
    assert len(observed) == 3 and all(d == o for d, o in observed), observed
    # log-distance basics
    a = bytes(32)
    assert log_distance(a, a) == 0 and log_distance(a, b"\x80" + bytes(31)) == 256
    assert log_distance(a, bytes(31) + b"\x01") == 1
    print(f"identifiers selftest OK: {n} EIP-2124/6122 fork-id cases, {len(FORKID['validation'])} validation cases, "
          f"{len(utc)} epoch->UTC checks, 3 EIP-7607 mainnet fork IDs, {len(CL['fulu_test_cases'])} Fulu digest "
          f"vectors, 4 mainnet digests (b5303f2a + 3 observed)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest() if a.selftest else run_examples()

"""Attestation pipeline bandwidth calculator (Chapters 21, 28, 31 and 44).

Model
-----
An attestation pipeline has up to three network stages per slot:

  1. votes:      every voter of the slot publishes one signed vote on a
                 topic (one of `subnets` subnets, or one global topic);
  2. aggregates: `aggregators` per subnet publish one aggregate each on a
                 global topic that every node reads;
  3. block:      the next block carries the slot's votes in compressed form.

For each stage the script prints the message count, the unique bytes for the
whole network, per subnet and for one node, and the node's average and burst
upload rate. Everything is plain multiplication. Simplifications:

  * "copies" is the number of copies of each message a node uploads (and,
    symmetrically, receives). Chapter 19 justifies about 4 for a mesh of D = 8.
  * A node on a subnet carries every message of that subnet. A node reads every
    message of a global topic.
  * The burst rate assumes the stage's bytes are spread evenly over a window
    (for example the 2 s before the attestation deadline). Real traffic is
    more uneven still.
  * Lazy gossip (IHAVE), validation time and retransmissions are left out.
  * Sizes are SSZ bytes plus an optional per-message framing overhead.
  * Aggregate forwarding. Under the superset rule (today's rule, and the rule
    of the PQ-Gasper branch `pq` since commit 98814e4 of 2026-11-18) a node
    forwards every aggregate that adds a vote. The script counts all A
    aggregates of a committee as forwarded: the upper bound, reached when each
    aggregator adds at least one vote. `--forwarded N` sets a smaller number,
    for example 1 when every later aggregator of a staggered committee skips its
    redundant aggregate (`pq` commit 4595f0f, 2026-11-19).
  * `--best-only` models the abandoned PQ-Gasper rule of 2026-11-17/18 (a node
    forwards an aggregate only if it beats the best one seen). If the A
    aggregates of a committee arrive in random order, the expected number
    forwarded is the harmonic number H_A (the expected number of records in a
    random permutation): H_4 = 2.08.
  * Signature size. The post-quantum presets use the leanXMSS signature of
    160 bits (lean-xmss d0c79c5; the branch `pq` since commit 4aa9b2e,
    2026-12-15): 2,264 bytes. Earlier drafts: 1,556 bytes (7 December,
    `--sig-size 1556`) and 2,404 bytes (November, `--sig-size 2404`).
    `--sig-size` replaces the signature inside each vote only; the
    aggregator's own signature inside an aggregate keeps the preset's size.
  * The PQ-DC presets follow EIP-8453 as written in the branch `pq` (since
    2026-11-29): about 512 head votes per slot (`HEAD_VOTE_COMMITTEE_SIZE`,
    "an expectation, not a bound"), each with a 1,024-byte VRF proof. The
    older branch `pq-dc` (2026-11-17) had a committee of 1,024 head votes
    without the proof and 2,404-byte signatures.

  * PQ Orbit (EIP-8558, `--design pq-orbit`, scheduled for Izar; specs/izar of
    consensus-specs, 2026-12-22): a core of 7,168 and an orbit of 1,024
    validators, 256 votes a slot, one subnet, no aggregates, and the block
    holds every signature of the slot's votes (one `Attestation` of 181 bytes
    plus 256 signatures). The payload timeliness votes are not counted.
  * Subnets per node (`--node-subnets`). The `pq` branch sets
    `SUBNETS_PER_NODE_PQ` = 1 (commit 780d3d1, 2026-12-07); today's beacon
    chain has 2. `--node-subnets 2` gives the earlier PQ-Gasper figures.

Run `python attestation_bandwidth.py` for all presets, `--design NAME` for one,
and `--selftest` to check the numbers against Chapters 21 and 31.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, replace

KIB = 1024
MBIT = 1e6


@dataclass(frozen=True)
class Design:
    name: str
    validators: int          # active validators
    voters_div: int          # each validator votes once per `voters_div` slots
    vote_ssz: int            # bytes of one signed vote (SSZ)
    vote_overhead: int       # gossip framing bytes per vote
    subnets: int             # vote topics (1 = one global topic)
    aggregators: int         # aggregators per subnet (0 = no aggregate stage)
    agg_fixed: int           # aggregate bytes without bitfield and proof
    proof: int               # proof bytes per aggregate (0 for BLS)
    agg_overhead: int        # gossip framing bytes per aggregate
    best_only: bool          # abandoned PQ-Gasper "only the best" rule
    block_bytes: int         # attestation bytes in the next block
    slot: float              # slot length, s
    vote_window: float       # seconds in which most votes travel
    agg_window: float        # seconds in which aggregates travel
    nodes: int               # nodes in the network
    node_subnets: int        # vote subnets a node carries (backbone)
    copies: float = 4.0      # copies uploaded per message
    forwarded: float = 0.0   # aggregates forwarded per committee (0 = auto)
    note: str = ""
    vote_sig: int = 0        # signature bytes inside one vote (for --sig-size)
    block_sigs: int = 0      # whole vote signatures also carried in the block

    @property
    def voters(self) -> int:
        return self.validators // self.voters_div

    @property
    def per_subnet(self) -> float:
        return self.voters / self.subnets

    @property
    def agg_bytes(self) -> int:
        bits = math.ceil((self.per_subnet + 1) / 8)
        return self.agg_fixed + bits + self.proof + self.agg_overhead

    @property
    def aggs_forwarded(self) -> float:
        """Aggregates per subnet that a node receives and forwards."""
        if self.aggregators == 0:
            return 0.0
        if self.forwarded:
            return min(self.forwarded, float(self.aggregators))
        if self.best_only:
            return sum(1 / k for k in range(1, self.aggregators + 1))
        return float(self.aggregators)


def mbit_s(nbytes: float, seconds: float) -> float:
    return nbytes * 8 / seconds / MBIT


def stage_rows(d: Design) -> list[dict]:
    vote = d.vote_ssz + d.vote_overhead
    rows = []
    # Stage 1: votes
    node_v = min(d.node_subnets, d.subnets) * d.per_subnet * vote * d.copies
    receivers = min(d.nodes, d.nodes * d.node_subnets / d.subnets)
    rows.append(dict(
        stage="1 votes", msgs=d.voters, msgs_subnet=d.per_subnet,
        size=vote, net=d.voters * vote, subnet=d.per_subnet * vote,
        node=node_v, avg=mbit_s(node_v, d.slot),
        burst=mbit_s(node_v, d.vote_window),
        moved=d.voters * vote * receivers * d.copies))
    # Stage 2: aggregates on the global topic
    if d.aggregators:
        made = d.subnets * d.aggregators
        seen = d.subnets * d.aggs_forwarded
        node_a = seen * d.agg_bytes * d.copies
        rows.append(dict(
            stage="2 aggregates", msgs=made, msgs_subnet=d.aggregators,
            size=d.agg_bytes, net=made * d.agg_bytes,
            subnet=d.aggregators * d.agg_bytes, node=node_a,
            avg=mbit_s(node_a, d.slot), burst=mbit_s(node_a, d.agg_window),
            moved=seen * d.agg_bytes * d.nodes * d.copies))
    # Stage 3: the block (carried once per node inside the block)
    block = d.block_bytes + d.block_sigs * d.vote_sig
    rows.append(dict(
        stage="3 block", msgs=1, msgs_subnet=0, size=block,
        net=block, subnet=0, node=block * d.copies,
        avg=mbit_s(block * d.copies, d.slot), burst=float("nan"),
        moved=block * d.nodes * d.copies))
    return rows


def print_design(d: Design) -> None:
    print(f"\n== {d.name} ==")
    print(f"validators {d.validators:,}, voters/slot {d.voters:,}, "
          f"subnets {d.subnets}, per subnet {d.per_subnet:,.0f}, "
          f"aggregators/subnet {d.aggregators}, slot {d.slot:g} s, "
          f"copies {d.copies:g}, node carries {d.node_subnets} subnet(s)")
    if d.note:
        print(f"note: {d.note}")
    head = (f"{'stage':<13}{'msgs':>9}{'msg B':>10}{'network MB':>12}"
            f"{'subnet MB':>11}{'node MB':>9}{'avg Mb/s':>10}"
            f"{'burst Mb/s':>11}{'moved GB':>10}")
    print(head)
    for r in stage_rows(d):
        burst = "-" if math.isnan(r["burst"]) else f"{r['burst']:.1f}"
        print(f"{r['stage']:<13}{r['msgs']:>9,.0f}{r['size']:>10,.0f}"
              f"{r['net'] / 1e6:>12.2f}{r['subnet'] / 1e6:>11.2f}"
              f"{r['node'] / 1e6:>9.2f}{r['avg']:>10.2f}{burst:>11}"
              f"{r['moved'] / 1e9:>10.1f}")
    one = d.per_subnet * (d.vote_ssz + d.vote_overhead) * d.copies
    print(f"one subnet x {d.copies:g} copies: {one / 1e6:.2f} MB/slot, "
          f"{mbit_s(one, d.slot):.1f} Mbit/s avg, "
          f"{mbit_s(one, d.vote_window):.1f} Mbit/s in {d.vote_window:g} s")
    rows = stage_rows(d)
    total = sum(r["node"] for r in rows)
    print(f"node total: {total / 1e6:.2f} MB/slot, "
          f"{mbit_s(total, d.slot):.2f} Mbit/s avg")
    if d.aggregators:
        print(f"aggregates forwarded per subnet: {d.aggs_forwarded:.2f}; "
              f"proof bytes produced per slot: "
              f"{d.subnets * d.aggregators * d.proof / KIB / KIB:.2f} MiB")


# Shared numbers ------------------------------------------------------------
V_NOV_2026 = 786_795          # active validators, 2026-11-18 (STYLE.md)
CL_NODES = 8_115              # ProbeLab, 2026-11-17
XMSS = 2_264                  # XMSS_SIGNATURE_SIZE = 4 + 20 + 80 x 20 + 32 x 20, branch `pq` since 4aa9b2e
XMSS_DEC7_2026 = 1_556        # the 7 December draft, replaced on 14 December (`--sig-size 1556`)
XMSS_NOV_2026 = 2_404         # the size in the November drafts (`--sig-size 2404`)
CORE_SIZE, ORBIT_SIZE = 7_168, 1_024   # configs/mainnet.yaml, Izar
# one `Attestation` of a slot without its signatures: 4 (list offset) + 4 + 128
# (data) + 4 + 8 (committee bits) + 33 (bitfield of 256 attesters)
ORBIT_ATTESTATION = 4 + 4 + 128 + 4 + 8 + 33
VRF_PROOF = 33 * 40           # VRFProof at 160 bits: 33 nodes of 40 B (was 32 x 32 = 1,024 B)
VRF_PROOF_OLD = 32 * 32       # the 7 December size
LEAF_PROOF = 252 * KIB        # reference aggregate proof (note Section 9): 258,048 B (was 209 KiB)
BLOCK_PROOF = 358 * KIB       # reference merge of 16 aggregates: 366,592 B (was 303 KiB)
LEAN_SIG = 2_536              # leanSpec SIGNATURE_LENGTH_BYTES (lean devnets)
# Our SSZ count of a PQ-Gasper aggregate without bitfield and proof:
# aggregator signature 2,264 + wrapper 30 + attestation data 128 = 2,422
# (1,714 with the 1,556-byte signature of 7 December, 2,562 with the 2,404-byte signature of the November drafts).
PQ_GASPER_AGG_FIXED = XMSS + 30 + 128

PRESETS = {
    "bls": Design(
        name="BLS today (Fulu, Chapter 21)", validators=V_NOV_2026,
        voters_div=32, vote_ssz=240, vote_overhead=57, subnets=64,
        aggregators=16, agg_fixed=444, proof=0, agg_overhead=62,
        best_only=False, block_bytes=3_310, slot=12, vote_window=4,
        agg_window=4, nodes=CL_NODES, node_subnets=2,
        note="framed sizes 297 B and 555 B as in Chapter 21", vote_sig=96),
    "pq-gasper": Design(
        name="PQ-Gasper (branch pq, Chapter 31)", validators=V_NOV_2026,
        voters_div=32, vote_ssz=240 - 96 + XMSS, vote_overhead=0,
        subnets=16, aggregators=4, agg_fixed=PQ_GASPER_AGG_FIXED,
        proof=LEAF_PROOF, agg_overhead=0, best_only=False,
        block_bytes=16 * (4 + 128 + 2 + 193) + BLOCK_PROOF, slot=12,
        vote_window=2, agg_window=3, nodes=CL_NODES, node_subnets=1,
        note="superset rule, all 4 aggregates per committee forwarded "
             "(upper bound); signature 2,264 B (pq 4aa9b2e, 2026-12-15); "
             "leaf proof 252 KiB, block proof 358 KiB "
             "(reference values of the 22 December 2026 note, from the "
             "leanVM benchmarks)", vote_sig=XMSS),
    "pq-orbit": Design(
        name="PQ Orbit (EIP-8558, scheduled for Izar)",
        validators=CORE_SIZE + ORBIT_SIZE, voters_div=32,
        vote_ssz=240 - 96 + XMSS, vote_overhead=0, subnets=1, aggregators=0,
        agg_fixed=0, proof=0, agg_overhead=0, best_only=False,
        block_bytes=ORBIT_ATTESTATION, block_sigs=256, slot=12,
        vote_window=2, agg_window=3, nodes=CL_NODES, node_subnets=1,
        note="core 7,168 + orbit 1,024; every node reads the one subnet; "
             "no aggregates; the block holds the 256 signatures of one slot",
        vote_sig=XMSS),
    "lean-devnet4": Design(
        name="lean pq-devnet-4 (8 subnets, 64 validators)", validators=64,
        voters_div=1, vote_ssz=2_672, vote_overhead=0, subnets=8,
        aggregators=1, agg_fixed=128 + 8, proof=185 * KIB, agg_overhead=0,
        best_only=False, block_bytes=230 * KIB, slot=4, vote_window=0.8,
        agg_window=0.8, nodes=64, node_subnets=1,
        note="1 validator per node assumed; proof 185 KiB (smallest "
             "measured, gen-1)", vote_sig=LEAN_SIG),
    "lean-limit": Design(
        name="lean spec limit (4,096 validators, 1 global vote topic)",
        validators=4_096, voters_div=1, vote_ssz=2_672, vote_overhead=0,
        subnets=1, aggregators=1, agg_fixed=128 + 8, proof=230 * KIB,
        agg_overhead=0, best_only=False, block_bytes=230 * KIB, slot=4,
        vote_window=0.8, agg_window=0.8, nodes=4_096, node_subnets=1,
        vote_sig=LEAN_SIG),
    "pq-dc-head": Design(
        name="PQ-DC head votes (EIP-8453, branch pq)", validators=512,
        voters_div=1, vote_ssz=8 + 41 + XMSS + VRF_PROOF, vote_overhead=0,
        subnets=1, aggregators=0, agg_fixed=0, proof=0, agg_overhead=0,
        best_only=False, block_bytes=0, slot=12,
        vote_window=2, agg_window=3, nodes=CL_NODES, node_subnets=1,
        note="at most about 512 votes (expected tickets) on one global "
             "topic, no aggregation stage; block bytes not computed",
        vote_sig=XMSS),
    "pq-dc-fg": Design(
        name="PQ-DC finality votes (EIP-8453, branch pq)",
        validators=V_NOV_2026,
        voters_div=8, vote_ssz=8 + 8 + 81 + XMSS + 8, vote_overhead=0,
        subnets=16, aggregators=1, agg_fixed=PQ_GASPER_AGG_FIXED,
        proof=LEAF_PROOF, agg_overhead=0, best_only=False,
        block_bytes=BLOCK_PROOF, slot=12, vote_window=12, agg_window=12,
        nodes=CL_NODES, node_subnets=1,
        note="no deadline (window = slot); aggregation is a TODO in "
             "EIP-8453: 1 aggregate per subnet per slot is OUR placeholder",
        vote_sig=XMSS),
}


def selftest() -> None:
    def close(a: float, b: float, tol: float = 0.01) -> bool:
        return abs(a - b) <= tol * abs(b)

    b = {r["stage"]: r for r in stage_rows(PRESETS["bls"])}
    assert PRESETS["bls"].voters == 24_587
    assert PRESETS["bls"].agg_bytes == 555                     # Ch21 21.8.1
    assert close(b["1 votes"]["node"], 912e3)                  # Table 21.3
    assert close(b["2 aggregates"]["node"], 2_273e3)           # Table 21.3
    assert close(b["1 votes"]["avg"] + b["2 aggregates"]["avg"], 2.12)
    assert close(b["1 votes"]["moved"], 7.4e9, 0.02)           # Table 21.4
    assert close(b["2 aggregates"]["moved"], 18.4e9, 0.02)     # Table 21.4
    g = PRESETS["pq-gasper"]
    r = stage_rows(g)[0]
    assert XMSS == 4 + 20 + 80 * 20 + 32 * 20 == 2_264         # lean-xmss d0c79c5: 4 + R + 80 chains + 32 nodes
    assert g.vote_ssz == 2_408                     # 240 - 96 + 2,264 = 144 + 2,264 (SingleAttestation)
    assert r["msgs"] == 24_587
    assert close(r["net"], 59.21e6) and close(r["subnet"], 3.70e6, 0.01)
    one = g.per_subnet * g.vote_ssz * g.copies                 # Chapter 31
    assert close(one, 14.80e6) and close(mbit_s(one, 12), 9.87)
    assert close(mbit_s(one, 2), 59.2)
    assert close(r["node"], 14.8e6) and close(r["avg"], 9.87)  # one subnet per node
    two = stage_rows(replace(g, node_subnets=2))[0]
    assert close(two["node"], 29.6e6) and close(two["avg"], 19.74)  # 99 % of 20 Mbit/s
    o = PRESETS["pq-orbit"]
    ov, ob = stage_rows(o)
    assert o.voters == 256 and o.vote_ssz == 2_408
    assert ov["net"] == 616_448 and ov["node"] == 4 * 616_448
    assert ob["size"] == 181 + 579_584 and close(ov["avg"], 1.644)
    assert g.agg_bytes == 2_264 + 158 + 193 + 258_048                  # 2,264 + 158 + 193 + 252 KiB
    # the 7 December draft (1,556-byte signatures; the aggregator's signature changes too): Chapter 28's old values
    dec7 = replace(g, vote_ssz=g.vote_ssz - g.vote_sig + XMSS_DEC7_2026, agg_fixed=XMSS_DEC7_2026 + 158,
                   proof=209 * KIB)
    rd = stage_rows(dec7)[0]
    assert dec7.vote_ssz == 1_700                  # 240 - 96 + 1,556 (Ch28)
    assert close(rd["net"], 41.8e6) and close(rd["subnet"], 2.6e6, 0.02)
    one = dec7.per_subnet * dec7.vote_ssz * dec7.copies
    assert close(one, 10.45e6) and close(mbit_s(one, 12), 7.0) and close(mbit_s(one, 2), 41.8)
    assert dec7.agg_bytes == 215_923               # Table 28.2 of the 7 December edition
    nov = replace(g, vote_ssz=g.vote_ssz - g.vote_sig + XMSS_NOV_2026)
    rn = stage_rows(nov)[0]                        # the November drafts
    assert nov.vote_ssz == 2_548
    assert close(rn["net"], 62.7e6) and close(rn["subnet"], 3.9e6, 0.02)
    one = nov.per_subnet * nov.vote_ssz * nov.copies
    assert close(one, 15.7e6) and close(mbit_s(one, 12), 10.5)
    assert close(mbit_s(one, 2), 63)
    call = replace(g, proof=100 * KIB)                         # PQ-CL call #1
    assert close(call.subnets * call.aggregators * call.proof / KIB / KIB,
                 6.25)
    assert g.aggs_forwarded == 4.0                             # superset rule
    assert close(replace(g, best_only=True).aggs_forwarded, 2.083, 0.001)
    assert replace(g, forwarded=1).aggs_forwarded == 1.0
    h = stage_rows(PRESETS["pq-dc-head"])[0]       # EIP-8453: 512 x 3,633 B (8 + 41 + 2,264 + 1,320)
    assert PRESETS["pq-dc-head"].vote_ssz == 3_633
    assert close(h["net"], 1.86e6, 0.01) and close(h["node"], 7.44e6, 0.01)
    assert close(h["avg"], 4.96)
    f = stage_rows(PRESETS["pq-dc-fg"])[0]         # 98,349 x 2,369 B (8 + 8 + 81 + 2,264 + 8)
    assert PRESETS["pq-dc-fg"].vote_ssz == 2_369
    assert close(f["net"], 233.0e6, 0.01) and close(f["subnet"], 14.56e6)
    head7 = replace(PRESETS["pq-dc-head"], vote_ssz=8 + 41 + XMSS_DEC7_2026 + VRF_PROOF_OLD)
    fin7 = replace(PRESETS["pq-dc-fg"], vote_ssz=8 + 8 + 81 + XMSS_DEC7_2026 + 8)
    assert head7.vote_ssz == 2_629 and fin7.vote_ssz == 1_661   # the 7 December values of Chapter 31
    assert close(stage_rows(head7)[0]["net"], 1.35e6, 0.01) and close(stage_rows(fin7)[0]["net"], 163e6, 0.01)
    print("selftest passed")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--design", choices=sorted(PRESETS), action="append")
    p.add_argument("--validators", type=int)
    p.add_argument("--sig-size", type=int,
                   help="replace the signature bytes inside each vote "
                        "(2264 in the PQ presets; 1556 for the 7 December "
                        "draft; 2404 for the November drafts)")
    p.add_argument("--subnets", type=int)
    p.add_argument("--node-subnets", type=int,
                   help="vote subnets that one node carries")
    p.add_argument("--aggregators", type=int)
    p.add_argument("--proof-kib", type=float)
    p.add_argument("--copies", type=float)
    p.add_argument("--slot", type=float)
    p.add_argument("--forwarded", type=float,
                   help="aggregates forwarded per committee (default: all)")
    p.add_argument("--best-only", action="store_true",
                   help="model the abandoned PQ-Gasper 'only the best' rule")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        selftest()
        return
    for key in a.design or list(PRESETS):
        d = PRESETS[key]
        changes = {}
        if a.validators and key != "pq-orbit":  # Orbit's set is fixed
            changes["validators"] = a.validators
        if a.sig_size:
            changes["vote_ssz"] = d.vote_ssz - d.vote_sig + a.sig_size
            changes["vote_sig"] = a.sig_size
        if a.best_only:
            changes["best_only"] = True
        for name in ("subnets", "node_subnets", "aggregators", "copies",
                     "slot", "forwarded"):
            if getattr(a, name) is not None:
                changes[name] = getattr(a, name)
        if a.proof_kib is not None:
            changes["proof"] = int(a.proof_kib * KIB)
            if d.note:  # the preset's note describes the default proof size
                changes["note"] = f"leaf proof set to {a.proof_kib:g} KiB on the command line; other sizes as in the preset"
        if key == "pq-gasper" and (a.best_only or a.forwarded is not None):
            # the preset's note describes the default forwarding (all 4)
            rule = ("abandoned 'only the best' rule (H_A per committee)"
                    if a.best_only and a.forwarded is None else
                    f"{a.forwarded:g} aggregate(s) per committee forwarded")
            changes["note"] = (f"{rule}, set on the command line; "
                               "other values as in the preset")
        if a.sig_size:
            # say which signature size the vote row uses
            changes["note"] = (f"vote signature set to {a.sig_size:,} B on "
                               "the command line (aggregates unchanged); "
                               + changes.get("note",
                                             "other values as in the preset"))
        print_design(replace(d, **changes))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
choice_sim.py - large objects, seven ways to spread them, one model.

Ethereum must choose how an execution payload of about 1 MiB, and PQ aggregate proofs of about 200 kB,
are spread. Each candidate has published measurements from its own harness; this module puts all of
them into ONE model, with the same network, the same object and the same metrics. It reuses
gossip_sim.py's network, links and event queue (unchanged), and adds four strategies:

  chunks-gossipsub  EIP-8411 base text (master 41ba25cc): 64 chunks as gossipsub messages on the mesh,
                    forwarded on arrival, gossipsub v1.2 IDONTWANT, IHAVE/IWANT at heartbeats
  waggle-8411       EIP-8411 over Waggle (ethereum/EIPs PR #12671, head cb6bac6): push each valid chunk
                    to PUSH_PEERS trackers during PUSH_PHASE, announce `have` bitmaps (coalesced over
                    ANNOUNCE_INTERVAL), request one chunk per peer after REQUEST_DELAY, retry after
                    REQUEST_TIMEOUT + REQUEST_TIMEOUT_PER_BYTE x chunk length
  seacast-lite      SEACAST Lite, newest release v0.13.0-rc.1 (its text equals v0.12.0 apart from the
                    header), tier 4: compress, then Reed-Solomon 2x; push budget R minus
                    known holders (R_FAST on fast uplinks), furthest-behind draw with the guard, IHAVE
                    offers, one ask per chunk at a time with window, promise, park and last resort,
                    HAVE bitmaps, cancel / rarest / projection at dispatch, one window per node,
                    decode claim, repair, paced heartbeat gossip
  woof              the WOOF draft EIP "Fast leanVM Proof Broadcast" (PQ aggregate proofs on Waggle):
                    waggle-8411's rules and constants, tracking from the first message, push to any
                    peer, rarest chunk first, the signed header on pieces to peers not known to hold it

and runs them beside three of gossip_sim.py's strategies, unchanged: mesh+idontwant (the whole
message), rs-chunks and rlnc (ethp2p). The 'proof' part sends 1, 4 or 16 proofs of 200 kB at once
from distinct nodes (MultiRun: one event queue, shared links), as kamilsa/leansim does.

THE MODEL ON TOP OF gossip_sim.py (see README, "The choice experiment")
- Network, links, delays and the event queue are gossip_sim.py's. Bandwidths are parameters here
  (home up/down, data-centre). All arms of one seed run on the same graph, mesh, publisher and
  silent nodes.
- The object: `size` bytes of SSZ. Every arm carries it snappy-compressed (ratio --compress, default
  0.712 = 746,262 / 1,048,576, SEACAST's test payload): the whole message as one ssz_snappy message,
  EIP-8411 chunks each snappy-compressed (assumed to reach the same ratio), and the coded arms code the
  compressed bytes (SEACAST Lite prescribes this; for ethp2p it is our assumption). Each piece also
  carries its header bytes from the specification (proof, index, ids); see piece_geometry().
- Data uses bandwidth; control messages (IHAVE, IWANT, IDONTWANT, HAVE, ChunkMetadata, requests) cost
  one link delay, are counted, and use none. HAVE bitmaps, IDONTWANT and Waggle announcements are
  evaluated lazily from each node's timestamped history ("v knows that u holds i iff u's message
  saying so was sent at least one link delay ago"), which is exactly equivalent to one event per
  message under these rules and much faster.
- Every node starts tracking the payload at t = 0 (it has validated the block and knows the bid),
  so the block-validation gate of Waggle and SEACAST costs nothing here. WOOF has no bid: a node
  tracks an aggregate from the first message about it.
- "Can rebuild" = the node holds enough pieces (k distinct of a code, all 64 plain chunks, rank k,
  or the whole message). The model then charges the usual validation delay before the node forwards
  rebuilt pieces, but the reported times stop at "holds enough", as SEACAST's harness does.
All random choices come from --seed; same command, same output.
"""
from __future__ import annotations

import argparse
import bisect
import heapq
import copy
import math
import random
import sys
import time
from collections import deque
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

import gossip_sim as gs
from gossip_sim import INF, KB, MB, FullMessageSim, Network, Params, RLNCSim, RSSim, Sim, quantile

MIB = 1 << 20
SNAPPY_RATIO = 746_262 / 1_048_576     # SEACAST's 1 MiB test payload, snappy-compressed (35.4, 35.6)
ARMS = ("mesh+idontwant", "chunks-gossipsub", "waggle-8411", "seacast-lite", "rs-chunks", "rlnc")
M64 = (1 << 64) - 1


@dataclass(frozen=True)
class CParams(Params):
    """gossip_sim's Params plus what the new arms need. Defaults are each source's recommended values."""
    home_up: float = 20e6
    home_down: float = 100e6
    dc_bw: float = 1e9
    compress: float = SNAPPY_RATIO
    overhead: bool = True               # header bytes per piece (proof, index, ids)
    piece_unit: int = 16 * 1024          # SEACAST UNIT; ethp2p ChunkLen in its benchmarks
    # EIP-8411 base text on gossipsub
    eip_chunks: int = 64                 # TOTAL_EXECUTION_PAYLOAD_CHUNKS
    batch_publish: bool = True           # first copy of every chunk before any second (go-libp2p-pubsub #607)
    # EIP-8411 over Waggle (PR #12671, recommended values)
    push_peers: int = 2
    push_phase: float = 0.250
    announce_interval: float = 0.050
    max_requests_per_peer: int = 1
    request_delay: float = 0.100
    request_timeout: float = 0.500
    request_timeout_per_byte: float = 16e-6
    max_unanswered: int = 1
    max_push_share: int = 2              # a MAY in the PR; Lighthouse prototype value
    request_order: str = "random"        # left open by the PR; 'rarest' = WOOF (leansim)
    sig_bytes: int = 0                   # WOOF: root signature on a piece while the peer may lack it
    woof_header: int = 2_843             # WOOF draft: signed header, committee of 2,048 (leansim: 2,400)
    # SEACAST Lite v0.12.0 (section 8.3)
    max_chunks: int = 256
    R: int = 2
    R_fast: int = 6
    fast_uplink: float = 500e6
    stripe_uplink: float = 1e9
    iwant_window: float = 0.200
    retry_slack: float = 0.005
    promise: float = 0.400
    park_ttl: float = 30.0
    fan_in: int = 2
    rtt_ref: float = 0.112
    target: float = 0.020
    chunk_bytes_ref: int = 12_000
    window_timeout: float = 0.500
    guard_grace: float = 0.200
    offers_per_id: int = 16
    gossip_retransmission: int = 3
    paced: bool = True
    repair: bool = True
    source_offers: str = "ack"           # 'ack' (default) or 'publish' (the research implementation)
    # ethp2p coded arms
    sessions: str = "mesh"               # session peers: 'mesh' or 'all' connections
    rlnc_max_k: int = 128                # memory bound of the exact-rank RLNC model
    # several objects at once (leansim's workload)
    objects: int = 1                     # objects published at t = 0 by distinct nodes
    pub_override: int = -1               # >= 0: this node publishes (set per object by run_arm)


# ------------------------------------------------------------------------------------------ helpers
def bits(m: int):
    """Indices of the set bits of m, lowest first."""
    while m:
        low = m & -m
        yield low.bit_length() - 1
        m ^= low


def mix(a: int, b: int, c: int) -> int:
    """A fixed 64-bit hash, for the tie-breaks and private orders that SEACAST draws from a secret."""
    x = (a * 0x9E3779B97F4A7C15 + b * 0xBF58476D1CE4E5B9 + c * 0x94D049BB133111EB) & M64
    x ^= x >> 31
    x = (x * 0xD6E8FEB86659FD93) & M64
    return x ^ (x >> 32)


def piece_geometry(p: CParams, arm: str) -> tuple[int, int, int, int]:
    """(k pieces needed, n distinct pieces, wire bytes per piece, header bytes per piece).

    Header bytes, from each specification:
      chunks-gossipsub  PayloadChunk fixed part 276 B (root 32, index 8, offset 4, proof 6 x 32, slot 8,
                        block root 32) + the 50-byte topic string gossipsub repeats in every message
      waggle-8411       PayloadChunk fixed part 197 B (index 1, offset 4, proof 192) + 32-byte objectID
      seacast-lite      Chunk fixed part 135 B (design A) + 32 B per Merkle proof step
      rs-chunks         2 x 34 B: the SHA-256 entries of ethp2p's preamble, n = 2k of them, per data piece
      rlnc              32 B per coefficient (Ristretto255 scalars) and 3 % packing (ethp2p spec 004)
    """
    wire_obj = p.size * p.compress
    unit_k = max(1, math.ceil(p.size / p.piece_unit))
    if arm in ("chunks-gossipsub", "waggle-8411"):
        k = n = p.eip_chunks
        data = math.ceil(wire_obj / k)
        head = 276 + 50 if arm == "chunks-gossipsub" else 197 + 32
    elif arm == "seacast-lite":
        k = unit_k
        coded = 2 * k <= p.max_chunks                    # coded, or plain above MAX_CHUNKS [c6]
        n = 2 * k if coded else k
        data = math.ceil((wire_obj if coded else p.size) / k)   # build_group compresses coded groups only
        head = 135 + 32 * max(0, math.ceil(math.log2(n)))
    elif arm == "rs-chunks":
        k, n = unit_k, 2 * unit_k
        data = math.ceil(wire_obj / k)
        head = 68
    elif arm == "rlnc":
        k = n = min(unit_k, p.rlnc_max_k)
        data = math.ceil(wire_obj * 1.03 / k)
        head = 32 * k
    else:
        raise ValueError(arm)
    head = head if p.overhead else 0
    return k, n, data + head, head


# ------------------------------------------------------------------------------------------ network
class ChoiceNetwork(Network):
    """gossip_sim's network (same random draws), with bandwidths taken from the parameters."""

    def __init__(self, p: CParams, rng: random.Random):
        super().__init__(p, rng)
        self.up = [p.home_up if h else p.dc_bw for h in self.is_home]
        self.down = [p.home_down if h else p.dc_bw for h in self.is_home]
        self.mesh_set = [set(m) for m in self.mesh]


class Recorder:
    """Mixin: counts each node's upload in the first second (a transmission that crosses 1 s counts
    in part) and gives the time at which each node held enough to rebuild."""

    def _rec_init(self) -> None:
        self.up_first = [0.0] * self.net.n
        inner = self.next_send                           # the strategy's own, whatever the MRO

        def next_send(u):
            item = inner(u)
            if item is not None and self.now < 1.0:
                dur = item[2] * 8 / self.net.up[u]
                self.up_first[u] += item[2] * min(1.0, (1.0 - self.now) / dur)
            return item
        self.next_send = next_send                       # Sim.start_next and MultiRun call this

    def have_times(self) -> list[float]:
        """gossip_sim's strategies deliver `val` after the node holds enough; undo that."""
        return [max(0.0, t - self.val) if t < INF else INF for t in self.t_full]

    def waste_bytes(self) -> list[int]:
        return self.dup_bytes


class PubSim(Sim):
    """Sim, with the publisher fixed by p.pub_override when it is set. Sim draws its publisher and
    silent nodes as always (the same random numbers); only the choice is replaced afterwards."""

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng)
        if getattr(p, "pub_override", -1) >= 0:
            self.pub = p.pub_override
            self.faulty[self.pub] = False


class FullArm(Recorder, FullMessageSim, PubSim):
    def __init__(self, net, p, rng):
        super().__init__(net, p, rng)
        self._rec_init()


class RSArm(Recorder, RSSim, PubSim):
    def __init__(self, net, p, rng, wire):
        super().__init__(net, p, rng)
        self.chunk = wire
        self._rec_init()


class RLNCArm(Recorder, RLNCSim, PubSim):
    def __init__(self, net, p, rng, wire):
        super().__init__(net, p, rng)
        self.chunk = wire
        self._rec_init()


# ------------------------------------------------------------------------------- piece-based arms
class PieceArm(Recorder, PubSim):
    """Common to the three new arms: one object in pieces, per-peer send queues served round-robin
    (a stand-in for streams that share one uplink), a node done once it holds `k` pieces."""

    def __init__(self, net, p, rng, arm):
        super().__init__(net, p, rng)
        self._rec_init()
        self.k, self.n_pieces, self.wire, self.head = piece_geometry(p, arm)
        self.full_mask = (1 << self.n_pieces) - 1
        n = net.n
        self.held = [0] * n
        self.nheld = [0] * n
        self.t_have = [INF] * n
        self.waste = [0] * n
        self.pq: list[dict[int, deque]] = [{} for _ in range(n)]
        self.rr = [deque() for _ in range(n)]
        self.in_rr: list[set[int]] = [set() for _ in range(n)]
        self.checks = {"max_out": 0, "push_after_phase": 0, "early_request": 0, "resent": 0,
                       "max_inflight_over": 0, "max_pushes_over": 0, "double_ask": 0, "ask_outstanding": 0}

    def queue_entry(self, v: int, peer: int, entry) -> None:
        q = self.pq[v].get(peer)
        if q is None:
            q = self.pq[v][peer] = deque()
        q.append(entry)
        if peer not in self.in_rr[v]:
            self.in_rr[v].add(peer)
            self.rr[v].append(peer)

    def drop_rr(self, v: int, peer: int) -> None:
        self.in_rr[v].discard(peer)

    def complete_at(self, v: int) -> None:
        self.t_have[v] = self.now
        self.at(self.now + self.val, self.deliver, v)

    def publish_start(self) -> None:
        pub = self.pub
        self.held[pub] = self.full_mask
        self.nheld[pub] = self.n_pieces
        self.t_have[pub] = 0.0
        self.at(0.0, self.deliver, pub)

    def have_times(self):
        return self.t_have

    def waste_bytes(self):
        return self.waste


# -------------------------------------------------------------- chunks-gossipsub (EIP-8411 master)
class ChunksGossipsubArm(PieceArm):
    """EIP-8411 base text: each of the 64 chunks is a gossipsub message on the payload-chunk topic.
    "A chunk that passes these validations MUST be forwarded immediately": a relay pushes it to every
    mesh peer it did not get it from. Gossipsub v1.2: on a chunk's first arrival the node sends
    IDONTWANT to its mesh peers; a queued copy is dropped if the receiver's IDONTWANT arrived before the
    copy starts. Lazy path as gossipsub_sim's mesh: IHAVE at heartbeats for 3 heartbeats, IWANT from the
    first announcer, follow-up after 3 s."""

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng, "chunks-gossipsub")
        n = net.n
        self.first: list[list[float] | None] = [None] * n
        self.got_from: list[dict[int, set]] = [{} for _ in range(n)]
        self.phase = [rng.random() * p.heartbeat for _ in range(n)]
        self.hb_on = [False] * n
        self.announcers: list[dict[int, list]] = [{} for _ in range(n)]
        self.pending: list[dict[int, int]] = [{} for _ in range(n)]
        self.asked: list[dict[int, set]] = [{} for _ in range(n)]
        self.nonmesh = [[x for x in net.peers[u] if x not in net.mesh_set[u]] for u in range(n)]
        self.publish_start()
        pub, k, mesh = self.pub, self.k, net.mesh[self.pub]
        self.first[pub] = [0.0] * k
        m = len(mesh)
        # Copy c of chunk i goes to mesh[(i + c) % m]. Batch publishing queues all
        # first copies before any second copy; without it, chunk i goes to every peer before chunk i+1.
        if p.batch_publish:
            plan = [(mesh[(i + c) % m], i) for c in range(m) for i in range(k)]
        else:
            plan = [(peer, i) for i in range(k) for peer in mesh]
        for peer, i in plan:
            self.queue_entry(pub, peer, (i, False))
        self.start_heartbeat(pub)
        self.at(0.0, self.kick, pub)

    def on_data(self, v, frm, i, nbytes):
        self.got_from[v].setdefault(i, set()).add(frm)
        bit = 1 << i
        if self.held[v] & bit:
            self.waste[v] += nbytes
            return
        self.held[v] |= bit
        self.nheld[v] += 1
        if self.first[v] is None:
            self.first[v] = [INF] * self.k
        self.first[v][i] = self.now
        if self.faulty[v]:
            return
        src = self.got_from[v][i]
        self.ctrl += sum(1 for w in self.net.mesh[v] if w not in src)      # IDONTWANT, counted only
        if self.nheld[v] == self.k:
            self.complete_at(v)
        for w in self.net.mesh[v]:
            if w not in src:
                self.queue_entry(v, w, (i, False))
        self.start_heartbeat(v)
        self.kick(v)

    def next_send(self, u):
        rr, now = self.rr[u], self.now
        while rr:
            w = rr[0]
            q = self.pq[u][w]
            if not q:
                rr.popleft()
                self.drop_rr(u, w)
                continue
            i, solicited = q.popleft()
            if not solicited and not self.faulty[w]:
                f = self.first[w]
                if f is not None and f[i] + self.net.latency(w, u) <= now:
                    continue                                    # its IDONTWANT arrived first
            rr.rotate(-1)
            return w, i, self.wire
        return None

    # --- lazy path
    def start_heartbeat(self, v):
        if self.hb_on[v] or self.faulty[v]:
            return
        self.hb_on[v] = True
        hb, ph = self.p.heartbeat, self.phase[v]
        nxt = ph + math.ceil((self.now - ph) / hb) * hb
        self.at(nxt if nxt > self.now else nxt + hb, self.heartbeat, v)

    def heartbeat(self, v):
        cutoff = self.now - self.p.history_gossip * self.p.heartbeat
        f = self.first[v]
        recent = 0
        for i in range(self.k):
            if cutoff < f[i] <= self.now:
                recent |= 1 << i
        if not recent:
            self.hb_on[v] = False
            return
        nonmesh = self.nonmesh[v]
        m = min(len(nonmesh), max(self.p.d_lazy, int(self.p.gossip_factor * len(nonmesh))))
        for x in self.rng.sample(nonmesh, m):
            self.send_ctrl(v, x, "IHAVE", recent)
        self.at(self.now + self.p.heartbeat, self.heartbeat, v)

    def on_ctrl(self, v, frm, kind, data):
        if self.faulty[v]:
            return
        if kind == "IHAVE":
            asks = 0
            for i in bits(data & ~self.held[v]):
                self.announcers[v].setdefault(i, []).append(frm)
                if i not in self.pending[v]:
                    asks |= 1 << i
                    self.request(v, i, frm, send=False)
            if asks:
                self.send_ctrl(v, frm, "IWANT", asks)
        elif kind == "IWANT":
            for i in bits(data & self.held[v]):
                self.queue_entry(v, frm, (i, True))
            self.kick(v)

    def request(self, v, i, frm, send=True):
        self.pending[v][i] = frm
        self.asked[v].setdefault(i, set()).add(frm)
        if send:
            self.send_ctrl(v, frm, "IWANT", 1 << i)
        self.at(self.now + gs.IWANT_FOLLOWUP, self.followup, v, i, frm)

    def followup(self, v, i, frm):
        if self.held[v] >> i & 1 or self.pending[v].get(i) != frm:
            return
        del self.pending[v][i]
        for a in self.announcers[v][i]:
            if a not in self.asked[v][i]:
                self.request(v, i, a)
                return


# ------------------------------------------------------------------- waggle-8411 (PR #12671)
class WaggleArm(PieceArm):
    """EIP-8411 over Waggle, PR #12671 at cb6bac6, section "Dissemination", on every connection.

    Push: "When a chunk becomes valid, the node SHOULD send it right away to PUSH_PEERS peers that are
    known to track the payload and not known to hold the chunk, preferring those with the fewest
    pending messages", "until it pushed the chunk to PUSH_PEERS peers" as more peers track; at most
    max_push_share x the even share per peer (Lighthouse); relays stop PUSH_PHASE after their first
    valid chunk, the builder never.
    Announce: ChunkMetadata to every peer when the node starts tracking and whenever `have` changed,
    coalesced over ANNOUNCE_INTERVAL, the last chunk not held back; a chunk carries the sender's
    current `have` (Lighthouse).
    Request: from peers that announced a chunk, at most MAX_REQUESTS_PER_PEER outstanding per peer,
    not before REQUEST_DELAY, again after REQUEST_TIMEOUT + REQUEST_TIMEOUT_PER_BYTE x chunk length
    from another peer; a peer that left MAX_UNANSWERED_REQUESTS unanswered is not asked until it sends a
    chunk the node lacked.
    Serve: "MUST send requested chunks it holds right away, unless it pushed them to the requester
    before"; never a chunk twice to one peer."""

    WOOF = False

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng, "waggle-8411")
        n, k = net.n, self.k
        self.peers = net.peers
        self.timeout = p.request_timeout + p.request_timeout_per_byte * math.ceil(p.size / k)
        self.ann_t = [[0.0] for _ in range(n)]          # announcement history: send times
        self.ann_m = [[0] for _ in range(n)]            # ... and the `have` each announced
        self.last_flush = [0.0] * n                     # the first announcement went out at t = 0
        self.flush_due = [False] * n
        self.ann_pending = [False] * n
        self.direct: list[dict[int, int]] = [{} for _ in range(n)]     # `have` learned from chunks, requests
        self.sent_to: list[dict[int, int]] = [{} for _ in range(n)]
        self.recv_from: list[dict[int, int]] = [{} for _ in range(n)]
        self.push_count: list[dict[int, int]] = [{} for _ in range(n)]
        self.chunk_pushes: list[list[int] | None] = [None] * n
        self.first_valid = [INF] * n
        self.req: list[dict[int, tuple]] = [{} for _ in range(n)]
        self.out: list[dict[int, int]] = [{} for _ in range(n)]
        self.out_mask = [0] * n
        self.unanswered: list[dict[int, int]] = [{} for _ in range(n)]
        self.signed: list[set[int]] = [set() for _ in range(n)]
        self.sig_sent = [0] * n                          # signature bytes received, per receiver
        self.maxpush = [math.ceil(k * p.push_peers * p.max_push_share / max(1, len(self.peers[v])))
                        for v in range(n)]
        honest = [v for v in range(n) if not self.faulty[v]]
        self.publish_start()
        pub = self.pub
        self.ann_m[pub][0] = self.full_mask
        self.chunk_pushes[pub] = [0] * k
        if self.WOOF:                                   # a node tracks from the first message about
            self.track_t = [INF] * n                    # the aggregate; the aggregator pushes at once
            self.track_t[pub] = 0.0
            self.at(0.0, self.push_pending, pub)
            return
        self.track_t = [0.0] * n
        for v in honest:                                # tracking starts at t = 0 everywhere: the first
            self.ctrl += len(self.peers[v])             # ChunkMetadata to every peer, and the MUST resend
            self.ctrl += sum(1 for u in self.peers[v] if not self.faulty[u])   # on each peer's first one
        for t in sorted({self.net.latency(u, pub) for u in self.peers[pub] if not self.faulty[u]}):
            self.at(t, self.push_pending, pub)          # the builder pushes as its peers start to track
        for v in honest:
            if v != pub:
                self.at(p.request_delay, self.request_all, v)

    def start_tracking(self, v) -> bool:
        """WOOF: True if v starts to track the aggregate now (its requests wait REQUEST_DELAY)."""
        if self.track_t[v] < INF:
            return False
        self.track_t[v] = self.now
        if not self.faulty[v]:
            self.at(self.now + self.p.request_delay, self.request_all, v)
        return True

    # --- what v knows
    def knows(self, v, u) -> int:
        m = self.direct[v].get(u, 0) | self.sent_to[v].get(u, 0) | self.recv_from[v].get(u, 0)
        if not self.faulty[u]:
            j = bisect.bisect_right(self.ann_t[u], self.now - self.net.latency(u, v)) - 1
            if j >= 0:
                m |= self.ann_m[u][j]
        return m

    def tracks_known(self, v, u) -> bool:
        if self.WOOF:                                   # "A peer need not have announced the aggregate"
            return True
        return not self.faulty[u] and self.now >= self.net.latency(u, v)

    def holds_header(self, v, u) -> bool:
        """WOOF draft, Header: u announced a non-empty `have`, or sent v a valid chunk (v sending u
        the header before is the `signed` set)."""
        if self.recv_from[v].get(u, 0) or self.direct[v].get(u, 0):
            return True
        if self.faulty[u]:
            return False
        j = bisect.bisect_right(self.ann_t[u], self.now - self.net.latency(u, v)) - 1
        return j >= 0 and self.ann_m[u][j] != 0

    # --- push
    def push_pending(self, v):
        cp = self.chunk_pushes[v]
        if cp is not None:
            self.push_chunks(v, [i for i in bits(self.held[v]) if cp[i] < self.p.push_peers])

    def push_chunks(self, v, indices):
        if v != self.pub and self.now >= self.first_valid[v] + self.p.push_phase:
            return
        cp, pp = self.chunk_pushes[v], self.p.push_peers
        indices = [i for i in indices if cp[i] < pp]
        if not indices:
            return
        peers = self.peers[v]
        if len(indices) == 1:                           # the common case: a chunk just received
            self.push_single(v, indices[0])
            return
        cands = []
        for u in peers:
            if not self.tracks_known(v, u):
                continue
            rem = self.maxpush[v] - self.push_count[v].get(u, 0)
            if rem > 0:
                cands.append([len(self.pq[v].get(u, ())), rem, self.knows(v, u), u])
        if not cands:
            return
        self.rng.shuffle(cands)                         # ties between equal queues broken at random
        for _ in range(pp):
            self.rng.shuffle(indices)
            indices.sort(key=lambda i: cp[i])           # the chunks pushed the least go first
            indices = [i for i in indices if self.push_to_one(v, i, cands)]
            if not indices:
                break

    def push_to_one(self, v, i, cands) -> bool:
        if self.chunk_pushes[v][i] >= self.p.push_peers:
            return False
        best = None
        for c in cands:
            if c[1] > 0 and not (c[2] >> i) & 1 and (best is None or c[0] < best[0]):
                best = c
        if best is None:
            return False
        best[2] |= 1 << i
        best[0] += 1
        best[1] -= 1
        self.push(v, best[3], i)
        return True

    def push_single(self, v, i):
        """push_to_one for one chunk: scan from a random offset, stop early at empty queues."""
        peers, bit, pp = self.peers[v], 1 << i, self.p.push_peers
        cp = self.chunk_pushes[v]
        start = self.rng.randrange(len(peers))
        chosen = []
        while cp[i] < pp:
            best, best_q = None, None
            for j in range(len(peers)):
                u = peers[(start + j) % len(peers)]
                if u in chosen or not self.tracks_known(v, u):
                    continue
                if self.push_count[v].get(u, 0) >= self.maxpush[v] or self.knows(v, u) & bit:
                    continue
                qlen = len(self.pq[v].get(u, ()))
                if best is None or qlen < best_q:
                    best, best_q = u, qlen
                    if qlen == 0:
                        break
            if best is None:
                return
            chosen.append(best)
            self.push(v, best, i)

    def push(self, v, u, i):
        if v != self.pub and self.now >= self.first_valid[v] + self.p.push_phase:
            self.checks["push_after_phase"] += 1
        self.push_count[v][u] = self.push_count[v].get(u, 0) + 1
        self.chunk_pushes[v][i] += 1
        self.enqueue(v, u, i)

    def enqueue(self, v, u, i):
        bit = 1 << i
        st = self.sent_to[v].get(u, 0)
        if st & bit:
            self.checks["resent"] += 1                   # MUST NOT send a peer a chunk twice
            return
        self.sent_to[v][u] = st | bit
        self.queue_entry(v, u, i)
        self.kick(v)

    def next_send(self, v):
        rr = self.rr[v]
        while rr:
            u = rr[0]
            q = self.pq[v][u]
            if not q:
                rr.popleft()
                self.drop_rr(v, u)
                continue
            i = q.popleft()
            rr.rotate(-1)
            nbytes = self.wire
            if self.p.sig_bytes and u not in self.signed[v] and not self.holds_header(v, u):
                self.signed[v].add(u)                   # WOOF: the header goes along
                nbytes += self.p.sig_bytes
                self.sig_sent[u] += self.p.sig_bytes
            return u, (i, self.held[v]), nbytes         # the chunk carries the sender's `have`
        return None

    # --- announce
    def on_new_have(self, v):
        if self.nheld[v] >= self.k or self.now - self.last_flush[v] >= self.p.announce_interval:
            self.flush(v)
        else:
            self.ann_pending[v] = True
            if not self.flush_due[v]:
                self.flush_due[v] = True
                self.at(self.last_flush[v] + self.p.announce_interval, self.flush_timer, v)

    def flush_timer(self, v):
        self.flush_due[v] = False
        if self.ann_pending[v]:
            self.flush(v)

    def flush(self, v):
        self.ann_pending[v] = False
        self.last_flush[v] = self.now
        have = self.held[v]
        self.ann_t[v].append(self.now)
        self.ann_m[v].append(have)
        self.ctrl += len(self.peers[v])
        for w in self.peers[v]:                         # an event only where it can trigger a request
            if not self.faulty[w] and self.nheld[w] < self.k and have & ~self.held[w]:
                self.at(self.now + self.net.latency(v, w), self.try_request, w, v)

    # --- request
    def request_all(self, v):
        peers = self.peers[v]
        start = self.rng.randrange(len(peers))
        for j in range(len(peers)):
            self.try_request(v, peers[(start + j) % len(peers)])

    def try_request(self, v, u):
        if self.WOOF and self.start_tracking(v):
            return
        if self.nheld[v] >= self.k or self.now < self.track_t[v] + self.p.request_delay:
            return
        if self.out[v].get(u, 0) >= self.p.max_requests_per_peer:
            return
        if self.unanswered[v].get(u, 0) >= self.p.max_unanswered:
            return
        avail = self.knows(v, u) & ~self.held[v] & ~self.out_mask[v]
        if not avail:
            return
        cand = list(bits(avail))
        if self.p.request_order == "rarest" and len(cand) > 1:
            views = [self.knows(v, w) for w in self.peers[v]]
            score = {i: sum(w >> i & 1 for w in views) for i in cand}
            low = min(score.values())
            cand = [i for i in cand if score[i] == low]
        self.request(v, u, self.rng.choice(cand))

    def request(self, v, u, i):
        if self.now < self.track_t[v] + self.p.request_delay - 1e-12:
            self.checks["early_request"] += 1
        self.req[v][i] = (u, self.now)
        self.out[v][u] = self.out[v].get(u, 0) + 1
        self.checks["max_out"] = max(self.checks["max_out"], self.out[v][u])
        self.out_mask[v] |= 1 << i
        self.send_ctrl(v, u, "REQ", (i, self.held[v]))
        self.at(self.now + self.timeout, self.on_timeout, v, i, u, self.now)

    def release_request(self, v, i):
        r = self.req[v].pop(i, None)
        if r is not None:
            self.out[v][r[0]] -= 1
            self.out_mask[v] &= ~(1 << i)
        return r

    def on_timeout(self, v, i, u, t):
        if self.req[v].get(i) != (u, t):
            return
        self.release_request(v, i)
        self.unanswered[v][u] = self.unanswered[v].get(u, 0) + 1
        peers = self.peers[v]
        start = self.rng.randrange(len(peers))
        for j in range(len(peers)):                    # again, possibly from another peer
            w = peers[(start + j) % len(peers)]
            if w != u and self.out[v].get(w, 0) < self.p.max_requests_per_peer \
                    and self.unanswered[v].get(w, 0) < self.p.max_unanswered and self.knows(v, w) >> i & 1:
                self.request(v, w, i)
                return

    def on_ctrl(self, u, v, kind, data):              # u serves a request of v
        if self.WOOF:
            self.start_tracking(u)
        if self.faulty[u]:
            return
        i, have_v = data
        self.direct[u][v] = self.direct[u].get(v, 0) | have_v
        if self.held[u] >> i & 1 and not self.sent_to[u].get(v, 0) >> i & 1:
            self.enqueue(u, v, i)

    # --- receive
    def on_data(self, v, frm, data, nbytes):
        i, have_s = data
        bit = 1 << i
        if self.WOOF:
            self.start_tracking(v)
        self.recv_from[v][frm] = self.recv_from[v].get(frm, 0) | bit
        self.direct[v][frm] = self.direct[v].get(frm, 0) | have_s
        if self.faulty[v]:
            self.held[v] |= bit
            return
        if self.held[v] & bit:
            self.waste[v] += self.wire                 # the header, if any, is in sig_sent
            self.try_request(v, frm)
            return
        self.held[v] |= bit
        self.nheld[v] += 1
        if self.unanswered[v].get(frm, 0) > 0:
            self.unanswered[v][frm] -= 1                # a chunk it lacked makes up for one
        r = self.release_request(v, i)
        if self.first_valid[v] == INF:
            self.first_valid[v] = self.now
            self.chunk_pushes[v] = [0] * self.k
            end = self.now + self.p.push_phase
            for t in sorted({self.net.latency(u, v) for u in self.peers[v] if not self.faulty[u]}):
                if self.now < t < end:
                    self.at(t, self.push_pending, v)
        self.push_chunks(v, [i])
        if self.nheld[v] == self.k:
            self.complete_at(v)
        self.on_new_have(v)
        if r is not None:
            self.try_request(v, r[0])
        if r is None or r[0] != frm:
            self.try_request(v, frm)


class WoofArm(WaggleArm):
    """WOOF, the draft EIP "Fast leanVM Proof Broadcast" (notes.ethereum.org/@kamilsa/rk_I4TMJme,
    fetched 2026-12-02): waggle-8411's rules and constants, with three differences the draft states.
    "A peer need not have announced the aggregate": pushes go to any peer not known to hold the chunk.
    "A node starts to track an aggregate when it receives the first message about it"; REQUEST_DELAY
    runs from then, and a node that holds no chunk announces nothing. "It SHOULD first request the
    chunks that the fewest of its peers announced." And the signed header (2,843 B for a committee of
    2,048) rides on every piece sent to a peer not known to hold it. REQUEST_TIMEOUT + 16 us x 3,125 B
    = 550 ms for a 200 kB proof, leansim's value."""
    WOOF = True


# ----------------------------------------------------------------- seacast-lite (v0.12.0, tier 4)
COLLECTING, DECODING, COMPLETE = 0, 1, 2


class SeacastArm(PieceArm):
    """SEACAST Lite v0.13.0-rc.1 = v0.12.0 rules (seacast-lite.md, tag v0.12.0, 6c1ba82), tier 4
    with its defaults. Section numbers refer to that document. See the README for the full list of
    what is modelled and what main (cda2a27, unreleased) changes."""

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng, "seacast-lite")
        n, N = net.n, self.n_pieces
        self.coded = N == 2 * self.k
        mesh = net.mesh
        self.mesh_set = net.mesh_set
        self.nonmesh = [[x for x in net.peers[u] if x not in net.mesh_set[u]] for u in range(n)]
        self.R_node = [p.R_fast if net.up[v] >= p.fast_uplink else p.R for v in range(n)]      # c17
        self.W = [math.ceil(net.up[v] / 8 * (p.rtt_ref + p.target) / p.chunk_bytes_ref) for v in range(n)]
        self.secret = [rng.getrandbits(32) for _ in range(n)]
        self.received = [0] * n
        self.nrecv = [0] * n
        self.mine = [0] * n                              # claims: what the node's HAVE says
        self.claim_t = [[] for _ in range(n)]            # claim history, for the lazy HAVE
        self.claim_m = [[] for _ in range(n)]
        self.claim_at: list[dict[int, float]] = [{} for _ in range(n)]
        self.state = [COLLECTING] * n
        self.stop_pull = [False] * n
        self.pushed: list[dict[int, int]] = [{} for _ in range(n)]
        self.first_push: list[dict[int, float]] = [{} for _ in range(n)]
        self.sent_to: list[dict[int, int]] = [{} for _ in range(n)]
        self.in_flight = [0] * n
        self.sent_keys: list[dict[tuple, float]] = [{} for _ in range(n)]
        self.wake_at = [INF] * n
        self.incoming: list[dict[int, list]] = [{} for _ in range(n)]
        self.acks: list[dict[int, list]] = [{} for _ in range(n)]   # non-mesh peers' HAVEs as acks
        self.offered: list[dict[int, int]] = [{} for _ in range(n)]
        self.offers: list[dict[int, list]] = [{} for _ in range(n)]
        self.asked_at: list[dict[int, float]] = [{} for _ in range(n)]
        self.tried: list[dict[int, dict]] = [{} for _ in range(n)]
        self.promises: list[dict[int, dict]] = [{} for _ in range(n)]
        self.queued_asks: list[set] = [set() for _ in range(n)]
        self.park: list[dict[int, float]] = [{} for _ in range(n)]
        self.asked_parked: list[dict[int, set]] = [{} for _ in range(n)]
        self.armed: list[set] = [set() for _ in range(n)]
        self.serve_count: list[dict[tuple, int]] = [{} for _ in range(n)]
        self.hist: list[dict[int, float]] = [{} for _ in range(n)]
        self.phase = [rng.random() * p.heartbeat for _ in range(n)]
        self.hb_on = [False] * n
        self.paceq = [deque() for _ in range(n)]
        self.ticking = [False] * n
        self.last_ask: dict[tuple, float] = {}
        self.penalties = 0
        self.publish()

    # --- what a node knows about a peer (HAVEs, lazily)
    def claims_at(self, p, t) -> int:
        j = bisect.bisect_right(self.claim_t[p], t) - 1
        return self.claim_m[p][j] if j >= 0 else 0

    def view(self, v, p) -> int:
        """peer_has[p] at node v: p's HAVEs reach its mesh at every claim, and a non-mesh sender as acks."""
        if p in self.mesh_set[v]:
            return self.claims_at(p, self.now - self.net.latency(p, v))
        acks = self.acks[v].get(p)
        if acks:
            lim = self.now - self.net.latency(p, v)
            for t in reversed(acks):
                if t <= lim:
                    return self.claims_at(p, t)
        return 0

    def has_sent_have(self, v, p) -> bool:
        ts = self.claim_t[p]
        if p in self.mesh_set[v]:
            return bool(ts) and ts[0] + self.net.latency(p, v) <= self.now
        acks = self.acks[v].get(p)
        return bool(acks) and acks[0] + self.net.latency(p, v) <= self.now

    def add_claim(self, v, new_bits, frm=None) -> None:
        """v's claim grows; its HAVE goes to the mesh (and to frm as the ack)."""
        new = new_bits & ~self.mine[v]
        if not new:
            return
        self.mine[v] |= new
        self.claim_t[v].append(self.now)
        self.claim_m[v].append(self.mine[v])
        ca = self.claim_at[v]
        for i in bits(new):
            ca[i] = self.now
        inc = self.incoming[v]
        for i in [i for i in inc if new >> i & 1]:      # window slots of mesh senders come back [c14]
            for u in inc.pop(i):
                if u in self.mesh_set[v] or u == frm:
                    self.at(self.now + self.net.latency(v, u), self.window_release, u, v, i)
        pub = self.pub
        if v != pub and v in self.mesh_set[pub] and self.p.source_offers == "ack":
            self.at(self.now + self.net.latency(v, pub), self.origin_ack, new)

    # --- publishing (section 5.1)
    def publish(self):
        p, pub, N = self.p, self.pub, self.n_pieces
        self.publish_start()
        self.received[pub] = self.full_mask
        self.state[pub] = COMPLETE
        self.stop_pull[pub] = True
        self.origin = 0
        for i in range(N):
            self.hist[pub][i] = 0.0
        pool = self.net.peers[pub] if self.net.up[pub] >= p.stripe_uplink else self.net.mesh[pub]   # c13
        plan = []
        for i in range(N):
            targets = self.choose_push(pub, i, list(pool), p.R, at_source=True)
            for t in targets:
                self.note_push(pub, t, i)
            plan.append(targets)
        self.planned = [set(t) for t in plan]
        for c in range(p.R):                             # batch publishing [c2]
            for i, targets in enumerate(plan):
                if c < len(targets):
                    self.queue_entry(pub, targets[c], ("c", i, False))
        if p.source_offers == "publish":
            for i, targets in enumerate(plan):
                for q in self.net.mesh[pub]:
                    if q not in targets:
                        self.announce(pub, q, 1 << i)
        self.start_hb(pub)
        self.at(0.0, self.kick, pub)

    def origin_ack(self, new_bits):
        """[c3, P4] a chunk of ours is acknowledged: it joins our HAVE, and the mesh peers not chosen to
        be pushed it are offered it."""
        pub = self.pub
        new = new_bits & ~self.origin
        if not new:
            return
        self.origin |= new
        self.add_claim(pub, new)
        self.ctrl += len(self.net.mesh[pub])
        for i in bits(new):
            for q in self.net.mesh[pub]:
                if q not in self.planned[i]:
                    self.announce(pub, q, 1 << i)
        self.kick(pub)

    # --- forwarding (5.2) and whom to push to (5.3)
    def forward(self, v, i, frm):
        bit = 1 << i
        mesh = self.net.mesh[v]
        views = {q: self.view(v, q) for q in mesh}
        holding = [q for q in mesh if views[q] & bit]
        cands = [q for q in mesh if not views[q] & bit and q != frm]
        budget = max(0, self.R_node[v] - len(holding))                       # [c3, c4, c11, c17]
        targets = self.choose_push(v, i, cands, budget, at_source=False, views=views)
        if len(targets) > self.R_node[v]:
            self.checks["max_pushes_over"] += 1
        for q in targets:
            self.queue_entry(v, q, ("c", i, False))
            self.note_push(v, q, i)
        for q in cands:
            if q not in targets:
                self.announce(v, q, bit, views[q])
        self.kick(v)

    def choose_push(self, v, i, cands, budget, at_source, views=None):
        if budget >= len(cands):
            return cands
        g = views if views is not None else {q: self.view(v, q) for q in cands}
        known = {q: (g[q] | self.pushed[v].get(q, 0)).bit_count() for q in cands}
        unproven = {q: self.guard_fails(v, q) for q in cands}
        sec = self.secret[v]
        order = sorted(cands, key=lambda q: (mix(sec, i, q), q), reverse=True)
        order.sort(key=lambda q: (unproven[q], known[q]))
        if not at_source:                                                    # [c16] safer form
            ok = [q for q in order if not unproven[q]]
            if ok:
                median = known[ok[(len(ok) - 1) // 2]]
                pool = [q for q in ok if known[q] <= median]
                drawn = self.rng.sample(pool, min(budget, len(pool)))
                order = drawn + [q for q in order if q not in drawn]
        return order[:budget]

    def guard_fails(self, v, q) -> bool:
        e = self.pushed[v].get(q, 0)
        return (e.bit_count() >= self.R_node[v] and self.now - self.first_push[v][q] > self.p.guard_grace
                and not self.has_sent_have(v, q))

    def note_push(self, v, q, i):
        e = self.pushed[v].get(q, 0)
        if not e:
            self.first_push[v][q] = self.now
        self.pushed[v][q] = e | 1 << i

    def unpush(self, v, q, i):
        e = self.pushed[v].get(q, 0) & ~(1 << i)
        self.pushed[v][q] = e
        if not e:
            self.first_push[v].pop(q, None)
        if q in self.mesh_set[v]:
            self.announce(v, q, 1 << i)                  # offered instead (owed: rides on the next write)

    def announce(self, v, q, bitmask, view=None):
        if view is None:
            view = self.view(v, q)
        b = bitmask & ~self.pushed[v].get(q, 0) & ~view
        if b:
            self.enqueue_ctrl(v, q, ("h", b))

    # --- the per-peer queue and the window (section 7)
    def enqueue_ctrl(self, v, q, entry):
        pq = self.pq[v].get(q)
        if not pq:
            self.emit(v, q, entry)
        else:
            pq.append(entry)                             # normal lane: behind the chunks queued to q

    def emit(self, v, q, entry):
        if entry[0] == "h":
            self.send_ctrl(v, q, "IHAVE", entry[1])
            return
        ids = []                                         # an IWANT: the promise starts at the write
        for i in entry[1]:
            self.queued_asks[v].discard((q, i))
            if self.mine[v] >> i & 1 or self.stop_pull[v]:
                continue
            ids.append(i)
            self.promises[v].setdefault(i, {})[q] = self.now
            self.at(self.now + self.p.promise, self.promise_due, v, i, q, self.now)
        if ids:
            self.send_ctrl(v, q, "IWANT", (ids, self.now))

    def flush_ctrl(self, v, q):
        pq = self.pq[v].get(q)
        while pq and pq[0][0] != "c":
            self.emit(v, q, pq.popleft())

    def purge_window(self, v):
        """WINDOW_TIMEOUT, applied when it matters: a full window frees the slots that timed out."""
        sk, wt = self.sent_keys[v], self.p.window_timeout
        expired = []
        for key, t in sk.items():
            if t + wt > self.now:                        # the same sum as the wake-up below, so that
                break                                    # rounding cannot schedule a wake-up at `now`
            expired.append(key)
        for key in expired:
            del sk[key]
            self.in_flight[v] -= 1
        if self.in_flight[v] >= self.W[v] and sk:
            t = next(iter(sk.values())) + wt
            if t < self.wake_at[v]:
                self.wake_at[v] = t
                self.at(t, self.window_wake, v)

    def window_wake(self, v):
        self.wake_at[v] = INF
        self.kick(v)

    def next_send(self, v):
        if self.in_flight[v] >= self.W[v]:
            if v == self.pub and self.p.source_offers == "ack":
                return None                              # the source's timeouts are explicit events
            self.purge_window(v)
            if self.in_flight[v] >= self.W[v]:
                return None
        rr = self.rr[v]
        while rr:
            q = rr[0]
            pq = self.pq[v][q]
            while pq and pq[0][0] != "c":
                self.emit(v, q, pq.popleft())
            if not pq:
                rr.popleft()
                self.drop_rr(v, q)
                continue
            j = self.rarest(v, pq) if len(pq) > 1 and pq[1][0] == "c" else 0          # [c9]
            entry = pq[j]
            del pq[j]
            i, solicited = entry[1], entry[2]
            vw = self.view(v, q)
            if vw >> i & 1:                                                         # [c8] cancel
                continue
            if not solicited and self.projected(v, q, vw):                          # [c12]
                self.unpush(v, q, i)
                continue
            self.sent_to[v][q] = self.sent_to[v].get(q, 0) | 1 << i
            self.take_slot(v, q, i)
            rr.rotate(-1)
            if pq and pq[0][0] != "c":
                self.at(self.now + self.wire * 8 / self.net.up[v], self.flush_ctrl, v, q)
            return q, i, self.wire
        return None

    def take_slot(self, v, q, i):
        key = (q, i)
        if key in self.sent_keys[v]:
            return                                       # a second copy in flight returns its slot at once
        self.in_flight[v] += 1
        over = self.in_flight[v] - self.W[v]
        if over > self.checks["max_inflight_over"]:
            self.checks["max_inflight_over"] = over
        self.sent_keys[v][key] = self.now
        if v == self.pub and self.p.source_offers == "ack":
            self.at(self.now + self.p.window_timeout, self.src_timeout, key, self.now)
        if self.p.source_offers == "publish" and v == self.pub and not self.origin >> i & 1:
            self.origin |= 1 << i                       # [P4] at PUBLISH the HAVE grows at the first write
            self.add_claim(v, 1 << i)
            self.ctrl += len(self.net.mesh[v])
        ca = self.claim_at[q].get(i)
        if ca is not None:                               # q claimed it before we knew: its HAVE frees the slot
            if v in self.mesh_set[q]:
                self.at(ca + self.net.latency(q, v), self.window_release, v, q, i)
        else:
            self.incoming[q].setdefault(i, []).append(v)

    def window_release(self, v, q, i):
        if self.sent_keys[v].pop((q, i), None) is not None:
            self.in_flight[v] -= 1
            self.kick(v)

    def src_timeout(self, key, at):
        pub = self.pub
        if self.sent_keys[pub].get(key) == at:
            del self.sent_keys[pub][key]
            self.in_flight[pub] -= 1
            self.origin_ack(1 << key[1])                 # no claim came in time: acknowledged anyway
            self.kick(pub)

    def rarest(self, v, pq) -> int:
        mesh = self.net.mesh[v]
        views = [self.view(v, m) for m in mesh]
        best, best_j = INF, 0
        for j, e in enumerate(pq):
            if e[0] != "c":
                break
            h = sum(1 for w in views if w >> e[1] & 1)
            if h < best:
                best, best_j = h, j
        return best_j

    def projected(self, v, q, has) -> bool:
        sent = self.sent_to[v].get(q, 0)
        return has.bit_count() + self.p.fan_in * (sent & ~has).bit_count() >= self.k

    # --- receiving (section 4)
    def on_data(self, v, frm, i, nbytes):
        bit = 1 << i
        if self.faulty[v]:
            self.held[v] |= bit
            return
        inc = self.incoming[v].get(i)
        if inc is not None and frm in inc:
            inc.remove(frm)
        self.at(self.now + self.net.latency(v, frm), self.window_release, frm, v, i)    # the ack [c14]
        if frm not in self.mesh_set[v]:
            self.acks[frm].setdefault(v, []).append(self.now)
        if self.received[v] & bit:
            self.waste[v] += nbytes
            self.ctrl += 1
            return
        self.received[v] |= bit
        self.nrecv[v] += 1
        self.held[v] |= bit
        if self.state[v] != COLLECTING:
            self.waste[v] += nbytes                      # arrived after the node held K
        self.close_promises(v, i)
        if not self.mine[v] & bit:
            self.add_claim(v, bit, frm)
            self.ctrl += len(self.net.mesh[v]) + (frm not in self.mesh_set[v])
        else:
            self.ctrl += 1
        self.forward(v, i, frm)
        self.hist[v][i] = self.now
        self.start_hb(v)
        if self.state[v] == COLLECTING and self.nrecv[v] >= self.k:
            self.claim_group(v)

    def claim_group(self, v):
        """[c10] at the K-th chunk: stop pulling, claim all N, decode."""
        self.state[v] = DECODING
        self.stop_pull[v] = True
        self.add_claim(v, self.full_mask)
        self.ctrl += len(self.net.mesh[v])
        self.promises[v].clear()
        self.t_have[v] = self.now
        self.at(self.now + self.val, self.decode_done, v)

    def decode_done(self, v):
        rebuilt = self.full_mask & ~self.held[v]
        self.held[v] = self.full_mask
        self.state[v] = COMPLETE
        self.deliver(v)
        if self.p.repair and self.coded:
            self.push_rebuilt(v, rebuilt)

    def push_rebuilt(self, v, new):
        """[c10] repair: each mesh peer short of K gets at most its shortfall, at random."""
        mesh = list(self.net.mesh[v])
        self.rng.shuffle(mesh)
        for q in mesh:
            known = self.view(v, q) | self.pushed[v].get(q, 0)
            short = self.k - known.bit_count()
            if short <= 0:
                continue
            lacks = [i for i in bits(new & ~known)]
            self.rng.shuffle(lacks)
            for i in lacks[:short]:
                self.queue_entry(v, q, ("c", i, False))
                self.note_push(v, q, i)
        self.kick(v)

    def on_ctrl(self, v, frm, kind, data):
        if self.faulty[v]:
            return
        if kind == "IHAVE":
            self.on_ihave(v, frm, data)
        else:
            self.on_iwant(v, frm, data)

    def on_ihave(self, v, u, mask):
        want = mask & ~self.mine[v]
        if not want:
            return
        asks = []
        for i in bits(want):
            self.add_offer(v, i, u)
            if self.stop_pull[v]:
                continue
            if self.parked(v, u):
                self.last_resort(v, i)
                continue
            if self.outstanding(v, u, i):
                continue
            asks.append(i)
        self.rng.shuffle(asks)
        asks = [i for i in asks if self.may_ask(v, i, u)]
        if asks:
            for i in asks:
                self.queued_asks[v].add((u, i))
            self.enqueue_ctrl(v, u, ("w", asks))

    def on_iwant(self, u, v, data):
        ids, sent = data
        # One connection delivers in order: a HAVE that v sent in the same instant as this IWANT, but
        # after it, is not yet known to u. Hence only claims made strictly before the IWANT count.
        j = bisect.bisect_left(self.claim_t[v], sent) - 1
        vw = self.view(u, v) & (self.claim_m[v][j] if j >= 0 else 0)
        for i in ids:
            if vw >> i & 1:
                self.penalties += 1                      # it asks for a chunk it claimed
                continue
            if not self.held[u] >> i & 1:
                continue
            key = (v, i)
            c = self.serve_count[u].get(key, 0) + 1
            self.serve_count[u][key] = c
            if c > self.p.gossip_retransmission:
                continue
            self.queue_entry(u, v, ("c", i, True))
        self.kick(u)

    # --- asking (section 6.1)
    def add_offer(self, v, i, u):
        self.offered[v][u] = self.offered[v].get(u, 0) | 1 << i
        lst = self.offers[v].setdefault(i, [])
        if u not in lst and len(lst) < self.p.offers_per_id:
            lst.append(u)

    def announcers(self, v, i):
        lst = self.offers[v].get(i, [])
        sec = self.secret[v]
        others = [q for q, m in self.offered[v].items() if m >> i & 1 and q not in lst]
        others.sort(key=lambda q: (mix(sec, i, q), q), reverse=True)    # the node's own order
        return lst + others

    def parked(self, v, u) -> bool:
        return self.now < self.park[v].get(u, -INF)

    def outstanding(self, v, u, i) -> bool:
        return (u, i) in self.queued_asks[v] or u in self.promises[v].get(i, ())

    def may_ask(self, v, i, u) -> bool:
        at = self.asked_at[v].get(i)
        if at is not None and self.now - at < self.p.iwant_window:
            return False
        if self.outstanding(v, u, i):
            self.checks["ask_outstanding"] += 1
        last = self.last_ask.get((v, i))
        if last is not None and self.now - last < self.p.iwant_window - 1e-12:
            self.checks["double_ask"] += 1
        self.last_ask[(v, i)] = self.now
        self.asked_at[v][i] = self.now
        self.tried[v].setdefault(i, {})[u] = self.now
        self.at(self.now + self.p.iwant_window + self.p.retry_slack, self.retry_offer, v, i)
        return True

    def ask(self, v, u, i):
        self.queued_asks[v].add((u, i))
        self.enqueue_ctrl(v, u, ("w", [i]))

    def retry_offer(self, v, i):
        if self.mine[v] >> i & 1 or self.stop_pull[v]:
            return
        if self.now - self.asked_at[v].get(i, -INF) < self.p.iwant_window:
            return
        annc = self.announcers(v, i)
        cands = [q for q in annc if not self.parked(v, q)]
        if not cands:
            self.last_resort(v, i)
            return
        free = [q for q in cands if not self.outstanding(v, q, i)]
        if not free:
            self.at(self.now + self.p.iwant_window + self.p.retry_slack, self.retry_offer, v, i)
            return
        tr = self.tried[v].get(i, {})
        pick = next((q for q in free if q not in tr), None)
        if pick is None:
            pick = min(free, key=lambda q: tr[q])
        if self.may_ask(v, i, pick):
            self.ask(v, pick, i)

    def promise_due(self, v, i, u, at):
        d = self.promises[v].get(i)
        if d is not None and d.get(u) == at:
            del d[u]
            self.park[v][u] = self.now + self.p.park_ttl   # one broken promise parks u, for this group

    def close_promises(self, v, i):
        self.promises[v].pop(i, None)
        self.offers[v].pop(i, None)
        self.tried[v].pop(i, None)
        self.asked_at[v].pop(i, None)
        self.asked_parked[v].pop(i, None)
        bit = 1 << i
        off = self.offered[v]
        for q, m in off.items():
            if m & bit:
                off[q] = m & ~bit

    def last_resort(self, v, i):
        done = self.asked_parked[v].setdefault(i, set())
        annc = self.announcers(v, i)
        if i in self.armed[v] or any(not self.parked(v, q) for q in annc):
            return
        if all(q in done for q in annc):
            return
        self.armed[v].add(i)
        self.at(self.now + self.p.promise * 2 ** len(done), self.ask_parked, v, i)

    def ask_parked(self, v, i):
        self.armed[v].discard(i)
        if self.mine[v] >> i & 1 or self.stop_pull[v]:
            return
        if self.now - self.asked_at[v].get(i, -INF) < self.p.iwant_window:
            return
        done = self.asked_parked[v].setdefault(i, set())
        annc = self.announcers(v, i)
        cands = [q for q in annc if not self.parked(v, q)] or [q for q in annc if q not in done]
        if not cands:
            return
        free = [q for q in cands if not self.outstanding(v, q, i)]
        if not free:
            self.armed[v].add(i)
            self.at(self.now + self.p.iwant_window + self.p.retry_slack, self.ask_parked, v, i)
            return
        tr = self.tried[v].get(i, {})
        pick = next((q for q in free if q not in tr), None)
        if pick is None:
            pick = min(free, key=lambda q: tr[q])
        if self.may_ask(v, i, pick):
            self.ask(v, pick, i)
            if self.parked(v, pick):
                done.add(pick)

    # --- heartbeat gossip and pacing (6.4)
    def start_hb(self, v):
        if self.hb_on[v] or self.faulty[v]:
            return
        self.hb_on[v] = True
        hb, ph = self.p.heartbeat, self.phase[v]
        nxt = ph + math.ceil((self.now - ph) / hb) * hb
        self.at(nxt if nxt > self.now else nxt + hb, self.heartbeat, v)

    def heartbeat(self, v):
        cutoff = self.now - self.p.history_gossip * self.p.heartbeat
        recent = 0
        for i, t in self.hist[v].items():
            if t > cutoff:
                recent |= 1 << i
        if not recent:
            self.hb_on[v] = False
            return
        nonmesh = self.nonmesh[v]
        m = min(len(nonmesh), max(self.p.d_lazy, int(self.p.gossip_factor * len(nonmesh))))
        for q in self.rng.sample(nonmesh, m):
            if self.p.paced:
                self.paceq[v].append((q, recent, self.now))
            else:
                self.announce(v, q, recent)
        if self.p.paced and not self.ticking[v] and self.paceq[v]:
            self.ticking[v] = True
            self.pace_tick(v)
        self.at(self.now + self.p.heartbeat, self.heartbeat, v)

    def pace_tick(self, v):
        """[c15] one peer's announcement per heartbeat/16; a job a heartbeat old is dropped."""
        pq = self.paceq[v]
        while pq:
            q, ids, at = pq.popleft()
            if self.now - at >= self.p.heartbeat:
                continue
            self.announce(v, q, ids)
            break
        if pq:
            self.at(self.now + self.p.heartbeat / 16, self.pace_tick, v)
        else:
            self.ticking[v] = False


# ------------------------------------------------------------------------------------ run one arm
def make_arm(arm: str, net: ChoiceNetwork, p: CParams, rng: random.Random) -> Sim:
    if arm == "mesh+idontwant":
        return FullArm(net, replace(p, strategy="mesh+idontwant", size=round(p.size * p.compress)), rng)
    if arm == "chunks-gossipsub":
        return ChunksGossipsubArm(net, p, rng)
    if arm == "waggle-8411":
        return WaggleArm(net, p, rng)
    if arm == "woof":
        return WoofArm(net, replace(p, request_order="rarest", sig_bytes=p.woof_header,
                                    max_unanswered=10**9), rng)      # the draft has no such limit
    if arm == "seacast-lite":
        return SeacastArm(net, p, rng)
    k, _, wire, _ = piece_geometry(p, arm)
    snet = net
    if p.sessions == "all":                              # ethp2p sessions on every connection
        snet = copy.copy(net)
        snet.mesh = net.peers
    if arm == "rs-chunks":
        return RSArm(snet, replace(p, strategy=arm, k=k), rng, wire)
    if arm == "rlnc":
        return RLNCArm(snet, replace(p, strategy=arm, k=k), rng, wire)
    raise ValueError(arm)


class MultiRun:
    """Several objects at once on ONE network, each published by its own node at t = 0 (leansim's
    workload): one event queue, and each node's upload and download links shared by all objects. A
    free upload link asks the objects in turn for their next transmission (round-robin, one at a
    time), as streams of one connection share it. With one object this is exactly Sim.run()."""

    def __init__(self, net: Network, sims: list[Sim]):
        self.net, self.sims = net, sims
        n = net.n
        self.events: list = []
        self.seq = 0
        self.busy = [False] * n
        self.dl_free = [0.0] * n
        self.turn = [0] * n
        pending = []
        for j, s in enumerate(sims):
            assert not any(s.busy), "a strategy started a transmission while it was being built"
            pending += [(t, j, seq, fn, args) for t, seq, fn, args in s.events]
            s.events = []
            s.at = self.at                               # instance attributes shadow Sim's methods
            s.kick = self._kicker(s)
        for t, j, seq, fn, args in sorted(pending, key=lambda e: (e[0], e[1], e[2])):
            if getattr(fn, "__func__", None) is Sim.kick:    # bound before the patch
                fn = sims[j].kick
            self.at(t, fn, *args)

    def at(self, t: float, fn, *args) -> None:
        heapq.heappush(self.events, (t, self.seq, fn, args))
        self.seq += 1

    def _kicker(self, s: Sim):
        def kick(u: int) -> None:
            if not self.busy[u] and not s.faulty[u]:
                self.start_next(u)
        return kick

    def start_next(self, u: int) -> None:
        m = len(self.sims)
        for j in range(m):
            idx = (self.turn[u] + j) % m
            s = self.sims[idx]
            item = s.next_send(u)
            if item is None:
                continue
            self.turn[u] = (idx + 1) % m
            v, payload, nbytes = item
            self.busy[u] = True
            lat = self.net.latency(u, v)
            now = s.now
            t_up = now + nbytes * 8 / self.net.up[u]
            self.dl_free[v] = max(self.dl_free[v], now + lat) + nbytes * 8 / self.net.down[v]
            s.up_bytes[u] += nbytes
            self.at(t_up, self.start_next, u)
            self.at(max(t_up + lat, self.dl_free[v]), s.receive, v, u, payload, nbytes)
            return
        self.busy[u] = False

    def run(self, t_max: float = 3600.0) -> "MultiRun":
        sims = self.sims
        while self.events:
            t, _, fn, args = heapq.heappop(self.events)
            if t > t_max:
                break
            for s in sims:
                s.now = t
            fn(*args)
        return self


def summarize(sims: list[Sim], size: int | None = None) -> dict:
    """The metrics of one run of one or more objects. A node counts as done once it can rebuild
    every object. Bytes in MiB per node, summed over objects; times in seconds after publication."""
    s0 = sims[0]
    n, net = s0.net.n, s0.net
    honest = [u for u in range(n) if not s0.faulty[u]]
    haves = [s.have_times() for s in sims]
    have = [max(h[u] for h in haves) for u in range(n)]
    times = sorted(have[u] for u in honest)
    pubs = {s.pub for s in sims}
    home = [u for u in honest if net.is_home[u]]
    home_relays = [u for u in home if u not in pubs] or home
    up = [sum(s.up_bytes[u] for s in sims) for u in range(n)]
    down = [sum(s.down_bytes[u] for s in sims) for u in range(n)]
    first = [sum(s.up_first[u] for s in sims) for u in range(n)]
    wastes = [s.waste_bytes() for s in sims]
    waste = [sum(w[u] for w in wastes) for u in range(n)]
    ups = sorted(up[u] for u in home) if home else [0]
    mean_up = sum(up[u] for u in honest) / len(honest)
    return {
        "t50": quantile(times, 0.50), "t90": quantile(times, 0.90), "t95": quantile(times, 0.95),
        "t99": quantile(times, 0.99),
        "t100": times[-1],
        "by1": sum(t <= 1 for t in times) / len(times), "by2": sum(t <= 2 for t in times) / len(times),
        "by3": sum(t <= 3 for t in times) / len(times), "by4": sum(t <= 4 for t in times) / len(times),
        "up": mean_up / MIB,
        "up_mb": mean_up / MB,
        "xcopy": mean_up / (len(sims) * (size or s0.p.size)),
        "up99h": quantile(ups, 0.99) / MIB,
        "first_s": max((first[u] for u in home_relays), default=0.0) / MB,
        "pub_up": sum(s.up_bytes[s.pub] for s in sims) / len(sims) / MIB,
        "recv": sum(down[u] for u in honest) / len(honest) / MIB,
        "waste": sum(waste[u] for u in honest) / len(honest) / MIB,
        "ctrl": sum(s.ctrl for s in sims) / n,
    }


def publishers(net: Network, p: CParams, seed: int, count: int) -> list[int]:
    """`count` distinct publishers of the publisher's class, from their own generator so that the
    network's draws stay as they are."""
    r = random.Random(seed * 1_000_003 + count)
    pool = [u for u in range(net.n) if net.is_home[u] == (p.publisher == "home")] or list(range(net.n))
    return r.sample(pool, min(count, len(pool)))


def run_arm(arm: str, net: ChoiceNetwork, p: CParams, rng: random.Random, pubs=None) -> list[Sim]:
    """One arm on `net`: one object (Sim.run) or p.objects objects at once (MultiRun)."""
    if p.objects == 1 and pubs is None:
        return [make_arm(arm, net, p, rng).run()]
    sims = [make_arm(arm, net, replace(p, pub_override=pub), rng) for pub in pubs]
    MultiRun(net, sims).run()
    return sims


def run_seed(p: CParams, arms, seed: int) -> dict[str, dict]:
    """All arms on ONE network: same graph, mesh, bandwidths, publishers and silent nodes."""
    rng = random.Random(seed)
    p = replace(p, seed=seed)
    net = ChoiceNetwork(p, rng)
    state = rng.getstate()
    pubs = publishers(net, p, seed, p.objects) if p.objects > 1 else None
    if pubs is not None and p.faulty_share:
        raise SystemExit("several objects with silent nodes is not supported")
    out = {}
    for arm in arms:
        rng.setstate(state)
        out[arm] = summarize(run_arm(arm, net, p, rng, pubs), p.size)
    return out


def run_avg(p: CParams, arms, seeds: int) -> dict[str, dict]:
    per = [run_seed(p, arms, p.seed + s) for s in range(seeds)]
    return {arm: {key: sum(r[arm][key] for r in per) / seeds for key in per[0][arm]} for arm in arms}


# --------------------------------------------------------------------------------------- reporting
T_COLS = [("t50", "t50"), ("t90", "t90"), ("t99", "t99"), ("t100", "t100"),
          ("by1", "<=1s"), ("by2", "<=2s"), ("by3", "<=3s"), ("by4", "<=4s")]
B_COLS = [("up", "up"), ("up99h", "p99h"), ("first_s", "1st-s"), ("pub_up", "pub"),
          ("recv", "recv"), ("waste", "waste"), ("ctrl", "ctrl")]
S_COLS = [("t50", "t50"), ("t99", "t99"), ("t100", "t100"), ("by3", "<=3s"), ("up", "up"),
          ("recv", "recv"), ("waste", "waste")]
P_COLS = [("t50", "t50"), ("t95", "t95"), ("t100", "t100"), ("by2", "<=2s"), ("up_mb", "up"),
          ("xcopy", "xcopy"), ("ctrl", "ctrl")]
ALL_COLS = (T_COLS[:2] + [("t95", "t95")] + T_COLS[2:] + B_COLS
            + [("up_mb", "up"), ("xcopy", "xcopy")])


def fmt(key: str, v: float) -> str:
    if v == INF:
        return "never"
    if key.startswith("by"):
        return f"{100 * v:.0f}%"
    if key == "ctrl":
        return f"{v:.0f}"
    if key.startswith("t"):
        return f"{v:.3f}"
    return f"{v:.2f}"


def table(title: str, keys: list[str], cols, rows, out: list[str]) -> None:
    header = keys + [h for _, h in cols]
    body = [labels + [fmt(k, r[k]) for k, _ in cols] for labels, r in rows]
    widths = [max(len(x) for x in col) for col in zip(header, *body)]
    lines = [title, "  ".join(h.rjust(w) if j >= len(keys) else h.ljust(w)
                              for j, (h, w) in enumerate(zip(header, widths)))]
    lines += ["  ".join(c.rjust(w) if j >= len(keys) else c.ljust(w)
                        for j, (c, w) in enumerate(zip(row, widths))) for row in body]
    text = "\n".join(lines)
    assert max(len(x) for x in text.split("\n")) <= 78, f"table wider than 78 columns: {title}"
    print(text + "\n", flush=True)
    out.append(text + "\n")


def size_label(b: int) -> str:
    return f"{b / MIB:g}MiB"


SCENARIOS = ("reference", "seacast-setup", "proof", "size", "uplink", "silent", "conns")


def scenario_grid(name: str, base: CParams, quick: bool, objects=(1, 4, 16)):
    """(title, label names, [(labels, params)]) for one part of the experiment."""
    if name == "reference":
        return [("reference: 1 MiB, 50 % home, home publisher", [], [([], base)]),
                ("data-centre publisher", [], [([], replace(base, publisher="dc"))]),
                ("100 % home nodes", [], [([], replace(base, home_share=1.0))])]
    if name == "seacast-setup":
        s = replace(base, n_nodes=500, peers=16, home_up=50e6, home_down=100e6, sessions="all",
                    bitmap_threshold=0.0)
        return [("500 nodes, 16 conns, all home 50/100 Mbit/s",
                 [], [([], replace(s, home_share=1.0))]),
                ("dcb20: 20 % at 1 Gbit/s, data-centre publisher",
                 [], [([], replace(s, home_share=0.8, publisher="dc"))]),
                ("100 nodes, 16 conns, all home (Kiraly's runs)",
                 [], [([], replace(s, n_nodes=100, home_share=1.0))])]
    if name == "proof":
        # leansim (kamilsa, 8c91059d): 3,713 hosts, 18.1 % supernodes at 1 Gbit/s, 81.9 % at 50/100
        # Mbit/s, 200,000-byte synthetic proofs, producers mostly supernodes. ONE proof here (leansim
        # sends 16 to 64 at once), N scaled down, no compression (a proof is not SSZ that snappy shrinks).
        s = replace(base, n_nodes=min(base.n_nodes, 1_000), peers=34, size=200_000, compress=1.0,
                    home_share=0.819, home_up=50e6, home_down=100e6, publisher="dc")
        return [("200 kB proofs, leansim's mix, dc producers", ["objs"],
                 [([str(m)], replace(s, objects=m)) for m in objects])]
    if name == "size":
        return [("object size", ["size"], [([size_label(s)], replace(base, size=s))
                                           for s in (MIB // 4, MIB, 4 * MIB)])]
    if name == "uplink":
        return [("uplink of home nodes", ["up"], [([f"{u / 1e6:g}M"], replace(base, home_up=u))
                                                   for u in (20e6, 10e6, 5e6)])]
    if name == "silent":
        return [("share of silent nodes", ["silent"], [([f"{f:.0%}"], replace(base, faulty_share=f))
                                                        for f in (0.0, 0.1, 0.2)])]
    if name == "conns":
        return [("connections per node", ["conns"], [([str(c)], replace(base, peers=c))
                                                      for c in (16, 32, 100)])]
    raise SystemExit(f"unknown part {name}")


def experiment(parts, base: CParams, seeds: int, arms, out_dir: Path | None, quick: bool,
               objects=(1, 4, 16)) -> None:
    for part in parts:
        started = time.perf_counter()
        out: list[str] = []
        csv_rows = []
        part_arms = tuple(arms) + (("woof",) if part == "proof" and "woof" not in arms else ())
        for title, keys, grid in scenario_grid(part, base, quick, objects):
            rows = []
            for labels, p in grid:
                res = run_avg(p, part_arms, seeds)
                for arm in part_arms:
                    rows.append((labels + [arm], res[arm]))
                    csv_rows.append((title, labels, arm, p, res[arm]))
            head = (f"# {part} / {title}\n# N={grid[0][1].n_nodes}, peers~{grid[0][1].peers}, "
                    f"D={grid[0][1].d}, seeds={base.seed}..{base.seed + seeds - 1}")
            if part == "proof":
                table(head + "  (s; MB/node)", keys + ["arm"], P_COLS, rows, out)
            elif keys:
                table(head + "  (s; MiB/node)", keys + ["arm"], S_COLS, rows, out)
            else:
                table(head + "  (times in s)", ["arm"], T_COLS, rows, out)
                table("# MiB per node (1st-s: MB, busiest home relay)", ["arm"], B_COLS, rows, out)
        footer = f"# wall time {time.perf_counter() - started:.0f} s"
        print(footer, flush=True)
        if out_dir:
            out_dir.mkdir(parents=True, exist_ok=True)
            stem = f"choice-{part}" + ("-quick" if quick else "")
            if part == "proof" and tuple(objects) != (1, 4, 16):
                stem += "-objs" + "-".join(map(str, objects))
            (out_dir / f"{stem}.txt").write_text("\n".join(out + [footer]) + "\n", encoding="utf-8")
            lines = ["scenario,label,arm,nodes,peers,size,objects,home_share,home_up,publisher,silent,"
                     + ",".join(k for k, _ in ALL_COLS)]
            for title, labels, arm, p, r in csv_rows:
                lines.append(",".join([f'"{title}"', "/".join(labels), arm, str(p.n_nodes), str(p.peers),
                                       str(p.size), str(p.objects), str(p.home_share), f"{p.home_up:g}",
                                       p.publisher, str(p.faulty_share)]
                                      + [repr(r[k]) for k, _ in ALL_COLS]))
            (out_dir / f"{stem}.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------------------- self-test
def rs_encode(data: list[list[int]], n: int) -> list[list[int]]:
    """Systematic Reed-Solomon over GF(2^8), polynomial 0x11d, evaluation points 0..n-1 (SEACAST
    Lite section 1): the k data pieces are the values at points 0..k-1 of the polynomial of degree < k
    through them; parity pieces are its values at points k..n-1."""
    k = len(data)
    return [list(d) for d in data] + [[gf_interp(list(range(k)), [d[b] for d in data], x)
                                       for b in range(len(data[0]))] for x in range(k, n)]


def gf_tables():
    exp, log = [0] * 512, [0] * 256
    x = 1
    for i in range(255):
        exp[i], log[x] = x, i
        x <<= 1
        if x & 0x100:
            x ^= 0x11d
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    return exp, log


GF_EXP, GF_LOG = gf_tables()


def gf_mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else GF_EXP[GF_LOG[a] + GF_LOG[b]]


def gf_div(a: int, b: int) -> int:
    return 0 if a == 0 else GF_EXP[(GF_LOG[a] - GF_LOG[b]) % 255]


def gf_interp(xs: list[int], ys: list[int], x: int) -> int:
    """Lagrange interpolation in GF(2^8): value at x of the polynomial through (xs, ys)."""
    total = 0
    for j, (xj, yj) in enumerate(zip(xs, ys)):
        num, den = 1, 1
        for m, xm in enumerate(xs):
            if m != j:
                num = gf_mul(num, x ^ xm)
                den = gf_mul(den, xj ^ xm)
        total ^= gf_mul(yj, gf_div(num, den))
    return total


def line_net(p: CParams) -> ChoiceNetwork:
    """3 home nodes in a line 0-1-2, one region, jitter 0: every link exactly 10 ms."""
    net = ChoiceNetwork.__new__(ChoiceNetwork)
    net.n, net.region, net.jitter = 3, [0, 0, 0], [0.0, 0.0, 0.0]
    net.is_home, net.up, net.down = [True] * 3, [p.home_up] * 3, [p.home_down] * 3
    net.delay_table = [[Network._delay_range(a, b) for b in gs.REGIONS] for a in gs.REGIONS]
    net.peers = net.mesh = [[1], [0, 2], [1]]
    net.mesh_set = [set(m) for m in net.mesh]
    return net


def line_run(arm: str, size: int, **kw) -> Sim:
    p = CParams(size=size, n_nodes=3, peers=2, home_share=1.0, compress=1.0, overhead=False, **kw)
    net = line_net(p)
    rng = random.Random(0)
    while True:                                          # the publisher is drawn at random; we want 0
        state = rng.getstate()
        sim = make_arm(arm, net, p, rng)
        if sim.pub == 0:
            return sim.run()
        rng.setstate(state)
        rng.random()


def selftest() -> None:
    lat = 0.010
    # 1. known answers on a 3-node line, 4 pieces of 25 kB, no header bytes, no compression
    tc = 25_000 * 8 / 20e6                                # one piece on a 20 Mbit/s uplink: 10 ms
    s = line_run("chunks-gossipsub", 100_000, eip_chunks=4)
    expect = 4 * tc + lat + tc + lat                      # node 1 relays piece i while i+1 arrives
    assert abs(s.t_have[2] - expect) < 1e-9, (s.t_have, expect)
    print(f"ok  chunks-gossipsub on a line: {s.t_have[2] * 1e3:.1f} ms = 5 x 10 ms upload + 2 x 10 ms")
    s = line_run("waggle-8411", 100_000, eip_chunks=4)
    expect = lat + 4 * tc + lat + tc + lat                # the builder waits for node 1's ChunkMetadata
    assert abs(s.t_have[2] - expect) < 1e-9, (s.t_have, expect)
    print(f"ok  waggle-8411 on a line: {s.t_have[2] * 1e3:.1f} ms = the same + 10 ms (tracking known)")

    # 2. Reed-Solomon over GF(2^8) as SEACAST Lite specifies it: any k of n pieces rebuild the data
    from itertools import combinations
    r = random.Random(5)
    k, n = 4, 8
    data = [[r.randrange(256) for _ in range(6)] for _ in range(k)]
    pieces = rs_encode(data, n)
    for keep in combinations(range(n), k):
        rebuilt = [[gf_interp(list(keep), [pieces[j][b] for j in keep], x) for b in range(6)] for x in range(k)]
        assert rebuilt == data, keep
    print(f"ok  Reed-Solomon GF(2^8), 0x11d: all {len(list(combinations(range(n), k)))} sets of {k} of {n} "
          f"pieces rebuild the data")

    # 2b. piece geometry against the numbers the sources give
    p = CParams(size=MIB)
    k, n, wire, head = piece_geometry(p, "seacast-lite")
    assert (k, n, wire - head) == (64, 128, 11_661), (k, n, wire, head)    # Lite: K=64, N=128, ~11,661 B
    k, n, wire, head = piece_geometry(replace(p, size=4 * MIB), "seacast-lite")
    assert (k, n, wire - head) == (256, 256, 16_384), (k, n, wire)       # plain above MAX_CHUNKS, uncompressed
    k, n, wire, head = piece_geometry(p, "waggle-8411")
    assert (k, n, wire - head) == (64, 64, 11_661), (k, n, wire)         # EIP-8411: 64 chunks
    k, n, wire, head = piece_geometry(replace(p, size=200_000, compress=1.0), "waggle-8411")
    assert wire - head == 3_125, wire                                     # WOOF: 64 pieces of 3,125 B
    print("ok  pieces: SEACAST 64+64 of 11,661 B at 1 MiB, plain and uncompressed at")
    print("    4 MiB; EIP-8411 64 chunks; 200 kB in 64 pieces of 3,125 B (WOOF)")

    # 3. every arm on a 300-node network: every honest node rebuilds, bytes conserved, useful = k pieces
    for faulty in (0.0, 0.1):
        p = CParams(size=MIB, n_nodes=300, peers=30, faulty_share=faulty, seed=11)
        rng = random.Random(p.seed)
        net = ChoiceNetwork(p, rng)
        state = rng.getstate()
        for arm in ARMS + ("woof",):
            rng.setstate(state)
            sim = make_arm(arm, net, p, rng).run()
            honest = [u for u in range(net.n) if not sim.faulty[u]]
            have = sim.have_times()
            assert all(have[u] < INF for u in honest), f"{arm}: an honest node never rebuilt ({faulty:.0%} silent)"
            assert sum(sim.up_bytes) == sum(sim.down_bytes), f"{arm}: bytes sent != bytes received"
            assert all(sim.up_bytes[u] == 0 for u in range(net.n) if sim.faulty[u]), f"{arm}: a silent node sent"
            assert max(sim.up_first) > 0 and all(sim.up_first[u] <= sim.up_bytes[u] + 1e-6 for u in range(net.n)), \
                f"{arm}: first-second upload not recorded"
            if isinstance(sim, PieceArm):
                waste = sim.waste_bytes()
                sig = getattr(sim, "sig_sent", [0] * net.n)
                for u in honest:
                    if u != sim.pub:
                        useful = sim.down_bytes[u] - waste[u] - sig[u]
                        assert useful == sim.k * sim.wire, f"{arm}: node {u} useful {useful} != k pieces"
                c = sim.checks
                assert c["resent"] == 0, f"{arm}: a chunk sent twice to one peer"
                if arm in ("waggle-8411", "woof"):
                    assert c["max_out"] <= p.max_requests_per_peer, f"waggle: {c['max_out']} requests outstanding to one peer"
                    assert c["push_after_phase"] == 0 and c["early_request"] == 0, f"waggle: {c}"
                    assert all(n <= sim.maxpush[v] for v in range(net.n) for n in sim.push_count[v].values())
                if arm == "seacast-lite":
                    assert c["double_ask"] == 0, "seacast: a second ask for a chunk inside IWANT_WINDOW"
                    assert c["ask_outstanding"] == 0, "seacast: a second ask of a peer while one is outstanding"
                    assert c["max_inflight_over"] <= 0, "seacast: more chunks in flight than the window"
                    assert c["max_pushes_over"] == 0, "seacast: more pushes than the push budget"
                    assert sim.penalties == 0, "seacast: an honest node was penalised"
        print(f"ok  seven arms, 300 nodes, {faulty:.0%} silent: every honest node rebuilds,")
        print("    sent = received, silent nodes send nothing")
    print("ok  new arms: useful bytes = k pieces per node, no chunk twice to a peer;")
    print("    waggle: <= 1 request per peer, no push after PUSH_PHASE, no request")
    print("    within REQUEST_DELAY, pushes per peer <= the limit; seacast: one ask")
    print("    per chunk per IWANT_WINDOW, none to a peer with one outstanding,")
    print("    in flight <= W, pushes <= R")

    # 4. determinism
    p = CParams(size=MIB, n_nodes=200, peers=30, seed=3)
    arms7 = ARMS + ("woof",)
    assert run_seed(p, arms7, 3) == run_seed(p, arms7, 3), "not deterministic"
    print("ok  same seed, same numbers, for all seven arms")

    # 5. several objects at once: MultiRun with one object is Sim.run; with four, links are shared
    p = CParams(size=200_000, compress=1.0, n_nodes=200, peers=20, seed=5)
    rng = random.Random(p.seed)
    net = ChoiceNetwork(p, rng)
    state = rng.getstate()
    for arm in arms7:
        rng.setstate(state)
        s = make_arm(arm, net, p, rng).run()
        single = summarize([s])
        rng.setstate(state)
        multi = summarize(run_arm(arm, net, p, rng, [s.pub]))
        assert single == multi, f"{arm}: MultiRun with one object differs from Sim.run"
    print("ok  MultiRun with one object gives exactly Sim.run's numbers, all arms")
    pubs = publishers(net, p, 5, 4)
    for arm in arms7:
        rng.setstate(state)
        sims = run_arm(arm, net, replace(p, objects=4), rng, pubs)
        assert sorted(s.pub for s in sims) == sorted(pubs), arm
        for s in sims:
            assert all(t < INF for t in s.have_times()), f"{arm}: a node lacks an object"
            assert sum(s.up_bytes) == sum(s.down_bytes), f"{arm}: bytes sent != received"
            if isinstance(s, PieceArm):
                sig = getattr(s, "sig_sent", [0] * net.n)
                w = s.waste_bytes()
                assert all(s.down_bytes[u] - w[u] - sig[u] == s.k * s.wire
                           for u in range(net.n) if u != s.pub), f"{arm}: useful bytes per object"
        busy_until = max(e for s in sims for e in [s.now])
        for u in range(net.n):                       # one upload link per node, shared by the objects
            assert sum(s.up_bytes[u] for s in sims) * 8 / net.up[u] <= busy_until + 1e-9, arm
        if arm == "woof":
            for s in sims:
                assert all(s.sig_sent[u] <= len(net.peers[u]) * p.woof_header for u in range(net.n))
                assert s.checks["early_request"] == 0, "woof: a request within REQUEST_DELAY of tracking"
    print("ok  four objects from four publishers: every node rebuilds each,")
    print("    sent = received, useful bytes = k pieces per object, uploads fit one")
    print("    link per node; woof: header at most once per peer, no request within")
    print("    REQUEST_DELAY after tracking starts")


# ------------------------------------------------------------------------------------------- main
def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("experiment", nargs="?", default="choice", choices=["choice", "single"])
    ap.add_argument("--part", default=",".join(SCENARIOS), help="parts of 'choice': " + ",".join(SCENARIOS))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--quick", action="store_true", help="N = 500 instead of 2,000, 2 seeds")
    ap.add_argument("--nodes", type=int)
    ap.add_argument("--seeds", type=int)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--size", default="1MiB")
    ap.add_argument("--peers", type=int, default=100)
    ap.add_argument("--home-share", type=float, default=0.5)
    ap.add_argument("--home-up", type=float, default=20, help="Mbit/s")
    ap.add_argument("--publisher", choices=["home", "dc"], default="home")
    ap.add_argument("--faulty", type=float, default=0.0)
    ap.add_argument("--compress", type=float, default=SNAPPY_RATIO)
    ap.add_argument("--no-overhead", action="store_true")
    ap.add_argument("--objects", default="1,4,16", help="proof part: objects published at once")
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        t0 = time.perf_counter()
        try:
            selftest()
        except AssertionError as e:
            raise SystemExit(f"SELFTEST FAILED: {e}")
        print(f"all choice self-tests passed in {time.perf_counter() - t0:.1f} s")
        return
    size = a.size.lower()
    size = int(float(size[:-3]) * MIB) if size.endswith("mib") else int(float(size))
    n = a.nodes or (500 if a.quick else 2_000)
    base = CParams(size=size, n_nodes=n, peers=a.peers, home_share=a.home_share, home_up=a.home_up * 1e6,
                   publisher=a.publisher, faulty_share=a.faulty, compress=a.compress,
                   overhead=not a.no_overhead, seed=a.seed)
    arms = tuple(a.arms.split(","))
    seeds = a.seeds or (2 if a.quick else 5)
    if a.experiment == "single":
        res = run_avg(base, arms, seeds)
        out: list[str] = []
        rows = [([arm], res[arm]) for arm in arms]
        table(f"# single: N={n}, peers~{a.peers}, {size_label(size)}, seeds={a.seed}..{a.seed + seeds - 1}",
              ["arm"], T_COLS, rows, out)
        table("# bytes", ["arm"], B_COLS, rows, out)
        return
    out_dir = None if a.no_save else Path(__file__).resolve().parent / "results"
    experiment(a.part.split(","), base, seeds, arms, out_dir, a.quick,
               tuple(int(x) for x in a.objects.split(",")))


if __name__ == "__main__":
    main()

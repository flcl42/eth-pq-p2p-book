#!/usr/bin/env python3
"""
gossip_sim.py - how does ONE message spread through a peer-to-peer network?

A small discrete-event simulator (one event queue, timestamps in seconds) that compares seven ways
of broadcasting a single message, from a 1 kB attestation to a 2 MB block:

  flood           full copy to every peer on first receipt
  mesh            gossipsub eager push to D mesh peers + lazy IHAVE/IWANT gossip at heartbeats
  mesh+idontwant  as mesh, plus gossipsub v1.2 IDONTWANT for messages above 1 kB
  announce-pull   announce to mesh peers, receiver pulls the body from the first announcer
  sqrt-push       full copy to sqrt(#peers) peers, announce to the rest (execution-layer tx rule)
  rs-chunks       Reed-Solomon chunks (k data + k parity) relayed over the mesh, ethp2p-style
  rlnc            random linear network coding over the mesh, ethp2p-style, with real rank tracking

THE MODEL (every simplification is deliberate; see README "Model" and "Limits")
- Nodes sit in 4 regions (NA 35 %, EU 45 %, AS 15 %, OC 5 %). One-way link delay comes from a fixed
  region table (same region 10-30 ms, neighbouring regions 40-80 ms, far regions 120-200 ms); inside the
  range, delay = lo + (hi-lo) * (j_u + j_v)/2 with a per-node "distance from backbone" j in [0, 1).
- Each node opens ~100 random bidirectional connections. Home nodes: 20 Mbit/s up, 100 Mbit/s down.
  Data-centre nodes: 1 Gbit/s both ways. No packet loss, no congestion outside the end hosts.
- Each node has ONE upload link and sends one transmission at a time (store-and-forward). A transfer
  of B bytes holds the sender's link for B*8/up seconds. The receiver's download link is a second
  bottleneck: it receives at most `down` bit/s, transfers that overlap are serialised.
- A transmission that has started is never aborted; a queued one can be cancelled (IDONTWANT,
  completion signal). Control messages (IHAVE, IWANT, IDONTWANT, ANNOUNCE, REQUEST, BITMAP,
  COMPLETE) are tiny: they cost one link delay, are counted, but use no bandwidth.
- Full-message strategies validate before forwarding (default 2 ms below 50 kB, 20 ms above).
  Coded strategies verify each chunk for free (a hash check) and pay the same delay once, to decode
  and validate, after which the node "has the message"; relays forward chunks before decoding.
- Faulty nodes (optional) accept everything and send nothing: no data, no control messages.
- The publisher is a home node by default (option --publisher dc).
All random choices come from --seed; same command, same output.
"""
from __future__ import annotations

import argparse
import heapq
import math
import random
import sys
import time
from collections import deque
from dataclasses import dataclass, replace
from pathlib import Path

try:
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("gossip_sim.py needs numpy (pip install numpy)")

INF = float("inf")
KB, MB = 1_000, 1_000_000
HOME_UP, HOME_DOWN, DC_BW = 20e6, 100e6, 1e9  # bit/s
REGIONS = ("NA", "EU", "AS", "OC")
REGION_WEIGHTS = (0.35, 0.45, 0.15, 0.05)
NEIGHBOURS = {frozenset(p) for p in (("NA", "EU"), ("EU", "AS"), ("AS", "OC"))}
IWANT_FOLLOWUP = 3.0  # s, gossipsub default before an IWANT is retried with another peer
STRATEGIES = ("flood", "mesh", "mesh+idontwant", "announce-pull", "sqrt-push", "rs-chunks", "rlnc")
SIZES = (1 * KB, 100 * KB, 1 * MB, 2 * MB)


@dataclass(frozen=True)
class Params:
    strategy: str = "mesh"
    size: int = 100 * KB          # bytes
    n_nodes: int = 10_000
    peers: int = 100              # target mean number of connections
    home_share: float = 0.5       # share of home nodes, the rest are data-centre nodes
    publisher: str = "home"       # bandwidth class of the publisher
    d: int = 8                    # mesh degree (gossipsub D); bounds d_lo..d_hi
    d_lo: int = 6
    d_hi: int = 12
    heartbeat: float = 0.7        # s
    d_lazy: int = 6               # min IHAVE targets per heartbeat
    gossip_factor: float = 0.25   # share of non-mesh peers that get IHAVE
    history_gossip: int = 3       # heartbeats during which a message is advertised
    idontwant_threshold: int = 1 * KB
    pull_timeout: float = 1.0     # s, announce-pull / sqrt-push retry from another announcer
    k: int = 16                   # data chunks (ethp2p RS DataShards default 16)
    forward_multiplier: int = 4   # ethp2p ForwardMultiplier
    bitmap_threshold: float = 0.5  # ethp2p RS BitmapThreshold (share of n held)
    field_prime: int = 65521      # RLNC coefficient field GF(q)
    window: int = 1               # coded: chunks in flight per (sender, peer) until they arrive
    validation: float | None = None  # s; None = 2 ms below 50 kB, 20 ms otherwise
    faulty_share: float = 0.0
    seed: int = 1

    def validation_delay(self) -> float:
        if self.validation is not None:
            return self.validation
        return 0.002 if self.size < 50 * KB else 0.020


# ----------------------------------------------------------------------------------------- network
class Network:
    """Regions, bandwidth classes, a random peer graph and a gossipsub-like mesh."""

    def __init__(self, p: Params, rng: random.Random):
        n = self.n = p.n_nodes
        self.region = rng.choices(range(len(REGIONS)), REGION_WEIGHTS, k=n)
        self.jitter = [rng.random() for _ in range(n)]
        self.is_home = [rng.random() < p.home_share for _ in range(n)]
        self.up = [HOME_UP if h else DC_BW for h in self.is_home]
        self.down = [HOME_DOWN if h else DC_BW for h in self.is_home]
        self.delay_table = [[self._delay_range(a, b) for b in REGIONS] for a in REGIONS]
        self.peers = self._random_graph(n, p.peers, rng)
        self.mesh = self._build_mesh(p, rng)

    @staticmethod
    def _delay_range(a: str, b: str) -> tuple[float, float]:
        if a == b:
            return 0.010, 0.020          # (low, span) -> 10-30 ms
        if frozenset((a, b)) in NEIGHBOURS:
            return 0.040, 0.040          # 40-80 ms
        return 0.120, 0.080              # 120-200 ms

    def latency(self, u: int, v: int) -> float:
        lo, span = self.delay_table[self.region[u]][self.region[v]]
        return lo + span * (self.jitter[u] + self.jitter[v]) / 2

    @staticmethod
    def _random_graph(n: int, mean_degree: int, rng: random.Random) -> list[list[int]]:
        """Each node dials mean_degree/2 random others; links are bidirectional."""
        adj: list[set[int]] = [set() for _ in range(n)]
        dials = min(mean_degree // 2, n - 1)
        for u in range(n):
            for v in rng.sample(range(n - 1), dials):
                v += v >= u                          # skip self
                adj[u].add(v)
                adj[v].add(u)
        return [sorted(s) for s in adj]

    def _build_mesh(self, p: Params, rng: random.Random) -> list[list[int]]:
        """GRAFT random peers until each node has D mesh links; a peer accepts while below d_hi."""
        mesh: list[set[int]] = [set() for _ in range(self.n)]
        order = list(range(self.n))
        rng.shuffle(order)
        for u in order:
            cand = [v for v in self.peers[u] if v not in mesh[u]]
            rng.shuffle(cand)
            for v in cand:
                if len(mesh[u]) >= p.d:
                    break
                if len(mesh[v]) < p.d_hi:
                    mesh[u].add(v)
                    mesh[v].add(u)
        return [sorted(s) for s in mesh]


# ------------------------------------------------------------------------------------ simulator core
class Sim:
    """Event queue, upload/download links, control messages and bookkeeping shared by all strategies."""

    def __init__(self, net: Network, p: Params, rng: random.Random):
        self.net, self.p, self.rng = net, p, rng
        n = net.n
        self.now = 0.0
        self.events: list = []
        self.seq = 0
        self.busy = [False] * n
        self.dl_free = [0.0] * n
        self.up_bytes = [0] * n
        self.down_bytes = [0] * n
        self.dup_bytes = [0] * n
        self.t_full = [INF] * n            # when the node has (validated / decoded) the full message
        self.ctrl = 0
        self.val = p.validation_delay()
        homes = [u for u in range(n) if net.is_home[u] == (p.publisher == "home")] or list(range(n))
        self.pub = rng.choice(homes)
        others = [u for u in range(n) if u != self.pub]
        bad = set(rng.sample(others, int(p.faulty_share * n)))
        self.faulty = [u in bad for u in range(n)]

    def at(self, t: float, fn, *args) -> None:
        heapq.heappush(self.events, (t, self.seq, fn, args))
        self.seq += 1

    def run(self, t_max: float = 3600.0) -> "Sim":
        while self.events:
            t, _, fn, args = heapq.heappop(self.events)
            if t > t_max:
                break
            self.now = t
            fn(*args)
        return self

    # --- links
    def kick(self, u: int) -> None:
        """Wake an idle upload link."""
        if not self.busy[u] and not self.faulty[u]:
            self.start_next(u)

    def start_next(self, u: int) -> None:
        item = self.next_send(u)
        if item is None:
            self.busy[u] = False
            return
        v, payload, nbytes = item
        self.busy[u] = True
        lat = self.net.latency(u, v)
        t_up = self.now + nbytes * 8 / self.net.up[u]
        self.dl_free[v] = max(self.dl_free[v], self.now + lat) + nbytes * 8 / self.net.down[v]
        self.up_bytes[u] += nbytes
        self.at(t_up, self.start_next, u)                        # link free again
        self.at(max(t_up + lat, self.dl_free[v]), self.receive, v, u, payload, nbytes)

    def receive(self, v: int, frm: int, payload, nbytes: int) -> None:
        self.down_bytes[v] += nbytes
        self.on_data(v, frm, payload, nbytes)

    def send_ctrl(self, u: int, v: int, kind: str, data=None) -> None:
        if self.faulty[u]:
            return
        self.ctrl += 1
        self.at(self.now + self.net.latency(u, v), self.on_ctrl, v, u, kind, data)

    def deliver(self, u: int) -> None:
        assert self.t_full[u] == INF, f"node {u} got a second first delivery"
        self.t_full[u] = self.now

    # --- implemented by strategies
    def next_send(self, u: int):
        raise NotImplementedError

    def on_data(self, v: int, frm: int, payload, nbytes: int) -> None:
        raise NotImplementedError

    def on_ctrl(self, v: int, frm: int, kind: str, data) -> None:
        raise NotImplementedError


# ------------------------------------------------------------------------- full-message strategies
class FullMessageSim(Sim):
    """flood, mesh, mesh+idontwant, announce-pull, sqrt-push: the unit of transfer is the whole message."""

    def __init__(self, net: Network, p: Params, rng: random.Random):
        super().__init__(net, p, rng)
        n = net.n
        self.is_mesh = p.strategy in ("mesh", "mesh+idontwant")
        self.copies = [0] * n
        self.got_from: list[set[int]] = [set() for _ in range(n)]
        self.queue = [deque() for _ in range(n)]
        self.dontwant: list[set[int]] = [set() for _ in range(n)]
        self.announcers: dict[int, list[int]] = {}
        self.asked: dict[int, set[int]] = {}
        self.pending: dict[int, int] = {}       # node -> announcer it is waiting for
        self.gossip_left = [0] * n
        self.phase = [rng.random() * p.heartbeat for _ in range(n)]
        self.cancelled = 0
        self.copies[self.pub] = 1
        self.at(0.0, self.on_validated, self.pub)

    def on_data(self, v, frm, payload, nbytes):
        self.got_from[v].add(frm)
        self.copies[v] += 1
        if self.copies[v] > 1:
            self.dup_bytes[v] += nbytes
            return
        if self.p.strategy == "mesh+idontwant" and nbytes > self.p.idontwant_threshold:
            for m in self.net.mesh[v]:
                if m not in self.got_from[v]:
                    self.send_ctrl(v, m, "IDONTWANT")
        self.at(self.now + self.val, self.on_validated, v)

    def on_validated(self, v):
        self.deliver(v)
        if self.faulty[v]:
            return
        s, fresh = self.p.strategy, lambda xs: [x for x in xs if x not in self.got_from[v]]
        if s == "flood":
            push, announce = fresh(self.net.peers[v]), []
        elif self.is_mesh:
            push, announce = fresh(self.net.mesh[v]), []
            self.gossip_left[v] = self.p.history_gossip
            hb = self.p.heartbeat
            nxt = self.phase[v] + math.ceil((self.now - self.phase[v]) / hb) * hb
            self.at(nxt if nxt > self.now else nxt + hb, self.heartbeat, v)
        elif s == "announce-pull":
            push, announce = [], fresh(self.net.mesh[v])
        else:  # sqrt-push
            others = fresh(self.net.peers[v])
            self.rng.shuffle(others)
            n_push = round(math.sqrt(len(self.net.peers[v])))
            push, announce = others[:n_push], others[n_push:]
        self.queue[v].extend(push)
        for a in announce:
            self.send_ctrl(v, a, "ANNOUNCE")
        self.kick(v)

    def heartbeat(self, u):
        """Lazy path: advertise the message id to a few non-mesh peers (gossipsub IHAVE)."""
        self.gossip_left[u] -= 1
        mesh = set(self.net.mesh[u])
        nonmesh = [x for x in self.net.peers[u] if x not in mesh]
        m = min(len(nonmesh), max(self.p.d_lazy, int(self.p.gossip_factor * len(nonmesh))))
        for x in self.rng.sample(nonmesh, m):
            self.send_ctrl(u, x, "IHAVE")
        if self.gossip_left[u] > 0:
            self.at(self.now + self.p.heartbeat, self.heartbeat, u)

    def next_send(self, u):
        q = self.queue[u]
        while q:
            v = q.popleft()
            if v in self.dontwant[u]:       # IDONTWANT arrived before we started this send
                self.cancelled += 1
                continue
            return v, "msg", self.p.size
        return None

    def on_ctrl(self, v, frm, kind, data):
        if kind == "IDONTWANT":
            self.dontwant[v].add(frm)
        elif kind in ("IHAVE", "ANNOUNCE"):
            if kind == "ANNOUNCE":                  # devp2p-style: an announcer is known to hold it
                self.got_from[v].add(frm)
            if self.copies[v] or self.faulty[v]:
                return
            self.announcers.setdefault(v, []).append(frm)
            if v not in self.pending:
                self.request(v, frm)
        else:  # IWANT / REQUEST: serve the full message
            self.queue[v].append(frm)
            self.kick(v)

    def request(self, v, frm):
        self.asked.setdefault(v, set()).add(frm)
        self.pending[v] = frm
        self.send_ctrl(v, frm, "IWANT" if self.is_mesh else "REQUEST")
        wait = IWANT_FOLLOWUP if self.is_mesh else self.p.pull_timeout
        self.at(self.now + wait, self.on_timeout, v, frm)

    def on_timeout(self, v, frm):
        if self.copies[v] or self.pending.get(v) != frm:
            return
        del self.pending[v]
        for a in self.announcers[v]:
            if a not in self.asked[v]:
                self.request(v, a)
                return


# ------------------------------------------------------------------------------- coded strategies
CONSUMING, DECODING, RECONSTRUCTED = 0, 1, 2   # ethp2p session stages


class CodedSim(Sim):
    """Chunked broadcast over the mesh in the style of ethp2p (spec 002): one chunk at a time per
    link, peers served round-robin, a peer that signalled completion gets nothing more."""

    def __init__(self, net: Network, p: Params, rng: random.Random):
        super().__init__(net, p, rng)
        n = net.n
        self.k = p.k
        self.chunk = math.ceil(p.size / p.k)
        self.stage = [CONSUMING] * n
        self.known_complete: list[set[int]] = [set() for _ in range(n)]
        self.rr = [0] * n
        self.inflight: list[dict[int, int]] = [{} for _ in range(n)]
        self.late_bytes = [0] * n                  # chunks that arrived after the node was complete
        self.stage[self.pub] = RECONSTRUCTED
        for m in net.mesh[self.pub]:               # the origin's first routing update says "I have all"
            self.known_complete[m].add(self.pub)
        self.at(0.0, self.deliver, self.pub)
        self.at(0.0, self.kick, self.pub)

    def next_send(self, u):
        mesh = self.net.mesh[u]
        for i in range(len(mesh)):
            j = (self.rr[u] + i) % len(mesh)
            peer = mesh[j]
            if peer in self.known_complete[u] or self.inflight[u].get(peer, 0) >= self.p.window:
                continue
            payload = self.pick(u, peer)
            if payload is not None:
                self.rr[u] = j + 1
                self.inflight[u][peer] = self.inflight[u].get(peer, 0) + 1
                return peer, payload, self.chunk
        return None

    def on_data(self, v, frm, payload, nbytes):
        self.inflight[frm][v] -= 1                 # flow-control credit returns to the sender
        self.kick(frm)
        if self.stage[v] != CONSUMING:
            self.late_bytes[v] += nbytes
        if self.stage[v] != CONSUMING or not self.take(v, frm, payload):
            self.dup_bytes[v] += nbytes            # redundant / non-innovative / after completion
            return
        if self.complete(v):
            self.stage[v] = DECODING
            for m in self.net.mesh[v]:             # ethp2p: reset session streams with `Reconstructed`
                self.send_ctrl(v, m, "COMPLETE")
            self.at(self.now + self.val, self.on_reconstructed, v)
        self.kick(v)

    def on_reconstructed(self, v):
        self.stage[v] = RECONSTRUCTED
        self.deliver(v)
        self.rebuild(v)
        self.kick(v)

    def on_ctrl(self, v, frm, kind, data):
        if kind == "COMPLETE":
            self.known_complete[v].add(frm)
        elif kind == "BITMAP":
            self.known[v][frm] = self.known[v].get(frm, 0) | data

    def pick(self, u, peer):
        raise NotImplementedError

    def take(self, v, frm, payload) -> bool:
        raise NotImplementedError

    def complete(self, v) -> bool:
        raise NotImplementedError

    def rebuild(self, v) -> None:
        pass


class RSSim(CodedSim):
    """Reed-Solomon, n = 2k shards; any k distinct shards rebuild all n. Shard indices only.
    Dispatch follows ethp2p spec 003: least-allocated shard first, ties by a per-relay random
    priority, at most ForwardMultiplier sends per shard per relay, havelist bitmaps once a node
    holds BitmapThreshold of n shards."""

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng)
        self.n_sh = 2 * self.k
        self.full_mask = (1 << self.n_sh) - 1
        self.held = [0] * net.n
        self.nheld = [0] * net.n
        self.known: list[dict[int, int]] = [{} for _ in range(net.n)]   # what u believes peer holds
        self.planner: dict[int, tuple[list[int], list[int], list[int]]] = {}
        self.held[self.pub], self.nheld[self.pub] = self.full_mask, self.n_sh

    def _planner(self, u):
        if u not in self.planner:
            prio = list(range(self.n_sh))
            self.rng.shuffle(prio)
            self.planner[u] = ([0] * self.n_sh, [0] * self.n_sh, prio)   # alloc, forwarded, priority
        return self.planner[u]

    def pick(self, u, peer):
        cand = self.held[u] & ~self.known[u].get(peer, 0)
        if not cand:
            return None
        alloc, fwd, prio = self._planner(u)
        limit = INF if u == self.pub else self.p.forward_multiplier
        best, best_key = None, None
        while cand:
            low = cand & -cand
            i = low.bit_length() - 1
            cand ^= low
            if fwd[i] < limit and (best is None or (alloc[i], prio[i]) < best_key):
                best, best_key = i, (alloc[i], prio[i])
        if best is None:
            return None
        alloc[best] += 1
        fwd[best] += 1
        self.known[u][peer] = self.known[u].get(peer, 0) | (1 << best)   # optimistic mark
        return best

    def take(self, v, frm, i):
        bit = 1 << i
        self.known[v][frm] = self.known[v].get(frm, 0) | bit             # the sender holds it
        if self.held[v] & bit:
            return False
        self.held[v] |= bit
        self.nheld[v] += 1
        if self.k > self.nheld[v] >= self.p.bitmap_threshold * self.n_sh:
            for m in self.net.mesh[v]:
                self.send_ctrl(v, m, "BITMAP", self.held[v])
        return True

    def complete(self, v):
        return self.nheld[v] >= self.k

    def rebuild(self, v):
        self.held[v], self.nheld[v] = self.full_mask, self.n_sh            # decoded: all n shards


class RLNCSim(CodedSim):
    """Random linear network coding, one generation of k chunks, coefficients in GF(q).
    Each node keeps its received coefficient vectors in reduced row-echelon form, so innovation is
    exact (no probability model). Dispatch follows ethp2p spec 004: relays always recode, a forward
    budget of ForwardMultiplier per innovative chunk (decoded nodes are exempt), and the interaction
    bound sent+received(peer) < own rank."""

    def __init__(self, net, p, rng):
        super().__init__(net, p, rng)
        self.q = p.field_prime
        self.np_rng = np.random.default_rng(p.seed)
        self.identity = np.eye(self.k, dtype=np.int64)
        self.basis: dict[int, np.ndarray] = {self.pub: self.identity}
        self.pivots: dict[int, list[int]] = {}
        self.rank = [0] * net.n
        self.rank[self.pub] = self.k
        self.budget = [0] * net.n
        self.sent: list[dict[int, int]] = [{} for _ in range(net.n)]
        self.recv: list[dict[int, int]] = [{} for _ in range(net.n)]
        self.origin_sent = 0

    def pick(self, u, peer):
        r = self.rank[u]
        origin, decoded = u == self.pub, self.stage[u] == RECONSTRUCTED
        if r == 0 or (not decoded and self.budget[u] <= 0):
            return None
        if self.sent[u].get(peer, 0) + self.recv[u].get(peer, 0) >= r:   # interaction bound
            return None
        if origin and self.origin_sent < self.k:                          # systematic chunks first
            vec = np.zeros(self.k, dtype=np.int64)
            vec[self.origin_sent] = 1
            self.origin_sent += 1
        else:                                                             # fresh combination
            coeffs = self.np_rng.integers(0, self.q, size=r)
            vec = coeffs @ self.basis[u][:r] % self.q
        if not decoded:
            self.budget[u] -= 1
        self.sent[u][peer] = self.sent[u].get(peer, 0) + 1
        return vec

    def take(self, v, frm, vec):
        self.recv[v][frm] = self.recv[v].get(frm, 0) + 1
        if not self.insert(v, vec):
            return False
        self.budget[v] += self.p.forward_multiplier
        if self.rank[v] < self.k and not self.faulty[v]:
            self.ctrl += len(self.net.mesh[v])     # HaveList (rank) update to every session peer; counted only
        return True

    def insert(self, v, vec) -> bool:
        """Gauss-Jordan step in GF(q). Returns True if vec raised the rank (was innovative)."""
        q, r = self.q, self.rank[v]
        if r == 0:
            self.basis[v] = np.zeros((self.k, self.k), dtype=np.int64)
            self.pivots[v] = []
        B, piv = self.basis[v], self.pivots[v]
        if r:
            vec = (vec - vec[piv] @ B[:r]) % q
        nz = np.flatnonzero(vec)
        if nz.size == 0:
            return False
        j = int(nz[0])
        vec = vec * pow(int(vec[j]), q - 2, q) % q
        if r:
            B[:r] = (B[:r] - np.outer(B[:r, j], vec)) % q
        B[r] = vec
        piv.append(j)
        self.rank[v] = r + 1
        if r + 1 == self.k:                          # full rank: RREF is the identity
            self.basis[v] = self.identity
            del self.pivots[v]
        return True

    def complete(self, v):
        return self.rank[v] >= self.k


def make_sim(p: Params) -> Sim:
    rng = random.Random(p.seed)
    net = Network(p, rng)
    cls = {"rs-chunks": RSSim, "rlnc": RLNCSim}.get(p.strategy, FullMessageSim)
    return cls(net, p, rng)


# --------------------------------------------------------------------------------------- metrics
def quantile(sorted_vals: list[float], q: float) -> float:
    """Smallest value v such that a share >= q of the population is <= v (inf if never reached)."""
    return sorted_vals[max(0, math.ceil(q * len(sorted_vals)) - 1)]


def summarize(sim: Sim) -> dict:
    p, n = sim.p, sim.net.n
    honest = [u for u in range(n) if not sim.faulty[u]]
    times = sorted(sim.t_full[u] for u in honest)
    dups = sorted(sim.dup_bytes[u] / p.size for u in honest)
    return {
        "t50": quantile(times, 0.50), "t95": quantile(times, 0.95),
        "t99": quantile(times, 0.99), "t100": times[-1],
        "reach": sum(t < INF for t in times) / len(times),
        "dup_mean": sum(dups) / len(dups), "dup_p95": quantile(dups, 0.95),
        "amp": sum(sim.up_bytes) / (n * p.size),
        "ctrl": sim.ctrl / n,
        "late": sum(getattr(sim, "late_bytes", [0])) / max(1, sum(sim.dup_bytes)),
    }


def run_avg(p: Params, seeds: int) -> dict:
    """Average of summarize() over seeds p.seed .. p.seed+seeds-1 (inf stays inf)."""
    rows = [summarize(make_sim(replace(p, seed=p.seed + s)).run()) for s in range(seeds)]
    avg = {key: sum(r[key] for r in rows) / len(rows) for key in rows[0]}
    avg["t50_sd"] = float(np.std([r["t50"] for r in rows])) if avg["t50"] < INF else INF
    return avg


# ------------------------------------------------------------------------------------- reporting
COLS = [("t50", "t50 s"), ("t50_sd", "+-sd"), ("t95", "t95 s"), ("t99", "t99 s"), ("t100", "t100 s"), ("reach", "reach%"),
        ("dup_mean", "dup mean"), ("dup_p95", "dup p95"), ("amp", "amplif"), ("ctrl", "ctrl/node"),
        ("late", "late%")]


def fmt(key: str, v: float) -> str:
    if v == INF:
        return "never"
    if key in ("reach", "late"):
        return f"{100 * v:.1f}"
    if key == "ctrl":
        return f"{v:.0f}"
    return f"{v:.3f}" if key.startswith("t") else f"{v:.2f}"


def size_label(b: int) -> str:
    return f"{b // MB}MB" if b >= MB else f"{b // KB}kB"


def print_table(title: str, keys: list[tuple[str, str]], rows: list[tuple[list[str], dict]], out) -> None:
    header = [h for _, h in keys] + [h for _, h in COLS]
    body = [labels + [fmt(k, r[k]) for k, _ in COLS] for labels, r in rows]
    widths = [max(len(x) for x in col) for col in zip(header, *body)]
    lines = [title, "  ".join(h.rjust(w) for h, w in zip(header, widths))]
    lines += ["  ".join(c.rjust(w) for c, w in zip(row, widths)) for row in body]
    text = "\n".join(lines)
    print(text, flush=True)
    out.append(text)


def write_csv(path: Path, keys: list[tuple[str, str]], rows) -> None:
    lines = [",".join([k for k, _ in keys] + [k for k, _ in COLS])]
    lines += [",".join(labels + [repr(r[k]) for k, _ in COLS]) for labels, r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_size(text: str) -> int:
    t = text.strip().lower()
    for unit, mult in (("mb", MB), ("kb", KB)):
        if t.endswith(unit):
            return int(float(t[:-2]) * mult)
    return int(t)


def experiment(name: str, base: Params, seeds: int, out_dir: Path | None, sizes: tuple[int, ...] = SIZES) -> None:
    """Run one named sweep, print an aligned table, save .txt and .csv under results/."""
    if name == "compare":
        keys = [("size", "size"), ("strategy", "strategy")]
        grid = [([size_label(s), st], replace(base, size=s, strategy=st)) for s in sizes for st in STRATEGIES]
    elif name == "faulty":
        keys = [("size", "size"), ("strategy", "strategy")]
        grid = [([size_label(s), st], replace(base, size=s, strategy=st, faulty_share=0.2))
                for s in sizes for st in STRATEGIES]
    elif name == "sweep-d":
        keys = [("size", "size"), ("D", "D")]
        grid = [([size_label(s), str(d)], replace(base, size=s, strategy="mesh", d=d, d_lo=max(1, d - 2),
                                                  d_hi=max(d, round(1.5 * d))))
                for s in (100 * KB, 2 * MB) for d in (4, 6, 8, 12)]
    elif name == "sweep-k":
        keys = [("size", "size"), ("strategy", "strategy"), ("k", "k")]
        grid = [([size_label(s), st, str(k)], replace(base, size=s, strategy=st, k=k))
                for s in (100 * KB, 2 * MB) for st in ("rs-chunks", "rlnc") for k in (8, 16, 32, 64)]
    elif name == "sweep-home":
        keys = [("size", "size"), ("home", "home%"), ("strategy", "strategy")]
        grid = [([size_label(2 * MB), f"{100 * h:.0f}", st], replace(base, size=2 * MB, home_share=h, strategy=st))
                for h in (0.0, 0.5, 0.8, 1.0) for st in ("mesh", "mesh+idontwant", "rs-chunks", "rlnc")]
    elif name == "sweep-window":
        keys = [("size", "size"), ("strategy", "strategy"), ("window", "window")]
        grid = [([size_label(s), st, str(w)], replace(base, size=s, strategy=st, window=w))
                for s in (100 * KB, 2 * MB) for st in ("rs-chunks", "rlnc") for w in (1, 4, 64)]
    elif name == "single":
        keys = [("size", "size"), ("strategy", "strategy")]
        grid = [([size_label(base.size), base.strategy], base)]
    else:
        raise SystemExit(f"unknown experiment {name}")
    started = time.perf_counter()
    rows = [(labels, run_avg(p, seeds)) for labels, p in grid]
    elapsed = time.perf_counter() - started
    title = (f"# {name}: N={base.n_nodes}, peers~{base.peers}, D={base.d}, k={base.k}, home={base.home_share:.0%}, "
             f"publisher={base.publisher}, seeds={base.seed}..{base.seed + seeds - 1}")
    out: list[str] = []
    print_table(title, keys, rows, out)
    footer = f"# wall time {elapsed:.0f} s"
    print(footer)
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = name + ("" if sizes == SIZES else "-" + "-".join(size_label(s) for s in sizes))
        stem += "" if base.home_share == 0.5 else f"-home{round(100 * base.home_share)}"
        stem += "-quick" if base.n_nodes < 10_000 else f"-N{base.n_nodes}"
        (out_dir / f"{stem}.txt").write_text("\n".join(out + [footer]) + "\n", encoding="utf-8")
        write_csv(out_dir / f"{stem}.csv", keys, rows)


# --------------------------------------------------------------------------------------- self-test
def line_sim(strategy: str, size: int, val: float = 0.02, k: int = 4, window: int = 1) -> Sim:
    """3 home nodes in a line 0-1-2, one region, jitter 0 (every link exactly 10 ms); publisher 0."""
    p = Params(strategy=strategy, size=size, n_nodes=3, peers=2, home_share=1.0, validation=val, k=k,
               window=window)
    net = Network.__new__(Network)
    net.n, net.region, net.jitter = 3, [0, 0, 0], [0.0, 0.0, 0.0]
    net.is_home, net.up, net.down = [True] * 3, [HOME_UP] * 3, [HOME_DOWN] * 3
    net.delay_table = [[Network._delay_range(a, b) for b in REGIONS] for a in REGIONS]
    net.peers = net.mesh = [[1], [0, 2], [1]]
    rng = random.Random(0)
    while True:                                   # the publisher is drawn at random; we want node 0
        sim = {"rs-chunks": RSSim, "rlnc": RLNCSim}.get(strategy, FullMessageSim)(net, p, rng)
        if sim.pub == 0:
            return sim.run()


def shortest_latency(net: Network, src: int) -> list[float]:
    """Dijkstra over link delays: no strategy can beat this."""
    dist = [INF] * net.n
    dist[src] = 0.0
    heap = [(0.0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v in net.peers[u]:
            nd = d + net.latency(u, v)
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def selftest() -> None:
    lat, up = 0.010, 100 * KB * 8 / HOME_UP
    # 1. known answers on a 3-node line
    s = line_sim("flood", 100 * KB)
    hop = up + lat + 0.020
    assert abs(s.t_full[2] - 2 * hop) < 1e-9 and sum(s.dup_bytes) == 0, s.t_full
    print(f"ok  flood on a line: {s.t_full[2] * 1e3:.1f} ms = 2 x (upload {up * 1e3:.0f} + 10 + 20 validation)")
    s = line_sim("announce-pull", 100 * KB)
    hop = 3 * lat + up + 0.020
    assert abs(s.t_full[2] - 2 * hop) < 1e-9, s.t_full
    print(f"ok  announce-pull on a line: {s.t_full[2] * 1e3:.1f} ms = 2 x (3 x 10 ms + upload + validation)")
    s = line_sim("rs-chunks", 100 * KB, k=4, window=99)
    chunk_up = 25 * KB * 8 / HOME_UP              # node 1 relays chunk i while chunk i+1 is still arriving
    expect = 4 * chunk_up + lat + chunk_up + lat + 0.020
    assert abs(s.t_full[2] - expect) < 1e-9, (s.t_full, expect)
    print(f"ok  rs-chunks on a line pipelines: {s.t_full[2] * 1e3:.1f} ms < flood {2 * (up + lat + 0.02) * 1e3:.1f} ms")
    s = line_sim("rs-chunks", 100 * KB, k=4, window=1)
    expect = 4 * (chunk_up + lat) + chunk_up + lat + 0.020   # stop-and-wait: one chunk per link in flight
    assert abs(s.t_full[2] - expect) < 1e-9, (s.t_full, expect)
    print(f"ok  rs-chunks with window 1 (stop-and-wait per peer): {s.t_full[2] * 1e3:.1f} ms")

    # 2. RLNC algebra in GF(q)
    r = line_sim("rlnc", 1 * KB, k=4)
    r.rank.append(0)                              # a fresh, empty node id 3 for the algebra test
    v = 3
    a, b = np.array([1, 2, 3, 4]), np.array([0, 1, 5, 7])
    assert r.insert(v, a) and r.insert(v, b) and not r.insert(v, (5 * a + 9 * b) % r.q)
    assert r.rank[v] == 2 and r.insert(v, np.array([0, 0, 1, 0])) and r.insert(v, np.array([0, 0, 0, 1]))
    assert r.rank[v] == 4 and r.basis[v] is r.identity
    print("ok  RLNC rank tracking: a combination of held vectors is not innovative; 4 independent -> full rank")

    # 3. conservation, lower bound, determinism on a 400-node random network, every strategy
    for st in STRATEGIES:
        for size in (1 * KB, 1 * MB):
            p = Params(strategy=st, size=size, n_nodes=400, peers=30, seed=7)
            sim = make_sim(p).run()
            n = sim.net.n
            assert all(t < INF for t in sim.t_full), f"{st}: not every node delivered"
            assert sum(sim.up_bytes) == sum(sim.down_bytes), f"{st}: bytes sent != bytes received"
            useful = p.size if isinstance(sim, FullMessageSim) else sim.k * sim.chunk
            for u in range(n):
                got = sim.down_bytes[u] - sim.dup_bytes[u]
                assert got == (0 if u == sim.pub else useful), f"{st}: node {u} useful bytes {got} != {useful}"
            dist = shortest_latency(sim.net, sim.pub)
            assert all(sim.t_full[u] >= dist[u] for u in range(n)), f"{st}: faster than light"
            amp = sum(sim.up_bytes) / (n * p.size)
            expect = ((n - 1) * useful + sum(sim.dup_bytes)) / (n * p.size)
            assert abs(amp - expect) < 1e-12, f"{st}: amplification identity"
            if st == "flood":
                assert amp <= sum(len(x) for x in sim.net.peers) / n, "flood: more copies than links"
        assert summarize(make_sim(p).run()) == summarize(make_sim(p).run()), f"{st}: not deterministic"
    print("ok  all strategies: each node delivered exactly once, useful bytes = 1 message, sent = received,")
    print("    no node beats the shortest-path latency, amplification = (useful + duplicate) / (N x size), deterministic")

    # 4. faulty nodes send nothing
    for st in STRATEGIES:
        sim = make_sim(Params(strategy=st, size=100 * KB, n_nodes=400, peers=30, faulty_share=0.2, seed=3)).run()
        assert all(sim.up_bytes[u] == 0 for u in range(sim.net.n) if sim.faulty[u]), st
    print("ok  faulty nodes upload 0 bytes and send no control messages")


def selftest_all() -> None:
    t0 = time.perf_counter()
    try:
        selftest()
        import choice_sim  # the choice experiment's model, built on this file
        choice_sim.selftest()
    except AssertionError as e:
        raise SystemExit(f"SELFTEST FAILED: {e}")
    print(f"all self-tests passed in {time.perf_counter() - t0:.1f} s")


# ------------------------------------------------------------------------------------------- main
def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("experiment", nargs="?", default="compare",
                    choices=["compare", "faulty", "sweep-d", "sweep-k", "sweep-home", "sweep-window", "single"])
    ap.add_argument("--selftest", action="store_true", help="run the self-checks and exit")
    ap.add_argument("--quick", action="store_true", help="N = 2,000 instead of 10,000")
    ap.add_argument("--nodes", type=int)
    ap.add_argument("--seeds", type=int, default=3, help="number of seeds to average (default 3)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--strategy", default="mesh", choices=STRATEGIES, help="for 'single'")
    ap.add_argument("--size", default="100kB", help="message size for 'single', e.g. 1kB, 2MB")
    ap.add_argument("--sizes", default="1kB,100kB,1MB,2MB", help="sizes for 'compare' and 'faulty'")
    ap.add_argument("--d", type=int, default=8)
    ap.add_argument("--k", type=int, default=16)
    ap.add_argument("--home-share", type=float, default=0.5)
    ap.add_argument("--publisher", choices=["home", "dc"], default="home")
    ap.add_argument("--faulty", type=float, default=0.0, help="share of silent nodes, for 'single'")
    ap.add_argument("--bitmap-threshold", type=float, default=0.5)
    ap.add_argument("--pull-timeout", type=float, default=1.0)
    ap.add_argument("--field-prime", type=int, default=65521)
    ap.add_argument("--window", type=int, default=1, help="coded: chunks in flight per peer")
    ap.add_argument("--no-save", action="store_true", help="do not write results/")
    a = ap.parse_args(argv)
    if a.selftest:
        selftest_all()
        return
    n = a.nodes or (2_000 if a.quick else 10_000)
    base = Params(strategy=a.strategy, size=parse_size(a.size), n_nodes=n, d=a.d, k=a.k, home_share=a.home_share,
                  publisher=a.publisher, faulty_share=a.faulty, bitmap_threshold=a.bitmap_threshold,
                  pull_timeout=a.pull_timeout, field_prime=a.field_prime, window=a.window, seed=a.seed)
    out_dir = None if a.no_save else Path(__file__).resolve().parent / "results"
    sizes = tuple(parse_size(x) for x in a.sizes.split(","))
    experiment(a.experiment, base, a.seeds, out_dir if a.experiment != "single" else None, sizes)


if __name__ == "__main__":
    main()

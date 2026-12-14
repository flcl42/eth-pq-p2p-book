"""TopDisc registrar core: parameters, waiting-time function, IP similarity tree, tickets, ad cache.

Two variants, selectable everywhere:
  * "merged": the text merged into discv5-theory.md by PR #270 (15 June 2026), as it stands at
    commit 9a2eb4d (11 December 2026);
  * "pr338": the rewrite proposed in the open pull request #338 (draft, 13 December 2026).
    It is a proposal, not the specification.

Waiting-time function
  merged: w = E / (1 - c/C)^Pocc * ( c(s)/c + score(ip) + G ),  service term 0 when c = 0
  pr338:  base = Wbase * E / (1 - c/C)^Pocc
          w    = base * c(s)/(c + 1) + base * score(ip) + base * G,  capped at maxWaitTime

Where a text leaves a value open, this model chooses one and says so (MODEL_CHOICES).
Teaching code: no ENR validation, no LAN exemption, IPv4 only.
"""
from __future__ import annotations

import hashlib
import hmac
import heapq
import math
import struct
from dataclasses import dataclass, field

E_DEFAULT = 900.0


@dataclass(frozen=True)
class Params:
    variant: str              # "merged" or "pr338"
    E: float = E_DEFAULT      # advertisement lifetime, s
    C: int = 1000             # ad cache capacity
    Pocc: float = 10.0        # occupancy exponent
    G: float = 1e-7           # safety constant
    Wbase: float = 1.0        # base factor (pr338: 0.1; merged has none, i.e. 1)
    W_min: float = 0.0        # admission slack and minimum quote (pr338: 1 s)
    delta: float = 5.0        # registration window (merged: "TBD"; pr338: 5 s)
    eps: float = 0.0          # late grace (pr338: 10 s)
    max_wait: float = math.inf  # cap on a computed wait (pr338: 24 h)
    twait_cap: float = math.inf  # cap on the quoted wait (merged model: E, see MODEL_CHOICES)
    budget: float = math.inf  # advertiser abandons above this (pr338: 1.5 E)
    used_ticket_ttl: float = 0.0  # pr338: delta + eps
    K_register: int = 5
    K_lookup: int = 5
    F_return: int = 10
    F_lookup: int = 30
    ip_bits_scored: str = "all"  # merged: all 32 levels; pr338: only k with 2^k <= N


MERGED = Params("merged", Wbase=1.0, W_min=0.0, delta=5.0, eps=0.0, twait_cap=E_DEFAULT,
                K_register=5, K_lookup=5, F_return=10, F_lookup=30, ip_bits_scored="all")
PR338 = Params("pr338", Wbase=0.1, W_min=1.0, delta=5.0, eps=10.0, max_wait=86400.0,
               budget=1.5 * E_DEFAULT, used_ticket_ttl=15.0, K_register=10, K_lookup=0,
               F_return=16, F_lookup=30, ip_bits_scored="balanced")
VARIANTS = {"merged": MERGED, "pr338": PR338}

MODEL_CHOICES = [
    "merged: delta is 'TBD' in the text; the model uses 5 s (the value PR #338 proposes).",
    "merged: the quoted wait is min(E, remaining), following 'a single waiting interval SHOULD NOT"
    " exceed E' and the DISC-NG paper's twait = MIN(E, tremaining).",
    "merged: the lower bound is raised whenever a ticket is issued and decays one second per"
    " second, as PR #338 states; the merged text does not say when it is raised.",
    "merged: the IP score counts levels k = 1..32 with counter > N/2^k, divided by 32, and every"
    " insertion updates all 32 levels (the DISC-NG paper's construction).",
    "merged: an advertisement is admitted when the remaining wait is <= 0; there is no W_min.",
    "both: a duplicate request for a cached advertisement is answered 'admitted' and does not"
    " change the cache (PR #338's rule; the merged text leaves it open).",
]

# ------------------------------------------------------------------ waiting time


def occupancy_factor(c: int, p: Params) -> float:
    if c >= p.C:
        return math.inf
    return 1.0 / (1.0 - c / p.C) ** p.Pocc


def components(p: Params, c: int, c_s: int, score: float) -> tuple[float, float, float]:
    """(service, ip, safety) components of the waiting time, before lower bounds and caps."""
    occ = occupancy_factor(c, p)
    if p.variant == "merged":
        base = p.E * occ
        svc_factor = c_s / c if c > 0 else 0.0
    else:
        base = p.Wbase * p.E * occ
        svc_factor = c_s / (c + 1)

    def term(factor: float) -> float:
        return 0.0 if factor == 0 else base * factor   # 0 * inf is 0 (pr338 text)
    return term(svc_factor), term(score), term(p.G)


def waiting_time(p: Params, c: int, c_s: int, score: float) -> float:
    w = sum(components(p, c, c_s, score))
    return min(w, p.max_wait)

# ------------------------------------------------------------------ IP similarity tree


def ipv4_to_int(text: str) -> int:
    a, b, c, d = (int(x) for x in text.split("."))
    return (a << 24) | (b << 16) | (c << 8) | d


def int_to_ipv4(x: int) -> str:
    return ".".join(str((x >> s) & 255) for s in (24, 16, 8, 0))


class IPTree:
    """Counters for IP prefixes. Vertex (k, prefix) = the first k bits of an address."""

    BITS = 32

    def __init__(self, mode: str):
        assert mode in ("all", "balanced")
        self.mode = mode
        self.count: dict[tuple[int, int], int] = {}
        self.root = 0
        self.depth_of: dict[int, list[int]] = {}   # address -> stack of insertion depths K

    @staticmethod
    def prefix(x: int, k: int) -> int:
        return x >> (32 - k) if k else 0

    def _considered(self, n: int) -> list[int]:
        if self.mode == "all":
            return list(range(1, self.BITS + 1)) if n > 0 else []
        return [k for k in range(1, self.BITS + 1) if 2 ** k <= n]

    def insert(self, x: int) -> None:
        if self.mode == "all":
            depth = self.BITS
        else:
            ks = self._considered(self.root)    # N before the insertion
            depth = ks[-1] if ks else 0
        self.root += 1
        for k in range(1, depth + 1):
            key = (k, self.prefix(x, k))
            self.count[key] = self.count.get(key, 0) + 1
        self.depth_of.setdefault(x, []).append(depth)

    def remove(self, x: int) -> list[tuple[int, int]]:
        """Remove one copy of x; returns the vertices that reached 0 (their bounds go too)."""
        depth = self.depth_of[x].pop()
        if not self.depth_of[x]:
            del self.depth_of[x]
        self.root -= 1
        gone = []
        for k in range(1, depth + 1):
            key = (k, self.prefix(x, k))
            self.count[key] -= 1
            if self.count[key] == 0:
                del self.count[key]
                gone.append(key)
        return gone

    def score_detail(self, x: int) -> tuple[float, int, int]:
        """(score, points, D)."""
        n = self.root
        ks = self._considered(n)
        if not ks:
            return 0.0, 0, 0
        points = sum(1 for k in ks if self.count.get((k, self.prefix(x, k)), 0) > n / 2 ** k)
        d = self.BITS if self.mode == "all" else len(ks)
        return points / d, points, d

    def score(self, x: int) -> float:
        return self.score_detail(x)[0]

    def path_vertices(self, x: int) -> list[tuple[int, int]]:
        """Existing vertices on x's path among the considered prefix lengths, shallow to deep."""
        return [(k, self.prefix(x, k)) for k in self._considered(self.root)
                if (k, self.prefix(x, k)) in self.count]

# ------------------------------------------------------------------ lower bounds


class Bound:
    """A value v recorded at time t; remaining value max(0, v - (now - t))."""
    __slots__ = ("v", "t")

    def __init__(self, v: float, t: float):
        self.v, self.t = v, t

    def remaining(self, now: float) -> float:
        return max(0.0, self.v - (now - self.t))

    def raise_to(self, value: float, now: float) -> None:
        if value > self.remaining(now):
            self.v, self.t = value, now

# ------------------------------------------------------------------ tickets


TICKET_BODY = struct.Struct(">32s32sddd")   # service, node, tinit, tmod, twait


@dataclass
class Ticket:
    service: bytes
    node: bytes
    tinit: float
    tmod: float
    twait: float


class TicketBox:
    """Registrar-side ticket sealing: HMAC-SHA256 tag || body (one choice PR #338 names)."""

    def __init__(self, key: bytes):
        self.key = key

    def seal(self, t: Ticket) -> bytes:
        body = TICKET_BODY.pack(t.service, t.node, t.tinit, t.tmod, t.twait)
        return hmac.new(self.key, body, hashlib.sha256).digest() + body

    def open(self, blob: bytes) -> Ticket | None:
        if len(blob) != 32 + TICKET_BODY.size:
            return None
        tag, body = blob[:32], blob[32:]
        if not hmac.compare_digest(tag, hmac.new(self.key, body, hashlib.sha256).digest()):
            return None
        return Ticket(*TICKET_BODY.unpack(body))


TICKET_SIZE = 32 + TICKET_BODY.size  # 120 bytes in this model

# ------------------------------------------------------------------ the registrar


@dataclass
class Reply:
    kind: str                 # "admit", "ticket", "reject"
    wait: float = 0.0         # ticket: wait before retry; admit: lifetime
    ticket: bytes = b""
    detail: dict = field(default_factory=dict)


class Registrar:
    def __init__(self, p: Params, key: bytes = b"registrar-key"):
        self.p = p
        self.box = TicketBox(key)
        self.cache: dict[tuple[bytes, bytes], tuple[float, int]] = {}  # (node, service) -> (expiry, ip)
        self.expiry: list[tuple[float, bytes, bytes]] = []
        self.per_service: dict[bytes, int] = {}
        self.tree = IPTree(p.ip_bits_scored)
        self.service_bound: dict[bytes, Bound] = {}
        self.ip_bound: dict[tuple[int, int], Bound] = {}
        self.used: dict[bytes, float] = {}      # ticket -> time it may be forgotten
        self.used_order: list[tuple[float, bytes]] = []
        self.requests = 0

    # --- cache maintenance
    def expire(self, now: float) -> None:
        while self.expiry and self.expiry[0][0] <= now:
            _, node, service = heapq.heappop(self.expiry)
            entry = self.cache.pop((node, service), None)
            if entry is None:
                continue
            self.per_service[service] -= 1
            if self.per_service[service] == 0:
                del self.per_service[service]
                self.service_bound.pop(service, None)
            for key in self.tree.remove(entry[1]):
                self.ip_bound.pop(key, None)
        while self.used_order and self.used_order[0][0] <= now:
            _, t = heapq.heappop(self.used_order)
            if self.used.get(t, math.inf) <= now:
                del self.used[t]

    def occupancy(self) -> int:
        return len(self.cache)

    def admit(self, node: bytes, service: bytes, ip: int, now: float) -> None:
        exp = now + self.p.E
        self.cache[(node, service)] = (exp, ip)
        heapq.heappush(self.expiry, (exp, node, service))
        self.per_service[service] = self.per_service.get(service, 0) + 1
        self.tree.insert(ip)

    # --- the waiting time with lower bounds
    def charged(self, service: bytes, ip: int, now: float) -> tuple[float, float, float, float]:
        c = len(self.cache)
        svc, ipc, safety = components(self.p, c, self.per_service.get(service, 0), self.tree.score(ip))
        b = self.service_bound.get(service)
        if b is not None:
            svc = max(svc, b.remaining(now))
        path = self.tree.path_vertices(ip)
        ip_lb = max((self.ip_bound[v].remaining(now) for v in path if v in self.ip_bound), default=0.0)
        ipc = max(ipc, ip_lb)
        total = min(svc + ipc + safety, self.p.max_wait)
        return total, svc, ipc, safety

    def raise_bounds(self, service: bytes, ip: int, svc: float, ipc: float, now: float) -> None:
        svc, ipc = min(svc, self.p.max_wait), min(ipc, self.p.max_wait)
        if not (math.isfinite(svc) and math.isfinite(ipc)):
            return  # only reachable in the merged variant with a full cache
        if service in self.per_service:
            self.service_bound.setdefault(service, Bound(0.0, now)).raise_to(svc, now)
        path = self.tree.path_vertices(ip)
        if path:
            self.ip_bound.setdefault(path[-1], Bound(0.0, now)).raise_to(ipc, now)

    # --- one REGTOPIC
    def handle(self, node: bytes, service: bytes, ip: int, ticket: bytes, now: float) -> Reply:
        p = self.p
        self.requests += 1
        self.expire(now)
        waited, tinit = 0.0, now
        t = self.box.open(ticket) if ticket else None
        if t is not None and (t.node != node or t.service != service):
            t = None
        if t is not None:
            start = t.tmod + t.twait
            if p.variant == "pr338":
                if now < start:
                    return Reply("ticket", start - now, ticket, {"early": True})
                if now < start + p.delta:
                    credit = now - t.tinit
                elif now < start + p.delta + p.eps:
                    credit = start - t.tinit
                else:
                    credit = None
                if credit is not None and ticket not in self.used:
                    waited, tinit = credit, now - credit
                    self.used[ticket] = now + p.used_ticket_ttl
                    heapq.heappush(self.used_order, (now + p.used_ticket_ttl, ticket))
            else:
                if start <= now <= start + p.delta:
                    waited, tinit = now - t.tinit, t.tinit
        if (node, service) in self.cache:
            return Reply("admit", p.E, b"", {"duplicate": True})
        total, svc, ipc, safety = self.charged(service, ip, now)
        remaining = total - waited
        c = len(self.cache)
        detail = {"w": total, "svc": svc, "ip": ipc, "safety": safety, "waited": waited, "c": c}
        if c < p.C and remaining <= p.W_min:
            self.admit(node, service, ip, now)
            return Reply("admit", p.E, b"", detail)
        if c >= p.C and p.variant == "pr338" and p.max_wait - waited <= p.W_min:
            quote = max(0.0, self.expiry[0][0] - now)      # next-expiry ticket: bounds unchanged
            detail["next_expiry"] = True
        else:
            quote = min(remaining, p.twait_cap)
            self.raise_bounds(service, ip, svc, ipc, now)
        quote = max(quote, 0.0)
        blob = self.box.seal(Ticket(service, node, tinit, now, quote))
        return Reply("ticket", quote, blob, detail)

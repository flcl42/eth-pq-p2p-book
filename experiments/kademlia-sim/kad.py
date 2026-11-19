"""Core of a small Kademlia node-discovery simulator (discv4 / discv5 style).

Model
-----
* Node IDs are random integers of BITS bits (256 for discv4/discv5 IDs; 6 in the walk-through).
* Distance is XOR; the log-distance is the bit length of a XOR b (0 for a == b, 1..BITS otherwise).
  A node keeps one bucket per log-distance (256 buckets) or, as geth since 1.8.0, 17 buckets where
  all log-distances <= 240 share bucket 0.
* RoutingTable is an explicit k-bucket table: least-recently-seen entry first, and when a bucket is
  full the oldest entry is pinged and kept if it is alive ("keep-old", Kademlia and geth) or simply
  evicted ("replace", a naive policy used to show why keep-old matters). Optional per-/24 limits:
  2 per bucket and 10 per table (geth >= 1.8.0, discv5 guidance). No replacement cache.
* Network holds every node's table implicitly ("ideal" tables): bucket d of node x is a random
  sample of up to k of the nodes at log-distance d from x. This is the state that keep-old
  insertion reaches when nodes arrive in random order and stay alive (the first k arrivals stay),
  and it lets us simulate 100,000 nodes without building 100,000 explicit tables.
* lookup() is the iterative Kademlia lookup in synchronous rounds: ask the alpha closest
  not-yet-asked candidates, merge the answers, stop when the k closest live candidates have all
  been asked. Dead nodes (churn) are asked, time out and are dropped.
* FINDNODE comes in two flavours. discv4: "give me the k nodes you know closest to target".
  discv5: "give me your nodes at log-distances [d, d+1, d-1] from YOU", where the asker computes
  d = logdist(target, responder) (geth's lookupDistances), answer capped at k = 16 nodes as in geth.

Simplifications: no wire protocol, no timing (rounds count latency), no handshakes/bonding, no
revalidation (dead entries stay in tables), no replacement cache, IPs reduced to a /24 subnet label.
"""
from __future__ import annotations

import random
from bisect import bisect_left
from dataclasses import dataclass, field
from typing import Callable

BITS = 256
K = 16
ALPHA = 3


def log_distance(a: int, b: int) -> int:
    """discv4/discv5 log-distance: position of the highest differing bit (0 if equal)."""
    return (a ^ b).bit_length()


def id_at_log_distance(rng: random.Random, base: int, d: int) -> int:
    """A random ID at log-distance exactly d from base (what an attacker 'mines')."""
    high = (base ^ (1 << (d - 1))) >> (d - 1) << (d - 1)  # same bits above d-1, bit d-1 flipped
    return high | rng.getrandbits(d - 1)


def unique_ids(rng: random.Random, n: int, bits: int = BITS) -> list[int]:
    ids: set[int] = set()
    while len(ids) < n:
        ids.add(rng.getrandbits(bits))
    return sorted(ids)


# ---------------------------------------------------------------- explicit routing table
class RoutingTable:
    def __init__(self, self_id: int, k: int = K, bits: int = BITS, n_buckets: int | None = None,
                 policy: str = "keep-old", ip_limits: bool = False,
                 is_alive: Callable[[int], bool] = lambda n: True,
                 bucket_ip_limit: int = 2, table_ip_limit: int = 10):
        self.self_id, self.k, self.bits = self_id, k, bits
        self.n_buckets = n_buckets or bits
        self.buckets: list[list[int]] = [[] for _ in range(self.n_buckets)]  # oldest first
        self.policy, self.ip_limits, self.is_alive = policy, ip_limits, is_alive
        self.bucket_ip_limit, self.table_ip_limit = bucket_ip_limit, table_ip_limit
        self.subnet: dict[int, int] = {}

    def bucket_index(self, node: int) -> int:
        # geth: log-distances <= bits - n_buckets + 1 all land in bucket 0
        return max(0, log_distance(self.self_id, node) - (self.bits - self.n_buckets) - 1)

    def _ip_ok(self, b: list[int], net: int) -> bool:
        if not self.ip_limits:
            return True
        in_bucket = sum(self.subnet[n] == net for n in b)
        in_table = sum(self.subnet[n] == net for n in self.subnet)
        return in_bucket < self.bucket_ip_limit and in_table < self.table_ip_limit

    def _remove(self, b: list[int], node: int) -> None:
        b.remove(node)
        del self.subnet[node]

    def add(self, node: int, net: int = -1) -> bool:
        """Node was seen (ping or lookup). Returns True if it is in the table afterwards."""
        if node == self.self_id:
            return False
        b = self.buckets[self.bucket_index(node)]
        if node in self.subnet:            # already known: becomes most recently seen
            b.remove(node)
            b.append(node)
            return True
        if len(b) >= self.k:
            oldest = b[0]
            if self.policy == "keep-old" and self.is_alive(oldest):
                b.remove(oldest)          # answered the ping: refreshed, newcomer dropped
                b.append(oldest)
                return False
            self._remove(b, oldest)       # dead (or naive policy): evict
        if not self._ip_ok(b, net):
            return False
        b.append(node)
        self.subnet[node] = net
        return True

    def entries(self) -> list[int]:
        return [n for b in self.buckets for n in b]

    def closest(self, target: int, k: int) -> list[int]:
        return sorted(self.entries(), key=lambda n: n ^ target)[:k]


# ---------------------------------------------------------------- whole network, ideal tables
class Network:
    def __init__(self, ids: list[int], k: int = K, bits: int = BITS, seed: int = 0):
        self.ids, self.k, self.bits, self.seed = sorted(ids), k, bits, seed
        self._tables: dict[int, dict[int, list[int]]] = {}

    def subtree(self, x: int, p: int) -> tuple[int, int]:
        """Index range of the IDs that share the top p bits with x."""
        shift = self.bits - p
        lo = (x >> shift) << shift
        return bisect_left(self.ids, lo), bisect_left(self.ids, lo + (1 << shift))

    def closest(self, target: int, k: int, keep: Callable[[int], bool] | None = None) -> list[int]:
        """Exact k XOR-closest IDs to target (optionally only those passing keep)."""
        for p in range(self.bits, -1, -1):
            lo, hi = self.subtree(target, p)
            if hi - lo < k and p > 0:
                continue
            cand = [n for n in self.ids[lo:hi] if keep is None or keep(n)]
            if len(cand) >= k or p == 0:
                return sorted(cand, key=lambda n: n ^ target)[:k]
        return []

    def table(self, x: int) -> dict[int, list[int]]:
        """Ideal routing table of x: {log-distance: up to k random nodes at that distance}."""
        if x not in self._tables:
            rng = random.Random(x ^ (self.seed << 7))
            t: dict[int, list[int]] = {}
            for d in range(self.bits, 0, -1):
                lo, hi = self.subtree(x ^ (1 << (d - 1)), self.bits - d + 1)
                if hi > lo:
                    t[d] = rng.sample(self.ids[lo:hi], min(self.k, hi - lo))
                lo2, hi2 = self.subtree(x, self.bits - d + 1)
                if hi2 - lo2 <= 1:          # nothing closer to x than this bucket
                    break
            self._tables[x] = t
        return self._tables[x]

    def answer_v4(self, x: int, target: int, k: int) -> list[int]:
        entries = [n for b in self.table(x).values() for n in b]
        return sorted(entries, key=lambda n: n ^ target)[:k]

    def answer_v5(self, x: int, dists: list[int], limit: int) -> list[int]:
        t, out = self.table(x), []
        for d in dists:
            out += [x] if d == 0 else t.get(d, [])
        return out[:limit]


def lookup_distances(target: int, dest: int, bits: int = BITS, n: int = 3) -> list[int]:
    """geth v5 lookupDistances: logdist(target, dest), then +1, -1, +2, ... (max n values)."""
    td = log_distance(target, dest)
    out, i = [td], 1
    while len(out) < n and i <= bits:
        if td + i <= bits:
            out.append(td + i)
        if td - i > 0 and len(out) < n:
            out.append(td - i)
        i += 1
    return out


def make_ask(net: Network, style: str, k: int,
             alive: Callable[[int], bool] | None = None) -> Callable[[int, int], list[int]]:
    """FINDNODE answer function. With alive given, responders leave out dead entries before the
    k cap (geth's discv4 handler prefers live nodes; discv5 says to return only verified-live nodes)."""
    cap = k if alive is None else 8 * k
    keep = (lambda xs: xs) if alive is None else (lambda xs: [x for x in xs if alive(x)][:k])
    if style == "v4":
        return lambda node, target: keep(net.answer_v4(node, target, cap))
    return lambda node, target: keep(net.answer_v5(node, lookup_distances(target, node, net.bits), cap))


# ---------------------------------------------------------------- iterative lookup
@dataclass
class LookupResult:
    found: list[int]
    rounds: int = 0
    messages: int = 0
    timeouts: int = 0
    responded: list[int] = field(default_factory=list)
    first_seen: dict[int, int] = field(default_factory=dict)  # node -> round it was learned (0 = start)


def lookup(target: int, start: list[int], k: int, alpha: int, ask: Callable[[int, int], list[int]],
           alive: Callable[[int], bool] = lambda n: True, self_id: int | None = None,
           trace: Callable[..., None] | None = None) -> LookupResult:
    seen = set(start) | {self_id}
    cands = sorted(set(start), key=lambda n: n ^ target)
    asked: set[int] = set()
    failed: set[int] = set()
    res = LookupResult(found=[], first_seen={n: 0 for n in cands})
    while True:
        best = [n for n in cands if n not in failed][:k]
        to_ask = [n for n in best if n not in asked][:alpha]
        if not to_ask:
            break
        res.rounds += 1
        replies = {}
        for n in to_ask:
            asked.add(n)
            res.messages += 1
            if not alive(n):
                failed.add(n)
                res.timeouts += 1
                replies[n] = None
                continue
            res.responded.append(n)
            replies[n] = ask(n, target)
            for m in replies[n]:
                if m not in seen:
                    seen.add(m)
                    cands.append(m)
                    res.first_seen[m] = res.rounds
        cands.sort(key=lambda n: n ^ target)
        if trace:
            trace(res.rounds, replies, [n for n in cands if n not in failed][:k], asked)
    ok = set(res.responded)
    res.found = [n for n in cands if n in ok][:k]
    return res


# ---------------------------------------------------------------- self-tests
def selftest() -> None:
    rng = random.Random(1)
    assert log_distance(0b1010, 0b1010) == 0 and log_distance(0b1000, 0) == 4 and log_distance(1, 0) == 1
    base = rng.getrandbits(BITS)
    for d in (1, 2, 17, 200, 256):
        assert all(log_distance(base, id_at_log_distance(rng, base, d)) == d for _ in range(50))
    assert lookup_distances(0b100000, 0b000001, 6) == [6, 5, 4]  # 6+1 > bits is skipped
    assert lookup_distances(0b000100, 0b000001, 6) == [3, 4, 2]

    ids = unique_ids(rng, 3000)
    net = Network(ids, k=8)
    t = rng.getrandbits(BITS)
    assert net.closest(t, 8) == sorted(ids, key=lambda n: n ^ t)[:8], "subtree closest != brute force"
    x = ids[5]
    for d, b in net.table(x).items():   # every bucket entry sits at the right distance
        assert all(log_distance(x, n) == d for n in b) and len(b) <= 8
    full = sum(1 for n in ids if n != x and log_distance(x, n) == BITS)
    assert len(net.table(x)[BITS]) == min(8, full)

    # explicit table: bucket placement, keep-old vs replace, /24 limits, geth 17 buckets
    rt = RoutingTable(x, k=8)
    for n in ids:
        rt.add(n)
    for i, b in enumerate(rt.buckets):
        assert len(b) <= 8 and all(log_distance(x, n) == i + 1 for n in b)
    first = rt.buckets[BITS - 1][0]
    newcomer = id_at_log_distance(rng, x, BITS)
    assert not rt.add(newcomer) and first in rt.buckets[BITS - 1], "keep-old must keep a live node"
    assert rt.buckets[BITS - 1][-1] == first, "pinged node becomes most recently seen"
    rt.policy = "replace"
    oldest = rt.buckets[BITS - 1][0]
    assert rt.add(newcomer) and oldest not in rt.buckets[BITS - 1]
    lim = RoutingTable(x, k=16, ip_limits=True)
    added = sum(lim.add(id_at_log_distance(rng, x, BITS - j // 3), net=7) for j in range(40))
    assert added == 10, added            # 2 per bucket, 10 per table for one /24
    g = RoutingTable(x, n_buckets=17)
    assert g.bucket_index(id_at_log_distance(rng, x, 256)) == 16
    assert g.bucket_index(id_at_log_distance(rng, x, 240)) == 0 == g.bucket_index(id_at_log_distance(rng, x, 5))

    # lookups without churn find the true k closest; with churn they never return a dead node
    for style in ("v4", "v5"):
        ask = make_ask(net, style, 8)
        hits = 0
        for _ in range(30):
            src, tgt = rng.choice(ids), rng.getrandbits(BITS)
            r = lookup(tgt, net.answer_v4(src, tgt, 8), 8, 3, ask, self_id=src)
            hits += set(r.found) == set(net.closest(tgt, 8, keep=lambda n: n != src))
            assert r.messages == len(set(r.responded)) and r.messages <= 3 * r.rounds
        # sanity bound, not an exact answer: discv5 answers are not sorted by target, so it misses more
        assert hits >= (28 if style == "v4" else 22), (style, hits)
        dead = set(rng.sample(ids, 600))
        r = lookup(tgt, net.answer_v4(src, tgt, 8), 8, 3, ask, alive=lambda n: n not in dead, self_id=src)
        assert not dead & set(r.found) and r.timeouts == r.messages - len(r.responded)
    # live-only answers: lookups are exact again despite 20 % dead table entries
    alive = lambda n: n not in dead
    ask, hits = make_ask(net, "v4", 8, alive), 0
    for _ in range(30):
        src, tgt = rng.choice([n for n in ids if alive(n)]), rng.getrandbits(BITS)
        r = lookup(tgt, net.answer_v4(src, tgt, 8), 8, 3, ask, alive, self_id=src)
        hits += set(r.found) == set(net.closest(tgt, 8, keep=lambda n: alive(n) and n != src))
        assert all(r.first_seen[n] <= r.rounds for n in r.found)
    assert hits >= 29, hits
    print("kad.py selftest: all checks passed")


if __name__ == "__main__":
    selftest()

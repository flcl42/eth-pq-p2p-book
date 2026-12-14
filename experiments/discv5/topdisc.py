"""TopDisc (topic discovery): waiting times by hand, the IP tree, one registrar under a Sybil
attack, a registration-and-search run over thousands of nodes, and PR #338's test vectors.

Variants (see topdisc_core.py): "merged" = the specification text merged by PR #270 (commit
9a2eb4d, 11 December 2026); "pr338" = the open draft pull request #338 (13 December 2026),
a proposal. Every result file says which variant produced each number.

Subcommands (each writes results/<name>.txt):
  waiting    the waiting-time function: worked examples and an occupancy table
  iptree     IP similarity scores for an honest address and a /24 attacker, both trees
  registrar  one registrar, honest advertisers vs a Sybil attacker (/24 or spread IPs)
  network    registration and search over N nodes, counting messages and time
  vectors    decode PR #338's TopDisc message encodings (open PR, not the specification)
  all        everything above (about a minute; --quick for a smaller network)

Simplifications are listed in README.md and in MODEL_NOTES below.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import heapq
import math
import random
import statistics
from collections import defaultdict

import packets
import topdisc_core as core
from topdisc_core import MERGED, PR338, Params, Registrar, VARIANTS
from util import Report, int_from_rlp, rlp, utf8_stdout

E = core.E_DEFAULT

# ------------------------------------------------------------------ waiting time by hand


def report_waiting() -> None:
    out = Report("waiting_time")
    out("Waiting-time function, E = 900 s, C = 1000, Pocc = 10, G = 1e-7.")
    out("merged = text merged by PR #270; pr338 = open PR #338 (adds Wbase = 0.1,")
    out("W_min = 1 s, maxWaitTime = 24 h). The book's own arithmetic, no lower bounds.")
    out("")
    examples = [
        ("A: c = 0, c(s) = 0, score 0 (empty cache)", 0, 0, 0.0),
        ("B: c = 100, c(s) = 10, score 0", 100, 10, 0.0),
        ("C: c = 500, c(s) = 100, score 0.25", 500, 100, 0.25),
        ("D: c = 300, c(s) = 0, score 0 (new service)", 300, 0, 0.0),
        ("E: c = 900, c(s) = 0, score 0", 900, 0, 0.0),
    ]
    out(f"  {'variant':6s} {'1/(1-c/C)^10':>12} {'service':>10} {'ip':>10} {'safety':>9} {'w (s)':>11}")
    for name, c, cs, sc in examples:
        out(name)
        for p in (MERGED, PR338):
            occ = core.occupancy_factor(c, p)
            svc, ipc, safe = core.components(p, c, cs, sc)
            w = core.waiting_time(p, c, cs, sc)
            out(f"  {p.variant:6s} {occ:12.6g} {svc:10.6g} {ipc:10.6g} {safe:9.3g} {w:11.6g}")
            out(f"         -> {_verdict(p, w)}")
        out("")
    out("Occupancy alone (new service, score 0): w = safety term = base * G")
    out(f"  {'c/C':>5} {'1/(1-c/C)^10':>14} {'merged w (s)':>14} {'pr338 w (s)':>14}")
    for frac in (0.0, 0.1, 0.3, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99):
        c = int(round(frac * 1000))
        out(f"  {frac:5.2f} {core.occupancy_factor(c, MERGED):14.4g} "
            f"{core.waiting_time(MERGED, c, 0, 0.0):14.4g} {core.waiting_time(PR338, c, 0, 0.0):14.4g}")
    out("")
    out("Occupancy at which the safety term alone reaches x (solve base * G = x):")
    for label, x in (("W_min = 1 s", 1.0), ("E = 900 s", 900.0), ("1.5 E = 1350 s", 1350.0)):
        row = []
        for p in (MERGED, PR338):
            k = p.Wbase * p.E * p.G / x          # (1 - c/C)^Pocc = k
            row.append(f"{p.variant} {100 * (1 - k ** (1 / p.Pocc)):5.1f}%")
        out(f"  {label:15s} " + "   ".join(row))
    out("")
    out("Registration window (PR #338, delta = 5 s, epsilon = 10 s): a ticket issued")
    out("at tmod = tinit = 1000 s with twait = 120 s has start = 1120 s.")
    for now in (1100, 1122, 1128, 1140):
        if now < 1120:
            r = f"early: same ticket back, wait {1120 - now} s"
        elif now < 1125:
            r = f"on time: waited = now - tinit = {now - 1000} s"
        elif now < 1135:
            r = "late: waited = start - tinit = 120 s"
        else:
            r = "expired: new attempt, waited = 0"
        out(f"  retry at {now} s -> {r}")
    out.save()


def _verdict(p: Params, w: float) -> str:
    if p.variant == "merged":
        if w <= 0:
            return "admitted"
        if w <= p.E:
            return f"ticket for {w:.6g} s, admitted on the retry"
        return f"tickets of at most E each; admitted after {w / 3600:.1f} h"
    if w <= p.W_min:
        return "admitted at once (w <= W_min)"
    if w > p.budget:
        return "ticket; the advertiser abandons (w > 1.5 E)"
    return f"ticket for {w:.6g} s"


# ------------------------------------------------------------------ IP tree


def report_iptree(seed: int) -> None:
    out = Report("ip_tree")
    rng = random.Random(seed)
    out("IP similarity score: 350 honest ads from random IPv4 addresses plus 150 ads")
    out("from one attacker /24 (45.67.89.0/24), 500 ads in all.")
    out("merged tree: 32 levels, score = points / 32 (DISC-NG construction)")
    out("pr338 tree: insertion depth and scored prefixes only where 2^k <= N")
    out("")
    honest = [rng.getrandbits(32) for _ in range(350)]
    attacker = [core.ipv4_to_int("45.67.89.0") + rng.randrange(256) for _ in range(150)]
    trees = {m: core.IPTree(m) for m in ("all", "balanced")}
    for tree in trees.values():
        for x in honest + attacker:
            tree.insert(x)
    probes = [("fresh random address", rng.getrandbits(32)),
              ("an honest address already cached", honest[0]),
              ("new address in the attacker /24", core.ipv4_to_int("45.67.89.200")),
              ("45.67.0.1 (same /16 as attacker)", core.ipv4_to_int("45.67.0.1")),
              ("45.0.0.1 (same /8 as attacker)", core.ipv4_to_int("45.0.0.1"))]
    out(f"  {'probe':36s} {'merged':>14} {'pr338':>14}")
    for name, x in probes:
        cells = []
        for mode in ("all", "balanced"):
            s, pts, d = trees[mode].score_detail(x)
            cells.append(f"{s:5.3f} ({pts:2d}/{d:2d})")
        out(f"  {name:36s} {cells[0]:>14} {cells[1]:>14}")
    out("")
    n = trees["balanced"].root
    depth = len(trees["balanced"]._considered(n))
    out(f"With N = {n} addresses PR #338 scores prefix lengths 1..{depth} only (2^k <= N),")
    out(f"so every address whose first {depth} bits match the attacker's gets its score.")
    out("")
    out("IP component of the waiting time with these 500 ads (factor 1/(1-0.5)^10 = 1024):")
    for name, x in probes[:3]:
        cells = []
        for p, mode in ((MERGED, "all"), (PR338, "balanced")):
            s = trees[mode].score(x)
            cells.append(f"{p.variant} {core.components(p, 500, 0, s)[1]:9.0f} s")
        out(f"  {name:33s} " + " ".join(cells))
    out("")
    out("Honest addresses only: mean score over 1,000 probes, cache of N random")
    out("IPv4 addresses (no attacker). 'fresh' = a random address not in the cache,")
    out("'cached' = an address of an ad already in the cache.")
    out(f"  {'N':>5} {'merged fresh':>13} {'merged cached':>14} {'pr338 fresh':>12} "
        f"{'pr338 cached':>13}")
    for n in (100, 500, 1000):
        cache = [rng.getrandbits(32) for _ in range(n)]
        row = []
        for mode in ("all", "balanced"):
            t = core.IPTree(mode)
            for x in cache:
                t.insert(x)
            fresh = statistics.mean(t.score(rng.getrandbits(32)) for _ in range(1000))
            cached = statistics.mean(t.score(rng.choice(cache)) for _ in range(1000))
            row += [fresh, cached]
        out(f"  {n:5d} {row[0]:13.3f} {row[1]:14.3f} {row[2]:12.3f} {row[3]:13.3f}")
    out("A prefix scores a point when its counter exceeds N / 2^k, the mean count of a")
    out("random prefix, so a random address scores at a third to a half of the")
    out("prefixes that PR #338 considers; the merged 32-level tree divides by 32.")
    out.save()

# ------------------------------------------------------------------ one registrar under attack


class Advertiser:
    __slots__ = ("node", "service", "ip", "sybil", "ticket", "start", "requests", "quoted", "ad_until")

    def __init__(self, node: bytes, service: bytes, ip: int, sybil: bool):
        self.node, self.service, self.ip, self.sybil = node, service, ip, sybil
        self.ticket, self.start, self.requests, self.quoted, self.ad_until = b"", 0.0, 0, 0.0, 0.0


def zipf_weights(n: int, s: float = 1.0) -> list[float]:
    w = [1 / (i + 1) ** s for i in range(n)]
    total = sum(w)
    return [x / total for x in w]


def registrar_run(p: Params, attack: str, honest: int, sybils: int, topics: int, hours: float,
                  seed: int) -> dict:
    """Closed population: every advertiser keeps trying to hold one ad at this registrar."""
    rng = random.Random(seed)
    reg = Registrar(p, key=rng.randbytes(32))
    weights = zipf_weights(topics)
    services = [hashlib.sha256(f"topic-{i}".encode()).digest() for i in range(topics)]
    spam = hashlib.sha256(b"spam").digest()
    ads: list[Advertiser] = []
    for i in range(honest):
        svc = rng.choices(services, weights)[0]
        ads.append(Advertiser(rng.randbytes(32), svc, rng.getrandbits(32), False))
    base24 = core.ipv4_to_int("45.67.89.0")
    for i in range(sybils if attack != "none" else 0):
        ip = base24 + rng.randrange(256) if attack.startswith("slash24") else rng.getrandbits(32)
        ads.append(Advertiser(rng.randbytes(32), spam, ip, True))
    events: list[tuple[float, int, int]] = []
    seq = 0
    for i, a in enumerate(ads):
        t = rng.uniform(0, 60)
        a.start = t
        heapq.heappush(events, (t, seq, i))
        seq += 1
    end = hours * 3600
    warm = min(2 * p.E, end / 3)
    delays = {False: [], True: []}
    reqs = {False: [], True: []}
    abandons = {False: 0, True: 0}
    samples = []          # (c, sybil ads)
    next_sample = warm
    while events:
        now, _, i = heapq.heappop(events)
        if now > end:
            break
        while next_sample <= now:
            reg.expire(next_sample)
            syb = sum(1 for (node, svc) in reg.cache if svc == spam)
            samples.append((len(reg.cache), syb))
            next_sample += 60
        a = ads[i]
        a.requests += 1
        r = reg.handle(a.node, a.service, a.ip, a.ticket, now)
        if r.kind == "admit":
            if now >= warm and not r.detail.get("duplicate"):
                delays[a.sybil].append(now - a.start)
                reqs[a.sybil].append(a.requests)
            nxt = now + r.wait + rng.uniform(0, 1)       # renew after expiry
            a.ticket, a.requests, a.quoted, a.start = b"", 0, 0.0, nxt
        else:
            wait = max(r.wait, p.W_min)
            a.quoted += wait
            patient = a.sybil and attack.endswith("patient")
            if not patient and (wait > p.budget or a.quoted > p.budget):
                if now >= warm:
                    abandons[a.sybil] += 1
                nxt = now + p.E                         # overloaded set for E, then a new attempt
                a.ticket, a.requests, a.quoted, a.start = b"", 0, 0.0, nxt
            else:
                nxt = now + wait + rng.uniform(0, 1)     # inside the 5 s window
                a.ticket = r.ticket
        heapq.heappush(events, (nxt, seq, i))
        seq += 1
    occ = statistics.mean(c for c, _ in samples) if samples else 0
    syb_share = statistics.mean(s / c for c, s in samples if c) if samples else 0
    return {"occupancy": occ, "sybil_share": syb_share, "delays": delays, "reqs": reqs,
            "abandons": abandons, "requests": reg.requests, "seconds": end}


def pct(xs: list[float], q: float) -> float:
    if not xs:
        return float("nan")
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def report_registrar(seed: int, hours: float) -> None:
    out = Report("registrar")
    honest, sybils, topics = 800, 800, 60
    out(f"One registrar, C = 1000, E = 900 s. {honest} honest advertisers over {topics} topics")
    out(f"(Zipf), each from its own random IPv4 address. Attacker: {sybils} identities")
    out("advertising one spam topic, from one /24 (slash24) or from random addresses")
    out("(spread). Every advertiser keeps trying to hold one ad here (closed loop;")
    out(f"renewal after expiry). {hours:g} simulated hours, measured after the first 30 min.")
    out(f"Seed {seed}. A model of one registrar, not a measurement of any network.")
    out("")
    out(f"  {'variant':7s} {'attack':8s} {'occup.':>6} {'sybil':>6} {'honest delay s':>17} "
        f"{'req/adm':>7} {'adm.':>6} {'aband.':>6}")
    out(f"  {'':7s} {'':8s} {'mean':>6} {'share':>6} {'median':>8} {'p95':>8} {'honest':>7} "
        f"{'honest':>6} {'honest':>6}")
    for p in (MERGED, PR338):
        for attack in ("none", "slash24", "spread") + (("slash24patient",) if p is PR338 else ()):
            r = registrar_run(p, attack, honest, sybils, topics, hours, seed)
            d = r["delays"][False]
            out(f"  {p.variant:7s} {attack[:8]:8s} {r['occupancy']:6.0f} {100 * r['sybil_share']:5.1f}% "
                f"{pct(d, 0.5):8.0f} {pct(d, 0.95):8.0f} "
                f"{statistics.mean(r['reqs'][False]) if r['reqs'][False] else float('nan'):7.1f} "
                f"{len(d):6d} {r['abandons'][False]:6d}")
    out("")
    out("occup. = mean ads in the cache; sybil share = attacker ads / all ads (mean);")
    out("honest delay = first request of the successful attempt to admission (an")
    out("abandoned attempt and the E spent outside the registrar are not counted);")
    out("req/adm = REGTOPIC per admission; adm. = honest admissions after warm-up;")
    out("aband. = honest attempts abandoned, a quote above 1.5 E (PR #338 only).")
    out("slash24p = the /24 attacker ignores the budget and waits out every quote.")
    out.save()

# ------------------------------------------------------------------ the network run


MODEL_NOTES = [
    "Node tables are 'ideal': bucket d of node x holds up to 16 random nodes at log distance d.",
    "No churn, no packet loss, no NAT; every node is a TopDisc registrar and answers.",
    "Sessions already exist: handshakes (WHOAREYOU, 2 extra packets) are not counted.",
    "One-way delay uniform 10-100 ms per message; processing time is zero.",
    "Each advertiser advertises one service; services have Zipf(1) popularity.",
    "Search, merged: buckets from farthest to closest, up to K_lookup = 5 queries per bucket,"
    " one query at a time, stop at F_lookup = 30 distinct advertisers.",
    "Search, pr338: one query at a time, active bucket with the yield rule (F = 8, F_return = 16,"
    " window 4, min samples 2, max jump 4), up to 5 passes of 32 queries, each later pass one bucket closer; no result mixer, no"
    " /24 limits (all nodes have distinct /24s), the caller stops at 30 advertisers.",
    "Auxiliary ENRs: up to 8 per reply, one per requested distance, from the registrar's node"
    " table; ENRsPerPacket = 3 for both variants.",
]


def logdist(a: int, b: int) -> int:
    return (a ^ b).bit_length()


class Net:
    """N random 256-bit IDs, sorted, with lazily built 'ideal' node tables."""

    def __init__(self, n: int, rng: random.Random):
        self.ids = sorted(rng.getrandbits(256) for _ in range(n))
        self.rng = rng
        self.tables: dict[int, list[int]] = {}
        self.min_d = max(1, 256 - (n.bit_length() + 12))

    def at_distance(self, x: int, d: int) -> tuple[int, int]:
        """Index range of the sorted IDs at log distance d from x: same bits above d-1, bit d-1
        flipped, so they form one interval of length 2^(d-1)."""
        lo_val = ((x >> (d - 1)) ^ 1) << (d - 1)
        hi_val = lo_val + (1 << (d - 1))
        return bisect.bisect_left(self.ids, lo_val), bisect.bisect_left(self.ids, hi_val)

    def table(self, x: int) -> list[int]:
        if x not in self.tables:
            out = []
            for d in range(256, self.min_d - 1, -1):
                lo, hi = self.at_distance(x, d)
                pool = self.ids[lo:hi]
                out += pool if len(pool) <= 16 else self.rng.sample(pool, 16)
            self.tables[x] = out
        return self.tables[x]


def bucket_of(p: Params, d: int) -> int:
    """Service-table bucket for topic-distance d. pr338: 18 buckets; merged: one per distance."""
    if p.variant == "pr338":
        return 256 - d if d > 239 else 17
    return 256 - d          # index 0 = distance 256, the farthest


def bucket_distance(p: Params, b: int) -> int:
    return 256 - b if (p.variant == "merged" or b < 17) else 239


class Counter:
    def __init__(self):
        self.msgs = defaultdict(int)

    def add(self, kind: str, n: int = 1) -> None:
        self.msgs[kind] += n


def packets_for(n_enrs: int) -> int:
    return (n_enrs + 2) // 3      # ENRsPerPacket = 3


def aux_enrs(net: Net, registrar: int, service: int, distances: list[int], exclude: int) -> list[int]:
    """At most one ENR per requested topic-distance, first 8 distances, from the node table."""
    found = []
    pool = net.table(registrar)
    for d in distances[:8]:
        cand = [y for y in pool if logdist(service, y) == d and y != exclude]
        if cand:
            found.append(net.rng.choice(cand))
    return found


STANDBY_LIMIT = 20


def _offer(p: Params, st: dict, y: int, me: int) -> int | None:
    """Add y as a standby candidate; returns its bucket if it was added."""
    if y == me:
        return None
    b = bucket_of(p, logdist(st["s"], y))
    bk = st["buckets"][b]
    if y in bk["seen"] or len(bk["standby"]) >= STANDBY_LIMIT:
        return None
    bk["seen"].add(y)
    bk["standby"].append(y)
    return b


def _fill(p: Params, st: dict, b: int, me: int, push, rng: random.Random, now: float) -> None:
    bk = st["buckets"][b]
    while len(bk["active"]) < p.K_register and bk["standby"]:
        x = bk["standby"].pop(rng.randrange(len(bk["standby"])))
        bk["active"].add(x)
        push(now + rng.uniform(0, 1), ("first", me, b, x, b""))


def network_run(p: Params, n: int, n_adv: int, n_services: int, lookups: int, seed: int,
                reg_time: float) -> dict:
    rng = random.Random(seed)
    net = Net(n, rng)
    regs: dict[int, Registrar] = {}
    ips = {x: rng.getrandbits(24) << 8 | 1 for x in net.ids}     # one /24 per node
    services = [int.from_bytes(hashlib.sha256(f"service-{i}".encode()).digest(), "big")
                for i in range(n_services)]
    weights = zipf_weights(n_services)
    advertisers = rng.sample(net.ids, n_adv)
    adv_service = {a: rng.choices(range(n_services), weights)[0] for a in advertisers}
    count = Counter()
    nbuckets = 18 if p.variant == "pr338" else 256

    def registrar(x: int) -> Registrar:
        if x not in regs:
            regs[x] = Registrar(p, key=x.to_bytes(32, "big"))
        return regs[x]

    events: list = []
    seq = [0]

    def push(t: float, item: tuple) -> None:
        heapq.heappush(events, (t, seq[0], item))
        seq[0] += 1

    def delay() -> float:
        return rng.uniform(0.010, 0.100)

    state = {}
    for a in advertisers:
        st = {"s": services[adv_service[a]],
              "buckets": [dict(standby=[], active=set(), seen=set()) for _ in range(nbuckets)]}
        for y in net.table(a):
            _offer(p, st, y, a)
        state[a] = st
        for b in range(nbuckets):
            _fill(p, st, b, a, push, rng, 0.0)
    held = defaultdict(set)
    abandons = 0
    attempt_start: dict[tuple[int, int], tuple[float, int]] = {}
    adm_delay, adm_reqs = [], []
    lookup_stats = []
    reg_snapshot: dict = {}
    for i in range(lookups):                 # lookups run while registration goes on
        push(reg_time + 5 * i, ("lookup", i, 0, 0, b""))
    end = reg_time + 5 * lookups
    while events:
        now, _, (kind, a, b, x, ticket) = heapq.heappop(events)
        if now > end:
            break
        if kind == "lookup":
            if not reg_snapshot:
                reg_snapshot = {"msgs": dict(count.msgs), "loads": [r.requests for r in regs.values()],
                                "occ": [len(r.cache) for r in regs.values()]}
            disc = rng.choice(net.ids)
            si = rng.choices(range(n_services), weights)[0]
            res = _lookup(p, net, registrar, disc, services[si], now, rng, count)
            res["providers"] = sum(1 for adv in advertisers if adv_service[adv] == si)
            lookup_stats.append(res)
            continue
        st = state[a]
        bk = st["buckets"][b]
        if kind == "expire":                 # renewal: a new registration after expiry
            bk["active"].discard(x)
            held[a].discard(x)
            bk["standby"].append(x)          # offered again (PR #338: periodic refill)
            _fill(p, st, b, a, push, rng, now)
            continue
        s = st["s"]
        if kind == "first":
            attempt_start[(a, x)] = (now, 0)
        t_first, n_req = attempt_start.get((a, x), (now, 0))
        attempt_start[(a, x)] = (t_first, n_req + 1)
        dists = [bucket_distance(p, i) for i in range(nbuckets)
                 if len(st["buckets"][i]["standby"]) < STANDBY_LIMIT and bucket_distance(p, i) >= net.min_d]
        count.add("REGTOPIC")
        t_arrive = now + delay()
        r = registrar(x).handle(a.to_bytes(32, "big"), s.to_bytes(32, "big"), ips[a], ticket, t_arrive)
        count.add("REGCONFIRMATION")
        early = r.kind == "ticket" and r.detail.get("early")
        aux = [] if early else aux_enrs(net, x, s, dists, a)
        count.add("NODES", packets_for(len(aux)))
        t_back = t_arrive + delay()
        touched = {b}
        for y in aux:
            nb = _offer(p, st, y, a)
            if nb is not None:
                touched.add(nb)
        if r.kind == "admit":
            held[a].add(x)
            if now <= reg_time:
                adm_delay.append(t_back - t_first)
                adm_reqs.append(n_req + 1)
            push(t_back + r.wait, ("expire", a, b, x, b""))
        else:
            wait = max(r.wait, p.W_min)
            if wait > p.budget:              # abandon; the registrar stays out (overloaded set)
                bk["active"].discard(x)
                abandons += 1
            else:
                push(t_back + wait + rng.uniform(0, 1), ("retry", a, b, x, r.ticket))
        for i in touched:
            _fill(p, st, i, a, push, rng, t_back)
    reg_msgs = reg_snapshot["msgs"]
    search_msgs = {k: count.msgs.get(k, 0) for k in ("TOPICQUERY", "TOPICNODES", "NODES_Q")}
    return {"reg_msgs": reg_msgs, "loads": reg_snapshot["loads"], "occ": reg_snapshot["occ"],
            "lookups": lookup_stats, "search_msgs": search_msgs,
            "held": [len(v) for v in held.values()], "registrars_used": len(regs),
            "abandons": abandons, "adm_delay": adm_delay, "adm_reqs": adm_reqs}


def _query(p: Params, net: Net, registrar, x: int, s: int, dists: list[int], disc: int,
           now: float, rng: random.Random, count: Counter) -> tuple[list[bytes], list[int], float]:
    count.add("TOPICQUERY")
    t = now + rng.uniform(0.010, 0.100)
    reg = registrar(x)
    reg.expire(t)
    sb = s.to_bytes(32, "big")
    ads = [node for (node, svc) in reg.cache if svc == sb]
    if len(ads) > p.F_return:
        ads = rng.sample(ads, p.F_return)
    aux = aux_enrs(net, x, s, dists, disc)
    count.add("TOPICNODES", max(1, packets_for(len(ads))))
    count.add("NODES_Q", packets_for(len(aux)))
    return ads, aux, t + rng.uniform(0.010, 0.100)


def _lookup(p: Params, net: Net, registrar, disc: int, s: int, t: float, rng: random.Random,
            count: Counter) -> dict:
    nb = 18 if p.variant == "pr338" else 256
    table: list[list[int]] = [[] for _ in range(nb)]
    seen = set()

    def offer(y: int) -> None:
        if y != disc and y not in seen:
            b = bucket_of(p, logdist(s, y))
            cap = 8 if p.variant == "pr338" else 16
            if len(table[b]) < cap:
                seen.add(y)
                table[b].append(y)
    for y in net.table(disc):
        offer(y)
    found: set[bytes] = set()
    queries, start = 0, t
    asked = set()
    if p.variant == "merged":
        for b in range(nb):
            k = 0
            while table[b] and k < p.K_lookup and len(found) < p.F_lookup:
                x = table[b].pop(rng.randrange(len(table[b])))
                if x in asked:
                    continue
                asked.add(x)
                dists = [bucket_distance(p, i) for i in range(b, min(nb, b + 8))
                         if bucket_distance(p, i) >= 200]
                ads, aux, t = _query(p, net, registrar, x, s, dists, disc, t, rng, count)
                queries += 1
                k += 1
                found.update(ads)
                for y in aux:
                    offer(y)
            if len(found) >= p.F_lookup:
                break
        return {"found": len(found), "queries": queries, "time": t - start}
    # pr338: adaptive passes
    active, last = 0, nb - 1
    for _pass in range(5):
        samples: dict[int, list[int]] = defaultdict(list)
        for _q in range(32):
            b = _pick_bucket(table, active, asked)
            if b is None:
                break
            cands = [y for y in table[b] if y not in asked]
            x = rng.choice(cands)
            asked.add(x)
            dists = [bucket_distance(p, i) for i in (active - 1, active, active + 1) if 0 <= i < nb]
            ads, aux, t = _query(p, net, registrar, x, s, dists, disc, t, rng, count)
            queries += 1
            found.update(ads)
            for y in aux:
                offer(y)
            sm = samples[b]
            sm.append(min(len(ads), p.F_return))
            del sm[:-4]
            if len(sm) >= 2:
                srt = sorted(sm)
                m = len(srt)
                lower, upper = srt[(m - 1) // 2], srt[m // 2]
                if lower >= p.F_return:
                    nxt = max(0, b - 1)
                elif upper >= 8:
                    nxt = b
                elif upper == 0:
                    nxt = min(last, b + 4)
                else:
                    nxt = min(last, b + min(math.ceil(math.log2(8 / upper)), 4))
                if abs(b - active) <= 1 or (b < active and nxt <= b) or (b > active and nxt > b):
                    active = nxt
            if len(found) >= p.F_lookup:
                break
        if len(found) >= p.F_lookup:
            break
        t += 2.0                               # SearchPassGap between passes
        if _pass >= 1:
            active = min(last, active + 1)     # simplified next-pass rule: move closer
        for y in net.table(disc):
            offer(y)
    return {"found": len(found), "queries": queries, "time": t - start}


def _pick_bucket(table: list[list[int]], active: int, asked: set) -> int | None:
    nb = len(table)
    for off in range(nb):
        for b in ((active - off, active + off) if off else (active,)):
            if 0 <= b < nb and any(y not in asked for y in table[b]):
                return b
    return None


def report_network(seed: int, quick: bool) -> None:
    out = Report("network")
    n = 2000 if quick else 5000
    n_adv, n_services, lookups = (200, 10, 60) if quick else (500, 20, 150)
    reg_time = 2 * E
    out(f"Registration and search over {n} nodes: {n_adv} advertisers, {n_services} services")
    out(f"(Zipf). Registration runs for {reg_time:.0f} s; then {lookups} lookups, one every 5 s,")
    out(f"while registration goes on. Seed {seed}. A model, not a measurement.")
    out("Simplifications:")
    for note in MODEL_NOTES:
        out(f"  - {note}")
    out("")
    for p in (MERGED, PR338):
        r = network_run(p, n, n_adv, n_services, lookups, seed, reg_time)
        out(f"[{p.variant}] K_register = {p.K_register}, F_return = {p.F_return}")
        m = r["reg_msgs"]
        out(f"  registration, first {reg_time:.0f} s:")
        out(f"    REGTOPIC {m.get('REGTOPIC', 0)}, REGCONFIRMATION {m.get('REGCONFIRMATION', 0)}, "
            f"NODES packets {m.get('NODES', 0)}")
        out(f"    per advertiser: {m.get('REGTOPIC', 0) / n_adv:.0f} REGTOPIC; registrars holding "
            f"its ad: median {statistics.median(r['held']):.0f}")
        dl = r["adm_delay"]
        out(f"    admissions {len(dl)}; first REGTOPIC to admission: median "
            f"{statistics.median(dl):.2f} s, p95 {pct(dl, 0.95):.1f} s")
        out(f"    REGTOPIC per admission: mean {statistics.mean(r['adm_reqs']):.2f}; "
            f"attempts abandoned: {r['abandons']}")
        loads = sorted(r["loads"])
        out(f"    REGTOPIC received per registrar: mean {statistics.mean(loads):.1f}, "
            f"max {loads[-1]}")
        occ = sorted(r["occ"])
        out(f"    ads held per registrar: mean {statistics.mean(occ):.1f}, max {occ[-1]}")
        ls = r["lookups"]
        f = [x["found"] for x in ls]
        q = [x["queries"] for x in ls]
        tm = [x["time"] for x in ls]
        ok = sum(1 for x in ls if x["found"] >= min(30, x["providers"]))
        out(f"  search, {len(ls)} lookups:")
        out(f"    reached min(30, providers): {ok}; advertisers found: median "
            f"{statistics.median(f):.0f}")
        out(f"    TOPICQUERY per lookup: median {statistics.median(q):.0f}, p95 {pct(q, 0.95):.0f}")
        out(f"    time per lookup: median {statistics.median(tm):.2f} s, p95 {pct(tm, 0.95):.2f} s")
        sm = r["search_msgs"]
        out(f"    packets: TOPICQUERY {sm.get('TOPICQUERY', 0)}, TOPICNODES "
            f"{sm.get('TOPICNODES', 0)}, NODES {sm.get('NODES_Q', 0)}")
        rare = [x for x in ls if x["providers"] < 30]
        if rare:
            full = sum(1 for x in rare if x["found"] >= x["providers"])
            out(f"    lookups for services with < 30 providers: {len(rare)}; all found in {full}")
        out("")
    out.save()


# ------------------------------------------------------------------ PR #338 test vectors


PR338_ENR = bytes.fromhex(
    "f888b840f36f7d2609019afe961991302e5269e47d9401f33faf6e56ba1b81f9"
    "a827de5778c20038bcf71e98ed832aec61ff7ed9454b1893ad41ff20d3bf9d63"
    "ca65c04901826964827634826970847f00000189736563703235366b31a10313"
    "d14211e0287b2361a1615890a9b5212080546d0a257ae4cff96cf534992cb982"
    "7464018375647082765f")
PR338_TOPIC = bytes.fromhex("acac0a3cfc659b9392c42a643065965e71cae5229afeade460788cca53315f89")
TICKET = bytes.fromhex("0102030405060708090a0b0c0d0e0f10")
_E = PR338_ENR.hex()
_T = PR338_TOPIC.hex()
PR338_VECTORS = [
    ("REGTOPIC, first request (no ticket)", "07f8b98400000001a0" + _T + "80" + _E + "c782010081ff81fe"),
    ("REGTOPIC, retry with a ticket", "07f8c98400000002a0" + _T + "90" + TICKET.hex() + _E
     + "c782010081ff81fe"),
    ("REGCONFIRMATION, admitted", "08cb84000000010180830dbba0"),
    ("REGCONFIRMATION, ticket issued", "08da840000000102900102030405060708090a0b0c0d0e0f10823039"),
    ("REGCONFIRMATION, rejected", "08c88400000001018080"),
    ("TOPICQUERY", "09ec8400000003a0" + _T + "c582010081ff"),
    ("TOPICNODES, one advertisement", "0af892840000000301f88a" + _E),
    ("TOPICNODES, empty", "0ac7840000000301c0"),
]


def report_vectors() -> None:
    out = Report("pr338_vectors")
    out("TopDisc message encodings from open PR #338 (draft, 13 December 2026):")
    out("a proposal, not the specification. Plaintext = message-type || rlp(message-data).")
    out("")
    enr = packets.decode_enr(PR338_ENR)
    fields = ", ".join(f"{k}={packets.enr_field_text(k, v)}" for k, v in enr["pairs"].items()
                       if k != "secp256k1")
    out(f"ENR ({len(PR338_ENR)} bytes): seq {enr['seq']}, {fields}")
    out(f"  signature valid: {enr['valid']}; node ID {enr['node_id'][:4].hex()}... "
        f"(= node A of the wire vectors: {enr['node_id'] == packets.SRC_ID})")
    rebuilt = packets.build_enr(packets.NODE_A_KEY, 1, enr["pairs"])
    out(f"  re-signing the same fields with node-a-key gives the same bytes: {rebuilt == PR338_ENR}")
    topic = hashlib.sha256(b"example-service").digest()
    out(f"topic = SHA-256(\"example-service\") = {topic[:8].hex()}... "
        f"matches: {topic == PR338_TOPIC}")
    out("")
    names = {7: ["req-id", "topic", "ticket", "ENR", "topic-distances"],
             8: ["req-id", "total", "ticket", "wait-time"],
             9: ["req-id", "topic", "topic-distances"],
             10: ["req-id", "total", "ENRs"]}
    for title, hx in PR338_VECTORS:
        raw = bytes.fromhex(hx)
        mtype, data = raw[0], rlp.decode(raw[1:])
        assert rlp.encode(data) == raw[1:]
        out(f"{title}: {len(raw)} bytes, type {mtype:#04x} "
            f"({packets.MESSAGE_NAMES[mtype]})")
        for name, v in zip(names[mtype], data):
            out("  " + _field_text(name, v))
        out("")
    out("Field order: PR #338 puts ticket before ENR in REGTOPIC; the merged text has")
    out("[request-id, topic, ENR, ticket, [topic-distances]].")
    out.save()


def _field_text(name: str, v) -> str:
    if name in ("req-id",):
        return f"{name:15s} {v.hex()}"
    if name in ("total", "wait-time"):
        n = int_from_rlp(v)
        extra = f" ms = {n / 1000:g} s" if name == "wait-time" else ""
        return f"{name:15s} {n}{extra}"
    if name == "topic":
        return f"{name:15s} {v[:8].hex()}... (32 bytes)"
    if name == "ticket":
        return f"{name:15s} {v.hex() if v else '(empty)'}"
    if name == "ENR":
        return f"{name:15s} {len(rlp.encode(v))}-byte record"
    if name == "ENRs":
        return f"{name:15s} {len(v)} record(s)"
    if name == "topic-distances":
        return f"{name:15s} {[int_from_rlp(x) for x in v]}"
    return f"{name}: {v!r}"

# ------------------------------------------------------------------ self-test and main


def selftest() -> list[str]:
    out = []
    # Waiting time by hand.
    assert abs(core.waiting_time(MERGED, 100, 10, 0) - 258.1177) < 1e-3
    assert abs(core.waiting_time(PR338, 100, 10, 0) - 25.5562) < 1e-3
    assert core.waiting_time(PR338, 900, 0, 0) == 86400.0
    assert core.components(PR338, 1000, 0, 0.0)[:2] == (0.0, 0.0)
    out.append("waiting-time examples: merged 258.118 s, pr338 25.556 s at c=100, c(s)=10; cap 24 h; "
               "0 * inf = 0")
    # IP tree: insert/remove restores the empty state, scores in [0, 1].
    for mode in ("all", "balanced"):
        tree = core.IPTree(mode)
        rng = random.Random(1)
        xs = [rng.getrandbits(32) for _ in range(300)] + [12345] * 20
        for x in xs:
            tree.insert(x)
        assert 0 <= tree.score(12345) <= 1 and tree.score(12345) > tree.score(rng.getrandbits(32))
        for x in xs:
            tree.remove(x)
        assert tree.root == 0 and not tree.count
    out.append("IP trees: remove undoes insert; a repeated address scores above a fresh one")
    # Tickets: forged or foreign tickets credit nothing; windows per PR #338.
    reg = Registrar(PR338, key=b"k")
    node, svc = b"n" * 32, b"s" * 32
    for i in range(600):     # fill to 60 % with other services
        reg.admit(bytes([i % 256, i // 256]) * 16, b"o" * 31 + bytes([i % 7]), i * 7919, 0.0)
    r1 = reg.handle(node, svc, 99, b"", 10.0)
    assert r1.kind == "ticket" and r1.wait > PR338.W_min
    early = reg.handle(node, svc, 99, r1.ticket, 10.0 + r1.wait / 2)
    assert early.ticket == r1.ticket and early.detail.get("early")
    forged = bytearray(r1.ticket)
    forged[-1] ^= 1
    assert reg.handle(node, svc, 99, bytes(forged), 10.0 + r1.wait + 1).detail["waited"] == 0
    assert reg.handle(b"m" * 32, svc, 98, r1.ticket, 10.0 + r1.wait + 1).detail["waited"] == 0
    ok = reg.handle(node, svc, 99, r1.ticket, 10.0 + r1.wait + 1)
    assert ok.kind == "admit"
    out.append("tickets: early -> same bytes back; forged or other node -> no credit; on time -> admit")
    replay = Registrar(PR338, key=b"k")
    for i in range(600):
        replay.admit(bytes([i % 256, i // 256]) * 16, b"o" * 31 + bytes([i % 7]), i * 7919, 0.0)
    t1 = replay.handle(node, svc, 99, b"", 10.0)
    big = replay.handle(node, svc, 99, t1.ticket, 10.0 + t1.wait + 0.5)  # credited (and remembered)
    if big.kind == "ticket":
        again = replay.handle(node, svc, 99, t1.ticket, 10.0 + t1.wait + 1.0)
        assert again.detail["waited"] == 0
    out.append("a credited ticket presented again within UsedTicketTTL credits nothing")
    # PR #338 vectors round-trip.
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        report_vectors()
    assert packets.decode_enr(PR338_ENR)["valid"]
    assert packets.build_enr(packets.NODE_A_KEY, 1, packets.decode_enr(PR338_ENR)["pairs"]) == PR338_ENR
    out.append("PR #338 vectors: 8 messages decode and re-encode; the ENR re-signs to the same bytes")
    return out


def main() -> None:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", default="all",
                    choices=["waiting", "iptree", "registrar", "network", "vectors", "all", "selftest"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--hours", type=float, default=6.0, help="registrar run length")
    ap.add_argument("--quick", action="store_true", help="smaller network run")
    ap.add_argument("--variant", choices=list(VARIANTS), help="only for 'waiting': print one variant")
    args = ap.parse_args()
    if args.cmd == "selftest":
        for line in selftest():
            print(line)
        print("topdisc selftest: OK")
        return
    if args.cmd in ("waiting", "all"):
        report_waiting()
    if args.cmd in ("iptree", "all"):
        report_iptree(args.seed)
    if args.cmd in ("vectors", "all"):
        report_vectors()
    if args.cmd in ("registrar", "all"):
        report_registrar(args.seed, args.hours)
    if args.cmd in ("network", "all"):
        report_network(args.seed, args.quick)


if __name__ == "__main__":
    main()

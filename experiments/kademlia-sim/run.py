"""Experiments on the Kademlia discovery model in kad.py.

  python run.py buckets      Part 1: routing-table occupancy for N = 1,000 ... 100,000
  python run.py lookup       Part 2: discv4 vs discv5 lookups, k / alpha sweep, churn
  python run.py sybil        Part 3a: attacker owns a random fraction f of the IDs
  python run.py eclipse      Part 3b+c: mined IDs near a victim, and the geth countermeasures
  python run.py walkthrough  Part 4: one lookup step by step in a 6-bit ID space
  python run.py selftest     kad.py tests plus experiment-level checks
Common options: --seed S (default 1), --quick (fewer lookups / trials). Every command prints a table
and writes the same text to results/<command>.txt (lookup also writes results/lookup.csv).

Eclipse model (Part 3b/c), see README for sources: the attacker has S /24 subnets (default 2, as in
Marcus et al. 2018 and Henningsen et al. 2019) and runs any number of node IDs on them. It mines k IDs
for each of the victim's `depth` farthest buckets (an ID at depth j costs about 2^(j+1) hashes) and a
pool of random IDs. It pings the victim from the mined IDs whenever the victim accepts pings, and
when asked FINDNODE it answers with the IDs from its own pool closest to the target ("false
friends"). Honest nodes answer honestly from their ideal tables, which do not contain attacker IDs.
The victim restarts with 4 bootnodes and seeds its table with lookup(self) + 3 random-target lookups;
every node that answers during seeding is offered to the table.
"""
from __future__ import annotations

import argparse
import csv
import math
import random
import statistics as st
import time
from pathlib import Path

from kad import (ALPHA, BITS, K, Network, RoutingTable, id_at_log_distance, log_distance, lookup,
                 make_ask, selftest as kad_selftest, unique_ids)

RESULTS = Path(__file__).parent / "results"
HASH_RATE = 35_000  # keys+hashes per second on a laptop, Henningsen et al. 2019


def table(headers: list[str], rows: list[list]) -> str:
    cells = [headers] + [[f"{c:.3f}" if isinstance(c, float) else str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(headers))]
    lines = ["  ".join(c.rjust(w[i]) for i, c in enumerate(r)) for r in cells]
    lines.insert(1, "  ".join("-" * x for x in w))
    return "\n".join(lines)


class Out:
    def __init__(self, name: str):
        self.name, self.lines = name, []

    def __call__(self, text: str = "") -> None:
        print(text, flush=True)
        self.lines.append(text)

    def save(self) -> None:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{self.name}.txt").write_text("\n".join(self.lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- Part 1
def cmd_buckets(a, out: Out) -> None:
    sizes = [1_000, 10_000, 25_000, 100_000]
    tabs, g17 = {}, {}
    for n in sizes:
        rng = random.Random(a.seed * 1000 + n)
        me = rng.getrandbits(BITS)
        rt, gt = RoutingTable(me), RoutingTable(me, n_buckets=17)
        for x in unique_ids(rng, n):
            rt.add(x)
            gt.add(x)
        tabs[n], g17[n] = rt, gt
    out("Part 1a. One node inserts N random IDs (all alive), k = 16, 256 buckets (one per log-distance)")
    rows = []
    for n in sizes:
        occ = [len(b) for b in tabs[n].buckets]
        rows.append([f"{n:,}", f"{math.log2(n):.1f}", sum(o > 0 for o in occ), sum(o == K for o in occ),
                     sum(occ), sum(len(b) for b in g17[n].buckets)])
    out(table(["N", "log2 N", "non-empty buckets", "full buckets", "entries (256 b.)", "entries (geth 17 b.)"], rows))
    out()
    out("Part 1b. Entries per bucket; bucket d holds nodes at log-distance d (expected available: N / 2^(257-d))")
    rows = []
    for d in range(BITS, BITS - 22, -1):
        rows.append([d, BITS - d] + [len(tabs[n].buckets[d - 1]) for n in sizes])
    rows.append(["<= 234", ">= 22"] + [sum(len(b) for b in tabs[n].buckets[:BITS - 22]) for n in sizes])
    out(table(["log-dist d", "depth 256-d"] + [f"N={n:,}" for n in sizes], rows))


# ---------------------------------------------------------------- Part 2
def run_lookups(net: Network, style: str, k: int, alpha: int, churn: float, n_lookups: int, seed: int) -> dict:
    rng = random.Random(seed)
    dead = set(rng.sample(net.ids, int(churn * len(net.ids))))
    alive = lambda n: n not in dead
    live_ids = [n for n in net.ids if alive(n)]
    ask = make_ask(net, style[:2], k, alive if style.endswith("live") else None)
    rounds, hops, msgs, touts, exact, overlap = [], [], [], [], 0, []
    for _ in range(n_lookups):
        src, tgt = rng.choice(live_ids), rng.getrandbits(BITS)
        r = lookup(tgt, net.answer_v4(src, tgt, k), k, alpha, ask, alive, self_id=src)
        ranked = net.closest(tgt, k, keep=lambda n: alive(n) and n != src)
        true = set(ranked)
        hops.append(r.first_seen.get(ranked[0], r.rounds + 1))  # round the closest live node was learned
        rounds.append(r.rounds)
        msgs.append(r.messages)
        touts.append(r.timeouts)
        exact += set(r.found) == true
        overlap.append(len(true & set(r.found)) / k)
    return dict(hops=st.mean(hops), rounds=st.mean(rounds), p95_rounds=sorted(rounds)[int(0.95 * len(rounds))], msgs=st.mean(msgs),
                timeouts=st.mean(touts), exact=exact / n_lookups, overlap=st.mean(overlap))


def cmd_lookup(a, out: Out) -> None:
    n_l = 60 if a.quick else 200
    csv_rows = []
    out(f"Part 2a. Lookups to random targets, k = 16, alpha = 3, {n_l} lookups per row")
    out("churn = share of all nodes that are offline but still listed in tables (they time out)")
    out("style +live = responders leave dead entries out of their answers")
    out("hops = round in which the closest live node was first learned; rounds = rounds until the lookup stops")
    rows = []
    for n in [1_000, 10_000, 100_000]:
        net = Network(unique_ids(random.Random(a.seed + n), n), k=K, seed=a.seed)
        for churn in (0.0, 0.25):
            for style in ("v4", "v5") + (("v4+live", "v5+live") if churn else ()):
                m = run_lookups(net, style, K, ALPHA, churn, n_l, a.seed)
                rows.append([f"{n:,}", churn, style, m["hops"], m["rounds"], m["p95_rounds"], m["msgs"], m["timeouts"],
                             m["exact"], m["overlap"]])
                csv_rows.append(dict(part="2a", N=n, k=K, alpha=ALPHA, churn=churn, style=style, **m))
    hdr = ["N", "churn", "style", "hops", "rounds", "p95 rounds", "FINDNODE", "timeouts", "exact k-set", "overlap"]
    out(table(hdr, rows))
    out()
    n = 10_000
    for churn in (0.0, 0.25):
        out(f"Part 2b. Sweep of k and alpha, N = {n:,}, churn = {churn}, {n_l} lookups per row")
        rows = []
        for k in (4, 8, 16, 32):
            net = Network(unique_ids(random.Random(a.seed + n), n), k=k, seed=a.seed)
            for alpha in (1, 3, 6):
                for style in ("v4", "v5"):
                    m = run_lookups(net, style, k, alpha, churn, n_l, a.seed)
                    rows.append([k, alpha, style, m["hops"], m["rounds"], m["msgs"], m["timeouts"], m["exact"], m["overlap"]])
                    csv_rows.append(dict(part="2b", N=n, k=k, alpha=alpha, churn=churn, style=style, **m))
        out(table(["k", "alpha", "style", "hops", "rounds", "FINDNODE", "timeouts", "exact k-set", "overlap"], rows))
        out()
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / "lookup.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0]))
        w.writeheader()
        w.writerows(csv_rows)


# ---------------------------------------------------------------- Part 3a
def cmd_sybil(a, out: Out) -> None:
    n, n_l = 10_000, (60 if a.quick else 200)
    out(f"Part 3a. Attacker owns a random fraction f of N = {n:,} IDs (no mining), discv4, k = 16, alpha = 3")
    out(f"{n_l} lookups from random honest nodes to random targets per row")
    rows = []
    for f in (0.0, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5):
        rng = random.Random(a.seed)
        ids = unique_ids(rng, n)
        bad = set(rng.sample(ids, int(f * n)))
        honest_ids = [x for x in ids if x not in bad]
        net = Network(ids, seed=a.seed)
        bad_net = Network(sorted(bad), seed=a.seed) if bad else None
        fair = make_ask(net, "v4", K)
        liar = lambda node, t: bad_net.closest(t, K) if node in bad else net.answer_v4(node, t, K)
        tshare, fair_s, liar_s, all_bad = [], [], [], 0
        for _ in range(n_l):
            src, tgt = rng.choice(honest_ids), rng.getrandbits(BITS)
            entries = [x for b in net.table(src).values() for x in b]
            tshare.append(sum(x in bad for x in entries) / len(entries))
            start = net.answer_v4(src, tgt, K)
            for ask, acc in ((fair, fair_s), (liar, liar_s)):
                r = lookup(tgt, start, K, ALPHA, ask, self_id=src)
                acc.append(sum(x in bad for x in r.found) / len(r.found))
            all_bad += liar_s[-1] == 1.0
        rows.append([f, st.mean(tshare), st.mean(fair_s), st.mean(liar_s), all_bad / n_l])
    out(table(["f", "table share", "result share (attacker honest)", "result share (attacker lies)",
               "P(all 16 attacker, lies)"], rows))


# ---------------------------------------------------------------- Part 3b/c
def eclipse_trial(seed: int, n_honest: int, subnets: int, depth: int, pool: int, warm: bool, keep_old: bool,
                  seed_first: bool, ip_limits: bool, geth17: bool, n_measure: int, later: int = 0) -> dict:
    rng = random.Random(seed)
    honest = unique_ids(rng, n_honest)
    victim = rng.getrandbits(BITS)
    net = Network(honest + [victim], seed=seed)
    mined = [id_at_log_distance(rng, victim, BITS - j) for j in range(depth) for _ in range(K)]
    att_ids = mined + unique_ids(rng, pool)
    att_net, bad = Network(att_ids, seed=seed), set(att_ids)
    subnet = {x: i % subnets for i, x in enumerate(att_ids)} | {x: 1000 + i for i, x in enumerate(honest)}
    ask = lambda node, t: att_net.closest(t, K) if node in bad else net.answer_v4(node, t, K)
    tab = RoutingTable(victim, n_buckets=17 if geth17 else None, policy="keep-old" if keep_old else "replace",
                       ip_limits=ip_limits)

    def lookup_from_table(t: int):
        return lookup(t, tab.closest(t, K), K, ALPHA, ask, self_id=victim)

    def seeding() -> None:
        for t in [victim] + [rng.getrandbits(BITS) for _ in range(3)]:
            for x in lookup_from_table(t).responded:
                tab.add(x, subnet[x])

    def attacker_pings() -> None:
        for x in mined:
            tab.add(x, subnet[x])

    if warm:  # long-running node that has seen every honest node
        for x in rng.sample(honest, len(honest)):
            tab.add(x, subnet[x])
    else:     # restart: 4 bootnodes, then seeding; the attacker pings whenever it is allowed to
        for x in rng.sample(honest, 4):
            tab.add(x, subnet[x])
        if not seed_first:
            attacker_pings()
        seeding()
    attacker_pings()
    for _ in range(later):  # table refresh: more random lookups, the attacker keeps pinging
        for x in lookup_from_table(rng.getrandbits(BITS)).responded:
            tab.add(x, subnet[x])
        attacker_pings()
    entries = tab.entries()
    found = lookup_from_table(victim).found
    self_share = sum(x in bad for x in found) / len(found)
    shares, poisoned = [], 0
    for _ in range(n_measure):
        found = lookup_from_table(rng.getrandbits(BITS)).found
        shares.append(sum(x in bad for x in found) / len(found))
        poisoned += shares[-1] == 1.0
    return dict(entries=len(entries), bad=sum(x in bad for x in entries),
                table_share=sum(x in bad for x in entries) / len(entries),
                lookup_share=st.mean(shares), poisoned=poisoned / n_measure, self_share=self_share)


def mining_cost(depth: int) -> float:
    return sum(K * 2 ** (j + 1) for j in range(depth))


def avg_trials(trials: int, seed: int, **kw) -> dict:
    rs = [eclipse_trial(seed * 100 + i, **kw) for i in range(trials)]
    return {key: st.mean(r[key] for r in rs) for key in rs[0]}


def cmd_eclipse(a, out: Out) -> None:
    n, trials, n_m = 10_000, (3 if a.quick else 10), 20
    pool = a.pool
    # --- 3b: how many mined IDs fill the victim's near buckets
    rng = random.Random(a.seed)
    me = rng.getrandbits(BITS)
    rt = RoutingTable(me)
    for x in unique_ids(rng, n):
        rt.add(x)
    out(f"Part 3b. Warm victim table (has seen all N = {n:,} honest nodes, 256 buckets, k = 16):")
    out("free slots per depth, and mined IDs / hashes the attacker needs to fill every bucket down to that depth")
    rows, cum_ids, cum_h = [], 0, 0.0
    for j in range(0, 29):
        have = len(rt.buckets[BITS - j - 1])
        cum_ids += K - have
        cum_h += (K - have) * 2 ** (j + 1)
        if j < 18 or j % 2 == 0:
            rows.append([j, BITS - j, have, K - have, cum_ids, f"{cum_h:.2e}", f"{cum_h / HASH_RATE / 3600:.2f}"])
    out(table(["depth j", "log-dist", "honest", "free", "attacker IDs (cum.)", "hashes (cum.)", f"hours at {HASH_RATE:,}/s"], rows))
    out()
    out(f"Attacker mines 16 IDs for each of the victim's J farthest buckets and pings (warm table, keep-old, "
        f"no IP limits, 2 subnets); lying answers from a pool of {pool:,} IDs; {trials} trials x {n_m} random lookups")
    rows = []
    for depth, g17 in ((17, False), (24, False), (24, True)):
        m = avg_trials(trials, a.seed, n_honest=n, subnets=2, depth=depth, pool=pool, warm=True, keep_old=True,
                       seed_first=True, ip_limits=False, geth17=g17, n_measure=n_m)
        rows.append([depth, 17 if g17 else 256, depth * K, f"{mining_cost(depth):.1e}", m["entries"], m["bad"],
                     m["table_share"], m["lookup_share"], m["self_share"]])
    out(table(["J", "buckets", "IDs mined", "hashes", "table entries", "attacker entries", "table share",
               "random-lookup share", "lookup(self) share"], rows))
    out()
    # --- 3c: countermeasures on a restarting victim
    depth, s = 17, a.subnets
    out(f"Part 3c. Restarting victim, N = {n:,} honest; attacker: {s} /24 subnets, {depth * K} mined IDs "
        f"({depth} buckets x 16, ~{mining_cost(depth):.1e} hashes = {mining_cost(depth) / HASH_RATE / 60:.0f} min), "
        f"pool {pool:,}; {trials} trials x {n_m} random lookups")
    base = dict(keep_old=False, seed_first=False, ip_limits=False, geth17=False)
    names = dict(keep_old="keep old live nodes", seed_first="seed (self + 3 random lookups) first",
                 ip_limits="/24 limits 2 per bucket, 10 per table", geth17="17 buckets (geth 1.8.0)")
    configs = [("none", base)] + [(f"only: {v}", base | {k: True}) for k, v in names.items()]
    configs.append(("keep-old + seed-first + /24 limits", base | dict(keep_old=True, seed_first=True, ip_limits=True)))
    configs.append(("all four (geth 1.8.0-like)", {k: True for k in base}))
    for later in (0, 30):
        out(f"Table measured {'right after seeding' if later == 0 else f'after {later} further refresh lookups'}")
        rows = []
        for name, cm in configs:
            m = avg_trials(trials, a.seed, n_honest=n, subnets=s, depth=depth, pool=pool, warm=False, n_measure=n_m,
                           later=later, **cm)
            rows.append([name, m["entries"], m["bad"], m["table_share"], m["lookup_share"], m["poisoned"]])
        out(table(["countermeasures", "entries", "attacker", "table share", "lookup-result share",
                   "P(lookup all attacker)"], rows))
        out()


# ---------------------------------------------------------------- Part 4
def cmd_walkthrough(a, out: Out) -> None:
    bits, n, k, alpha = 6, 20, 3, 2
    b = lambda x: format(x, f"0{bits}b")
    best = None
    for s in range(a.seed, a.seed + 200):  # pick the first seed whose lookup needs >= 3 rounds
        rng = random.Random(s)
        ids = rng.sample(range(2 ** bits), n)
        net = Network(ids, k=k, bits=bits, seed=s)
        src, tgt = ids[0], rng.choice([x for x in range(2 ** bits) if x not in ids])
        ask = make_ask(net, a.style, k)
        r = lookup(tgt, net.answer_v4(src, tgt, k), k, alpha, ask, self_id=src)
        if r.rounds >= 3:
            best = (s, ids, net, src, tgt, ask)
            break
    s, ids, net, src, tgt, ask = best
    out(f"Walk-through ({a.style}): {bits}-bit IDs, {n} nodes, k = {k}, alpha = {alpha} (seed {s})")
    out(f"Nodes: {' '.join(b(x) for x in sorted(ids))}")
    out(f"Lookup by node {b(src)} for target {b(tgt)}. Distance = XOR, shown in decimal.")
    out(f"Routing table of {b(src)} (bucket = log-distance from {b(src)}):")
    for d, entries in sorted(net.table(src).items(), reverse=True):
        out(f"  bucket {d}: " + ", ".join(b(x) for x in entries))
    start = net.answer_v4(src, tgt, k)
    out(f"Start: the {k} closest table entries to the target: "
        + ", ".join(f"{b(x)} (d={x ^ tgt})" for x in start))

    def trace(rnd, replies, best_list, asked):
        out(f"Round {rnd}:")
        for node, ans in replies.items():
            q = f"distances {lookup_distances_str(tgt, node, bits)}" if a.style == "v5" else f"closest to {b(tgt)}"
            out(f"  ask {b(node)} (d={node ^ tgt}) for {q} -> " + (", ".join(f"{b(x)} (d={x ^ tgt})" for x in ans) or "(no nodes at these distances)"))
        out("  candidates now: " + ", ".join(f"{b(x)} (d={x ^ tgt}){'*' if x in asked else ''}" for x in best_list)
            + "   (* = already asked)")

    r = lookup(tgt, start, k, alpha, ask, self_id=src, trace=trace)
    true = net.closest(tgt, k, keep=lambda x: x != src)
    out(f"Stop: all {k} closest candidates have been asked. Result: " + ", ".join(b(x) for x in r.found))
    out(f"{r.rounds} rounds, {r.messages} FINDNODE messages. True {k} closest: " + ", ".join(b(x) for x in true)
        + (" -> found exactly." if set(true) == set(r.found) else " -> MISSED some."))


def lookup_distances_str(tgt: int, node: int, bits: int) -> str:
    from kad import lookup_distances
    return str(lookup_distances(tgt, node, bits))


# ---------------------------------------------------------------- self-test
def cmd_selftest(a, out: Out) -> None:
    kad_selftest()
    rng = random.Random(3)
    me, ids = rng.getrandbits(BITS), unique_ids(rng, 1000)
    rt = RoutingTable(me)
    for x in ids:
        rt.add(x)
    used = sum(1 for b_ in rt.buckets if b_)
    assert abs(used - math.log2(1000)) <= 5, used                       # about log2 N buckets in use
    assert len(rt.buckets[BITS - 1]) == K and sum(len(b_) for b_ in rt.buckets) < 1000
    net = Network(ids, seed=1)
    m = run_lookups(net, "v4", K, ALPHA, 0.0, 40, 1)
    assert m["exact"] >= 0.95 and m["timeouts"] == 0 and 1 <= m["rounds"] <= 10, m
    m = run_lookups(net, "v4", K, ALPHA, 0.3, 40, 1)
    assert m["timeouts"] > 0 and m["overlap"] >= 0.8, m
    kw = dict(n_honest=2000, subnets=2, depth=17, pool=4096, warm=False, n_measure=5)
    none = eclipse_trial(1, keep_old=False, seed_first=False, ip_limits=False, geth17=False, **kw)
    assert none["table_share"] > 0.9, none                               # Marcus et al.: table owned
    lim = eclipse_trial(1, keep_old=True, seed_first=True, ip_limits=True, geth17=True, **kw)
    assert lim["bad"] <= 10 * 2, lim                                     # /24 table limit holds
    assert mining_cost(17) == 16 * (2 ** 18 - 2)
    out("run.py selftest: all checks passed")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["buckets", "lookup", "sybil", "eclipse", "walkthrough", "selftest"])
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--style", choices=["v4", "v5"], default="v4", help="walkthrough lookup style")
    p.add_argument("--subnets", type=int, default=2, help="attacker /24 subnets in Part 3c")
    p.add_argument("--pool", type=int, default=2 ** 16, help="attacker's pool of random IDs for lying answers")
    a = p.parse_args()
    name = a.command + ("_v5" if a.command == "walkthrough" and a.style == "v5" else "")
    name += "_quick" if a.quick else ""
    name += f"_s{a.subnets}" if a.command == "eclipse" and a.subnets != 2 else ""
    name += f"_pool{a.pool}" if a.command == "eclipse" and a.pool != 2 ** 16 else ""
    out = Out(name)
    t0 = time.perf_counter()
    globals()[f"cmd_{a.command}"](a, out)
    out(f"\n(run time {time.perf_counter() - t0:.1f} s, seed {a.seed})")
    if a.command != "selftest":
        out.save()


if __name__ == "__main__":
    main()

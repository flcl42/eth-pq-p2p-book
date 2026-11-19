# Kademlia node discovery: tables, lookups, Sybil and eclipse attacks

## Question

How does the Kademlia-style discovery used by Ethereum (discv4 and discv5: 256-bit IDs, XOR distance,
k = 16, alpha = 3) organize a node's routing table, how quickly does an iterative lookup converge, and how
cheaply can an attacker who mines node IDs take over a victim's table and lookups? Which of the
countermeasures that geth adopted after the 2018 and 2019 eclipse papers help, and which do not?

## Model

| File | What it contains |
|---|---|
| `kad.py` | XOR and log-distance, an explicit `RoutingTable` (k-buckets, eviction policy, /24 limits, geth's 17-bucket layout), a `Network` with implicit "ideal" tables for every node, discv4 and discv5 FINDNODE answers, the iterative `lookup`, and self-tests |
| `run.py` | The experiments (`buckets`, `lookup`, `sybil`, `eclipse`, `walkthrough`, `selftest`), with output to `results/` |

- **IDs and distance.** IDs are random 256-bit integers (6-bit in the walk-through). The distance is
  `a XOR b`. The log-distance is the bit length of `a XOR b`, so it is 256 for half of all IDs, 255 for a
  quarter, and so on. "Depth" j = 256 - log-distance counts the buckets from the far end.
- **Explicit table** (Part 1, and the victim in Part 3). There is one bucket per log-distance, or geth's 17
  buckets (since 1.8.0), in which all log-distances <= 240 share bucket 0. Each bucket holds k = 16 entries,
  oldest first. When a bucket is full, the oldest entry is pinged and kept if alive ("keep-old", the
  Kademlia rule). The alternative is to evict it anyway ("replace", a naive policy used as a contrast). An
  optional limit allows at most 2 entries per /24 subnet per bucket and 10 per table. There is no
  replacement cache.
- **Ideal tables** (Parts 2 and 3). Bucket d of node x is a random sample of up to k of the nodes at
  log-distance d from x. This is the state that keep-old insertion reaches when nodes arrive in random order
  and stay alive. It lets 100,000 nodes be simulated without 100,000 explicit tables.
- **Lookup.** The lookup runs in synchronous rounds: ask the alpha closest candidates that have not yet
  been asked, merge the answers, and stop when the k closest live candidates have all been asked. A dead
  node is asked, times out and is dropped. "rounds" counts these rounds. "hops" is the round in which the
  true closest node was first learned (0 means it was already in the initiator's table).
- **FINDNODE.** In discv4 a node returns the k entries of its table closest to the target. In discv5 the
  asker requests the log-distances `[d, d+1, d-1]` with `d = logdist(target, responder)`, and the responder
  returns the entries of those buckets, capped at k = 16. These two rules follow geth's `lookupDistances`
  and its 16-node response limit. Both rules come from the geth source (`p2p/discover/v5_udp.go`), not from
  `sources/notes/`; check them before quoting.
- **Churn.** A share of all nodes is offline but still listed in tables, because the model has no
  revalidation. With the `+live` style, responders leave dead entries out of their answers. That is the
  discv5 rule "liveness-verified nodes only in NODES responses" (`sources/notes/discord-discovery-sync.md`
  section 4.10), and geth's discv4 handler also prefers live nodes (from the geth source).
- **Attacker** (Part 3). The attacker holds S /24 subnets (default 2) and runs any number of IDs on them,
  because IDs are free keys. It mines k IDs for each of the victim's J farthest buckets: an ID at depth j
  takes about 2^(j+1) hashes. It also keeps a pool of 65,536 random IDs. It pings the victim from the mined
  IDs whenever the victim accepts pings. When asked FINDNODE, it answers with the pool IDs closest to the
  target ("false friends"), which are live because the attacker runs them. Honest tables contain no
  attacker IDs.
- **Victim restart** (Part 3c). The victim starts with 4 bootnodes, then seeds with lookup(self) plus
  lookups to 3 random targets. Every node that answers is offered to the table. The countermeasures, as
  described in `sources/notes/el-networking.md` section 3.18 and decision D7, and in
  `sources/notes/p2p-foundations-attacks-alternatives.md` section 3.7, are modelled as follows:
  1. **keep-old**: live old entries are never evicted (discv5 guidance: "prefer long-lived nodes").
  2. **seed-first**: no unsolicited pings are accepted until lookup(self) and the 3 random-target lookups
     have finished (Marcus et al. CM5/CM6, live in geth 1.8.0).
  3. **/24 limits**: 2 per bucket and 10 per table (geth 1.8.0; Marcus et al. CM2 "not as proposed").
  4. **17 buckets** (geth 1.8.0).

**Left out:** wire formats, handshakes and bonding, timing (a round stands in for one round trip),
revalidation, the replacement cache, NAT, ENRs, the TCP layer (inbound and outbound slot caps, geth
1.9.0's 30 s inbound throttle), the 2025-2026 geth defences (random peer dropper, CHAMP), the clock attack,
DNS lists, and discv5's topic and disjoint-lookup ideas.

## How to run

From `experiments/kademlia-sim/` (Python 3.13, standard library only):

```
python run.py selftest                  # kad.py tests + experiment checks          ~0.2 s
python run.py walkthrough               # Part 4, discv4                            <0.1 s
python run.py walkthrough --style v5    # Part 4, discv5                            <0.1 s
python run.py buckets                   # Part 1                                    ~0.3 s
python run.py lookup                    # Part 2 (also results/lookup.csv)          ~12 s
python run.py sybil                     # Part 3a                                   ~3 s
python run.py eclipse                   # Part 3b + 3c                              ~18 s
```

Options: `--seed S` (default 1), `--quick` (fewer lookups and trials), `--subnets S` and `--pool P`
(attacker in `eclipse`). Run times are wall-clock on the author's Windows laptop. Every command writes its
output to `results/<command>.txt`. The same command with the same seed gives the same output.

Self-test output:

```
kad.py selftest: all checks passed
run.py selftest: all checks passed
```

The checks cover:
- the log-distance on known values, and mined IDs landing at the requested log-distance;
- geth's `lookupDistances` order;
- the subtree-based exact k-closest search against brute force;
- every bucket entry sitting at the right log-distance;
- keep-old keeping a live node and replace evicting it;
- the /24 limit stopping one subnet at exactly 10 entries;
- the geth 17-bucket mapping;
- lookups without churn finding the true k closest (at least 28 of 30 for v4, at least 22 of 30 for v5,
  which is a sanity bound);
- a dead node never appearing in a result, and messages = answers + timeouts;
- live-only answers making lookups exact again under 20 % churn;
- about log2 N buckets in use;
- the eclipse with no countermeasures owning more than 90 % of the table, and the /24 table limit holding.

## Results

### Part 4: one lookup step by step (6-bit IDs, 20 nodes, k = 3, alpha = 2)

`python run.py walkthrough`:

```
Walk-through (v4): 6-bit IDs, 20 nodes, k = 3, alpha = 2 (seed 6)
Nodes: 000000 000001 000010 001001 001010 001100 010000 010001 010100 010111 011010 011110 011111 100101 101010 101111 110000 110001 111101 111110
Lookup by node 001010 for target 110100. Distance = XOR, shown in decimal.
Routing table of 001010 (bucket = log-distance from 001010):
  bucket 6: 100101, 101111, 101010
  bucket 5: 011111, 010100, 010001
  bucket 4: 000001, 000010, 000000
  bucket 3: 001100
  bucket 2: 001001
Start: the 3 closest table entries to the target: 100101 (d=17), 101111 (d=27), 101010 (d=30)
Round 1:
  ask 100101 (d=17) for closest to 110100 -> 110000 (d=4), 110001 (d=5), 111101 (d=9)
  ask 101111 (d=27) for closest to 110100 -> 110001 (d=5), 111101 (d=9), 111110 (d=10)
  candidates now: 110000 (d=4), 110001 (d=5), 111101 (d=9)   (* = already asked)
Round 2:
  ask 110000 (d=4) for closest to 110100 -> 110001 (d=5), 111101 (d=9), 111110 (d=10)
  ask 110001 (d=5) for closest to 110100 -> 110000 (d=4), 111101 (d=9), 111110 (d=10)
  candidates now: 110000 (d=4)*, 110001 (d=5)*, 111101 (d=9)   (* = already asked)
Round 3:
  ask 111101 (d=9) for closest to 110100 -> 110000 (d=4), 110001 (d=5), 111110 (d=10)
  candidates now: 110000 (d=4)*, 110001 (d=5)*, 111101 (d=9)*   (* = already asked)
Stop: all 3 closest candidates have been asked. Result: 110000, 110001, 111101
3 rounds, 5 FINDNODE messages. True 3 closest: 110000, 110001, 111101 -> found exactly.
```

The asking node 001010 knows nobody in the target's quarter `11xxxx`. Its bucket 6 (the half `1xxxxx`) is
the closest thing it has. One hop into that half is enough to reach nodes that share 3 leading bits with
the target (d = 4, 5). That is the core idea of Kademlia: every hop reaches a table that is finer-grained
around the target. Rounds 2 and 3 discover nothing new. They exist only because the lookup stops when all
k closest candidates have been asked. The same pattern returns at full scale in Part 2.

`python run.py walkthrough --style v5` (a different network, the first seed whose lookup needs 3 rounds):

```
Walk-through (v5): 6-bit IDs, 20 nodes, k = 3, alpha = 2 (seed 3)
Nodes: 000000 000100 001000 001100 001110 010000 010111 011110 100010 100011 100101 100110 101000 101101 110010 111000 111001 111010 111110 111111
Lookup by node 011110 for target 110000. Distance = XOR, shown in decimal.
Routing table of 011110 (bucket = log-distance from 011110):
  bucket 6: 110010, 101101, 111010
  bucket 5: 000100, 001000, 001110
  bucket 4: 010000, 010111
Start: the 3 closest table entries to the target: 110010 (d=2), 111010 (d=10), 101101 (d=29)
Round 1:
  ask 110010 (d=2) for distances [2, 3, 1] -> (no nodes at these distances)
  ask 111010 (d=10) for distances [4, 5, 3] -> 110010 (d=2), 101000 (d=24), 100110 (d=22)
  candidates now: 110010 (d=2)*, 111010 (d=10)*, 100110 (d=22)   (* = already asked)
Round 2:
  ask 100110 (d=22) for distances [5, 6, 4] -> 111001 (d=9), 111110 (d=14), 110010 (d=2)
  candidates now: 110010 (d=2)*, 111001 (d=9), 111010 (d=10)*   (* = already asked)
Round 3:
  ask 111001 (d=9) for distances [4, 5, 3] -> 110010 (d=2), 101101 (d=29), 101000 (d=24)
  candidates now: 110010 (d=2)*, 111001 (d=9)*, 111010 (d=10)*   (* = already asked)
Stop: all 3 closest candidates have been asked. Result: 110010, 111001, 111010
3 rounds, 4 FINDNODE messages. True 3 closest: 110010, 111000, 111001 -> MISSED some.
```

In discv5 the asker does not name the target. It names log-distances from the responder. Node 111010 is
at log-distance 4 from the target, so it is asked for its buckets 4, 5 and 3. The node 111000 (d = 8 from
the target) is at log-distance 2 from 111010. It sits on the responder's own side of the tree, in a bucket
that was not requested. Bucket 5 then fills the 3-node cap with far nodes (d = 22, 24). The lookup ends
without 111000. A discv4 responder would have returned the 3 nodes it knows closest to the target. This is
the mechanism behind discv5's slightly lower exact-match rate in Part 2. With k = 16 the effect is much
smaller than in this tiny example.

### Part 1: routing-table occupancy

`python run.py buckets` (`results/buckets.txt`):

```
Part 1a. One node inserts N random IDs (all alive), k = 16, 256 buckets (one per log-distance)
      N  log2 N  non-empty buckets  full buckets  entries (256 b.)  entries (geth 17 b.)
-------  ------  -----------------  ------------  ----------------  --------------------
  1,000    10.0                 10             5               101                   101
 10,000    13.3                 14             8               162                   162
 25,000    14.6                 15            11               188                   188
100,000    16.6                 17            12               212                   212

Part 1b. Entries per bucket; bucket d holds nodes at log-distance d (expected available: N / 2^(257-d))
log-dist d  depth 256-d  N=1,000  N=10,000  N=25,000  N=100,000
----------  -----------  -------  --------  --------  ---------
       256            0       16        16        16         16
       255            1       16        16        16         16
       254            2       16        16        16         16
       253            3       16        16        16         16
       252            4       16        16        16         16
       251            5       10        16        16         16
       250            6        3        16        16         16
       249            7        3        16        16         16
       248            8        4        13        16         16
       247            9        1        11        16         16
       246           10        0         4        16         16
       245           11        0         3         4         16
       244           12        0         2         3         12
       243           13        0         0         4          3
       242           14        0         1         0          3
       241           15        0         0         0          0
       240           16        0         0         0          1
       239           17        0         0         1          0
       238           18        0         0         0          1
       237           19        0         0         0          0
       236           20        0         0         0          0
       235           21        0         0         0          0
    <= 234        >= 22        0         0         0          0
```

The bucket at depth j can draw from about N / 2^(j+1) nodes. It is full while that number is at least 16,
that is for j up to about log2(N/32), and nearly empty a few steps later. The number of buckets in use is
therefore about log2 N: 10, 14, 15 and 17 for the four network sizes. The other 239 or more of the 256
buckets stay empty. The table holds only 101 to 212 nodes, and it grows by about 16 entries each time N
doubles. Even a node that has seen the whole network therefore knows about 1.6 % of it at N = 10,000 and
0.2 % at N = 100,000. For comparison, Marcus et al. (2018) state that a geth client that inserted
N = 25,000 nodes, roughly the whole network in August 2017, "can expect the table to store only 168 nodes"
(`sources/notes/p2p-foundations-attacks-alternatives.md` section 3.7). This run gives 188 for one random
node. Their figure is an expectation, and the notes do not show how it was computed. Over half the table
sits in the 2 to 4 farthest buckets. geth's 17-bucket layout changes nothing for honest nodes at these
sizes, because almost no honest node is deeper than depth 16. It matters only for an attacker who mines
deep IDs (Part 3b).

### Part 2: iterative lookups

`python run.py lookup` (`results/lookup.txt`, `results/lookup.csv`). 200 lookups per row from random live
nodes to random targets. "exact k-set" is the share of lookups whose result equals the true 16 closest
live nodes. "overlap" is the mean share of those 16 that were found.

```
Part 2a. Lookups to random targets, k = 16, alpha = 3, 200 lookups per row
churn = share of all nodes that are offline but still listed in tables (they time out)
style +live = responders leave dead entries out of their answers
hops = round in which the closest live node was first learned; rounds = rounds until the lookup stops
      N  churn    style   hops  rounds  p95 rounds  FINDNODE  timeouts  exact k-set  overlap
-------  -----  -------  -----  ------  ----------  --------  --------  -----------  -------
  1,000  0.000       v4  0.960   6.415           7    17.840         0        1.000    1.000
  1,000  0.000       v5  0.960   6.415           7    17.850         0        0.965    0.997
  1,000  0.250       v4  1.020   8.570          11    23.430     5.880        0.480    0.950
  1,000  0.250       v5  1.020   8.400          11    23.015     5.795        0.845    0.987
  1,000  0.250  v4+live  1.020   6.505           7    18.310     1.080        1.000    1.000
  1,000  0.250  v5+live  1.020   6.515           7    18.320     1.080        0.945    0.996
 10,000  0.000       v4  1.545   6.915           7    19.220         0        1.000    1.000
 10,000  0.000       v5  1.545   6.915           7    19.220         0        0.970    0.998
 10,000  0.250       v4  1.775   9.230          12    25.460     6.325        0.455    0.946
 10,000  0.250       v5  1.780   8.980          11    24.870     6.220        0.840    0.986
 10,000  0.250  v4+live  1.750   7.075           8    19.865     0.920        1.000    1.000
 10,000  0.250  v5+live  1.755   7.075           8    19.865     0.920        0.950    0.997
100,000  0.000       v4  2.050   7.460           8    20.945         0        1.000    1.000
100,000  0.000       v5  2.055   7.465           8    20.965         0        0.975    0.998
100,000  0.250       v4  2.315   9.925          13    27.435     6.825        0.400    0.944
100,000  0.250       v5  2.315   9.640          12    26.740     6.595        0.860    0.990
100,000  0.250  v4+live  2.245   7.630           8    21.460     0.705        1.000    1.000
100,000  0.250  v5+live  2.245   7.640           8    21.485     0.705        0.955    0.997
```

Convergence is fast and grows only logarithmically. The closest node is learned after about 1, 1.5 and 2
hops at N = 1,000, 10,000 and 100,000, so ten times more nodes cost about half a hop more. With k = 16, each
hop gains about log2(16) = 4 prefix bits, and the initiator's own table already supplies the first ones.
A lookup still takes 6.4 to 7.5 rounds and 18 to 21 FINDNODE messages, almost independent of N. The reason
is the stop rule: all 16 closest candidates must be asked, 3 per round, which alone takes at least 6 rounds.
Most of a lookup is spent confirming the result, not finding it.

With 25 % of table entries stale, each lookup wastes about 6 messages on timeouts and needs 2 to 2.5 more
rounds. Its result still contains about 95 % of the true 16 closest nodes. A discv4 lookup returns exactly
the right set in only 40 % to 48 % of cases. A diagnostic run showed why: the missed nodes are always those
ranked 12th to 16th. Every responder returns the same 16 closest entries, about a quarter of which are dead,
so the live nodes ranked just below 16 appear in nobody's answer. When responders leave dead entries out
(`+live`), the discv4 lookup is exact in every case, and timeouts fall to under one per lookup (the
initiator's own stale entries). Stale answers therefore cost more accuracy than stale tables. discv5
answers are spread over three buckets of the responder, so they are more diverse and suffer less from
stale entries (84 % to 86 % exact). Without churn, discv5 is slightly less exact than discv4 (96.5 % to
97.5 %), for the reason shown in the walk-through. When the requested bucket d is full, the discv4 and
discv5 answers are identical, because all of bucket d is closer to the target than any other entry. That is
why the hops, rounds and messages columns barely differ.

```
Part 2b. Sweep of k and alpha, N = 10,000, churn = 0.0, 200 lookups per row
 k  alpha  style   hops  rounds  FINDNODE  timeouts  exact k-set  overlap
--  -----  -----  -----  ------  --------  --------  -----------  -------
 4      1     v4  2.795   6.320     6.320         0        1.000    1.000
 4      1     v5  2.870   6.555     6.555         0        0.835    0.955
 4      3     v4  2.470   4.005    10.985         0        1.000    1.000
 4      3     v5  2.475   4.080    11.015         0        0.880    0.968
 4      6     v4  2.395   3.680    13.425         0        1.000    1.000
 4      6     v5  2.395   3.740    13.420         0        0.885    0.969
 8      1     v4  2.160   9.575     9.575         0        1.000    1.000
 8      1     v5  2.175   9.645     9.645         0        0.895    0.984
 8      3     v4  1.910   4.660    12.845         0        1.000    1.000
 8      3     v5  1.910   4.710    12.950         0        0.925    0.990
 8      6     v4  1.850   3.575    18.285         0        1.000    1.000
 8      6     v5  1.850   3.615    18.390         0        0.955    0.993
16      1     v4  1.630  16.995    16.995         0        1.000    1.000
16      1     v5  1.645  17.010    17.010         0        0.960    0.997
16      3     v4  1.545   6.915    19.220         0        1.000    1.000
16      3     v5  1.545   6.915    19.220         0        0.970    0.998
16      6     v4  1.505   4.230    23.135         0        1.000    1.000
16      6     v5  1.505   4.275    23.170         0        0.970    0.998
32      1     v4  1.260  32.585    32.585         0        1.000    1.000
32      1     v5  1.285  32.595    32.595         0        1.000    1.000
32      3     v4  1.165  11.875    34.400         0        1.000    1.000
32      3     v5  1.165  11.875    34.400         0        1.000    1.000
32      6     v4  1.130   6.875    37.290         0        1.000    1.000
32      6     v5  1.130   6.875    37.290         0        1.000    1.000

Part 2b. Sweep of k and alpha, N = 10,000, churn = 0.25, 200 lookups per row
 k  alpha  style   hops  rounds  FINDNODE  timeouts  exact k-set  overlap
--  -----  -----  -----  ------  --------  --------  -----------  -------
 4      1     v4  4.405   8.870     8.870     2.110        0.800    0.936
 4      1     v5  4.540   9.210     9.210     2.240        0.615    0.884
 4      3     v4  2.880   4.940    13.100     3.185        0.840    0.949
 4      3     v5  2.915   5.195    13.345     3.265        0.695    0.907
 4      6     v4  2.720   4.505    15.550     3.795        0.860    0.955
 4      6     v5  2.750   4.740    15.770     3.845        0.755    0.922
 8      1     v4  3.270  13.325    13.325     3.295        0.625    0.941
 8      1     v5  3.355  13.030    13.030     3.190        0.690    0.947
 8      3     v4  2.185   6.020    16.045         4        0.675    0.949
 8      3     v5  2.195   5.935    16.035     4.015        0.730    0.954
 8      6     v4  2.025   4.585    21.495     5.385        0.765    0.965
 8      6     v5  2.025   4.565    21.520     5.375        0.815    0.974
16      1     v4  2.680  23.610    23.610     5.875        0.380    0.939
16      1     v5  2.705  22.875    22.875     5.705        0.830    0.984
16      3     v4  1.775   9.230    25.460     6.325        0.455    0.946
16      3     v5  1.780   8.980    24.870     6.220        0.840    0.986
16      6     v4  1.650   6.010    28.995     7.330        0.530    0.952
16      6     v5  1.650   5.935    28.840     7.325        0.870    0.989
32      1     v4  1.925  44.985    44.985    11.235        0.135    0.929
32      1     v5  1.960  43.510    43.510    10.805        0.935    0.997
32      3     v4  1.325  16.095    46.245    11.505        0.240    0.937
32      3     v5  1.330  15.605    45.035    11.160        0.940    0.998
32      6     v4  1.270   9.310    48.815    12.225        0.270    0.946
32      6     v5  1.270   9.075    47.945    11.965        0.950    0.998
```

alpha trades messages for latency. At k = 16, alpha = 1, 3 and 6 need 17.0, 6.9 and 4.2 rounds, and 17.0,
19.2 and 23.1 messages. geth's alpha = 3 removes most of the latency for about 13 % more messages. A larger
k gives fewer hops (2.5 at k = 4 against 1.2 at k = 32, alpha = 3), because each table is finer-grained.
But the stop rule asks every one of the k closest nodes, so messages grow with k: 11, 13, 19 and 34 at
alpha = 3. Small k does not by itself make a lookup fail when there is no churn. The discv4 lookup is
exact for every k, and only discv5 loses accuracy at small k (84 % to 89 % exact at k = 4), where the cap
of k nodes per answer bites hardest. With 25 % stale entries and stale answers, discv4 accuracy falls as k
grows (exact 84 % at k = 4, 13 % to 27 % at k = 32). This is the same crowding-out effect as in Part 2a:
more nodes rank just below the cut. The share of the true set that is found stays at 93 % to 97 %.

### Part 3a: random Sybils (no mining)

`python run.py sybil` (`results/sybil.txt`):

```
Part 3a. Attacker owns a random fraction f of N = 10,000 IDs (no mining), discv4, k = 16, alpha = 3
200 lookups from random honest nodes to random targets per row
    f  table share  result share (attacker honest)  result share (attacker lies)  P(all 16 attacker, lies)
-----  -----------  ------------------------------  ----------------------------  ------------------------
0.000        0.000                           0.000                         0.000                     0.000
0.010        0.010                           0.008                         0.008                     0.000
0.050        0.049                           0.045                         0.045                     0.000
0.100        0.099                           0.102                         0.106                     0.005
0.200        0.198                           0.200                         0.216                     0.020
0.300        0.299                           0.302                         0.352                     0.070
0.500        0.505                           0.507                         0.659                     0.315
```

When the attacker's IDs are random, Kademlia is fair. The attacker's share of a victim's table and of
lookup results equals its share f of the IDs. That holds even when attacker nodes lie by answering with
attacker IDs only, up to f = 0.2. The lie gains little because random attacker IDs are no closer to the
target than honest IDs of the same density. Only when the attacker holds a third to a half of all IDs do
lies lift its share noticeably (0.66 at f = 0.5), and a third of lookups then return only attacker nodes.
Owning many random IDs is therefore an expensive and weak attack. Parts 3b and 3c show that *where* the IDs
lie matters far more than how many there are.

### Part 3b: mined IDs near a victim

`python run.py eclipse`, first part (`results/eclipse.txt`):

```
Part 3b. Warm victim table (has seen all N = 10,000 honest nodes, 256 buckets, k = 16):
free slots per depth, and mined IDs / hashes the attacker needs to fill every bucket down to that depth
depth j  log-dist  honest  free  attacker IDs (cum.)  hashes (cum.)  hours at 35,000/s
-------  --------  ------  ----  -------------------  -------------  -----------------
      0       256      16     0                    0       0.00e+00               0.00
      1       255      16     0                    0       0.00e+00               0.00
      2       254      16     0                    0       0.00e+00               0.00
      3       253      16     0                    0       0.00e+00               0.00
      4       252      16     0                    0       0.00e+00               0.00
      5       251      16     0                    0       0.00e+00               0.00
      6       250      16     0                    0       0.00e+00               0.00
      7       249      16     0                    0       0.00e+00               0.00
      8       248      16     0                    0       0.00e+00               0.00
      9       247       5    11                   11       1.13e+04               0.00
     10       246       2    14                   25       3.99e+04               0.00
     11       245       3    13                   38       9.32e+04               0.00
     12       244       2    14                   52       2.08e+05               0.00
     13       243       1    15                   67       4.54e+05               0.00
     14       242       0    16                   83       9.78e+05               0.01
     15       241       0    16                   99       2.03e+06               0.02
     16       240       0    16                  115       4.12e+06               0.03
     17       239       0    16                  131       8.32e+06               0.07
     18       238       0    16                  147       1.67e+07               0.13
     20       236       0    16                  179       6.70e+07               0.53
     22       234       0    16                  211       2.68e+08               2.13
     24       232       0    16                  243       1.07e+09               8.52
     26       230       0    16                  275       4.29e+09              34.09
     28       228       0    16                  307       1.72e+10             136.35

Attacker mines 16 IDs for each of the victim's J farthest buckets and pings (warm table, keep-old, no IP limits, 2 subnets); lying answers from a pool of 65,536 IDs; 10 trials x 20 random lookups
 J  buckets  IDs mined   hashes  table entries  attacker entries  table share  random-lookup share  lookup(self) share
--  -------  ---------  -------  -------------  ----------------  -----------  -------------------  ------------------
17      256        272  4.2e+06        272.100               109        0.401                0.005               0.988
24      256        384  5.4e+08            384           220.900        0.575                0.000               1.000
24       17        384  5.4e+08            272           108.900        0.400                0.000               1.000
```

Even a long-running victim that has seen all 10,000 honest nodes has free slots from depth 9 onward,
because the network is too small to fill them. Under keep-old the attacker cannot evict honest entries,
but it does not need to: it takes the free slots. Filling every bucket down to depth 16 takes 115 IDs and
about 4 million hashes, roughly 2 minutes at the 35,000 keys and hashes per second that Henningsen et al.
measured on a laptop. Marcus et al. crafted their 272 IDs "in under 15 minutes on a laptop" (both in
`sources/notes/p2p-foundations-attacks-alternatives.md` section 3.7). Each further bucket doubles the
cost, so depth 24 takes about 8.5 hours. With J = 17 the attacker holds 40 % of the warm table. Random
lookups barely touch it (0.5 % of results), because the attacker's entries are all near the victim and
never among the closest to a random target. But lookup(self), which clients use to refresh their
neighbourhood, returns 99 % to 100 % attacker nodes, and a uniform random pick from the table, as in geth
1.9.0's `ReadRandomNodes`, hits an attacker 40 % of the time. geth's 17-bucket layout caps the deep part
of the table at 16 entries: the extra 7 mined buckets (J = 24) raise the attacker's share to 0.575 with
256 buckets but leave it at 0.40 with 17.

### Part 3c: restarting victim and the countermeasures

`python run.py eclipse`, second part. The attacker has 2 /24 subnets, 272 mined IDs and a pool of 65,536
IDs. Each row is the mean of 10 victims × 20 random lookups.

```
Part 3c. Restarting victim, N = 10,000 honest; attacker: 2 /24 subnets, 272 mined IDs (17 buckets x 16, ~4.2e+06 hashes = 2 min), pool 65,536; 10 trials x 20 random lookups
Table measured right after seeding
                            countermeasures  entries  attacker  table share  lookup-result share  P(lookup all attacker)
-------------------------------------------  -------  --------  -----------  -------------------  ----------------------
                                       none  272.600   272.600        1.000                1.000                   1.000
                  only: keep old live nodes  272.600   268.600        0.985                0.993                   0.955
 only: seed (self + 3 random lookups) first  272.100       272        1.000                1.000                   1.000
only: /24 limits 2 per bucket, 10 per table   24.700        20        0.815                0.981                   0.935
              only: 17 buckets (geth 1.8.0)      272       272        1.000                1.000                   1.000
         keep-old + seed-first + /24 limits   73.700        20        0.275                0.385                   0.360
                 all four (geth 1.8.0-like)   73.700        20        0.275                0.385                   0.360

Table measured after 30 further refresh lookups
                            countermeasures  entries  attacker  table share  lookup-result share  P(lookup all attacker)
-------------------------------------------  -------  --------  -----------  -------------------  ----------------------
                                       none  272.600   272.600        1.000                1.000                   1.000
                  only: keep old live nodes  272.600   268.600        0.985                0.989                   0.930
 only: seed (self + 3 random lookups) first  272.100       272        1.000                1.000                   1.000
only: /24 limits 2 per bucket, 10 per table   36.600        20        0.594                0.853                   0.820
              only: 17 buckets (geth 1.8.0)      272       272        1.000                1.000                   1.000
         keep-old + seed-first + /24 limits       81        20        0.249                0.303                   0.295
                 all four (geth 1.8.0-like)       81        20        0.249                0.303                   0.295
```

- **No countermeasures.** Two IP addresses and 2 minutes of mining give the attacker the whole table.
  Every lookup then returns only attacker nodes, which is a complete eclipse. This reproduces, in
  simplified form, the "owning the table" attack of Marcus et al. on pre-1.8 geth.
- **No single countermeasure helps.** Keep-old alone protects whoever arrived first, and after a restart
  that is the attacker. Seed-first alone puts honest nodes in first, but with naive eviction the
  attacker's later pings push them out. The /24 limit alone caps the attacker at 20 entries. But the
  seeding lookups are already poisoned, so the victim finds almost no honest nodes, and 82 % to 94 % of
  lookups still return only attacker nodes. 17 buckets alone does nothing against an attacker who mines
  only 17 buckets.
- **Combined defences.** Keep-old, seed-first and /24 limits together help because they complement each
  other: honest nodes get in first, stay, and the attacker's entries are capped. The attacker's table
  share falls to 25 % to 28 %. The 17-bucket layout adds nothing here.
- **Lookups remain poisoned.** Even with all four defences, 30 % to 36 % of random lookups return *only*
  attacker nodes. The table limit caps how many attacker *entries* the victim stores. It does not stop a
  lookup from following lying answers. As soon as one attacker node is among the first nodes asked, it
  answers with pool IDs that are closer to the target than any honest node: 65,536 pool IDs against
  10,000 honest nodes is about 2.7 more shared prefix bits. From then on only attacker IDs are asked.
- **Agreement with the history.** This matches the history in `sources/notes/el-networking.md` section
  3.18. The /24 limits did not prevent the False Friends eclipse (2019), which used only two IPs in
  distinct /24s and pre-computed IDs so as to always return the closest IDs in lookups, and "the lookup
  buffer remained exploitable" after geth 1.9.0.

Two extra runs checked how the attacker's parameters move the after-refresh "all four" row
(`results/eclipse_pool4096.txt`, `results/eclipse_s8.txt`):
- **Smaller pool** (4,096 IDs, fewer than the honest nodes): the fully poisoned share falls from 0.295 to
  0.230.
- **8 subnets** instead of 2: the table limit allows 80 attacker entries, and the table share rises to
  0.591. Fully poisoned lookups barely change (0.330), because most attacker entries sit near the victim.

**Simulated against measured.** None of these numbers is a measurement of the Ethereum network. The
published measurements are the following:
- Marcus et al. eclipsed geth with 2 hosts (one IP each) and 272 IDs.
- Henningsen et al. eclipsed patched geth 1.8.x in 45 of 50 attacks on restarted victims within 24 h,
  three quarters of them in about 60 minutes.
- Shi et al. (2026) still eclipsed post-Merge nodes on restart.

The sources for all three are in `sources/notes/el-networking.md` section 3.18 and
`sources/notes/p2p-foundations-attacks-alternatives.md` section 3.7. The simulation explains the mechanism
behind these results: table limits without lookup protection. It does not predict their success rates,
which depend on connection slots, timing and churn, none of which the simulation models.

## What to try next

- `python run.py eclipse --subnets 8` (done above), then `--subnets 32`. The /24 limits are per subnet
  (2 per bucket, 10 per table), so the attacker's table share and the lookup poisoning rise with its
  number of subnets. The defence rests on the attacker having few subnets.
- `python run.py eclipse --pool 1024` and `python run.py eclipse --pool 262144 --quick` (the larger pool
  is slower).
  The lookup-poisoning rate rises with the pool size, because the lies get closer to every target.
  Henningsen et al. pre-computed 5 × 10^6 IDs in 2.5 minutes.
- In `cmd_lookup`, add 0.5 to the churn levels `(0.0, 0.25)` and compare `v4` with `v4+live`. Expect the stale-answer effect on
  exactness to grow sharply while the live-only variant stays almost exact. This shows why discv5 insists
  on returning only verified-live nodes.
- In `cmd_lookup`, raise alpha to 16 at k = 16. Rounds drop towards the hop count (about 2) while messages
  rise. This is the latency-against-traffic trade-off a client designer chooses.

## Limits

- **Single victim, honest network otherwise clean.** Attacker IDs are inserted only into the victim's
  table. A real attacker would also seed honest tables, which helps it, and would face revalidation,
  which hurts it.
- **No transport layer.** Being in the table or in a lookup result is not the same as being connected.
  The model does not include geth's outbound and inbound slot split, its inbound throttle or the dialer,
  so "P(lookup all attacker)" is a dial-candidate measure, not an eclipse probability.
- **Ideal tables and synchronous rounds.** Real tables are shaped by arrival order and revalidation. Real
  lookups keep alpha requests in flight asynchronously, and latency depends on the RTT of each hop, not on
  rounds.
- **Simplified discv5.** There are no sessions, topic discovery or disjoint lookups (the discv5 theory
  document says lookups "may be adapted" to use disjoint paths against this very attack; recommending
  them was agreed in devp2p issue #141 in 2020). The response cap of 16 and the 3 distances
  follow geth.
- **Simplified countermeasures.** Only the table-side countermeasures are modelled. geth 1.8.0's inbound
  cap, 1.9.0's 30 s throttle and peer count increase, and the 2025-2026 random dropper and CHAMP are not.
- **Mining cost.** Cost is counted in expected hash trials of 2^(j+1) per ID at depth j, at the
  35,000 per second rate of Henningsen et al.; the real cost depends on hardware.

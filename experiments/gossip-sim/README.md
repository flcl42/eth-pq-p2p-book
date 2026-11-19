# gossip-sim: how one message spreads through a peer-to-peer network

## Question

How fast, and at what bandwidth cost, does one message (a 1 kB attestation up to a 2 MB block) reach every node
under seven broadcast strategies: flooding, a gossipsub mesh with and without IDONTWANT, announce-and-pull,
the execution-layer "push to sqrt(peers)" rule, and two erasure-coded broadcasts modelled on ethp2p (Reed-Solomon
chunks and random linear network coding)? And what happens when 20 % of the nodes silently drop everything?

## Model

One file, `gossip_sim.py`: a discrete-event simulator with one event queue (timestamps in seconds).

**Network** (shared reference values of `experiments/GUIDE.md`)

| Item | Value used |
|---|---|
| Nodes | 10,000 (`--quick`: 2,000) |
| Peers | each node dials 50 random others, links are bidirectional, so about 100 peers per node |
| Regions | NA 35 %, EU 45 %, AS 15 %, OC 5 %; neighbours NA-EU, EU-AS, AS-OC |
| One-way delay | same region 10-30 ms, neighbouring regions 40-80 ms, other pairs 120-200 ms. Inside a range: `lo + (hi-lo) * (j_u + j_v) / 2`, with one random "distance from the backbone" `j` in [0, 1) per node (deterministic, no per-link table) |
| Bandwidth | home node 20 Mbit/s up / 100 Mbit/s down; data-centre node 1 Gbit/s both ways; default 50 % home nodes (`--home-share`) |
| Publisher | a random home node (`--publisher dc` for a data-centre publisher) |
| Validation | full-message strategies: 2 ms per hop below 50 kB, 20 ms at and above, before forwarding. Coded strategies: chunk check free, the same delay once after the k-th useful chunk (decode + validate) |

**Links.** Every node has one upload link that sends one transmission at a time: B bytes hold it for
`8B / up` seconds, then the bytes need one link delay. The receiver's download link is a second bottleneck: transfers
that reach it at the same time are serialised at `down` bit/s. A transmission that has started always completes; a
queued one can be cancelled. Control messages (IHAVE, IWANT, IDONTWANT, ANNOUNCE, REQUEST, BITMAP, COMPLETE, rank
updates) cost one link delay, are counted, and use no bandwidth.

**Strategies**

| Name | What a node does | Stopping rule |
|---|---|---|
| `flood` | on first receipt (after validation) queue the full message to every peer it has not received it from | none |
| `mesh` | gossipsub v1.1. Mesh of D = 8 (bounds 6-12) built by random GRAFTs. Eager push to mesh peers on first receipt. Lazy path: at heartbeats (every 0.7 s, random phase per node) for 3 heartbeats, send IHAVE to max(6, 25 % of non-mesh peers); a node that lacks the message sends IWANT to the first announcer and retries another after 3 s | none |
| `mesh+idontwant` | as `mesh`, plus gossipsub v1.2: on first arrival of a message larger than 1 kB, send IDONTWANT to mesh peers; a peer drops a queued send to that node if the IDONTWANT came before the send started | IDONTWANT |
| `announce-pull` | on first receipt, send ANNOUNCE to mesh peers; a node that lacks the message REQUESTs it from the first announcer, retries the next announcer after 1 s (`--pull-timeout`) | pull only |
| `sqrt-push` | full copy to round(sqrt(peers)) ~ 10 random peers, ANNOUNCE to all other peers; pull as above (devp2p `eth` transaction rule) | pull only |
| `rs-chunks` | ethp2p RS strategy (spec 003): k data + k parity chunks (indices only, no real coding), sent over the mesh; emit planner = least-allocated chunk first, ties broken by a per-relay random priority; a relay sends each chunk at most ForwardMultiplier = 4 times; havelist bitmaps once 50 % of n chunks are held; after k distinct chunks the node stops accepting (stage Decoding), sends COMPLETE to its mesh peers, decodes, then holds all n chunks and keeps serving | COMPLETE + bitmaps |
| `rlnc` | ethp2p RLNC strategy (spec 004), one generation of k chunks: the origin sends unit vectors first, then random combinations; relays always recode a fresh random combination of what they hold; forward budget 4 per innovative chunk (decoded nodes exempt); interaction bound sent + received(peer) < own rank; rank update (HaveList) to every mesh peer on each innovative chunk; at rank k: COMPLETE, decode | COMPLETE |

Coded strategies serve their mesh peers round-robin, one chunk at a time on the upload link, and keep at most
`--window` (default 1) chunks in flight to each peer until they arrive (a simple stand-in for QUIC flow control and
ethp2p's "one chunk at a time per peer").

**RLNC innovation is exact, not probabilistic.** Every node keeps its coefficient vectors in reduced row-echelon form
over GF(65521) (numpy, one Gauss-Jordan step per received chunk), so "innovative" means "the rank went up". A
probabilistic model would need to know whether the sender's subspace is contained in the receiver's, which is
exactly what rank tracking computes; with k <= 64 the cost is small. ethp2p uses Ristretto255 scalars (q ~ 2^252),
where a random combination fails to be innovative only when the subspaces are nested; q = 65521 gives the same
behaviour (chance of an unlucky combination ~ 1.5e-5). `--field-prime 251` shows the GF(2^8)-sized effect.

**Faulty nodes** (`faulty` experiment, 20 %): they receive everything, forward nothing and send no control messages.
Times and coverage are measured over honest nodes only.

**Left out**: packet loss, TCP/QUIC congestion control and slow start, message signing, peer scoring, mesh
maintenance during the broadcast (the mesh is fixed), many messages competing for the same links, header-time
cancellation of redundant chunks, multiple RLNC generations, the real chunk encodings and their overhead (preamble,
per-chunk hashes, 3 % RLNC packing), and CPU limits other than the fixed validation delay.

**Metrics** (per run, then averaged over seeds):

- `t50 / t95 / t99 / t100`: seconds until 50 / 95 / 99 / 100 % of honest nodes hold the validated (or decoded)
  message; `+-sd`: standard deviation of t50 across seeds; `never` = not reached.
- `reach%`: share of honest nodes that got the message.
- `dup mean / dup p95`: wasted bytes received per honest node (duplicate full copies, duplicate or non-innovative
  chunks, chunks that arrive after the node is complete), in units of one message.
- `amplif`: total bytes uploaded / (N x message size). The ideal is about 1. The self-test checks the identity
  amplification = (useful + wasted bytes) / (N x size).
- `ctrl/node`: control messages per node.
- `late%`: share of the wasted bytes that arrived after the receiver was already complete (coded strategies).

## How to run

Python 3.13 with numpy, from this folder (Git Bash or PowerShell):

```
python gossip_sim.py --selftest
python gossip_sim.py compare --quick --seeds 5
python gossip_sim.py compare --sizes 100kB --seeds 1
python gossip_sim.py compare --sizes 2MB --seeds 1
python gossip_sim.py faulty --quick --sizes 100kB,2MB
python gossip_sim.py sweep-d --quick
python gossip_sim.py sweep-k --quick
python gossip_sim.py sweep-home --quick
python gossip_sim.py compare --quick --sizes 100kB,2MB --home-share 1.0
python gossip_sim.py sweep-window --quick
```

Measured wall times on a Windows laptop (Python 3.13.15), in the same order: 2.5 s, 114 s, 39 s, 42 s, 35 s,
9 s, 131 s, 39 s, 30 s, 89 s. A single full-size run (N = 10,000) takes 3-16 s, so the full-size tables use one
seed and one size per command; everything else uses `--quick` (N = 2,000) with 3 or 5 seeds.

Each command prints its table and writes `results/<name>.txt` and `.csv` (`results/all-runs.log` and
`results/extra-runs.log` hold the console output). One run of one strategy:
`python gossip_sim.py single --strategy rlnc --size 2MB --quick --seeds 1`. All options: `python gossip_sim.py -h`.
Defaults: `--seed 1`, `--seeds 3`; seeds `s, s+1, ...` are averaged; the same command gives the same output.

## Results

All numbers are outputs of this model, not measurements of Ethereum. Times are seconds after publication.

### Self-test

```
$ python gossip_sim.py --selftest
ok  flood on a line: 140.0 ms = 2 x (upload 40 + 10 + 20 validation)
ok  announce-pull on a line: 180.0 ms = 2 x (3 x 10 ms + upload + validation)
ok  rs-chunks on a line pipelines: 90.0 ms < flood 140.0 ms
ok  rs-chunks with window 1 (stop-and-wait per peer): 120.0 ms
ok  RLNC rank tracking: a combination of held vectors is not innovative; 4 independent -> full rank
ok  all strategies: each node delivered exactly once, useful bytes = 1 message, sent = received,
    no node beats the shortest-path latency, amplification = (useful + duplicate) / (N x size), deterministic
ok  faulty nodes upload 0 bytes and send no control messages
all self-tests passed in 2.5 s
```

The first four lines are known answers worked out by hand on a 3-node line. The conservation checks run every
strategy at 1 kB and 1 MB on a 400-node network.

### 1. Strategy x message size (N = 2,000, 5 seeds)

`python gossip_sim.py compare --quick --seeds 5`

```
# compare: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..5
 size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
  1kB           flood  0.080  0.004  0.140  0.206   0.236   100.0     96.20   108.80   97.20          0    0.0
  1kB            mesh  0.126  0.008  0.233  0.269   0.310   100.0      7.66    11.00    8.66         66    0.0
  1kB  mesh+idontwant  0.126  0.008  0.233  0.269   0.310   100.0      7.66    11.00    8.66         66    0.0
  1kB   announce-pull  0.328  0.019  0.504  0.706   0.839   100.0      0.00     0.00    1.00          8    0.0
  1kB       sqrt-push  0.107  0.005  0.206  0.250   0.298   100.0      9.85    16.00   10.85         76    0.0
  1kB       rs-chunks  0.461  0.039  0.702  0.782   0.896   100.0      1.54     2.14    2.55         10   64.4
  1kB            rlnc  0.350  0.019  0.545  0.601   0.703   100.0      1.00     1.39    2.00        160   97.1
100kB           flood  0.301  0.033  0.406  0.457   0.505   100.0     95.70   108.80   96.70          0    0.0
100kB            mesh  0.455  0.054  0.587  0.641   0.761   100.0      7.84    11.20    8.84         66    0.0
100kB  mesh+idontwant  0.455  0.054  0.585  0.632   0.714   100.0      4.21    10.00    5.20         75    0.0
100kB   announce-pull  0.642  0.026  0.866  1.010   1.150   100.0      0.00     0.00    1.00          7    0.0
100kB       sqrt-push  0.309  0.026  0.434  0.485   0.577   100.0      9.89    17.20   10.89         66    0.0
100kB       rs-chunks  0.533  0.028  0.769  0.848   0.957   100.0      1.57     2.17    2.57         10   62.6
100kB            rlnc  0.416  0.013  0.607  0.661   0.759   100.0      0.99     1.36    1.99        160   97.0
  1MB           flood  1.346  0.221  1.729  1.824   1.961   100.0     96.57   109.20   97.57          0    0.0
  1MB            mesh  1.341  0.276  1.512  1.592   2.438   100.0      8.44    12.00    9.44         66    0.0
  1MB  mesh+idontwant  1.338  0.276  1.505  1.584   1.900   100.0      3.23     7.60    4.23         75    0.0
  1MB   announce-pull  1.645  0.152  2.795  3.337   4.000   100.0      0.21     1.00    1.21          7    0.0
  1MB       sqrt-push  1.116  0.182  1.280  1.355   1.767   100.0      9.93    18.20   10.93         60    0.0
  1MB       rs-chunks  1.169  0.014  1.359  1.424   1.528   100.0      2.08     2.95    3.08         10   35.5
  1MB            rlnc  0.982  0.020  1.118  1.166   1.239   100.0      1.63     2.55    2.63        160   46.2
  2MB           flood  2.396  0.415  3.133  3.294   3.479   100.0     96.66   109.20   97.66          0    0.0
  2MB            mesh  2.193  0.451  2.431  2.528   5.451   100.0      8.63    12.00    9.63         66    0.0
  2MB  mesh+idontwant  2.187  0.451  2.419  2.505   3.197   100.0      3.29     7.80    4.29         75    0.0
  2MB   announce-pull  2.471  0.313  3.984  4.701   5.716   100.0      0.25     1.00    1.25          7    0.0
  2MB       sqrt-push  1.995  0.366  2.224  2.340   2.566   100.0      9.98    19.20   10.98         56    0.0
  2MB       rs-chunks  1.612  0.039  1.826  1.905   2.054   100.0      1.90     2.79    2.90         10   30.8
  2MB            rlnc  1.432  0.041  1.583  1.636   1.725   100.0      1.71     2.67    2.71        160   34.0
# wall time 114 s
```

- **Small messages (1 kB, 100 kB): pushing copies wins on time and costs bandwidth.** Flooding reaches every node
  in 0.24 s at 1 kB, but each node receives about 96 useless copies (amplification 97). The gossipsub mesh takes
  0.31 s and has amplification about 8.7, which is roughly the mean mesh degree (about 10 here, because peers accept
  GRAFTs up to D_hi = 12) minus the peers that already sent the message. At 1 kB the waste does not matter: 8.7 kB
  per node.
- **Announce-pull is the bandwidth optimum and the latency worst case for small messages.** It sends almost exactly
  one copy per node (amplification 1.00), but every hop costs three link delays (announce, request, body), so it is
  2.7x slower than the mesh at 1 kB (t100 0.84 s against 0.31 s).
- **IDONTWANT does nothing at 1 kB and halves the waste above it.** The 1 kB message is not above the 1,000-byte
  threshold. At 100 kB it cuts duplicates from 7.8 to 4.2 copies per node, and at 2 MB from 8.6 to 3.3 (-62 %). It
  also removes the slow tail of the 2 MB mesh (t100 5.45 s to 3.20 s): when the duplicates leave the upload queue,
  the last useful copies go out sooner. The median does not move, because the first copy is never the one that
  IDONTWANT cancels.
- **Chunked broadcast loses for small messages and wins for large ones.** At 1 kB and 100 kB the coded strategies
  are slower than the mesh, because with 16 chunks and one chunk in flight per peer the transfer becomes a series of
  link delays. At 2 MB, RS chunks reach 99 % in 1.91 s and RLNC in 1.64 s, against 2.51-2.53 s for the
  mesh, with a third of the waste (dup about 1.7-1.9 against 8.6). The coded strategies are also much more
  predictable: the t50 seed spread is +-0.04 s against +-0.45 s for the push strategies. For push strategies the
  spread comes from luck: if the home publisher's first copies go to data-centre nodes, the message spreads fast.
- **The waste left in coded broadcast is mostly a stopping problem.** `late%` shows that 31-34 % of the wasted bytes
  at 2 MB (and 60-97 % at 1-100 kB) are chunks that arrive after the receiver already holds k useful chunks, sent
  before its COMPLETE signal arrived. The rest are duplicate RS chunk indices (the coupon-collector effect) or RLNC
  combinations from a relay whose chunks the receiver already spans.
- **sqrt-push vs mesh** is within seed noise (2 MB t50 2.00 +-0.37 against 2.19 +-0.45 s). It sends about 11
  copies per node because it pushes to about 10 random peers and also answers pulls.

### 2. The same comparison at full size (N = 10,000, 1 seed)

`python gossip_sim.py compare --sizes 100kB --seeds 1` and `python gossip_sim.py compare --sizes 2MB --seeds 1`

```
# compare: N=10000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..1
 size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB           flood  0.334  0.000  0.449  0.495   0.547   100.0     96.62   110.00   97.62          0    0.0
100kB            mesh  0.486  0.000  0.621  0.674   0.834   100.0      7.80    11.00    8.80         66    0.0
100kB  mesh+idontwant  0.486  0.000  0.618  0.671   0.746   100.0      4.21    10.00    5.21         75    0.0
100kB   announce-pull  0.741  0.000  0.974  1.136   1.362   100.0      0.00     0.00    1.00          7    0.0
100kB       sqrt-push  0.403  0.000  0.529  0.577   0.706   100.0      9.93    18.00   10.93         67    0.0
100kB       rs-chunks  0.597  0.000  0.833  0.912   1.083   100.0      1.61     2.25    2.61         10   60.8
100kB            rlnc  0.469  0.000  0.656  0.711   0.818   100.0      0.98     1.38    1.98        159   98.1
# wall time 39 s

# compare: N=10000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..1
size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
 2MB           flood  2.254  0.000  2.995  3.148   3.464   100.0     97.65   110.00   98.65          0    0.0
 2MB            mesh  1.743  0.000  1.977  2.074   4.282   100.0      8.59    12.00    9.59         67    0.0
 2MB  mesh+idontwant  1.736  0.000  1.959  2.061   2.769   100.0      3.30     8.00    4.30         76    0.0
 2MB   announce-pull  1.961  0.000  3.370  4.027   5.428   100.0      0.22     1.00    1.22          7    0.0
 2MB       sqrt-push  1.676  0.000  1.900  2.008   3.396   100.0      9.96    19.00   10.96         57    0.0
 2MB       rs-chunks  1.763  0.000  1.968  2.049   2.188   100.0      1.94     2.88    2.94         10   29.4
 2MB            rlnc  1.615  0.000  1.759  1.807   1.934   100.0      1.80     2.88    2.80        159   34.0
# wall time 42 s
```

Going from 2,000 to 10,000 nodes adds 30-100 ms to the 100 kB medians (mesh 0.455 to 0.486 s, announce-pull 0.642
to 0.741 s), which is up to one more hop: depth grows with log(N). The amplification and duplicate figures barely change, because they depend on node degree, not on N. With
one seed, the 2 MB push strategies landed on a lucky publisher (mesh t50 1.74 s, inside the +-0.45 s spread of
table 1). So at 2 MB the robust differences are the tail and the waste, not the median: mesh t100 4.28 s against
1.93 s for RLNC, and 9.6 against 2.8 uploaded bytes per message byte.

### 3. Why bandwidth makes duplicates expensive: share of home nodes (2 MB, N = 2,000, 3 seeds)

`python gossip_sim.py sweep-home --quick`

```
# sweep-home: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..3
size  home%        strategy   t50 s   +-sd   t95 s   t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
 2MB      0            mesh   0.505  0.055   0.654   0.722   0.782   100.0      8.17    12.00    9.17         66    0.0
 2MB      0  mesh+idontwant   0.499  0.056   0.638   0.698   0.752   100.0      4.54    10.00    5.54         75    0.0
 2MB      0       rs-chunks   0.687  0.208   0.909   0.983   1.111   100.0      2.00     2.79    3.00         10   51.2
 2MB      0            rlnc   0.545  0.201   0.720   0.771   0.866   100.0      1.44     2.12    2.44        160   77.0
 2MB     50            mesh   2.239  0.414   2.479   2.578   5.581   100.0      8.65    12.00    9.65         66    0.0
 2MB     50  mesh+idontwant   2.233  0.415   2.468   2.558   3.178   100.0      3.27     7.67    4.27         75    0.0
 2MB     50       rs-chunks   1.594  0.038   1.812   1.887   2.027   100.0      1.89     2.75    2.88         10   31.4
 2MB     50            rlnc   1.428  0.046   1.576   1.628   1.718   100.0      1.71     2.69    2.71        160   33.7
 2MB     80            mesh   3.398  0.323   5.499   8.023   9.876   100.0      9.04    12.00   10.04         66    0.0
 2MB     80  mesh+idontwant   3.382  0.323   4.491   4.943   5.345   100.0      2.29     7.00    3.29         75    0.0
 2MB     80       rs-chunks   2.133  0.029   2.368   2.453   2.555   100.0      1.45     2.19    2.45         10   31.5
 2MB     80            rlnc   1.673  0.029   1.856   1.924   2.028   100.0      0.91     1.60    1.91        160   49.1
 2MB    100            mesh  10.131  0.134  14.085  15.397  16.987   100.0     10.15    14.00   11.15         68    0.0
 2MB    100  mesh+idontwant   9.410  0.124  11.554  11.836  12.374   100.0      3.88     9.00    4.88         76    0.0
 2MB    100       rs-chunks   2.719  0.059   2.932   3.018   3.108   100.0      1.41     2.17    2.41         10   26.7
 2MB    100            rlnc   1.981  0.065   2.178   2.245   2.332   100.0      0.49     0.96    1.49        160   73.1
# wall time 38 s
```

This is the central table. A 2 MB copy holds a 20 Mbit/s home uplink for 0.8 s, so a home node that forwards to its
10 mesh peers is busy for 8 s, and most of those 8 s go to copies the peers do not need. With only data-centre
nodes (2 MB leaves in 16 ms) duplicates cost almost no time, and the plain mesh is the fastest strategy (t100
0.78 s, against 0.87 s for RLNC and 1.11 s for RS). With only home nodes the mesh needs 17.0 s to reach everyone,
IDONTWANT 12.4 s, RS 3.1 s and RLNC 2.3 s. The mesh is 5.5x (vs RS) to 7.3x (vs RLNC) slower to reach everyone. Coding wins for two reasons. A home node sends each peer
1/16 of the message at a time, so a relay starts forwarding after 50 ms instead of 0.8 s (pipelining). And the
sender's limited upload is spent on pieces the receivers still lack. RLNC beats RS here because every recoded chunk
is new to the receiver unless the receiver already spans the sender's chunks, while RS relays can only repeat the
indices they hold.

### 4. Ethereum-like conditions vs ethp2p's published simulations

The closest setting to ethp2p's simnet runs (uniform bandwidth, all nodes slow) is all-home:
`python gossip_sim.py compare --quick --sizes 100kB,2MB --home-share 1.0`

```
# compare: N=2000, peers~100, D=8, k=16, home=100%, publisher=home, seeds=1..3
 size        strategy   t50 s   +-sd   t95 s   t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB           flood   2.244  0.055   3.961   4.215   4.457   100.0     96.63   109.33   97.63          0    0.0
100kB            mesh   0.843  0.055   1.088   1.172   1.281   100.0      8.50    12.00    9.50         66    0.0
100kB  mesh+idontwant   0.822  0.057   1.005   1.073   1.151   100.0      3.95     9.33    4.95         75    0.0
100kB   announce-pull   0.909  0.131   1.133   1.279   1.428   100.0      0.00     0.00    1.00          7    0.0
100kB       sqrt-push   0.811  0.069   0.992   1.065   1.169   100.0      9.91    19.00   10.91         57    0.0
100kB       rs-chunks   0.680  0.180   0.872   0.945   1.058   100.0      1.93     2.71    2.93         10   51.8
100kB            rlnc   0.546  0.157   0.708   0.750   0.821   100.0      1.34     1.98    2.34        160   79.4
  2MB           flood  39.479  0.072  73.894  78.445  82.914   100.0     96.75   109.33   97.75          0    0.0
  2MB            mesh  10.131  0.134  14.085  15.397  16.987   100.0     10.15    14.00   11.15         68    0.0
  2MB  mesh+idontwant   9.410  0.124  11.554  11.836  12.374   100.0      3.88     9.00    4.88         76    0.0
  2MB   announce-pull   9.205  0.106  10.865  11.633  12.519   100.0      1.38     4.00    2.38          8    0.0
  2MB       sqrt-push   9.265  0.089  11.104  11.819  13.083   100.0     14.24    26.00   15.24         53    0.0
  2MB       rs-chunks   2.719  0.059   2.932   3.018   3.108   100.0      1.41     2.17    2.41         10   26.7
  2MB            rlnc   1.981  0.065   2.178   2.245   2.332   100.0      0.49     0.96    1.49        160   73.1
# wall time 30 s
```

ethp2p's own numbers (from `sources/notes/ethp2p.md`, section 5; PR #27 of 2026-10-16, simnet, **ring topology of
degree 4**, 25-75 ms links, 50 Mbit/s for every node):

| ethp2p run | RS (p50 / p99) | gossipsub (p50 / p99) | gossipsub / RS at p50 |
|---|---|---|---|
| 250 nodes, 3 x 100 KiB | 3.1 s / 6.0 s | 8.1 s / 22.8 s | 2.6x |
| 500 nodes, 1 x 2 MiB | 29.3 s / 57.9 s | 2 min 03 s / 4 min 05 s | 4.2x |
| 1000 nodes, 1 x 1 MiB | 39.1 s / 1 min 17 s (999/999 delivered) | - | - |

| this model, all home, N = 2,000 | RS (t50 / t99) | mesh (t50 / t99) | mesh / RS at t50 |
|---|---|---|---|
| 100 kB | 0.68 s / 0.95 s | 0.84 s / 1.17 s | 1.24x |
| 2 MB | 2.72 s / 3.02 s | 10.13 s / 15.40 s | 3.7x |

- **The ratio for large messages agrees, the absolute times do not.** For 2 MB both simulators find gossipsub about
  4x slower than RS at the median (4.2x there, 3.7x here). Our absolute times are 10x smaller because a random graph
  with about 100 peers per node is 3-4 mesh hops deep, while a degree-4 ring of 500 nodes is more than 100 hops deep.
  The notes already warn that only the ratio of the PR #27 numbers means anything.
- **For 100 kB the ratio differs: 2.6x there, 1.24x here.** In a deep ring every hop adds a full store-and-forward
  delay for gossipsub, while chunks pipeline through the hops. With only 3-4 hops that advantage is small.
  ethp2p's run also sends three messages that compete for the same links, which hurts the duplicate-heavy gossipsub
  more. Here the mesh is still competitive at 100 kB.
- **RS vs RLNC.** spec 003 claims that bitmaps, least-allocated-first and the Fibonacci tie-break bring RS "within ~10%
  of RLNC's p90 latency across all benchmarked message sizes" (an author claim without published data, see
  `sources/notes/ethp2p.md` section 9). This model finds RS slower than RLNC at t95 by 15 % at 2 MB
  (1.826 / 1.583 s) and 27 % at 100 kB (0.769 / 0.607 s) with 50 % home nodes, and by 35 % at 2 MB with only home
  nodes (2.932 / 2.178 s).
  The likely reasons: with the default BitmapThreshold of 50 % and a 2x code, an RS node emits its first bitmap at
  the moment it holds k chunks, which is also when it completes. So in this model RS relays route on optimistic
  marks only. ethp2p's large-message benchmark configs set the threshold to 0. Our RLNC also has no generations and
  no field-size overhead (ethp2p: about 3 % for 31-byte packing plus 32 bytes per coefficient).

### 5. 20 % silent nodes (N = 2,000, 3 seeds)

`python gossip_sim.py faulty --quick --sizes 100kB,2MB`

```
# faulty: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..3
 size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB           flood  0.306  0.022  0.404  0.460   0.518   100.0     76.27    89.00   77.52          0    0.0
100kB            mesh  0.471  0.061  0.616  0.686   0.830   100.0      5.91    10.00    7.14         53    0.0
100kB  mesh+idontwant  0.471  0.061  0.612  0.683   0.774   100.0      3.02     7.67    4.82         60    0.0
100kB   announce-pull  0.676  0.055  0.933  1.087   1.205   100.0      0.00     0.00    0.80          6    0.0
100kB       sqrt-push  0.387  0.049  0.517  0.573   0.741   100.0      7.26    13.00    8.71         56    0.0
100kB       rs-chunks  0.634  0.073  0.930  1.068   1.400   100.0      1.41     2.10    4.58          8   81.8
100kB            rlnc  0.492  0.032  0.742  0.866   1.117   100.0      0.82     1.23    3.07        127   97.8
  2MB           flood  2.610  0.399  3.332  3.507   3.719   100.0     77.12    89.00   78.20          0    0.0
  2MB            mesh  2.450  0.644  2.709  2.865   7.089   100.0      6.65    10.00    7.73         53    0.0
  2MB  mesh+idontwant  2.442  0.646  2.691  2.830   4.697   100.0      2.33     6.00    4.28         60    0.0
  2MB   announce-pull  2.439  0.374  3.937  4.549   5.437   100.0      0.24     1.00    0.99          6    0.0
  2MB       sqrt-push  2.665  0.336  2.912  3.057   4.136   100.0      7.06    14.00    8.82         50    0.0
  2MB       rs-chunks  2.012  0.239  2.280  2.437   2.702   100.0      1.41     2.29    4.57          8   71.4
  2MB            rlnc  1.730  0.291  1.904  2.036   2.301   100.0      1.25     2.19    3.41        127   65.7
# wall time 35 s
```

- **Every strategy still reaches every honest node.** With about 100 peers, 8-12 mesh peers and only 20 % silent
  nodes, no honest node is cut off. The cost is time: the 2 MB mesh tail grows from 5.45 to 7.09 s (an honest node
  whose mesh peers are mostly silent waits for the IHAVE/IWANT lazy path, which runs on 0.7 s heartbeats and adds a
  pull round trip). Most medians rise by 0.2-0.4 s (sqrt-push +0.67 s, announce-pull unchanged). Table 1
  averages 5 seeds and this table 3, so differences under about 0.3 s for the push strategies are noise.
- **Silent nodes are a bandwidth sink for coded broadcast.** A silent node never sends COMPLETE or a bitmap, so its
  honest neighbours keep feeding it until their own limits stop them: the RS forward budget and bitmaps, and the RLNC
  interaction bound (sent + received < rank). The amplification of RS rises from 2.9 to 4.6 and of RLNC from 2.7
  to 3.4, while the waste per honest node stays the same or falls. The extra bytes go into the faulty nodes. In
  ethp2p a silent peer would hold flow-control credit and slots (spec 002 bounds) instead of absorbing data, so this
  model probably overstates the cost.
- Push strategies lose 20 % of their forwarders, so they waste less: mesh duplicates fall from 8.6 to 6.7 copies.
  Announce-pull and sqrt-push show amplification below 1 because the denominator counts all N nodes, and silent
  nodes never request the message.

### 6. Mesh degree D (mesh, N = 2,000, 3 seeds)

`python gossip_sim.py sweep-d --quick` (bounds: D_lo = D-2, D_hi = 1.5 D)

```
# sweep-d: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..3
 size   D  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB   4  0.570  0.061  0.717  0.797   0.886   100.0      3.36     6.00    4.36         70    0.0
100kB   6  0.510  0.046  0.648  0.703   0.810   100.0      5.54     9.00    6.54         68    0.0
100kB   8  0.438  0.048  0.571  0.622   0.751   100.0      7.85    11.33    8.85         66    0.0
100kB  12  0.414  0.054  0.537  0.581   0.640   100.0     12.51    17.00   13.51         62    0.0
  2MB   4  1.854  0.093  2.156  3.208   5.139   100.0      3.97     6.00    4.97         70    0.0
  2MB   6  1.987  0.480  2.239  2.346   5.456   100.0      6.23     9.00    7.23         68    0.0
  2MB   8  2.239  0.414  2.479  2.578   5.581   100.0      8.65    12.00    9.65         66    0.0
  2MB  12  2.688  0.426  2.927  3.016   3.655   100.0     13.49    18.00   14.49         62    0.0
# wall time 9 s
```

Duplicates grow linearly with D: amplification is about the mean mesh degree, which lies between D and 1.5 D. For 100 kB a larger D makes the broadcast faster
(t99 0.80 s at D = 4 down to 0.58 s at D = 12), because each hop reaches more nodes and a 100 kB copy is cheap. For
2 MB the median moves the other way (1.85 s at D = 4, 2.69 s at D = 12): every extra mesh peer adds 0.8 s to a home
node's queue. But a small D leaves the tail to the lazy path (t99 3.2 s at D = 4). D = 8 is a compromise between
small and large messages, which is the trade-off gossipsub's single topic-wide D has to make.

### 7. Chunk count k (coded strategies, N = 2,000, 3 seeds)

`python gossip_sim.py sweep-k --quick`

```
# sweep-k: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..3
 size   strategy   k  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB  rs-chunks   8  0.426  0.016  0.607  0.660   0.772   100.0      2.30     3.29    3.29         10   78.2
100kB  rs-chunks  16  0.536  0.035  0.774  0.854   0.969   100.0      1.57     2.17    2.57         10   62.6
100kB  rs-chunks  32  0.908  0.072  1.229  1.337   1.480   100.0      1.33     2.00    2.33         10   37.9
100kB  rs-chunks  64  1.689  0.070  2.190  2.358   2.570   100.0      1.30     2.38    2.30         10   19.1
100kB       rlnc   8  0.379  0.013  0.513  0.556   0.620   100.0      1.83     2.62    2.83         80   97.2
100kB       rlnc  16  0.418  0.015  0.611  0.664   0.762   100.0      0.99     1.35    1.99        160   96.8
100kB       rlnc  32  0.603  0.032  0.901  0.993   1.089   100.0      0.55     0.81    1.55        319   91.3
100kB       rlnc  64  1.027  0.055  1.534  1.687   1.835   100.0      0.37     0.75    1.37        638   74.8
  2MB  rs-chunks   8  1.658  0.020  1.848  1.953   2.118   100.0      2.05     3.29    3.05         10   44.6
  2MB  rs-chunks  16  1.594  0.038  1.812  1.887   2.027   100.0      1.89     2.75    2.88         10   31.4
  2MB  rs-chunks  32  1.826  0.042  2.066  2.157   2.291   100.0      1.80     2.61    2.80         10   21.5
  2MB  rs-chunks  64  2.253  0.030  2.667  2.821   3.054   100.0      1.52     2.67    2.52         10   15.3
  2MB       rlnc   8  1.512  0.047  1.670  1.742   1.873   100.0      1.90     3.08    2.90         80   47.5
  2MB       rlnc  16  1.428  0.046  1.576  1.628   1.718   100.0      1.71     2.69    2.71        160   33.7
  2MB       rlnc  32  1.488  0.033  1.631  1.678   1.754   100.0      1.36     2.38    2.36        319   28.4
  2MB       rlnc  64  1.550  0.025  1.864  1.979   2.126   100.0      0.72     1.56    1.72        638   32.2
# wall time 132 s
```

More chunks means smaller chunks, so less is wasted when a node completes. RLNC at 2 MB falls from 1.9 to 0.7
wasted copies between k = 8 and k = 64. But with one chunk in flight per peer, more chunks also means more round
trips: at 100 kB, RS needs 1.69 s at k = 64 against 0.43 s at k = 8. For 2 MB the best median is at k = 16 for both
codes. RLNC's rank updates grow as k x D (638 control messages per node at k = 64). In this model RS bitmaps stay
at about 10 per node because, with the 50 % threshold, they are only emitted at completion. ethp2p sizes chunks by
bytes (`chunk_len` 16 KiB in its 2 MiB benchmarks, so k = 128) and allows more than one chunk in flight. Larger k is
cheaper there than here.

### 8. Chunks in flight per peer (coded strategies, N = 2,000, 3 seeds)

`python gossip_sim.py sweep-window --quick`

```
# sweep-window: N=2000, peers~100, D=8, k=16, home=50%, publisher=home, seeds=1..3
 size   strategy  window  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node  late%
100kB  rs-chunks       1  0.536  0.035  0.774  0.854   0.969   100.0      1.57     2.17    2.57         10   62.6
100kB  rs-chunks       4  0.439  0.015  0.553  0.589   0.642   100.0      3.63     5.42    4.63         10   83.7
100kB  rs-chunks      64  0.439  0.014  0.542  0.571   0.619   100.0      6.26    11.96    7.26         10   90.6
100kB       rlnc       1  0.418  0.015  0.611  0.664   0.762   100.0      0.99     1.35    1.99        160   96.8
100kB       rlnc       4  0.374  0.013  0.486  0.512   0.559   100.0      3.08     4.77    4.08        160   99.2
100kB       rlnc      64  0.374  0.013  0.485  0.511   0.565   100.0      5.13     9.29    6.13        160   99.5
  2MB  rs-chunks       1  1.594  0.038  1.812  1.887   2.027   100.0      1.89     2.75    2.88         10   31.4
  2MB  rs-chunks       4  1.589  0.026  1.734  1.801   1.924   100.0      2.68     4.33    3.68         10   51.9
  2MB  rs-chunks      64  1.588  0.026  1.732  1.797   1.924   100.0      3.58     6.85    4.58         10   64.0
  2MB       rlnc       1  1.428  0.046  1.576  1.628   1.718   100.0      1.71     2.69    2.71        160   33.7
  2MB       rlnc       4  1.433  0.038  1.560  1.611   1.709   100.0      2.45     4.23    3.45        160   49.0
  2MB       rlnc      64  1.433  0.038  1.560  1.611   1.709   100.0      2.80     5.33    3.80        160   55.4
# wall time 89 s
```

The window is the main free parameter of the coded model, and it is the same duplicates-vs-latency trade-off seen
in miniature. A larger window removes the round-trip penalty: at 100 kB, RLNC t99 drops from 0.66 to 0.51 s,
close to sqrt-push (0.49 s) and flood (0.46 s) in table 1 and better than the mesh (0.64 s). But many more chunks are already on the way when
COMPLETE is sent, so the waste triples (RLNC 1.0 to 5.1 copies). Here 99 % of the waste arrives after completion.
At 2 MB the window hardly changes the time, because the upload link, not the round trip, is the bottleneck.
ethp2p reduces this waste in a way the model does not include: the receiver reads each chunk header first and
cancels the stream with `Redundant` before the data. With that, a larger window would cost much less than shown
here.

## What to try next

Expected directions, checked with one run each (`results/try-next.log`, N = 2,000, 3 seeds; baselines are the 3-seed values in
tables 3, 6 and 7):

1. `python gossip_sim.py single --strategy mesh --size 2MB --quick --publisher dc`: a data-centre publisher. The
   first hop stops being the bottleneck: the mesh t50 falls from 2.24 to 0.68 s and its seed spread from +-0.41 to
   +-0.01 s, faster than RS or RLNC with a home publisher. The tail stays long (t100 4.9 s) because home relays still
   push 2 MB copies. Lesson: much of the coded strategies' gain comes from slow publishers and slow relays.
2. `python gossip_sim.py single --strategy rs-chunks --size 2MB --quick --bitmap-threshold 0`: bitmaps from the first
   chunk, as in ethp2p's 2 MiB benchmark configs. Waste falls (dup 1.89 to 1.63) and t50 improves (1.59 to 1.50 s),
   at the price of 160 instead of 10 control messages per node. This is the knob behind spec 003's
   "within ~10 % of RLNC" claim.
3. `python gossip_sim.py single --strategy announce-pull --size 2MB --quick --home-share 1.0 --pull-timeout 3`: a
   longer pull timeout. Amplification falls from 2.38 to 1.38 (fewer impatient second requests to a busy 20 Mbit/s
   announcer); t100 grows slightly (12.5 to 12.9 s).
4. `python gossip_sim.py single --strategy rlnc --size 100kB --quick --field-prime 251`: a GF(2^8)-sized field. No
   visible change (dup 0.99, t50 0.419 s against 0.418 s): with coefficients drawn at random, unlucky
   non-innovative combinations are about 1 in 251. Field size is not why RLNC wins; recoding is.

## Limits

- **Not Ethereum measurements.** The topology is a uniform random graph with an idealised regional delay table and
  a two-class bandwidth mix. Real peers are not random (clients prefer some peers, many nodes sit in a few clouds),
  real bandwidth varies widely, and mainnet carries many messages per slot, not one.
- **Links are idealised.** No packet loss, no congestion control, no slow start, no queueing inside the network;
  one transmission at a time per uplink (real stacks interleave streams, which helps small messages and makes the
  first copy of a large message arrive later). Control messages are free and never wait behind data. That flatters
  every strategy that uses many control messages (IHAVE, ANNOUNCE, rank updates, bitmaps).
- **Coded broadcast is simplified.** No real encoding or decoding, no preamble, no per-chunk authentication (ethp2p:
  SHA-256 hashes in the RS preamble; RLNC needs homomorphic commitments and is "patent-encumbered and not a candidate
  for deployment", spec 004). A single RLNC generation, flow control as a fixed chunk window, no header-time
  cancellation, the mesh reused as the session peer set (ethp2p benchmarks use degree 4-12 topologies and optional
  larger origin degree). Validation of a block after decoding is the same fixed delay as one gossipsub hop.
- **Gossipsub is simplified.** A fixed mesh (no heartbeat GRAFT/PRUNE during the broadcast, so degrees stay at
  8-12), no peer scoring, no flood-publish by the origin, no message cache limits, IWANT from one announcer at a
  time.
- **Faults are only silent nodes.** No eclipse, no invalid chunks, no false havelists, no withholding by the
  publisher. Silent nodes still absorb data, which may overstate the coded strategies' bandwidth cost under faults.

# gossip-sim: how one message spreads through a peer-to-peer network

## Question

How fast, and at what bandwidth cost, does one message (a 1 kB attestation up to a 2 MB block) reach every node
under seven broadcast strategies: flooding, a gossipsub mesh with and without IDONTWANT, announce-and-pull,
the execution-layer "push to sqrt(peers)" rule, and two erasure-coded broadcasts modelled on ethp2p (Reed-Solomon
chunks and random linear network coding)? And what happens when 20 % of the nodes silently drop everything?

`choice_sim.py` builds on this simulator to compare the candidates for Ethereum's large objects
(gossipsub, EIP-8411 on gossipsub and on Waggle, WOOF, SEACAST Lite, ethp2p) in one model. See
[The choice experiment](#the-choice-experiment-one-model-for-all-candidates-choice_simpy).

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

## The choice experiment: one model for all candidates (`choice_sim.py`)

### Question

Ethereum has to choose how a payload of about 1 MiB, and post-quantum aggregate proofs of about 200 kB, are spread.
Every candidate has published numbers, but each from its own harness. How do the candidates compare when they run
in **one** model, on the same network, with the same object and the same metrics? The candidates are:

| Arm | What it is | Source (newest primary text, checked 2026-12-02) |
|---|---|---|
| `mesh+idontwant` | the whole payload as one gossipsub message, v1.2 IDONTWANT | `gossip_sim.py`, unchanged; consensus-specs `a0d94fd` (D 8/6/12, heartbeat 0.7 s) |
| `chunks-gossipsub` | EIP-8411 base text: 64 chunks as gossipsub messages | ethereum/EIPs master `41ba25c` (2026-09-30, the only commit) |
| `waggle-8411` | EIP-8411 over Waggle: push, announce, request | ethereum/EIPs PR #12671 head `cb6bac6` (last activity 2026-11-27); Waggle libp2p/specs #732 `9328b68` |
| `woof` | the WOOF draft for PQ aggregate proofs on Waggle | draft EIP "Fast leanVM Proof Broadcast", notes.ethereum.org/@kamilsa/rk_I4TMJme (created 2026-11-23, copy fetched 2026-12-02); leansim `8c91059d` (2026-12-02) |
| `seacast-lite` | SEACAST Lite, tier 4 | cskiraly/seacast-spec tag `v0.13.0-rc.1` (2026-11-25), the newest release; its `seacast-lite.md` equals `v0.12.0` (`6c1ba82`, 2026-11-22) except the header and one intro paragraph, so every rule and constant is v0.12.0's. main `cda2a27` (2026-11-30) read for later changes |
| `rs-chunks` | ethp2p ECBroadcast, Reed-Solomon | `gossip_sim.py`, unchanged; ethp2p main `63111f76` (unchanged since 2026-10-19) |
| `rlnc` | ethp2p ECBroadcast, RLNC | `gossip_sim.py`, unchanged; same commit |

Copies of the texts are in `sources/raw/broadcast-choice/`, `sources/raw/seacast/`, `sources/raw/waggle/`; the rules
condensed in `sources/notes/broadcast-choice.md`, Section 7.


### The model on top of `gossip_sim.py`

`choice_sim.py` imports `gossip_sim.py` and changes nothing in it. The network, the delay table, the links and the
event queue are the same: one transmission at a time per upload link, a serialised download link, and control
messages that cost one link delay and no bandwidth. On top of that:

- **One network per seed for all arms.** Every arm of a seed runs on the same graph, mesh, regions, bandwidths,
  publisher and silent nodes. The generator is reset to the same state before each arm.
- **Bandwidths are parameters.** By default a home node has 20 Mbit/s up and 100 down, a data-centre node 1 Gbit/s.
  The SEACAST and leansim set-ups use 50/100 Mbit/s for home nodes.
- **The object** is `size` bytes of SSZ. Every arm that compresses uses snappy at 0.712 of the size (746,262 /
  1,048,576, the test payload of SEACAST's measurements). That covers:
  - the whole message (`ssz_snappy`);
  - EIP-8411 chunks: each is compressed on its own, and we assume it reaches the same ratio;
  - SEACAST's coded groups. Lite §1 says `snappy_block_encode(body) if coded else body`, so a plain group above
    `MAX_CHUNKS` is not compressed;
  - the ethp2p arms (our assumption).

  A 200 kB proof is not compressed (`compress = 1` in the `proof` part).
- **Piece sizes and header bytes come from each text** (`piece_geometry`):

  | Arm | Pieces | Header bytes per piece |
  |---|---|---|
  | `chunks-gossipsub` | 64 chunks | 276 B of `PayloadChunk` (root 32, index 8, offset 4, proof 6 × 32, slot 8, block root 32), plus 50 B of topic string |
  | `waggle-8411`, `woof` | 64 chunks | 229 B: index, offset, the 192-B proof and the 32-B object ID |
  | `seacast-lite` | K = ceil(size / 16 KiB) data chunks; N = 2K if 2K ≤ 256, otherwise plain with N = K | 135 B plus 32 B per proof level |
  | `rs-chunks` | k = ceil(size / 16 KiB) data chunks and n = 2k (ethp2p's benchmark `ChunkLen`) | 68 B of preamble per data chunk |
  | `rlnc` | k = ceil(size / 16 KiB), at most 128 | 32 B per coefficient, plus 3 % packing |

  At 1 MiB this gives SEACAST 64 + 64 chunks of 11,661 B, the figure its text gives. The self-test checks it.
- **Control messages are evaluated lazily.** HAVE bitmaps, IDONTWANT and Waggle's `ChunkMetadata` are not one event
  per message. Each node keeps a timestamped history of what it announced. "v knows that u holds i" then means that
  u's message saying so was sent at least one link delay ago. Under the model's rules (control is free and never
  queues) this is the same as one event per message, and much faster. Messages on one connection keep their order:
  a HAVE sent in the same instant as an IWANT, but after it, is not yet known when the IWANT arrives.
- **Tracking starts at t = 0.** Every node has the block and the bid when the payload starts, so EIP-8411 and
  SEACAST nodes accept chunks at once. WOOF has no bid: a node starts to track an aggregate at the first message
  about it.
- **"Can rebuild"** means the node holds one of these:
  - k distinct pieces of a code;
  - all 64 plain chunks;
  - rank k;
  - the whole message.

  The reported time stops there, before the 20 ms validation delay, as SEACAST's harness does. The node still pays
  that delay before it forwards anything rebuilt: SEACAST's repair chunks, ethp2p's decoded chunks, or, for the
  whole message, anything at all.
- **Several objects at once** (`proof` part). `MultiRun` gives each object its own strategy state and its own
  publisher. All objects share one event queue, and each node keeps one upload link and one download link. A free
  upload link asks the objects in turn for their next transmission. A node is done when it can rebuild every
  object. With one object, `MultiRun` gives exactly what `Sim.run` gives (self-test).

### The new arms: rules and simplifications

Every rule below comes from the source text. Anything not listed is not modelled. Where the text leaves a choice
open, the choice is a parameter (see the next section).

**`chunks-gossipsub`** (EIP-8411 master `41ba25c`)

- Forwarding: "A chunk that passes these validations MUST be forwarded immediately, without waiting for the remaining
  chunks or for the beacon block". A node queues every new chunk to each mesh peer it did not receive it from.
- The chunk check is free: a Merkle branch checked against the bid's root.
- gossipsub v1.2: on a chunk's first arrival, the node sends IDONTWANT to its mesh peers. A copy queued to a peer is
  dropped if that peer's IDONTWANT arrived before the copy starts.
- The lazy path works as in the `mesh` strategy:
  - IHAVE for the chunks seen in the last 3 heartbeats, to max(6, 25 %) of the non-mesh peers;
  - IWANT in reply;
  - a follow-up after 3 s.
- The publisher queues the first copy of every chunk before any second copy (batch publishing, go-libp2p-pubsub
  #607).
- Left out: flood publishing by the origin, scoring, mesh maintenance, and queueing of chunks for unknown roots.

**`waggle-8411`** (EIPs #12671 `cb6bac6`, section "Dissemination", on every connection)

- **Push.**
  - "When a chunk becomes valid, the node SHOULD send it right away to `PUSH_PEERS` peers that are known to track
    the payload and not known to hold the chunk, preferring those with the fewest pending messages."
  - If fewer such peers exist, it pushes "to further ones as they start to track the payload".
  - A relay stops pushing `PUSH_PHASE` (250 ms) after its first valid chunk. "`PUSH_PHASE` does not apply to the
    builder".
  - "It MAY limit how many chunks of a payload it pushes to one peer". The model allows at most 2 × the even share
    per peer, as the Lighthouse prototype does.
  - Ties between equally full queues are broken at random.
- **Announce.**
  - `ChunkMetadata` goes to every peer when tracking starts, and again whenever `have` changes.
  - Announcements are coalesced over `ANNOUNCE_INTERVAL` (50 ms). The announcement of the last chunk is not held
    back.
  - A chunk carries the sender's `have` (Lighthouse).
- **Request.**
  - The node asks peers that announced a chunk, with at most `MAX_REQUESTS_PER_PEER` (1) outstanding per peer.
  - It sends no request within `REQUEST_DELAY` (100 ms) of tracking start.
  - A chunk is asked for again after `REQUEST_TIMEOUT` + 16 µs per byte, "possibly from another peer". For a
    16 KiB chunk that is 500 + 262 ms.
  - A peer that left `MAX_UNANSWERED_REQUESTS` (1) requests unanswered is not asked again until it sends a chunk the
    node lacked.
  - The text leaves open which chunk to ask for. The model picks one at random (a parameter).
- **Serve.** "MUST send requested chunks it holds right away, unless it pushed them to the requester before". A node
  never sends a peer the same chunk twice.
- **Simplifications.**
  - Per-peer queues served round-robin stand in for streams that share one uplink.
  - "Pending messages" means the chunks queued to that peer.
  - Silent nodes never announce, so nobody pushes to them.

**`woof`** (draft EIP "Fast leanVM Proof Broadcast")

The constants were checked in the copy `sources/raw/broadcast-choice/hm-kamilsa-woof-spec.md`:

| Constant | Value |
|---|---|
| `TOTAL_PROOF_CHUNKS` | 64 |
| `PUSH_PEERS` | 2 |
| `PUSH_PHASE` | 250 ms |
| `ANNOUNCE_INTERVAL` | 50 ms |
| `MAX_REQUESTS_PER_PEER` | 1 |
| `REQUEST_DELAY` | 100 ms |
| `REQUEST_TIMEOUT` | 500 ms |
| `REQUEST_TIMEOUT_PER_BYTE` | 16 µs |

For a 3,125-byte chunk the timeout is therefore 550 ms, the value leansim uses. The draft says of itself: "The
dissemination parameters are those proposed for execution payloads over Waggle, and were not tuned for proofs."

The arm is `waggle-8411` with the draft's differences:

- Push goes to peers "not known to hold the chunk": "A peer need not have announced the aggregate".
- "A node starts to track an aggregate when it receives the first message about it", and `REQUEST_DELAY` runs from
  then. "A node that holds no chunk of an aggregate has nothing to announce".
- "It SHOULD first request the chunks that the fewest of its peers announced".
- The signed header rides on "every `AggregatePiece` it sends to a peer that is not known to hold it". For a
  committee of 2,048 it is "2,843 bytes, of which 2,404 are the signature". leansim used a 2,400-byte signature.
  The `pq` branch uses 1,556-byte signatures since 7 December 2026, which makes the same header 1,995 bytes (our
  arithmetic: 2,843 - 848); EIP-8529, the draft's later form, still says 2,404, and the runs here keep 2,843 bytes.
- There is no `MAX_UNANSWERED_REQUESTS`; the draft has none.

**`seacast-lite`** (SEACAST Lite v0.13.0-rc.1, whose rules are those of v0.12.0; tier 4 with all defaults; card
numbers [cN] as in the text)

- **The code.** The group is compressed, then extended by systematic Reed-Solomon 2× over GF(2^8) [c1, c6]. The
  self-test checks the code itself: any K of the N pieces rebuild the data.
- **The source.**
  - It pushes each chunk to `R` = 2 mesh peers, the first copies of all chunks first [c2].
  - It uses all its connections if its uplink is at least 1 Gbit/s [c13].
  - Once a push of a chunk is acknowledged, it offers that chunk to its other mesh peers [c3].
- **A relay.**
  - It pushes a new chunk to `R` minus the mesh peers known to hold it [c3, c4, c11]. With an uplink of 500 Mbit/s
    or more it uses `R_FAST` = 6 instead of `R` [c17].
  - It chooses whom to push to by the furthest-behind draw, with the guard in its safer form (`GUARD_GRACE`
    200 ms) [c16].
  - It offers the chunk (IHAVE) to the rest of its mesh.
- **Asking** [c5-c7].
  - One ask per chunk per `IWANT_WINDOW` (200 ms), and never to a peer that already has an ask outstanding.
  - A promise lasts 400 ms. A broken promise parks the peer for `PARK_TTL` (30 s).
  - A last resort retries with doubling waits.
- **HAVE bitmaps.** A node sends one to its mesh at every claim, and sends one to a non-mesh sender as the
  acknowledgement.
- **At dispatch.** Cancel [c8], rarest first [c9], and projection with `FAN_IN` 2 [c12].
- **The send window** [c14]. There is one per node: W = ceil(uplink × (112 + 20 ms) / 12,000 B). A slot comes back
  with a HAVE, or after `WINDOW_TIMEOUT` (500 ms).
- **At the K-th chunk** [c10]. The node claims all N chunks, stops pulling and decodes. It then pushes rebuilt chunks
  to mesh peers that are short of K, at most each one's shortfall.
- **Heartbeat gossip.** Non-mesh peers are told at a pace of one peer per heartbeat/16 [c15], with
  `GOSSIP_RETRANSMISSION` 3.
- **Simplifications.**
  - The mesh is gossip_sim's fixed D = 8 mesh, as in the gossipsub binding. The Waggle binding is not modelled.
  - The per-peer queue never refuses.
  - At most 16 offers are kept per chunk.
  - No group expiry, no scoring, no deferred copies (the block is known).
  - Decoding costs only the validation delay.

**The three unchanged arms.** `mesh+idontwant`, `rs-chunks` and `rlnc` are `gossip_sim.py`'s classes, run on the
compressed payload with the pieces above. By default `rs-chunks` uses ethp2p's defaults: one chunk in flight per
peer (`--window 1`), sessions on the mesh, and bitmaps from 50 %. In the SEACAST set-up it runs as SEACAST's adapter
ran it: sessions on every connection, bitmaps from the first chunk.

### Choices the sources leave open (parameters; the default is the recommended value)

| Parameter (`CParams`) | Default | Why |
|---|---|---|
| `compress` | 0.712 | SEACAST's measured payload; mainnet payloads compress differently |
| `batch_publish` | on | first copies first (go-libp2p-pubsub #607); EIP-8411 does not say |
| `max_push_share` | 2 | #12671 says "MAY limit"; Lighthouse prototype |
| `request_order` | random (`rarest` in `woof`) | open in #12671; WOOF says rarest first |
| `woof_header` | 2,843 B | WOOF draft, committee of 2,048 (leansim: 2,400) |
| `source_offers` | `ack` | SEACAST default; `publish` is what the research implementation does |
| `R`, `R_fast` | 2, 6 | SEACAST reference values (main: "no degree by size and no key for one") |
| `paced`, `repair` | on | SEACAST tier 4 |
| `sessions` | mesh | ethp2p sessions on the mesh; `all` in the SEACAST set-up |
| `rlnc_max_k` | 128 | memory bound of exact rank tracking |

### What SEACAST's main branch changes (unreleased, `cda2a27`, 2026-11-30)

The model follows the release. main's changelog section "After v0.13.0-rc.1 — not yet released" makes these
changes, among others:

- **Push degree.** It is no longer to be "keyed on K": "Each node sets `R` within its bound ... reference value,
  2 ... This document gives no degree by size and no key for one". Lite §5.1 now reads "The source pushes each chunk
  to `R` peers".
- **Writer wake-ups.** The window's first writer is woken after a discard, and any queued entry wakes the peer's
  writer.
- **Connection close.** A connection close may count as a window timeout.
- **`MAX_SEGMENT_SIZE`.** It becomes the payload type's `MAX_CHUNK_SIZE`.
- **`MAX_PENDING_GROUPS`.** It gets a lower bound.
- **`GUARD_GRACE`.**
  - It gets a rule for when its clock starts: the source counts a push "as it plans it", a forwarding node "once it
    is queued".
  - It gets the note "The measured runs recorded demotions of honest peers at 200 ms".

None of these changes a constant the model uses, and none would change its results:

- The model already starts the guard's clock as main says.
- It already wakes the writer on every queued entry.
- It has no connection closes.

What does change is the status of `R` = 2 at every size: it is now the text's reference value rather than an open
question.


### How to run

```
python choice_sim.py --selftest    # also part of gossip_sim.py --selftest
python choice_sim.py choice --quick    # every part, N = 500, 2 seeds
python choice_sim.py choice            # N = 2,000 (proof 1,000), 5 seeds
python choice_sim.py choice --part reference,seacast-setup
python choice_sim.py choice --part proof --objects 16
python choice_sim.py single --size 4MiB --home-share 1 --quick
```

The parts are `reference`, `seacast-setup`, `proof`, `size`, `uplink`, `silent` and `conns`. Each part prints its
tables and writes `results/choice-<part>[-quick].txt` and `.csv`. A `proof` run limited with `--objects` gets
`-objs<list>` in its file name. Every printed table is at most 78 columns wide; `table()` checks this.

Wall times for the full runs, with nine of them running at once on a 12-thread Windows laptop (Python 3.13):

| Part | Wall time |
|---|---|
| seacast-setup | 166 s |
| proof, 1 object | 110 s |
| reference | 1826 s |
| size | 2328 s |
| uplink | 1995 s |
| silent | 1669 s |
| conns | 1388 s |
| proof, 4 objects | 738 s |
| proof, 16 objects | 3562 s |

The quick runs (`--quick`, N = 500, 2 seeds) take 80-165 s per part, and 753 s for `proof`. Their results are in
`results/choice-*-quick.*`.

One seed of all six arms at N = 2,000 with 100 connections takes about 90 s on an idle machine.

**Columns.**

- `t50 / t90 / t95 / t99 / t100`: seconds until 50 / 90 / 95 / 99 / 100 % of honest nodes can rebuild every object.
- `<=1s` to `<=4s`: the share of honest nodes that can rebuild by 1, 2, 3 and 4 s.
- `up`: upload per honest node, all bytes on the wire (pieces, headers, duplicates), in MiB. In the `proof` part it
  is in MB, to compare with leansim.
- `p99h`: the 99th percentile of upload over home nodes, the publisher included.
- `1st-s`: the upload of the busiest home relay in the first second, in MB. Publishers are left out.
- `pub`: the publisher's upload, per object.
- `recv`: what an honest node receives, in MiB.
- `waste`: duplicates, plus pieces that arrived after the node could rebuild, in MiB per node.
- `ctrl`: control messages per node.
- `xcopy`: `up` divided by (objects × object size), leansim's "× one copy".


### Self-test

`python gossip_sim.py --selftest` runs the old checks first, unchanged, then these (`choice_sim.py --selftest` runs
only these):

```
ok  chunks-gossipsub on a line: 70.0 ms = 5 x 10 ms upload + 2 x 10 ms
ok  waggle-8411 on a line: 80.0 ms = the same + 10 ms (tracking known)
ok  Reed-Solomon GF(2^8), 0x11d: all 70 sets of 4 of 8 pieces rebuild the data
ok  pieces: SEACAST 64+64 of 11,661 B at 1 MiB, plain and uncompressed at
    4 MiB; EIP-8411 64 chunks; 200 kB in 64 pieces of 3,125 B (WOOF)
ok  seven arms, 300 nodes, 0% silent: every honest node rebuilds,
    sent = received, silent nodes send nothing
ok  seven arms, 300 nodes, 10% silent: every honest node rebuilds,
    sent = received, silent nodes send nothing
ok  new arms: useful bytes = k pieces per node, no chunk twice to a peer;
    waggle: <= 1 request per peer, no push after PUSH_PHASE, no request
    within REQUEST_DELAY, pushes per peer <= the limit; seacast: one ask
    per chunk per IWANT_WINDOW, none to a peer with one outstanding,
    in flight <= W, pushes <= R
ok  same seed, same numbers, for all seven arms
ok  MultiRun with one object gives exactly Sim.run's numbers, all arms
ok  four objects from four publishers: every node rebuilds each,
    sent = received, useful bytes = k pieces per object, uploads fit one
    link per node; woof: header at most once per peer, no request within
    REQUEST_DELAY after tracking starts
all choice self-tests passed in 32.2 s
```

What these checks cover:

- **Known answers.** The two line tests are worked out by hand on the 3-node line. The SEACAST chunk size and the
  WOOF piece size are the figures the texts give.
- **Conservation and rules, on a 300-node network with 0 % and 10 % silent nodes, for every arm.**
  - Every honest node rebuilds, and bytes sent = bytes received.
  - Silent nodes send nothing.
  - The useful bytes at each node are exactly k pieces (headers counted apart).
  - The rules the texts set are never broken: request limits, push phase, request delay, push limits, ask window,
    send window, push budget. Breaking one fails the test.
- **The shared links.** `MultiRun` with one object gives `Sim.run`'s numbers to the last digit. With four objects,
  each node's uploads fit into one link.

The only change to `gossip_sim.py` is the two-line hook that runs these checks. To check that the old results did
not move, `python gossip_sim.py --selftest` and `python gossip_sim.py sweep-home --quick --no-save` were run before
and after this work. Diffing the outputs shows no change apart from the wall-time lines.

### Results (N = 2,000, 5 seeds; `results/choice-*.txt`)

All numbers are outputs of this model, not measurements. Times are seconds after publication and are means over the
seeds.

#### 1. Reference: 1 MiB, 50 % home nodes, ~100 connections

`python choice_sim.py choice --part reference`

```
# reference / reference: 1 MiB, 50 % home, home publisher
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    1.097  1.217  1.328  1.578   41%  100%  100%  100%
chunks-gossipsub  1.174  1.287  1.357  1.433    9%  100%  100%  100%
waggle-8411       1.278  1.448  1.597  1.711    0%  100%  100%  100%
seacast-lite      0.851  0.941  1.013  1.098   98%  100%  100%  100%
rs-chunks         1.811  2.187  2.441  2.702    0%   72%  100%  100%
rlnc              1.141  1.512  1.762  1.925   30%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    3.01  8.40   1.39  25.34  3.01   2.30    75
chunks-gossipsub  3.91  3.52   2.40  15.38  3.91   3.18   685
waggle-8411       1.17  3.09   2.27   3.71  1.17   0.45  2295
seacast-lite      2.02  1.98   2.24   2.58  2.02   1.28  1342
rs-chunks         1.69  2.30   1.61   2.08  1.69   0.98    10
rlnc              1.25  1.68   1.79   1.76  1.25   0.39   638

# reference / data-centre publisher
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    0.431  0.549  0.655  0.859  100%  100%  100%  100%
chunks-gossipsub  0.345  0.476  0.586  0.802  100%  100%  100%  100%
waggle-8411       0.984  1.190  1.367  1.475   52%  100%  100%  100%
seacast-lite      0.422  0.503  0.581  0.682  100%  100%  100%  100%
rs-chunks         1.749  2.134  2.411  2.612    0%   76%  100%  100%
rlnc              1.106  1.483  1.733  1.892   37%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.98  7.26   2.17  15.37  2.98   2.27    75
chunks-gossipsub  3.28  5.65   2.38  12.52  3.28   2.55   649
waggle-8411       1.76  2.83   2.35   4.09  1.76   1.04  1502
seacast-lite      2.12  1.34   1.55  12.23  2.12   1.39  1469
rs-chunks         1.64  2.22   1.63   2.20  1.64   0.92    10
rlnc              1.19  1.60   1.57   1.93  1.19   0.33   638

# reference / 100 % home nodes
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    3.837  4.519  4.807  4.997    0%    2%   14%   60%
chunks-gossipsub  1.691  1.817  1.884  1.942    0%  100%  100%  100%
waggle-8411       1.426  1.567  1.677  1.773    0%  100%  100%  100%
seacast-lite      1.067  1.193  1.286  1.331   34%  100%  100%  100%
rs-chunks         1.898  2.162  2.424  2.675    0%   67%  100%  100%
rlnc              1.304  1.560  1.785  1.967   13%   99%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up   p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.96  21.92   1.38  42.42  2.96   2.25    75
chunks-gossipsub  3.30   4.34   2.37  16.48  3.30   2.57   708
waggle-8411       1.06   3.09   2.28   3.40  1.06   0.34  2454
seacast-lite      1.23   2.28   2.14   2.67  1.23   0.49  1333
rs-chunks         1.78   2.45   1.51   1.92  1.78   1.06    10
rlnc              1.39   1.95   1.63   1.64  1.39   0.53   638
```

#### 2. Sensitivity (N = 2,000, 5 seeds)

```
# size / object size
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
size     arm                 t50    t99   t100  <=3s     up   recv  waste
0.25MiB  mesh+idontwant    0.552  0.743  0.825  100%   0.85   0.85   0.67
0.25MiB  chunks-gossipsub  0.653  0.813  0.873  100%   1.29   1.29   1.09
0.25MiB  waggle-8411       0.617  0.900  0.965  100%   0.46   0.46   0.26
0.25MiB  seacast-lite      0.437  0.600  0.656  100%   0.61   0.61   0.43
0.25MiB  rs-chunks         0.582  0.898  1.008  100%   0.48   0.48   0.30
0.25MiB  rlnc              0.453  0.695  0.782  100%   0.38   0.38   0.19
1MiB     mesh+idontwant    1.097  1.328  1.578  100%   3.01   3.01   2.30
1MiB     chunks-gossipsub  1.174  1.357  1.433  100%   3.91   3.91   3.18
1MiB     waggle-8411       1.278  1.597  1.711  100%   1.17   1.17   0.45
1MiB     seacast-lite      0.851  1.013  1.098  100%   2.02   2.02   1.28
1MiB     rs-chunks         1.811  2.441  2.702  100%   1.69   1.69   0.98
1MiB     rlnc              1.141  1.762  1.925  100%   1.25   1.25   0.39
4MiB     mesh+idontwant    3.000  3.402  4.237   42%  12.29  12.29   9.44
4MiB     chunks-gossipsub  4.373  4.544  4.612   15%  15.03  15.03  12.16
4MiB     waggle-8411       4.219  5.372  5.647    0%   3.62   3.62   0.77
4MiB     seacast-lite      2.855  3.110  3.305   92%   9.50   9.50   5.41
4MiB     rs-chunks         5.573  8.167  8.841    0%   5.43   5.43   2.57
4MiB     rlnc              2.348  3.404  3.637   91%   4.98   4.98   1.55
```

```
# uplink / uplink of home nodes
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
up   arm                 t50    t99   t100  <=3s    up  recv  waste
20M  mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
20M  chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
20M  waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
20M  seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
20M  rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
20M  rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
10M  mesh+idontwant    1.575  1.806  2.278  100%  2.94  2.94   2.23
10M  chunks-gossipsub  1.879  2.063  2.140  100%  3.70  3.70   2.97
10M  waggle-8411       2.116  2.613  2.772  100%  1.04  1.04   0.31
10M  seacast-lite      1.232  1.393  1.466  100%  1.88  1.88   1.14
10M  rs-chunks         2.022  2.651  2.874  100%  1.77  1.77   1.06
10M  rlnc              1.441  1.907  2.052  100%  1.44  1.44   0.59
5M   mesh+idontwant    2.536  2.770  4.275   60%  2.95  2.95   2.24
5M   chunks-gossipsub  4.527  4.694  4.776    5%  3.76  3.76   3.03
5M   waggle-8411       3.860  4.617  4.849    0%  0.99  0.99   0.27
5M   seacast-lite      1.946  2.116  2.217  100%  1.77  1.77   1.03
5M   rs-chunks         2.560  3.067  3.304   97%  1.83  1.83   1.12
5M   rlnc              2.115  2.360  2.484  100%  1.73  1.73   0.87
```

```
# silent / share of silent nodes
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
silent  arm                 t50    t99   t100  <=3s    up  recv  waste
0%      mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
0%      chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
0%      waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
0%      seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
0%      rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
0%      rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
10%     mesh+idontwant    1.129  1.369  1.766  100%  3.39  2.67   1.96
10%     chunks-gossipsub  1.584  1.755  1.838  100%  4.36  3.63   2.90
10%     waggle-8411       1.230  1.515  1.654  100%  1.16  1.16   0.44
10%     seacast-lite      0.897  1.074  1.189  100%  2.28  1.91   1.18
10%     rs-chunks         1.874  2.718  3.350  100%  2.91  1.61   0.89
10%     rlnc              1.217  2.066  2.691  100%  2.09  1.23   0.37
20%     mesh+idontwant    1.156  1.451  1.988  100%  3.79  2.36   1.65
20%     chunks-gossipsub  1.555  1.753  1.857  100%  4.67  3.20   2.47
20%     waggle-8411       1.180  1.449  1.534  100%  1.16  1.16   0.44
20%     seacast-lite      1.109  1.304  1.396  100%  2.58  1.84   1.11
20%     rs-chunks         1.987  3.179  4.491   98%  3.97  1.56   0.85
20%     rlnc              1.394  2.524  3.752  100%  3.02  1.29   0.43
```

```
# conns / connections per node
# N=2000, peers~16, D=8, seeds=1..5  (s; MiB/node)
conns  arm                 t50    t99   t100  <=3s    up  recv  waste
16     mesh+idontwant    1.002  1.245  1.514  100%  2.70  2.70   1.99
16     chunks-gossipsub  1.077  1.285  1.400  100%  3.57  3.57   2.84
16     waggle-8411       1.233  1.920  2.246  100%  1.00  1.00   0.27
16     seacast-lite      0.869  1.025  1.091  100%  2.01  2.01   1.27
16     rs-chunks         1.854  2.496  2.731  100%  1.68  1.68   0.96
16     rlnc              1.187  1.799  1.959  100%  1.26  1.26   0.40
32     mesh+idontwant    1.009  1.246  1.464  100%  2.79  2.79   2.08
32     chunks-gossipsub  1.063  1.264  1.379  100%  3.66  3.66   2.93
32     waggle-8411       1.122  1.553  1.631  100%  1.08  1.08   0.36
32     seacast-lite      0.893  1.044  1.117  100%  2.01  2.01   1.28
32     rs-chunks         1.893  2.530  2.753  100%  1.74  1.74   1.02
32     rlnc              1.213  1.787  1.956  100%  1.32  1.32   0.46
100    mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
100    chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
100    waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
100    seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
100    rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
100    rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
```

In the `conns` table the second header line shows the connections of the first row only (`peers~16`); the `conns`
column gives the value of each row. The rows for 100 connections are the reference run.

#### 3. SEACAST's comparison set-up and Kiraly's Waggle runs (N = 500 and 100, 16 connections, 5 seeds)

`python choice_sim.py choice --part seacast-setup`

```
# seacast-setup / 500 nodes, 16 conns, all home 50/100 Mbit/s
# N=500, peers~16, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    1.431  1.750  1.912  1.984   11%  100%  100%  100%
chunks-gossipsub  0.884  0.989  1.058  1.085   92%  100%  100%  100%
waggle-8411       0.954  1.285  1.541  1.823   60%  100%  100%  100%
seacast-lite      0.597  0.724  0.820  0.866  100%  100%  100%  100%
rs-chunks         1.271  1.508  1.720  1.841   22%  100%  100%  100%
rlnc              0.845  1.080  1.285  1.484   78%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.85  9.68   4.97  10.39  2.85   2.14    25
chunks-gossipsub  3.81  4.99   5.50   5.80  3.81   3.08   568
waggle-8411       1.14  2.15   2.57   2.23  1.14   0.42   333
seacast-lite      1.66  3.37   3.92   4.36  1.66   0.92  1393
rs-chunks         1.47  2.22   2.14   2.23  1.47   0.75  1014
rlnc              1.23  1.90   2.17   2.10  1.23   0.37  1014

# seacast-setup / dcb20: 20 % at 1 Gbit/s, data-centre publisher
# N=500, peers~16, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    0.653  0.900  1.057  1.165   94%  100%  100%  100%
chunks-gossipsub  0.674  0.840  0.915  0.954   98%  100%  100%  100%
waggle-8411       0.839  1.115  1.361  1.643   76%  100%  100%  100%
seacast-lite      0.461  0.562  0.648  0.725  100%  100%  100%  100%
rs-chunks         1.287  1.544  1.745  1.916   23%   99%  100%  100%
rlnc              0.900  1.111  1.315  1.464   68%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.68  7.54   5.44   9.82  2.68   1.97    24
chunks-gossipsub  3.55  5.08   5.92   9.27  3.55   2.82   566
waggle-8411       1.20  1.96   2.28   2.06  1.20   0.48   287
seacast-lite      1.97  3.16   3.66  12.89  1.97   1.24  1436
rs-chunks         1.51  2.29   2.21   2.15  1.51   0.79  1014
rlnc              1.34  2.06   2.25   2.03  1.34   0.49  1014

# seacast-setup / 100 nodes, 16 conns, all home (Kiraly's runs)
# N=100, peers~16, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    1.080  1.402  1.554  1.588   39%  100%  100%  100%
chunks-gossipsub  0.797  0.895  0.946  0.977  100%  100%  100%  100%
waggle-8411       0.894  1.193  1.434  1.494   68%  100%  100%  100%
seacast-lite      0.553  0.653  0.731  0.757  100%  100%  100%  100%
rs-chunks         1.239  1.437  1.632  1.702   21%  100%  100%  100%
rlnc              0.804  1.010  1.169  1.215   88%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s   pub  recv  waste  ctrl
mesh+idontwant    2.90  9.54   5.17  9.96  2.90   2.20    24
chunks-gossipsub  3.67  4.71   4.93  5.97  3.67   2.95   560
waggle-8411       1.13  2.02   2.18  1.98  1.13   0.41   314
seacast-lite      1.65  3.24   3.40  3.36  1.65   0.93  1397
rs-chunks         1.46  2.18   1.96  1.91  1.46   0.75   981
rlnc              1.25  1.87   1.98  1.82  1.25   0.40   981
```

#### 4. 200 kB proofs: one, four and sixteen at once (leansim's bandwidth mix, N = 1,000, ~34 connections, 5 seeds)

`python choice_sim.py choice --part proof --objects 1` (and `4`, `16`)

```
# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s    up  xcopy  ctrl
1     mesh+idontwant    0.438  0.592  0.729  100%  0.96   4.81    28
1     chunks-gossipsub  0.479  0.585  0.670  100%  1.43   7.17   588
1     waggle-8411       0.579  0.812  0.960  100%  0.49   2.43   436
1     seacast-lite      0.341  0.480  0.560  100%  0.67   3.34   342
1     rs-chunks         0.503  0.718  0.885  100%  0.56   2.81    10
1     rlnc              0.397  0.573  0.669  100%  0.46   2.32   128
1     woof              0.668  0.900  1.053  100%  0.47   2.34   399

# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s    up  xcopy  ctrl
4     mesh+idontwant    0.577  0.782  0.982  100%  3.11   3.89   111
4     chunks-gossipsub  0.783  0.921  0.996  100%  4.28   5.35  2365
4     waggle-8411       0.787  1.011  1.184  100%  1.63   2.04  2027
4     seacast-lite      0.514  0.650  0.773  100%  2.34   2.93  1302
4     rs-chunks         0.771  0.950  1.090  100%  2.16   2.70    39
4     rlnc              0.644  0.771  0.871  100%  1.79   2.24   511
4     woof              0.825  1.039  1.190  100%  1.62   2.02  1787

# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s     up  xcopy   ctrl
16    mesh+idontwant    0.890  1.323  2.020  100%   9.11   2.85    448
16    chunks-gossipsub  1.378  1.651  1.954  100%  11.14   3.48   9562
16    waggle-8411       1.291  1.435  1.578  100%   5.40   1.69  12423
16    seacast-lite      0.825  1.007  1.331  100%   7.21   2.25   4815
16    rs-chunks         1.159  1.332  1.494  100%   6.92   2.16    157
16    rlnc              0.969  1.132  1.258  100%   5.83   1.82   2043
16    woof              1.291  1.422  1.586  100%   5.31   1.66  10985
```


### Validation against published figures (no tuning)

No constant was changed to get closer to any of these figures. Every value is the source's default or the set-up
the publication states.

**A. SEACAST's one-simulator comparison** (Chapter 35, Table 35.9).

The published set-up: 500 nodes, 16 connections, 1 MiB, 10 networks, medians, p99 and MiB received per node "on the
wire". Ours: the same nodes, connections, payload and bandwidths, 5 seeds, means. `rs-chunks` runs as SEACAST's
adapter ran ECBroadcast: sessions on every connection, bitmaps from the first chunk.

| Network | Arm | published p99 | ours t99 | published MiB | ours `recv` MiB |
|---|---|---|---|---|---|
| all home | SEACAST tier 4 / `seacast-lite` | 0.638 s | 0.820 s | 1.31 | 1.66 |
| all home | ECBroadcast RS / `rs-chunks` | 0.967 s | 1.720 s | 3.67 | 1.47 |
| all home | gossipsub / `mesh+idontwant` | 4.52 s | 1.912 s | 4.20 | 2.85 |
| dcb20 | SEACAST / `seacast-lite` | 0.449 s | 0.648 s | 1.65 | 1.97 |
| dcb20 | ECBroadcast / `rs-chunks` | 0.577 s | 1.745 s | 2.86 | 1.51 |
| dcb20 | gossipsub / `mesh+idontwant` | 1.58 s | 1.057 s | 3.78 | 2.68 |

Where the model agrees:

- SEACAST is the fastest of the three in both networks.
- SEACAST is faster and lighter than gossipsub in both networks.
- On the all-home network the time order is SEACAST < RS < gossipsub, as published.
- A data-centre builder speeds SEACAST up by about a quarter in both (0.638 to 0.449 s published; 0.820 to 0.648 s
  ours).

Where it does not:

- **Our SEACAST is 29 % (all home) and 44 % (dcb20) slower, and sends 27 % and 19 % more.** A breakdown of one
  all-home run (N = 500, seed 1) shows where the extra bytes go. Of the 1.70 MiB a node receives, 0.73 MiB are the
  K chunks it needs, 0.51 MiB are duplicates (half of them repair pushes; without card 10's repair, 1.43 MiB) and
  0.46 MiB are chunks that arrive after the node already holds K. Two features of the model may explain this, but we
  have not tested either:
  - our send window holds W = 69 chunks at 50 Mbit/s, and HAVEs are the only brake;
  - control is free, so nothing slows the pushes down.
- **Our RS is 1.8× (all home) and 3× (dcb20) slower, and sends 2.5× and 1.9× fewer bytes than ECBroadcast.** The model
  keeps one chunk in flight per peer (`--window 1`). The published ECBroadcast "most of [its] bytes are duplicates
  that arrive before a cancellation takes effect". The two sit at opposite ends of the same trade-off, so on this
  comparison the RS arm is not a model of ECBroadcast as run there.
- **Our gossipsub is 2.4× faster on the all-home network.** Possible causes: `IDONTWANT` (stock go-libp2p-pubsub
  0.15 has it too), free control, no QUIC overhead, and no flood publishing. With a data-centre builder our gossipsub
  is faster than our RS, which reverses the published order.

**B. Kiraly's runs of #12671 on go-waggle** (comment on EIPs #12671, 2026-11-19; the harness is not public).

The set-up: 100 nodes, all at home, 1 MiB, 10 seeds, 16 connections, p99 and received bytes per node. The comment
gives no bandwidth; we assume the 50/100 Mbit/s of his other runs.

| Arm | published p99 | ours t99 | published MiB received | ours `recv` |
|---|---|---|---|---|
| SEACAST tier 4 / `seacast-lite` | 556 ms | 731 ms | 1.23 | 1.65 |
| #12671 / `waggle-8411` | 985 ms | 1,434 ms | 1.36 | 1.13 |
| #12674 (coded descriptor) | 938 ms | not modelled | 1.49 | - |

- **Agrees:** SEACAST is faster than #12671's rules, by a similar factor: 1.77× published, 1.96× here.
- **Does not agree:**
  - both of our times are longer (31 % and 46 %);
  - the byte order is reversed. Here `waggle-8411` receives the fewest bytes of all arms, while Kiraly measured it
    above SEACAST. His bytes include the transport and every control message, and Waggle's `ChunkMetadata` to every
    peer every 50 ms costs nothing in our model.

**C. leansim** (kamilsa/leansim, report at `8c91059d`).

The set-up: Shadow, 3,713 hosts (18.1 % at 1 Gbit/s, 81.9 % at 50/100 Mbit/s), about 33 connections, 200,000-byte
proofs, 16 committees, round 2, seeds 42/43. Kamil later said he used 50 connections (P2P #12).

"One proof per committee" means **16 proofs at once**; "four" means 64.

Our `proof` part keeps leansim's bandwidth mix and connection count and data-centre producers. It scales the network
down to 1,000 nodes and sends 1, 4 or 16 proofs at once. leansim's 95th percentile is "ready" (one proof of every
committee). Ours is "every object", the same thing when there is one proof per committee.

| leansim strategy / our arm (16 proofs at once) | leansim p95 (seed 42 / 43) | ours t95 | leansim MB sent per host | ours `up` MB | leansim × one copy | ours `xcopy` |
|---|---|---|---|---|---|---|
| WOOF / `woof` | 1.44 / 1.43 s | 1.422 s | 5.8 | 5.31 | 1.82 | 1.66 |
| whole proof on gossipsub / `mesh+idontwant` | 1.80 / 1.84 s | 1.323 s | 20.3 | 9.11 | 6.36 / 6.32 | 2.85 |
| SEACAST v0.12.0 tier 4 on Waggle (removed from the report on 2026-12-01) / `seacast-lite` | 1.86 / 1.82 s | 1.007 s | 7.6 | 7.21 | 2.38 / 2.41 | 2.25 |
| announce and pull | 3.05 / 2.83 s | not modelled | 3.3 | - | 1.02 | - |

Where the model agrees:

- **WOOF matches in time and comes close in bytes.** Our `woof` reaches 95 % of nodes at 1.42 s, against leansim's
  1.44 / 1.43 s. It sends 1.66 copies, against 1.82; leansim counts every QUIC stream write, control included.
- **SEACAST's bytes are close:** 2.25 copies here, 2.38 / 2.41 in leansim.
- **Bytes per copy rank in the same order:** WOOF < SEACAST < whole-message gossipsub.

Where it does not:

- **Whole-message gossipsub sends far fewer bytes here.** Our gossipsub sends 2.85 copies, against 6.3-6.8 in leansim
  (and 4.8 here with a single proof). It is also faster: 1.32 against 1.80 s.

  Our guess is the queueing model. In our model a node's transmissions wait in one application-level queue, where
  an IDONTWANT can still drop them, and with 16 proofs queued at once many copies are dropped. A QUIC stack writes to
  streams at once, so in leansim the copies are already sent when the IDONTWANT arrives. We have not tested this.
- **The order of SEACAST and WOOF is reversed.** Here SEACAST is the fastest arm (1.01 s); in leansim it trailed WOOF
  "in every case and seed" (1.86 against 1.44 s). The two SEACASTs differ in several ways:
  - leansim's is an independent implementation on the Waggle binding, whose "push relation settled at about
    6 peers", with the guard left out and "constants sized for a 1 MiB payload";
  - ours uses the gossipsub binding's fixed D = 8 mesh, free control messages and the guard.

  We have not found which of these causes the difference.
- **Not modelled.** leansim's 64-proof case ("four proofs per committee": announce and pull 2.03 / 2.07 s and
  13.1 MB, WOOF 2.87 / 2.88 s and 23.7 MB, gossipsub 3.17 / 3.14 s and 85.9 MB) is not run here. Neither is announce
  and pull with announcements to every connection.

**D. ethp2p's own figures** (Chapter 33, Tables 33.4 and 33.6).

ethp2p published times only for a degree-4 ring, which says nothing about absolute times here. Only ratios can be
compared:

- its gossipsub / RS ratio at p50 is 2.6× at 3 × 100 KiB and 4.2× at 2 MiB;
- on our all-home 1 MiB network, `mesh+idontwant` / `rs-chunks` at t50 is 3.837 / 1.898 = 2.0×. That lies between
  ethp2p's two points and below `gossip_sim.py`'s 3.7× at 2 MB.

With half the nodes at home our mesh is faster than our RS (1.097 against 1.811 s at t50). Table 33.6's text found
1.4× in RS's favour at 2 MB with k = 16. The likely difference is the 64 chunks of 16 KiB with one in flight per peer,
which slow RS down, but we have not checked it.

The ethp2p arms themselves are unchanged, so Tables 33.4 and 33.6 stay reproducible with `gossip_sim.py`
(old-results check above).


### What this shows

All of this holds in this model, on its network.

- **`seacast-lite` has the shortest t99 in every 1 MiB scenario, and at 0.25 and 4 MiB.**
  - The reference t99 is 1.01 s, against 1.33-2.44 s for the others.
  - It stays the fastest with 16 to 100 connections, at 5 to 20 Mbit/s home uplinks and with up to 20 % silent nodes.
  - With a data-centre builder, `chunks-gossipsub` matches it (0.58 s t99).
  - At 4 MiB, `rlnc` has the shorter median.
  - It sends about 2 MiB per node, 2.8 copies of the compressed payload with headers. That is more than
    `waggle-8411`, `rlnc` or `rs-chunks`, and less than the two gossipsub arms.
- **`waggle-8411` sends the fewest bytes but is slower.**
  - It sends 1.0-1.2 MiB per node, about 1.5 copies, with a t99 of 1.6 s in the reference.
  - It gains little from a data-centre builder (t99 1.37 s, against 0.58 s for SEACAST). The rules push each chunk to
    2 peers, and the rest is pulled one request per peer at a time.
  - It suffers most from fewer connections (t99 1.92 s at 16) and from slow uplinks (4.6 s at 5 Mbit/s).
  - Silent nodes do not slow it. They never announce, so nobody pushes to them.
- **`chunks-gossipsub` (the EIP-8411 base text) is fast where bandwidth is ample and costly everywhere.**
  - It sends 3.3-3.9 MiB per node, 4.5 to 5.4 copies.
  - It falls behind at 5 Mbit/s home uplinks (t99 4.7 s), at 4 MiB, and with silent mesh peers.
- **Whole-message gossipsub breaks down when everyone is at home** (t99 4.8 s at 100 % home). Its home publisher
  uploads 25-42 MiB, because the lazy path's IWANTs all go to it.
- **The ethp2p models** (one chunk in flight per peer, 64 chunks) are the lightest after Waggle, but slow at 1 MiB.
  `rlnc` is the fastest arm at t50 at 4 MiB, and its tail grows with silent nodes.
- **Proofs** (Section 4): **One 200 kB proof.**
  - `seacast-lite` (t95 0.48 s) and `rlnc` (0.57 s) are the fastest.
  - `woof` is the slowest arm (0.90 s). It loses time at each node: tracking starts only with the first message,
    requests wait `REQUEST_DELAY` after that, and the first piece to each peer carries the 2,843-byte header.
  - Its bytes are among the lowest: 2.3 copies, as for `waggle-8411` and `rlnc`.

  **Sixteen proofs at once.** The gaps shrink, and the arms rank `seacast-lite` 1.01 s, `rlnc` 1.13, `mesh+idontwant`
  1.32, `rs-chunks` 1.33, `woof` 1.42, `waggle-8411` 1.44, `chunks-gossipsub` 1.65 (t95).
  - `woof` and `waggle-8411` send the fewest bytes (1.66-1.69 copies).
  - `chunks-gossipsub` sends the most (3.48).
  - The draft's own caveat applies: its constants "were not tuned for proofs".

### What this does not show

- **Which candidate Ethereum should choose.** The model leaves out:
  - adversaries other than silent nodes (withholding builders, invalid chunks, false bitmaps), against which coding
    and scoring matter;
  - CPU time for coding, proofs and signatures;
  - mainnet topology, compression and the other traffic in a slot.
- **Transport costs.** Control messages are free and instant, and there is no QUIC, congestion control or loss. This
  flatters every arm that sends many control messages: `waggle-8411`'s announcements every 50 ms, SEACAST's HAVEs,
  ethp2p's bitmaps.
- **Faithful ECBroadcast and SEACAST timings.** Validation A shows that our SEACAST is 29 to 44 % slower than the
  published runs, and our RS model is the opposite of ECBroadcast's in-flight behaviour. The order of SEACAST,
  ECBroadcast and gossipsub matches on the all-home network only.
- **The Waggle binding of SEACAST, tier 3, #12674's coded descriptor, or leansim's 64-proof case.** None of them
  is modelled.
- **Statistical certainty.** Each figure is a mean over 5 seeds (2 with `--quick`). The files hold only means, with
  no spread across seeds. Differences under about 5 % should not be read as an order.

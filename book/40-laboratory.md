# Chapter 40. Laboratory: experiments you can run

> **In one paragraph.** Reading about a mechanism and changing it are two different kinds of knowledge. This last
> chapter is a guided tour of the six small programs in the book's `experiments/` folder: byte-level encoders,
> a Kademlia simulator, a gossip simulator, erasure codes, hash-based signatures and an attestation bandwidth
> calculator. For each one you learn what question it answers, how to run it, what to look at in its output, and
> three or four exercises in which you change a parameter, predict the result, and then check it. Several exercises
> redo a classical result with post-quantum sizes. The chapter ends with the limits of these toys and with the real
> tools that the research community uses.

**You need:** Python 3.13; `numpy` for Sections 40.4 and 40.5; `pycryptodome` for Section 40.2. Each section names the chapters
it supports: 40.2 supports Chapters 3, 8, 18 and 34; 40.3 supports Chapters 4, 8, 24 and 34; 40.4 supports Chapters
5, 19, 20, 28 and 33; 40.5 supports Chapters 5, 23, 33 and 36; 40.6 supports Chapters 2, 26 and 27; 40.7 supports
Chapters 21, 28 and 31. **You will meet again:** nothing; this is the end of the book, and the start of your own
measurements.

## 40.1 How to work in the laboratory

The book has made many quantitative claims. A node's routing table holds about 1.6 % of a 10,000-node network. In
the book's model, a gossipsub mesh sends each node about eight copies of every message. A post-quantum signature does not fit in a node
record. Each claim rests on arithmetic or on a model, and each model has knobs. An engineer who has turned the knobs
can tell which claims are robust and which depend on one assumption. That is the goal of this chapter.

The six experiments share a few conventions. Learn them once.

- **Folder.** Each experiment lives in `experiments/<name>/`. Run every command from inside that folder. The
  `README.md` there explains the model, the commands and the results in more detail than this chapter can.
- **Python.** All experiments need Python 3.13. Two of them, `gossip-sim` and `erasure-coding`, need `numpy`; the
  others use only the standard library, except `wire-formats`, which needs `pycryptodome` for the Keccak-256 hash
  of node IDs. Nothing needs network access at run time.
- **Determinism.** Every random choice comes from a seed (`--seed`, default 1). The same command gives the same
  output on every machine, except for wall-clock timing tables. So if your output differs from a number printed in
  this chapter, something in your copy of the code is different.
- **Quick mode.** Slow commands offer `--quick`, which uses a smaller network or fewer trials. Quick runs write their
  output to a separate `*_quick.txt` file.
- **Self-tests.** Every experiment has a self-test (`--selftest`, or a `selftest` command). Run it first. The
  self-tests check known answers from specifications and conservation rules, such as "every node received the message
  exactly once as a first delivery".
- **Results files.** Each run writes its tables into the experiment's `results/` folder, and the README quotes those
  files. When you change code for an exercise, **work on a copy of the folder**, for example
  `cp -r experiments/gossip-sim my-gossip-sim`. Then the original results stay as the reference.

One practical warning for Windows users of Git Bash: if you pipe a long output into `head`, Python may stop with
`OSError: [Errno 22] Invalid argument` when `head` closes the pipe. This is the pipe, not a bug in the experiment.
Redirect to a file instead, or use `grep`.

Every exercise in this chapter has the same shape. It states a change. It asks you to **predict** the result before
you run anything: write down a direction (up or down) and a rough size (a few per cent, a factor of two, an order of
magnitude). Then it gives the result that the authors obtained by running exactly that change. The prediction is the
important part. When your prediction is wrong, you have found the place where your mental model of the network was
wrong, and that is worth more than a correct guess.

All run times in this chapter were measured on one Windows laptop with Python 3.13.15. Your machine may be faster or
slower; the outputs will be identical.

## 40.2 Wire formats: bytes, records and identifiers

### 40.2.1 The question

What exactly goes on the wire? Chapter 3 (Encodings) taught RLP, SSZ and Snappy. Chapter 8 (Discovery on the
execution layer) and Chapter 18 (Discovery and peer management on the consensus layer) taught the Ethereum Node
Record (ENR), the fork ID of EIP-2124 and the fork digest. The `wire-formats` experiment contains small reference
implementations of all of these. It prints annotated encodings of example values, so that you can read every byte.
It also answers a question from Chapter 34 (Secure channels and node identity after elliptic curves): how much room
is left in a 300-byte node record for post-quantum keys and signatures? The answer is none.

There is no simulation here. The scripts are checked against published test vectors: 21 RLP vectors, the EIP-778
node record, 18 real mainnet bootnode records whose signatures all verify, 54 fork ID cases from EIP-2124 and
EIP-6122, and 26 fork digest vectors from the consensus specifications.

### 40.2.2 Running it

```text
cd experiments/wire-formats
python run_all.py                       # all self-tests, then every demo into results/   (1.9 s)
python rlp.py --hex c7c0c1c0c3c0c1c0    # explain any RLP bytes
python enr.py enr:-IS4QHCYrYZb...       # decode any node record (paste a full record)
```

Each script (`rlp.py`, `ssz.py`, `compare.py`, `enr.py`, `identifiers.py`, `snappy.py`) also runs alone, with or
without `--selftest`. The output of `run_all.py` is one line per self-test and ends with:

```text
all self-tests passed; demo outputs written to results/ (1.8 s)
```

### 40.2.3 What to look at

Start with the RLP explain mode. It shows the prefix byte of every item and the rule that produced it. The
eight-byte example above is the nested empty-list structure of the RLP specification:

```text
    0  c7                         list (short list, 0xc7 = 0xc0+7 B payload)
    1  c0                           list (short list, 0xc0 = 0xc0+0 B payload)
    2  c1                           list (short list, 0xc1 = 0xc0+1 B payload)
    3  c0                             list (short list, 0xc0 = 0xc0+0 B payload)
    4  c3                           list (short list, 0xc3 = 0xc0+3 B payload)
    ...
```

Then open `results/ssz.txt` and find the Electra `Attestation`. It shows the SSZ rule of Chapter 3 in one picture:
a fixed part whose layout the schema alone decides, and a variable part reached through a 4-byte offset.

```text
Attestation: 299 bytes = fixed part 236 B + variable part 63 B
   off  field                    type                   bytes
     0  aggregation_bits         offset (uint32 LE)     ec 00 00 00 -> 236
     4  data                     AttestationData        20 14 cd 00 00 00 00 00 .. (128 B)
   132  signature                Bytes96                b0 00 00 00 00 00 00 00 .. (96 B)
   228  committee_bits           Bitvector[64]          20 00 00 00 00 00 00 00
   236  aggregation_bits [var]   Bitlist[131072]        49 92 24 49 92 24 49 92 .. (63 B)
```

The offset `ec 00 00 00` is 236 in little-endian order: the bitlist starts right after the fixed part. The example
committee has 500 members, so the bitlist is 500 bits plus one delimiter bit, 501 bits, which round up to 63 bytes.

The most important table for the post-quantum part of the book is at the end of `results/enr.txt`. It re-encodes
real records with larger keys and signatures:

```text
  record                                 secp256k1 (today)            Falcon-512  ML-DSA-44 (FIPS 204)
  (key B / signature B)                            33 / 64             897 / 666           1312 / 2420
  EIP-778 test vector                         134 B (0.4x)         1604 B (5.3x)        3773 B (12.6x)
  Lighthouse bootnode                         185 B (0.6x)         1655 B (5.5x)        3824 B (12.7x)
  synthetic full Fulu node record             234 B (0.8x)         1704 B (5.7x)        3873 B (12.9x)
```

The factor in brackets is the record size divided by the 300-byte limit of EIP-778. Today a record that carries every
current consensus field (`eth2`, `attnets`, `syncnets`, `cgc`, `nfd`, `quic`) is 234 bytes. With a Falcon-512 key it
is 5.7 times too large; with ML-DSA-44 it is 12.9 times too large, and three times larger than a whole 1,280-byte
discv5 packet.

Finally, look at the fork digest table in `results/identifiers.txt`. The digests of BPO 1 and BPO 2 change although
the fork version stays `06000000`. That is the EIP-7892 mask of Chapter 18 at work, and the script reproduces the
digests that real nodes were observed to use.

### 40.2.4 Exercises

**Exercise 40.2.A - the length of the length (easy).** Encode the integers 255 and 256 and strings of 255 and 256
bytes with `rlp.encode` (for example in `python -c "import rlp; print(rlp.encode(b'a'*256)[:4].hex())"`).
*Predict* the total sizes and the first bytes before you run it.

*Result.* The integer 255 costs 2 bytes (`81 ff`) and 256 costs 3 (`82 01 00`): integers have no fixed width, so one
more byte of value means one more byte on the wire. The 255-byte string costs 257 bytes and starts `b8 ff`; the
256-byte string costs 259 bytes and starts `b9 01 00`. At 256 bytes the length itself needs two bytes, so the prefix
grows from `0xb7 + 1` to `0xb7 + 2`. This is the rule that makes RLP compact for small values and impossible to
index without parsing.

**Exercise 40.2.B - a bigger committee (easy).** In `ssz.py`, in `sample_objects()`, change the committee from 500 to
2,048 members (`range(500)` becomes `range(2048)`), and run `python ssz.py`. *Predict* the new attestation size, the
new offset, and whether the Merkle proof of a field gets longer.

*Result.* The attestation grows from 299 to 493 bytes: the bitlist grows from 63 to 257 bytes (2,049 bits). The
offset stays 236, because the fixed part did not change. The proof does not grow: the bitlist type has a fixed limit
of 131,072 bits, so its Merkle tree has a fixed depth whatever the committee size. Fixed depth is what lets light
clients and proofs rely on generalized indices that never move.

**Exercise 40.2.C - a post-quantum node record (medium; post-quantum).** In `enr.py`, extend the list `PQ_SCHEMES`
with two hash-based schemes: leanXMSS with a 32-byte key and a 2,404-byte signature (the instance used by the
PQ-Gasper branch, Chapter 26), and SLH-DSA-128s with a 32-byte key and a 7,856-byte signature. Run `python enr.py`.
*Predict* first: will a 32-byte key help, compared with Falcon's 897 bytes?

*Result* (the Falcon-512 and ML-DSA-44 columns are left out of this excerpt):

```text
  record                                 secp256k1 (today)              leanXMSS          SLH-DSA-128s
  (key B / signature B)                            33 / 64             32 / 2404             32 / 7856
  Lighthouse bootnode                         185 B (0.6x)         2526 B (8.4x)        7978 B (26.6x)
  synthetic full Fulu node record             234 B (0.8x)         2575 B (8.6x)        8027 B (26.8x)
```

The small key does not help: the signature dominates. With leanXMSS the full record is 2,575 bytes, 8.6 times the
limit and twice the discv5 packet size. With SLH-DSA-128s it is about 8 kB. There is a second problem that the
size table does not show. leanXMSS is stateful: each signature uses one leaf of the key's tree (Section 40.6). A node
re-signs its record every time a field changes and the sequence number goes up, so a stateful key would spend
leaves on record updates. Both facts support the conclusion of Chapter 34: post-quantum node identity needs a
protocol change, such as node IDs that are hashes of keys fetched separately, not only a new key type.

**Exercise 40.2.D - announce a fork that does not exist yet (harder).** In a copy of the folder, add a third entry
to `blob_schedule` in `vectors/cl_mainnet_forks.json`: `{"epoch": 430000, "max_blobs_per_block": 32}`. This epoch
and blob count are made up. Run `python identifiers.py`. *Predict*: does the consensus fork digest change? Does the
execution-layer fork ID of today's fork (BPO2) change, although BPO2 itself is unchanged?

*Result.* A new consensus digest `5065bc04` appears for "BPO 3", with the same fork version `06000000`. On the
execution side, the BPO2 row changes from `FORK_NEXT = 0` to `FORK_NEXT = 1771944023`, the timestamp of epoch
430,000, and a new fork hash `40340fef` appears for BPO3:

```text
  BPO2            1767747671  07c9462e   1771944023  ca8407c9462e84699db857
  BPO3            1771944023  40340fef   0           c68440340fef80
```

So a node that has the new schedule announces the coming fork in its `Status` message before the fork, and peers
without the update see a different `FORK_NEXT`. The validation rules of EIP-2124 (Chapter 8) let such peers stay
connected until the fork time passes. This is the mechanism that warns operators that their client is not updated.

## 40.3 Kademlia: tables, lookups and eclipse attacks

### 40.3.1 The question

How does Kademlia-style discovery, as used by discv4 and discv5, organise a node's routing table? How fast does a
lookup converge? And how cheaply can an attacker who mines node IDs take over a victim's table? Chapter 4 (Finding
peers) explained the theory, Chapter 8 the Ethereum protocols, and Chapter 24 (Attacks, privacy and measurement)
the eclipse attacks of 2018 and 2019. The `kademlia-sim` experiment lets you replay all three.

The model uses 256-bit IDs, XOR distance, k = 16 and alpha = 3. It has an explicit routing table with geth's
countermeasures (keep-old eviction, seeding before accepting pings, /24 subnet limits, the 17-bucket layout), and
"ideal" tables for up to 100,000 nodes. The lookup runs in synchronous rounds: one round stands for one round trip.

### 40.3.2 Running it

```text
cd experiments/kademlia-sim
python run.py selftest                  # all checks                     (0.3 s)
python run.py walkthrough               # one lookup by hand, discv4     (<0.1 s)
python run.py walkthrough --style v5    # the same with discv5 rules     (<0.1 s)
python run.py buckets                   # routing-table occupancy        (0.2 s)
python run.py lookup                    # lookup statistics              (10.5 s; --quick: 4 s)
python run.py sybil                     # random Sybil identities        (about 3 s)
python run.py eclipse                   # mined IDs and countermeasures  (about 18 s; --quick: 5 s)
```

Options: `--seed`, `--quick`, and for `eclipse` the attacker's `--subnets` (default 2) and `--pool` of lying IDs
(default 65,536).

### 40.3.3 What to look at

Begin with `walkthrough`. It runs one lookup on 20 nodes with 6-bit IDs, small enough to check on paper, and shows
the core idea of Kademlia: each hop reaches a table that is finer around the target. In the discv4 run, node `001010`
knows nobody in the target's quarter `11xxxx`, asks two nodes in the half `1xxxxx`, and gets nodes at distance 4 and
5 from the target in the first round. The discv5 walk-through shows the one case where discv5's "ask by distance"
rule misses a close node.

Then read `results/buckets.txt`. The table holds only about log₂ N full buckets:

```text
      N  log2 N  non-empty buckets  full buckets  entries (256 b.)  entries (geth 17 b.)
-------  ------  -----------------  ------------  ----------------  --------------------
  1,000    10.0                 10             5               101                   101
 10,000    13.3                 14             8               162                   162
100,000    16.6                 17            12               212                   212
```

A node that has seen the whole 10,000-node network keeps 162 of them, about 1.6 %. The table grows by about 16
entries each time the network doubles.

In `results/lookup.txt`, compare the `hops` and `rounds` columns. The closest node is found after about 1.5 hops at
N = 10,000, but the lookup takes about 7 rounds, because it stops only when all 16 closest candidates have been
asked, three per round. Most of a lookup confirms the answer rather than finding it. The rows with 25 % stale
entries show the second lesson: stale *answers* hurt more than stale tables. A discv4 lookup returns exactly the
right 16 nodes in only 45.5 % of cases; when responders leave dead entries out (`v4+live`), it is exact every time.

The eclipse output is the centre of the experiment. Its last table measures a restarting victim after 30 refresh
lookups, against an attacker with two /24 subnets and 272 mined IDs (about two minutes of mining):

```text
                            countermeasures  entries  attacker  table share  lookup-result share  P(lookup all attacker)
                                       none  272.600   272.600        1.000                1.000                   1.000
only: /24 limits 2 per bucket, 10 per table   36.600        20        0.594                0.853                   0.820
         keep-old + seed-first + /24 limits       81        20        0.249                0.303                   0.295
```

No single countermeasure helps much; the three together cut the attacker's table share to 25 %. But 30 % of lookups
still return only attacker nodes, because a lookup follows lying answers once it has asked one attacker node. This is
the mechanism behind the "False Friends" eclipse of 2019 that Chapter 24 describes.

### 40.3.4 Exercises

**Exercise 40.3.A - more stale entries (easy).** In a copy of the folder, in `cmd_lookup` of `run.py`, change both
loops `for churn in (0.0, 0.25):` to `for churn in (0.0, 0.25, 0.5):` and run `python run.py lookup --quick`.
*Predict* how exactness and timeouts change for `v4` and for `v4+live` when half of all table entries are dead.

*Result.* At N = 10,000 the plain discv4 lookup collapses: it is exact in 15 % of lookups (40 % at 25 % churn), it
wastes about 19 timeouts per lookup (6.6 before), and it needs 13.7 rounds instead of 9.3. The live-only variant
stays exact in 100 % of lookups with 1.7 timeouts and 7.3 rounds. The lesson is the reason for the discv5 rule that
responses carry only nodes whose liveness was checked (Chapter 8).

**Exercise 40.3.B - a wider lookup (easy).** In the same function, change `for alpha in (1, 3, 6):` to
`for alpha in (1, 3, 6, 16):` and run the quick lookup again. *Predict* rounds and messages at k = 16, alpha = 16.

*Result.* Without churn, rounds fall from 6.9 to 2.8 and messages rise from 19.2 to 38.7 FINDNODE requests. The
round count approaches the hop count (about 1.5): asking everybody at once removes the confirmation rounds. This
is the latency-against-traffic choice behind geth's alpha = 3. With 25 % churn the wide lookup is also more exact
(80 % against 40 % for discv4), because it reaches more answers before stopping.

**Exercise 40.3.C - an attacker with more addresses (medium).** Run `python run.py eclipse --quick --subnets 32`
and compare with `python run.py eclipse --quick`. *Predict*: the /24 limit allows 10 entries per subnet in the whole
table. What happens to the attacker's share when it has 32 subnets?

*Result.* With all countermeasures on, the attacker's table share rises from 0.225 to 0.809 after the refresh
lookups, and the share of lookups that return only attacker nodes rises from 0.367 to 0.450. The /24 limit helps
only as long as the attacker has few address blocks. Addresses cost money, but not much: this is why Chapter 24
treats IP-based limits as a speed bump, not a wall.

**Exercise 40.3.D - make identities expensive (harder; post-quantum).** Node IDs are hashes of public keys, so an
attacker mines IDs by generating keys. Chapter 34 discusses node IDs derived from larger post-quantum keys. Does the
key type change the cost of mining? In `run.py`, change `HASH_RATE = 35_000` (keys per second on a laptop, the rate
measured by Henningsen et al.) to `HASH_RATE = 100`, which models a key that costs 10 ms to generate. Run
`python run.py eclipse --quick` and read the first table. *Predict* the time to fill every bucket down to depth 16.

*Result.*

```text
depth j  log-dist  honest  free  attacker IDs (cum.)  hashes (cum.)  hours at 100/s
     12       244       2    14                   52       2.08e+05            0.58
     16       240       0    16                  115       4.12e+06           11.45
     24       232       0    16                  243       1.07e+09         2982.42
```

The depth-16 attack takes 11.5 hours instead of about 2 minutes: the cost grows by exactly the factor 350 between
the two rates, no more. Each deeper bucket still doubles the work. So the size of a post-quantum key does not matter
for this attack; only the time to *generate* one does. If key generation stays cheap, as it does for most schemes,
large keys give no Sybil protection. If it were deliberately slow, honest nodes would pay the same price once per
identity. This is why Chapter 4 says that Sybil limits must come from somewhere other than the ID itself.

## 40.4 Gossip: how one message spreads

### 40.4.1 The question

How fast does one message reach every node, and how many bytes does that cost? Chapter 5 (Spreading messages)
introduced the triangle of duplicates, latency and robustness. Chapter 19 (Gossipsub I) and Chapter 20 (Gossipsub
II) described the mesh, the lazy IHAVE/IWANT path and IDONTWANT. Chapter 33 (ethp2p II) described erasure-coded
broadcast. The `gossip-sim` experiment puts seven strategies on the same network and measures them with the same
ruler: `flood`, `mesh` (gossipsub v1.1), `mesh+idontwant` (v1.2), `announce-pull`, `sqrt-push` (the execution-layer
transaction rule of Chapter 11), `rs-chunks` (the ethp2p Reed-Solomon strategy) and `rlnc` (random linear network
coding).

The model is a discrete-event simulator on the book's reference network: 10,000 nodes (2,000 in quick mode), about
100 peers each, a mesh of degree D = 8, four regions with fixed delay ranges, and a mix of home nodes (20 Mbit/s up,
100 Mbit/s down) and data-centre nodes (1 Gbit/s). Each node has one upload link that sends one transmission at a
time. That single rule is what makes large messages and duplicates expensive.

### 40.4.2 Running it

```text
cd experiments/gossip-sim
python gossip_sim.py --selftest                                          (2.9 s)
python gossip_sim.py single --strategy mesh --size 2MB --quick           (about 1 s)
python gossip_sim.py compare --quick --sizes 100kB,300kB --seeds 3       (23 s)
python gossip_sim.py compare --quick --seeds 5                           (114 s, all four sizes)
python gossip_sim.py sweep-home --quick                                  (38 s)
python gossip_sim.py sweep-d --quick                                     (9 s)
```

`python gossip_sim.py -h` lists all options. The most useful are `--size` and `--sizes` (any value such as `3kB` or
`300kB`), `--home-share` (share of home nodes, default 0.5), `--publisher dc`, `--seeds`, `--bitmap-threshold`,
`--window` and `--field-prime`. A full-size run of one strategy (N = 10,000) takes 3-16 s, so use `--quick` while you
explore.

### 40.4.3 What to look at

Every table has the same columns. `t50`, `t95`, `t99` and `t100` are the seconds until that share of honest nodes
holds the validated message; `+-sd` is the spread of `t50` across seeds. `dup mean` is the wasted bytes received per
node, in units of one message. `amplif` is total bytes uploaded divided by (N × message size); the ideal is about 1.
`ctrl/node` counts control messages, and `late%` is the share of waste that arrived after the receiver was already
complete.

The table to understand first is `sweep-home`, the 2 MB message with a growing share of home nodes. An extract:

```text
size  home%        strategy   t50 s   +-sd   t95 s   t99 s  t100 s  reach%  dup mean  dup p95  amplif
 2MB      0            mesh   0.505  0.055   0.654   0.722   0.782   100.0      8.17    12.00    9.17
 2MB      0            rlnc   0.545  0.201   0.720   0.771   0.866   100.0      1.44     2.12    2.44
 2MB    100            mesh  10.131  0.134  14.085  15.397  16.987   100.0     10.15    14.00   11.15
 2MB    100  mesh+idontwant   9.410  0.124  11.554  11.836  12.374   100.0      3.88     9.00    4.88
 2MB    100            rlnc   1.981  0.065   2.178   2.245   2.332   100.0      0.49     0.96    1.49
```

With only data-centre nodes, duplicates cost almost no time, and the plain mesh is the fastest strategy. With only
home nodes, a 2 MB copy holds a 20 Mbit/s uplink for 0.8 s, so a relay that sends ten copies is busy for 8 s. The
mesh then needs 17 s to reach everybody and RLNC 2.3 s. This is the duplicates corner of the triangle turned into
seconds, and it is the argument of Chapter 33 for coded broadcast of large messages.

Then look at `amplif` for the mesh in any table: it is about 9, roughly the mean mesh degree (peers accept GRAFTs up
to 12, so the mean is above 8). And notice that the coded strategies lose for small messages: at 1 kB the mesh
reaches 99 % of nodes in 0.27 s and RS chunks in 0.80 s, because cutting a tiny message into 16 chunks turns one
transfer into a series of round trips.

### 40.4.4 Exercises

**Exercise 40.4.A - a fast publisher (easy).** Run
`python gossip_sim.py single --strategy mesh --size 2MB --quick --publisher dc` and compare with the same command
without `--publisher dc`. *Predict* the change in `t50`, in its spread, and in `t100`.

*Result.* `t50` falls from 2.24 s to 0.68 s, and its spread from ±0.41 s to ±0.01 s. But `t100` stays long (4.94 s
against 5.58 s), because home relays still push full 2 MB copies to their mesh peers. Much of the spread in push
strategies comes from the first hop: a home publisher's first copies leave one at a time through a slow uplink. Part
of the advantage of coded broadcast in the tables above is therefore an advantage for slow publishers, which is the
case Chapter 16 (The slot as a schedule) worries about for home block producers.

**Exercise 40.4.B - the mesh degree (easy).** Run `python gossip_sim.py sweep-d --quick`. *Predict* how `t50` and
`amplif` move when D goes from 4 to 12, for 100 kB and for 2 MB. Will both sizes move in the same direction?

*Result.* Amplification grows with D for both sizes (2 MB: 4.97 at D = 4, 14.49 at D = 12). But time moves in
opposite directions. For 100 kB a larger mesh is faster (t99 0.80 s at D = 4, 0.58 s at D = 12): each hop reaches
more nodes and a copy is cheap. For 2 MB a larger mesh is slower for the typical node (t50 1.85 s at D = 4, 2.69 s at
D = 12): every extra mesh peer adds 0.8 s to a home node's queue. Only the slowest nodes gain from more paths (t100
5.14 s at D = 4, 3.66 s at D = 12). One topic-wide D must serve both sizes; D = 8 is the compromise
that Chapter 19 defends.

**Exercise 40.4.C - a post-quantum attestation (medium; post-quantum).** Today an unaggregated attestation is about
240 bytes of SSZ. With a 2,404-byte leanXMSS signature it is about 2.5 kB (Chapter 28). Run
`python gossip_sim.py compare --quick --sizes 1kB,3kB --seeds 3` (25 s). *Predict*: how much slower does a 3 kB
message spread than a 1 kB message on the mesh? Does IDONTWANT start to help?

*Result.*

```text
size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif  ctrl/node
 1kB            mesh  0.128  0.009  0.239  0.272   0.314   100.0      7.66    11.00    8.66         66
 3kB            mesh  0.139  0.010  0.251  0.285   0.322   100.0      7.64    11.00    8.63         66
 3kB  mesh+idontwant  0.139  0.010  0.251  0.286   0.322   100.0      6.92    11.00    7.92         75
```

One message is only about 11 ms slower, and IDONTWANT, which now applies because the message is above its 1,000-byte
threshold, removes less than one duplicate. So the single-message view says "no problem". The real problem is the
count: about 24,600 such messages per slot instead of one, sharing the same uplinks. This simulator sends one message
at a time and cannot show that; the arithmetic of Section 40.7 does. The exercise teaches you to distrust a
single-message simulation when the load comes from many messages.

**Exercise 40.4.D - a proof-sized message on home lines (harder; post-quantum).** An aggregate proof of many
hash-based signatures is a few hundred KiB (about 209 KiB for 1,400 signatures, about 303 KiB after recursion;
Chapter 27). Run `python gossip_sim.py compare --quick --sizes 300kB --seeds 3`, then the same with
`--home-share 1.0` (11 s). *Predict*: at 300 kB, is the mesh or coded broadcast faster? Does the answer change when
every node is a home node?

*Result.* With half home nodes, 300 kB behaves like a "small" message: the mesh reaches 99 % in 0.86 s, RLNC in
0.77 s, RS chunks in 1.01 s, and the push strategy `sqrt-push` is fastest (0.65 s). With only home nodes the picture
changes:

```text
size        strategy  t50 s   +-sd   t95 s   t99 s  t100 s  reach%  dup mean  dup p95  amplif
300kB            mesh  1.865  0.066   2.493   2.681   2.954   100.0      8.81    12.00    9.81
300kB  mesh+idontwant  1.788  0.069   2.167   2.250   2.347   100.0      3.43     8.67    4.43
300kB       rs-chunks  0.854  0.138   1.048   1.116   1.208   100.0      2.02     2.81    3.01
300kB            rlnc  0.679  0.119   0.828   0.874   0.960   100.0      1.21     1.79    2.21
```

The mesh needs 2.7 s to reach 99 % of nodes, RLNC 0.87 s. A 4-second slot with 800 ms intervals (the lean design of
Chapter 29) has no room for the mesh number. So the size of proofs, more than the size of signatures, is what pushes
post-quantum aggregation toward coded broadcast, and the answer depends on how many nodes have slow uplinks. That
share is a measurement, not a parameter you may choose (Section 40.9).

## 40.5 Erasure coding: any half is enough

### 40.5.1 The question

Why does Ethereum extend blob data with a Reed-Solomon code? Why does "any half is enough" make data-availability
sampling (DAS) work? And what does random linear network coding (RLNC) add when data passes through relays that do
not coordinate? Chapter 5 introduced coding as a way out of the duplicate problem, Chapter 23 (Blobs and data
availability) built PeerDAS on it, Chapter 33 used it for broadcast, and Chapter 36 (Data availability after KZG)
asks what changes when the commitments change.

The `erasure-coding` experiment has four parts: Reed-Solomon by hand and on a blob-shaped buffer
(`reed_solomon.py`), the number of random pieces a receiver needs (`coupon.py`), RLNC with re-coding relays
(`rlnc.py`), and the probability that sampling is fooled (`das_sampling.py`). The codes are real: the decoder really
rebuilds a 128 KiB buffer from a random half of its 128 cells. KZG commitments are not implemented, and the field is
GF(2⁸), not the BLS12-381 scalar field.

### 40.5.2 Running it

```text
cd experiments/erasure-coding
python reed_solomon.py --selftest       # each self-test about 1 s
python coupon.py --selftest
python rlnc.py --selftest
python das_sampling.py --selftest
python reed_solomon.py                  # about 2.5 s
python coupon.py                        # about 35 s  (--quick: about 5 s)
python rlnc.py                          # about 11 s  (--quick: about 2 s)
python das_sampling.py                  # about 11 s  (--quick: 1.5 s)
```

Every script takes `--seed`. Timing tables are the only outputs that differ between runs.

### 40.5.3 What to look at

Part 1a is a Reed-Solomon code over the field of 17 elements with k = 3 data symbols and n = 6, small enough to check
every line with pencil and paper. Its last lines show the sharp threshold that DAS depends on: with three survivors
the data comes back exactly; with two, every one of the 17 possible values of a missing symbol is consistent with
what you hold. Below k symbols you learn nothing; at k symbols you learn everything.

Part 2 (`results/coupon.txt`) shows why coding matters for broadcast. For k = 128 pieces arriving at random:

```text
  k        scheme  mean sim  mean exact  p95 sim  p95 exact  mean/k   mean-k
128  plain k-of-k     689.8       695.4      977        998   5.433  567.443
128       RS n=2k     177.1       176.9      192        192   1.382   48.947
128  RLNC GF(2^8)     128.0       128.0      128        128   1.000    0.004
```

Without a code, a receiver needs on average 695 random pieces to collect 128 distinct ones; the last few cost the
most. A rate-1/2 Reed-Solomon code cuts this to 177. RLNC over GF(2⁸) needs 128 plus 0.004 on average. This is the
coupon-collector problem, and it explains the duplicate figures of the coded strategies in Section 40.4.

Part 4a (`results/das_sampling.txt`) gives the probability that one node is fooled when an attacker publishes 63 of
the 128 columns, the most it can publish while keeping the data unrecoverable:

```text
Fulu SAMPLES_PER_SLOT = 8: P(fooled) = 2.71e-03 = 1 in 369
```

Do not stop at that number. Part 4b shows the network view: with 10,000 nodes each sampling 8 columns, a fixed set
of 63 columns fools about 27 nodes, and to fool even 1 % of nodes on average the attacker must publish 74 columns,
which already makes the data recoverable. Security comes from many independent samplers, not from one node's
lottery.

### 40.5.4 Exercises

**Exercise 40.5.A - an attacker who withholds more (easy).** In a copy of `das_sampling.py`, set
`MAX_PUBLISHED = 40` instead of `NEEDED - 1`, and run `python das_sampling.py --quick`. *Predict* the chance that a
node with 8 samples is fooled.

*Result.* It falls from 1 in 369 to 1 in 18,591 (5.4 × 10⁻⁵), and 11 samples instead of 18 are enough for one in a
million. Withholding more makes the attack easier to detect, so the worst case is always the attacker who publishes
as much as possible while staying below the threshold. An analysis that assumes "the attacker publishes nothing" is
far too optimistic.

**Exercise 40.5.B - relays that hold too little (medium).** In a copy of `rlnc.py`, change the default `r: int = 6`
of `relay_scenario` to `r: int = 4`, and the loop `for relays in (3, 4)` in `main()` to `for relays in (3, 4, 6)`.
Run `python rlnc.py --quick`. The source sends r pieces of k = 16 to each relay and goes offline. *Predict* when the
receiver can decode with Reed-Solomon and with RLNC.

*Result.* With 3 relays (12 pieces in total, fewer than 16) nothing can decode, whatever the code. With 4 relays (16
pieces) RLNC always decodes, but Reed-Solomon only in 2 % of trials, because the relays' random symbol sets overlap.
With 6 relays (24 pieces) Reed-Solomon reaches 91 %, and RLNC with re-coding needs 17.6 pulls against 25.5 when
relays only forward stored chunks. A Reed-Solomon relay can only repeat the symbols it has; an RLNC relay creates new
combinations. That is the core of the RS-versus-RLNC decision in Chapter 33, before the question of how to
authenticate coded chunks, which Section 40.8 returns to.

**Exercise 40.5.C - a lower code rate (harder; post-quantum).** Chapter 36 frames post-quantum data availability as
a trade between proof size and sampling design. One knob is the code rate. In a copy of `das_sampling.py`, set
`N_COLUMNS = 256` and keep `NEEDED = 64`: the data is now extended four-fold instead of two-fold, so the attacker
may publish at most 63 of 256 columns. Run `python das_sampling.py --quick`. *Predict* the chance that a node with 8
samples is fooled.

*Result.* It falls from 1 in 369 to 1 in 105,777 (9.5 × 10⁻⁶), and 10 samples instead of 18 reach one in a million.
The price is twice as many cells to compute, prove and store, and, if every cell carries its own proof, twice as many
proofs. With KZG a cell proof is small; with hash-based commitments it is larger, so the best rate and sample count
may shift. (Ignore the custody table in this run: it still uses 128 custody groups and is not meaningful with 256
columns.) The exercise does not answer the design question; it shows you which numbers the question is made of.

## 40.6 Hash-based signatures: where the kilobytes come from

### 40.6.1 The question

Why is a post-quantum hash-based signature about 2.4-3.1 kB when a BLS signature is 96 bytes? Why must such a key
never sign twice at the same position? Why can these signatures not be added together like BLS signatures? Chapter 2
(Cryptography for network engineers) gave the background, Chapter 26 (Hash-based signatures) built the schemes, and
Chapter 27 (Aggregation without BLS) explained the proofs that replace aggregation.

The `hash-sigs` experiment builds Lamport, Winternitz (WOTS), target-sum Winternitz and an XMSS-like Merkle tree from
one primitive, SHA-256, and counts every hash call. The code is a teaching toy: it is not constant-time, it is not
reviewed, and several demos use 24- or 32-bit message digests on purpose so that attacks finish in seconds. Never use
it to protect anything.

### 40.6.2 Running it

```text
cd experiments/hash-sigs
python selftest.py          # all self-tests                            (0.8 s)
python lamport.py           # sizes and key-reuse forgery               (0.7 s)
python wots.py              # costs and the checksum forgery            (0.7 s)
python target_sum.py        # retries and constant verification         (4.1 s)
python xmss.py --quick      # tree sizes, rollback, lifetime, keygen    (4.0 s; full run 75 s)
python compare.py           # size table and the 1,000-signature demo   (1.6 s)
```

### 40.6.3 What to look at

The first table of `xmss.py` shows the anatomy of a many-time signature: one WOTS signature plus h sibling hashes.

```text
 h         leaves  WOTS sig B  auth path B  total sig B  pk B
10          1,024        2144          320         2468    32
32  4,294,967,296        2144         1024         3172    32
```

A tree for 2³² signatures costs only 1,024 bytes of path more than a single one-time signature. The kilobytes come
from the one-time part: 67 hash chains of 32 bytes each at w = 4.

The second thing to read is the rollback demo. An operator copies the key file, signs at leaf 3, restores the copy
after a crash and signs a different message at leaf 3 again. With the two one-time signatures, the attacker forges a
third message after 64 tries (toy 32-bit digest). With a real 256-bit digest the script bounds the forgery chance at
2⁻⁴⁰·⁵ per try for this seed: small for a laptop, not small for dedicated hardware. This is why Chapter 26 treats key
state as an operational duty of validators.

Last, table 4 of `compare.py` shows why aggregation needs proofs. A thousand leanSig signatures are 2,536,000 bytes,
against 221 bytes for a BLS aggregate plus bitfield. The SNARK aggregates quoted from the notes are about 209-231 KiB:
about ten times smaller than sending all signatures, and about a thousand times larger than BLS.

### 40.6.4 Exercises

**Exercise 40.6.A - a bigger Winternitz parameter (easy).** In a copy of `wots.py`, change the cost table loop in
`main()` from `for w in (2, 4, 8)` to `for w in (2, 4, 8, 16)` and run `python wots.py`. *Predict* the signature size
and the key generation cost at w = 16.

*Result.*

```text
 w   base  len1  len2  chains L  sig B  keygen H  sign H  verify H  keygen ms  sign ms  verify ms
 8    256    32     2        34   1088      8705    4140      4566        5.2     2.56       2.78
16  65536    16     2        18    576   1179649  543960    635692      720.6   332.79     387.88
```

The signature halves (1,088 to 576 bytes), but key generation grows from 8,705 to about 1.2 million hash calls, and
signing and verifying from about 4,000 to about 500,000 each. Each chain has 2^w - 1 steps, so the size gain is
linear and the cost is exponential. In an aggregation proof every verification step is paid inside the prover, which
is why Chapter 26 says that parameters trade signature size against proving cost.

**Exercise 40.6.B - a target below the mean (easy).** In a copy of `target_sum.py`, change the target list in
`main()` from `(480, 500, 520, 540, 560, 580)` to `(400, 440, 480)`. *Predict* the number of salt retries and the
verifier's chain steps at T = 400.

*Result.* T = 400 needs about 970 expected retries (1,116 measured), exactly as many as T = 560, because the digit
sum is symmetric around its mean of 480. But the work moves the other way: the signer walks 400 chain steps and the
verifier 560. A low target makes signing cheap and verification expensive, and verification is what an aggregation
proof pays for. So a design for proof-based aggregation chooses a target above the mean, to help the verifier.

**Exercise 40.6.C - a longer-lived key (medium; post-quantum).** In a copy of `xmss.py`, extend the size table to
h = 40 (`for h in (10, 16, 20, 32, 40)`) and the lifetime table to `for h in (16, 20, 32, 36, 40)`, and run
`python xmss.py --quick`. *Predict* the signature size at h = 40 and the lifetime at 4-second slots for each height.

*Result.* The signature grows by only 32 bytes per level: 3,428 bytes at h = 40, against 3,172 at h = 32. At one
signature per 4-second slot, h = 16 lasts 3.0 days, h = 20 lasts 48.5 days, and h = 32 lasts 544 years. So height is
cheap on the wire. What is expensive is key generation and storage: the full tree at h = 32 is 256 GiB in this toy,
and the toy's key generation, linear in 2^h, extrapolates to more than a month (36 days in our quick run, 46 days in
the README run; the figure depends on the machine). This is why leanSig splits the tree into a top and a bottom half
and leanXMSS uses two layers of height 16: two trees of 2¹⁶ leaves cost about 2 × 2¹⁶ leaf generations instead of 2³²
(Chapter 26).

**Exercise 40.6.D - the luck of the attacker (harder).** Run `python xmss.py --quick --seed 2`, then seeds 3 and 4,
and read the rollback row and the 256-bit bound. *Predict*: does the number of attacker tries depend on the tree
height?

*Result.* The tries are 83, 146 and 14 for seeds 2, 3 and 4 (64 for seed 1), and the real-digest bound moves to
2⁻⁴⁴·⁶ (seed 2), 2⁻⁴³·⁸ (seed 3) and 2⁻³⁵·⁵ (seed 4): an unlucky pair of reused signatures makes forgery about 30
times easier than seed 1. The cost of the forgery depends only on how the two reused one-time signatures
differ, digit by digit; the tree height plays no role, because the forgery reuses the authentication path of the
reused leaf. A taller tree gives a longer life, not more safety against state loss.

## 40.7 Attestation bandwidth: the pipeline as arithmetic

### 40.7.1 The question

How many messages and bytes does each stage of an attestation pipeline put on the network in one slot, for the whole
network, for one subnet and for one node? And what upload rate does a node need, on average and in the burst before
a deadline? Chapter 21 (Attestations on the wire) did this arithmetic for today's BLS pipeline, Chapter 28 (The
attestation pipeline, redesigned) for post-quantum objects, and Chapter 31 (Roads to post-quantum finality) for
PQ-Gasper and PQ-DC. The `attestation-bandwidth` calculator is the source of those tables.

This is arithmetic, not a simulation. Each number is a product of inputs. A node carries every message of the vote
subnets it is on (two by default) and every message of a global topic, and uploads `copies` copies of each (default
4, the book's working value for a mesh of degree 8; it is the measured low end, and the corrected model gives up to
7-8, Chapter 19). The burst rate divides a stage's bytes by the window in which most of them travel. Each preset sets
its own windows: 4 s for today's BLS votes and aggregates, 2 s for PQ-Gasper and PQ-DC head votes and 3 s for their aggregates, 0.8 s
for the lean intervals, and the whole slot for the PQ-DC finality votes, which have no deadline.

### 40.7.2 Running it

```text
cd experiments/attestation-bandwidth
python attestation_bandwidth.py --selftest       # prints "selftest passed"
python attestation_bandwidth.py                  # all six presets (0.08 s)
python attestation_bandwidth.py --design pq-gasper --copies 2
```

Presets (`--design`): `bls`, `pq-gasper`, `pq-dc-head`, `pq-dc-fg`, `lean-devnet4`, `lean-limit`. Options that
override a preset: `--validators`, `--sig-size`, `--subnets`, `--aggregators`, `--proof-kib`, `--copies`, `--slot`.
The self-test checks the output against the numbers printed in Chapters 21 and 31.

### 40.7.3 What to look at

Compare the first two presets line by line. Today:

```text
== BLS today (Fulu, Chapter 21) ==
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587       297        7.30       0.11     0.91      0.61        1.8       7.4
2 aggregates     1,024       555        0.57       0.01     2.27      1.52        4.5      18.4
```

And PQ-Gasper, the `pq` branch of the consensus specifications (Specified in an unmerged branch, not scheduled, as of November 2026):

```text
== PQ-Gasper (branch pq, Chapter 31) ==
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587     2,548       62.65       3.92    31.32     20.88      125.3     254.2
2 aggregates        64   216,771       13.87       0.87    28.90     19.27       77.1     234.5
one subnet x 4 copies: 15.66 MB/slot, 10.4 Mbit/s avg, 62.6 Mbit/s in 2 s
```

The vote count is the same, 24,587 per slot (786,795 validators / 32). The vote grows from 297 to 2,548 bytes, so
the node's vote upload grows from 0.91 MB to 31.3 MB per slot, and the average rate from 0.61 to 20.9 Mbit/s: more
than the home node's whole 20 Mbit/s uplink before any aggregate arrives. The aggregates are now 64 proofs of about
212 KiB each instead of 1,024 small BLS aggregates, and they weigh as much as the votes. The line "one subnet x 4
copies" reproduces the 15.66 MB and the 62.6 Mbit/s burst of Chapter 31.

### 40.7.4 Exercises

**Exercise 40.7.A - only the signature changes (easy; post-quantum).** Run
`python attestation_bandwidth.py --design bls --sig-size 2404`: today's pipeline with a leanXMSS-sized signature
inside each vote. *Predict* the node's vote upload and average rate.

*Result.* The vote grows to 2,605 bytes (297 - 96 + 2,404), the node uploads 8.0 MB of votes per slot, and the vote
rate rises from 0.61 to 5.3 Mbit/s with a 16 Mbit/s burst. That looks manageable, and it is wrong in an instructive
way: the aggregate line still shows 555 bytes, because the `bls` preset assumes BLS aggregates. With hash-based
signatures the aggregate must be a proof of a few hundred KiB, which is what the `pq-gasper` preset models. When you
change one input, always check which assumptions the preset keeps.

**Exercise 40.7.B - perfect duplicate suppression (easy).** Run
`python attestation_bandwidth.py --design pq-gasper --copies 2`. *Predict* the node's total upload.

*Result.* Everything that scales with copies halves: votes 15.7 MB, aggregates 14.5 MB per slot, the vote rate
10.4 Mbit/s for two subnets. Two copies stands for the best that IDONTWANT or coded broadcast could do for large
messages (Section 40.4). The node still uploads about 30 MB per slot, so duplicate suppression alone does not bring
PQ-Gasper within a home uplink.

**Exercise 40.7.C - a smaller signature (medium; post-quantum).** EIP-8292 quotes a signature instance of about
1.17 KiB. Run `python attestation_bandwidth.py --design pq-gasper --sig-size 1200`. *Predict* the vote stage and the
aggregate stage.

*Result.* The vote shrinks to 1,344 bytes and the vote stage to 16.5 MB per node per slot (11.0 Mbit/s average,
66 Mbit/s burst), about half. The aggregate stage does not move at all (28.9 MB), because its size is set by the
proof, not by the signature. After this change proofs are the larger part of the load. A smaller signature helps the
first stage only.

**Exercise 40.7.D - more subnets (harder).** Run `python attestation_bandwidth.py --design pq-gasper --subnets 64`.
*Predict*: more subnets mean fewer votes per subnet. Does the node's total upload go down?

*Result.* Votes per subnet fall from 1,537 to 384, and the node's vote upload falls to a quarter, 7.8 MB instead of
31.3 MB. But each committee
produces its own aggregates: 256 proofs per slot instead of 64, 52 MiB of proof bytes produced per slot, and the
node's aggregate upload rises from 28.9 MB to 115.5 MB, because every node reads the global aggregate topic. The
total rises from about 61 MB to about 124 MB per slot. This is the subnet-count decision of Chapter 28 in one
command: subnets divide the vote load but multiply the proof load.

Two smaller observations for curious readers. First, `--slot 6` doubles the average rates but leaves the burst rate
unchanged, because the vote window is a fixed 2 s; whether that is the right model for a shorter slot is your
judgement. Second, `--proof-kib 100` reproduces the 6.25 MiB of proofs per slot that the first post-quantum
consensus-layer call estimated. The `note:` line of the output then says that the leaf proof size was set on the
command line; the block proof size stays as in the preset.

## 40.8 What these models cannot tell you

Every number in Sections 40.2-40.7 is the output of a model or of arithmetic. None of them is a measurement of
Ethereum. A reader who quotes "RLNC reaches 99 % of nodes in 0.87 s" as a fact about mainnet has misread the
laboratory. This section collects the limits that each experiment's README states, so that you know where each tool
stops being a guide.

**Wire formats.** These are encodings, not a network: nothing here measures latency, bandwidth or peer behaviour.
The example SSZ and RLP objects use placeholder hashes and invented slot numbers, so their sizes are exact for their
types, but compression ratios depend on real content. The Snappy compressor is simpler than Google's, so real clients
may compress a little better; the layouts are exact. The post-quantum record sizes swap only the key and signature
lengths, while a real post-quantum identity scheme might also change the node-ID derivation and the key names.
Falcon-512 signatures vary in length (666 bytes is the usual padded size). Mainnet constants are those of the cloned
consensus specifications, in which BPO2 is the last scheduled fork.

**Kademlia.** Attacker IDs are inserted only into one victim's table; a real attacker would also seed honest tables
and would face revalidation. There is no transport layer, so "P(lookup all attacker)" measures dial candidates, not
the probability of an eclipse: being in a table is not the same as being connected. Tables are idealised and lookups
run in synchronous rounds, while real lookups keep alpha requests in flight and their latency depends on each round
trip. discv5 has no sessions and no disjoint lookups. Only table-side countermeasures are modelled, not geth's
inbound limits, throttles or its 2025-2026 defences. Mining cost assumes the 35,000 keys per second of one published
laptop measurement. The published attacks (Marcus et al., Henningsen et al., Shi et al. 2026) are the measurements;
the simulation explains their mechanism but does not predict their success rates.

**Gossip.** The topology is a uniform random graph with an idealised delay table and two bandwidth classes. Real peers
are not random, many nodes sit in a few clouds, real bandwidth varies widely, and mainnet carries many messages per
slot, not one (Exercise 40.4.C shows why that matters). Links have no loss, no congestion control and no slow start,
and control messages are free and never wait behind data, which flatters every strategy that uses many of them.
Coded broadcast has no real encoding, no preamble and no chunk authentication; ethp2p's specification itself calls
RLNC "patent-encumbered and not a candidate for deployment". Gossipsub has a fixed mesh, no peer scoring and no flood
publishing. The only faults are silent nodes.

**Erasure coding.** No result is a measurement; the notes contain no measurement of PeerDAS sampling or
reconstruction to compare with. GF(2⁸) is not the BLS12-381 field and there is no KZG, so the algebra is the same but
the cost is not. Fulu nodes do not run a secret per-slot sampler: they fetch the columns of their custody groups,
which follow publicly from the node ID, so Part 4 treats the attacker as knowing every node's columns. Timing,
reconstruction delay and re-seeding are ignored. The RLNC results ignore the coefficient overhead, the cost of
verifying coded chunks against a commitment, and pollution attacks by malicious relays. Timing tables describe a
Python toy that is orders of magnitude slower than real codecs.

**Hash-based signatures.** The code is not secure. Times are Python on one laptop; compare hash-call counts, not
seconds, with real schemes. Real leanSig hashes in field elements with Poseidon, and leanXMSS uses Keccak, 16- to
32-byte values and a different encoding, so real sizes are the ones copied into table 3 of `compare.py`, not ones
derived from the toy. The aggregation table compares bytes and quoted times only.

**Attestation bandwidth.** This is arithmetic. It does not model propagation delay, mesh structure, peer scoring,
the order in which aggregates arrive, or proving time. The copy factor is one average, while real duplicates depend
on message size, IDONTWANT and timing. The PQ-DC finality-vote aggregation is a placeholder, because the `pq-dc`
branch leaves it as a TODO. Lean devnet node counts assume one validator per node.

Where real measurements exist, keep them next to the simulated values. Table 40.1 collects the measured numbers that
the READMEs and earlier chapters use as anchors.

Table 40.1 - Measurements to keep next to the simulated numbers

| Quantity | Measured value | Source (date) |
|---|---|---|
| Consensus-layer / execution-layer nodes | 8,115 / 9,546 | ProbeLab crawler (2026-11-17) |
| Gossipsub diameter | 7 hops (model fitted to N about 9,000, D = 8) | ProbeLab (2025-01-23) |
| Blocks arriving before 4 s | 98 % | ProbeLab with Xatu sentries (June 2024) |
| Mean duplicates per block | 3 before IDONTWANT, 2 after | ProbeLab, Hermes node (2024 and 2025) |
| Median upload of non-cloud nodes | about 20 Mbit/s | ProbeLab, cited in the notes (November 2024) |

The gossip simulator's "about 9 copies" and the measured "2-3 duplicates" are not in conflict. They measure different
things: the simulator counts every copy a node receives on a fixed mesh with one message, while the measurement counts
duplicates seen by one tracing node on mainnet, with IHAVE/IWANT and many concurrent messages. Explaining such a gap
is exactly the work that turns a model into understanding.

## 40.9 From toys to real tools

The experiments in this book run on a laptop in seconds. The research community uses heavier tools that run real
client code, real networks or real measurements. The list below names only tools that appear in the book's research
notes, with the URL given there. It does not describe installation; follow each project's own instructions.

**Local devnets.**

- **lean-quickstart** (<https://github.com/blockblaz/lean-quickstart>) - a utility to spin up a local network of
  lean clients from several teams. It replaced Kurtosis for lean-client interop in October 2025, runs one validator
  per node by default (set per node in `validator-config.yaml`), and generates keys, genesis and node records for the
  pq-devnets (Chapter 30).
- **Kurtosis** (<https://github.com/kurtosis-tech/kurtosis>) with the **ethereum-package**
  (<https://github.com/ethpandaops/ethereum-package>) - a Kurtosis package that deploys a private, configurable
  Ethereum devnet of current clients. The notes cite Kurtosis runs for gossipsub partial messages (a two-supernode test
  in which nodes sent ten times less column data) and for a binary SSZ Engine API benchmark.
- **Assertoor** (<https://github.com/ethpandaops/assertoor>) - a testnet testing tool from the same team.

**Interoperability testing.**

- **Hive** (<https://github.com/ethereum/hive>) - Ethereum's end-to-end test harness. Client developers use its
  discv5 tests in the discv4 shutdown discussion, and lean clients adopted it as their cross-client test framework from
  April 2026.

**Network simulators that run real code.**

- **Shadow** (<https://github.com/shadow/shadow>) - a discrete-event network simulator that executes real application
  code, so that thousands of networked processes run on one Linux machine. It was used to cross-check EIP-8411 payload
  segmentation (<https://ethresear.ch/t/26070>), and a lean-client fuzzer runs under it
  (<https://github.com/kamilsa/lean-shadow-fuzzer>).
- **ethp2p's simulation framework** (the `sim/` folder of <https://github.com/ethp2p/ethp2p>) - drives the ethp2p
  code under Shadow ("scales to 1000+ nodes") or under the deterministic in-process simnet ("reliable up to ~16
  nodes"). Its topologies draw node countries from crawl data and link latencies from a country-to-country table, and
  it compares the RS and RLNC strategies with a gossipsub baseline that uses Prysm's parameters. Its traces are viewed
  in the `netviz` tool. Its published results are the ones Section 40.4 compared with; read the topology before you
  compare absolute times.

**Crawlers and measurement.**

- **Nebula** (<https://github.com/dennis-tra/nebula>) - ProbeLab's network crawler, which walks the discv5 network and
  records peers and topology; introduced at <https://ethresear.ch/t/17488>.
- **Armiarma** (<https://github.com/migalabs/armiarma>) - a libp2p crawler focused on the consensus-layer network.
- **Fast Ethereum crawler** (<https://github.com/cskiraly/fast-ethereum-crawler>) - crawls large parts of the discv5
  network in under a minute (<https://ethresear.ch/t/20962>).
- **enrscout** (<https://github.com/MysticRyuujin/enrscout>) - an explorer and crawler for discv4 and discv5 over IPv4
  and IPv6.
- **Hermes** (<https://ethresear.ch/t/20639>) - ProbeLab's gossipsub monitoring light node, the source of the
  duplicate and bandwidth measurements in Table 40.1.
- **Xatu** (<https://github.com/ethpandaops/xatu>) - ethPandaOps' network monitoring pipeline of collection clients
  and a central server. Its data is published (<https://ethpandaops.io/data/xatu>) as files that anyone can download,
  for example per-hour Parquet files of gossiped attestations.
- **ProbeLab's Ethereum pages** (<https://probelab.io/ethereum/>) - weekly crawl results, the source of the book's node
  counts.

A natural path from this chapter is to take one exercise that surprised you and repeat it with one of these tools:
run the 300 kB broadcast of Exercise 40.4.D on a Shadow topology, or compare the routing-table sizes of Section 40.3
with what a crawler sees. When the real tool disagrees with the toy, you will learn which simplification mattered.

## Summary

- Each experiment answers one question from the book with code you can read in an afternoon, and each is checked
  against published test vectors or hand-worked answers before it prints anything else.
- The encoders show that a node record with a post-quantum key and signature is 5 to 27 times the 300-byte limit,
  and that a small hash-based key does not help because the signature dominates.
- The Kademlia simulator shows that table-side defences reduce an attacker's share of the table but leave about 30 %
  of lookups fully poisoned, and that making identities expensive raises mining cost linearly while each deeper
  bucket doubles it.
- The gossip simulator shows that duplicates are cheap on fast links and decisive on home uplinks: with only home
  nodes, a 2 MB message needs 17 s on the mesh and 2.3 s with RLNC, while for small messages the mesh stays faster.
- Erasure codes turn "collect every piece" into "collect any half", which removes the coupon-collector tail and makes
  sampling secure through many independent samplers rather than through one node's luck.
- Hash-based signatures get their kilobytes from the one-time part, not from the tree; tree height is cheap on the
  wire but expensive in key generation, and reusing a leaf after a restored backup enables forgery.
- The bandwidth calculator shows that post-quantum votes alone exceed a home uplink under PQ-Gasper's layout, and that
  proofs, not signatures, become the larger load once signatures shrink or subnets multiply.
- A simulation explains mechanisms and trade-offs; only measurement of the real network says how large an effect is
  on mainnet, so every simulated number must be quoted with its model and its limits.

## Sources and further reading

The experiments themselves are the primary sources for this chapter:

- `experiments/GUIDE.md` - the rules every experiment follows (determinism, self-tests, honest models).
- `experiments/wire-formats/README.md` - encodings, node records, fork IDs and digests, with all test vectors listed.
- `experiments/kademlia-sim/README.md` - the discovery model, the eclipse experiments and the published attacks they
  reproduce.
- `experiments/gossip-sim/README.md` - the seven strategies, all result tables, and the comparison with ethp2p's own
  simulations.
- `experiments/erasure-coding/README.md` - Reed-Solomon, coupon collector, RLNC and sampling, with exact formulas.
- `experiments/hash-sigs/README.md` - the toy schemes and the size table of real leanSig and leanXMSS instances.
- `experiments/attestation-bandwidth/README.md` - the presets, their constants and their sources.

Real tools and measurements:

- lean-quickstart, <https://github.com/blockblaz/lean-quickstart> - local multi-client lean devnets.
- Kurtosis, <https://github.com/kurtosis-tech/kurtosis>, and the ethereum-package,
  <https://github.com/ethpandaops/ethereum-package> - private devnets of current clients.
- Assertoor, <https://github.com/ethpandaops/assertoor> - testnet testing.
- Hive, <https://github.com/ethereum/hive> - end-to-end and cross-client tests.
- Shadow, <https://github.com/shadow/shadow> - discrete-event simulation of real code; EIP-8411 under Shadow,
  <https://ethresear.ch/t/26070>; lean-shadow-fuzzer, <https://github.com/kamilsa/lean-shadow-fuzzer>.
- ethp2p, <https://github.com/ethp2p/ethp2p> - read `sim/` for the simulation framework and its configurations.
- Nebula, <https://github.com/dennis-tra/nebula>, and its introduction, <https://ethresear.ch/t/17488> - crawling the
  discv5 network.
- Armiarma, <https://github.com/migalabs/armiarma>; fast-ethereum-crawler,
  <https://github.com/cskiraly/fast-ethereum-crawler> and <https://ethresear.ch/t/20962>; enrscout,
  <https://github.com/MysticRyuujin/enrscout> - other crawlers.
- Hermes, <https://ethresear.ch/t/20639> - the gossipsub tracing node behind ProbeLab's measurements.
- Xatu, <https://github.com/ethpandaops/xatu>, and its public data, <https://ethpandaops.io/data/xatu> - raw network
  observations to test a model against.
- ProbeLab, <https://probelab.io/ethereum/> - node counts and network health reports.
- ProbeLab, "Gossipsub Network Diameter Estimate", <https://ethresear.ch/t/21561>, and "Number Duplicate Messages in
  Ethereum's Gossipsub Network", <https://ethresear.ch/t/19921> - the measured anchors of Table 40.1.

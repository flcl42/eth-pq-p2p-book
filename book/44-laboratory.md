# Chapter 44. Laboratory: experiments you can run

> **In one paragraph.** Reading about a mechanism and changing it are two different kinds of knowledge. This last
> chapter is a guided tour of the six small programs in the book's `experiments/` folder: byte-level encoders,
> a Kademlia simulator, a gossip simulator, erasure codes, hash-based signatures and an attestation bandwidth
> calculator. For each one you learn what question it answers, how to run it, what to look at in its output, and
> three or four exercises in which you change a parameter, predict the result, and then check it. Several exercises
> redo a classical result with post-quantum sizes. The chapter ends with the limits of these toys and with the real
> tools that the research community uses.

**You need:** Python 3.13; `numpy` for Sections 44.4 and 44.5; `pycryptodome` for Section 44.2. Each section names the chapters
it supports: 44.2 supports Chapters 3, 8, 18 and 38; 44.3 supports Chapters 4, 8, 24 and 38; 44.4 supports Chapters
5, 19, 20, 28 and 33 to 37; 44.5 supports Chapters 5, 23, 33 and 40; 44.6 supports Chapters 2, 26 and 27; 44.7
supports Chapters 21, 28, 31 and 36; Section 44.9 points to SEACAST's own simulator (Chapter 35). **You will meet
again:** nothing; this is the end of the book, and the start of your own measurements.

## 44.1 How to work in the laboratory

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

## 44.2 Wire formats: bytes, records and identifiers

### 44.2.1 The question

What exactly goes on the wire? Chapter 3 (Encodings) taught RLP, SSZ and Snappy. Chapter 8 (Discovery on the
execution layer) and Chapter 18 (Discovery and peer management on the consensus layer) taught the Ethereum Node
Record (ENR), the fork ID of EIP-2124 and the fork digest. The `wire-formats` experiment contains small reference
implementations of all of these. It prints annotated encodings of example values, so that you can read every byte.
It also answers a question from Chapter 38 (Secure channels and node identity after elliptic curves): how much room
is left in a 300-byte node record for post-quantum keys and signatures? The answer is none.

There is no simulation here. The scripts are checked against published test vectors: 21 RLP vectors, the EIP-778
node record, 18 real mainnet bootnode records whose signatures all verify, 54 fork ID cases from EIP-2124 and
EIP-6122, and 26 fork digest vectors from the consensus specifications.

### 44.2.2 Running it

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

### 44.2.3 What to look at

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

### 44.2.4 Exercises

**Exercise 44.2.A - the length of the length (easy).** Encode the integers 255 and 256 and strings of 255 and 256
bytes with `rlp.encode` (for example in `python -c "import rlp; print(rlp.encode(b'a'*256)[:4].hex())"`).
*Predict* the total sizes and the first bytes before you run it.

*Result.* The integer 255 costs 2 bytes (`81 ff`) and 256 costs 3 (`82 01 00`): integers have no fixed width, so one
more byte of value means one more byte on the wire. The 255-byte string costs 257 bytes and starts `b8 ff`; the
256-byte string costs 259 bytes and starts `b9 01 00`. At 256 bytes the length itself needs two bytes, so the prefix
grows from `0xb7 + 1` to `0xb7 + 2`. This is the rule that makes RLP compact for small values and impossible to
index without parsing.

**Exercise 44.2.B - a bigger committee (easy).** In `ssz.py`, in `sample_objects()`, change the committee from 500 to
2,048 members (`range(500)` becomes `range(2048)`), and run `python ssz.py`. *Predict* the new attestation size, the
new offset, and whether the Merkle proof of a field gets longer.

*Result.* The attestation grows from 299 to 493 bytes: the bitlist grows from 63 to 257 bytes (2,049 bits). The
offset stays 236, because the fixed part did not change. The proof does not grow: the bitlist type has a fixed limit
of 131,072 bits, so its Merkle tree has a fixed depth whatever the committee size. Fixed depth is what lets light
clients and proofs rely on generalized indices that never move.

**Exercise 44.2.C - a post-quantum node record (medium; post-quantum).** In `enr.py`, extend the list `PQ_SCHEMES`
with two hash-based schemes: leanXMSS with a 32-byte key and a 1,556-byte signature (the instance used by the
PQ-Gasper branch since 7 December 2026, Chapter 26), and SLH-DSA-128s with a 32-byte key and a 7,856-byte signature.
The leanXMSS size is not final: the leanVM README still calls its parameters "not the definitive parameter set" (7
December 2026). Append `("leanXMSS", 32, 1556), ("SLH-DSA-128s", 32, 7856)` to the list and run `python enr.py`.
*Predict* first: will a 32-byte key help, compared with Falcon's 897 bytes?

*Result* (the Falcon-512 and ML-DSA-44 columns are left out of this excerpt):

```text
  record                                 secp256k1 (today)              leanXMSS          SLH-DSA-128s
  (key B / signature B)                            33 / 64             32 / 1556             32 / 7856
  Lighthouse bootnode                         185 B (0.6x)         1678 B (5.6x)        7978 B (26.6x)
  synthetic full Fulu node record             234 B (0.8x)         1727 B (5.8x)        8027 B (26.8x)
```

The small key does not help: the signature dominates. With leanXMSS the full record is 1,727 bytes, 5.8 times the
limit and larger than a whole 1,280-byte discv5 packet. With the 2,404-byte signature of the November drafts the
same record was 2,575 bytes (8.6 times the limit); put `2404` in the tuple to see it. With SLH-DSA-128s it is about
8 kB. There is a second problem that the
size table does not show. leanXMSS is stateful: each signature uses one leaf of the key's tree (Section 44.6). A node
re-signs its record every time a field changes and the sequence number goes up, so a stateful key would spend
leaves on record updates. Both facts support the conclusion of Chapter 38: post-quantum node identity needs a
protocol change, such as node IDs that are hashes of keys fetched separately, not only a new key type.

**Exercise 44.2.D - announce a fork that does not exist yet (harder).** In a copy of the folder, add a third entry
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

## 44.3 Kademlia: tables, lookups and eclipse attacks

### 44.3.1 The question

How does Kademlia-style discovery, as used by discv4 and discv5, organise a node's routing table? How fast does a
lookup converge? And how cheaply can an attacker who mines node IDs take over a victim's table? Chapter 4 (Finding
peers) explained the theory, Chapter 8 the Ethereum protocols, and Chapter 24 (Attacks, privacy and measurement)
the eclipse attacks of 2018 and 2019. The `kademlia-sim` experiment lets you replay all three.

The model uses 256-bit IDs, XOR distance, k = 16 and alpha = 3. It has an explicit routing table with geth's
countermeasures (keep-old eviction, seeding before accepting pings, /24 subnet limits, the 17-bucket layout), and
"ideal" tables for up to 100,000 nodes. The lookup runs in synchronous rounds: one round stands for one round trip.

### 44.3.2 Running it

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

### 44.3.3 What to look at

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

### 44.3.4 Exercises

**Exercise 44.3.A - more stale entries (easy).** In a copy of the folder, in `cmd_lookup` of `run.py`, change both
loops `for churn in (0.0, 0.25):` to `for churn in (0.0, 0.25, 0.5):` and run `python run.py lookup --quick`.
*Predict* how exactness and timeouts change for `v4` and for `v4+live` when half of all table entries are dead.

*Result.* At N = 10,000 the plain discv4 lookup collapses: it is exact in 15 % of lookups (40 % at 25 % churn), it
wastes about 19 timeouts per lookup (6.6 before), and it needs 13.7 rounds instead of 9.3. The live-only variant
stays exact in 100 % of lookups with 1.7 timeouts and 7.3 rounds. The lesson is the reason for the discv5 rule that
responses carry only nodes whose liveness was checked (Chapter 8).

**Exercise 44.3.B - a wider lookup (easy).** In the same function, change `for alpha in (1, 3, 6):` to
`for alpha in (1, 3, 6, 16):` and run the quick lookup again. *Predict* rounds and messages at k = 16, alpha = 16.

*Result.* Without churn, rounds fall from 6.9 to 2.8 and messages rise from 19.2 to 38.7 FINDNODE requests. The
round count approaches the hop count (about 1.5): asking everybody at once removes the confirmation rounds. This
is the latency-against-traffic choice behind geth's alpha = 3. With 25 % churn the wide lookup is also more exact
(80 % against 40 % for discv4), because it reaches more answers before stopping.

**Exercise 44.3.C - an attacker with more addresses (medium).** Run `python run.py eclipse --quick --subnets 32`
and compare with `python run.py eclipse --quick`. *Predict*: the /24 limit allows 10 entries per subnet in the whole
table. What happens to the attacker's share when it has 32 subnets?

*Result.* With all countermeasures on, the attacker's table share rises from 0.225 to 0.809 after the refresh
lookups, and the share of lookups that return only attacker nodes rises from 0.367 to 0.450. The /24 limit helps
only as long as the attacker has few address blocks. Addresses cost money, but not much: this is why Chapter 24
treats IP-based limits as a speed bump, not a wall.

**Exercise 44.3.D - make identities expensive (harder; post-quantum).** Node IDs are hashes of public keys, so an
attacker mines IDs by generating keys. Chapter 38 discusses node IDs derived from larger post-quantum keys. Does the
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

## 44.4 Gossip: how one message spreads

### 44.4.1 The question

How fast does one message reach every node, and how many bytes does that cost? Chapter 5 (Spreading messages)
introduced the triangle of duplicates, latency and robustness. Chapter 19 (Gossipsub I) and Chapter 20 (Gossipsub
II) described the mesh, the lazy IHAVE/IWANT path and IDONTWANT. Chapter 33 (ethp2p II) described erasure-coded
broadcast. The `gossip-sim` experiment puts seven strategies on the same network and measures them with the same
ruler: `flood`, `mesh` (gossipsub v1.1), `mesh+idontwant` (v1.2), `announce-pull`, `sqrt-push` (the execution-layer
transaction rule of Chapter 11), `rs-chunks` (the ethp2p Reed-Solomon strategy) and `rlnc` (random linear network
coding). A second program in the same folder, `choice_sim.py`, adds the designs of Chapters 34 and 35 for large
objects; Section 44.4.5 is about it.

The model is a discrete-event simulator on the book's reference network: 10,000 nodes (2,000 in quick mode), about
100 peers each, a mesh of degree D = 8, four regions with fixed delay ranges, and a mix of home nodes (20 Mbit/s up,
100 Mbit/s down) and data-centre nodes (1 Gbit/s). Each node has one upload link that sends one transmission at a
time. That single rule is what makes large messages and duplicates expensive.

### 44.4.2 Running it

```text
cd experiments/gossip-sim
python gossip_sim.py --selftest                                          (about 30 s)
python gossip_sim.py single --strategy mesh --size 2MB --quick           (about 1 s)
python gossip_sim.py compare --quick --sizes 100kB,300kB --seeds 3       (23 s)
python gossip_sim.py compare --quick --seeds 5                           (114 s, all four sizes)
python gossip_sim.py sweep-home --quick                                  (38 s)
python gossip_sim.py sweep-d --quick                                     (9 s)
```

`python gossip_sim.py -h` lists all options. The most useful are `--size` and `--sizes` (any value such as `3kB` or
`300kB`), `--home-share` (share of home nodes, default 0.5), `--publisher dc`, `--seeds`, `--bitmap-threshold`,
`--window` and `--field-prime`. A full-size run of one strategy (N = 10,000) takes 3-16 s, so use `--quick` while you
explore. The self-test also runs the checks of `choice_sim.py` (Section 44.4.5), which take most of its time.

### 44.4.3 What to look at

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

### 44.4.4 Exercises

**Exercise 44.4.A - a fast publisher (easy).** Run
`python gossip_sim.py single --strategy mesh --size 2MB --quick --publisher dc` and compare with the same command
without `--publisher dc`. *Predict* the change in `t50`, in its spread, and in `t100`.

*Result.* `t50` falls from 2.24 s to 0.68 s, and its spread from ±0.41 s to ±0.01 s. But `t100` stays long (4.94 s
against 5.58 s), because home relays still push full 2 MB copies to their mesh peers. Much of the spread in push
strategies comes from the first hop: a home publisher's first copies leave one at a time through a slow uplink. Part
of the advantage of coded broadcast in the tables above is therefore an advantage for slow publishers, which is the
case Chapter 16 (The slot as a schedule) worries about for home block producers.

**Exercise 44.4.B - the mesh degree (easy).** Run `python gossip_sim.py sweep-d --quick`. *Predict* how `t50` and
`amplif` move when D goes from 4 to 12, for 100 kB and for 2 MB. Will both sizes move in the same direction?

*Result.* Amplification grows with D for both sizes (2 MB: 4.97 at D = 4, 14.49 at D = 12). But time moves in
opposite directions. For 100 kB a larger mesh is faster (t99 0.80 s at D = 4, 0.58 s at D = 12): each hop reaches
more nodes and a copy is cheap. For 2 MB a larger mesh is slower for the typical node (t50 1.85 s at D = 4, 2.69 s at
D = 12): every extra mesh peer adds 0.8 s to a home node's queue. Only the slowest nodes gain from more paths (t100
5.14 s at D = 4, 3.66 s at D = 12). One topic-wide D must serve both sizes; D = 8 is the compromise
that Chapter 19 defends.

**Exercise 44.4.C - a post-quantum attestation (medium; post-quantum).** Today an unaggregated attestation is about
240 bytes of SSZ. With the 1,556-byte leanXMSS signature of the PQ-Gasper branch (since 7 December 2026) it is
1,700 bytes, about 1.7 kB (Chapter 28); with the 2,404-byte signature of the November drafts it was 2,548 bytes. Both
lie between the two sizes of this run. Run `python gossip_sim.py compare --quick --sizes 1kB,3kB --seeds 3` (25 s).
*Predict*: how much slower does a 3 kB message spread than a 1 kB message on the mesh? Does IDONTWANT start to help?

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
at a time and cannot show that; the arithmetic of Section 44.7 does. The exercise teaches you to distrust a
single-message simulation when the load comes from many messages.

**Exercise 44.4.D - a proof-sized message on home lines (harder; post-quantum).** An aggregate proof of many hash-based
signatures is a few hundred KiB (about 209 KiB for 1,400 signatures, about 303 KiB after recursion, at leanVM's
benchmark of 17 November 2026; 204 and 280 KiB a week later; 204.4 KiB for 1,300 signatures of the one-tree leanXMSS on
7 December 2026; Chapter 27). Run `python gossip_sim.py compare --quick --sizes 300kB --seeds 3`, then the same with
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
share is a measurement, not a parameter you may choose (Section 44.9).

### 44.4.5 All the candidates in one model: the `choice` experiment

**The question.** Chapter 37 (Choosing the broadcast layer) compares gossipsub, EIP-8411, Waggle, WOOF, SEACAST and
ethp2p. Each of them has published numbers, but each from its own harness (Section 37.5). How do they compare when
they run in one model, on the same network, with the same object and the same ruler? `choice_sim.py` answers this.
It imports `gossip_sim.py`, changes nothing in it, and adds four arms to three that already exist. Table 44.1 lists
the seven arms.

Table 44.1 - The arms of the `choice` experiment

| Arm | What it models | Described in |
|---|---|---|
| `mesh+idontwant` | the whole object as one gossipsub message, with IDONTWANT (v1.2) | Chapters 19 and 20 |
| `chunks-gossipsub` | the base text of EIP-8411: 64 chunks, each a gossipsub message | Sections 16.7.2 and 35.13 |
| `waggle-8411` | EIP-8411 on Waggle (EIPs pull request #12671): push to 2 peers, announce, request | Section 34.4 |
| `woof` | the WOOF draft for aggregate proofs on Waggle, as fetched on 2 December 2026 (now EIP-8529); runs in the `proof` part only | Section 34.6 |
| `seacast-lite` | SEACAST Lite, tier 4, with the rules of release v0.12.0 | Chapter 35 |
| `rs-chunks` | ethp2p's Reed-Solomon strategy, as in `gossip_sim.py` | Chapter 33 |
| `rlnc` | ethp2p's RLNC strategy, as in `gossip_sim.py` | Chapter 33 |

The experiment has seven parts. `reference` sends a 1 MiB payload from a home node through 2,000 nodes, half of them
at home, and repeats it with a data-centre publisher and with home nodes only. `size`, `uplink`, `conns` and `silent`
change one thing each: the object size, the uplink of home nodes, the connections per node, and the share of nodes
that drop everything. `seacast-setup` copies the set-up of SEACAST's published comparison (Table 35.9). `proof`
sends 200 kB proofs, 1, 4 or 16 at once, with the bandwidth mix of the leansim study (Section 36.8.9).

Every new arm follows the text of its draft, and the README lists each rule with the sentence it comes from. Where a
draft leaves a choice open, the choice is a named parameter. Nothing was tuned to come closer to a published figure.

**Running it.**

```text
cd experiments/gossip-sim
python choice_sim.py --selftest                           (about 30 s)
python choice_sim.py choice --part reference --quick      (1-2 min)
python choice_sim.py choice --part uplink --quick         (1-2 min)
python choice_sim.py choice --part silent --quick         (1-2 min)
python choice_sim.py choice --part proof --objects 1      (about 2 min)
python choice_sim.py single --size 4MiB --home-share 1 --quick
```

`--quick` uses 500 nodes and 2 seeds instead of 2,000 nodes and 5 seeds. The full runs take from 2 to 3 minutes
(`seacast-setup`, and `proof` with one object) to about an hour (`proof` with 16 objects); the other parts take 23
to 39 minutes each. Their output is saved, so read `results/choice-<part>.txt` instead of running them. The quick
outputs are in `results/choice-<part>-quick.txt`.

**What to look at.** Start with the reference run, the 1 MiB payload from a home publisher
(`results/choice-reference.txt`):

```text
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
```

`t50` to `t100` are the seconds until that share of honest nodes can rebuild the object, and `<=1s` is the share that
can rebuild it within one second. `up` is the upload per node, with everything that is on the wire. `p99h` is the
99th percentile of upload among home nodes, `1st-s` is the upload of the busiest home relay in the first second (in
MB), and `pub` is the upload of the publisher. `waste` counts duplicates and pieces that arrive after the node could
already rebuild. `ctrl` is the number of control messages per node.

Three things to see:

1. **Time.** `seacast-lite` reaches 99 % of the nodes in 1.013 s. The other arms need 1.33 to 2.44 s.
2. **Bytes.** `waggle-8411` uploads 1.17 MiB per node, the least, and `chunks-gossipsub` 3.91 MiB, the most. The
   compressed payload is 0.712 MiB, so these are about 1.6 and 5.5 copies (our arithmetic). The fastest arm is not
   the lightest one, and the lightest is not the fastest.
3. **The publisher.** With whole-message gossipsub the home publisher uploads 25.34 MiB, because the requests of the
   lazy path all go to it. On a 20 Mbit/s uplink that alone takes 25.34 × 8.39 / 20 ≈ 10.6 s (our arithmetic), long
   after the nodes have the payload from each other. With `seacast-lite` the publisher uploads 2.58 MiB.

Before you believe any of these numbers, read "Validation against published figures" in the README. The model agrees
with some published figures and not with others:

- **It agrees** for WOOF with sixteen proofs at once: 95 % of the nodes at 1.422 s here, 1.44 and 1.43 s in leansim's
  two seeds; 1.66 copies of the data sent here, 1.82 there. It also agrees that SEACAST is faster than the rules of
  pull request #12671 by a similar factor: 1.96 times here, 1.77 times in Kiraly's runs on go-waggle.
- **It does not agree** for SEACAST's own times: `seacast-lite` is 29 % slower than the published all-home run (0.820
  against 0.638 s) and 44 % slower with a data-centre builder (0.648 against 0.449 s). Whole-message gossipsub sends
  2.85 copies with sixteen proofs here, where leansim measured 6.3 to 6.8. And leansim's order of SEACAST and WOOF is
  the other way round: there SEACAST trailed WOOF, here it leads.

The README gives a likely cause for each difference and says that none of them was tested. This is how to read
every comparison of Chapter 37: an order that holds in two independent harnesses is evidence, and an order that one
harness reverses is an open question.

**Exercises.**

**Exercise 44.4.E - a fast publisher, for six designs (easy).** Run
`python choice_sim.py choice --part reference --quick`. The second table of the output repeats the run with a
data-centre publisher (1 Gbit/s). *Predict*: which arms get much faster, and which hardly change?

*Result.* The time until 99 % of nodes can rebuild the payload (`t99`, quick run), with the publisher's upload:

| Arm | Home publisher: t99, `pub` | Data-centre publisher: t99, `pub` |
|---|---|---|
| `mesh+idontwant` | 1.579 s, 22.42 MiB | 0.550 s, 22.77 MiB |
| `chunks-gossipsub` | 1.184 s, 10.93 MiB | 0.517 s, 17.27 MiB |
| `seacast-lite` | 1.125 s, 2.28 MiB | 0.520 s, 11.10 MiB |
| `waggle-8411` | 1.525 s, 2.83 MiB | 1.338 s, 3.83 MiB |
| `rs-chunks` | 2.578 s, 2.00 MiB | 2.338 s, 2.11 MiB |
| `rlnc` | 1.825 s, 1.72 MiB | 1.705 s, 1.88 MiB |

Three arms become two to three times faster, and three gain 7 to 12 %. The difference is in the rules for the
source. `seacast-lite` lets a fast publisher send more: its upload grows from 2.28 to 11.10 MiB. Whole-message
gossipsub sends the same 22 MiB from the publisher in both cases; the fast line sends them sooner. The rules of
`waggle-8411` push each chunk to 2 peers and leave the rest to requests, one per peer at a time, so the publisher's
upload stays near 3 to 4 MiB however fast its line is. The two ethp2p arms keep one chunk in flight per peer in this
model, with the same effect. A rule that protects a slow publisher can also hold back a fast one. The published
SEACAST runs point the same way (Table 35.9: 0.638 s with all nodes at home, 0.449 s on the network with a
data-centre builder).

**Exercise 44.4.F - slow home lines (medium).** Run `python choice_sim.py choice --part uplink --quick`. It lowers
the uplink of home nodes from 20 to 10 and to 5 Mbit/s. *Predict*: at a quarter of the uplink, does every arm need
four times as long? Which arm loses least? Is the arm with the fewest bytes the one that suffers least?

*Result.* `t99` at 20 and at 5 Mbit/s in the quick run, and the upload per node at 5 Mbit/s:

| Arm | 20 Mbit/s | 5 Mbit/s | Factor | `up` at 5 Mbit/s |
|---|---|---|---|---|
| `mesh+idontwant` | 1.579 s | 4.287 s | 2.7 | 3.13 MiB |
| `chunks-gossipsub` | 1.184 s | 3.291 s | 2.8 | 3.58 MiB |
| `waggle-8411` | 1.525 s | 4.088 s | 2.7 | 0.99 MiB |
| `seacast-lite` | 1.125 s | 2.789 s | 2.5 | 1.82 MiB |
| `rs-chunks` | 2.578 s | 3.033 s | 1.2 | 1.78 MiB |
| `rlnc` | 1.825 s | 2.336 s | 1.3 | 1.68 MiB |

No arm needs four times as long, because half of the nodes are still in data centres. The two coded ethp2p arms lose
least. `waggle-8411` sends the fewest bytes of all and is still among the slowest: few bytes do not make a short
time when most of them are fetched by one request per peer at a time.

Now compare with the full run in `results/choice-uplink.txt`. At 5 Mbit/s the fastest arm there is `seacast-lite`
(2.116 s), in front of `rlnc` (2.360 s); in the quick run it is the other way round (2.789 against 2.336 s). The
quick network has 500 nodes and two seeds, and each node is connected to a fifth of all nodes. Use the quick mode to
see in which direction a change works. Take an order between two close arms only from the full runs, and even there
the README warns that differences under about 5 % are not an order.

**Exercise 44.4.G - one proof, and sixteen at once (harder; post-quantum).** Read `results/choice-proof-objs1.txt` and
`results/choice-proof-objs16.txt` (or run `python choice_sim.py choice --part proof --objects 1`; the run with 16
takes about an hour). A proof is 200 kB and is not compressed; sixteen at once is "one proof per committee" in the
leansim study. *Predict*: which arm is the slowest for one proof? Is it still the slowest for sixteen? What happens
to the bytes of whole-message gossipsub, counted in copies of the data (`xcopy`)?

*Result.*

```text
objs  arm                 t50    t95   t100  <=2s    up  xcopy  ctrl
1     mesh+idontwant    0.438  0.592  0.729  100%  0.96   4.81    28
1     chunks-gossipsub  0.479  0.585  0.670  100%  1.43   7.17   588
1     waggle-8411       0.579  0.812  0.960  100%  0.49   2.43   436
1     seacast-lite      0.341  0.480  0.560  100%  0.67   3.34   342
1     rs-chunks         0.503  0.718  0.885  100%  0.56   2.81    10
1     rlnc              0.397  0.573  0.669  100%  0.46   2.32   128
1     woof              0.668  0.900  1.053  100%  0.47   2.34   399

objs  arm                 t50    t95   t100  <=2s     up  xcopy   ctrl
16    mesh+idontwant    0.890  1.323  2.020  100%   9.11   2.85    448
16    chunks-gossipsub  1.378  1.651  1.954  100%  11.14   3.48   9562
16    waggle-8411       1.291  1.435  1.578  100%   5.40   1.69  12423
16    seacast-lite      0.825  1.007  1.331  100%   7.21   2.25   4815
16    rs-chunks         1.159  1.332  1.494  100%   6.92   2.16    157
16    rlnc              0.969  1.132  1.258  100%   5.83   1.82   2043
16    woof              1.291  1.422  1.586  100%   5.31   1.66  10985
```

For one proof `woof` is the slowest arm (0.900 s at the 95th percentile) and one of the lightest (2.34 copies). The
README names where the time goes: a node starts to track a proof only when the first message about it arrives, it
waits 100 ms before its first request, and the first piece to each peer carries the 2,843-byte header. These are the
values of the WOOF draft of 2 December 2026. Its later form, EIP-8529 (ethereum/EIPs pull request #12792), set the
request delay and the push phase to 0 ms on 3 December 2026, and the header would be 1,995 bytes with the 1,556-byte
signature of 7 December (our arithmetic; EIP-8529 still quotes 2,843 bytes). The model was not rerun with these
values. With sixteen
proofs the uplinks are shared, the gaps shrink, and `woof` is fifth of seven in time (1.422 s) and the lightest in
bytes (1.66 copies, 5.31 MB per node). Both figures are close to leansim's (1.44 s and 5.8 MB).

The gossipsub rows need more care. Its copies fall from 4.81 to 2.85 when sixteen proofs travel at once, but leansim
measured 6.3 to 6.8 copies for the same case. The README's guess is the queue: in this model a copy waits in one
queue per node, where a late IDONTWANT can still remove it, while a real QUIC stack has already written the copy to
its stream. Nobody has tested this guess. So one run of one model matches the published figure for one candidate and
misses it for another. A match in one cell does not validate the whole table. That is why the open problems of
Section 43.3.1 ask for the same binding to be run by two independent implementations on one network.

## 44.5 Erasure coding: any half is enough

### 44.5.1 The question

Why does Ethereum extend blob data with a Reed-Solomon code? Why does "any half is enough" make data-availability
sampling (DAS) work? And what does random linear network coding (RLNC) add when data passes through relays that do
not coordinate? Chapter 5 introduced coding as a way out of the duplicate problem, Chapter 23 (Blobs and data
availability) built PeerDAS on it, Chapter 33 used it for broadcast, and Chapter 40 (Data availability after KZG)
asks what changes when the commitments change.

The `erasure-coding` experiment has four parts: Reed-Solomon by hand and on a blob-shaped buffer
(`reed_solomon.py`), the number of random pieces a receiver needs (`coupon.py`), RLNC with re-coding relays
(`rlnc.py`), and the probability that sampling is fooled (`das_sampling.py`). The codes are real: the decoder really
rebuilds a 128 KiB buffer from a random half of its 128 cells. KZG commitments are not implemented, and the field is
GF(2⁸), not the BLS12-381 scalar field.

### 44.5.2 Running it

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

### 44.5.3 What to look at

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
coupon-collector problem, and it explains the duplicate figures of the coded strategies in Section 44.4.

Part 4a (`results/das_sampling.txt`) gives the probability that one node is fooled when an attacker publishes 63 of
the 128 columns, the most it can publish while keeping the data unrecoverable:

```text
Fulu SAMPLES_PER_SLOT = 8: P(fooled) = 2.71e-03 = 1 in 369
```

Do not stop at that number. Part 4b shows the network view: with 10,000 nodes each sampling 8 columns, a fixed set
of 63 columns fools about 27 nodes, and to fool even 1 % of nodes on average the attacker must publish 74 columns,
which already makes the data recoverable. Security comes from many independent samplers, not from one node's
lottery.

### 44.5.4 Exercises

**Exercise 44.5.A - an attacker who withholds more (easy).** In a copy of `das_sampling.py`, set
`MAX_PUBLISHED = 40` instead of `NEEDED - 1`, and run `python das_sampling.py --quick`. *Predict* the chance that a
node with 8 samples is fooled.

*Result.* It falls from 1 in 369 to 1 in 18,591 (5.4 × 10⁻⁵), and 11 samples instead of 18 are enough for one in a
million. Withholding more makes the attack easier to detect, so the worst case is always the attacker who publishes
as much as possible while staying below the threshold. An analysis that assumes "the attacker publishes nothing" is
far too optimistic.

**Exercise 44.5.B - relays that hold too little (medium).** In a copy of `rlnc.py`, change the default `r: int = 6`
of `relay_scenario` to `r: int = 4`, and the loop `for relays in (3, 4)` in `main()` to `for relays in (3, 4, 6)`.
Run `python rlnc.py --quick`. The source sends r pieces of k = 16 to each relay and goes offline. *Predict* when the
receiver can decode with Reed-Solomon and with RLNC.

*Result.* With 3 relays (12 pieces in total, fewer than 16) nothing can decode, whatever the code. With 4 relays (16
pieces) RLNC always decodes, but Reed-Solomon only in 2 % of trials, because the relays' random symbol sets overlap.
With 6 relays (24 pieces) Reed-Solomon reaches 91 %, and RLNC with re-coding needs 17.6 pulls against 25.5 when
relays only forward stored chunks. A Reed-Solomon relay can only repeat the symbols it has; an RLNC relay creates new
combinations. That is the core of the RS-versus-RLNC decision in Chapter 33, before the question of how to
authenticate coded chunks, which Section 44.8 returns to.

**Exercise 44.5.C - a lower code rate (harder; post-quantum).** Chapter 40 frames post-quantum data availability as
a trade between proof size and sampling design. One knob is the code rate. In a copy of `das_sampling.py`, set
`N_COLUMNS = 256` and keep `NEEDED = 64`: the data is now extended four-fold instead of two-fold, so the attacker
may publish at most 63 of 256 columns. Run `python das_sampling.py --quick`. *Predict* the chance that a node with 8
samples is fooled.

*Result.* It falls from 1 in 369 to 1 in 105,777 (9.5 × 10⁻⁶), and 10 samples instead of 18 reach one in a million.
The price is twice as many cells to compute, prove and store, and, if every cell carries its own proof, twice as many
proofs. With KZG a cell proof is small; with hash-based commitments it is larger, so the best rate and sample count
may shift. (Ignore the custody table in this run: it still uses 128 custody groups and is not meaningful with 256
columns.) The exercise does not answer the design question; it shows you which numbers the question is made of.

## 44.6 Hash-based signatures: where the kilobytes come from

### 44.6.1 The question

Why is a post-quantum hash-based signature about 1.6-3.1 kB when a BLS signature is 96 bytes? Why must such a key
never sign twice at the same position? How can a signer with no counter at all (SLH-DSA, leanSPHINCS) avoid that,
and why does it pay with about 7.7-7.9 kB per signature and a limit on the number of signatures? Why can these
signatures not be added together like BLS signatures? Chapter 2 (Cryptography for network engineers) gave the
background, Chapter 26 (Hash-based signatures) built the schemes, and Chapter 27 (Aggregation without BLS) explained
the proofs that replace aggregation.

The `hash-sigs` experiment builds Lamport, Winternitz (WOTS), target-sum Winternitz, an XMSS-like Merkle tree and a
SPHINCS-like stateless scheme (FORS under a hypertree) from one primitive, SHA-256, and counts every hash call. The
code is a teaching toy: it is not constant-time, it is not reviewed, and several demos use 24- or 32-bit message
digests on purpose so that attacks finish in seconds. Never use it to protect anything.

### 44.6.2 Running it

```text
cd experiments/hash-sigs
python selftest.py          # all self-tests                           (0.8 s)
python lamport.py           # sizes and key-reuse forgery              (0.7 s)
python wots.py              # costs and the checksum forgery           (0.7 s)
python target_sum.py        # retries and constant verification        (4.1 s)
python xmss.py --quick      # tree sizes, rollback, lifetime, keygen   (4.0 s)
python compare.py           # size table and the 1,000-signature demo  (1.6 s)
python sphincs.py           # FORS, hypertree, SLH-DSA sizes           (5.6 s)
```

`python xmss.py` without `--quick` takes 75 s. `python sphincs.py --quick` (2.9 s) skips the run with the shape of
SLH-DSA-128s.

### 44.6.3 What to look at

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
against 221 bytes for a BLS aggregate plus bitfield. The proof-based aggregates are 229-231 KiB for 1,000 leanSig
signatures (SNARK, from the notes), 203.6 KiB for 1,400 two-layer leanXMSS signatures (leanVM README, commit
`f9182f4f`, 23 November 2026) and 204.4 KiB for 1,300 one-tree leanXMSS signatures of 1,556 bytes (commit
`b813e679`, 7 December 2026). The last is about 9.7 times smaller than sending all 2,022,800 bytes of signatures,
and about a thousand times larger than BLS.

`sphincs.py` follows the stateless road of Chapter 26 (Sections 26.10 and 26.11). Read part 3c first. Two separate
processes hold the same seed and share nothing, yet both can sign, and on the shared message they produce the same
signature: the FORS key (tree, leaf) is chosen by a hash of the message, not by a counter.

```text
process             message  FORS (tree, leaf)  sig B  SHA-256(sig)  verifies
-------  ------------------  -----------------  -----  ------------  --------
      A     pay Alice 1 ETH           (104, 7)   2784  5136ad2fa1ba       yes
      A  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes
      B       pay Bob 2 ETH            (2, 11)   2784  f66c568c685d       yes
      B  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes
```

Table 4b then shows where the 7,856 bytes of SLH-DSA-128s come from. Half are WOTS+ chains, one signature in each of
the seven layers; a third are FORS authentication paths.

```text
part of SLH-DSA-SHA2-128s               count  values  bytes   share
-------------------------  ------------------  ------  -----  ------
            R, randomiser                   1       1     16    0.2%
             FORS secrets              k = 14      14    224    2.9%
          FORS auth paths     k x a = 14 x 12     168  2,688   34.2%
     WOTS+ message chains   d x len1 = 7 x 32     224  3,584   45.6%
    WOTS+ checksum chains    d x len2 = 7 x 3      21    336    4.3%
          XMSS auth paths  h = d x h' = 7 x 9      63  1,008   12.8%
                    total                         491  7,856  100.0%
```

Last, table 5g shows the price of having no state: a signature limit. Past each set's own limit the security falls,
slowly for SLH-DSA-128-24 (6 FORS trees) and fast for leanSPHINCS (24 FORS trees).

```text
        set  limit     +0     +1     +2     +3     +4     +6    +8
-----------  -----  -----  -----  -----  -----  -----  -----  ----
       128s   2^64  133.7  125.9  116.7  106.3   94.8   69.4  43.0
     128-24   2^24  128.6  124.0  118.9  113.4  107.7   95.9  84.0
    SHRINCS   2^40  130.2  127.7  124.8  121.5  117.7  107.9  94.8
leanSPHINCS   2^30  129.8  111.9   92.3   71.7   51.1   15.8   0.6
```

The columns count doublings of the number of signatures past the limit. One doubling past 2^30 costs leanSPHINCS
18 bits; one doubling past its own limit of 2^24 costs SLH-DSA-128-24 under 5.

### 44.6.4 Exercises

**Exercise 44.6.A - a bigger Winternitz parameter (easy).** In a copy of `wots.py`, change the cost table loop in
`main()` from `for w in (2, 4, 8)` to `for w in (2, 4, 8, 16)` and run `python wots.py`. *Predict* the signature size
and the key generation cost at w = 16.

*Result* (the last two rows; the three timing columns are left out, because they depend on the machine).

```text
 w   base  len1  len2  chains L  sig B  keygen H  sign H  verify H
 8    256    32     2        34   1088      8705    4140      4566
16  65536    16     2        18    576   1179649  543960    635692
```

The signature halves (1,088 to 576 bytes), but key generation grows from 8,705 to about 1.2 million hash calls, and
signing and verifying from about 4,000 to about 500,000 each. In our runs, key generation at w = 16 took 0.7 to 1.2 s. Each chain has 2^w - 1 steps, so the size gain is
linear and the cost is exponential. In an aggregation proof every verification step is paid inside the prover, which
is why Chapter 26 says that parameters trade signature size against proving cost.

**Exercise 44.6.B - a target below the mean (easy).** In a copy of `target_sum.py`, change the target list in
`main()` from `(480, 500, 520, 540, 560, 580)` to `(400, 440, 480)`. *Predict* the number of salt retries and the
verifier's chain steps at T = 400.

*Result.* T = 400 needs about 970 expected retries (1,116 measured), exactly as many as T = 560, because the digit
sum is symmetric around its mean of 480. But the work moves the other way: the signer walks 400 chain steps and the
verifier 560. A low target makes signing cheap and verification expensive, and verification is what an aggregation
proof pays for. So a design for proof-based aggregation chooses a target above the mean, to help the verifier.

**Exercise 44.6.C - a longer-lived key (medium; post-quantum).** In a copy of `xmss.py`, extend the size table to
h = 40 (`for h in (10, 16, 20, 32, 40)`) and the lifetime table to `for h in (16, 20, 32, 36, 40)`, and run
`python xmss.py --quick`. *Predict* the signature size at h = 40 and the lifetime at 4-second slots for each height.

*Result.* The signature grows by only 32 bytes per level: 3,428 bytes at h = 40, against 3,172 at h = 32. At one
signature per 4-second slot, h = 16 lasts 3.0 days, h = 20 lasts 48.5 days, and h = 32 lasts 544 years. So height is
cheap on the wire. What is expensive is key generation and storage: the full tree at h = 32 is 256 GiB in this toy,
and the toy's key generation, linear in 2^h, extrapolates to more than a month (36 days in our quick run, 46 days in
the README run; the figure depends on the machine). This is why leanSig splits the tree into a top and a bottom half,
and why the leanXMSS draft of November 2026 used two layers of height 16: two trees of 2¹⁶ leaves cost about
2 × 2¹⁶ leaf generations instead of 2³². Since 5 December 2026 leanXMSS is one tree of height 32 instead. It pays the
2³² factor once, when the key is made: about 2^39.9 Keccak permutations, which its specification puts at "62
minutes at 2^28 permutations per second". In exchange a verification costs 100 permutations instead of 186, which
is what an aggregation proof pays for (Chapter 26, Section 26.7).

**Exercise 44.6.D - the luck of the attacker (harder).** Run `python xmss.py --quick --seed 2`, then seeds 3 and 4,
and read the rollback row and the 256-bit bound. *Predict*: does the number of attacker tries depend on the tree
height?

*Result.* The tries are 83, 146 and 14 for seeds 2, 3 and 4 (64 for seed 1), and the real-digest bound moves to
2⁻⁴⁴·⁶ (seed 2), 2⁻⁴³·⁸ (seed 3) and 2⁻³⁵·⁵ (seed 4): an unlucky pair of reused signatures makes forgery about 30
times easier than seed 1. The cost of the forgery depends only on how the two reused one-time signatures
differ, digit by digit; the tree height plays no role, because the forgery reuses the authentication path of the
reused leaf. A taller tree gives a longer life, not more safety against state loss.

**Exercise 44.6.E - the shape of a few-time key (easy; post-quantum).** Three FORS keys start at the same 20 bits,
because k·a = 20 in each: 5 trees of height 4, 10 trees of height 2 and 2 trees of height 10. In
`experiments/hash-sigs`, start `python` and type:

```text
>>> from sphincs import fors_bits as bits
>>> for a, k in ((4, 5), (2, 10), (10, 2)):
...     print(a, k, [round(bits(a, k, g), 1) for g in (1, 2, 4, 8, 16)])
```

*Predict* which key keeps the most security after 16 signatures with the same key.

*Result.*

```text
4 5 [20.0, 15.2, 10.7, 6.6, 3.2]
2 10 [20.0, 11.9, 5.5, 1.5, 0.1]
10 2 [20.0, 18.0, 16.0, 14.0, 12.0]
```

Few tall trees win: 2 trees of height 10 lose about k = 2 bits per doubling of the uses, while 10 trees of four
leaves have almost nothing left after 16 signatures. The price is work, not bytes: a FORS key has k·2^a secret
leaves, 2,048 for the tall shape against 40 and 80 for the others, and the signer rebuilds all of them for every
signature. The same trade separates the sets of table 2a: SLH-DSA-128-24 (6 trees of height 24) costs 301,989,884
hash calls per FORS signature, leanSPHINCS (24 trees of height 10) 73,706.

**Exercise 44.6.F - a longer limit for leanSPHINCS (medium; post-quantum).** leanSPHINCS picks its FORS key with
h = 26 bits of the digest and is designed for 2^30 signatures (Chapter 26, Section 26.11.2). Table 5d gives its
security: 197.7 bits at 2^24 signatures and 129.8 at 2^30. Compute what h = 30 would give:

```text
>>> from sphincs import security_bits as s
>>> for h in (26, 30):
...     print(h, [round(s(2 ** x, h, 10, 24), 1) for x in (24, 30, 32, 34)])
```

*Predict* the number of signatures at which h = 30 falls to 129.8 bits.

*Result.*

```text
26 [197.7, 129.8, 92.3, 51.1]
30 [219.6, 181.5, 159.5, 129.8]
```

At 2^34. Four more bits move the whole curve by four doublings, because the security depends on q/2^h, the average
number of uses of each FORS key. The extra bits cost four more authentication-path values in the signature (64
bytes) and taller hypertree trees to rebuild at every signature.

**Exercise 44.6.G - leanSPHINCS without WOTS+C (harder; post-quantum).** The SPHINCS-like scheme of `sphincs.py`
uses standard WOTS+ with a checksum. Build a shape close to leanSPHINCS (n = 16, three layers, 24 FORS trees of
height 10, chains of base 4, that is lg_w = 2) and compute its size and costs:

```text
>>> from sphincs import SpxParams, formulas
>>> P = SpxParams("lean-like", n=16, d=3, hp=8, a=10, k=24, lg_w=2)
>>> print(P.sig_bytes, P.wp.L, formulas(P))
```

The toy needs layers of equal height, so h = 3 × 8 = 24 instead of the 26 of leanSPHINCS. *Predict* whether the
signature is larger or smaller than the 7,740 bytes of leanSPHINCS, and by how much.

*Result.*

```text
7888 68 {'tree': 70143, 'keygen': 70143, 'sign': 284138, 'verify_worst': 906}
```

7,888 bytes, 148 more. Standard WOTS+ at base 4 needs 64 message chains and 4 checksum chains (len = 68). WOTS+C
drops the checksum chains and adds a 4-byte counter instead, which saves 3 × (4 × 16 - 4) = 180 bytes over the three
layers. The two levels missing from the toy save 2 × 16 = 32 bytes: 7,740 + 180 - 32 = 7,888. The cost of
verification also differs. Here 906 hash calls is the worst case, and the real cost depends on the message; WOTS+C
fixes the digit sum, so every leanSPHINCS signature costs the same 515 Keccak-f permutations (Chapter 26, Section
26.11.2), and a fixed cost is what an aggregation proof wants (Exercise 44.6.B).

## 44.7 Attestation bandwidth: the pipeline as arithmetic

### 44.7.1 The question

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

### 44.7.2 Running it

```text
cd experiments/attestation-bandwidth
python attestation_bandwidth.py --selftest       # prints "selftest passed"
python attestation_bandwidth.py                  # all six presets (0.08 s)
python attestation_bandwidth.py --design pq-gasper --copies 2
```

Presets (`--design`): `bls`, `pq-gasper`, `pq-dc-head`, `pq-dc-fg`, `lean-devnet4`, `lean-limit`. Options that
override a preset: `--validators`, `--sig-size`, `--subnets`, `--aggregators`, `--proof-kib`, `--copies`, `--slot`,
`--forwarded` (aggregates forwarded per committee) and `--best-only` (the abandoned "only the best" rule of the
PQ-Gasper draft). The `pq-gasper` preset forwards all 4 aggregates of each committee, the upper bound of the
superset rule that the draft uses since 18 November 2026; `--forwarded 1` gives the lower bound (Chapter 28).
Since 7 December 2026 the post-quantum presets put a 1,556-byte leanXMSS signature in each vote, the size in the
`pq` branch at commit `67c1688`. `--sig-size 2404` gives the votes of the November drafts again. The two PQ-DC
presets follow EIP-8453 in the same branch: about 512 head votes per slot, each with a 1,024-byte VRF proof. The
earlier branch `pq-dc` of 17 November had a head-vote committee of 1,024 and 2,404-byte signatures. The self-test
checks the output against the numbers printed in Chapters 21, 28 and 31, and it also checks the November variant.

### 44.7.3 What to look at

Compare the first two presets line by line. Today:

```text
== BLS today (Fulu, Chapter 21) ==
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587       297        7.30       0.11     0.91      0.61        1.8       7.4
2 aggregates     1,024       555        0.57       0.01     2.27      1.52        4.5      18.4
```

And PQ-Gasper, the `pq` branch of the consensus specifications (specified in an unmerged branch, not scheduled, as of
7 December 2026), with the 1,556-byte signature of that date:

```text
== PQ-Gasper (branch pq, Chapter 31) ==
stage             msgs     msg B  network MB  subnet MB  node MB  avg Mb/s burst Mb/s  moved GB
1 votes         24,587     1,700       41.80       2.61    20.90     13.93       83.6     169.6
2 aggregates        64   215,923       13.82       0.86    55.28     36.85      147.4     448.6
one subnet x 4 copies: 10.45 MB/slot, 7.0 Mbit/s avg, 41.8 Mbit/s in 2 s
```

The vote count is the same, 24,587 per slot (786,795 validators / 32). The vote grows from 297 to 1,700 bytes, so
the node's vote upload grows from 0.91 MB to 20.9 MB per slot, and the average rate from 0.61 to 13.9 Mbit/s. That is
about 70 % of the home node's 20 Mbit/s uplink before any aggregate arrives, and the 84 Mbit/s burst is four times
the uplink. The aggregates are now up to 64 proofs of about 211 KiB each instead of 1,024 small BLS aggregates. If all
four aggregates of every committee spread, they weigh about 2.6 times as much as the votes (55.3 MB against 20.9 MB);
with one per committee, 13.8 MB. The line "one subnet x 4 copies" reproduces the 10.45 MB and the 41.8 Mbit/s burst
of Chapter 28.

Until 7 December the drafts used 2,404-byte signatures. `--sig-size 2404` still gives those votes: 2,548 bytes,
31.3 MB per node per slot, 20.9 Mbit/s on average, and `one subnet x 4 copies: 15.66 MB/slot, 10.4 Mbit/s avg,
62.6 Mbit/s in 2 s`. The stored file `results/pq_gasper_sig2404.txt` holds that run. The aggregates do not change with
`--sig-size`, because the option replaces only the signature inside each vote. Chapter 36 runs the calculator with
`--validators 800000 --sig-size 2404` to compare the book's numbers with those of the dc-networking simulation, which
found that home nodes on gossipsub cannot carry one such subnet; the calculator gives averages, and the simulation
shows why the burst matters.

### 44.7.4 Exercises

**Exercise 44.7.A - only the signature changes (easy; post-quantum).** Run
`python attestation_bandwidth.py --design bls --sig-size 1556`: today's pipeline with a leanXMSS signature of
7 December 2026 inside each vote. *Predict* the node's vote upload and average rate.

*Result.* The vote grows to 1,757 bytes (297 - 96 + 1,556), the node uploads 5.4 MB of votes per slot, and the vote
rate rises from 0.61 to 3.6 Mbit/s with an 11 Mbit/s burst. With `--sig-size 2404`, the November size, the vote is
2,605 bytes, the node uploads 8.0 MB, and the rate is 5.3 Mbit/s with a 16 Mbit/s burst. Both look manageable, and
both are wrong in an instructive way: the aggregate line still shows 555 bytes, because the `bls` preset assumes BLS
aggregates. With hash-based signatures the aggregate must be a proof of a few hundred KiB, which is what the
`pq-gasper` preset models. When you change one input, always check which assumptions the preset keeps.

**Exercise 44.7.B - perfect duplicate suppression (easy).** Run
`python attestation_bandwidth.py --design pq-gasper --copies 2`. *Predict* the node's total upload.

*Result.* Everything that scales with copies halves: votes 10.45 MB, aggregates 27.6 MB per slot, the vote rate
7.0 Mbit/s for two subnets. Two copies stands for the best that IDONTWANT or coded broadcast could do for large
messages (Section 44.4). The node still uploads about 39 MB per slot, about 26 Mbit/s on average, so duplicate
suppression alone does not bring PQ-Gasper within a home uplink.

**Exercise 44.7.C - a smaller signature (medium; post-quantum).** EIP-8292 quotes a signature instance of about
1.17 KiB, and a second leanXMSS set of about 1,200 bytes, below the MTU, was discussed on 4 December 2026. Run
`python attestation_bandwidth.py --design pq-gasper --sig-size 1200`. *Predict* the vote stage and the aggregate stage.

*Result.* The vote shrinks to 1,344 bytes and the vote stage to 16.5 MB per node per slot (11.0 Mbit/s average,
66 Mbit/s burst), about a fifth less than with 1,556 bytes. The aggregate stage does not move at all (55.3 MB),
because its size is set by the proof, not by the signature. After this change the aggregates are about 3.3 times the
vote load. A smaller signature helps the first stage only.

**Exercise 44.7.D - more subnets (harder).** Run `python attestation_bandwidth.py --design pq-gasper --subnets 64`.
*Predict*: more subnets mean fewer votes per subnet. Does the node's total upload go down?

*Result.* Votes per subnet fall from 1,537 to 384, and the node's vote upload falls to a quarter, 5.2 MB instead of
20.9 MB. But each committee produces its own aggregates: 256 proofs per slot instead of 64, 52 MiB of proof bytes
produced per slot. The node's aggregate upload rises from 55.3 MB to 221.0 MB, because every node reads the global
aggregate topic. The total rises from about 77 MB to about 227 MB per slot. This is the subnet-count decision of
Chapter 28 in one command: subnets divide the vote load but multiply the proof load.

Two smaller observations for curious readers. First, `--slot 6` doubles the average rates (27.9 Mbit/s for the votes)
but leaves the burst rate unchanged at 83.6 Mbit/s, because the vote window is a fixed 2 s; whether that is the right
model for a shorter slot is your judgement. Second, `--proof-kib 100` reproduces the 6.25 MiB of proofs per slot that
the first post-quantum consensus-layer call estimated, and the aggregate stage falls to 26.7 MB per node. The `note:`
line of the output then says that the leaf proof size was set on the command line; the block proof size stays as in
the preset.

## 44.8 What these models cannot tell you

Every number in Sections 44.2-44.7 is the output of a model or of arithmetic. None of them is a measurement of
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
slot, not one (Exercise 44.4.C shows why that matters). Links have no loss, no congestion control and no slow start,
and control messages are free and never wait behind data, which flatters every strategy that uses many of them.
Coded broadcast has no real encoding, no preamble and no chunk authentication; ethp2p's specification itself calls
RLNC "patent-encumbered and not a candidate for deployment". Gossipsub has a fixed mesh, no peer scoring and no flood
publishing. The only faults are silent nodes.

The `choice` arms have limits of their own. Each follows the text of its draft, not an implementation, and the
drafts change: SEACAST's unreleased changes on its main branch, its Waggle binding and its tier 3, the coded
descriptor of pull request #12674 and leansim's case of 64 proofs at once are not modelled. Free control messages
flatter the arms that send many of them (`waggle-8411` announces every 50 ms). The model's `seacast-lite` is 29 to
44 % slower than the published SEACAST runs, its `rs-chunks` keeps one chunk in flight per peer and is therefore not
a model of ECBroadcast as others ran it, and its gossipsub sends far fewer copies than leansim measured. Each figure
is a mean over 5 seeds (2 in quick mode), and the files give no spread.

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
derived from the toy. The aggregation table compares bytes and quoted times only. `sphincs.py` has the shape of
SLH-DSA, not its details: SHA-256 only, simplified addresses and deterministic signing; the README of the experiment
(Results 7) lists the differences from FIPS 205. Its sizes and security figures come from formulas, so they hold for
the real sets; its hash counts hold for the toy code only.

**Attestation bandwidth.** This is arithmetic. It does not model propagation delay, mesh structure, peer scoring,
the order in which aggregates arrive, or proving time. The copy factor is one average, while real duplicates depend
on message size, IDONTWANT and timing. The PQ-DC finality-vote aggregation is a placeholder, because EIP-8453 in the
`pq` branch leaves it as a TODO, as the earlier `pq-dc` branch did. The head-vote count is the expected number of
tickets, not a bound. Lean devnet node counts assume one validator per node.

Where real measurements exist, keep them next to the simulated values. Table 44.2 collects the measured numbers that
the READMEs and earlier chapters use as anchors.

Table 44.2 - Measurements to keep next to the simulated numbers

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

## 44.9 From toys to real tools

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
  in the `netviz` tool. Its published results are the ones Section 44.4 compared with; read the topology before you
  compare absolute times.

**An executable specification with its own small simulator.**

- **SEACAST's toy** (the `toy/` folder of <https://github.com/cskiraly/seacast-spec>, renamed from
  `informed-diffusion-spec` on 18 November 2026) - pure Python with only the standard library. It extracts every
  `python` block of the SEACAST Lite specification and runs that code once per simulated node, so the document is
  the program (Chapter 35, Section 35.12). Its README says that "It is not a measurement", and that its numbers are not
  to be quoted in place of the research harness's. Chapter 35 quotes these commands, all from the README except the
  last, which uses the `--setting` option of `run.py` (release v0.12.0):

```text
cd toy
python3 run.py --net home --seed 7
python3 run.py --net dcb20 --seed 7 --without 17
python3 run.py --net home --stripe on
python3 run.py --net home --rebuilt none
python3 run.py --latency-only --seed 7
python3 check.py
python3 run.py --doc seacast --setting rows
```

  The first runs tier 4 on the all-home network (500 nodes, 6 payloads); `--without` switches off the listed cards;
  `check.py` replays fifteen small cells against `golden.txt`. The README puts a 500-node cell at about five minutes on
  one core and about 250 MB. The book did not run the toy, so this chapter shows no output of it. The book's own
  `seacast-lite` arm (Section 44.4.5) is a separate, simpler model written from the text of the specification: it
  shares no code with the toy and comes out 29 to 44 % slower than the published runs.

**Crawlers and measurement.**

- **Nebula** (<https://github.com/dennis-tra/nebula>) - ProbeLab's network crawler, which walks the discv5 network and
  records peers and topology; introduced at <https://ethresear.ch/t/17488>.
- **Armiarma** (<https://github.com/migalabs/armiarma>) - a libp2p crawler focused on the consensus-layer network.
- **Fast Ethereum crawler** (<https://github.com/cskiraly/fast-ethereum-crawler>) - crawls large parts of the discv5
  network in under a minute (<https://ethresear.ch/t/20962>).
- **enrscout** (<https://github.com/MysticRyuujin/enrscout>) - an explorer and crawler for discv4 and discv5 over IPv4
  and IPv6.
- **Hermes** (<https://ethresear.ch/t/20639>) - ProbeLab's gossipsub monitoring light node, the source of the
  duplicate and bandwidth measurements in Table 44.2.
- **Xatu** (<https://github.com/ethpandaops/xatu>) - ethPandaOps' network monitoring pipeline of collection clients
  and a central server. Its data is published (<https://ethpandaops.io/data/xatu>) as files that anyone can download,
  for example per-hour Parquet files of gossiped attestations.
- **ProbeLab's Ethereum pages** (<https://probelab.io/ethereum/>) - weekly crawl results, the source of the book's node
  counts.
- **Sonar** (<https://probelab.io/sonar/>) - a free ProbeLab tool, announced in beta on 19 November 2026, that probes
  one node on demand (<https://ethresear.ch/t/26268>). Give it an ENR, a peer ID or an enode URL. It finds the node over
  discv5, dials every advertised address, and runs libp2p identify or the devp2p hello. For a consensus-layer node it
  exchanges Status and MetaData and compares `attnets`, `syncnets` and the custody group count with the ENR. It also
  reads the node's discv5 routing table and checks its API and metrics ports. All probes run from one vantage point, so
  a result describes reachability from there only.

A natural path from this chapter is to take one exercise that surprised you and repeat it with one of these tools:
run the 300 kB broadcast of Exercise 44.4.D on a Shadow topology, or compare the routing-table sizes of Section 44.3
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
- With all the candidate designs for large objects in one model, `seacast-lite` is the fastest arm for a 1 MiB
  payload (99 % of nodes in 1.01 s) and `waggle-8411` the lightest (1.17 MiB per node). The model matches some
  published figures and misses others, and its README says which.
- Erasure codes turn "collect every piece" into "collect any half", which removes the coupon-collector tail and makes
  sampling secure through many independent samplers rather than through one node's luck.
- Hash-based signatures get their kilobytes from the one-time part, not from the tree; tree height is cheap on the
  wire but expensive in key generation, and reusing a leaf after a restored backup enables forgery.
- The bandwidth calculator shows that under PQ-Gasper's layout post-quantum votes alone take about 70 % of a home
  uplink on average and four times it in the 2-second burst, and that proofs, not signatures, are the larger load,
  more so when signatures shrink or subnets multiply.
- A simulation explains mechanisms and trade-offs; only measurement of the real network says how large an effect is
  on mainnet, so every simulated number must be quoted with its model and its limits.

## Sources and further reading

The experiments themselves are the primary sources for this chapter:

- `experiments/GUIDE.md` - the rules every experiment follows (determinism, self-tests, honest models).
- `experiments/wire-formats/README.md` - encodings, node records, fork IDs and digests, with all test vectors listed.
- `experiments/kademlia-sim/README.md` - the discovery model, the eclipse experiments and the published attacks they
  reproduce.
- `experiments/gossip-sim/README.md` - the seven strategies, all result tables, the comparison with ethp2p's own
  simulations, and the `choice` experiment (`choice_sim.py`): the rules of each arm with the sentence of the draft
  they come from, the results, and the validation against the published figures of SEACAST, Kiraly's go-waggle runs,
  leansim and ethp2p.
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
- ProbeLab, "Probing Ethereum nodes using Sonar", <https://ethresear.ch/t/26268> (19 November 2026), and the tool,
  <https://probelab.io/sonar/> - an on-demand probe of one node.
- ProbeLab, "Gossipsub Network Diameter Estimate", <https://ethresear.ch/t/21561>, and "Number Duplicate Messages in
  Ethereum's Gossipsub Network", <https://ethresear.ch/t/19921> - the measured anchors of Table 44.2.

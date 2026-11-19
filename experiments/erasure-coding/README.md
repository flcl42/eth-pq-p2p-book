# Erasure coding for data availability and coded broadcast

## Question

Why does Ethereum extend blob data with a Reed-Solomon code, why does "any half is enough" make
data-availability sampling (DAS) work, and what do random linear network codes (RLNC) add when data
is broadcast through peers that do not coordinate? The experiment answers this with small,
checkable programs and real numbers.

## Model

| Script | Part | What it does |
|---|---|---|
| `fields.py` | - | GF(2^8) (polynomial 0x11D, generator 2, full lookup table), GF(2), GF(p) inverse, table printer |
| `reed_solomon.py` | 1 | Systematic Reed-Solomon as polynomial evaluation: a hand example over GF(17) and a byte version over GF(2^8) |
| `coupon.py` | 2 | Pieces a receiver needs when pieces arrive at random: plain chunks, RS n = 2k, RS n = 4k, RLNC |
| `rlnc.py` | 3 | RLNC encoder, incremental Gaussian-elimination decoder, re-coding at relays, timing |
| `das_sampling.py` | 4 | Probability that sampling is fooled; network-level view; custody coverage |

**Reed-Solomon (Part 1).** The k data symbols are read as the values p(0), ..., p(k-1) of the unique
polynomial p of degree < k through them. The code word is p evaluated at n = 2k points. Because
the first k values are the data itself, the code is *systematic*. Any k of the n values determine p
(Lagrange interpolation), and so they determine the data. With k-1 values, every possible value of
a missing data symbol still fits some polynomial of degree < k, so k-1 symbols tell you nothing at
all about it. In the byte version a buffer is cut into k shards ("cells"). Every byte position is
its own code word, and the same Lagrange weights are applied to whole shards. Only erasures are
handled, not errors. The decoder uses O(k^2) Lagrange interpolation instead of FFTs. GF(2^8) allows
at most 256 points.

**Link to Ethereum blobs (design of EIP-7594, PeerDAS; parameters from the Fulu preset in
`sources/_clones/consensus-specs/presets/mainnet/fulu.yaml`).** A blob is 4,096 field elements of the
BLS12-381 scalar field (32 bytes each, 128 KiB). They are treated as evaluations of a polynomial of
degree < 4,096. The polynomial is evaluated at 8,192 points (`FIELD_ELEMENTS_PER_EXT_BLOB`), a rate-1/2
Reed-Solomon extension exactly like Part 1. The 8,192 values are cut into 128 cells of 64 field
elements (2,048 bytes; `CELLS_PER_EXT_BLOB`). Cell j of every blob in a block forms column j
(`NUMBER_OF_COLUMNS` = 128). Any 64 of the 128 cells of a blob are enough to rebuild it. A node that
holds 50 % or more of the columns should reconstruct the full matrix (Fulu `das-core.md`,
"Reconstruction and cross-seeding"). Part 1b uses the same shape, 64 data cells of 2,048 bytes
extended to 128, but over GF(2^8) instead of the BLS field. In the real design each cell also carries
a KZG proof, so that it can be checked against the blob commitment. **KZG is not implemented here.**

**Coupon collector (Part 2).** Each arriving piece is an independent, uniform random draw (many peers,
no coordination, duplicates cost a full piece). The plain and Reed-Solomon schemes are simulated by
literally drawing indices. The RLNC schemes are simulated by real Gaussian elimination on random
coefficient vectors. The exact values come from the Markov chain "state i -> i+1 with probability
a_i", where a_i = (k-i)/k for plain chunks, (n-i)/n for Reed-Solomon and 1 - q^(i-k) for RLNC. This
gives E = k H_k for plain chunks, n (H_n - H_{n-k}) for Reed-Solomon and sum_{j=1..k} 1/(1 - q^-j)
for RLNC. The exact 95th percentile comes from stepping the same chain forward.

**RLNC (Part 3).** A coded chunk is a uniform random coefficient vector c (zero allowed) plus the
payload c·D. The decoder keeps the rows in reduced row-echelon form. A relay holding r < k chunks
*re-codes*: it sends a random mixture of what it holds, together with the matching coefficient vector.
Over GF(2), a payload byte is 8 independent bits, so scaling is "keep or drop" and adding is XOR.
Coefficient-vector overhead (k bytes or k bits per chunk) is not counted.

**DAS (Part 4).** There are 128 columns and any 64 recover the data, so to keep the data
unrecoverable the publisher can release at most 63 columns. A node samples s distinct columns at
random and is fooled if all s are answered: P = C(63,s)/C(128,s). Network view: M = 10,000 nodes
(the shared reference network). Custody: a node's c custody groups come from the spec function
`get_custody_groups`, re-implemented with `hashlib` on random 256-bit node IDs. In Fulu, 128 groups
map to 128 columns, so a group is one column.

Left out everywhere: time, bandwidth, latency, network topology, malicious relays, partial answers,
and KZG/commitment checks.

## How to run

From `experiments/erasure-coding/` (Python 3.13 + numpy):

```
python reed_solomon.py --selftest
python coupon.py --selftest
python rlnc.py --selftest
python das_sampling.py --selftest

python reed_solomon.py          # ~2.5 s   -> results/reed_solomon.txt
python coupon.py                # ~35 s    -> results/coupon.txt, coupon.csv      (--quick: ~5 s)
python rlnc.py                  # ~11 s    -> results/rlnc.txt, rlnc_*.csv        (--quick: ~2 s)
python das_sampling.py          # ~11 s    -> results/das_sampling.txt, das_*.csv (--quick: ~2 s)
```

Every script takes `--seed` (default 1). With the same seed you get the same output, except for the
timing tables. Each self-test takes about 1 s. The times above were measured on the author's Windows
laptop.

Self-tests cover: GF(2^8) field identities. Hand-checked GF(17) answers. Encode/decode round trips
with random erasures for k = 1 ... 128, n = 2k and n = 4k. k-1 distinct symbols (with duplicates)
are refused. RLNC round trips over both fields, including through re-coding relays, with the
identity checked at full rank. Duplicates and the zero vector are not innovative. A relay's recoded
chunks never exceed its rank. Exact means are checked against the closed forms k H_k etc. The
simulated means and probabilities agree with the exact values to within 5 standard errors. Coverage
probability is checked against simulation. The custody function keeps its prefix property.

## Results

### Part 1a - Reed-Solomon by hand, GF(17), k = 3, n = 6

```
Data symbols d = [5, 11, 2] are read as p(0), p(1), p(2).
Interpolating polynomial: p(x) = 5 + 5*x^1 + 1*x^2   (mod 17)
  data   p(0) = 5 + 5*0^1 + 1*0^2 = 5 = 5 (mod 17)
  data   p(1) = 5 + 5*1^1 + 1*1^2 = 11 = 11 (mod 17)
  data   p(2) = 5 + 5*2^1 + 1*2^2 = 19 = 2 (mod 17)
  parity p(3) = 5 + 5*3^1 + 1*3^2 = 29 = 12 (mod 17)
  parity p(4) = 5 + 5*4^1 + 1*4^2 = 41 = 7 (mod 17)
  parity p(5) = 5 + 5*5^1 + 1*5^2 = 55 = 4 (mod 17)
Code word (n = 6 symbols): [5, 11, 2, 12, 7, 4]

Erase symbols at x = 0, 2, 4; keep x = [1, 3, 5] with values [11, 12, 4].
Recover p(t) = sum_j y_j * L_j(t), with L_j(t) = prod_{m != j} (t - x_m) / (x_j - x_m):
  t=0: L at x=1: 15/8 = 15 * 15 = 4 (mod 17);  y*L = 11*4 = 10
  t=0: L at x=3: 5/13 = 5 * 4 = 3 (mod 17);  y*L = 12*3 = 2
  t=0: L at x=5: 3/8 = 3 * 15 = 11 (mod 17);  y*L = 4*11 = 10
  => p(0) = 5   (original data symbol d[0] = 5)
  t=2: L at x=1: 3/8 = 3 * 15 = 11 (mod 17);  y*L = 11*11 = 2
  t=2: L at x=3: 14/13 = 14 * 4 = 5 (mod 17);  y*L = 12*5 = 9
  t=2: L at x=5: 16/8 = 16 * 15 = 2 (mod 17);  y*L = 4*2 = 8
  => p(2) = 2   (original data symbol d[2] = 2)

With only k-1 = 2 symbols (x = [1, 3]) the data is NOT determined: every value of p(0) fits.
  candidate data [0, 11, 15] -> consistent with p(1) = 11, p(3) = 12
  candidate data [1, 11, 9] -> consistent with p(1) = 11, p(3) = 12
  candidate data [2, 11, 3] -> consistent with p(1) = 11, p(3) = 12
  ... all 17 candidates for d[0] are consistent, so 2 symbols carry no information about it.
```

Every line can be checked by hand. In each Lagrange step the numerator and denominator are reduced
mod 17, and the division is a multiplication by the inverse (8^-1 = 15 because 8·15 = 120 = 7·17 + 1;
13^-1 = 4). Two data symbols and one parity symbol were lost, and the three survivors still give back
p(0) = 5 and p(2) = 2. With only two survivors the result is not "less accurate" but *empty*. All 17
values of the missing symbol are equally possible. This is the sharp threshold that DAS relies on:
below k symbols you get nothing, at k symbols you get everything.

### Part 1b - GF(2^8) on a blob-shaped buffer

```
Buffer 131,072 bytes -> 128 cells (262,144 bytes). Kept a random half: 64 cells, of which 29 data and 35 parity (35 data cells lost).
Rebuilt buffer identical to original: True
With 63 cells the decoder refuses: only 63 distinct symbols, need k = 64

  k  encode s/MiB  encode MiB/s  decode s/MiB  decode MiB/s
---  ------------  ------------  ------------  ------------
 16         0.051          19.5         0.054          18.5
 64         0.270           3.7         0.243           4.1
128         0.765           1.3         0.856           1.2
```

A random half of the 128 cells (35 of the 64 original data cells were missing) rebuilt the 128 KiB
buffer byte for byte. 63 cells are refused, because one cell short is not enough. The toy codec's
cost grows like k^2 per byte, so it slows from about 19 MiB/s at k = 16 to about 1.2 MiB/s at k = 128.
These numbers describe only this Python/numpy teaching code. SIMD-optimised GF(2^8) libraries and
FFT-based codecs are orders of magnitude faster. Ethereum's cell computation works in a 255-bit field
with KZG proofs, and its cost is dominated by the proofs, not by anything measured here.

### Part 2 - pieces needed when pieces arrive at random (2,000 trials each)

```
  k        scheme  mean sim  mean exact  p95 sim  p95 exact  mean/k   mean-k
---  ------------  --------  ----------  -------  ---------  ------  -------
  8  plain k-of-k      21.7        21.7       37         38   2.718   13.743
  8       RS n=2k      10.7        10.6       15         14   1.326    2.606
  8       RS n=4k       9.0         9.0       11         11   1.130    1.041
  8  RLNC GF(2^8)       8.0         8.0        8          8   1.000    0.004
  8    RLNC GF(2)       9.6         9.6       13         13   1.200    1.603
 16  plain k-of-k      53.9        54.1       87         90   3.381   38.092
 16       RS n=2k      21.6        21.7       27         27   1.356    5.689
 16       RS n=4k      18.3        18.2       21         21   1.140    2.246
 16  RLNC GF(2^8)      16.0        16.0       16         16   1.000    0.004
 16    RLNC GF(2)      17.7        17.6       21         21   1.100    1.607
 32  plain k-of-k     129.0       129.9      204        203   4.058   97.872
 32       RS n=2k      43.9        43.9       51         52   1.371   11.865
 32       RS n=4k      36.6        36.7       41         41   1.146    4.657
 32  RLNC GF(2^8)      32.0        32.0       32         32   1.000    0.004
 32    RLNC GF(2)      33.6        33.6       37         37   1.050    1.607
 64  plain k-of-k     304.3       303.6      453        453   4.744  239.609
 64       RS n=2k      88.2        88.2       99         99   1.379   24.225
 64       RS n=4k      73.6        73.5       80         79   1.148    9.480
 64  RLNC GF(2^8)      64.0        64.0       64         64   1.000    0.004
 64    RLNC GF(2)      65.6        65.6       69         69   1.025    1.607
128  plain k-of-k     689.8       695.4      977        998   5.433  567.443
128       RS n=2k     177.1       176.9      192        192   1.382   48.947
128       RS n=4k     147.1       147.1      156        155   1.149   19.127
128  RLNC GF(2^8)     128.0       128.0      128        128   1.000    0.004
128    RLNC GF(2)     129.6       129.6      133        133   1.013    1.607

Large-k limits of mean/k: plain ~ ln k + 0.577; RS n=2k -> 2 ln 2 = 1.386; RS n=4k -> 4 ln(4/3) = 1.151;
RLNC: mean - k -> sum_j 1/(q^j - 1) = 0.0039 for GF(2^8), 1.6067 for GF(2) (large k), almost independent of k.
```

With plain chunks, the last few missing pieces are what cost so much. The receiver needs k·H_k
pieces on average, which is 695 random pieces to collect 128 chunks (5.4x), and 998 for 95 % of
receivers. The overhead grows like ln k. A rate-1/2 Reed-Solomon code removes the long tail: the
overhead becomes a constant that approaches 2 ln 2 ≈ 1.39x (177 pieces for k = 128). A rate-1/4 code
gets it down to ≈ 1.15x. RLNC over GF(2^8) is essentially optimal: on average k + 0.004 pieces, and
the 95th percentile is exactly k, because almost every random combination is useful. Over GF(2) the
cost is a fixed ~1.6 extra pieces, whatever k is. Simulated and exact means agree to within sampling
noise. The p95 columns differ by a few pieces because 2,000 trials give a noisy 95th percentile, and
the simulated p95 is interpolated.

### Part 3a - RLNC: are k random combinations already decodable?

```
  field   k  trials  P(dec@k) sim   exact  mean extra sim  exact  P(extra>=3) sim  max extra
-------  --  ------  ------------  ------  --------------  -----  ---------------  ---------
  GF(2)   8    2000        0.2975  0.2899           1.595  1.603           0.2330         12
  GF(2)  16    2000        0.2820  0.2888           1.642  1.607           0.2355         14
  GF(2)  32    2000        0.2890  0.2888           1.649  1.607           0.2345         11
  GF(2)  64    2000        0.2835  0.2888           1.635  1.607           0.2305         13
GF(2^8)   8    2000        0.9965  0.9961           0.004  0.004           0.0000          1
GF(2^8)  16    2000        0.9930  0.9961           0.007  0.004           0.0000          1
GF(2^8)  32    2000        0.9940  0.9961           0.006  0.004           0.0000          1
GF(2^8)  64    2000        0.9950  0.9961           0.005  0.004           0.0000          1
```

Over GF(2^8), k random combinations are decodable 99.6 % of the time (exact: prod (1 - 256^-j) =
0.9961). In 2,000 trials per k there was never a need for more than one extra chunk. Over GF(2) only
about 29 % of receivers can decode with exactly k chunks (exact limit 0.2888). The mean overhead is
1.6 chunks, and about 23 % need three or more extra. The tail is long: up to 14 extra in these runs.
Both figures hardly depend on k, so the relative overhead of GF(2) shrinks as k grows. The trade-off
is that GF(2) arithmetic is just XOR, which is cheaper (see 3c).

### Part 3b - re-coding at relays that cannot decode (k = 16, each relay holds r = 6 chunks)

The source sends r = 6 pieces to each relay and goes offline. The receiver then pulls one piece at a
time from a uniformly random relay.

```
3 relays (18 pieces held in total)
                               scheme  P(decode)  mean pulls  p95 pulls
-------------------------------------  ---------  ----------  ---------
RS n=2k, relay forwards stored symbol      0.295        53.3         92
    RLNC, relay forwards stored chunk      1.000        35.9         51
     RLNC, relay RE-CODES (fresh mix)      1.000        18.9         26

4 relays (24 pieces held in total)
RS n=2k, relay forwards stored symbol      0.963        43.8         78
    RLNC, relay forwards stored chunk      1.000        25.3         33
     RLNC, relay RE-CODES (fresh mix)      1.000        16.7         19

Example (k = 6, relay holds r = 3 coefficient vectors, hex):
  held[0] = f3 b0 57 d3 f6 0e
  held[1] = a0 62 3c 99 e0 5e
  held[2] = 74 2c 02 eb 9f 04
  new = 07*held[0] + 01*held[1] + c8*held[2] = 10 64 09 79 a8 73
```

("mean pulls" and "p95 pulls" are counted only over trials that decoded. 1,000 trials.)
Three relays together hold 18 pieces, more than k = 16. With Reed-Solomon the receiver can still
decode only 29.5 % of the time, because the relays' random symbol sets overlap: on average they
cover only 32·(1 - (26/32)^3) ≈ 14.8 distinct symbols. An RS relay with r < k symbols cannot make
new ones; it can only repeat what it has. With RLNC the 18 held vectors span the whole space almost
surely, so the data always survives. Re-coding also removes the duplicate problem. Each pull is a
fresh mixture, so it is useful unless that relay has already given the receiver everything it knows:
18.9 pulls instead of 35.9 (forwarding stored chunks) or 53.3 (RS). The remaining gap above 16 comes
from the fact that each relay can contribute at most 6 dimensions. The example shows a re-coded
coefficient vector. It is a new vector, yet it lies in the relay's 3-dimensional span, and receivers
treat it exactly like a chunk from the source.

### Part 3c - speed of the toy (1 MiB, k = 32)

```
  field  encode s/MiB  encode MiB/s  decode s/MiB  decode MiB/s
-------  ------------  ------------  ------------  ------------
GF(2^8)         0.094          10.6         0.082          12.3
  GF(2)         0.027          36.4         0.032          31.6
```

The pure Python/numpy implementation encodes and decodes RLNC at roughly 10-35 MiB/s at k = 32.
GF(2) is about 3x faster here, because its "multiply" is a plain AND/XOR instead of a table lookup.
These are *not* realistic speeds. Production GF(2^8) code uses SIMD shuffle instructions and is
orders of magnitude faster per core. Decoding also costs O(k^2) per byte plus O(k^3) for the
coefficients, so the real cost depends strongly on k and on implementation tricks (generations,
sparse coefficients). Book authors who want absolute numbers should cite a benchmark of a real
library, not this table. Timings vary from run to run.

### Part 4a - one node sampling s of 128 columns while the attacker publishes 63

```
 s  P(fooled) exact  (63/128)^s  sim (200,000)   1 in ...
--  ---------------  ----------  -------------  ---------
 1        4.922e-01   4.922e-01      4.905e-01          2
 2        2.403e-01   2.422e-01      2.384e-01          4
 3        1.163e-01   1.192e-01      1.150e-01          9
 4        5.584e-02   5.868e-02      5.683e-02         18
 5        2.657e-02   2.888e-02      2.635e-02         38
 6        1.253e-02   1.422e-02      1.279e-02         80
 7        5.853e-03   6.997e-03      5.680e-03        171
 8        2.709e-03   3.444e-03      2.770e-03        369
 9        1.242e-03   1.695e-03      1.240e-03        805
10        5.634e-04   8.343e-04      6.300e-04      1,775
11        2.531e-04   4.106e-04      2.400e-04      3,952
12        1.125e-04   2.021e-04      1.250e-04      8,891
13        4.945e-05   9.947e-05      5.000e-05     20,224
14        2.150e-05   4.896e-05      3.000e-05     46,514
15        9.241e-06   2.410e-05      0.000e+00    108,217
16        3.925e-06   1.186e-05      5.000e-06    254,760
17        1.647e-06   5.837e-06      0.000e+00    607,089
18        6.826e-07   2.873e-06      0.000e+00  1,464,932
19        2.793e-07   1.414e-06      0.000e+00  3,580,944
20        1.127e-07   6.960e-07      0.000e+00  8,870,975

P(fooled) < 0.001 needs s >= 10 samples (P = 5.63e-04; s-1 gives 1.24e-03)
P(fooled) < 1e-06 needs s >= 18 samples (P = 6.83e-07; s-1 gives 1.65e-06)
P(fooled) < 1e-09 needs s >= 25 samples (P = 9.73e-10; s-1 gives 2.60e-09)
Fulu SAMPLES_PER_SLOT = 8: P(fooled) = 2.71e-03 = 1 in 369
```

The worst case for a sampler is an attacker who publishes as much as possible while still keeping
the data unrecoverable: 63 of 128 columns. Each extra sample roughly halves the chance of being
fooled. Because samples are distinct, the factor is slightly below 1/2, and the exact hypergeometric
value is a little better than the familiar (1/2)^s rule. Ten samples bring a single node below
1-in-1,000, 18 below one-in-a-million, and 25 below one-in-a-billion. At Fulu's minimum of 8 sampled
columns, a single node is fooled once in about 369 such attacks. That number is meaningful only
together with the network-level view below. The simulation (200,000 trials) agrees with the formula
wherever it can resolve the probability (s ≤ about 14).

### Part 4b - the network view: M = 10,000 nodes

```
 s  fixed set: mean fooled  greedy targeted: fooled  upper bound (p<1e-6)  bound as % of M
--  ----------------------  -----------------------  --------------------  ---------------
 2                  2402.8                     2420                  3012           30.12%
 4                   558.4                      608                   905            9.05%
 8                    27.1                       57                   127            1.27%
12                     1.1                       24                    39            0.39%
16                     0.0                       12                    19            0.19%

Columns the attacker must publish (to everyone) so that a given fraction of nodes is fooled on average:
 s         1% fooled         10% fooled         50% fooled         90% fooled
--  ----------------  -----------------  -----------------  -----------------
 2                14                 41   91 (recoverable)  122 (recoverable)
 4                42   73 (recoverable)  108 (recoverable)  125 (recoverable)
 8  74 (recoverable)   97 (recoverable)  118 (recoverable)  127 (recoverable)
16  98 (recoverable)  112 (recoverable)  123 (recoverable)  128 (recoverable)
```

Each node runs its own lottery, so with 10,000 nodes sampling 8 columns each, an attacker who
publishes a fixed set of 63 columns fools about 27 nodes (0.27 %). The other 99.7 % see missing
samples and reject the block. An attacker who knows which columns each node samples can do better by
choosing the 63 columns cleverly. In PeerDAS this knowledge is realistic, because the columns follow
from the public node ID. A simple greedy attacker fooled 57 nodes. The union bound over all
C(128,63) ≈ 10^37.4 possible column sets shows that *no* choice of 63 columns fools more than 127
nodes (1.3 %), except with probability below 10^-6. The fundamental reason: every node that is
fooled has seen all its samples answered, so the attacker has released every column in the union of
those nodes' samples. Fooling many nodes means releasing many different columns, and the moment 64
distinct columns are out, anyone who collects them can rebuild and re-publish the rest. The second
table makes this concrete. With s = 8, fooling even 1 % of the nodes on average requires publishing
74 columns, which already makes the data recoverable.

### Part 4c - custody: peers needed so that all 128 columns are held by at least one peer

```
 c  peers for 99%  P at that  P one fewer  sim (1000)  P with 100 peers  rule of thumb
--  -------------  ---------  -----------  ----------  ----------------  -------------
 4            298     0.9901       0.9898       0.991          0.002724            302
 8            147     0.9903       0.9897       0.994            0.8165            151
16             71     0.9903       0.9889       0.993            0.9998             76
64             14     0.9922       0.9845       0.995                 1             19
rule of thumb: (128/c) * (ln 128 + ln 100) - the coupon-collector estimate for a 1% miss chance.
```

This is a coupon-collector problem again, now with each peer holding c columns. If every peer
custodies the Fulu minimum of 4 columns (`CUSTODY_REQUIREMENT`), a node needs 298 random peers to have
every column within reach of some peer with 99 % probability. With the reference 100 peers this
happens only 0.3 % of the time. At c = 8 (`VALIDATOR_CUSTODY_REQUIREMENT`), 147 peers are needed, and
100 peers give 82 %. At c = 16, 71 peers are enough, and at c = 64 only 14. The exact
inclusion-exclusion values agree with a simulation that uses the spec's `get_custody_groups` on
random node IDs. The simple rule of thumb overestimates slightly. In practice a node does not depend
on a random peer set alone: it can choose peers by their custody, and higher-custody and "supernode"
peers (c = 128) cover everything alone.

## What to try next

- `coupon.py --trials 20000`: the simulated p95 values move toward the exact ones. The means do not
  change.
- In `rlnc.py`, call `relay_scenario(..., r=4)` or with more relays. As soon as the relays together
  hold fewer than k pieces, nothing can decode. With RS, overlap makes this happen much earlier.
  Re-coding helps more as relays hold fewer pieces.
- In `das_sampling.py`, set `MAX_PUBLISHED` to a smaller value (an attacker that withholds more).
  P(fooled) drops quickly. The worst case is always the maximum the attacker can publish while keeping
  the data unrecoverable.
- In `das_sampling.py`, change `network_table(rep, rng, m=...)` to 1,000 or 100,000 nodes. The share of
  fooled nodes stays about the same. The union bound as a fraction of M shrinks as M grows, because
  the C(128,63) factor matters less.

## Limits

- No result here is a measurement of the Ethereum network. `sources/notes/` contains no measurement
  of PeerDAS sampling or reconstruction to compare against.
- GF(2^8) is not the BLS12-381 field, the evaluation points are 0..n-1 rather than roots of unity,
  and there is no KZG. The algebra (any k of n) is the same. The cost is not.
- Fulu nodes do not run a secret per-slot random sampler. They download the columns of their
  `max(SAMPLES_PER_SLOT, custody_group_count)` custody groups, which are public and fixed by node ID,
  mostly through gossip subnets, with req/resp as a fallback. Part 4b therefore treats the attacker
  as knowing every node's columns. What the attacker cannot do in a gossip subnet is answer one
  subscriber and not another. Withholding is then per column, which is the "fixed set" column.
  Targeted req/resp answers are the "greedy/upper bound" columns.
- Part 4 counts a node as fooled for one block. It ignores timing (columns arriving late),
  reconstruction delays, and whether honest nodes actually collect and re-seed the released columns.
  The "recoverable" argument assumes they do (Fulu `das-core.md`: nodes that hold 50 %+ of the columns
  SHOULD reconstruct and cross-seed).
- RLNC results ignore coefficient overhead (k bytes per chunk over GF(2^8)), the cost of verifying
  coded chunks against a commitment (a problem that RLNC proposals have to solve, and that RS + KZG
  solves for blobs), and pollution attacks by malicious relays.
- Part 2 assumes draws with replacement from infinitely many uncoordinated senders. Real gossip with
  IHAVE/IWANT de-duplication avoids many duplicates, so plain chunking does better in practice than
  the k·H_k line, at the cost of extra control messages and round trips.
- Timing tables are for a pure Python/numpy toy, which is orders of magnitude slower than real codecs.

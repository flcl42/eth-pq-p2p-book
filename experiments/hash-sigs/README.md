# hash-sigs: hash-based signatures from zero

> **Teaching toys, not secure implementations.** Not constant-time, not reviewed, simplified tweaks, and several demos
> deliberately use tiny message digests (24 or 32 bits) so that attacks finish in seconds. Never use this code to
> protect anything.

## Question

Where do the sizes of post-quantum hash-based signatures (about 2.4-3.1 KB for Ethereum's leanSig, against 96 bytes for
BLS) come from, why must such a key never sign twice at the same position, and why can these signatures not be
aggregated the way BLS signatures are?

## Model

Everything is built from one primitive: SHA-256 (Python `hashlib`), truncated to n = 32 bytes. A global counter counts
every hash call, so costs are reported in hash evaluations as well as Python wall-clock time.

| File | What it implements |
|---|---|
| `common.py` | counted hash `H`, PRF (secrets derived from a 32-byte seed), hash chains with position "tweaks", table/tee helpers |
| `lamport.py` | Lamport one-time signature (256-bit digest, 2 x 256 secrets); key-reuse forgery |
| `wots.py` | Winternitz OTS with classic checksum, w = 2, 4, 8; forgery without checksum |
| `target_sum.py` | Target-sum Winternitz: no checksum chains, salt retried until digits sum to T |
| `xmss.py` | Merkle tree of 2^h WOTS keys (XMSS-like); state rollback forgery; key lifetime and key generation cost |
| `compare.py` | size table (toy / reference / real leanSig) and the 1,000-signature aggregation comparison |
| `selftest.py` | all self-tests |

Left out or simplified: no public seed or bitmasks (RFC 8391 XMSS has them); tweaks are simple prefixes; the XMSS signer
keeps the whole tree in memory (real signers use tree traversal or a top/bottom split); SHA-256 instead of Poseidon or
Keccak; message digests are SHA-256 of the raw message (real schemes hash in randomness, the public key and the index);
target-sum digits are uniform (see the leanSig note in Results 5). Digits are taken from the digest most significant
first. Every random choice is derived from `--seed` (default 1); hash counts and all forgery results are deterministic,
wall-clock times are not.

## How to run

From `experiments/hash-sigs/` (Python 3.13, standard library only; works in PowerShell and Git Bash):

```
python selftest.py          # all self-tests                          (0.8 s)
python lamport.py           # Lamport sizes and key-reuse forgery      (0.7 s)
python wots.py              # WOTS costs and checksum forgery          (0.7 s)
python target_sum.py        # target-sum retries and constant verify   (4.1 s)
python xmss.py              # XMSS sizes, rollback, lifetime, keygen   (75 s; --quick: 3.9 s, timing up to h = 12)
python compare.py           # size comparison and 1,000-signature demo (1.6 s)
```

Every script also accepts `--seed N`; each module accepts `--selftest`. Output is printed and saved to
`results/<name>.txt` (`xmss --quick` writes `results/xmss_quick.txt`). Run times above were measured on the authoring
laptop (Windows 11, Python 3.13.15).

Self-test output (`results/selftest.txt`):

```
lamport selftest: OK
wots selftest: OK
target_sum selftest: OK
xmss selftest: OK
all selftests: OK
```

The self-tests check: round trips for every scheme; wrong message, wrong key index, tampered chain value, tampered salt
and tampered authentication path are rejected; one Lamport signature does not allow a forgery but two do (toy digest);
the WOTS forgery works without checksum and fails with it (w = 4, 8); the target-sum forgery finds dominating digits but
none with the right sum; XMSS indices advance, exhaustion is detected, and a rollback forgery verifies; the reference
values and the leanSig size breakdowns add up.

## Results

### 1. Lamport (`python lamport.py`)

```
Lamport sizes and hash calls (sign = 1 hash for the digest, it only reveals stored secrets; keygen includes 512 PRF calls)
                        scheme  sig B  pk B (all hashes)  pk B (hashed)  keygen H  sign H  verify H
------------------------------  -----  -----------------  -------------  --------  ------  --------
Lamport (256-bit digest, n=32)   8192              16384             32      1024       1       257

Key reuse, full 256-bit digest: attacker tries messages until the digest fits (cap 2097152 tries)
sigs seen  both known  fixed bits f  P(random msg forgeable)    tries  seconds  forgery verifies
---------  ----------  ------------  -----------------------  -------  -------  ----------------
        1           0           256                   2^-256  skipped        -   infeasible here
        2         133           123                   2^-123  skipped        -   infeasible here
        3         193            63                    2^-63  skipped        -   infeasible here
        4         226            30                    2^-30  skipped        -   infeasible here
        5         244            12                    2^-12     8584     0.13               yes
        6         251             5                     2^-5       22     0.00               yes
        7         253             3                     2^-3        5     0.00               yes
        8         255             1                     2^-1        4     0.00               yes

Key reuse, TOY 24-bit digest: two signatures already make forgery practical
sigs seen  both known  fixed bits f  P(random msg forgeable)    tries  seconds  forgery verifies
---------  ----------  ------------  -----------------------  -------  -------  ----------------
        1           0            24                    2^-24  skipped        -   infeasible here
        2           8            16                    2^-16   195070     0.42               yes
        3          19             5                     2^-5       41     0.00               yes
```

A Lamport signature is one 32-byte secret per digest bit: 256 x 32 = 8,192 bytes, and the public key is 512 hashes
(16,384 bytes, or 32 bytes if the verifier receives the hash of them). Each signature reveals one of the two secrets at
every bit position. After two signatures with the same key, the attacker knows both secrets wherever the two digests
differ (133 of 256 positions here); a new message is forgeable if its digest agrees with the victims' on the other
123 positions, probability 2^-123 per try. That is out of reach for this script but not "safe": every further reuse
roughly halves the fixed positions, and after five signatures a forgery on an attacker-chosen text ("pay Mallory 1000
ETH #k") took 8,584 tries and 0.13 s. With a toy 24-bit digest the two-signature forgery is shown in code
(195,070 tries, expected about 2^16 = 65,536; the number of tries is random).

### 2. Winternitz with checksum (`python wots.py`)

```
WOTS with checksum, 256-bit digest, n = 32 bytes (pk = 32 B hash of chain ends); sign/verify = mean of 50 messages
w  base  len1  len2  chains L  sig B  keygen H  sign H  verify H  keygen ms  sign ms  verify ms
-  ----  ----  ----  --------  -----  --------  ------  --------  ---------  -------  ---------
2     4   128     5       133   4256       533     330       205        0.5     0.29       0.18
4    16    64     3        67   2144      1073     559       516        0.7     0.38       0.36
8   256    32     2        34   1088      8705    4140      4566        5.2     2.50       2.72

Forgery from ONE signature, TOY 32-bit digest: without checksum vs with checksum
w  chains (no cs)  P(forge)/try  tries  forgery verifies  chains (cs)  cs chains needing backward step  forgery verifies (cs)
-  --------------  ------------  -----  ----------------  -----------  -------------------------------  ---------------------
2              16      2.57e-05  84909               yes           19                                2                     no
4               8      7.93e-04   1460               yes           10                                1                     no
8               4      1.82e-02     28               yes            6                                1                     no
```

Signature size is (number of chains) x 32 bytes: 256/w message chains plus a few checksum chains, so going from w = 2
to w = 8 shrinks the signature four-fold (4,256 to 1,088 bytes) while key generation grows from 533 to 8,705 hash
calls, because each chain has 2^w - 1 steps. Sign and verify together always walk exactly L x (2^w - 1) chain steps;
the "sign H" and "verify H" columns also include L PRF calls (sign) and the digest and public-key hashes (both). The
second table is the reason for the checksum: from one signature an attacker can walk any chain forward, so without a
checksum every message whose digits are all at least the victim's is forgeable (here 28 to 84,909 tries on a 32-bit
toy digest). With the checksum the same attacker message needs 1 or 2 checksum chains walked backward, which means
inverting SHA-256, and the forged signature fails.

### 3. Target-sum Winternitz (`python target_sum.py`)

```
Target sum, w=4 (base 16), v=64 chains, uniform digits: mean sum = 480, max = 960
  T  P(sum=T)  expected tries  measured tries  sigs  ms/sig (encoding only)  sign chain steps  verify chain steps
---  --------  --------------  --------------  ----  ----------------------  ----------------  ------------------
480  1.08e-02              93             102   100                     0.5               480                 480
500  9.33e-03             107             102   100                     0.5               500                 460
520  6.02e-03             166             194   100                     0.9               520                 440
540  2.89e-03             346             316   100                     1.5               540                 420
560  1.03e-03             970           1,032   100                     5.0               560                 400
580  2.71e-04           3,690           3,661    81                    17.6               580                 380

Target sum at the mean, vs classic WOTS with checksum (n = 32 B)
w  chains v  T (mean)  expected tries  sig B (16 B salt)  classic WOTS sig B  verify chain steps
-  --------  --------  --------------  -----------------  ------------------  ------------------
2       128       192              32               4112                4256                 192
4        64       480              93               2064                2144                 480
8        32      4080            1053               1040                1088                4080

Verification hash calls over 50 messages
                      scheme  verify H min  verify H max  verify H mean  sig B
----------------------------  ------------  ------------  -------------  -----
classic WOTS w=4 (67 chains)           422           587            506   2144
 target-sum w=4, v=64, T=480           482           482            482   2064

Forward-walking forgery against target sum, TOY 32-bit digest (w=4, v=8, T=60)
attacker tries  digits dominate victim  dominate AND sum = T  forged sig verifies
--------------  ----------------------  --------------------  -------------------
        300000                     357                     0                   no
```

The signer retries salts until the 64 digits sum to exactly T; the expected number of tries is 1/P(sum = T), computed
exactly by convolution, and the measured averages agree (102 vs 93, 3,661 vs 3,690). The retries are cheap (one hash
each, under 18 ms per signature even at T = 580) and buy two things. First, no checksum chains: the w = 4 signature
drops from 67 to 64 chains (2,144 to 2,064 bytes including a 16-byte salt). Second, verification costs the same for
every message: 482 hash calls each time, while classic WOTS ranged from 422 to 587 - useful when the verifier is a
SNARK circuit with a fixed budget. Raising T moves work from verifier to signer: every 20 extra units of T save the
verifier 20 chain steps and cost the signer more retries (T = 580: 100 fewer steps than T = 480, 40 times more tries).
The last table shows why no checksum is needed: 357 attacker digests were reachable by walking chains forward, but none
of them had the required sum (any forward step raises the sum), so the forged signature is rejected.

### 4. Merkle tree of one-time keys (`python xmss.py`)

```
Sizes with WOTS w=4, n=32 (signature = 4 B index + WOTS + h*n path)
 h         leaves  WOTS sig B  auth path B  total sig B  pk B
--  -------------  ----------  -----------  -----------  ----
10          1,024        2144          320         2468    32
16         65,536        2144          512         2660    32
20      1,048,576        2144          640         2788    32
32  4,294,967,296        2144         1024         3172    32

State rollback: backup restored -> leaf reused -> forgery (TOY 32-bit digest, h=4, w=4)
reused leaf  attacker tries         forged message  forgery verifies under root
-----------  --------------  ---------------------  ---------------------------
          3              64  attacker (seed 1) #63                          yes

Same situation with the real 256-bit digest: per-message forgery probability <= 2^-40.5 (upper bound, message chains only)

Key lifetime with one signature per slot
 h     signatures  12 s slots  6 s slots  4 s slots  full tree in RAM
--  -------------  ----------  ---------  ---------  ----------------
10          1,024       3.4 h      1.7 h      1.1 h          0.06 MiB
12          4,096      13.7 h      6.8 h      4.6 h          0.25 MiB
16         65,536       9.1 d      4.6 d      3.0 d          4.00 MiB
20      1,048,576     145.6 d     72.8 d     48.5 d         64.00 MiB
24     16,777,216       6.4 y      3.2 y      2.1 y           1.0 GiB
28    268,435,456     102.1 y     51.0 y     34.0 y          16.0 GiB
32  4,294,967,296   1,633.2 y    816.6 y    544.4 y         256.0 GiB

Toy key generation (Python + hashlib SHA-256, WOTS w=4): 0.92 ms per leaf
 h         leaves  hash calls  toy key generation time
--  -------------  ----------  -----------------------
 8            256     274,943        0.19 s (measured)
10          1,024   1,099,775        0.71 s (measured)
12          4,096   4,399,103        2.83 s (measured)
14         16,384  17,596,415       11.34 s (measured)
16         65,536  70,385,663       60.07 s (measured)
20      1,048,576    1.13e+09  16.0 min (extrapolated)
24     16,777,216     1.8e+10     4.3 h (extrapolated)
28    268,435,456    2.88e+11     2.8 d (extrapolated)
32  4,294,967,296    4.61e+12    45.6 d (extrapolated)
```

A many-time signature is a one-time signature plus the h sibling hashes that link its key to the root: 2,144 +
32h + 4 bytes, so a tree for 2^32 signatures costs only 1,024 path bytes more than a single WOTS signature (3,172
bytes). The public key stays 32 bytes. The price is state: the signer must never use a leaf twice. In the rollback demo
the operator copies the key file, signs at leaf 3, restores the copy after a crash and signs a different message at leaf
3 again; with the two one-time signatures the attacker knows every chain at the lower of the two positions and forged a
third message after 64 tries (toy 32-bit digest). With a real 256-bit digest one such reuse gives at most about 2^-40.5
per try for this seed - small for a Python script, but within reach of dedicated hardware. With one signature per slot,
h = 20 lasts 146 days at 12 s slots and 49 days at 4 s slots; h = 32 lasts centuries. Key generation is linear in 2^h
(1,074 hash calls per leaf here): this toy needs 60 s for h = 16 and, extrapolated linearly from the measured per-leaf
time, about 16 minutes for h = 20 and 46 days for h = 32; keeping the whole tree costs 256 GiB at h = 32. Real
implementations are much faster per hash, but the 2^h factor is the same, which is why leanSig splits the tree into a
top and bottom half and why leanXMSS uses two layers of height 16 (notes, section 3.3-3.4). For comparison the notes
quote a Discord benchmark of the 2025 Rust code: 2^10 at 12 s and 2^18 at about 1,800 s for key generation, and
about 2 GiB of secret-key data for 2^32 signatures with the full tree stored (`sources/notes/discord-post-quantum.md`).

### 5. Comparison table (`python compare.py`)

```
1. Toy parameter sets (computed by this code; NOT secure parameter choices)
TOY scheme (SHA-256, n = 32 B, this folder)  signatures per key  sig B                pk B
-------------------------------------------  ------------------  -----  ------------------
             Lamport (256-bit digest, n=32)            one-time   8192  32 (hash of 16384)
           WOTS w=2 + checksum (133 chains)            one-time   4256   32 (hash of 4256)
            WOTS w=4 + checksum (67 chains)            one-time   2144   32 (hash of 2144)
            WOTS w=8 + checksum (34 chains)            one-time   1088   32 (hash of 1088)
  target-sum w=2, v=128, T=192 (+16 B salt)            one-time   4112                  32
   target-sum w=4, v=64, T=480 (+16 B salt)            one-time   2064                  32
  target-sum w=8, v=32, T=4080 (+16 B salt)            one-time   1040                  32
                   XMSS-like h=10, WOTS w=4                2^10   2468                  32
                   XMSS-like h=20, WOTS w=4                2^20   2788                  32
                   XMSS-like h=32, WOTS w=4                2^32   3172                  32
        XMSS-like h=32, target-sum w=4 v=64                2^32   3092                  32

2. Reference values (classical and NIST post-quantum)
   reference scheme  sig B  pk B                                            source                 checked against source
-------------------  -----  ----  ------------------------------------------------  -------------------------------------
    ECDSA secp256k1  64-65    33            SEC 2 curve; Ethereum r,s(,v) encoding                  no (value from brief)
 BLS12-381 (min-pk)     96    48  IETF draft-irtf-cfrg-bls-signature, as in Eth CL                  no (value from brief)
          ML-DSA-44   2420  1312                                 FIPS 204, Table 2                     yes (FIPS 204 PDF)
Falcon-512 (FN-DSA)    666   897      Falcon specification, falcon-sign.info table                 yes (falcon-sign.info)
       SLH-DSA-128s   7856    32                                 FIPS 205, Table 2  NO: PDF fetched, text not extractable

3. Real leanSig parameter sets (copied from the notes; * last-but-one column computed here)
REAL scheme (from sources/notes/pq-signatures-aggregation.md)  lifetime   v  base    T  pk B  sig B  tries if digits uniform*                                                                 size breakdown
-------------------------------------------------------------  --------  --  ----  ---  ----  -----  ------------------------  -----------------------------------------------------------------------------
           leanSig gen-1 (leanSpec PROD, KoalaBear/Poseidon1)      2^32  46     8  200    52   2536                       913                                 path 1,024 + rho 28 + 46 chains 1,472 + 12 SSZ
              leanSig as in registry post (older Dim64 Base8)      2^32  64     8  375    52   3112  2.3e+18 (so not uniform)  1,024 + 28 + 2,048 = 3,100; +12 SSZ offsets? (inferred); T from discord notes
                   leanXMSS gen-2 (Keccak-256, 2 x 16 layers)      2^32  58     -  106    32   2404                         -             4 + 2 x 1,200 (16-byte hashes); 'not the definitive parameter set'
```

Tables 1, 2 and 3 must be kept apart when quoted. Table 1 is this folder's toys (SHA-256, 32-byte values, no claimed
security level). Table 2 holds the reference values; ML-DSA-44 was checked against FIPS 204 Table 2 and Falcon-512
against the table on the Falcon specification site (both fetched 2026-11-18); SLH-DSA-128s could not be checked (the
FIPS 205 PDF was fetched but its text could not be extracted with the standard library); ECDSA and BLS are the values
given in the brief. Table 3 is copied from `sources/notes/pq-signatures-aggregation.md` (sections 3.3-3.5) with the
older 3,112-byte set and its T = 375 from `sources/notes/discord-post-quantum.md`. The real signatures have the same
anatomy as the toys: randomness + v chain values + 32 path hashes (gen-1: 28 + 1,472 + 1,024 + 12 bytes of SSZ
offsets). Our toy h = 32 target-sum tree (3,092 B) is larger than gen-1 (2,536 B) mainly because gen-1 encodes 46 x 3 =
138 bits of message hash into 46 base-8 chains, while our toy encodes a full 256-bit digest into 64 base-16 chains
(18 more chains x 32 B = 576 B; the smaller salt and index fields give back 20 B, hence 556 B in total). The "tries" column is our
own calculation, assuming uniform digits (our reading of gen-1's `Z`, `Q` constants, not checked against the code): about
913 expected tries for gen-1, well below its `MAX_TRIES` = 100,000. For the older T = 375 set uniform digits would need
2.3 x 10^18 tries, so that set must have used a non-uniform ("top of the hypercube") encoding. The 3,100 in the notes
(the "~3,100 bytes" of the call minutes) is the sum of the stated parts; that the extra 12 bytes of 3,112 are SSZ offsets
is our inference.

### 6. Why hash-based signatures do not aggregate (`python compare.py`, table 4)

```
4. Why hash-based signatures do not aggregate: 1000 signers
                    what is sent / checked       bytes on the wire                                   verification                                       basis
------------------------------------------  ----------------------  ---------------------------------------------  ------------------------------------------
1000 toy XMSS sigs (h=10, w=4, one signer)               2,468,000         0.34 s measured (Python; keygen 0.7 s)            every signature sent and checked
     1000 leanSig gen-1 sigs, unaggregated               2,536,000          0.4-0.8 ms each in notes -> 0.4-0.8 s                 arithmetic: 1,000 x 2,536 B
                 1000 BLS sigs, aggregated                     221  ~2 pairings + key additions (~1 ms, estimate)  96 B aggregate + 1-bit-per-signer bitfield
       1000 leanSig gen-1, SNARK aggregate  229-231 KiB + bitfield       proving 2.44-9.93 s; verify n/a in notes               leanBench 2026-06 (notes s.5)
    1,400 leanXMSS gen-2, leanVM aggregate    209.4 KiB + bitfield                 proving 0.885 s; verify 4.5 ms                 leanVM README (notes s.3.8)
```

A hash-based signature is a list of preimages and path hashes for one specific key; there is no algebra that adds two
of them into one, so 1,000 signers mean 1,000 full signatures: 2.47 MB for the toy (measured; one toy signer was used,
the per-signature size and verification cost would be the same with 1,000 signers) and 2.54 MB for leanSig gen-1,
against 221 bytes for a BLS aggregate plus bitfield - about 11,000 times less. The BLS line is arithmetic, and its
"~1 ms" is an estimate quoted in the notes for 10k signers, not a measurement. Ethereum's answer is to prove "these
1,000 signatures verify" with a SNARK: the notes report about 230 KiB for 1,000 gen-1 signatures and 209 KiB for 1,400
leanXMSS signatures, roughly a 10x saving over sending them all, but still about 1,000 times a BLS aggregate and paid
for with seconds of proving time.

## What to try next

1. `lamport.py`: change `[1, 2, 3]` to `[1, 2, 3, 4]` in the 24-bit demo, or use a 16-bit digest: fixed positions halve
   with every extra reused signature, tries fall from tens of thousands to a handful.
2. `wots.py`: add `w = 16` to the cost table (`Params(w=16)`): signature about 18 chains (576 B) but about 1.2 million
   hash calls per key generation - the size/time curve gets very steep.
3. `target_sum.py`: try targets below the mean (e.g. T = 400) - retries rise symmetrically, signing gets cheaper and
   verification more expensive; or set `v = 46`, `w = 3`, `T = 200` to see the gen-1 numbers (913 expected tries).
4. `xmss.py --seed 2` (and 3, 4): the rollback forgery needs a different number of tries for each seed, and so does the 256-bit
   bound; then raise `h` in `rollback_demo` to see that the tree height plays no role in the attack.

## Limits

- Not secure: tiny demo digests, no side-channel care, simplified tweaks, no public seed; security levels are not
  claimed for any toy set.
- Times are Python on one laptop; real code (Rust, AVX, Poseidon or Keccak permutations) is orders of magnitude faster
  per hash. Use hash-call counts, not seconds, when comparing with real schemes. Extrapolated key-generation times are
  linear extrapolations of this toy, not predictions for leanSig.
- Real leanSig hashes in field elements (KoalaBear, Poseidon1) or uses Keccak (leanXMSS gen-2), uses 16- to 32-byte
  values and a different encoding, so its sizes are in Table 3, not derived from our code.
- The aggregation table compares bytes and quoted times only; it does not simulate gossip, subnets or aggregator roles.
  Real attestation traffic is governed by the aggregation topology described in the notes (section 3.9).
- Network effects of the sizes (fragmentation, MTU, upload time at 20 Mbit/s) are not modelled here.

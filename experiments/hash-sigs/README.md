# hash-sigs: hash-based signatures from zero

> **Teaching toys, not secure implementations.** Not constant-time, not reviewed, simplified tweaks, and several demos
> deliberately use tiny message digests (24 or 32 bits) so that attacks finish in seconds. Never use this code to
> protect anything.

## Question

Where do the sizes of post-quantum hash-based signatures (about 1.6-3.1 KB for Ethereum's leanSig and leanXMSS, against
96 bytes for BLS) come from, why must such a key never sign twice at the same position, and why can these signatures not be
aggregated the way BLS signatures are? And how do the stateless schemes (SPHINCS, SPHINCS+, SLH-DSA, leanSPHINCS)
get rid of the state, and what does that cost in bytes and in security as the number of signatures grows?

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
| `compare.py` | size table (toy / reference / real leanSig and leanXMSS) and the 1,000-signature aggregation comparison |
| `sphincs.py` | stateless signatures: birthday bound for random leaves; FORS and its few-time forgery; a SPHINCS-like FORS + hypertree scheme (toy and 128s shape); SLH-DSA size calculator for 25 published sets; security against the number of signatures |
| `selftest.py` | all self-tests |

Left out or simplified: no public seed or bitmasks (RFC 8391 XMSS has them); tweaks are simple prefixes; the XMSS signer
keeps the whole tree in memory (real signers use tree traversal or a top/bottom split); SHA-256 instead of Poseidon or
Keccak; message digests are SHA-256 of the raw message (real schemes hash in randomness, the public key and the index);
target-sum digits are uniform (see the leanSig note in Results 5). Digits are taken from the digest most significant
first. Every random choice is derived from `--seed` (default 1); hash counts and all forgery results are deterministic,
wall-clock times are not. The simplifications of `sphincs.py` against FIPS 205 are listed in Results 7.

## How to run

From `experiments/hash-sigs/` (Python 3.13, standard library only; works in PowerShell and Git Bash):

```
python selftest.py          # all self-tests                          (0.9 s)
python lamport.py           # Lamport sizes and key-reuse forgery      (0.7 s)
python wots.py              # WOTS costs and checksum forgery          (0.7 s)
python target_sum.py        # target-sum retries and constant verify   (4.1 s)
python xmss.py              # XMSS sizes, rollback, lifetime, keygen   (75 s; --quick: 3.9 s, timing up to h = 12)
python compare.py           # size comparison and 1,000-signature demo (1.5 s)
python sphincs.py           # stateless: FORS, hypertree, SLH-DSA sizes (5.6 s; --quick: 2.9 s, no 128s-shape run)
```

Every script also accepts `--seed N`; each module accepts `--selftest`. Output is printed and saved to
`results/<name>.txt` (`xmss --quick` writes `results/xmss_quick.txt`, `sphincs --quick` writes
`results/sphincs_quick.txt`; `results/selftest.txt` is `python selftest.py > results/selftest.txt`). Run times above
were measured on the authoring laptop (Windows 11, Python 3.13.15); `sphincs.py --selftest` alone takes 0.3 s.
`sphincs.py` part 3c starts two worker processes (`concurrent.futures.ProcessPoolExecutor`).

Self-test output (`results/selftest.txt`):

```
lamport selftest: OK
wots selftest: OK
target_sum selftest: OK
xmss selftest: OK
sphincs selftest: OK
all selftests: OK
```

The self-tests check: round trips for every scheme; wrong message, wrong key index, tampered chain value, tampered salt
and tampered authentication path are rejected; one Lamport signature does not allow a forgery but two do (toy digest);
the WOTS forgery works without checksum and fails with it (w = 4, 8); the target-sum forgery finds dominating digits but
none with the right sum; XMSS indices advance, exhaustion is detected, and a rollback forgery verifies; the reference
values and the leanSig size breakdowns add up. For `sphincs.py`: every one of the 25 computed signature sizes and every
published digest length m equals the published value (the test fails otherwise), and FIPS 205's Equation 5.3 for len2
agrees with its Algorithm 1; the three branches of the exact birthday computation agree where they overlap; FORS round
trip, tampering and the few-time forgery; the SPHINCS-like scheme round-trips, is deterministic, rejects a changed
message, a shortened signature and bit flips, and its key generation, signing and verification hash counts equal the
formulas; the log-space security sum equals a direct floating-point sum on a small case, reproduces the SPHINCS+ v3.1
example (2^-256.01), the note's 133.7 and 128.6 bits, and SPHINCS+ Table 3's bitsec values (rounded down, linear
approximation, see Results 7); and `compare.py`'s SLH-DSA-128s entry equals the size computed by `sphincs.py`.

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
top and bottom half and why the leanXMSS draft of November 2026 used two layers of height 16 (notes, section 3.3-3.4).
Since 5 December 2026 (leanVM commit `2af6d8f4`) leanXMSS is one tree of height 32 and pays the 2^h factor once, when
the key is made: its specification counts 233 x 2^32 + 1, about 2^39.9, Keccak permutations ("62 minutes at 2^28
permutations per second") and lets the signer keep only the upper levels of the tree
(`sources/notes/update-2026-12-leanxmss.md`). For comparison the notes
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
   reference scheme  sig B  pk B                                            source           checked against source
-------------------  -----  ----  ------------------------------------------------  -------------------------------
    ECDSA secp256k1  64-65    33            SEC 2 curve; Ethereum r,s(,v) encoding            no (value from brief)
 BLS12-381 (min-pk)     96    48  IETF draft-irtf-cfrg-bls-signature, as in Eth CL            no (value from brief)
          ML-DSA-44   2420  1312                                 FIPS 204, Table 2               yes (FIPS 204 PDF)
Falcon-512 (FN-DSA)    666   897      Falcon specification, falcon-sign.info table           yes (falcon-sign.info)
       SLH-DSA-128s   7856    32                                 FIPS 205, Table 2  yes (FIPS 205 text, 2026-12-02)

3. Real leanSig and leanXMSS parameter sets (copied from the notes; one-tree leanXMSS: leanVM doc/lean_xmss/main.tex 2af6d8f4 (2026-12-05); * and ** computed here)
             REAL scheme (from the notes in sources/notes/)  lifetime   v  base    T  pk B  sig B  tries if digits uniform*  verify Keccak-f**                                                                 size breakdown
-----------------------------------------------------------  --------  --  ----  ---  ----  -----  ------------------------  -----------------  -----------------------------------------------------------------------------
         leanSig gen-1 (leanSpec PROD, KoalaBear/Poseidon1)      2^32  46     8  200    52   2536                       913                  -                                 path 1,024 + rho 28 + 46 chains 1,472 + 12 SSZ
            leanSig as in registry post (older Dim64 Base8)      2^32  64     8  375    52   3112  2.3e+18 (so not uniform)                  -  1,024 + 28 + 2,048 = 3,100; +12 SSZ offsets? (inferred); T from discord notes
 leanXMSS gen-2, Nov 2026 draft (Keccak-256, 2 x 16 layers)      2^32  58     -  106    32   2404                         -                186                         4 + 2 x 1,200 (16-byte hashes); replaced on 2026-12-05
leanXMSS gen-2, 5 Dec 2026 (Keccak-256, one tree of h = 32)      2^32  64     4  133    32   1556                   139,942                100    4 + rho 16 + 64 chains 1,024 + path 512; 'not the definitive parameter set'
```

Tables 1, 2 and 3 must be kept apart when quoted. Table 1 is this folder's toys (SHA-256, 32-byte values, no claimed
security level). Table 2 holds the reference values; ML-DSA-44 was checked against FIPS 204 Table 2 and Falcon-512
against the table on the Falcon specification site (both fetched 2026-11-18); SLH-DSA-128s was checked on 2026-12-02
against the text of FIPS 205 Table 2 (`sources/raw/hash-signatures/fips205_slh-dsa_excerpts.txt`), and `sphincs.py`
derives the same 7,856 bytes from the parameters (Results 7, table 4b); ECDSA and BLS are the values given in the brief. Table 3 is copied from `sources/notes/pq-signatures-aggregation.md` (sections 3.3-3.5) with the
older 3,112-byte set and its T = 375 from `sources/notes/discord-post-quantum.md`. Its last two rows are leanXMSS
twice: the two-layer draft of November 2026 (4 + 2 x 16 x (1 + 58 + 16) = 2,404 B) and the one-tree scheme that
replaced it on 5 December 2026 (4 + 16 x (1 + 64 + 32) = 1,556 B), the second from
`sources/notes/update-2026-12-leanxmss.md` and the specification at leanVM commit `2af6d8f4`
(`sources/raw/update-2026-12/leanxmss/leanXMSS_spec_2026-12-07.tex`). The leanVM README still calls the December values
"not the definitive parameter set". The "verify Keccak-f" column is computed by `leanxmss_costs()` from the shape of
each scheme: per layer 1 permutation for the digest, 3v - T chain steps, 8 for the leaf and h for the path, which gives
2 x (1 + 68 + 8 + 16) = 186 for the November draft and 1 + 59 + 8 + 32 = 100 for the one-tree scheme, the two numbers
that the specifications state; `selftest.py` checks both sizes and both costs. The real signatures have the same
anatomy as the toys: randomness + v chain values + 32 path hashes (gen-1: 28 + 1,472 + 1,024 + 12 bytes of SSZ
offsets). Our toy h = 32 target-sum tree (3,092 B) is larger than gen-1 (2,536 B) mainly because gen-1 encodes 46 x 3 =
138 bits of message hash into 46 base-8 chains, while our toy encodes a full 256-bit digest into 64 base-16 chains
(18 more chains x 32 B = 576 B; the smaller salt and index fields give back 20 B, hence 556 B in total). The "tries" column is our
own calculation, assuming uniform digits (our reading of gen-1's `Z`, `Q` constants, not checked against the code): about
913 expected tries for gen-1, well below its `MAX_TRIES` = 100,000. For the older T = 375 set uniform digits would need
2.3 x 10^18 tries, so that set must have used a non-uniform ("top of the hypercube") encoding. For the one-tree
leanXMSS (64 digits of base 4, sum 133) the same calculation gives 139,942 tries, about 2^17.1, which is the number in
its specification; the November row has no value because its codewords also needed six zero digits, so the formula
for uniform digits does not apply (its specification gave about 2^20). The 3,100 in the notes
(the "~3,100 bytes" of the call minutes) is the sum of the stated parts; that the extra 12 bytes of 3,112 are SSZ offsets
is our inference.

### 6. Why hash-based signatures do not aggregate (`python compare.py`, table 4)

```
4. Why hash-based signatures do not aggregate: 1000 signers
                      what is sent / checked       bytes on the wire                                   verification                                       basis
--------------------------------------------  ----------------------  ---------------------------------------------  ------------------------------------------
  1000 toy XMSS sigs (h=10, w=4, one signer)               2,468,000         0.45 s measured (Python; keygen 0.9 s)            every signature sent and checked
       1000 leanSig gen-1 sigs, unaggregated               2,536,000          0.4-0.8 ms each in notes -> 0.4-0.8 s                 arithmetic: 1,000 x 2,536 B
                   1000 BLS sigs, aggregated                     221  ~2 pairings + key additions (~1 ms, estimate)  96 B aggregate + 1-bit-per-signer bitfield
         1000 leanSig gen-1, SNARK aggregate  229-231 KiB + bitfield       proving 2.44-9.93 s; verify n/a in notes               leanBench 2026-06 (notes s.5)
1,400 leanXMSS gen-2 (Nov), leanVM aggregate    203.6 KiB + bitfield                 proving 0.702 s; verify 5.4 ms         leanVM README f9182f4f (2026-11-23)
1,300 leanXMSS gen-2 (Dec), leanVM aggregate    204.4 KiB + bitfield                 proving 0.382 s; verify 5.2 ms         leanVM README b813e679 (2026-12-07)
           500 leanSPHINCS, leanVM aggregate    282.9 KiB + bitfield                 proving 0.723 s; verify 6.2 ms         leanVM README b813e679 (2026-12-07)
```

A hash-based signature is a list of preimages and path hashes for one specific key; there is no algebra that adds two
of them into one, so 1,000 signers mean 1,000 full signatures: 2.47 MB for the toy (measured; one toy signer was used,
the per-signature size and verification cost would be the same with 1,000 signers) and 2.54 MB for leanSig gen-1,
against 221 bytes for a BLS aggregate plus bitfield - about 11,000 times less. The BLS line is arithmetic, and its
"~1 ms" is an estimate quoted in the notes for 10k signers, not a measurement. Ethereum's answer is to prove "these
1,000 signatures verify" with a SNARK: the notes report about 230 KiB for 1,000 gen-1 signatures, and the leanVM README
of 7 December 2026 reports 204.4 KiB for 1,300 one-tree leanXMSS signatures (proved in 0.382 s) and 282.9 KiB for 500
leanSPHINCS signatures (0.723 s). 1,300 signatures of 1,556 B are 2,022,800 B, so the proof is about 9.7 times smaller
than sending them all, but still about 1,000 times a BLS aggregate and paid for with 0.4 to 10 seconds of proving time.
The three leanVM rows are quoted from the README benchmark (M4 Max MacBook Pro, CPU only, experimental prover). The
November row (1,400 two-layer leanXMSS signatures, 203.6 KiB, 0.702 s) is the README as last changed by leanVM commit
`f9182f4f` "benchmarks" (2026-11-23 22:27 -0500); before `f9182f4f` the README gave 209.4 KiB, 0.885 s and 4.522 ms
for leanXMSS and 294.1 KiB, 0.986 s and 5.341 ms for leanSPHINCS. The two December rows are the README at `b813e679`
(2026-12-07), read with `git show b813e679:README.md`; its times come from commit `25c1c68b` "benchmarks: 1,300
signatures on the one-tree leanXMSS" and its proof sizes from `efe5a080` (both 2026-12-05). The README's rate rose from
1,994.397 to 3,399.74 signatures per second, a factor of 1.70, on the same machine. 500 leanSPHINCS signatures
(7,740 B each) would be 3.9 MB unaggregated, so the leanSPHINCS proof is about 13x smaller.

### 7. Stateless signatures: FORS, a hypertree and the sizes of SLH-DSA (`python sphincs.py`)

`sphincs.py` has five parts. Parts 1, 2 and 5 are arithmetic and simulation; part 3 runs a small SPHINCS-like scheme
(toy shape, and the shape of SLH-DSA-128s); part 4 is a size calculator checked against published sizes. The full
output is `results/sphincs.txt` (with `--quick`: `results/sphincs_quick.txt`, the same tables without the 128s-shape
run, with 1,000 instead of 4,000 simulation runs in 1c and fewer forgery runs in rows q = 1 and 2 of 2b). Between runs
with the same options only the wall-clock columns change.

**Simplifications against FIPS 205.** The scheme in part 3 has the structure of SLH-DSA (R, FORS, d layers of XMSS
trees over WOTS keys, FORS instance selected by H_msg) but is not FIPS 205:

- One primitive for every function: SHA-256 (hashlib) truncated to n bytes. FIPS 205 instantiates F, H, T_l, PRF,
  PRF_msg and H_msg separately, with SHAKE256 or with SHA-256 (SHA-512 for H, T_l, H_msg, PRF_msg at categories 3
  and 5), MGF1 and HMAC; none of those constructions is reproduced, so there are no known-answer tests.
- Simplified addresses, no tweakable-hash details: every tree and chain hash starts with a 22-byte address laid out like
  FIPS 205's compressed ADRSc (layer 1 B, tree 8 B, type 1 B, key pair 4 B, chain/height 4 B, hash/index 4 B, the same
  seven type numbers), but there is no PK.seed and no zero-padding block in any hash, so the toy has no protection
  against multi-key (multi-target) attacks.
- WOTS: len1 and len2 as in FIPS 205 (lg_w = 4, len = 35 for n = 16), digits most significant first, but the checksum
  is not shifted left as in line 6 of FIPS 205's wots_sign, and the public key is one hash of all chain ends.
- Keys: the private key is one 32-byte seed and SK.prf is a hash of it (FIPS 205: SK.seed, SK.prf, PK.seed are
  independent random n-byte values, private key 4n bytes); the public key is the n-byte root only (FIPS 205: PK.seed ||
  PK.root, 2n bytes).
- Signing is deterministic only (FIPS 205's default is hedged); no context string, no pre-hash (HashSLH-DSA) variant.
- H_msg: SHA-256 of (counter, R, root, message), and exactly k*a + h bits are used for the FORS indices, the tree index
  and the leaf index (FIPS 205 takes whole bytes, m = ceil(ka/8) + ceil((h-h')/8) + ceil(h'/8)).
- Hash counts are exact for this code. FIPS 205 builds the same trees, so its key-generation count is identical
  (287,743 calls for the 128s shape); its signing count differs by a few calls (it builds 2^h' - 1 WOTS keys per layer
  and walks the signing key's chains in wots_sign and wots_pkFromSig; this code builds all 2^h' keys and collects the
  signature on the way, and spends one extra call deriving SK.prf). Calls are not SHA-256 compressions (one T_len call
  over 35 x 16 bytes is several compressions).

```
sphincs.py --seed 1 (TEACHING TOY: SHA-256 only, simplified addresses)

1a. Random leaf, no state: P(two of q signatures use the same leaf)
    exact 1 - prod_{i<q}(1 - i/2^h); '1-2^-x': no reuse has chance 2^-x
   q        h=20        h=32         h=64     h=128     h=256
----  ----------  ----------  -----------  --------  --------
2^10       0.393     2^-13.0      2^-45.0  2^-109.0  2^-237.0
2^16   1-2^-3018       0.393      2^-33.0   2^-97.0  2^-225.0
2^20  1-2^-1.5e6    1-2^-185      2^-25.0   2^-89.0  2^-217.0
2^24     1 (q>N)  1-2^-4.7e4      2^-17.0   2^-81.0  2^-209.0
2^30     1 (q>N)  1-2^-2.1e8        0.031   2^-69.0  2^-197.0
2^32     1 (q>N)  1-2^-6.2e9        0.393   2^-65.0  2^-193.0
2^40     1 (q>N)     1 (q>N)   1-2^-4.7e4   2^-49.0  2^-177.0
2^50     1 (q>N)     1 (q>N)  1-2^-5.0e10   2^-29.0  2^-157.0
2^64     1 (q>N)     1 (q>N)  1-2^-2.7e19     0.393  2^-129.0

1b. Exact value against the two usual approximations (N = 2^h)
  h     q        exact  1-exp(-q(q-1)/2N)    q(q-1)/2N
---  ----  -----------  -----------------  -----------
 20   2^8    0.0306509          0.0306484    0.0311279
 20  2^10     0.393272           0.393173     0.499512
 20  2^11     0.864709           0.864532      1.99902
 20  2^12     0.999667           0.999664      7.99805
 32  2^16     0.393466           0.393465     0.499992
 32  2^17     0.864665           0.864663      1.99998
 64  2^32     0.393469           0.393469          0.5
128  2^50  1.86265e-09        1.86265e-09  1.86265e-09

1c. Simulation: random leaves of a TOY tree of 2^10 leaves, 4000 runs per q
 q  runs  measured share  exact P  (meas-P)/sigma
--  ----  --------------  -------  --------------
 8  4000          0.0300   0.0270            +1.2
16  4000          0.1168   0.1111            +1.1
24  4000          0.2308   0.2379            -1.1
32  4000          0.3728   0.3870            -1.9
40  4000          0.5308   0.5378            -0.9
48  4000          0.6770   0.6734            +0.5
64  4000          0.8722   0.8661            +1.1
80  4000          0.9543   0.9580            -1.2
```

**Part 1.** A stateless signer that picks a random leaf of a tree of 2^h one-time keys reuses a leaf with the birthday
probability, computed here from the exact product 1 - prod_{i<q}(1 - i/2^h) (no approximation; three exact evaluation
methods, see the code). A tree of 2^20 leaves reuses a leaf with probability 0.393 after only 2^10 signatures; h = 64
gives 0.031 at 2^30 signatures and 0.393 at 2^32. Keeping the reuse probability negligible (2^-129) for 2^64
signatures needs h = 256: a random-leaf tree must be about twice as tall as the security level, which is the
SPHINCS+ v3.1 rationale for a few-time layer. The 2015 SPHINCS paper's "roughly 2^-30" chance of reuse within 2^50
signatures at h = 128 is 2^-29.0 exactly (table 1b, last row, 1.86 x 10^-9). Table 1b also shows that q(q-1)/2N is
only a bound (it passes 1 at q = 2^11 for h = 20), while 1 - exp(-q(q-1)/2N) stays within 0.03% of the exact value. In
the simulation (toy tree of 2^10 leaves, 4,000 runs per q) every measured share is within 2 standard errors of the exact
probability (largest deviation -1.9 sigma at q = 32).

```
2a. FORS cost (n = 16): sig = k(a+1)n; keygen k(3t-1)+1, sign
    D+k(3t-1)+1, verify D+k(a+1)+1 hash calls (t = 2^a, D = 1 digest)
 FORS shape   k   a  sig B     keygen H       sign H  verify H         check
-----------  --  --  -----  -----------  -----------  --------  ------------
        TOY   5   4    400          236          237        27     = formula
       128s  14  12   2912      172,019      172,020       184     = formula
    SHRINCS  10  13   2240      245,751      245,752       142     = formula
leanSPHINCS  24  10   4224       73,705       73,706       266     = formula
     128-24   6  24   2400  301,989,883  301,989,884       152  formula only

2b. Few-time: forging after q signatures by ONE FORS key, TOY k=5, a=4
    formula (1-(1-2^-a)^q)^k; 'seen': mean over runs of prod(revealed/t);
    expected tries = mean of 1/(that product); tries and runs averaged
 q  runs  P/try formula  P/try seen  expected tries  measured tries  verifies
--  ----  -------------  ----------  --------------  --------------  --------
 1     2        2^-20.0     2^-20.0       1,048,576         261,332       2/2
 2    20        2^-15.2     2^-15.1          37,683          24,720     20/20
 3    20        2^-12.5     2^-12.7           7,309           6,256     20/20
 4    20        2^-10.7     2^-10.6           1,728           1,162     20/20
 6    20         2^-8.2      2^-8.3             357             521     20/20
 8    20         2^-6.6      2^-6.6             109             103     20/20
16    20         2^-3.2      2^-3.3              11              10     20/20

2c. Same formula for real shapes: bits = -log2 P/try after g uses of one key
 FORS shape   a   k    g=1    g=2    g=4    g=8   g=16   g=32   g=64
-----------  --  --  -----  -----  -----  -----  -----  -----  -----
        TOY   4   5   20.0   15.2   10.7    6.6    3.2    1.0    0.1
       128s  12  14  168.0  154.0  140.0  126.0  112.0   98.1   84.2
     128-24  24   6  144.0  138.0  132.0  126.0  120.0  114.0  108.0
    SHRINCS  13  10  130.0  120.0  110.0  100.0   90.0   80.0   70.1
leanSPHINCS  10  24  240.0  216.0  192.1  168.1  144.3  120.5   97.1
```

**Part 2.** FORS sizes and hash counts follow the formulas exactly: k(a+1)n bytes (2,912 B for the 128s shape, which is
the FORS part of a SLH-DSA-128s signature), key generation and signing k(3t - 1) + 1 calls (the k trees are rebuilt),
verification k(a + 1) + 1 plus the digest. The 128-24 shape (a = 24) is formula only: signing its FORS part alone is
301,989,884 calls, the "302M" of Fluhrer's comment on SP 800-230, which cannot be cached. Table 2b is the few-time
property with TOY parameters (k = 5 trees of 16 leaves, so that forgeries take seconds): after one signature a random
message is forgeable with probability 2^-20 per try, after 2 signatures 2^-15.2, after 16 signatures 2^-3.2 (11 tries expected,
10 measured), and every forgery found verifies. 'P/try seen' (the exact probability for the leaves actually revealed,
averaged over runs) agrees with the formula (1 - (1 - 2^-a)^q)^k within 0.2 bits. The measured number of tries is
random (geometric): the q = 1 row has only 2 runs, and 261,332 tries on average against 1,048,576 expected is a 9%
event; the other rows average 20 runs. Table 2c applies the same formula to real shapes: one 128s FORS key keeps 112
bits after 16 uses and 84 bits after 64; each doubling of the uses costs about k bits, so few tall trees (128-24:
k = 6) degrade slowly and many short trees (leanSPHINCS: k = 24) quickly, from a higher start.

```
3a. Signature layout.  toy: n=16 d=3 h'=4 (h=12) a=6 k=8 lg_w=4 len=35;
    128s shape: n=16 d=7 h'=9 (h=63) a=12 k=14 lg_w=4 len=35
                             part  formula  toy B  128s shape B
---------------------------------  -------  -----  ------------
                   R (randomiser)        n     16            16
FORS: k x (secret + a path nodes)  k(a+1)n    896         2,912
   hypertree: d x len WOTS values  d len n  1,680         3,920
     hypertree: d x h' path nodes      h n    192         1,008
                  signature total           2,784         7,856
 public key (root only; FIPS: 2n)        n     16            16
 private key (one seed; FIPS: 4n)       32     32            32

3b. Hash calls of this code against the formulas (one message)
    keygen = T = 2^h'(len w + 1) + 2^h' - 1 (one XMSS tree)
    sign   = 2 + D + k(3t - 1) + 1 + d T   (R, digest, FORS, d trees)
    verify = D + k(a+1) + 1 + d(len(w-1) + 1 + h') - S
    (S = sum of the signed WOTS digits, read from the signature)
     shape  operation  measured H    formula  equal  seconds
----------  ---------  ----------  ---------  -----  -------
       toy     keygen       8,991      8,991    yes     0.01
       toy       sign      28,505     28,505    yes     0.02
       toy     verify         838        838    yes    0.001
128s shape     keygen     287,743    287,743    yes     0.18
128s shape       sign   2,186,223  2,186,223    yes     1.42
128s shape     verify       2,159      2,159    yes    0.002

toy: verify worst case 1,648 (S = 0); this message: S = 810
128s shape: verify worst case 3,929 (S = 0); this message: S = 1770

3c. Two separate OS processes, same seed, no state, no coordination (toy)
process             message  FORS (tree, leaf)  sig B  SHA-256(sig)  verifies
-------  ------------------  -----------------  -----  ------------  --------
      A     pay Alice 1 ETH           (104, 7)   2784  5136ad2fa1ba       yes
      A  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes
      B       pay Bob 2 ETH            (2, 11)   2784  f66c568c685d       yes
      B  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes

Same public key in A and B, identical signatures on the shared message: yes

3d. Changed message or changed signature
test (toy, message 'pay Alice 1 ETH')  verifies
-------------------------------------  --------
       original message and signature       yes
         message changed (1 -> 2 ETH)        no
                 one bit flipped in R        no
        ... in a FORS secret (tree 0)        no
     ... in a FORS path node (tree 0)        no
        ... in a WOTS value (layer 0)        no
         ... in a path node (layer 0)        no
      ... in the last path node (top)        no
            signature one byte longer        no
          checked against another key        no

3e. Instance reuse in the toy (2^12 FORS instances): reuse is normal,
    FORS absorbs it.  'on a reused one': messages whose instance had
    signed before; 'bits at g' = 2c's formula for the most-used key
messages  instances  on a reused one  expected  max uses g  bits at g
--------  ---------  ---------------  --------  ----------  ---------
      64         63                1       0.5           2       40.1
     256        246               10       7.8           2       40.1
    1024        903              121     117.9           4       32.3
    4096       2601             1495    1506.7           6       27.8
   16384       4019            12365   12363.0          12       20.3
```

**Part 3.** The SPHINCS-like scheme works end to end with no state. With the shape of SLH-DSA-128s (n = 16, d = 7,
h' = 9, a = 12, k = 14, lg_w = 4) its signature is exactly 7,856 bytes, because the layout is the same: 16 B R,
2,912 B FORS, 7 x 35 WOTS values (3,920 B) and 63 path nodes (1,008 B). The measured hash calls equal the formulas:
287,743 for key generation (the top tree only), 2,186,223 for signing (the 14 FORS trees and all 7 trees on the path are
rebuilt) and 2,159 for verifying this message (3,929 in the worst case); in Python that is 0.18 s, 1.42 s and 2 ms on
the authoring laptop. For comparison, the research note's totals from the SPHINCS+ v3.1 Table 1 formulas (about 306k,
2.31M and at most 4,172) count w instead of w - 1 hash steps per chain, and the Blockstream report counts SHA-256
compressions (292,351, 2,218,200 and 2,193 average / 3,893 worst for 128s), a different unit. Table 3c is the point of
the design: two separate Python processes start from the same 32-byte seed, keep nothing and do not talk to each other;
both derive the same public key, both produce valid signatures, and on the same message they produce byte-identical
signatures (same SHA-256 prefix), because R and the FORS instance are functions of the seed and the message. Different
messages land on different FORS instances ((104, 7) and (2, 11)), chosen by H_msg and recomputed by the verifier from
R. Table 3d: a changed message, a bit flip in any part of the signature, an extra byte or another key all fail. Table 3e
shows why FORS is needed: the toy has only 2^12 FORS instances, so reuse is routine (1,495 of 4,096 messages land on an
instance that has signed before; the birthday expectation is 1,506.7), and the most-used instance after 16,384
messages has signed 12 times, leaving 20.3 bits for the toy's k = 8, a = 6 FORS - the real sets avoid this with h = 63
to 68 and larger FORS trees (part 5).

```
4a. Size calculator: sig = n(1 + k(a+1) + h + d len), len = len1 + len2,
    len1 = ceil(8n/lg_w), len2 = floor(log2(len1(w-1))/lg_w) + 1.
    leanSPHINCS: WOTS+C, len = v = 8n/lg_w chains + 4-byte counter per layer;
    SPHINCS-256: HORST, (k(a-6+1) + 2^6 + d len + h + 1)n + ceil(h/8)
                 set   n   h   d   a   k  lgw  len   m   sig B  pub. B   ok
--------------------  --  --  --  --  --  ---  ---  --  ------  ------  ---
   SLH-DSA-SHA2-128s  16  63   7  12  14    4   35  30   7,856   7,856  yes
  SLH-DSA-SHAKE-128s  16  63   7  12  14    4   35  30   7,856   7,856  yes
   SLH-DSA-SHA2-128f  16  66  22   6  33    4   35  34  17,088  17,088  yes
  SLH-DSA-SHAKE-128f  16  66  22   6  33    4   35  34  17,088  17,088  yes
   SLH-DSA-SHA2-192s  24  63   7  14  17    4   51  39  16,224  16,224  yes
  SLH-DSA-SHAKE-192s  24  63   7  14  17    4   51  39  16,224  16,224  yes
   SLH-DSA-SHA2-192f  24  66  22   8  33    4   51  42  35,664  35,664  yes
  SLH-DSA-SHAKE-192f  24  66  22   8  33    4   51  42  35,664  35,664  yes
   SLH-DSA-SHA2-256s  32  64   8  14  22    4   67  47  29,792  29,792  yes
  SLH-DSA-SHAKE-256s  32  64   8  14  22    4   67  47  29,792  29,792  yes
   SLH-DSA-SHA2-256f  32  68  17   9  35    4   67  49  49,856  49,856  yes
  SLH-DSA-SHAKE-256f  32  68  17   9  35    4   67  49  49,856  49,856  yes
 SLH-DSA-SHA2-128-24  16  22   1  24   6    2   68  21   3,856   3,856  yes
SLH-DSA-SHAKE-128-24  16  22   1  24   6    2   68  21   3,856   3,856  yes
 SLH-DSA-SHA2-192-24  24  21   1  25   9    3   67  32   7,752   7,752  yes
SLH-DSA-SHAKE-192-24  24  21   1  25   9    3   67  32   7,752   7,752  yes
 SLH-DSA-SHA2-256-24  32  21   1  25  12    2  133  41  14,944  14,944  yes
SLH-DSA-SHAKE-256-24  32  21   1  25  12    2  133  41  14,944  14,944  yes
  Cisco L1 (comment)  16  28   1  21   6    2   68  20   3,664   3,664  yes
  Cisco L3 (comment)  24  28   1  24   8    3   67  28   7,104   7,104  yes
  Cisco L5 (comment)  32  27   1  24  11    2  133  37  13,952  13,952  yes
SHRINCS = BS cand. 1  16  45   5  13  10    4   35  24   5,776   5,776  yes
 Blockstream cand. 2  16  45   5  16   8    4   35  23   5,712   5,712  yes
         leanSPHINCS  16  26   3  10  24    2   64  34   7,740   7,740  yes
  SPHINCS-256 (2015)  32  60  12  16  32    4   67   -  41,000  41,000  yes

4b. Where the 7,856 bytes of SLH-DSA-SHA2-128s come from (n = 16)
    len1 = ceil(128/4) = 32; len2 = floor(log2(32 x 15)/4) + 1 = 3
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

**Part 4.** One formula, sig = n(1 + k(a+1) + h + d len) with FIPS 205's len1 and len2, reproduces all 12 FIPS 205
sizes and digest lengths m, the six SP 800-230 ipd sets (lg_w = 2 or 3: len = 68, 67, 133), the three alternative sets
in Fluhrer's (Cisco) comment on SP 800-230, the SHRINCS stateless set (= Blockstream candidate 1, 5,776 B plus SHRINCS's
1-byte indicator = 5,777 B) and Blockstream candidate 2 (5,712 B). Two variants need their own formula, both taken from
their sources: leanSPHINCS (WOTS+C: v = 64 chains of 2 bits and a 4-byte counter per layer instead of 68 chains with a
checksum; 16 + 4,224 + 3,084 + 416 = 7,740 B, with m = 34 computed from its unequal layers 8/8/10) and SPHINCS-256 of
2015 (HORST with k = 32 of t = 2^16 and 2^6 top nodes, (k(log t - 6 + 1) + 2^6 + d len + h + 1) n bytes plus an 8-byte
leaf index = 41,000 B; the paper's size formula as extracted lost the symbol l = 67 in "d WOTS signatures (l n bits
each)", restored here). The self-test fails if any computed size differs from the published one. Table 4b is the anatomy
of SLH-DSA-128s: the FORS authentication paths (34%) and the WOTS message chains (46%) are four fifths of the 7,856
bytes; the checksum chains are 4%, the hypertree paths 13%, R 0.2%.

Assumptions in table 4a that an author should keep: for the Cisco sets n is not written in the comment and is taken from
the security level (16/24/32 for L1/L3/L5), and "w=2" / "w=3" there is read as lg_w, the only reading that gives 3,664 B
(lg_w = 1 would give 4,752 B); for Blockstream candidate 2 n = 16 because the report keeps the hash and sub-algorithms of
128s (its tuple (h, d, k, a, w) has no n). Sets left out because the note (and the raw sources it cites) do not give
enough to compute a size exactly: Kudinov-Nick (4,036 / 3,440 / 3,128 B; the parameter tuples are not in the mailing-list
summary and the paper body could not be read), SPHINCS+C (6,304 B; no parameters, a different encoding), leanSPHINCS at
`990b935` (4,276 B; its WOTS-forest few-time layer is described only in words), the PORS+FP tool example (3,492 B;
forced pruning gives a variable-size authentication set), Gravity-SPHINCS (about 30 KB) and the BPORS papers
(percentages only).

```
5a. SLH-DSA-128s (h=63, a=12, k=14, n=16), stated limit 2^64.
    bits = -log2 sum_g (1-(1-1/t)^g)^k C(q,g) (1-2^-h)^(q-g) 2^-hg;
    '+2^-8n' adds the 2^-128 term; quantum = half; main g = the uses
    of the attacked FORS key that carry 90% of the sum
   q  q/2^h   bits  +2^-8n  quantum   main g
----  -----  -----  ------  -------  -------
2^10  2^-53  221.0   128.0    110.5        1
2^20  2^-43  211.0   128.0    105.5        1
2^24  2^-39  207.0   128.0    103.5        1
2^30  2^-33  201.0   128.0    100.5        1
2^40  2^-23  191.0   128.0     95.5        1
2^50  2^-13  180.0   128.0     90.0      1-2
2^56   2^-7  168.1   128.0     84.1      2-3
2^60   2^-3  155.5   128.0     77.8      3-6
2^62   2^-1  146.3   128.0     73.1      4-8
2^64    2^1  133.7   128.0     66.9     6-13
2^66    2^3  116.7   116.7     58.4    13-23
2^68    2^5   94.8    94.8     47.4    35-54
2^70    2^7   69.4    69.4     34.7  123-160
2^72    2^9   43.0    43.0     21.5  488-562

5b. SP 800-230 ipd SLH-DSA-*-128-24 (h=22, a=24, k=6, n=16), limit 2^24
   q  q/2^h   bits  +2^-8n  quantum         main g
----  -----  -----  ------  -------  -------------
2^10  2^-12  156.0   128.0     78.0              1
2^16   2^-6  149.4   128.0     74.7            1-2
2^20   2^-2  142.1   128.0     71.0            1-4
2^22    2^0  136.3   128.0     68.2            2-7
2^24    2^2  128.6   127.3     64.3           5-12
2^25    2^3  124.0   123.9     62.0           8-18
2^26    2^4  118.9   118.9     59.4          15-28
2^27    2^5  113.4   113.4     56.7          29-47
2^28    2^6  107.7   107.7     53.8          57-83
2^30    2^8   95.9    95.9     48.0        236-289
2^32   2^10   84.0    84.0     42.0       978-1083
2^36   2^14   60.0    60.0     30.0    16180-16601
2^40   2^18   36.1    36.1     18.0  261308-262992

5c. 'Overuse': log2 of the q at which the bits fall to a level
     set  level  log2 q (ours)  Fluhrer   diff
--------  -----  -------------  -------  -----
  128-24    112          27.25    27.25  -0.00
Cisco L1    112          29.68    29.68  +0.00
  192-24    128          31.77    31.77  +0.00
Cisco L3    128          35.98    35.98  +0.00
  256-24    192          29.98    29.98  +0.00
Cisco L5    192          33.47    33.47  -0.00

5d. Note Section 3.2 table recomputed (exact binomial, log space).
    '*' = differs from the note; n/c = not computed (q/2^h > 2^22)
    set (h, a, k)   2^20   2^24   2^30   2^40   2^60   2^64   2^68   2^72
-----------------  -----  -----  -----  -----  -----  -----  -----  -----
             128s  211.0  207.0  201.0  191.0  155.5  133.7   94.8   43.0
             128f  244.0  240.0  233.9  218.3  158.6  131.4   86.2   18.8
             192s  281.0  277.0  271.0  261.0  219.2  193.9  148.2   85.0
             256s  352.0  348.0  342.0  331.8  282.6  256.0  207.3  131.0
 SP800-230 128-24  142.1  128.6   95.9   36.1    n/c    n/c    n/c    n/c
SHRINCS stateless  155.0  151.0  145.0  130.2    0.3    0.0    n/c    n/c
 leanSPHINCS FORS  219.6  197.7  129.8    0.0    n/c    n/c    n/c    n/c

5e. Note Section 3.2 single-key table recomputed ('*' = differs)
 single FORS key    g=1    g=2    g=4    g=8   g=16   g=32   g=64
----------------  -----  -----  -----  -----  -----  -----  -----
       128s FORS  168.0  154.0  140.0  126.0  112.0   98.1   84.2
     128-24 FORS  144.0  138.0  132.0  126.0  120.0  114.0  108.0
leanSPHINCS FORS  240.0  216.0  192.1  168.1  144.3  120.5   97.1

every value of the two note tables is reproduced (n/c cells excepted)

5f. SPHINCS+ v3.1 Table 3 'bitsec' at q = 2^64, three conventions
    'linear': 1-(1-1/t)^g replaced by g/t, as the spec suggests
SPHINCS+ set  Table 3  sum only  with 2^-8n  linear, sum
------------  -------  --------  ----------  -----------
        128s      133    133.75      127.97      133.729
        128f      128    131.36      127.87      128.405
        192s      193    193.91      191.66      193.898
        192f      194    195.16      191.85      194.405
        256s      255    256.01      255.00      255.999
        256f      255    255.91      254.96      255.599

Table 3 = 'linear, sum' rounded DOWN, for all six sets: yes
SPHINCS+ v3.1 Section 9 example (t=2^14, k=22, h=64, q=2^64):
  sum = 2^-256.01 (spec: 2^-256.01), main g = 7-13 (spec: 7-13)

5g. Past the stated limit: bits after +x doublings of q (sum only)
        set  limit     +0     +1     +2     +3     +4     +6    +8
-----------  -----  -----  -----  -----  -----  -----  -----  ----
       128s   2^64  133.7  125.9  116.7  106.3   94.8   69.4  43.0
     128-24   2^24  128.6  124.0  118.9  113.4  107.7   95.9  84.0
    SHRINCS   2^40  130.2  127.7  124.8  121.5  117.7  107.9  94.8
leanSPHINCS   2^30  129.8  111.9   92.3   71.7   51.1   15.8   0.6

Total run time 5.7 s (wall clock; hash counts are exact)
```

**Part 5.** The security formula of SPHINCS+ v3.1 Section 9 sums, over the number g of times the attacked FORS key has
signed among q signatures, the chance that a new digest only hits already revealed leaves. It is evaluated with the exact
binomial in log space (every term kept as its logarithm and added with log-sum-exp; C(q, g) 2^-hg rewritten as
lambda^g/g! times exact correction terms, so nothing underflows and lgamma(2^72) is never needed). For SLH-DSA-128s the
generic-attack term gives 211 bits at 2^20 signatures, 133.7 at the stated limit 2^64, 94.8 at 2^68 and 43.0 at 2^72:
security degrades smoothly past the limit, and at 2^64 the attacked FORS key has typically signed 6 to 13 times. With
the 2^-128 term of a 16-byte hash added ('+2^-8n') the scheme sits at 128 bits up to 2^64. The SP 800-230 ipd 128-24 set
gives 128.6 bits exactly at its limit 2^24, 113.4 at 2^27, 95.9 at 2^30 and 36.1 at 2^40. Table 5g puts the sets side
by side, counted in doublings past each stated limit: 128-24 loses 5 to 6 bits per doubling (107.7 bits after four),
SHRINCS about 3 to 7, 128s 8 to 13 (94.8 after four), and only the leanSPHINCS FORS/hypertree term (k = 24 small trees)
collapses, 18 to 21 bits per doubling over the first four (51.1 bits left), 0.6 bits after eight. Table 5c recovers the six "overuse" figures of
Fluhrer's comment on SP 800-230 (log2 q at which 112, 128 or 192 bits remain) to 0.01, so his numbers come from this
same formula. Tables 5d and 5e recompute every value in the research note's Section 3.2 tables; all are reproduced
(integers within 0.5 bit, one-decimal values within 0.1 bit; the note used a Poisson approximation, indistinguishable at
this precision). Cells with q/2^h above 2^22 are not computed (n/c); the note gives 0 for them. Table 5f answers the
question the note left open: SPHINCS+ v3.1 Table 3's "bitsec" (133, 128, 193, 194, 255, 255) is the sum term evaluated
with the spec's own approximation 1 - (1 - 1/t)^g ~ g/t and rounded down, without the 2^-8n term; neither the exact
sum (128f: 131.36, 192f: 195.16, 256s: 256.01) nor the version with 2^-8n (128s: 127.97) matches all six. The quantum
column is the spec's convention (half the bits), not an analysis.

**What part 3 does not show.** Real speed (Python and hashlib; optimised SLH-DSA-128s signs in about 0.21 s with AVX2
per the SPHINCS+ v3.1 benchmarks, and the toy's hash counts, not its seconds, are the comparable quantity); FIPS 205
compliance or interoperability (no known-answer tests, see the simplifications); security of the toy parameters (none
is claimed); and fault or side-channel behaviour - deterministic signing, which makes the two processes agree, is also
what makes fault attacks on stateless signers practical (research note, Section 3.7). The security numbers of part 5
are the generic-attack term of the formula only; they leave out the hash-function terms of the proof and the open
questions about the tight proof (research note, Section 3.7).

## What to try next

1. `lamport.py`: change `[1, 2, 3]` to `[1, 2, 3, 4]` in the 24-bit demo, or use a 16-bit digest: fixed positions halve
   with every extra reused signature, tries fall from tens of thousands to a handful.
2. `wots.py`: add `w = 16` to the cost table (`Params(w=16)`): signature about 18 chains (576 B) but about 1.2 million
   hash calls per key generation - the size/time curve gets very steep.
3. `target_sum.py`: try targets below the mean (e.g. T = 400) - retries rise symmetrically, signing gets cheaper and
   verification more expensive; or set `v = 46`, `w = 3`, `T = 200` to see the gen-1 numbers (913 expected tries).
4. `xmss.py --seed 2` (and 3, 4): the rollback forgery needs a different number of tries for each seed, and so does the 256-bit
   bound; then raise `h` in `rollback_demo` to see that the tree height plays no role in the attack.
5. `sphincs.py`: in part 2 change the toy FORS to `ForsParams(k=10, a=2)` (same 20 bits for one signature): forgeries
   get easy much faster with q, because many small trees fill up quickly; `ForsParams(k=2, a=10)` degrades slowest.
6. `sphincs.py`: add a shape such as `SpxParams("lean-like", n=16, d=3, hp=8, a=10, k=24, lg_w=2)` to `shapes` in part 3:
   7,888 B (leanSPHINCS's layout with WOTS+ checksums instead of WOTS+C and three equal layers), 70,143 calls for key
   generation and 284,138 for signing, about ten times the toy; key generation grows with 2^h', signing with d x 2^h'
   plus k x 2^a, size with d x len.
7. `sphincs.py`: call `security_bits(2**q, h, a, k)` for your own (h, a, k) and look for the q where it drops below 128:
   raising h by 1 doubles the number of FORS instances and roughly doubles the safe q, at n bytes per signature.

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
- `sphincs.py`: the SPHINCS-like scheme is not FIPS 205 (simplifications in Results 7) and not interoperable with it;
  its toy shape claims no security, and its 128s shape reproduces sizes and hash-call structure, not SLH-DSA's security
  (no PK.seed, so multi-target attacks are not prevented). The security figures of part 5 are the generic-attack term of
  the SPHINCS+ v3.1 formula for an ideal hash; they do not cover hash-function weaknesses, the proof issues discussed
  in the research note (Section 3.7), faults or side channels. The size table copies published parameters; where n or
  the meaning of "w" had to be read from context (Cisco and Blockstream candidate 2 rows) this is stated in Results 7.

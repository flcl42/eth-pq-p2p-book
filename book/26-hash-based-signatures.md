# Chapter 26. Hash-based signatures, from zero to leanSig

> **In one paragraph.** A quantum computer that runs Shor's algorithm recovers a BLS secret key from its public key,
> so the 96-byte signatures that carry Ethereum's consensus today will have to go. The replacement that Ethereum has
> chosen trusts nothing but a hash function. This chapter builds that replacement from zero: Lamport signatures,
> Winternitz hash chains and their checksum, target-sum encodings, and the Merkle tree of one-time keys called XMSS.
> At each step we count the bytes, so that you can derive the 2,404-byte leanXMSS signature and the 2,536-byte leanSig
> signature yourself. We then look at the price that no byte count shows: the key has state, and a validator that
> loses track of it loses its key. Chapter 27 shows how thousands of these signatures become one proof.

**You need:** Chapters 2, 21 and 25.  **You will meet again:** Chapters 27, 28, 29, 31, 34 and 35.

## 26.1 The problem: a signature that only trusts a hash

Alice runs the home node in Lisbon from Chapter 1. Once in every 32 slots her validator signs an attestation with its
BLS key. The signature is 96 bytes, the public key is 48 bytes, and an aggregator can add thousands of such
signatures into one 96-byte point (Chapter 21). This works because BLS signatures are points on an elliptic curve,
and points can be added.

Chapter 25 explained why this ends. A large quantum computer running Shor's algorithm computes discrete logarithms on
elliptic curves. Mallory, with such a machine, reads Alice's 48-byte public key from the beacon state, recovers her
secret key, and signs anything in her name. Every validator public key is public, so every validator is exposed at
once.

What survives? Hash functions. The best known quantum attack on a hash function is Grover's search, which reduces
the work of finding a preimage from about 2^n to about 2^(n/2) evaluations for an n-bit output (Chapter 25). A hash
function with a large enough output stays secure. So the question of this chapter is:

> Can we build a digital signature whose security rests only on a hash function? How large is it, how fast is it,
> and what does it demand from the validator who uses it?

The answer is yes, and the basic construction is a textbook one. But the price is high in two currencies. The
first is bytes: the signatures that Ethereum's researchers have specified are between about 1.2 and 3.1 KB,
depending on the parameter set, against 96 bytes for BLS. The second is **state**: the most compact
hash-based signatures may sign only once with each piece of their key, so the signer must remember what it has
already signed. Both prices shape the network chapters that follow.

We build the scheme in five steps. Each step repairs a defect of the previous one, and at each step we count where
the bytes of the signature come from.

```text
 26.2 Lamport              one bit per secret; 8,192 B; one message per key
   |  repair: sign several bits per secret
 26.3 Winternitz+checksum  hash chains; 2,144 B; still one message per key
   |  repair: drop the checksum chains, make verification cost constant
 26.4 Target-sum encoding  codewords with a fixed digit sum
   |  repair: many messages under one public key
 26.5 Merkle tree (XMSS)   2^h one-time keys under one 32-byte root
   |  repair: tie the leaf to the slot; split the tree
 26.6-26.8 generalised XMSS: leanSig (2,536 B), leanXMSS (2,404 B)
```

Throughout the chapter we quote the experiment in `experiments/hash-sigs/`. It implements every step in standard
Python with SHA-256 as the only primitive, and it counts every hash call. Its parameter sets are teaching toys, not
secure choices, and the experiment's README says so in its first line.

> **Try it.** From `experiments/hash-sigs/` (Python 3, standard library only): `python lamport.py`, `python wots.py`,
> `python target_sum.py`, `python xmss.py --quick` and `python compare.py`. Each script prints the tables quoted in
> this chapter and saves them under `results/`. Compare hash-call counts, not seconds, with real schemes.

## 26.2 Lamport: one bit, one secret

### 26.2.1 The construction

The simplest hash-based signature is Lamport's scheme. It signs one message, and it is easy to see why it is
secure.

Let H be a hash function with 32-byte outputs, for example SHA-256. To sign messages, Alice first hashes each message
to a 256-bit **digest**. Then:

- **Secret key.** Alice draws 512 random 32-byte strings and arranges them in two rows: s[i][0] and s[i][1] for
  each bit position i = 0 ... 255.
- **Public key.** The hashes of all 512 strings: p[i][b] = H(s[i][b]).
- **Signature.** For each bit position i, Alice reveals the secret selected by bit i of the digest: s[i][d_i].
- **Verification.** Bob hashes each revealed string and compares it with p[i][d_i]. All 256 must match.

```text
digest bits:      1        0        1      ...      0
               +------+ +------+ +------+        +------+
row 0:         | s0,0 | |*s1,0*| | s2,0 |  ...   |*s255,0*|
row 1:         |*s0,1*| | s1,1 | |*s2,1*|  ...   | s255,1 |
               +------+ +------+ +------+        +------+
signature = the starred secrets, one per bit position
```

Forging a signature on a new digest needs, at some bit position, the secret that Alice did not reveal. Mallory knows
only its hash. To get the secret she must invert H, which is exactly what a good hash function prevents.

### 26.2.2 Where the bytes come from

The arithmetic is short:

- signature: 256 bit positions × 32 bytes = **8,192 bytes**;
- public key: 512 hashes × 32 bytes = **16,384 bytes**.

Alice can compress the public key to 32 bytes by publishing only the hash of the 512 values. But then Bob must
rebuild all 512 values to check that hash, so the signature must also carry the 256 public values that the
signature did not open: another 8,192 bytes. Small public keys and small signatures pull against each other. We will
meet this tension again, and the Merkle tree of Section 26.5 is the tool that resolves it.

The experiment reports both forms of the public key (`python lamport.py`):

```text
Lamport (256-bit digest, n=32)          [one output row, shown as two lines]
  sig B  pk B (all hashes)  pk B (hashed)  keygen H  sign H  verify H
   8192              16384             32      1024       1       257
```

Signing costs one hash (the digest); verification costs 257 hashes (256 bit positions plus the digest). Lamport
signatures are cheap to compute and large.

### 26.2.3 Why one message only

Each signature reveals half of the secret key. Two signatures on different digests reveal both secrets at every
position where the two digests differ. A random pair of 256-bit digests differs in about half of the positions. At
those positions Mallory can now choose either bit. She then searches for a message whose digest agrees with Alice's
two digests at the remaining positions.

The experiment runs this attack (`python lamport.py`; the column "P(random msg forgeable)", which equals 2^-f, is
left out here to fit the page):

```text
Key reuse, full 256-bit digest: attacker tries messages until the digest
fits (cap 2097152 tries)
sigs seen  both known  fixed bits f    tries  seconds  forgery verifies
---------  ----------  ------------  -------  -------  ----------------
        1           0           256  skipped        -   infeasible here
        2         133           123  skipped        -   infeasible here
        3         193            63  skipped        -   infeasible here
        4         226            30  skipped        -   infeasible here
        5         244            12     8584     0.13               yes
```

After two signatures, 133 positions are free and 123 are fixed, so a random message is forgeable with probability
2^-123 per try. That is out of reach, but it is no longer 2^-256, and each further signature roughly halves the
fixed positions. After five signatures the script forged a signature on the text "pay Mallory 1000 ETH" in 8,584
tries and 0.13 s. The rule is absolute: **one key, one message**. A key with this rule is a **one-time signature
(OTS)**.

Lamport gives us the two ideas that every later step keeps. Security comes from the one-wayness of the hash: the
signer reveals preimages, the verifier hashes them. And reuse is fatal, because revealed preimages cannot be
hidden again.

## 26.3 Winternitz: hash chains and the checksum

### 26.3.1 Signing several bits with one secret

Lamport spends one 32-byte secret per bit. The **Winternitz one-time signature (WOTS)** spends one secret per
*digit* of several bits. Write the digest in base B instead of base 2. For base B = 16, each digit has 4 bits and
the 256-bit digest becomes 64 digits, each between 0 and 15.

For each digit position i, Alice builds a **hash chain**: a secret start C[i][0], then C[i][j+1] = H(C[i][j]), up to
the end C[i][B-1]. The public key contains the 64 chain ends. To sign digit value x_i, Alice reveals C[i][x_i], the
element at position x_i. Bob hashes it B - 1 - x_i more times and checks that he arrives at the published end.

```text
chain i, base 16:
 C[i][0] -H-> C[i][1] -H-> ... -H-> C[i][x_i] -H-> ... -H-> C[i][15]
 (secret)                          ^ revealed            (public end)
         signer walks x_i steps         verifier walks 15 - x_i steps
```

Each chain costs 32 bytes in the signature, whatever its length. The signature shrinks by the number of bits per
digit; the hashing grows with the length of the chains. This trade between bytes and hash calls is the main dial of
every hash-based signature, and it returns in every parameter set in this chapter.

A note on names. Papers write the Winternitz parameter as w, but some use w for the number of positions in a chain
and others for the number of bits per digit. The experiment uses w for bits per digit (w = 4 means base 16).
leanSpec calls the number of positions `BASE`, and the leanXMSS specification says "chains of 4 positions". In this
chapter we say **base** for the number of positions in a chain and give the bits when it helps.

### 26.3.2 The forward-walking attack

The chain has a weakness that Lamport's scheme did not have. Anyone can hash forward. If Alice reveals C[i][5],
Mallory can compute C[i][6], C[i][7] and so on. So from one signature on digits (x_0, ..., x_63), Mallory can sign any
digest whose every digit is greater than or equal to Alice's digit at the same position.

> **Example.** Take a toy key of 4 chains in base 4 (digits 0 to 3). Alice signs digits (2, 3, 3, 1). Mallory walks
> chain 0 forward once and chain 3 forward twice and obtains a valid signature on (3, 3, 3, 3). She cannot produce
> (2, 3, 3, 0): position 3 would need a step backwards, which means inverting H.

So the plain Winternitz scheme is broken as soon as one signature is seen. The experiment shows how easily, with a
toy 32-bit digest so that the search ends quickly (`python wots.py`; the one table is printed here in two halves,
and "cs" means checksum):

```text
Forgery from ONE signature, TOY 32-bit digest: without checksum vs with
checksum
w  chains (no cs)  P(forge)/try  tries  forgery verifies
-  --------------  ------------  -----  ----------------
2              16      2.57e-05  84909               yes
4               8      7.93e-04   1460               yes
8               4      1.82e-02     28               yes

w  chains (cs)  cs chains needing backward step  forgery verifies (cs)
-  -----------  -------------------------------  ---------------------
2           19                                2                     no
4           10                                1                     no
8            6                                1                     no
```

### 26.3.3 The repair: a checksum

The classic repair adds a **checksum**: a number that goes *down* whenever a message digit goes up. Alice computes

```text
checksum = Σ (B - 1 - x_i)      over all message digits i
```

writes it in base B, and signs its digits with extra chains, exactly like message digits. If Mallory raises any
message digit, the checksum falls, so at least one checksum digit falls, and that chain would need a backward step.
In the table above, the columns on the right show that the same attacker message needed one or two backward steps
in the checksum chains, and the forgery failed every time.

### 26.3.4 Where the bytes come from

For a 256-bit digest and 32-byte chain values:

- base 16: 256 / 4 = 64 message digits. The largest checksum is 64 × 15 = 960, which needs 3 base-16 digits
  (16² = 256 < 961 ≤ 16³). So 67 chains, and the signature is 67 × 32 = **2,144 bytes**.
- base 4: 128 message digits; the largest checksum, 128 × 3 = 384, needs 5 base-4 digits; 133 chains, 4,256 bytes.
- base 256: 32 message digits; the largest checksum, 32 × 255 = 8,160, needs 2 digits; 34 chains, 1,088 bytes.

The experiment computes the same sizes and counts the hashing (`python wots.py`, mean of 50 messages; the three
timing columns in milliseconds are left out here):

```text
w  base  len1  len2  chains L  sig B  keygen H  sign H  verify H
-  ----  ----  ----  --------  -----  --------  ------  --------
2     4   128     5       133   4256       533     330       205
4    16    64     3        67   2144      1073     559       516
8   256    32     2        34   1088      8705    4140      4566
```

From base 4 to base 256 the signature shrinks four times, from 4,256 to 1,088 bytes, while key generation grows from
533 to 8,705 hash calls. Each chain has B - 1 steps, so the cost grows with B while the size falls only with log₂ B.
This is why practical schemes stop at small bases, between 4 and 16.

Note one more property of the classic scheme in the "verify H" column: verification cost depends on the message.
A digest with small digits makes the verifier walk long chains. For a normal computer this does not matter. For a
proof system that must verify thousands of signatures inside a circuit with a fixed budget (Chapter 27), it does.
That is the opening for the next step.

The one-time rule still holds. Two signatures from one Winternitz key reveal, for each chain, the lower of the two
positions, and from there Mallory can walk forward. The same rule will reappear, word for word, in the leanXMSS
specification.

## 26.4 Target-sum encodings: no checksum, constant cost

### 26.4.1 The idea

The checksum exists to stop one thing: a forger who raises digits. There is a second way to stop her. Accept only
digests whose digits add up to one fixed number T, the **target sum**. If a valid digest has sum T, then any digest
that Mallory reaches by walking chains forward has a sum larger than T, so it is not valid.

More precisely: two different digit vectors with the same sum are **incomparable**. Neither is greater than or equal
to the other at every position; each has some digit smaller than the other's. So the chain values revealed for one
codeword never sign another. The leanXMSS specification states it in one line: "Distinct codewords are incomparable,
each having a digit smaller than the other's, so the chain values revealed for one codeword never sign another. This
replaces the Winternitz checksum." A digit vector that satisfies the rule is a **codeword**, and the rule as a whole
is a **target-sum encoding** (the papers call the family **incomparable encodings**; ePrint 2025/055).

But a hash output does not choose its own sum. Most digests miss T. So the signer adds a short random value, the
**randomiser** (called `rho` in leanSpec and ρ in the leanXMSS specification), hashes the message together with it,
and tries again until the digits hit the target. This search is called **grinding**. The randomiser travels in the
signature, so that the verifier can recompute the same digest.

```text
signer:   for c = 0, 1, 2, ...:
              rho = start + c
              digits = encode(H(params, message, rho))
              if sum(digits) == T: break    (expected tries: 1 / P(sum = T))
          reveal chain i at position digits[i], for every i
          signature = rho || chain values

verifier: digits = encode(H(params, message, rho))
          reject unless sum(digits) == T
          walk chain i from digits[i] to its end; compare ends with the key
```

### 26.4.2 What it buys

Three things.

**No checksum chains.** For base 16 and a 256-bit digest, the classic scheme needs 67 chains; target sum needs 64.

**Constant verification cost.** Every valid signature has digit sum T, so the verifier walks exactly
v × (B - 1) - T chain steps, where v is the number of chains. The experiment measured this (`python target_sum.py`):

```text
Verification hash calls over 50 messages
                      scheme  verify H min  verify H max  verify H mean  sig B
----------------------------  ------------  ------------  -------------  -----
classic WOTS w=4 (67 chains)           422           587            506   2144
 target-sum w=4, v=64, T=480           482           482            482   2064
```

The classic verifier needed between 422 and 587 hash calls depending on the message; the target-sum verifier needed
482 every time. When the verifier is a proof system with a fixed budget per signature, a constant cost is worth more
than a low average.

**A dial between signer and verifier.** The signer walks T steps in total, the verifier walks the rest. If T is set
above the mean digit sum, the verifier walks less and the signer grinds more, because high sums are rare. The
experiment shows the dial for 64 chains in base 16 (mean sum 64 × 7.5 = 480). The output is printed here in two
halves; "ms/sig" is the time for the encoding only:

```text
Target sum, w=4 (base 16), v=64 chains, uniform digits: mean sum = 480,
max = 960
  T  P(sum=T)  expected tries  measured tries  sigs  ms/sig
---  --------  --------------  --------------  ----  ------
480  1.08e-02              93             102   100     0.5
500  9.33e-03             107             102   100     0.5
520  6.02e-03             166             194   100     0.9
540  2.89e-03             346             316   100     1.5
560  1.03e-03             970           1,032   100     5.0
580  2.71e-04           3,690           3,661    81    17.6

  T  sign chain steps  verify chain steps
---  ----------------  ------------------
480               480                 480
500               500                 460
520               520                 440
540               540                 420
560               560                 400
580               580                 380
```

Moving T from 480 to 580 saves the verifier 100 chain steps and costs the signer about 40 times more tries. In
Ethereum's setting that is a good trade. A validator signs one message per slot; the aggregator that verifies
signatures inside a proof (Chapter 27) verifies thousands.

The experiment also ran the forward-walking attack against the target-sum scheme: of 300,000 attacker digests, 357
could be reached by walking chains forward, and none of them had the required sum, so no forgery verified.

### 26.4.3 The two Ethereum encodings

Ethereum's two main parameter sets both use target sums. Here is where their numbers come from.

**leanSig in leanSpec** (`PROD_CONFIG` in `leanSpec/src/lean_spec/spec/crypto/xmss/constants.py`): `DIMENSION = 46`
chains, `BASE = 8` (digits 0 to 7), `TARGET_SUM = 200`. The mean sum of 46 uniform digits is 46 × 3.5 = 161, so the
target sits above the mean. The verifier walks 46 × 7 - 200 = **122** chain steps instead of 161. Our convolution
(the same method as the experiment) gives P(sum = 200) ≈ 0.0011, so about 913 expected tries, well below the cap
`MAX_TRIES = 100_000`. The digits come from field elements of the KoalaBear field: each element is split into
`Z = 8` base-8 digits using `Q * BASE^Z == P - 1` with `Q = 127`. The construction rejects the one value P - 1 so that
the digits are exactly uniform; ePrint 2026/016 calls this an **aborting** encoding.

**leanXMSS** (the draft specification in the leanVM repository, November 2026): v = 58 chains of 4 positions
(digits 0 to 3) and T = 106. The digest is 16 bytes, that is 128 bits, or 64 base-4 digits. A codeword needs the last
six digits to be zero and the first 58 to sum to 106. Both conditions cost tries:

- six zero digits: (1/4)^6 = 2^-12;
- sum 106 for 58 uniform digits with mean 58 × 1.5 = 87: our convolution gives about 2^-8.

Together about 2^-20, the value the specification gives: "an encoding takes about 2^20 trials on average, one
permutation each". The verifier walks 3 × 58 - 106 = **68** chain steps. The specification arranges the input so
that each trial is exactly one Keccak permutation: the randomiser is a counter added to a start value, not a fresh
hash.

> **Design decision: target-sum encoding instead of the Winternitz checksum**
>
> - **The question.** How to stop forward-walking forgeries in the one-time signature; chosen for leanSig in
>   2025 and kept in leanXMSS in 2026.
> - **The options.** (a) Classic WOTS with checksum chains (as in RFC 8391 XMSS and SPHINCS+). (b) A target-sum
>   (incomparable) encoding with grinding, with T at the mean. (c) The same with T above the mean.
> - **The choice and the reason.** (c). The encodings come from ePrint 2025/055 (Drake, Khovratovich, Kudinov,
>   Wagner). The registry post (ethresear.ch 25040, June 2026) gives the reason: "a higher target sum means fewer hash
>   evaluations at verification - here, 46 × 7 - 200 = 122 chain hashes in total, versus 161 if the target sat at
>   the mean". Fewer and constant verification hashes make the aggregation proof cheaper, and the aggregation proof
>   is the bottleneck of the whole design (Chapter 27).
> - **If we had chosen differently.** With (a), a base-16 key over a 256-bit digest needs 3 extra chains (96 bytes)
>   and a verifier cost that varies by message (422 to 587 hash calls in the experiment), so a circuit must be sized
>   for the worst case. With (b), signing is cheapest (about 93 tries in the experiment's base-16 set) but the
>   verifier walks the mean. (a) would be better for anyone who must bound signing time strictly: grinding is
>   random, and leanXMSS caps it at 2^32 trials per layer.
> - **Status.** Specified in leanSpec (the KoalaBear/Poseidon parameter set run on the pq-devnets) and in the
>   leanXMSS draft (November 2026).

## 26.5 Many messages: a Merkle tree of one-time keys

### 26.5.1 The problem

We now have a one-time signature of 1-2 KB. A validator on today's beacon chain signs one attestation per 32-slot
epoch of 384 s, about 82,000 per year (31,557,600 s / 384 s), and a lean-consensus validator signs in every 4-second
slot, about 7.9 million times per year. A fresh public key for every
signature is useless: Bob would need to learn each new key from a trusted source, and the state would hold millions
of them.

What we want is one short public key that vouches for many one-time keys.

### 26.5.2 The Merkle tree

A **Merkle tree** hashes a list of values in pairs, then pairs of pairs, up to a single **root** (Chapter 2). Put
2^h one-time public keys at the leaves, each compressed to one hash called the **leaf**, and publish only the root.
The root is the long-term public key, 32 bytes, however large h is.

To sign with leaf number e, Alice makes a one-time signature with key e and attaches the **authentication path**:
the h sibling hashes on the way from leaf e to the root. Bob recomputes the leaf from the one-time signature, hashes
it with the siblings level by level, and compares the result with the root.

```text
                         root  (public key)
                       /      \
                   N(3,0)    [N(3,1)]          <- sibling, in the path
                  /      \
            [N(2,0)]    N(2,1)                 <- sibling, in the path
                        /    \
                    N(1,2)  [N(1,3)]           <- sibling, in the path
                    /    \
              [leaf 4]  leaf 5                 <- sibling, in the path
                          ^
            signing key e = 5, h = 4: the path holds 4 hashes
```

This is the **eXtended Merkle Signature Scheme (XMSS)**, standardised for the Internet in RFC 8391. Its signature is

```text
signature = leaf index e  ||  one-time signature of key e  ||  h path hashes
```

Note that the tree also solves Lamport's tension between small keys and small signatures (Section 26.2.2): the
verifier rebuilds the one leaf it needs from the signature, and the path proves that this leaf belongs to the root.

### 26.5.3 Where the bytes come from

With 32-byte hashes, the path costs 32 × h bytes. With the classic base-16 Winternitz signature of 2,144 bytes and a
4-byte index, the experiment computes (`python xmss.py`):

```text
Sizes with WOTS w=4, n=32 (signature = 4 B index + WOTS + h*n path)
 h         leaves  WOTS sig B  auth path B  total sig B  pk B
--  -------------  ----------  -----------  -----------  ----
10          1,024        2144          320         2468    32
16         65,536        2144          512         2660    32
20      1,048,576        2144          640         2788    32
32  4,294,967,296        2144         1024         3172    32
```

This is the good news of the chapter. Going from one message to four billion messages costs 1,024 bytes of path,
and the public key stays at 32 bytes. With the target-sum one-time signature instead of classic WOTS, the toy h = 32
signature is 3,092 bytes (`python compare.py`). Ethereum's real parameter sets come down to 2,536 and 2,404 bytes,
and Section 26.8 shows exactly how.

### 26.5.4 Tweaks: every hash call is different

Real schemes do not use a bare H. They use a **tweakable hash**: a hash that also takes a public parameter of the key
and a **tweak** (in leanXMSS, an **address**) that names the position of the call: which layer, which tree node,
which chain, which step. In leanXMSS the call is Th(P, A, M) = H(P || A || M), cut to its first 16 bytes, with a
16-byte public parameter P and a 16-byte address A. In leanSpec the tweaks carry a prefix for chain (`0x00`), tree
(`0x01`) and message (`0x02`) hashing.

The purpose is domain separation. The registry post says the tweaks ensure that "different uses of the hash (tree
nodes, chain steps, message hashing) cannot collide across contexts". This matters for the byte count: the public
parameter is part of the public key. In leanSpec it is 5 field elements (20 bytes), in leanXMSS 16 bytes. That is why
the public keys are 52 and 32 bytes rather than the root alone.

### 26.5.5 The new problem: state

Every leaf is a one-time key, so the signer must never use a leaf twice. In generic XMSS the signer keeps a counter,
signs with the next unused leaf, and stores the new counter. The experiment shows what happens when an operator
restores a backup of the key file after a crash (`python xmss.py`, toy 32-bit digest; the title and the last
column header are wrapped or shortened to fit):

```text
State rollback: backup restored -> leaf reused -> forgery
(TOY 32-bit digest, h=4, w=4)
reused leaf  attacker tries         forged message  verifies under root
-----------  --------------  ---------------------  -------------------
          3              64  attacker (seed 1) #63                  yes
```

After the restore the signer signed a different message at leaf 3 again. Mallory, holding both one-time signatures,
knows every chain of leaf 3 at the lower of the two revealed positions, and found a forgeable message after 64 tries.
With a real 256-bit digest the same reuse gave a per-message forgery probability of at most about 2^-40.5 for this
seed: slow for a Python script, but within reach of dedicated hardware.

This defect is why stateful hash-based signatures stayed in niches such as firmware signing. The forum post
ethresear.ch 26003 (September 2026) collects the views of practitioners. One co-author of the IETF guidance on state
management calls the state "such a huge footgun", and another expert reports that even secure hardware finds it hard
to keep a counter against a malicious adversary. The next section shows how Ethereum turns this defect into a rule
that it already enforces.

## 26.6 Synchronized signatures: the slot is the counter

### 26.6.1 The idea

A validator does not sign at random moments. The protocol tells it when to sign: one attestation per epoch on the
beacon chain, one vote per slot in lean consensus. And the protocol already punishes a validator that signs two
different votes for the same slot or target epoch: that is a slashable double vote (Chapter 15).

So the leaf index does not need to be a private counter. It can be computed from the protocol clock. In August 2025,
when the lean-consensus teams discussed which leaf to sign with, a cryptographer of the project put it this way:
"keeping the last index for each validator can be quite expensive ... yes indeed the slot should be the index so that
each validator can deduce the index to sign". The leanVM documentation gives the reason in one sentence: "using each
Ethereum epoch as the nonce, statefulness is no longer an issue when attesting: double signing is already a slashable
offense".

A **synchronized signature** is a many-time signature in which every signature is bound to a position on a clock
that both signer and verifier know, and each position is used once. The papers behind leanSig (ePrint 2025/055) are
built on this model. Two consequences follow at once:

- **The verifier knows the leaf.** In lean consensus the leaf index of a vote is its slot. The aggregation statement
  in leanSpec even keeps the slot outside the proof: "The message and slot stay outside the proof. The verifier
  rederives them from the block body it already trusts." On the beacon chain draft, "Each signature carries its leaf index, and
  verification checks that the message may use it."
- **An honest validator cannot reuse a leaf by accident**, as long as it does not double-vote. Equivocation and leaf
  reuse become the same event.

### 26.6.2 What the rule says exactly

The precise rule is about pairs of a leaf and a message. The leanSig README: "each pair of secret key and epoch must
not be used twice as input to `sign`". The leanXMSS specification: "**A leaf index must never sign two different
messages**: their two codewords would reveal every chain at the smaller of their two positions."

Signing the same message twice at the same leaf is harmless in practice: signing is deterministic, so it returns
the same signature and reveals nothing new. The leanXMSS specification adds that its security theorem "does not cover
it". A validator client should therefore treat a repeated signature as allowed but avoidable.

Compare the failures:

Table 26.1 - What goes wrong with each kind of repeated signing.

| Event | With BLS today | With a synchronized XMSS key |
|---|---|---|
| Two different votes for one target epoch | slashable; the key stays secure | slashable, and the leaf is broken: anyone who saw both signatures may forge at that leaf |
| Same vote signed twice | harmless | harmless (deterministic), outside the security proof |
| Signing for a slot outside the key's prepared window | not applicable | impossible: no valid signature exists |

The second column of the first row needs care. Mallory can forge only at the broken leaf, that is, for that one slot
or epoch. She cannot sign for the next slot, because the next slot uses a different one-time key. But at the broken
leaf she can produce further valid signatures on messages of her choice, so a validator that equivocates once hands
the network a supply of additional equivocations in its name.

### 26.6.3 Several messages per slot

The clock gives one leaf per slot. But a validator may have to sign more than one message in a slot: an attestation
and, if it is the proposer, a block. On the beacon chain there are more duties still: aggregate-and-proof messages,
payload-timeliness votes, builder bids. Each needs its own leaf.

The lean-consensus teams met this problem in August 2025. A client developer noted that "attestation will be
independently aggregated so will need to be independently signed", so the block could not share the vote's leaf.
The interop call #29 recorded the plan: "Short-term: use even/odd XMSS indices; long-term: dual key system with
independent lifetimes". The two Ethereum specifications then chose differently.

**leanSpec: two keys.** Since pq-devnet-4 every validator has two public keys, `attestation_public_key: Bytes52` and
`proposal_public_key: Bytes52`. Each key uses leaf = slot. The test keys in the `leansig-test-keys` repository ship both
key pairs per validator.

**PQ-Gasper (consensus-specs branch `pq`): one key, partitioned leaves.** The beacon-chain draft of November 2026
(Chapter 31) gives each validator one leanXMSS key and splits its 2^32 leaves into ranges:

```text
leaf index (2^32 leaves in total)
0           2^15             2^15+2^29        2^15+2^29+2^30           2^32
|- reserved -|- attestations -|-- builder bids --|-- 8 leaves per slot -->|
   32,768      536,870,912      1,073,741,824     offsets 0..4 in use:
 (exits, the   (one per          (any leaf in      0 proposer
 registration)  target epoch)     the range)       1 aggregate-and-proof
                                                   2 PTC vote
                                                   3 proposer preferences
                                                   4 payload envelope
```

The formulas, from `specs/_features/pq/beacon-chain.md`:

```python
def compute_xmss_attestation_leaf_index(epoch: Epoch) -> Uint64:
    return Uint64(XMSS_RESERVED_LEAVES + epoch)

def compute_xmss_leaf_index(slot: Slot, leaf_offset: Uint64) -> Uint64:
    return Uint64(
        XMSS_RESERVED_LEAVES
        + XMSS_ATTESTATION_LEAVES
        + XMSS_BUILDER_BID_LEAVES
        + slot * XMSS_LEAVES_PER_SLOT
        + leaf_offset
    )
```

with `XMSS_RESERVED_LEAVES = 2**15`, `XMSS_ATTESTATION_LEAVES = 2**29`, `XMSS_BUILDER_BID_LEAVES = 2**30` and
`XMSS_LEAVES_PER_SLOT = 8` (PTC is the payload-timeliness committee of ePBS, Chapter 16). Messages without a natural
position, such as a voluntary exit, use a reserved leaf, and
"The signer MUST use each reserved leaf at most once, for example by allocating them in increasing order": for these
few messages, a counter returns.

How long does this layout last? We do the arithmetic. The per-slot range has
2^32 - 2^30 - 2^29 - 2^15 = 2,684,321,792 leaves, so 2,684,321,792 / 8 = 335,540,224 slots. At 12 s per slot that is
4,026,482,688 s, about 127.6 years counted from the beacon chain's genesis. The attestation range, 2^29 epochs of
384 s, lasts about 6,500 years. The PQ-DC branch signs attestations once per 8-slot round instead of once per epoch,
which makes the same range last about 1,630 years (Chapter 31). None of these limits matters in practice; what the
layout shows is that leaf budgeting is now part of protocol design.

> **Design decision: the leaf index comes from the protocol clock**
>
> - **The question.** How does a validator choose the leaf for each signature, so that no leaf signs two
>   messages? Discussed on Discord in August 2025 for lean consensus, written into the beacon-chain draft in
>   November 2026.
> - **The options.** (a) A private counter, as in generic XMSS, with the last index stored by the signer or in
>   the beacon state. (b) Leaf = slot (or epoch), with separate keys or leaf ranges for different duties.
>   (c) A stateless scheme with no leaves to track (Section 26.10).
> - **The choice and the reason.** (b). The argument, from the August 2025 discussion and the registry post: the
>   protocol already forces a validator to sign at most once per slot or epoch, so the clock is a counter that
>   every honest validator keeps anyway, and "this strict timeline allows us to bypass the significant verification
>   overhead of fully stateless schemes" (ethresear.ch 25040).
> - **If we had chosen differently.** With (a), every signer would need a crash-safe counter that never goes back,
>   and a counter stored in the beacon state would need a state write for every signature: about 24,600 extra
>   updates per slot at today's validator count. Nothing would stop a restored backup from reusing a leaf. With (c),
>   no state at all, but about 3 times larger signatures and about 2.8 times more verification hashing (7,740 bytes
>   and 515 Keccak permutations for leanSPHINCS against 2,404 bytes and 186 for leanXMSS). Option (c) would be
>   better for anyone whose signing is not tied to a clock: that is why accounts use it (Chapter 35).
> - **Status.** Specified: leanSpec (leaf = slot, pq-devnets) and the PQ-Gasper and PQ-DC branches (November 2026).

> **Design decision: two keys or one key with leaf ranges**
>
> - **The question.** A validator must sign several message types in one slot. How do they get distinct leaves?
> - **The options.** (a) Separate keys per duty (leanSpec: attestation key and proposal key). (b) One key whose
>   leaf space is split by message type (PQ-Gasper). (c) Even/odd leaves, the short-term plan of interop call #29.
> - **The choice and the reason.** Lean consensus chose (a) from pq-devnet-4 onwards; the call notes called it the
>   long-term "dual key system with independent lifetimes". The beacon-chain draft chose (b), which needs only one
>   registered key per validator: the registration draft EIP-8483 and the migration plan register one leanXMSS key
>   in place of each BLS key.
> - **If we had chosen differently.** With (a) on the beacon chain, each validator would register two or more 32-byte
>   keys, doubling the key part of the state (about 25 MB more for 786,795 validators) and doubling key
>   generation; but each key's leaves would last longer and a broken attestation leaf would not touch block
>   signing. With (b) in lean consensus, a key of 2^32 leaves would cover fewer slots, but one registration would
>   suffice. With (c), every key loses half of its lifetime, and adding a third duty breaks the scheme.
> - **Status.** (a) Devnet (pq-devnet-4 and pq-devnet-5). (b) Specified in branch `pq` of consensus-specs, under
>   debate together with the whole PQ-Gasper design (Chapter 31).

## 26.7 What statefulness means for a validator

The clock removes the counter, but it does not remove all state, and it adds new duties. This section lists them as
an operator would meet them.

### 26.7.1 The state moves into the slashing-protection database

A validator client today keeps a **slashing-protection database** (standardised by EIP-3076): a record of what it
has signed, so that it never signs a conflicting vote, even after a restart. With synchronized signatures this
database becomes the guard of the key itself. The draft keystore standard EIP-8310 ("Post-Quantum Keystore for
Stateful Keys", June 2026) says it directly: in synchronized mode "the authoritative state is the EIP-3076
slashing-protection database ... refusing to double-sign a slot is exactly refusing to reuse a leaf". The PQ-Gasper
validator guide adds that a client "keeps a local record of the signing root signed at each leaf, refuses to sign a
different signing root at a recorded leaf, and records each new signing root before signing it. Like the slashing
protection database, this record must survive restarts and move with the key."

EIP-8310 fixes the order of operations for every signature:

```text
1. determine the leaf index
2. check that the leaf (slot, epoch) has not been signed
3. durably persist the new record (written, fsync, atomic rename)
4. compute the signature
5. release the signature
```

The reason, in the EIP's words: "a crash between release and persistence causes index reuse on restart". The same
EIP forbids the operations that are routine with BLS keystores. A BLS keystore never changes and can be restored
from any backup; an XMSS key "advances state on every signature", and "Restoring a *stale* XMSS state rolls back the
high-water mark and invites reuse". Import "with empty/fresh state" is a hard error, not a warning.

> **Common mistake.** "Leaf = slot, so XMSS keys have no state to lose." The signing position has no state, but the
> record of *what* was signed at each position does. Lose that record in the middle of an epoch, restart, and the
> client may sign a different attestation for the same target epoch. Today that is a slashing; with XMSS it is a
> slashing and a broken leaf. The safe recovery is the same as today's: do not sign again until every slot and epoch
> that the lost record might cover is in the past.

### 26.7.2 Redundant setups become more dangerous

Some operators run the same validator key on two machines for availability. With BLS, two machines that both sign
cause a slashable double vote, and that risk is well known. With XMSS the cost of the same mistake grows: the leaf
breaks as well. EIP-8310 requires that "any operation that moves, imports, or exports the key MUST move, import, or
export the corresponding history atomically with it". For signers that sign many messages, for example builders
signing bids, it defines disjoint **reserved ranges** of leaves, each assigned to exactly one signer instance, and a
signer that exhausts its range "MUST ... refuse rather than wrap or borrow from another range".

Distributed validators (several operators sharing one key) need a different tool. The leanXMSS specification sketches
threshold signing after a scheme called PRAWNS, as "an example, not part of the scheme": the public data is 48 bytes
per chain, 182 MB per bottom tree or 7.3 GB per year of 12-second slots, and an alternative based on secure multiparty
computation would make each operator send about 55 GB per bottom tree, about 70 KB/s.

### 26.7.3 Lifetime and exhaustion

A tree of height h has 2^h leaves. With one signature per slot, the experiment computes how long that lasts
(`python xmss.py`):

```text
Key lifetime with one signature per slot
 h     signatures  12 s slots  6 s slots  4 s slots  full tree in RAM
--  -------------  ----------  ---------  ---------  ----------------
10          1,024       3.4 h      1.7 h      1.1 h          0.06 MiB
16         65,536       9.1 d      4.6 d      3.0 d          4.00 MiB
20      1,048,576     145.6 d     72.8 d     48.5 d         64.00 MiB
24     16,777,216       6.4 y      3.2 y      2.1 y           1.0 GiB
28    268,435,456     102.1 y     51.0 y     34.0 y          16.0 GiB
32  4,294,967,296   1,633.2 y    816.6 y    544.4 y         256.0 GiB
```

(The table omits the h = 12 row of the original output.) In August 2025 the lean-consensus teams debated the lifetime.
One researcher guessed 2^24 to 2^27 for production; another noted that "nobody on mainnet will run with 2^18 lifetime
keys", which last 12 days at 4-second slots. The decision was `LOG_LIFETIME = 32` as the maximum, with each validator
free to prepare a shorter **activation window**: the range of slots for which its key is actually built.

A key that reaches the end of its window can no longer produce valid signatures. The registry post presents this as a
feature: "once a validator exhausts their available leaves, they simply lose the ability to produce valid
signatures", so the protocol need not record the bounds. A reply to the post points out the limit of this feature:
exhaustion handles the end of a key's life, not its compromise. "An XMSS key that is compromised while it still has
unused leaves keeps producing valid signatures until those leaves run out." Revocation needs a separate path, and the
registry design is still open on it (Chapter 37).

### 26.7.4 Key generation and memory: the top-bottom split

The last column of the table above is the problem. A full tree of height 32 with 32-byte nodes holds 2^33 nodes,
256 GiB, and building it means computing every one-time key: about 4.6 × 10^12 hash calls in the experiment's toy,
which extrapolates to 46 days of Python (`python xmss.py`; a linear extrapolation of a toy, not a prediction for
real code).

Ethereum's schemes split the tree. leanSig cuts the height-32 tree into a **top tree** of height 16 whose 2^16
leaves are the roots of 2^16 **bottom trees** of height 16. The signer keeps the top tree and a sliding window of two
bottom trees, the current one and the next. Each bottom tree covers 65,536 slots: 9.1 days at 12 s, 3.0 days at 4 s.
The registry post: "This drops the spatial complexity of key generation and signing to O(√lifetime)". leanSig's API
makes the window explicit: the caller must call `sk.advance_preparation()` in the background to build the next bottom
tree in time. Activation windows start at multiples of 65,536 slots.

The two generations of the scheme use the split differently:

- **leanSig (leanSpec)** keeps one logical tree of height 32. A signature carries one one-time signature and a path
  of 32 hashes; the split exists only inside the signer.
- **leanXMSS** makes the split visible: "two layers of XMSS ... of height 16". Key b of the top tree signs the root of
  bottom tree b, and a signature carries both one-time signatures and both paths of 16 hashes. The top tree's key b
  signs only one message, the root of bottom tree b, "however many leaf indices of bottom tree b are used".

The cost of key generation follows. For leanSig, the registry post reports "on the order of hours on a modern
multi-core machine (e.g., 8-16 cores)", and a Discord message of August 2025 quoted "keygen: 3.5h on a 10-core Macbook
Pro for 8 years of lifetime" (older parameters). For leanXMSS, "Key generation builds the top tree, and the signer
builds each bottom tree when it first signs in it". A tree costs 212 × 2^16 - 1 = 13,893,631 Keccak permutations (per
key: 29 for the chain starts, 3 × 58 = 174 chain steps and 8 for the leaf; then 2^16 - 1 inner nodes). No measured
time for this was found in the sources. Our own estimate, not a measurement: at about 0.3 to 1 µs per Keccak
permutation on one CPU core, one tree takes about 4 to 14 s, and less on several cores. So key generation takes
seconds, not hours.

### 26.7.5 Storage: a tiny secret and a large cache

The only secret is a 32-byte seed. Every chain start derives from it (in leanXMSS through
S = H("leanXMSS" || S_0)). The trees built from it are public data. So a validator stores two different things:

- **the seed**: 32 bytes, to be guarded like any secret key and backed up. The registry post: "Losing it means
  losing the ability to sign, with no recovery possible."
- **the operational key file**: the cached top tree and bottom trees, "around tens of megabytes" in SSZ format
  according to the registry post. The leanSig production test key in `leansig-test-keys` holds about 8.39 MB of key
  material per key pair.

Today an encrypted BLS keystore is "roughly a single kilobyte" (registry post). The seed must be generated on an
air-gapped or cold machine. Because generating keys and touching cold storage is slow and risky, Ethereum plans to
register post-quantum keys long before they are used: a public-key registry at an early fork, then the signature
switch several forks later (pq.ethereum.org; EIP-8483 for the beacon chain). Chapter 37 covers that migration.

> **Design decision: lifetime 2^32 with a top-bottom split**
>
> - **The question.** How many leaves should a validator key have, and how can a signer handle them? Decided in
>   August 2025 (`LOG_LIFETIME = 32` in leanSpec); leanXMSS (autumn 2026) keeps 2^32 leaves as two layers.
> - **The options.** Small trees (2^18 to 2^20) with frequent key rotation; medium trees (2^24 to 2^27, a Discord
>   estimate for production); 2^32 with a split into 2^16 × 2^16.
> - **The choice and the reason.** 2^32. The path length is fixed whatever window a validator prepares, so "Keys and
>   signatures with different activation times look the same to an outsider" (a leanSig author on Discord); one
>   format fits all validators; and the split keeps memory at O(√lifetime), a few megabytes.
> - **If we had chosen differently.** With 2^20 leaves a key would last 146 days at 12-second slots and 49 days at 4
>   seconds (experiment table), so every validator would re-register a key several times per year, each time through
>   cold storage and an on-chain operation; but the path would be 12 hashes shorter (384 bytes with 32-byte hashes)
>   and key generation about 4,000 times cheaper. With a full unsplit tree of height 32, the signer would need
>   hundreds of gigabytes of memory.
> - **Status.** Specified (leanSpec `LOG_LIFETIME = 32`; leanXMSS two layers of h = 16).

## 26.8 Ethereum's generalised XMSS, instance by instance

We now have every part. Ethereum's scheme is a **generalised XMSS**: an XMSS tree over a target-sum one-time
signature, with tweakable hashing and a leaf index tied to the protocol clock. The name **leanSig** belongs to the
Rust library that implements it (first `b-wagn/hash-sig`, moved to `leanEthereum/leanSig` on 2025-11-17) and, in
common use, to its 2025-2026 parameter sets. The name **leanXMSS** belongs to the scheme as specified in the leanVM
repository since autumn 2026. Between them, the parameters, the hash function and the sizes changed several times.
When you read a size in a document, first ask which instance it belongs to.

### 26.8.1 leanSig in leanSpec: 52-byte key, 2,536-byte signature

This is the instance of the lean-consensus specification (leanSpec, last commit 2026-09-02) and of the pq-devnets
until mid-2026. Its constants, from `PROD_CONFIG`:

Table 26.2 - The leanSig production parameters in leanSpec (`spec/crypto/xmss/constants.py`).

| Constant | Value | Meaning |
|---|---|---|
| Field | KoalaBear, P = 2^31 - 2^24 + 1 | every value is a list of 4-byte field elements |
| Hash | Poseidon1 over KoalaBear, widths 16 and 24 | a hash built from field arithmetic (Section 26.9) |
| `LOG_LIFETIME` | 32 | one tree of 2^32 leaves (split only inside the signer) |
| `DIMENSION` | 46 | chains per one-time key |
| `BASE` | 8 | positions per chain |
| `TARGET_SUM` | 200 | digit sum of a codeword |
| `HASH_LENGTH_FIELD_ELEMENTS` | 8 | a hash value is 8 × 4 = 32 bytes |
| `RAND_LENGTH_FIELD_ELEMENTS` | 7 | the randomiser is 7 × 4 = 28 bytes |
| `PARAMETER_LENGTH` | 5 | the public parameter is 5 × 4 = 20 bytes |

Now the bytes, as leanSpec's own `SIGNATURE_LENGTH_BYTES` computes them:

```text
leanSig signature (SSZ container Signature: path, rho, hashes)
+---------+--------------------------+------+--------------------------------+
| offsets | path: 32 siblings x 32 B | rho  | hashes: 46 chain values x 32 B |
| 12 B    | = 1,024 B                | 28 B | = 1,472 B                      |
+---------+--------------------------+------+--------------------------------+
total = 12 + 1,024 + 28 + 1,472 = 2,536 bytes

leanSig public key: root (8 field elements, 32 B)
                  + parameter (5 field elements, 20 B) = 52 bytes
```

The 12 bytes are three 4-byte SSZ offsets for the three variable-length fields; a validator pins the list lengths to
exactly 32 siblings and 46 hashes, so that one signature has only one valid encoding. There is no leaf index in the
signature: the verifier takes it from the slot.

Timings: the leanBench suite measured signing at 4.3 ms and verification at 0.4 ms on an Apple M1 Max (2026-06-11),
and 7.5 ms and 0.8 ms on a 2-core Google Cloud n1-standard-4 machine (2026-06-18), as medians.

**Status.** Specified (leanSpec, fork `lstar`); Devnet (pq-devnet-4 introduced Poseidon1; earlier devnets used
Poseidon2 parameter sets). The leanSpec repository has not adopted any later instance as of November 2026.

### 26.8.2 An older instance: 3,112 bytes

The registry post of June 2026 describes the signature as a 1,024-byte path, 28 bytes of randomness and 64 chain
hashes of 32 bytes (2,048 bytes), and gives 3,112 bytes in total, while its own parameter table lists 46 chains.
The 64-chain numbers match the production parameters announced on Discord in August 2025: `DIMENSION = 64`,
`BASE = 8`, `FINAL_LAYER = 77`, `TARGET_SUM = 375`, then with Poseidon2. Our arithmetic:
1,024 + 28 + 2,048 = 3,100 bytes, and the "~3,100 bytes" of the interop call minutes of late 2025 is this sum. That
the remaining 12 bytes are the same SSZ offsets as in Section 26.8.1 is our inference. A target sum of 375 is far
above the mean of 64 uniform base-8 digits (224), so this instance used a non-uniform encoding, the "top layer"
hypercube encoding of ePrint 2025/889 and ePrint 2025/1332 (the experiment computes that uniform digits would need
about 2.3 × 10^18 tries). **Status:** superseded by the 46-chain set.

### 26.8.3 The leanVM devnet instance: about 1.17 KiB

EIP-8292 (draft, June 2026) says: "The exact size depends on the chosen parameter set: the instance currently used by
the leanVM aggregation engine is about 1.17 KiB." The interop call notes of mid-2026 mention a "sub-MTU XMSS signature
branch (~1KB vs ~3KB)" that was faster to prove, and later that leanVM's main branch used it and that clients had to
switch to leanVM's internal implementation. An issue filed against leanSpec on 2026-10-13 reports that every client
on the shared devnet then ran "leanVM's BLAKE2s XMSS, whose public key is the bare 32-byte root", which the
specification's test fixtures could not describe.

The sources read for this book do not give the parameters of this instance. One observation: 1,200 bytes is
1.17 KiB (1,200 / 1,024 = 1.172), and 1,200 bytes is the size of one leanXMSS layer in the next section
(16 × (1 + 58 + 16) = 1,200). Our inference, not confirmed by any source, is that this instance was a single layer
of a similar design. A single layer of height 16 covers only 2^16 slots, which is enough for a devnet but not for
mainnet, and other parameter sets could give a similar size. **Status:** Devnet (2026), parameters not published
in a specification.

### 26.8.4 leanXMSS over Keccak: 32-byte key, 2,404-byte signature

This is the instance of the leanXMSS specification draft in the leanVM repository (November 2026), and the one used by
the beacon-chain post-quantum drafts: PQ-Gasper defines `XMSS_SIGNATURE_SIZE = 2404` and `XMSSPubkey` as 32 bytes.
Its one-time signature is called **WOTS+C**: a Winternitz signature with tweakable hashing (the "+") whose codewords
are found by counting through randomisers (the "C") instead of being protected by a checksum.

Table 26.3 - The leanXMSS parameters (leanVM `doc/lean_xmss/main.tex`).

| Symbol | Value | Meaning |
|---|---|---|
| H | Keccak-256 (Ethereum padding) | Th(P, A, M) = first 16 bytes of H(P \|\| A \|\| M) |
| v | 58 | chains per one-time key, positions 0 to 3 |
| T | 106 | digit sum of a codeword |
| h | 16 | height of each of the two layers |
| A_max | 2^32 | maximum randomiser trials per one-time signature |

Every value is 16 bytes: chain values, path nodes, randomiser, root and public parameter. The specification's
serialisation: "A layer's signature is ρ || y_0 || ... || y_57 || π_0 || ... || π_15, 16(1+v+h) = 1200 bytes. The
signature is LE_32(idx), the bottom layer's, then the top layer's: 4+1200+1200 = 2404 bytes."

```text
leanXMSS signature, 2,404 bytes
+-----+---------------------------------+---------------------------------+
| idx | bottom layer (signs message m)  | top layer (signs root of b)     |
| 4 B | rho | chain values  | path      | rho | chain values  | path      |
|     | 16  | 58 x 16 = 928 | 16 x 16   | 16  | 58 x 16 = 928 | 16 x 16   |
|     |     |               | = 256     |     |               | = 256     |
|     |  16 + 928 + 256 = 1,200 B       |  1,200 B                        |
+-----+---------------------------------+---------------------------------+
public key = root (16 B) || public parameter P (16 B) = 32 bytes
```

The verification cost can be derived the same way. One Keccak permutation absorbs 136 bytes, so "a k-byte input
costs ⌊k/136⌋ + 1 permutations". Per layer:

- message digest: P, A, the 32-byte message and the 16-byte randomiser make 80 bytes: 1 permutation;
- chains: 3 × 58 - 106 = 68 steps of 1 permutation each;
- leaf: P, A and 58 chain ends make 16 + 16 + 928 = 960 bytes: ⌊960/136⌋ + 1 = 8 permutations;
- path: 16 nodes, each from 64 bytes of input: 16 permutations.

That is 1 + 68 + 8 + 16 = 93 per layer and **186 Keccak permutations** per signature, as the specification states.
Signing costs about 2^20 trials for the bottom layer's encoding; the top layer's encoding depends only on the bottom
tree, so "the signer grinds it once per bottom tree: amortized, a signature costs about 2^20 trials".

**Security.** The specification proves a classical bound of (q + 2^10 - 1) / 2^127 for an adversary making q calls
of the Keccak permutation, in the Lean 4 proof assistant, and shows by an explicit attack that the bound is tight at
about 127.2 bits. For quantum attackers: "Only the classical bound is proved. We expect about 64 quantum bits, NIST
category 1 ... This remains a conjecture." The leanVM README says of the whole stack: "This is not the definitive
parameter set."

**Status.** Specified as a draft in the leanVM repository; used by the PQ-Gasper and PQ-DC specification branches
(Chapter 31). Not in leanSpec and not on any devnet in the sources read.

### 26.8.5 All instances side by side

Table 26.4 - The instances of Ethereum's hash-based validator signature. Never mix their numbers.

| Instance (where the number comes from) | Hash, field | Chains, base, T | Value size | Public key | Signature | Status (Nov 2026) |
|---|---|---|---|---|---|---|
| leanSig "Dim 64, Base 8" (Discord Aug 2025; registry post) | Poseidon2, KoalaBear | 64, 8, 375 | 32 B | 52 B | 3,112 B | superseded |
| leanSig `PROD_CONFIG` (leanSpec) | Poseidon1, KoalaBear | 46, 8, 200 | 32 B | 52 B | 2,536 B | Specified; Devnet |
| leanVM devnet XMSS (EIP-8292) | not stated (leanVM: Poseidon1 in June, BLAKE2s by Oct 2026) | not published | - | 32 B | about 1.17 KiB | Devnet |
| leanXMSS (leanVM draft; PQ-Gasper, PQ-DC) | Keccak-256 | 58, 4, 106 | 16 B | 32 B | 2,404 B | Specified (draft) |

> **Common mistake.** "The post-quantum validator signature is 3 KB" or "is 1.2 KB". Both numbers were true of some
> instance at some date. A design document that computes bandwidth with 2,536 bytes and a public-key registry with
> 32 bytes mixes two instances. When you review a proposal, check that all its numbers come from one row of
> Table 26.4.

## 26.9 Why a SNARK-friendly hash, and why Ethereum left it

### 26.9.1 The cost that dominates

A single signature verifies in under a millisecond. The cost that matters is elsewhere. Hash-based signatures cannot
be added together like BLS signatures, so Ethereum compresses them with a proof: an aggregator proves "I know valid
signatures from these validators on this message" (Chapter 27). The proof is a **SNARK** (succinct non-interactive
argument of knowledge): a short proof that a computation was done correctly, which a verifier checks much faster than
it could redo the computation. A hash is **SNARK-friendly** when proving its evaluation is cheap. Inside that
proof, the aggregator must re-execute every hash call of every verification: 186 Keccak permutations per leanXMSS signature, and a measurement of the
binary-field leanVM in November 2026 found 186.5 Keccak calls per signature (ethresear.ch 26227). The price of the
hash *inside the proof* therefore sets the price of aggregation, and aggregation is the bottleneck of post-quantum
consensus (Chapters 27 and 28).

Proof systems of the 2025 generation worked over a prime field such as KoalaBear. In such a system, field additions
and multiplications are cheap, and bit operations are expensive. Poseidon is a hash designed for this: its rounds are
field operations. The registry post explains why KoalaBear suits it: the cube map x ↦ x³ is a permutation of the
field because gcd(3, p - 1) = 1, so Poseidon can use the smallest possible S-box degree, which means "fewer
multiplications per round, which directly translates to faster hashing and fewer constraints inside the SNARK
circuit". Bitwise hashes go the other way: they "are orders of magnitude faster to compute on standard CPUs than
algebraic hashes like Poseidon" (registry post), but a fall-back to them was expected to come "at significant proving
cost" (registry post, open question 1).

### 26.9.2 What happened

- **2025:** leanSig and leanMultisig use Poseidon2 over KoalaBear.
- **2026-02-18:** ePrint 2026/306, "Skipping Class: Algebraic Attacks exploiting weak matrices and operation modes of
  Poseidon2(b)". The registry post (June 2026): recent attacks "are forcing us to reconsider relying solely on
  Poseidon2".
- **March-April 2026:** leanMultisig and leanSig switch to Poseidon1, the older design; leanSpec follows.
- **September 2026:** leanVM moves to binary fields (GF(2^64) and extensions), first with BLAKE2s, and proves the hash
  with a GKR argument (an interactive proof for layered circuits, Chapter 27) instead of with field arithmetic.
- **2026-10-23:** leanVM replaces BLAKE2s with Keccak-256, Ethereum's own hash.

The binary-field prover made a traditional hash cheap enough to prove. The leanVM README of November 2026 reports
1,400 leanXMSS signatures aggregated in 0.885 s on an Apple M4 Max (1,581 signatures per second); the registry post
had quoted "roughly 1k XMSS signatures per second" for the Poseidon stack in June. Chapter 27 explains the prover.

> **Design decision: the hash function inside the signature**
>
> - **The question.** Which hash should the validator signature use? Revisited three times between 2025 and October
>   2026.
> - **The options.** Poseidon2 or Poseidon1 over a small prime field (cheap to prove, young cryptanalysis); SHA-256,
>   BLAKE2s/BLAKE3 or Keccak-256 (decades of cryptanalysis, cheap on CPUs, expensive to prove over a prime field);
>   other algebraic designs such as Monolith.
> - **The choice and the reason.** First Poseidon2, for proving speed. Then Poseidon1, after the attacks of ePrint
>   2026/306. Then Keccak-256 (leanVM, 2026-10-23), once binary-field proving with GKR made it affordable; the
>   leanVM README lists "a traditional hash function (Keccak-256)" among its security properties. Keccak-256 is
>   already the hash of Ethereum's execution layer.
> - **If we had chosen differently.** Staying on Poseidon2 would have kept the 52-byte keys and the leanSpec devnet
>   code, but rested the safety of every validator key on a hash whose analysis was moving in 2026. Choosing Keccak in
>   2025, with the prime-field prover of the time, would have made aggregation much slower when devnets already missed
>   their 0.8 s aggregation window (Chapter 30). The honest cost of the switch: leanSpec (Poseidon1) and leanVM
>   (Keccak) now disagree, test keys are obsolete, and the registered key changes from 52 to 32 bytes. That is why the
>   registry post asks for **hash agility**: either a hash identifier per registered key or keys for two or three
>   hashes registered up front (104-156 bytes).
> - **Status.** Under debate. leanVM main uses Keccak-256; leanSpec still specifies Poseidon1 (2026-09-02); the
>   beacon-chain drafts use the Keccak leanXMSS.

### 26.9.3 Size against proving cost

The other parameters follow the same logic: every byte saved on the wire and every hash saved in verification must
be weighed against security and against proving time. Three choices stand out.

**16-byte values instead of 32.** leanXMSS halves every chain value and path node. With 32-byte values the same
layout would be 4 + 2 × 32 × (1 + 58 + 16) = 4,804 bytes. The price is the security margin: 127 classical bits,
proved, and an expected 64 quantum bits, conjectured. In the registry discussion a co-author of the leanSig papers
wrote that he "would always vote for a conservative choice of parameters, especially if we use Poseidon". The same
post lists the move from the standard model to the random-oracle model as an open question: less conservative, but
it "would shrink the signature size below the IPv6 MTU limit".

**Base 4 instead of base 8.** leanXMSS uses chains of 4 positions where leanSig used 8. Smaller bases mean more
chains (58 against 46), so more bytes per one-time signature, but shorter chains and fewer verification hashes
(68 chain steps against 122).

**Two layers instead of one tree.** A single leanXMSS-style tree of height 32 would carry one one-time signature and
32 path nodes: 4 + 16 × (1 + 58 + 32) = 1,460 bytes, and 1 + 68 + 8 + 32 = 109 permutations to verify. Two layers cost
944 more bytes and 77 more permutations. The specification does not state its reason; what it does state is that key
generation "builds the top tree, and the signer builds each bottom tree when it first signs in it". With one tree,
the public key (the root) cannot exist before all 2^32 leaves are computed, which is the hours-long key generation of
leanSig. Our reading is that leanXMSS pays about 1 KB per signature for key generation in seconds and for bottom
trees built on demand (and for the threshold design of Section 26.7.2).

> **Design decision: signature size against proving and verification cost**
>
> - **The question.** How large should hash values be, how long the chains, how many layers? Settled for the
>   leanXMSS draft in November 2026, explicitly "not the definitive parameter set".
> - **The options.** 32-byte values (more margin) or 16-byte values (half the bytes); base 8 (fewer chains) or base 4
>   (fewer hashes); one tree (smallest signature) or two layers (fast key generation); a "sub-MTU" set of about 1 KB.
> - **The choice and the reason.** 16-byte values, base 4, two layers, Keccak (2,404 bytes, 186 permutations). The
>   driver is the aggregation proof, which pays for every hash, and the key-management cost of Section 26.7.
> - **If we had chosen differently.** 32-byte values: 4,804 bytes, twice the gossip load of Chapter 28, with more
>   security margin. One tree of height 32: 1,460 bytes and 109 permutations, but key generation in hours on a cold
>   machine. A "sub-MTU" set would fit into one packet of the minimum IPv6 size (1,280 bytes). A co-author of the
>   leanSig papers framed the whole parameter debate this way: "The main discussion here is not standard model vs
>   ROM. It is if we can get signature sizes below one MTU. With the parameters presented here, we can't, but with
>   more optimistic parameters, we can." He added that he prefers conservative parameters.
> - **Status.** Under debate; the leanVM README: "This is not the definitive parameter set."

## 26.10 Stateful, stateless, or lattices?

### 26.10.1 The alternatives

Two other families could replace BLS.

- **Stateless hash-based signatures** (SPHINCS+, standardised as SLH-DSA in FIPS 205). They use a much larger
  structure of trees of keys, so that a signer never needs to remember which keys it has used; the price is size
  and verification work. Ethereum's own stateless design is **leanSPHINCS**, specified in the leanVM repository for
  accounts: a three-layer tree of trees over the same WOTS+C one-time keys, good for 2^30 signatures per key.
- **Lattice signatures**: ML-DSA (FIPS 204) and Falcon (FN-DSA, draft FIPS 206). Their security rests on hard
  problems in module lattices, the same family as the ML-KEM key exchange of Chapter 34.

Table 26.5 - Candidate validator signatures. Sizes in bytes.

| Scheme | Public key | Signature | Native aggregation | Source |
|---|---|---|---|---|
| BLS12-381 (today) | 48 B | 96 B | yes | EIP-8292 |
| leanXMSS (stateful, Keccak) | 32 B | 2,404 B; verify 186 Keccak-f | no | leanXMSS draft |
| leanSig `PROD_CONFIG` (stateful, Poseidon1) | 52 B | 2,536 B | no | leanSpec |
| leanSPHINCS (stateless, Keccak, 2^30 signatures) | 32 B | 7,740 B; verify 515 Keccak-f | no | leanVM `doc/lean_sphincs` |
| SLH-DSA-128s (stateless) | 32 B | 7,856 B | no | FIPS 205, via ethresear.ch 26003 |
| ML-DSA-44 (lattice) | 1,312 B | 2,420 B | no | FIPS 204 (checked by the experiment) |
| Falcon-512 (lattice) | 897 B (with the header byte) | 666 B | no; 74.07 KB proof for 10,000 with LaBRADOR | Falcon specification; ethresear.ch 22282 |

Two facts in the table surprise many readers. First, ML-DSA-44 and leanXMSS have almost the same signature size
(2,420 and 2,404 bytes); the difference is the public key, 1,312 bytes against 32. Second, Falcon's signature is about
3.6 times smaller than leanXMSS's.

> **Design decision: stateful hash-based signatures for validators**
>
> - **The question.** Which signature family replaces BLS in consensus? The direction was set in 2025 (ePrint
>   2025/055) and reaffirmed in the registry post and EIP-8292 (June 2026).
> - **The options.** (a) Stateful hash-based (XMSS family, leaf = slot). (b) Stateless hash-based (SPHINCS+/SLH-DSA,
>   leanSPHINCS). (c) Lattices (ML-DSA, or Falcon with LaBRADOR aggregation).
> - **The choice and the reason.** (a). Hash-based signatures "stand out due to their conceptual simplicity, ease of
>   implementation, and reliance on highly conservative ... assumptions", while for lattices "selecting secure
>   parameters ... is highly complex, and their security proofs often rely on techniques with uncertain implications
>   in a post-quantum setting" (registry post). The folding post (ethresear.ch 23639) adds that improving attacks on
>   lattice parameters "introduce an element of long-term risk". Against (b): SPHINCS+ "requires roughly 10x more
>   hashes at verification" (registry post); in Keccak permutations, 515 against 186, and 7,740 bytes against 2,404.
>   Keys live in the beacon state: 786,795 keys × 32 bytes = 25.2 MB, against 1.03 GB for ML-DSA-44 keys.
> - **If we had chosen differently.** With (b), no validator could ever break its key by equivocating, and key
>   management would be as simple as with BLS; but raw gossip would be about 3.2 times larger and every aggregation
>   proof about 2.8 times more expensive in hashing. With Falcon, raw signatures would be 3.6 times smaller, and
>   LaBRADOR aggregates 10,000 signatures into 74.07 KB, about a third of a leanVM proof; but verifying that proof took
>   2.65 s on one thread in May 2025, which the authors called "the biggest obstacle", and the assumptions are
>   younger. The forum post ethresear.ch 26003 records the counter-argument: "the broader internet is converging on
>   lattices, Ethereum on hashes", every TLS connection that uses ML-KEM already trusts lattices, and the experts it
>   quotes regard state management as the main risk of (a).
> - **Status.** Chosen direction: Specified in leanSpec and in the beacon-chain drafts; Devnet in lean consensus. A
>   lead researcher of the project wrote in the registry discussion that "even the signature scheme itself is not
>   100% confirmed because if someone comes up with a magical PQ signature scheme with much better aggregation
>   properties, this is certainly something we have to consider".
>   Transactions take the stateless road (leanSPHINCS, EIP-8288), because users have no slot clock (Chapter 35).

## 26.11 What the sizes mean for the network

A signature scheme is a network decision. Let us put the 2,404 bytes on the wire.

**One signature.** A leanXMSS signature does not fit into the 1,280 bytes that every IPv6 path must carry; a
1,200-byte instance would. When the home node in Lisbon sends one attestation to its 8 mesh peers, it uploads
8 × 2,404 = 19,232 bytes of signature, about 7.7 ms at 20 Mbit/s (2.5 MB/s). One message is cheap.

**One slot.** At about 786,795 validators and one attestation per validator per epoch, about 24,600 attestations
are produced per slot (Chapter 1). Their signatures alone:

```text
BLS today:  24,600 × 96 B    =  2.36 MB per slot (before aggregation)
leanXMSS:   24,600 × 2,404 B = 59.1  MB per slot
leanSig:    24,600 × 2,536 B = 62.4  MB per slot
```

That is 25 times more than today before anything is aggregated, and the total must reach aggregators within a few
seconds. Chapter 28 follows these bytes through subnets and aggregators.

**One aggregate.** The difference that hurts most is aggregation. The experiment compares 1,000 signers
(`python compare.py`, table 4; the BLS line is arithmetic and its time an estimate, the proof lines are quoted from
leanBench and the leanVM README). The output is printed here with each row split over two lines:

```text
what is sent / checked                         bytes on the wire
   verification
------------------------------------------  ----------------------
1000 toy XMSS sigs (h=10, w=4, one signer)               2,468,000
   0.34 s measured (Python; keygen 0.7 s)
1000 leanSig gen-1 sigs, unaggregated                    2,536,000
   0.4-0.8 ms each in notes -> 0.4-0.8 s
1000 BLS sigs, aggregated                                      221
   ~2 pairings + key additions (~1 ms, estimate)
1000 leanSig gen-1, SNARK aggregate             229-231 KiB + bitfield
   proving 2.44-9.93 s; verify n/a in notes
1,400 leanXMSS gen-2, leanVM aggregate            209.4 KiB + bitfield
   proving 0.885 s; verify 4.5 ms
```

(The experiment calls the leanSpec instance "gen-1" and leanXMSS "gen-2".) A BLS aggregate of 1,000 signatures is
96 bytes plus a 125-byte bitfield. A hash-based signature is a list of preimages and path nodes for one specific key;
there is no operation that adds two of them into one shorter object. EIP-8292 states it plainly: "there is no cheap
way to combine many signatures into one short object ... N signatures cost roughly N times as much." The way out is a
proof that the signatures verify: about 209-231 KiB for 1,000 to 1,400 signatures, about ten times less than sending
them all, but about a thousand times more than a BLS aggregate, and paid for with up to seconds of proving.

**Keys and records.** Hash-based public keys are small (32 bytes), which helps the beacon state and the registry.
But no post-quantum signature fits into a 300-byte Ethereum Node Record next to the other fields, so node identity
needs a different design (Chapter 34).

## 26.12 What changes in the post-quantum era

This chapter is itself part of the post-quantum era, so this section records the status of each piece and the open
questions as of November 2026.

**Status.**

- Lamport, Winternitz and XMSS: textbook constructions; XMSS is standardised in RFC 8391. None runs on Ethereum
  mainnet.
- leanSig with Poseidon over KoalaBear (52-byte key, 2,536-byte signature): **Specified** in leanSpec (last commit
  2026-09-02); **Devnet** on pq-devnet-1 to pq-devnet-5 (November 2025 to July 2026) with successive parameter sets.
- The leanVM devnet XMSS of about 1.17 KiB: **Devnet** (2026); parameters not published in a specification read for
  this book.
- leanXMSS with Keccak-256 (32-byte key, 2,404-byte signature): **Specified** as a draft in the leanVM repository, and
  used by the beacon-chain branches `pq` (PQ-Gasper) and `pq-dc` (PQ-DC) of consensus-specs, both started in November
  2026 and competing (Chapter 31).
- Key registration: EIP-8483 (beacon-chain registration, draft) and the registry design of ethresear.ch 25040
  (**Proposed**); the pq.ethereum.org roadmap of June 2026 placed the registry at fork I* and post-quantum attestations
  at L*.
- Keystore with state: EIP-8310 (**Specified**, draft, June 2026).

**Open questions.**

1. Which instance ships: leanSpec and leanVM disagree on the hash, the field and every size.
2. Whether a sub-MTU parameter set is safe enough, and how conservative the parameters must be.
3. Hash agility in the registry: one hash per key or several keys per validator.
4. Revocation of a compromised key before its leaves run out.
5. Tooling for state: keystores, migration of slashing-protection records, distributed validators.
6. Whether the whole family survives a better idea: the lead researchers say so openly.

Transactions use a different scheme for a different reason: users have no slot clock, so the execution layer is
moving towards the stateless leanSPHINCS, with signatures aggregated in the mempool (EIP-8288). Chapter 35 treats
that choice and its effect on the transaction pool.

We return to the opening question. Can a signature trust only a hash? Yes: Lamport showed how, Winternitz chains and
target sums made it compact, and a Merkle tree turned one-time keys into a 32-byte long-term key. Ethereum's
contribution is to tie each one-time key to a slot, so that the state problem becomes the double-vote rule it already
enforces. What remains is size, and the absence of any algebra to add signatures together. Thousands of 2.4 KB
leanXMSS signatures per slot cannot each reach every node. The next chapter shows how they become one proof.

## Summary

- A hash-based signature reveals preimages of a hash function, and the verifier recomputes hashes; its security rests
  only on the hash, which a quantum computer weakens (Grover) but does not break (Shor).
- Lamport signs one bit per 32-byte secret (8,192 bytes per signature); Winternitz hash chains sign several bits per
  chain and need a checksum against forward-walking forgeries (67 chains, 2,144 bytes for base 16).
- Target-sum encodings replace the checksum: only digit vectors with sum T are valid, so no codeword dominates
  another; the signer grinds a randomiser, and the verifier's cost becomes constant and, with T above the mean,
  smaller.
- An XMSS signature is a leaf index, one one-time signature and an authentication path of h hashes; a 2^32-leaf tree
  costs only 32 path hashes more than a one-time signature, and the public key stays a root plus a public parameter.
- Every leaf may sign only one message; Ethereum ties the leaf to the slot or epoch, so leaf reuse becomes the same
  event as a slashable double vote, and the state moves into the slashing-protection database (EIP-8310).
- leanSpec's leanSig has a 52-byte key and a 2,536-byte signature (1,024 path + 28 randomiser + 1,472 chain values +
  12 offset bytes); leanXMSS has a 32-byte key and a 2,404-byte signature (4 + 2 × 1,200) and verifies with 186 Keccak
  permutations; EIP-8292's "about 1.17 KiB" belongs to a third, devnet instance.
- Validators get finite key lifetimes, keys built through a top-bottom split, a 32-byte secret seed beside a
  cache of megabytes, and new failure modes: restored backups and redundant signers now break keys, not only cause
  slashings.
- The hash inside the signature moved from Poseidon2 to Poseidon1 to Keccak-256 because the cost of proving the hash
  in the aggregation proof, and the cryptanalysis of algebraic hashes, both changed in 2026.
- Ethereum chose stateful hash-based signatures over stateless ones (about 3 times larger, about 2.8 times more
  verification hashing) and over lattices (younger assumptions, large public keys, slow lattice aggregation), at
  the price of state management and no native aggregation.

## Check yourself

1. Compute the size of a Winternitz signature with checksum for a 256-bit digest, base 4 and 32-byte chain values.
2. Why does a target-sum encoding need no checksum? Give the argument in two sentences.
3. In leanXMSS, raising T from 106 to 116 would change what for the signer and what for the verifier?
4. Derive the 2,536 bytes of the leanSpec signature and the 52 bytes of its public key.
5. A design document computes attestation bandwidth with 2,536-byte signatures and registry size with 32-byte keys.
   What is wrong?
6. A validator client crashes after releasing its attestation for target epoch E but before writing the record.
   On restart it has a different head and is about to attest again for epoch E. What happens with BLS, and what with
   leanXMSS?
7. Why can a leaf index tied to the slot not serve both the attestation and the block of a proposer, and what are
   the two ways Ethereum's drafts solve this?
8. How many slots does PQ-Gasper's per-slot leaf range cover, and how long is that at 12-second slots?
9. Why is the verification cost of a signature more important for Ethereum than for a typical Internet protocol?
10. A single tree of height 32 with leanXMSS values would give 1,460-byte signatures. Why might the specification
    still prefer two layers?

### Answers

1. 128 message digits; the largest checksum 128 × 3 = 384 needs 5 base-4 digits; 133 chains × 32 bytes = 4,256 bytes.
2. Walking any chain forward raises that digit, so any digit vector reachable from a valid signature has a sum larger
   than T. All valid codewords have sum exactly T, so none is reachable from another.
3. The probability of a codeword falls (116 is further above the mean of 87), so the signer needs more trials; the
   verifier walks 3 × 58 - 116 = 58 chain steps instead of 68 per layer.
4. Path 32 × 8 field elements × 4 bytes = 1,024; randomiser 7 × 4 = 28; chain values 46 × 8 × 4 = 1,472; three SSZ
   offsets 12; total 2,536. Public key: root 8 × 4 = 32 plus parameter 5 × 4 = 20, total 52.
5. It mixes the leanSpec instance (Poseidon1, 52-byte key) with the leanXMSS instance (Keccak, 2,404-byte signature).
   All numbers must come from one instance.
6. With BLS: two different attestations for epoch E, a slashable double vote; the key stays secure. With leanXMSS: the
   same slashing, and the attestation leaf for epoch E is broken, so anyone holding both signatures may forge further
   signatures at that leaf. EIP-8310 forbids releasing a signature before the record is durably stored.
7. Attestations and blocks are separate messages, aggregated separately, so they need separate one-time keys. leanSpec
   gives each validator two keys (attestation and proposal); PQ-Gasper gives one key and splits its leaves by type, with
   8 leaves per slot and offsets per message type.
8. (2^32 - 2^30 - 2^29 - 2^15) / 8 = 335,540,224 slots; × 12 s = about 4.03 × 10^9 s, about 127.6 years.
9. Ethereum verifies thousands of signatures per slot inside an aggregation proof, where every hash call is
   re-executed by the prover; verification cost becomes proving time, and proving time is on the critical path of
   the slot.
10. With one tree, the root (the public key) exists only after all 2^32 leaves are computed, which takes hours. Two
    layers let key generation build only the top tree (about 13.9 million permutations) and build each bottom tree
    when it is first used.

## Terms introduced

- **Hash-based signature** - a signature scheme whose security rests only on properties of a hash function.
- **One-time signature (OTS)** - a key pair that may sign only one message; a second signature lets others forge.
- **Lamport signature** - an OTS that reveals one of two secret preimages for each bit of the message digest.
- **Winternitz one-time signature (WOTS)** - an OTS that signs base-B digits by revealing positions in hash chains.
- **Hash chain** - a sequence in which each element is the hash of the previous one; revealing position j lets
  anyone compute all later positions but no earlier one.
- **Base** - the number of positions in a hash chain, equal to the number of values a digit can take.
- **Checksum (Winternitz)** - extra signed digits that decrease when any message digit increases, so that
  forward-walking forgeries fail.
- **Target-sum encoding** - an encoding that accepts only digit vectors with a fixed sum T, which makes valid
  codewords incomparable and removes the checksum.
- **Incomparable encoding** - an encoding in which no valid codeword is greater than or equal to another at every
  position.
- **Codeword** - a digit vector that satisfies the encoding's rule (for leanXMSS: last six digits zero, sum 106).
- **Randomiser (rho)** - the value the signer varies until the message hash is a codeword; it travels in the signature.
- **Grinding** - repeated hashing with different randomisers until a condition is met.
- **Merkle tree** - a binary tree of hashes in which each node is the hash of its two children; the root commits to
  all leaves.
- **Authentication path** - the sibling hashes that link one leaf to the Merkle root.
- **XMSS (eXtended Merkle Signature Scheme)** - a many-time signature made of a Merkle tree whose leaves are OTS
  public keys; standardised in RFC 8391.
- **Generalised XMSS** - XMSS over an arbitrary incomparable encoding and tweakable hash, the framework behind leanSig.
- **Tweakable hash** - a hash that also takes a public parameter and a position-dependent tweak (address), so that
  every call in the scheme is domain-separated.
- **Public parameter** - the per-key value fed into every tweakable hash call; part of the public key.
- **Stateful signature** - a scheme in which the signer must remember which one-time keys it has used.
- **Synchronized signature** - a stateful signature in which each signature is bound to a position on a clock known to
  both signer and verifier, such as the slot.
- **Leaf index** - the number of the one-time key used for a signature; in Ethereum's designs derived from the slot,
  the epoch or a reserved range.
- **Lifetime** - the number of leaves of a key (2^32 in leanSig and leanXMSS).
- **Activation window** - the range of leaves for which a validator actually prepares its key.
- **Top-bottom split** - the division of a 2^32-leaf tree into a top tree of height 16 and 2^16 bottom trees of height
  16, so that a signer needs memory only for O(√lifetime) nodes.
- **leanSig** - the Rust implementation of generalised XMSS for lean consensus, and by extension its KoalaBear/Poseidon
  parameter sets (2,536-byte signature in leanSpec).
- **leanXMSS** - the two-layer Keccak-256 instance specified in the leanVM repository (32-byte key, 2,404-byte
  signature).
- **WOTS+C** - the one-time signature of leanXMSS and leanSPHINCS: Winternitz chains with tweakable hashing and
  codewords found by a counter-based randomiser search instead of a checksum.
- **leanSPHINCS** - Ethereum's stateless hash-based signature on Keccak-256 for accounts (7,740-byte signature).
- **Poseidon (Poseidon1, Poseidon2)** - hash functions built from arithmetic in a prime field, cheap to prove in
  prime-field proof systems.
- **SNARK** - a succinct non-interactive argument of knowledge: a short proof that a computation was done correctly,
  checked much faster than redoing it.
- **SNARK-friendly hash** - a hash function whose evaluation is cheap to prove inside a SNARK.
- **KoalaBear** - the 31-bit prime field 2^31 - 2^24 + 1 used by leanSig and the first leanVM.
- **High-water mark** - in EIP-8310, the highest leaf index already used or reserved; signing is allowed only above it.
- **Commit-before-sign** - EIP-8310's rule that the new signing state must be durably stored before a signature is
  released.
- **Hash agility** - the ability to switch the hash function of registered keys without regenerating every key.

## Sources and further reading

Specifications and EIPs

- leanXMSS specification draft, leanVM repository `doc/lean_xmss/main.tex` (copy in
  `sources/raw/pq-signatures-aggregation/leanXMSS_spec_draft_2026-11.tex`): the 2,404-byte layout, the 186-permutation
  cost, the security theorem and the threshold sketch. https://github.com/leanEthereum/leanVM
- leanSpec, `src/lean_spec/spec/crypto/xmss/constants.py` (commit 0b7d33ec, 2026-09-02): the leanSig production
  parameters and the signature-length formula. https://github.com/leanEthereum/leanSpec
- consensus-specs branch `pq`, `specs/_features/pq/beacon-chain.md` and `validator.md`: leaf-index layout, the
  "Protection best practices" rules. https://github.com/ethereum/consensus-specs/tree/pq (and `pq-dc` for rounds:
  https://github.com/ethereum/consensus-specs/tree/pq-dc)
- EIP-8310, "Post-Quantum Keystore for Stateful Keys" (draft, 2026-06-19), in the EIPs repository
  (`EIPS/eip-8310.md`): state authority, commit-before-sign, reserved ranges.
- EIP-8292, "Post-Quantum Attestation Aggregators" (draft): why hash-based signatures do not aggregate; the
  "about 1.17 KiB" instance. https://eips.ethereum.org/EIPS/eip-8292

Papers

- ePrint 2025/055, Drake, Khovratovich, Kudinov, Wagner, "Hash-Based Multi-Signatures for Post-Quantum Ethereum":
  generalised XMSS, incomparable encodings, synchronized signatures. https://eprint.iacr.org/2025/055
- ePrint 2025/889, "At the Top of the Hypercube": better encodings. https://eprint.iacr.org/2025/889
- ePrint 2025/1332, "Technical Note: LeanSig for Post-Quantum Ethereum". https://eprint.iacr.org/2025/1332
- ePrint 2026/016, "Aborting Random Oracles": the aborting encoding used by leanSpec.
  https://eprint.iacr.org/2026/016.pdf
- ePrint 2026/306, "Skipping Class": the Poseidon2 attacks that triggered the hash change.
  https://eprint.iacr.org/2026/306

Code

- leanSig: README, instantiations, the `advance_preparation` API. https://github.com/leanEthereum/leanSig
- leansig-test-keys: production-parameter test keys (52-byte public keys, about 8.39 MB of key material).
  https://github.com/leanEthereum/leansig-test-keys
- The book's experiment `experiments/hash-sigs/` (README and `results/`): every toy table quoted in this chapter.

Forum posts and notes

- Coratger et al., "Exploring the Design Space for a Post-Quantum Public Key Registry for Ethereum Validators"
  (ethresear.ch, June 2026, replies to September): parameters, the top-bottom split, key storage, hash agility,
  open questions. https://ethresear.ch/t/exploring-the-design-space-for-a-post-quantum-public-key-registry-for-ethereum-validators/25040
- Wagner, sub-MTU parameter note: the case for and against signatures below one MTU.
  https://notes.ethereum.org/@b-wagn/r1kf3JEbGx
- "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers" (ethresear.ch 26003, September 2026):
  practitioners' views on lattices, SLH-DSA and state. https://ethresear.ch/t/26003
- Nevado, Kim, Stopar, "Lattice-based signature aggregation" (May 2025): LaBRADOR numbers for Falcon.
  https://ethresear.ch/t/lattice-based-signature-aggregation/22282
- Coratger, Setty, "Post Quantum Signature Aggregation: a Folding Approach" (December 2025): the lattice-risk
  argument and the aggregation paths of Chapter 27. https://ethresear.ch/t/23639
- Araghi, "Folding vs full-verifier recursion for PQ signature aggregation in leanVM" (November 2026): measured
  Keccak calls per signature inside leanVM. https://ethresear.ch/t/26227
- pq.ethereum.org: the roadmap with the registry and post-quantum attestation forks. https://pq.ethereum.org

Discussions

- Eth R&D Discord `#post-quantum` (archive in `sources/discord/archive/post-quantum.md`): 2025-08-13/14 key storage
  and lifetime, 2025-08-19/20 signature encoding, 2025-08-21 leaf index and the second key.

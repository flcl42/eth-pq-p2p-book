# Chapter 26. Hash-based signatures, from zero to leanSig

> **In one paragraph.** A quantum computer that runs Shor's algorithm recovers a BLS secret key from its public key,
> so the 96-byte signatures that carry Ethereum's consensus today will have to go. The replacement trusts nothing but
> a hash function. This chapter builds it from zero: Lamport signatures, Winternitz chains, target-sum encodings and
> the Merkle tree of one-time keys called XMSS, counting the bytes until you can derive the 2,404-byte leanXMSS and
> 2,536-byte leanSig signatures yourself. Then it follows the two answers to the price that no byte count shows, the
> state. Ethereum's validators tie each one-time key to the slot; the stateless schemes SPHINCS+, SLH-DSA and
> leanSPHINCS remove the state with few-time keys and a tree of trees. Chapter 27 shows how thousands of signatures
> become one proof.

**You need:** Chapters 2, 21 and 25.  **You will meet again:** Chapters 27, 28, 29, 31, 38, 39 and 44.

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
first is bytes: the validator signatures that Ethereum's researchers have specified are between about 1.2 and
3.1 KB, depending on the parameter set, against 96 bytes for BLS. The second is **state**: the most compact
hash-based signatures may sign only once with each piece of their key, so the signer must remember what it has
already signed. Both prices shape the network chapters that follow.

We build the scheme in steps. Each step repairs a defect of the previous one, and at each step we count where the
bytes of the signature come from. After the Merkle tree the road splits, because the tree brings the state with it.
One road keeps the state and ties it to the protocol clock: that is Ethereum's validator signature. The other road
removes the state, and pays for it in bytes: that is the stateless family, SPHINCS+ and the NIST standard SLH-DSA.
If a step stays unclear, the last part of "Sources and further reading" lists other texts that explain the same
steps in another way.

```mermaid
flowchart TD
    L["<b>26.2 Lamport</b><br/>one bit per secret<br/>8,192 B<br/>one message per key"]
    W["<b>26.3 Winternitz</b><br/>hash chains + checksum<br/>2,144 B<br/>still one message per key"]
    T["<b>26.4 Target-sum encoding</b><br/>codewords with<br/>a fixed digit sum"]
    M["<b>26.5 Merkle tree</b><br/>2^h one-time keys<br/>one 32-byte root<br/>new problem: state"]
    G["<b>26.6-26.8</b><br/>generalised XMSS<br/>leanSig: 2,536 B<br/>leanXMSS: 2,404 B"]
    S["<b>26.10 Stateless</b><br/>FORS + hypertree<br/>SLH-DSA-128s: 7,856 B"]
    F["<b>26.11 The family</b><br/>standards, smaller<br/>stateless sets<br/>leanSPHINCS: 7,740 B"]
    L -- "repair: sign several<br/>bits per secret" --> W
    W -- "repair: drop the checksum<br/>chains, make the cost of<br/>verification constant" --> T
    T -- "repair: many messages<br/>under one public key" --> M
    M -- "road 1: tie the leaf to<br/>the slot, split the tree" --> G
    M -- "road 2: no counter;<br/>few-time keys under<br/>a tree of trees" --> S
    S -- "what grew<br/>around it" --> F
```

Read the picture from the top: each arrow is a repair, and each box gives the size that the repair reaches. At the
Merkle tree the picture branches. Road 1 (Sections 26.6 to 26.9) keeps the state and ties it to the slot; road 2
(Sections 26.10 and 26.11) removes it. Section 26.12 compares the roads with each other and with lattice signatures.

Throughout the chapter we quote the experiment in `experiments/hash-sigs/`. It implements every step in standard
Python with SHA-256 as the only primitive, and it counts every hash call. Its parameter sets are teaching toys, not
secure choices, and the experiment's README says so in its first line.

> **Try it.** From `experiments/hash-sigs/` (Python 3, standard library only): `python lamport.py`, `python wots.py`,
> `python target_sum.py`, `python xmss.py --quick`, `python compare.py` and, for the stateless schemes of Section
> 26.10, `python sphincs.py`. Each script prints the tables quoted in this chapter and saves them under `results/`.
> Compare hash-call counts, not seconds, with real schemes.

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

```mermaid
flowchart TD
    d0(["bit 0 = 1"]) ~~~ s00["s0,0"]
    d0 --> s01["s0,1"]:::shown
    d1(["bit 1 = 0"]) --> s10["s1,0"]:::shown
    d1 ~~~ s11["s1,1"]
    d255(["bit 255 = 0"]) --> s2550["s255,0"]:::shown
    d255 ~~~ s2551["s255,1"]
    classDef shown stroke-width:4px
```

The picture shows three of the 256 bit positions: the first two and the last. Each bit of the digest selects one
secret of its pair. The signature is the selected secrets (thick border), one per bit position: 256 strings. The
other 256 secrets stay with Alice.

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

```mermaid
flowchart LR
    S["C[i][0]<br/>secret start"]
    X["C[i][x_i]<br/>in the signature"]:::shown
    E["C[i][15]<br/>public end"]
    S -- "x_i times H<br/>(the signer)" --> X
    X -- "15 - x_i times H<br/>(the verifier)" --> E
    classDef shown stroke-width:4px
```

The picture shows chain i in base 16, so the chain has the positions 0 to 15. The signer walks x_i steps from the
secret start and reveals what it finds there; the verifier walks the remaining 15 - x_i steps to the public end.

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

```mermaid
flowchart TD
    R(["root = public key"])
    R --> N30["N(3,0)"]
    R --> N31["N(3,1)"]:::path
    N30 --> N20["N(2,0)"]:::path
    N30 --> N21["N(2,1)"]
    N21 --> N12["N(1,2)"]
    N21 --> N13["N(1,3)"]:::path
    N12 --> L4["leaf 4"]:::path
    N12 --> L5["leaf 5<br/>signing key e = 5"]:::shown
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows a tree of height h = 4 (16 leaves, of which only the part near leaf 5 is drawn) and a signature
with key e = 5 (thick border). The four nodes with a dashed border are the siblings on the way up: leaf 4, N(1,3),
N(2,0) and N(3,1). They are the authentication path, so the path holds 4 hashes.

This is the **eXtended Merkle Signature Scheme (XMSS)**. Its reference description is RFC 8391 (May 2018), an
Informational RFC of the Internet Research Task Force (IRTF), not an Internet standard. The document that approves
XMSS for use is NIST SP 800-208 (October 2020); Section 26.11.1 returns to both. In our toy the signature is

```text
signature = leaf index e  ||  one-time signature of key e  ||  h path hashes
```

RFC 8391 sends one more field after the index: an n-byte randomness r, which the signer derives from its secret key
and the index and hashes together with the message. So a real XMSS signature is 4 + n + len·n + h·n bytes, where
len is the number of Winternitz chains.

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

These are the sizes of our toy, which has no randomness field. The parameter set XMSS-SHA2_10_256 of RFC 8391 has
the same one-time signature and the same path, plus the 32-byte r: 4 + 32 + 67 × 32 + 10 × 32 = 2,500 bytes, and
XMSS-SHA2_20_256 is 2,820 bytes (RFC 8391, Table 3).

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

```mermaid
flowchart TD
    Z(["leaf 0"])
    A["<b>reserved</b><br/>32,768 leaves<br/>exits, the registration"]
    B["<b>attestations</b><br/>536,870,912 leaves<br/>one per target epoch"]
    C["<b>builder bids</b><br/>1,073,741,824 leaves<br/>any leaf in the range"]
    D["<b>8 leaves per slot</b><br/>all the other leaves<br/>offsets 0 to 4 in use"]
    Y(["leaf 2^32, the end"])
    Z --- A
    A -- "leaf 2^15" --- B
    B -- "leaf 2^15 + 2^29" --- C
    C -- "leaf 2^15 + 2^29 + 2^30" --- D
    D --- Y
```

The picture is the line of leaf indices from 0 to 2^32, cut into four ranges; the label between two boxes is the
index at which the next range begins. In the last range every slot owns 8 leaves, and five of the eight offsets are
in use: 0 for the proposer, 1 for the aggregate-and-proof, 2 for the PTC vote, 3 for the proposer preferences and
4 for the payload envelope.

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
>   better for anyone whose signing is not tied to a clock: that is why accounts use it (Chapter 39).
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
registry design is still open on it (Chapter 41).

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
switch several forks later (pq.ethereum.org; EIP-8483 for the beacon chain). Chapter 41 covers that migration.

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

```mermaid
flowchart LR
    O["offsets<br/>12 B"] ~~~ P["path<br/>32 siblings × 32 B<br/>= 1,024 B"]
    P ~~~ R["rho<br/>28 B"] ~~~ H["hashes<br/>46 chain values × 32 B<br/>= 1,472 B"]
```

This is the leanSig signature as it travels: the SSZ container `Signature` with the fields path, rho and hashes.

```text
leanSig signature:  12 + 1,024 + 28 + 1,472 = 2,536 bytes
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

```mermaid
flowchart TD
    I["idx<br/>4 B"]
    subgraph bottom["bottom layer: signs message m, 16 + 928 + 256 = 1,200 B"]
        direction LR
        r1["rho<br/>16 B"] ~~~ c1["chain values<br/>58 × 16 = 928 B"]
        c1 ~~~ p1["path<br/>16 × 16 = 256 B"]
    end
    subgraph top["top layer: signs the root of the bottom tree, 1,200 B"]
        direction LR
        r2["rho<br/>16 B"] ~~~ c2["chain values<br/>58 × 16 = 928 B"]
        c2 ~~~ p2["path<br/>16 × 16 = 256 B"]
    end
    I ~~~ bottom ~~~ top
```

The picture shows the three parts of the signature in the order in which they are sent, from top to bottom.

```text
leanXMSS signature:  4 + 1,200 + 1,200 = 2,404 bytes
leanXMSS public key: root (16 B) || public parameter P (16 B) = 32 bytes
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

The binary-field prover made a traditional hash cheap enough to prove. The leanVM README, as changed by commit
`f9182f4f` on 23 November 2026, reports 1,400 leanXMSS signatures aggregated in 0.702 s on an Apple M4 Max, CPU
only (1,994 signatures per second; before that commit the README gave 0.885 s). The registry post had quoted
"roughly 1k XMSS signatures per second" for the Poseidon stack in June. Chapter 27 explains the prover.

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

## 26.10 The stateless road: SPHINCS, SPHINCS+ and SLH-DSA

### 26.10.1 The problem: a signer that cannot keep a counter

Section 26.6 solved the state problem for one kind of signer: a validator, which signs on a clock that the whole
network shares. Most signers have no such clock. Alice also holds an Ethereum account. She signs transactions with
one key from her phone and from her laptop, and when the phone breaks she restores the key from a backup of its
seed. A custodian signs tens of thousands of transactions a day from several machines (Chapter 39). None of them can
promise that a one-time key is used only once. Two devices do not know what the other one has signed, and a
restored backup does not know what was signed after the backup was made.

Section 26.5.5 showed what one reused leaf costs: in the toy, Mallory forged a message after 64 tries. Section 26.7
showed what the duty to remember costs even with a clock: a record that must survive every crash, rules for every
import and export, and a ban on redundant signers. A **stateless signature** removes the duty altogether. The signer
keeps nothing between two signatures except its secret seed, and any copy of the seed may sign any message at any
time.

This section builds the stateless hash-based scheme that NIST standardised in 2024, in the same way as the first
half of the chapter: the naive answer, why it fails, the repairs, and every byte counted. The scheme has three
names, one for each stage of its life. **SPHINCS** is the first practical design (2015). **SPHINCS+** is its
successor, submitted to NIST's post-quantum competition; its last version, 3.1, is dated 10 June 2022. **SLH-DSA**,
the Stateless Hash-Based Digital Signature Algorithm, is the standard made from SPHINCS+ 3.1: **FIPS 205**,
published and effective on 13 August 2024.

### 26.10.2 The naive answer: pick a random leaf

Take an XMSS tree of 2^h one-time keys, as in Section 26.5. A counter chooses the next leaf. Without a counter, the
obvious replacement is chance: for each message, pick a leaf at random. Two signers with the same seed then need no
coordination, as long as they never pick the same leaf for two different messages.

That condition is the **birthday problem**: among q random choices from N = 2^h values, how likely is it that two
are equal? The exact answer and the usual approximation are

```text
P(some leaf used twice) = 1 - (1 - 1/N)(1 - 2/N) ... (1 - (q-1)/N)
                        ≈ 1 - exp(-q(q-1) / 2N)
```

and the chance becomes large long before q reaches N: at about q = √N = 2^(h/2) signatures. This is the
**birthday bound**. The experiment computes the exact product (`python sphincs.py`, table 1a; an entry 1-2^-x means
that the chance of *no* reuse at all is 2^-x):

```text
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
```

A tree of 2^20 leaves serves a million signatures with a counter. With random leaves it reuses a leaf with
probability 0.393 after only 2^10 = 1,024 signatures. A tree of height 64 reaches 0.031 at 2^30 signatures and
0.393 at 2^32. To keep the chance of any reuse at 2^-129 over 2^64 signatures, the tree needs h = 256 (last column).
The SPHINCS+ specification (version 3.1, Section 8) states the general rule: with random leaves "a height of about
twice the security level would be necessary. This leads to totally unpractical signature sizes."

How unpractical? Goldreich proposed a stateless tree of this kind long before SPHINCS, and the 2015 SPHINCS paper
describes it. Every inner node of a binary tree is a one-time key that signs the hash of its two children's public
keys; every key derives from one secret seed; the leaf signs the message. The signer stores nothing, but the
signature carries one one-time signature, and the public keys around it, for every level of the tree. We call this
a **Goldreich signature**. The SPHINCS paper computed that with Winternitz keys at 256 bits and "some
straightforward optimizations", it "is still above 1 MB". Height is what has to go.

### 26.10.3 The repair: a few-time signature under each leaf

The random leaf fails because a leaf collision is fatal: a one-time key that signs twice gives Mallory a forgery
(Section 26.3.4). Suppose instead that each leaf held a key that tolerates a few signatures, and whose security
falls slowly with each one. Then collisions may happen. The tree only has to make sure that no leaf is hit *many*
times. That is a much weaker demand, and it needs a much shorter tree. A key of this kind is a **few-time signature
(FTS)**.

**HORS, the simplest few-time signature.** The scheme called **HORS** keeps t secrets s_0 ... s_(t-1) and publishes
their hashes. To sign, Alice splits the digest into k numbers of log₂ t bits each and reveals the k secrets that the
numbers select. Bob hashes the revealed secrets and compares them with the published hashes. One signature reveals k
of the t secrets; a second signature reveals up to k more. Mallory can forge only a digest whose k numbers all
select secrets that are already revealed, and that is unlikely while few secrets are known. Security falls with
each signature, but gradually. That is the few-time property.

HORS has two defects. Its public key is t hashes, and t is large: SPHINCS-256 used t = 2^16, which with 32-byte
values is 2 MB. Under a leaf of a stateless tree the verifier must receive this key with every signature.
**HORST** (HORS with a tree) repairs this as XMSS repaired Lamport: it puts the t public values under one Merkle tree,
publishes the root, and adds an authentication path to each revealed secret. The SPHINCS paper: this reduces the
few-time part "from 2 MB to just 16 KB". The second defect is **weak messages**. In HORS and HORST all k numbers select
from the same set of t secrets, so a digest whose numbers repeat needs fewer secrets. In the extreme case, the SPHINCS+
rationale notes, "for the signature of a message only a single secret value has to be know[n]".

**FORS.** SPHINCS+ replaced HORST by **FORS**, the Forest Of Random Subsets. FORS gives each of the k numbers its own
tree:

- **Secret key.** k trees, each with t = 2^a secret leaves. All secrets derive from the seed.
- **Signing.** Split the first ⌈k·a/8⌉ bytes of the digest into k numbers of a bits each, idx_0 ... idx_(k-1). In
  tree i, reveal the secret at leaf idx_i together with its authentication path of a nodes.
- **Public key.** Bob hashes each revealed secret into its leaf and climbs with the path to the root of its tree.
  Then he hashes the k roots together with one call. The result is the FORS public key. Nobody sends it: the
  verifier recomputes it from the signature.
- **Size.** Each tree costs one secret and a path nodes: k·(1 + a) values of n bytes.

```mermaid
flowchart TD
    PK(["FORS public key<br/>hash of the k roots"])
    PK --> R0["root of tree 0"]
    PK --> RD["trees 1 to k-2<br/>(not drawn)"]
    PK --> RK["root of tree k-1"]
    R0 --> A0["N(1,0)"]
    R0 --> A1["N(1,1)"]:::path
    A0 --> L00["leaf 0"]:::path
    A0 --> L01["leaf 1: secret<br/>revealed, idx = 1"]:::shown
    RK --> B0["N(1,0)"]:::path
    RK --> B1["N(1,1)"]
    B1 --> L12["leaf 2: secret<br/>revealed, idx = 2"]:::shown
    B1 --> L13["leaf 3"]:::path
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows a FORS key with tiny trees of height a = 2 (four leaves each); only the first and the last of its
k trees are drawn. The digest selects leaf 1 in tree 0 and leaf 2 in tree k-1. The revealed secrets have a thick
border, and the two nodes of each authentication path a dashed border. The roots are not sent: the verifier
recomputes them and hashes them into the FORS public key at the top.

Even if a digest selects the same number twice, it selects it in two different trees, so a signature always reveals
k different secrets. SPHINCS+ (version 3.1, Section 8.1.3): "Even if a message maps k-times to the same index, the
signature now contains k different secret values."

**How fast does security fall?** After one signature, each tree has one revealed leaf of t. A new digest is
forgeable only if all k of its numbers hit revealed leaves: probability (1/t)^k = 2^(-k·a). After γ signatures with
the same FORS key, each tree has up to γ revealed leaves, and a random leaf is among them with probability
1 - (1 - 1/t)^γ. So:

```text
P(forgery per try after γ signatures) = (1 - (1 - 1/t)^γ)^k
security in bits                      = -k · log2(1 - (1 - 1/t)^γ)
```

While γ is much smaller than t, 1 - (1 - 1/t)^γ is close to γ/t, so each doubling of γ costs about k bits. The
experiment runs the attack against a toy FORS key of k = 5 trees of 16 leaves, small enough that forgeries take
seconds (`python sphincs.py`, table 2b):

```text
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
```

After one signature a random message is forgeable with probability 2^-20 per try. (The number of tries is random,
and the q = 1 row has only two runs, so its measured average is far from the expected one.) After 16 signatures the
probability is 2^-3.2, and the attacker needs about 10 tries. Every forgery that the script found verifies. The same
formula, applied to the FORS shapes of real parameter sets (table 2c):

```text
2c. Same formula for real shapes: bits = -log2 P/try after g uses of one key
 FORS shape   a   k    g=1    g=2    g=4    g=8   g=16   g=32   g=64
-----------  --  --  -----  -----  -----  -----  -----  -----  -----
        TOY   4   5   20.0   15.2   10.7    6.6    3.2    1.0    0.1
       128s  12  14  168.0  154.0  140.0  126.0  112.0   98.1   84.2
     128-24  24   6  144.0  138.0  132.0  126.0  120.0  114.0  108.0
    SHRINCS  13  10  130.0  120.0  110.0  100.0   90.0   80.0   70.1
leanSPHINCS  10  24  240.0  216.0  192.1  168.1  144.3  120.5   97.1
```

One FORS key of SLH-DSA-128s (k = 14 trees of height a = 12) starts at 168 bits and still has 112 bits after 16
signatures; each doubling of the uses costs 14 bits, that is k. The shapes differ in character. Few tall trees (the
128-24 set of Section 26.11.2, k = 6) start lower and lose only 6 bits per doubling. Many short trees (leanSPHINCS,
k = 24) start higher and lose 24.

> **Design decision: a few-time signature under each leaf instead of a taller tree**
>
> - **The question.** How can random leaf selection be safe without a tree of height 256? Answered by the SPHINCS
>   design of 2015 and kept in every stateless hash-based scheme since.
> - **The options.** (a) Goldreich's tree: one-time keys, tall enough that no leaf is ever chosen twice. (b) Random
>   leaves of a shorter tree of one-time keys, accepting some chance of reuse. (c) A few-time key at each leaf.
> - **The choice and the reason.** (c). The SPHINCS paper: "SPHINCS replaces the leaf OTS with a hash-based few-time
>   signature scheme ... this allows a few index collisions, which in turn allows a smaller tree height for the
>   same security level", and "SPHINCS-256 reduces the total tree height from 256 to just 60". SPHINCS+ 3.1 gives
>   the rule for the parameters: the chance that a key is hit γ times, multiplied by the chance of a forgery after γ
>   signatures, must be negligible for every γ.
> - **If we had chosen differently.** With (a), a signature above 1 MB (SPHINCS paper). With (b), the paper's own
>   example: height 128 instead of 256 halves the size and the signing time, with "roughly 2^-30" chance of reusing
>   a one-time key within 2^50 signatures (the experiment: 2^-29.0, table 1a), and a reuse "presumably" breaks the
>   system. The honest price of (c): security now depends on the number of signatures, so every stateless parameter
>   set has a signature limit (Section 26.10.8), and the FORS part costs 2,912 of the 7,856 bytes of SLH-DSA-128s.
> - **Status.** Standard: FIPS 205 (13 August 2024); used by every stateless scheme in this chapter.

> **Design decision: FORS instead of HORST**
>
> - **The question.** Which few-time signature sits under each leaf? Decided for SPHINCS+; FORS was introduced,
>   together with tweakable hashes, in the SPHINCS+ paper at CCS 2019 (ePrint 2019/1086).
> - **The options.** HORST (SPHINCS 2015). **PORS** (Gravity-SPHINCS, 2017): HORS with the k indices drawn without
>   repetition by a pseudorandom generator. **Octopus** (also Gravity-SPHINCS): HORST with the shared nodes of
>   overlapping authentication paths sent only once. FORS.
> - **The choice and the reason.** FORS. It removes weak messages, because every index has its own tree. Against
>   Octopus, the SPHINCS+ team wrote that "the FORS signature size matches that of Octopus' worst case signature
>   size. At the same time, FORS gives more flexibility in the choice of k and t, and comes with a far simpler
>   signature and verification method" (version 3.1, Section 8.1.3).
> - **If we had chosen differently.** With HORST and the same k and t, FORS would be the larger and slower one: "k
>   trees of height log t have to be computed instead of one". But FORS's stronger security allows other values of
>   k and t, which "in the end leads to smaller signatures than for HORST" (same section). With Octopus, signatures
>   would vary in size, and every implementation would have to prepare for the worst case. With PORS the question is
>   open again: Abri and Katz (CRYPTO 2026) show that PORS with forced pruning "can improve upon SPHINCS+C ... in all
>   respects" (Section 26.11.2).
> - **Status.** Standard (FIPS 205); successors proposed (Section 26.11.2).

### 26.10.4 A tree too large to build: the hypertree

With FORS at the leaves, SLH-DSA-128s needs a tree of height h = 63: 2^63 FORS keys. (FIPS 205: a key pair contains
2^63, 2^64, 2^66 or 2^68 FORS keys, depending on the parameter set.) Nobody can build a tree of 2^63 leaves; key
generation for a single tree of height 32 already takes hours (Section 26.7.4). The repair is the one that leanXMSS
uses with two layers (Section 26.7.4), taken further: a **hypertree**.

A hypertree is d layers of XMSS trees, each of height h' = h/d. For 128s, d = 7 layers of height 9 (7 × 9 = 63).

- The single tree of the top layer has 2^9 = 512 leaves. Each leaf is a one-time key. The root of this tree is the
  public key.
- Each one-time key of a tree signs the root of one tree in the layer below. So the top layer certifies 512 trees,
  the next layer 512 × 512 trees, and so on.
- At the bottom layer, each one-time key signs the public key of one FORS key. The 2^63 bottom leaves certify 2^63
  FORS keys.
- The FORS key signs the message digest.

The one-time keys are **WOTS+**: the Winternitz signature of Section 26.3, with the checksum, and with a tweakable
hash (Section 26.5.4) in every chain step. FIPS 205 uses base 16 (lg_w = 4 bits per digit). For n = 16, that is 32
message chains and 3 checksum chains: len = 35.

```mermaid
flowchart TD
    PKR(["PK.root<br/>the public key"])
    T2["<b>layer 2: the top tree</b><br/>2^h' WOTS+ leaves"]
    T1["<b>layer 1: one tree</b><br/>of 2^h' trees"]
    T0["<b>layer 0: one tree</b><br/>of 2^(2h') trees"]
    F["<b>one FORS key</b><br/>of 2^h FORS keys"]:::shown
    D(["the message digest"])
    PKR -- "is the root of" --- T2
    T2 -- "one WOTS+ leaf signs<br/>the root of" --> T1
    T1 -- "one WOTS+ leaf signs<br/>the root of" --> T0
    T0 -- "one WOTS+ leaf signs<br/>the public key of" --> F
    F -- "signs" --> D
    classDef shown stroke-width:4px
```

The picture shows a hypertree of d = 3 layers, and only the trees that one signature passes through: one tree per
layer, each drawn as one box. Read it from the bottom up. The FORS key (thick border) signs the digest; a WOTS+ leaf
of a tree in layer 0 signs the FORS public key; the root of that tree is signed by a leaf in layer 1, and so on up
to the top tree, whose root is the public key.

Two facts make the hypertree work.

**Every secret comes from one seed.** Every WOTS+ chain start and every FORS secret is PRF(PK.seed, SK.seed, ADRS):
a pseudorandom function of the secret seed **SK.seed**, the public seed **PK.seed** and the address ADRS of the
value (Section 26.10.5). So the signer stores no tree. To sign, it rebuilds the k FORS trees and the d trees on the
path, and throws them away afterwards. Key generation builds only the top tree, to learn its root (FIPS 205,
Algorithm 18). The FIPS 205 private key is four n-byte values: SK.seed, **SK.prf** (a second secret, for the
randomiser of Section 26.10.5), and copies of PK.seed and PK.root. The public key is PK.seed and PK.root: 2n bytes,
32 bytes for n = 16.

**Every WOTS+ key in the hypertree signs one message only, however often it is used.** The root of a tree is a
fixed function of the seed and of the tree's address. So the WOTS+ key that certifies a tree signs the same root
every time a message lands under that tree, and signing the same value twice reveals nothing new (Section 26.6.2).
The same holds at the bottom: a WOTS+ key always signs the same FORS public key. The only key that signs different
messages is the FORS key. That is why only the bottom of the structure needs the few-time property, and why the
upper layers can use one-time keys without keeping any state. Section 26.11.3 shows what happens when a hardware
fault breaks this rule.

A hypertree signature carries d WOTS+ signatures and h path nodes, (h + d·len)·n bytes, and signing builds d trees of
2^h' leaves. Fewer layers give smaller signatures and slower signing. Section 26.10.6 shows the trade in numbers.

> **Design decision: a hypertree instead of one tree**
>
> - **The question.** How can 2^63 to 2^68 FORS keys share one public key that a signer can use without building
>   them all? Introduced by SPHINCS (2015), kept in SPHINCS+ and FIPS 205.
> - **The options.** (a) Goldreich's tree: in hypertree terms, h layers of height 1. (b) One tree of height h.
>   (c) d layers of height h/d. (d) One layer with a cached tree (the draft SP 800-230 sets, Section 26.11.2).
> - **The choice and the reason.** (c). The SPHINCS paper: "SPHINCS views Goldreich's construction as a hyper-tree
>   construction with h layers of trees of height 1, and generalizes to a hyper-tree with d layers of trees of
>   height h/d. This introduces a tradeoff between signature size and time controlled by the number of layers d."
>   SPHINCS-256 cut d from 60 to 12. SPHINCS+ 3.1: a hypertree "allows to trade speed for signature size".
> - **If we had chosen differently.** (a) gives signatures above 1 MB. (b) for 128s would save six of the seven WOTS+
>   signatures, 6 × 560 = 3,360 bytes (4,496 instead of 7,856, our arithmetic), but signing would need a tree of
>   2^63 leaves. Within (c), d = 22 (SLH-DSA-128f) gives 17,088 bytes and about 105,000 hash calls to sign, and
>   d = 7 (128s) gives 7,856 bytes and about 2.19 million (Section 26.10.6). (d) with h = 22 costs 1.15 billion calls
>   for key generation and 1.45 billion per signature unless the tree is cached (Section 26.11.2).
> - **Status.** Standard (FIPS 205); the one-layer sets are a draft (SP 800-230 ipd, April 2026).

### 26.10.5 Signing and verifying, step by step

Now the message. Two questions are open: how does the signer choose a FORS key without a counter, and how does the
verifier learn which key was chosen?

**The randomiser R.** The signer first computes a **message randomiser**

```text
R = PRF_msg(SK.prf, opt_rand, M)
```

an n-byte value that depends on the secret SK.prf, the message M and an optional random input opt_rand. In the
**hedged** variant, opt_rand is fresh randomness. In the **deterministic** variant, opt_rand = PK.seed, so the same
message always gives the same R and the same signature. FIPS 205 (Section 9.2): "The hedged variant is the default
and should be used on platforms where side-channel attacks are a concern". Why not a plain random R? SPHINCS+ 3.1
answers that a truly random R by default "would have caused the scheme to become susceptible to bad randomness. The
new method prevents this." With a PRF over a secret key, a weak random source still gives a pseudorandom R. Do not
confuse R with leanXMSS's randomiser ρ of Section 26.4: R is computed once, not ground.

**The digest chooses everything.** The signer hashes R with the public key and the message, and cuts the output
into three parts (FIPS 205, Algorithm 19):

```text
digest   = H_msg(R, PK.seed, PK.root, M)          (m bytes)
md       = first ceil(k·a/8) bytes                 -> k FORS leaf indices
idx_tree = next ceil((h - h')/8) bytes mod 2^(h-h') -> the tree of layer 0
idx_leaf = next ceil(h'/8) bytes mod 2^h'          -> the leaf in that tree,
                                                      that is, the FORS key
```

For 128s, m = ⌈14 × 12/8⌉ + ⌈54/8⌉ + ⌈9/8⌉ = 21 + 7 + 2 = 30 bytes, the value in FIPS 205's Table 2.

```mermaid
flowchart TD
    SK(["SK.prf and opt_rand"])
    M(["message M"])
    R["<b>R = PRF_msg</b><br/>n bytes, sent first<br/>in the signature"]
    H["<b>H_msg</b><br/>of R, PK.seed,<br/>PK.root and M<br/>m bytes"]
    MD["<b>md</b><br/>k numbers of a bits"]
    IT["<b>idx_tree</b><br/>h - h' bits"]
    IL["<b>idx_leaf</b><br/>h' bits"]
    FK["<b>one FORS key</b><br/>of 2^h FORS keys"]:::shown
    LV["one leaf in each<br/>of its k trees"]
    SK --> R
    M --> R
    R --> H
    M --> H
    H --> MD
    H --> IT
    H --> IL
    IT --> FK
    IL --> FK
    FK --> LV
    MD --> LV
    classDef shown stroke-width:4px
```

The picture follows one signature from the top. The message and R enter H_msg, whose output is cut into three
parts. The tree index and the leaf index together name one of the 2^h FORS keys (thick border), and md names one
leaf in each of its k trees.

The FORS key is chosen by the message itself, and R travels in the signature, so the verifier recomputes the same
choice. Nothing else is needed: no counter and no index field. SPHINCS+ calls this **verifiable index selection**.

**Signing** (FIPS 205, Algorithm 19):

```text
1. compute R; the signature starts with R
2. compute the digest; split it into md, idx_tree and idx_leaf
3. sign md with the FORS key at (idx_tree, idx_leaf); append SIG_FORS
4. recompute the FORS public key from SIG_FORS
5. for each layer from 0 to d-1: the WOTS+ key at the current leaf signs
   the current value; append its signature and the h' path nodes; the
   tree's root becomes the value for the next layer; the leaf of the next
   layer is the low h' bits of the tree index, the tree is the rest
6. signature = R || SIG_FORS || SIG_HT
```

**Verification** (Algorithm 20):

```text
1. reject unless the signature is exactly (1 + k(1 + a) + h + d·len)·n bytes
2. recompute the digest from R; split it as the signer did
3. recompute the FORS public key from SIG_FORS
4. for each layer: recover the WOTS+ public key from its signature, hash
   it into a leaf, climb h' path nodes to a root; that root is the value
   of the next layer
5. accept if the last root equals PK.root
```

The verifier, too, keeps no state. It learns nothing secret, and it needs nothing but the public key.

**The interface.** FIPS 205 does not sign M itself. Its signing function signs M' = toByte(0, 1) || toByte(|ctx|, 1)
|| ctx || M, where ctx is a **context string** of up to 255 bytes that an application chooses, so that its
signatures cannot be confused with signatures for another purpose under the same key. A second form, **HashSLH-DSA**
(pre-hash signing), signs a hash of the message and puts the identifier of the hash function into the prefix, after
the prefix byte 1 instead of 0: M' = toByte(1, 1) || toByte(|ctx|, 1) || ctx || OID || PH(M), where OID is the DER
encoding of the hash function's identifier and PH(M) the hash of the message (FIPS 205, Section 10.2.2). Pure signing
and pre-hash signing were separated after the initial public draft of 2023.

**Addresses and tweakable hashes.** Every hash call inside the structure, that is, every chain step, tree node,
compression and secret derivation, has the form F(PK.seed, ADRS, M): the public seed of the key, a 32-byte **address
(ADRS)** that names the position of the call, and the input. (FIPS 205, Section 4.1: F, H, T_l and PRF take an
address; the two message functions PRF_msg and H_msg do not.) FIPS 205 (Section 11.1) gives
the SHAKE form `F(PK.seed, ADRS, M1) = SHAKE256(PK.seed || ADRS || M1, 8n)`. The address holds the layer, the tree,
a type, and three words that depend on the type. The seven types (FIPS 205, Section 4.2):

| Type | Name | Used for |
|---|---|---|
| 0 | `WOTS_HASH` | WOTS+ chain steps |
| 1 | `WOTS_PK` | compressing a WOTS+ public key |
| 2 | `TREE` | nodes of the hypertree's XMSS trees |
| 3 | `FORS_TREE` | FORS tree nodes |
| 4 | `FORS_ROOTS` | compressing the k FORS roots |
| 5 | `WOTS_PRF` | deriving WOTS+ secrets |
| 6 | `FORS_PRF` | deriving FORS secrets |

Why so much care? Because of **multi-target attacks**. A preimage attack aims at one target value. The SPHINCS+
rationale: "If it suffices to break the given property for one out of many targets, the adversarial effort is
reduced by a factor of the number of targets." A stateless key produces a vast number of targets. Our arithmetic:
2^64 signatures of 491 values each (Section 26.10.6) are about 2^72.9 hash outputs. If all of them came from one
plain hash function, a search that may hit any one of them would cost about 2^(128 - 72.9), roughly 2^55 evaluations,
instead of 2^128 for one 16-byte target. With PK.seed and ADRS in every input, each target is the output of a
different function, and one guess can be tested against one target only. PK.seed separates keys from each other:
FIPS 205 added it to the PRF "in order to mitigate multi-key attacks". ADRS separates the positions inside one key.
Hülsing, Rijneveld and Song introduced this technique for XMSS in 2016 (ePrint 2015/1256); RFC 8391 keys every call
with values derived from the public seed and the address, and RFC 8554 puts a 16-byte key identifier and the node
number into every hash. This is the deeper reason behind the "domain separation" of Section 26.5.4: not only must
different uses not collide, but 2^73 targets must not be attackable as one.

Two more details complete the picture. FIPS 205 instantiates every parameter set twice, with SHAKE256 and with
SHA-256. The SHA2 sets compress the address to 22 bytes (**ADRSc**) to save a compression call, and at categories 3
and 5 they use SHA-512 for four of the functions (Section 26.11.3). And SPHINCS+ had two kinds of tweakable hash:
**robust** ones, which XOR the input with bitmasks generated from PK.seed and ADRS, and **simple** ones, which skip
the masks. "The 'simple' instances are faster" (SPHINCS+ 3.1, Section 7). FIPS 205 approves only simple sets, 12 in
all; their security argument models the hash function as a random oracle.

> **Try it.** `python sphincs.py` runs a small SPHINCS-like scheme with the structure of SLH-DSA. In its table 3c,
> two separate operating-system processes start from the same seed, keep nothing and do not talk to each other.

```text
3c. Two separate OS processes, same seed, no state, no coordination (toy)
process             message  FORS (tree, leaf)  sig B  SHA-256(sig)  verifies
-------  ------------------  -----------------  -----  ------------  --------
      A     pay Alice 1 ETH           (104, 7)   2784  5136ad2fa1ba       yes
      A  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes
      B       pay Bob 2 ETH            (2, 11)   2784  f66c568c685d       yes
      B  vote yes on slot 7           (104, 4)   2784  cfa24b1fdb3f       yes

Same public key in A and B, identical signatures on the shared message: yes
```

Both processes derive the same public key, and every signature verifies. On the shared message they produce the
same signature, byte for byte, because R and the FORS key are functions of the seed and the message. Different
messages land on different FORS keys, chosen by H_msg and recomputed by the verifier from R. This is the property
that Alice's phone and laptop need. (The toy signs deterministically and simplifies the addresses; the experiment's
README lists every difference from FIPS 205.)

> **Design decision: a random, verifiable index instead of a counter**
>
> - **The question.** How does a stateless signer choose its FORS key, and how does the verifier learn which one?
>   Changed between SPHINCS (2015) and SPHINCS+.
> - **The options.** (a) A counter, as in XMSS and LMS. (b) A pseudorandom index chosen by the signer and sent in the
>   signature (SPHINCS 2015). (c) Index and digest from one hash of R and the message (SPHINCS+). And for R: a truly
>   random value, or a PRF output that may include randomness.
> - **The choice and the reason.** (c), with R from a PRF. With (b), "the index appeared random to a verifier and it
>   was impossible to verify that the index was indeed generated that way. This allowed an adversary a multi-target
>   attack": Mallory maps a message to its leaf indices, looks for any FORS key whose revealed secrets already cover
>   them, and names that key's index. With (c), "selecting a message immediately also fixes the index", and the
>   index "would be redundant" in the signature (SPHINCS+ 3.1, Section 8.1.4). R from a PRF keeps signing safe with a
>   bad random source (Section 8.1.5).
> - **If we had chosen differently.** (a) brings back the state and the rollback forgery of Section 26.5.5. (b) would
>   let Mallory choose among all FORS keys that have signed: after 2^64 signatures a typical key has signed about
>   twice, and she needs only one whose revealed leaves cover her digest; (b) also costs an index field (the SPHINCS
>   paper: "one h bit index", 60 bits in SPHINCS-256; 8 bytes of its 41,000, by our arithmetic). The honest price of
>   (c): the signer cannot steer away from keys that have already signed often, so security depends on how often keys
>   collide, which is the reason for the signature limit. And deterministic signing lets an attacker make the signer
>   recompute exactly the same trees, which helps fault attacks (Section 26.11.3).
> - **Status.** Standard (FIPS 205), with hedged signing as the default. leanSPHINCS signs deterministically only.

### 26.10.6 Where the bytes come from

A signature is R, the FORS signature, and the hypertree signature, in that order:

```text
signature = n · (1 + k·(1 + a) + h + d·len)   bytes
            R    FORS         paths  WOTS+ signatures
```

Now the worked example, SLH-DSA-128s, with n = 16 and lg_w = 4:

```text
len1 = ceil(8n / lg_w) = ceil(128 / 4)          = 32 message chains
len2 = floor(log2(len1 · 15) / 4) + 1
     = floor(log2(480) / 4) + 1 = floor(2.23) + 1 = 3 checksum chains
len  = 32 + 3                                    = 35 chains

R                            1 value
FORS   k·(1 + a) = 14 × 13 = 182 values
paths  h         = 7 × 9   =  63 values
WOTS+  d·len     = 7 × 35  = 245 values
total                        491 values × 16 B = 7,856 bytes
```

The checksum needs 3 base-16 digits because its largest value is 32 × 15 = 480 (Section 26.3.4). The experiment
prints the same anatomy with the share of each part (`python sphincs.py`, table 4b):

```text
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

```mermaid
flowchart TD
    R["R<br/>16 B"]
    subgraph fors["FORS: 14 trees × (1 + 12) × 16 B = 2,912 B"]
        direction LR
        f0["tree 0<br/>secret 16 B<br/>path 192 B"] ~~~ fm["trees 1 to 12<br/>12 × 208 B"]
        fm ~~~ f13["tree 13<br/>secret 16 B<br/>path 192 B"]
    end
    subgraph l0["hypertree layer 0: 560 + 144 = 704 B"]
        direction LR
        w0["WOTS+ signature<br/>35 × 16 = 560 B"] ~~~ p0["path<br/>9 × 16 = 144 B"]
    end
    LM["layers 1 to 5<br/>5 × 704 = 3,520 B"]
    subgraph l6["layer 6, the top: 704 B"]
        direction LR
        w6["WOTS+ signature<br/>560 B"] ~~~ p6["path<br/>144 B"]
    end
    R ~~~ fors ~~~ l0 ~~~ LM ~~~ l6
```

The picture shows an SLH-DSA-128s signature in the order in which it is sent, from top to bottom: R, the FORS
signature (one secret and a 12-node path per tree), and the seven hypertree layers, of which the first and the last
are drawn in full. The sum is 16 + 2,912 + 704 + 3,520 + 704 = 7,856 bytes.

Two parts make up four fifths of the signature: the FORS authentication paths (34%) and the WOTS+ message chains
(46%). The part that people picture when they hear "Merkle tree", the 63 hypertree path nodes, is 13%. That is where
the successors of Section 26.11.2 attack: better few-time schemes shrink the first part, better one-time schemes the
second.

The same formula gives all twelve sets of FIPS 205; the experiment's size calculator reproduces every published
size (`python sphincs.py`, table 4a).

Table 26.5 - The SLH-DSA parameter sets of FIPS 205 (Table 2 there). Each row exists as a SHA2 set and a SHAKE set.

| Set | n | h | d | h' | a | k | lg_w | m | Category | Public key | Private key | Signature |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SLH-DSA-*-128s | 16 | 63 | 7 | 9 | 12 | 14 | 4 | 30 | 1 | 32 B | 64 B | 7,856 B |
| SLH-DSA-*-128f | 16 | 66 | 22 | 3 | 6 | 33 | 4 | 34 | 1 | 32 B | 64 B | 17,088 B |
| SLH-DSA-*-192s | 24 | 63 | 7 | 9 | 14 | 17 | 4 | 39 | 3 | 48 B | 96 B | 16,224 B |
| SLH-DSA-*-192f | 24 | 66 | 22 | 3 | 8 | 33 | 4 | 42 | 3 | 48 B | 96 B | 35,664 B |
| SLH-DSA-*-256s | 32 | 64 | 8 | 8 | 14 | 22 | 4 | 47 | 5 | 64 B | 128 B | 29,792 B |
| SLH-DSA-*-256f | 32 | 68 | 17 | 4 | 9 | 35 | 4 | 49 | 5 | 64 B | 128 B | 49,856 B |

The **security category** says how hard a set is to break, measured against a generic block cipher with a given key
size; FIPS 205 claims category 1 for the sets with n = 16, category 3 for n = 24 and category 5 for n = 32. The
private-key sizes are 4n, the public-key sizes 2n (SPHINCS+ 3.1, Table 8).

**Small or fast.** Each security level comes in two shapes. The **"s" sets** (small) have few layers of tall trees;
the **"f" sets** (fast) have many layers of short trees and more FORS trees. For category 1, in hash calls by the
experiment's exact formulas (table 3b for 128s; the same formulas, our arithmetic, for 128f), and in measured cycles
from the SPHINCS+ 3.1 benchmarks (SHA2, AVX2 implementation, one core of a 3.1 GHz Intel Xeon E3-1220):

| | SLH-DSA-128s | SLH-DSA-128f |
|---|---|---|
| layers × height | 7 × 9 | 22 × 3 |
| FORS trees × height | 14 × 12 | 33 × 6 |
| signature | 7,856 B | 17,088 B |
| key generation, hash calls | 287,743 | 4,495 |
| signing, hash calls | 2,186,223 | 105,197 |
| verification, hash calls (worst case) | 3,929 | 11,871 |
| signing, cycles (time at 3.1 GHz) | 644,740,090 (0.21 s) | 33,651,546 (0.011 s) |
| verification, cycles (time at 3.1 GHz) | 861,478 (0.28 ms) | 2,150,290 (0.69 ms) |

The fast set signs about 19 times faster and is 2.2 times larger, and it verifies about 2.5 times more slowly,
because it has 22 WOTS+ signatures to check instead of 7. For a network, where every node verifies and few nodes
sign, "s" is the natural choice; "f" exists for signers that cannot wait.

**On the wire.** A 128s signature of 7,856 bytes fills more than six packets of the 1,280 bytes that every IPv6 path
must carry (7,856 / 1,280 = 6.1), before any header; a 128f signature fills more than thirteen. A leanXMSS signature
already needs two (Section 26.13). An Ethereum transaction signed this way carries the signature through every hop
of the transaction pool, which is the subject of Chapter 39.

### 26.10.7 What it costs to sign and to verify

The experiment runs its SPHINCS-like scheme with the shape of 128s and counts every hash call (`python sphincs.py`,
table 3b; S is the sum of the signed WOTS+ digits, which the verifier does not have to walk):

```text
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
```

Key generation builds the top tree: 512 leaves of 35 chains with 16 calls each (15 steps and the secret) plus the
compression of each WOTS+ key, and 511 inner nodes, 287,743 calls. Signing rebuilds the 14 FORS trees (172,018
calls) and seven trees of the hypertree (7 × 287,743 = 2,014,201). Verification walks the rest of each chain from
the signed position, 2,159 calls for this message and 3,929 at most. So signing costs about a thousand times more
than verifying. The experiment's hash calls equal the FIPS 205 structure for key generation; for signing, FIPS 205
differs by a few calls (the README explains why). In optimised code a 128s signature takes about 0.21 s (AVX2,
table above), against 1.42 s for the Python toy.

How does this compare with leanXMSS's 186 Keccak permutations (Section 26.8.4)? The units differ: one SLH-DSA call
over a long input, such as the compression of 35 chain ends, costs several compressions of SHA-256. The Blockstream
report on SLH-DSA parameters counts in SHA-256 compressions: 2,193 on average and 3,893 in the worst case to verify
128s. That is more than ten times the 186 permutations of leanXMSS, in a different primitive; the ratio, not the
unit, is the point. The cost sits in the chains: seven layers of 35 base-16 chains are up to 7 × 35 × 15 = 3,675
chain steps. leanSPHINCS changes exactly this part (Section 26.11.2): it uses WOTS+C with 4-position chains and a
target sum, 64 chain steps per layer and three layers, and verifies with 515 Keccak permutations in total.

Signing is the expensive side. For a server that signs a transaction now and then, 0.21 s does not matter. For a
hardware wallet it does: Chapter 39 records 6 minutes for SLH-DSA on a 70 MHz wallet with 64 KB of memory, and the
Blockstream report notes that "even a hardware wallet takes 2–3 seconds to produce an SLH-DSA signature".

### 26.10.8 The limit of 2^64 signatures

The **signature limit** of a parameter set is the number of signatures per key up to which its stated security
holds. Why is there a limit at all? Every signature lands on a random FORS key, so the more signatures a key pair
has made, the more often some FORS key has been used several times, and the more leaves of that key are revealed.
A forgery must find a digest that hits only revealed leaves of some FORS key. The SPHINCS+ 3.1 specification
(Section 9) sums this chance over the number γ of times that the attacked FORS key has been used among q signatures:

```text
bits = -log2( sum over γ of
              (1 - (1 - 1/t)^γ)^k                forgery after γ uses
            × C(q, γ) (1 - 2^-h)^(q-γ) 2^(-hγ) ) chance of exactly γ uses
```

The experiment evaluates the sum exactly (`python sphincs.py`, table 5a):

```text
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
```

At the stated limit of 2^64 signatures, the generic attack still faces 133.7 bits. A typical FORS key has then
signed about twice (q/2^h = 2), but most of the forgery chance (column "main g") comes from the rare keys that have
signed 6 to 13 times. The column "+2^-8n" adds the chance of guessing a 16-byte hash value, which caps
every set with n = 16 at 128 bits; the quantum column is the specification's convention of half the bits, not an
analysis. (SPHINCS+ 3.1's Table 3 lists 133 bits for 128s. The experiment finds all six values of that table equal to
this sum, rounded down, when 1 - (1 - 1/t)^γ is replaced by γ/t, the approximation that the specification itself
suggests; table 5f.) Beyond the limit security falls smoothly: 116.7 bits
at 2^66, 94.8 at 2^68, 43.0 at 2^72. There is no point at which the scheme breaks at once.

How much is 2^64? FIPS 205, footnote 22: "If a key pair were used to sign 10 billion (10^10) messages per second, it
would take over 58 years to sign 2^64 messages." For any real signer the limit is out of reach, and that is its
purpose. Section 26.11.2 shows what changes when the limit is lowered to a number that a busy signer can reach.

> **Design decision: the limit of 2^64 signatures per key**
>
> - **The question.** Up to how many signatures per key must a stateless parameter set keep its security? Fixed at
>   2^64 for SPHINCS+ and in FIPS 205 (2024); lower limits drafted and proposed since.
> - **The options.** 2^64 (FIPS 205); 2^40 (the Bitcoin proposals of Section 26.11.2); 2^30 (leanSPHINCS) or 2^24
>   (debated for Ethereum accounts, Chapter 39; the draft SP 800-230); 2^16 and 2^10 (asked for in public comments on
>   SP 800-230 by MTG and discussed by PQShield).
> - **The choice and the reason.** FIPS 205 chose 2^64. Its sets "were designed to meet certain security strength
>   categories defined by NIST in its original Call for Proposals ... when each key pair is used to sign at most
>   2^64 messages", a number that no real signer reaches (footnote 22, above). In our reading, the practical effect
>   is that nobody has to count. Its footnote 20 already announced "additional parameter sets" in SP 800-230,
>   "more limited in the number of signatures". The draft that followed (13 April 2026) has six sets with "a strict
>   limit of 2^24 signatures per signing key", "tailored for use cases that require fast verification and reduced
>   signature sizes, such as the signing of software, firmware, and digital certificates", and "not approved for
>   general-purpose use".
> - **If we had chosen differently.** At 2^24, category 1 needs 3,856 bytes instead of 7,856 (49%), but signing costs
>   1.45 billion hash calls unless the hypertree is cached (Section 26.11.2). With new few-time and one-time parts,
>   Kudinov and Nick report 3,440 bytes at 2^30. The other side of the trade: a limit that a signer can reach must be
>   counted, and a custodian signing 70,000 transactions a day passes 2^24 in about 240 days (16,777,216 / 70,000).
>   Counting is a small state of its own. With 2^64, about half of a 128s signature pays for headroom that most
>   users never need.
> - **Status.** 2^64: standard (FIPS 205). 2^24: draft (SP 800-230 ipd; still a draft on 2 December 2026). 2^30:
>   specified for leanSPHINCS in the leanVM repository. 2^40: proposed (Bitcoin).

> **History.** SPHINCS (Bernstein, Hopwood, Hülsing, Lange, Niederhagen, Papachristodoulou, Schneider, Schwabe,
> Wilcox-O'Hearn; EUROCRYPT 2015) introduced the few-time key under each leaf and the hypertree. Its instance
> SPHINCS-256 used h = 60, d = 12, HORST with t = 2^16 and k = 32, and the BLAKE and ChaCha primitives; a signature was
> 41,000 bytes and the public key 1,056 bytes. Gravity-SPHINCS (Aumasson and Endignoux, 2017) brought PORS and
> Octopus, about 30 KB. SPHINCS+ (paper at CCS 2019) replaced HORST by FORS, added tweakable hashes and verifiable
> index selection, and compressed each WOTS+ public key with one call instead of a tree; its round-2 version added the
> "simple" hashes. In 2020 a flaw in its tight security proof was found, and in 2022 the proof was repaired (Section
> 26.11.3). Version 3.1 (10 June 2022) became the basis of FIPS 205: a draft on 24 August 2023, the final standard on
> 13 August 2024. FIPS 205 changed a few details: two new address types for deriving secrets, PK.seed as an input to
> the PRF, SHA-512 in four functions at categories 3 and 5, R and PK.seed as inputs to the MGF1 step of H_msg in the
> SHA2 sets (against multi-target long-message second-preimage attacks), a new way to read the FORS indices from the
> digest (not compatible with the round-3 reference code), the context string, and only the twelve "simple" sets.

## 26.11 The family today: standards, smaller signatures, and what goes wrong

Section 26.10 followed one line, from SPHINCS to FIPS 205. Around it a family has grown: two older standards for
stateful signatures that industry already uses, a stream of work on smaller stateless signatures, and a list of
attacks that every implementer must know. This section surveys all three. Statuses are as of 2 December 2026.

### 26.11.1 The standardised stateful schemes

Two stateful designs were written down long before Ethereum's: XMSS and LMS. Both are trees of one-time keys with a
counter, as in Section 26.5, and both have a multi-tree form that works like the hypertree of Section 26.10.4, but
with a counter instead of a random index.

**XMSS and XMSS^MT.** RFC 8391 (May 2018; Huelsing, Butin, Gazdag, Rijneveld, Mohaisen) is a document of the IRTF
with the category "Informational": a careful description, not an Internet standard. An XMSS signature is
4 + n + len·n + h·n bytes: the index, the randomness r of Section 26.5.2, a WOTS+ signature with base 16, and the
path. **XMSS^MT** (multi-tree XMSS) stacks d layers of XMSS trees, with an index of ⌈h/8⌉ bytes. The largest single
set, XMSSMT-SHA2_60/3_256, allows 2^60 signatures: 8 + 32 + 3 × 2,144 + 60 × 32 = 8,392 bytes.

**LMS and HSS.** RFC 8554 (April 2019; McGrew, Curcio, Fluhrer), also an Informational IRTF document, from its
Crypto Forum Research Group. **LMS** (Leighton-Micali Signatures) is a Merkle tree of **LM-OTS** one-time keys, a
Winternitz variant; **HSS** (the Hierarchical Signature System) stacks up to 8 LMS trees. An LM-OTS signature is
4 + n·(p + 1) bytes for p chains: 8,516, 4,292, 2,180 or 1,124 bytes for 1, 2, 4 or 8 bits per digit (the types W1,
W2, W4, W8). LMS trees have heights 5, 10, 15, 20 or 25. Every hash includes a 16-byte key identifier I and the
number of the node or leaf, the LMS answer to multi-target attacks. The bytes of HSS with one level, h = 20, W8:

```text
number of signed public keys     4
leaf index q                     4
LM-OTS signature (W8)        1,124   = 4 + 32 × (34 + 1)
LMS type                         4
path                           640   = 20 × 32
total                        1,776 bytes
```

Table 26.6 - Selected standardised stateful parameter sets (n = 32 bytes, SHA-256; RFC 8391 Tables 3 and 5, RFC 8554
Table 3, timings on a 3.3 GHz Xeon).

| Parameter set | Signatures per key | Signature | Cost noted in the RFC |
|---|---|---|---|
| XMSS-SHA2_10_256 | 2^10 | 2,500 B | key generation 1,238,016 calls; signing 5,725; verification 1,149 |
| XMSS-SHA2_20_256 | 2^20 | 2,820 B | key generation about 1,268 × 10^6 calls; signing 11,455; verification 1,159 |
| XMSSMT-SHA2_20/2_256 | 2^20 | 4,963 B | |
| XMSSMT-SHA2_60/3_256 | 2^60 | 8,392 B | |
| LMS, h = 15, W8 (HSS, one level) | 2^15 | 1,616 B | key generation 6 s |
| LMS, h = 20, W8 (HSS, one level) | 2^20 | 1,776 B | key generation 3 min |
| LMS, h = 25, W8 (HSS, one level) | 2^25 | 1,936 B | key generation 1.5 h |
| HSS, two levels 20/10, W8 | 2^30 | 3,332 B | |
| HSS, two levels 25/15, W8 | 2^40 | 3,652 B | "34 years" of signing at 1,000 per second |

On the same machine without multithreading, LMS signs a short message in about 4 ms and verifies in about 2.6 ms;
these times are for a two-level set, and the RFC notes that one level would about halve the verification time.
Note how small the LMS signatures are: with 8 bits per digit (base 256, Section 26.3.4) the one-time signature has only
34 chains, and the RFC accepts the cost of chains with 255 steps.

**NIST SP 800-208** (October 2020; Cooper, Apon, Dang, Davidson, Dworkin, Miller) approves LMS, HSS, XMSS and XMSS^MT
for use, with SHA-256, SHA-256/192, SHAKE256/256 and SHAKE256/192 (the 192-bit outputs give 2^96 collision
resistance). It treats the state as a hardware problem:

- signing must happen in a cryptographic module validated at FIPS 140 Level 3 or higher;
- private keys must not be exported, "even in encrypted form";
- the leaf index must be written to non-volatile memory *before* the signature is released;
- each tree root is signed only once, and monotonic counters are recommended.

It also states its scope without diplomacy: "Stateful HBS schemes are not suitable for general use because they
require careful state management that is often difficult to assure". They are meant for applications where a
signature scheme is needed "in the near future", "the implementation will have a long lifetime", and changing the
scheme after deployment is not practical: "An application that may fit this profile is the authentication of
firmware updates for constrained devices."

**CNSA 2.0.** The US National Security Agency's algorithm suite for national security systems (NSS), in its FAQ
version 2.1 of December 2024, approves LMS and XMSS for software and firmware signing and recommends LMS with
SHA-256/192. Signers that are NSS must sign according to SP 800-208, which requires validated hardware, and the
FAQ adds that one "should implement signing and state management in hardware, such as an HSM". Two details surprise
most readers. The multi-tree forms **HSS and XMSS^MT are not allowed**. And stateless signatures are out: "SLH-DSA ...
is not part of CNSA and is not approved for any use in NSS", while the lattice scheme ML-DSA-87 is approved for any use.
Its dates: new acquisitions from 1 January 2027, old ones phased out by 31 December 2030, the suite mandated by 31
December 2031, and every NSS quantum-resistant by 2035.

**Deployments**, only those verified in the sources: OpenSSL 3.5.0 (8 April 2025) added ML-KEM, ML-DSA and SLH-DSA;
OpenSSL 3.6.0 (1 October 2025) added "LMS signature verification support as per [SP 800-208]", verification only.
The QRL blockchain has used its own stateful XMSS since December 2016; its README says that its parameters "predate
NIST's standardization in SP 800-208" and are "QRL-specific".

**How these differ from Ethereum's generalised XMSS.** Four differences.

- **Where the state lives.** RFC 8391 and RFC 8554 keep a counter on the signer's storage, and SP 800-208 polices it
  with hardware and ordering rules. Ethereum's validators bind the leaf to the slot or epoch, so the state is the
  clock, and reusing a leaf is a double vote that is already slashable (Sections 26.6 and 26.7).
- **The encoding.** The standards use a Winternitz checksum; leanXMSS uses a target-sum encoding (Section 26.4).
- **Hash and size.** The standards use SHA-256 or SHAKE256 with 24- or 32-byte values; leanXMSS uses Keccak-256 cut
  to 16 bytes.
- **Interoperability.** None of the leanXMSS parameter sets is in RFC 8391, RFC 8554 or SP 800-208. A library that
  verifies RFC 8391 signatures does not verify leanXMSS signatures, and the reverse.

> **Common mistake.** "SLH-DSA is built from XMSS trees, so an XMSS library can check its layers," or "leanXMSS is
> XMSS, so SP 800-208 approves it." Three different things are called XMSS: the XMSS of RFC 8391 and SP 800-208; the
> XMSS layers inside SLH-DSA, of which FIPS 205 says in footnote 2 that they "are not the same as the WOTS+ and XMSS
> schemes in RFC 8391 and SP 800-208"; and Ethereum's leanXMSS. They are not interoperable, and their sizes cannot be
> compared without saying which one is meant.

> **Design decision: why NIST approved both a stateful and a stateless family**
>
> - **The question.** Should a standard body approve hash-based signatures that need state, ones that do not, or
>   both? NIST answered in two steps: SP 800-208 (October 2020) and FIPS 205 (August 2024).
> - **The options.** (a) Only stateful schemes: small and fast, but with state. (b) Only stateless schemes: no state,
>   but large and slow to sign. (c) Both, each for its own use.
> - **The choice and the reason.** (c). SP 800-208 approves the stateful schemes for a narrow profile, needed soon,
>   long-lived, not replaceable, "the authentication of firmware updates for constrained devices", and says they
>   "are not suitable for general use". FIPS 205 is the general-purpose hash-based standard, and it separates its own
>   components from the stateful ones (footnote 2).
> - **If we had chosen differently.** With (b) alone, a firmware signer that signs a few thousand images in its life
>   would carry 7,856-byte signatures where 1,776 bytes suffice (LMS, h = 20, W8), about 4.4 times more, in boot code
>   that may verify them on every start. With (a) alone, every general signer would carry the state problem of
>   Section 26.5.5. The split also shows in practice: CNSA 2.0 takes only the stateful side, and only its single-tree
>   forms; OpenSSL ships SLH-DSA signing (3.5) but only LMS verification (3.6).
> - **Status.** Both standard: SP 800-208 (2020), FIPS 205 (2024). Ethereum makes the same split for its own reasons:
>   stateful leanXMSS for validators, stateless leanSPHINCS for accounts (Section 26.12, Chapter 39).

### 26.11.2 Smaller stateless signatures

The smallest standard stateless signature is 7,856 bytes. There are two ways to shrink it: lower the signature
limit, so that a smaller structure suffices, or build better one-time and few-time parts.

**Lowering the limit.** Kölbl and Philipoom (ePrint 2022/1725, December 2022) proposed parameter sets compatible with
SPHINCS+ for fewer than 2^64 signatures, with the OpenTitan firmware signer as a case study, and observed that
"security degrades slowly if one exceeds the limits". Fluhrer and Dang ("Smaller Sphincs+", ePrint 2024/018) gave a
simpler formula for security against the number of signatures and searched the parameter space. NIST then published
the initial public draft (ipd) of **SP 800-230**, "Additional SLH-DSA Parameter Sets for Limited-Signature Use Cases"
(Dang and Moody, 13 April 2026), with six sets limited to 2^24 signatures. Each row exists with SHA2 and with SHAKE:

| Set (SP 800-230 ipd) | n | h | d | h' | a | k | lg_w | m | Category | Public key | Signature |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SLH-DSA-*-128-24 | 16 | 22 | 1 | 22 | 24 | 6 | 2 | 21 | 1 | 32 B | 3,856 B |
| SLH-DSA-*-192-24 | 24 | 21 | 1 | 21 | 25 | 9 | 3 | 32 | 3 | 48 B | 7,752 B |
| SLH-DSA-*-256-24 | 32 | 21 | 1 | 21 | 25 | 12 | 2 | 41 | 5 | 64 B | 14,944 B |

The shape is new. There is no hypertree (d = 1): one XMSS tree of height 21 or 22. The chains are short (lg_w = 2
or 3 bits per digit), so there are more of them. And there are few, very tall FORS trees (a = 24 or 25). The bytes of
128-24 by the formula of Section 26.10.6: 16 × (1 + 6 × 25 + 22 + 1 × 68) = 16 × 241 = 3,856.

The price is signing time. A tree of 2^22 leaves must be built for every signature, unless the signer keeps it. By the
experiment's exact formulas, a 128-24 signature costs 1,451,229,181 hash calls, of which 301,989,884 are the FORS
part (table 2a), and key generation costs 1,149,239,295 (the totals follow from the formulas of table 3b, with
T = 2^22 × (68 × 4 + 1) + 2^22 - 1). That agrees with the
1.45 billion reported to Ethereum's transaction-signature call PQTS #14 (Chapter 39) and is close to the "1,460M" of
Fluhrer's public comment for Cisco. The draft therefore says that "an implementation may optionally cache some
specific levels ... or the whole hypertree". With the tree cached, only the FORS part remains: about 302 million
calls in Fluhrer's count, and those cannot be cached, because each signature uses other FORS trees.

The public comments, compiled by NIST on 1 July 2026, show how far from final the draft is. The NSA wrote that it
does "not have a use case for SLH-DSA". It suggested a cushion above 2^24, rate limiting of signatures, and "weaker
forms of restrictions from SP 800-208", such as use only in physical modules and no key export except for secure
backup, and it asked for the paragraph on caching to be removed. Cisco proposed other shapes (for category 1:
h = 28, a = 21, k = 6, 3,664 bytes). MTG asked for 2^16 sets, PQShield noted that about 400 bytes more could be saved at
2^10, and Bank of America counted 8,388,607 tree-node computations (calls of `xmss_node`) at key generation for the
tallest new tree, against 1,023 for the tallest tree of FIPS 205. FIPS 205 had announced SP 800-230 in 2024, in its
footnote 20 and in a reference marked "Forthcoming". On 2 December 2026 it is still the initial public draft.

**Past the limit.** What happens to a key that signs more than its limit? The experiment evaluates the formula of
Section 26.10.8 for four sets, counted in doublings of q past each set's own limit (`python sphincs.py`, table 5g):

```text
5g. Past the stated limit: bits after +x doublings of q (sum only)
        set  limit     +0     +1     +2     +3     +4     +6    +8
-----------  -----  -----  -----  -----  -----  -----  -----  ----
       128s   2^64  133.7  125.9  116.7  106.3   94.8   69.4  43.0
     128-24   2^24  128.6  124.0  118.9  113.4  107.7   95.9  84.0
    SHRINCS   2^40  130.2  127.7  124.8  121.5  117.7  107.9  94.8
leanSPHINCS   2^30  129.8  111.9   92.3   71.7   51.1   15.8   0.6
```

The reduced sets do not fall off a cliff. 128-24 loses about 4.6 to 5.7 bits per doubling (107.7 bits after four
doublings, at 2^28), less than 128s, which loses 8 to 13 (94.8 after four). The SHRINCS set loses 2.5 to 4 bits per
doubling over the first four. Only leanSPHINCS falls steeply, by 18 to 21 bits per doubling: 51.1 bits after four.
The reason is its shape. It has only 2^26 FORS keys, so at its limit of 2^30 each key has signed about 16 times on
average, and its FORS keys are many short trees (k = 24, a = 10), which lose about 24 bits for each doubling of the
uses (table 2c). The experiment also recovers Fluhrer's "overuse" figures exactly: 128-24 keeps 112 bits up to
2^27.25 signatures (table 5c).

So the difference between the standard and the reduced sets is the margin, not the slope. Nobody reaches 2^64, but a
busy signer can pass 2^24 or 2^30. That is why the NSA asks for a cushion, for rate limiting and for weaker forms of the
SP 800-208 restrictions: a limit that can be reached brings back a small piece of state.

**Better parts.** The other lever is the one-time and few-time signatures themselves.

- **SPHINCS+C** (Kudinov, Hülsing, Ronen, Yogev; ePrint 2022/778) introduced **WOTS+C** and **FORS+C**. The abstract:
  "there are predefined specific subsets of messages for which the WOTS+ and FORS signatures ... can be compressed
  ... We sign a hash of the message concatenated with a counter that was chosen such that the hashed value is in the
  subset." For WOTS+C the subset is the set of digit vectors with a fixed sum: the target-sum idea of Section 26.4,
  which removes the checksum chains. This paper is where the name WOTS+C of leanXMSS and leanSPHINCS comes from. The
  result for 128s: 6,304 bytes instead of 7,856, about 20% less, "while still reducing the signer's running time".
  The ePrint page lists the paper as a preprint.
- **SPHINCS-α** (Zhang, Cui, Yu; CRYPTO 2023) uses a constant-sum WOTS+ that its authors call "size-optimal not only
  under Winternitz's OTS framework, but also among all tree-based OTS designs".
- **Forced pruning (FP)** grinds the message randomness until the revealed leaves of a few-time key share many
  authentication nodes, so that the signature needs few of them. Abri and Katz apply it to PORS (PORS+FP; ePrint
  2025/2069, CRYPTO 2026) and report that it "can improve upon SPHINCS+C ... in all respects", with signatures up to
  20% smaller than the Fluhrer-Dang sets. Two preprints of 2026 refine it: bucket thinning (BPORS+FP, ePrint
  2026/1328), 22% to 26% smaller on the SP 800-230 sets, and short hash chains at the leaves with blockwise pruning
  (BPORS-C+BFP, ePrint 2026/2374), 32.5% to 36.5% smaller on three limited-use settings.

**The Bitcoin line of work.** Bitcoin has the same problem as Ethereum's accounts, and its researchers moved in
parallel.

- Kudinov and Nick (ePrint 2025/2203; announced on the bitcoindev list on 8 December 2025): "Standard SPHINCS+
  signatures are almost 8KB. ... SPHINCS+ is designed to support up to 2^64 signatures. We argue that this bound can
  be set lower for Bitcoin use-cases." With WOTS+C, FORS+C and PORS+FP they report 4,036 bytes at 2^40 signatures,
  3,440 at 2^30 and 3,128 at 2^20. They argue that NIST category 1 is enough, and they leave open "Should multiple
  schemes with different signature limits be standardized?" and "Is there value in supporting stateful schemes
  alongside stateless ones?"
- **SHRINCS** (Delving Bitcoin topic 2158, from 11 December 2025) answers the second question with yes. One public key
  commits to a stateful key and a stateless key. A device whose state is intact signs statefully, with an XMSS tree
  whose shape the signer chooses (FXMSS). In its unbalanced form the q-th one-time key sits at depth q, so early
  signatures are short and each later one is longer; the balanced form gives constant, larger signatures.
  A device restored from its seed marks its state as lost and signs only statelessly. In the draft specification of 30
  November 2026 the public key is 48 bytes, stateful signatures are 548 to 4,619 bytes, and the stateless signature is
  5,777 bytes: one indicator byte and an SLH-DSA-like set with h = 45, d = 5, h' = 9, k = 10, a = 13, lg_w = 4 and a
  budget of 2^40 signatures. A draft security analysis of 24 November 2026 gives 121.4 to 122.7 bits classically,
  resting on three conjectures and, in its authors' words, "not been sufficiently peer reviewed yet". SHRINCS has no BIP
  number.
- **BIP-360** is often cited as "Bitcoin's post-quantum signature proposal". It is no longer one. Its version 0.12.1
  (last commit 3 August 2026) is called Pay-to-Merkle-Root (P2MR) and defines an output type without any post-quantum
  signature scheme; its changelog records how it moved from XMSS to Dilithium in 2024 and to its present name on
  10 February 2026.

**Ethereum's leanSPHINCS.** The leanVM repository specifies Ethereum's stateless scheme for accounts (commit
`3af32c76`, file `doc/lean_sphincs/main.tex`, last changed on 29 November 2026): "LeanSPHINCS is inspired by
SLH-DSA: it runs on Keccak-256, with WOTS+C one-time signatures and a three-layer hypertree. It follows FIPS 205
except where Section 2 says otherwise." The departures:

- Keccak-256 with Ethereum's padding, cut to n = 16 bytes, for every hash;
- WOTS+C with 2 bits per digit: v = 64 chains of 4 positions whose digits sum to T = 128, and a 4-byte counter per
  layer that the signer searches (up to 2^32 tries);
- three layers of heights 8, 8 and 10 (h = 26); FORS with k = 24 trees of height a = 10; m = 34;
- one 32-byte seed as the whole secret key; deterministic signing only, under the fixed context string
  `leanSPHINCS`; a lifetime of 2^30 signatures per key.

Its bytes and its verification cost, from the specification:

```text
signature = R + FORS + WOTS+C + paths
          = 16 + 24 × 11 × 16 + 3 × (4 + 64 × 16) + 26 × 16
          = 16 + 4,224 + 3,084 + 416 = 7,740 bytes

verify    = 2 (H_msg) + 264 (FORS trees) + 4 (FORS roots)
          + 3 (encodings) + 216 (chains and leaves) + 26 (paths)
          = 515 Keccak-f permutations, the same for every signature
```

FORS is more than half of the signature (4,224 of 7,740 bytes) and of the verification (264 + 4 of 515). With
ordinary WOTS+ checksums at 2 bits per digit (68 chains), the hypertree part would be 180 bytes larger, 7,920 bytes
in total (our arithmetic). Key generation costs 271,361 permutations and signing about 5.25 × 10^5, including about
14,670 encoding tries per layer. The specification targets an attack probability of (q + c)/2^127 for up to 2^30
signatures, with a Lean proof of the bound for 1,182,000,000 signatures (about 2^30.14), and about 64 quantum bits as
a target, not a proof. Its leanVM benchmark (README, commit `f9182f4f`, 23 November 2026): 500 leanSPHINCS signatures
aggregated in 0.722 s on an Apple M4 Max, with a 285.6 KiB proof.

The scheme is young, and its history is short:

| leanVM commit | Date | Signature | Verification | Lifetime | Structure |
|---|---|---|---|---|---|
| `990b935` | 2026-10-29 | 4,276 B | 267 permutations | "up to 1.3B signatures" | one Merkle tree of one-time keys, each signing a few-time key that is "not FORS but a two-level forest of small WOTS keys" |
| `1753fde3` (#655) | 2026-11-04 | 7,740 B | 492 permutations | 2^30 | FORS and a three-layer hypertree |
| `5e3ade21` (#662) | 2026-11-08 | 7,740 B | 515 permutations | 2^30 | "closer to FIPS205": the present structure |

EIPs pull request #12616, opened on 4 November 2026 and still open on 2 December 2026, adds leanSPHINCS to the frame
transactions of EIP-8141 as scheme `0x3`, priced at 12,600 gas from the 492 permutations of the specification of that
day. At the same rate, 515 × 25.5 = 13,132.5 gas (our arithmetic). A second open pull request (#12644) would raise the
gas limit for verification in EVM code to 300,000, after measuring 145,000 to 155,000 gas for SLH-DSA-SHA2-128-24 and
noting that the "standard SLH-DSA-128s set is not covered ... it is expected to be above 300k". Chapter 39 follows the
account side: the lifetime debate between 2^24 and 2^30 (Section 39.8), the planned sig.golf competition, and what
7,740-byte signatures do to the transaction pool.

> **Design decision: leanSPHINCS moves from a WOTS forest to the FIPS 205 shape**
>
> - **The question.** Which structure should Ethereum's stateless account signature have? Changed in leanVM between
>   29 October and 8 November 2026.
> - **The options.** (a) The design of `990b935`: the shape of SLH-DSA-128-24, one Merkle tree of one-time keys, each
>   signing a few-time key built as "a two-level forest of small WOTS keys", an idea that the specification credits
>   to sig.golf.
>   (b) The FIPS 205 structure with Keccak and WOTS+C: FORS under a three-layer hypertree.
> - **The choice and the reason.** (b). The commit titles say "new sphincs parameters" and "leanSphincs closer to
>   FIPS205"; the sources read for this book give no further reason.
> - **If we had chosen differently.** (a) was 4,276 bytes and 267 permutations; (b) is 7,740 bytes and 515
>   permutations, 81% larger and about twice the verification work, for a similar lifetime of about a billion
>   signatures. What (b) gains, in our reading, is the structure that FIPS 205's analysis and twelve standard sets
>   already cover. Tables in other documents that use 4,276 bytes describe a design that is no longer in leanVM
>   (Chapter 39 keeps it as a marked historical row).
> - **Status.** Specified in leanVM `doc/lean_sphincs`; the README says "This is not the definitive parameter set".
>   Proposed for EIP-8141 in EIPs PR #12616 (open).

**Size against limit.** Table 26.7 puts the published parameter sets side by side, stateless and stateful, ordered by
their signature limit.

Table 26.7 - Signature size against the signature limit, published parameter sets only (status on 2 December 2026).

| Limit | Scheme | Kind | Signature | Status | Source |
|---|---|---|---|---|---|
| 2^64 | SLH-DSA-128s / 128f | stateless | 7,856 / 17,088 B | standard | FIPS 205 |
| 2^64 | SPHINCS+C, 128-bit | stateless | 6,304 B | paper (preprint) | ePrint 2022/778 |
| 2^60 | XMSSMT-SHA2_60/3_256 | stateful | 8,392 B | standard | RFC 8391; SP 800-208 |
| 2^50 (analysis point) | SPHINCS-256 | stateless | 41,000 B | paper (2015), superseded | SPHINCS paper |
| 2^40 | SHRINCS stateless set (Blockstream candidate 1) | stateless | 5,776 B + 1 indicator byte | proposal | SHRINCS draft; Blockstream report |
| 2^40 | Blockstream candidate 2 | stateless | 5,712 B | proposal | Blockstream report |
| 2^40 | Kudinov-Nick | stateless | 4,036 B | paper (preprint) | ePrint 2025/2203 |
| 2^32 | leanXMSS (leaf = slot) | stateful | 2,404 B | specified (draft) | leanVM `doc/lean_xmss` |
| 2^30 | leanSPHINCS | stateless | 7,740 B | specified (draft); EIPs PR #12616 open | leanVM `doc/lean_sphincs` |
| about 2^30.3 | leanSPHINCS at `990b935` | stateless | 4,276 B | abandoned (replaced on 2026-11-04) | leanVM history |
| 2^30 | Kudinov-Nick | stateless | 3,440 B | paper (preprint) | ePrint 2025/2203 |
| 2^24 | SLH-DSA-128-24 | stateless | 3,856 B | draft (SP 800-230 ipd) | SP 800-230 ipd |
| 2^24 | Cisco alternative, category 1 | stateless | 3,664 B | proposal (public comment) | SP 800-230 comments |
| 2^20 | Kudinov-Nick | stateless | 3,128 B | paper (preprint) | ePrint 2025/2203 |
| 2^20 | XMSS-SHA2_20_256 | stateful | 2,820 B | standard | RFC 8391; SP 800-208 |
| 2^20 | LMS h = 20, W8 (HSS, one level) | stateful | 1,776 B | standard | RFC 8554; SP 800-208 |
| 2^10 | PORS+FP example of the authors' tool | stateless | 3,492 B | paper tool, not a standard set | PORS-FP README |
| 2^10 | XMSS-SHA2_10_256 | stateful | 2,500 B | standard | RFC 8391; SP 800-208 |
| first signature | SHRINCS stateful path | stateful | 548 B | proposal | SHRINCS draft |

Two lessons stand out. Lowering the limit from 2^64 to 2^24 roughly halves the stateless signature (7,856 to 3,856
bytes). Below about 2^30, the further savings come mostly from new few-time and one-time parts, not from the limit
itself. A warning for anyone who compares rows: the RFC sets use 32-byte hash values, while the SLH-DSA-128 sets,
leanXMSS and leanSPHINCS use 16-byte values. At low limits state still buys a smaller signature (1,776 bytes for LMS
at 2^20, with 32-byte values, against 3,128 bytes for the best stateless proposal); at high limits a stateful
multi-tree set needs several layers of one-time signatures too, and the advantage shrinks.

### 26.11.3 Pitfalls an engineer must know

**Fault attacks on the signer.** A **fault attack** disturbs the signer's hardware while it computes, for example
with a short drop of the supply voltage, so that it produces a wrong result. Section 26.10.4 showed that the WOTS+
keys of the hypertree are safe only because each of them always signs the same root. A fault breaks this. If a
fault corrupts the computation of a lower tree while the signer is signing, the WOTS+ key above it signs a wrong
root: a second message for a one-time key. "Grafting Trees" (Castelnovi, Martinelli, Prest; ePrint 2018/102, PQCrypto
2018) is "the first fault attack against the framework underlying SPHINCS, Gravity-SPHINCS and SPHINCS+". It "allows to
forge any message signature at the cost of a single faulted message", and "the faulted signatures remain valid, which
renders our attack both stealthy and practical": Mallory grafts a subtree of her own under the doubly used key. Genêt,
Kannwischer, Pelletier and McLauchlan (ePrint 2018/674) did it with "a simple voltage glitch injection" on an Arduino
Due board and built "a universal forgery within seconds". The same paper notes that the attack "also applies to stateful
schemes", where "caching one-time signatures can entirely prevent the attack", while protecting stateless schemes "is
more challenging". Deterministic signing helps the attacker, because it makes the signer recompute exactly the same tree
on request. FIPS 205 makes hedged signing the default, and SPHINCS+ 3.1 names the randomness of opt_rand as "one
additional line of defense". leanSPHINCS signs deterministically only, so a hardware wallet that runs it must bring its
own protection against faults. FIPS 205 also cites later work on fault attacks and their prevention, an FPGA study
(Amiet et al. 2020, "Mind the Glitch") and "On Protecting SPHINCS+ Against Fault Attacks" (Genêt 2023); the sources of
this book do not describe their content.

**SHA-256 at category 5.** Perlner, Kelsey and Cooper ("Breaking Category Five SPHINCS+ with SHA-256", ePrint
2022/1061, PQCrypto 2022) turned an observation by Antonov into "a complete forgery attack that reduces the concrete
classical security of these parameter sets by approximately 40 bits". Antonov had shown that the tweakable hashes
built on SHA-256 lack, at category 5, a second-preimage property that the security proof relies on; the attack
applies his technique to WOTS+ public keys and builds "a slightly altered version of the original hypertree".
FIPS 205's fix: in the SHA2 sets of categories 3 and 5, SHA-512 replaces SHA-256 in H_msg, PRF_msg, H and T_l.
The lesson for an engineer: an SLH-DSA-SHA2-256 set is not "SPHINCS+ with SHA-256"; code written for round 3 of the
competition is not FIPS 205.

**The proof repair.** In 2020 Kudinov, Kiktenko and Fedorov found a flaw in the tight security proof of SPHINCS+.
Hülsing and Kudinov (ePrint 2022/346) gave a new proof that recovers "almost the same bound ... with only a factor w
loss". In November 2026 the security analysis of SHRINCS found a further issue: the tight theorem "states its
hash-function terms at the running time of the forger, but its reductions build the whole virtual hypertree. At the
h = 63 parameter sets of FIPS 205 this is more than 2^72 hash evaluations. If we charge this work, it alone sets a
security bound at about 2^-52", already for classical adversaries. Its authors propose a repair; the analysis is a
draft and has "not been sufficiently peer reviewed yet".
No attack follows from it. What follows is that the proofs of these schemes are still being read closely, years after
the schemes were fixed.

**One reused leaf in XMSS or LMS.** The stateless schemes are built so that FORS reuse is expected. The stateful
standards are built so that it never happens, and when it does, the damage is that of Section 26.5.5. Groot
Bruinderink and Hülsing ("'Oops, I Did It Again' – Security of One-Time Signatures Under Two-Message Attacks", SAC
2017) analysed what two signatures from one Winternitz key give an attacker; FIPS 205 cites it for the statement
that forgeries become feasible if a WOTS+ key is used twice. In
the toy of Section 26.5.5 the reuse gave a forgery after 64 tries; with a full 256-bit digest the experiment bounds
the chance at about 2^-40.5 per try for its seed, within reach of dedicated hardware. Table 26.1 shows the same
event for a synchronized key: the broken leaf lets anyone who saw both signatures sign further messages at that leaf.
RFC 8554 (Section 9.2) adds an operational warning: a state update written through the caches of the operating system
and the disk can be lost silently, so the write must be forced to storage before the signature leaves the device.

> **Common mistake.** "A stateless key needs no care: it has no state and no limit." It has a limit, and the limit
> can be reached for the reduced sets (2^24 for SP 800-230, 2^30 for leanSPHINCS). Past it, security falls; for
> leanSPHINCS it falls by about 20 bits per doubling. A high-volume signer must count its signatures and change keys
> in time: EIPs PR #12616 says so for leanSPHINCS ("The protocol does not count signatures: a high-volume signer ...
> must count its own and move to a new key before reaching the limit"). And a stateless signer that can be glitched
> can lose its key with one faulty signature.

## 26.12 Stateful, stateless, or lattices?

### 26.12.1 The alternatives

Two other families could replace BLS.

- **Stateless hash-based signatures**, the subject of Sections 26.10 and 26.11: SLH-DSA (FIPS 205) and Ethereum's
  **leanSPHINCS**, specified in the leanVM repository for accounts. leanSPHINCS is a FORS key under a three-layer
  hypertree of WOTS+C keys over Keccak-256: 7,740 bytes, of which 4,224 are FORS, for up to 2^30 signatures per key.
- **Lattice signatures**: ML-DSA (FIPS 204) and Falcon (FN-DSA, draft FIPS 206). Their security rests on hard
  problems in structured lattices: module lattices for ML-DSA, the same family as the ML-KEM key exchange of
  Chapter 38, and NTRU lattices for Falcon.

Table 26.8 - Candidate validator signatures. Sizes in bytes.

| Scheme | Public key | Signature | Native aggregation | Source |
|---|---|---|---|---|
| BLS12-381 (today) | 48 B | 96 B | yes | EIP-8292 |
| leanXMSS (stateful, Keccak) | 32 B | 2,404 B; verify 186 Keccak-f | no | leanXMSS draft |
| leanSig `PROD_CONFIG` (stateful, Poseidon1) | 52 B | 2,536 B | no | leanSpec |
| leanSPHINCS (stateless, Keccak, 2^30 signatures) | 32 B | 7,740 B; verify 515 Keccak-f | no | leanVM `doc/lean_sphincs` |
| SLH-DSA-128s (stateless, 2^64 signatures) | 32 B | 7,856 B | no | FIPS 205, Table 2 |
| SLH-DSA-128-24 (stateless, 2^24 signatures) | 32 B | 3,856 B | no | SP 800-230 ipd (draft) |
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
>   proof about 2.8 times more expensive in hashing. Even the draft 2^24 set, 3,856 bytes, is 1.6 times leanXMSS, and
>   its signing costs about 1.45 billion hash calls without a cached tree (Section 26.11.2). The stateless sets also
>   carry a cost that a validator does not need: a validator signs on a clock that it keeps anyway, so the headroom
>   of 2^30 or 2^64 random signatures buys it nothing. With Falcon, raw signatures would be 3.6 times smaller, and
>   LaBRADOR aggregates 10,000 signatures into 74.07 KB, about a third of a leanVM proof; but verifying that proof took
>   2.65 s on one thread in May 2025, which the authors called "the biggest obstacle", and the assumptions are
>   younger. The forum post ethresear.ch 26003 records the counter-argument: "the broader internet is converging on
>   lattices, Ethereum on hashes", every TLS connection that uses ML-KEM already trusts lattices, and the experts it
>   quotes regard state management as the main risk of (a).
> - **Status.** Chosen direction: Specified in leanSpec and in the beacon-chain drafts; Devnet in lean consensus. A
>   lead researcher of the project wrote in the registry discussion that "even the signature scheme itself is not
>   100% confirmed because if someone comes up with a magical PQ signature scheme with much better aggregation
>   properties, this is certainly something we have to consider".
>   Transactions take the stateless road (leanSPHINCS, proposed for EIP-8141 in EIPs PR #12616, with in-mempool
>   aggregation in EIP-8288), because users have no slot clock (Chapter 39).

## 26.13 What the sizes mean for the network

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

**Stateless signatures on the wire.** A leanSPHINCS signature (7,740 bytes) or an SLH-DSA-128s signature (7,856
bytes) fills more than six packets of 1,280 bytes; the draft 2^24 set (3,856 bytes) fills a little more than three.
If validators signed with leanSPHINCS, the signatures of one slot would be 24,600 × 7,740 B = 190.4 MB instead of
59.1 MB, and the home node's upload of one attestation to 8 peers would be 8 × 7,740 = 61,920 bytes, about 25 ms at
20 Mbit/s. Accounts sign far less often than validators; Chapter 39 does that arithmetic for the transaction pool.

**One aggregate.** The difference that hurts most is aggregation. The experiment compares 1,000 signers
(`python compare.py`, table 4; the BLS line is arithmetic and its time an estimate, the proof lines are quoted from
leanBench and from the leanVM README at commit `f9182f4f` of 23 November 2026). The output is printed here with each
row split over two lines, and without its last column, which names the basis of each row:

```text
what is sent / checked                         bytes on the wire
   verification
------------------------------------------  ----------------------
1000 toy XMSS sigs (h=10, w=4, one signer)               2,468,000
   0.33 s measured (Python; keygen 0.7 s)
1000 leanSig gen-1 sigs, unaggregated                    2,536,000
   0.4-0.8 ms each in notes -> 0.4-0.8 s
1000 BLS sigs, aggregated                                      221
   ~2 pairings + key additions (~1 ms, estimate)
1000 leanSig gen-1, SNARK aggregate         229-231 KiB + bitfield
   proving 2.44-9.93 s; verify n/a in notes
1,400 leanXMSS gen-2, leanVM aggregate        203.6 KiB + bitfield
   proving 0.702 s; verify 5.4 ms
500 leanSPHINCS, leanVM aggregate             285.6 KiB + bitfield
   proving 0.722 s; verify 6.0 ms
```

(The experiment calls the leanSpec instance "gen-1" and leanXMSS "gen-2".) A BLS aggregate of 1,000 signatures is
96 bytes plus a 125-byte bitfield. A hash-based signature is a list of preimages and path nodes for one specific key;
there is no operation that adds two of them into one shorter object. EIP-8292 states it plainly: "there is no cheap
way to combine many signatures into one short object ... N signatures cost roughly N times as much." The way out is a
proof that the signatures verify: about 204-231 KiB for 1,000 to 1,400 validator signatures, about ten times less
than sending them all, but about a thousand times more than a BLS aggregate, and paid for with up to seconds of
proving. The two leanVM rows are measurements on an Apple M4 Max, CPU only. Before commit `f9182f4f` the README gave
209.4 KiB, 0.885 s and 4.5 ms for leanXMSS. The leanSPHINCS row shows the stateless case: 500 signatures of 7,740
bytes are 3,870,000 bytes unaggregated, and the proof is about 13 times smaller.

**Keys and records.** Hash-based public keys are small (32 bytes), which helps the beacon state and the registry.
But no post-quantum signature fits into a 300-byte Ethereum Node Record next to the other fields, so node identity
needs a different design (Chapter 38).

## 26.14 What changes in the post-quantum era

This chapter is itself part of the post-quantum era, so this section records the status of each piece and the open
questions as of 2 December 2026.

**Status.**

- Lamport and Winternitz: textbook constructions. XMSS and XMSS^MT are described in RFC 8391 and LMS and HSS in
  RFC 8554, both Informational documents of the IRTF; NIST SP 800-208 (October 2020) approves all four, and CNSA 2.0
  allows LMS and XMSS without their multi-tree forms. None runs on Ethereum mainnet.
- SLH-DSA (SPHINCS+ 3.1 with small changes): **standard**, FIPS 205, published and effective on 13 August 2024;
  shipped in OpenSSL 3.5.0 (April 2025). Not approved for national security systems under CNSA 2.0.
- The SLH-DSA sets limited to 2^24 signatures: **draft**, SP 800-230 initial public draft of 13 April 2026, still a
  draft on 2 December 2026 after 18 public comments.
- leanSPHINCS (7,740-byte signature, 2^30 signatures per key): **Specified** as a draft in the leanVM repository
  (commit `3af32c76`); proposed for EIP-8141 in EIPs PR #12616, open on 2 December 2026 and priced with an older
  verification count (492 instead of 515 permutations). A transaction-signature testnet ran an intermediate
  parameter set (Chapter 39, Section 39.8).
- Smaller stateless designs (SPHINCS+C, PORS+FP and its successors, the Kudinov-Nick sets): **Proposed** (papers).
  SHRINCS: **Proposed** (draft specification, no BIP number). BIP-360 now specifies an output type and no signature
  scheme.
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
7. For the stateless side: the leanSPHINCS lifetime (2^24 or 2^30, Chapter 39), whether SP 800-230 becomes final and
   in which shape, whether forced pruning replaces FORS in a future standard, and how a deterministic signer is
   protected against faults.

Transactions use a different scheme for a different reason: users have no slot clock, so the execution layer is
moving towards the stateless leanSPHINCS, with signatures aggregated in the mempool (EIP-8288). Chapter 39 treats
that choice and its effect on the transaction pool.

We return to the opening question. Can a signature trust only a hash? Yes: Lamport showed how, Winternitz chains and
target sums made it compact, and a Merkle tree turned one-time keys into a 32-byte long-term key. The tree brought
state, and there are two answers to it. Ethereum's contribution for validators is to tie each one-time key to a
slot, so that the state problem becomes the double-vote rule it already enforces. For signers without a clock, the
stateless road puts a few-time key under each leaf, chooses the leaf with the hash of the message, and builds a tree
of trees from one seed, at the price of about three times the bytes. What remains on both roads is size, and the
absence of any algebra to add signatures together. Thousands of 2.4 KB leanXMSS signatures per slot cannot each
reach every node. The next chapter shows how they become one proof.

## Summary

- A hash-based signature reveals preimages of a hash function, and the verifier recomputes hashes; its security rests
  only on the hash, which a quantum computer weakens (Grover) but does not break (Shor).
- Lamport signs one bit per 32-byte secret (8,192 bytes per signature); Winternitz hash chains sign several bits per
  chain and need a checksum against forward-walking forgeries (67 chains, 2,144 bytes for base 16); target-sum
  encodings replace the checksum, because codewords with one fixed digit sum never dominate each other, and they make
  the verifier's cost constant and, with T above the mean, smaller.
- An XMSS signature is a leaf index, one one-time signature and an authentication path of h hashes (RFC 8391 adds an
  n-byte randomness, so XMSS-SHA2_10_256 is 2,500 bytes); a 2^32-leaf tree costs only 32 path hashes more than a
  one-time signature, and the public key stays a root plus a public parameter.
- Every leaf may sign only one message; Ethereum ties the leaf to the slot or epoch, so leaf reuse becomes the same
  event as a slashable double vote, the state moves into the slashing-protection database (EIP-8310), and restored
  backups and redundant signers now break keys, not only cause slashings.
- leanSpec's leanSig has a 52-byte key and a 2,536-byte signature (1,024 path + 28 randomiser + 1,472 chain values +
  12 offset bytes); leanXMSS has a 32-byte key and a 2,404-byte signature (4 + 2 × 1,200) and verifies with 186 Keccak
  permutations; EIP-8292's "about 1.17 KiB" belongs to a third, devnet instance.
- The hash inside the signature moved from Poseidon2 to Poseidon1 to Keccak-256 because the cost of proving the hash
  in the aggregation proof, and the cryptanalysis of algebraic hashes, both changed in 2026.
- A stateless signer cannot pick random leaves of a tree of one-time keys, because by the birthday bound a leaf repeats
  after about 2^(h/2) signatures; SPHINCS and its successors put a few-time FORS key under each leaf, choose the FORS
  key with a hash of the message and a randomiser R, and certify 2^63 or more FORS keys with a hypertree whose every
  secret derives from one seed.
- SLH-DSA-128s (FIPS 205, 13 August 2024) is 16 + 2,912 + 4,928 = 7,856 bytes with a 32-byte public key; it signs
  with about 2.19 million hash calls and verifies with at most 3,929; it keeps its security up to 2^64 signatures
  and loses it smoothly beyond; the draft SP 800-230 sets halve the size at 2^24 signatures (3,856 bytes) at the
  price of about 1.45 billion hash calls per signature without a cached tree.
- The stateful standards XMSS and LMS are Informational RFCs approved by NIST SP 800-208 for narrow uses such as
  firmware; leanSPHINCS, Ethereum's account signature, is FORS under a three-layer hypertree of WOTS+C keys
  (7,740 bytes, 515 Keccak permutations, 2^30 signatures); a single faulty signature can break a stateless key.
- Ethereum chose stateful hash-based signatures for validators over stateless ones (about 3 times larger, about 2.8
  times more verification hashing) and over lattices (younger assumptions, large public keys, slow lattice
  aggregation), at the price of state management and no native aggregation.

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
11. A stateless signer picks random leaves of a tree of 2^64 one-time keys. About how many signatures until a leaf is
    used twice with a probability near 0.4, and why is that fatal here but not in SLH-DSA?
12. Compute the size of an SLH-DSA-128f signature from its parameters (n = 16, h = 66, d = 22, a = 6, k = 33,
    lg_w = 4).
13. One FORS key of SLH-DSA-128s (k = 14, a = 12) has signed 16 messages. How many bits does a forger face against
    that key, and why does each further doubling cost about 14 bits?
14. Every WOTS+ key in the upper layers of a hypertree may be used for millions of signatures. Why is that safe, and
    what does a fault attack change?
15. Alice's phone and laptop hold the same SLH-DSA key and both sign the same message in deterministic mode, then in
    hedged mode. What happens in each case, and does either device need to tell the other anything?
16. Past its limit, SLH-DSA-128-24 loses about 5 bits per doubling of the signatures, leanSPHINCS about 20. Explain
    the difference from the parameters (128-24: h = 22, a = 24, k = 6; leanSPHINCS: h = 26, a = 10, k = 24).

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
11. By the birthday bound, about 2^32 (table 1a: 0.393 at q = 2^32 for h = 64). In a tree of one-time keys a reused
    leaf has signed two different messages, which gives a forgery (Section 26.5.5). SLH-DSA puts a few-time FORS key
    under each leaf, so a repeated leaf costs some bits of security instead of the key, and its formula keeps the
    total risk small up to 2^64 signatures.
12. len1 = 32 and len2 = 3, so len = 35. Values: 1 (R) + 33 × 7 = 231 (FORS) + 66 (paths) + 22 × 35 = 770 (WOTS+)
    = 1,068; × 16 bytes = 17,088 bytes, the value in FIPS 205.
13. -14 × log2(1 - (1 - 2^-12)^16), about 112 bits (table 2c). While γ is much smaller than t = 4,096, the chance
    that one tree's index hits a revealed leaf is about γ/t; doubling γ doubles it, and the forger needs all 14 trees
    to hit, so the probability grows by 2^14.
14. The root of the tree below is a fixed function of the seed and the tree's address, so the WOTS+ key always signs
    the same value; repeating a one-time signature on the same message reveals nothing new. A fault during the
    computation of a lower tree makes the key sign a wrong root: two different messages under one one-time key, and
    the Grafting Trees attack forges any message from that single faulty signature.
15. Deterministic: R = PRF_msg(SK.prf, PK.seed, M) is the same on both devices, so both produce the same signature,
    byte for byte (table 3c). Hedged: R differs, so the signatures differ and almost always land on different FORS
    keys; both verify. In neither case do the devices need to coordinate; the only shared quantity is the total
    number of signatures, which matters against the limit.
16. 128-24 has 2^22 FORS keys of k = 6 tall trees; leanSPHINCS has 2^26 keys of k = 24 short trees. A doubling of
    the signatures doubles the uses of the attacked FORS key, and each doubling of the uses costs about k bits (Section
    26.10.3): about 6 for 128-24 and about 24 for leanSPHINCS. Table 5g shows a little less, 4.6 to 5.7 and 18 to
    21 bits, because the chance that some key has been used γ times also enters the sum of Section 26.10.8.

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
  public keys; described in RFC 8391 (an Informational RFC of the IRTF) and approved by NIST in SP 800-208.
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
  codewords found by a counter-based randomiser search instead of a checksum; introduced with SPHINCS+C.
- **leanSPHINCS** - Ethereum's stateless hash-based signature on Keccak-256 for accounts: a FORS key under a
  three-layer hypertree of WOTS+C keys, 7,740-byte signature, 2^30 signatures per key (leanVM draft).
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
- **Stateless signature** - a many-time signature whose signer keeps nothing between signatures except its secret
  seed, so that any copy of the seed may sign any message.
- **SPHINCS** - the first practical stateless hash-based signature (EUROCRYPT 2015): HORST few-time keys under a
  hypertree; 41,000-byte signatures for SPHINCS-256.
- **SPHINCS+** - the successor of SPHINCS submitted to NIST's post-quantum competition, with FORS, tweakable hashes
  and verifiable index selection; version 3.1 (2022) is the basis of FIPS 205.
- **SLH-DSA (FIPS 205)** - the Stateless Hash-Based Digital Signature Algorithm, NIST's standard made from SPHINCS+
  3.1, published on 13 August 2024 with twelve parameter sets.
- **Birthday problem** - the question how likely it is that two of q random choices from N values are equal.
- **Birthday bound** - the rule that among random choices from N values a repetition becomes likely after about √N
  choices; it makes random leaves of a tree of one-time keys unsafe.
- **Goldreich signature** - a stateless signature from a binary tree of one-time keys in which each inner key signs
  its two children; secure but above 1 MB at 256-bit security.
- **Few-time signature (FTS)** - a key that may sign a few messages, with security that falls gradually with each
  signature.
- **HORS** - a few-time signature that reveals the k of t secrets selected by the digest.
- **HORST** - HORS with a Merkle tree over the t public values, so that the public key is one root; used in SPHINCS.
- **Weak message** - in HORS and HORST, a message whose digest repeats indices, so that its signature needs fewer
  secrets.
- **FORS (Forest Of Random Subsets)** - the few-time signature of SPHINCS+ and SLH-DSA: k Merkle trees of 2^a secret
  leaves, one leaf and its path revealed per tree; k·(1 + a)·n bytes.
- **PORS** - HORS with the k indices drawn without repetition by a pseudorandom generator (Gravity-SPHINCS).
- **Octopus** - a method that sends the shared nodes of several authentication paths in one tree only once.
- **Hypertree** - d layers of Merkle trees of height h/d in which each one-time key signs the root of a tree in the
  layer below; the top root is the public key.
- **WOTS+** - the Winternitz one-time signature with a checksum and a tweakable hash in every chain step, used in
  RFC 8391 XMSS and, in its own form, in SLH-DSA.
- **PK.seed** - the public n-byte seed of an SLH-DSA key, an input to every tweakable hash call.
- **SK.seed** - the secret n-byte seed from which every WOTS+ and FORS secret of an SLH-DSA key derives.
- **SK.prf** - the secret n-byte key from which the message randomiser R is computed.
- **Message randomiser (R)** - in SLH-DSA, the n-byte value PRF_msg(SK.prf, opt_rand, M) sent first in the
  signature; it enters the hash that selects the FORS key.
- **Hedged signing** - SLH-DSA signing with fresh randomness in R; the default of FIPS 205.
- **Deterministic signing** - SLH-DSA signing with opt_rand = PK.seed, so that one message always gives one
  signature; the only mode of leanSPHINCS.
- **Verifiable index selection** - choosing the FORS key from the hash of R and the message, so that the verifier
  recomputes the choice and no index travels in the signature.
- **Context string** - up to 255 bytes that an application puts before the message in FIPS 205 signing, to separate
  its signatures from other uses of the key.
- **HashSLH-DSA** - the pre-hash form of SLH-DSA, which signs a hash of the message together with the hash
  function's identifier.
- **Address (ADRS)** - the 32-byte value in every SLH-DSA hash call that names its layer, tree, type and position.
- **ADRSc** - the 22-byte compressed address of the SHA2 parameter sets.
- **Multi-target attack** - an attack that succeeds if it breaks any one of many hash targets; countered by keying
  every call with the public seed and the address.
- **Simple and robust tweakable hashes** - SPHINCS+ hashes without and with input bitmasks; FIPS 205 approves only
  simple sets.
- **Security category** - NIST's measure of strength against a generic block cipher with a given key size; SLH-DSA
  claims category 1, 3 and 5 for n = 16, 24 and 32.
- **"s" and "f" sets** - the small SLH-DSA sets (few layers, small signatures, slow signing) and the fast ones (many
  layers, large signatures, fast signing).
- **Signature limit** - the number of signatures per key up to which a stateless parameter set keeps its stated
  security: 2^64 in FIPS 205, 2^24 in the draft SP 800-230, 2^30 for leanSPHINCS.
- **XMSS^MT** - the multi-tree form of XMSS in RFC 8391: d layers of XMSS trees with a counter.
- **LMS (Leighton-Micali Signatures)** - the stateful Merkle-tree signature of RFC 8554.
- **LM-OTS** - the Winternitz-type one-time signature at the leaves of an LMS tree.
- **HSS (Hierarchical Signature System)** - the multi-tree form of LMS, up to 8 levels.
- **NIST SP 800-208** - NIST's recommendation of October 2020 that approves LMS, HSS, XMSS and XMSS^MT with rules for
  hardware and state.
- **NIST SP 800-230** - NIST's draft (April 2026) of additional SLH-DSA parameter sets limited to 2^24 signatures.
- **CNSA 2.0** - the NSA's algorithm suite for US national security systems; it allows LMS and XMSS, not HSS,
  XMSS^MT or SLH-DSA.
- **SPHINCS+C** - a SPHINCS+ variant that grinds a counter so that its WOTS+ and FORS parts can be compressed
  (WOTS+C, FORS+C); 6,304 bytes at 128 bits.
- **FORS+C** - the compressed FORS of SPHINCS+C.
- **SPHINCS-α** - a SPHINCS+ variant with a constant-sum WOTS+ (CRYPTO 2023).
- **Forced pruning (FP)** - grinding the message randomness until the revealed leaves of a few-time key need few
  authentication nodes, so that the signature is shorter.
- **SHRINCS** - a Bitcoin proposal that commits one public key to a stateful XMSS key whose tree shape the signer
  chooses (FXMSS) and a stateless SLH-DSA-like key used after a restore.
- **BIP-360** - a Bitcoin proposal, now called Pay-to-Merkle-Root (P2MR), that defines an output type without a
  post-quantum signature scheme.
- **Lattice signature** - a signature whose security rests on hard problems in structured lattices, such as ML-DSA
  (FIPS 204, module lattices) and Falcon (NTRU lattices).
- **Fault attack** - an attack that disturbs the signer's hardware so that it computes a wrong value; against
  stateless hash-based signers, one faulty signature can allow forgeries.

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

Stateless and stateful standards (Sections 26.10 and 26.11; summarised in `sources/notes/stateless-hash-signatures.md`)

- NIST FIPS 205, "Stateless Hash-Based Digital Signature Standard" (13 August 2024): the algorithms, Table 2 with the
  twelve parameter sets and the 7,856-byte size of 128s, footnotes 2, 20 and 22, the list of changes from SPHINCS+.
  https://doi.org/10.6028/NIST.FIPS.205
- SPHINCS+ submission, version 3.1 (10 June 2022): design rationale (FORS against HORST and Octopus, verifiable index
  selection, R from a PRF), the security formula of Section 9, call counts and benchmarks.
  https://sphincs.org/data/sphincs+-r3.1-specification.pdf
- NIST SP 800-230 initial public draft, "Additional SLH-DSA Parameter Sets for Limited-Signature Use Cases" (Dang,
  Moody, 13 April 2026): the six sets limited to 2^24 signatures, caching. https://csrc.nist.gov/pubs/sp/800/230/ipd
- Public comments on SP 800-230 ipd (compiled by NIST, posted 1 July 2026): NSA, Cisco (Fluhrer), AWS, Google,
  PQShield, MTG, Bank of America.
  https://csrc.nist.gov/files/pubs/sp/800/230/ipd/docs/sp800-230_ipd_comments_received.pdf
- NIST SP 800-208, "Recommendation for Stateful Hash-Based Signature Schemes" (October 2020): approval of LMS, HSS,
  XMSS and XMSS^MT; the rules for state and hardware; the scope. https://doi.org/10.6028/NIST.SP.800-208
- RFC 8391, "XMSS: eXtended Merkle Signature Scheme" (IRTF, Informational, May 2018): signature layout with the
  randomness r, parameter sets and costs. https://www.rfc-editor.org/rfc/rfc8391
- RFC 8554, "Leighton-Micali Hash-Based Signatures" (IRTF, Informational, April 2019): LM-OTS, LMS, HSS, sizes and
  timings, the warning about state written through caches. https://www.rfc-editor.org/rfc/rfc8554
- NSA, "The Commercial National Security Algorithm Suite 2.0 and Quantum Computing FAQ", version 2.1 (December 2024):
  LMS and XMSS allowed, HSS, XMSS^MT and SLH-DSA not; dates.
  https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0_FAQ_.PDF (read through a web.archive.org
  copy, because the direct address refused the download)
- leanSPHINCS specification, leanVM `doc/lean_sphincs/main.tex` at commit `3af32c76` (copy in
  `sources/raw/hash-signatures/leanSPHINCS_spec_3af32c7.tex`): parameters, the 7,740-byte layout, the 515-permutation
  cost, the security target.
  https://github.com/leanEthereum/leanVM/blob/3af32c76ee3ac16e91212876dc48ff6d2e9bd28c/doc/lean_sphincs/main.tex
- EIPs pull requests #12616 ("Update EIP-8141: add lean sphincs") and #12644 ("raise MAX_VERIFY_GAS to 300_000"),
  both open on 2 December 2026: gas pricing and EVM verifier measurements. https://github.com/ethereum/EIPs/pull/12616
  and https://github.com/ethereum/EIPs/pull/12644
- BIP-360, "Pay-to-Merkle-Root (P2MR)", version 0.12.1: the output type and its changelog.
  https://raw.githubusercontent.com/bitcoin/bips/master/bip-0360.mediawiki
- SHRINCS draft specification, `SHRINCS.md` at commit `ab78e53e` (30 November 2026): keys, the stateful and
  stateless signature sizes. https://github.com/SHRINCS/shrincs-bip/blob/ab78e53e/SHRINCS.md

Papers

- ePrint 2025/055, Drake, Khovratovich, Kudinov, Wagner, "Hash-Based Multi-Signatures for Post-Quantum Ethereum":
  generalised XMSS, incomparable encodings, synchronized signatures. https://eprint.iacr.org/2025/055
- ePrint 2025/889, "At the Top of the Hypercube": better encodings. https://eprint.iacr.org/2025/889
- ePrint 2025/1332, "Technical Note: LeanSig for Post-Quantum Ethereum". https://eprint.iacr.org/2025/1332
- ePrint 2026/016, "Aborting Random Oracles": the aborting encoding used by leanSpec.
  https://eprint.iacr.org/2026/016.pdf
- ePrint 2026/306, "Skipping Class": the Poseidon2 attacks that triggered the hash change.
  https://eprint.iacr.org/2026/306
- Bernstein, Hopwood, Hülsing, Lange, Niederhagen, Papachristodoulou, Schneider, Schwabe, Wilcox-O'Hearn, "SPHINCS:
  practical stateless hash-based signatures" (ePrint 2014/795, EUROCRYPT 2015): Goldreich's tree, random leaves,
  HORST, the hypertree, SPHINCS-256. https://eprint.iacr.org/2014/795 (full text:
  https://sphincs.cr.yp.to/sphincs-20150202.pdf)
- Hülsing, Rijneveld, Song, "Mitigating Multi-Target Attacks in Hash-based Signatures" (ePrint 2015/1256, PKC 2016).
  https://eprint.iacr.org/2015/1256
- Aumasson, Endignoux, "Improving Stateless Hash-Based Signatures" (ePrint 2017/933, CT-RSA 2018): PORS, Octopus,
  Gravity-SPHINCS. https://eprint.iacr.org/2017/933
- Castelnovi, Martinelli, Prest, "Grafting Trees: a Fault Attack against the SPHINCS framework" (ePrint 2018/102,
  PQCrypto 2018). https://eprint.iacr.org/2018/102
- Genêt, Kannwischer, Pelletier, McLauchlan, "Practical Fault Injection Attacks on SPHINCS" (ePrint 2018/674).
  https://eprint.iacr.org/2018/674
- Bernstein, Hülsing, Kölbl, Niederhagen, Rijneveld, Schwabe, "The SPHINCS+ Signature Framework" (ePrint 2019/1086,
  CCS 2019): FORS and tweakable hashes. https://eprint.iacr.org/2019/1086
- Zhang, Cui, Yu, "SPHINCS-α" (ePrint 2022/059, CRYPTO 2023): constant-sum WOTS+. https://eprint.iacr.org/2022/059
- Hülsing, Kudinov, "Recovering the tight security proof of SPHINCS+" (ePrint 2022/346).
  https://eprint.iacr.org/2022/346
- Kudinov, Hülsing, Ronen, Yogev, "SPHINCS+C: Compressing SPHINCS+ With (Almost) No Cost" (ePrint 2022/778): WOTS+C
  and FORS+C. https://eprint.iacr.org/2022/778
- Perlner, Kelsey, Cooper, "Breaking Category Five SPHINCS+ with SHA-256" (ePrint 2022/1061, PQCrypto 2022).
  https://eprint.iacr.org/2022/1061
- Kölbl, Philipoom, "A note on SPHINCS+ parameter sets" (ePrint 2022/1725): fewer than 2^64 signatures.
  https://eprint.iacr.org/2022/1725
- Fluhrer, Dang, "Smaller Sphincs+" (ePrint 2024/018). https://eprint.iacr.org/2024/018
- Abri, Katz, "Shorter Hash-Based Signatures Using Forced Pruning" (ePrint 2025/2069, CRYPTO 2026): PORS+FP.
  https://eprint.iacr.org/2025/2069
- Kudinov, Nick, "Hash-based Signature Schemes for Bitcoin" (ePrint 2025/2203): smaller sets at 2^20 to 2^40
  signatures (sizes from the authors' announcement; the paper body could not be read).
  https://eprint.iacr.org/2025/2203
- Ren, Zhang, Yu, "Shorter Hash-based Signatures via Bucket Thinning" (ePrint 2026/1328).
  https://eprint.iacr.org/2026/1328
- Wang, Liu, Cui, Hu, Yu, "Shorter Few-Time Signatures from Hash Chains and Blockwise Forced Pruning" (ePrint
  2026/2374). https://eprint.iacr.org/2026/2374

Code

- leanSig: README, instantiations, the `advance_preparation` API. https://github.com/leanEthereum/leanSig
- leansig-test-keys: production-parameter test keys (52-byte public keys, about 8.39 MB of key material).
  https://github.com/leanEthereum/leansig-test-keys
- The book's experiment `experiments/hash-sigs/` (README and `results/`): every toy table quoted in this chapter;
  `sphincs.py` for the birthday bound, FORS, the SPHINCS-like scheme, the size calculator and the security tables.
- leanVM repository: the history of `doc/lean_sphincs` (commits `990b935`, `1753fde3`, `5e3ade21`) and the README
  benchmarks of commit `f9182f4f` (23 November 2026). https://github.com/leanEthereum/leanVM
- BlockstreamResearch/SPHINCS-Parameters (commit `b84af7a`): the parameter search behind the SHRINCS stateless set,
  with compression counts for 128s. https://github.com/BlockstreamResearch/SPHINCS-Parameters
- OpenSSL NEWS: SLH-DSA in 3.5.0, LMS verification in 3.6.0.
  https://github.com/openssl/openssl/blob/master/NEWS.md
- QRL qrllib README: the QRL-specific XMSS. https://github.com/theQRL/qrllib
- PORS-FP tool README: the 3,492-byte example. https://github.com/MehdiAbri/PORS-FP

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
- Kudinov, Nick, "Hash-Based Signatures for Bitcoin's Post-Quantum Future" (bitcoindev mailing list, 8 December
  2025): sizes at 2^20, 2^30 and 2^40 signatures and the open questions.
  https://gnusha.org/pi/bitcoindev/3e815d03-5e21-41ed-ba1a-4f9b2120a986n@googlegroups.com/raw
- "SHRINCS: 324-byte stateful post-quantum signatures with static backups" (Delving Bitcoin topic 2158, December 2025
  to November 2026): the design, board timings and the draft security analysis.
  https://delvingbitcoin.org/t/shrincs-324-byte-stateful-post-quantum-signatures-with-static-backups/2158

Discussions

- Eth R&D Discord `#post-quantum` (archive in `sources/discord/archive/post-quantum.md`): 2025-08-13/14 key storage
  and lifetime, 2025-08-19/20 signature encoding, 2025-08-21 leaf index and the second key.

Other explanations of the same ground

These texts are not sources of this chapter. They explain parts of it in another way, and a second explanation often
helps. Each was opened on 3 December 2026 to see what it covers and where it stops.

- Matthew Green, "Hash-based Signatures: An illustrated Primer" (blog *A Few Thoughts on Cryptographic Engineering*,
  7 April 2018): Lamport signatures, Merkle trees and Winternitz chains with pictures; a second view of Sections 26.2,
  26.3 and 26.5. It was written before FIPS 205, does not name XMSS, and names SPHINCS only in passing.
  https://blog.cryptographyengineering.com/2018/04/07/hash-based-signatures-an-illustrated-primer/
- David Wong, "Hash-Based Signatures", Parts I to IV (cryptologie.net, 4 to 8 December 2015): one-time signatures
  (Lamport, WOTS, WOTS+), few-time signatures (HORS), many-time signatures (Merkle trees), then XMSS and SPHINCS.
  Short and plain. Part IV is older than SPHINCS+, so read Section 26.10 for what changed after it.
  https://cryptologie.net/posts/hash-based-signatures-part-i-one-time-signatures-ots/ (Part I) and
  https://cryptologie.net/posts/hash-based-signatures-part-iv-xmss-and-sphincs/ (Part IV)
- Bartosz Naskręcki, "Chapter 47: Hash-Based Signatures - From Lamport to SLH-DSA", in *Post-Quantum Cryptography -
  UAM Course Companion* (2026): the same ladder from Lamport to SLH-DSA in about 5,000 words, with Python code, a
  demonstration of key reuse and exercises. The page says that it was written together with an AI model. The two
  SLH-DSA sizes that we compared with FIPS 205 (7,856 and 17,088 bytes) are right; check other numbers before you
  use them.
  https://bnaskrecki.faculty.wmi.amu.edu.pl/phys-crypto/book/w6_hash_based/ch47_hash_signatures.html
- LambdaClass, "Ethereum Signature Schemes Explained: ECDSA, BLS, XMSS, and Post-Quantum leanSig with Rust Code
  Examples" (9 February 2026): Ethereum's three generations of signatures in one text with Rust code: ECDSA and the
  reuse of a nonce, BLS and aggregation, WOTS+ and XMSS with the attack on a reused key, then leanSig and
  leanMultisig. A good first reading before Chapters 2 and 21 and this chapter. It does not explain the stateless
  schemes, and its figures (a signature of about 2.5 to 3 kB, an aggregate proof of about 100 KB) are those of early
  2026.
  https://blog.lambdaclass.com/ethereum-signature-schemes-explained-ecdsa-bls-xmss-and-post-quantum-leansig-with-rust-code-examples/
- Maja Lie, Ben Marsh, "Domain Specific Post Quantum Signatures for Blockchains" (arXiv 2609.24689, 21 September
  2026): not a text for learning the schemes, but a wider view of the question of Section 26.12. It states what a
  blockchain needs from a signature for transactions and for quorum certificates, and judges thirteen schemes and
  families against these needs, with Bitcoin, Ethereum and a fast BFT chain as cases. Read its Sections 5.2 (SLH-DSA),
  5.13 (Ethereum's hash-based multi-signatures) and 7.2 (Ethereum). Its sizes are rough: "2 to 5 KB" for a vote
  agrees with this chapter, but "tens of kilobytes" for an aggregate is far below the leanVM proofs of Chapter 27
  (about 200 to 300 KiB).
  https://arxiv.org/abs/2609.24689
- "From Aggregate Signatures to Aggregate Proofs: A Survey of Ethereum's Post-Quantum Consensus" (26 August 2026),
  a source of Chapter 27: the closest outside text to Chapters 25 to 28 as a whole, in about 7,800 words: why BLS
  must go, the routes that were considered, leanVM, the devnets 0 to 5 and the criticism. It ends in August 2026 and
  does not treat the network: subnets, PQ-Gasper against PQ-DC and the broadcast designs are not in it.
  https://hackmd.io/@goatresearch/H1G2tOCwGx

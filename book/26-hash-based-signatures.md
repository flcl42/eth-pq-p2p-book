# Chapter 26. Hash-based signatures, from zero to leanSig

> **In one paragraph.** A quantum computer that runs Shor's algorithm recovers a BLS secret key from its public key,
> so the 96-byte signatures that carry Ethereum's consensus today will have to go. The replacement trusts nothing but
> a hash function. This chapter builds it from zero: Lamport signatures, Winternitz chains, target-sum encodings and
> the Merkle tree of one-time keys called XMSS, counting the bytes until you can derive the 1,556-byte leanXMSS and
> 2,536-byte leanSig signatures yourself. Then it follows the two answers to the price that no byte count shows, the
> state. Ethereum's validators keep the state: lean consensus ties each one-time key to the slot, and since
> 5 December 2026 the beacon-chain draft counts the keys in the validator client. The stateless schemes SPHINCS+,
> SLH-DSA and leanSPHINCS remove the state with few-time keys and a tree of trees. Chapter 27 shows how thousands of
> signatures become one proof.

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
first is bytes: the validator signatures that Ethereum's researchers have specified are between about 1.6 and
3.1 KB, depending on the parameter set, against 96 bytes for BLS. The second is **state**: the most compact
hash-based signatures may sign only once with each piece of their key, so the signer must remember what it has
already signed. Both prices shape the network chapters that follow.

We build the scheme in steps. Each step repairs a defect of the previous one, and at each step we count where the
bytes of the signature come from. After the Merkle tree the road splits, because the tree brings the state with it.
One road keeps the state and makes it manageable, with the protocol clock or with a counter: that is Ethereum's
validator signature. The other road removes the state, and pays for it in bytes: that is the stateless family,
SPHINCS+ and the NIST standard SLH-DSA.
If a step stays unclear, the last part of "Sources and further reading" lists other texts that explain the same
steps in another way.

```mermaid
flowchart TD
    L["<b>26.2 Lamport</b><br/>one bit per secret<br/>8,192 B<br/>one message per key"]
    W["<b>26.3 Winternitz</b><br/>hash chains + checksum<br/>2,144 B<br/>still one message per key"]
    T["<b>26.4 Target-sum encoding</b><br/>codewords with<br/>a fixed digit sum"]
    M["<b>26.5 Merkle tree</b><br/>2^h one-time keys<br/>one 32-byte root<br/>new problem: state"]
    G["<b>26.6-26.8</b><br/>generalised XMSS<br/>leanSig: 2,536 B<br/>leanXMSS: 1,556 B"]
    S["<b>26.10 Stateless</b><br/>FORS + hypertree<br/>SLH-DSA-128s: 7,856 B"]
    F["<b>26.11 The family</b><br/>standards, smaller<br/>stateless sets<br/>leanSPHINCS: 7,740 B"]
    L -- "repair: sign several<br/>bits per secret" --> W
    W -- "repair: drop the checksum<br/>chains, make the cost of<br/>verification constant" --> T
    T -- "repair: many messages<br/>under one public key" --> M
    M -- "road 1: keep the state,<br/>by a clock or a counter" --> G
    M -- "road 2: no counter;<br/>few-time keys under<br/>a tree of trees" --> S
    S -- "what grew<br/>around it" --> F
```

Read the picture from the top: each arrow is a repair, and each box gives the size that the repair reaches. At the
Merkle tree the picture branches. Road 1 (Sections 26.6 to 26.9) keeps the state and manages it with the slot number
or with a counter; road 2 (Sections 26.10 and 26.11) removes it. Section 26.12 compares the roads with each other and
with lattice signatures.

> **Status (7 December 2026).** The leanXMSS numbers in this chapter are those of the specification in leanVM commit
> `2af6d8f4` of 5 December 2026: one Merkle tree of height 32, a 1,556-byte signature and 100 Keccak permutations to
> verify it. They are not final. The leanVM README still says "This is not the definitive parameter set". The
> consensus-layer call of 4 December 2026 asked for the final scheme within about a week, and a second parameter set
> of about 1,200 bytes, whose signature alone fits into one network packet, may still appear (Section 26.9.3).
> Until 5 December the draft had two layers of trees and a 2,404-byte signature. Where the chapter mentions that
> design, it dates it to November 2026.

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
to a 256-bit **digest**. We write d_i for bit i of the digest. Bit positions are counted from 0 at the first (most
significant) bit, so i runs from 0 to 255, and each d_i is 0 or 1. Then:

- **Secret key.** Alice draws 512 random 32-byte strings and arranges them in two rows. We write s[i][b] for the
  string at bit position i in row b: row 0 serves when bit i is 0, and row 1 when it is 1.
- **Public key.** The hashes of all 512 strings: p[i][b] = H(s[i][b]). Alice publishes them, and Bob must get them
  from a source that he trusts before he can check anything.
- **Signature.** For each bit position i, Alice reveals the secret selected by bit i of the digest: s[i][d_i].
- **Verification.** Bob hashes the message himself to get the digest and its bits d_i. Then he hashes each revealed
  string and compares it with p[i][d_i]. All 256 must match.

> **Example.** Take a toy key for a 3-bit digest: six secrets s[0][0], s[0][1], s[1][0], s[1][1], s[2][0], s[2][1]
> and their six hashes p[i][b]. The message hashes to the digest 101, so d_0 = 1, d_1 = 0 and d_2 = 1. Alice sends
> the message with the signature (s[0][1], s[1][0], s[2][1]). Bob computes the digest 101 himself and checks
> H(s[0][1]) = p[0][1], H(s[1][0]) = p[1][0] and H(s[2][1]) = p[2][1].

```mermaid
flowchart TD
    d0(["bit 0 = 1"]) ~~~ s00["s[0][0]"]
    d0 --> s01["s[0][1]"]:::shown
    d1(["bit 1 = 0"]) --> s10["s[1][0]"]:::shown
    d1 ~~~ s11["s[1][1]"]
    d255(["bit 255 = 0"]) --> s2550["s[255][0]"]:::shown
    d255 ~~~ s2551["s[255][1]"]
    classDef shown stroke-width:4px
```

The picture shows three of the 256 bit positions: the first two and the last. Each bit of the digest selects one
secret of its pair. The signature is the selected secrets (thick border), one per bit position: 256 strings. The
other 256 secrets stay with Alice.

After this one signature the key is spent. Half of its secrets are now public, and Alice must never sign a second
message with it; Section 26.2.3 shows what goes wrong if she does. For her next message she needs a new key pair,
and Bob needs the new public key, again from a trusted source. Section 26.5 removes this burden.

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

"sig B" and "pk B" are sizes in bytes. "keygen H", "sign H" and "verify H" count hash calls. Key generation costs
1,024 calls: the experiment does not store 512 random strings but computes them from one 32-byte seed, with 512 hash
calls (Section 26.5.2 explains this pseudorandom function), and then makes the 512 public values with 512 more.
Signing costs one hash (the digest); verification costs 257 hashes (256 bit positions plus the digest). Lamport
signatures are cheap to compute and large.

### 26.2.3 Why one message only

Each signature reveals half of the secret key. Two signatures on different digests reveal both secrets at every
position where the two digests differ. A random pair of 256-bit digests differs in about half of the positions. At
those positions Mallory can now choose either bit. She then searches for a message whose digest agrees with Alice's
two digests at the remaining positions. Step by step:

1. Mallory collects several messages that Alice signed with the same key, and their signatures.
2. For each bit position she notes which secrets she has seen: one of the two, or both.
3. She hashes candidate messages; the experiment uses "attacker: pay Mallory 1000 ETH (seed 1) #0", "#1" and so on.
   She keeps the first one whose digest has, at every position where she knows only one secret, the bit of that
   secret.
4. She takes, at every position, the secret that the bit of her digest selects. This is a valid signature under
   Alice's public key.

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

"sigs seen" is the number of Alice's signatures that Mallory holds. "both known" counts the positions where she
knows both secrets, and "fixed bits f" the positions where she knows only one, so the two columns add up to 256
(133 + 123 = 256). At a fixed position her digest must have Alice's bit, which a random digest has with probability
1/2, so a message fits with probability 2^-f and she needs about 2^f tries. The script does not try when 2^f is
larger than its cap of 2,097,152 = 2^21 tries ("skipped", "infeasible here"). "tries" is the number of messages that
it hashed, "seconds" the time this took, and "forgery verifies" says whether Bob's check accepts the result.

After two signatures, 133 positions are free and 123 are fixed, so a random message is forgeable with probability
2^-123 per try. That is out of reach, but it is no longer 2^-256, and each further signature roughly halves the
fixed positions. After five signatures only 12 positions are fixed, so about 2^12 = 4,096 tries are expected; the
script forged a signature on the text "pay Mallory 1000 ETH" in 8,584 tries and 0.13 s. The rule is absolute:
**one key, one message**. A key with this rule is a **one-time signature (OTS)**.

Lamport gives us the two ideas that every later step keeps. Security comes from the one-wayness of the hash: the
signer reveals preimages, the verifier hashes them. And reuse is fatal, because revealed preimages cannot be
hidden again.

## 26.3 Winternitz: hash chains and the checksum

### 26.3.1 Signing several bits with one secret

Lamport spends one 32-byte secret per bit. The **Winternitz one-time signature (WOTS)** spends one secret per
*digit* of several bits. Write the digest in base B instead of base 2. For base B = 16, each digit has 4 bits and
the 256-bit digest becomes 64 digits, each between 0 and 15. We write x_i for digit i; digits are counted from 0 at
the start of the digest, as in the experiment. So a digest whose first byte is 0xA3 has x_0 = 10 (hex A) and x_1 = 3.

For each digit position i, Alice builds a **hash chain**. We write C[i][j] for the value at position j of chain i.
Positions count hash steps from the start, so j runs from 0 to B - 1. The start C[i][0] is secret; each next value
is the hash of the one before, C[i][j+1] = H(C[i][j]); and C[i][B-1] is the end. In base 16 a chain has 16 positions
and 15 hash steps. To sign digit value x_i, Alice reveals C[i][x_i], the element at position x_i. Bob hashes it
B - 1 - x_i more times and checks that he arrives at the published end.

Who holds what. The one-time private key is the list of the 64 secret chain starts. Alice draws them at random, like
Lamport's secrets; the experiment computes them from a seed (Section 26.5.2 explains how). The public key is the
list of the 64 chain ends. The experiment publishes one 32-byte hash of the ends instead, like Lamport's compressed
key in Section 26.2.2; this works because Bob rebuilds every end from the signature. The signature is 64 chain
values, one per digit, 32 bytes each. The three procedures:

1. **Key generation.** Alice chooses the 64 starts, walks each chain 15 steps to its end and publishes the ends (or
   their hash).
2. **Signing.** Alice hashes the message to the digest and cuts it into the digits x_0, ..., x_63. For each i she
   walks chain i from its start x_i steps and puts C[i][x_i] into the signature.
3. **Verification.** Bob computes the same digits from the message. For each i he hashes the received value
   15 - x_i more times. Every result must equal the published end of its chain (or the hash of all results must
   equal the published hash).

Section 26.3.3 adds three chains for a checksum, so the real key has 67 chains. (In the experiment, each chain step
also hashes the key number, the chain number i and the position j; Section 26.5.4 explains why real schemes do
this.)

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

A note on one source. leanSpec is the Python specification of lean consensus. Its repository was archived on
29 November 2026 (commit `657c740`), and its README now says: "The Lean Ethereum specifications continue in EthLib,
the Lean 4 specification library of Ethereum." This chapter cites leanSpec in its last state. EthLib removed its
leanXMSS and leanSPHINCS modules on 4 December 2026. So on 7 December 2026 leanSig is specified in the archived
leanSpec, and leanXMSS and leanSPHINCS are specified in the leanVM repository.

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

Here w is the number of bits per digit, so the base is 2^w, and a 32-bit digest gives 32 / w message chains
("chains (no cs)"). Alice signs one message. Mallory hashes candidate messages until one has every digit greater
than or equal to Alice's digit at the same position; she then walks each chain forward to her digit. A random digit
is at least x_i in B - x_i of the B cases, so "P(forge)/try", the chance that one candidate fits, is the product of
(B - x_i) / B over all chains. "tries" is the number of candidates that she hashed. The second half repeats the
attack with the checksum of the next section, on a fresh key, with Alice's message and Mallory's fitting message from
the first half. "chains (cs)" counts all chains, checksum chains included, and the next column counts the checksum
chains in which Mallory's message needs a lower position than Alice's signature reveals.

### 26.3.3 The repair: a checksum

The classic repair adds a **checksum**: a number that goes *down* whenever a message digit goes up. Alice computes

```text
checksum = Σ (B - 1 - x_i)      over all message digits i
```

writes it in base B, and signs its digits with extra chains, exactly like message digits. Each term B - 1 - x_i is
the number of steps that chain i still has to go to its end. The checksum always has the same number of digits,
enough for the largest possible checksum, and its most significant digit comes first. Bob computes the checksum from
the message digits himself, so nobody can choose it freely, and he verifies the checksum chains like the others.

> **Example.** Return to the toy key of Section 26.3.2: 4 message chains in base 4. The largest checksum is
> 4 × 3 = 12, which needs two base-4 digits (4 ≤ 12 < 16), so the key has 4 + 2 = 6 chains. Alice signs the digits
> (2, 3, 3, 1). Her checksum is (3 - 2) + (3 - 3) + (3 - 3) + (3 - 1) = 3, which is 03 in base 4, so she signs the six
> digits (2, 3, 3, 1, 0, 3). Mallory wants (3, 3, 3, 3), which she reached without the checksum. Its checksum is 0,
> written 00, so she must sign (3, 3, 3, 3, 0, 0). Chain 5 is at position 3 in Alice's signature and would have to go
> back to position 0. That means inverting H, so the forgery fails.

If Mallory raises any message digit, the checksum falls, so at least one checksum digit falls, and that chain would
need a backward step. (A smaller number written with the same count of digits has a smaller digit at the first
place where the two differ, as 0 < 3 in the last digit of the example.) Lowering a message digit to raise the
checksum does not help her either, because that needs a backward step in a message chain. In the table above, the
columns on the right show that the same attacker message needed one or two backward steps in the checksum chains,
and the forgery failed every time.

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

"len1" is the number of message digits, "len2" the number of checksum digits, and "chains L" their sum. "sig B" is
L × 32 bytes. The last three columns count hash calls. For base 16, key generation is 67 calls that compute the
chain starts from the seed, 67 × 15 = 1,005 chain steps, and 1 call that hashes the 67 ends into the 32-byte public
key: 67 + 1,005 + 1 = 1,073. Signing is the 67 chain starts, the digest and the steps up to each digit; verification
is the digest, the remaining steps and the hash of the ends.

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

The names in this pseudocode:

- `encode` cuts the hash into v digits of base B, as in Section 26.3.1; v is the number of chains, and each digit
  names a position in its chain.
- `params` stands for public values of the key that enter the hash. Section 26.5.4 explains them; the toy of
  `target_sum.py` has none.
- `start` is the first randomiser that the signer tries. Real schemes compute it from the secret seed and the
  message, so that Mallory cannot predict it, and so that signing the same message again gives the same signature;
  Section 26.4.3 shows how leanXMSS does it. The toy instead makes each new randomiser a fresh hash of the seed, a
  counter and the message.
- T is the target sum, and `1 / P(sum = T)` is the expected number of tries, where P(sum = T) is the probability that
  the digits of a random hash sum to T. Section 26.4.2 shows how to compute it.

The signer keeps the first randomiser that gives a codeword and throws the others away. Each try costs one hash of
the message (the toy spends a second call to make the randomiser), and the tries are the whole price of grinding.
The verifier does not search: it hashes once, with the randomiser from the signature. Its check `sum(digits) == T`
is what stops forward walking. Without it, Mallory could walk chains forward from Alice's signature, as in Section
26.3.2.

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
482 every time: 64 × 15 - 480 = 480 chain steps, 1 call for the digest and 1 for the hash of the ends. Its signature
is the 16-byte randomiser and 64 chain values: 16 + 64 × 32 = 2,064 bytes. When the verifier is a proof system with
a fixed budget per signature, a constant cost is worth more than a low average.

**A dial between signer and verifier.** The signer walks T steps in total, the verifier walks the rest. If T is set
above the mean digit sum, the verifier walks less and the signer grinds more, because high sums are rare.

How rare? P(sum = T) is the share of all B^v digit vectors whose digits sum to T. The experiment counts them exactly.
It adds one digit at a time and keeps, for every possible sum, the number of vectors that have it (this is called a
convolution). A small case shows the idea: of the 16 vectors of 2 digits in base 4, four have sum 3, namely (0, 3),
(1, 2), (2, 1) and (3, 0). So P(sum = 3) = 4/16 = 1/4, and a signer with T = 3 expects 4 tries.

The experiment shows the dial for 64 chains in base 16 (mean sum 64 × 7.5 = 480). The output is printed here in two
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

"expected tries" is 1 / P(sum = T). "measured tries" is the mean over the signatures that the script made, and
"sigs" is their number: 100, or fewer when the script's budget of about 300,000 tries per row runs out first
(300,000 × 2.71 × 10^-4 ≈ 81 at T = 580). The second half gives the chain steps: the signer walks T, and the
verifier walks 64 × 15 - T = 960 - T. At T = 480 the signer's 93 expected tries cost less than its 480 chain steps;
at T = 580 its 3,690 tries cost more than six times its 580 chain steps.

Moving T from 480 to 580 saves the verifier 100 chain steps and costs the signer about 40 times more tries. In
Ethereum's setting that is a good trade. A validator signs one message per slot; the aggregator that verifies
signatures inside a proof (Chapter 27) verifies thousands.

The experiment also ran the forward-walking attack against the target-sum scheme, with a toy 32-bit digest (8 chains
in base 16, T = 60) so that Mallory finds candidates quickly. Of 300,000 attacker digests, 357 could be reached by
walking chains forward from Alice's signature. None of them had the required sum, so no forgery verified: a digest
reached by walking forward, and different from Alice's, has a sum above 60.

### 26.4.3 The two Ethereum encodings

Ethereum's two main parameter sets both use target sums. Here is where their numbers come from.

**leanSig in leanSpec** (`PROD_CONFIG` in `leanSpec/src/lean_spec/spec/crypto/xmss/constants.py`): `DIMENSION = 46`
chains, `BASE = 8` (digits 0 to 7), `TARGET_SUM = 200`. The mean sum of 46 uniform digits is 46 × 3.5 = 161, so the
target sits above the mean. The verifier walks 46 × 7 - 200 = **122** chain steps instead of 161. Our convolution
(the same method as the experiment) gives P(sum = 200) ≈ 0.0011, so about 913 expected tries, well below the cap
`MAX_TRIES = 100_000`. If all 100,000 tries fail, signing stops with an error; with about 100,000 / 913 ≈ 110
expected successes in that many tries, this practically never happens. The randomiser `rho` is 7 field elements
(28 bytes). The signer derives each one from its secret PRF key, the slot, the message and the try counter, so
signing the same message in the same slot again gives the same signature.

The digits come from field elements of the KoalaBear field, whose prime is P = 2^31 - 2^24 + 1 = 2,130,706,433 (Table
26.2 in Section 26.8.1; this P is not the public parameter of Section 26.5.4). The message hash is Poseidon, a hash
built from field arithmetic (Section 26.9), and one call outputs ⌈46 / 8⌉ = 6 such elements. Each element is split into
`Z = 8` base-8 digits, which gives 48 digits, and the first 46 are used. The split rests on `Q * BASE^Z == P - 1` with
`Q = 127`: 127 × 8^8 = 127 × 16,777,216 = 2,130,706,432 = P - 1. The element is divided by Q, rounded down, and the
quotient, a number from 0 to 8^8 - 1, is written as 8 base-8 digits. Each quotient comes from exactly Q values, except
that the one value P - 1 has no quotient. The construction rejects that value, so that the digits are exactly uniform;
ePrint 2026/016 calls this an **aborting** encoding. A rejection happens with probability 1/P ≈ 4.7 × 10^-10 per
element, and the signer then tries the next randomiser.

**leanXMSS** (the draft specification in the leanVM repository, in its state of 5 December 2026, commit
`2af6d8f4`): v = 64 chains of 4 positions (digits 0 to 3) and T = 133. The digest is 16 bytes, that is 128 bits, and
gives exactly 64 base-4 digits, one per chain. The specification reads the digest D as a little-endian number and
takes digit i as x_i = ⌊D / 4^i⌋ mod 4, so x_0 is made of the two lowest bits. A digest is a codeword when its 64
digits sum to 133. The mean sum of 64 uniform digits is 64 × 1.5 = 96, so the target sits far above the mean, and
codewords are rare. Our convolution
gives P(sum = 133) ≈ 7.15 × 10^-6, about 2^-17.1, so about 139,942 expected tries (`python compare.py`, table 3).
The specification gives the same value: "a signature takes about 2^17.1 trials on average, one permutation each".
The verifier walks 3 × 64 - 133 = **59** chain steps; with the target at the mean it would walk 96. The
specification arranges the input so that each trial is exactly one Keccak permutation: the randomiser is a counter
added to a start value, not a fresh hash. In detail:

1. The signer computes the start value R_0, a 16-byte hash of its secret (derived from the seed), of the leaf index
   and of the 32-byte message. Mallory, who lacks the secret, cannot predict it.
2. Trial c, for c = 0, 1, 2, ..., uses the randomiser ρ_c = R_0 + c (as a 128-bit number) and hashes the public
   parameter, an address, the message and ρ_c: 16 + 16 + 32 + 16 = 80 bytes. An input of fewer than 136 bytes costs
   one Keccak permutation (Section 26.5.4 explains the parameter and the address).
3. The signer keeps the first ρ_c whose digest is a codeword. It gives up after A_max = 2^32 trials (the decision box
   below gives the probability of that).

The same message at the same leaf index always gives the same ρ: the specification calls signing "deterministic".
The expected 139,942 trials are 139,942 permutations. At the 2^28 = 268,435,456 permutations per second that the
specification uses for its estimate of key generation, that is 139,942 / 268,435,456 ≈ 0.52 ms per signature.

The draft of November 2026 used the same idea with other numbers: v = 58 chains and T = 106. Its 16-byte digest also
gave 64 digits, so a codeword needed two things. The last six digits had to be zero, which happens with probability
(1/4)^6 = 2^-12. The first 58 digits, with mean sum 58 × 1.5 = 87, had to sum to 106, which our convolution puts at
about 2^-8. Together that was about 2^-20, and the verifier walked 3 × 58 - 106 = 68 chain steps. The December
parameters use all 64 digits, grind about 7 times less (2^20 / 2^17.1 ≈ 7.5) and save the verifier 9 chain steps.
Section 26.9.3 explains why the parameters changed.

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
>   random, and leanXMSS caps it at 2^32 trials per signature. Its specification of 5 December 2026 states that all
>   of them fail "with probability below exp(-2^14)".
> - **Status.** Specified in leanSpec (the KoalaBear/Poseidon parameter set run on the pq-devnets) and in both
>   leanXMSS drafts: the two-layer draft of November 2026 and the one-tree draft of 5 December 2026.

## 26.5 Many messages: a Merkle tree of one-time keys

### 26.5.1 The problem

We now have a one-time signature of 1-2 KB. A validator on today's beacon chain signs one attestation per 32-slot
epoch of 384 s, about 82,000 per year (31,557,600 s / 384 s), and a lean-consensus validator signs in every 4-second
slot, about 7.9 million times per year. A fresh public key for every
signature is useless: Bob would need to learn each new key from a trusted source, and the state would hold millions
of them.

What we want is one short public key that vouches for many one-time keys.

### 26.5.2 The Merkle tree

A **Merkle tree** hashes a list of values in pairs, then pairs of pairs, up to a single **root** (Chapter 2). Here
the list is a list of one-time public keys. Alice makes 2^h one-time key pairs, numbered 0 to 2^h - 1, and builds a
tree over their public keys. She publishes only the root. The root is her long-term public key: 32 bytes, however
large h is.

**Names for the nodes.** We write N(l, i) for the node at level l and position i. Levels are counted from the
bottom: the leaves are level 0 and the root is level h. Positions are counted from the left and start at 0. So
N(0, 5) is the sixth leaf, and N(h, 0) is the root. Every node is a hash,
and a node above the leaves is the hash of its two children:

```text
a leaf:                    N(0, i) = H( one-time public key i )
a node above the leaves:   N(l, i) = H( N(l-1, 2i) || N(l-1, 2i+1) )
the root, the public key:  N(h, 0)
```

A one-time public key is a list of chain ends, 64 hashes or more (Sections 26.3 and 26.4). The first line compresses
that list to one hash, the **leaf**. The number i of the one-time key is the **leaf index**.

```mermaid
flowchart TD
    R(["N(3,0) = root<br/>the public key"])
    R --> N20["N(2,0)"]:::path
    R --> N21["N(2,1)"]
    N20 --> N10["N(1,0)"]
    N20 --> N11["N(1,1)"]
    N21 --> N12["N(1,2)"]
    N21 --> N13["N(1,3)"]:::path
    N10 --> L0["N(0,0)"]
    N10 --> L1["N(0,1)"]
    N11 --> L2["N(0,2)"]
    N11 --> L3["N(0,3)"]
    N12 --> L4["N(0,4)"]:::path
    N12 --> L5["N(0,5)<br/>leaf 5"]:::shown
    N13 --> L6["N(0,6)"]
    N13 --> L7["N(0,7)"]
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows a whole tree of height h = 3: 8 leaves, so 8 one-time keys, and 15 nodes in total. Alice signs
with one-time key number 5 (thick border). The three nodes with a dashed border are explained under "Signing".

**What the private key is.** Alice must be able to sign with any of her 2^h one-time keys. The plain solution is to
store all of them. A one-time private key is the list of the secret chain starts (Section 26.3.1), about 2 kB, so a
tree of height 32 would need more than four billion of them: about 9,000 GB. Real schemes store one **secret seed**
instead, a random value (32 bytes in our experiment), and compute each chain start from it when it is needed:

```text
secret start of chain j of one-time key i  =  PRF(seed, i, j)
```

A **pseudorandom function (PRF)** is a hash that takes a secret key as one of its inputs. Somebody who does not know
the seed cannot tell its outputs from random values, and cannot compute one output from other outputs.

```mermaid
flowchart LR
    S(["secret seed"])
    C0["chain starts of key 5<br/>(one-time private key)"]
    C1["chain ends of key 5<br/>(one-time public key)"]
    L["leaf N(0,5)"]
    S -- "PRF(seed, 5, j)<br/>for every chain j" --> C0
    C0 -- "H, many times<br/>along each chain" --> C1
    C1 -- "one H over<br/>all the ends" --> L
```

The picture shows where leaf 5 comes from. Alice stores only the seed. She computes the three boxes to the right of
it when she needs them, and only the first of them is secret. The other leaves are made in the same way, with their
own number in place of 5.

So Alice's private key is the seed, and nothing else in the tree is a stored secret:

| Item | What it is | Who knows it |
|---|---|---|
| Secret seed | the private key; every chain start is computed from it | only Alice |
| Chain starts of key i | the one-time private key i; computed when needed, then thrown away | only Alice |
| Chain ends of key i | the one-time public key i | anybody who sees a signature made with key i |
| Leaves and upper nodes | hashes of public values; not secret | Alice computes them; a signature shows h of them |
| Root | the long-term public key | everybody |
| Next unused leaf index | the **state** of the key; not secret, but it must never go back (Section 26.5.5) | Alice |

Real schemes add small things to this list. RFC 8391 keeps a second secret from which it computes the random value
r of each signature (below), and a public value that goes into every hash call (Section 26.5.4).

**Key generation.** Alice chooses the seed. For every i from 0 to 2^h - 1 she computes the chain starts of key i,
walks each chain to its end and hashes the ends into the leaf N(0, i). Then she hashes pairs of nodes, level by
level, up to the root. She must compute every one-time key once, so key generation costs 2^h times the work of one
one-time key. That is the price of a large tree. Alice may keep the nodes of the tree in a file, because they are
not secret, or throw them away and compute them again from the seed. "A tree with a billion leaves" below shows
what she really does when the tree is large.

**Signing with key e.** Alice does two things:

1. She computes the chain starts of key e from the seed and makes a one-time signature of the message with them,
   as in Section 26.3 or 26.4.
2. She adds the **authentication path**: for every node on the way from leaf e to the root, the node next to it
   under the same parent, called its **sibling**. That is one hash per level, h hashes in total.

In the picture e = 5. The way up from the leaf is N(0,5), N(1,2), N(2,1), root. The siblings on this way are N(0,4),
N(1,3) and N(2,0), the dashed nodes. Alice has them because she kept the nodes of the tree, or because she computes
them again from the seed.

**Verifying.** Bob has the root, the message and the signature. He never sees the seed, and he does not need any
other leaf.

1. He walks every chain of the one-time signature to its end (Section 26.3) and hashes the ends. If the signature is
   good, the result is the leaf N(0, 5).
2. He climbs to the root with the path. The index tells him on which side each sibling stands: a node at an even
   position is a left child, and a node at an odd position is a right child. The position of the parent is the
   position of the child divided by 2, rounded down.
3. He compares the result with the root that he knows. If the two are equal, he accepts the signature.

For e = 5 the climb of step 2 has three hash calls:

```text
position 5 (odd):  N(1,2) = H( N(0,4) || N(0,5) )  sibling N(0,4) on the left
position 2 (even): N(2,1) = H( N(1,2) || N(1,3) )  sibling N(1,3) on the right
position 1 (odd):  N(3,0) = H( N(2,0) || N(2,1) )  sibling N(2,0) on the left
```

Why can Mallory not cheat? She has two ways, and both are closed. To sign with one of Alice's one-time keys, she
needs its chain starts, which only the seed gives (Section 26.3). To make Bob accept a one-time key of her own, she
must find a leaf and siblings that hash to Alice's root. That means finding a second input of H with the same
output as a known input, which second-preimage resistance forbids (Chapter 2).

**A tree with a billion leaves.** The example has 8 leaves, and Alice could keep all of it on one sheet of paper. A
real key is much larger. Take h = 30: the tree has 2^30 = 1,073,741,824 one-time keys, about a billion. (Ethereum's
validator keys have 2^32, four times more.) Three questions come up at this size.

*Where are the billion one-time public keys stored?* Nowhere. A one-time public key is only a step of a calculation.
Alice computes it from the seed, hashes it into its leaf and throws it away. She can compute any of them again at
any time: key number i needs only the seed and the number i. Bob needs no list of them either. The root stands for
all of them, and each signature lets him rebuild the one key that it uses. Nobody could afford the list anyway. With
the Winternitz keys of Section 26.3, 2^30 one-time public keys of 2,144 bytes are 2,144 GiB. Even the leaves alone,
one 32-byte hash for each key, are 32 GiB.

*How are they generated?* All of them, one after the other, once, during key generation. There is no shortcut,
because the root depends on every leaf. In our experiment one one-time key costs 1,073 hash calls: 67 chain starts,
67 chains of 15 steps, and 1 call for the leaf. So the leaves of the whole tree cost

```text
2^30 keys × 1,073 hash calls = 1,152,124,977,152 hash calls
                             = about 1.15 × 10^12, that is 1,150 billion
```

and the 2^30 - 1 nodes above them add only one call each, about 1 billion more. So the count of hash calls is about a
thousand times the count of keys, because every key has many chains and every chain has many steps. If one hash call
takes 0.3 to 1 µs, the estimate that Section 26.7.4 uses for one processor core, this is 4 to 13 days on one core. The
work divides well over many cores, because each leaf is computed on its own. It needs little memory: Alice goes through
the leaves from left to right and keeps only the nodes that still wait for their right neighbour, at most one per level.

*How does Alice find the authentication path later?* The path needs 30 nodes of the tree, and Alice has thrown the
tree away or has kept only a part of it. She has three choices:

| What Alice keeps | Its size for h = 30 | Work for a signature |
|---|---|---|
| Only the seed | 32 bytes | she builds the whole tree again: about 1.15 × 10^12 hash calls |
| Every node of the tree | 2^31 - 1 hashes of 32 bytes, about 64 GiB | she looks up 30 nodes |
| The nodes from level 15 up, and the block of 2^15 leaves in which she signs now | twice 2^16 hashes, about 4 MiB | she looks up 30 nodes; once per 32,768 signatures she builds a new block |

The third choice is the usual one, and Ethereum's schemes are built for it (Section 26.7.4). The nodes from level
15 up are 2^16 - 1 hashes, about 2 MiB, and Alice computes
them once, during key generation. Below each node of level 15 hangs a block: a small tree with 2^15 = 32,768 leaves.
Alice builds the block that holds her current leaf, which costs 32,768 × 1,073 = 35,160,064 hash calls, 10 to 35
seconds on one core by the same estimate. A path is then 15 siblings from the block and 15 from the kept upper
part. While the leaf index stays in the same block, a signature costs almost nothing beyond the one-time signature.
When the index leaves the block, Alice builds the next one, best before she needs it.

So a key with a billion one-time keys is, on disk, a seed, a counter and a few megabytes of public hashes. The
price is the long key generation. A signer that will not use all leaves can build only a range of them and so pay
only for that range. Section 26.7.4 gives these numbers for Ethereum's schemes (the split into an upper part and
blocks, and keys over a range of leaves), and Section 26.7.5 lists what a validator must store and back up.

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

Each row is one tree height h. "leaves" is 2^h, the number of one-time keys and so of signatures. "WOTS sig B" is
the one-time signature, 67 × 32 = 2,144 bytes in every row. "auth path B" is h × 32 bytes. "total sig B" adds the
4-byte leaf index: for h = 10, 4 + 2,144 + 320 = 2,468 bytes. "pk B" is the public key, the 32-byte root.

These are the sizes of our toy, which has no randomness field. The parameter set XMSS-SHA2_10_256 of RFC 8391 has
the same one-time signature and the same path, plus the 32-byte r: 4 + 32 + 67 × 32 + 10 × 32 = 2,500 bytes, and
XMSS-SHA2_20_256 is 2,820 bytes (RFC 8391, Table 3).

This is the good news of the chapter. Going from one message to four billion messages costs 1,024 bytes of path,
and the public key stays at 32 bytes. With the target-sum one-time signature instead of classic WOTS, the toy h = 32
signature is 4 + 2,064 + 1,024 = 3,092 bytes (`python compare.py`). Ethereum's real parameter sets come down to
2,536 and 1,556 bytes, and Section 26.8 shows exactly how.

### 26.5.4 Tweaks: every hash call is different

Real schemes do not use a bare H. They use a **tweakable hash**: a hash that also takes a public parameter of the key
and a **tweak** (in leanXMSS, an **address**) that names the position of the call: which kind of hash, which
one-time key, which tree node, which chain step. In leanXMSS the call is Th(P, A, M) = H(P || A || M), cut to its
first 16 bytes, with a 16-byte public parameter P and a 16-byte address A. Here H is Keccak-256, Ethereum's hash, and
|| joins byte strings. The three inputs:

- **P, the public parameter**, is the same in every hash call of one key and differs from key to key. In leanXMSS
  nobody picks it by hand: key generation computes it as a hash of Alice's secret seed, so she can compute it again
  at any time. It is stored in the public key, next to the root, and Bob reads it from there.
- **A, the address**, says where in the key the call stands: what kind of hash it is, and which one-time key, chain
  step or tree node. Nobody stores addresses. Signer and verifier both build A from the leaf index and the position
  of the call.
- **M** is the data that the call hashes: a chain value, two child nodes, the chain ends of a leaf, or the message
  with the randomiser.

The leanXMSS specification packs an address into 16 bytes: a 4-byte number lo, a 3-byte number hi, one byte that
holds a type τ plus 32 × μ, where μ is a chain step, and 8 zero bytes. The table shows what an address holds for
each kind of call; e is the leaf index, and N(l, j) is the tree node of Section 26.5.2.

| Hash call | Type τ | lo | hi | μ |
|---|---|---|---|---|
| secret chain starts of key e (one call gives two) | 0 | e | pair number | 0 |
| chain step from position μ to μ + 1, key e | 1 | e | 0 | μ |
| leaf of key e (hash of its chain ends) | 2 | e | 0 | 0 |
| tree node N(l, j) | 3 | j | l | 0 |
| public parameter P | 5 | 0 | 0 | 0 |
| start value R_0 of the randomiser, key e | 7 | e | 0 | 0 |
| message digest, key e | 12 | e | 0 | 0 |

The chain number does not stand in the address: a chain step hashes it, as a 16-byte number, in M after the chain
value. So in leanXMSS the step from position 1 to position 2 of chain 10 of key 5 is Th(P, A, C[10][1] || 10), with
lo = 5, hi = 0 and the type byte 1 + 32 × 1 = 33 in A. The node N(1, 2) of the picture in Section 26.5.2 uses lo = 2,
hi = 1 and type 3.

In leanSpec, P is 5 field elements drawn at random during key generation and kept in both the public and the secret
key, and the tweaks carry a prefix for chain (`0x00`), tree (`0x01`) and message (`0x02`) hashing. Our toy uses
simpler tweaks (a letter and the numbers in each hash call) and no public parameter, so its public key is the root
alone.

The purpose is domain separation. The registry post says the tweaks ensure that "different uses of the hash (tree
nodes, chain steps, message hashing) cannot collide across contexts". Without addresses, every chain step of every
one-time key, and every tree node, would be the same function, and a value computed for one place would also fit
at another. Section 26.10.5 gives the deeper reason, multi-target attacks: P and A make each of the many hash
outputs of a key the output of a different function, so that one guess of Mallory's can hit only one of them.

This matters for the byte count: the public parameter is part of the public key. In leanSpec it is 5 field elements
(5 × 4 = 20 bytes), in leanXMSS 16 bytes. That is why the public keys are 32 + 20 = 52 and 16 + 16 = 32 bytes rather
than the root alone.

### 26.5.5 The new problem: state

Every leaf is a one-time key, so the signer must never use a leaf twice. In generic XMSS the signer keeps a counter,
signs with the next unused leaf, and stores the new counter. The experiment shows what happens when an operator
restores a backup of the key file after a crash. Its key has h = 4, so 16 leaves, and a toy 32-bit digest in base 16:
8 message chains and 2 checksum chains per leaf. The signer's steps:

1. Alice signs three messages, at leaves 0, 1 and 2. Her counter is now 3.
2. The operator copies the key file: the seed and the counter 3.
3. Alice signs "vote slot 3, head A" at leaf 3. Her counter becomes 4.
4. The machine dies, and the operator restores the copy. The counter is 3 again.
5. Alice signs "vote slot 4, head B", again at leaf 3.

Mallory sees both signatures. She attacks in three steps:

1. For each of the 10 chains of leaf 3 she keeps the value from the signature with the lower position. She can walk
   forward from it.
2. She hashes candidate messages until one has, in every chain, checksum chains included, a digit at least as high
   as that lower position.
3. She walks each chain forward to her digit, and copies the leaf index 3 and the authentication path from one of
   Alice's signatures. The path is the same for both, because it depends only on the leaf.

The output (`python xmss.py`; the title and the last column header are wrapped or shortened to fit):

```text
State rollback: backup restored -> leaf reused -> forgery
(TOY 32-bit digest, h=4, w=4)
reused leaf  attacker tries         forged message  verifies under root
-----------  --------------  ---------------------  -------------------
          3              64  attacker (seed 1) #63                  yes
```

"reused leaf" is the leaf that signed twice. "attacker tries" is the number of candidate messages that Mallory
hashed in her step 2. "forged message" is the candidate that fitted: the candidates are numbered from #0, so #63 is
the 64th. "verifies under root" says that Bob, who knows only Alice's root, accepts the forged signature.

The digits of this run show the attack. We printed them with the experiment's own functions; the 8 message digits
come first, and the 2 checksum digits stand after the bar:

```text
message A at leaf 3:     6  1 13  4  3  3 14  6 | 4  6
message B at leaf 3:    12  7  5  5 15 13  7  5 | 3  3
lower position:          6  1  5  4  3  3  7  5 | 3  3
attacker (seed 1) #63:  11  4  7 15  4  9  7  6 | 3  9
```

Every digit of the attacker's message is at least the lower position, so Mallory can walk every chain forward. A
random candidate fits with probability (16 - 6)/16 × (16 - 1)/16 × ... × (16 - 3)/16 ≈ 0.051 over the 10 chains, so
about 1 in 20 candidates fits; this run needed 64.

After the restore the signer signed a different message at leaf 3 again. Mallory, holding both one-time signatures,
knows every chain of leaf 3 at the lower of the two revealed positions, and found a forgeable message after 64 tries.
The checksum does not save the key: Alice's two checksums differ, and each of Mallory's checksum digits only has to
be at least the lower of Alice's two. With a real 256-bit digest the same reuse gave a per-message forgery
probability of at most about 2^-40.5 for this seed. The script computes this bound from two random digests, as the
product of (16 - lower position) / 16 over the 64 message chains; the checksum chains could only make it smaller.
So Mallory needs at least about 2^40.5 ≈ 1.6 × 10^12 candidate messages: slow for a Python script, but within reach
of dedicated hardware.

This defect is why stateful hash-based signatures stayed in niches such as firmware signing. The forum post
ethresear.ch 26003 (September 2026) collects the views of practitioners. One co-author of the IETF guidance on state
management calls the state "such a huge footgun", and another expert reports that even secure hardware finds it hard
to keep a counter against a malicious adversary. The next section shows the two ways in which Ethereum's designs
handle this defect. Lean consensus turns it into a rule that the protocol already enforces. The beacon-chain draft
did the same until December 2026 and now hands the counter back to the validator client.

## 26.6 Synchronized signatures: the slot is the counter

This section teaches the idea on which leanSig and lean consensus rest: the protocol clock chooses the leaf. The
beacon-chain draft used the same idea until 4 December 2026. Since 5 December 2026 it lets the validator client
count its leaves instead. Sections 26.6.1 to 26.6.3 explain the clock, and Section 26.6.4 explains the counter, why
the draft moved to it and what the move costs.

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
  in leanSpec, the claim that a proof of many signatures proves (Section 26.9.1), even keeps the slot outside the
  proof: "The message and slot stay outside the proof. The verifier
  rederives them from the block body it already trusts." The beacon-chain draft of November 2026 said the same of
  its own leaves: "Each signature carries its leaf index, and verification checks that the message may use it."
- **An honest validator cannot reuse a leaf by accident**, as long as it does not double-vote. Equivocation and leaf
  reuse become the same event.

Here is the rule step by step, for Alice's attestation key in lean consensus, where one leaf serves one 4-second
slot. The functions are those of leanSpec (`spec/crypto/xmss/interface.py`).

1. **Key generation.** Alice builds a key whose leaves cover the slots in which she will vote, for example slots 0
   to 2^32 - 1. Leaf i is the one-time key for slot i.
2. **Signing.** In slot 1,000 Alice signs her vote with `sign(secret_key, slot, message)`, and the function uses
   leaf 1,000. The signature holds the randomiser, the chain values and the path, but no leaf index.
3. **Verifying.** Bob calls `verify(public_key, slot, message, signature)`. He takes the slot, and so the leaf,
   from the vote itself. A signature made at leaf 999 does not verify for slot 1,000, because Bob climbs the tree
   from position 1,000 and arrives at another root.
4. **What Alice remembers.** No counter. She remembers which vote she signed in each recent slot, as her
   slashing-protection database already does (Section 26.7.1). Then she never signs a second, different vote in
   slot 1,000, and so never a second message at leaf 1,000.

So a leanSig signature carries no leaf index at all (Section 26.8.1). A beacon-chain signature carries one, and in
November 2026 the verifier compared it with the leaf that the message was allowed to use (Section 26.6.3).

### 26.6.2 What the rule says exactly

The precise rule is about pairs of a leaf and a message. The leanSig README: "each pair of secret key and epoch must
not be used twice as input to `sign`". In leanSig's code an "epoch" is a leaf index, one period of the key's clock.
It is not a 32-slot epoch of the beacon chain: lean consensus passes the slot as this epoch. The leanXMSS specification:
"**A leaf index must never sign two different messages**: their two codewords would reveal every chain at the smaller
of their two positions."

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

The key's prepared window in the last row is the range of slots for which the signer holds built leaves at the
moment. In leanSpec, `sign` refuses any other slot. The activation window is the range of slots for which the key
was made. Outside it the root covers no one-time key at all, so nobody can sign there (Sections 26.7.3 and 26.7.4).

The last cell of the first row needs care. Mallory can forge only at the broken leaf, because every other leaf
is a different one-time key. At the broken leaf she can produce further valid signatures on messages of her choice.
What those messages may be depends on the verifier. Where the verifier checks that a message may use its leaf, as
lean consensus does with leaf = slot, the broken leaf signs only for that one slot. A validator that equivocates
once then hands the network a supply of further equivocations in its name, and nothing more. Where the verifier
accepts a signature at any leaf, as the beacon-chain draft has done since 4 December 2026, the broken leaf can sign
for any slot (Section 26.6.4).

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

**PQ-Gasper (consensus-specs branch `pq`): one key.** The beacon-chain draft (Chapter 31) gives each validator one
leanXMSS key for all its duties. Since 5 December 2026 the draft has no rule that ties a duty to a leaf. The
validator client gives every message the next unused leaf, whatever the duty, so several messages in one slot need
nothing special. Section 26.6.4 describes this counter.

**The layout of November 2026: one key, partitioned leaves.** Until 4 December 2026 the same draft stayed inside the
synchronized model. It split the 2^32 leaves of the key into ranges, and the verifier checked that each message used
a leaf of its range:

```mermaid
flowchart TD
    subgraph nov["November 2026 layout"]
        direction TB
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
    end
```

The picture is the line of leaf indices from 0 to 2^32 as the draft of November 2026 cut it, into four ranges; the
label between two boxes is the index at which the next range began. In the last range every slot owned 8 leaves,
and five of the eight offsets were in use: 0 for the proposer, 1 for the aggregate-and-proof, 2 for the PTC vote,
3 for the proposer preferences and 4 for the payload envelope.

The formulas, from `specs/_features/pq/beacon-chain.md` at commit `b73c695` (26 November 2026):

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
position, such as a voluntary exit, used a reserved leaf, and
"The signer MUST use each reserved leaf at most once, for example by allocating them in increasing order": for these
few messages, a counter had already returned.

An example with these formulas. Slot 1,000 lies in epoch 31 (1,000 / 32 = 31.25, rounded down). An attestation with
target epoch 31 used leaf 2^15 + 31 = 32,799. If the validator also proposed in slot 1,000, its block used offset 0:

```text
2^15 + 2^29 + 2^30 + 1,000 × 8 + 0
  = 32,768 + 536,870,912 + 1,073,741,824 + 8,000 = 1,610,653,504
```

A PTC vote in the same slot used offset 2, leaf 1,610,653,506. The verifier computed the same numbers from the
message and rejected a signature that carried any other leaf index.

How long would this layout have lasted? We do the arithmetic. The per-slot range had
2^32 - 2^30 - 2^29 - 2^15 = 2,684,321,792 leaves, so 2,684,321,792 / 8 = 335,540,224 slots. At 12 s per slot that is
4,026,482,688 s, about 127.6 years counted from the beacon chain's genesis. The attestation range, 2^29 epochs of
384 s, would have lasted about 6,500 years. The PQ-DC design signs attestations once per 8-slot round instead of
once per epoch, which would have made the same range last about 1,630 years (Chapter 31). None of these limits
mattered in practice. The cost of the layout was elsewhere: a key had to hold 8 leaves for every slot, and a
validator signs at only a few of them. Section 26.6.4 shows how much that weighed.

> **Design decision: the leaf index comes from the protocol clock**
>
> - **The question.** How does a validator choose the leaf for each signature, so that no leaf signs two
>   messages? Discussed on Discord in August 2025 for lean consensus. The beacon-chain draft took the same answer
>   in November 2026 and gave it up in December 2026 (the box at the end of Section 26.6.4).
> - **The options.** (a) A private counter, as in generic XMSS, with the last index stored by the signer or in
>   the beacon state. (b) Leaf = slot (or epoch), with separate keys or leaf ranges for different duties.
>   (c) A stateless scheme with no leaves to track (Section 26.10).
> - **The choice and the reason.** (b), for lean consensus. The argument, from the August 2025 discussion and the
>   registry post: the protocol already forces a validator to sign at most once per slot or epoch, so the clock is a
>   counter that every honest validator keeps anyway, and "this strict timeline allows us to bypass the significant
>   verification overhead of fully stateless schemes" (ethresear.ch 25040).
> - **If we had chosen differently.** With (a), every signer would need a crash-safe counter that never goes back,
>   and a counter stored in the beacon state would need a state write for every signature: about 24,600 extra
>   updates per slot at today's validator count. Nothing would stop a restored backup from reusing a leaf. The
>   beacon-chain draft accepted this risk on 5 December 2026, with the counter in the validator client. With (c),
>   no state at all, but about 5 times larger signatures and about 5.2 times more verification hashing (7,740 bytes
>   and 515 Keccak permutations for leanSPHINCS against 1,556 bytes and 100 for leanXMSS). Option (c) would be
>   better for anyone whose signing is not tied to a clock: that is why accounts use it (Chapter 39).
> - **Status.** Specified for lean consensus: leanSpec (leaf = slot, pq-devnets). The PQ-Gasper draft followed it
>   from November 2026 until 4 December 2026 and has used option (a) since 5 December 2026.

> **Design decision: two keys or one key with leaf ranges**
>
> - **The question.** A validator must sign several message types in one slot. How do they get distinct leaves?
> - **The options.** (a) Separate keys per duty (leanSpec: attestation key and proposal key). (b) One key whose
>   leaf space is split by message type (PQ-Gasper in November 2026). (c) Even/odd leaves, the short-term plan of
>   interop call #29. (d) One key and one counter: every message takes the next unused leaf, whatever its type
>   (PQ-Gasper since 5 December 2026).
> - **The choice and the reason.** Lean consensus chose (a) from pq-devnet-4 onwards; the call notes called it the
>   long-term "dual key system with independent lifetimes". The beacon-chain draft needs only one registered key
>   per validator: the registration draft EIP-8483 and the migration plan register one leanXMSS key in place of
>   each BLS key. In November 2026 the draft split that key's leaves by type, (b). On 5 December 2026 it moved to
>   (d), when it dropped slot-derived leaves altogether (Section 26.6.4).
> - **If we had chosen differently.** With (a) on the beacon chain, each validator would register two or more 32-byte
>   keys, doubling the key part of the state (about 25 MB more for 786,795 validators) and doubling key
>   generation; but each key's leaves would last longer and a broken attestation leaf would not touch block
>   signing. With (b) in lean consensus, a key of 2^32 leaves would cover fewer slots, but one registration would
>   suffice. With (b) kept on the beacon chain, a verifier could read the duty from the leaf, but every key would
>   hold 8 leaves per slot, used or not. With (c), every key loses half of its lifetime, and adding a third duty
>   breaks the scheme.
> - **Status.** (a) Devnet (pq-devnet-4 and pq-devnet-5). (d) Specified in branch `pq` of consensus-specs since
>   5 December 2026, under debate together with the whole PQ-Gasper design (Chapter 31). (b) Replaced.

### 26.6.4 The beacon-chain draft since December 2026: a counter in the validator client

Between 4 and 5 December 2026 the beacon-chain draft left the synchronized model. Three commits on the `pq` branch
of consensus-specs show the steps:

- Commit `9e6a7e4` (4 December), "Stop enforcing which XMSS leaf a message is signed at". The verifier stops
  checking the leaf. The commit message adds: "Honest signers still follow the leaf layout so that they never reuse
  a leaf".
- Commit `0e087ac` (4 December), "Move the XMSS leaf layout to the honest validator guide". The layout becomes
  advice to the signer.
- Commit `60f3e77` (5 December), "Replace slot-based XMSS leaves with a leaf counter". Its message says: "Each
  signing function now takes the leaf to sign at instead of deriving it from the slot." The layout and its four
  constants are gone.

The draft now reads (`specs/_features/pq/beacon-chain.md` at commit `67c1688`, 7 December 2026): "XMSS is a
stateful scheme. A key covers a fixed number of one-time leaves, and signing two different messages at the same leaf
breaks the key. Each signature carries its leaf index, and verification accepts a signature at any leaf. An honest
signer picks its leaves so that it never reuses one".

The validator guide (`validator.md`) shows the smallest possible signer state, a **leaf counter**: one number that
names the next unused leaf. The code is the guide's; only its comment line is wrapped to fit the page.

```python
@dataclass
class XMSSLeafCounter:
    next_leaf_index: Uint64

def get_next_xmss_leaf_index(counter: XMSSLeafCounter) -> Uint64:
    """
    Return the next unused leaf of an XMSS key and advance ``counter``
    past it.
    """
    leaf_index = counter.next_leaf_index
    counter.next_leaf_index += 1
    return leaf_index
```

The guide warns at once: "This function is a minimal example of leaf management. Validator clients must make sure a
leaf is never used twice, even across restarts, crashes, concurrent signing requests, and migrations between
clients." Its section on protection adds the order of the steps: a client should "record that the leaf is used
before releasing the signature".

```mermaid
sequenceDiagram
    participant D as Duty
    participant V as Validator client
    participant S as Leaf record on disk
    participant N as Network
    D->>V: message to sign
    V->>S: read the next leaf n
    V->>S: write n + 1, wait for the disk
    S-->>V: stored
    Note over V: sign the message at leaf n
    V->>N: signature with leaf index n
```

Read the diagram from top to bottom. The write comes before the signature leaves the client. If the client stops
between the two steps, it loses one leaf, which is harmless; the other order could release a signature and then
forget that the leaf is used.

Here is the same procedure on one example. Alice's record on disk says 1,000: leaves 0 to 999 are used.

1. A duty arrives, for example an attestation. The client reads 1,000.
2. It writes 1,001 to disk and waits until the disk confirms the write.
3. It calls `xmss_sign(privkey, 1000, signing_root)` and gets a signature that carries the leaf index 1,000.
4. It sends the signature. The next duty, of any type, gets leaf 1,001.

Steps 1 and 2 must be one indivisible step. If two duties arrive at the same moment and both read 1,000, both sign
at leaf 1,000; this is the guide's "concurrent signing requests". Now the failures:

- **A crash after step 2.** On restart the client reads 1,001. Leaf 1,000 is never used; one leaf is lost.
- **A crash after step 4.** On restart the client reads 1,001, which is correct.
- **A restored backup.** Suppose the backup was made when the record said 900, and Alice restores it. The client
  signs again at leaves 900 to 999, which already signed other messages. Each of those leaves is now broken, and
  Mallory, who saw both signatures, can forge at it. The slashing-protection database does not catch this, because
  the two messages at one leaf are often of different types or slots.

The guide gives no starting value. Our reading: a new key starts at the first leaf that it holds, leaf 0 for a full
key, and its first message is the preregistration. Section 26.7.1 shows how a client recovers when it has lost the
record.

**Why the draft changed.** The decision was taken on the PQ consensus-layer breakout call #7 on 4 December 2026.
The call's transcript, which is machine-made, gives three reasons. Its speaker labels can be wrong, so we do not
name the speakers, and the roles we give them are our reading of those labels.

*Unused leaves are expensive for distributed validators.* A key with fixed leaves must hold a leaf for every slot
and every duty, used or not. The distributed-validator developer described it: "some of the original suggestions
were to say, let's prepare a leaf for every single slot, even though a validator only signs in, like, one slot in
the epoch", so "you'd have, like, massive amounts of leaves that go unused". He named the other way "dense" leaves:
"you have as many leaves as you have duties". We can count the difference. The November layout needed 8 leaves per
12-second slot, that is 8 × 31,557,600 / 12 = 21,038,400 leaves per year. A validator that takes one leaf per
signature needs 82,181 leaves per year for its attestations (31,557,600 / 384) and, by Obol's estimate, about 560
more for its other duties. 21,038,400 / 82,741 is about 254. Obol's own analysis says "about 250×". A distributed
validator computes each one-time key in a multi-party computation (Section 26.7.2), so it pays for every leaf.

*The protocol does not need to know.* A client developer said: "The protocol should be completely agnostic as to how
validators choose to use their leaves". A standard client can still follow a careful rule of its own, and a
distributed validator is, in his words, "Sophisticated enough to use a counter".

*A rule fixed now could block later designs.* The author of leanVM said: "I'm afraid that we pick some rules that we
think are good, and it makes DVT harder in practice". For attestations he concluded: "I believe we shouldn't enforce
the index." Nobody on the call asked to keep the check. The participant who had recalled why it was added (see
below) said "I didn't have a strong opinion on keeping it", and he closed the point: "I think then we should just
remove it."

**What the change costs.** The call named the first cost itself.

- **A broken leaf is no longer confined to its slot.** Another participant recalled why the check had been added:
  "if you enforce Leaf Index 0 only for slot 0, then they can only sign for slot 0", and without the check "we just
  lose that, feature". The author of leanVM called the check "kind of a security countermeasure". Under the
  December text, a leaf that has signed two messages can sign forged messages for any slot and any duty.
- **The state returns to the signer.** The counter must survive every event in the guide's list: restarts, crashes,
  concurrent requests and migrations. This is the defect of Section 26.5.5. The slashing-protection database still
  stops double votes, but it no longer protects the key alone. An attestation and a voluntary exit at the same leaf
  are not a slashable pair, and they break the leaf all the same. The guide says of the new record: "Like the
  slashing protection database, this record must survive restarts and move with the key. It covers every message
  the key signs, including its preregistration, which is signed before the validator exists."
- **A verifier learns nothing from the leaf.** In November a verifier could reject a signature at the wrong leaf
  before it did any other work. Now every leaf index below 2^32 is acceptable.

The change also removes two limits. First, the lifetime of a key is now counted in messages, not in slots. A key
with 2^32 leaves signs 2^32 messages; at 82,181 attestations per year that is 4,294,967,296 / 82,181, about 52,000
years. The real limit becomes the number of leaves that the signer builds (Section 26.7.4). Second, protocol
behaviour stops being a signing constraint. EIP-8530 ("Post-Quantum Consensus Signatures", created on 3 December
2026) is the main EIP of the `pq` branch, and its text still describes fixed leaves: "a proposer cannot sign
preferences for the same slot under two different dependent roots, and a builder cannot sign envelopes for two
blocks that include the same bid". With a counter each of these messages takes a new leaf, so the constraint
disappears. This is our reading of the December draft; the EIP's text, as read on 7 December 2026, still says that
"assigning most messages a fixed leaf makes this manageable".

**The two models have names.** The draft keystore standard EIP-8310 (June 2026) defines both. In **synchronized
mode** the "leaf index is a deterministic function of consensus position" and the "state authority is the
slashing-protection database". In **counter mode** the "leaf index is a free-running counter not bound to consensus
position (e.g. off-protocol signing); state authority is a dedicated atomically-updated store". EIP-8310 listed as
an open issue "whether the lean profile mandates synchronized-only for protocol keys and confines counter mode to
clearly-separated signing services". The December draft describes what EIP-8310 calls counter mode, and it uses it
for protocol keys. This mapping is our reading: the draft does not cite EIP-8310.

**What stays.** Lean consensus keeps leaf = slot, and the papers behind leanSig keep the synchronized model. A
validator client on the beacon chain may also keep a clock-based rule of its own: the protocol no longer checks the
leaf, so it no longer forbids any honest way to choose one.

> **Design decision: a leaf counter in the validator client instead of slot-derived leaves**
>
> - **The question.** Who chooses the leaf of a beacon-chain signature, and does the verifier check the choice?
>   Decided on the PQ consensus-layer breakout call #7 on 4 December 2026.
> - **The options.** (a) The November layout: the leaf follows from the message type and the slot or epoch, and
>   the verifier rejects any other leaf. (b) The same layout as advice to honest signers, not checked by the
>   verifier; this was the draft for one day, from 4 to 5 December. (c) No layout: the signer takes any unused
>   leaf, for example the next one from a counter, and the verifier accepts any leaf.
> - **The choice and the reason.** (c), in the `pq` branch since commit `60f3e77` (5 December 2026). The call's
>   transcript gives the argument. Fixed leaves leave "massive amounts of leaves that go unused", and a distributed
>   validator must compute each of them in a multi-party computation. "The protocol should be completely agnostic
>   as to how validators choose to use their leaves." And a rule fixed now could make distributed validators
>   "harder in practice".
> - **If we had chosen differently.** With (a), a broken leaf could sign only for its own slot ("kind of a security
>   countermeasure", in the words of the call), a validator client would need no record beyond its
>   slashing-protection database, and a verifier could reject a misplaced signature early. But every key would hold
>   21,038,400 leaves per year against about 82,700 that a validator uses, about 250 times more key generation for
>   a distributed validator. With (b), honest signers would keep the protection against accidents, but a broken leaf
>   would be as free as with (c), and the layout would still waste leaves.
> - **Status.** Specified in branch `pq` of consensus-specs (commits `9e6a7e4` and `60f3e77`; read at `67c1688`,
>   7 December 2026). The guide's counter is "a minimal example"; no standard for the format of the record exists
>   yet (Section 26.7.1). EIP-8530 still describes fixed leaves. Lean consensus keeps leaf = slot.

## 26.7 What statefulness means for a validator

Neither the clock nor a counter removes all state, and both add new duties. This section lists them as an operator
would meet them.

### 26.7.1 The state moves into the slashing-protection database, or next to it

A validator client today keeps a **slashing-protection database** (standardised by EIP-3076): a record of what it
has signed, so that it never signs a conflicting vote, even after a restart. With synchronized signatures this
database becomes the guard of the key itself. The draft keystore standard EIP-8310 ("Post-Quantum Keystore for
Stateful Keys", June 2026) says it directly: in synchronized mode "the authoritative state is the EIP-3076
slashing-protection database ... refusing to double-sign a slot is exactly refusing to reuse a leaf". This is the
position of a lean-consensus validator.

On the beacon-chain draft the guard has been a second record, next to the database, since 5 December 2026. The
validator guide of November 2026 asked for a record per leaf: a client "keeps a local record of the signing root
signed at each leaf, refuses to sign a different signing root at a recorded leaf, and records each new signing root
before signing it". The guide of December asks for less and for more. It asks for less, because one number is
enough: the next unused leaf. It asks for more, because that number covers every message of the key, also the
messages that the slashing-protection database never sees: "A validator client SHOULD therefore sign each message
at a new leaf, for example one from `get_next_xmss_leaf_index`, and record that the leaf is used before releasing
the signature. Like the slashing protection database, this record must survive restarts and move with the key."
EIP-8310 describes the same store for its counter mode: "a dedicated store keyed by the keystore `uuid`, holding
the current counter".

EIP-8310 fixes the order of operations for every signature, in both modes:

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
high-water mark and invites reuse". The high-water mark is the highest leaf index that the key has used so far. Import
"with empty/fresh state", that is a key file without its record, is a hard error, not a warning.

> **Common mistake.** "Leaf = slot, so XMSS keys have no state to lose." The signing position has no state, but the
> record of *what* was signed at each position does. Lose that record in the middle of an epoch, restart, and the
> client may sign a different attestation for the same target epoch. Today that is a slashing; with XMSS it is a
> slashing and a broken leaf. The safe recovery is the same as today's: do not sign again until every slot and epoch
> that the lost record might cover is in the past.

With a leaf counter the recovery is different. Waiting does not help, because a leaf that the lost record covered
is not tied to any slot. The client must move the counter forward, past every leaf that it might have used. For
example, if the last record that survives says 1,000 and the client may have signed up to 500 messages since then, it
continues at leaf 1,500 or later. Leaves are plentiful, so a large jump costs little. A counter may jump forward at
any time; it must never go back. This rule is our reading of the guide; the draft gives no recovery procedure.

The format of the record is not standardised either. ERC-8519 ("Post-Quantum Validator and Builder Keystore", a
draft of 27 November 2026) defines the keystore file and says that a tool must not sign without the signing history.
A reviewer of the draft named the gap: "A tool that imports the keystore MUST NOT sign without the history, but
nothing says what the history looks like". The reviewer proposed a file in the style of EIP-3076 that lists the
used leaves. Until such a format exists, an operator who moves a key from one client to another must carry the
counter by hand.

### 26.7.2 Redundant setups become more dangerous

Some operators run the same validator key on two machines for availability. With BLS, two machines that both sign
cause a slashable double vote, and that risk is well known. With XMSS the cost of the same mistake grows: the leaf
breaks as well. EIP-8310 requires that "any operation that moves, imports, or exports the key MUST move, import, or
export the corresponding history atomically with it". For signers that sign many messages, for example builders
signing bids, it defines disjoint **reserved ranges** of leaves, each assigned to exactly one signer instance, and a
signer that exhausts its range "MUST ... refuse rather than wrap or borrow from another range".

One seed in two places is the same mistake in another form. ERC-8517 ("Post-Quantum Validator Seed Derivation", a
draft of November 2026) derives validator seeds along the path `m/5326/3600/<chain_id>/<role>/<account>`. The
levels for the chain and the role were added on 26 November 2026. A reviewer had noted that one leanXMSS key used
by a validator and a builder, or on mainnet and on a testnet, "signs different messages at the same leaves", and
that "with leanXMSS it becomes a forgery". With BLS the signing domain kept the two uses apart.

Distributed validators, in which several operators share one key, need different tools. Two questions must be kept
apart: how the operators sign, and how they make the key.

*Signing.* The leanXMSS draft of November 2026 sketched threshold signing after a scheme called PRAWNS, as "an
example, not part of the scheme"; the specification of 5 December 2026 no longer has that section. Obol, a company
that builds distributed validators, describes the same approach in an analysis of 7 December 2026 (repository
`pqdv`). With PRAWNS (ePrint 2026/2142) "each node contributes its share alone, with no multi-party computation
(MPC) and no hashing of secrets at signing time", and the result is a standard signature. Verifiers and aggregators
see no difference.

*Key generation.* This is the expensive part. Without a trusted dealer, the operators must compute the hash chains
of every one-time key on secret data inside an MPC. Obol cites a recent result (ePrint 2026/2194):
"hashing in the clear provably leaks enough for a minority to forge". Its estimate of the traffic is 40 to 80 GB
per operator for 65,536 one-time keys. So a distributed validator pays for every leaf that its key holds, and two
changes of December 2026 lower the bill. The leaf counter spends one leaf per signature instead of 8 per slot
(Section 26.6.4). A pruned key holds only the leaves that the validator plans to use (Section 26.7.4); the
leanXMSS specification names this use itself: "custom setups such as distributed validators, whose operators hold
the key by threshold and compute it in MPC, at a cost for each one-time key". Obol's figure for both changes
together: "A 3-year DV key is ~165–330 GB of MPC per operator, not 2³² leaves".

The call of 4 December 2026 heard spoken estimates of the same cost from the author of leanVM. With today's slot
and epoch times, generating one distributed-validator key for three years "takes approximately one day". A second
estimate, at 50 Mbit/s per link, was: "if you want to attest for 3 years, you need 15 days of key gen". The
transcript does not make clear how many keys the second number covers, and neither number is a measurement.

Two items stay open in Obol's list. The first is a cheap way to move to a new key: under PQ-Gasper a new key means
a new validator and a consolidation. On the call the distributed-validator developer put the cost at a new deposit
through the activation queue and about 27 hours of lost rewards on the rest of the stake, and added that "it's not
like life or death for us, to go one layer". The second is leaf-protection rules that fit threshold signers
(consensus-specs #5964 and #5951). These are statements of one company, and we did not check its numbers.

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

(The table omits the h = 12 row of the original output.) "Signatures" is the number of leaves, 2^h. The three slot
columns give the time until the last leaf is used: 2^h times the slot length. The units are hours (h), days (d) and
years (y); for example 2^16 × 12 s = 786,432 s, which is 9.1 days. The last column is the memory for every node of
the tree, (2^(h+1) - 1) nodes of 32 bytes, as in the experiment's toy. In August 2025 the lean-consensus teams
debated the lifetime.
One researcher guessed 2^24 to 2^27 for production; another noted that "nobody on mainnet will run with 2^18 lifetime
keys", which last 12 days at 4-second slots. The decision was `LOG_LIFETIME = 32` as the maximum (the base-2 logarithm
of the number of leaves, so 2^32 leaves), with each validator
free to prepare a shorter **activation window**: the range of slots for which its key is actually built.

The table counts one leaf per slot. That is the synchronized model, in which a leaf passes whether the validator
signs or not. With the leaf counter of the beacon-chain draft (Section 26.6.4) a leaf is spent only when a message
is signed. A validator that attests once per epoch spends 31,557,600 / 384 = 82,181 leaves per year, so the same
leaves last much longer:

```text
leaves built           years of attestations (leaves / 82,181)
2^17 =       131,072        1.6
2^18 =       262,144        3.2
2^20 =     1,048,576       12.8
2^32 = 4,294,967,296   52,262
```

Three years of attestations need 3 × 82,181 = 246,543 leaves, a little less than 2^18. Other duties add a few
hundred leaves per year (about 560 for a 2,048-ETH validator, by Obol's estimate). On the call of 4 December 2026
the author of leanVM used the same order of size: "if you want to [keygen] for 2 to the 20, no worries, it will
work."

A key that reaches the end of its window can no longer produce valid signatures. With a counter the same holds for
the last leaf that the signer built, whatever the date. The registry post presents this as a
feature: "once a validator exhausts their available leaves, they simply lose the ability to produce valid
signatures", so the protocol need not record the bounds. A reply to the post points out the limit of this feature:
exhaustion handles the end of a key's life, not its compromise. "An XMSS key that is compromised while it still has
unused leaves keeps producing valid signatures until those leaves run out." Revocation needs a separate path, and the
registry design is still open on it (Chapter 41).

### 26.7.4 Key generation and memory: the top-bottom split

The last column of the first table above is the problem. A full tree of height 32 with 32-byte nodes holds 2^33
nodes, 256 GiB, and building it means computing every one-time key: about 4.6 × 10^12 hash calls in the
experiment's toy, which extrapolates to 46 days of Python (`python xmss.py`; a linear extrapolation of a toy, not a
prediction for real code).

A signer does not need the whole tree at every moment. It needs the path of the leaf at which it signs, and the
paths of neighbouring leaves share most of their nodes. So Ethereum's schemes split the tree into an upper part
that the signer keeps and lower parts that it builds when it needs them. This is the top-bottom split.

**leanSig** cuts the height-32 tree into a **top tree** of height 16 whose 2^16
leaves are the roots of 2^16 **bottom trees** of height 16. The signer keeps the top tree and a sliding window of two
bottom trees, the current one and the next. Each bottom tree covers 65,536 slots: 9.1 days at 12 s, 3.0 days at 4 s.
The registry post: "This drops the spatial complexity of key generation and signing to O(√lifetime)". leanSig's API
makes the window explicit: the caller must call `sk.advance_preparation()` in the background to build the next bottom
tree in time. Activation windows start at multiples of 65,536 slots. A signature still carries one one-time
signature and one path of 32 hashes: the split exists only inside the signer. For the cost of key generation, the
registry post reports "on the order of hours on a modern multi-core machine (e.g., 8-16 cores)", and a Discord
message of August 2025 quoted "keygen: 3.5h on a 10-core Macbook Pro for 8 years of lifetime" (older parameters).

leanSpec's code (`key_gen` and `advance_preparation` in `interface.py`) shows what the signer stores and rebuilds:

1. **Key generation.** The signer rounds the activation window out to whole bottom trees, at least two of them
   (131,072 slots). It builds every bottom tree of the window once and keeps only its root. Then it builds the top
   tree over these roots. It keeps the top tree and the first two bottom trees in full.
2. **Signing in slot s.** The signer takes 16 siblings from the bottom tree that holds leaf s and 16 from the top
   tree.
3. **Moving the window.** When half of the prepared interval has passed (leanSig README), the signer calls
   `advance_preparation`. It builds bottom tree i + 2 again from the seed, drops tree i and so moves the window one
   bottom tree forward. So every bottom tree after the first two is built twice: once for its root during key
   generation, and once when its slots come near.

At the edges of the window the top tree needs siblings that no built bottom tree gives. leanSpec puts a random value
there (`HashTreeLayer.padded` in `merkle.py`). Nobody knows what such a value is the hash of, so no leaf outside the
window has a path to the root.

**leanXMSS**, since 5 December 2026, is one tree of height 32 as well, and its specification counts what the tree
costs. Key generation is paid in full, once, before the first signature: "Key generation builds the tree, in
233·2^h+1 ≈ 2^39.9 permutations: 2 for S and P, then per key 32 for the chain starts, 3v = 192 chain steps and 8 for
the leaf, then 2^h - 1 nodes." Here S is a secret that one hash computes from the seed, and P is the 16-byte public
parameter (Sections 26.7.5 and 26.8.4). One Keccak call gives 32 bytes, that is two 16-byte chain starts, so the
64 chains of one key need 32 permutations for their starts. Each chain then has 3 steps of one permutation each, and
each inner node costs one permutation. We redo the count:

```text
one one-time key:   32 + 192 + 8      =               232 permutations
all one-time keys:  232 × 2^32        =   996,432,412,672
inner nodes:        2^32 - 1          =     4,294,967,295
S and P:                                                2
total:              233 × 2^32 + 1    = 1,000,727,379,969   (about 2^39.9)
```

The specification turns this into a time: "62 minutes at 2^28 permutations per second"
(1,000,727,379,969 / 268,435,456 = 3,728 s). It does not name a machine that reaches this rate. Our own estimate,
not a measurement: one CPU core computes a Keccak permutation in about 0.3 to 1 µs, so one core needs 3.5 to 11.6
days, and 2^28 permutations per second is the rate of 80 to 270 such cores. An operator should expect an hour only
on a large machine or with vectorised code.

The signer does not keep the result in full: 2^33 - 1 nodes of 16 bytes are about 128 GiB. The specification
describes a cache instead: "A signer that keeps the nodes from level c up recomputes the rest of a path from 2^c
keys, in fewer than 233·2^c permutations." Take c = 16. The signer keeps the nodes from level 16 up, 2^17 - 1
nodes of 16 bytes, about 2 MiB. Each time its leaves enter a new block of 65,536, it rebuilds that block in fewer than
233 × 65,536 = 15,269,888 permutations: 5 to 15 s on one core by the estimate above. So the top-bottom split of
leanSig returns in leanXMSS as a cache inside the signer.

The specification gives the cache in one sentence. Our reading of it, step by step, with the names N(l, i) of
Section 26.5.2:

1. Key generation computes every node of the tree anyway. The signer keeps the 2^17 - 1 nodes from level 16 up and
   drops the rest.
2. Before it signs at leaf e, the signer rebuilds block b = ⌊e / 65,536⌋: the 65,536 one-time keys below node
   N(16, b) and the nodes above them up to N(16, b). It keeps these 2^17 - 1 nodes too, another 2 MiB.
3. A signature at leaf e takes 16 siblings from the block and 16 from the kept upper part.
4. When the counter (or the slot) comes near the end of block b, the signer builds block b + 1 and drops block b.

So the signer holds about 4 MiB. With a leaf counter and one attestation per epoch, one block lasts
65,536 / 82,181 = 0.8 years, about 290 days.

A validator that will never use 2^32 leaves need not build them. The specification allows a **pruned key**: "An
implementation may build a key over a range [a, b] of leaf indices only". Every subtree outside the range is
replaced by one **surrogate node**, "a hash of the seed that nobody can open", and the range is hashed into the
public parameter P. "The key signs at the leaf indices of its range, and verification is unchanged."

The specification gives the details. A node N(l, i) below the root lies above no leaf of the range when
i < ⌊a / 2^l⌋ or i > ⌊b / 2^l⌋. Such a node is not computed from children. It is the surrogate
Th(P, A, S): the tweakable hash of Section 26.5.4 over the secret S, with an address A of its own type (6) that
holds l and i. The range enters P as two 32-bit words: P = Th(16 zero bytes, A_param, S || a || b), and a full key has
a = 0 and b = 2^32 - 1. So a pruned key has another public key than the full key of the same seed.

An example on the tree of height 3 drawn in Section 26.5.2, with the range [2, 5]. At level 1 the rule gives
N(1, 0) (0 < ⌊2/2⌋ = 1) and N(1, 3) (3 > ⌊5/2⌋ = 2): both are surrogates. Alice computes the one-time keys 2 to 5
only; leaves 0, 1, 6 and 7 are never needed. The path of leaf 2 is N(0, 3), then the surrogate N(1, 0), then N(2, 1),
which is the hash of N(1, 2) and the surrogate N(1, 3).

Why is verification unchanged? Bob only hashes the siblings that the signature carries. He cannot see whether a
sibling is the hash of two children or a surrogate, and he does not need to. Why can nobody sign at a leaf outside the
range? A path to it would have to pass through a surrogate, and nobody knows two children that hash to it: finding
them means finding a preimage of Th. At most one surrogate on each side of the range is a sibling at each level, so
the surrogates add at most 2 × 32 hashes to key generation.

Key generation then costs about 233 permutations per leaf of the range. For 2^20 leaves that is 233 × 1,048,576 =
244,318,208 permutations: under one second at the specification's rate, and 1 to 4 minutes on one core by our estimate.
With a leaf counter, 2^20 leaves are 12.8 years of attestations (Section 26.7.3). A pruned key is the activation window
of leanSig under another name. A verifier cannot tell a pruned key from a full one: both have a 32-byte public key and
1,556-byte signatures.

> **History.** The leanXMSS draft of November 2026 made the split visible in the signature: "two layers of XMSS ...
> of height 16". Key b of the top tree signed the root of bottom tree b, and a signature carried both one-time
> signatures and both paths of 16 hashes. "Key generation builds the top tree, and the signer builds each bottom
> tree when it first signs in it." A tree cost 212 × 2^16 - 1 = 13,893,631 Keccak permutations (per key: 29 for the
> chain starts, 3 × 58 = 174 chain steps and 8 for the leaf; then 2^16 - 1 inner nodes), which is 4 to 14 s on one
> core by our estimate. So a new key could sign after seconds. A full key of December costs
> 1,000,727,379,969 / 13,893,631, about 72,000 times more, before it can be registered. Over a whole life the work
> is almost the same: 65,537 trees of the November design cost 65,537 × 13,893,631 = 910,546,894,847 permutations,
> about 2^39.7. What changed is the moment of payment. Section 26.9.3 explains why the design changed.

### 26.7.5 Storage: a tiny secret and a large cache

The only secret is a 32-byte seed. Every chain start derives from it (in leanXMSS through
S = H("leanXMSS" || S_0)). The trees built from it are public data. So a validator stores different things with
different needs:

- **the seed**: 32 bytes, to be guarded like any secret key and backed up. The registry post: "Losing it means
  losing the ability to sign, with no recovery possible."
- **the operational key file**: the cached parts of the tree. For leanSig these are the top tree and the bottom
  trees, "around tens of megabytes" in SSZ format according to the registry post; the leanSig production test key
  in `leansig-test-keys` holds about 8.39 MB of key material per key pair. For the one-tree leanXMSS the size is the
  signer's choice: about 2 MiB for the nodes from level 16 up, up to about 128 GiB for every node of a full key.
  This file is not secret, but it is worth a backup. A signer that has only the seed of a full key must repeat the
  whole key generation before it can sign again.

The 8.39 MB of the leanSig test key are almost all the two resident bottom trees. Each has 2^17 - 1 nodes of
32 bytes, and 2 × 131,071 × 32 = 8,388,544 bytes. leanSig's format also puts the seed into the same file: the SSZ
container `SecretKey` has the fields `prf_key` (the 32-byte seed), `parameter`, `activation_slot`,
`num_active_slots`, `top_tree`, `left_bottom_tree_index`, `left_bottom_tree` and `right_bottom_tree`. So a leanSig
key file as a whole must be guarded like the seed; only the trees in it are public data.

What does a signer lose if it keeps the seed and loses the cache? In leanXMSS, only time. The signer repeats the key
generation of its range: about 2^39.9 permutations for a full key, about 233 permutations per leaf for a pruned key.
The public key comes out the same, because P and every node, the surrogates included, are computed from the seed.
In leanSpec's Python code this is not so. The public parameter and the values at the edges of the window are drawn
at random, not computed from the seed (`random_parameter` and `HashTreeLayer.padded`), and only the key file keeps
them. Our reading: in that code a signer who loses the key file cannot rebuild the same root from the seed alone.
- **the leaf record**, on the beacon-chain draft since 5 December 2026: the counter of Section 26.6.4. It is a few
  bytes, and it must never go back.

Today an encrypted BLS keystore is "roughly a single kilobyte" (registry post). The seed must be generated on an
air-gapped or cold machine. Because generating keys and touching cold storage is slow and risky, Ethereum plans to
register post-quantum keys long before they are used: a public-key registry at an early fork, then the signature
switch several forks later (pq.ethereum.org; EIP-8483 for the beacon chain). Chapter 41 covers that migration. The
long key generation of the one-tree leanXMSS falls into this early phase, when no duty waits for the key.

> **Design decision: lifetime 2^32 with a top-bottom split**
>
> - **The question.** How many leaves should a validator key have, and how can a signer handle them? Decided in
>   August 2025 (`LOG_LIFETIME = 32` in leanSpec). leanXMSS kept 2^32 leaves in both of its drafts: as two layers of
>   height 16 in November 2026, and as one tree of height 32 since 5 December 2026.
> - **The options.** Small trees (2^18 to 2^20) with frequent key rotation; medium trees (2^24 to 2^27, a Discord
>   estimate for production); 2^32 with a split into 2^16 × 2^16.
> - **The choice and the reason.** 2^32. The path length is fixed whatever window a validator prepares, so "Keys and
>   signatures with different activation times look the same to an outsider" (a leanSig author on Discord); one
>   format fits all validators; and the split keeps memory at O(√lifetime), a few megabytes. In the one-tree
>   leanXMSS the split is the signer's cache of the upper levels, and a pruned key takes the place of the
>   activation window.
> - **If we had chosen differently.** With 2^20 leaves and one leaf per slot, a key would last 146 days at 12-second
>   slots and 49 days at 4 seconds (experiment table), so every validator would re-register a key several times per
>   year, each time through cold storage and an on-chain operation; but the path would be 12 hashes shorter (384
>   bytes with 32-byte hashes, 192 bytes with the 16-byte hashes of leanXMSS) and key generation about 4,000 times
>   cheaper. With a leaf counter the same 2^20 leaves last 12.8 years of attestations; the December draft still
>   keeps the height at 32 and lets a signer prune, so that short and long keys look the same. With a full tree of
>   height 32 and no split, the signer would need more than a hundred gigabytes of memory.
> - **Status.** Specified: leanSpec `LOG_LIFETIME = 32`; leanXMSS one tree of h = 32 since 5 December 2026 (not
>   final, Section 26.1).

## 26.8 Ethereum's generalised XMSS, instance by instance

We now have every part. Ethereum's scheme is a **generalised XMSS**: an XMSS tree over a target-sum one-time
signature, with tweakable hashing and a leaf index that the signer takes from the protocol clock or, on the
beacon-chain draft since December 2026, from a counter. The name **leanSig** belongs to the
Rust library that implements it (first `b-wagn/hash-sig`, moved to `leanEthereum/leanSig` on 2025-11-17) and, in
common use, to its 2025-2026 parameter sets. The name **leanXMSS** belongs to the scheme as specified in the leanVM
repository since autumn 2026. Between them, the parameters, the hash function and the sizes changed several times,
and leanXMSS itself changed its shape on 5 December 2026.
When you read a size in a document, first ask which instance it belongs to, and at which date.

### 26.8.1 leanSig in leanSpec: 52-byte key, 2,536-byte signature

This is the instance of the lean-consensus specification and of the pq-devnets until mid-2026. The specification is
leanSpec, whose text last changed on 2 September 2026 and whose repository was archived on 29 November 2026.

One word first. leanSig does not compute with bytes but with **field elements**. A field element of KoalaBear is a
whole number from 0 to P - 1, with P = 2^31 - 2^24 + 1 = 2,130,706,433. Additions and multiplications are done
modulo P, so the result is again a number in that range. P is below 2^31, so one element takes 4 bytes on the wire
and carries a little less than 31 bits. Every size in the table below is therefore a count of elements times 4 bytes.
A hash value of 8 elements is 32 bytes and carries about 8 × 31 = 248 bits. Section 26.9 explains why a hash over
field elements was chosen. The constants, from `PROD_CONFIG`:

Table 26.2 - The leanSig production parameters in leanSpec (`spec/crypto/xmss/constants.py`).

| Constant | Value | Meaning |
|---|---|---|
| Field | KoalaBear, P = 2^31 - 2^24 + 1 | every value is a list of 4-byte field elements |
| Hash | Poseidon1 over KoalaBear, widths 16 and 24 | a hash built from field arithmetic (Section 26.9); the width is its internal state in field elements: 16 for chain steps, 24 for tree and message hashing |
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

The diagram groups the fields; on the wire SSZ puts the fixed-size parts first and the lists after them. The public
key is the container `PublicKey`, whose two fields both have a fixed size, so it needs no offsets:

```text
public key (52 B)
  bytes  0-31         root
  bytes 32-51         parameter
signature (2,536 B)
  bytes     0-3       offset of path (value 36)
  bytes     4-31      rho, 7 elements
  bytes    32-35      offset of hashes (value 1,064)
  bytes    36-39      offset of siblings inside path (value 4)
  bytes    40-1,063   32 siblings, from the leaf upwards
  bytes 1,064-2,535   46 chain values, chain 0 first
```

The steps, from leanSpec's `sign` and `verify` (`interface.py`), for a vote in slot s:

1. **Signing.** Alice derives a randomiser rho from her seed, the slot, the message and a try number. She hashes the
   parameter, the slot, rho and the message with Poseidon and splits the result into 46 base-8 digits. If the
   digits do not sum to 200, she takes the next try number (at most `MAX_TRIES`).
2. For each chain i she derives the chain start from the seed, walks it x_i steps, where x_i is digit i, and puts
   the value into `hashes`. She adds the 32 siblings of leaf s.
3. **Verifying.** Bob rejects a slot of 2^32 or more. He recomputes the 46 digits from the parameter, s, rho and the
   message, and rejects unless they sum to 200. He rejects unless there are exactly 46 chain values and 32 siblings.
4. He walks chain i from position x_i to position 7. That is 46 × 7 - 200 = 122 chain steps in all.
5. He hashes the 46 chain ends into the leaf and climbs the 32 levels from position s, as in Section 26.5.2. He
   accepts if he arrives at the root.

The message hash and every chain step also take the parameter and a tweak that holds the slot (Section 26.5.4). So a
chain value made for slot s does not fit the chains of any other slot.

Timings: the leanBench suite measured signing at 4.3 ms and verification at 0.4 ms on an Apple M1 Max (2026-06-11),
and 7.5 ms and 0.8 ms on a 2-core Google Cloud n1-standard-4 machine (2026-06-18), as medians.

**Status.** Specified (leanSpec, fork `lstar`); Devnet (pq-devnet-4 introduced Poseidon1; earlier devnets used
Poseidon2 parameter sets). The leanSpec repository never adopted a later instance: it was archived with this one.

### 26.8.2 An older instance: 3,112 bytes

The registry post of June 2026 describes the signature as a 1,024-byte path, 28 bytes of randomness and 64 chain
hashes of 32 bytes (2,048 bytes), and gives 3,112 bytes in total, while its own parameter table lists 46 chains.
The 64-chain numbers match the production parameters announced on Discord in August 2025: `DIMENSION = 64`,
`BASE = 8`, `FINAL_LAYER = 77`, `TARGET_SUM = 375`, then with Poseidon2. Our arithmetic:
1,024 + 28 + 2,048 = 3,100 bytes, and the "~3,100 bytes" of the interop call minutes of late 2025 is this sum. That
the remaining 12 bytes are the same SSZ offsets as in Section 26.8.1 is our inference. A target sum of 375 is far
above the mean of 64 uniform base-8 digits (224), so this instance used a non-uniform encoding, the "top layer"
hypercube encoding of ePrint 2025/889 and ePrint 2025/1332 (the experiment computes that uniform digits would need
about 2.3 × 10^18 tries). The words come from the papers. The **hypercube** is the set of all digit vectors, here
8^64 of them, one vertex per vector. A **layer** is the set of vectors with one digit sum; leanSpec's code calls a
codeword "a vertex on the hypercube layer whose digit sum is TARGET_SUM". In the words of ePrint 2025/889, its
encoding maps messages "non-uniformly into the top layers of a much bigger hypercube than needed". `FINAL_LAYER = 77` is
a parameter of that encoding, called `domain_layer` in the parameter generator (Discord, 26 August 2025); the sources
read for this chapter do not define it further. **Status:** superseded by the 46-chain set.

### 26.8.3 The leanVM devnet instance: about 1.17 KiB

EIP-8292 (draft, June 2026) says: "The exact size depends on the chosen parameter set: the instance currently used by
the leanVM aggregation engine is about 1.17 KiB." The interop call notes of mid-2026 mention a "sub-MTU XMSS signature
branch (~1KB vs ~3KB)" that was faster to prove. "Sub-MTU" means smaller than one network packet: the MTU is the
largest packet that a link carries, 1,500 bytes on Ethernet (Section 26.9.3). Later notes say that leanVM's main branch
used this signature and that clients had to switch to leanVM's internal implementation. An issue filed against leanSpec
on 2026-10-13 reports that every client on the shared devnet then ran "leanVM's BLAKE2s XMSS, whose public key is the
bare 32-byte root", which the specification's test fixtures could not describe.

The sources read for this book do not give the parameters of this instance. One observation: 1,200 bytes is
1.17 KiB (1,200 / 1,024 = 1.172), and 1,200 bytes was the size of one layer of the leanXMSS draft of November 2026
(16 × (1 + 58 + 16) = 1,200; see the History box in the next section). Our inference, not confirmed by any source,
is that this instance was a single layer of a similar design. A single layer of height 16 covers only 2^16 slots,
which is enough for a devnet but not for mainnet, and other parameter sets could give a similar size. The size has
returned since: on the call of 4 December 2026 the author of leanVM named a one-tree signature of 1,200 bytes as
the alternative to the larger set that was then chosen (Section 26.9.3). **Status:** Devnet (2026), parameters not
published in a specification.

### 26.8.4 leanXMSS over Keccak: 32-byte key, 1,556-byte signature

This is the instance of the leanXMSS specification draft in the leanVM repository, in its state of 5 December 2026
(commit `2af6d8f4`). The beacon-chain drafts use it. Since commit `67c1688` of 7 December 2026 the `pq` branch of
consensus-specs sets `XMSS_SIGNATURE_SIZE` to 1556, keeps `XMSSPubkey` at 32 bytes and takes the scheme from the
Python package `py-lean-pq` 0.22.0.
Its one-time signature is called **WOTS+C**: a Winternitz signature with tweakable hashing (the "+") whose codewords
are found by counting through randomisers (the "C") instead of being protected by a checksum.

Table 26.3 - The leanXMSS parameters (leanVM `doc/lean_xmss/main.tex` at commit `2af6d8f4`, 5 December 2026).

| Symbol | Value | Meaning |
|---|---|---|
| H | Keccak-256 (Ethereum padding) | Th(P, A, M) = first 16 bytes of H(P \|\| A \|\| M) |
| v | 64 | chains per one-time key, positions 0 to 3 |
| T | 133 | digit sum of a codeword |
| h | 32 | height of the tree |
| A_max | 2^32 | maximum randomiser trials per signature |

Every value is 16 bytes: chain values, path nodes, randomiser, root and public parameter. The specification's
serialisation: "The signature is LE_32(idx) || ρ || y_0 || ... || y_{v-1} || π_0 || ... || π_{h-1}: 4+16(1+v+h) = 1556
bytes."

The names in this line: idx is the leaf index, written as 4 bytes with the lowest byte first (LE_32, little-endian).
ρ is the randomiser. Chain i of key idx has the values C(i,0), its secret start, to C(i,3), its end. The value y_i is
C(i, x_i), the value of chain i at position x_i, where x_i is digit i of the codeword. The node π_l is the sibling at
level l on the way up: π_0 is the sibling of the leaf, and π_31 is a child of the root.

```mermaid
flowchart TD
    subgraph head["leaf index and randomiser: 20 B"]
        direction LR
        i["idx<br/>4 B"] ~~~ r["rho<br/>16 B"]
    end
    subgraph chains["chain values: 64 × 16 B = 1,024 B"]
        direction LR
        y0["y0<br/>16 B"] ~~~ y1["y1<br/>16 B"] ~~~ yd["..."] ~~~ y63["y63<br/>16 B"]
    end
    subgraph path["path: 32 × 16 B = 512 B"]
        direction LR
        p0["π0<br/>16 B"] ~~~ p1["π1<br/>16 B"] ~~~ pd["..."] ~~~ p31["π31<br/>16 B"]
    end
    head ~~~ chains ~~~ path
```

The picture shows the signature in the order in which it is sent, from top to bottom: the leaf index and the
randomiser, then the 64 chain values of the one-time signature, then the 32 siblings of the path, from the leaf
upwards.

```text
leanXMSS signature:  4 + 16 + 1,024 + 512 = 1,556 bytes
                     (that is 4 + 16 × (1 + 64 + 32))
leanXMSS public key: root (16 B) || public parameter P (16 B) = 32 bytes
```

Byte by byte, with the root written as N(32, 0) in the names of Section 26.5.2:

```text
public key (32 B)               signature (1,556 B)
bytes  0-15  root N(32, 0)      bytes     0-3      idx, little-endian
bytes 16-31  P                  bytes     4-19     ρ
                                bytes    20-1,043  y_0 ... y_63, 16 B each
                                bytes 1,044-1,555  π_0 ... π_31, 16 B each
```

**Who holds what.** The private key is the 32-byte seed S_0 and nothing else. From it Alice computes the secret
S = H("leanXMSS" || S_0). Then she computes P = Th(16 zero bytes, A_param, S || a || b), where a and b are the first
and last leaf of the key (Section 26.7.4). Then she builds the tree. She publishes the root and P. Her cache holds
public nodes only.

**Signing at leaf idx.** The specification's `Sig` and `Ots.sign` do four things:

1. Alice computes a start value R_0 = Th(P, A_rnd(idx), S || m) from the secret and the 32-byte message m.
2. For c = 0, 1, 2, ... she sets ρ = R_0 + c, read as a 128-bit number, and computes the digest
   D = Th(P, A_msg(idx), m || ρ). Digit i of D is x_i = ⌊D / 4^i⌋ mod 4, with D read as a little-endian number, for
   i = 0 to 63. She stops at the first c whose 64 digits sum to 133. That takes about 2^17.1 tries; after 2^32 she
   gives up.
3. For each chain i she computes the start C(i,0) from S (one permutation gives the starts of two chains) and walks
   x_i steps. The value she reaches is y_i.
4. She takes the 32 siblings π_0 to π_31 from her cache (Section 26.7.4) and sends idx || ρ || y_0..y_63 || π_0..π_31.

Signing is deterministic: the same message at the same leaf gives the same signature, because R_0 depends only on S,
idx and m.

**Verifying, with the cost of each step.** One Keccak permutation absorbs 136 bytes, so "a k-byte input costs
⌊k/136⌋ + 1 permutations" (Section 45.11.1 derives the formula from Keccak's padding rule; Section 45.14.1
compares it with SHA-256). Bob has the root, P, the message and the signature:

1. He rejects the signature unless it is 1,556 bytes, and reads idx, ρ, y and π from it.
2. Message digest: P, A, the 32-byte message and the 16-byte randomiser make 80 bytes: 1 permutation. He computes
   the 64 digits x_i and rejects unless they sum to 133.
3. Chains: he walks y_i from position x_i to position 3 with C(i, μ+1) = Th(P, A_chain(idx, μ), C(i, μ) || i), where
   μ is the position the step starts from and i is written as 16 bytes. The input is 16 + 16 + 16 + 16 = 64 bytes,
   so each step is 1 permutation, and there are 3 × 64 - 133 = 59 steps.
4. Leaf: P, A and 64 chain ends make 16 + 16 + 1,024 = 1,056 bytes: ⌊1,056/136⌋ + 1 = 8 permutations.
5. Path: for l = 0 to 31 he hashes his current node with π_l. If bit l of idx is 1, π_l stands on the left. That is
   32 nodes, each from 64 bytes of input: 32 permutations.
6. He accepts exactly when the last node equals the root.

That is 1 + 59 + 8 + 32 = **100 Keccak permutations** per signature, as the specification states. Signing costs
about 2^17.1 trials of one permutation each to find the codeword (Section 26.4.3). The signer reads the path from
its cache (Section 26.7.4).

One number in this list has a consequence for the network. A signature of 1,556 bytes is still larger than the
1,500 bytes that one Ethernet packet carries, so a vote does not fit into one packet (Section 26.13).

**Security.** The specification proves a classical bound of (q + 2^10 - 1) / 2^127 for an adversary making q hash
calls, with Keccak-256 modelled as a random oracle. The proof is written in the Lean 4 proof assistant, and its end
statement gives (q + 2^10) / 2^127 when the Keccak permutation itself is modelled as random. An explicit attack
shows that the bound is tight at about 127.2 bits. The bound covers any number of signatures up to one per leaf,
and only "a signer that uses each leaf index at most once, which the signer's state must enforce". For quantum
attackers: "Only the classical bound is proved. We expect about 64 quantum bits, NIST category 1 ... This remains a
conjecture." The leanVM README says of these parameters: "This is not the definitive parameter set."

**Status.** Specified as a draft in the leanVM repository (commit `2af6d8f4`, 5 December 2026) and used by the
beacon-chain drafts in the `pq` branch of consensus-specs since 7 December 2026 (commit `67c1688`; Chapter 31). The
parameters are not final (Section 26.1). No devnet runs this instance in the sources read: the call of 4 December
2026 planned the one-tree scheme for PQ devnet 3. It was never in leanSpec, and EthLib removed its leanXMSS module
on 4 December 2026.

> **History.** Until 5 December 2026 the leanXMSS draft had another shape, and many documents of autumn 2026 quote
> its numbers. It had v = 58 chains, T = 106 and two layers of trees of height 16: a bottom layer signed the
> message, and a top layer signed the root of the bottom tree. Its specification said: "A layer's signature is
> ρ || y_0 || ... || y_57 || π_0 || ... || π_15, 16(1+v+h) = 1200 bytes. The signature is LE_32(idx), the bottom
> layer's, then the top layer's: 4+1200+1200 = 2404 bytes." A layer cost 1 + 68 + 8 + 16 = 93 permutations to
> verify (68 chain steps, and a leaf hashed from 16 + 16 + 928 = 960 bytes), so a signature cost 186. The
> beacon-chain draft carried `XMSS_SIGNATURE_SIZE = 2404` from November until 7 December 2026. Sections 26.7.4 and
> 26.9.3 compare the two shapes.

### 26.8.5 All instances side by side

In the table below, "Chains, base, T" gives the number of chains per one-time key, the number of positions per chain
and the target sum. "Value size" is the size of one chain value or tree node.

Table 26.4 - The instances of Ethereum's hash-based validator signature. Never mix their numbers.

| Instance (where the number comes from) | Hash, field | Chains, base, T | Value size | Public key | Signature | Status (7 Dec 2026) |
|---|---|---|---|---|---|---|
| leanSig "Dim 64, Base 8" (Discord Aug 2025; registry post) | Poseidon2, KoalaBear | 64, 8, 375 | 32 B | 52 B | 3,112 B | superseded |
| leanSig `PROD_CONFIG` (leanSpec) | Poseidon1, KoalaBear | 46, 8, 200 | 32 B | 52 B | 2,536 B | Specified; Devnet; leanSpec archived 29 Nov 2026 |
| leanVM devnet XMSS (EIP-8292) | not stated (leanVM: Poseidon1 in June, BLAKE2s by Oct 2026) | not published | - | 32 B | about 1.17 KiB | Devnet |
| leanXMSS, two layers (leanVM draft of Nov 2026) | Keccak-256 | 58, 4, 106 | 16 B | 32 B | 2,404 B | replaced on 5 Dec 2026 |
| leanXMSS, one tree (leanVM draft of 5 Dec 2026; `pq` branch) | Keccak-256 | 64, 4, 133 | 16 B | 32 B | 1,556 B | Specified (draft, not final) |

> **Common mistake.** "The post-quantum validator signature is 3 KB", "is 2.4 KB" or "is 1.2 KB". Each number was
> true of some instance at some date. A design document that computes bandwidth with 2,536 bytes and a public-key
> registry with 32 bytes mixes two instances. A document of November 2026 that says 2,404 bytes is not wrong; it is
> older than the 1,556 bytes of 5 December. When you review a proposal, check that all its numbers come from one
> row of Table 26.4.

## 26.9 Why a SNARK-friendly hash, and why Ethereum left it

### 26.9.1 The cost that dominates

A single signature verifies in under a millisecond. The cost that matters is elsewhere. Hash-based signatures cannot
be added together like BLS signatures, so Ethereum compresses them with a proof: an aggregator proves "I know valid
signatures from these validators on this message" (Chapter 27). The proof is a **SNARK** (succinct non-interactive
argument of knowledge): a short proof that a computation was done correctly, which a verifier checks much faster than
it could redo the computation. A hash is **SNARK-friendly** when proving its evaluation is cheap. In practical terms,
the prover writes down every step of the computation and proves that each step follows the rules. A hash whose
steps are few and native to the proof system costs the prover little work and memory per call. Inside that
proof, the aggregator must re-execute every hash call of every verification: 100 Keccak permutations per leanXMSS
signature since 5 December 2026. Measurements agree with the count. In November 2026, when the two-layer draft
needed 186 permutations, a measurement of the binary-field leanVM found 186.5 Keccak calls per signature
(ethresear.ch 26227). The leanVM README of 7 December 2026 lists 2^16.995 Keccak steps, about 130,600, for 1,300
signatures of the one-tree draft: 100.5 per signature (our division). The half permutation beyond 100 is other
hashing in the same run; we did not find it named. The price of the
hash *inside the proof* therefore sets the price of aggregation, and aggregation is the bottleneck of post-quantum
consensus (Chapters 27 and 28).

What does the aggregator do with a signature? In leanVM one program, the guest (`guests/lean_ethereum.py`), runs
the verification of Section 26.8.4 inside the virtual machine (VM):

1. The guest takes a public key, the message and the 1,556-byte signature as input.
2. It executes the six steps of verification. Each Keccak permutation is one instruction, `KECCAK`, which leanVM
   proves with a GKR argument (Section 26.9.2). The README counts the executed instructions, the VM steps, as
   cycles.
3. After the last signature, the prover proves that the whole run was correct and that it covered a list of claims,
   pairs of (public key, message). It publishes the proof.

The signatures themselves are not in the proof. In the README's run of 1,300 signatures the proof is 204.4 KiB,
that is 209,306 bytes, while the signatures were 1,300 × 1,556 = 2,022,800 bytes: about 9.7 times more.

Proof systems of the 2025 generation worked over a prime field such as KoalaBear: every value in the proof is a
field element, a number modulo p (Section 26.8.1). In such a system, field additions and multiplications are cheap,
and bit operations are expensive. An XOR or a rotation of a word is not an addition or a multiplication modulo p.
So the proof system must take the word apart into single bits and handle each bit as a field element of its own.
Poseidon is a hash designed for this: its rounds are field operations. This is also why leanSig's sizes are
multiples of 4 bytes. Its hash produces field elements, so a hash value is 8 elements of 4 bytes (32 bytes). The
randomiser is 7 elements (28 bytes) and the public parameter 5 elements (20 bytes). With the 32-byte root, that makes
the 52-byte public key. The registry post explains why KoalaBear suits Poseidon. Each round of Poseidon contains a
non-linear step, the S-box, which here raises a field element to a power. The cube map x ↦ x³ is a permutation of the
field because gcd(3, p - 1) = 1: every element has exactly one cube root, so the step loses no information. So
Poseidon can use the smallest possible S-box degree, which means "fewer
multiplications per round, which directly translates to faster hashing and fewer constraints inside the SNARK
circuit". A constraint is one equation between field elements that the proof shows to hold. Bitwise hashes go the
other way: they "are orders of magnitude faster to compute on standard CPUs than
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
- **2026-11-24:** the Ethereum Foundation's post "PQAI #1" makes the choice a recommendation: "We recommend
  Keccak-256 as the hash function for Ethereum's hash-based cryptography."

The binary-field prover made a traditional hash cheap enough to prove. In a binary field an element is a string of
bits, here 64 bits or, in the extension that leanVM uses for one word of its memory, 128 bits. Addition of two
elements is the XOR of their bits. So an XOR, which Keccak uses in every round, is one field addition. The leanVM
README of 7 December 2026 (commit `b813e679`) reports 1,300 leanXMSS signatures of the one-tree draft aggregated in
0.382 s on an Apple M4 Max, CPU only: 3,399.74 signatures per second. The time is that of producing one proof that
covers all 1,300 signatures, and the rate is 1,300 divided by that time (1,300 / 0.382 = 3,403 with the rounded
time). The README of 23 November 2026 (commit `f9182f4f`) gave 1,400 signatures of
the two-layer draft in 0.702 s, 1,994.397 per second, and before that commit 0.885 s. So the rate on this machine
rose by a factor of 3,399.74 / 1,994.397 = 1.70 in two weeks (Section 26.9.3 explains most of it). The registry post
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
>   already the hash of Ethereum's execution layer. On 24 November 2026 an Ethereum Foundation post recommended
>   Keccak-256 "as the hash function for Ethereum's hash-based cryptography".
> - **If we had chosen differently.** Staying on Poseidon2 would have kept the 52-byte keys and the leanSpec devnet
>   code, but rested the safety of every validator key on a hash whose analysis was moving in 2026. Choosing Keccak in
>   2025, with the prime-field prover of the time, would have made aggregation much slower when devnets already missed
>   their 0.8 s aggregation window (Chapter 30). The honest cost of the switch: leanSpec (Poseidon1) and leanVM
>   (Keccak) disagree, test keys are obsolete, and the registered key changes from 52 to 32 bytes. That is why the
>   registry post asks for **hash agility**: either a hash identifier per registered key or keys for two or three
>   hashes registered up front (104-156 bytes).
> - **Status.** Specified in drafts: leanVM main and the beacon-chain drafts use the Keccak leanXMSS, and the
>   Ethereum Foundation has recommended Keccak-256 since 24 November 2026. leanSpec specified Poseidon1 until its
>   last change (2026-09-02) and was archived in that state on 29 November 2026. No fork has fixed the choice.

### 26.9.3 Size against proving cost

The other parameters follow the same logic: every byte saved on the wire and every hash saved in verification must
be weighed against security, against proving time and against the work of the signer. Three choices stand out. The
third was turned around on 4 December 2026.

**16-byte values instead of 32.** leanXMSS halves every chain value and path node. With 32-byte values the same
layout would be 4 + 32 × (1 + 64 + 32) = 3,108 bytes. The price is the security margin: 127 classical bits,
proved, and an expected 64 quantum bits, conjectured. The two numbers come from the output size. A 16-byte value has
128 bits, so finding a preimage costs about 2^128 hash calls, and Grover's search (Section 26.1) cuts this to about
2^(128/2) = 2^64. In the registry discussion a co-author of the leanSig papers
wrote that he "would always vote for a conservative choice of parameters, especially if we use Poseidon". The same
post lists the move from the standard model to the random-oracle model as an open question: less conservative, but
it "would shrink the signature size below the IPv6 MTU limit". The MTU (maximum transmission unit) is the largest
packet that a link carries: 1,500 bytes on Ethernet, and at least 1,280 bytes on any IPv6 path.

**Base 4 instead of base 8.** leanXMSS uses chains of 4 positions where leanSig used 8. Smaller bases mean more
chains (64 against 46), so more bytes per one-time signature, but shorter chains and fewer verification hashes
(59 chain steps against 122).

**One tree instead of two layers.** The draft of November 2026 had two layers of height 16: 2,404 bytes and 186
permutations (Section 26.8.4, History). The draft of 5 December 2026 has one tree of height 32: 1,556 bytes and 100
permutations. The decision was taken on the PQ consensus-layer breakout call #7 on 4 December 2026, and the reason
was the speed of aggregation. The call's transcript records how the author of leanVM put the choice: "either we get
sub-[MTU] signature, like, the signature is 1,200 bytes, and 25% faster aggregation of the XMSS. Or, we have a
slightly bigger than MTU, like, I don't know, 1,500 bytes signature. And the aggregation throughput is almost 2x
faster for XMSS." In our reading, both speed-ups compare with the two-layer design of the time. He asked the
question behind it in one line: "are we more network bottlenecked or compute bottlenecked?"

The network side answered that the packet limit is not sharp. A networking researcher said that "in most of the
scenarios, it doesn't really matter if we have slightly larger or slightly below MTU signatures", and another that
"MTU is not a fixed number on the internet". So the call chose the faster set. Another participant summed it up:
"take the one that's above 1MTU", and also "have one that's below MTU, and then we can give that to the networking
folks". This is why a second parameter set of about 1,200 bytes may still appear.

Why is one tree faster to aggregate? The prover pays for every hash of every verification, and one tree needs 100
permutations instead of 186. The two-layer design had a way around this, which the author of leanVM called "the
non-trivial ... way of pre-gossiping and pre-aggregating the top part of the two-layer XMSS". Our reading of the
remark: the top layer of a validator's signature stays the same for 65,536 leaves, so it could be sent and proved
in advance. One tree makes that extra protocol unnecessary.
The leanVM README shows the result: 3,399.74 signatures per second on 7 December against 1,994.397 on 23 November,
a factor of 1.70 on the same machine (Section 26.9.2). Not all of this factor comes from the tree. The VM steps per
signature fell by a factor of about 1.53 (1,141,666 for 1,400 signatures against 693,523 for 1,300, that is about
815 against 533 per signature), and the rest, a factor of about 1.70 / 1.53 = 1.11, came from faster proving per
step (our division of the README's numbers).

The real one-tree design is not the one that this chapter estimated in November 2026. That estimate kept the
one-time signature of the November draft and changed only the tree: 4 + 16 × (1 + 58 + 32) = 1,460 bytes and
1 + 68 + 8 + 32 = 109 permutations. The December draft also changed the one-time signature, in two ways:

```text
chains:      58 -> 64    6 more chain values: 6 × 16 = 96 B
                         1,460 + 96 = 1,556 B
target sum: 106 -> 133   chain steps: 3 × 58 - 106 = 68  ->  3 × 64 - 133 = 59
                         1 + 59 + 8 + 32 = 100 permutations
grinding:   about 2^20 -> about 2^17.1 trials per signature
```

The six new chains use the six digits of the digest that the November draft forced to zero (Section 26.4.3). The
design pays 96 bytes and gets a verification that is 9 permutations cheaper and a signer that grinds about 7 times
less.

What did the call give up? Two layers had real advantages, and all of them are on the signer's side.

- **Key generation in seconds.** A two-layer key was ready after one tree of 13,893,631 permutations. A full
  one-tree key costs about 72,000 times more before it can be registered (Section 26.7.4). The call accepted this
  for ordinary validators, who make a key once. A researcher said: "if I'm not a DVT, I don't have to rekey either
  with single layer or with double layer".
- **No lifetime to choose in advance.** A two-layer signer built each bottom tree when it first signed in it. A
  one-tree signer must decide how many leaves to build before it publishes the key, because the root depends on all
  of them. A pruned key makes the decision cheap, but not reversible.
- **A simpler life for distributed validators.** They compute one-time keys in a multi-party computation (Section
  26.7.2). With two layers they could register after the top layer and then build one bottom tree at a time; Obol's
  analysis also notes that the long-lived top key "signs once per bottom tree, so it can stay cold". With one tree
  they must build every leaf of their range before registration, and a new range means a new key. On the call the
  distributed-validator developer accepted the change with the words "it's not like life or death for us, to go one
  layer", and hoped for a cheaper way to change keys in a later design.

> **Design decision: signature size against proving and verification cost**
>
> - **The question.** How large should hash values be, how long the chains, how many layers? Settled for a first
>   leanXMSS draft in November 2026, and settled differently on 4 December 2026. Both drafts are explicitly "not the
>   definitive parameter set".
> - **The options.** 32-byte values (more margin) or 16-byte values (half the bytes); base 8 (fewer chains) or base 4
>   (fewer hashes); two layers of height 16 (fast key generation) or one tree of height 32 (smaller signature, less
>   hashing); a "sub-MTU" set of about 1,200 bytes.
> - **The choice and the reason.** 16-byte values, base 4, one tree, Keccak: 1,556 bytes and 100 permutations
>   (leanVM commit `2af6d8f4`, 5 December 2026). The driver is the aggregation proof, which pays for every hash.
>   The author of leanVM told the PQ consensus-layer breakout call #7 on 4 December 2026 that a single layer of
>   about 1,500 bytes makes aggregation "almost 2x faster", and the call accepted the slow key generation that
>   comes with it.
> - **If we had chosen differently.** Two layers, the choice of November: 2,404 bytes and 186 permutations, that is
>   848 bytes and 86 permutations more per signature. In return a key would be ready after seconds, nobody would
>   choose a lifetime in advance, and a distributed validator would build one bottom tree at a time. A sub-MTU set
>   of about 1,200 bytes: a signature smaller than the minimum IPv6 packet of 1,280 bytes, but only "25% faster
>   aggregation"; the call asked for its numbers so that networking researchers can judge it.
>   32-byte values: 3,108 bytes, twice the gossip load of Chapter 28, with more security margin. A co-author of the
>   leanSig papers framed the whole parameter debate this way: "The main discussion here is not standard model vs
>   ROM. It is if we can get signature sizes below one MTU. With the parameters presented here, we can't, but with
>   more optimistic parameters, we can." He added that he prefers conservative parameters.
> - **Status.** Specified as a draft (leanVM `2af6d8f4`; `pq` branch of consensus-specs since `67c1688`, 7 December
>   2026) and not final. A client developer on the call of 4 December wanted the scheme decided "for the next
>   week", because "this decision affects the contract that we're gonna deploy, which needs to be audited". The
>   leanVM README: "This is not the definitive parameter set."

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
are equal? (Here q is the number of signatures, and N is the number of leaves, not a node name of Section 26.5.2.)
The exact answer and the usual approximation are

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

So the two parameters are t, the number of secrets (a power of 2, numbered from 0), and k, the number of secrets
that one signature reveals. The private key is the t secrets; in practice they come from a seed by a PRF, like the
chain starts of Section 26.5.2. The public key is the t hashes p_j = H(s_j). A signature is k secrets. Here is a
small example with t = 8 and k = 2, so that each number has log₂ 8 = 3 bits and the digest has 2 × 3 = 6 bits:

```text
key generation: secrets s_0 ... s_7; public key p_0 ... p_7 with p_j = H(s_j)
signature 1:    digest 101 001 -> numbers 5, 1 -> reveal s_5 and s_1
verification:   check H(s_5) = p_5 and H(s_1) = p_1 -> accept
signature 2:    digest 011 101 -> numbers 3, 5 -> reveal s_3 and s_5
Mallory knows:  after signature 1: s_1, s_5;  after signature 2: s_1, s_3, s_5
```

After the first signature, Mallory can sign a digest only if both of its numbers are 1 or 5: 2 × 2 = 4 of the
2^6 = 64 digests, a chance of 1/16 per try. After the second signature she knows three secrets, and 3 × 3 = 9 of the
64 digests are forgeable, a chance of 9/64, about 1/7. Each signature makes the next forgery easier. Real
parameters start from a much smaller chance; the formula for FORS follows below.

HORS has two defects. Its public key is t hashes, and t is large: SPHINCS-256 used t = 2^16, which with 32-byte
values is 2 MB. Under a leaf of a stateless tree the verifier must receive this key with every signature.
**HORST** (HORS with a tree) repairs this as XMSS repaired Lamport: it puts the t public values under one Merkle tree,
publishes the root, and adds an authentication path to each revealed secret. The SPHINCS paper: this reduces the
few-time part "from 2 MB to just 16 KB". The second defect is **weak messages**. In HORS and HORST all k numbers select
from the same set of t secrets, so a digest whose numbers repeat needs fewer secrets. In the example above, the
digest 101 101 selects s_5 twice, and Mallory, who knows s_5, can sign it after the first signature. In the extreme
case, the SPHINCS+ rationale notes, "for the signature of a message only a single secret value has to be know[n]".

**FORS.** SPHINCS+ replaced HORST by **FORS**, the Forest Of Random Subsets. FORS gives each of the k numbers its own
tree. It has three parameters: k, the number of trees; a, the height of each tree, so that each tree has t = 2^a
leaves; and n, the length in bytes of every secret and every hash value (16 bytes in the sets of category 1; Table
26.5 lists all sets). Trees and leaves are numbered from 0, leaves from the left.

- **Secret key.** k trees, each with t = 2^a secret leaves. All secrets derive from the seed.
- **Signing.** Split the first ⌈k·a/8⌉ bytes of the digest into k numbers of a bits each, idx_0 ... idx_(k-1). In
  tree i, reveal the secret at leaf idx_i together with its authentication path of a nodes.
- **Public key.** Bob hashes each revealed secret into its leaf and climbs with the path to the root of its tree.
  Then he hashes the k roots together with one call. The result is the FORS public key. Nobody sends it: the
  verifier recomputes it from the signature.
- **Size.** Each tree costs one secret and a path nodes: k·(1 + a) values of n bytes. For SLH-DSA-128s (k = 14,
  a = 12, n = 16): 14 × 13 × 16 = 2,912 bytes.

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

The picture shows a FORS key with tiny trees of height a = 2 (four leaves each; N(1,0) and N(1,1) are the two nodes
above the leaves, named as in Section 26.5.2); only the first and the last of its
k trees are drawn. The digest selects leaf 1 in tree 0 and leaf 2 in tree k-1. The revealed secrets have a thick
border, and the two nodes of each authentication path a dashed border. The roots are not sent: the verifier
recomputes them and hashes them into the FORS public key at the top.

**FORS by hand.** Take k = 3 trees of height a = 2; then the picture shows the whole key except tree 1. Write
s(i, j) for the secret at leaf j of tree i. Below, F, H and T_k are three uses of the hash function: F hashes one
value, H two values and T_k the k roots (Section 26.10.5 gives their exact inputs). The digest md is one byte, 0x78,
read from its most significant bit, as FIPS 205 does.

```text
key generation (nothing is stored; Alice repeats it whenever she signs)
  1. 12 secrets   s(i, j) = PRF(seed, i, j)   for tree i = 0..2, leaf j = 0..3
  2. 12 leaves    N(0, j) = F(s(i, j))        in each tree
  3. in each tree N(1,0) = H(N(0,0) || N(0,1)),  N(1,1) = H(N(0,2) || N(0,3)),
                  root = N(2,0) = H(N(1,0) || N(1,1))
  4. FORS public key = T_k(root of tree 0 || root of tree 1 || root of tree 2)
     hash calls: 3 × (4 + 4 + 3) + 1 = 34
signing md = 0x78 = 01 11 10 00 (bits)
  5. the first k·a = 6 bits give idx_0 = 01 = 1, idx_1 = 11 = 3,
     idx_2 = 10 = 2; the last 2 bits are not used
  6. tree 0: s(0,1), path N(0,0), N(1,1)
     tree 1: s(1,3), path N(0,2), N(1,0)
     tree 2: s(2,2), path N(0,3), N(1,0)
     signature: 3 × (1 + 2) = 9 values, 9 × 16 = 144 bytes
verification
  7. in each tree: leaf = F(secret), then two calls of H up the path -> a root
  8. FORS public key = T_k(the three roots); it must equal the key of step 4
     hash calls: 3 × (1 + 2) + 1 = 10
```

In FIPS 205 the k·t secrets of one FORS key are numbered as one row, so s(i, j) is secret number i·t + j, and the
PRF takes that number and the address of the FORS key (Section 26.10.4). In SLH-DSA, step 8 compares nothing
directly: the recomputed FORS public key is the value that a WOTS+ key of the hypertree has signed, so a wrong
secret leads to a wrong root at the top (Section 26.10.5). At the real size of SLH-DSA-128s, one FORS key has
14 × 4,096 = 57,344 secrets, and steps 1 to 4 cost k·(3t - 1) + 1 = 14 × 12,287 + 1 = 172,019 hash calls. Signing
repeats them, because nothing is stored. Verification costs k·(a + 1) + 1 = 14 × 13 + 1 = 183 calls (the
experiment's table 2a counts one more call, for the digest: 184).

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
generation for a single tree of height 32 already takes an hour on a large machine and days on one core (Section
26.7.4). The repair is the one that the leanXMSS draft of November 2026 used with two layers (Section 26.7.4,
History), taken further: a **hypertree**.

A hypertree is d layers of XMSS trees, each of height h' = h/d. For 128s, d = 7 layers of height 9 (7 × 9 = 63).

The three letters, once more in words: h is the total height, the number of tree levels between a FORS key and the
public key, so there are 2^h FORS keys; d is the number of layers; h' is the height of each XMSS tree in a layer.
Why h = 63 for 128s? FIPS 205 allows 2^64 signatures per key (Section 26.10.8). Spread over 2^63 FORS keys, that
is 2^64 / 2^63 = 2 signatures per FORS key on average, which FORS tolerates (table 2c). The layers are numbered
from the bottom: layer 0 holds the trees that sign FORS keys, and layer d - 1 is the top. In each layer the trees
are numbered from the left, from 0. Layer j has 2^((d - 1 - j)·h') trees: for 128s, 2^54 trees in layer 0, 2^45 in
layer 1, and so on up to one tree in layer 6.

- The single tree of the top layer has 2^9 = 512 leaves. Each leaf is a one-time key. The root of this tree is the
  public key.
- Each one-time key of a tree signs the root of one tree in the layer below. So the top layer certifies 512 trees,
  the next layer 512 × 512 trees, and so on.
- At the bottom layer, each one-time key signs the public key of one FORS key. The 2^63 bottom leaves certify 2^63
  FORS keys.
- The FORS key signs the message digest.

Which tree hangs below which? Tree number x of layer j hangs below leaf x mod 2^h' of tree ⌊x / 2^h'⌋ in layer
j + 1. In other words, the low h' bits of a tree number name a leaf in the layer above, and the other bits name the
tree there. Section 26.10.5 follows one signature through the layers with real numbers.

The one-time keys are **WOTS+**: the Winternitz signature of Section 26.3, with the checksum, and with a tweakable
hash (Section 26.5.4) in every chain step. FIPS 205 uses base 16 (lg_w = 4 bits per digit). For n = 16, that is 32
message chains and 3 checksum chains: len = 35.

FIPS 205 writes lg_w for the bits per digit and w = 2^lg_w = 16 for the base, the number of positions in a chain.
(The experiment's `wots.py` uses w for the bits per digit, Section 26.3.1; `sphincs.py` follows FIPS 205.) Every
WOTS+ key in the hypertree signs an n-byte value, a root or a FORS public key. So it needs len1 = 8n / lg_w message
chains, here 128 / 4 = 32, and len2 checksum chains, here 3. The total number of chains is len = len1 + len2 = 35.
Section 26.10.6 gives the formula for len2.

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

So no state is needed anywhere. The message chooses the FORS key (Section 26.10.5). If two messages choose the same
FORS key, FORS tolerates it. Every other key signs one fixed value. Any copy of the seed may therefore sign at any
time, and two copies never need to exchange a message.

**Key generation** (FIPS 205, Section 3.1 and Algorithm 18) has three steps:

1. Draw three random n-byte values from an approved random bit generator: SK.seed, SK.prf and PK.seed.
2. Build the top tree (layer d - 1, tree 0): compute its 2^h' WOTS+ public keys from SK.seed, then its nodes.
3. Its root is PK.root. The private key is (SK.seed, SK.prf, PK.seed, PK.root), the public key (PK.seed, PK.root).

For the shape of 128s, step 2 is 287,743 hash calls in the experiment (Section 26.10.7). The table shows who holds
what. The sizes are those of 128s (n = 16).

| Item | Size | What it is for | Who knows it |
|---|---|---|---|
| SK.seed | 16 B | every WOTS+ chain start and every FORS secret is computed from it | only Alice |
| SK.prf | 16 B | the key of PRF_msg, which makes the randomiser R of each signature | only Alice |
| PK.seed | 16 B | a public input of every hash call; it separates this key pair from all others | everybody |
| PK.root | 16 B | the root of the top tree; every verification must arrive at it | everybody |
| trees, WOTS+ keys, FORS keys | none stored | computed for one signature, then thrown away | Alice computes them |
| counter, list of used keys | none | not needed: the message chooses the FORS key | nobody |

Alice keeps the copies of PK.seed and PK.root in her private key because signing needs them: H_msg takes both as
input (Section 26.10.5). Without the copy she would rebuild the top tree, 287,743 calls, to learn PK.root. Bob
keeps only the public key and recomputes the rest from the signature: the digest, the FORS public key, d WOTS+
public keys and d roots.

**How large the structure is.** For 128s the seed stands for 2^63 FORS keys, each with 14 × 2^12 secrets, so
2^63 × 14 × 2^12 ≈ 2^78.8 FORS secrets. The WOTS+ keys are 2^63 + 2^54 + ... + 2^9, a little more than 2^63. No
signer could store this, and none does.

**What statelessness costs.** Alice stores 64 bytes and nothing else. So for every signature she builds again the
14 FORS trees of the chosen FORS key and the seven XMSS trees above it, each with all its 512 WOTS+ keys. For the
128s shape that is 2,186,223 hash calls in the experiment, of which the seven XMSS trees take 7 × 287,743 =
2,014,201, or 92%. In optimised code a signature takes about 0.21 s (Section 26.10.7). The top tree is the same
for every signature, but FIPS 205's algorithms do not keep it. The draft SP 800-230 says that an implementation
"may optionally cache some specific levels (a part) of the SLH-DSA hypertree or the whole hypertree" (Section
26.11.2).

A hypertree signature carries d WOTS+ signatures and h path nodes, (h + d·len)·n bytes, and signing builds d trees of
2^h' leaves. For 128s: (63 + 7 × 35) × 16 = 308 × 16 = 4,928 bytes, and 7 trees of 512 leaves. Fewer layers give
smaller signatures and slower signing. Section 26.10.6 shows the trade in numbers.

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

Each part is read as a number with its most significant byte and bit first. The mod operation keeps only the low
bits that are needed and throws away the rest of the last byte. In 128s, md is 21 bytes, exactly 14 numbers of 12
bits (168 bits); idx_tree comes from 7 bytes (56 bits, of which 54 are kept); idx_leaf comes from 2 bytes (16 bits,
of which 9 are kept).

**A worked example.** Take a toy hypertree with d = 3 layers of height h' = 2, so h = 6 and 2^6 = 64 FORS keys,
and FORS keys with k = 3 and a = 2, as in the FORS example of Section 26.10.3. Then md has ⌈3 × 2/8⌉ = 1 byte,
idx_tree ⌈4/8⌉ = 1 byte and idx_leaf ⌈2/8⌉ = 1 byte, so m = 3. Suppose H_msg gives the bytes 78 B7 2E
(hexadecimal):

```text
md       = 0x78 = 0111 1000      -> idx_0 = 1, idx_1 = 3, idx_2 = 2
                                    (the FORS indices of Section 26.10.3)
idx_tree = 0xB7 mod 2^4 = 183 mod 16 = 7    tree 7 of the 16 trees of layer 0
idx_leaf = 0x2E mod 2^2 =  46 mod 4  = 2    leaf 2 of that tree
FORS key = 7 × 4 + 2 = 30                   of the 64 FORS keys

         tree                leaf              the leaf's WOTS+ key signs
layer 0: tree 7,             leaf 2            the FORS public key
layer 1: tree 7 div 4 = 1,   leaf 7 mod 4 = 3  the root of tree 7, layer 0
layer 2: tree 1 div 4 = 0,   leaf 1 mod 4 = 1  the root of tree 1, layer 1
the root of tree 0 of layer 2 is PK.root
```

The three layer lines follow the rule of Section 26.10.4: the tree number of one layer splits into a leaf number in
the layer above (the low h' bits, here "mod 4") and the tree number there (the other bits, here "div 4"). Layer 0
has 16 trees, layer 1 has 4 and layer 2 has 1. A second message gives other bytes and so, almost always, another
FORS key; nothing records which keys have been used.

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
   layer is the low h' bits of the tree index, the tree is the rest; the
   d appended pairs together are SIG_HT, the hypertree signature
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
address; the two message functions PRF_msg and H_msg do not.) The three hash functions differ only in the length of
the input: F hashes one n-byte value (a chain step, or a FORS secret into its leaf), H hashes two (a tree node from
its two children), and T_l hashes l values (the len chain ends of a WOTS+ key, or the k FORS roots). All three give
n bytes. Here, and in the FORS example of Section 26.10.3, H is this two-input function, not the plain hash
function H of the earlier sections. FIPS 205 (Section 11.1) gives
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

Every term counts values of n bytes. The 1 is R. The term k·(1 + a) is the FORS signature: one secret and a path of
a nodes in each of the k trees. The term h is the authentication paths of the hypertree: d paths of h' nodes, and
d·h' = h. The term d·len is the d WOTS+ signatures of len chain values each.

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
size (`python sphincs.py`, table 4a). A reminder of the columns: n is the bytes of every hash value; h the total
height of the hypertree; d the number of layers; h' = h/d the height of each XMSS tree; a the height and k the
number of the FORS trees; lg_w the bits per WOTS+ digit; m the bytes of the digest H_msg. The public key is 2n bytes
(PK.seed, PK.root), the private key 4n bytes (SK.seed, SK.prf and the two public values).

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

The letters in the formulas: T is the cost of building one XMSS tree of the hypertree. w = 2^lg_w = 16 is the base,
as in FIPS 205, so each chain costs w calls in key generation: one PRF call for its start and 15 steps. The "+ 1"
after len·w is the compression of one WOTS+ public key, and 2^h' - 1 is the number of nodes above the leaves. t = 2^a
is the number of leaves of a FORS tree, and k(3t - 1) counts, in each FORS tree, t secrets, t leaves and t - 1
nodes. D is the number of SHA-256 calls for the digest: ⌈(k·a + h)/256⌉ = ⌈231/256⌉ = 1 for 128s. In the signing
formula, the 2 is the toy's derivation of its SK.prf from the seed and the call for R, and the 1 after the FORS
term is the compression of the k roots. In the verification formula, len(w - 1) + 1 + h' per layer is the longest
walk of all chains, the compression and the climb of h' nodes.

Key generation builds the top tree: 512 leaves of 35 chains with 16 calls each (15 steps and the secret) plus the
compression of each WOTS+ key, and 511 inner nodes, 287,743 calls. Signing rebuilds the 14 FORS trees (172,018
calls) and seven trees of the hypertree (7 × 287,743 = 2,014,201). Verification walks the rest of each chain from
the signed position, 2,159 calls for this message and 3,929 at most. So signing costs about a thousand times more
than verifying. The experiment's hash calls equal the FIPS 205 structure for key generation; for signing, FIPS 205
differs by a few calls (the README explains why). In optimised code a 128s signature takes about 0.21 s (AVX2,
table above), against 1.42 s for the Python toy.

How does this compare with leanXMSS's 100 Keccak permutations (Section 26.8.4)? The units differ: one SLH-DSA call
over a long input, such as the compression of 35 chain ends, costs several compressions of SHA-256. The Blockstream
report on SLH-DSA parameters counts in SHA-256 compressions: 2,193 on average and 3,893 in the worst case to verify
128s. That is about 22 times the 100 permutations of leanXMSS (2,193 / 100), in a different primitive; the ratio,
not the unit, is the point. The cost sits in the chains: seven layers of 35 base-16 chains are up to 7 × 35 × 15 = 3,675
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

The first line is the formula of Section 26.10.3, with t = 2^a leaves per FORS tree and k trees. In the second
line, each of the q signatures lands on the attacked FORS key with probability 2^-h, because there are 2^h FORS
keys; C(q, γ), the binomial coefficient, is the number of ways to choose which γ of the q signatures land there.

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
at 2^66, 94.8 at 2^68, 43.0 at 2^72. There is no point at which the scheme breaks at once. Nothing in the scheme
counts, so nothing stops a signature beyond the limit either: it verifies like every other, and only the security
of the key is lower.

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
with the category "Informational": a careful description, not an Internet standard. XMSS is the scheme of Section
26.5.2 with WOTS+ (Section 26.10.4) as its one-time signature. Its parts, with n the size of a hash value in bytes
(32 in the sets below), h the height of the tree and len the number of chains (67 for base 16, Section 26.3.4):

- **Private key.** The index idx of the next unused leaf, the secret from which the 2^h WOTS+ keys come, a second
  secret SK_PRF for the randomness r, and copies of the root and of a public value SEED (RFC 8391, Algorithm 10).
  The RFC allows the WOTS+ keys to come from one n-byte seed by a pseudorandom method (Section 4.1.11 there), so
  the secret is short, as in Section 26.5.2. The RFC defines no file format for the private key.
- **Public key.** A 4-byte type, the root and SEED: 4 + 32 + 32 = 68 bytes. SEED keys every hash call (Section
  26.10.5).
- **Signature.** 4 + n + len·n + h·n bytes: the 4-byte index, the randomness r of Section 26.5.2, a WOTS+ signature
  with base 16, and the path. For h = 10: 4 + 32 + 67 × 32 + 10 × 32 = 2,500 bytes (Section 26.5.3).
- **State.** idx. It goes up by one with each signature, and a key with 2^h leaves gives 2^h signatures.

**XMSS^MT** (multi-tree XMSS) stacks d layers of XMSS trees, each of height h/d, like the hypertree of Section
26.10.4. The single tree of the top layer, layer d - 1, holds the root that is the public key. Each WOTS+ key of a
tree signs the root of one tree in the layer below, and the WOTS+ keys of the 2^(h - h/d) trees of layer 0 sign
the messages. Two things differ from SLH-DSA. The bottom leaves are one-time keys, not FORS keys, because a counter
chooses the leaf and no leaf is used twice. And the index is not a hash of the message but the counter idx_sig, of
⌈h/8⌉ bytes, which numbers all 2^h bottom leaves from the left; one key gives 2^h signatures. The private key holds
the same secrets as for XMSS, the public key is again type, root and SEED, and the state is idx_sig. A signature is
⌈h/8⌉ + n + (h + d·len)·n bytes: the index, r, and for each layer one WOTS+ signature and h/d path nodes. The largest
single set, XMSSMT-SHA2_60/3_256, has three layers of height 20 and allows 2^60 signatures:
8 (index, ⌈60/8⌉) + 32 (r) + 3 × 2,144 (three WOTS+ signatures of 67 × 32 bytes) + 60 × 32 (paths) = 8,392 bytes.
RFC 8391's counts for key generation (with its method of computing paths, below) equal one tree per layer:
2,476,032 hash calls for XMSSMT-SHA2_20/2_256, which is 2 × 1,238,016, two trees of height 10 (Table 26.6); and
about 3,803 × 10^6 for 60/3, close to 3 × 1,268 × 10^6, three trees of height 20. A full single tree of height 60
could never be built.

**LMS and HSS.** RFC 8554 (April 2019; McGrew, Curcio, Fluhrer), also an Informational IRTF document, from its
Crypto Forum Research Group. **LMS** (Leighton-Micali Signatures) is a Merkle tree of **LM-OTS** one-time keys, a
Winternitz variant; **HSS** (the Hierarchical Signature System) stacks up to 8 LMS trees. An LM-OTS signature is
4 + n·(p + 1) bytes for p chains: a 4-byte type, an n-byte randomiser C that is hashed with the message, and p chain
values. With n = 32 that is 8,516, 4,292, 2,180 or 1,124 bytes for 1, 2, 4 or 8 bits per digit (the types W1, W2,
W4, W8, with p = 265, 133, 67 and 34 chains; for W8, 4 + 32 × (34 + 1) = 1,124). LMS trees have heights 5, 10, 15,
20 or 25. Every hash includes a 16-byte key identifier I and the number of the node or leaf, the LMS answer to
multi-target attacks.

LMS differs from XMSS in three ways that a reader of the two RFCs meets at once. Its hash inputs start with this
fixed prefix (I, the leaf or node number and a 2-byte code for the kind of hash) where XMSS also XORs bitmasks into
the input (SP 800-208, Section 3.4). Its digits may have 1, 2, 4 or 8 bits, where the sets of RFC 8391 all use base
16. And its security argument is made in the random-oracle model (RFC 8391, Section 1). The parts of an LMS key:

- **Private key.** The leaf number q of the next unused one-time key, the identifier I, and a secret SEED of at
  least 32 bytes. Chain start i of one-time key q is computed as H(I || q || i || 0xff || SEED), the pseudorandom
  method that RFC 8554 recommends (its Appendix A; the RFC also allows storing the one-time keys).
- **Public key.** Type, LM-OTS type, I and root: 4 + 4 + 16 + 32 = 56 bytes. An HSS public key puts the number of
  levels L in front: 4 + 56 = 60 bytes.
- **Signature.** The leaf number q, the LM-OTS signature, the LMS type, and the h path nodes of 32 bytes.
- **State.** q. It starts at 0 and goes up by one with each signature; a verifier rejects q ≥ 2^h.

**Which tree signs which in HSS.** HSS has L levels, numbered from the top: level 0 is one LMS tree whose root is
in the public key. Each one-time key of a tree at level i signs the public key of one LMS tree at level i + 1, and
the trees of the last level, L - 1, sign the messages. One key gives the product of the leaves of all levels:
2^(h_0 + ... + h_(L-1)) signatures, where h_i is the height of the trees at level i, for example 2^(20 + 10) = 2^30
for two levels of heights 20 and 10. An HSS signature starts with the number of signed public keys, L - 1. Then come,
for each level above the last, the LMS signature on the next public key and that public key itself, and at the end
the LMS signature on the message. Key generation builds only the tree at level 0 (and, if the signer wants, the first
tree of each lower level). When a bottom tree is used up, the signer builds a new one and signs its public key with
the next leaf of the level above. So the state of HSS is one counter q per level and the current lower trees with
their signed public keys. The RFC (Section 9.2) suggests keeping the private key of the second level only in memory:
after a crash or a restart the signer builds a new second-level tree, and a lost counter of that level cannot cause a
reuse. The counter of the top level must still be written to storage.

The bytes of HSS with one level, h = 20, W8:

```text
number of signed public keys     4   = L - 1 = 0, as a 4-byte number
leaf index q                     4
LM-OTS signature (W8)        1,124   = 4 + 32 × (34 + 1)
LMS type                         4
path                           640   = 20 × 32
total                        1,776 bytes
```

With two levels, the format adds the signed public key of the lower tree (56 bytes) and a second LMS signature. For
heights 20 and 10 that is 4 + 1,772 + 56 + 1,452 = 3,284 bytes, where 1,772 = 4 + 1,124 + 4 + 20 × 32 and
1,452 = 4 + 1,124 + 4 + 10 × 32. RFC 8554's Table 3, from which Table 26.6 takes its row, lists 3,332 bytes, 48 more,
and every two-level row there is 48 bytes above this sum; the sources read for this book do not explain the
difference.

Table 26.6 - Selected standardised stateful parameter sets (n = 32 bytes, SHA-256; RFC 8391 Tables 3 and 5, RFC 8554
Table 3, timings on a 3.3 GHz Xeon).

| Parameter set | Signatures per key | Signature | Cost noted in the RFC |
|---|---|---|---|
| XMSS-SHA2_10_256 | 2^10 | 2,500 B | key generation 1,238,016 calls; signing 5,725; verification 1,149 |
| XMSS-SHA2_20_256 | 2^20 | 2,820 B | key generation about 1,268 × 10^6 calls; signing 11,455; verification 1,159 |
| XMSSMT-SHA2_20/2_256 | 2^20 | 4,963 B | key generation 2,476,032 calls; signing 7,227; verification 2,298 |
| XMSSMT-SHA2_60/3_256 | 2^60 | 8,392 B | key generation about 3,803 × 10^6 calls; signing 13,417; verification 3,477 |
| LMS, h = 15, W8 (HSS, one level) | 2^15 | 1,616 B | key generation 6 s |
| LMS, h = 20, W8 (HSS, one level) | 2^20 | 1,776 B | key generation 3 min |
| LMS, h = 25, W8 (HSS, one level) | 2^25 | 1,936 B | key generation 1.5 h |
| HSS, two levels 20/10, W8 | 2^30 | 3,332 B | |
| HSS, two levels 25/15, W8 | 2^40 | 3,652 B | "34 years" of signing at 1,000 per second |

How to read the table. A name such as XMSS-SHA2_20_256 gives the hash (SHA-256), the height h = 20 and the hash
size in bits (256, so n = 32); XMSSMT-SHA2_60/3_256 adds the number of layers d = 3. "W8" is LM-OTS with 8 bits per
digit, and "20/10" means two HSS levels, a top tree of height 20 and bottom trees of height 10. "Signatures per key"
is 2^h, or the product over the levels. For XMSS the RFC counts calls of its hash functions in the worst case, with
the BDS algorithm (an algorithm for computing authentication paths, RFC 8391 Section 4.1.9); for LMS it gives the
measured time of key generation with threads enabled. That time follows from the count of RFC 8554: one LM-OTS
public key takes p·(2^w - 1) + 1 hash calls, 34 × 255 + 1 = 8,671 for W8, so a tree of height 20 needs
2^20 × 8,671 = 9,092,202,496 calls, about 9.1 × 10^9, before its root exists. The "34 years" of the last row is
2^40 / 1,000 = 1.1 × 10^9 seconds, 34.8 years of 31,557,600 seconds.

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
  with hardware and ordering rules. Lean consensus binds the leaf to the slot, so the state is the clock, and
  reusing a leaf is a double vote that is already slashable. The beacon-chain draft has kept a counter in the
  validator client since 5 December 2026: the model of the two RFCs, with a durable record in place of the
  hardware of SP 800-208 (Sections 26.6 and 26.7).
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
(Dang and Moody, 13 April 2026), with six sets limited to 2^24 signatures. Each row exists with SHA2 and with SHAKE.
The columns are those of Table 26.5: n bytes per hash value, total height h, d layers of height h', k FORS trees of
height a, lg_w bits per WOTS+ digit, an m-byte digest, and the security category of Section 26.10.6:

| Set (SP 800-230 ipd) | n | h | d | h' | a | k | lg_w | m | Category | Public key | Signature |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SLH-DSA-*-128-24 | 16 | 22 | 1 | 22 | 24 | 6 | 2 | 21 | 1 | 32 B | 3,856 B |
| SLH-DSA-*-192-24 | 24 | 21 | 1 | 21 | 25 | 9 | 3 | 32 | 3 | 48 B | 7,752 B |
| SLH-DSA-*-256-24 | 32 | 21 | 1 | 21 | 25 | 12 | 2 | 41 | 5 | 64 B | 14,944 B |

The shape is new. There is no hypertree (d = 1): one XMSS tree of height 21 or 22. The chains are short (lg_w = 2
or 3 bits per digit), so there are more of them. And there are few, very tall FORS trees (a = 24 or 25). The bytes of
128-24 by the formula of Section 26.10.6, n · (1 + k·(1 + a) + h + d·len): with 2-bit digits a 16-byte value gives
len1 = 128 / 2 = 64 message chains, and the largest checksum, 64 × 3 = 192, needs len2 = 4 base-4 digits, so
len = 68. Then 16 × (1 + 6 × 25 + 22 + 1 × 68) = 16 × 241 = 3,856. The other two rows follow in the same way:
24 × (1 + 9 × 26 + 21 + 67) = 7,752 (len = 64 + 3 with 3-bit digits) and 32 × (1 + 12 × 26 + 21 + 133) = 14,944
(len = 128 + 5). The keys keep the FIPS 205 form (Section 26.10.4): the public key is PK.seed and PK.root, 2n bytes,
and the private key adds SK.seed and SK.prf, 4n bytes. As in FIPS 205 the signer keeps no state, but it must count
its signatures against the limit.

The price is signing time. A tree of 2^22 leaves must be built for every signature, unless the signer keeps it. By the
experiment's exact formulas, a 128-24 signature costs 1,451,229,181 hash calls, of which 301,989,884 are the FORS
part (table 2a), and key generation costs 1,149,239,295 (the totals follow from the formulas of table 3b, with
T = 2^22 × (68 × 4 + 1) + 2^22 - 1). That agrees with the
1.45 billion reported to Ethereum's transaction-signature call PQTS #14 (Chapter 39) and is close to the "1,460M" of
Fluhrer's public comment for Cisco. The draft therefore says that "an implementation may optionally cache some
specific levels ... or the whole hypertree". With the tree cached, only the FORS part remains: about 302 million
calls in Fluhrer's count, and those cannot be cached, because each signature uses other FORS trees.

In numbers a signer can feel: with the estimate of 0.3 to 1 µs per hash call on one core (Section 26.5.2), 1.45
billion calls are 435 to 1,450 seconds, 7 to 24 minutes per signature, and the 302 million FORS calls are 1.5 to 5
minutes. The cache is public data, but it is large: the tree of height 22 has 2^23 - 1 = 8,388,607 nodes of 16 bytes,
134,217,712 bytes, about 128 MiB. So the reduced sets trade bytes on the wire for minutes of signing or a large
cache in the signer.

The public comments, compiled by NIST on 1 July 2026, show how far from final the draft is. The NSA wrote that it
does "not have a use case for SLH-DSA". It suggested a cushion above 2^24, rate limiting of signatures, and "weaker
forms of restrictions from SP 800-208", such as use only in physical modules and no key export except for secure
backup, and it asked for the paragraph on caching to be removed. Cisco proposed other shapes (for category 1:
h = 28, a = 21, k = 6, 3,664 bytes). MTG asked for 2^16 sets, PQShield noted that about 400 bytes more could be saved at
2^10, and Bank of America counted 8,388,607 tree-node computations (calls of `xmss_node`) at key generation for the
tallest new tree, against 1,023 for the tallest tree of FIPS 205. FIPS 205 had announced SP 800-230 in 2024, in its
footnote 20 and in a reference marked "Forthcoming". On 2 December 2026 it is still the initial public draft.

**Past the limit.** What happens to a key that signs more than its limit? The experiment evaluates the formula of
Section 26.10.8 for four sets, counted in doublings of q past each set's own limit (`python sphincs.py`, table 5g).
Column "+x" is the security in bits after 2^x times the limit: for 128-24, column "+4" is q = 2^28. "Sum only" means
the sum of Section 26.10.8 without the 2^-128 term, so values above 128 can appear. The SHRINCS and leanSPHINCS sets
are described later in this section:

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

**Better parts.** The other lever is the one-time and few-time signatures themselves. Section 26.10.6 showed where
to aim: the WOTS+ message chains are 46% of a 128s signature and the FORS paths 34%. SPHINCS+C and forced pruning
use grinding (Section 26.4.1): the signer tries counters or randomisers until the hash falls into a set of values
that has a shorter signature. The signer pays the expected number of tries; the verifier checks one value.

- **SPHINCS+C** (Kudinov, Hülsing, Ronen, Yogev; ePrint 2022/778) introduced **WOTS+C** and **FORS+C**. The abstract:
  "there are predefined specific subsets of messages for which the WOTS+ and FORS signatures ... can be compressed
  ... We sign a hash of the message concatenated with a counter that was chosen such that the hashed value is in the
  subset." For WOTS+C the subset is the set of digit vectors with a fixed sum: the target-sum idea of Section 26.4,
  which removes the checksum chains. This paper is where the name WOTS+C of leanXMSS and leanSPHINCS comes from. The
  result for 128s: 6,304 bytes instead of 7,856, about 20% less, "while still reducing the signer's running time".
  So in this setting grinding makes the signer faster, not slower. The abstract does not say which subset FORS+C
  uses, and the sources read for this book do not describe it. The ePrint page lists the paper as a preprint.
- **SPHINCS-α** (Zhang, Cui, Yu; CRYPTO 2023) uses a constant-sum WOTS+ that its authors call "size-optimal not only
  under Winternitz's OTS framework, but also among all tree-based OTS designs". The dial is the same as in WOTS+C,
  a fixed digit sum in place of the checksum, but the abstract reports no sizes, only "certain degrees of
  improvement in both sign time and signature size".
- **Forced pruning (FP)** grinds the message randomness until the revealed leaves of a few-time key share many
  authentication nodes, so that the signature needs few of them. Abri and Katz apply it to PORS (PORS+FP; ePrint
  2025/2069, CRYPTO 2026) and report that it "can improve upon SPHINCS+C ... in all respects", with signatures up to
  20% smaller than the Fluhrer-Dang sets. PORS is the few-time scheme of Gravity-SPHINCS (Section 26.10.3): one tree
  of t leaves from which k different leaves are chosen. The example in the README of the authors' tool shows the
  price (a set for 2^10 signatures with n = 16, h = 12, d = 2, t = 512 leaves and k = 17 revealed leaves, at most
  118 authentication nodes): about 1,574 tries of the randomness on average and, against the tool's own baseline,
  signing 1.6% slower (99,621 hash calls), verification 2.4% faster (728 calls) and a signature 13.7% smaller,
  3,492 bytes. Two preprints of 2026 refine it: bucket thinning (BPORS+FP, ePrint 2026/1328), 22% to 26% smaller on
  the SP 800-230 sets, and short hash chains at the leaves with blockwise pruning (BPORS-C+BFP, ePrint 2026/2374),
  32.5% to 36.5% smaller on three limited-use settings.

**The Bitcoin line of work.** Bitcoin has the same problem as Ethereum's accounts, and its researchers moved in
parallel.

- Kudinov and Nick (ePrint 2025/2203; announced on the bitcoindev list on 8 December 2025): "Standard SPHINCS+
  signatures are almost 8KB. ... SPHINCS+ is designed to support up to 2^64 signatures. We argue that this bound can
  be set lower for Bitcoin use-cases." With WOTS+C, FORS+C and PORS+FP they report 4,036 bytes at 2^40 signatures,
  3,440 at 2^30 and 3,128 at 2^20. Two dials are turned at once: the limit, and the one-time and few-time parts of
  the previous list. The post says only that the signing time stays "reasonable"; the sources read for this book
  give no signing cost in numbers. They argue that NIST category 1 is enough, and they leave open "Should multiple
  schemes with different signature limits be standardized?" and "Is there value in supporting stateful schemes
  alongside stateless ones?"
- **SHRINCS** (Delving Bitcoin topic 2158, from 11 December 2025) answers the second question with yes. One public key
  commits to a stateful key and a stateless key. A device whose state is intact signs statefully, with an XMSS tree
  whose shape the signer chooses (FXMSS). In its unbalanced form the q-th one-time key sits at depth q, so early
  signatures are short and each later one is longer; the balanced form gives constant, larger signatures.
  A device restored from its seed marks its state as lost and signs only statelessly. In the draft specification of 30
  November 2026 the public key is 48 bytes, stateful signatures are 548 to 4,619 bytes, and the stateless signature is
  5,777 bytes: one indicator byte and an SLH-DSA-like set with h = 45, d = 5, h' = 9, k = 10, a = 13, lg_w = 4 and a
  budget of 2^40 signatures. The 48 bytes are three 16-byte values: a public seed, the root of the stateless key and
  the root of the stateful tree (pk_seed, sl_root, sf_root). The stateless bytes follow from the formula of Section
  26.10.6: 1 + 16 × (1 + 10 × 14 + 45 + 5 × 35) = 1 + 16 × 361 = 5,777. The state is the number of the next unused
  stateful leaf, and the dial is the limit: 2^40 instead of 2^64 lets the hypertree have h = 45 instead of 63, five
  layers instead of seven. The stateless signer pays 1,707,229 SHA-256 compressions on average per signature, against
  2,218,200 for 128s in the Blockstream report, and 1.93 to 7.71 seconds on the small boards of a SeedSigner-class
  hardware wallet. A draft security analysis of 24 November 2026 gives 121.4 to 122.7 bits classically,
  resting on three conjectures and, in its authors' words, "not been sufficiently peer reviewed yet". SHRINCS has no BIP
  number.
- **BIP-360** is often cited as "Bitcoin's post-quantum signature proposal". It is no longer one. Its version 0.12.1
  (last commit 3 August 2026) is called Pay-to-Merkle-Root (P2MR) and defines an output type without any post-quantum
  signature scheme; its changelog records how it moved from XMSS to Dilithium in 2024 and to its present name on
  10 February 2026.

**Zcash: Bonsai.** A third chain reached almost the same size from another direction. Bonsai (`ZPQ-B2SB-160`,
repository created on 1 December 2026) is a stateless scheme proposed for Zcash transparent outputs. It keeps the
SPHINCS+ shape, FORS under a three-layer hypertree of WOTS+C keys, and changes the targets. Its hash values are 160
bits, from BLAKE2 cut to 20 bytes, where leanSPHINCS and SLH-DSA-128s use 128 bits. Its public key is 40 bytes and
its signature 7,812 bytes, 72 bytes more than leanSPHINCS. It pays for the wider hash with lifetime: its README
models about 2^28.78 signatures for a custody key and about 2^21.48 for a regular key at the 160-bit target. The
regular key is a pruned one: "A technique called hypertree pruning lets a wallet limit itself to fewer keys, giving
faster key generation and signing at the expense of lifetime. It needs no change to the chain, and verifier costs
stay the same." This is the idea of the pruned leanXMSS key (Section 26.7.4), applied to a stateless scheme. The
authors
state the limit of their work: "The construction has not had an independent cryptographic review". Their own
comparison explains why the two chains differ: "leanSPHINCS is built for Ethereum, where signatures are aggregated
into one proof and never sent to the chain on their own. Zcash relays every signature, so signature size matters
more."

**Ethereum's leanSPHINCS.** The leanVM repository specifies Ethereum's stateless scheme for accounts (commit
`3af32c76`, file `doc/lean_sphincs/main.tex`; a later commit of 4 December 2026 reorders two key derivations and
changes no number): "LeanSPHINCS is inspired by
SLH-DSA: it runs on Keccak-256, with WOTS+C one-time signatures and a three-layer hypertree. It follows FIPS 205
except where Section 2 says otherwise." The departures:

- Keccak-256 with Ethereum's padding, cut to n = 16 bytes, for every hash;
- WOTS+C with 2 bits per digit: v = 64 chains of 4 positions whose digits sum to T = 128, and a 4-byte counter per
  layer that the signer searches (up to 2^32 tries);
- three layers of heights 8, 8 and 10 (h = 26; the top tree has height 10); FORS with k = 24 trees of height
  a = 10; a digest of m = 34 bytes: 30 for the 24 FORS indices of 10 bits, 3 for the tree on the bottom layer and 1
  for the leaf in it;
- one 32-byte seed as the whole secret key; deterministic signing only, under the fixed context string
  `leanSPHINCS`; a lifetime of 2^30 signatures per key.

Who holds what. The secret key is SK.seed, 32 bytes. PK.seed and SK.prf, the second secret of Section 26.10.5, are
hashes of it, so they need not be stored. The public key is PK.seed and PK.root, 16 + 16 = 32 bytes. The signer
keeps no state; like any stateless signer it should count its signatures against the limit (Section 26.11.3). The
2^26 bottom leaves each hold one FORS key: 2^18 trees on the bottom layer times 2^8 leaves, under 2^10 trees of the
middle layer and the one top tree.

Its bytes and its verification cost, from the specification:

```text
signature = R + FORS + WOTS+C + paths
          = 16 + 24 × 11 × 16 + 3 × (4 + 64 × 16) + 26 × 16
          = 16 + 4,224 + 3,084 + 416 = 7,740 bytes

verify    = 2 (H_msg) + 264 (FORS trees) + 4 (FORS roots)
          + 3 (encodings) + 216 (chains and leaves) + 26 (paths)
          = 515 Keccak-f permutations, the same for every signature
```

The verification terms count Keccak permutations as in Section 26.8.4 (one permutation per 136 bytes of input):
H_msg is computed twice; each FORS tree costs 1 + a = 11 permutations (the leaf and 10 path steps), 24 × 11 = 264;
the 24 roots are 432 bytes of input with the seed and address, 4 permutations; each layer has 1 encoding,
3 × 64 - 128 = 64 chain steps and 8 permutations for the leaf, so 3 × (64 + 8) = 216; and the 26 path nodes cost one
each.

FORS is more than half of the signature (4,224 of 7,740 bytes) and of the verification (264 + 4 of 515). With
ordinary WOTS+ checksums at 2 bits per digit (68 chains), the hypertree part would be 180 bytes larger, 7,920 bytes
in total (our arithmetic). Key generation costs 271,361 permutations: the top tree of 2^10 one-time keys at 264
each (64 chain starts, 3 × 64 = 192 chain steps and 8 for the leaf), its 2^10 - 1 inner nodes, and 2 for PK.seed and
SK.prf. Signing costs about 5.25 × 10^5, and the specification lists the parts: 5 for the derivations and the
digest, 271,359 to rebuild the top tree, 73,708 for FORS, 135,678 for the two lower trees, and for each of the
three one-time signatures 64 chain starts, 128 chain steps and about 14,670 encoding tries, 3 × 14,862 = 44,586 in
all. A signer that caches the top tree saves about half. The specification targets an attack probability of
(q + c)/2^127 for up to 2^30 signatures, where q counts the attacker's own hash calls and c is a constant that does
not depend on the attacker (265,072 in the proof). There is a Lean proof of the bound for 1,182,000,000 signatures
(about 2^30.14), and about 64 quantum bits as a target, not a proof. Its leanVM benchmark (README of 7 December
2026, commit `b813e679`): 500 leanSPHINCS signatures aggregated in 0.723 s on an Apple M4 Max, with a 282.9 KiB
proof. On 23 November 2026 the README gave
0.722 s and 285.6 KiB.

The scheme is young, and its history is short:

| leanVM commit | Date | Signature | Verification | Lifetime | Structure |
|---|---|---|---|---|---|
| `990b935` | 2026-10-29 | 4,276 B | 267 permutations | "up to 1.3B signatures" | one Merkle tree of one-time keys, each signing a few-time key that is "not FORS but a two-level forest of small WOTS keys" |
| `1753fde3` (#655) | 2026-11-04 | 7,740 B | 492 permutations | 2^30 | FORS and a three-layer hypertree |
| `5e3ade21` (#662) | 2026-11-08 | 7,740 B | 515 permutations | 2^30 | "closer to FIPS205": the present structure |

Since 5 December 2026 leanSPHINCS is in the draft text of EIP-8141, the frame-transaction proposal. On that day EIPs
pull request #12714 was merged. It replaced the EIP's list of signature schemes with proof frames and protocol
verifiers, and one verifier is `LEANSPHINCS_VERIFIER` at `address(0x81a3)`: it takes a 7,740-byte signature and
costs 13,200 gas. The EIP explains the price: "Verification takes a constant 515 Keccak-f[1600] permutations,
whatever the message and signature. The gas cost charges each 136-byte permutation 25.5 gas ... and rounds the
resulting 13,132.5 gas up to 13,200." The earlier route was pull request #12616 of 4 November 2026, which proposed
leanSPHINCS as scheme `0x3` at 12,600 gas, from the 492 permutations of the specification of that day. It is still
open on 7 December 2026, but it targets the list that the EIP no longer has. Another pull request (#12644, open on
2 December 2026) would raise the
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
>   In the draft text of EIP-8141 since 5 December 2026, as `LEANSPHINCS_VERIFIER` (13,200 gas).

**Size against limit.** Table 26.7 puts the published parameter sets side by side, stateless and stateful, ordered by
their signature limit. "Limit" is the number of signatures per key: for a stateless set the signature limit of
Section 26.10.8, for a stateful set the number of leaves, 2^h. "Signature" is the size in bytes, derived in the
section that describes the scheme (26.5.3 and Table 26.6 for the RFC sets, 26.8.4 for leanXMSS, 26.10.6 for SLH-DSA,
this section for the others). Blockstream candidate 2 has the hypertree of candidate 1 (h = 45, d = 5) with k = 8
FORS trees of height a = 16 (Blockstream report).

Table 26.7 - Signature size against the signature limit, published parameter sets only (status on 2 December 2026;
the leanXMSS, leanSPHINCS and Bonsai rows on 7 December 2026).

| Limit | Scheme | Kind | Signature | Status | Source |
|---|---|---|---|---|---|
| 2^64 | SLH-DSA-128s / 128f | stateless | 7,856 / 17,088 B | standard | FIPS 205 |
| 2^64 | SPHINCS+C, 128-bit | stateless | 6,304 B | paper (preprint) | ePrint 2022/778 |
| 2^60 | XMSSMT-SHA2_60/3_256 | stateful | 8,392 B | standard | RFC 8391; SP 800-208 |
| 2^50 (analysis point) | SPHINCS-256 | stateless | 41,000 B | paper (2015), superseded | SPHINCS paper |
| 2^40 | SHRINCS stateless set (Blockstream candidate 1) | stateless | 5,776 B + 1 indicator byte | proposal | SHRINCS draft; Blockstream report |
| 2^40 | Blockstream candidate 2 | stateless | 5,712 B | proposal | Blockstream report |
| 2^40 | Kudinov-Nick | stateless | 4,036 B | paper (preprint) | ePrint 2025/2203 |
| 2^32 | leanXMSS (one tree; the signer chooses the leaves) | stateful | 1,556 B | specified (draft, not final) | leanVM `doc/lean_xmss` at `2af6d8f4` |
| 2^32 | leanXMSS, two layers (draft of November 2026) | stateful | 2,404 B | replaced on 2026-12-05 | leanVM history |
| 2^30 | leanSPHINCS | stateless | 7,740 B | specified (draft); in EIP-8141 since 2026-12-05 | leanVM `doc/lean_sphincs` |
| about 2^30.3 | leanSPHINCS at `990b935` | stateless | 4,276 B | abandoned (replaced on 2026-11-04) | leanVM history |
| 2^30 | Kudinov-Nick | stateless | 3,440 B | paper (preprint) | ePrint 2025/2203 |
| about 2^28.8 (custody key), 2^21.5 (regular key) | Bonsai, 160-bit hashes | stateless | 7,812 B | proposal for Zcash; no independent review | Bonsai README |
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
itself. A warning for anyone who compares rows: the RFC sets use 32-byte hash values, Bonsai uses 20-byte values,
and the SLH-DSA-128 sets, leanXMSS and leanSPHINCS use 16-byte values. At low limits state still buys a smaller
signature (1,776 bytes for LMS
at 2^20, with 32-byte values, against 3,128 bytes for the best stateless proposal); at high limits a stateful
multi-tree set needs several layers of one-time signatures too, and the advantage shrinks.

### 26.11.3 Pitfalls an engineer must know

**Fault attacks on the signer.** A **fault attack** disturbs the signer's hardware while it computes, for example
with a short drop of the supply voltage, so that it produces a wrong result. Section 26.10.4 showed that the WOTS+
keys of the hypertree are safe only because each of them always signs the same root. A fault breaks this. If a
fault corrupts the computation of a lower tree while the signer is signing, the WOTS+ key above it signs a wrong
root: a second message for a one-time key. The attack runs in five steps:

1. Mallory has access to Alice's signing device, for example a hardware wallet, and asks it to sign a message M.
2. While the device rebuilds one tree of the hypertree, Mallory drops the supply voltage for a moment. The root of
   that tree comes out wrong, and the WOTS+ key above it signs the wrong root.
3. She asks for a signature on M again, without a fault. With deterministic signing the device goes through the same
   trees and the same WOTS+ key, which now signs the correct root. Mallory holds two signatures of one one-time key
   on two different values.
4. As in Section 26.5.5, she knows every chain of that key at the lower of the two revealed positions and can walk
   forward. She builds trees of her own one-time keys until one has a root whose digits she can reach. This search
   is the computational cost of the attack.
5. She grafts her tree under Alice's key: with her own one-time keys she signs any message, and the signature
   verifies under Alice's public key.

"Grafting Trees" (Castelnovi, Martinelli, Prest; ePrint 2018/102, PQCrypto
2018) is "the first fault attack against the framework underlying SPHINCS, Gravity-SPHINCS and SPHINCS+". It "allows to
forge any message signature at the cost of a single faulted message", and "the faulted signatures remain valid, which
renders our attack both stealthy and practical": Mallory grafts a subtree of her own under the doubly used key. Genêt,
Kannwischer, Pelletier and McLauchlan (ePrint 2018/674) did it with "a simple voltage glitch injection" on an Arduino
Due board and built "a universal forgery within seconds". The same paper notes that the attack "also applies to stateful
schemes", where "caching one-time signatures can entirely prevent the attack", while protecting stateless schemes "is
more challenging". The reason: a stateful multi-tree signer can sign each tree root once and store that signature,
as SP 800-208 requires (its footnote 9), so steps 2 and 3 never meet a second computation of the same root. For a
stateless signer, whose messages may land in any of its trees, the paper says that the countermeasure "does not apply
as efficiently". Deterministic signing helps the attacker, because it makes the signer recompute exactly the same tree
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
In steps: Mallory applies Antonov's technique to a WOTS+ public key of Alice's hypertree and gets "a new one-time
key that can sign a very limited set of hash values"; she places that key into a slightly changed hypertree; and
from it she signs messages of her choice, "yielding signatures that appear valid". All this costs about 2^40 times
less work than the parameter sets claimed.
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
that forgeries become feasible if a WOTS+ key is used twice. The usual sequence of events:

1. Alice's signing server holds an XMSS or LMS key and its counter. It crashes, and the operator restores the key
   file from a backup of yesterday. The counter is now q, a leaf that already signed a message M1 after the backup.
2. The server signs a new message M2 with leaf q. Both signatures are public.
3. Mallory compares them. For every chain of the one-time key of leaf q she now knows the lower of the two revealed
   positions, and she can hash forward from it (Section 26.3.4).
4. She hashes candidate messages until one has digits, checksum digits included, that are all at or above those
   positions.
5. She completes its one-time signature by walking the chains forward, and copies the index q and the path of leaf q
   from either signature. Bob accepts the forgery under Alice's public key.

In the toy of Section 26.5.5 step 4 took 64 tries; with a full 256-bit digest the experiment bounds the chance at
about 2^-40.5 per try for its seed, within reach of dedicated hardware. Table 26.1 shows the same event for a
synchronized key: the broken leaf lets anyone who saw both signatures sign further messages at that leaf.
RFC 8554 (Section 9.2) adds an operational warning, with the same end and a different start: the server writes q + 1
to its key file, the operating system or the disk keeps the write in a cache, the signature leaves the device, and
then the power fails. After the restart the file still says q, and step 2 follows. So the write must be forced to
storage before the signature leaves the device.

> **Common mistake.** "A stateless key needs no care: it has no state and no limit." It has a limit, and the limit
> can be reached for the reduced sets (2^24 for SP 800-230, 2^30 for leanSPHINCS). Past it, security falls; for
> leanSPHINCS it falls by about 20 bits per doubling. A high-volume signer must count its signatures and change keys
> in time. EIP-8141 has said so for leanSPHINCS since 5 December 2026: "The protocol does not count signatures: a
> high-volume signer ... must count its own and move to a new key before reaching the limit". And a stateless signer
> that can be glitched can lose its key with one faulty signature.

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
| leanXMSS (stateful, Keccak) | 32 B | 1,556 B; verify 100 Keccak-f | no | leanXMSS draft of 5 December 2026 |
| leanSig `PROD_CONFIG` (stateful, Poseidon1) | 52 B | 2,536 B | no | leanSpec |
| leanSPHINCS (stateless, Keccak, 2^30 signatures) | 32 B | 7,740 B; verify 515 Keccak-f | no | leanVM `doc/lean_sphincs` |
| SLH-DSA-128s (stateless, 2^64 signatures) | 32 B | 7,856 B | no | FIPS 205, Table 2 |
| SLH-DSA-128-24 (stateless, 2^24 signatures) | 32 B | 3,856 B | no | SP 800-230 ipd (draft) |
| ML-DSA-44 (lattice) | 1,312 B | 2,420 B | no | FIPS 204 (checked by the experiment) |
| Falcon-512 (lattice) | 897 B (with the header byte) | 666 B | no; 74.07 KB proof for 10,000 with LaBRADOR | Falcon specification; ethresear.ch 22282 |

How to read the table. "Native aggregation" means that many signatures can be added into one short signature by
arithmetic, as BLS points are added (Chapter 21); every "no" means that many signatures become one object only
through a proof that they verify (Section 26.13 and Chapter 27). "Keccak-f" counts Keccak permutations, as in Section
26.8.4. The hash-based sizes are derived in this chapter: leanXMSS in Section 26.8.4 (4 + 16 + 1,024 + 512),
leanSig in Section 26.8.1 (12 + 1,024 + 28 + 1,472), leanSPHINCS in Section 26.11.2, SLH-DSA-128s in Section 26.10.6
and the 2^24 set in Section 26.11.2. The lattice sizes are quoted from their standards and are not derived here.
LaBRADOR is a lattice-based proof system; the forum post ethresear.ch 22282 measured how it aggregates Falcon
signatures into one proof.

Two facts in the table surprise many readers. First, a lattice signature is not small by nature. The ML-DSA-44
signature is about 1.6 times the leanXMSS signature (2,420 / 1,556 = 1.56), and its public key is 1,312 bytes
against 32. Until 5 December 2026 the two signatures had almost the same size, 2,420 and 2,404 bytes. Second,
Falcon's signature is about 2.3 times smaller than leanXMSS's (1,556 / 666 = 2.34).

> **Design decision: stateful hash-based signatures for validators**
>
> - **The question.** Which signature family replaces BLS in consensus? The direction was set in 2025 (ePrint
>   2025/055), reaffirmed in the registry post and EIP-8292 (June 2026), and stated again when EIP-8530 was
>   discussed in December 2026.
> - **The options.** (a) Stateful hash-based (XMSS family; the leaf comes from the slot or from a counter).
>   (b) Stateless hash-based (SPHINCS+/SLH-DSA, leanSPHINCS). (c) Lattices (ML-DSA, or Falcon with LaBRADOR
>   aggregation).
> - **The choice and the reason.** (a). Hash-based signatures "stand out due to their conceptual simplicity, ease of
>   implementation, and reliance on highly conservative ... assumptions", while for lattices "selecting secure
>   parameters ... is highly complex, and their security proofs often rely on techniques with uncertain implications
>   in a post-quantum setting" (registry post). The folding post (ethresear.ch 23639) adds that improving attacks on
>   lattice parameters "introduce an element of long-term risk". Against (b): SPHINCS+ "requires roughly 10x more
>   hashes at verification" (registry post); in Keccak permutations, 515 against 100, and 7,740 bytes against 1,556.
>   An author of EIP-8530 gave the same two reasons on its forum thread on 4 December 2026: "We will not use a
>   lattice-based signature scheme in the consensus layer", and "leanSPHINCS aggregates (with STARK proofs) were
>   slower to produce & larger than leanXMSS. Dealing with a stateful signature scheme will be manageable."
>   Keys live in the beacon state: 786,795 keys × 32 bytes = 25.2 MB, against 1.03 GB for ML-DSA-44 keys.
> - **If we had chosen differently.** With (b), no validator could ever break its key by equivocating, and key
>   management would be as simple as with BLS; but raw gossip would be about 5 times larger (7,740 / 1,556) and
>   every aggregation proof about 5.2 times more expensive in hashing (515 / 100). Even the draft 2^24 set, 3,856
>   bytes, is 2.5 times leanXMSS, and
>   its signing costs about 1.45 billion hash calls without a cached tree (Section 26.11.2). The stateless sets also
>   carry a cost that a validator does not need: a validator signs about 82,000 attestations per year and can count
>   them, so the headroom of 2^30 or 2^64 random signatures buys it nothing. With Falcon, raw signatures would be
>   2.3 times smaller, and
>   LaBRADOR aggregates 10,000 signatures into 74.07 KB, about a third of a leanVM proof; but verifying that proof took
>   2.65 s on one thread in May 2025, which the authors called "the biggest obstacle", and the assumptions are
>   younger. The forum post ethresear.ch 26003 records the counter-argument: "the broader internet is converging on
>   lattices, Ethereum on hashes", every TLS connection that uses ML-KEM already trusts lattices, and the experts it
>   quotes regard state management as the main risk of (a). The leaf counter of December 2026 makes that risk larger
>   than it was with leaf = slot (Section 26.6.4).
> - **Status.** Chosen direction: Specified in leanSpec and in the beacon-chain drafts (EIP-8530, created on
>   3 December 2026); Devnet in lean consensus. The Ethereum Foundation's post "PQAI #0" (23 November 2026) states
>   the direction: "we are advocating for hash-based cryptography to replace elliptic curves". A
>   lead researcher of the project wrote in the registry discussion that "even the signature scheme itself is not
>   100% confirmed because if someone comes up with a magical PQ signature scheme with much better aggregation
>   properties, this is certainly something we have to consider".
>   Transactions take the stateless road (leanSPHINCS, in the draft text of EIP-8141 since 5 December 2026, with
>   in-mempool aggregation in EIP-8288), because users have no slot clock (Chapter 39).

## 26.13 What the sizes mean for the network

A signature scheme is a network decision. Let us put the 1,556 bytes on the wire.

**One signature.** A leanXMSS signature does not fit into the 1,280 bytes that every IPv6 path must carry, and it
does not fit into the 1,500 bytes of an Ethernet packet either. A signature of 1,200 bytes would be below both
limits, and for this reason the call of 4 December 2026 asked for the numbers of such a set (Section 26.9.3). So a
vote with a leanXMSS signature travels in at least two packets of 1,280 bytes (1,556 / 1,280 = 1.2), before any
header and before the rest of the attestation. When
the home node in Lisbon sends one attestation to its 8 mesh peers, it uploads
8 × 1,556 = 12,448 bytes of signature, about 5.0 ms at 20 Mbit/s (2.5 MB/s). One message is cheap.

**One slot.** On the beacon chain, with about 786,795 validators and one attestation per validator per epoch of 32
slots, about 786,795 / 32 = 24,587, roughly 24,600, attestations are produced per slot (Chapter 1). Their signatures
alone:

```text
BLS today:  24,600 × 96 B    =  2.36 MB per slot (before aggregation)
leanXMSS:   24,600 × 1,556 B = 38.3  MB per slot
leanSig:    24,600 × 2,536 B = 62.4  MB per slot
```

For leanXMSS that is 16 times more than today before anything is aggregated (1,556 / 96 = 16.2), and the total must
reach aggregators within a few seconds. Counted in packets, a BLS vote fits into one, and a leanXMSS vote needs two:
at least 24,600 × 2 = 49,200 packets per slot instead of 24,600. No single node receives all of them: votes travel in
subnets to aggregators. With the two-layer draft of November 2026 the line was
24,600 × 2,404 B = 59.1 MB, 25 times more than today. Chapter 28 follows these bytes through subnets and
aggregators.

**Stateless signatures on the wire.** A leanSPHINCS signature (7,740 bytes) or an SLH-DSA-128s signature (7,856
bytes) fills more than six packets of 1,280 bytes (7,740 / 1,280 = 6.05), so it travels in at least seven; the
draft 2^24 set (3,856 bytes) fills a little more than three (3,856 / 1,280 = 3.01), so at least four.
If validators signed with leanSPHINCS, the signatures of one slot would be 24,600 × 7,740 B = 190.4 MB instead of
38.3 MB, and the home node's upload of one attestation to 8 peers would be 8 × 7,740 = 61,920 bytes, about 25 ms at
20 Mbit/s. Accounts sign far less often than validators; Chapter 39 does that arithmetic for the transaction pool.

**One aggregate.** The difference that hurts most is aggregation. The experiment compares 1,000 signers
(`python compare.py`, table 4; the BLS line is arithmetic and its time an estimate, the proof lines are quoted from
leanBench and from the leanVM README at commits `f9182f4f` of 23 November 2026 and `b813e679` of 7 December 2026).
The output is printed here with each
row split over two lines, and without its last column, which names the basis of each row:

```text
what is sent / checked                             bytes on the wire
   verification
--------------------------------------------  ----------------------
1000 toy XMSS sigs (h=10, w=4, one signer)                 2,468,000
   0.45 s measured (Python; keygen 0.9 s)
1000 leanSig gen-1 sigs, unaggregated                      2,536,000
   0.4-0.8 ms each in notes -> 0.4-0.8 s
1000 BLS sigs, aggregated                                        221
   ~2 pairings + key additions (~1 ms, estimate)
1000 leanSig gen-1, SNARK aggregate           229-231 KiB + bitfield
   proving 2.44-9.93 s; verify n/a in notes
1,400 leanXMSS gen-2 (Nov), leanVM aggregate    203.6 KiB + bitfield
   proving 0.702 s; verify 5.4 ms
1,300 leanXMSS gen-2 (Dec), leanVM aggregate    204.4 KiB + bitfield
   proving 0.382 s; verify 5.2 ms
500 leanSPHINCS, leanVM aggregate               282.9 KiB + bitfield
   proving 0.723 s; verify 6.2 ms
```

(The experiment calls the leanSpec instance "gen-1" and leanXMSS "gen-2"; "Nov" is the two-layer draft of November
2026 and "Dec" the one-tree draft of 5 December.) In each row the first line says what is sent and its size; the
second line says what it costs to check, and for a proof also to make it ("proving" is the time to build the proof,
"verify" the time to check it). The **bitfield** is a list of one bit per validator of the committee that says who
signed; for 1,000 validators it is 1,000 / 8 = 125 bytes. A BLS aggregate of 1,000 signatures is
96 bytes plus a 125-byte bitfield. A hash-based signature is a list of preimages and path nodes for one specific key;
there is no operation that adds two of them into one shorter object. EIP-8292 states it plainly: "there is no cheap
way to combine many signatures into one short object ... N signatures cost roughly N times as much." The way out is a
proof that the signatures verify: about 204-231 KiB for 1,000 to 1,400 validator signatures. For the one-tree
leanXMSS, 1,300 signatures are 1,300 × 1,556 = 2,022,800 bytes and the proof is 204.4 KiB, or 209,306 bytes: about
ten times less than sending them all, but about a thousand times more than a BLS aggregate, and paid for with up to
seconds of proving. The three leanVM rows are measurements on an Apple M4 Max, CPU only. Note what the change of
December did and did not do: the proof stayed at about 204 KiB, and the proving time fell from 0.702 s for 1,400
signatures to 0.382 s for 1,300. Before commit `f9182f4f` the README gave
209.4 KiB, 0.885 s and 4.5 ms for leanXMSS. The leanSPHINCS row shows the stateless case: 500 signatures of 7,740
bytes are 3,870,000 bytes unaggregated, and the proof is about 13 times smaller.

Per vote, the arithmetic is easy to repeat. A BLS aggregate costs 221 / 1,000 = 0.22 bytes per signer. The one-tree
leanXMSS proof costs 209,306 / 1,300 = 161 bytes per signer, about a tenth of the 1,556-byte signature. The
leanSPHINCS proof costs 282.9 × 1,024 / 500 = 289,690 / 500 = 579 bytes per signer, against 7,740 unaggregated.
These figures belong to the batch sizes measured here (1,300 and 500 signatures); Chapter 27 explains the proofs.

**Keys and records.** Hash-based public keys are small (32 bytes), which helps the beacon state and the registry.
But no post-quantum signature fits into a 300-byte Ethereum Node Record next to the other fields, so node identity
needs a different design (Chapter 38).

## 26.14 What changes in the post-quantum era

This chapter is itself part of the post-quantum era, so this section records the status of each piece and the open
questions as of 7 December 2026.

**Status.**

- Lamport and Winternitz: textbook constructions. XMSS and XMSS^MT are described in RFC 8391 and LMS and HSS in
  RFC 8554, both Informational documents of the IRTF; NIST SP 800-208 (October 2020) approves all four, and CNSA 2.0
  allows LMS and XMSS without their multi-tree forms (Section 26.11.1). None runs on Ethereum mainnet.
- SLH-DSA (SPHINCS+ 3.1 with small changes): **standard**, FIPS 205, published and effective on 13 August 2024;
  shipped in OpenSSL 3.5.0 (April 2025). Not approved for national security systems under CNSA 2.0 (Sections 26.10
  and 26.11.1).
- The SLH-DSA sets limited to 2^24 signatures: **draft**, SP 800-230 initial public draft of 13 April 2026, still a
  draft on 2 December 2026 after 18 public comments (Section 26.11.2).
- leanSPHINCS (7,740-byte signature, 2^30 signatures per key): **Specified** as a draft in the leanVM repository
  (commit `3af32c76`) and, since 5 December 2026, in the draft text of EIP-8141 as `LEANSPHINCS_VERIFIER`, priced at
  13,200 gas from its 515 permutations (Section 26.11.2). A transaction-signature testnet ran an intermediate
  parameter set (Chapter 39, Section 39.8).
- Smaller stateless designs (SPHINCS+C, PORS+FP and its successors, the Kudinov-Nick sets): **Proposed** (papers).
  SHRINCS: **Proposed** (draft specification, no BIP number). BIP-360 now specifies an output type and no signature
  scheme (all in Section 26.11.2).
- leanSig with Poseidon over KoalaBear (52-byte key, 2,536-byte signature): **Specified** in leanSpec (last change
  to the specification 2026-09-02; repository archived on 29 November 2026 in favour of EthLib); **Devnet** on
  pq-devnet-1 to pq-devnet-5 (November 2025 to July 2026) with successive parameter sets (Section 26.8.1).
- The leanVM devnet XMSS of about 1.17 KiB: **Devnet** (2026); parameters not published in a specification read for
  this book (Section 26.8.3).
- leanXMSS with Keccak-256 (32-byte key, 1,556-byte signature, one tree of height 32): **Specified** as a draft in
  the leanVM repository since 5 December 2026, and used since 7 December 2026 by the beacon-chain drafts in the `pq`
  branch of consensus-specs (PQ-Gasper, now also written as EIP-8530; Chapter 31). The parameters are not final: the
  call of 4 December 2026 asked for the final scheme within about a week. The two-layer draft of November 2026
  (2,404-byte signature) is replaced (Sections 26.8.4 and 26.9.3).
- The choice of the leaf on the beacon chain: a counter in the validator client, **Specified** in the `pq` branch
  since 5 December 2026. Lean consensus keeps leaf = slot (Section 26.6).
- Key registration: EIP-8483 (beacon-chain registration, draft) and the registry design of ethresear.ch 25040
  (**Proposed**); the pq.ethereum.org roadmap of June 2026 placed the registry at fork I* and post-quantum attestations
  at L* (placeholder names of future forks, Chapters 1 and 25; Section 26.7.5).
- Keystore with state: EIP-8310 (**Specified**, draft, June 2026). Seed derivation and the keystore file for
  validators and builders: ERC-8517 and ERC-8519 (**Specified**, drafts, November 2026) (Sections 26.7.1 and 26.7.2).

**Open questions.**

1. Which parameters ship. The one-tree leanXMSS is "not the definitive parameter set", a set of about 1,200 bytes
   may join it, and the archived leanSpec describes leanSig with another hash, another field and other sizes
   (Sections 26.8 and 26.9.3).
2. Whether a sub-MTU parameter set, one whose signature fits into one packet, is safe enough, and how conservative
   the parameters must be (Section 26.9.3).
3. Hash agility in the registry: one hash per key or several keys per validator (Section 26.9.2).
4. Revocation of a compromised key before its leaves run out (Section 26.7.3).
5. Tooling for state: a format in which the leaf record moves between clients, recovery after a lost record, and
   migration of slashing-protection records (Section 26.7.1).
6. Distributed validators. Obol's analysis of 7 December 2026 finds that threshold signing works without changes
   to verifiers, and that key generation needs a multi-party computation for every one-time key. The `pq` branch
   now gives distributed validators leaves of their own choice and pruned keys. Two requests stay open: a cheap
   way to move to a new key, and leaf-protection rules that fit threshold signers (Section 26.7.2).
7. Whether the whole family survives a better idea: the lead researchers say so openly (Section 26.12, the status of
   the decision box).
8. For the stateless side: the leanSPHINCS lifetime (2^24 or 2^30, Chapter 39), whether SP 800-230 becomes final and
   in which shape, whether forced pruning replaces FORS in a future standard, and how a deterministic signer is
   protected against faults (Sections 26.11.2 and 26.11.3).

Transactions use a different scheme for a different reason: users have no slot clock, so the execution layer is
moving towards the stateless leanSPHINCS, with signatures aggregated in the mempool (EIP-8288). Chapter 39 treats
that choice and its effect on the transaction pool.

We return to the opening question. Can a signature trust only a hash? Yes: Lamport showed how (Section 26.2),
Winternitz chains and target sums made it compact (Sections 26.3 and 26.4), and a Merkle tree turned one-time keys
into a 32-byte long-term key (Section 26.5). The tree brought state, and there are two answers to it. For
validators, Ethereum keeps the state and makes it manageable. Lean consensus ties each one-time key to a slot, so
that the state problem becomes the double-vote rule that the protocol already enforces (Section 26.6). The
beacon-chain draft gave this up in December 2026 for a counter in the validator client: keys become cheaper to build
and to share, and the old duty returns never to lose a number (Section 26.6.4). For signers without a clock or a
safe counter, the stateless road puts a few-time key under each leaf, chooses the leaf with the hash of the message,
and builds a tree of trees from one seed (Section 26.10), at the price of about five times the bytes (7,740 / 1,556,
Section 26.12). What remains on both roads is size, and the absence of any algebra to add signatures together
(Section 26.13). Thousands of 1.6 KB leanXMSS signatures per slot cannot each reach every node. The next chapter
shows how they become one proof.

## Summary

- A hash-based signature reveals preimages of a hash function, and the verifier recomputes hashes; its security rests
  only on the hash, which a quantum computer weakens (Grover) but does not break (Shor; Section 26.1).
- Lamport signs one bit per 32-byte secret (8,192 bytes per signature); Winternitz hash chains sign several bits per
  chain and need a checksum against forward-walking forgeries (67 chains, 2,144 bytes for base 16); target-sum
  encodings replace the checksum, because codewords with one fixed digit sum never dominate each other, and they make
  the verifier's cost constant and, with T above the mean, smaller (Sections 26.2 to 26.4).
- An XMSS signature is a leaf index, one one-time signature and an authentication path of h hashes (RFC 8391 adds an
  n-byte randomness, so XMSS-SHA2_10_256 is 2,500 bytes); a 2^32-leaf tree costs only 32 path hashes more than a
  one-time signature, and the public key stays a root plus a public parameter (Sections 26.5.2 and 26.5.3). The
  private key is one secret seed from which every one-time key is computed when it is needed; the signer stores the
  seed, the counter and, if it wants, a cache of public tree nodes (Section 26.5.2). The price is key generation:
  about 2^39.9 Keccak permutations for a full leanXMSS key, which a pruned key avoids (Section 26.7.4).
- Every leaf may sign only one message. Lean consensus ties the leaf to the slot, so leaf reuse becomes the same
  event as a slashable double vote. The beacon-chain draft has used a leaf counter in the validator client since
  5 December 2026, because fixed leaves made keys expensive to build, and its verifier accepts any leaf. In both
  models the signer's record is state, and restored backups and redundant signers break keys, not only cause
  slashings (Sections 26.5.5 to 26.7).
- leanSpec's leanSig has a 52-byte key and a 2,536-byte signature (1,024 path + 28 randomiser + 1,472 chain values +
  12 offset bytes). leanXMSS has a 32-byte key and, since 5 December 2026, a 1,556-byte signature
  (4 + 16 + 1,024 + 512) that verifies with 100 Keccak permutations: one tree of height 32 replaced two layers of
  height 16 (2,404 bytes, 186 permutations) to make aggregation faster. EIP-8292's "about 1.17 KiB" belongs to a
  third, devnet instance, and no parameter set is final (Section 26.8).
- The hash inside the signature moved from Poseidon2 to Poseidon1 to Keccak-256 because the cost of proving the hash
  in the aggregation proof, and the cryptanalysis of algebraic hashes, both changed in 2026 (Section 26.9).
- A stateless signer cannot pick random leaves of a tree of one-time keys, because by the birthday bound a leaf repeats
  after about 2^(h/2) signatures; SPHINCS and its successors put a few-time FORS key under each leaf, choose the FORS
  key with a hash of the message and a randomiser R, and certify 2^63 or more FORS keys with a hypertree whose every
  secret derives from one seed (Sections 26.10.2 to 26.10.5).
- SLH-DSA-128s (FIPS 205, 13 August 2024) is 16 + 2,912 + 4,928 = 7,856 bytes with a 32-byte public key; it signs
  with about 2.19 million hash calls and verifies with at most 3,929; it keeps its security up to 2^64 signatures
  and loses it smoothly beyond (Sections 26.10.6 to 26.10.8); the draft SP 800-230 sets halve the size at 2^24
  signatures (3,856 bytes) at the price of about 1.45 billion hash calls per signature without a cached tree
  (Section 26.11.2).
- The stateful standards XMSS and LMS are Informational RFCs approved by NIST SP 800-208 for narrow uses such as
  firmware (Section 26.11.1); leanSPHINCS, Ethereum's account signature, is FORS under a three-layer hypertree of
  WOTS+C keys (7,740 bytes, 515 Keccak permutations, 2^30 signatures; Section 26.11.2); a single faulty signature
  can break a stateless key (Section 26.11.3).
- Ethereum chose stateful hash-based signatures for validators over stateless ones (about 5 times larger, about 5.2
  times more verification hashing) and over lattices (younger assumptions, large public keys, slow lattice
  aggregation), at the price of state management and no native aggregation (Sections 26.12 and 26.13).

## Check yourself

1. Compute the size of a Winternitz signature with checksum for a 256-bit digest, base 4 and 32-byte chain values.
2. Why does a target-sum encoding need no checksum? Give the argument in two sentences.
3. In leanXMSS (64 chains of 4 positions, T = 133), raising T to 143 would change what for the signer and what for
   the verifier?
4. Derive the 2,536 bytes of the leanSpec signature and the 52 bytes of its public key.
5. A design document computes attestation bandwidth with 2,536-byte signatures and registry size with 32-byte keys.
   What is wrong?
6. A validator client crashes after releasing its attestation for target epoch E but before writing the record.
   On restart it has a different head and is about to attest again for epoch E. What happens with BLS, and what with
   leanXMSS?
7. Why can a leaf index tied to the slot not serve both the attestation and the block of a proposer, and what are
   the three ways in which Ethereum's drafts have solved this?
8. A beacon-chain validator attests once per epoch of 384 s and takes one leaf per signature from a counter. How
   many leaves does it need for three years, and what does a pruned leanXMSS key of 2^18 leaves cost to generate?
9. Why is the verification cost of a signature more important for Ethereum than for a typical Internet protocol?
10. The two-layer leanXMSS of November 2026 generated a key in seconds. Why did the call of 4 December 2026 still
    choose one tree of height 32, and what did it give up?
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
17. Alice has an XMSS-style key with 2^32 leaves. What exactly is her private key, where does the private key of
    one-time key number i come from, and what must she store besides the private key?
18. A signer uses a tree of height h = 30 with the experiment's Winternitz keys (1,073 hash calls per one-time key).
    How much work is key generation, are the one-time public keys stored, and what does the signer keep and compute
    if it keeps the nodes from level 15 up?

### Answers

1. 128 message digits; the largest checksum 128 × 3 = 384 needs 5 base-4 digits; 133 chains × 32 bytes = 4,256 bytes.
2. Walking any chain forward raises that digit, so any digit vector reachable from a valid signature has a sum larger
   than T. All valid codewords have sum exactly T, so none is reachable from another.
3. The probability of a codeword falls (143 is further above the mean of 96), so the signer needs more trials:
   about 2^25.3 instead of 2^17.1 by the experiment's convolution. The verifier walks 3 × 64 - 143 = 49 chain steps
   instead of 59.
4. Path 32 × 8 field elements × 4 bytes = 1,024; randomiser 7 × 4 = 28; chain values 46 × 8 × 4 = 1,472; three SSZ
   offsets 12; total 2,536. Public key: root 8 × 4 = 32 plus parameter 5 × 4 = 20, total 52.
5. It mixes the leanSpec instance (Poseidon1, 52-byte key, 2,536-byte signature) with the leanXMSS instance (Keccak,
   32-byte key, 1,556-byte signature since 5 December 2026 and 2,404 bytes before). All numbers must come from one
   instance at one date.
6. With BLS: two different attestations for epoch E, a slashable double vote; the key stays secure. With leanXMSS: the
   same slashing, and a broken leaf. With leaf = slot, both attestations use the leaf of epoch E. With a leaf
   counter, the lost record is the counter, so the client takes the same leaf again. Anyone holding both signatures
   may forge further signatures at that leaf. EIP-8310 forbids releasing a signature before the record is durably
   stored.
7. Attestations and blocks are separate messages, aggregated separately, so they need separate one-time keys. leanSpec
   gives each validator two keys (attestation and proposal). PQ-Gasper gave one key and split its leaves by type in
   November 2026, with 8 leaves per slot and offsets per message type. Since 5 December 2026 it gives one key and a
   counter, and every message takes the next unused leaf.
8. 31,557,600 / 384 = 82,181 leaves per year, so 246,543 for three years, a little less than 2^18 = 262,144. A
   pruned key costs about 233 permutations per leaf: 233 × 262,144 = 61,079,552, against 233 × 2^32 + 1, about
   10^12, for a full key.
9. Ethereum verifies thousands of signatures per slot inside an aggregation proof, where every hash call is
   re-executed by the prover; verification cost becomes proving time, and proving time is on the critical path of
   the slot.
10. The aggregation proof pays for every hash of every verification. One tree verifies with 100 Keccak permutations
    instead of 186 and is 1,556 bytes instead of 2,404; the author of leanVM expected aggregation to be "almost 2x
    faster". The call gave up key generation in seconds (a full key now costs 233 × 2^32 + 1 permutations before it
    can be registered, against 13,893,631 for the first tree of the November design), bottom trees built when they
    are first used, and the easier key generation of distributed validators. A pruned key and the signer's cache of
    the upper levels win back part of this.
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
17. Her private key is one secret seed (32 bytes in leanXMSS, Section 26.7.5). Chain start j of one-time key i is
    PRF(seed, i, j), computed when it is needed and thrown away after signing (Section 26.5.2). Besides the seed she
    must store the state, the next unused leaf index, which must never go back (Section 26.5.5). She may also keep
    public tree nodes to sign faster; they are not secret. Real schemes add small items: RFC 8391 keeps a second
    secret for the randomness r and a public SEED (Section 26.11.1).
18. Key generation computes every one-time key once: 2^30 × 1,073 = 1,152,124,977,152 hash calls, plus about one
    billion for the inner nodes, 4 to 13 days on one core at 0.3 to 1 µs per call. The one-time public keys are not
    stored: each is hashed into its leaf and thrown away, and it can be computed again from the seed and its number
    (2^30 of them would be 2,144 GiB). With the nodes from level 15 up (2^16 - 1 hashes, about 2 MiB) and the current
    block of 2^15 leaves, a path is 15 siblings from the block and 15 from the upper part. A new block costs
    32,768 × 1,073 = 35,160,064 hash calls, once per 32,768 signatures (Section 26.5.2).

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
- **Codeword** - a digit vector that satisfies the encoding's rule (for leanXMSS: 64 digits of base 4 with sum 133).
- **Randomiser (rho)** - the value the signer varies until the message hash is a codeword; it travels in the signature.
- **Grinding** - repeated hashing with different randomisers until a condition is met.
- **Merkle tree** - a binary tree of hashes in which each node is the hash of its two children; the root commits to
  all leaves.
- **Authentication path** - the sibling hashes that link one leaf to the Merkle root.
- **N(l, i)** - in this chapter, the node of a Merkle tree at level l (leaves are level 0) and position i from the
  left, starting at 0; N(h, 0) is the root of a tree of height h.
- **Secret seed** - the one stored secret of a hash-based private key; every one-time private key is computed from
  it with a pseudorandom function.
- **Pseudorandom function (PRF)** - a hash with a secret key as one input; without the key, its outputs cannot be
  told from random values or computed from each other.
- **XMSS (eXtended Merkle Signature Scheme)** - a many-time signature made of a Merkle tree whose leaves are OTS
  public keys; described in RFC 8391 (an Informational RFC of the IRTF) and approved by NIST in SP 800-208.
- **Generalised XMSS** - XMSS over an arbitrary incomparable encoding and tweakable hash, the framework behind leanSig.
- **Tweakable hash** - a hash that also takes a public parameter and a position-dependent tweak (address), so that
  every call in the scheme is domain-separated.
- **Public parameter** - the per-key value fed into every tweakable hash call; part of the public key.
- **Stateful signature** - a scheme in which the signer must remember which one-time keys it has used.
- **Synchronized signature** - a stateful signature in which each signature is bound to a position on a clock known to
  both signer and verifier, such as the slot; the model of leanSig and lean consensus.
- **Leaf index** - the number of the one-time key used for a signature; in lean consensus derived from the slot, in
  the beacon-chain draft chosen by the signer since 5 December 2026, for example with a counter.
- **Leaf counter** - the signer's record of the next unused leaf of a stateful key; it must be stored durably
  before a signature is released, and it must never go back.
- **Synchronized mode** - in EIP-8310, the way of choosing leaves in which the leaf index is a function of the
  consensus position and the slashing-protection database guards the key.
- **Counter mode** - in EIP-8310, the way of choosing leaves with a free-running counter that is not bound to a
  consensus position and is kept in a dedicated durable store.
- **Lifetime** - the number of leaves of a key (2^32 in leanSig and leanXMSS).
- **Activation window** - the range of leaves for which a validator actually prepares its key.
- **Pruned key** - a leanXMSS key built over a range of leaf indices only; subtrees outside the range are replaced
  by surrogate nodes, and verification is unchanged.
- **Surrogate node** - in a pruned key, a hash of the seed that stands in place of a subtree which was not built
  and which nobody can open.
- **Field element** - a number from 0 to P - 1 that is used in arithmetic modulo a prime P; 4 bytes for the KoalaBear
  prime of leanSig.
- **Hypercube** - the set of all digit vectors that a one-time key can sign; a **layer** of it holds the vectors
  with one digit sum.
- **Top-bottom split** - the division of a 2^32-leaf tree into an upper part that the signer keeps and lower parts
  that it builds when needed, so that a signer needs memory only for O(√lifetime) nodes; in leanSig a top tree of
  height 16 over 2^16 bottom trees of height 16.
- **leanSig** - the Rust implementation of generalised XMSS for lean consensus, and by extension its KoalaBear/Poseidon
  parameter sets (2,536-byte signature in leanSpec).
- **leanXMSS** - the Keccak-256 instance of generalised XMSS specified in the leanVM repository, with a 32-byte key:
  since 5 December 2026 one tree of height 32 and a 1,556-byte signature, in November 2026 two layers of height 16
  and a 2,404-byte signature.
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
- **Address (ADRS)** - the value in every tweakable hash call that names the position of the call: 32 bytes in
  SLH-DSA (layer, tree, type and position), 16 bytes in leanXMSS (Section 26.5.4).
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

- leanXMSS specification draft, leanVM repository `doc/lean_xmss/main.tex` at commit `2af6d8f4` (5 December 2026;
  copy in `sources/raw/update-2026-12/leanxmss/leanXMSS_spec_2026-12-07.tex`): the one-tree scheme, the 1,556-byte
  layout, the 100-permutation cost, key generation, the signer's cache, pruned keys and the security theorem.
  https://github.com/leanEthereum/leanVM
- The same file in November 2026 (copy in `sources/raw/pq-signatures-aggregation/leanXMSS_spec_draft_2026-11.tex`):
  the two-layer draft with its 2,404-byte layout, its 186-permutation cost and the threshold sketch.
- leanSpec, `src/lean_spec/spec/crypto/xmss/constants.py` (commit 0b7d33ec, 2026-09-02): the leanSig production
  parameters and the signature-length formula. https://github.com/leanEthereum/leanSpec. The repository was archived
  on 29 November 2026 (commit `657c740`); its README points to EthLib, https://github.com/ethereum/EthLib
- consensus-specs branch `pq`, `specs/_features/pq/beacon-chain.md`, `validator.md` and `builder.md`, read at commit
  `67c1688` (7 December 2026): `XMSS_SIGNATURE_SIZE`, the leaf counter and the "Protection best practices" rules.
  Commits `9e6a7e4` and `0e087ac` (4 December) and `60f3e77` (5 December) removed the leaf layout; commit `b73c695`
  (26 November) is the state with the layout. https://github.com/ethereum/consensus-specs/tree/pq (and `pq-dc` for
  rounds: https://github.com/ethereum/consensus-specs/tree/pq-dc)
- EIP-8530, "Post-Quantum Consensus Signatures" (draft, created 2026-12-03): the main EIP of the `pq` branch; its
  text still describes fixed leaves. https://eips.ethereum.org/EIPS/eip-8530. Its discussion thread holds the
  statement of 4 December 2026 on leanSPHINCS and lattices:
  https://ethereum-magicians.org/t/eip-8530-post-quantum-consensus-signatures/30592
- EIP-8310, "Post-Quantum Keystore for Stateful Keys" (draft, 2026-06-19), in the EIPs repository
  (`EIPS/eip-8310.md`): state authority, synchronized mode and counter mode, commit-before-sign, reserved ranges.
- ERC-8517, "Post-Quantum Validator Seed Derivation", and ERC-8519, "Post-Quantum Validator and Builder Keystore"
  (drafts, November 2026), with their review threads on Ethereum Magicians (topics 30516 and 30525; copies in
  `sources/raw/update-2026-12/forums/`): the derivation path, and the missing format of the signing history.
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
- EIP-8141 in its draft text of 7 December 2026, after EIPs pull request #12714 was merged on 5 December (copy in
  `sources/raw/update-2026-12/ecosystem/eip-8141-2026-12-07.md`): `LEANSPHINCS_VERIFIER`, its gas price and the
  signature limit. https://eips.ethereum.org/EIPS/eip-8141 and https://github.com/ethereum/EIPs/pull/12714
- EIPs pull requests #12616 ("Update EIP-8141: add lean sphincs") and #12644 ("raise MAX_VERIFY_GAS to 300_000"),
  both open on 2 December 2026: the earlier gas pricing and EVM verifier measurements.
  https://github.com/ethereum/EIPs/pull/12616 and https://github.com/ethereum/EIPs/pull/12644
- Bonsai (`ZPQ-B2SB-160`), a stateless scheme proposed for Zcash: README of the repository and the project page,
  read on 7 December 2026: parameters, sizes, lifetimes, hypertree pruning. https://github.com/valargroup/bonsai and
  https://bonsai.zakura.com/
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
  benchmarks of commit `f9182f4f` (23 November 2026) and of commit `b813e679` (7 December 2026; copy in
  `sources/raw/update-2026-12/leanxmss/leanvm_README_benchmarks_2026-12-07.md`). https://github.com/leanEthereum/leanVM
- Obol, `pqdv`, "post-quantum distributed validators" (README at commit `ea41e3d7`, 7 December 2026): threshold
  signing with PRAWNS, key generation in a multi-party computation and its traffic, and what distributed validators
  ask of the protocol. These are statements of one company; this chapter did not check its numbers.
  https://github.com/ObolNetwork/pqdv. It cites ePrint 2026/2142 (PRAWNS, https://eprint.iacr.org/2026/2142) and
  ePrint 2026/2194 (Kondi, Kumar, https://eprint.iacr.org/2026/2194); neither paper was read for this chapter.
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
- Ethereum Foundation blog, "PQAI #0" (23 November 2026) and "PQAI #1" (24 November 2026): the case for hash-based
  signatures and the recommendation of Keccak-256. https://blog.ethereum.org/2026/11/23/pqai-0 and
  https://blog.ethereum.org/2026/11/24/pqai-1
- Kudinov, Nick, "Hash-Based Signatures for Bitcoin's Post-Quantum Future" (bitcoindev mailing list, 8 December
  2025): sizes at 2^20, 2^30 and 2^40 signatures and the open questions.
  https://gnusha.org/pi/bitcoindev/3e815d03-5e21-41ed-ba1a-4f9b2120a986n@googlegroups.com/raw
- "SHRINCS: 324-byte stateful post-quantum signatures with static backups" (Delving Bitcoin topic 2158, December 2025
  to November 2026): the design, board timings and the draft security analysis.
  https://delvingbitcoin.org/t/shrincs-324-byte-stateful-post-quantum-signatures-with-static-backups/2158

Discussions

- Eth R&D Discord `#post-quantum` (archive in `sources/discord/archive/post-quantum.md`): 2025-08-13/14 key storage
  and lifetime, 2025-08-19/20 signature encoding, 2025-08-21 leaf index and the second key.
- PQ consensus-layer breakout call #7 (4 December 2026), machine-made transcript in the `ethereum/pm` repository,
  `.github/ACDbot/artifacts/pqcl/2026-12-04_007/transcript_corrected.vtt`: the choice of one tree, the removal of
  the leaf check, the estimates of key generation and the request for final parameters.
  https://github.com/ethereum/pm
- The research notes for the changes of December 2026: `sources/notes/update-2026-12-leanxmss.md`,
  `sources/notes/update-2026-12-pq-spec.md` and `sources/notes/update-2026-12-forums.md`.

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

# Chapter 45. The hash functions in full: SHA-2, Keccak and SHA-3

> **In one paragraph.** Ethereum uses two hash functions almost everywhere: Keccak-256 on the execution
> layer and SHA-256 on the consensus layer. Chapter 2 treated them as black boxes, and Chapter 26 built post-quantum
> signatures on top of them. This chapter opens the boxes. It explains every bit operation of SHA-256 and SHA-512,
> every step of the Keccak-f[1600] permutation, the sponge and the padding rules of Keccak, SHA-3 and SHAKE, with
> worked examples computed by a small experiment. After it you can implement the functions from the text alone,
> compute their first rounds by hand, and say why each design choice was made and what it costs.

**You need:** Chapter 2 (Section 2.2), and for the Ethereum parts Chapters 3, 9 and 26.  **You will meet again:** the
places listed in Section 45.15; the costs return in Chapters 26 and 27; the exercises of Section 44.8 use
its experiment.

## 45.1 The problem: two functions everybody calls and few can rebuild

Every Ethereum client contains two hash functions. Keccak-256 names blocks, transactions and accounts on the execution
layer. SHA-256 builds every `hash_tree_root` on the consensus layer. Chapter 2 described both as fingerprints: a
function that maps any input to 32 bytes, such that nobody can find an input for a given output, and nobody can find
two inputs with the same output. That is enough to use them. It is not enough for four questions that a protocol
engineer meets sooner or later:

1. **Why do two libraries disagree?** A developer calls `sha3_256` from a standard library and gets a different
   digest from the one that Ethereum expects. The reason is one byte of padding (Section 45.11).
2. **What does a hash call cost?** Chapter 26 counts 126 Keccak permutations to verify one leanXMSS signature and 920
   for one leanSPHINCS signature (specified, under audit, 22 December 2026). Why permutations, and why does a
   1,642-byte input cost 13 of them, while a 64-byte input costs 1? With SHA-256 the same 64-byte input would cost 2
   calls (Section 45.14).
3. **Why is `SHA-256(secret || message)` a bad message authentication code** when `Keccak-256(secret || message)` is
   not? (Section 45.7.)
4. **How much safety is left?** How many of the 64 rounds of SHA-256, or of the 24 rounds of Keccak, has the best
   public attack broken, and what does a quantum computer change? (Section 45.13.)

The naive way to answer such questions is to read the standards: FIPS 180-4 for SHA-2 and FIPS 202 for SHA-3. They
are exact, and every number in this chapter can be checked against them. But they define, and they do not explain.
They do not say why SHA-256 adds its input back at the end of every block, why Keccak reads bytes in the opposite
order from SHA-256, or why the rotation offsets of Keccak are the numbers 1, 3, 6, 10, 15 and so on. This chapter
gives the definitions, the reasons where a source states them, and worked examples with real numbers.

We build in this order. Section 45.2 fixes the vocabulary: bits, words, byte order and the five operations from
which both families are made. Section 45.3 places the functions in their family tree and says what "broken" means.
Sections 45.4 to 45.8 explain the SHA-2 family: the Merkle-Damgård chain, SHA-256 bit by bit, its relatives, the
length-extension attack that the chain allows, and HMAC, the repair. Sections 45.9 to 45.12 explain the sponge and
Keccak with the same depth. Sections 45.13 to 45.15 treat security, cost and the places where Ethereum uses each
function, and Section 45.16 what changes in the post-quantum era.

```mermaid
flowchart TD
    V["<b>45.2 Vocabulary</b><br/>bits, words, byte order<br/>the five operations"]
    T["<b>45.3 Family tree</b><br/>MD5, SHA-1, SHA-2,<br/>SHA-3; what broken means"]
    MD["<b>45.4-45.6 SHA-2</b><br/>Merkle-Damgård chain<br/>SHA-256, SHA-512"]
    LE["<b>45.7-45.8</b><br/>length extension<br/>HMAC and HKDF"]
    SP["<b>45.9-45.12 Keccak</b><br/>the sponge<br/>Keccak-f[1600]<br/>padding, SHA-3, SHAKE"]
    S["<b>45.13-45.16</b><br/>security, cost,<br/>Ethereum's uses"]
    V --> T
    T --> MD
    T --> SP
    MD --> LE
    LE --> S
    SP --> S
```

Read the picture from the top. After the common vocabulary and the history, the chapter follows two branches, one
per family, and joins them again for security, cost and Ethereum's uses. The SHA-2 branch ends with the
length-extension attack and its repair. The Keccak branch does not need that repair, and Section 45.12 shows why.

Every worked example comes from the experiment in `experiments/hash-functions/`. It implements all the functions of
this chapter in standard Python, derives every constant from its definition, compares every function with Python's
`hashlib` on thousands of inputs, and prints each intermediate value. The code is a teaching tool: it is slow and
it makes no attempt to resist side-channel attacks.

> **Try it.** From `experiments/hash-functions/` (Python 3, standard library only): `python selftest.py` runs all
> checks in about 5 s. `python sha2.py` and `python keccak.py` print the traces quoted in this chapter;
> `python constants.py`, `python hmac_hkdf.py`, `python length_extension.py` and `python call_counts.py` print the
> other tables. Each script saves its output under `results/`.

## 45.2 The vocabulary: bits, words and the operations on them

Both families are built from a small set of operations on fixed-size groups of bits. A reader who knows these
operations exactly can follow every step that comes later. A reader who is unsure about one of them, usually the
byte order, will get wrong results and not know why. So we define each one, with an example.

### 45.2.1 Bits, bytes and words

A **bit** is a 0 or a 1. A **byte** is 8 bits. A **word** is a group of bits that the algorithm treats as one
number: 32 bits in SHA-224 and SHA-256, 64 bits in SHA-384, SHA-512 and Keccak-f[1600]. Keccak calls its words
**lanes**, and Section 45.10 explains why.

We write bytes and words in **hexadecimal** (hex): each hex digit stands for 4 bits, so a byte is two hex digits and
a 32-bit word is eight. The prefix `0x` marks a hex number when it could be read as decimal. The ASCII text "abc"
is the three bytes `61 62 63`.

Inside a word, bits are numbered from the right, starting at 0. Bit 0 is the **least significant bit**: it has the
value 2^0 = 1. Bit 31 of a 32-bit word is the **most significant bit**, with the value 2^31. The word `0x00000018`
has the value 24 = 16 + 8, so bits 3 and 4 are 1 and all others are 0.

A word is also a number. Both families use this double view on purpose: some steps treat the word as a row of bits
(XOR, AND, rotation), and others treat it as an integer (addition). The interplay of the two views is one of the
sources of their security (Section 45.2.5).

### 45.2.2 Byte order: big-endian and little-endian

A hash function receives bytes and computes with words, so it must say how four or eight bytes become one word.
There are two conventions:

- **Big-endian**: the first byte becomes the most significant part of the word. The bytes `61 62 63 80` become the
  32-bit word `0x61626380`. This is the order in which people write numbers, and the order that the SHA-2 family
  uses everywhere: for message words, for the length field and for the digest.
- **Little-endian**: the first byte becomes the least significant part. The same bytes `61 62 63 80` become the word
  `0x80636261`. This is the order of most current processors (x86-64 and the usual configuration of ARM). Keccak
  uses it: the first byte of a lane is its bits 0 to 7.

The same eight bytes therefore give different words in the two families. The trace of Section 45.12 shows the
Keccak case: the bytes `61 62 63 01 00 00 00 00` ("abc" followed by the first padding byte) become the lane
`0x0000000001636261`. An implementer who reads them big-endian gets `0x6162630100000000`, and every later value is
wrong.

> **Common mistake.** "The digest is the state written out as numbers." It is the state written out *in the byte
> order of the family*. SHA-256 writes each of its eight 32-bit words big-endian, so the word `0xba7816bf` becomes
> the bytes `ba 78 16 bf`. Keccak writes each 64-bit lane little-endian, so the lane `0x4fa945ea7a65034e` becomes the
> bytes `4e 03 65 7a ea 45 a9 4f` (Section 45.12). If you print a Keccak state as numbers, its digest looks reversed
> in groups of eight bytes.

### 45.2.3 XOR, AND, OR and NOT

Four bit operations act on each bit position separately. For words, they act on all positions at once.

| x | y | x XOR y | x AND y | x OR y | NOT x |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 1 | 0 | 1 | 1 |
| 1 | 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 | 1 | 0 |

We write XOR as ⊕ in formulas and `^` in code, AND as ∧ or `&`, NOT as ¬ or `~`. Two properties matter later:

- **XOR is its own inverse.** (x ⊕ y) ⊕ y = x. So XOR mixes data in a way that the holder of one input can undo. It is
  also **linear**: flipping one input bit always flips the same output bits, whatever the other bits are. A function
  built only from XOR and rotations is linear, and linear functions are easy to invert and to attack with linear
  algebra.
- **AND is not linear.** Whether flipping x changes x ∧ y depends on y. This dependence is what cryptographers call
  **non-linearity**, and every hash function needs some of it. In SHA-2 it comes from the functions Ch and Maj and
  from addition (Section 45.5.5). In Keccak it comes from the step χ, the only non-linear step (Section 45.10.6).

### 45.2.4 Shift and rotation

A **shift** moves all bits of a word by n positions and fills the empty positions with zeros. Bits that leave the
word are lost. We write SHR^n(x) for a shift right by n.

A **rotation** moves all bits by n positions and puts the bits that leave at one end back in at the other end.
Nothing is lost. We write ROTR^n(x) for a rotation right by n and ROTL^n(x) for a rotation left. ROTR^n of a w-bit
word equals ROTL^(w−n).

```text
x                = 0x510e527f = 0101 0001 0000 1110 0101 0010 0111 1111
SHR^6(x)         = 0x01443949 = 0000 0001 0100 0100 0011 1001 0100 1001
ROTR^6(x)        = 0xfd443949 = 1111 1101 0100 0100 0011 1001 0100 1001
                                ^^^^ ^^
                                the six bits that fell off the right end
```

The two results differ only in the top six bits. SHR loses the six lowest bits `111111` of x; ROTR puts them in front.
Both operations are linear. SHA-2 uses rotations in Σ0, Σ1, σ0 and σ1, and shifts in σ0 and σ1 (Section 45.5.3);
Keccak uses only rotations, inside θ and ρ.

### 45.2.5 Addition modulo 2^32 and 2^64

**Addition modulo 2^32** adds two 32-bit words as integers and keeps the lowest 32 bits of the sum. The carry out of
bit 31 is thrown away. We write it as + in this chapter whenever both sides are words. SHA-512 adds modulo 2^64 in
the same way. In code it is `(x + y) & 0xffffffff`.

```text
  0x9b05688c + 0x6a09e667 = 0x1050f4ef3   (33 bits)
  modulo 2^32             = 0x050f4ef3    (the leading 1 is dropped)
```

Why add at all, when XOR exists? Because addition mixes bit positions. A carry moves information from bit i to bit i +
1, and a long carry chain moves it further. So the lower bits of the inputs influence the higher bits of the output, and
the influence depends on the values. Over the bits, addition is non-linear; over the integers, XOR is non-linear. A
function that uses both is hard to describe with either algebra. SHA-2 uses this mix, often called **ARX** (addition,
rotation, XOR), together with shifts and two Boolean functions. Keccak uses no addition at all. Section 45.14 explains
why that difference matters inside proof systems.

### 45.2.6 The parts of a hash function

Every function in this chapter is built from the same few parts. Their names are used throughout.

- A **message** is the input, a string of bytes of any length (FIPS 180-4 allows up to 2^64 − 1 bits for SHA-256
  and 2^128 − 1 bits for SHA-512; Keccak has no limit).
- **Padding** is a fixed rule that appends bits to the message so that its length becomes a multiple of the block
  size. The rule must be injective: two different messages must never become the same padded string.
- A **block** is one fixed-size piece of the padded message: 64 bytes (512 bits) for SHA-256, 128 bytes for SHA-512,
  and r bytes for a sponge with rate r (Section 45.9).
- The **internal state** is the fixed-size memory that the function carries from block to block: 8 words in SHA-2
  (32 bytes for SHA-256, 64 bytes for SHA-512) and 1,600 bits (200 bytes) in Keccak-f[1600]. In SHA-2 the state
  between two blocks is called the **chaining value**.
- A **compression function** maps a chaining value and one block to a new chaining value of the same size as the
  old one. It is not invertible: it takes more bits in than it gives out. SHA-256's compression function takes
  32 + 64 = 96 bytes and returns 32.
- A **permutation** maps a state to a state of the same size, and it is invertible: every output comes from exactly
  one input. Keccak-f[1600] is a permutation of 1,600-bit strings. A permutation alone is not a hash function,
  because anyone can run it backwards. The sponge (Section 45.9) makes a hash function from it by keeping part of
  the state hidden.
- A **round** is one application of a fixed sequence of steps. Both families repeat a round many times: SHA-256 has
  64 rounds per block, SHA-512 has 80, and Keccak-f[1600] has 24. More rounds cost more time and leave a larger
  **security margin**, the distance between the number of rounds the best attack can break and the number the
  function has.
- The **digest** is the output. In SHA-2 it is the last chaining value, or a part of it. In a sponge it is read from
  the state, as many bytes as the caller asks for.
- **Domain separation** means making two uses of one function behave like two unrelated functions, by giving each use
  its own fixed input bits, its own initial value or its own padding. SHA-224 and SHA-256 differ in their initial value;
  SHA3-256 and SHAKE256 differ only in the suffix bits before the padding (`01` against `1111`). Chapter 26 used the
  same idea for tweakable hashes.
- The **security strength** of a function against an attack is the base-2 logarithm of the work the attack needs: a
  strength of 128 bits means about 2^128 evaluations of the function. FIPS 202 states the strengths of each SHA-3
  instance in a table (Section 45.13). Chapter 2 calls the same idea the security level.

Table 45.1 - Notation used in this chapter

| Symbol | Meaning |
|---|---|
| ⊕, ∧, ∨, ¬ | XOR, AND, OR, NOT of words, bit by bit |
| + | addition modulo 2^w of two w-bit words (w = 32 or 64) |
| ROTR^n(x), ROTL^n(x) | rotation of the word x right or left by n bit positions |
| SHR^n(x) | shift of x right by n positions, zeros enter on the left |
| \|\| | concatenation of byte strings |
| M, m | the message (bytes) |
| H(i) = (H0, ..., H7) | the SHA-2 chaining value after block i; H(0) is the initial value |
| W[t] | word t of the SHA-2 message schedule, t = 0 to 63 (SHA-256) or 79 (SHA-512) |
| K[t] | round constant t of SHA-2 |
| a, b, ..., h | the eight working variables of a SHA-2 compression |
| A[x, y] | the Keccak lane at column x and row y, x and y from 0 to 4 |
| b, w, l | Keccak state width in bits, lane width w = b / 25, l = log₂ w |
| r, c | rate and capacity of a sponge, r + c = b (bits, or bytes when we say so) |
| RC[i] | round constant of Keccak round i |

## 45.3 The family tree, and what "broken" means

### 45.3.1 What "broken" means

The word "broken" is used loosely, and the loose use causes real mistakes in both directions: engineers who keep a
function that should go, and engineers who drop a sound one. We use four levels, from worst to mildest.

- **Broken in practice.** Somebody has published two colliding inputs, or a preimage, for the full function. Anybody
  can verify the example. MD5 and SHA-1 are broken in practice for collisions.
- **Broken in theory.** A published attack on the full function costs less than the generic bound (Section
  45.13.1), but nobody has carried it out because it is still too expensive. SHA-1 was in this state from 2005 to
  2017.
- **Reduced-round attacks.** An attack works on a version with fewer rounds than the real function. This is normal
  research and not a weakness of the real function. The difference between the number of rounds attacked and the
  number the function has is the security margin (Section 45.2.6).
- **Misuse.** The function is sound, but used in a construction that it does not support. Length extension against
  `SHA-256(key || message)` is the standard example (Section 45.7).

The levels also apply to each property separately. A function can be broken for collisions and still unbroken for
preimages: MD5 is the example (Section 45.3.2).

### 45.3.2 MD4 and MD5

MD4 (RFC 1320) and MD5 (RFC 1321) introduced the structure that SHA-1 and SHA-2 later followed: 32-bit
words, a Davies-Meyer compression function in a Merkle-Damgård chain (Section 45.4), and rounds made of additions,
rotations and Boolean functions. MD5 has a 128-bit digest. RFC 6151 says that "MD5 was published in 1992 as an
Informational RFC".

Both are broken in practice. RFC 6150 (March 2011) moved MD4 to historic status; it cites a collision attack that
costs about 2^8 MD4 computations. For MD5, RFC 6151 (March 2011) reports collisions found in "about one minute on a
standard notebook PC" and concludes that "MD5 is no longer acceptable where collision resistance is required such as
digital signatures". The same RFC gives the best preimage attack as 2^123.4 operations, close to the generic 2^128:
MD5 is broken for collisions, not for preimages. It also says that HMAC-MD5 is not urgently at risk, because HMAC does
not depend on collision resistance (Section 45.8). The authors of the 2020 SHA-1 attack note that chosen-prefix
collisions (two different chosen prefixes, extended to equal digests) have been "practical on MD5 since 2009".

### 45.3.3 SHA-0 and SHA-1

The US government's first standard hash function, published by NIST in 1993 and now called **SHA-0**, followed the
MD4 line with a 160-bit digest. NIST replaced it in 1995 with **SHA-1** (FIPS 180-1), a revised design with the same
structure and digest size; RFC 6194 records that NIST withdrew SHA-0 in 1996. Collisions in SHA-0 were found with
2^61 operations in 1998 and with 2^36 in 2006 (RFC 6194).

SHA-1 fell in three steps:

1. **2005, broken in theory.** Xiaoyun Wang, Yiqun Lisa Yin and Hongbo Yu showed that "collisions of SHA-1 can be
   found with complexity less than 2^69 hash operations" (CRYPTO 2005), against the generic 2^80.
2. **February 2017, broken in practice.** Marc Stevens, Elie Bursztein, Pierre Karpman, Ange Albertini and Yarik
   Markov published the first collision for the full SHA-1: two different PDF files with the same digest. The work
   was "equivalent to 2^63.1 calls to SHA-1's compression function" and took "approximately 6,500 CPU years and 100
   GPU years" (ePrint 2017/190).
3. **January 2020, chosen-prefix collision.** Gaëtan Leurent and Thomas Peyrin computed a chosen-prefix collision,
   which lets an attacker give two different documents of her choice the same digest. They estimated the cost at
   "11k US$ for a collision, and 45k US$ for a chosen-prefix collision", and used it to create two
   PGP keys with colliding SHA-1 certificates (ePrint 2020/014, "SHA-1 is a Shambles").

NIST announced on 15 December 2022 that it "will stop using SHA-1 in its last remaining specified protocols by Dec. 31,
2030". No preimage attack on full SHA-1 is known; it is broken for collisions.

### 45.3.4 SHA-2

**SHA-2** is the name of the family that FIPS 180-2 introduced on 1 August 2002 with SHA-256, SHA-384 and SHA-512,
alongside SHA-1. A change notice of 25 February 2004 followed, and FIPS 180-4 now also defines SHA-224, SHA-512/224
and SHA-512/256 (Section 45.6). FIPS 180-3 replaced FIPS 180-2 on 31 October 2008, FIPS 180-4
replaced that in March 2012 (NIST IR 7896), and its current text is dated August 2015.

SHA-2 keeps the structure of the MD4 line with larger words or more of them, more rounds, and a stronger message
schedule. When the SHA-1 attacks appeared, NIST feared that SHA-2 might follow. That fear started the SHA-3
competition. It did not come true: NIST's final report on the competition (NIST IR 7896, November 2012) says that
"Contrary to the fears leading up to the SHA-3 Competition, SHA-2 has held up well in the face of continued
cryptanalysis", and as of December 2026 no attack reaches more than 39 of the 64 rounds of SHA-256 for collisions
(Section 45.13.3).

### 45.3.5 The SHA-3 competition and Keccak

NIST ran the SHA-3 competition in public, on the model of the earlier AES competition. NIST IR 7896 gives the
dates:

- 2 November 2007: NIST opens the competition with a call in the Federal Register.
- 31 October 2008: submission deadline. NIST "received sixty-four entries".
- 10 December 2008: 51 first-round candidates.
- 24 July 2009: 14 second-round candidates.
- 9 December 2010: five finalists, BLAKE, Grøstl, JH, Keccak and Skein.
- 2 October 2012: NIST announces Keccak as the winner.

**Keccak** was designed by Guido Bertoni, Joan Daemen, Michaël Peeters and Gilles Van Assche, and submitted in 2008.
Its structure is new: a sponge (Section 45.9) around a permutation built only from XOR, AND, NOT and rotations
(Section 45.10). Between the selection and the standard came a dispute about the capacity (Section 45.11.3).

NIST published the draft of **FIPS 202** on 28 May 2014 and the final standard on 5 August 2015 (NIST's SHA-3
standardization page). FIPS 202 defines four fixed-length functions, SHA3-224, SHA3-256, SHA3-384 and SHA3-512, and
two extendable-output functions, SHAKE128 and SHAKE256. They are Keccak instances with a few extra padding bits
(Section 45.11). The original Keccak, as submitted, is not in the standard. Ethereum uses that original version,
because it had adopted it before the standard existed (Section 45.15.1).

### 45.3.6 After FIPS 202: SP 800-185, TurboSHAKE and KangarooTwelve

- **NIST SP 800-185** (December 2016) builds four functions on SHAKE: cSHAKE (customizable SHAKE), KMAC (a MAC),
  TupleHash (hashing of a list of strings without ambiguity) and ParallelHash (hashing of long messages in parallel).
  Section 45.11.4 describes them.
- **TurboSHAKE and KangarooTwelve** are designs of the Keccak team that use Keccak-p[1600, 12], the permutation with
  12 rounds instead of 24. RFC 9861 (October 2025) specifies them; it is an Informational RFC of the Internet Research
  Task Force (IRTF), "not an Internet Standards Track specification". RFC 9861 says that halving the rounds "makes
  TurboSHAKE roughly two times faster".

```mermaid
flowchart LR
    subgraph S90["1990s"]
        direction TB
        E1["1992 MD5"] --> E2["1993 SHA-0"] --> E3["1995 SHA-1"]
    end
    subgraph S00["2000s"]
        direction TB
        E4["2002 SHA-2"] --> E5["2005 SHA-1<br/>broken in theory"]
        E5 --> E6["2007 SHA-3<br/>competition opens"]
    end
    subgraph S10["2010s"]
        direction TB
        E7["2012 Keccak<br/>selected"] --> E8["2015 Ethereum<br/>with Keccak-256"]
        E8 --> E9["2015 FIPS 202"] --> E10["2016 SP 800-185"]
        E10 --> E11["2017 first<br/>SHA-1 collision"]
        E11 --> E12["2019 beacon chain<br/>moves to SHA-256"]
    end
    subgraph S20["2020s"]
        direction TB
        E13["2020 SHA-1<br/>chosen prefix"] --> E14["2025 RFC 9861"]
    end
    S90 ~~~ S00 ~~~ S10 ~~~ S20
```

Read the picture column by column, one decade each, from top to bottom: the events of this section and of Section
45.15. The two entries of 2015 belong together: Ethereum's launch on 30 July 2015 came a week before FIPS 202 on 5
August.

Table 45.2 - The family at a glance (status as of December 2026)

| Function | Year | Structure | Digest | Status |
|---|---|---|---|---|
| MD5 | 1992 | Merkle-Damgård, 32-bit words | 128 bits | broken in practice (collisions in about a minute, RFC 6151); not for new designs |
| SHA-0 | 1993 | Merkle-Damgård | 160 bits | withdrawn 1996; collisions with 2^36 work |
| SHA-1 | 1995 | Merkle-Damgård | 160 bits | collisions in practice (2017), chosen-prefix (2020); NIST retires it by 2030 |
| SHA-256, SHA-224 | 2002, change notice 2004 | Merkle-Damgård, 32-bit words, 64 rounds | 256, 224 bits | unbroken; collisions up to 39 of 64 steps (theoretical), 38 in practice |
| SHA-512, SHA-384, SHA-512/t | 2002; SHA-512/t in FIPS 180-4 | Merkle-Damgård, 64-bit words, 80 rounds | 512, 384, 224, 256 bits | unbroken; collisions up to 39 of 80 steps (theoretical), 38 in practice |
| Keccak-256 (Ethereum) | submitted 2008, version 3 of 2011 | sponge, Keccak-f[1600], 24 rounds | 256 bits | unbroken; collisions up to 6 of 24 rounds (theoretical), 5 in practice |
| SHA3-224 to SHA3-512, SHAKE | 2015 | sponge, Keccak-f[1600], 24 rounds | 224 to 512 bits, or any | unbroken; same analysis as Keccak |
| TurboSHAKE, KangarooTwelve | RFC 9861, 2025 | sponge, Keccak-p[1600, 12] | any | unbroken; 12 rounds by design |

> **Common mistake.** "SHA-2 is the successor of SHA-3" or "SHA-3 replaces SHA-2." Neither. SHA-2 is older (2002),
> SHA-3 newer (2015), and NIST approves both. NIST IR 7896 states that SHA-3 "will coexist with SHA-2 as an approved
> hash function", and chose Keccak partly because it is different from SHA-2.

## 45.4 Merkle-Damgård: how SHA-2 hashes a long message

### 45.4.1 The problem: a fixed-size machine for an input of any size

Suppose we had a good function f that takes exactly 96 bytes and returns 32 bytes, with no known way to find
collisions or preimages. How do we hash a 1 MiB block with it? A machine with a fixed input size must be applied
many times, and the results must be tied together so that changing any byte anywhere changes the final output.

**The naive chain.** Cut the message into 64-byte pieces M1, M2, ..., Mn. Start from a fixed 32-byte value H(0) and
compute H(i) = f(H(i−1), Mi) for each piece. The last H(n) is the digest. Each step takes 32 + 64 = 96 bytes and
returns 32, so the chain fits f.

Two things are still missing. First, the last piece is usually shorter than 64 bytes. Filling it with zero bytes
breaks the chain: the message `61 62 63` and the message `61 62 63 00` would become the same padded block and
therefore have the same digest. Second, even with a good fill rule, an attacker could look for collisions between
messages of different lengths, or use a fixed point of f, a value H with f(H, M) = H, to insert blocks without
changing the result.

**The repair: padding with the length.** Ralph Merkle and Ivan Damgård showed independently in 1989 that the chain is
as collision-resistant as f itself if the padding ends with the length of the message. The rule that SHA-2 uses is
called **Merkle-Damgård strengthening**: append one 1 bit, then zero bits, then the message length in bits as a
fixed-size number, so that the total is a multiple of the block size. Two messages of different lengths now differ
in their last block. Two messages of the same length that collide must collide in some call of f. The argument is
short: walk back from the equal final outputs; at the first step where the inputs of f differ, you have found a
collision of f. The whole construction is the **Merkle-Damgård construction**.

```mermaid
flowchart LR
    IV(["H(0)<br/>initial value"]) --> F1["f"]
    M1["block 1"] --> F1
    F1 -- "H(1)" --> F2["f"]
    M2["block 2"] --> F2
    F2 -- "H(2)" --> F3["f"]
    M3["block 3: end of<br/>message, 1 bit, zeros,<br/>length in bits"]:::shown --> F3
    F3 --> D(["H(3) = digest"])
    classDef shown stroke-width:4px
```

The picture shows a message of three blocks. Each box f is one call of the compression function: it takes the
chaining value from the left and a block from below. The thick box is the last block, which carries the padding
and the length. The digest is the last chaining value.

Note one property of the chain that Section 45.7 will exploit. The digest *is* the chaining value after the last
block. Whoever knows the digest knows the complete state from which a further block would continue.

### 45.4.2 A compression function from a block cipher: Davies-Meyer

Where does a good f come from? The designers of MD4, MD5, SHA-1 and SHA-2 took a known way to build one from a
**block cipher**: a keyed permutation E_k(x) that is easy to compute and to invert with the key k and hard to
predict without it. The construction is called **Davies-Meyer**:

```text
f(H, M) = E_M(H) ⊕ H          (the block M is the key, the chaining value H is
                               the plaintext; SHA-2 replaces ⊕ by + per word)
```

The message block is used as the key, and the chaining value is encrypted with it. Then the input H is combined
with the output again. This last step is the **feed-forward**.

Why the feed-forward? Without it, f(H, M) = E_M(H) would be invertible for anybody: choose any block M and any
desired output Y, and decrypt, H = E_M⁻¹(Y). That gives "free-start" preimages, inputs for which nobody chose the
starting value. With two such half-chains, one computed forwards from H(0) and one backwards from the target, an
attacker can meet in the middle and find a real preimage with about 2^(n/2) work instead of 2^n. The feed-forward
blocks this. To invert E_M(H) + H for a given output, the attacker must find an H that appears on both sides of the
equation, and no faster way than trying is known.

In SHA-256 the "block cipher" is the 64 rounds of Section 45.5.5. The 8-word chaining value is the plaintext. The
message schedule, which expands the 16 words of the block into 64 words, plays the part of the key schedule of a
cipher. The feed-forward is step 4 of the algorithm in Section 45.5.7: each word of the old chaining value is added
modulo 2^32 to the corresponding working variable.

> **Design decision: SHA-2 keeps the Merkle-Damgård chain and the Davies-Meyer compression function**
>
> - **The question.** How should the successor of SHA-1, standardised in FIPS 180-2 (1 August 2002), process a long
>   message?
> - **The options.** (a) The structure of MD4, MD5 and SHA-1: a Davies-Meyer compression function in a
>   Merkle-Damgård chain with length padding. (b) A larger internal state than the output, a "wide pipe" with a
>   final reduction, which would have blocked the generic attacks of Section 45.13.2. (c) An entirely new
>   structure, as SHA-3 later chose.
> - **The choice and the reason.** Option (a), with a larger state, more rounds and a stronger message schedule than
>   SHA-1. The designers at the National Security Agency (NSA) did not publish a design rationale; we found none in
>   FIPS 180-2, FIPS 180-4 or RFC 6234. What the record shows is timing: the generic weaknesses of the chain, Joux's
>   multicollisions (2004) and the long-message second preimages of Kelsey and Schneier (2005), were published after
>   SHA-2. HMAC (RFC 2104, February 1997) already existed and counters length extension at the level of use
>   (Section 45.8).
> - **If we had chosen differently.** With a wide pipe, length extension and the generic long-message attacks would
>   not exist, at the cost of more state per call. With a new structure, SHA-2 would have lost what we read as its main
>   advantage: the cryptanalysts' long experience with the MD4 line (our reading; no source states it). That experience
>   helped, but it also led to the fear behind the SHA-3 competition: if MD5 and SHA-1 fell to one family of attacks,
>   SHA-2 might follow. As of December 2026 it has not (Section 45.13.3).
> - **Status.** Mainnet: SHA-256 is the consensus layer's hash since the beacon chain's genesis (1 December 2020) and
>   an execution-layer precompile at address 0x02 (Section 45.15).

## 45.5 SHA-256 step by step

### 45.5.1 Who holds what, and who does what

A hash function has no secret and no parties in the sense of a protocol. Anybody who has the message can compute the
digest, and must get the same 32 bytes as everybody else. But it helps to say what the computing machine holds:

- **Fixed for all time:** the 64 round constants K[0..63] (256 bytes) and the initial value H(0) (32 bytes). Every
  implementation has the same values (Section 45.5.4).
- **Carried from block to block:** the chaining value H(i), eight 32-bit words, 32 bytes. This is the whole memory
  of SHA-256 between blocks. An implementation that hashes a stream also keeps the bytes of the current incomplete
  block and a byte counter for the length field.
- **Used inside one block and then thrown away:** the 64 schedule words W[0..63] and the eight working variables a to
  h.

Nobody "chooses" anything when SHA-256 is used. The only free input is the message. Section 45.8 adds a secret key
on top, in HMAC.

### 45.5.2 Padding

FIPS 180-4, Section 5.1.1, says: append the bit 1 to the message of l bits, then k zero bits, where k is the
smallest non-negative number with l + 1 + k ≡ 448 (mod 512), then the number l as a 64-bit big-endian integer. The
result is a multiple of 512 bits.

On bytes, which is how every real implementation sees a message, the rule becomes:

1. Append the byte `0x80`. It is the bit 1 followed by seven zero bits.
2. Append zero bytes until the length in bytes is 56 modulo 64. That leaves exactly 8 bytes free in the last block.
3. Append the message length **in bits** as an 8-byte big-endian number.

The number of compression calls for a message of L bytes follows: the message, the `0x80` byte and the 8-byte length
must fit, so

```text
blocks(L) = ⌈(L + 9) / 64⌉
```

The edge cases are where implementations break. A 55-byte message leaves room for `0x80` and the length in one block.
A 56-byte message does not: the `0x80` byte goes into byte 56, the length cannot follow in the same block, and a second
block of zeros and the length is needed. The experiment prints the padded length for the critical sizes
(`python sha2.py`, `results/padding.txt`, messages made of the byte `61`):

```text
SHA-256 padding: blocks and padding bytes by message length (block = 64 bytes)
  len  blocks  0x00 bytes  padded len  last 9 bytes of the padded message
    0       1          55          64  00 00 00 00 00 00 00 00 00
    1       1          54          64  00 00 00 00 00 00 00 00 08
    3       1          52          64  00 00 00 00 00 00 00 00 18
   55       1           0          64  80 00 00 00 00 00 00 01 b8
   56       2          63         128  00 00 00 00 00 00 00 01 c0
   63       2          56         128  00 00 00 00 00 00 00 01 f8
   64       2          55         128  00 00 00 00 00 00 00 02 00
   65       2          54         128  00 00 00 00 00 00 00 02 08
  119       2           0         128  80 00 00 00 00 00 00 03 b8
  120       3          63         192  00 00 00 00 00 00 00 03 c0
```

Read one row. The 55-byte message has 55 × 8 = 440 bits, `0x1b8` in hex, and its last 9 bytes are the `0x80`
byte followed by the 8-byte length `00 00 00 00 00 00 01 b8`: no zero bytes at all. The 56-byte message (448 bits,
`0x1c0`) needs 63 zero bytes: 7 after the `0x80` in the first block and 56 at the start of the second. A message of
exactly 64 bytes also needs two blocks: one for the message and one for `0x80`, 55 zero bytes and the length. The
empty message needs one block: `0x80`, 55 zero bytes and a length of zero.

> **Common mistake.** "The length field counts bytes." It counts **bits**. A 3-byte message has the length field `00 00
> 00 00 00 00 00 18` (24), not `...03`. An implementation that writes bytes will agree with the standard on no input
> except the empty message, and it is found by the first test vector. Less obvious is the error at exactly 55 bytes, the
> longest message that fits into one block: an implementation that checks "is there room for the length" with `<`
> instead of `<=` passes the test vectors "abc" and the empty string but fails on every message whose length is 55
> modulo 64: it adds a block that should not be there. The experiment's self-test runs every length from 0 to 300 bytes
> for this reason.

### 45.5.3 Parsing and the message schedule

**Parsing.** Each 64-byte block is read as 16 words of 32 bits, W[0] to W[15], **big-endian**: bytes 0 to 3 become
W[0], bytes 4 to 7 become W[1], and so on. The block of "abc" begins with the bytes `61 62 63 80`, so W[0] =
`0x61626380`; its last four bytes are `00 00 00 18`, so W[15] = `0x00000018`.

**The schedule.** SHA-256 has 64 rounds, and round t uses one word W[t]. The 16 words of the block are not enough,
so the **message schedule** computes 48 more:

```text
W[t] = σ1(W[t−2]) + W[t−7] + σ0(W[t−15]) + W[t−16]      for t = 16 ... 63

σ0(x) = ROTR^7(x) ⊕ ROTR^18(x) ⊕ SHR^3(x)
σ1(x) = ROTR^17(x) ⊕ ROTR^19(x) ⊕ SHR^10(x)
```

Here + is addition modulo 2^32, and σ is the small Greek sigma. (The capital Σ0 and Σ1 of the round are different
functions; Section 45.5.5.)

```mermaid
flowchart LR
    A["W[t−16]"] --> S["+ mod 2^32"]
    B["W[t−15]"] --> s0["σ0"] --> S
    C["W[t−7]"] --> S
    D["W[t−2]"] --> s1["σ1"] --> S
    S --> W["W[t]"]:::shown
    classDef shown stroke-width:4px
```

The picture shows how each new schedule word (thick box) is made from four earlier ones. Two of them pass through
σ0 or σ1 first. The four distances 16, 15, 7 and 2 mean that every word of the block influences many later words,
and after a few steps every later word depends on all 16 words of the block.

Why a schedule at all? If round t used only W[t mod 16], an attacker who changes one message word would change only 4 of
the 64 rounds, and could try to cancel that change in the rounds in between. That is the situation in MD5: each message
word enters 4 of its 64 steps. The schedule spreads every message bit over many rounds, so that a change in the message
enters the state again and again. The rotations in σ0 and σ1 move each bit to several positions. The shifts (SHR^3 and
SHR^10) break the symmetry that three pure rotations would have: without them, σ of a rotated word would be the rotated
σ. The schedule does not lose information. From any 16 consecutive words you can compute the word before them, since
W[t−16] = W[t] − σ1(W[t−2]) − W[t−7] − σ0(W[t−15]), and so recover the whole block. What makes the function one-way is
the feed-forward of Section 45.5.6, not the schedule.

> **Example. Three schedule words of "abc", by hand.** W[1] to W[14] are zero for "abc", so most terms vanish.
>
> - W[16] = σ1(W[14]) + W[9] + σ0(W[1]) + W[0] = 0 + 0 + 0 + `0x61626380` = `0x61626380`.
> - W[17] = σ1(W[15]) + W[10] + σ0(W[2]) + W[1] = σ1(`0x00000018`). The bits of `0x18` are bits 3 and 4. ROTR^17
>   moves them to bits 18 and 19: `0x000c0000`. ROTR^19 moves them to bits 16 and 17: `0x00030000`. SHR^10 removes
>   them: 0. The XOR is `0x000f0000`.
> - W[18] = σ1(W[16]) + W[11] + σ0(W[3]) + W[2] = σ1(`0x61626380`) = `0x31c030b1` ⊕ `0x4c700c2c` ⊕ `0x00185898`
>   = `0x7da86405`.
>
> The experiment prints the same parts (`results/sha256_abc.txt`):
>
> ```text
>   schedule word W[17] = s1(W[15]) + W[10] + s0(W[2]) + W[1]:
>     ROTR17(W[15] = 00000018) = 000c0000
>     ROTR19(W[15] = 00000018) = 00030000
>     SHR10(W[15]) = 00000000
>     s1(W[15]) = 000f0000; W[10] = 00000000
>     s0(W[2])  = 00000000; W[1]  = 00000000
>     W[17] = 000f0000
>   schedule word W[18] = s1(W[16]) + W[11] + s0(W[3]) + W[2]:
>     ROTR17(W[16] = 61626380) = 31c030b1
>     ROTR19(W[16] = 61626380) = 4c700c2c
>     SHR10(W[16]) = 00185898
>     s1(W[16]) = 7da86405 = W[18] (the other three terms are 0)
> ```

### 45.5.4 The constants: roots of primes

SHA-256 needs two sets of fixed numbers: the initial value H(0) and the 64 round constants K[0..63]. FIPS 180-4 gives
the rule for each (Sections 4.2.2 and 5.3.3):

- K[t] is "the first thirty-two bits of the fractional parts of the cube roots of the first sixty-four prime
  numbers". The 64th prime is 311.
- H(0) is "the first thirty-two bits of the fractional parts of the square roots of the first eight prime numbers",
  the primes 2, 3, 5, 7, 11, 13, 17 and 19.

The standard gives no reason for this choice. A common reading, ours and not the standard's, is that such numbers are
**nothing-up-my-sleeve numbers**: values fixed by a short public rule, so that a designer could not have searched
through many candidates for one with a hidden weakness. What a cryptanalyst needs from the round constants is only
that they differ from round to round and have no simple pattern, so that the rounds are not all the same function.

> **Example. K[0] from the prime 2, without floating point.** The cube root of 2 is 1.2599..., and we need the first
> 32 bits after the binary point. Multiply 2 by 2^96 before taking the root: the cube root of 2 · 2^96 is the cube
> root of 2 times 2^32, so the integer part of the result holds the integer part of the root (1) followed by the
> first 32 fraction bits. An exact integer cube root gives (`python constants.py`, `results/constants.txt`):
>
> ```text
> 1. SHA-256 K[0] from the first prime p = 2 (cube root, first 32 fraction bits)
>    p * 2^96              = 2^97 = 158456325028528675187087900672
>    floor(cube root)      = 5411319704
>    in hex                = 0x1428a2f98
>    integer part          = 1  (the cube root of 2 is 1.2599...)
>    fraction, 32 bits     = 0x428a2f98  = K[0] of SHA-256
>    check: 0x428a2f98 / 2^32 = 0.2599210497 = frac(2^(1/3))
>
> 2. SHA-256 H0[0] from p = 2 (square root, first 32 fraction bits)
>    floor(sqrt(2 * 2^64)) = 6074000999 = 0x16a09e667
>    fraction, 32 bits     = 0x6a09e667  = H0[0] of SHA-256 (sqrt 2 = 1.4142...)
> ```
>
> The leading hex digit 1 of `0x1428a2f98` is the integer part of the root, and the eight digits after it are K[0]. The
> same method with p = 3, 5, 7, ... gives every other value. The experiment derives all 64 constants this way and
> asserts that they equal the table of FIPS 180-4; ordinary 64-bit floating point happens to give these 64 correctly
> too, but it has too few digits for the 64-bit constants of SHA-512 (Section 45.6).

Table 45.3 - The 64 round constants K[0..63] of SHA-224 and SHA-256 (FIPS 180-4, Section 4.2.2), eight per row,
as derived by the experiment (`results/constants.txt`); each row starts with the index of its first constant

```text
   SHA-224/SHA-256 K[0..63], cube roots of the first 64 primes:
    0: 428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5
    8: d807aa98 12835b01 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174
   16: e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc 76f988da
   24: 983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967
   32: 27b70a85 2e1b2138 4d2c6dfc 53380d13 650a7354 766a0abb 81c2c92e 92722c85
   40: a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070
   48: 19a4c116 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3
   56: 748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb bef9a3f7 c67178f2
```

Table 45.4 - The initial value H(0) of SHA-256 (FIPS 180-4, Section 5.3.3)

| Word | Value | Prime | √p |
|---|---|---|---|
| H0 | `6a09e667` | 2 | 1.41421... |
| H1 | `bb67ae85` | 3 | 1.73205... |
| H2 | `3c6ef372` | 5 | 2.23606... |
| H3 | `a54ff53a` | 7 | 2.64575... |
| H4 | `510e527f` | 11 | 3.31662... |
| H5 | `9b05688c` | 13 | 3.60555... |
| H6 | `1f83d9ab` | 17 | 4.12310... |
| H7 | `5be0cd19` | 19 | 4.35889... |

Check one row yourself: the fraction of √3 is 0.7320508..., and 0.7320508 × 2^32 ≈ 3,144,134,245, close to
`0xbb67ae85` = 3,144,134,277. (With five decimals, 0.73205 × 2^32 ≈ 3,144,130,809 is further off: the last digits
need the exact method above.)

### 45.5.5 The round

The compression function starts by copying the chaining value into eight **working variables** a, b, c, d, e, f, g
and h, each a 32-bit word. Then it runs 64 rounds. Round t (t = 0 to 63) computes two temporary words and moves
the variables one place along:

```text
T1 = h + Σ1(e) + Ch(e, f, g) + K[t] + W[t]
T2 = Σ0(a) + Maj(a, b, c)
h = g;  g = f;  f = e;  e = d + T1;  d = c;  c = b;  b = a;  a = T1 + T2

Ch(x, y, z)  = (x ∧ y) ⊕ (¬x ∧ z)
Maj(x, y, z) = (x ∧ y) ⊕ (x ∧ z) ⊕ (y ∧ z)
Σ0(x) = ROTR^2(x) ⊕ ROTR^13(x) ⊕ ROTR^22(x)
Σ1(x) = ROTR^6(x) ⊕ ROTR^11(x) ⊕ ROTR^25(x)
```

All additions are modulo 2^32. The four functions in plain words:

- **Ch**, "choose": for each bit position, if the bit of x is 1, take the bit of y, otherwise the bit of z. So e
  chooses between f and g.
- **Maj**, "majority": for each bit position, the value that at least two of x, y, z have.
- **Σ0** and **Σ1** (capital sigma): the XOR of three rotations of the same word. Each output bit depends on three
  input bits that lie far apart.

```mermaid
flowchart TD
    subgraph in["working variables before round t"]
        direction LR
        a0["a"] ~~~ b0["b"] ~~~ c0["c"] ~~~ d0["d"]
        e0["e"] ~~~ f0["f"] ~~~ g0["g"] ~~~ h0["h"]
    end
    T2["T2 = Σ0(a)<br/>+ Maj(a, b, c)"]
    T1["T1 = h + Σ1(e)<br/>+ Ch(e, f, g)<br/>+ K[t] + W[t]"]:::shown
    in --> T2
    in --> T1
    subgraph out["working variables after round t"]
        direction LR
        a1["a = T1 + T2"] ~~~ b1["b = old a"] ~~~ c1["c = old b"] ~~~ d1["d = old c"]
        e1["e = old d + T1"] ~~~ f1["f = old e"] ~~~ g1["g = old f"] ~~~ h1["h = old g"]
    end
    T1 --> out
    T2 --> out
```

The picture shows one round. Only two of the eight variables get a new value: a and e. The other six move one place
along, so b, c and d are the old a, b and c, and f, g and h are the old e, f and g. T1 (thick box) is the only place
where the message word W[t] and the round constant K[t] enter. A message word changes a
and e in the same round, and three rounds later all eight variables depend on it. (A change that sits only in a needs
seven rounds to reach all eight, one that sits only in e needs four.)

**What each part contributes.** No source from the designers explains the choices; the reasons below are the
standard reading of the structure, and the analyses we cite in Section 45.13 test them.

- **Non-linearity.** Ch and Maj are the Boolean functions of degree 2 (each output bit is a product of two input
  bits, plus XORs), and the modular additions add more. Without them the round would be linear, and the whole
  function could be inverted with linear algebra.
- **Diffusion within a word.** Σ0 and Σ1 make every output bit depend on three distant input bits. Additions carry
  information from low bits to high bits. Rotations by different amounts in different places stop patterns that are
  aligned to a bit position from surviving.
- **Diffusion between words.** The shift of the eight variables, with new values only at a and e, spreads the two
  new values through the whole state in four rounds.
- **Different rounds.** K[t] differs in every round. Without it, the 64 rounds would be the same function applied
  again and again, apart from W[t], and some attacks exploit such self-similarity.

> **Example. Round 0 of "abc", by hand.** Before round 0 the working variables hold H(0): a = `6a09e667`, b =
> `bb67ae85`, c = `3c6ef372`, d = `a54ff53a`, e = `510e527f`, f = `9b05688c`, g = `1f83d9ab`, h = `5be0cd19`.
> The experiment prints each part:
>
> ```text
>   the parts of round 0, bit operations on 32-bit words:
>     ROTR6 (e = 510e527f) = fd443949
>     ROTR11(e = 510e527f) = 4fea21ca
>     ROTR25(e = 510e527f) = 87293fa8
>     S1(e) = XOR of the three             = 3587272b
>     e AND f       = 1104400c
>     (NOT e) AND g = 0e818980
>     Ch(e,f,g)     = XOR of the two       = 1f85c98c
>     ROTR2 (a = 6a09e667) = da827999
>     ROTR13(a = 6a09e667) = 333b504f
>     ROTR22(a = 6a09e667) = 27999da8
>     S0(a) = XOR of the three             = ce20b47e
>     Maj(a,b,c): bitwise majority of 6a09e667 bb67ae85 3c6ef372 = 3a6fe667
>     T1 as a sum of integers:
>       1541459225 + 898049835 + 528861580 + 1116352408 + 1633837952
>       = 5718561000 = 0x154da50e8; mod 2^32 -> 0x54da50e8
> ```
>
> The five terms of T1 are h, Σ1(e), Ch(e, f, g), K[0] and W[0], written as decimal integers. Their sum needs 33
> bits; dropping the leading 1 gives T1 = `54da50e8`. Then T2 = Σ0(a) + Maj(a, b, c) = `ce20b47e` + `3a6fe667` =
> `08909ae5` (again with a carry dropped). The new a is T1 + T2 = `5d6aebcd`, and the new e is d + T1 = `a54ff53a` +
> `54da50e8` = `fa2a4622`.

### 45.5.6 The feed-forward and the output

After round 63, the compression function adds the working variables to the chaining value it started from, word by
word, modulo 2^32:

```text
H0(i) = a + H0(i−1),  H1(i) = b + H1(i−1),  ...,  H7(i) = h + H7(i−1)
```

This is the feed-forward of Davies-Meyer (Section 45.4.2). It is why the compression function cannot be inverted:
the 64 rounds alone could be run backwards by anyone who knows the block, but the addition of the unknown input
H(i−1) on top cannot.

After the last block, the **digest** is H(n) written as 32 bytes: H0(n) big-endian, then H1(n), and so on to
H7(n). SHA-224 writes only the first seven words (Section 45.6).

### 45.5.7 The algorithm in numbered steps

This is SHA-256 complete, as FIPS 180-4 Section 6.2 defines it, on bytes.

1. **Pad.** Append `0x80`, then zero bytes until the length is 56 modulo 64, then the original length in bits as an
   8-byte big-endian integer. Cut the result into n blocks of 64 bytes.
2. **Initialise.** Set H(0) to the eight words of Table 45.4.
3. **For each block i = 1 to n:**
   1. Read the block as 16 big-endian words W[0..15].
   2. Compute W[16..63] with the schedule of Section 45.5.3.
   3. Set (a, b, c, d, e, f, g, h) to H(i−1).
   4. For t = 0 to 63, run the round of Section 45.5.5 with K[t] and W[t].
   5. Set H(i) to H(i−1) + (a, b, c, d, e, f, g, h), word by word modulo 2^32.
4. **Output** H(n) as 32 bytes, each word big-endian.

The whole algorithm needs the 64 constants, eight words of state, a 64-word buffer and the operations of Section 45.2.
That is the full list. The experiment's `sha2.py` implements it, with SHA-512 and the other variants, in about 120
lines.

### 45.5.8 Worked example: SHA-256("abc")

The message is the three bytes `61 62 63`, 24 bits. It fits into one block. Here is the full computation, as the
experiment prints it (`python sha2.py`, `results/sha256_abc.txt`; we leave out most of the rounds, which the file
contains).

**The padded block.** `0x80` follows the message at byte 3. The length 24 = `0x18` stands in the last byte.

```text
padded:  64 bytes = 1 block(s) of 64 bytes
         0x80 at byte 3, length field = last 8 bytes (big-endian bits)
     0: 61 62 63 80 00 00 00 00 00 00 00 00 00 00 00 00
    16: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
    32: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
    48: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 18
```

**The schedule.** The first 16 words are the block. Words 16 to 18 are those we computed by hand in Section 45.5.3.

```text
block 0: message schedule W[0..63], 8 words per line,
  each line starting with the index of its first word
   0: 61626380 00000000 00000000 00000000 00000000 00000000 00000000 00000000
   8: 00000000 00000000 00000000 00000000 00000000 00000000 00000000 00000018
  16: 61626380 000f0000 7da86405 600003c6 3e9d7b78 0183fc00 12dcbfdb e2e2c38e
  24: c8215c1a b73679a2 e5bc3909 32663c5b 9d209d67 ec8726cb 702138a4 d3b7973b
  32: 93f5997f 3b68ba73 aff4ffc1 f10a5c62 0a8b3996 72af830a 9409e33e 24641522
  40: 9f47bf94 f0a64f5a 3e246a79 27333ba3 0c4763f2 840abf27 7a290d5d 065c43da
  48: fb3e89cb cc7617db b9e66c34 a9993667 84badedd c21462bc 1487472c b20f7a99
  56: ef57b9cd ebe6b238 9fe3095e 78bc8d4b a43fcf15 668b2ff8 eeaba2cc 12b1edeb
```

Note how quickly the schedule fills up. The block has only two non-zero words, but from W[19] on every word looks
random.

**The rounds.** Each line is the state after round t, in the order a b c d e f g h. Watch the diagonal pattern: the
value of a in one line reappears as b in the next line, as c in the line after, and as d one line later. The same
happens from e to h.

```text
block 0: working variables after round t (a b c d e f g h)
  t= 0 5d6aebcd 6a09e667 bb67ae85 3c6ef372 fa2a4622 510e527f 9b05688c 1f83d9ab
  t= 1 5a6ad9ad 5d6aebcd 6a09e667 bb67ae85 78ce7989 fa2a4622 510e527f 9b05688c
  t= 2 c8c347a7 5a6ad9ad 5d6aebcd 6a09e667 f92939eb 78ce7989 fa2a4622 510e527f
  t= 3 d550f666 c8c347a7 5a6ad9ad 5d6aebcd 24e00850 f92939eb 78ce7989 fa2a4622
  t= 4 04409a6a d550f666 c8c347a7 5a6ad9ad 43ada245 24e00850 f92939eb 78ce7989
  ...
  t=60 b85e2ce9 b6ae8fff ffb70472 c062d46f 961f4894 b21bad3d 6d83bfc6 7e44008e
  t=61 04d24d6c b85e2ce9 b6ae8fff ffb70472 948d25b6 961f4894 b21bad3d 6d83bfc6
  t=62 d39a2165 04d24d6c b85e2ce9 b6ae8fff fb121210 948d25b6 961f4894 b21bad3d
  t=63 506e3058 d39a2165 04d24d6c b85e2ce9 5ef50f24 fb121210 948d25b6 961f4894
```

After round 3, the last two of the initial words (`6a09e667`, the old a, and `510e527f`, the old e) have left the state.
From round 4 on, every word is a computed value.

**The feed-forward and the digest.**

```text
block 0: feed-forward H_i = H_(i-1) + (a..h after the last round)
  a: 6a09e667 + 506e3058 = ba7816bf
  b: bb67ae85 + d39a2165 = 8f01cfea
  c: 3c6ef372 + 04d24d6c = 414140de
  d: a54ff53a + b85e2ce9 = 5dae2223
  e: 510e527f + 5ef50f24 = b00361a3
  f: 9b05688c + fb121210 = 96177a9c
  g: 1f83d9ab + 948d25b6 = b410ff61
  h: 5be0cd19 + 961f4894 = f20015ad

digest (32 bytes):
  ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

This is the value that RFC 6234 gives for "abc", and that `hashlib.sha256(b"abc")` returns.

**Two blocks.** A message of 56 bytes needs a second block (Section 45.5.2). The experiment hashes the 56-byte test
message of RFC 6234, `abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq`, and prints only the chaining values
(`results/sha256_two_blocks.txt`):

```text
H0 (initial value):
  6a09e667 bb67ae85 3c6ef372 a54ff53a 510e527f 9b05688c 1f83d9ab 5be0cd19
H1 = compress(H0, block 0):
  85e655d6 417a1795 3363376a 624cde5c 76e09589 cac5f811 cc4b32c1 f20e533a
H2 = compress(H1, block 1):
  248d6a61 d20638b8 e5c02693 0c3e6039 a33ce459 64ff2167 f6ecedd4 19db06c1
```

H1 is a complete SHA-256 state, but it is not the digest of anything: the first block holds the message and the
`0x80` byte, but no length. The second block holds only zeros and the length `0x1c0` = 448 bits.

> **Try it.** Change one letter and watch the digest change completely. In the experiment folder,
> `python -c "import sha2; print(sha2.sha256(b'abd').hex())"` prints `a52d159f262b2c6d...`, which shares nothing
> visible with `ba7816bf...` for "abc". The two messages differ in three bits of one byte (`0x63` against `0x64`).

### 45.5.9 Why each part is there, in one table

Table 45.5 - The parts of SHA-256 and what each one contributes (our summary; the designers published no rationale)

| Part | What it does | What would go wrong without it |
|---|---|---|
| Padding with `0x80` and the bit length | makes padding injective; gives the Merkle-Damgård proof | collisions between `abc` and `abc\x00`; attacks across lengths |
| Big-endian parsing | fixes one interpretation of bytes as words | none for security; but two readings would give two functions |
| Message schedule with σ0, σ1 | spreads each message bit over many rounds | local changes that can be cancelled within a few rounds |
| Ch and Maj | non-linearity | the function would be linear, so invertible with linear algebra |
| Σ0 and Σ1 | diffusion across bit positions | patterns aligned to a bit position would survive many rounds |
| Addition modulo 2^32 | non-linearity across bit positions (carries) | the round would be nearly linear over XOR |
| K[t] | makes each round different | self-similar rounds, open to slide-type attacks |
| 64 rounds | security margin | the best collision attacks reach 38 steps in practice and 39 in theory (Section 45.13.3) |
| Feed-forward | makes the compression function one-way | free-start preimages by running the rounds backwards |

## 45.6 SHA-224, SHA-512, SHA-384 and SHA-512/t

### 45.6.1 SHA-224: SHA-256 with another start and a shorter output

**SHA-224** is SHA-256 with two changes: another initial value, and an output of the first 28 bytes (seven words)
of the final chaining value. Everything else, including the padding and the constants K, is the same.

Why not take SHA-256 and cut its output to 28 bytes? Because then SHA-224(M) would be a prefix of SHA-256(M), and
anyone who sees one digest would know most of the other. The separate initial value is domain separation: the two
functions behave as unrelated functions. FIPS 180-4, Section 5.3.2, derives the SHA-224 initial value from the
square roots of the 9th to 16th primes (23 to 53), taking "the second 32 bits" of each fraction. The experiment
confirms that these are the low halves of the SHA-384 initial value, which uses the first 64 bits of the same
fractions (`constants.py` asserts it).

### 45.6.2 SHA-512: the same design with 64-bit words

**SHA-512** follows the algorithm of Section 45.5.7 with every size doubled and a few numbers changed:

- Words are 64 bits; addition is modulo 2^64.
- A block is 128 bytes, read as 16 big-endian 64-bit words.
- The padding appends `0x80`, zero bytes until the length is 112 modulo 128, and the bit length as a **16-byte**
  (128-bit) big-endian number. So blocks(L) = ⌈(L + 17) / 128⌉. The critical lengths are 111 bytes (one block) and
  112 bytes (two blocks).
- There are **80** rounds and 80 constants K[0..79]: the first 64 bits of the fractional parts of the cube roots of
  the first 80 primes (the 80th prime is 409).
- The rotation amounts of the four functions differ, because a 64-bit word needs other distances:

```text
SHA-512:  Σ0(x) = ROTR^28(x) ⊕ ROTR^34(x) ⊕ ROTR^39(x)
          Σ1(x) = ROTR^14(x) ⊕ ROTR^18(x) ⊕ ROTR^41(x)
          σ0(x) = ROTR^1(x)  ⊕ ROTR^8(x)  ⊕ SHR^7(x)
          σ1(x) = ROTR^19(x) ⊕ ROTR^61(x) ⊕ SHR^6(x)
```

Ch and Maj are the same functions on 64-bit words. Because the constants of both functions come from the same
primes, the first 64 constants of SHA-512 begin with the 64 constants of SHA-256: K[0] of SHA-512 is
`428a2f98d728ae22`, and its first half is K[0] of SHA-256. The same holds for the initial values.

Table 45.6 - The 80 round constants K[0..79] of SHA-384, SHA-512 and SHA-512/t (FIPS 180-4, Section 4.2.3), four
per row, as derived by the experiment (`results/constants.txt`)

```text
   SHA-384/SHA-512 K[0..79], cube roots of the first 80 primes:
    0: 428a2f98d728ae22 7137449123ef65cd b5c0fbcfec4d3b2f e9b5dba58189dbbc
    4: 3956c25bf348b538 59f111f1b605d019 923f82a4af194f9b ab1c5ed5da6d8118
    8: d807aa98a3030242 12835b0145706fbe 243185be4ee4b28c 550c7dc3d5ffb4e2
   12: 72be5d74f27b896f 80deb1fe3b1696b1 9bdc06a725c71235 c19bf174cf692694
   16: e49b69c19ef14ad2 efbe4786384f25e3 0fc19dc68b8cd5b5 240ca1cc77ac9c65
   20: 2de92c6f592b0275 4a7484aa6ea6e483 5cb0a9dcbd41fbd4 76f988da831153b5
   24: 983e5152ee66dfab a831c66d2db43210 b00327c898fb213f bf597fc7beef0ee4
   28: c6e00bf33da88fc2 d5a79147930aa725 06ca6351e003826f 142929670a0e6e70
   32: 27b70a8546d22ffc 2e1b21385c26c926 4d2c6dfc5ac42aed 53380d139d95b3df
   36: 650a73548baf63de 766a0abb3c77b2a8 81c2c92e47edaee6 92722c851482353b
   40: a2bfe8a14cf10364 a81a664bbc423001 c24b8b70d0f89791 c76c51a30654be30
   44: d192e819d6ef5218 d69906245565a910 f40e35855771202a 106aa07032bbd1b8
   48: 19a4c116b8d2d0c8 1e376c085141ab53 2748774cdf8eeb99 34b0bcb5e19b48a8
   52: 391c0cb3c5c95a63 4ed8aa4ae3418acb 5b9cca4f7763e373 682e6ff3d6b2b8a3
   56: 748f82ee5defb2fc 78a5636f43172f60 84c87814a1f0ab72 8cc702081a6439ec
   60: 90befffa23631e28 a4506cebde82bde9 bef9a3f7b2c67915 c67178f2e372532b
   64: ca273eceea26619c d186b8c721c0c207 eada7dd6cde0eb1e f57d4f7fee6ed178
   68: 06f067aa72176fba 0a637dc5a2c898a6 113f9804bef90dae 1b710b35131c471b
   72: 28db77f523047d84 32caab7b40c72493 3c9ebe0a15c9bebc 431d67c49c100d4c
   76: 4cc5d4becb3e42b6 597f299cfc657e2a 5fcb6fab3ad6faec 6c44198c4a475817
```

> **Example. SHA-512("abc").** One block of 128 bytes: `61 62 63 80`, 108 zero bytes, and the 16-byte length
> `...00 18`. The experiment's trace (`results/sha512_abc.txt`) shows the state after rounds 0 and 79 (a to d on the
> first line, e to h on the second) and the digest:
>
> ```text
>   t= 0 f6afceb8bcfcddf5 6a09e667f3bcc908 bb67ae8584caa73b 3c6ef372fe94f82b
>        58cb02347ab51f91 510e527fade682d1 9b05688c2b3e6c1f 1f83d9abfb41bd6b
>   ...
>   t=79 73a54f399fa4b1b2 10d9c4c4295599f6 d67806db8b148677 654ef9abec389ca9
>        d08446aa79693ed7 9bb4d39778c07f9e 25c96a7768fb2aa3 ceb9fc3691ce8326
>
> digest (64 bytes):
>   ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a
>   2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f
> ```

### 45.6.3 SHA-384 and SHA-512/t: truncation with their own start

**SHA-384** is SHA-512 with another initial value (the first 64 bits of the fractional parts of the square roots of
the 9th to 16th primes) and an output of the first 48 bytes (six words).

**SHA-512/t** is SHA-512 with its output truncated to t bits. FIPS 180-4 defines it for any t that is "any positive
integer without a leading zero such that t < 512, and t is not 384", and approves two of them, SHA-512/224 and
SHA-512/256. Each t has its own initial value, and FIPS 180-4, Section 5.3.6,
defines how to compute it with SHA-512 itself:

1. Take the SHA-512 initial value and XOR each of its eight words with `a5a5a5a5a5a5a5a5`. Call the result H(0)″.
2. Hash the ASCII string "SHA-512/t", with t written in decimal (for example the 11 bytes "SHA-512/256"), with
   SHA-512, but starting from H(0)″ instead of the usual initial value.
3. The resulting eight words, the full 512-bit state, are the initial value of SHA-512/t.

The XOR step means that the generating computation is not an ordinary SHA-512 evaluation, and the string makes each
t different (our reading of the construction; FIPS 180-4 gives no reason). The experiment computes both initial values
this way and asserts that they equal the table of FIPS 180-4 (`results/constants.txt`):

```text
5. SHA-512/t initial values (FIPS 180-4 5.3.6)
   IV'' = SHA-512 H0 XOR a5a5a5a5a5a5a5a5; H0(t) = SHA-512 of 'SHA-512/t'
   t=224: 8c3d37c819544da2 73e1996689dcd4d6 ...
   t=256: 22312194fc2bf72c 9f555fa3c84c64c2 ...
```

Table 45.7 - The initial values H(0) of the SHA-2 functions (FIPS 180-4, Section 5.3), as derived and checked by the
experiment (`results/constants.txt`)

```text
   initial values H(0), words H0..H7 (rows start at H0 and H4):
   SHA-256
     0: 6a09e667 bb67ae85 3c6ef372 a54ff53a
     4: 510e527f 9b05688c 1f83d9ab 5be0cd19
   SHA-224
     0: c1059ed8 367cd507 3070dd17 f70e5939
     4: ffc00b31 68581511 64f98fa7 befa4fa4
   SHA-512
     0: 6a09e667f3bcc908 bb67ae8584caa73b 3c6ef372fe94f82b a54ff53a5f1d36f1
     4: 510e527fade682d1 9b05688c2b3e6c1f 1f83d9abfb41bd6b 5be0cd19137e2179
   SHA-384
     0: cbbb9d5dc1059ed8 629a292a367cd507 9159015a3070dd17 152fecd8f70e5939
     4: 67332667ffc00b31 8eb44a8768581511 db0c2e0d64f98fa7 47b5481dbefa4fa4
   SHA-512/224
     0: 8c3d37c819544da2 73e1996689dcd4d6 1dfab7ae32ff9c82 679dd514582f9fcf
     4: 0f6d2b697bd44da8 77e36f7304c48942 3f9d85a86a1d36c8 1112e6ad91d692a1
   SHA-512/256
     0: 22312194fc2bf72c 9f555fa3c84c64c2 2393b86b6f53b151 963877195940eabd
     4: 96283ee2a88effe3 be5e1e2553863992 2b0199fc2c85b8aa 0eb72ddc81c52ca2
```

Table 45.8 - Every difference between the six SHA-2 functions (FIPS 180-4)

| Property | SHA-224 | SHA-256 | SHA-384 | SHA-512 | SHA-512/224 | SHA-512/256 |
|---|---|---|---|---|---|---|
| Word size | 32 bits | 32 bits | 64 bits | 64 bits | 64 bits | 64 bits |
| Block size | 64 B | 64 B | 128 B | 128 B | 128 B | 128 B |
| Length field | 8 B | 8 B | 16 B | 16 B | 16 B | 16 B |
| Maximum message | 2^64 − 1 bits | 2^64 − 1 bits | 2^128 − 1 bits | 2^128 − 1 bits | 2^128 − 1 bits | 2^128 − 1 bits |
| Rounds | 64 | 64 | 80 | 80 | 80 | 80 |
| Constants K | 64 × 32 bits | 64 × 32 bits | 80 × 64 bits | 80 × 64 bits | 80 × 64 bits | 80 × 64 bits |
| Rotations Σ0; Σ1 | 2, 13, 22; 6, 11, 25 | same | 28, 34, 39; 14, 18, 41 | same | same | same |
| Rotations, shift σ0; σ1 | 7, 18, >>3; 17, 19, >>10 | same | 1, 8, >>7; 19, 61, >>6 | same | same | same |
| Initial value | √ of primes 9-16, bits 33-64 | √ of primes 1-8 | √ of primes 9-16 | √ of primes 1-8 | generated (5.3.6) | generated (5.3.6) |
| Output | 7 words, 28 B | 8 words, 32 B | 6 words, 48 B | 8 words, 64 B | 3.5 words, 28 B | 4 words, 32 B |
| State bits not output | 32 | 0 | 128 | 0 | 288 | 256 |

The last row decides the length-extension attack of the next section. A function that outputs its whole state
gives the attacker everything needed to continue the chain. A function that hides part of its state does not.

Why would anyone use SHA-512/256 instead of SHA-256, when both give 32 bytes? On a 64-bit processor without special
instructions, SHA-512 processes 128 bytes per call with 80 rounds of 64-bit operations, while SHA-256 processes
64 bytes with 64 rounds of 32-bit operations; the 64-bit operations cost about the same as the 32-bit ones, so
SHA-512 moves more bytes per unit of work. Processors with SHA-256 instructions (Section 45.14.3) reverse this. The
experiment measured both through Python's `hashlib` on one machine on 10 December 2026: 2,703 MB/s for SHA-256 and
1,579 MB/s for SHA-512 (`results/speed.txt`). That machine is a recent AMD processor, and the result is consistent
with SHA-256 instructions in use, but the experiment did not check which instructions OpenSSL chose. The second
reason for SHA-512/256 is the hidden half of the state.

## 45.7 Length extension: what the open chain gives away

### 45.7.1 The problem: a MAC made from a hash

Alice and Bob share a 16-byte secret key k. Bob runs a payment service. Alice sends requests over an open channel,
and Bob must be sure that each request comes from Alice and was not changed. The tool for this is a **message
authentication code (MAC)**: a short tag computed from the message and the key (Chapter 2).

**The naive MAC.** Alice sends m together with tag = SHA-256(k || m). Bob, who knows k, computes the same hash and
compares. Mallory, who does not know k, cannot compute the tag of a message of her own choice... or so it seems.

### 45.7.2 The attack, step by step

Mallory sees m and its tag on the wire. She knows the length of k, or tries the few likely lengths. Section 45.4.1
noted that the SHA-256 digest is the complete chaining value after the last block. So Mallory can continue the
chain where Bob's computation stopped, without knowing what went into it.

The roles and what each holds:

- **Alice** holds k. She computes tag = SHA-256(k || m) and sends m and the tag.
- **Bob** holds k. He accepts a message m′ with tag t′ if SHA-256(k || m′) = t′.
- **Mallory** holds m, the tag and the length of k. She never learns k.

Mallory's steps:

1. She computes the **glue**: the padding that SHA-256 appended to k || m. It depends only on the length
   len(k) + len(m), which she knows. Glue = `0x80`, zero bytes, and the 8-byte bit length of k || m.
2. She reads the 32-byte tag as eight big-endian words and loads them as a chaining value.
3. She chooses a suffix, extra, and runs the compression function on extra with its own padding. The length field
   of this padding must count the whole string that Bob will hash: len(k) + len(m) + len(glue) + len(extra) bytes.
   The result is a new tag t′.
4. She sends m′ = m || glue || extra with the tag t′.
5. Bob computes SHA-256(k || m′). The first blocks of k || m′ are exactly the blocks of k || m with their padding, so
   his chain reaches the chaining value that equals Alice's tag. Then it processes extra with the same padding that
   Mallory used. He gets t′, and he accepts.

The experiment runs this attack (`python length_extension.py`, `results/length_extension.txt`):

```text
secret k (Alice and Bob only): 16 bytes
m (sent by Alice, seen by Mallory): b'to=bob&amount=100', 17 bytes
tag = SHA-256(k || m) (seen by Mallory):
  3b2e3d5c26c5ce6cb5f0ec540913a96ae3720c67a02735e27b1554612e9eec22

Step 1. Mallory guesses len(k) = 16 and computes the glue padding
  for 16 + 17 = 33 bytes:
  glue = 80, 22 zero bytes, then 33 * 8 = 264 bits = 0x108 in 8 bytes
  glue (31 bytes):
     0: 80 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
    16: 00 00 00 00 00 00 00 00 00 00 00 00 00 01 08
Step 2. She loads the 8 words of the tag as the chaining value:
  3b2e3d5c 26c5ce6c b5f0ec54 0913a96a e3720c67 a02735e2 7b155461 2e9eec22
Step 3. She compresses one more block holding extra = b'&amount=1000000'
  and a length field that counts 64 + 15 = 79 bytes = 632 bits.
  forged tag:
  e131036eff7296aa2eb7db4b3635766f9105a8037a3d1e5f6ed3d930513a3554
Step 4. She sends m' (63 bytes):
     0: 74 6f 3d 62 6f 62 26 61 6d 6f 75 6e 74 3d 31 30
    16: 30 80 00 00 00 00 00 00 00 00 00 00 00 00 00 00
    32: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01 08
    48: 26 61 6d 6f 75 6e 74 3d 31 30 30 30 30 30 30
Step 5. Bob computes SHA-256(k || m') with the key:
  e131036eff7296aa2eb7db4b3635766f9105a8037a3d1e5f6ed3d930513a3554
  equal to Mallory's tag: True  -> Bob accepts amount=1000000
```

Check the numbers. k || m is 16 + 17 = 33 bytes. One block holds 64 bytes, so the glue is 64 − 33 = 31 bytes:
`0x80`, 22 zero bytes and 8 length bytes (1 + 22 + 8 = 31). The length is 33 × 8 = 264 = `0x108`. After the glue,
Bob's string k || m || glue is exactly one block of 64 bytes, and the extra 15 bytes start the second block. That
is why the length field of step 3 counts 64 + 15 = 79 bytes.

The forged message m′ contains 31 bytes of glue in the middle, mostly zeros. Many parsers ignore them or treat them as
part of a field, and the last `amount=` wins. The attack does not need the glue to be harmless; it only needs a
receiver that acts on m′.

> **Try it.** Mallory must know the length of the key to build the glue. In the experiment folder, run
> `le.forge(sha2.SHA256, tag, g, le.M, le.EXTRA)` for the guesses g = 15, 16 and 17 after
> `import sha2, length_extension as le` and `tag = sha2.SHA256.hash(le.KEY + le.M)`, and compare
> `sha2.SHA256.hash(le.KEY + m2)` with the forged tag: only g = 16 is accepted. Trying all plausible key lengths
> costs Mallory a few dozen attempts, so this is no defence.

### 45.7.3 Why HMAC, truncation, double hashing and the sponge stop it

The attack needs one thing: the tag must be the complete state from which the hash would continue. Each defence
removes that condition in a different way. The experiment repeats Mallory's attempt against each construction, with
the same steps; she has only m and the tag:

```text
The same attempt against other constructions (Mallory has only m and the tag):
  construction                accepted  why
  SHA-512(k || m)             True      digest = whole state
  HMAC-SHA256(k, m)           False     outer hash hides inner state
  SHA-256(SHA-256(k || m))    False     outer input is a digest
  SHA-512/256(k || m)         False     256 state bits are not output
  Keccak-256(k || m)          False     512 capacity bits hidden
```

- **SHA-512** is open in the same way: its digest is its whole state.
- **HMAC** (Section 45.8) hashes the secret-prefixed message, then hashes the result again under a second key-derived
  block. The tag is the output of the outer hash. Mallory can extend the outer hash, but the result is a hash of
  "outer key block || inner digest || glue || extra", which is not what Bob computes for any message.
- **Double hashing**, SHA-256(SHA-256(k || m)), works for the same reason: the outer input is a fixed 32-byte digest,
  and an extension of the outer chain does not correspond to any message of the inner one. The construction is not a
  standardised MAC, and HMAC is the one to use.
- **Truncation**, as in SHA-512/256 and SHA-384, outputs only part of the state. SHA-512/256 hides 256 bits of its
  512-bit chaining value. To continue the chain, Mallory must guess them: about 2^256 tries. SHA-224 hides only
  32 bits, so a length extension against SHA-224 costs about 2^32 guesses, a small number. Table 45.8 lists the
  hidden bits of each function.
- **The sponge** of Keccak outputs 32 of its 200 state bytes for Keccak-256. The 64 bytes of the capacity are never
  output (Section 45.9), so the state after the last block cannot be rebuilt from the digest. Section 45.12 returns
  to this.

> **Common mistake.** "Length extension means that SHA-256 is broken." It does not. SHA-256 still has every property
> that Chapter 2 lists: no preimages, no second preimages, no collisions. Length extension is a property of the
> Merkle-Damgård chain that turns one specific misuse, a secret prefix as a MAC, into a forgery. The correct tool,
> HMAC, has been standard since 1997.

### 45.7.4 Is Ethereum exposed?

Only a hash with a secret inside can be attacked this way. We checked each SHA-256 use in the table of Section 45.15:

- The consensus layer's Merkle trees, signing roots, shuffling and seeds hash public data. There is no secret to
  forge with.
- The discv5 handshake and libp2p Noise derive keys with HKDF, which is HMAC (Section 45.8).
- The ECIES encryption of the RLPx handshake authenticates with "HMAC using the SHA-256 hash function"
  (`transport/rlpx.md`), and the RLPx frame MAC uses Keccak-256 states (Chapter 9), which are sponges.
- The Engine API authenticates with a JSON Web Token signed with `HS256`, which is HMAC-SHA256 (Chapter 13).

In the protocols of this book we found no place where `SHA-256(secret || message)` serves as a MAC. A smart contract
cannot hold a secret at all, since all its storage is public. The attack still matters for an engineer, for two
reasons. Application code written outside the specifications sometimes uses a hash as a MAC. And when the consensus
specification adopted SHA-256 in 2019, its author listed "Length extension" among the arguments against it (Section
45.15.2). The answer then, as now, was that the specification never uses the hash in a way that the attack can
exploit.

## 45.8 HMAC and HKDF over SHA-256

### 45.8.1 HMAC

The **keyed-hash message authentication code (HMAC)** turns any Merkle-Damgård hash into a MAC that is safe against
length extension. RFC 2104 (February 1997) defines it. For a
hash H with block size B bytes and output size L bytes:

```text
HMAC(K, m) = H( (K0 ⊕ opad) || H( (K0 ⊕ ipad) || m ) )

K0   = K followed by zero bytes up to B bytes; if K is longer than B,
       K0 = H(K) followed by zero bytes up to B bytes
ipad = the byte 0x36 repeated B times
opad = the byte 0x5c repeated B times
```

For SHA-256, B = 64 and L = 32. The two pads differ in many bits (`0x36` ⊕ `0x5c` = `0x6a` = `01101010`), so the inner
and outer key blocks are two different keys derived from one. HMAC hashes twice:

1. **Inner hash.** Hash the 64-byte block K0 ⊕ ipad followed by the message. The result is 32 bytes.
2. **Outer hash.** Hash the 64-byte block K0 ⊕ opad followed by the 32-byte inner result. The result is the tag.

Who holds what: both parties hold K. The sender computes the tag and sends it with m; the receiver recomputes it from
m and K, and compares the two in constant time (a comparison whose time does not depend on where the first difference
lies, so that the time does not leak how many bytes of a forged tag were right).

> **Example. HMAC-SHA256 with the key "key".** The experiment computes HMAC-SHA256 of the 43-byte message "The quick
> brown fox jumps over the lazy dog" under the 3-byte key "key" (`python hmac_hkdf.py`, `results/hmac.txt`):
>
> ```text
> K0 = key padded with zeros to 64 bytes:
>      0: 6b 65 79 00 00 00 00 00 00 00 00 00 00 00 00 00
>     16: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
>     32: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
>     48: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
> K0 XOR ipad (0x36 in every byte):
>      0: 5d 53 4f 36 36 36 36 36 36 36 36 36 36 36 36 36
>     ...
> K0 XOR opad (0x5c in every byte):
>      0: 37 39 25 5c 5c 5c 5c 5c 5c 5c 5c 5c 5c 5c 5c 5c
>     ...
>
> inner = SHA-256((K0 XOR ipad) || message), 107 bytes in, 2 compressions:
>   7ad04e5aa19eee72182c9a75ac71ba13833c53fc4dc8c815ceb7946d562e3631
> tag = SHA-256((K0 XOR opad) || inner), 96 bytes in, 2 compressions:
>   f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8
> compressions in total: 4 (2 depend only on the key and can be computed once)
> ```
>
> Check the first bytes: "k" is `0x6b`, and `0x6b` ⊕ `0x36` = `0x5d`; `0x6b` ⊕ `0x5c` = `0x37`. The inner input is
> 64 + 43 = 107 bytes, so it needs ⌈(107 + 9) / 64⌉ = 2 compressions; the outer input is 64 + 32 = 96 bytes, also 2.
> The selftest compares the experiment's HMAC with Python's `hmac` module for eight key lengths, including keys
> longer than 64 bytes.

**The cost.** HMAC costs three compressions more than a plain hash of the same message: one for the block K0 ⊕ ipad and
two for the outer hash. (The 43-byte message above takes 1 compression alone and 4 with HMAC.) But the first compression
of each hash depends only on the key: it processes the 64-byte block K0 ⊕ ipad or K0 ⊕ opad. An implementation that
authenticates many messages under one key computes these two chaining values once and stores them. Then a short message
costs two compressions, one inner and one outer.

**Why it is considered secure.** HMAC was designed with a security analysis by its authors (Bellare, Canetti and
Krawczyk, the authors of RFC 2104), which relates the security of HMAC to properties of the compression function used
as a keyed function, not to the collision resistance of the whole hash. We did not read that analysis itself; the
practical consequence is recorded in RFC 6151: the collisions of MD5 do not make HMAC-MD5 urgent to remove, "it may
not be urgent to remove HMAC-MD5 from the existing protocols", although "for a new protocol design, a ciphersuite
with HMAC-MD5 should not be included". RFC 6194 (2011) says of the other one: "there is no indication that attacks
on SHA-1 can be extended to HMAC-SHA-1"; NIST's retirement of SHA-1 by 2030 (Section 45.3) still argues for
HMAC-SHA-256 in new designs.

### 45.8.2 HKDF

A protocol needs several keys from one shared secret (Chapter 2, Section 2.7.4). The **HMAC-based key derivation
function (HKDF)** of RFC 5869 (May 2010) does this in two stages:

```text
HKDF-Extract(salt, IKM) = HMAC(salt, IKM)                       = PRK
HKDF-Expand(PRK, info, L):
   T(0) = empty string
   T(i) = HMAC(PRK, T(i−1) || info || i)     i = 1, 2, ... as one byte
   OKM  = first L bytes of T(1) || T(2) || ...    (L ≤ 255 × 32 for SHA-256)
```

- **IKM**, the input keying material, is the raw secret, for example an ECDH result. It may be unevenly distributed.
- **salt** is an optional public random value. If it is absent, HKDF uses 32 zero bytes. Extract concentrates the
  entropy of IKM into a 32-byte **pseudorandom key (PRK)**.
- **info** is a context string, such as a protocol name and the identities of both parties. It is domain separation:
  the same PRK with another info gives unrelated keys.
- **OKM**, the output keying material, is L bytes, cut into as many keys as the protocol needs.

> **Example. RFC 5869, Test Case 1.** 22 bytes of `0x0b` as IKM, the 13 bytes `00 01 ... 0c` as salt, the 10 bytes
> `f0 ... f9` as info, and L = 42. The experiment reproduces the RFC's values (`results/hmac.txt`):
>
> ```text
>   PRK  = 077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5
>   OKM  = 3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf
>          34007208d5b887185865
>   equal to the RFC: PRK True, OKM True
> ```
>
> L = 42 needs two blocks of Expand: T(1) gives 32 bytes and the first 10 bytes of T(2) complete the 42. The whole
> derivation costs one HMAC for Extract and two for Expand.

Where the book meets HKDF-SHA256: the discv5 handshake derives its session keys with `HKDF-Extract` and `HKDF-Expand`
"defined in [RFC 5869] using HMAC-SHA-256" (`discovery/discv5/discv5-theory.md`; Chapter 8). The Noise handshake of
libp2p, `Noise_XX_25519_ChaChaPoly_SHA256`, derives its keys with an HKDF built on HMAC-SHA256 (Chapters 6 and 17).

## 45.9 The sponge: a hash function from a permutation

### 45.9.1 The problem: a design without the chain's weaknesses

By 2007 the Merkle-Damgård chain had three known generic weaknesses, independent of the compression function inside:
length extension (Section 45.7), Joux's multicollisions (2004) and long-message second preimages (Kelsey and
Schneier, 2005; Section 45.13.2). All three come from the same fact: the chaining value is no larger than the
output. The SHA-3 competition invited new designs, and the winner replaced the chain with a different object.

**The idea.** Take a fixed, public, invertible function f on a large state of b bits. Split the state into two parts:
the **rate**, r bits, which the input and output touch, and the **capacity**, c bits, which they never touch, with
r + c = b. Then:

- **Absorbing.** XOR the first r bits of the padded message into the rate part of the state, and apply f to the
  whole state. Repeat for each further r bits of the message.
- **Squeezing.** Output the rate part of the state. If more output is needed, apply f and output the rate part
  again, as often as needed.

This is the **sponge construction**, introduced by Guido Bertoni, Joan Daemen, Michaël Peeters and Gilles Van Assche,
the team that designed Keccak. The function f is a permutation, so it has no secret and no key; the security comes
from the c bits that the attacker can neither read nor set directly.

```mermaid
flowchart LR
    Z(["state = 0<br/>r bits + c bits"]) --> X1["XOR block 1<br/>into the r bits"]
    X1 --> F1["f"]
    F1 --> X2["XOR block 2<br/>into the r bits"]
    X2 --> F2["f"]
    F2 --> O1(["output the r bits<br/>(first part of digest)"]):::shown
    F2 --> F3["f"]:::path
    F3 --> O2(["output the r bits<br/>again, if needed"]):::path
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows a message of two padded blocks. The first two calls of f are the absorbing phase. The thick box
is the first output, the rate part of the state after the last absorbing call. The dashed boxes are the squeezing
phase, needed only when the caller asks for more than r bits of output: Keccak-256 needs 256 bits and its rate is
1,088 bits, so it never reaches them, but SHAKE128 with a long output does.

### 45.9.2 Who chooses what

- **The standard** fixes the permutation (Keccak-p[1600, 24] for SHA-3 and SHAKE), the capacity c of each instance,
  and so the rate r = 1600 − c, the padding rule, and the domain bits (Section 45.11).
- **The caller** chooses the message and, for an **extendable-output function (XOF)** such as SHAKE128, the output
  length d in bits. The fixed-output functions SHA3-256 and Keccak-256 have d fixed.
- **The machine** holds the 1,600-bit state, 200 bytes, between calls of f. That is all it holds.

### 45.9.3 Why the capacity is the security parameter

An attacker can set the r rate bits to anything she likes before a call of f, by choosing the message. She cannot
set the c capacity bits; they are the result of earlier calls. The generic attack on a sponge looks for two inputs
that reach the same full state, or a state that she can reach from both directions. The Keccak team proved in 2008
that a sponge with a random permutation cannot be told apart from a random oracle with less than about 2^(c/2)
calls of f; this is the **indifferentiability** result. In practice it means: a sponge with capacity c resists every
generic attack up to about 2^(c/2) work, in addition to the limits that the output length d sets.

For the SHA-3 functions the standard chose c = 2d, twice the digest length: SHA3-256 has c = 512, so the generic
bound c/2 = 256 matches the preimage resistance that a 256-bit digest can have at most. Section 45.11.3 tells the
story of that choice.

Why does the sponge need no feed-forward? The Davies-Meyer feed-forward made the compression function one-way. In a
sponge the one-wayness comes from the hidden capacity: to run f backwards from an output, the attacker needs the full
state, and she sees only r of its b bits. For Keccak-256, the digest shows 256 of 1,600 bits.

### 45.9.4 The sponge in numbered steps

For a permutation f on b bits, a rate r, a padding rule pad and an output length d, FIPS 202 Algorithm 8 says, in
bytes for b = 1600:

1. **Pad.** Append the padding to the message so that its length is a multiple of r bytes (Section 45.11.1). Cut it
   into n blocks P0, ..., P(n−1) of r bytes.
2. **Initialise.** Set the 200-byte state S to all zeros.
3. **Absorb.** For each block Pi: S = f(S ⊕ (Pi || c/8 zero bytes)). The block is XORed into the first r bytes of the
   state; the last c/8 bytes are XORed with zeros, so they are unchanged.
4. **Squeeze.** Set Z to the first r bytes of S. While Z is shorter than d/8 bytes: S = f(S), and append the first r
   bytes of S to Z.
5. **Output** the first d/8 bytes of Z.

The cost is n calls of f to absorb plus ⌈(d/8) / r⌉ − 1 calls to squeeze (d/8 because d counts bits and r counts
bytes here). Section 45.14 does the arithmetic.

> **Design decision: a sponge, and Keccak, for SHA-3**
>
> - **The question.** NIST opened a public competition for a new hash function, SHA-3, in November 2007, and chose
>   the winner in October 2012. What should the new standard be built on?
> - **The options.** The 64 submissions included improved Merkle-Damgård designs with wide pipes, ARX designs close
>   in spirit to SHA-2 (BLAKE, Skein), and designs with new structures. The five finalists were BLAKE, Grøstl, JH,
>   Keccak and Skein.
> - **The choice and the reason.** Keccak. NIST's third-round report (NIST IR 7896, November 2012) explains the
>   choice: the decision "was based on a number of considerations, particularly security, performance, and the
>   desire for SHA-3 to complement the existing SHA-2 algorithms". Keccak "has a large security margin, good general
>   performance, excellent efficiency in hardware implementations, and a flexible design", and it was chosen
>   "because it relies on completely different architectural principles from those of SHA-2 for its security". The
>   report adds that "all five finalists would have made acceptable choices" and that, "Contrary to the fears
>   leading up to the SHA-3 Competition, SHA-2 has held up well".
> - **If we had chosen differently.** With BLAKE or Skein, SHA-3 would have been an ARX design like SHA-2, faster in
>   software on general processors, but exposed to the same families of attack if a breakthrough against ARX came.
>   NIST's argument was diversity. The price of Keccak is the one in Section 45.14: in software without special
>   instructions it is slower than SHA-2 and BLAKE2. Its strength in hardware and its low cost in bit-oriented proof
>   systems (Chapter 26) turned out to matter for Ethereum later.
> - **Status.** Standardised in FIPS 202 (August 2015). Keccak-256 with the original padding has been on Ethereum's
>   mainnet since the launch in July 2015 (Section 45.15.1).

## 45.10 Keccak-f[1600] step by step

### 45.10.1 The state and its index convention

Keccak-f[1600] works on a state of 1,600 bits. FIPS 202 arranges the bits in three dimensions: a 5 × 5 array of
**lanes**, each lane a word of w = 64 bits.

- x is the column, from 0 to 4.
- y is the row, from 0 to 4.
- z is the bit position inside a lane, from 0 to 63.

We write A[x, y] for the lane at column x and row y, and A[x, y, z] for bit z of that lane. All index arithmetic on x
and y is modulo 5, and on z modulo 64: the column to the left of x = 0 is x = 4. A **row** is the 5 bits with the
same y and z; a **column** is the 5 bits with the same x and z; a **slice** is the 25 bits with the same z.

The state is also a string of 1,600 bits, and FIPS 202 (Section 3.1.2) fixes the link:

```text
A[x, y, z] = S[64 × (5y + x) + z]
```

So the lanes follow each other in the string in the order (0,0), (1,0), (2,0), (3,0), (4,0), (0,1), (1,1), and so
on: x runs fastest, then y. We number the lanes i = x + 5y, from 0 to 24.

```mermaid
flowchart TD
    subgraph r0["row y = 0"]
        direction LR
        L0["(0,0) i=0<br/>bytes 0-7"]
        L1["(1,0) i=1<br/>bytes 8-15"]
        L2["(2,0) i=2"]
        L3["(3,0) i=3"]
        L4["(4,0) i=4"]
        L0 ~~~ L1 ~~~ L2 ~~~ L3 ~~~ L4
    end
    subgraph r1["row y = 1"]
        direction LR
        L5["(0,1) i=5"]
        L6["(1,1) i=6"]
        L7["(2,1) i=7"]
        L8["(3,1) i=8"]
        L9["(4,1) i=9"]
        L5 ~~~ L6 ~~~ L7 ~~~ L8 ~~~ L9
    end
    subgraph r2["row y = 2"]
        direction LR
        L10["(0,2) i=10"]
        L11["(1,2) i=11"]
        L12["(2,2) i=12"]
        L13["(3,2) i=13"]
        L14["(4,2) i=14"]
        L10 ~~~ L11 ~~~ L12 ~~~ L13 ~~~ L14
    end
    subgraph r3["row y = 3"]
        direction LR
        L15["(0,3) i=15"]
        L16["(1,3) i=16<br/>bytes 128-135"]:::shown
        L17["(2,3) i=17"]:::path
        L18["(3,3) i=18"]:::path
        L19["(4,3) i=19"]:::path
        L15 ~~~ L16 ~~~ L17 ~~~ L18 ~~~ L19
    end
    subgraph r4["row y = 4"]
        direction LR
        L20["(0,4) i=20"]:::path
        L21["(1,4) i=21"]:::path
        L22["(2,4) i=22"]:::path
        L23["(3,4) i=23"]:::path
        L24["(4,4) i=24<br/>bytes 192-199"]:::path
        L20 ~~~ L21 ~~~ L22 ~~~ L23 ~~~ L24
    end
    r0 ~~~ r1 ~~~ r2 ~~~ r3 ~~~ r4
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows the 25 lanes as FIPS 202 indexes them: each box is labelled (x, y) and its lane number i = x + 5y;
lane i holds bytes 8i to 8i + 7 of the state. For Keccak-256 and SHA3-256 the rate is 136 bytes, which is 17 lanes:
lanes 0 to 16 receive the message. Lane 16 (thick border) is the last rate lane, and the last padding byte lands in
its top byte. The eight dashed lanes, 17 to 24, are the 64-byte capacity, which the message never touches.

> **Common mistake.** "Lane A[x, y] is stored at A[5x + y]." Several early implementations, and some descriptions of
> Keccak, index the lanes as [x][y] in a two-dimensional array and then flatten it in the wrong order. FIPS 202's
> string order puts x first: lane (1, 0) holds bytes 8 to 15, and lane (0, 1) holds bytes 40 to 47. A transposed
> state gives wrong digests for every input, so the error shows up at the first test vector, but finding it costs
> time. Write the formula 64 × (5y + x) + z next to your array declaration.

### 45.10.2 From bytes to lanes: the little-endian convention

FIPS 202 defines its functions on bit strings, and gives a separate convention for bytes (Appendix B.1): within each
byte, the *first* bit of the bit string is the *least significant* bit of the byte. Combine this with the lane order
above, and you get the rule that every implementation uses:

**Lane i is the 8 bytes at offset 8i of the state, read as a little-endian 64-bit integer.**

Byte 8i is bits 0 to 7 of the lane, byte 8i + 1 is bits 8 to 15, and byte 8i + 7 is bits 56 to 63. On a
little-endian processor, an implementation can load a lane from memory with one instruction and no byte swapping;
that is why the Keccak team chose this order. On a big-endian processor, each lane must be byte-swapped on the way in
and out.

> **Example. The block of "abc" as lanes.** Keccak-256 pads "abc" to 136 bytes (Section 45.11): `61 62 63`, the domain
> and padding byte `01`, 131 zero bytes, and `80` in the last byte. The experiment shows the two non-zero lanes
> (`results/keccak256_abc.txt`):
>
> ```text
> non-zero bytes of the padded block (offset: value):
>   0: 61  1: 62  2: 63  3: 01  135: 80
>
> the block as lanes: lane (x,y) = bytes 8(x+5y) .. 8(x+5y)+7, little-endian;
> lanes 17..24 (x+5y >= 17) are the capacity and stay zero when absorbing
>   lane  0 (x=0,y=0), bytes 0..7: 61 62 63 01 00 00 00 00
>      read little-endian: 0x0000000001636261
>   lane 16 (x=1,y=3), bytes 128..135: 00 00 00 00 00 00 00 80
>      read little-endian: 0x8000000000000000
> ```
>
> Byte 135 is the last byte of lane 16 (bytes 128 to 135), so it is the most significant byte of that lane: the
> padding's final 1 bit is bit 63 of lane (1, 3). Lane 16 is at x = 16 mod 5 = 1 and y = 16 div 5 = 3.

### 45.10.3 The five steps of a round

A round of Keccak-f[1600] applies five step mappings, always in this order:

```text
Rnd(A, i) = ι( χ( π( ρ( θ(A) ) ) ), i)
```

They are named with Greek letters: θ (theta), ρ (rho), π (pi), χ (chi) and ι (iota). Each is simple. Their
combination, repeated 24 times, is the permutation. We take them one by one, each with its formula, a plain
description, a picture and what it contributes. Throughout, x and y are taken modulo 5 and z modulo 64.

```mermaid
flowchart LR
    A0(["A"]) --> T["θ<br/>columns"]
    T --> R["ρ<br/>rotate"]
    R --> P["π<br/>move"]
    P --> C["χ<br/>rows"]:::shown
    C --> I["ι<br/>constant"]
    I --> A1(["A after<br/>round i"])
    classDef shown stroke-width:4px
```

The picture shows the order of the five steps in one round: θ mixes columns, ρ rotates lanes, π moves lanes, χ works
on rows and ι adds a round constant. Only χ (thick border) is non-linear; the other four are
linear functions of the state bits (ι adds a constant, which is linear in the sense that matters here: it does not
multiply bits together).

### 45.10.4 θ (theta): mixing columns

**Formula** (FIPS 202, Algorithm 1):

```text
C[x]    = A[x,0] ⊕ A[x,1] ⊕ A[x,2] ⊕ A[x,3] ⊕ A[x,4]        (5 lanes per x)
D[x]    = C[x−1] ⊕ ROTL^1(C[x+1])
A′[x,y] = A[x,y] ⊕ D[x]                                   for all x, y
```

**In words.** For each column of five bits, compute its parity (the XOR of its bits). C[x] holds the parities of the
64 columns at position x, one per bit z. Then XOR into every bit two parities: that of the column to its left (x − 1,
same z) and that of the column to its right, one bit position lower (x + 1, z − 1). The rotation by 1 implements
"one position lower".

```mermaid
flowchart LR
    CL["column x−1<br/>at bit z<br/>(5 bits)"] --> PL["parity"]
    CR["column x+1<br/>at bit z−1<br/>(5 bits)"] --> PR["parity"]
    PL --> X["XOR"]
    PR --> X
    X --> B["each of the 5 bits<br/>of column x at bit z"]:::shown
    classDef shown stroke-width:4px
```

The picture shows where one bit's change comes from in θ. Each of the five bits of column x at position z (thick
box) receives the XOR of 10 bits: the five bits of the column to the left at the same position, and the five bits
of the column to the right one position lower.

**What it contributes: diffusion.** Without θ, the other steps would never move information between rows of
different y, except through π's lane moves. θ makes every bit depend on 11 bits of the input state (itself and the
10 bits of two columns). It is linear and cheap: 20 XORs form the five
column parities, 5 rotations and 5 XORs form the five words D, and 25 XORs add them to the lanes. A property of θ
matters for its security: if every column has even parity, θ changes nothing. The other steps are chosen so that such
states do not stay that way from round to round.

> **Example. θ on the block of "abc".** Only lanes (0,0) and (1,3) are non-zero, so C[0] = `0000000001636261` and C[1]
> = `8000000000000000`, and C[2] = C[3] = C[4] = 0. Then D[0] = C[4] ⊕ ROTL^1(C[1]): rotating `8000000000000000` left
> by 1 moves bit 63 to bit 0, so D[0] = `0000000000000001`. D[4] = C[3] ⊕ ROTL^1(C[0]) = `0000000002c6c4c2`, since a
> rotation left by one bit doubles `0x01636261`. The experiment prints all of them:
>
> ```text
> round 0, theta: column parities C[x] and D[x] = C[x-1] XOR rotl(C[x+1], 1)
>   x=0: C = 0000000001636261   D = 0000000000000001
>   x=1: C = 8000000000000000   D = 0000000001636261
>   x=2: C = 0000000000000000   D = 8000000000000000
>   x=3: C = 0000000000000000   D = 0000000000000000
>   x=4: C = 0000000000000000   D = 0000000002c6c4c2
> ```
>
> After θ, every lane in column x has D[x] XORed into it. So all five lanes of column 4 become `0000000002c6c4c2`, and
> lane (0,0) becomes `...01636261` ⊕ `...01` = `...01636260`.

### 45.10.5 ρ (rho): rotating each lane

**Formula** (FIPS 202, Algorithm 2): A′[x, y] = ROTL^r[x,y](A[x, y]), where the 25 offsets r[x, y] are:

Table 45.9 - The rotation offsets r[x, y] of ρ for w = 64 (FIPS 202, Table 2)

| | x = 0 | x = 1 | x = 2 | x = 3 | x = 4 |
|---|---|---|---|---|---|
| y = 0 | 0 | 1 | 62 | 28 | 27 |
| y = 1 | 36 | 44 | 6 | 55 | 20 |
| y = 2 | 3 | 10 | 43 | 25 | 39 |
| y = 3 | 41 | 45 | 15 | 21 | 8 |
| y = 4 | 18 | 2 | 61 | 56 | 14 |

**The rule that generates them.** Start at the lane (x, y) = (1, 0). For t = 0, 1, ..., 23: give the current lane the
offset (t + 1)(t + 2) / 2 modulo 64, then move to the lane (y, (2x + 3y) mod 5). Lane (0, 0) keeps offset 0. The
numbers (t + 1)(t + 2) / 2 are the triangular numbers 1, 3, 6, 10, 15, 21, ... The walk visits each of the other 24
lanes exactly once. The experiment derives the table this way (`results/constants.txt`):

```text
6. Keccak rho offsets: the walk (x,y) -> (y, 2x+3y mod 5) from (1,0)
    t  (x,y)  (t+1)(t+2)/2  mod 64
    0  (1,0)             1       1
    1  (0,2)             3       3
    2  (2,1)             6       6
    3  (1,2)            10      10
    4  (2,3)            15      15
    5  (3,3)            21      21
    6  (3,0)            28      28
    7  (0,1)            36      36
    8  (1,3)            45      45
    9  (3,1)            55      55
   10  (1,4)            66       2
   ...
   23  (1,1)           300      44
```

Check one step of the walk: from (1, 0), the next lane is (0, (2 · 1 + 3 · 0) mod 5) = (0, 2), and from there (2,
(0 + 6) mod 5) = (2, 1). The offset at t = 10 is 66 mod 64 = 2, which is r[1, 4] in Table 45.9.

**In words.** Each lane is rotated by its own fixed amount. The 25 amounts are all different modulo 64.

**What it contributes: diffusion along z.** θ mixes bits only between neighbouring columns at the same or adjacent
bit positions. Without ρ, a pattern in one slice (one z) would stay in one or two slices for ever. ρ moves each lane's
bits to a different position, so that the next θ mixes bits that started far apart. Why triangular numbers? The Keccak
team's reference document gives the rule, "The 25 translation constants are the values defined by i(i + 1)/2 modulo
the lane length", and the property that follows from it: the sequence runs through all residues, so "for lane
lengths 64 and 32, all translation constants are different". The purpose it names is "inter-slice dispersion.
Without it, diffusion between the slices would be very slow." (The document's i counts from 1, so its i(i + 1)/2 is
our (t + 1)(t + 2)/2.)

### 45.10.6 π (pi): moving the lanes

**Formula** (FIPS 202, Algorithm 3):

```text
A′[x, y] = A[(x + 3y) mod 5, x]
```

Read the other way round: the lane at (x, y) moves to position (y, (2x + 3y) mod 5). It is the same map as the walk
that generates the ρ offsets.

**In words.** π does not change any lane; it moves the 25 lanes to new positions. Lane (0, 0) stays in place. Every
other lane moves.

```mermaid
flowchart LR
    A10["lane (1,0)"] --> B02["goes to (0,2)"]
    A02["lane (0,2)"] --> B21["goes to (2,1)"]
    A21["lane (2,1)"] --> B12["goes to (1,2)"]
    A00["lane (0,0)"]:::shown --> B00["stays at (0,0)"]:::shown
    classDef shown stroke-width:4px
```

The picture shows four of the 25 moves of π. A lane at (x, y) goes to (y, 2x + 3y mod 5). The thick boxes show
the only lane that does not move.

**What it contributes: diffusion between rows.** The next step, χ, works on rows: on the five lanes with the same
y. π sends the five lanes of one row to five different rows, and the five
lanes of one column to five different rows and five different columns, so that the χ that follows combines lanes from
five different columns and rows.

### 45.10.7 χ (chi): the only non-linear step

**Formula** (FIPS 202, Algorithm 4):

```text
A′[x, y] = A[x, y] ⊕ ( ¬A[x+1, y] ∧ A[x+2, y] )
```

**In words.** For each row of five bits (fixed y and z), each bit is XORed with the AND of the negation of the next
bit and the bit after that, cyclically. On lanes, the step is five lines of code per row: one NOT, one AND and one
XOR per lane.

```mermaid
flowchart LR
    a1["bit x+1"] --> N["NOT"]
    N --> AND["AND"]
    a2["bit x+2"] --> AND
    AND --> X["XOR"]
    a0["bit x"] --> X
    X --> o["new bit x"]:::shown
    classDef shown stroke-width:4px
```

The picture shows how χ computes one new bit (thick box) from three bits of the same row.

**What it contributes: non-linearity, and nothing else could.** χ is the only step in which two bits are multiplied
(AND). Without χ, Keccak-f would be linear over GF(2): every output bit would be the XOR of a fixed set of input bits,
and anybody could invert it, or find collisions, by solving linear equations. χ has algebraic degree 2: each output
bit is a polynomial of degree 2 in the input bits. After n rounds the degree grows to at most 2^n in the forward
direction; the attacks of Section 45.13.3 exploit how slowly it grows in the first rounds.

χ is invertible on a row of 5 bits. The experiment checks all 32 row values and finds 32 different outputs
(`results/keccak_widths.txt`). A version of χ on a row of even length would not be invertible; the row length 5 is
odd. Because χ is invertible on every row, and θ, ρ, π and ι are invertible too, the whole round is a permutation.

### 45.10.8 ι (iota): breaking the symmetry

**Formula** (FIPS 202, Algorithm 6): A′[0, 0] = A[0, 0] ⊕ RC[i], where i is the round number. The other 24 lanes are
unchanged.

**In words.** Round i XORs a 64-bit constant RC[i] into the lane (0, 0). At most 7 bits of RC[i] are 1: the bits at
positions 0, 1, 3, 7, 15, 31 and 63.

**What it contributes: breaking symmetry.** θ, ρ, π and χ treat all slices in the same way, and every round is the same.
Without ι, a state whose 64 slices are all equal would keep that property through all 24 rounds (each of its lanes is
all zeros or all ones, so a rotation does not change it), and every round would be the same function, which invites
slide attacks that exploit self-similarity. ι gives each round a different, irregular constant, and so makes the rounds
different from each other.

**Where the constants come from.** Bit 2^j − 1 of RC[i], for j = 0 to 6, is the output bit rc(j + 7i) of a **linear
feedback shift register (LFSR)**: an 8-bit register that shifts one place per step and feeds back an XOR of some of
its bits. FIPS 202's Algorithm 5 defines rc(t) as the bit that the LFSR with the polynomial x^8 + x^6 + x^5 + x^4 + 1
outputs at step t:

1. If t mod 255 = 0, return 1.
2. Let R = `10000000` (eight bits, R[0] first).
3. For i from 1 to t mod 255: put a 0 in front of R (nine bits); set R[0] = R[0] ⊕ R[8], R[4] = R[4] ⊕ R[8],
   R[5] = R[5] ⊕ R[8], R[6] = R[6] ⊕ R[8]; drop R[8].
4. Return R[0].

Each round uses seven consecutive output bits: round i uses rc(7i) to rc(7i + 6). The experiment derives all 24
constants this way and asserts that they equal the published table:

```text
7. Keccak round constants from the LFSR x^8 + x^6 + x^5 + x^4 + 1
   rc(0..27) = 1000000 0101100 0111101 0000111
   RC[i] puts rc(7i + j) at bit 2^j - 1 (bits 0, 1, 3, 7, 15, 31, 63)
   RC[ 0] = 0x0000000000000001   rc(  0..  6) = 1000000
   RC[ 1] = 0x0000000000008082   rc(  7.. 13) = 0101100
   RC[ 2] = 0x800000000000808a   rc( 14.. 20) = 0111101
   RC[ 3] = 0x8000000080008000   rc( 21.. 27) = 0000111
```

Check RC[1]: the seven bits rc(7) to rc(13) are 0, 1, 0, 1, 1, 0, 0. They go to bits 0, 1, 3, 7, 15, 31 and 63, so
bits 1, 7 and 15 are set: 2^1 + 2^7 + 2^15 = 2 + 128 + 32,768 = 32,898 = `0x8082`.

Table 45.10 - The 24 round constants RC[0..23] of Keccak-f[1600] (FIPS 202 Section 3.2.5; Keccak team summary)

```text
RC[ 0] 0000000000000001  RC[ 1] 0000000000008082  RC[ 2] 800000000000808a
RC[ 3] 8000000080008000  RC[ 4] 000000000000808b  RC[ 5] 0000000080000001
RC[ 6] 8000000080008081  RC[ 7] 8000000000008009  RC[ 8] 000000000000008a
RC[ 9] 0000000000000088  RC[10] 0000000080008009  RC[11] 000000008000000a
RC[12] 000000008000808b  RC[13] 800000000000008b  RC[14] 8000000000008089
RC[15] 8000000000008003  RC[16] 8000000000008002  RC[17] 8000000000000080
RC[18] 000000000000800a  RC[19] 800000008000000a  RC[20] 8000000080008081
RC[21] 8000000000008080  RC[22] 0000000080000001  RC[23] 8000000080008008
```

### 45.10.9 The number of rounds and the smaller permutations

FIPS 202 defines a whole family, **Keccak-p[b, nr]**: the permutation on b bits with nr rounds, for b = 25 × w and
w = 2^l, l = 0 to 6. The lane width w is 1, 2, 4, 8, 16, 32 or 64 bits, so b is 25, 50, 100, 200, 400, 800 or 1,600.
The steps are the same, with z taken modulo w, the ρ offsets taken modulo w, and RC[i] cut to w bits (only the bits
2^j − 1 that exist in a w-bit lane, j = 0 to l).

**Keccak-f[b]** is Keccak-p[b, 12 + 2l]: the number of rounds that the designers specified for each width. For b =
1600, l = 6 and the number of rounds is 12 + 12 = 24. Keccak-p[b, nr] with fewer rounds uses the *last* nr rounds of
Keccak-f[b], numbered from 12 + 2l − nr to 12 + 2l − 1. So Keccak-p[1600, 12], the permutation of TurboSHAKE and
KangarooTwelve, runs rounds 12 to 23 with RC[12] to RC[23].

The experiment implements all seven widths (`results/keccak_widths.txt`):

```text
The seven Keccak-f permutations: b = 25 w, w = 2^l, rounds = 12 + 2 l
     b    w  l  rounds  first RC of the full rounds (hex, w bits)
    25    1  0      12  1 0 0 0 ...
    50    2  1      14  1 2 2 0 ...
   100    4  2      16  1 2 a 0 ...
   200    8  3      18  1 82 8a 0 ...
   400   16  4      20  1 8082 808a 8000 ...
   800   32  5      22  1 8082 808a 80008000 ...
  1600   64  6      24  1 8082 800000000000808a 8000000080008000 ...
```

The small widths are not used for hashing in any standard of this chapter. They exist so that cryptanalysts can
study the same design at a size where experiments are feasible, and for lightweight applications. The experiment's
self-test checks each width against a second, deliberately naive implementation that follows the bit formulas of
FIPS 202 literally.

> **Design decision: 24 rounds for Keccak-f[1600]**
>
> - **The question.** How many rounds should Keccak-f[1600] have? Decided in the submission of 2008 and changed in
>   2009, during the competition.
> - **The options.** Fewer rounds for speed (the original submission had 18), or more for a larger security margin.
> - **The choice and the reason.** 24, raised from 18 in September 2009. The Keccak team: "In September 2009 we have
>   increased the number of rounds from 18 to 24 in KECCAK-f[1600]. We took this decision after the publication of
>   a valid but non-threatening 16-round structural distinguisher". Their reference document names the trigger, the
>   zero-sum distinguishers of Aumasson and Meier, and the rule: the number of rounds went "from 12 + ℓ to 12 + 2ℓ",
>   because doubling the width lets a zero-sum distinguisher add about two rounds. The same note states the margin
>   they aimed for: "KECCAK-f has about twice as many rounds as strictly required for KECCAK to stand up to its
>   security claim", the result of their "wish to keep a safety margin against all distinguishers, irrespective of
>   their strength and applicability to KECCAK itself".
> - **If we had chosen differently.** With 18 rounds, each call would do 25 % less work (18 / 24 = 0.75; our
>   arithmetic). The best published collision attacks of Section 45.13.3 reach 5 rounds in practice and 6 rounds in
>   theory, so 18 rounds would still leave 12 rounds of margin, and the 16-round distinguisher that triggered the
>   change does not threaten the hash. With 12 rounds, the choice of TurboSHAKE and KangarooTwelve, the work halves
>   and the margin above the best theoretical collision attack is 6 rounds. The designers argue that 12 rounds are
>   enough for those functions (Section 45.11.4); the standard keeps 24.
> - **Status.** Standardised in FIPS 202 (2015). Keccak-256 on Ethereum uses the full 24 rounds.

> **Try it.** Compute a function selector yourself: `python -c "import keccak;
> print(keccak.selector('balanceOf(address)').hex())"` prints `70a08231`. Then compare `keccak.keccak256(b'')` with
> `keccak.sha3_256(b'')`: the same permutation, one different padding byte, two unrelated digests (Section 45.12.4).

### 45.10.10 Keccak-f[1600] in numbered steps

The whole permutation, on 25 lanes A[0..24] with A[x + 5y] = lane (x, y):

1. For round i = 0 to 23:
   1. **θ.** For x = 0 to 4: C[x] = A[x] ⊕ A[x+5] ⊕ A[x+10] ⊕ A[x+15] ⊕ A[x+20]. For x = 0 to 4:
      D[x] = C[(x+4) mod 5] ⊕ ROTL^1(C[(x+1) mod 5]). For every lane: A[x + 5y] = A[x + 5y] ⊕ D[x].
   2. **ρ.** For every lane: A[x + 5y] = ROTL^r[x,y](A[x + 5y]), with r from Table 45.9.
   3. **π.** B[x + 5y] = A[((x + 3y) mod 5) + 5x] for every x, y; then A = B.
   4. **χ.** For every row y and every x: B[x + 5y] = A[x + 5y] ⊕ (¬A[(x+1) mod 5 + 5y] ∧ A[(x+2) mod 5 + 5y]);
      then A = B.
   5. **ι.** A[0] = A[0] ⊕ RC[i].
2. Return A.

That is the full permutation. Real implementations merge ρ and π into one pass and unroll the loops; the experiment's
`keccak.py` keeps the five steps separate so that each can be printed.

## 45.11 Padding, domain bits and the instances

### 45.11.1 pad10*1 and the domain suffix

A sponge needs a padding rule that makes the message a multiple of r bits and is injective. Keccak uses **pad10*1**
(FIPS 202, Algorithm 9): append a 1 bit, then as many 0 bits as needed (possibly none), then a final 1 bit, so that
the total length is a multiple of r. At least two bits are always added. The final 1 bit in the last position of the
block has a purpose of its own: it makes the padding of instances with different rates different, so that two Keccak
instances with different r behave as different functions (the Keccak team calls the rule "multi-rate padding").

FIPS 202 adds, before the padding, a few **domain bits** that depend on the instance:

```text
SHA3-256(M)     = KECCAK[512](M || 01, 256)
SHAKE128(M, d)  = KECCAK[256](M || 1111, d)
cSHAKE128(...)  = KECCAK[256](... || 00, L)          (NIST SP 800-185)
Keccak-256(M)   = KECCAK[512](M, 256)                (no suffix)
```

Here KECCAK[c] is the sponge with Keccak-p[1600, 24], pad10*1 and rate 1600 − c. The bit strings `01`, `1111` and
`00` are appended to the message in the order written, first bit first.

**On bytes.** Every real message is a whole number of bytes, so the domain bits and the first 1 of pad10*1 always
fall into the byte that follows the message, and the final 1 of pad10*1 falls into the last byte of the block.
Remember the bit order of Section 45.10.2: the first bit of a byte is its least significant bit. So the domain bits
`01` followed by the padding bit 1 are the bits 0, 1, 1 from the bottom of the byte: `0b00000110` = `0x06`. The
experiment prints the four cases (`python keccak.py`, `results/keccak_padding.txt`):

```text
the bits of the suffix byte, least significant bit first (FIPS 202 bit order):
  Keccak  0x01 = bits 10000000  (domain bits + first pad bit: 1)
  SHA-3   0x06 = bits 01100000  (domain bits + first pad bit: 01 1)
  SHAKE   0x1f = bits 11111000  (domain bits + first pad bit: 1111 1)
  cSHAKE  0x04 = bits 00100000  (domain bits + first pad bit: 00 1)
```

The final padding bit is the last bit of the block, which is the most significant bit of the last byte: `0x80`. So the
byte-level rule is:

1. Let q = r/8 − (m mod r/8), where m is the message length in bytes and r/8 the rate in bytes. q is between 1 and
   r/8: at least one byte of padding is always added.
2. If q = 1, append the single byte suffix ⊕ `0x80`: `0x81` for Keccak, `0x86` for SHA-3, `0x9F` for SHAKE, `0x84` for
   cSHAKE.
3. If q ≥ 2, append the suffix byte, then q − 2 zero bytes, then `0x80`.

FIPS 202's Table 6 (Appendix B.2) gives the same values for SHA-3 (`0x86`; `0x06 80`; `0x06 00 ... 00 80`) and SHAKE
(`0x9F`; `0x1F 80`; `0x1F 00 ... 00 80`). The experiment shows the edge cases for each instance, at a message length
of 0 bytes, of r/8 − 2 and r/8 − 1 bytes (the last lengths that fit into one block) and of exactly r/8 bytes:

```text
Sponge padding on bytes: domain bits + pad10*1 (rate r bytes)
  instance     suffix  rate  len   padding bytes (first ... last)       blocks
  Keccak-256   0x01    136    0   01 00 x 134 80                      1
  Keccak-256   0x01    136  134   01 80                               1
  Keccak-256   0x01    136  135   81                                  1
  Keccak-256   0x01    136  136   01 00 x 134 80                      2
  SHA3-256     0x06    136    0   06 00 x 134 80                      1
  SHA3-256     0x06    136  134   06 80                               1
  SHA3-256     0x06    136  135   86                                  1
  SHA3-256     0x06    136  136   06 00 x 134 80                      2
  SHAKE128     0x1f    168    0   1f 00 x 166 80                      1
  SHAKE128     0x1f    168  166   1f 80                               1
  SHAKE128     0x1f    168  167   9f                                  1
  SHAKE128     0x1f    168  168   1f 00 x 166 80                      2
  cSHAKE128    0x04    168    0   04 00 x 166 80                      1
  cSHAKE128    0x04    168  166   04 80                               1
  cSHAKE128    0x04    168  167   84                                  1
  cSHAKE128    0x04    168  168   04 00 x 166 80                      2
```

Compare with SHA-256. SHA-256 needs 9 free bytes in the last block (`0x80` and the 8-byte length), so a 56-byte
message already needs two blocks. A sponge needs only one free byte: a message of 135 bytes still fits into one
Keccak-256 block. A message of exactly 136 bytes needs a second block that holds only padding. The sponge has no
length field at all; the final 1 bit marks the end, and that is enough for injectivity.

So the number of permutations to absorb a message of m bytes is

```text
blocks(m) = ⌊m / (r/8)⌋ + 1          (Keccak-256, SHA3-256: r/8 = 136)
```

which is the formula that Chapter 26 uses for leanXMSS: "a k-byte input costs ⌊k/136⌋ + 1 permutations".

> **Common mistake.** "Keccak-256 pads with `0x01` and SHA3-256 with `0x06`, so I add `0x06` to the end of the
> message and call my Keccak-256." The suffix byte is not "added to the end": it shares its byte with the first
> padding bit, and when q = 1 it also shares that byte with the last padding bit (`0x86`, not `0x06 0x80`). An
> implementation that appends `0x06` and then pads separately gets the right answer for most lengths and a wrong one
> when the message length is 135 modulo 136. Test that length.

> **Design decision: a domain suffix in SHA-3, and none in Keccak-256**
>
> - **The question.** Should the standardised Keccak instances append instance-specific bits to the message? Decided
>   between 2013 and the draft FIPS 202 of May 2014.
> - **The options.** (a) Standardise Keccak as submitted, with only pad10*1. (b) Append a few bits that name the
>   instance, following the Keccak team's coding scheme Sakura.
> - **The choice and the reason.** (b). FIPS 202 says: "The suffix supports domain separation; i.e., it
>   distinguishes the inputs to KECCAK[c] arising from the SHA-3 hash functions from the inputs arising from the
>   SHA-3 XOFs ... as well as other domains that may be defined in the future." The Keccak team gave two purposes:
>   domain separation between instances "even if they share the same capacity", and "to accomodate tree hashing in
>   the future". They also argued that a suffix does not reduce security, because Keccak(M || suffix) only restricts
>   the inputs of Keccak(M). John Kelsey's message of 1 November 2013 announced that "All these SHA3/SHAKE hashes will
>   incorporate the Keccak team's Sakura padding."
> - **If we had chosen differently.** Without suffixes, SHA3-256 and SHAKE256 would be the same function for the
>   first 256 bits of output: both use c = 512 and the rate 136 bytes. SHAKE256(M, 256) would equal SHA3-256(M), and a
>   protocol that used one as a hash and the other as a key stream could leak one through the other. The cost of the
>   choice fell on early adopters. Original Keccak-256, which Ethereum had already adopted, differs from SHA3-256 in
>   every output, and every Ethereum developer must know which one a library calls "sha3" (Section 45.15.1).
> - **Status.** Standardised in FIPS 202 (August 2015) and continued in SP 800-185 (`00` for cSHAKE) and RFC 9861
>   (a domain byte D for TurboSHAKE).

> **Try it.** `keccak.pad(134, 136, 0x06).hex()` returns `0680` and `keccak.pad(135, 136, 0x06).hex()` returns
> `86`: the two edge cases of step 2 and step 3 above. Run the self-test after changing the suffix of `sha3_256` in
> `keccak.py` to see the comparison with `hashlib` fail.

### 45.11.2 The instances

Table 45.11 - The Keccak instances of this chapter. Rate and capacity in bits (bytes); security strengths in bits
from FIPS 202 Table 4, SP 800-185 Section 8.1 and RFC 9861; for Keccak-256 and Keccak-512 from the same sponge bound
(our application of it)

| Instance | Permutation | Suffix | Rate r | Capacity c | Output | Collision | Preimage |
|---|---|---|---|---|---|---|---|
| Keccak-256 (Ethereum) | Keccak-f[1600] | none (`0x01`) | 1,088 (136) | 512 | 256 bits | 128 | 256 |
| Keccak-512 | Keccak-f[1600] | none (`0x01`) | 576 (72) | 1,024 | 512 bits | 256 | 512 |
| SHA3-224 | Keccak-f[1600] | `01` (`0x06`) | 1,152 (144) | 448 | 224 bits | 112 | 224 |
| SHA3-256 | Keccak-f[1600] | `01` (`0x06`) | 1,088 (136) | 512 | 256 bits | 128 | 256 |
| SHA3-384 | Keccak-f[1600] | `01` (`0x06`) | 832 (104) | 768 | 384 bits | 192 | 384 |
| SHA3-512 | Keccak-f[1600] | `01` (`0x06`) | 576 (72) | 1,024 | 512 bits | 256 | 512 |
| SHAKE128 | Keccak-f[1600] | `1111` (`0x1F`) | 1,344 (168) | 256 | any d | min(d/2, 128) | ≥ min(d, 128) |
| SHAKE256 | Keccak-f[1600] | `1111` (`0x1F`) | 1,088 (136) | 512 | any d | min(d/2, 256) | ≥ min(d, 256) |
| cSHAKE128, KMAC128, TupleHash128, ParallelHash128 | Keccak-f[1600] | `00` (`0x04`) | 1,344 (168) | 256 | any L | 128 (generic) | 128 (generic) |
| cSHAKE256, KMAC256, TupleHash256, ParallelHash256 | Keccak-f[1600] | `00` (`0x04`) | 1,088 (136) | 512 | any L | 256 (generic) | 256 (generic) |
| TurboSHAKE128, KT128 | Keccak-p[1600, 12] | byte D, default `0x1F` | 1,344 (168) | 256 | any | 128 | 128 |
| TurboSHAKE256, KT256 | Keccak-p[1600, 12] | byte D, default `0x1F` | 1,088 (136) | 512 | any | 256 | 256 |

Three things stand out. Keccak-256 and SHA3-256 have the same rate, capacity and permutation; only the suffix differs,
so they cost the same. SHA3-512 has a much smaller rate than SHA3-256 (72 against 136 bytes), because its capacity
is 1,024 bits; it needs almost twice as many permutations per byte (Section 45.14). And SHAKE128, with c = 256, has
the largest rate of all: 168 bytes per permutation.

### 45.11.3 The capacity dispute of 2013

The capacities in Table 45.11 were not obvious. In 2013 they were the subject of the most public dispute in the
history of the standard.

> **Design decision: the capacity of SHA3-224 to SHA3-512**
>
> - **The question.** Which capacity c should each fixed-length SHA-3 function have? Debated between February and
>   November 2013.
> - **The options.** (a) c = 2d, as in the Keccak submission: 448, 512, 768 and 1,024 bits for d = 224, 256, 384 and
>   512. The generic preimage bound c/2 then equals the output length d. (b) Two capacities, c = 256 for d = 224 and
>   256, and c = 512 for d = 384 and 512, so that each function has one security level, 128 or 256 bits, against all
>   attacks. (c) c = 512 for all four functions, the Keccak team's compromise of 30 September 2013.
> - **The choice and the reason.** First (b): it was, in the Keccak team's words, "the result of discussions between
>   the NIST hash team and us, when we visited them in February", and John Kelsey of NIST presented it at CT-RSA,
>   Eurocrypt and CHES 2013. The Keccak team's argument for it: c = 2d had been set only to meet the competition's
>   preimage requirement and "is also a waste of resources", and "claiming or relying on security strength levels
>   above 256 bits is meaningless". The proposal met public criticism, including the charge that NIST had made
>   internal changes to Keccak; the Keccak team answered that NIST's proposal "is a subset of the Keccak family" and
>   "cannot contain internal changes to the algorithm". On 1 November 2013 NIST returned to (a). Kelsey wrote that
>   NIST was "comfortable with that version on technical grounds, but the feedback we've gotten indicates that a lot
>   of the crypto community is not comfortable with it", that "it seems safest to have drop-in replacements that
>   give identical or superior security guarantees to the SHA2 hashes", and that "many people have objected to
>   changing the security requirements". The draft FIPS 202 of May 2014 fixed c = 2d.
> - **If we had chosen differently.** With (b), SHA3-256 would have c = 256 and a rate of 168 bytes instead of 136:
>   about 19 % fewer permutations per byte (136 / 168 = 0.81), and its preimage resistance would be 128 bits instead
>   of 256. With c = 1,024 for SHA3-512 as chosen, SHA3-512 processes only 72 bytes per permutation; option (c) would
>   have given it 136. The variable-length functions kept the levels approach: SHAKE128 has c = 256 and SHAKE256
>   c = 512, exactly as Kelsey's message of November 2013 planned.
> - **Status.** FIPS 202 (August 2015): c = 2d for SHA3-224 to SHA3-512; c = 256 and 512 for SHAKE128 and SHAKE256.

The dispute matters for Ethereum's choice of function only indirectly: Ethereum's Keccak-256 has c = 512, the
submitted value, which is also the final value for SHA3-256. The two functions differ only in the suffix.

### 45.11.4 The functions of SP 800-185 and RFC 9861

**cSHAKE** (customizable SHAKE) adds two strings to SHAKE: a function name N, reserved for NIST, and a customization
string S, free for the user. SP 800-185 defines cSHAKE128(X, L, N, S) as SHAKE128(X, L) when N and S are both
empty, and otherwise as

```text
KECCAK[256]( bytepad(encode_string(N) || encode_string(S), 168)
             || X || 00, L )
```

The helper functions encode lengths without ambiguity. left_encode(x) writes the number x as a byte count followed by
the big-endian bytes of x; encode_string(S) is left_encode(the bit length of S) followed by S; bytepad(X, w) puts
left_encode(w) in front of X and zero bytes after it up to a multiple of w bytes. The effect: N and S fill whole
blocks of the rate before the message starts, and two different (N, S) pairs give two unrelated functions. The
experiment checks that cSHAKE with empty N and S equals SHAKE (`selftest.py`).

**KMAC** is a MAC built on cSHAKE: KMAC128(K, X, L, S) = cSHAKE128(bytepad(encode_string(K), 168) || X ||
right_encode(L), L, "KMAC", S), where right_encode writes the byte count after the number. The key fills a whole
block of its own. Because a sponge has no length extension, KMAC needs only one pass, where HMAC needs two hashes.

**TupleHash** hashes a list of strings so that ("ab", "c") and ("a", "bc") give different results: each string goes
in with its length (encode_string), and N = "TupleHash". **ParallelHash** cuts a long message into blocks of B bytes,
hashes each block with cSHAKE independently (so the blocks can be processed in parallel), and hashes the list of
block results with N = "ParallelHash".

**TurboSHAKE** (RFC 9861) is SHAKE with 12 rounds instead of 24 and a domain byte D chosen by the caller, "in the
range [`01`, `02`, .. , `7F`]", with "By default, the domain separation byte is `1F`"; the RFC states that
"TurboSHAKE(M, D1, L1) and TurboSHAKE(M, D2, L2) yield independent hashes of M" for distinct D. **KangarooTwelve**
(KT128 and KT256 in RFC 9861) is a tree hash on top of TurboSHAKE. It splits the input S (the message, a customization
string and its length) into chunks of 8,192 bytes. If S has at most 8,192 bytes, the KT128 result is TurboSHAKE128(S,
`07`, L). Otherwise each chunk after the first is hashed on its own to a 32-byte chaining value with domain byte `0B`,
and a final node, the first chunk followed by `03 00 00 00 00 00 00 00`, the chaining values, the encoded number of
chaining values and `FF FF`, is hashed with domain byte `06`. KT256 has the same structure on TurboSHAKE256 with 64-byte
chaining values. The chunks can be hashed in parallel, on several cores or with vector instructions.

None of these functions is used by Ethereum's protocols today. They matter to an engineer for two reasons: they show
how the sponge gives MACs and tree hashes without extra constructions, and TurboSHAKE shows the Keccak team's own view
that 12 rounds of Keccak-p[1600] are enough for a hash function.

## 45.12 Worked example: Keccak-256 of "" and of "abc"

### 45.12.1 The empty string

The empty message is 0 bytes, so q = 136 and the padded block is `01`, 134 zero bytes, `80`. As lanes (Section
45.10.2): lane 0 = `0x0000000000000001` and lane 16 = `0x8000000000000000`; all other lanes are zero. The state before
the first round is this block XORed into the zero state, so it is the block itself. The experiment prints each step of
round 0 (`python keccak.py`, `results/keccak256_empty.txt`). Each state is shown as five rows y = 0 to 4; each row is
split over two lines, lanes x = 0 to 2 on the first, x = 3 and 4 on the second.

```text
state before the permutation (zero state XOR the block):
  y=0  x=0..2  0000000000000001 0000000000000000 0000000000000000
       x=3..4  0000000000000000 0000000000000000
  y=1  x=0..2  0000000000000000 0000000000000000 0000000000000000
       x=3..4  0000000000000000 0000000000000000
  y=2  x=0..2  0000000000000000 0000000000000000 0000000000000000
       x=3..4  0000000000000000 0000000000000000
  y=3  x=0..2  0000000000000000 8000000000000000 0000000000000000
       x=3..4  0000000000000000 0000000000000000
  y=4  x=0..2  0000000000000000 0000000000000000 0000000000000000
       x=3..4  0000000000000000 0000000000000000

round 0, theta: column parities C[x] and D[x] = C[x-1] XOR rotl(C[x+1], 1)
  x=0: C = 0000000000000001   D = 0000000000000001
  x=1: C = 8000000000000000   D = 0000000000000001
  x=2: C = 0000000000000000   D = 8000000000000000
  x=3: C = 0000000000000000   D = 0000000000000000
  x=4: C = 0000000000000000   D = 0000000000000002

round 0, after theta:
  y=0  x=0..2  0000000000000000 0000000000000001 8000000000000000
       x=3..4  0000000000000000 0000000000000002
  y=1  x=0..2  0000000000000001 0000000000000001 8000000000000000
       x=3..4  0000000000000000 0000000000000002
  y=2  x=0..2  0000000000000001 0000000000000001 8000000000000000
       x=3..4  0000000000000000 0000000000000002
  y=3  x=0..2  0000000000000001 8000000000000001 8000000000000000
       x=3..4  0000000000000000 0000000000000002
  y=4  x=0..2  0000000000000001 0000000000000001 8000000000000000
       x=3..4  0000000000000000 0000000000000002
```

Check θ by hand. D[0] = C[4] ⊕ ROTL^1(C[1]) = 0 ⊕ ROTL^1(`8000000000000000`) = `0000000000000001`: the top bit
wraps around to bit 0. D[1] = C[0] ⊕ ROTL^1(C[2]) = `...01`. D[2] = C[1] ⊕ ROTL^1(C[3]) = `8000...`. D[4] = C[3] ⊕
ROTL^1(C[0]) = `...02`. Each column x then gets D[x] in all five lanes. Lane (0, 0) was `...01` and becomes
`...01` ⊕ `...01` = 0. Lane (1, 3) was `8000...00` and becomes `8000...01`. Two non-zero lanes became 19 non-zero
lanes, and three set bits became 20: that is the diffusion of θ.

```text
round 0, after rho:
  y=0  x=0..2  0000000000000000 0000000000000002 2000000000000000
       x=3..4  0000000000000000 0000000010000000
  y=1  x=0..2  0000001000000000 0000100000000000 0000000000000020
       x=3..4  0000000000000000 0000000000200000
  y=2  x=0..2  0000000000000008 0000000000000400 0000040000000000
       x=3..4  0000000000000000 0000010000000000
  y=3  x=0..2  0000020000000000 0000300000000000 0000000000004000
       x=3..4  0000000000000000 0000000000000200
  y=4  x=0..2  0000000000040000 0000000000000004 1000000000000000
       x=3..4  0000000000000000 0000000000008000
```

Check ρ. Lane (1, 0) has offset 1: `...01` becomes `...02`. Lane (4, 0) has offset 27: `...02` = 2^1 becomes 2^28 =
`0000000010000000`. Lane (1, 3) has offset 45: its bit 0 moves to bit 45 and its bit 63 to bit (63 + 45) mod 64 = 44, so
it becomes 2^45 + 2^44 = `0000300000000000`. Now the 20 single bits sit at 19 different positions z (only 44 occurs
twice).

```text
round 0, after pi:
  y=0  x=0..2  0000000000000000 0000100000000000 0000040000000000
       x=3..4  0000000000000000 0000000000008000
  y=1  x=0..2  0000000000000000 0000000000200000 0000000000000008
       x=3..4  0000300000000000 1000000000000000
  y=2  x=0..2  0000000000000002 0000000000000020 0000000000000000
       x=3..4  0000000000000200 0000000000040000
  y=3  x=0..2  0000000010000000 0000001000000000 0000000000000400
       x=3..4  0000000000004000 0000000000000000
  y=4  x=0..2  2000000000000000 0000000000000000 0000010000000000
       x=3..4  0000020000000000 0000000000000004
```

Check π. The new lane (1, 0) is the old lane ((1 + 3 · 0) mod 5, 1) = (1, 1), which held `0000100000000000`. The new
lane (2, 0) is the old (2, 2), `0000040000000000`. The new lane (0, 1) is the old ((0 + 3) mod 5, 0) = (3, 0), which
held 0.

```text
round 0, after chi:
  y=0  x=0..2  0000040000000000 0000100000000000 0000040000008000
       x=3..4  0000000000000000 0000100000008000
  ...
round 0, after iota (RC[0] = 0x0000000000000001 XORed into lane (0,0)):
  y=0  x=0..2  0000040000000001 0000100000000000 0000040000008000
       x=3..4  0000000000000000 0000100000008000
  y=1  x=0..2  0000000000000008 0000300000200000 1000000000000008
       x=3..4  0000300000000000 1000000000200000
  y=2  x=0..2  0000000000000002 0000000000000220 0000000000040000
       x=3..4  0000000000000202 0000000000040020
  y=3  x=0..2  0000000010000400 0000001000004000 0000000000000400
       x=3..4  0000000010004000 0000001000000000
  y=4  x=0..2  2000010000000000 0000020000000000 0000010000000004
       x=3..4  2000020000000000 0000000000000004
```

Check χ on lane (0, 0): A[0,0] ⊕ (¬A[1,0] ∧ A[2,0]) = 0 ⊕ (¬`0000100000000000` ∧ `0000040000000000`) =
`0000040000000000`, because bit 42 is set in A[2,0] and not in A[1,0]. Then ι XORs RC[0] = 1 into the same lane:
`0000040000000001`. ι changes only lane (0, 0); the other 24 lanes are χ's output, which the file shows in full.
This is the state after round 0. After 23 more rounds:

```text
after round 23 (the end of Keccak-f[1600]):
  y=0  x=0..2  3c23f7860146d2c5 c003c7dcb27d7e92 3b2782ca53b600e5
       x=3..4  70a4855d04d8fa7b 74a97cd82c9abb3d
  y=1  x=0..2  cb9b1161ecb0a2b9 1f2211c4c0f9ed5c 820dc6175fa24161
       x=3..4  81babfbcab8046d2 b1d551b7242b765b
  y=2  x=0..2  3cf26d5eba2553e8 3bce6a98fe5b7210 ba7d9fa73545d2a2
       x=3..4  fa0d3cd3b03b15bb 3bfed7eb12c7ce09
  y=3  x=0..2  eb829c854e19a949 1b5d1a6545a611ff 064146f400e16b72
       x=3..4  fe8734e16471ab9f 9c3088bdeebb0936
  y=4  x=0..2  dee8b8eca7b2acba 163b62b71dcf4521 6b571b9910726d91
       x=3..4  b7fa22cf622318be a3fe1af7779fafd7

squeeze: the first 32 bytes of the state = lanes 0..3, little-endian
  lane 0 = 0x3c23f7860146d2c5 -> bytes c5 d2 46 01 86 f7 23 3c
  lane 1 = 0xc003c7dcb27d7e92 -> bytes 92 7e 7d b2 dc c7 03 c0
  lane 2 = 0x3b2782ca53b600e5 -> bytes e5 00 b6 53 ca 82 27 3b
  lane 3 = 0x70a4855d04d8fa7b -> bytes 7b fa d8 04 5d 85 a4 70

Keccak-256 digest:
  c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470
permutation calls: 1

for comparison, SHA3-256 (suffix 0x06) of the same input:
  a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a
```

The digest is the first 32 bytes of the state: lanes (0,0), (1,0), (2,0) and (3,0), each written little-endian. Lane
0 is `0x3c23f7860146d2c5`, and its bytes from the lowest are `c5 d2 46 01 86 f7 23 3c`: the first eight bytes of the
digest. The result `c5d24601...` is the Keccak-256 of the empty string that every Ethereum developer meets: EIP-1052
states that "The `EXTCODEHASH` of the account without code is" exactly this value. The other 21 lanes, 168 bytes, stay
inside the state.

### 45.12.2 "abc"

For "abc" the padded block is `61 62 63 01`, 131 zero bytes, `80`, and lane 0 is `0x0000000001636261` (Section
45.10.2). Section 45.10.4 showed θ for this block. The full trace is in `results/keccak256_abc.txt`; here are the
state after round 0, after round 1 and after round 23, and the digest:

```text
round 0, after iota (RC[0] = 0x0000000000000001 XORed into lane (0,0)):
  y=0  x=0..2  0000040001636261 3626100000000016 000004b1b1308000
       x=3..4  0000000000436260 362610b1b1308016
  y=1  x=0..2  0000000000000008 6c4c1c6c4c200024 1000000000000008
       x=3..4  6c4c30000000002c 10002c6c4c200000
  y=2  x=0..2  0000000002c6c4c2 00000002c6c4c220 0000000000000000
       x=3..4  00000002c40606c2 0000000000040020
  y=3  x=0..2  001636239d898400 0000001000004000 000000058d898400
       x=3..4  0016362610004000 0000001000000000
  y=4  x=0..2  4362610000000001 0000020000000000 63626100058d8985
       x=3..4  2000020000000000 00000000058d8984

after round 1:
  y=0  x=0..2  b6b21630dc026e64 52ba4c56c5443c02 ded88d32d221a9bb
       x=3..4  535904cb1907aa56 e991b3eb3a57a2ac
  y=1  x=0..2  eb855fc9f3e0a146 c8dc57e61ea49e20 c79089c798424af5
       x=3..4  27b647be0009fc0a 744d8cf0e8f16279
  y=2  x=0..2  6f3510a79cc66f45 1723ff0092b34376 5e59853074605839
       x=3..4  918e737fd5e1ebc6 94433808356fc6f1
  y=3  x=0..2  90a84b0c6728e506 d4188ab88f232267 2a670ca60fa64406
       x=3..4  11d916f3e7a3c06f ac1fbeff27ca0496
  y=4  x=0..2  bca7ccc0ecc6a273 d1aab11697c8054e 0870bd6f6841f1f6
       x=3..4  9326ada5ccef36e0 d4ca5839a234e7ce

after round 23 (the end of Keccak-f[1600]):
  y=0  x=0..2  4fa945ea7a65034e 67d6c826a87bd4c7 36a0643ae3e6d1c0
       x=3..4  456c2da18ff544ec bba2151eac382c81
  ...
squeeze: the first 32 bytes of the state = lanes 0..3, little-endian
  lane 0 = 0x4fa945ea7a65034e -> bytes 4e 03 65 7a ea 45 a9 4f
  lane 1 = 0x67d6c826a87bd4c7 -> bytes c7 d4 7b a8 26 c8 d6 67
  lane 2 = 0x36a0643ae3e6d1c0 -> bytes c0 d1 e6 e3 3a 64 a0 36
  lane 3 = 0x456c2da18ff544ec -> bytes ec 44 f5 8f a1 2d 6c 45

Keccak-256 digest:
  4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45
permutation calls: 1

for comparison, SHA3-256 (suffix 0x06) of the same input:
  3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532
```

After round 0, the message bytes `63 62 61` are still visible in several lanes (`0x01636261` shifted and rotated):
one round mixes only locally. After round 1 no lane shows the pattern of the message any more. The remaining 22
rounds are the margin against the cleverer attacks of Section 45.13.3.

The experiment also checks a third value, which every Solidity developer knows: the **function selector** of
`transfer(address,uint256)`, the first 4 bytes of the Keccak-256 of that text, is `a9059cbb` (`selftest.py`). A
library that computes SHA3-256 instead gives another selector, and every contract call fails.

### 45.12.3 Why a sponge has no length extension

Mallory's attack of Section 45.7 needs the full state after the last block. The Keccak-256 digest is 32 of the 200
state bytes: lanes 0 to 3. To continue the sponge, she needs the other 168 bytes, including the 64 capacity bytes,
which no output ever shows. Guessing them costs about 2^(8 × 168) tries; even the capacity alone is 2^512. The
experiment tried the attack with the unseen bytes set to zero, and Bob rejected the forged tag (Section 45.7.3). So a
**secret-prefix MAC**, Keccak-256(k || m), is not open to length extension. KMAC (Section 45.11.4) is the
standardised form of that idea. The RLPx frame MAC of Chapter 9 also keeps a Keccak-256 state running and reads
digests from copies of it.

### 45.12.4 Why SHA3-256("") differs from Keccak-256(""), and what it has cost

The two digests of the empty string above share nothing: `c5d24601...` for Keccak-256 and `a7ffc6f8...` for
SHA3-256. The only difference in the computation is one byte of the padded block, `0x01` against `0x06`, and 24 rounds
of Keccak-f turn that one byte into an unrelated digest.

The cost of the difference has been confusion, documented in Ethereum's own record:

- The EVM opcode `0x20` was originally named `SHA3`, although it computes Keccak-256. EIP-1803 (status Stagnant)
  proposed "`SHA3` (`0x20`) to `KECCAK256`", with five other renamings, "to reflect their true meaning", and notes
  that the renaming had been proposed before, in EIP-59. go-ethereum's code uses
  the name `KECCAK256` for the opcode (for example `vm.KECCAK256` in its tracers).
- Solidity offered `sha3()` as an alias of `keccak256()` until version 0.5.0, whose list of breaking changes says
  "sha3 is now disallowed (in favor of keccak256)".
- In the 2019 debate about the consensus layer's hash, a client developer objected: "Keccak256 vs SHA3-256 is already
  confusing in Eth1 and now we're adding SHA2-256" (consensus-specs issue 612).
- Chapter 2 warns that "A library call named `sha3_256` usually computes the FIPS version and gives wrong Ethereum
  hashes". Python's `hashlib.sha3_256` is such a call. The experiment's self-test checks its own SHA3-256 against
  `hashlib` and asserts that Keccak-256("") and SHA3-256("") differ.

The sources we read record no loss of funds caused by the confusion. They record the renaming of an opcode and a
language function, and a standing warning.

## 45.13 Security: what the functions promise and how much of it is left

### 45.13.1 The generic bounds

A **generic attack** works against any function with the same output length, because it treats the function as a
black box. It sets the upper limit for what a hash function can promise. Three numbers matter, for an output of d
bits:

1. **Preimage.** Given a digest y, find any x with H(x) = y. The attacker tries inputs until one fits; each try
   succeeds with probability 2^−d, so the expected work is about 2^d evaluations.
2. **Second preimage.** Given x, find x′ ≠ x with H(x′) = H(x). Also about 2^d, for a good function.
3. **Collision.** Find any x ≠ x′ with H(x) = H(x′). The attacker computes digests of many inputs and looks for two
   equal ones. After q tries there are about q² / 2 pairs, each equal with probability 2^−d, so a collision is
   expected after about q = 2^(d/2) tries. This is the **birthday bound**: a 256-bit digest gives 128-bit collision
   resistance.

NIST expresses the promise of each function as a **security strength** in bits: the logarithm of the work of the
best known attack, generic or not. FIPS 202 tabulates them (Table 4 there). Table 45.12 repeats the rows for the
functions of this chapter.

Table 45.12 - Security strengths in bits (FIPS 202, Table 4). L(M) = log2(len(M) / B), with B the block length in
bits; d is the output length of a SHAKE

| Function | Output | Collision | Preimage | Second preimage |
|---|---|---|---|---|
| SHA-1 | 160 | < 80 | 160 | 160 − L(M) |
| SHA-224 | 224 | 112 | 224 | min(224, 256 − L(M)) |
| SHA-256 | 256 | 128 | 256 | 256 − L(M) |
| SHA-384 | 384 | 192 | 384 | 384 |
| SHA-512 | 512 | 256 | 512 | 512 − L(M) |
| SHA-512/256 | 256 | 128 | 256 | 256 |
| SHA3-256 | 256 | 128 | 256 | 256 |
| SHA3-512 | 512 | 256 | 512 | 512 |
| SHAKE128 | d | min(d/2, 128) | ≥ min(d, 128) | min(d, 128) |
| SHAKE256 | d | min(d/2, 256) | ≥ min(d, 256) | min(d, 256) |

Two details deserve attention. The second-preimage strength of SHA-256 falls with the length of the message: that is
the Merkle-Damgård weakness of Section 45.13.2. SHA-384 and SHA-512/256, which hide part of their state, and the
SHA-3 functions do not have the term. And SHAKE128 never promises more than 128 bits, however long its output:
its capacity of 256 bits caps it (Section 45.9).

**The sponge bound.** For a sponge, the Keccak team proved in 2008 that the construction, with a random permutation,
is **indifferentiable from a random oracle** up to an advantage of N(N + 1) / 2^(c+1) for N calls of the permutation.
In words: as long as the attacker makes far fewer than 2^(c/2) calls, the sponge behaves like an ideal hash
function, and any attack must exploit the permutation itself. For Keccak-256 and SHA3-256, c = 512, so the bound
protects up to about 2^256 calls. With N = 2^100 calls, the advantage is about 2^200 / 2^513 = 2^−313 (our
arithmetic). The output length sets a second limit, as for any hash: a collision costs at most 2^(d/2) and a
preimage at most 2^d. The generic security is the smaller of the two limits. For SHA3-256 the output decides about
collisions (128 bits). In the 2013 dispute of Section 45.11.3 the capacity was the smaller limit for preimages, and so
the dispute was about c.

> **Try it.** How many SHA-256 hashes must an attacker compute to find a collision with probability about 1/2? The
> birthday estimate gives q ≈ √(2 ln 2 · 2^256) ≈ 1.18 · 2^128 ≈ 4 · 10^38. At 10^21 hashes per second,
> about the rate of the whole Bitcoin network in December 2026, that is about 4 · 10^17 seconds, about 1.3 · 10^10 years
> (our arithmetic), roughly the age of the universe.

### 45.13.2 Generic attacks on the Merkle-Damgård chain

The Merkle-Damgård chain keeps an internal state of the same size as the output. Three generic attacks use that fact.
None of them breaks SHA-256 in practice; all of them explain design choices of later functions.

- **Length extension** (Section 45.7): the digest is the full state, so anyone can continue the chain.
- **Multicollisions** (Joux, CRYPTO 2004). Finding many messages that all hash to the same value "is not much harder
  than finding ordinary collisions ... the ratio of the complexities of the attacks is approximately equal to the
  logarithm of r", for r messages. The trick: find a collision for the first block, then from the common chaining
  value a collision for the second block, and so on. k collisions give 2^k messages with the same digest, for k times
  the work of one collision. A random function would need far more. Joux used this to show that concatenating two
  iterated hashes, H1(x) || H2(x), is not much stronger than the stronger of the two.
- **Long-message second preimages** (Kelsey and Schneier, ePrint 2004/304). For a message of 2^k blocks, a second
  preimage costs "about k × 2^(n/2+1) + 2^(n−k+1)" work instead of 2^n. Their example: for SHA-1 and "a 2^60 byte
  message in 2^106 work, rather than the previously expected 2^160". This is the L(M) term of Table 45.12. For
  SHA-256 and a message of 2^50 blocks (2^56 bytes, 64 PiB), the formula gives about 2^207 (our arithmetic); FIPS 202
  writes 256 − 50 = 206 bits.

A sponge has an internal state larger than the output (1,600 bits against 256), so these attacks do not apply in
this form. The analogous attacks on a sponge need an inner collision, which costs about 2^(c/2) = 2^256 for c = 512.

### 45.13.3 Reduced-round attacks and the security margin

The generic bounds assume an ideal function. Real attacks exploit the structure of the round function, and they
always start on versions with fewer rounds. The **security margin** of a function is the fraction of its rounds
that no published attack reaches. It is the best single number for "how much safety is left". SHA-2 counts **steps**
(one step is one round of Section 45.5.5); Keccak counts **rounds**.

Attacks come in kinds that must not be mixed:

- A **practical** attack has been carried out: the paper shows the colliding messages. A **theoretical** attack has
  an estimated cost below the generic bound, but nobody has run it.
- A **collision** attack starts from the standard initial value. A **semi-free-start collision** lets the attacker
  choose the chaining value, which a real hash does not allow; it says something about the compression function, not
  yet about the hash.
- A **distinguisher** shows a property that a random permutation would not have, without finding collisions or
  preimages.

Table 45.13 - The best published attacks on SHA-2 and on Keccak / SHA-3, as of 28 December 2026. "Preprint" means
that the source names no journal or conference; costs are as stated in the sources

| Target (full rounds) | Attack | Rounds reached | Cost | Source, year |
|---|---|---|---|---|
| SHA-256 (64 steps) | collision, practical | 35 | practical | Li et al., ePrint 2026/1080; Crypto 2026 |
| SHA-256 | collision, theoretical | 37 | below the birthday bound | Zhang et al., ePrint 2026/232; Eurocrypt 2026 |
| SHA-256 | collision, practical | 38 | 2^54.8 expected; a collision was found | Goldzweig, ePrint 2026/2913 (preprint) |
| SHA-256 | collision, theoretical | 39 | 2^108.8 | Gong et al., ePrint 2026/2867 (preprint) |
| SHA-256 | semi-free-start collision, practical | 45 | practical | Yuan et al., ePrint 2026/3586 (preprint) |
| SHA-256 | preimage, theoretical | 47 | below 2^256 | Guo et al., ePrint 2026/353; Eurocrypt 2026 |
| SHA-512 (80 steps) | collision, practical | 35 | practical | Li et al., ePrint 2026/1080; Crypto 2026 |
| SHA-512 | collision, practical | 38 | 2^53.58; a collision was found | Yuan and Yu, ePrint 2026/3595 (preprint) |
| SHA-512 | collision, theoretical | 39 | 2^93.01 | Yuan and Yu, ePrint 2026/3595 (preprint) |
| SHA-512 | semi-free-start collision, practical | 44 | practical | Yuan et al., ePrint 2026/3586 (preprint) |
| SHA-512 | preimage, theoretical | 51 | below 2^512 | Guo et al., ePrint 2026/353; Eurocrypt 2026 |
| SHAKE128, SHA3-224, SHA3-256 (24 rounds) | collision, practical | 5 | practical | Guo et al., ePrint 2019/147; J. Cryptol. 2020 |
| SHAKE128 | collision, theoretical | 6 | 2^123.5 | Guo, Liu, Song and Tu, ePrint 2022/184; Asiacrypt 2022 |
| SHAKE256 | collision, theoretical | 6 | 2^232.29 | Zhang, Hou and Liu, ePrint 2024/1136; Crypto 2024 |
| SHA3-384 | collision, theoretical | 5 | 2^164.11 | ePrint 2026/2090; SAC 2026 |
| SHAKE128 truncated to 160 bits | collision, practical | 6 | about 2^47.8 | ePrint 2026/2107, 2026 (preprint) |
| SHAKE128, SHAKE256 | preimage, theoretical | 5 | 2^100.5, 2^254.33 | Zhang, Hou and Liu, ePrint 2025/439; Eurocrypt 2025 |
| SHA3-224, SHA3-256, SHA3-384 | preimage, theoretical | 5 | 2^141.12, 2^161.49, 2^290.97 | Lin et al., ePrint 2026/3635 (preprint) |
| Keccak-f[1600] | zero-sum distinguisher | 24 | about 2^1575 queries, later 2^1573 | Keccak reference 3.0; Yan et al., IET Inf. Secur. 2019 |

Read the table as margins. For both SHA-2 functions, practical collisions reach 38 steps and theoretical ones 39. So
25 of the 64 steps of SHA-256 (39 %) and 41 of the 80 steps of SHA-512 (51 %) are untouched by any collision attack
(our arithmetic). Reviewed papers reach 35 steps in practice and 37 in theory; the steps beyond that come from
preprints of November and December 2026. We read their abstracts and did not check the 38-step pairs ourselves. The
record moved fast in 2026: for SHA-256, 31 steps had stood since 2013, and ePrint 2026/232 calls its 37-step attack
"the first such advancement in 12 years".

**What did the 38-step collision of SHA-256 cost?** The expected work is 2^54.8 calls of the reduced compression
function, plus 2^57.5 table accesses that this count leaves out. Before the search, 52,300 vCPU-hours went into fixing
the state words in the middle of the attack. The search itself was lucky: it took 53 GPU-hours, "about 10% of the
expected work".

**What does one more step cost?** For 39 steps the estimates jump. For SHA-256 they are 2^108.8 (ePrint 2026/2867) and
2^87.7 in a later preprint, under conditions that its author names (arXiv 2612.11613). For SHA-512 the estimate is
2^93.01. So the 39th step multiplies the work by 2^33 or more for SHA-256 and by 2^39 for SHA-512 (our arithmetic),
and another 25 steps of SHA-256 come after it. Such estimates do fall: for 39 steps of SHA-512 the first one was 2^178
(ePrint 2026/1120), also in 2026. No published collision attack reaches the full function.

For Keccak, practical collisions reach 5 of 24 rounds on the standard instances and theoretical ones 6: 18 rounds, 75
%, are untouched. The practical 6-round collision of ePrint 2026/2107 applies to SHAKE128 cut to a 160-bit output, an
instance in the style of the Keccak team's Crunchy Contest, not to a standard digest length. Preimage attacks also
reach 5 rounds, at costs that nobody can pay: 2^161.49 for SHA3-256 instead of the generic 2^256 (ePrint 2026/3635).
The zero-sum distinguisher on the full 24 rounds has, in the Keccak team's words, "zero advantage below something like
2^1575 queries", far beyond the 2^(c/2) that the sponge claim covers, and the team states that it does not imply "a
distinguisher on KECCAK itself".

**Semi-free-start collisions** moved even faster: SHA-256 stood at 39 steps from 2024 (ePrint 2024/349) and went to 45
within December 2026. Here the attacker chooses the chaining value, so she has eight more words to play with. In the
real hash the initial value is fixed, and so these results do not give a collision of the hash. You can check one of
them yourself:

> **Example: a semi-free-start collision for 42 steps.** Tianhao Wang, Liyuan Tang and Xiaoyang Dong published this
> chaining value and two blocks (ePrint 2026/3565). Words 0 to 4 of the blocks are equal, and words 5 to 15 differ:
>
> ```text
> chaining value  1082082a 94dfd4d6 3ced2da5 58cc2697 53e99c97 5381d613 72d5ec10 819f81a1
> block 1         8e8fd953 cc882c0b 2827e05c f661a435 be58592a 0e21fc60 383d4833 5ae2fa23
>                 7c69591d bad76362 cf20b75e d10a318e b8fa4b1b 9ef91474 37ad1dea 91b6fb42
> block 2         8e8fd953 cc882c0b 2827e05c f661a435 be58592a 2e449f8f caef791f a54ee57e
>                 2a402dc6 2d79c782 ac20d75c 730a719e b8fac31a 9efd1474 5275d4ea a1a92e28
> output of both  b1c7c550 a507494f 8f112902 bce76fb1 0b82e3ba 6ccf4205 edccfa12 00f641be
> ```
>
> We ran both blocks through the SHA-256 of the experiment, cut to 42 steps: the outputs are equal. Why does it stop
> at 42? Look at the expanded words. From W[16] to W[41] only four of them differ between the two blocks: W[16],
> W[17], W[18] and W[27]. The attack is built so that all differences cancel in the state after W[27]. The next word
> that differs is W[42], and only a 43rd step would use it. After 43 steps, 33 of the 256 output bits differ, after 46
> steps 125, and after all 64 steps 124, about the half that two unrelated outputs would show. To go one step further,
> an attack must push that next difference one word back. In the same authors' 41-step pair it is W[41]
> (`experiments/hash-functions/reduced_steps.py`).

The Keccak team runs a public contest on reduced instances with a 160-bit capacity, the **Crunchy Contest**. Its page
reports that "The best preimage solution was on 5 rounds" (October 2025) and the best collision on 6 rounds. NIST
wrote in 2012, at the selection, that "only five out of its 24 rounds has been broken by a near-collision attack".
The Keccak team's 2010 note claims "about twice as many rounds as strictly required". After 14 years of further
work the published attacks support both statements.

> **Common mistake.** "SHA-256 is broken up to 39 rounds, so it has 25 rounds of safety, and Keccak only 18." The
> two step counts do not compare. A SHA-256 step updates two of eight words; a Keccak round mixes the whole 1,600-bit
> state. Compare fractions of the full function, and compare attacks of the same kind. Neither function has a known
> attack on its full number of rounds that is better than the generic bounds.

### 45.13.4 Many targets

The bounds above are for one target. A protocol that publishes many digests offers many targets at once. If an attacker
wants a preimage for any one of T digests, each try hits one of them with probability T / 2^d, so the work falls to
about 2^d / T. With 2^30 targets and d = 256, that is 2^226. For a 128-bit truncated hash it would be 2^98, which
matters. Hash-based signatures publish millions of hash values, and this is the reason for the **tweaks** of Chapter 26:
Section 26.5.4 shows how a different tweak in every call turns T targets back into one. The Keccak team argued in 2013,
about a sponge with c = 256, that "the 128 bits of security do not degrade for multi-target pre-image attacks"; the
output length d still limits a preimage search as above (our remark). The two Ethereum schemes of December 2026 (Chapter
26) keep only 20 bytes, 160 bits, of each Keccak-256 output. A 20-byte value has a generic collision resistance of 2^80
by the birthday bound (our arithmetic). The signature hash of EIP-8141, in contrast, is read to 40 bytes of SHAKE256,
because it "targets 160 bits of classical collision resistance" (Section 45.15); a hash of 32 bytes would give 128. Both
schemes are specified and under audit, and their parameters may change.

### 45.13.5 Quantum computers

A quantum computer changes the generic bounds, not the structure. Chapter 25 explains the algorithms; here are the
consequences for hashes:

- **Grover's algorithm** finds a preimage of a d-bit digest in about 2^(d/2) evaluations of the function, run one
  after another. A 256-bit hash keeps about 128 bits of preimage security. Section 25.4.2 explains why even that
  square root is weaker in practice: Grover is sequential and parallelises badly.
- **Collisions** have a quantum algorithm in about 2^(d/3) evaluations in theory, which needs a large quantum
  memory. The 2^(d/3) figure is the standard textbook result; we did not read its paper or the analyses of its real
  cost. Dan Boneh, asked by Ethereum's researchers in 2019, wrote: "Quantum attacks also do not affect collision
  resistance" (consensus-specs issue 612).
- **Reduced-round attacks** can also be accelerated. ePrint 2022/184 gives "the first 6-round quantum collision
  attack on SHA3-224 and SHA3-256", at a quantum time of 2^97 and more: still on 6 of 24 rounds.

So hashes survive the quantum era with their output length as it is. NIST's post-quantum categories use them as
yardsticks: Category 2 is collision search on SHA-256 (Section 25.4.2). That is the reason why hash-based signatures
are the conservative choice for Ethereum's post-quantum consensus (Chapter 26).

## 45.14 Cost: calls, cycles, instructions and gas

### 45.14.1 Calls per input

The cost of a hash depends first on how many times it calls its compression function or permutation. Sections 45.5.2
and 45.11.1 gave the formulas. For an input of m bytes:

```text
SHA-256, SHA-224:        ⌈(m + 9) / 64⌉     compressions (64-byte blocks)
SHA-512, SHA-384, /t:    ⌈(m + 17) / 128⌉   compressions (128-byte blocks)
Keccak-256, SHA3-256:    ⌊m / 136⌋ + 1      permutations (rate 136 bytes)
SHA3-512:                ⌊m / 72⌋ + 1       permutations (rate 72 bytes)
SHAKE128:                ⌊m / 168⌋ + 1      permutations, plus ⌈L / 168⌉ − 1
                                            more for L output bytes
```

The experiment computes the counts and checks each formula against a counter in the code (`python call_counts.py`,
`results/call_counts.txt`):

```text
Calls per input size (formula; checked by running the code with a counter)

      bytes  SHA-256  SHA-512  Keccak-256  SHA3-512  SHAKE128  input
                               r=136       r=72      r=168
          0        1        1           1         1         1 empty
         32        1        1           1         1         1 one hash
         55        1        1           1         1         1 SHA-256 max 1 b.
         56        2        1           1         1         1 SHA-256 2 blocks
         62        2        1           1         1         1 lean* chain step
         64        2        1           1         1         1 two hashes
        124        3        2           1         2         1 leanXMSS digest
        135        3        2           1         2         1 Keccak max 1 b.
        136        3        2           2         2         1 one Keccak rate
        842       14        7           7        12         6 leanSPHINCS leaf
      1,642       26       13          13        23        10 leanXMSS leaf
      2,264       36       18          17        32        14 leanXMSS sig.
  1,048,576   16,385    8,193       7,711    14,564     6,242 1 MiB
```

The row that matters most for Ethereum is 64 bytes: two 32-byte hashes, the input of every node of a binary Merkle
tree. SHA-256 needs two compressions for it, because 64 + 9 > 64: the first block is the data and the second only
padding. Keccak-256 needs one permutation, because 64 < 136. So a Merkle tree over N leaves costs N − 1 Keccak
permutations or 2(N − 1) SHA-256 compressions:

```text
A binary Merkle tree over N leaves of 32 bytes: N - 1 node hashes of 64 B
         N   SHA-256 compressions   Keccak-256 permutations
         2                      2                         1
        16                     30                        15
     1,024                  2,046                     1,023
  1,048,576              2,097,150                 1,048,575
```

The second padding-only block of SHA-256 is a fixed block: its 16 words are the same for every 64-byte input. An
implementation can precompute its message schedule; the compression must still run. The count of calls
is therefore not the cost: a SHA-256 compression and a Keccak permutation take different times. Section 45.14.2
compares them.

The two Ethereum signature schemes of December 2026 (Chapter 26; both specified, under audit, not final) hash 20-byte
values with Keccak-256 and read secrets with SHAKE256. The experiment counts every hash input of a verification of
each, from the formulas of their specifications (lean-xmss `d0c79c5` and lean-sphincs `c0a5af0`; Chapter 26 explains
the parts), and checks the totals against our own implementation of both schemes
(`experiments/hash-sigs/lean160.py`, which verifies the official test vectors at exactly these counts):

```text
leanXMSS verification (Chapter 26.8.4, lean-xmss d0c79c5), counted per hash input
  part             input B  calls  Keccak-256  SHA-256 (if used instead)
  message digest       124      1           1        3
  chain steps           62     80          80      160
  leaf               1,642      1          13       26
  path nodes            82     32          32       64
  total                       114         126      253

leanSPHINCS verification (Chapter 26.11.2, lean-sphincs c0a5af0): 3 layers, 17 FORS trees
  part             input B  calls  Keccak-256  SHA-256 (if used instead)
  message digest       120      1           1        3
  FORS leaves           62     17          17       34
  FORS nodes            82    170         170      340
  FORS roots           382      1           3        7
  WOTS+C digits         66      3           3        6
  chain steps           62    675         675     1350
  WOTS+C leaves        842      3          21       42
  path nodes            82     30          30       60
  total                       900         920     1842
  (a chain step of leanXMSS is 3 x 80 - 160 = 80; of leanSPHINCS 3 x (40 x 15 - 375) = 675)
```

The totals are the numbers that Chapter 26 quotes: 126 permutations for leanXMSS (114 calls, because the leaf hash of
1,642 bytes needs 13 permutations) and 920 for leanSPHINCS (900 calls; its leaf of 842 bytes needs 7). The same
verifications with SHA-256 would need 253 and 1,842 compressions (our count, for the same input sizes). In a proof
system, where each call has its own cost (Section 45.14.4), that factor of two in calls is part of the price of the
hash.

Key generation and signing also read SHAKE256, and the table shows the counts. A SHAKE256 call with an input of at
most 135 bytes costs one permutation for the first 136 bytes of output; each further 136 bytes of output cost one more.
The 40-byte signature hash of EIP-8141 (the message that its `LEANSPHINCS_VERIFIER` takes, 40 bytes; Section 45.15)
is SHAKE256 read to 40 bytes, and it costs one permutation for inputs up to 135 bytes. The 100-byte input of the last
row below is only an example; a real transaction is longer and costs one permutation more for each further 136 bytes:

```text
SHAKE256 (rate 136 bytes) in leanXMSS and leanSPHINCS at 160 bits: secrets and keys
  what is read                          input B  output B  permutations
  key: P and prf (52 B)                     74        52             1
  one-time key, leanXMSS: 80 secrets        74     1,600            12
  one-time key, leanSPHINCS: 40 secrets      74       800             6
  surrogates of the standard profile: 10      74       200             2
  one FORS tree: 1,024 secrets              74    20,480           151
  signing hash of EIP-8141 (40 B)          100        40             1
  (the input 74 B = P 20, or a 20 B label for keys, + address 22 + seed 32; the 100 B is an example:
   one permutation absorbs up to 135 bytes, and 40 bytes of output need no further one)
```

> **Try it.** How many Keccak-256 permutations does a 2,048-byte input need? ⌊2,048 / 136⌋ + 1 = 15 + 1 = 16. And
> SHA-256? ⌈2,057 / 64⌉ = 33 compressions. Check with `keccak.permutations_needed(2048, 136, 32)` and
> `sha2.SHA256.blocks_needed(2048)` in a Python shell in the experiment folder.

### 45.14.2 Speed in software

Per byte, the picture differs from the call count, because one Keccak permutation does more work than one SHA-256
compression: 24 rounds over 1,600 bits against 64 steps over 256 bits.

The independent benchmark **eBASH** (ECRYPT Benchmarking of All Submitted Hashes) measures cycles per byte for long
messages on many machines. Its page version of 3 December 2026 gives these medians:

Table 45.14 - Cycles per byte for long messages, medians from eBASH (page version 2026-12-03); lower is faster

| Machine | SHA-256 | SHA-512 | SHA3-256 | SHA3-512 |
|---|---|---|---|---|
| AMD EPYC 9555 (Zen 5, 2024) | 2.03 | 3.49 | 6.46 | 16.72 |
| Raspberry Pi 5 (Cortex-A76, 2023) | 2.03 | 6.24 | 7.58 | 14.34 |
| Intel Core i7-1165G7 (Tiger Lake, 2020) | 2.21 | 5.55 | 5.50 | 11.22 |

On all three machines SHA-256 is the fastest of the four. The eBASH pages do not say which instructions each
implementation uses; that SHA-256 reaches about 2 cycles per byte on all three suggests the dedicated instructions of
Section 45.14.3 (our inference). SHA3-256 is 2.5 to 3.7 times slower per byte (our division). SHA3-512 is about twice as
slow as SHA3-256, because its rate is 72 bytes instead of 136: the cost of the capacity c = 1,024 chosen in 2013
(Section 45.11.3).

The Keccak team's own page of software figures, undated and measured on Intel processors of 2011 to 2017, shows the
other side: there, OpenSSL's SHA-256 takes 7.64 cycles per byte on a SkylakeX (an Intel Core i7-7800X), and the
Keccak team's own code takes 4.43 for SHAKE128 and 11.00 for SHA3-512. Where SHA-256 runs at about 7.6 cycles per
byte instead of 2, Keccak is competitive with it in software.

The experiment measured the hashes through Python's `hashlib`, which calls OpenSSL, on one machine (`python speed.py`,
`results/speed.txt`, 10 December 2026, an AMD processor, OpenSSL 3.0.21):

```text
hashlib (OpenSSL, C), 16 MiB input, best of 3 runs
  function     seconds   MB/s
  sha256        0.0062    2703
  sha512        0.0106    1579
  sha3_256      0.0216     777
  sha3_512      0.0403     417
  blake2b       0.0136    1231

short inputs through hashlib: 100,000 hashes of 64 bytes
  function     us per hash
  sha256           0.320
  sha3_256         0.517
```

This is one machine and one library, labelled as such; it agrees with eBASH in order. The short-input numbers mostly
measure Python: at the speeds above, the two compressions of a 64-byte SHA-256 take about 47 ns and the one permutation
of SHA3-256 about 175 ns (our arithmetic), so the hashing itself differs by a factor of about 3.7, and the rest of the
320 and 517 ns is the cost of a Python call. The experiment's pure-Python implementations, at 136.1 µs per SHA-256 call
and 302.7 µs per Keccak-256 call, are thousands of times slower and say nothing about real speed.

### 45.14.3 Hardware instructions

Both families now have dedicated processor instructions.

- **Intel SHA Extensions.** Intel described them in a white paper of July 2013: "seven new SSE based instructions,
  four supporting SHA-1 and three for SHA-256". The three for SHA-256 are `sha256rnds2`, which performs two rounds of
  Section 45.5.5, and `sha256msg1` and `sha256msg2`, which compute the message schedule of Section 45.5.3. The
  white paper names no processors with dates, and we did not collect a list of processors that implement them.
- **Arm.** The Arm C Language Extensions (ACLE) describe the SHA-1 and SHA-256 instructions "from Armv8-A"
  (`SHA256H`, `SHA256H2`, `SHA256SU0`, `SHA256SU1`), and the SHA-512 and SHA-3 instructions "from Armv8.2-A"; its
  feature table marks them as part of Armv8.4-A and optional in Armv8.2-A and Armv8.3-A. The SHA-3 instructions are
  general bit operations that Keccak needs: `EOR3` (XOR of three registers, for θ), `RAX1` (rotate by one and XOR,
  for θ's D), `XAR` (XOR and rotate, for θ with ρ) and `BCAX` (bit clear and XOR, which is exactly χ).
- **x86, SHA-512.** Intel's manual now also lists `VSHA512RNDS2` (two rounds of SHA-512), `VSHA512MSG1` and
  `VSHA512MSG2`. According to Wikipedia they came with the Arrow Lake and Lunar Lake processors (2024).
- **x86, Keccak.** We found no Keccak or SHA-3 instruction for x86 in
  the sources we read.

Dedicated SHA-256 instructions are the likely reason for the eBASH numbers of Table 45.14 (our inference, see above).
Hardware support was also part of the argument when Ethereum chose SHA-256 for the consensus layer in 2019: the
issue cites "hardware support for SHA256 is improving" (Section 45.15.2).

### 45.14.4 Inside a proof system

A proof system proves that a computation was done correctly. Chapter 26 (Section 26.9) explains why the cost of a
hash inside a proof is different from its cost on a processor. Proof systems over a prime field handle additions and
multiplications modulo p cheaply, and bit operations badly: every XOR, AND and rotation must be broken into single
bits. Both SHA-256 and Keccak are made of bit operations, so both are expensive there. SHA-256 is worse in one
respect, in our reading: its additions modulo 2^32 carry between bits, which a bit-oriented proof must model with
extra constraints. Keccak has no additions, only XOR, AND, NOT and rotations; NIST noted the same difference for
hardware in 2012: "Keccak does not need the 32- or 64-bit integer additions or key schedule that are required by
SHA-2". Section 26.9 describes how Ethereum's
post-quantum work moved from a field-friendly hash (Poseidon) to Keccak proved over binary fields, where XOR is
addition, and why the 126 permutations per leanXMSS signature set the price of aggregation.

### 45.14.5 Gas

On the execution layer, the cost of a hash is gas. go-ethereum's parameters, which follow the Yellow Paper and the
EIPs:

```text
KECCAK256 opcode (0x20):     30 + 6 per 32-byte word of input
SHA256 precompile (0x02):    60 + 12 per word
RIPEMD160 precompile (0x03): 600 + 120 per word
BLAKE2F precompile (0x09):   1 per round of the BLAKE2b compression (EIP-152)
```

The SHA256 precompile costs exactly twice the Keccak opcode for every input length. Issue 612 of the consensus
specifications, in 2019, called this "arguably a mispricing because SHA256 is faster than Keccak256". EIP-7904
(Informational, status Last Call in our snapshot) measured the clients and found that 12 + 3 per word would be enough
for KECCAK256 at 100 million gas per second; it "specifies **no changes**" to the prices. Note what the word count
means: a word is 32 bytes of input, not a permutation. A 136-byte input costs 30 + 6 × 5 = 60 gas but one permutation; a
137-byte input costs the same 60 gas and two permutations (our arithmetic).

## 45.15 Where Ethereum uses each function

Table 45.15 lists the places where an Ethereum node computes a hash, with the function and the document that
specifies it. Each row was checked against the specification or client code named in the last column, in the
copies this book works from (go-ethereum at commit `6fe8b63` of 27 November 2026, consensus-specs at `02c6914` of
7 December 2026).

Table 45.15 - Hash functions in Ethereum's protocols, December 2026

| Use | Function and input | Specified in |
|---|---|---|
| Account address | last 20 bytes of Keccak-256 of the 64-byte public key | go-ethereum `crypto/crypto.go` (`PubkeyToAddress`) |
| Contract address, `CREATE` | last 20 bytes of Keccak-256(rlp([sender, nonce])) | go-ethereum `crypto/crypto.go` (`CreateAddress`) |
| Contract address, `CREATE2` | last 20 bytes of Keccak-256(`0xff` ‖ sender ‖ salt ‖ Keccak-256(init code)) | EIP-1014 (Final) |
| Block hash | Keccak-256 of the RLP-encoded header | go-ethereum `core/types/block.go` (`Header.Hash`) |
| Transaction hash | Keccak-256 of the encoded transaction (typed or legacy) | go-ethereum `core/types/transaction.go` |
| State, transaction and receipt tries | Keccak-256 of each trie node; the secure trie hashes keys too | Yellow Paper; go-ethereum `trie` |
| Requests hash in the header (since Pectra) | SHA-256 over the SHA-256 digests of the request lists (EIP-7685) | go-ethereum `core/types/block.go` (`CalcRequestsHash`) |
| Code hash of an account | Keccak-256 of the code; `c5d24601...` for no code | EIP-1052 |
| EVM opcode `KECCAK256` (`0x20`) | Keccak-256 of memory, 30 + 6 gas per word | go-ethereum `core/vm/opcodes.go`, `params/protocol_params.go` |
| Function selector | first 4 bytes of Keccak-256 of the signature text, e.g. `a9059cbb` | go-ethereum `accounts/abi/method.go` |
| Event topic | Keccak-256 of the event signature text | Solidity ABI; go-ethereum `accounts/abi` |
| Precompile `0x02` | SHA-256, 60 + 12 gas per word | go-ethereum `params/protocol_params.go` |
| Precompile `0x03` | RIPEMD-160, 600 + 120 gas per word | go-ethereum `params/protocol_params.go` |
| Precompile `0x09` | BLAKE2b compression function F, 1 gas per round | EIP-152 (Final) |
| RLPx handshake secrets | Keccak-256 chains: shared-secret, aes-secret, mac-secret | `transport/rlpx.md`; go-ethereum `p2p/rlpx/rlpx.go` |
| RLPx frame MAC | two running Keccak-256 states, one per direction | `transport/rlpx.md` |
| RLPx ECIES | "HMAC using the SHA-256 hash function"; the KDF's hash is not named in the spec | `transport/rlpx.md` |
| discv4 distance and packets | Keccak-256 of the node IDs (the node ID is the public key); packet hash keccak256(signature ‖ type ‖ data) | `discovery/discv4.md` |
| ENR signature, discv5 node ID | Keccak-256 of the record content; node ID = Keccak-256(x ‖ y) | `discovery/enr.md` |
| discv5 session keys and identity proof | HKDF of RFC 5869 (with SHA-256); id-signature over sha256(...) | `discovery/discv5/discv5-theory.md` |
| SSZ `hash_tree_root`, Merkle proofs, deposit proofs | SHA-256 (`sha256`, called `hash` until August 2026) | consensus-specs `specs/phase0/beacon-chain.md` |
| Shuffling and seeds | SHA-256 | consensus-specs `specs/phase0/beacon-chain.md` |
| Execution block hash, computed by a consensus client (Gloas) | Keccak-256 of the rebuilt RLP header, so that the client can check a payload's block hash itself | consensus-specs `specs/gloas/p2p-interface.md` (`compute_execution_block_hash`) |
| Messages for leanXMSS and the VRF tree (Izar, draft) | SHAKE256 read to 40 bytes; Keccak-256 for the placeholder keys of old validators | consensus-specs `specs/izar/beacon-chain.md`, `validator.md` |
| Withdrawal credentials (`0x00`) | sha256(BLS withdrawal public key)[1:] | consensus-specs `specs/phase0/validator.md` |
| Blob versioned hash | `0x01` ‖ sha256(KZG commitment)[1:] | consensus-specs `specs/deneb/beacon-chain.md` |
| BLS signatures | hash-to-curve with expand_message_xmd over SHA-256 (`BLS_SIG_BLS12381G2_XMD:SHA-256_SSWU_RO_POP_`) | consensus-specs `specs/phase0/beacon-chain.md` |
| Gossipsub message ID (Altair and later) | first 20 bytes of SHA-256(domain ‖ topic length ‖ topic ‖ decompressed data) | consensus-specs `specs/altair/p2p-interface.md` |
| libp2p Noise handshake | `Noise_XX_25519_ChaChaPoly_SHA256`: SHA-256, HMAC and HKDF | libp2p-specs `noise/README.md` |
| libp2p peer ID | identity multihash of the key (no hash) for keys of at most 42 bytes, which includes secp256k1 | libp2p-specs `peer-ids/peer-ids.md` |
| SSZ with 40-byte nodes (proposal) | a `hash` keyword that lets a type choose SHAKE256 read to 40 bytes (Keccak-256 until 18 December 2026) | EIP-8526 (Draft) |
| leanXMSS signatures (specified, under audit) | Keccak-256 truncated to 20 bytes for every node and chain step; SHAKE256 for the secrets and the keys; 126 permutations per verification | `ethereum/lean-xmss` `formal/Scheme/Spec.lean` (commit `d0c79c5`); Chapter 26, Section 26.8.4 |
| leanSPHINCS signatures (specified, under audit) | the same two functions; 920 permutations per verification | `ethereum/lean-sphincs` `formal/Scheme/Spec.lean` (commit `c0a5af0`); Chapter 26, Section 26.11.2 |
| Signature hash of a frame transaction (EIP-8141) | SHAKE256(`FRAME_TX_TYPE` ‖ rlp(transaction with its proofs elided)) read to 40 bytes; its first 32 bytes are the transaction hash | EIP-8141 (Draft), "Canonical signature hash", at the `upd-1222` copy of the EIPs repository |

Three rows deserve a remark. The libp2p **peer ID** of an Ethereum consensus node is not a SHA-256 digest: the
specification says that "Keys that serialize to more than 42 bytes must be hashed", and a secp256k1 key serialises to
fewer, so the peer ID contains the key itself in an identity multihash. The **discv4 node ID** is the 64-byte public
key; Keccak-256 enters only in the distance metric, "distance(n₁, n₂) = keccak256(n₁) XOR keccak256(n₂)". And
**length extension** (Section 45.7.4) does not apply to any row: the SHA-256 rows hash public data or use HMAC and
HKDF, and the Keccak rows use a sponge.

The pattern is the history of Ethereum's two layers. Almost everything that existed in 2015 uses Keccak-256: the
execution layer and devp2p. (The exceptions are two precompiles and the ECIES encryption of RLPx, which uses SHA-256.)
Almost everything designed for the beacon chain from 2019 uses SHA-256, together with the libp2p stack, which uses
SHA-256 through Noise. The border is getting softer: the execution header has contained a SHA-256 value since Pectra,
and the consensus specification calls Keccak-256 from Gloas on. The two decisions that made the pattern follow.

### 45.15.1 The execution layer: Keccak-256 with the submitted padding

> **Design decision: Keccak-256, in the version submitted to the SHA-3 competition, as the execution layer's hash**
>
> - **The question.** Which hash function should Ethereum use for addresses, tries, transactions and the EVM?
>   Decided before the launch on 30 July 2015.
> - **The options.** (a) SHA-256, the hash of Bitcoin, standardised since 2002. (b) Keccak-256 as submitted to the
>   competition, in its version 3 of January 2011, the winner since October 2012. (c) SHA3-256 as standardised:
>   the draft FIPS 202 with the domain suffix appeared on 28 May 2014, the final standard on 5 August 2015, six days
>   after the launch.
> - **The choice and the reason.** (b). The Yellow Paper states the choice: "the Keccak-256 hash function (as per
>   version 3 of the winning entry to the SHA-3 contest by Bertoni et al. [2011], rather than the final SHA-3
>   specification), is denoted KEC". **The reason was not found** in the sources we read: neither why Keccak rather
>   than SHA-256, nor why the submitted version rather than the draft standard. The timing above is consistent with
>   (b) being the only Keccak whose definition was fixed while the protocol was being built, but no source we read
>   says so.
> - **If we had chosen differently.** With (c), Ethereum's hashes would agree with every standard SHA3-256 library,
>   and the confusion of Section 45.12.4 would not exist. With (a), the execution and consensus layers would share one
>   function since 2019, but naive secret-prefix MACs would be open to length extension, and a 64-byte Merkle node
>   would cost two compressions instead of one permutation (Section 45.14.1).
> - **Status.** Mainnet since 30 July 2015, unchanged. In 2026 the post-quantum work moved towards Keccak, not away
>   from it (Section 45.16).

### 45.15.2 The consensus layer: from BLAKE2b to Keccak-256 to SHA-256

The beacon chain had three hash functions in six months, and the discussion was public. The record is in the
issues and pull requests of the consensus specifications (then called eth2.0-specs).

1. **September 2018: BLAKE2b.** Pull request 11 (merged 27 September 2018) added an appendix: "`hash(x) :=
   BLAKE2b-512(x)[0:32]`", with the rationale "keeping using the default algorithm and avoiding too much dependency
   on external hash function libraries".
2. **November 2018: the mismatch.** Issue 151 (20 November 2018) noticed a contradiction: the deposit contract on the
   proof-of-work chain built its Merkle tree "with `sha3`", but the beacon chain verified the branch "with `hash`
   which is defined as `blake2b`. This won't work!"
3. **December 2018: Keccak-256.** Issue 218 (3 December 2018) proposed "Stick with SHA3: The performance benefits of
   Blake cannot be relied upon because STARK/SNARK-friendly hashes will likely be no faster than SHA3. Also fixes
   ... 151 and makes it easier for Ethereum 1.0 to be a light client for Ethereum 2.0." Pull request 227 ("Stick
   with Keccak-256/SHA3 for now") was merged on 4 December 2018.
4. **February to March 2019: SHA-256.** Issue 612 (12 February 2019) noted that "Eth1 has a SHA256 precompile",
   which "opens up the possibility to use SHA256 on Eth2", and listed pros and cons. Pull request 779, "Move to
   SHA256", was merged on 26 March 2019.
5. **August 2026: the name.** Pull request 5555 (merged 24 August 2026) renamed the specification's `hash` helper to
   `sha256`, because "Now that there are two hash functions (BLAKE3 was introduced in EIP-8321), we should make this
   explicit". EIP-8321, a hash-chain RANDAO, was declined for the Hegotá fork (Chapter 25).

> **Design decision: SHA-256 as the consensus layer's hash**
>
> - **The question.** Which hash function should the beacon chain use for SSZ Merkle roots, shuffling and proofs?
>   Decided between December 2018 and March 2019, before the beacon chain's genesis on 1 December 2020.
> - **The options.** (a) BLAKE2b, the first placeholder, fast in software. (b) Keccak-256, the execution layer's hash,
>   chosen in December 2018. (c) SHA-256, available on the execution layer as a precompile.
> - **The choice and the reason.** (c). Issue 612 gave two reasons for it. **Interoperability**: "SHA256 is the de
>   facto blockchain standard", adopted by Bitcoin, Filecoin, Cosmos and others. **Speed**: "SHA256 is ~50% faster
>   than Keccak256", with "hardware support for SHA256 ... improving". Pull request 779 added that "Standardisation of
>   the hash function is a prerequisite for full standardisation of BLS12-381 signatures", and "There are no security
>   blockers with SHA256", citing Dan Boneh: "There is nothing known about the full SHA-256 that is better than the
>   birthday bound." The issue listed the costs as well: "The SHA256 precompile is twice the gas cost of the
>   Keccak256 opcode", SHA-256 "does not provide built-in protection against length extension attacks", and a
>   classification as having a "minor weakness". One participant objected that "Keccak256 vs SHA3-256 is already
>   confusing in Eth1 and now we're adding SHA2-256". Justin Drake answered the security worry with a horizon: "SHA2
>   only needs to survive another 5-10 years. The reason is that we intend to migrate to a STARK-friendly hash
>   function when we make the cryptographic primitives quantum-secure with STARKs."
> - **If we had chosen differently.** With (b), Ethereum would have one hash function on both layers. Each SSZ Merkle
>   node of 64 bytes would cost one Keccak permutation instead of two SHA-256 compressions, but on processors with
>   SHA-256 instructions each of those compressions is cheaper (Table 45.14). The first draft of EIP-8526, which in
>   November 2026 proposed to let SSZ types use Keccak-256 so that execution-layer data can adopt SSZ, would not have
>   been needed. With (a), the beacon chain would depend on a function that the execution layer offers only as a
>   compression-function precompile (EIP-152).
> - **Status.** Mainnet since the beacon chain's genesis on 1 December 2020; called `sha256` in the specification
>   since August 2026. The planned migration to a "STARK-friendly hash" took another path: Section 45.16.

Seven years later, both predictions of 2019 can be checked. SHA-256 survived: the best collision attack covers 39 of
its 64 steps (Section 45.13.3). And the "STARK-friendly hash" turned out, in Ethereum's post-quantum designs of 2026,
to be Keccak proved over binary fields rather than a new algebraic hash (Section 26.9).

## 45.16 What changes in the post-quantum era

Hash functions are the part of Ethereum's cryptography that survives a quantum computer (Section 45.13.5). What
changes is their role and their volume.

- **Hashes carry the signatures.** Post-quantum signatures for validators are hash-based (Chapter 26). A leanXMSS
  verification costs 126 Keccak-f[1600] permutations and a leanSPHINCS verification 920, where the cost of a BLS
  verification lies in its pairings, not in hashing. Every attestation therefore turns into 126 permutations to verify,
  and an aggregator must prove all of them (Chapter 27). Both schemes are specified and under audit (22 December 2026).
- **The function moves with the proof system.** In 2025 the designs used Poseidon over the KoalaBear field, because
  field-friendly hashes are cheap to prove. In 2026 binary-field proof systems made bit-oriented hashes cheap enough,
  and the designs moved to Keccak (Section 26.9). The decision of Section 45.15.1 thereby gained an argument that
  nobody could have made in 2015: Keccak has no additions, only bit operations.
- **One function for both layers again?** EIP-8526 (Draft of 30 November 2026) would let an SSZ type choose its hash.
  The first version offered Keccak-256. Since 18 December it offers SHAKE256 with nodes of 40 bytes, because a 32-byte
  root gives at most 128 bits of security against collisions, and the Ethereum Foundation now aims at 160 bits in the
  long term (Section 25.4.4). It refers to "the `hash` function of the consensus specifications"; since August 2026 that
  helper is called `sha256` (Section 45.15.2).
- **Security levels stay.** Grover's algorithm halves the preimage exponent; a 256-bit output keeps 128 bits of quantum
  preimage resistance, which NIST counts as enough (Section 25.4.2). Collision resistance is not weakened in a way that
  matters, so 256-bit digests stay safe against quantum attacks. Where a design aims at 160 bits against collisions, a
  digest needs 320 bits: this is why EIP-8141, Izar and EIP-8526 read 40 bytes of SHAKE256. Multi-target attacks matter
  more, because hash-based signatures publish many hash values; tweaks (Section 26.5.4) handle them.
- **Cost becomes a network question.** To hash a 2,264-byte leanXMSS signature once, for example as part of a
  message ID, takes 17 Keccak permutations or 36 SHA-256 compressions; a 96-byte BLS signature takes one permutation
  or two compressions (Section 45.14.1; our count for 96 bytes). Signature sizes and the hashing they cause shape the
  network designs of Parts V and VI.

## Summary

- Ethereum uses two hash functions: Keccak-256 on the execution layer and in devp2p, SHA-256 on the consensus layer
  and in libp2p. Both are 256-bit functions with 128-bit collision resistance and no known attack on their full
  number of rounds.
- **SHA-256** pads a message with `0x80`, zeros and an 8-byte big-endian bit length to a multiple of 64 bytes, and
  runs a Davies-Meyer compression function in a Merkle-Damgård chain. Each block expands into 64 schedule words with
  σ0 and σ1; 64 rounds update eight 32-bit words with Σ0, Σ1, Ch, Maj, a round constant and a schedule word; a
  feed-forward adds the old chaining value. The constants are the fractional parts of square and cube roots of
  primes.
- **SHA-512** is the same design on 64-bit words, with 80 rounds, 128-byte blocks and other rotation amounts.
  SHA-224, SHA-384 and SHA-512/t are truncations with their own initial values.
- The chain's output is its whole state, so `SHA-256(secret || message)` allows **length extension**. HMAC, which
  hashes twice with two key-derived blocks, prevents it; HKDF builds key derivation on HMAC.
- **Keccak** is a sponge: a 1,600-bit state, split into a rate r that meets the data and a capacity c that never does.
  Keccak-f[1600] has 24 rounds of θ (column parity), ρ (lane rotations by triangular numbers), π (lane
  permutation), χ (the only non-linear step, degree 2) and ι (a round constant from an LFSR). Bytes enter the
  64-bit lanes little-endian.
- Keccak-256 and SHA3-256 use the same permutation, rate (136 bytes) and capacity (512 bits). They differ only in
  the byte that follows the message: `0x01` for Keccak-256, `0x06` for SHA3-256. Every digest differs, and the
  confusion has renamed an opcode and a Solidity function.
- A sponge hides its capacity, so it has no length extension; its generic security is c/2 bits, or less if the
  output is short; this is why the 2013 dispute over SHA-3 was about c.
- Best attacks as of December 2026: SHA-256 collisions on 38 of 64 steps in practice and 39 in theory; Keccak
  collisions on 5 of 24 rounds in practice and 6 in theory. Quantum computers halve preimage exponents and leave
  256-bit hashes secure.
- Cost: a 64-byte input takes two SHA-256 compressions or one Keccak permutation. Per byte in software, SHA-256
  with dedicated instructions is 2.5 to 3.7 times faster than SHA3-256 on the machines measured by eBASH. Proof
  systems and gas prices see different costs again.
- The consensus layer moved from BLAKE2b to Keccak-256 to SHA-256 between 2018 and 2019, for interoperability and speed.
  Ethereum's post-quantum designs of 2026 bring Keccak back, as the hash of leanXMSS and leanSPHINCS and as an option
  for SSZ.

## Check yourself

1. How many 64-byte blocks does SHA-256 process for messages of 55, 56, 64, 119 and 120 bytes?
2. Write the last 8 bytes of the padded SHA-256 block for the 3-byte message "abc", and the last 16 bytes of the
   padded SHA-512 block for the same message.
3. For "abc", W[0] = `61626380`, W[1] to W[14] are 0 and W[15] = `00000018`. Compute W[16] and W[17].
4. Why are the SHA-256 constants the fractional parts of roots of primes, and how would you check one of them
   without floating point?
5. Alice computes tag = SHA-256(k || m) with a 16-byte key and the 17-byte message m. Mallory wants to append 15
   bytes. How long is the glue, what does it contain, and how many compressions does Mallory run?
6. Why can Mallory not extend an HMAC-SHA-256 tag in the same way?
7. In the Keccak state, which lane index and which bytes of the 200-byte state belong to the lane (x, y) = (3, 2)?
8. The ρ offsets follow a walk from (1, 0). Compute the first three positions of the walk and their offsets.
9. Where does π move the lane that sits at (1, 0)?
10. Apply χ to the 5-bit row a = (a0, ..., a4) = (1, 0, 0, 0, 0).
11. What is the last byte of the padded block of a 135-byte message for Keccak-256, for SHA3-256, and for a
    167-byte message for SHAKE128?
12. How many permutations does SHA3-512 need for a 2,264-byte input, and Keccak-256? Why the difference?
13. How many permutations does SHAKE128 need to produce 1,000 bytes from a 32-byte input?
14. SHA3-256("") and Keccak-256("") share no byte. Explain in two sentences why, and name one consequence for an
    Ethereum developer.
15. What collision and preimage strength does SHAKE128 with a 224-bit output have, according to FIPS 202?
16. Practical collision attacks reach 38 of the 80 steps of SHA-512, theoretical ones 39. What share of the steps
    has no collision attack?
17. What does the `KECCAK256` opcode cost for a 200-byte input, what does the SHA256 precompile cost for the same
    input, and how many permutations or compressions do they run?
18. A binary Merkle tree has 2^16 leaves of 32 bytes. How many SHA-256 compressions and how many Keccak-256
    permutations does it take to compute the root?
19. Give the two reasons that issue 612 of the consensus specifications gave for moving the beacon chain to SHA-256,
    and one cost that it listed.

### Answers

1. blocks(L) = ⌈(L + 9) / 64⌉: 55 → ⌈64 / 64⌉ = 1; 56 → ⌈65 / 64⌉ = 2; 64 → ⌈73 / 64⌉ = 2; 119 → ⌈128 / 64⌉ = 2;
   120 → ⌈129 / 64⌉ = 3. The experiment's `SHA256.blocks_needed` gives the same values.
2. The bit length is 3 × 8 = 24 = `0x18`. SHA-256 ends with `00 00 00 00 00 00 00 18`; SHA-512 with 15 zero bytes
   and `18`. Before the length come `61 62 63 80` and zeros.
3. W[16] = σ1(W[14]) + W[9] + σ0(W[1]) + W[0] = σ1(0) + 0 + σ0(0) + `61626380` = `61626380`. W[17] = σ1(W[15]) + W[10]
   + σ0(W[2]) + W[1] = σ1(`00000018`). ROTR^17 of `0x18` is `0x18` shifted left by 15 = `000c0000`; ROTR^19 gives
   `00030000`; SHR^10 gives 0. XOR: `000f0000`. Both values appear in the experiment's trace (Section 45.5.3).
4. They are "nothing up my sleeve" numbers: anybody can recompute them, so the designer cannot have chosen them to
   hide a weakness. Check without floating point: K[t] = ⌊∛(p × 2^96)⌋ mod 2^32 for the t-th prime p, with an exact
   integer cube root (Section 45.5.4; `constants.py`).
5. k || m is 33 bytes, so the glue is 64 − 33 = 31 bytes: `0x80`, 22 zero bytes and the 8-byte length 264 bits
   (`00 00 00 00 00 00 01 08`). Mallory loads the tag as the chaining value and runs one compression over the
   extra 15 bytes with their padding, whose length field counts 64 + 15 bytes. The experiment's demonstration
   (Section 45.7.2) uses exactly these sizes.
6. The tag is the output of the outer hash over K0 ⊕ opad and the inner digest. Extending it gives a hash of "outer
   block, inner digest, glue, extra", which is not the HMAC of any message, because Bob always puts a fresh inner
   digest of 32 bytes after the outer block (Section 45.7.3).
7. Lane index i = x + 5y = 3 + 10 = 13; bytes 8 × 13 = 104 to 111 of the state, read little-endian (Section 45.10.2).
8. t = 0 at (1, 0), offset 1; next (y, 2x + 3y mod 5) = (0, 2), offset 3; then (2, (0 + 6) mod 5) = (2, 1), offset 6.
   The offsets are (t + 1)(t + 2) / 2 mod 64.
9. A′[x, y] = A[(x + 3y) mod 5, x]. Old (1, 0) lands where x = 0 and (0 + 3y) mod 5 = 1, so y = 2: lane (0, 2).
10. b_i = a_i ⊕ (¬a_(i+1) ∧ a_(i+2)), indices mod 5. b0 = 1 ⊕ (1 ∧ 0) = 1; b1 = 0; b2 = 0; b3 = 0 ⊕ (¬0 ∧ a0) = 1;
    b4 = 0 ⊕ (¬a0 ∧ a1) = 0. Result (1, 0, 0, 1, 0).
11. One free byte remains in each case, so suffix and final bit share it: `0x81` for Keccak-256, `0x86` for SHA3-256,
    `0x9F` for SHAKE128 (Section 45.11.1).
12. SHA3-512: ⌊2,264 / 72⌋ + 1 = 31 + 1 = 32. Keccak-256: ⌊2,264 / 136⌋ + 1 = 16 + 1 = 17. SHA3-512 has a capacity
    of 1,024 bits, so its rate is only 72 bytes.
13. Absorbing: ⌊32 / 168⌋ + 1 = 1. Squeezing 1,000 bytes needs ⌈1,000 / 168⌉ = 6 blocks of output, the first from the
    absorbing permutation: 5 more. Total 6, as in the experiment's table.
14. The padded blocks differ in one byte, `0x01` against `0x06`, and 24 rounds of Keccak-f make the outputs
    unrelated. A library function called `sha3_256` computes FIPS SHA3-256 and gives wrong addresses, selectors and
    hashes for Ethereum; use a function that is explicitly Keccak-256.
15. Collision min(224/2, 128) = 112 bits; preimage at least min(224, 128) = 128 bits. FIPS 202 gives this example and
    notes that SHAKE256 with the same output would have 224 bits of preimage resistance.
16. No practical attack: 42 of 80 steps, 52.5 %. No attack at all: 41 of 80, 51 % (our arithmetic).
17. 200 bytes are ⌈200 / 32⌉ = 7 words. KECCAK256: 30 + 6 × 7 = 72 gas, and ⌊200 / 136⌋ + 1 = 2 permutations. SHA256
    precompile: 60 + 12 × 7 = 144 gas, and ⌈(200 + 9) / 64⌉ = 4 compressions.
18. 2^16 − 1 = 65,535 node hashes of 64 bytes: 131,070 SHA-256 compressions or 65,535 Keccak-256 permutations.
19. Interoperability ("SHA256 is the de facto blockchain standard") and speed ("~50% faster than Keccak256"). Costs
    listed: twice the gas of the Keccak opcode, no built-in protection against length extension, and a "minor
    weakness" classification.

## Terms introduced

- **Big-endian / little-endian** - the byte orders that put the most / least significant byte of a word first; SHA-2
  reads words big-endian, Keccak reads lanes little-endian.
- **Rotation (ROTR, ROTL)** - a cyclic shift of a word, in which the bits that leave one end re-enter at the other.
- **ARX** - a design built only from additions modulo 2^w, rotations and XOR, such as BLAKE and Skein;
  SHA-2 adds shifts and Boolean functions to it.
- **Nothing-up-my-sleeve numbers** - constants fixed by a short public rule, such as the roots of primes, so that the
  designer cannot have chosen them to hide a weakness.
- **Compression function** - a function that maps a chaining value and one message block to a new chaining value of
  the same size; the core of SHA-1 and SHA-2.
- **Merkle-Damgård construction** - a hash built by padding the message with its length and feeding its blocks one
  by one through a compression function; the digest is the last chaining value.
- **Davies-Meyer** - a compression function built from a block cipher E as E_M(H) combined with H, where the message
  block M is the key; SHA-2 adds word by word.
- **Chaining value** - the state that a Merkle-Damgård hash carries from one block to the next.
- **Message schedule** - the expansion of one 16-word block into the 64 (SHA-256) or 80 (SHA-512) words used by the
  rounds.
- **Feed-forward** - the addition of the input chaining value to the result of the rounds at the end of a
  compression.
- **Step (SHA-2)** - one round of the SHA-2 compression function; attack papers count steps.
- **Working variables** - the eight words a to h that the SHA-2 rounds update, initialised from the chaining value.
- **Merkle-Damgård strengthening** - the padding rule that appends the message length, which makes the chain's
  collision resistance follow from that of the compression function.
- **Length-extension attack** - computing H(x || glue || y) from H(x) and the length of x, without knowing x;
  possible when the digest is the hash's whole state.
- **HMAC** - the MAC H((K0 ⊕ opad) || H((K0 ⊕ ipad) || m)) of RFC 2104, safe against length extension.
- **Glue** - the padding bytes that a length-extension attacker must place between the original message and the
  appended data.
- **Secret-prefix MAC** - a MAC computed as H(k || m); insecure with Merkle-Damgård hashes, sound with a sponge.
- **HKDF** - the extract-and-expand key derivation function of RFC 5869, built on HMAC.
- **Sponge construction** - a hash built from a fixed permutation of a b-bit state: blocks of r bits are XORed in and
  read out; the other c bits are never touched directly.
- **Rate (sponge)** - the r bits of a sponge's state that absorb input and give output; 1,088 bits for Keccak-256.
- **Capacity (sponge)** - the c = b − r bits of a sponge's state that input and output never touch; the generic
  security of a sponge is c/2 bits.
- **Keccak-f[1600]** - the 24-round permutation of a 1,600-bit state on which Keccak, SHA-3, SHAKE and Ethereum's
  Keccak-256 are built.
- **Keccak-p[b, n_r]** - the Keccak permutation of width b with n_r rounds, the last n_r of the 12 + 2ℓ rounds of
  Keccak-f[b].
- **Lane** - one of the 25 words of w = 64 bits that make up the Keccak-f[1600] state, indexed by (x, y).
- **θ, ρ, π, χ, ι** - the five steps of a Keccak round: column-parity mixing, lane rotation, lane permutation, the
  non-linear row map, and the round-constant addition.
- **pad10*1** - the multi-rate padding of Keccak: a 1 bit, zero or more 0 bits, and a final 1 bit at the end of the
  block.
- **Domain suffix** - the bits that FIPS 202 and its successors append to the message before pad10*1 to separate the
  instances: `01` for SHA-3, `1111` for SHAKE, `00` for cSHAKE.
- **Keccak-256** - the original Keccak sponge with r = 1,088, c = 512, a 256-bit output and no domain suffix; the hash
  of Ethereum's execution layer.
- **SHA-3** - the four hash functions SHA3-224 to SHA3-512 of FIPS 202, with c = 2d and the suffix `01`.
- **Extendable-output function (XOF)** - a hash function whose output can be made as long as needed; SHAKE128 and
  SHAKE256 in FIPS 202.
- **cSHAKE, KMAC, TupleHash, ParallelHash** - the functions of NIST SP 800-185 built on SHAKE: customizable SHAKE, a
  MAC, a hash of lists and a parallel hash.
- **TurboSHAKE, KangarooTwelve** - SHAKE with 12 rounds and a domain byte, and a tree hash on top of it (RFC 9861).
- **Security strength** - NIST's measure of a function's resistance to an attack, in bits: the base-2 logarithm of
  the attack's work.
- **Generic attack** - an attack that treats the hash as a black box and works against any function of the same
  output length.
- **Security margin** - the share of a function's rounds or steps that no published attack reaches.
- **Practical / theoretical attack** - an attack that has been carried out and shown with real outputs / one whose
  estimated cost is below the generic bound but which nobody has run.
- **Semi-free-start collision** - a collision of the compression function for a chaining value that the attacker
  chooses; not a collision of the hash.
- **Distinguisher** - an algorithm that tells a function apart from a random one, without necessarily breaking it.
- **Multicollision** - many messages with the same digest; for Merkle-Damgård hashes not much harder to find than one
  collision (Joux, 2004).
- **Indifferentiability** - the property that a construction behaves like a random oracle for any attacker below a
  bound; for the sponge, N(N + 1) / 2^(c+1) for N permutation calls.
- **Function selector** - the first four bytes of the Keccak-256 of a function's signature text, which a contract call
  uses to name the function.

## Sources and further reading

Standards

- FIPS 180-4, Secure Hash Standard (SHS), NIST, August 2015: SHA-1 and all SHA-2 functions, padding, constants,
  initial values, the SHA-512/t generation. https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf
- FIPS 180-2 publication page (withdrawn 31 October 2008): dates of SHA-2's first standard and Change Notice 1.
  https://csrc.nist.gov/pubs/fips/180-2/upd1/final
- FIPS 202, SHA-3 Standard, NIST, August 2015: Keccak-p, the sponge, pad10*1, the suffixes, Table 4 of security
  strengths, Appendix B.2. https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.202.pdf
- Draft FIPS 202, May 2014. https://csrc.nist.gov/CSRC/media//Publications/fips/202/final/documents/fips_202_draft.pdf
- NIST SP 800-185, SHA-3 Derived Functions, December 2016: cSHAKE, KMAC, TupleHash, ParallelHash.
  https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-185.pdf
- RFC 2104 (HMAC, 1997) https://www.rfc-editor.org/rfc/rfc2104.txt; RFC 5869 (HKDF, 2010)
  https://www.rfc-editor.org/rfc/rfc5869.txt; RFC 6234 (SHA-2 code and test vectors, 2011)
  https://www.rfc-editor.org/rfc/rfc6234.txt; RFC 9861 (KangarooTwelve and TurboSHAKE, 2025)
  https://www.rfc-editor.org/rfc/rfc9861.txt
- RFC 6150 (MD4) https://www.rfc-editor.org/rfc/rfc6150.txt; RFC 6151 (MD5 and HMAC-MD5)
  https://www.rfc-editor.org/rfc/rfc6151.txt; RFC 6194 (SHA-0 and SHA-1) https://www.rfc-editor.org/rfc/rfc6194.txt

The SHA-3 competition and the Keccak design

- NIST IR 7896, Third-Round Report of the SHA-3 Competition, November 2012: the reasons for Keccak.
  https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7896.pdf
- NIST, SHA-3 selection announcement, 2 October 2012.
  https://csrc.nist.gov/CSRC/media/Projects/Hash-Functions/documents/sha-3_selection_announcement.pdf
- NIST, SHA-3 Project pages: the competition's timeline. https://csrc.nist.gov/projects/hash-functions/sha-3-project
- John Kelsey, e-mail "Moving forward with SHA3", 1 November 2013, and CHES 2013 slides.
  https://csrc.nist.gov/CSRC/media/Projects/Hash-Functions/documents/kelsey-email-moving-forward-110113.pdf
- NIST news, "NIST Retires SHA-1 Cryptographic Algorithm", 15 December 2022.
  https://www.nist.gov/news-events/news/2022/12/nist-retires-sha-1-cryptographic-algorithm
- The Keccak reference, version 3.0, January 2011: the purpose of each step, the ρ rule, the change from 12 + ℓ to
  12 + 2ℓ rounds, zero-sum distinguishers. https://keccak.team/files/Keccak-reference-3.0.pdf
- The Keccak SHA-3 submission, version 3, January 2011 (the version that the Yellow Paper names).
  https://keccak.team/files/Keccak-submission-3.pdf
- Note on Keccak parameters and usage, 2010: the change from 18 to 24 rounds.
  https://keccak.team/files/NoteOnKeccakParametersAndUsage.pdf
- Cryptographic sponge functions, version 0.1, 2011. https://keccak.team/files/CSF-0.1.pdf
- Bertoni, Daemen, Peeters, Van Assche, On the Indifferentiability of the Sponge Construction, EUROCRYPT 2008.
  https://keccak.team/files/SpongeIndifferentiability.pdf
- Keccak team pages: specifications summary https://keccak.team/keccak_specs_summary.html; the 2013 posts on
  capacity and suffixes https://keccak.team/2013/; third-party cryptanalysis https://keccak.team/third_party.html;
  the Crunchy Contest https://keccak.team/crunchy_contest.html; software performance
  https://keccak.team/sw_performance.html

Cryptanalysis

- Joux, Multicollisions in Iterated Hash Functions, CRYPTO 2004.
  https://link.springer.com/chapter/10.1007/978-3-540-28628-8_19
- Kelsey and Schneier, Second Preimages on n-bit Hash Functions for Much Less than 2^n Work, ePrint 2004/304.
  https://eprint.iacr.org/2004/304
- Wang, Yin, Yu, Finding Collisions in the Full SHA-1, CRYPTO 2005.
  https://link.springer.com/chapter/10.1007/11535218_2
- The first collision for full SHA-1 (SHAttered), ePrint 2017/190 https://eprint.iacr.org/2017/190; SHA-1 is a
  Shambles, ePrint 2020/014 https://eprint.iacr.org/2020/014
- SHA-2: ePrint 2011/286 (bicliques) https://eprint.iacr.org/2011/286; 2024/349 https://eprint.iacr.org/2024/349;
  2026/232 https://eprint.iacr.org/2026/232; 2026/353 https://eprint.iacr.org/2026/353; 2026/1080
  https://eprint.iacr.org/2026/1080; 2026/1120 https://eprint.iacr.org/2026/1120; the preprints
  2026/2867 https://eprint.iacr.org/2026/2867, 2026/2913 https://eprint.iacr.org/2026/2913, 2026/3565
  https://eprint.iacr.org/2026/3565, 2026/3586 https://eprint.iacr.org/2026/3586 and 2026/3595
  https://eprint.iacr.org/2026/3595 (abstracts read on 28 December 2026); the 41- and 42-step pairs of 2026/3565:
  https://github.com/whycreeper/sha256-sfs-collisions; the 39-step estimate of S. R. Wain: arXiv 2612.11613
  https://arxiv.org/abs/2612.11613
- SHA-3: ePrint 2019/147 https://eprint.iacr.org/2019/147; 2022/184 https://eprint.iacr.org/2022/184; 2024/1136
  https://eprint.iacr.org/2024/1136; 2025/439 https://eprint.iacr.org/2025/439; 2026/2090
  https://eprint.iacr.org/2026/2090; 2026/2107 https://eprint.iacr.org/2026/2107; 2026/3635
  https://eprint.iacr.org/2026/3635
- Handbook of Applied Cryptography, Chapter 9, 1996: the classical treatment of iterated hashes and MACs.
  https://cacr.uwaterloo.ca/hac/about/chap9.pdf

Implementation and cost

- Intel SHA Extensions white paper, July 2013.
  https://www.intel.com/content/dam/develop/external/us/en/documents/intel-sha-extensions-white-paper-402097.pdf
- Arm C Language Extensions: feature macros https://arm-software.github.io/acle/main/acle.html and Neon intrinsics
  https://arm-software.github.io/acle/neon_intrinsics/advsimd.html
- Intel's SHA-512 instructions: the manual's entry for `VSHA512RNDS2`, as copied at
  https://github.com/HJLebbink/asm-dude/wiki/VSHA512RNDS2; the processors, from
  https://en.wikipedia.org/wiki/SHA_instruction_set
- The hash rate of the Bitcoin network, 915 EH/s on average over seven days (21 December 2026).
  https://hashrateindex.com/blog/hashrate-index-roundup-december-21-2026/
- eBASH, cycles per byte, page version 3 December 2026. https://bench.cr.yp.to/results-hash.html

Ethereum

- Ethereum Yellow Paper, Shanghai version `efc5f9a` (2025-02-04): the definition of KEC.
  https://ethereum.github.io/yellowpaper/paper.pdf
- consensus-specs issues and pull requests on the beacon chain's hash: issue 612
  https://github.com/ethereum/consensus-specs/issues/612, pull request 779
  https://github.com/ethereum/consensus-specs/pull/779, pull request 227
  https://github.com/ethereum/consensus-specs/pull/227, issue 218
  https://github.com/ethereum/consensus-specs/issues/218, issue 151
  https://github.com/ethereum/consensus-specs/issues/151, pull request 11
  https://github.com/ethereum/consensus-specs/pull/11, pull request 5555
  https://github.com/ethereum/consensus-specs/pull/5555
- Specifications read in the snapshots of `sources/_clones/`: consensus-specs (`specs/phase0/beacon-chain.md`,
  `validator.md`, `specs/altair/p2p-interface.md`, `specs/deneb/beacon-chain.md`), `specs/gloas/p2p-interface.md`,
  `specs/izar/beacon-chain.md`), network-specs, the former devp2p repository (`transport/rlpx.md`,
  `discovery/discv4.md`, `discovery/enr.md`, `discovery/discv5/discv5-theory.md`), libp2p specs (`noise/README.md`,
  `peer-ids/peer-ids.md`), go-ethereum (`crypto/crypto.go`, `core/types`, `core/vm/opcodes.go`,
  `params/protocol_params.go`, `accounts/abi`, `trie`, `p2p/rlpx/rlpx.go`), and EIPs 152, 1014, 1052, 1803, 7904, 8321
  and 8526.
- Solidity v0.5.0 breaking changes. https://docs.soliditylang.org/en/latest/050-breaking-changes.html
- The Noise Protocol Framework, revision 34, Section 4.3. https://noiseprotocol.org/noise.html

Experiment

- `experiments/hash-functions/`: SHA-2, Keccak, SHA-3, SHAKE, cSHAKE, HMAC and HKDF in standard Python, with derived
  constants, traces, call counts and a self-test against `hashlib`. Its README lists the commands and their output.
- Research notes for this chapter: `sources/notes/hash-functions.md`; source excerpts in
  `sources/raw/hash-functions/`.

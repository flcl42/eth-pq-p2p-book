# Chapter 25. The quantum threat and Ethereum's exposure

> **In one paragraph.** Parts I to IV described a network that rests on elliptic curves: every account, every
> validator vote, every blob commitment and every node identity. This chapter explains what a large quantum computer
> would do to that network, in terms an engineer can check. It explains Shor's and Grover's algorithms without
> physics, gives the current resource estimates and expert timelines, separates forgery from "harvest now, decrypt
> later", and maps Ethereum's exposure mechanism by mechanism. It reports the claims of a classical attack made in
> December 2026 and the plan of the forks as it stands on 23 December 2026. It ends with a guide to Part V, whose
> chapters each take one row of the exposure map and redesign it.

**You need:** Chapters 2, 6, 9, 14, 17, 21 and 23. **You will meet again:** every chapter of Part V (26-40); the
exposure map of Section 25.6 is their table of contents.

## 25.1 A deadline that nobody can read

Go back to the home node in Lisbon. Its owner holds ETH in an account, runs a validator, and runs a node. Count the
private keys that this one person depends on:

- the **account key**, a secp256k1 key that signs transactions;
- the **validator signing key**, a BLS12-381 key that signs a vote in every epoch and a block now and then;
- the **node keys**: the secp256k1 key that identifies the execution client in discovery and RLPx, and the key
  that identifies the consensus client in libp2p.

Each of these keys has a public half that the network sees. The account's public key appeared in the first
transaction it sent. The validator's public key sits in the beacon state, readable by anyone. The node's public key
is printed in its Ethereum Node Record (ENR), because that is how other nodes find it.

Now add Mallory, and give her a machine that does not exist yet: a quantum computer large enough to compute a
private key from a public key. With such a machine, Mallory can sign as the account and empty it. She can sign as the
validator, and make it vote twice so that it is slashed. She can claim to be the node, and feed its peers false
records. Nothing in the protocol would tell honest nodes that anything is wrong, because every forged signature is
valid.

No such machine exists in November 2026. The engineering problem is that nobody can say when one will exist, and
that changing the cryptography of a running, permissionless network takes years. If changing takes longer than the
time that is left, the change starts too late, whatever the true date turns out to be.

In early December 2026 a second worry joined the first. An Ethereum Foundation researcher said that an improved
*classical* attack on elliptic curves exists, one that needs no quantum computer at all. The attack is not published.
Section 25.9.3 tells what was said, by whom and when, and what it does and does not establish.

So the chapter asks three questions, in this order:

1. **What exactly breaks?** Which algorithm, against which primitive, with which resources.
2. **When might it break?** What the estimates say, how fast they move, and what the experts expect.
3. **What is Ethereum doing about it?** The roadmap, the people, and the open decisions of November 2026.

To answer the first question we need a working picture of a quantum computer. It does not need to be a physicist's
picture. It needs to be precise enough to explain why some problems become easy and others do not.

## 25.2 A quantum computer for engineers

A classical register of n bits holds one of 2ⁿ values at a time. A **qubit** is the quantum counterpart of a bit. A
register of n qubits holds a list of 2ⁿ complex numbers, called **amplitudes**, one for each possible value. Gates
change all the amplitudes at once. When the program ends, you **measure** the register. Measurement returns one
value, at random, with a probability that depends on the size of that value's amplitude. All the other amplitudes are
lost.

This last rule is the one that engineers often miss. A quantum computer does not "try all keys in parallel and
return the right one". It holds information about all values, but it can only give you one sample. A quantum
algorithm is useful only if it arranges, before measurement, that the useful answers have large amplitudes and the
useless ones have amplitudes that cancel. The cancelling effect is called **interference**.

> **Analogy.** Think of noise-cancelling headphones. Two sound waves can add up or cancel, depending on how they
> line up. A quantum algorithm arranges its amplitudes so that wrong answers cancel and right answers add up. The
> analogy stops being true quickly: amplitudes are not sound waves, and the "headphones" must be designed separately
> for each problem. That is exactly why only some problems get a quantum speed-up.

Interference works well for problems with a hidden regular pattern, such as a period. It works poorly for problems
without any structure. Shor's algorithm uses the first case; Grover's algorithm is the best that can be done in the
second.

Real qubits are noisy. The resource estimates in this chapter assume **physical qubits** that fail about once in a
thousand operations (an error rate of 10⁻³). To compute for millions of steps, a quantum computer must use **quantum
error correction**: it spends many physical qubits to build one reliable **logical qubit**, and it repeats a cycle of
error checks; the estimates below assume one cycle per microsecond. A resource estimate therefore has two levels:

- the **logical** cost: how many logical qubits the algorithm needs, and how many expensive gates it runs (the usual
  unit is the **Toffoli gate**, a three-qubit gate that costs far more than the others in error-corrected
  hardware);
- the **physical** cost: how many physical qubits, at which error rate and cycle time, are needed to run that logical
  circuit, and how long it takes in wall-clock time.

A **cryptographically relevant quantum computer (CRQC)** is a machine that can run Shor's algorithm against the
public-key sizes in real use, such as 256-bit elliptic curves or 2048-bit RSA. **Q-day** is the date on which a CRQC
becomes available to an attacker. Both terms are used throughout Part V.

## 25.3 Shor's algorithm: why elliptic curves fall

### 25.3.1 The problem that Shor solves

Every public-key scheme that Ethereum uses today has the same shape. Chapter 2 explained it for elliptic curves. A
private key is a number k, and the public key is the point Q = k·G. Here G is a fixed generator point on the curve,
and "k·G" means "add G to itself k times", computed quickly by doubling and adding. Going from k to Q is cheap. Going
back from Q to k is the **elliptic-curve discrete logarithm problem (ECDLP)**. For a curve whose group has about 2²⁵⁶
elements, the best publicly known classical attacks need about 2¹²⁸ curve operations. That is what "128-bit security"
means for secp256k1, and by every published attack it is far beyond any classical computer. On 3 December 2026 an
Ethereum Foundation researcher said that an improved classical attack exists; it is unpublished and its cost is not
known (Section 25.9.3). This section is about the quantum attack, which is published and well understood.

Shor's algorithm turns this problem into a search for a **period**. Define a function of two numbers:

```text
f(a, b) = a·G + b·Q          (a point on the curve)
        = a·G + b·k·G
        = (a + b·k)·G
```

Now shift the inputs by (k, -1):

```text
f(a + k, b - 1) = (a + k + (b - 1)·k)·G = (a + b·k)·G = f(a, b)
```

So f repeats itself whenever the inputs move by the vector (k, -1), or by any multiple of it. The secret key is
written into the period of a function that anyone can evaluate, because G and Q are public. A classical computer
cannot see the period without, in effect, solving the discrete logarithm. A quantum computer can:

1. Put two input registers into a state that holds all pairs (a, b) at once.
2. Compute f(a, b) into a third register. This is the expensive part: elliptic-curve additions done as reversible
   quantum circuits, which is where the millions of Toffoli gates go.
3. Apply the **quantum Fourier transform** to the input registers. This is the interference step. Inputs that are
   consistent with the period add up; all others cancel.
4. Measure. The result is a random pair of numbers that is linked to the period by a simple equation. A classical
   computer solves that equation and gets k, usually after one or a few runs.

The same idea breaks factoring (RSA), because factoring also reduces to finding the period of a function. It also
breaks every group in which the discrete logarithm is the hard problem. In Ethereum these are the secp256k1 curve of
accounts and node keys, the BLS12-381 curve of validator keys and KZG commitments, the X25519 curve of libp2p's
Noise handshake, and the BN254 curve of today's zk-SNARK verifiers. A pairing does not help: a pairing-based scheme
is still built on discrete logarithms in elliptic-curve groups. BN254 also has a separate, classical problem. On
6 December 2026 the Ethereum Foundation warned that BN254 "should now be treated as insecure, including against
classical, non-quantum attackers"; the warning gives no reason (Section 25.9.3).

Three properties of Shor's algorithm matter for an engineer:

- **It recovers the private key.** This is not a weakening. Once Mallory has k, every signature she makes with it is
  indistinguishable from the owner's.
- **It needs only the public key.** No signature, no traffic, no interaction with the victim.
- **Its cost grows slowly with the key size.** Doubling the curve size multiplies the quantum work by a modest
  factor, not by 2¹²⁸. Bigger keys are not a defence.

### 25.3.2 What it needs: the resource estimates

The numbers below are the best public estimates as of December 2026. Most papers count only logical
qubits and gates. Where the table gives physical qubits, it assumes a planar grid of superconducting qubits with a
physical error rate of 10⁻³ and surface-code error correction; only the Litinski row assumes a photonic machine.

Table 25.1 - Published resource estimates for Shor's algorithm

| Target | Logical qubits | Toffoli gates | Physical qubits | Wall-clock time | Source |
|---|---|---|---|---|---|
| RSA-2048 | not stated in abstract | not stated in abstract | 20 million | 8 hours | Gidney and Ekerå 2019, as cited by Gidney 2025 |
| RSA-2048 | not stated in abstract | not stated in abstract | fewer than 1 million | less than 1 week | Gidney, arXiv 2505.15917 (May 2025) |
| 256-bit ECDLP | 1,100 | more than 100 billion | "very large" | "exorbitant" | Chevignard et al., as cited by Babbush et al. 2026 |
| 256-bit ECDLP | more than twice Chevignard's | about 200 million | about 9 million (photonic) | not compared | Litinski 2023, as cited by Babbush et al. 2026 |
| secp256k1 ECDLP | 1,200 | 90 million | fewer than 500,000 | about 23 min | Babbush et al. (Google Quantum AI, EF, Stanford), March 2026 |
| secp256k1 ECDLP | 1,450 | 70 million | fewer than 500,000 | about 18 min | same |
| secp256k1 ECDLP | 1,192 | about 72 million (2^26.11) | not stated | not stated | Schrottenloher, arXiv 2606.02235 (June 2026), circuits published; second variant: 1,446 qubits, about 58 million |
| secp256k1 ECDLP | 835 | about 2 billion (2^30.88) | not stated | not stated | Luo et al., arXiv 2607.13816 (July 2026), circuits published |

The two rows with times for secp256k1 come from the whitepaper "Securing Elliptic Curve Cryptocurrencies against Quantum
Vulnerabilities: Resource Estimates and Mitigations" (dated 30 March 2026). Its authors are researchers from Google
Quantum AI, UC Berkeley and Stanford, and Justin Drake of the Ethereum Foundation. The authors did not publish the
circuits. Instead they published a zero-knowledge proof that circuits of the stated sizes exist, so that others can
check the claim without receiving an attack recipe.

The wall-clock times come from a simple model in the same paper: a control-system reaction time of 10 µs per step
and a 50 % overhead per Toffoli gate. Check the order of magnitude yourself:

```text
70,000,000 Toffoli × 10 µs × 1.5 = 1,050 s ≈ 17.5 min     (paper: 18 min)
90,000,000 Toffoli × 10 µs × 1.5 = 1,350 s ≈ 22.5 min     (paper: 23 min)
```

**The circuits are public now.** The secret did not last long. In June 2026 André Schrottenloher published a circuit
design of nearly the same size: about 1.5 % more qubits and 6.5 to 10 % fewer Toffoli gates. In July another group
published one with 835 logical qubits, the smallest number so far, at the price of about 22 times more gates than the
whitepaper's compact circuit. The simple time model above shows what this price means: 1.98 billion × 10 µs × 1.5 is
about 8 hours for one key (our arithmetic). Such a circuit suits a machine with few qubits that attacks old keys. It
cannot race against a transaction.

The whitepaper adds one more trick. The first half of the computation depends only on the curve parameters, which are
the same for every key. A machine can do that half in advance and wait in a **primed** state. When a public key appears,
only the second half remains: about 9 to 12 minutes. The paper uses "about 9 minutes" per key as its working figure for
a first-generation fast machine.

Three observations from this table shape the rest of Part V.

**Elliptic curves fall before RSA.** At the same classical security, an elliptic-curve key is much smaller than an
RSA key, so Shor's circuit for it is smaller. In Table 25.1 the 256-bit curve needs fewer than 500,000 physical
qubits and about 20 minutes, while RSA-2048 needs up to a million qubits and up to a week. All of Ethereum's
public-key cryptography is elliptic-curve cryptography, so Ethereum is in the first group to be exposed.

**BLS12-381 is only slightly harder.** Its coordinates are 381 bits long, so some quantum registers grow by about
50 %. The whitepaper says this "may require a somewhat larger CRQC" but that ECDLP on this curve should still be
"accessible to the first CRQCs". Validator keys and KZG commitments must therefore be treated as falling at about the
same time as account keys.

**The estimates move fast, and in one direction.** For RSA-2048 the physical-qubit estimate fell from 20 million to
under 1 million in six years. For 256-bit elliptic curves it fell from about 9 million to under 500,000 between 2023
and 2026, "nearly a 20 fold reduction" in the whitepaper's words. The sources trace the gains to better arithmetic
circuits and better error-correction layouts, not to bigger machines. A plan that assumes a fixed resource estimate
is out of date within a few years.

> **Status (December 2026).** The physical estimates for ECDLP (qubits and minutes) come from one whitepaper. Its
> circuit sizes were first proved only in zero knowledge; since June 2026 an independent preprint gives explicit
> circuits of about the same size. The RSA estimate is a single-author preprint. None of them describes an existing
> machine.

### 25.3.3 Fast and slow machines: three kinds of attack

The whitepaper adds a distinction that matters more for Ethereum than the raw numbers. Quantum hardware comes in
**fast-clock** designs (superconducting, photonic and spin qubits), with error-correction cycles of about a
microsecond, and **slow-clock** designs (neutral atoms, ion traps), whose operations are much slower. On a slow-clock
machine the same circuit takes far longer than 9 minutes. The paper then sorts attacks by how fast they must be:

- **On-spend attack.** The attacker sees a transaction in the public mempool, reads the public key from its
  signature, computes the private key, and broadcasts a competing transaction before the first one is included. The
  attack must finish within the settlement time of the chain: "about 12 seconds for Ethereum" in the paper's words.
- **At-rest attack.** The attacker targets a public key that stays visible for a long time: a reused account, an
  admin key, a validator key in the registry. Days or months of computation are acceptable.
- **On-setup attack.** The attacker breaks a fixed public parameter of a protocol once, and obtains a reusable
  backdoor. The paper's example is the secret ("toxic waste") of a trusted-setup ceremony, which can be computed as a
  discrete logarithm from the published parameters. After that, the attack runs on a classical computer.

For Ethereum the paper concludes that early fast-clock machines are "unlikely to be able to launch on-spend attacks",
because 9 minutes is far longer than a 12-second slot, and that the main threat is at-rest. Section 25.6 shows where
each kind of attack applies, including the one place where an on-setup attack applies.

A paper of 8 December 2026 makes the margin of the on-spend attack smaller (Khattar et al., arXiv 2612.13694; Babbush,
Gidney and Ekerå are among the authors). Its authors split the work over several primed machines. They estimate that
13 fast-clock machines with quantum links between them, or 37 with ordinary links, need about 21 seconds after they
see a secp256k1 key. That is still longer than one slot, but a transaction that waits two slots would be in danger. No
such machine exists. Chapter 39 says what this means for accounts that migrate.

## 25.4 Grover's algorithm: why hashes survive

### 25.4.1 Searching without structure

Many security properties reduce to a search with no structure: find the AES key that turns this plaintext into this
ciphertext; find an input whose Keccak-256 hash equals this value. There is no period to find and no algebra to
exploit. A classical computer must try about N candidates for a search space of size N. Section 45.13 gives these
classical bounds for SHA-256 and Keccak-256 and the best published attacks on reduced versions of them.

**Grover's algorithm** solves such a search with about √N evaluations of the function instead of N; more precisely,
about (π/4)·√N iterations. Each iteration evaluates the function on all candidates at once (as amplitudes), marks the
right one by flipping the sign of its amplitude, and then applies an interference step that moves a little amplitude
from all wrong candidates to the marked one. After about (π/4)·√N iterations the right answer holds almost all the
amplitude, and a measurement returns it. If you stop too early or too late, the probability of success falls.

For an n-bit key, N = 2ⁿ and √N = 2^(n/2). That is the origin of the practical rule: **Grover halves the bit security
of symmetric keys and hash preimages.**

Table 25.2 - What Grover does to the symmetric primitives in Ethereum's networking

| Primitive | Where used | Classical work | Grover iterations (about) |
|---|---|---|---|
| AES-256-CTR | RLPx frame encryption (Chapter 9) | 2²⁵⁶ | 2¹²⁸ |
| ChaCha20-Poly1305, 256-bit key | libp2p Noise sessions (Chapter 17) | 2²⁵⁶ | 2¹²⁸ |
| Keccak-256 preimage | addresses, block and state roots, node IDs | 2²⁵⁶ | 2¹²⁸ |
| SHA-256 preimage | SSZ hash tree roots, gossip message IDs | 2²⁵⁶ | 2¹²⁸ |
| HMAC-SHA256, 256-bit secret | Engine API JWT (`HS256`, Chapter 13) | 2²⁵⁶ | 2¹²⁸ |
| AES-128 (for comparison) | NIST's Category 1 reference | 2¹²⁸ | 2⁶⁴ |

### 25.4.2 Why the square root is weaker than it looks

Even 2⁶⁴, the weakest row in Table 25.2, is not a practical attack, for three reasons.

**Grover is sequential.** The iterations must run one after another on the same quantum state. Suppose,
generously, that one iteration took 1 µs. This is an assumption for illustration only; a real iteration contains a
whole error-corrected AES circuit and takes far longer. Then

```text
2^64 iterations × 1 µs = 1.8 × 10^13 s ≈ 585,000 years
```

**Grover parallelises badly.** Split the search space among K machines. Each machine searches N/K candidates and needs
√(N/K) iterations. The total time falls only by √K, not by K:

```text
N = 2^128, K = 2^20 machines (about one million)
each machine runs √(2^128 / 2^20) = 2^54 iterations
speed-up over one machine: 2^64 / 2^54 = 2^10 = 1,024
```

A million quantum computers buy a factor of about a thousand; a million classical computers buy a factor of a
million. The Google-EF whitepaper makes the same point about Bitcoin mining: Grover "does not parallelize well", and
its quadratic speed-up "is all but consumed by the overheads of quantum error correction".

**NIST counts 128-bit symmetric security as enough.** In its transition report NIST IR 8547 (final version, 27
October 2026), NIST writes that "all NIST-approved symmetric primitives that provide at least 128 bits of classical
security are believed to meet the requirements of at least Category 1", the lowest of its five post-quantum security
categories. The reference points of that scale are themselves symmetric: Category 1 is key search on a 128-bit block
cipher (example AES-128), Category 2 is collision search on a 256-bit hash function (example SHA-256), and Category 5
is key search on a 256-bit block cipher (AES-256). Post-quantum signature schemes are rated against these references.

So "double the key length" is a conservative margin, not a necessity. Ethereum's network already uses 256-bit keys for
its session ciphers and 256-bit hashes everywhere, so it has that margin today.

> **Common mistake.** "A quantum computer breaks hashes, so it breaks Merkle proofs, addresses and proof-of-work."
> It does not. Grover gives a square-root speed-up on an unstructured search, and nothing better is known for a good
> hash function. A 256-bit hash keeps about 128 bits of preimage security against a quantum attacker, the same as the
> classical security that secp256k1 was believed to have until December 2026 (Section 25.9.3). What breaks is the
> *algebra* of public keys, not the hashing around them.

### 25.4.3 What survives, and why that decides the replacements

Put Shor and Grover side by side:

- Shor needs **structure**: a group in which a secret is hidden in a period. Every elliptic-curve and RSA scheme has
  this structure by design, because the structure is what makes public keys, key agreement and aggregation work.
- Grover needs **no structure**, but gives only a square root, and that square root is expensive and sequential.

So any scheme whose security rests only on a hash function or a symmetric cipher keeps most of its security. This
includes signature schemes built from hash functions alone (Chapter 26), Merkle-tree commitments, and proof systems
such as STARKs whose soundness rests on hashes. Other families, mainly **lattice-based** schemes, are built on
mathematical problems for which no practical quantum algorithm like Shor's is known. They are believed to be secure,
but the belief rests on newer and less studied assumptions. This difference, between "rests on a hash" and "rests on
a newer hard problem", is the root of the main cryptographic decision of Part V (Section 25.7).

Late 2026 showed what "less studied" can mean. In July 2026 Anthropic reported that an AI model had improved the best
key-recovery attack on HAWK, a lattice-based signature candidate. For its smallest size the cost fell from 2⁶⁴ to 2³⁸;
Anthropic added that the result "is specific to HAWK". On 30 November 2026 Anthropic published four lattice papers
with a machine-checked formalisation in Lean 4. The main result is a quantum algorithm that "solves search Module-LWE
in quasi-polynomial time, for every fixed rank". **Search Module-LWE** is the problem under ML-KEM and, together with
a sister problem, under ML-DSA. Anthropic's own summary limits the result: "The results are asymptotic, and the
algorithms are not practical for the parameter sets of ML-KEM and ML-DSA." Cloudflare called it a **galactic
algorithm**: faster in theory, but slower than known attacks at every size in practical use. By Cloudflare's reading,
an attack on ML-DSA with it would cost "of the order of 2^x, for values of x greater than a thousand", against a
target of 2^128. We know of no practical quantum attack on lattices on 23 December 2026. But the result touched
exactly the structured lattices of NIST's standards, and hash functions were not touched at all.

### 25.4.4 How many bits are enough: from 128 to 160

For years 128 bits was the target almost everywhere in Ethereum. On 14 December 2026 the two new signature schemes,
leanXMSS for validators and leanSPHINCS for accounts (Section 25.7), were set to 160 bits. This subsection explains
what such a number means, what a quantum computer does to it, and why 160 was chosen.

**What "k bits" means.** A scheme has **k bits of security** if an attacker who does q units of work succeeds with
probability at most q / 2ᵏ, for every q. For the two schemes, one unit is one call of Keccak-f, the permutation inside
Keccak-256. An attacker who makes 2¹⁰⁰ calls against 160 bits succeeds with probability at most 2¹⁰⁰ / 2¹⁶⁰ = 2⁻⁶⁰.

**Where the number comes from.** Both schemes keep only the first 20 bytes of every Keccak-256 output, and 20 bytes are
160 bits. To forge a signature, Mallory must find an input whose shortened hash equals one given value. Each try
succeeds with probability 2⁻¹⁶⁰. A **collision** is much easier: two inputs of her own choice with the same 160-bit
hash take only about 2⁸⁰ tries. The schemes are therefore built so that such a collision does not help her. Every hash
call includes a public value of the signer and the position of the call in the signature (Section 26.5.4), so an input
that is useful in one place is useless in every other place.

**What the width costs.** A signature is a list of hash values. A wider hash makes each value longer, and it also
makes the list longer, because there are more message bits to sign. So the bytes grow with the square of the width:
from 128 to 160 bits, a factor of about 1.25² ≈ 1.56. Table 25.5 gives the resulting sizes.

**What is proved, also against a quantum computer.** Both schemes come with a security proof that the proof checker
Lean 4 has verified. The proof works in the **random permutation model**: it replaces Keccak-f by a permutation chosen
at random, and counts the calls. In that model both schemes have 159 bits against a classical attacker who targets
one user. The quantum statement counts two things: P, the number of queries that run in parallel, and d, the number
of rounds that must run one after another. For leanXMSS, if d ≤ 2⁴⁰ and P × d ≤ 2¹⁰⁹, Mallory forges with probability
at most 1/2. For leanSPHINCS the limit on P × d is 2¹⁰⁸ for a standard key and 2¹⁰⁷ for an automated key, the variant
for heavy signers (Section 26.11.2).

> **Example.** *The quantum bound in machines.* Assume again 1 µs per sequential step, as in Section 25.4.2.
> 2⁴⁰ steps take about 1.1 × 10⁶ s, or 12.7 days. In that time Mallory needs P = 2¹⁰⁹ / 2⁴⁰ = 2⁶⁹ ≈ 5.9 × 10²⁰ quantum
> computers before the proof allows her a success probability above 1/2. The simple rule "Grover halves the bits" gives
> 2⁸⁰ iterations for a 160-bit hash. But that count is for one machine that runs all of them in sequence: 2⁸⁰ µs is
> about 38 billion years. Both numbers describe the same fact: Grover parallelises badly.

**What is not proved.** Nothing in the proof concerns the real Keccak-f. That it behaves like a random permutation is
an assumption, supported by years of public analysis (Section 45.13). NIST has not rated the two schemes, so none of
its categories applies to them. And the proof is about forging signatures only. Other parts of Ethereum still have
other levels on 22 December 2026:

- **Proofs of many signatures** from leanVM claim 128 bits, and 64 bits against a quantum attacker who may run a long
  sequential search (Section 27.4.6).
- **Votes** sign a 32-byte root, and 32 bytes give 128 bits against collisions (Section 43.2.4).
- **Addresses** have 20 bytes: 160 bits against finding a key for one given address, but only 80 bits against
  collisions.

> **Design decision: 160 bits as the long-term security level**
>
> - **The question.** How much work should an attack on Ethereum's new signatures cost, and so how wide should their
>   hash values be? Decided between 7 and 14 December 2026.
> - **The options.** 128 bits (16-byte values), the level of the earlier drafts and of most of Ethereum; 144 bits
>   (18 bytes), agreed for a few days; 160 bits (20 bytes); 192 bits (24 bytes).
> - **The choice and the reason.** 160 bits. Vitalik Buterin's post of 14 December 2026 gives the basic reason to go
>   above 128: "the need to be really sure about security for a long period of time, in the face of great uncertainty
>   about AI cryptanalysis capabilities on hashes". Some users of the chain can never be upgraded: contracts without
>   an upgrade key, hardware wallets, bridges with a fixed proof format. The old width is built into many places, so
>   a change is expensive and should bring a large gain: "Going to 144 bits is too small, going to 160 bits is a
>   significant gain that is worth it."
> - **If we had chosen differently.** At 128 bits a validator signature would be about a third smaller, and no known
>   attack would break it. But a better attack on Keccak would have less distance to cover, and a second migration
>   would be needed. At 192 bits the post sees "diminishing returns", and it adds that "Going above 160 bits will
>   require changing the address format", which is 20 bytes long.
> - **Status.** Specified in both signature schemes; an audit of each is running. For the rest of Ethereum it is a
>   long-term goal, "not soon, but eventually". On the testing call ACDT #107 of 14 December, Kevaundray Wedderburn
>   of the EF said: "we're moving from 144 to 160 bits of security, and this will sort of be the new standard for the
>   Ethereum protocol".

## 25.5 Two different threats: forgery and "harvest now, decrypt later"

Public-key cryptography does two jobs in Ethereum. It **authenticates**: a signature proves that the holder of a key
approved a message. It also **protects confidentiality**: a key agreement such as ECDH gives two peers a shared secret
that encrypts their session. A quantum computer attacks both jobs, but the two attacks have different timing, and
the difference decides what must be done first.

### 25.5.1 Forgery: an attack on authenticity, in the future

**Forgery** means that Mallory computes a private key and signs new messages with it. Three facts follow from the
mechanics:

- **Mallory needs the quantum computer at the time of the attack.** A signature that a node verified in 2026 stays
  verified. Mallory cannot go back and change what honest nodes accepted.
- **Mallory needs the public key, nothing else.** Any key that is public while a CRQC exists is exposed.
- **The damage is to the future.** The Ethereum Foundation's post-quantum team puts it this way on pq.ethereum.org:
  "The realistic failure mode is stolen funds and impersonation, not rewriting finalized history. Past transactions
  and finalized blocks remain valid."

There is one important limit to the last point. If Mallory obtains the keys of a large share of the validators, she
can do damage at the head of the chain and from then on. The Google-EF whitepaper lists the thresholds: with more
than one third of the validators she can stop finality; with more than half she controls the fork choice and can
cause deep reorganisations of non-finalized blocks; with more than two thirds she can finalize conflicting chains.
Nodes that are online and follow the chain still refuse to revert blocks they have already finalized (Chapter 15),
so "rewriting history" for them would need a social decision, not a protocol rule.

### 25.5.2 Harvest now, decrypt later: an attack on confidentiality, starting today

**Harvest now, decrypt later (HNDL)** means that Mallory records encrypted traffic today and stores it. When she
has a CRQC, she breaks the key agreement of each recorded handshake, derives the session keys, and reads the
traffic. The attack starts now, even though the computer does not exist yet. Data that must stay secret for ten
years is already exposed if it travels today under an elliptic-curve key agreement. This is why NIST and the US
government give key establishment an earlier deadline than signatures (Section 25.9).

HNDL breaks only confidentiality. Mallory can read what was said; she cannot change what honest nodes accepted at
the time. The pq.ethereum.org FAQ draws the conclusion for blockchains: "In blockchains, this risk mainly affects
confidentiality, not ownership ... recording transactions today does not enable retroactive theft of funds."

### 25.5.3 Which threat matters for which part of Ethereum

A public blockchain has little that is confidential. Every block, transaction, vote and blob is published so
that everyone can check it. Recording and later decrypting a gossip session would reveal content that is on chain
anyway. What *is* secret on the network is **metadata**: which peer first relayed which transaction (and so, often,
which IP address sent it), which IP address runs which validator, and which subnets a node subscribes to. Chapter 24
showed that validators can be linked to IP addresses today by watching gossip timing, without breaking any
cryptography. HNDL adds one more group of observers: someone on the path between two nodes (an internet provider, a
state) who recorded the encrypted sessions and decrypts them later. A peer already sees the plaintext, because the
encryption only protects the link between two nodes.

How much that matters is a matter of judgement, and the sources disagree:

- A 2025 survey by the Privacy and Scaling Explorations (PSE) team of the Ethereum Foundation concluded that forward
  secrecy "does not seem to be a problem at the P2P layer".
- A libp2p proposal of June 2026 (libp2p/specs#723) takes the opposite engineering view: classical Noise sessions are
  "open to harvest-now-decrypt-later", so add a post-quantum key exchange now, while keeping classical
  authentication, because authentication "cannot be broken retroactively". This argument assumes that the classical
  identity keys (secp256k1 in Ethereum, Ed25519 in many other libp2p networks) stay hard for classical computers
  until Q-day.

Both positions agree on the asymmetry, and that asymmetry is the key result of this section. Confidentiality must be
fixed *before* Q-day, because recordings made before the fix stay exposed forever. Authentication only has to be
fixed *by* Q-day, because a forged signature needs the computer at the moment of use. Both rules assume that
elliptic curves resist classical attackers. The claims of December 2026 (Section 25.9.3) put that assumption in
question, without any published attack.

Table 25.3 - Which threat applies to which part of Ethereum

| Part of Ethereum | Forgery (needs a CRQC at attack time) | HNDL (recording starts today) |
|---|---|---|
| Accounts and transactions | yes: theft from any account whose public key is known | no: transactions are public |
| Validators and consensus | yes: forged votes and blocks, slashing, finality attacks | no: votes are public |
| Blob commitments (KZG) | yes, once for all: an on-setup attack on the trusted setup | no: blobs are public |
| Node identity (ENR, discovery, handshakes) | yes: impersonation of a specific node | no |
| Encrypted peer sessions (RLPx, Noise, TLS) | only through the identity keys above | yes: metadata of recorded sessions |
| Off-chain systems (custody, private order flow, encrypted messaging) | yes | yes, and often the main risk |

So for the chain itself, forgery is the threat, and the clock runs from Q-day. For the network's encrypted sessions,
HNDL is the threat, and the clock already runs. The priorities of Section 25.10 follow this table: accounts and
validators first because they hold value and votes, and on the network a cheap fix for confidentiality first,
identity later.

> **Common mistake.** "HNDL means that recorded blocks can later be forged." A recorded signature does not help a
> forger, and a block that honest nodes finalized in 2026 stays finalized. HNDL is about *reading* old encrypted
> traffic. The danger for signatures is different: a public key recorded today (from a transaction, an ENR or the
> validator registry) is the input to a forgery tomorrow. Recording public keys is pointless, because they are public
> anyway.

## 25.6 The exposure map, mechanism by mechanism

Now we can go through the node of Chapter 1 and mark every place where it depends on a quantum-vulnerable primitive.
For each mechanism, ask four questions: which primitive, is the public value visible, what does a CRQC allow, and
what is the planned replacement.

Table 25.4 - Ethereum's exposure map (status on 23 December 2026)

| Mechanism | Primitive today | Public value visible? | What a CRQC allows | Planned direction | Chapter |
|---|---|---|---|---|---|
| Account transactions | ECDSA, secp256k1 | after the account's first transaction | at-rest theft from the account | frame transactions (EIP-8141) with hash-based leanSPHINCS signatures | 39 |
| EIP-7702 delegations, contract admin keys | ECDSA, secp256k1 | yes, once used | takeover of contracts and delegated accounts | same, plus restricting `ecRecover` (EIP-8151) | 39 |
| Attestations, blocks, other validator messages | BLS, BLS12-381 | always (deposit, registry) | forged votes, slashing, finality and fork-choice attacks | leanXMSS signatures | 26, 31 |
| Aggregation of votes | adding BLS signatures | - | the same; and no replacement can be added up | at first fewer voters and no aggregation (PQ Orbit); later proofs of many signatures (leanVM) | 27, 28, 31 |
| RANDAO reveal | BLS signature | always | predicting a validator's future reveals | per-validator Merkle tree of secrets ("VRF root") | 31 |
| Sync committees | BLS | always | forged light-client updates | removed in Izar (EIP-8390) | 22, 31 |
| `0x00` withdrawal credentials | BLS key | yes | taking over the withdrawal rights | no new `0x00` validators (EIP-8365); retirement of the old ones (EIP-8433, a draft) | 41 |
| Blob commitments, PeerDAS cell proofs | KZG on BLS12-381, trusted setup | setup parameters are public | on-setup attack: forge any cell proof, fake availability | Merkle commitments plus a STARK (EIP-8479 draft) | 23, 40 |
| RLPx handshake | ECIES with secp256k1, ECDSA | node key is in the ENR | impersonation; decryption of recorded sessions | KEM-based handshakes (proposals only) | 9, 38 |
| discv4 packets | ECDSA per packet | yes | packets under any node ID | open | 8, 38 |
| discv5 handshake | ECDH and an identity signature, secp256k1 | yes | impersonation; decryption of recorded sessions | open | 8, 18, 38 |
| ENR (identity scheme `v4`) | ECDSA signature | yes | forged node records | open: no post-quantum signature fits 300 bytes | 8, 38 |
| libp2p Noise over TCP | X25519 plus a secp256k1 identity signature | yes | impersonation; decryption of recorded sessions | hybrid Noise with ML-KEM (proposed) | 17, 38 |
| libp2p TLS 1.3 over QUIC | X25519 or hybrid X25519MLKEM768, secp256k1 certificate | yes | impersonation; decryption only of non-hybrid sessions | hybrid key exchange (in use where both sides support it) | 17, 38 |
| Engine API | HMAC-SHA256 with a 256-bit shared secret | no | nothing practical (Grover only) | none needed | 13 |
| Hashes, session ciphers | Keccak-256, SHA-256, AES-256, ChaCha20 | - | square-root search only | none needed | 2 |

Every mechanism in the "primitive today" column is **Mainnet**. The replacements have different status labels.

- **Scheduled for Hegotá**, the next fork after Glamsterdam: frame transactions (EIP-8141), the registry of
  post-quantum validator keys (EIP-8483), the end of new `0x00` validators (EIP-8365), a way to switch off the ECDSA
  key of an account (EIP-7851) and the restriction of `ecRecover` (EIP-8151, Chapter 39).
- **Scheduled for Izar**, the fork after it: leanXMSS signatures and the new RANDAO (EIP-8530), PQ Orbit (EIP-8558),
  and the removal of the sync committees (EIP-8390).
- **In no fork**: aggregation of votes by proofs is **Devnet** in lean consensus and **Specified** for the beacon
  chain. The KZG replacement (EIP-8479, still an open pull request) and EIP-8433 are **Specified** as drafts.
- **The network's own keys**: hybrid key exchange runs on **Mainnet** QUIC connections, but only through library
  defaults, not through any Ethereum specification. KEM-based RLPx handshakes and hybrid Noise are **Proposed**.
  Post-quantum discovery and ENRs are at the **Idea** stage.

The table has three groups of rows: what holds value (accounts and contracts), what decides the chain (validators,
aggregation, randomness, data availability), and what holds the network together (node identities and sessions).
The next subsections take them in that order.

### 25.6.1 Accounts and transactions

An Ethereum address is the last 20 bytes of the Keccak-256 hash of the public key. As long as an account has never
sent a transaction, only the hash is public, and a hash does not give Shor anything to work on. The first
transaction reveals the public key, because anyone can recover it from the signature. From then on the account is
exposed at rest, for as long as it exists. Unlike in Bitcoin, where users can move funds to a fresh address with every
payment, an Ethereum account usually lives for years, and with it the exposed key.

The whitepaper measures this. Among the 1,000 accounts with the largest ETH balances, those that have sent a
transaction held about 20.5 million ETH when the paper was written. At about 9 minutes per key, a single fast-clock
CRQC needs

```text
1,000 keys × 9 to 12 min = 9,000 to 12,000 min ≈ 6.3 to 8.3 days
```

which agrees with the paper's statement of "less than nine days". The paper finds a further 2.5 million ETH in
at least 70 of the 500 contracts with the largest ETH balances, because admin keys control them.

The EF post-quantum team ranks the risks in this order: (1) user accounts, (2) high-value operational keys of
exchanges, bridges and custodians, (3) governance and upgrade keys, (4) validator keys. It also gives one piece of
good news: long-dormant funds with exposed keys are "closer to 0.1%" of the ETH supply (an EF estimate), against
about 5 % of Bitcoin's supply.

What the network sees of this: a post-quantum account signature is much larger than 65 bytes. The candidate that
the execution-layer community chose in 2026, leanSPHINCS, has a 6,772-byte signature (Section 26.11.2), about 104
times an ECDSA signature. Every transaction in the pool and in every block grows by that much, until signatures can
be aggregated in the mempool. Chapter 39 follows this through the transaction pool.

### 25.6.2 Validators, aggregation and randomness

Validator keys are the opposite of account keys: they are public from the first day, by design. The BLS public key is
in the deposit and in the beacon state, because every node needs it to verify votes. There is no hiding behind a hash
and no fast way to rotate a key; today a validator that wants a new key must exit and deposit again. (Hegotá lets it
register a post-quantum key in advance, Section 41.4.) So every validator key is exposed at rest, the moment a CRQC
exists.

What can Mallory do with validator keys? The whitepaper's thresholds (Section 25.5.1) give the answer by share of
stake. How long does it take? The paper estimates that 20 fast machines "would need more than nine months" to take
two thirds of the validators, assuming about one million of them. Check it with today's count. Two thirds of 786,795
active validators is 524,530 keys. For a long campaign, count the full 18 to 23 minutes of machine time per key,
since priming only moves the first half of each run earlier (our reading of the paper):

```text
524,530 keys × 18 min / 20 machines = 472,077 min ≈ 328 days
524,530 keys × 23 min / 20 machines = 603,210 min ≈ 419 days
```

That is about 11 to 14 months, in line with the paper. There is "safety in numbers", as the paper says. But the same
paper warns that this assumes a spread-out validator set, and that an attacker could instead target the key
infrastructure of large staking pools. Note also that consolidation works against safety in numbers here. After
EIP-7251 a validator can hold up to 2,048 ETH, and up to 8,192 ETH after Izar (EIP-8561). So the same stake can sit
behind far fewer keys, and fewer keys means less work for Mallory.

One stolen key can also do more harm than its own stake. Since Electra one attester slashing can name the validators of
a whole slot, up to 131,072 of them, and today it is checked against the sum of their BLS keys. If curves become weak, a
forger may need only one discrete logarithm, that of the sum. This was the reason to switch off attester slashings from
7 January 2027 until Izar (EIP-8560, Section 41.8.1).

For the network, though, the main problem with validators is not the attack. It is the cure. Chapter 21 showed that
the beacon chain lets about 790,000 validators vote in every epoch because BLS signatures can be added together: a
committee's votes become one 96-byte aggregate, and the network carries aggregates instead of tens of thousands of
signatures. The replacements cannot be added together. Section 25.8 does the arithmetic.

Two smaller mechanisms ride on BLS and need their own repairs:

- **RANDAO.** Each proposer reveals a BLS signature over the epoch number, and the reveals are mixed into the
  randomness that selects future proposers and committees. A BLS signature is unique, so the proposer has no choice
  over its reveal. A hash-based signature is not unique, so a proposer could try many signatures and keep the one that
  gives a favourable result. EIP-8321 (a hash-chain RANDAO, declined for Hegotá) also notes that with Shor "a quantum
  computer can recover a validator's key and predict its future reveals". Izar replaces the reveal by a leaf of a
  per-validator Merkle tree of secrets (EIP-8530, Section 31.6.5).
- **Sync committees.** 512 validators sign every slot for light clients. Izar removes them (EIP-8390) and, so far,
  puts nothing in their place. The PQ-Gasper draft gave the reason: their "hundreds of signatures per slot serve only
  light clients" (Chapter 31).

### 25.6.3 Data availability: the one on-setup attack

KZG commitments (Chapter 23) let a blob producer commit to a blob with 48 bytes and prove each PeerDAS cell with a
48-byte proof. Their security has two quantum problems. First, the binding of a commitment rests on elliptic-curve
assumptions, so a CRQC can forge cell proofs and make nodes believe that data is available when it is not. Second,
KZG uses a **structured reference string (SRS)** produced by a trusted-setup ceremony. The ceremony's secret is the
discrete logarithm of points in the published SRS. One run of Shor recovers it, and from then on anyone who has the
secret can forge proofs on a classical computer, until a new setup replaces it. The whitepaper calls this an
on-setup attack, and names Ethereum's data availability sampling as its main blockchain example. It puts the value
that depends on this layer at about 15 million ETH of rollup and protocol value (February 2026).

A forged availability proof does not steal funds directly. It lets a block whose data is missing be accepted, which
can stall the rollups that need that data. The pqai27 proposal of November 2026 notes a fallback: "while blobs are not
post-quantum, rollups can fall back to calldata". The planned replacement keeps the PeerDAS structure but replaces
KZG by Merkle commitments plus a STARK proof that the encoding is correct. The per-cell proof grows from 48 bytes to
a 224-byte Merkle path (EIP-8479 draft, Chapter 40).

### 25.6.4 The network's own keys

Every node has a static secp256k1 key. Chapter 8 showed that its node ID is the Keccak-256 hash of that key, that its
ENR carries the public key and a signature, and that discovery messages are signed with it. Chapter 9 showed that
RLPx uses the same key for an ECIES handshake. Chapter 17 showed that libp2p identities are separate keys of the same
type, which sign the session keys of Noise or TLS. All of this is public by design: a node cannot be found without
publishing its key.

With a CRQC, Mallory can:

- **Impersonate a specific node.** She computes its private key from its ENR, and then answers RLPx, discv5 and libp2p
  handshakes as that node. This matters most for nodes that others trust by identity: bootnodes hard-coded into
  clients, the trusted or static peers that an operator configures, and the sentry nodes in front of a validator.
  An on-path attacker who impersonates all of a node's trusted peers has a strong basis for an eclipse attack
  (Chapter 4).
- **Forge node records and discovery packets.** Here the gain is smaller than it looks. Creating many node IDs is
  already free (that is the Sybil problem of Chapter 4), so the defences already assume that most records may come
  from an attacker. A forged record under someone else's ID adds the ability to send false addresses for a real
  node.
- **Decrypt recorded sessions** whose key agreement was classical: RLPx, discv5 sessions, Noise over TCP, and TLS
  sessions that used plain X25519.

Some of this is already fixed by accident. TLS 1.3 libraries have begun to offer a hybrid key exchange called
X25519MLKEM768. It combines classical X25519 with ML-KEM-768, a lattice-based key encapsulation mechanism (Section
25.7), and it is secure if either part holds. According to a rust-libp2p pull request, go-libp2p inherits Go's default
and advertises it; rust-libp2p merged support itself in July 2026. The hybrid group is used only when both sides of a
connection support it. On the All Core Devs consensus call of 12 November 2026, a client developer estimated that
"approximately 80% of the network already uses post-quantum TLS". Treat that number with care: it is an oral estimate,
and it can only apply to QUIC connections between peers that both support the hybrid group. Noise over TCP is still
classical, and so is all of devp2p: RLPx, discv4, discv5 and ENRs had no post-quantum change as of 23 December 2026.

"Secure if either part holds" stays true, but in December 2026 the doubt changed sides. Until then the classical half
was the proven one and ML-KEM the young one. Filippo Valsorda read the NSA advisory of early December "between the
lines". He concluded that 256-bit curves, X25519 among them, are "likely broken or significantly weaker than we
thought". That is his interpretation, not the advisory's words. Anthropic and OpenAI said on 5 December that the
weaknesses they found "do not affect NIST's post-quantum standards". So the hybrid is now valued for both halves,
and neither half should be called the dependable one (Section 25.9.3). The hybrid also protects only the key
exchange: the identity signature of the handshake stays classical (Chapter 38).

Identity is the hard part, and the reason is size. An ENR may be at most 300 bytes, and a discv5 packet at most 1,280
bytes. Add the public key and signature of each candidate:

```text
ML-DSA-44:   1,312 B key + 2,420 B signature = 3,732 B
Falcon-512:    897 B key +   666 B signature = 1,563 B
leanXMSS:       40 B key + 2,264 B signature = 2,304 B
```

The leanXMSS line uses the 160-bit parameters of 14 December 2026 (Section 26.8.4), which are also those of the Izar
specification. The developers call the design frozen, except for changes that the audits demand. The first of three
audits started on 23 December, and the scheme's README warns that it "may change for security reasons".

None of the three fits in 300 bytes, and none fits in one discovery packet next to anything else. Chapter 38 covers
the proposals, including a signature-free RLPx handshake built only from key encapsulation.

### 25.6.5 What survives

The last rows of Table 25.4 are the good news. All hashing survives: addresses, Merkle and SSZ roots, node IDs as
hashes, message IDs. All session encryption survives once the session key is safely agreed, because AES-256 and
ChaCha20 use 256-bit keys. The Engine API between the two halves of a node survives, because it authenticates with
HMAC-SHA256 and a 256-bit shared secret, which involves no public key at all. This is why the replacements in Part V
are built from hashes wherever possible: hash-based signatures, Merkle commitments, and hash-based proofs.

## 25.7 The candidate replacements at a glance

Every vulnerable row of Table 25.4 needs a replacement from one of four families. This section names them and gives
their sizes; Chapters 26, 38, 39 and 40 explain them in full.

- A **key encapsulation mechanism (KEM)** replaces Diffie-Hellman key agreement. One side publishes a public key; the
  other side runs `Encaps(pk)`, which returns a random shared secret and a **ciphertext**; the first side runs
  `Decaps(sk, ct)` and gets the same secret. NIST standardised the lattice-based **ML-KEM** (FIPS 203). A **hybrid
  key exchange** runs a classical exchange and a KEM side by side and mixes both secrets, so the session is safe if
  either one holds. X25519MLKEM768 in TLS and the X-Wing construction are of this kind.
- **Lattice-based signatures**: NIST's **ML-DSA** (FIPS 204, formerly Dilithium) and **FN-DSA** (Falcon). They are
  the choice of most of the internet.
- **Stateless hash-based signatures**: **SLH-DSA** (FIPS 205, formerly SPHINCS+) and Ethereum's own
  parameterisation, **leanSPHINCS**. The signer keeps no memory between signatures, at the price of large signatures
  (Sections 26.10 and 26.11).
- **Stateful hash-based signatures**: XMSS and Ethereum's **leanXMSS**. Each key is a Merkle tree of one-time keys;
  the signer must never use a one-time key twice, so it must remember which ones it has used. In return the
  signatures are smaller and faster to verify.

For commitments and aggregation the replacement is not a signature at all but a hash-based proof: Merkle trees
instead of KZG, and STARK-style proofs instead of BLS aggregation. These proofs are built in **leanVM**, a minimal
zkVM: a small virtual machine whose executions can be proven with a short, hash-based proof.

Table 25.5 - Candidate post-quantum primitives and their sizes (bytes)

| Scheme | Family | Public key | Signature or ciphertext | Can be added up? | Proposed for | Source of sizes |
|---|---|---|---|---|---|---|
| ECDSA secp256k1 (today) | elliptic curve | 33 (compressed) | 65 | no | accounts, node identity | EIP-8141, `rlpx.md` |
| BLS12-381 (today) | elliptic curve, pairing | 48 | 96; aggregate 96 | yes | validators | EIP-8292 |
| X25519MLKEM768 | hybrid KEM | 1,216 (client key share) | 1,120 (server key share) | - | TLS, QUIC | IETF hybrid draft, as restated in the notes |
| ML-DSA-44 | lattice signature | 1,312 | 2,420 | no | account precompile (declined) | EIP-8355 |
| Falcon-512 | lattice signature | 897 (896 without the header byte, as in EIP-8052) | 666 | no (only by a proof) | account precompile (inactive) | EIP-8052, ethresear.ch 26003 |
| SLH-DSA-128s | stateless hash-based | 32 | 7,856 | no | - | FIPS 205, Table 2 |
| leanSPHINCS (160 bits) | stateless hash-based | 40 | 6,772 | no (only by a proof) | accounts | `ethereum/lean-sphincs` |
| leanXMSS (160 bits) | stateful hash-based | 40 | 2,264 | no (only by a proof) | validators | `ethereum/lean-xmss`; consensus-specs `specs/izar/` |
| leanVM aggregate of 1,300 leanXMSS | hash-based proof | - | 252 KiB | merges recursively | validators | leanVM README, 22 December 2026 |

Three warnings about this table. First, leanXMSS and leanSPHINCS are under audit and can still change. Older numbers
(a 2,536-byte leanSig signature with a 52-byte key in the lean specification, about 1.17 KiB in EIP-8292) belong to
other parameter sets, and Part V always says which one a number belongs to. Second, the schemes do not all offer the
same thing. leanSPHINCS has a higher security level than SLH-DSA-128s and is still smaller. It pays for that with a
limit: 130,687 signatures for a standard key, against 2⁶⁴ for SLH-DSA (Section 26.11.2). Third, "can be added up?" is
the column that matters most for the network. Only BLS has it.

> **Design decision: hash-based signatures as the long-term base, not lattices**
>
> - **The question.** Which family of post-quantum signatures should Ethereum build on: for validators first
>   (2024-2026) and then for accounts (2026)?
> - **The options.** Lattice signatures (ML-DSA, Falcon), possibly aggregated by a lattice proof system;
>   stateful hash-based signatures (XMSS family); stateless hash-based signatures (SPHINCS+ family); or a mix.
> - **The choice and the reason.** Hash-based, for both layers. The EF researchers who designed the validator
>   key registry (ethresear.ch 25040, June 2026) wrote that hash-based signatures "stand out due to their
>   conceptual simplicity, ease of implementation, and reliance on highly conservative ... assumptions", while
>   lattice parameter selection "is highly complex". Lattice aggregation was measured and found slow: 10,000
>   Falcon-512 signatures became a 74 KB proof, but verifying it took 2.65 s (ethresear.ch 22282, May 2025). For
>   accounts, the Post-Quantum Transaction Signatures calls recorded on 2026-09-02: "No cryptographic precompiles
>   (MLDSA, Falcon, etc.) to be shipped", "Lean SPHINCS chosen"; on 2026-10-08 the ML-DSA precompile (EIP-8355) was
>   declined for Hegotá. One hash-based family also lets one proof system (leanVM) aggregate consensus votes,
>   transactions and data-availability proofs. A September 2026 post summarised: "the broader internet is
>   converging on lattices, Ethereum on hashes". On 4 December 2026 Justin Traglia, an author of EIP-8530, confirmed
>   it for the consensus layer: "No. We will not use a lattice-based signature scheme in the consensus layer."
> - **If we had chosen differently.** Lattices would give smaller objects. A Falcon-512 signature is 666 bytes
>   against 2,264 for leanXMSS and 6,772 for leanSPHINCS. So votes, transactions and handshakes would be about 3 to
>   10 times smaller (2,264 / 666 ≈ 3.4; 6,772 / 666 ≈ 10.2). They would also match the hardware security modules,
>   cloud key services and TLS stacks that custodians already use, which is the argument of the ML-DSA proposal's
>   authors and of large signers. Against that, Ethereum would rest its consensus on assumptions that are younger
>   than hash functions, would still need a proof to aggregate (and the measured one verifies too slowly for a slot),
>   and would pay for precompiles in every future zkEVM. The quantum algorithm for search Module-LWE of 30 November
>   2026 (Section 25.4.3) is not practical, but it shows that the structured lattices under ML-DSA are still an
>   active target of research. Even Falcon does not fit an ENR: 897 + 666 = 1,563 bytes against a limit of 300.
> - **Status.** Chosen direction: leanXMSS in the lean devnets, and Scheduled for Izar (EIP-8530). leanSPHINCS is part
>   of frame transactions (EIP-8141), Scheduled for Hegotá. Both schemes are specified and under audit (Section 26.9).
>   In the discussion of the registry post, a lean specification maintainer wrote that "even the signature scheme
>   itself is not 100% confirmed".

> **Design decision: a stateful scheme for validators, a stateless scheme for accounts**
>
> - **The question.** Should consensus and execution use the same hash-based scheme? Decided on the
>   transaction-signature call of 2026-05-13.
> - **The options.** Stateful XMSS everywhere; stateless SPHINCS-type everywhere; stateful for validators and
>   stateless for accounts.
> - **The choice and the reason.** Split. A validator signs few messages per slot from one client, and signing two
>   conflicting ones would be slashable anyway, so keeping track of used one-time keys is cheap. The November drafts
>   even derived the one-time-key index from the slot number, so the state was free. Since December 2026 the validator
>   client keeps a leaf counter instead, also in the Izar specification (Section 26.6.4). Users have no slot clock,
>   sign from several devices, restore wallets from backups, and some sign tens of thousands of transactions per day
>   (a stablecoin issuer reported 30,000 to 70,000 per day and rejected stateful schemes). On 4 December 2026 an
>   author of EIP-8530 gave one more reason for the consensus layer. leanSPHINCS aggregates "were slower to produce &
>   larger than leanXMSS", and "Dealing with a stateful signature scheme will be manageable."
> - **If we had chosen differently.** Stateless signatures for validators would cost about 3 times the bytes (6,772
>   against 2,264) and about 7 times the hashing to verify (920 against 126 Keccak-f permutations). Both costs multiply
>   with every vote in every slot. A stateless key would also not last: a validator attests about 82,000 times a year,
>   so the 130,687 signatures of a standard leanSPHINCS key would be used up in less than two years. Stateful
>   signatures for accounts would turn a restored backup into a security failure: a restored wallet does not know
>   which one-time keys it has used, and reusing one lets an observer forge signatures (Section 26.2.3). Two schemes
>   cost two implementations and two audits, which a single scheme would have saved.
> - **Status.** Scheduled: leanSPHINCS for Hegotá, leanXMSS for Izar. Both schemes are under audit; neither runs on
>   mainnet.

## 25.8 Why this is a network problem

The table of sizes is where networking enters. The post-quantum transition takes away two tools that Parts II to IV
used everywhere: **cheap aggregation** (BLS) and **cheap key agreement** (elliptic-curve Diffie-Hellman). It replaces
them by objects that are tens to thousands of times larger, and by proofs that take seconds to compute.

Table 25.6 - Sizes before and after, and where the difference lands

| Object | Today | Post-quantum candidate | Factor | Where it hurts | Chapter |
|---|---|---|---|---|---|
| One validator vote signature | 96 B (BLS) | 2,264 B (leanXMSS) | about 24 | attestation subnets | 28 |
| One committee's aggregate | 96 B | 252 KiB proof (1,300 signatures) | about 2,700 | aggregate topic, blocks | 27, 28 |
| Signature bytes of all votes in one slot | about 2.4 MB | about 55.7 MB | about 24 | the whole slot | 28, 31 |
| One account signature | 65 B (ECDSA) | 6,772 B (leanSPHINCS) | about 104 | transaction pool, blocks | 39 |
| Proof of one blob cell | 48 B (KZG) | 224 B (Merkle path) | about 4.7 | data-column sidecars | 40 |
| Key exchange in a TLS handshake | 64 B (X25519, both sides) | 2,336 B (X25519MLKEM768) | about 36 | connection set-up | 38 |
| Node identity in an ENR: key and signature | 97 B (33 + 64) | at least 1,563 B (Falcon) | at least 16 | ENR limit of 300 B | 38 |

The per-slot row uses the reference validator set: 786,795 active validators / 32 slots ≈ 24,600 votes per slot.

```text
24,600 votes × 96 B    =  2,361,600 B ≈  2.4 MB
24,600 votes × 2,264 B = 55,694,400 B ≈ 55.7 MB
252 KiB = 258,048 B;  258,048 / 96 = 2,688 ≈ 2,700
```

Today the 2.4 MB never travels as one mass: votes travel on 64 subnets and are compressed into aggregates of 96 bytes
each, so the proposer receives a few kilobytes. If all validators kept voting after the transition, the proposer would
receive either the 56 MB or a proof that someone spent a large fraction of a second, or more, of computation to
produce. Proving 1,000 signatures took between about 2.6 s on 16 cores and about 11 s on 2 cores in the measurements
of EIP-8292 (an earlier parameter set). leanVM proved 1,300 leanXMSS signatures of the current size in 0.746 s on an
Apple M4 Max, with 4.8 GiB of memory (README of 22 December 2026; Section 27.4 has the other machines). Every one of
those seconds comes out of a 12-second slot whose attestation deadline is at 3 s after Gloas (Chapter 16).

**The first answer is to avoid the problem.** In Izar only 256 validators vote in a slot (PQ Orbit, Section 31.6). Then
the signatures of a slot are 256 × 2,264 = 579,584 bytes, and nobody has to prove anything. The price is paid in
security: less stake stands behind finality. If all validators shall vote again, the numbers above come back.

So the post-quantum transition reopens decisions that Parts III and IV treated as settled: how many validators vote
in each slot, whether head votes and finality votes should be the same message, who aggregates, how long a slot is,
and whether gossipsub is the right tool for messages of hundreds of kilobytes. That is the agenda of Part V.

## 25.9 When: estimates, expert views and deadlines

### 25.9.1 What the sources say

Nobody can give a date for Q-day. What we can do is collect what the people closest to the question say, with the
date and the kind of statement, and look at the direction in which these statements move.

Table 25.7 - Timeline statements, May 2025 to December 2026

| Date | Who | Statement | Kind |
|---|---|---|---|
| May 2025 | Gidney (Google Quantum AI) | RSA-2048 in less than a week with fewer than a million noisy qubits | resource estimate |
| March 2026 | Babbush et al. (Google Quantum AI, EF, Stanford) | secp256k1 with fewer than 500,000 physical qubits, about 9 min per key when primed | resource estimate |
| June 2026 | EF post-quantum team (pq.ethereum.org) | "Most engineering roadmaps place cryptographic relevance in the early-to-mid 2030s"; "Even if a cryptographically relevant machine is 8–12 years away, preparation must happen now"; "L1 protocol upgrades could be completed by 2029" | team assessment |
| October 2026 | NIST IR 8547 (final) | deprecate quantum-vulnerable public-key algorithms after 2030, disallow them after 2035 | standards schedule |
| October 2026 | NIST IR 8547, citing OMB M-26-15 | US high-value federal systems: post-quantum key establishment by 31 December 2030, signatures by 31 December 2031 | government deadline |
| 12 November 2026 | ACDC #191, report from the October Cambridge workshop | a year earlier the "widely held consensus amongst quantum experts was Q-Day would be here in 2032. 12 months later, consensus was 2029" | second-hand summary, not a survey |
| November 2026 | Ethlabs, "pqai27" post | "The EF had already moved post-quantum resistance from 2029 to 2028" | report of an internal target, by a third party |
| 23 November 2026 | EF blog, "PQAI #0" (Kev Wedderburn) | "At Devcon, Justin Drake put forward December 2028 as a target, with 2029 still the EF's internal deadline with a timeline review planned for January" | the EF's own statement |
| 3 December 2026 | Cloudflare (update to a post of 1 December) | timeline "to be fully post-quantum" accelerated "from 2029 to 2027" | company plan, after the December disclosures |
| 3 December 2026 | Justin Drake, post on X (read through a mirror) | "Ethereum will be PQAI in months, stronger than ever." | personal statement |
| 5 December 2026 | Anthropic and OpenAI, joint statement | migration of their own systems brought forward "from several years out to the first half of 2027" | company plan, after the December disclosures |
| 15 December 2026 | PQAI community call | Toni Wahrstätter: "Hegota is planned to ship in Q1 next year"; Derek Chiang: "towards the end of Q1 2027, or the beginning of Q2 2027" | plans of developers, no decision |
| 22 December 2026 | ACDC #194, on Izar | Barnabé Monnot: "it's still helpful to anchor on end of March"; Greg K: "I don't see any way that it would be before April 20th, and realistically, beginning of May" | opinions of participants, no decision |
| 23 December 2026 | EF post-quantum team, pq.ethereum.org/plan | "The target for Ethereum's post-quantum transition is H1 2027": Hegotá Q1 2027, Izar "Q1/Q2 2027" with the date open, leanVM ready at the end of July 2027 | plan, marked as a review draft; no schedule |

Three things stand out.

**Everything moves earlier.** Resource estimates fell by factors of 20 within a few years. The expert summary reported
at ACDC moved by three years within one year. The US government's deadline for its most sensitive systems moved from
the 2035 target of National Security Memorandum 10 to 2030 and 2031 (NIST IR 8547 keeps 2035 as the end of the overall
migration). For Ethereum's own target, read the primary source. The pqai27 post reported that the EF "had already
moved" from 2029 to 2028. The EF's own post of 23 November says something narrower: 2028 is a target that one EF
researcher "put forward", and 2029 is "still the EF's internal deadline", with a review in January 2027. The EF calls
its blog series **PQAI** ("post-quantum, post-AI"), a word coined by Ethlabs: the goal is cryptography that survives
both quantum computers and AI-assisted mathematical progress. The post-quantum team's plan of 23 December goes much
further: it aims at the first half of 2027. The other December rows show the same step: some plans stopped counting in
years to Q-day and started counting in months, because of a claimed classical threat (Section 25.9.3). Drake's
"months" was one person's word on 3 December. On 22 December the developers of the consensus layer planned in the same
unit.

**Key exchange comes before signatures.** NIST and OMB give key establishment a deadline one year earlier than
signatures. The reason is the HNDL argument of Section 25.5: recorded key exchanges are already at risk, signatures
are not. For Ethereum, as Table 25.3 showed, the order is partly the other way round, because the chain has little to
keep secret and a great deal to authenticate. Both orders are correct for their systems.

**The warning signal may never come.** The whitepaper argues that quantum progress comes "in discrete jumps" when an
error-correction threshold or a scaling problem is solved, and that the most advanced attacks may never be
demonstrated in public. Its conclusion is sharp: "a successful public demonstration of Shor's algorithm on a 32-bit
elliptic curve should not be seen as a wake-up call to adopt PQC as much as a potential signal that PQC adoption has
already failed."

### 25.9.2 The lead-time arithmetic

A migration must finish before the threat arrives. So the question is not "when is Q-day?" but "is the time to
Q-day longer than the time to migrate?" Put the two on one axis:

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat YYYY-MM-DD
    axisFormat %Y
    tickInterval 12month
    todayMarker off
    section Ethereum
    now (23 December 2026)                 :milestone, 2026-12-23, 0d
    Glamsterdam - mainnet 26 January 2027  :milestone, 2027-01-26, 0d
    Hegotá - registry, PQ accounts (views - Q1 to Q2 2027) :2027-02-01, 2027-06-30
    Izar - PQ votes (views - end of March to May 2027) :2027-03-31, 2027-05-31
    Drake's target - December 2028 (PQAI #0) :milestone, 2028-12-01, 0d
    EF internal deadline (2029, PQAI #0)   :2029-01-01, 2029-12-31
    EF PQ team - plan (transition in H1 2027) :2027-01-01, 2027-06-30
    EF PQ team - plan (leanVM ready, end of July 2027) :milestone, 2027-07-31, 0d
    section Outside views
    Anthropic and OpenAI - own migration (first half of 2027) :2027-01-01, 2027-06-30
    Cloudflare - fully post-quantum (2027, was 2029) :2027-01-01, 2027-12-31
    Cambridge "consensus" Q-day (2029)     :2029-01-01, 2029-12-31
    NIST - deprecate after 2030            :milestone, 2030-12-31, 0d
    US high-value systems - key exchange by 31 Dec 2030 :milestone, 2030-12-31, 0d
    US - signatures by 31 Dec 2031         :milestone, 2031-12-31, 0d
    NIST - disallow after 2035             :milestone, 2035-12-31, 0d
```

A diamond marks a date; a bar fills a whole year where the source names only the year. "Now" is 23 December 2026. Of
Ethereum's forks only Glamsterdam has a date. The bars of Hegotá and Izar span what developers named on the calls of
15 and 22 December 2026 (Table 25.7). No date was decided for either, and the bars overlap only because different
people spoke. Izar comes after Hegotá. The rows of the EF PQ team show its plan of 23 December, which is a review
draft. Drake's December 2028 target is drawn at the start of that month. The US deadlines are 31 December 2030 and 31
December 2031, and NIST's "after 2030" and "after 2035" are drawn at the end of those years. The rows of the upper
band are Ethereum's own plans; the rows of the lower band are the views and deadlines from outside. The two rows of
2027 in the lower band are migration plans made after the December disclosures; they are not estimates of Q-day.

The strawmap assumes one fork every six months. A consensus-layer change of the size described in Section 25.8 needs
specifications, several client implementations, devnets and audits. The lean devnets alone ran from October 2025 to
July 2026 without meeting their time budget (Section 25.10). This is the background of the choice of December 2026. A
design that needs aggregation by proofs would have taken longer, so the first fork leaves it out. Even so, a validator
is protected only from Izar on. And the migration of user accounts, which needs every user to act, can take years
after Hegotá has made it possible. That is why the plan also prepares emergency measures in advance. EIP-8425 (a draft
of September 2026) defines a date after which ECDSA signatures of accounts are no longer valid, with a recovery path.
It builds on Vitalik Buterin's 2024 proposal of an emergency hard fork in which users prove knowledge of the seed
behind their keys (Chapters 39 and 41).

> **Design decision: start now rather than wait for a clear quantum signal**
>
> - **The question.** When should Ethereum begin an expensive, multi-year migration whose deadline is unknown? Debated
>   since 2024; sharpened in November 2026 by the pqai27 proposal and the ACDC call of 12 November, and again in
>   December 2026 by the claims of a classical attack on elliptic curves (Section 25.9.3).
> - **The options.** (a) Wait for a clear signal, such as a public break of a small curve. (b) Prepare only an
>   emergency plan (freeze and recovery) and migrate when needed. (c) Migrate on a planned schedule starting now.
>   (d) Accelerate: make consensus and accounts "pq-ready" in the next fork after Glamsterdam.
> - **The choice and the reason.** (c), with strong pressure towards (d), and (b) as insurance. The EF post-quantum
>   team argues from lead time: "Upgrading decentralized global infrastructure takes many years. Even if a
>   cryptographically relevant machine is 8–12 years away, preparation must happen now." The Google-EF whitepaper
>   argues that the signal of option (a) may arrive too late or never. The pqai27 post argues from cost: "Now is the
>   cheapest time to commit. A pivot later ... would be far more costly than today." On 12 November 2026 the
>   consensus-layer call treated post-quantum work as the collective focus after Glamsterdam. At its champion's
>   request, quick slots (EIP-8198) moved from "considered" to "declined" for Hegotá; the published call summary says
>   the champion withdrew it "to prioritize PQ". In December 2026 the direction moved to (d) in a minimal form, spread
>   over two forks. Hegotá lost its headliner FOCIL and brings the accounts and the registry of validator keys. Izar
>   follows with the new votes, in a design that needs no proof system (Section 25.10.2).
> - **If we had chosen differently.** With (a), the time between the signal and the attack could be shorter than one
>   fork cycle, let alone the several forks that Part V describes. Every account and validator key would be exposed at
>   once. The only remaining tool would be an emergency fork that freezes or reverts, at great social cost. Recorded
>   network sessions would stay exposed in any case. December 2026 also showed that a signal may come in a form that
>   option (a) did not expect: a warning without a published attack, which nobody can check. The honest cost of
>   starting now is also real. Other upgrades wait: quick slots and FOCIL were declined for Hegotá. Izar gives up a
>   part of the stake behind finality to be ready earlier (Section 31.6.6). Early choices may need to be redone.
>   Within 2026 the hash function inside the validator signature changed from Poseidon2 to Poseidon1 (after new
>   cryptanalysis of Poseidon2) and then, by way of BLAKE2s, to Keccak-256. On 5 December the signature changed shape
>   from two layers to one tree, and on 14 December its hash values grew from 16 to 20 bytes. And the EF team itself
>   warns that "rushed deployment of immature cryptography can introduce more risk than it removes".
> - **Status.** Agreed as a direction (ACDC #191, 12 November 2026); accelerated since 3 December 2026 (ACDE #250).
>   The post-quantum changes are Scheduled for Hegotá and Izar. Neither fork has a date.

### 25.9.3 The account of December 2026: a claimed classical attack on elliptic curves

Everything above assumes that only a quantum computer threatens elliptic curves, and that a classical computer needs
about 2¹²⁸ operations to break a 256-bit curve. From 30 November 2026 on, that assumption was questioned in public,
also by people close to Ethereum's protocol. This subsection is the book's one account of those weeks. It lists who
said what, on which date and about which curve. Then it separates what the statements establish from what they do not.
Other chapters refer to it as "the account of December 2026".

**Before December.** AI models had already improved some published attacks. On 28 July 2026 Anthropic reported the
HAWK result of Section 25.4.3. It also reported an attack "between 200 and 800 times faster" on a version of AES-128
reduced to "7 out of the full 10 rounds". It added "fairly limited improvements (that offer <10× gains)" against
Salsa20, Poseidon and SHA-1. None of these concerned an elliptic curve. On 23 November the EF wrote that "recently AI
emerged as a more urgent risk" than quantum computers. It added: "This does not immediately imply that AI can or
will break the hardness assumptions that our cryptography relies on".

**The events in order.**

- **30 November.** Anthropic published the lattice papers of Section 25.4.3: a quantum algorithm, "not practical
  for the parameter sets of ML-KEM and ML-DSA". No curve is involved. On the same day The Information reported that
  OpenAI told its researchers to stop using its models on factoring, discrete logarithms, lattice problems and
  Boolean satisfiability. We know this report only second-hand, from a news site that dates it 30 November; other
  reports date it 2 December (reported, not confirmed in a primary source).
- **1 December.** Cloudflare answered the lattice papers: "This research is purely theoretical, and does not impact
  the security of deployed cryptosystems." About the rumours "from RSA to elliptic curve cryptography to lattices" it
  wrote: "nothing indicates a practical threat."
- **1 or 2 December.** The US National Security Agency (NSA) issued an advisory; we know its title only from the
  file name of its PDF ("CSA_Immediate_Actions_Push_Toward_PQC"). We could not read it; its server refused our
  request. All quotations of it here are second-hand, from Filippo Valsorda's post of 2 December. He quotes an NSA
  press release and the advisory without saying which sentence comes from which. As he quotes them, the NSA tells
  the owners of national security systems "to immediately accelerate the transition to post-quantum cryptography
  (PQC)". It says that "Frontier SI companies have engaged with the U.S. government to responsibly disclose recent
  discoveries that impact the security of some cryptographic systems currently in use". It asks for an inventory
  of algorithms "not approved in
  CNSA 2.0 or CNSA 1.0 (e.g., DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated
  Diffie-Hellman groups, pairing-based cryptography)". **CNSA 2.0** is the NSA's Commercial National Security
  Algorithm Suite 2.0, the list of algorithms approved for national security systems.
- **2 December.** The Office of the National Cyber Director, the NSA and the Cybersecurity and Infrastructure
  Security Agency (CISA) published a joint statement: "Recently, American SI companies have disclosed discoveries that
  impact the security of some cryptography currently in use. Our current assessment, in consultation with these
  technology companies, is that recent SI advances do not present an immediate and widespread threat to that
  cryptography." "SI" is the statement's word for super intelligence. It names no algorithm and no curve. On the same
  day nine companies (Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI and Oracle) said that
  they "strongly support the guidance" to move to NIST's post-quantum standards "as soon as possible".
- **2 December.** Valsorda, a cryptography engineer, published his reading of the advisory. He says that he is
  "reading between the lines": "256-bit elliptic curves (P-256 and Curve25519/X25519/Ed25519) are likely broken or
  significantly weaker than we thought"; "RSA and P-384 might be fine as an interim solution"; "ML-DSA and ML-KEM are
  doing fine". He concludes that the attack is classical, because the advisory mentions no progress towards a quantum
  computer. He reads the words "pairing-based cryptography" as "another hint we lost 256-bit ECC specifically", and
  notes that the group order of BLS12-381 is 255 bits.
- **3 December, ACDE #250.** On the execution-layer All Core Devs call, Justin Drake of the EF said: "it does seem
  like we do have something real on our hands. We're looking at classical attack, so no quantum computer required on
  elliptic curves. We don't yet know exactly the details of the attack". He named no curve and no cost. A participant
  wrote in the call's chat that "every warning so far has been overhyped". Earlier on the same call FOCIL's
  champions withdrew their support for it as Hegotá's headliner (Section 25.10.2).
- **3 December, 17:43 UTC.** Drake posted on X; we read the post through a public mirror, not on x.com. "The
  industry's cherished secp256k1 can no longer be considered unconditionally safe. Frontier mathematical
  superintelligence has found an improved classical attack on elliptic curve discrete log. No quantum computer
  required. BLS12-381 and BN254, with their additional pairing structure, are even more exposed." He wrote that "the
  attack runtime is not public", and he called that paragraph "me making speculative best guesses": "It could be
  a 2^{n/3} attack, a weak L_{1/2} subexponential attack, or something else entirely. secp256k1 has no security margin
  beyond 128 bits, so even a 2^{n/3} attack could degrade security to ~85 bits." The arithmetic of his guess: for
  n = 256, 2^(256/3) ≈ 2^85.3. He also wrote: "If you hold less than $10M in assets, no action is currently required."
- **3 December.** Cloudflare moved its own date "to be fully post-quantum from 2029 to 2027", "Based on our own risk
  analysis and the NSA's joint statement".
- **5 December.** Anthropic and OpenAI published a joint statement: "In recent months, while testing unreleased
  models, researchers at Anthropic and OpenAI separately found weaknesses in some of the cryptography that protects
  the internet. The weaknesses are in the underlying mathematics and have always existed. These findings do not affect
  NIST's post-quantum standards and they aren't an immediate threat to the public." The weaknesses are "unrelated to
  Anthropic's recent papers on lattice cryptography", and the two companies "are not publishing our methods or exact
  discovery timelines". They name no curve.
- **6 December.** An EF blog post by Justin Drake and Antonio Sanso: "BN254 should now be treated as insecure,
  including against classical, non-quantum attackers. Ethereum L1 is not at risk. ETH and tokens held in ordinary
  wallets are not affected and need no action." It names Tornado Cash, RAILGUN and Privacy Pools as users of BN254.
  It asks "Rollups, bridges and applications using BN254 proofs, on any chain" to "re-examine their defence in
  depth". It gives no reason and names no attack.
- **17 December, ACDE #251.** On the next execution-layer call Drake said that the question is "our number one
  priority" for him and Antonio Sanso (00:08:04). He described the work in general terms: "What we're seeing is a
  combination of two things. On the one hand, we have Generic baseline results that apply to all of the curves, and
  those are… quite scary from an asymptotic standpoint, and they seem to be improving very fast in terms of the
  constants." The second thing is that "every curve has its own little special symmetries and special structures"
  (00:08:22 to 00:08:55). He spoke of "a very strong team of 7 human cryptoanalysts" and added: "we have some results
  that beat the public state of the art, but we believe that, you know, we're still a ways away, potentially, from
  What, what, what the NSA, has" (00:09:23 to 00:09:36). He gave no number and published nothing. (The transcript is
  made by machine; we keep its wording.)
- **The order of the layers.** On the same call Drake said "there is a possibility that it would make sense for
  Ethereum to prioritize the CL over the EL" (00:10:42), that is, to protect the validators before the accounts. The
  consensus-layer developer Potuz answered that "it doesn't make any sense to change… to swap the order" (00:11:59).
  His argument: a consensus-layer fork must first collect the registrations, and both layers can be worked on at the
  same time. The order stayed: Hegotá first, then Izar.
- **23 December.** Nobody has published an attack.

**What is established.** The primary sources show four things. First, two AI companies say that they found weaknesses
"in some of the cryptography that protects the internet", reported them to the US government, and that the weaknesses
do not affect NIST's post-quantum standards. The US government confirms "discoveries that impact the security of some
cryptography currently in use", with no "immediate and widespread threat". Second, an EF researcher said in public
that a classical attack on elliptic curves exists, and named secp256k1, BLS12-381 and BN254. He repeated and extended
this on 17 December, again without details. Third, the EF told users to treat BN254 as insecure, and said "Ethereum L1
is not at risk." Fourth, Ethereum's fork process reacted (Section 25.10.2).

**What is not established.**

- No paper, algorithm, runtime, list of curves or reproducible result for a classical attack on elliptic curves has
  been published by anyone. Drake: "the attack runtime is not public". The AI companies are "not publishing our
  methods".
- No primary source says that any specific curve is broken. By its wording, the NSA list covers every curve except
  P-384 and P-521, but it asks for an inventory; it does not say that the listed curves are broken. "Likely broken" is
  Valsorda's interpretation. secp256k1 was never approved in CNSA, so its place on the list says nothing new about
  it.
- The BN254 warning gives no reason. It does not say whether it rests on the new disclosures or on other results.
- Drake did not say where his information came from. No source says whether his attack and the AI companies'
  findings are the same thing.
- The NSA advisory itself was not read for this book; every quotation of it is second-hand.

Table 25.8 - What each statement of early December 2026 says about the curves of Ethereum's networks

| Curve | Use in Ethereum | Drake (ACDE #250 and X, 3 December) | NSA list (second-hand, via Valsorda) | Valsorda's reading (2 December) | EF blog (6 December) |
|---|---|---|---|---|---|
| secp256k1 | transactions, RLPx, discv4, discv5, ENR, consensus-layer libp2p identity | "can no longer be considered unconditionally safe"; "speculative" guess "~85 bits" | covered by the wording "elliptic curves other than P-384 or P-521" (our reading) | not discussed by name | not named; the BN254 post says "Ethereum L1 is not at risk" |
| X25519 (Curve25519) | Noise and TLS key exchange, the classical half of X25519MLKEM768 | not named | covered by the same wording (our reading) | "likely broken or significantly weaker" | - |
| P-256 | libp2p TLS certificate keys (usually) | not named | named "by exclusion" (Valsorda's words) | "likely broken or significantly weaker" | - |
| Ed25519 | libp2p's default identity type; not used by Ethereum's consensus layer | not named | "EdDSA" named | implicated | - |
| BLS12-381 | validator signatures, KZG commitments | "even more exposed" | "pairing-based cryptography" named | "another hint" (group order 255 bits) | - |
| BN254 | precompiles, zk-SNARK verifiers | "even more exposed" | "pairing-based cryptography" named | - | "should now be treated as insecure, including against classical, non-quantum attackers" |

The government's statement and the AI companies' statement name no curve, so the table has no column for them. Drake's
words of 17 December speak of "all of the curves" and name none.

**What this means for the book.** The book may say that on 3 December an EF researcher stated that a classical
attack on elliptic curves exists, and named secp256k1, BLS12-381 and BN254. It may say that the US government and two
AI companies confirmed undisclosed weaknesses in "some cryptography currently in use", and that the EF told users to
treat BN254 as insecure. It may not say that RLPx, discv5, Noise or TLS sessions are broken or readable, and it does
not. If the claims turn out to be true, three things follow for this chapter's reasoning. This is our inference, not
the statement of any source.

- The asymmetry of Section 25.5 weakens. Forging node identities and decrypting recorded classical sessions would no
  longer wait for Q-day. Their cost would depend on the attack's runtime, which nobody has published.
- The hybrid key exchange keeps its value, now mainly for its post-quantum half (Section 25.6.4).
- The choice of hash-based signatures stands. No statement questions hash functions, and the AI companies say that
  NIST's post-quantum standards are not affected.

What changed in practice is the fork plan, which Section 25.10.2 describes, and one rule of the next fork: Glamsterdam
switches attester slashings off. On ACDC #193 (10 December) the consensus-layer developer Potuz gave the reason: "what
this is preventing is in case there is a classical attack to BLS that makes it profitable to kill the entire Validator
set with just one key" (00:19:46). The developers act as if the claims may be true. That is a precaution, not a proof
(Section 41.8.1).

> **Status (23 December 2026).** No attack on any elliptic curve has been published, and no key is known to be
> broken. Every statement above is a claim or a warning by a named person or body on a named day. Re-check this
> subsection against anything published later.

## 25.10 The plan as of December 2026

### 25.10.1 Who works on it

No single body decides Ethereum's roadmap; changes are agreed on the All Core Devs (ACD) calls. The post-quantum work
is spread over several groups, and a reader of Part V needs to know where each kind of statement comes from.

- **The EF post-quantum team.** pq.ethereum.org is "maintained by the Post-Quantum team within the Ethereum
  Foundation's Protocol cluster". The site gives the threat model, the FAQ quoted above, and, since December 2026, a
  plan (pq.ethereum.org/plan) that replaces the fork table of June. The plan is marked "Review draft of 23 December
  2026", and most of its dates "are not yet checked against published sources". So it is a plan, not a schedule: only
  the ACD calls schedule a fork. It also organises the post-quantum research workshops in Cambridge (the second one
  ran from 10 to 12 October 2026).
- **EF Architecture and the strawmap.** strawmap.org is a drawing of planned forks, maintained by EF researchers
  (Justin Drake, Thomas Thiery, Toni Wahrstätter, Vitalik Buterin). Its FAQ calls it "an accelerationist coordination
  tool" and "not a prediction". It names five north stars; one of them is "post quantum L1: centuries-long
  cryptographic security, via hash-based schemes".
- **Lean Ethereum.** The clean-slate research programme (Section 25.10.3), its specification `leanSpec`, its
  cryptography repositories (leanSig, later leanXMSS; leanMultisig, later leanVM), and about ten client teams. The
  `leanSpec` repository was archived on 29 November 2026 in favour of EthLib, a specification library in Lean 4; what
  this book quotes from `leanSpec` remains true as the record of the lean devnets.
- **Breakout call series.** Post Quantum Transaction Signatures (18 calls, February to November 2026, execution layer
  only); PQ Interop (the lean devnets); from 17 November 2026, the PQ-CL Breakout for post-quantum consensus on the
  beacon chain; and, from 8 December 2026, the PQ-EL Breakout for the execution layer. Decisions from these calls go
  to the ACD calls for scheduling.

### 25.10.2 The fork sequence

Chapter 1 introduced the fork names. Table 25.9 shows the forks that matter for the post-quantum transition.
"Scheduled" means Scheduled for Inclusion: the client teams agreed to build it. It does not mean that a date exists.

Table 25.9 - Post-quantum items by fork (23 December 2026)

| Fork | Date | Post-quantum items | Status |
|---|---|---|---|
| Glamsterdam (Gloas / Amsterdam) | mainnet 26 January 2027, 14:40:23 UTC, epoch 505,600 | no new cryptography; attester slashings are off as a precaution since 7 January, by a soft fork of its own (EIP-8560) | Scheduled; on Sepolia since 6 October, on Hoodi since 15 December 2026 |
| Hegotá (Heze / Bogotá) | none; developers name the first or second quarter of 2027 | accounts: frame transactions with leanSPHINCS (EIP-8141), switching off an ECDSA key (EIP-7851), restricted `ecRecover` (EIP-8151); validators: registry of post-quantum keys (EIP-8483), no new `0x00` validators (EIP-8365) | Scheduled; `hegota-devnet-0` since 14 December 2026 |
| Izar | none; developers name the end of March to May 2027 | leanXMSS signatures and a new RANDAO (EIP-8530), PQ Orbit (EIP-8558), no sync committees (EIP-8390), larger validators (EIP-8561), a sweep threshold per validator (EIP-8148) | Scheduled on 22 December 2026 (ACDC #194) |
| a later fork (J* is a placeholder) | none; after leanVM, which the EF's plan expects at the end of July 2027 | aggregation by proofs so that all validators vote again (PQ-Gasper or PQ-DC, undecided); blobs without KZG (EIP-8479); aggregated account signatures (EIP-8288) | Proposed |
| K* and later | none | ideas: shorter slots; finality in one round | Proposed or Idea |

About 1,000 epochs (4.4 days) before Izar a small extra fork will stop the registration of keys (Section 41.5).
Chapter 41 follows the order of all these steps in detail.

**The plan of the EF's post-quantum team** (pq.ethereum.org/plan, review draft of 23 December 2026) puts target dates
next to these forks. "The target for Ethereum's post-quantum transition is H1 2027", that is, the first half of 2027.
It places Hegotá in the first quarter of 2027 and Izar in "Q1/Q2 2027", with the date open. The same page also quotes
a draft strawmap of 14 December with a later estimate for Hegotá, the middle of 2027. leanVM is to be ready at the end
of July 2027. Everything that needs it comes in a later fork: the vote of all validators, blobs without KZG and the
aggregation of account signatures. J* is a placeholder for that fork, and the page says: "What follows PQ Orbit is not
settled."

**The strawmap** was redrawn on 14 December 2026, eight days before PQ Orbit was scheduled. It puts three things
together into I*, the old placeholder for Izar: leanXMSS attestations, leanDA sampling and the aggregation of account
signatures. Arrows lead to all three from leanVM, and the date is late in 2027. The calls and the plan above go another
way: the signatures first and without leanVM, the other two in a later fork. For the forks after Izar the strawmap is
the only public drawing: decoupled consensus in J* (early 2028), quick slots in K* (late 2028), one-round finality in
L* (mid 2029). It warns that its dates "should be treated with healthy skepticism".

Older texts quote older versions. The strawmap of 2 November had decoupled consensus in I* and the post-quantum
attestations in J*, in 2028-29. The June 2026 table on pq.ethereum.org placed the attestations in L*; the plan above
replaces it.

**How the plan came to this.** The pqai27 proposal of November 2026 wanted post-quantum consensus and accounts already
in Hegotá. Four calls then made the plan:

- **ACDE #250, 3 December.** FOCIL's champions withdrew their support for it as Hegotá's headliner, and all six
  execution-layer client teams agreed to remove it.
- **ACDC #193, 10 December.** The consensus layer declined FOCIL for Hegotá. The next fork got its name, Izar.
- **ACDE #251, 17 December.** The contents of Hegotá on the execution layer were settled, with a way to switch off
  ECDSA keys (EIP-7851) and with EIP-8151.
- **ACDC #194, 22 December.** PQ Orbit became the headliner of Izar. The consensus layer had discussed PQ-Gasper and
  PQ-DC until then (Section 25.10.4).

The consensus part of Hegotá is small. The Heze specification contains EIP-8015 (removal of the `deposit` and
`eth1data` fields), EIP-8365 and EIP-8483. The developers want to freeze the specification at ACDE #252 on 29
December.

> **Design decision: Hegotá as a minimal post-quantum fork**
>
> - **The question.** What should Hegotá, the fork after Glamsterdam, contain once the threat looked nearer? Raised by
>   the pqai27 proposal in November 2026; decided on four calls between 3 and 22 December 2026.
> - **The options.** (a) Keep the planned scope: FOCIL (EIP-7805, fork-choice enforced inclusion lists) as the
>   consensus-layer headliner, next to frame transactions on the execution layer. (b) A "minimal FOCIL" next to the
>   post-quantum work; a forkcast report of 29 November wrote that "its champions argue a minimal FOCIL fits alongside
>   it". (c) Remove FOCIL and cut Hegotá to a minimal post-quantum fork: frame transactions, a way to retire ECDSA
>   keys, and the post-quantum key registrations (EIP-8483).
> - **The choice and the reason.** (c). FOCIL's champions, Thomas Thiery and Jihoon Song, withdrew it on ACDE #250:
>   "Today we have decided to withdraw our support for FOCIL as a headliner for Hegota." The reason given was the
>   threat: "given the recent announcements ... from, you know, the NSA and sort of, like, the joint statement for…
>   from major U.S. companies", and "there are some more concrete threats and classical attacks to cryptography from
>   the Frontier AI labs, and that it's a risk we can't afford to take anymore". Client teams added engineering
>   reasons. Erigon: "it is a massive change, and it will be a big distraction of R&D resources". Nethermind: "the
>   complexity is too high at this stage". FOCIL also changes both layers, so it would tie the execution-layer fork to
>   the consensus layer (Chapter 41 gives the pqai27 version of this argument).
> - **If we had chosen differently.** With (a), Ethereum would gain censorship resistance from inclusion lists in
>   2027, and work that was nearly ready would ship: EIP-7805 had been rebased onto ePBS on 28 November. The price
>   would be a larger cross-layer fork, built by the same engineers as the post-quantum work, at a time when
>   developers spoke of a fork within months. With (b), less of the inclusion-list work would wait, but it would still
>   compete for the same people and the same testing time. The cost of (c) is real: the slot schedule with inclusion
>   lists in Chapter 16 becomes a deferred design. The champions expect to return to it: "I definitely don't think all
>   this work goes to waste ... when we come back to it after we transition to PQ".
> - **Status.** Decided. FOCIL is Declined for Hegotá (EIP-8081) and stays as a feature draft in
>   `specs/_features/eip7805/`. No later fork is named for it. About 20 more proposals were declined to keep the fork
>   small.

### 25.10.3 Track 1: lean consensus, the clean slate

At Devcon in November 2024, Justin Drake proposed the "beam chain": a consensus layer redesigned from scratch. In July
2025 it was renamed **lean consensus**, described on the EF blog as "beacon chain 2.0: hardened for ultimate security
and decentralization, plus finality in seconds". Its goals bundled several research lines: hash-based signatures
with proof-based aggregation, 4-second slots, faster finality with a simplified three-slot-finality design
(3SF-mini), and a modernised peer-to-peer layer. The philosophy was to "batch major architectural changes into one
big upgrade, instead of spreading them across many incremental hard forks".

The specification, `leanSpec` (fork name `lstar`), defines 4-second slots in five intervals of 800 ms, every validator
voting in every slot, XMSS signatures, aggregation by proofs, and a cut-down libp2p network that runs only over QUIC.
Six devnets, pq-devnet-0 to pq-devnet-5, ran from October 2025 (the interop calls ended in July 2026, and a shared
devnet of three clients still ran in September 2026), with up to nine client implementations in one devnet. They were
a success as a laboratory and a failure against their own time budget: aggregation took 3 to 4 s at the 95th
percentile against a target of 0.8 s, and devnet-5 saw finality gaps of 30 to 45 minutes. The specification has not
changed since 2 September 2026, and its repository was archived on 29 November 2026 (Section 25.10.1). Chapters 29 and
30 cover lean consensus and its network.

### 25.10.4 Track 2: post-quantum consensus on the beacon chain

In autumn 2026 the mainnet plan turned towards the beacon chain itself. The notes of the PQ-CL Breakout of 17 November
2026 describe a "PQ Gasper branch built on Glamsterdam", and record that working on top of Glamsterdam "was decided at
Devcon as an emergency-preparedness measure". Three designs followed within six weeks. All three use the same leanXMSS
signature of 2,264 bytes, and all three drop the sync committees.

- **PQ-Gasper** (branch `pq` of `ethereum/consensus-specs`, started on 10 November). It keeps Gasper and the vote of
  every validator. Proofs compress the votes, in 16 committees per slot with 4 sampled aggregators each. Its
  introduction calls it "an emergency fork for when elliptic curve cryptography can no longer be trusted".
  **Specified, in no fork.**
- **PQ-DC** (17 November; since 29 November a further feature on top of PQ-Gasper, EIP-8453). It replaces Gasper by
  decoupled consensus: about 512 head votes per slot on the critical path, and a finality gadget in which every
  validator votes once per round of 8 slots, off the critical path. The commit message of its first draft gives the
  reason in one line: "The aggregation load of PQ-Gasper looks infeasible within a slot." **Specified, in no fork.**
- **PQ Orbit** (EIP-8558, proposed on 10 December). It keeps Gasper but lets only 8,192 validators vote per epoch, so
  that no aggregation is needed. **Scheduled for Izar since 22 December 2026**; its specification is in `specs/izar/`.

The proof system decided the matter. On the consensus call of 12 November 2026 the target for a leanVM ready for
production was January 2027, with audits from February. On 10 December the statements about its date ranged from
January to July 2027 (Section 27.8), and the plan of 23 December says the end of July. PQ Orbit does not wait for it.
It is meant as an interim design: when aggregation is ready, PQ-Gasper, PQ-DC or something else can let all validators
vote again. None of these later steps is scheduled. Chapter 31 describes and compares the three designs, and Chapter
28 does the bandwidth arithmetic.

> **Design decision: a clean-slate lean consensus instead of patching the beacon chain - and the turn back**
>
> - **The question.** Should the post-quantum consensus layer be a new design shipped in one large fork, or a
>   sequence of changes to the beacon chain? Asked in November 2024; answered differently in November 2026.
> - **The options.** (a) Incremental changes to the beacon chain. (b) A clean-slate redesign shipped as one fork
>   (the beam chain, then lean consensus). (c) Develop the new pieces in a clean-slate testbed, then transplant them
>   into the beacon chain.
> - **The choice and the reason.** First (b): the lean programme argued that batching avoids "living for many years
>   with an increasingly complex intermediate design", and a new chain has no legacy; one client team said of 4-second
>   slots, "We don't have any baggage". In 2026 the plan moved to (c). The devnets showed that the full clean-slate
>   bundle (4-second slots, every validator every slot, proof aggregation in 800 ms) did not fit its time budget on
>   normal hardware. And the urgency argument of Section 25.9 favours the smallest change that makes the existing
>   chain safe. The piece that moved over first is leanXMSS. leanVM and the aggregator role may follow after Izar.
> - **If we had chosen differently.** Pursuing (b) to mainnet would have meant waiting for a chain that, in its
>   September 2026 specification, still had no execution payload, deposits, slashing or rewards; the strawmap's FAQ
>   tied "the bigger lean consensus fork" to L* (mid 2029). Pursuing (a) from the start would have saved two years of
>   parallel work. But without the testbed nobody would have measured what the devnets found: gossipsub duplicates of
>   about 60 MB per slot per node on the aggregation topic (64-node simulation), the need for a separate aggregator
>   role on stronger hardware, and the need for separate proposing and attesting keys. The clean slate was the better
>   laboratory; the beacon chain is the faster road to safety.
> - **Status.** Lean consensus: Devnet (pq-devnet-0 to 5, October 2025 to July 2026), specification frozen since
>   2026-09-02, repository archived on 2026-11-29. Mainnet path: the beacon chain, changed step by step. Hegotá and
>   Izar are Scheduled; the steps after them are open.

## 25.11 What changes in the post-quantum era: a guide to Part V

In the chapters before Part V, this section was a short warning at the end of each chapter. Here it becomes the map
of the rest of the part. Each chapter of Part V takes rows of Table 25.4 and redesigns them.

```mermaid
flowchart TD
    C25(["Chapter 25: the threat,<br/>the exposure map,<br/>the plan"])
    subgraph sig["Signatures"]
        direction TB
        c26["26 Hash-based<br/>signatures"] ~~~ c27["27 Aggregation<br/>without BLS"]
    end
    subgraph votes["Votes and consensus"]
        direction TB
        c28["28 The attestation<br/>pipeline,<br/>redesigned"] ~~~ c29["29 Lean<br/>consensus"]
        c29 ~~~ c30["30 Lean<br/>networking"] ~~~ c31["31 Roads to<br/>PQ finality"]
    end
    subgraph net["Network stack"]
        direction TB
        c32["32 ethp2p I"] ~~~ c33["33 ethp2p II"] ~~~ c34["34 Waggle"]
        c34 ~~~ c35["35 Informed diffusion<br/>and SEACAST"]
        c35 ~~~ c36["36 PQ votes<br/>on the wire"]
        c36 ~~~ c37["37 Choosing the<br/>broadcast layer"]
        c37 ~~~ c38["38 Secure<br/>channels and<br/>identity"]
    end
    subgraph other["Other layers"]
        direction TB
        c39["39 PQ<br/>transactions"] ~~~ c40["40 Data<br/>availability<br/>after KZG"]
    end
    C41(["41 Migration:<br/>changing the engine<br/>in flight"])
    C25 --> sig & votes & net & other
    sig & votes & net & other --> C41
```

Each box inside a group is one chapter. All four groups start from this chapter and lead to the last one, on
migration.

- **Signatures (26, 27).** What replaces a BLS signature, why it is 2,264 bytes, why it cannot be added up, and how a
  proof of thousands of signatures is built. (The first fork does without such proofs.) Read these first; every later
  chapter uses their numbers.
- **Votes and consensus (28-31).** Chapter 28 redoes the arithmetic of Chapter 21 with post-quantum objects. Chapters
  29 and 30 describe track 1, lean consensus and its devnets. Chapter 31 describes track 2: PQ Orbit, which is
  Scheduled for Izar, and PQ-Gasper and PQ-DC, which are not. It compares every design by what it demands from the
  network.
- **Network stack (32-38).** ethp2p (32, 33) is a proposed purpose-built stack with erasure-coded broadcast for large
  messages. Chapters 34 and 35 describe the other new broadcast designs, Waggle with its bindings and SEACAST.
  Chapter 36 reports what the simulations say about carrying post-quantum votes and proofs. Chapter 37 puts all the
  broadcast designs side by side, for the reader who has to choose between them. Chapter 38 covers hybrid key
  exchange, KEM-based handshakes and node identity after secp256k1.
- **Other layers (39, 40).** Post-quantum accounts and their effect on the transaction pool; data availability after
  KZG.
- **Migration (41).** The order of changes, running old and new keys side by side, and emergency plans.

Three reading rules apply throughout Part V.

1. **Name the track.** Numbers from lean consensus (`leanSpec`, 4-second slots, a few hundred validators on devnets)
   and numbers from the beacon chain (12-second slots, 786,795 validators in our examples) are not interchangeable. On
   the beacon chain, also name the design: PQ Orbit has 256 votes per slot, and PQ-Gasper has about 24,600.
2. **Name the parameter set.** A "post-quantum validator signature" has a different size in each source. The current
   leanXMSS has 2,264 bytes, also in the Izar specification. The lean specification has 2,536 bytes (leanSig),
   EIP-8292 about 1.17 KiB, and simulations of November 2026 used 2,404 bytes. Without a remark, a number in Part V
   belongs to the 2,264-byte signature; a measurement made with another size says so.
3. **Read the status label.** Almost nothing in Part V runs on mainnet. What is Scheduled for Hegotá and Izar comes
   first; much of the rest is a draft for later. The one exception is hybrid key exchange on QUIC connections between
   libp2p implementations that support it, which arrived through library defaults rather than through any Ethereum
   specification.

## 25.12 Back to the home node

We started with one person in Lisbon and the keys behind their account, their validator and their node. We can now
say exactly what happens to each of them.

The **account key** is safe as long as the account has never sent a transaction; after that, it falls to an at-rest
attack within minutes of machine time once a CRQC exists. The planned repair is an account that can change its
signature scheme (frame transactions), and a hash-based scheme with large signatures. Both are Scheduled for Hegotá.
The **validator key** is public from the first day and falls at the same time; Mallory's limit is the number of keys
she can break, not access to them. The repair is a hash-based signature, and with it the loss of BLS aggregation. The
owner registers the new key after Hegotá, and it signs from Izar on. The **node keys** are public by design; they
expose the node to impersonation after Q-day and its recorded sessions to decryption, unless the session used a hybrid
key exchange. If the classical attack claimed in December 2026 is real and becomes practical, the same could happen
before Q-day; as of 23 December 2026 nothing published shows that (Section 25.9.3). What survives untouched is
everything built on hashes and symmetric keys.

So the first question of Section 25.1, "what exactly breaks?", has a precise answer: every algebraic public key, and
nothing else. The second question, "when?", has an honest answer: not known, probably within the working life of
today's protocol, and the estimates keep moving earlier. Since December 2026 a second "when" stands beside it: when,
if ever, the claimed classical attack will be published and what it costs. The third question, "what is Ethereum
doing?", has an answer with an open end. The signature schemes are chosen. Two forks are Scheduled: Hegotá for the
accounts and the registry of keys, Izar for the votes. Their dates are open, and so is the design with which all
validators will vote again.

The new problem is the one that makes Part V a book about networking. The chosen replacement for BLS is a hash-based
signature, about 24 times larger (2,264 against 96 bytes) and impossible to add up. Before we
can redesign the vote pipeline, we must know exactly what such a signature is, why it has the size it has, and what
rules a validator must follow to use it safely. That is Chapter 26.

## Summary

- Shor's algorithm finds periods, and the private key of any elliptic-curve or RSA key pair is hidden in a period
  that anyone can compute from the public key; so a CRQC recovers private keys, it does not merely weaken them.
- The best complete estimate (March 2026) for breaking a secp256k1 key is 1,200 to 1,450 logical qubits, 70 to 90
  million Toffoli gates and fewer than 500,000 physical qubits, about 9 minutes per key on a primed fast-clock machine;
  the estimates fell about 20-fold in three years, and explicit circuits of this size have been public since June 2026.
- Grover's algorithm gives only a square-root speed-up on unstructured search, runs sequentially and parallelises
  badly, so 256-bit hashes and 256-bit symmetric keys keep about 128 bits of security; this is why the replacements
  are hash-based.
- Since 14 December 2026 the two new signature schemes aim at 160 bits, because hashes must stay safe for decades
  against attacks that AI may improve; the level is proved in an idealised model of Keccak-f, also against quantum
  attackers, and it does not yet cover proofs, vote messages or addresses.
- Forgery needs a CRQC at the time of attack and leaves past signatures valid, while harvest-now-decrypt-later starts
  today but only breaks confidentiality; for the chain forgery is the threat, for encrypted peer sessions HNDL is.
- Ethereum is exposed mainly to at-rest attacks: account keys after the first transaction, validator keys always, node
  keys always, and the KZG trusted setup through a one-time on-setup attack; on-spend attacks are unlikely at first,
  because one machine needs 9 minutes and a slot has 12 seconds. A network of 13 to 37 machines could need only about
  21 seconds (an estimate of December 2026).
- The network's own exposure is impersonation of specific nodes and decryption of recorded sessions; hybrid key
  exchange already protects some QUIC connections, while Noise over TCP and all of devp2p are still classical, and
  no post-quantum signature fits in a 300-byte ENR.
- Ethereum chose hash-based signatures for both layers (stateful leanXMSS for validators, stateless leanSPHINCS for
  accounts) over lattices, accepting larger objects in exchange for conservative assumptions and one proof system.
- The transition turns a cryptographic change into a network problem. Signatures grow 24 to 104 times (2,264-byte
  leanXMSS, 6,772-byte leanSPHINCS), aggregation needs a proof of hundreds of kilobytes, and settled decisions about
  votes, slots and gossip reopen.
- Expert views moved earlier in 2026: a reported Q-day consensus of 2029, US deadlines of 2030 and 2031, and a
  December 2028 target put forward by an EF researcher, with 2029 still the EF's internal deadline. In December the
  plan of the EF's post-quantum team named the first half of 2027. This is why Ethereum decided to start now instead
  of waiting for a signal that may never be public.
- In early December 2026 an EF researcher said that an improved classical attack on elliptic curves exists. The US
  government and two AI companies confirmed undisclosed weaknesses in "some cryptography currently in use", and the
  EF told users to treat BN254 as insecure. No attack is published and no key is known to be broken (Section 25.9.3).
- The plan has two post-quantum forks after Glamsterdam (mainnet 26 January 2027). Hegotá brings post-quantum accounts
  and the registry of validator keys; FOCIL was declined to keep it small. Izar brings the post-quantum votes with PQ
  Orbit, where 256 validators vote per slot and nothing is aggregated. Neither fork has a date. PQ-Gasper and PQ-DC,
  in which all validators vote, are drafts for the time after Izar.

## Check yourself

1. Explain in three sentences why Shor's algorithm recovers an elliptic-curve private key but gives no comparable
   advantage against Keccak-256.
2. A colleague says: "Let us switch the validator keys to a 512-bit curve; that will hold off quantum computers for
   decades." What is wrong with this plan?
3. Compute how many Grover iterations a single machine needs to find a 256-bit ChaCha20 key, and how much faster
   2³⁰ machines would be than one.
4. Mallory records all RLPx traffic of the home node in 2026 and obtains a CRQC in 2032. List what she can and cannot
   do with the recording.
5. Why is an on-spend attack on Ethereum unlikely for the first fast-clock CRQCs, and why does that not make
   Ethereum safe?
6. Why is the KZG trusted setup a more dangerous target than any single blob commitment?
7. Using the reference validator set, compute the signature bytes produced per slot with 2,264-byte signatures, and
   explain why today's 96-byte signatures never produce a comparable load on the proposer.
8. An account has held ETH since 2017 and has never sent a transaction. Is it exposed? What changes if it sends one
   transaction in 2030?
9. Why can the network fix confidentiality before identity, and what must be true by Q-day for identity? Which
   assumption behind this order did the statements of December 2026 put in question?
10. A blog post says "Ethereum's post-quantum consensus is lean consensus, scheduled for L*". Correct it as of
    December 2026.
11. leanXMSS uses 20-byte hash values. A colleague says: "Grover halves the bits, so it has only 80-bit security
    against a quantum computer." What is missing in this sentence?

### Answers

1. The secret key is hidden in the period of the public function f(a, b) = a·G + b·Q, and the quantum Fourier
   transform finds periods efficiently. A good hash function has no such structure, so the only quantum attack is
   Grover's search. Grover reduces a 2²⁵⁶ preimage search only to about 2¹²⁸ sequential iterations.
2. Shor's cost grows slowly with the key size, so a larger curve buys a modest factor, not decades; the whitepaper
   expects even the 381-bit BLS12-381 curve to be "accessible to the first CRQCs". The fix is to leave curves, not to
   enlarge them.
3. √(2²⁵⁶) = 2¹²⁸ iterations (times π/4). With K = 2³⁰ machines each needs √(2²⁵⁶ / 2³⁰) = 2¹¹³ iterations, so the
   speed-up is √(2³⁰) = 2¹⁵ = 32,768, not 2³⁰.
4. She can derive the session keys from the recorded ECIES/ECDH handshakes and read the sessions: which transactions
   and blocks the node relayed and when, and so possibly which transactions came from the owner. She cannot change
   anything that peers accepted in 2026, and the content she reads was mostly public on chain already. With the node's
   static key, recovered from its ENR, she can also impersonate the node from 2032 on, but that does not need the
   recording.
5. The primed attack takes about 9 minutes per key, while a transaction is included within a 12-second slot, and
   private order flow to builders adds protection. (Several machines together could need only about 21 seconds, but
   the first CRQC will be one machine.) But Ethereum's main exposure is at-rest: accounts that have ever transacted
   and all validator keys stay exposed for months or years, which is plenty of time.
6. The setup's secret is a discrete logarithm of published points. Recovering it once gives a universal backdoor that
   forges any cell proof on a classical computer until a new setup replaces it; breaking one commitment would affect
   only one blob.
7. 786,795 / 32 ≈ 24,600 votes; 24,600 × 2,264 B = 55,694,400 B ≈ 55.7 MB per slot. Today each committee's votes are
   added into one 96-byte aggregate on subnets, so the proposer receives aggregates of a few kilobytes in total.
   Hash-based signatures cannot be added, so the replacement is a proof of hundreds of kilobytes that takes a large
   part of a second or more to compute.
8. No: only the Keccak-256 hash of its public key is known, and Shor needs the key itself. Its first transaction
   reveals the public key in the signature. If that transaction moves all funds into a post-quantum account, the key
   is visible only until inclusion, too short for an early CRQC (about 9 minutes against a 12-second slot). A later
   network of machines that needs about 21 seconds would be a danger if the transaction waits two slots. If the funds
   stay, the account is exposed at rest from that moment. If an emergency freeze such as EIP-8425 is active by then,
   the ECDSA transaction is invalid and only a recovery path remains.
9. Recordings of classically encrypted sessions stay readable forever, so confidentiality must be fixed before
   Q-day, and a hybrid KEM fixes it cheaply without changing identities. A forged identity needs the CRQC at the moment
   of the handshake, so classical authentication is acceptable until close to Q-day, provided that the curves stay
   hard for classical computers. By Q-day node identities must rest on a post-quantum primitive, which needs a
   redesign because no post-quantum signature fits an ENR. The December 2026 statements questioned the proviso.
   If the claimed classical attack on elliptic curves is real and becomes practical, forging an identity and reading
   a recorded classical session become a question of cost before Q-day. No such attack is published (Section
   25.9.3).
10. Lean consensus is a devnet design whose specification has not changed since September 2026; its repository was
    archived on 29 November 2026. The mainnet path is post-quantum consensus on the beacon chain. Hegotá collects the
    keys (EIP-8483), and Izar switches the validators to leanXMSS with PQ Orbit (Scheduled on 22 December 2026).
    Neither has a date. PQ-Gasper and PQ-DC are drafts for later forks. The strawmap of 2 November had placed the
    attestations in J*; that is superseded.
11. The 2⁸⁰ iterations are for one machine that runs them one after another, which takes billions of years even at
    1 µs per step. An attacker with limited time must run machines in parallel, and Grover parallelises badly. The
    proved bound says so: with at most 2⁴⁰ sequential steps, about 2⁶⁹ parallel queries per step are needed before
    a forgery may succeed with probability 1/2. The bound holds for a random permutation in place of Keccak-f.

## Terms introduced

- **Qubit** - the quantum counterpart of a bit; a register of n qubits holds 2ⁿ complex amplitudes at once.
- **Amplitude** - the complex number that a quantum register holds for one possible value; its size sets the
  probability that a measurement returns that value.
- **Measurement** - reading a quantum register, which returns one value at random and discards all other amplitudes.
- **Interference** - the adding up or cancelling of amplitudes that a quantum algorithm uses to make right answers
  likely.
- **Physical qubit / logical qubit** - a real, noisy qubit / a reliable qubit built from many physical qubits by
  quantum error correction.
- **Quantum error correction** - spending many physical qubits and repeated check cycles to build reliable logical
  qubits.
- **Toffoli gate** - a three-qubit gate that dominates the cost of error-corrected quantum algorithms; resource
  estimates count it.
- **CRQC (cryptographically relevant quantum computer)** - a quantum computer able to run Shor's algorithm against
  real key sizes such as 256-bit elliptic curves or RSA-2048.
- **Q-day** - the date on which a CRQC becomes available to an attacker.
- **ECDLP (elliptic-curve discrete logarithm problem)** - computing k from Q = k·G; the hard problem behind ECDSA, BLS
  and ECDH.
- **Shor's algorithm** - a quantum algorithm that finds the period of a function and so solves factoring and discrete
  logarithms, recovering private keys from public keys.
- **Quantum Fourier transform** - the interference step of Shor's algorithm that turns a hidden period into a
  measurable value.
- **Primed state** - a quantum computer that has precomputed the key-independent half of Shor's algorithm and waits
  for a public key.
- **Fast-clock / slow-clock architecture** - quantum hardware with microsecond error-correction cycles
  (superconducting, photonic, spin) / with much slower operations (neutral atoms, ion traps).
- **On-spend attack** - breaking a key from a transaction in transit and front-running it before inclusion.
- **At-rest attack** - breaking a public key that stays exposed for a long time.
- **On-setup attack** - breaking a fixed public parameter once, such as a trusted-setup secret, to get a reusable
  classical backdoor.
- **Grover's algorithm** - a quantum search that finds a marked item among N in about (π/4)·√N sequential
  iterations.
- **k bits of security** - an attacker who does q units of work succeeds with probability at most q / 2ᵏ.
- **Random permutation model** - a proof setting that replaces Keccak-f by a permutation chosen at random and counts
  the attacker's calls to it; it says nothing about weaknesses of the real Keccak-f.
- **NIST security category** - one of five post-quantum strength levels defined by reference attacks on AES and SHA
  (Category 1 = key search on AES-128).
- **Forgery** - signing new messages with a private key computed by an attacker; needs a CRQC at the time of attack.
- **Harvest now, decrypt later (HNDL)** - recording encrypted traffic today to decrypt it after Q-day; a threat to
  confidentiality only.
- **Structured reference string (SRS)** - the public parameters of KZG, produced by a trusted setup whose secret a
  CRQC can recover.
- **Key encapsulation mechanism (KEM)** - a public-key primitive that gives two parties a shared secret through
  `Encaps(pk) → (ct, k)` and `Decaps(sk, ct) → k`; the post-quantum replacement for Diffie-Hellman.
- **ML-KEM** - NIST's lattice-based KEM (FIPS 203).
- **Hybrid key exchange** - running a classical key exchange and a post-quantum KEM together so the session is safe if
  either holds; X25519MLKEM768 is the TLS example.
- **Lattice-based cryptography** - schemes based on hard problems in lattices, such as ML-KEM, ML-DSA and Falcon;
  no practical quantum algorithm against them is known (an impractical, asymptotic one for search Module-LWE was
  published on 30 November 2026).
- **Search Module-LWE** - recovering the secret of a Module Learning-With-Errors instance; the problem under ML-KEM
  and, with a sister problem, under ML-DSA.
- **Galactic algorithm** - an algorithm that is faster than the alternatives in theory but slower at every size of
  practical interest; Cloudflare's term for Anthropic's lattice algorithm of November 2026.
- **CNSA 2.0** - the NSA's Commercial National Security Algorithm Suite 2.0, the algorithms approved for US national
  security systems.
- **PQAI** - "post-quantum, post-AI": making cryptography resilient to quantum computers and to AI-assisted
  mathematical progress; coined by Ethlabs and used by the EF for its blog series of November 2026.
- **ML-DSA / FN-DSA (Falcon)** - NIST's lattice-based signature schemes (FIPS 204 / draft FIPS 206).
- **SLH-DSA** - NIST's stateless hash-based signature scheme (FIPS 205, formerly SPHINCS+).
- **Stateful / stateless hash-based signature** - a scheme whose signer must remember which one-time keys it used
  (XMSS) / a scheme that needs no such memory at the cost of larger signatures (SPHINCS+).
- **leanXMSS** - the stateful hash-based signature chosen for Ethereum validators: one Merkle tree of height 32 over
  one-time keys, a 2,264-byte signature and a 40-byte public key.
- **leanSPHINCS** - the stateless hash-based signature chosen for Ethereum accounts: a 6,772-byte signature, a 40-byte
  public key, and a limit of 130,687 signatures for a standard key.
- **leanVM** - the minimal zkVM in which Ethereum proves many hash-based signatures (and other statements) in one
  proof; formerly leanMultisig.
- **Strawmap** - the EF's draft multi-fork roadmap drawing at strawmap.org; a coordination tool, not a commitment.
- **Lean consensus** - the clean-slate consensus redesign (formerly "beam chain") specified in `leanSpec` (archived
  on 29 November 2026) and tested on the pq-devnets.
- **PQ-Gasper / PQ-DC** - the two November 2026 drafts of post-quantum consensus in which every validator votes:
  Gasper with leanXMSS signatures and proofs / decoupled consensus (EIP-8453) with leanXMSS signatures. Neither is in
  a fork.
- **pqai27** - the November 2026 proposal to make Ethereum post-quantum ("pq-ready") in 2027, starting with Hegotá.
- **Minimal post-quantum fork** - the reduced Hegotá agreed in December 2026: without FOCIL, centred on post-quantum
  accounts and the registration of validator keys.

## Sources and further reading

Primary sources:

- Babbush, Zalcman, Gidney et al., "Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource
  Estimates and Mitigations" (Google Quantum AI, EF, Stanford; 30 March 2026),
  <https://quantumai.google/static/site-assets/downloads/cryptocurrency-whitepaper.pdf> - the secp256k1 estimates,
  the on-spend/at-rest/on-setup classification, and the Ethereum exposure analysis (Section V).
- Schrottenloher, "Optimized Point Addition Circuits for Elliptic Curve Discrete Logarithms" (1 June 2026),
  <https://arxiv.org/abs/2606.02235> - explicit circuits of about the whitepaper's size (abstract read; the sizes are
  those that Luo et al. quote).
- Luo et al., "Quantum Algorithm for Elliptic Curve Discrete Logarithms with Space-Efficient Point Addition" (15 July
  2026), <https://arxiv.org/abs/2607.13816> - 835 logical qubits; its Table 2 compares the published circuits.
- Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits" (May 2025),
  <https://arxiv.org/abs/2505.15917> - the RSA-2048 estimate and its assumptions.
- Khattar, Zalcman, Ekerå, Babbush and Gidney, "Quantum attacks on elliptic curve cryptography within the block times
  of most cryptocurrencies" (8 December 2026), <https://arxiv.org/abs/2612.13694> - on-spend attacks with several
  machines (abstract read).
- NIST IR 8547, "Transition to Post-Quantum Cryptography Standards" (final, 27 October 2026),
  <https://doi.org/10.6028/NIST.IR.8547> - deprecation after 2030, disallowance after 2035, security categories,
  the federal deadlines of OMB M-26-15.
- Post-quantum drafts of the consensus specifications: PQ-Gasper,
  <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq>, and PQ-DC,
  <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> - read the introduction of
  `beacon-chain.md` and the commit messages.
- EIP-8453 "Decoupled Consensus" (draft PR), <https://github.com/ethereum/EIPs/pull/12566>.
- EIP-8141 "Frame Transaction", <https://eips.ethereum.org/EIPS/eip-8141> - the account-abstraction base for
  post-quantum accounts, Scheduled for Hegotá.
- EIP-8292 "Post-Quantum Attestation Aggregators", <https://eips.ethereum.org/EIPS/eip-8292> - why aggregation
  becomes a proof, with measurements.
- EIP-8425 "secp256k1 Retirement and Account Recovery", <https://eips.ethereum.org/EIPS/eip-8425> - the emergency plan
  for accounts.
- leanSpec, <https://github.com/leanEthereum/leanSpec> (archived on 29 November 2026), and leanVM,
  <https://github.com/leanEthereum/leanVM> - the lean consensus specification and the aggregation zkVM.
- Drake, Khovratovich, Kudinov, Wagner, "Hash-Based Multi-Signatures for Post-Quantum Ethereum",
  <https://eprint.iacr.org/2025/055.pdf> - the paper behind the validator signature scheme.
- leanXMSS, <https://github.com/ethereum/lean-xmss-specs> (commit `d0c79c5`, 22 December 2026), and leanSPHINCS,
  <https://github.com/ethereum/lean-sphincs-specs> (commit `c0a5af0`) - the normative specifications in Lean 4; the
  security
  statements are in `formal/Statements/`. The Izar specification sets `XMSS_SIGNATURE_SIZE` to 2264.
- Buterin, "Why 160 bits should be Ethereum's long-term security level" (14 December 2026),
  <https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775> - the reasons for
  the level and its cost.
- EIP-8530 "Post-Quantum Consensus Signatures" (Draft, 3 December 2026), discussion
  <https://ethereum-magicians.org/t/eip-8530-post-quantum-consensus-signatures/30592/2> - written for PQ-Gasper, now
  the signature part of Izar.
- Specifications of Heze and Izar on consensus-specs `master` at `b756863` (25 December 2026),
  <https://github.com/ethereum/consensus-specs/tree/master/specs>, folders `heze` and `izar`; FOCIL is in
  `specs/_features/eip7805/`.
- EIP-8558 "PQ Orbit", <https://eips.ethereum.org/EIPS/eip-8558>; EIP-8560, <https://eips.ethereum.org/EIPS/eip-8560>
  - attester slashings switched off; EIP-8081, <https://eips.ethereum.org/EIPS/eip-8081> - the list of the Hegotá
  contents (the decisions of 17 December are in the open pull request <https://github.com/ethereum/EIPs/pull/12989>).

The events of December 2026 (Section 25.9.3):

- ACDE #250, 3 December 2026, transcript and chat in the `ethereum/pm` repository,
  `.github/ACDbot/artifacts/acde/2026-12-03_250/` - FOCIL withdrawn; Drake on a classical attack; Hegotá dates.
- ACDC #193 (10 December), ACDE #251 (17 December) and ACDC #194 (22 December 2026) in the same repository, and the
  PQAI community call of 15 December, `.github/ACDbot/artifacts/one-off-2343/2026-12-15_001/` - machine-made
  transcripts; the quotations of Sections 25.9 and 25.10.
- EF blog, "PQAI #0: Preparing Ethereum for a post-quantum, post-AI world" (Kev Wedderburn, 23 November 2026),
  <https://blog.ethereum.org/2026/11/23/pqai-0> - the EF's framing and the 2028 / 2029 targets.
- EF blog, "A security warning about the BN254 curve" (Justin Drake, Antonio Sanso, 6 December 2026),
  <https://blog.ethereum.org/2026/12/06/bn254-security-warning>.
- EF blog, "Glamsterdam Hoodi Testnet Reschedule" (1 December 2026),
  <https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule> - the Hoodi epoch and date.
- ONCD, NSA and CISA, "Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities" (2 December
  2026),
  <https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities>.
- NSA Cybersecurity Advisory (title known only from the file name, "CSA_Immediate_Actions_Push_Toward_PQC"),
  <https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF> - not read
  (the server refused access); quoted second-hand from Valsorda.
- Valsorda, "What to Make of the NSA Advisory" (2 December 2026), <https://words.filippo.io/nsa-advisory/>.
- Drake, post on X (3 December 2026, 17:43 UTC), <https://x.com/drakefjustin/status/2128545577956782355>, read
  through <https://api.fxtwitter.com/drakefjustin/status/2128545577956782355>.
- Joint statement on the transition to post-quantum cryptography (nine companies, 2 December 2026),
  <https://www.anthropic.com/news/joint-statement-post-quantum-cryptography>.
- Joint statement from Anthropic and OpenAI (5 December 2026),
  <https://www.anthropic.com/news/joint-statement-cryptography>.
- Anthropic, "Discovering cryptographic weaknesses with Claude" (28 July 2026),
  <https://www.anthropic.com/research/discovering-cryptographic-weaknesses> - the HAWK and reduced-AES results.
- Anthropic, lattice papers with their Lean 4 formalisation (30 November 2026),
  <https://github.com/anthropics/formal-math/tree/main/lattices> - read the README for the scope of the result.
- Cloudflare, "Post-quantum cryptography is still safe" (1 December 2026, updated 3 December),
  <https://blog.cloudflare.com/pq-is-still-safe/> - a reading of the lattice result, and Cloudflare's new date.

Roadmaps, forum posts and talks:

- EF post-quantum team, <https://pq.ethereum.org> - threat FAQ and risk ordering; <https://pq.ethereum.org/plan/> -
  the plan (review draft of 23 December 2026), which replaces the fork table of June 2026.
- Strawmap, <https://strawmap.org> - the fork-by-fork drawing and its FAQ.
- Ethlabs, "An Ethlabs view on post-quantum and post-AI timelines: pqai27" (November 2026),
  <https://ethereum-magicians.org/t/30351> - the case for post-quantum consensus in Hegotá.
- Potuz, "My Thoughts on the PQ Roadmap" (9 November 2026), <https://www.potuz.net/posts/pq/> - the argument for
  PQ-Gasper first.
- Buterin, "How to hard-fork to save most users' funds in a quantum emergency" (March 2024),
  <https://ethresear.ch/t/18901>.
- "Exploring the design space for a post-quantum public key registry" (June 2026), <https://ethresear.ch/t/25040> -
  the case for hash-based validator signatures.
- "Lattice-based signature aggregation" (May 2025), <https://ethresear.ch/t/22282> - the measured lattice
  alternative.
- "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers" (September 2026),
  <https://ethresear.ch/t/26003>.
- Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (2025), <https://ethresear.ch/t/22856>
  - the origin of decoupled voting and its post-quantum motivation.
- EF blog, "Lean Ethereum" (31 July 2025), <https://blog.ethereum.org/2025/07/31/lean-ethereum>.
- PSE, "Towards a Quantum-Safe P2P for Ethereum" (April 2025),
  <https://pse.dev/blog/towards_a_quantum-safe_p2p_for_ethereum> - the first survey of post-quantum networking.
- libp2p hybrid Noise proposal, <https://github.com/libp2p/specs/issues/723>.
- Tectonic Labs, "Exploring Signature-Free Post-Quantum RLPx Handshake" (March 2026), <https://ethresear.ch/t/24413>.

# Chapter 2. Cryptography for network engineers

> **In one paragraph.** A peer-to-peer network is a crowd of strangers passing messages to each other. Before a node
> can trust a block, a vote or a peer, it needs answers to a few hard questions: is this the same data that everybody
> else has, who made it, was it changed on the way, and can anybody else read it? This chapter introduces the
> cryptographic tools that answer these questions in Ethereum: hash functions, Merkle trees, signatures (ECDSA and BLS),
> key agreement, authenticated encryption and KZG commitments. Each tool is taught through what it lets a network do,
> with sizes in bytes. The chapter ends with a first look at what a quantum computer breaks, which Part V develops.

**You need:** Chapter 1 (the map).  **You will meet again:** Chapters 3 and 4 (hashes and Merkle trees), 6, 9 and 17
(secure channels), 8 and 18 (node identity), 21 (BLS aggregation on the wire), 23 (KZG and blobs), 25 to 27 and 37 to
39 (the post-quantum replacements).

## 2.1 What a network asks of cryptography

Go back to the home node in Lisbon from Chapter 1. At t = 0.8 s in slot N a block arrives from a peer that the node
met ten minutes ago. Two seconds later 384 votes arrive on an attestation subnet, from peers the node has never seen.
At the same time the node is talking to Frankfurt over an encrypted connection, and an observer at the internet
provider can see every packet.

The node needs answers to five questions, and none of them can come from a trusted server, because there is none:

1. **Is this the same data?** The block that Bob received must be bit for bit the block that Alice proposed. Two
   nodes must be able to compare a large object by comparing a short value.
2. **Is one item part of a large object?** A node wants to check one transaction, one blob or one piece of a blob
   without downloading everything around it.
3. **Who made it?** A vote counts only if the validator who owns it signed it. A node record counts only if the node
   that it describes signed it.
4. **Can we talk privately?** Two peers who have never met must agree on a secret key over a network that Mallory can
   read and change.
5. **Is a piece of data consistent with a promise made earlier?** A sampled piece of a blob must match the data that
   the block producer committed to, even when the node never sees the whole blob.

Each question has a cryptographic tool. Table 2.1 is the plan of this chapter.

Table 2.1 - The tools of this chapter and the network jobs they do

| Tool | Network job | Ethereum examples | Section |
|---|---|---|---|
| Hash function | short fingerprint of any data; names for data and nodes | block hash, node ID, address | 2.2 |
| Merkle tree | prove that one item belongs to a large set | SSZ roots, blob inclusion proofs | 2.3 |
| Signature (ECDSA) | prove who made a message; recover the signer's key | transactions, discovery packets, node records | 2.4, 2.5 |
| Signature (BLS) | prove who made a message; add many signatures into one | attestations, blocks, aggregates | 2.6 |
| Key agreement, key derivation, authenticated encryption | private and tamper-proof channel between two peers | RLPx, discv5, Noise, TLS | 2.7 |
| Polynomial commitment (KZG) | check a small piece against a short promise about large data | blob commitments, PeerDAS cell proofs | 2.8 |

We do not prove anything about these tools. We say what each one guarantees, what it costs in bytes and
microseconds, and where the guarantee stops. Section 2.9 explains what "128-bit security" means, and section 2.10
says which of the tools a quantum computer breaks.

## 2.2 Hash functions: fingerprints for data

### 2.2.1 The problem: comparing large things cheaply

Alice proposes a block of about 100 KB. Bob and Carol both receive a copy. How do they check that they hold the same
block without sending 100 KB to each other? And how does Bob tell a peer "send me block X" without a name for X?

The naive answer is a checksum such as CRC-32. It catches random transmission errors, but Mallory can easily build a
different block with the same CRC-32, because a CRC is linear and has only 2³² possible values. We need a fingerprint
that nobody, not even a well-funded attacker, can match on purpose.

### 2.2.2 The tool

A **cryptographic hash function** maps input of any length to a short output of fixed length, the **digest** or
**hash**. Ethereum's hash functions produce 32 bytes (256 bits). Three properties make a hash function cryptographic:

- **Preimage resistance.** Given a digest d, nobody can find any input x with H(x) = d. A hash hides its input
  when the input is unpredictable.
- **Second-preimage resistance.** Given an input x, nobody can find a different input x' with H(x') = H(x). Mallory
  cannot replace Alice's block by another block with the same hash.
- **Collision resistance.** Nobody can find any two different inputs with the same hash, even when both are chosen
  freely.

"Nobody can find" means "the best known attack costs about 2ⁿ hash evaluations" for some large n. For a 256-bit hash,
preimages cost about 2²⁵⁶ tries. Collisions are cheaper: by the **birthday bound**, after about 2¹²⁸ random inputs two
of them share a digest with good probability, so a 256-bit hash gives 128-bit collision resistance. Section 2.9
turns these exponents into time.

A network uses hashes in four ways:

- **Names for data.** A block is named by its hash. A request "give me the block with hash 0xab..." is safe: the
  receiver hashes what it gets and rejects anything else. A peer cannot answer with a wrong block.
- **Deduplication.** Gossip delivers the same message several times (Chapter 5). A node keeps the hashes of recently
  seen messages and drops copies.
- **Names for nodes.** A node ID is the hash of a public key (section 2.5). Nobody chooses where a node lands in the
  ID space, because the hash output looks random.
- **Random-looking selection.** The consensus layer picks attestation aggregators by hashing a signature:
  `bytes_to_uint64(sha256(slot_signature)[0:8]) % modulo == 0` (Chapter 21). Nobody can steer the result without
  changing the signature, and the signature is fixed by the key and the slot.

### 2.2.3 Keccak-256 and SHA-256

Ethereum uses two 256-bit hash functions, one per layer, for historical reasons.

- **Keccak-256** is the execution layer's hash. Block hashes, transaction hashes, account addresses, discovery node
  IDs and the RLPx frame MAC all use it. Keccak won NIST's competition for the SHA-3 standard, and Ethereum
  adopted it before the standard was final: the SHA-3 standard, FIPS 202, was published in August 2015, after
  Ethereum's launch.
- **SHA-256** is the consensus layer's hash. SSZ Merkle roots (`hash_tree_root`, Chapter 3), the aggregator selection
  above, the versioned hash of a blob commitment (`0x01 || sha256(commitment)[1:]`, section 2.8) and the libp2p and
  discv5 handshakes use it.

> **Common mistake.** "Keccak-256 is SHA3-256." It is not. The final SHA-3 standard (FIPS 202) changed the padding
> byte, so the two functions give different digests for the same input. Ethereum's Keccak-256 uses the original
> padding byte `0x01`; FIPS SHA3-256 uses `0x06`. (The post-quantum signatures of section 2.10.2 use `0x01`
> too.) A library call named `sha3_256` usually computes the FIPS version and gives wrong Ethereum hashes.

Both functions are fast in ordinary software: hashing a 100 KB block takes far less time than receiving it on a home
line. Hashing is never the bottleneck of the networks in this book. Chapter 45 opens both functions step by step,
including the padding byte that separates Keccak-256 from SHA3-256.

### 2.2.4 A preview: hashes that are cheap to prove

Part V needs one more kind of hash. Post-quantum designs prove statements such as "these 1,400 signatures are valid"
with a succinct proof (Chapter 27). Inside such a proof, every hash evaluation is expensive, and Keccak and SHA-256,
built from bit operations, were long considered too expensive. **Algebraic hash functions** such as Poseidon and
Poseidon2 are built from additions and multiplications in a prime field, which proof systems handle cheaply. The
first generation of Ethereum's post-quantum signatures used them. Then the ground moved. A 2026 paper (ePrint
2026/306) presented algebraic attacks on Poseidon2, and the lean team switched to Poseidon1 in spring 2026. In
September 2026 the leanVM prover moved to binary fields, and in October 2026 to plain Keccak-256, proven with a
dedicated technique (GKR). On 24 November 2026 the Ethereum Foundation wrote: "We recommend Keccak-256 as the hash
function for Ethereum's hash-based cryptography." Chapters 26 and 27 follow this choice.

## 2.3 Merkle trees: proving one item out of many

### 2.3.1 The problem

A block body holds hundreds of transactions; a beacon state holds a record for each of about 790,000 active
validators, and for every validator that has exited. A light client
wants to check one of them. With a single hash over the whole object, it must download the whole object to check
anything. We want a short value that commits to the whole set, and a short proof for each member.

### 2.3.2 The tool

A **Merkle tree** hashes a list of items in pairs, then hashes pairs of those results, and so on up to one hash, the
**Merkle root**. To prove that item i is in the list, a node sends the item and the **Merkle proof** (also called a
**branch** or **authentication path**): the sibling hash at each level on the way from the item to the root. The
verifier recomputes the path and compares the result with the root it already trusts.

```mermaid
flowchart LR
    R(["root =<br/>H(h0123 || h4567)"])
    R --> A["h0123 =<br/>H(h01 || h23)"]:::path
    R --> B["h4567 =<br/>H(h45 || h67)"]
    A --> A1["h01"]
    A --> A2["h23"]
    B --> B1["h45 =<br/>H(h4 || h5)"]
    B --> B2["h67"]:::path
    A1 --> L0["h0"]
    A1 --> L1["h1"]
    A2 --> L2["h2"]
    A2 --> L3["h3"]
    B1 --> L4["h4"]:::path
    B1 --> L5["h5<br/>item 5"]:::shown
    B2 --> L6["h6"]
    B2 --> L7["h7"]
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The root is on the left and the eight leaves are on the right. Item 5 has a thick border. The three nodes with a
dashed border, h4, h67 and h0123, are the sibling hashes that form the proof for item 5.

For 8 items the proof has 3 hashes; for n items it has ⌈log₂ n⌉ hashes. Proving one of 1,048,576 items takes 20
hashes, or 640 bytes, instead of 32 MiB of leaves. The work for the verifier is also ⌈log₂ n⌉ hash evaluations.

> **Try it.** This short Python program builds the tree above with SHA-256 and checks a proof for item 5:
>
> ```python
> from hashlib import sha256
> def H(b): return sha256(b).digest()
> leaves = [H(f"tx{i}".encode()) for i in range(8)]
>
> def build(level):
>     tree = [level]
>     while len(level) > 1:
>         level = [H(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
>         tree.append(level)
>     return tree
>
> def prove(tree, index):
>     proof = []
>     for level in tree[:-1]:
>         proof.append(level[index ^ 1])   # the sibling
>         index //= 2
>     return proof
>
> def verify(root, leaf, index, proof):
>     node = leaf
>     for sibling in proof:
>         node = H(node + sibling) if index % 2 == 0 else H(sibling + node)
>         index //= 2
>     return node == root
>
> tree = build(leaves); root = tree[-1][0]; proof = prove(tree, 5)
> print("proof size", len(proof), "hashes =", 32 * len(proof), "bytes")
> print("tx5 valid ", verify(root, H(b"tx5"), 5, proof))
> print("tx9 valid ", verify(root, H(b"tx9"), 5, proof))
> ```
>
> Output:
>
> ```text
> proof size 3 hashes = 96 bytes
> tx5 valid  True
> tx9 valid  False
> ```

### 2.3.3 What Merkle proofs let the network do

Merkle proofs let a message carry its own evidence, so that a node can check it alone, without the rest of the data
and without trusting the sender.

> **Example.** Since the Deneb upgrade (March 2024), a blob travels on the consensus layer in a `BlobSidecar`, apart
> from its block. The sidecar holds the blob's commitment and a field `kzg_commitment_inclusion_proof`: a Merkle
> branch of `KZG_COMMITMENT_INCLUSION_PROOF_DEPTH = 17` hashes, 17 × 32 = 544 bytes. It proves that the commitment is
> part of the body of a block whose header is in the same sidecar and is signed by the proposer. So a node can
> validate the sidecar before the block arrives, and blobs can travel in parallel with the block. Chapter 23 follows
> this through PeerDAS.

The same idea gives light clients (Chapter 22), which check single fields of the beacon state against a root signed
by validators, and SSZ, whose `hash_tree_root` makes every consensus object a Merkle tree (Chapter 3). It also runs
through Part V: a hash-based signature is a Merkle proof that a one-time key belongs to a validator's public key
(Chapter 26), and post-quantum data availability replaces KZG proofs by Merkle paths (section 2.8 and Chapter 40).

What a Merkle tree cannot do is say anything about how the leaves relate to each other. A root proves "this cell is
leaf 5 of the tree that I committed to". It does not prove "the cells are a correct error-correcting extension of
the blob". Section 2.8 shows why that gap matters.

## 2.4 Public keys in one page: elliptic curves

Hashes need no keys. The remaining tools do. All public-key cryptography in today's Ethereum is built on **elliptic
curves**, and one picture is enough to use them.

An elliptic curve, for our purposes, is a finite set of points with an addition rule: two points add up to a third
point of the set. One point, the **generator** G, is fixed by the standard. For a whole number k, "k·G" means G added
to itself k times; a computer calculates it with about 256 doublings and additions, so it is fast even for huge k.

A **key pair** is then:

- a **private key**: a random number k below the size of the group, about 2²⁵⁶ for the curves in this book;
- a **public key**: the point Q = k·G.

Going from k to Q takes microseconds. Going back from Q to k is the **elliptic-curve discrete logarithm problem
(ECDLP)**, and the best publicly known classical attacks need about 2¹²⁸ curve operations for a group of size 2²⁵⁶.
Everything in sections 2.5 to 2.8 rests on that one asymmetry: you may publish Q, and nobody learns k. Chapter 25
shows how Shor's algorithm removes the asymmetry. In December 2026 the classical side was questioned too. On
3 December an Ethereum Foundation researcher said that an improved classical attack exists, but it is not published.
The US government and two AI companies confirmed undisclosed weaknesses in "some cryptography currently in use".
Chapter 25 (Section 25.9.3) gives the account; section 2.9 shows what it means for the numbers.

Ethereum uses three curves. Learn which job each one does; you will see their names in every chapter.

Table 2.2 - The elliptic curves in Ethereum's networks (sizes in bytes)

| Curve | Used for | Public key | Signature | Where |
|---|---|---|---|---|
| secp256k1 | ECDSA signatures, ECDH | 33 compressed, 64 raw (`x‖y`) | 64 (`r‖s`), or 65 with recovery id | accounts, devp2p, discv5, ENR, consensus-layer libp2p identity |
| Curve25519 | X25519 key agreement, Ed25519 signatures | 32 | 64 (Ed25519) | libp2p Noise handshake, the identity key type that every libp2p implementation must support |
| BLS12-381 | BLS signatures, KZG commitments | 48 | 96 | validators, blobs |

The sizes follow a practical rule: a point needs about as many bits as the field the curve is defined over, for the x
coordinate, plus a bit to choose between the two possible y values. secp256k1 and Curve25519 use fields of about 256
bits, so their points take 32 or 33 bytes. BLS12-381 uses a field of 381 bits, so its points are larger: 48 bytes in
its smaller group and 96 bytes in its larger group, whose coordinates are pairs of field elements.

## 2.5 Signatures I: ECDSA on secp256k1, and where node IDs come from

### 2.5.1 What a signature gives a network

A **digital signature scheme** has three operations. `Sign(private key, message)` produces a signature.
`Verify(public key, message, signature)` returns true or false. Nobody without the private key can produce a
signature that verifies, even after seeing many signatures on other messages.

For a network this means that authenticity travels with the data. Carol can relay Alice's message, and Bob can check
that Alice wrote it, without asking Alice and without trusting Carol. That is what makes gossip possible: in a network
where every relay is a stranger, the relay must not be able to change what it relays.

### 2.5.2 ECDSA and public-key recovery

Ethereum's execution layer signs with **ECDSA (Elliptic Curve Digital Signature Algorithm)** on secp256k1. The signer
hashes the message (with Keccak-256 in Ethereum), uses a fresh secret number for each signature, and outputs two
32-byte numbers, `r` and `s`. That is the 64-byte signature `r‖s`.

ECDSA has an unusual feature: from a message and a valid signature, anyone can compute the public key that made it.
A few candidate keys fit, so the signer adds one byte, the **recovery id** `v`, that says which candidate is the right
one. The result is a **recoverable signature** of 65 bytes, `r‖s‖v`, and the operation is called **public-key
recovery** (`ecrecover` in the Ethereum Virtual Machine).

Recovery changes what a message must carry. A signed message no longer needs to include the sender's public key: the
receiver computes it. Two uses matter for this book:

- **Accounts.** A transaction has no "from" field. A node recovers the sender's public key from the signature and
  derives the address from it: the last 20 bytes of `keccak256(public key)`.
- **discv4 packets.** Every packet of the old execution-layer discovery protocol starts with a 98-byte header:
  `hash` (32 bytes), `signature` (65 bytes, recoverable) and `packet-type` (1 byte). There is no node ID field: the
  receiver recovers the sender's public key, which is the node ID, from the signature (Chapter 8).

Recovery is not free. The discv5 rationale document puts secp256k1 recovery at about 170 µs, and counts about 1.2 ms
of cryptography per side for one discv4 FindNode interaction of 7 packets. That cost, paid on every packet of an
unauthenticated UDP protocol, was one of the reasons for the discv5 redesign (Chapter 8).

### 2.5.3 Node identity: one key, several names

Every execution-layer node keeps a static secp256k1 key pair. The RLPx specification says that each node "is expected
to maintain a static secp256k1 private key which is saved and restored between sessions". All devp2p cryptography
uses this key: discv4 packet signatures, the discv5 handshake, the signature on the node record and the RLPx
handshake.

The same public key appears under three names, and confusing them is a common source of bugs.

Table 2.3 - One secp256k1 public key, three representations

| Name | Bytes | Definition | Used in |
|---|---|---|---|
| raw public key (the devp2p "node ID") | 64 | `x‖y`, the uncompressed point without the `0x04` prefix | RLPx `Hello`, discv4, `enode://` URLs |
| compressed public key | 33 | one prefix byte plus `x` | the `secp256k1` entry of an ENR |
| node ID in discv5 and ENR | 32 | `keccak256(x‖y)` | discv5 distances, ENR "v4" identity scheme |

An **Ethereum Node Record (ENR)** is a small signed record, at most 300 bytes, in which a node publishes its key, IP
address and ports (Chapter 8). In the "v4" identity scheme the record holds the 33-byte compressed key and a 64-byte
`r‖s` signature over `keccak256(content)`. It needs no recovery id, because the key is in the record. The test vector
in the ENR specification has the node ID `a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7`.

Why hash the key to get the ID? A 32-byte hash is shorter than the 64-byte key, and its bits are uniformly spread.
A Kademlia-style distance (Chapter 4), `distance(n₁, n₂) = n₁ XOR n₂`, needs exactly that. The consequence is that node
IDs are cheap: anybody can create a million of them by generating a million keys. Sybil defences must come from
elsewhere (Chapter 4).

> **Design decision: secp256k1 for node identity**
>
> - **The question.** Which curve should devp2p nodes use for their identity keys? Decided with the first devp2p
>   specifications (2014-2015).
> - **The options.** (a) secp256k1, the curve of Ethereum accounts. (b) Curve25519: Ed25519 for signatures and X25519
>   for key agreement, a newer design with fast and simple implementations. (c) Certificates from an authority.
> - **The choice and the reason.** (a). One key serves discovery, the encrypted transport and the signed node record,
>   on the same curve as Ethereum accounts, with no authority. RLPx was built from the primitives that the clients
>   already had: secp256k1, Keccak-256 and AES (Chapter 9). Recoverable ECDSA also let discv4 packets omit the sender's
>   key. Option (c) contradicts permissionless membership (Chapter 1).
> - **If we had chosen differently.** With (b), every client would carry a second curve library, because it needs
>   secp256k1 for transactions anyway. Ed25519 has no key recovery, so a discv4-style packet would carry the 32-byte
>   key next to a 64-byte signature: 96 bytes instead of 65, or 31 more bytes per packet. The honest gains of (b):
>   Ed25519 is the identity key type that every libp2p implementation must support (libp2p peer-ID specification),
>   and its signatures are deterministic by design. Its per-signature secret number is derived from the key and the
>   message, so a bad random number generator cannot leak the private key (RFC 8032). The consensus layer could then have used libp2p unchanged; instead it reuses the secp256k1
>   discv5 key as its libp2p identity (Chapter 17). Against a quantum computer the two options are equally weak.
> - **Status.** Mainnet since the launch of Ethereum (2015) for devp2p, and the consensus-layer node identity since
>   the beacon chain launch (2020-12-01).

## 2.6 Signatures II: BLS, the signature that adds up

### 2.6.1 The problem: 24,600 votes in every slot

On 18 November 2026 there were 786,795 active validators. Each one votes once per epoch of 32 slots, so every slot
produces about 786,795 / 32 ≈ 24,600 signed votes (attestations). These votes must cross the network within seconds,
reach the next proposer, go into a block, and be checked by every node that follows the chain.

Try the obvious design: every validator signs its vote with ECDSA, and every node checks every vote.

```text
bytes of signatures per slot  = 24,600 × 65 B            ≈ 1.6 MB
CPU time per slot, per node   = 24,600 × 170 µs          ≈ 4.2 s
```

The 170 µs is the secp256k1 recovery time quoted in section 2.5; we use it as the order of magnitude of one ECDSA
check. So 1.6 MB of signatures enter every block, every 12 seconds, and every node spends about a third of a CPU core
only on checking them. The proposer must also receive all 24,600 votes in time. At the home node's 20 Mbit/s upload
(2.5 MB/s), relaying 1.6 MB of signatures to even one peer takes 0.64 s. It is not impossible, but it leaves no room
for one million validators, and it spends the slot's time budget on the least interesting bytes.

We want something better: a way to make many votes on the same message cost about as much as one. That is what BLS
signatures do.

### 2.6.2 BLS in one picture

**BLS signatures** (named after Boneh, Lynn and Shacham) live on the BLS12-381 curve, which has two groups of points.
Ethereum's variant puts public keys in the smaller group (48 bytes) and signatures in the larger group (96 bytes).
The consensus specification uses the IETF ciphersuite `BLS_SIG_BLS12381G2_XMD:SHA-256_SSWU_RO_POP_`: G2 says where the
signatures live, `SHA-256_SSWU_RO` says how a message is hashed to a curve point, and `POP` names the defence of
section 2.6.5.

- Private key: a number sk. Public key: pk = sk·g, where g is the generator of the small group.
- To sign message m: hash m to a point h = H(m) in the large group. The signature is σ = sk·h.
- To verify: check that σ and pk were made with the same sk, the first relative to h, the second relative to g.

The last step is the clever part. A verifier does not know sk and cannot compute it. BLS12-381 has a **pairing**: a
function e(P, Q) that takes one point from each group and has the property e(a·P, Q) = e(P, a·Q) for every number a.
So the check `e(g, σ) = e(pk, h)` holds exactly when σ = sk·h and pk = sk·g with the same sk. For this book you can
treat the pairing as a black box: **a test that sees whether two pairs of points were multiplied by the same secret,
without learning the secret.**

> **Example (an analogy with ordinary numbers).** Pretend points are whole numbers and "multiply by a secret" is
> ordinary multiplication. Let g = 3 and let the hashed message be h = 7.
>
> - Alice has sk_A = 5: pk_A = 15, and her signature on the message is σ_A = 35.
> - Bob has sk_B = 11: pk_B = 33, and σ_B = 77.
> - The check "σ times g equals pk times h": for Alice 35 × 3 = 105 and 15 × 7 = 105. It passes.
>
> Now add. σ_A + σ_B = 112 and pk_A + pk_B = 48. The check: 112 × 3 = 336 and 48 × 7 = 336. It passes too. The sum of
> the two signatures is a valid signature, under the sum of the two keys, on the same message.
>
> **Where the analogy stops.** With ordinary numbers anybody gets Alice's secret by dividing 15 by 3. On the curve
> that division is the discrete logarithm problem, which nobody can solve. The pairing is the special device that
> still lets the verifier compare "σ with g" against "pk with h" across the two groups.

### 2.6.3 Aggregation: add the signatures, check the sum once

The analogy shows the whole idea, and it holds on the real curve:

```text
σ_A + σ_B + σ_D   = (sk_A + sk_B + sk_D)·h      one 96-byte point
pk_A + pk_B + pk_D = (sk_A + sk_B + sk_D)·g     one 48-byte point
one pairing check on the two sums verifies all three signatures
```

**Aggregation** is the addition of signatures by different keys on the same message into one signature of the same
size. The result is an **aggregate signature**. It has three properties that a network designer should remember:

1. **The size does not grow.** An aggregate of 3 or of 30,000 signatures is 96 bytes.
2. **Anyone can aggregate, at any time, without the signers.** Adding points needs no secret and no interaction.
   Carol, a relay, can add Alice's and Bob's signatures as they pass through her node.
3. **The verifier must know who signed.** To build the summed public key, it needs the list of signers. Ethereum
   sends this list as a **bitfield**, one bit per member of a known committee (Chapter 21 calls it
   `aggregation_bits`).

> **Example.** In slot N a committee has four members: Alice, Bob, Carol and Dave, in this order. Alice, Bob and
> Dave vote for the same block, so they sign the same 128-byte `AttestationData`. Carol, who is the aggregator, adds
> the three 96-byte signatures into one and sets the bitfield `1101`. She publishes 128 bytes of data, 96 bytes of
> signature and a one-byte bitfield. A verifier reads the bitfield, looks up the three public keys in the validator
> registry, adds them (two point additions) and runs one pairing check. Three votes cost one check. Without
> aggregation the same votes need 3 × 96 = 288 bytes of signatures and three checks; the saving grows with the
> committee.

The specification names the two operations. `bls.Aggregate(signatures)` adds signatures.
`bls.FastAggregateVerify(pubkeys, message, signature)` checks an aggregate over one common message: it adds the keys
and runs one pairing check. There is also `bls.AggregateVerify(pubkeys, messages, signature)` for signers who signed
different messages; it needs one pairing per distinct message, so it is much slower. Attestations are designed so
that many validators sign exactly the same `AttestationData`, and the fast variant applies.

One limit matters for the network. Two aggregates can be added only if their signer sets do not overlap: a validator
counted twice cannot be expressed with one bit. Chapter 21 shows how this shapes aggregation on the wire.

### 2.6.4 Why one check is slow and many checks are cheap

A pairing is expensive. An estimate posted on ethresear.ch puts the check of an aggregate of 10,000 signatures at
"~1ms (essentially two pairings)" and the aggregation of 10,000 public keys at about 10 ms, which is about 1 µs per
point addition. These are estimates, not measurements, but they give the orders of magnitude. A single signature
needs the same two pairings as an aggregate, so one BLS check costs about 1 ms, several times the 170 µs of an ECDSA
recovery.

So BLS by itself makes things worse. Its value is entirely in aggregation. Table 2.4 compares the three designs for
one slot of votes, as they appear in a block. Since the Electra upgrade a block carries at most
`MAX_ATTESTATIONS_ELECTRA = 8` on-chain aggregates, and each covers all committees that voted for the same data.

Table 2.4 - One slot of votes (24,600 signatures) checked three ways; times are estimates from the figures above

| Design | Signature bytes per slot | Signer list | Checking time per slot |
|---|---|---|---|
| ECDSA, one signature per vote | 24,600 × 65 = 1,599,000 B | in the signatures | 24,600 × 0.17 ms ≈ 4.2 s |
| BLS, no aggregation | 24,600 × 96 = 2,361,600 B | in the votes | 24,600 × 1 ms ≈ 24.6 s |
| BLS, at most 8 aggregates | 8 × 96 = 768 B | 24,600 bits ≈ 3,075 B | 8 × 1 ms + 24,600 × 1 µs ≈ 33 ms |

The last row carries 24,600 votes in 768 + 3,075 = 3,843 bytes of signature and bitfield, about 600 times less than
BLS without aggregation (2,361,600 / 3,843 ≈ 615) and about 400 times less than ECDSA. The checking time falls by
roughly the same factor. Note where the bytes now are: the bitfield, one bit per voter, is four times larger than the
signatures.

The network pays a little more than the block, because aggregation happens in stages (Chapter 21). Votes first travel
singly on 64 subnets, about 384 per subnet. About 16 aggregators per committee publish about 1,024 aggregates per slot
on a global topic. Each aggregate needs three BLS checks (the aggregator's selection proof, its signature on the
message and the aggregate itself), so a node verifies about 3,000 BLS signatures per slot for the global topic, plus
one per single vote on the subnets it follows: about 770 for a node on two subnets. At about 1 ms each that is about
3.8 s of CPU time per 12-second slot. That is a real load, but it is a third of one core, it does not grow with the
number of validators in a committee, and no node needs to see all 24,600 single votes.

This is the property that carries today's consensus network. Committees, attestation subnets, randomly selected
aggregators, the global aggregate topic and the 8 aggregates per block all exist because addition is cheap, needs
no cooperation and keeps the result at 96 bytes. Remove that property and every one of these parts must be redesigned.
Part V does exactly that.

> **Design decision: BLS for consensus instead of ECDSA or Schnorr**
>
> - **The question.** Which signature scheme should validators use, when every validator signs a vote in every
>   epoch? Decided during the beacon chain design, 2018-2019.
> - **The options.** (a) ECDSA on secp256k1, as for accounts. (b) A Schnorr-type scheme such as Ed25519: 64-byte
>   signatures and fast verification. (c) BLS on BLS12-381, with slower checks but non-interactive aggregation.
> - **The choice and the reason.** (c). With aggregation, one vote per validator per epoch can give the fork choice
>   and finality the weight of the whole validator set, while a block carries a few hundred bytes of signatures per
>   slot instead of megabytes (Table 2.4). Aggregation needs no cooperation, so any node that sees votes can combine
>   them, which fits a gossip network of strangers.
> - **If we had chosen differently.** With (a), a block would carry about 1.6 MB of signatures per slot and every node
>   would spend about 4.2 s of CPU per slot on them, at today's validator count. (b) has the same order of costs: about
>   1.6 MB per slot with Ed25519's 64-byte signatures. Schnorr signatures can be combined into one fixed-size
>   multi-signature only by protocols in which the signers exchange messages before signing (MuSig2, for example,
>   needs two rounds; ePrint 2020/1261). A non-interactive "half-aggregation" of Schnorr and EdDSA signatures exists
>   (ePrint 2021/350), but it only halves the size, so the result still grows with every signer. No such design was
>   taken up for the beacon chain, and a slot leaves no time for rounds among thousands of strangers. The honest
>   advantages of (a) and (b): faster single checks, and no dependence on pairings, a younger and more fragile piece
>   of mathematics. On 3 December 2026 an EF researcher named exactly this pairing structure when he called
>   BLS12-381 "even more exposed" to a claimed, unpublished classical attack (Section 25.9.3). The beacon chain
>   could also have capped the validator set so that single signatures stayed affordable; Chapter 31 shows that the
>   post-quantum designs now move in that direction.
> - **Status.** Mainnet since the beacon chain genesis (2020-12-01). Its replacement is under debate (Chapters 27,
>   28 and 31). Chapter 21 shows how attestation traffic is built on this choice.

### 2.6.5 Rogue keys and the proof of possession

Aggregation has a trap. The verifier trusts the sum of public keys, and a public key is something that anybody can
publish. Mallory can choose her public key as a function of Alice's.

> **Example (rogue-key attack, in the number analogy).** g = 3, h = 7, Alice's public key is pk_A = 15. Mallory picks
> a secret x = 4 and publishes as her own key pk_M = x·g − pk_A = 12 − 15 = −3. She does not know a private key for
> −3 (on the real curve she could not compute one). Now she signs the message with x alone: σ = x·h = 28. She
> publishes σ with the bitfield "Alice and Mallory signed". The verifier adds the keys: 15 + (−3) = 12, and checks
> 28 × 3 = 84 against 12 × 7 = 84. The check passes. Alice never signed.

This is a **rogue-key attack**. On the beacon chain it would let Mallory fake votes from honest validators. The
defence is a **proof of possession**: before a key may take part in aggregation, its owner must sign a message with
it. Mallory cannot do that for pk_M, because she does not know the private key that belongs to it.

Ethereum asks for this proof once, at the deposit. The deposit carries a BLS signature by the new key over a
`DepositMessage(pubkey, withdrawal_credentials, amount)` with the domain `DOMAIN_DEPOSIT`. The deposit contract does
not check it; the beacon chain does, in `apply_deposit`, with the comment "Verify the deposit signature (proof of
possession)". A key whose proof fails never enters the validator registry, and only registry keys appear in
bitfields.

> **Design decision: a proof of possession at registration**
>
> - **The question.** How to stop rogue-key attacks on aggregated signatures? Fixed with the choice of BLS
>   ciphersuite for the beacon chain (2019-2020).
> - **The options.** (a) A proof of possession checked once, when a key is registered. (b) Make every signer sign a
>   different message, for example the message together with its own public key, so that keys cannot cancel out.
>   (c) No defence, and trust the registry.
> - **The choice and the reason.** (a), the `POP` ciphersuite. The proof costs one signature check per validator, once
>   in its lifetime, and keeps the fast same-message check for every vote afterwards.
> - **If we had chosen differently.** With (b), the signers of an attestation no longer share one message, so the fast
>   check is lost: verifying an aggregate needs one pairing per signer plus one. With about 0.5 ms per pairing (half of
>   the 1 ms estimate), an aggregate of 384 signers would cost up to about 385 × 0.5 ms ≈ 190 ms instead of about
>   1.4 ms. This is an upper estimate: implementations share part of the work between the pairings of one check,
>   but the cost still grows with every signer.
>   With (c), any validator could forge votes of others, as in the example. The honest cost of (a): every system that
>   accepts keys must remember to check the proof; a missing check is a silent, total break.
> - **Status.** Mainnet since genesis (2020-12-01). The proposed post-quantum key registry also asks for a proof of
>   possession, for a different reason: to catch broken key generation years before the keys are used (Chapter 41).

Two more properties of BLS appear later in the book. First, a BLS signature is **deterministic**: the same key and
message always give the same signature, because σ = sk·H(m) has no random part. The aggregator lottery uses this:
a validator signs the slot number, hashes the signature, and is an aggregator if the first 8 bytes of the hash, read
as a number, are divisible by a value derived from the committee size (the formula in section 2.2.2). Nobody
else can compute the result in advance, and everybody can check it afterwards (Chapter 21). Second, every BLS check
needs the signers' public keys, so the consensus layer keeps all of them in its state, 48 bytes per validator.

## 2.7 Private channels: key agreement, key derivation, authenticated encryption

### 2.7.1 The problem

The home node in Lisbon opens a TCP connection to the data-centre node in Frankfurt. They have never met. Mallory
controls a router between them: she can read, drop, change and insert packets. The two nodes want three things:
nobody else reads their traffic (**confidentiality**), nobody changes it without detection (**integrity**), and each
side knows which node it talks to (**authentication**). Chapter 6 discusses why a public chain wants this at all; here
we look at the tools.

The naive answer is to encrypt with a shared key. But the nodes have no shared key, and they cannot send one in clear
over a line that Mallory reads.

### 2.7.2 Key agreement: ECDH

**Elliptic-curve Diffie-Hellman (ECDH)** lets two parties agree on a secret over a public channel. Alice has a private
key a and public key A = a·G; Bob has b and B = b·G. They exchange A and B in clear. Then:

```text
Alice computes  a·B = a·(b·G) = (a·b)·G
Bob computes    b·A = b·(a·G) = (a·b)·G      the same point: the shared secret
Mallory sees A and B, but computing (a·b)·G from them is as hard as the ECDLP
```

In practice the shared secret is 32 bytes: the x coordinate of the shared point on secp256k1 (RLPx and discv5), or the
32-byte output of **X25519**, ECDH on Curve25519 with 32-byte public keys (libp2p's Noise handshake, TLS 1.3).

Two kinds of keys take part in handshakes:

- a **static key** is a node's long-term identity key, the one behind its node ID;
- an **ephemeral key** is generated for one connection and deleted afterwards.

A secret derived from ephemeral keys gives **forward secrecy**: if Mallory records a session today and steals the
node's static key next year, she still cannot decrypt the recording, because the ephemeral private keys no longer
exist. RLPx, Noise and TLS 1.3 all mix an ephemeral-ephemeral ECDH into their keys (Chapters 6, 9 and 17). discv5
does not: its handshake does one ECDH between the initiator's ephemeral key and the recipient's static key
(`discv5-theory.md`). So whoever later steals the recipient's static key can derive the session keys of recorded
discv5 handshakes (Chapter 8).

### 2.7.3 Who is on the other end? Binding keys to identities

ECDH with fresh keys alone authenticates nobody. Mallory can sit in the middle, run one ECDH with Lisbon and another
with Frankfurt, and relay between them, reading everything. A handshake must tie the exchanged keys to the identity
keys that the nodes expect. There are two ways, and Ethereum's handshakes use both:

1. **Sign the session key with the identity key.** In libp2p's Noise handshake, each node sends its identity public
   key and a signature by that key over its Noise static X25519 key (Chapter 17). Mallory cannot produce this
   signature without the identity private key.
2. **Include an ECDH with the expected static key.** If Alice already knows Bob's static public key (from his ENR),
   she can mix a·B_static into the secret. Only the real Bob can compute the same value. RLPx works this way: the
   initiator encrypts its first message to the recipient's static key, and signs, with its ephemeral key, a value
   derived from the ECDH of the two static keys; the recipient recovers the ephemeral key from that recoverable
   signature (Chapter 9). Noise also has DH steps between static and ephemeral keys for the same reason.

> **Common mistake.** "The channel is encrypted, so the peer is who it says." Encryption with an unauthenticated
> key agreement only proves that you talk privately with *somebody*. Authentication comes from a signature or a DH
> with a key that you obtained independently, usually from a signed node record.

**ECIES (Elliptic Curve Integrated Encryption Scheme)** packages method 2 for one message: the sender creates an
ephemeral key R, does ECDH between R and the recipient's static key, derives keys, encrypts and adds a MAC. The
recipient can decrypt with its static private key, and nobody else can. RLPx uses ECIES for its two handshake
messages, with an overhead of 65 + 16 + 32 = 113 bytes per message (ephemeral key, initialisation vector, MAC).
Chapter 9 takes it apart field by field.

### 2.7.4 Key derivation

A 32-byte shared secret is not yet a set of keys. A channel needs several: one key per direction, one for encryption
and one for the MAC, perhaps a fresh pair after some time. A **key derivation function (KDF)** turns one secret into
as many independent-looking keys as needed, usually by hashing the secret with different labels. RLPx derives its keys
with a chain of Keccak-256 calls (Chapter 9):

```text
shared-secret = keccak256(ephemeral-key ||
                          keccak256(nonce || initiator-nonce))
aes-secret    = keccak256(ephemeral-key || shared-secret)
mac-secret    = keccak256(ephemeral-key || aes-secret)
```

Here `ephemeral-key` is the ECDH result of the two ephemeral keys, and the two random nonces make the keys unique per
connection even if a node reused an ephemeral key. RLPx's ECIES uses a standard construction, the NIST SP 800-56
Concatenation KDF. Newer protocols use KDFs built on SHA-256. The principle is the same everywhere: never use the raw
ECDH output as a key, and never use one key for two purposes.

### 2.7.5 Encryption is not integrity

**AES** is a block cipher: with a 128-bit or 256-bit key it maps 16-byte blocks to 16-byte blocks. To encrypt a
stream, RLPx uses **CTR (counter) mode**: AES encrypts a counter 0, 1, 2, ... to produce a **keystream**, and the
ciphertext is the plaintext XOR the keystream. CTR mode is fast and adds no padding, but it has a property that every
network engineer must know.

> **Example (bit flipping).** A plaintext byte holds a message type, `0x01`. With keystream byte `0x5c` the ciphertext
> byte is `0x01 XOR 0x5c = 0x5d`. Mallory does not know the key, but she can flip bits: she changes `0x5d` to `0x5f`.
> Bob decrypts `0x5f XOR 0x5c = 0x03`. Mallory has changed the message type from 1 to 3 without breaking AES.

So encryption gives confidentiality, not integrity. Integrity needs a **message authentication code (MAC)**: a short
tag computed from the message and a secret key, such that nobody without the key can make a valid tag for a changed
message. RLPx's ECIES uses **HMAC-SHA-256** (32-byte tags); RLPx frames use a running Keccak-256 MAC with 16-byte tags
(Chapter 9). The receiver checks the tag before it uses a byte of the plaintext.

A second rule of CTR mode: never encrypt two messages with the same key and counter. The two ciphertexts XORed
together give the two plaintexts XORed together, and the keystream disappears.

Modern protocols combine both jobs in one primitive. **Authenticated encryption with associated data (AEAD)**
encrypts the payload, computes a tag over the payload and over unencrypted header fields (the **associated data**),
and refuses to decrypt if anything changed. Ethereum's newer protocols use two AEAD schemes:

- **AES-GCM** (AES in counter mode with a built-in MAC): discv5 uses AES-128-GCM with 16-byte keys and 12-byte
  nonces;
- **ChaCha20-Poly1305** (a stream cipher designed for fast software, with a 16-byte tag): libp2p's Noise handshake.

Table 2.5 - The channel cryptography of Ethereum's networks

| Protocol | Key agreement | Key derivation | Payload protection | Chapter |
|---|---|---|---|---|
| RLPx handshake (ECIES) | secp256k1 ECDH with the static key | NIST concatenation KDF | AES-128-CTR + HMAC-SHA-256 | 9 |
| RLPx frames | secp256k1 ECDH, ephemeral keys | Keccak-256 chain | AES-256-CTR + running Keccak-256 MAC | 9 |
| discv5 | secp256k1 ECDH, initiator's ephemeral key with recipient's static key | SHA-256 based | AES-128-GCM | 8 |
| libp2p Noise XX | X25519 | SHA-256 based | ChaCha20-Poly1305 | 17 |
| QUIC (TLS 1.3) | X25519, or hybrid X25519MLKEM768 | SHA-256 based | AEAD | 6, 17 |

As of November 2026 the RLPx cryptography has not changed since the Frontier launch in 2015. The two later versions
in the `rlpx.md` change log changed other things: EIP-8 (December 2015) changed only the handshake encoding, and
EIP-706 (2017) added Snappy compression.

## 2.8 Commitments: KZG in two pages

### 2.8.1 The problem: checking a piece of data you will never see whole

Since the Fulu upgrade (December 2025) a node no longer downloads all blob data (Chapter 23). A **blob** is 4,096
field elements of 32 bytes, 131,072 bytes. Each blob is extended with an error-correcting code to 8,192 elements and
cut into 128 **cells** of 64 elements (2,048 bytes). Cell i of every blob in a block forms **column** i. A node keeps
only a few columns and samples a few more. It must check two things about each cell it receives:

1. the cell belongs to the blob that the block refers to;
2. the cells together are a correct extension of the blob, so that any 64 of the 128 cells give back the whole blob.

The second check is the important one. If a block producer could publish an extension that does not decode, sampling
would succeed and the data would still be lost.

**Naive solution: a Merkle root over the 128 cells.** Check 1 works: a cell plus a proof of ⌈log₂ 128⌉ = 7 hashes,
224 bytes. Check 2 fails. A Merkle root commits to whatever bytes the producer put in the leaves, including garbage in
the extension. Every sampled cell would come with a valid proof, and nobody would notice the problem until somebody
tried to reconstruct the blob.

### 2.8.2 The polynomial view

The repair starts with a change of view. Any 4,096 values define exactly one polynomial p of degree below 4,096 that
takes those values at 4,096 fixed points. The blob *is* that polynomial. The extension is the value of the *same*
polynomial at 4,096 further points. Because a polynomial of degree below 4,096 is fixed by any 4,096 of its values, any
half of the 8,192 values, so any 64 of the 128 cells, gives back p and the whole blob. Chapter 5 introduces this
erasure code; here we need only one consequence: **a correct extension is one where every cell lies on one polynomial
of degree below 4,096.**

### 2.8.3 The tool

A **polynomial commitment** lets a prover commit to a polynomial with a short value and later prove the polynomial's
value at any point. The **KZG commitment** (after Kate, Zaverucha and Goldberg) does it on the BLS12-381 curve:

- **Commit.** From p, the prover computes C, one 48-byte curve point.
- **Open.** For a point z, the prover gives y = p(z) and a 48-byte **proof** π. One proof can also cover a set of
  points: a single 48-byte proof covers all 64 values of a cell.
- **Verify.** With a pairing check on C, z, y and π, anybody can verify that the committed polynomial takes value y
  at z. Nobody can produce a valid proof for a value that is not on p.

Both checks of section 2.8.1 now follow from one verification. A cell that verifies against C lies on the committed
polynomial, and so is part of a correct extension. Extension cells verify against the same commitment as the original
cells. A node that reconstructs missing cells can publish them, and every other node can check them without trusting
it.

Table 2.6 - KZG objects for one blob in PeerDAS (Fulu)

| Object | Size | Who makes it | Where it travels |
|---|---|---|---|
| blob | 131,072 B (4,096 × 32 B) | transaction sender | blob pool, then columns |
| extended blob | 262,144 B (128 cells × 2,048 B) | anyone, from the blob | columns on 128 subnets |
| KZG commitment | 48 B | transaction sender | transaction wrapper, block |
| cell proofs | 128 × 48 B = 6,144 B | transaction sender (EIP-7594) | transaction wrapper, columns |
| versioned hash | 32 B: `0x01 ‖ sha256(commitment)[1:]` | from the commitment | inside the execution-layer transaction |

The proofs add 6,144 / 262,144 ≈ 2.3 % to the extended data. Computing them is the expensive part, and checking them
is cheap. That asymmetry is why EIP-7594 makes the transaction sender compute all 128 cell proofs, instead of the block
producer, who "would have to repeat [this] for many blobs".

KZG has a price that Merkle trees do not have: a **trusted setup**. Committing and verifying need public parameters
that hide a secret number. If anybody knew that number, they could open a commitment to wrong values. Ethereum's
parameters came from a ceremony in which many participants each mixed in a secret, so the result is safe if at least
one participant destroyed theirs.

> **Design decision: KZG commitments for blobs instead of Merkle or hash-based proofs**
>
> - **The question.** How should the network commit to blob data so that nodes can check pieces of it? Decided for
>   EIP-4844 (Deneb, 2024) with sampling in mind, and kept for PeerDAS (EIP-7594, Fulu, 2025).
> - **The options.** (a) A Merkle root over cells, with fraud proofs for bad extensions. (b) A Merkle root plus a
>   hash-based proof of correct encoding (FRI- or STARK-type), with no trusted setup. (c) KZG polynomial commitments.
> - **The choice and the reason.** (c). A 48-byte commitment and a 48-byte proof per cell, and an extension that
>   verifies against the same commitment, so correct encoding is checked with every cell. Nodes that reconstruct can
>   republish cells that others verify without trust.
> - **If we had chosen differently.** With (a), each cell proof would be 224 bytes instead of 48, and a bad extension
>   would be found only when someone tried to rebuild the blob; the network would need a fraud-proof protocol with its
>   own timing assumptions. With (b), there would be no trusted setup and no elliptic curve, so the scheme would
>   survive a quantum computer. The cost is a larger proof and a heavy prover: the leanVM prover reports a 339.5 KiB
>   proof for the encoding of 32 blobs, proven in 0.693 s on an Apple M4 Max (22 December 2026). This is the road that
>   the post-quantum data-availability draft EIP-8479 takes, with a 224-byte Merkle path per cell (Chapter 40).
> - **Status.** KZG mainnet since Deneb (2024-03-13); cell proofs since Fulu (2025-12-03). EIP-8479 is a draft
>   (October 2026).

## 2.9 Security levels in bits

Every "nobody can" in this chapter means "nobody can at a reasonable cost". Cryptographers state the cost as a
**security level**: a scheme has n-bit security if the best publicly known attack needs about 2ⁿ basic operations.
Exponents are hard to feel, so do the arithmetic once.

```text
2^128 ≈ 3.4 × 10^38 operations
at 10^18 operations per second:   3.4 × 10^20 s
in years (3.15 × 10^7 s each):    ≈ 1.1 × 10^13 years

2^80  ≈ 1.2 × 10^24 operations
at 10^18 operations per second:   1.2 × 10^6 s ≈ 14 days
```

A machine that does 10¹⁸ operations per second would need about 10¹³ years for 2¹²⁸ operations, about a thousand
times the age of the universe. The same machine finishes 2⁸⁰ operations in two weeks. That is why 128 bits is the
standard target and 80 bits is considered breakable by a well-funded attacker.

Two practical rules follow from section 2.2. A hash with n output bits gives n-bit preimage resistance but only
n/2-bit collision resistance. And a key or digest that is truncated loses security accordingly.

> **Example.** An Ethereum address is the last 20 bytes (160 bits) of a Keccak-256 hash. Finding a preimage for a
> given address costs about 2¹⁶⁰ tries. Finding *any two* public keys with the same address, a collision, costs about
> 2⁸⁰ by the birthday bound: two weeks for the hypothetical machine above. The full 32-byte node ID of discv5 keeps
> 128-bit collision resistance.

Table 2.7 - Classical security levels of the primitives in this chapter (best publicly known attacks, November 2026)

| Primitive | Where | Classical security |
|---|---|---|
| ECDSA and ECDH on secp256k1 | accounts, devp2p, discv5, ENR | about 128 bits (questioned in December 2026, see below) |
| X25519, Ed25519 (Curve25519) | libp2p | about 128 bits (questioned in December 2026, see below) |
| BLS signatures, KZG (BLS12-381) | validators, blobs | about 128 bits (some estimates lower; questioned in December 2026) |
| Keccak-256, SHA-256 | everywhere | 256 bits preimage, 128 bits collision |
| AES-128 | RLPx handshake (ECIES), discv5 | 128 bits |
| AES-256, ChaCha20 (256-bit keys) | RLPx frames, Noise | 256 bits |

The table looks uniform: by the attacks published as of November 2026, almost everything sits at 128 bits. The curve
rows are now less certain than the others. On 3 December 2026 Justin Drake of the Ethereum Foundation wrote that
secp256k1 "can no longer be considered unconditionally safe", and that BLS12-381 and BN254 are "even more exposed".
He also wrote that "the attack runtime is not public". His figure of "~85 bits" for secp256k1 was, in his words, one
of his "speculative best guesses" (2^(256/3) ≈ 2^85.3, for an attack of cost 2^(n/3)). On 6 December the EF warned
that BN254, a curve of zk-SNARK verifiers rather than of the networks in this book, "should now be treated as
insecure, including against classical, non-quantum attackers". The cryptography engineer Filippo Valsorda read an
NSA advisory of early December as a hint that Curve25519 (X25519, Ed25519) is weaker too; that is his
interpretation, not the advisory's words. No attack is published and no key is known to be broken; Section 25.9.3
separates what these statements establish from what they do not. The hash and cipher rows are not in question.

The next section shows that a quantum computer does not lower these numbers evenly either. It removes some rows
entirely and halves others.

## 2.10 What changes in the post-quantum era

This section is a first look. Chapter 25 explains the algorithms and the timelines in full.

### 2.10.1 Two algorithms, two different effects

**Shor's algorithm**, run on a large fault-tolerant quantum computer, solves the discrete logarithm problem in any
group, including elliptic-curve groups, in polynomial time. From a public key it computes the private key. Every tool
in this chapter that rests on the ECDLP stops working: ECDSA, ECDH, ECIES, X25519, Ed25519, BLS and KZG. A
**cryptographically relevant quantum computer (CRQC)** is a machine able to do this for 256-bit curves.

**Grover's algorithm** speeds up unstructured search: a brute force of 2ⁿ steps becomes about 2ⁿ/² quantum steps,
and these steps must largely run one after another. Hash functions and symmetric ciphers are weakened, not broken. A
256-bit key or hash keeps about 128 bits against preimage search; AES-128 drops to about 64 bits.

Table 2.8 - What a quantum computer does to this chapter's tools

| Tool | Ethereum uses | Effect | Replacement in |
|---|---|---|---|
| ECDSA on secp256k1 | accounts, node IDs, ENR, discv4 | broken: keys recoverable from public keys | Chapters 38, 39 |
| ECDH, ECIES on secp256k1 | RLPx, discv5 handshakes | broken: recorded sessions decryptable, nodes impersonable | Chapter 38 |
| X25519 + identity signatures | libp2p Noise, TLS | broken unless a hybrid key exchange is used | Chapter 38 |
| BLS signatures | validators | broken, and with them aggregation | Chapters 26, 27 |
| KZG commitments | blobs, PeerDAS cells | broken: proofs of wrong cells become possible | Chapter 40 |
| Keccak-256, SHA-256, Merkle trees | everywhere | weakened (preimage about 2¹²⁸) | stay |
| AES-256, ChaCha20 | RLPx frames, Noise | weakened (about 128 bits) | stay |

The threats come in two shapes. **Harvest now, decrypt later** concerns confidentiality: Mallory records encrypted
handshakes today and decrypts them once a CRQC exists. **Forgery** concerns authenticity: forging a signature needs a
CRQC at the time of the attack, and past signatures stay valid. As of November 2026, consensus-layer QUIC connections
negotiate hybrid key exchange (X25519MLKEM768, classical X25519 combined with the post-quantum ML-KEM) when both
sides support it. A figure of "about 80 %" of the consensus-layer network was given orally on a core developers'
call (2026-11-12); it is an estimate, not a measurement. Noise over TCP and all of devp2p are still classical
(Chapter 38). The Ethereum Foundation's
post-quantum site states that "Most engineering roadmaps place cryptographic relevance in the early-to-mid 2030s".

A hybrid key exchange stays secure if either part holds, so neither half has to be the dependable one. That matters,
because in late 2026 both halves were questioned. The classical half met the December claims of section 2.9. For
ML-KEM's lattice problem, a quantum algorithm was published on 30 November 2026; it is not practical at the sizes in
use (Section 25.4.3). Anthropic and OpenAI said that their own findings "do not affect NIST's post-quantum
standards". The hybrid protects only the key exchange. The TLS certificate key (usually P-256) and the secp256k1
identity key that vouches for it are not hybrid (Chapters 17 and 38).

### 2.10.2 The sizes of what comes next

Replacing elliptic curves costs bytes. Table 2.9 compares the signature schemes that appear in Part V.

Table 2.9 - Signature sizes, classical and post-quantum (bytes)

| Scheme | Public key | Signature | Native aggregation | Status in Ethereum (December 2026) |
|---|---|---|---|---|
| ECDSA secp256k1 | 33 compressed | 65 (`r‖s‖v`) | no | mainnet |
| Ed25519 | 32 | 64 | no | libp2p identity option |
| BLS12-381 | 48 | 96; aggregate also 96 | yes | mainnet (validators) |
| ML-DSA-44 (FIPS 204, lattice) | 1,312 | 2,420 | no | precompile declined for Hegotá |
| Falcon-512 (lattice) | 897 (with the header byte) | 666 | no | research |
| SLH-DSA-128s (FIPS 205, hash-based) | 32 | 7,856 | no | research |
| leanSig, first generation (Poseidon1) | 52 | 2,536 | no, needs a proof | specified in leanSpec; early devnets (later devnets: an instance of about 1.2 KB) |
| leanXMSS (Keccak-256), for validators | 40 | 2,264 | no, needs a proof | specified, under audit; chosen for the validators of the Izar fork (Chapter 31) |
| leanSPHINCS (Keccak-256), for accounts | 40 | 6,772 | no, needs a proof | specified, under audit; in EIP-8141 (a draft), which is scheduled for the Hegotá fork (Chapter 39) |

The last two rows are the schemes that Ethereum develops for itself, and the rest of the book uses their sizes. A
validator can keep a record of which one-time keys it has used, so it gets the smaller signature of leanXMSS. A wallet
often cannot keep such a record safely, so accounts get leanSPHINCS, which needs none and is three times larger. Both
schemes are under audit, and their repositories warn that they "may change for security reasons". Chapter 26 explains
where the bytes come from (Section 26.8.4 for leanXMSS, Section 26.11.2 for leanSPHINCS).

**Why the values have 20 bytes and the keys 40.** Every hash value inside the two schemes is 20 bytes long, which is
160 bits. The width sets the security level: to forge a signature, an attacker must in effect find an input that
hashes to one given 20-byte value, and that is a preimage search (section 2.9). For one user both schemes claim 159
bits, with a proof in an idealised model of Keccak. The public key holds two such values, so it has 40 bytes. One is
a public parameter, which makes the hash function of every key different. The other is the root of the signer's Merkle
tree. A width of 16 bytes would give smaller signatures at about 128 bits, and the drafts used it until 7 December
2026. On 14 December the authors moved to 20 bytes. Vitalik Buterin gave the main reason that day: "the need to be
really sure about security for a long period of time". A locked contract or a hardware wallet cannot replace its
verifier later, so the scheme needs a margin against better attacks on hash functions. Section 26.9 discusses the
decision and its price.

Now feel the loss of aggregation with the slot from section 2.6. If each of the 24,600 votes of a slot carried a
2,264-byte leanXMSS signature and nothing could be added together:

```text
24,600 × 2,264 B = 55,694,400 B ≈ 55.7 MB of signatures per slot
compared with 3,843 B for 8 BLS aggregates and their bitfields (Table 2.4)
55,694,400 / 3,843 ≈ 14,500 times more
```

At the home node's upload of 2.5 MB/s, relaying 55.7 MB once takes about 22 s (55.7 / 2.5 ≈ 22.3), almost two whole
12-second slots.

> **Try it.** The experiment `experiments/hash-sigs/` builds hash-based signatures from SHA-256 and compares them with
> BLS. Run `python compare.py` in that folder (Python 3, standard library, about 2 s). Its table for 1,000 signers:
>
> ```text
> 4. Why hash-based signatures do not aggregate: 1000 signers
>                          what is sent / checked       bytes on the wire                                   verification                                       basis
> -----------------------------------------------  ----------------------  ---------------------------------------------  ------------------------------------------
>      1000 toy XMSS sigs (h=10, w=4, one signer)               2,468,000         0.43 s measured (Python; keygen 0.9 s)            every signature sent and checked
>           1000 leanSig gen-1 sigs, unaggregated               2,536,000          0.4-0.8 ms each in notes -> 0.4-0.8 s                 arithmetic: 1,000 x 2,536 B
>       1000 leanXMSS (22 Dec) sigs, unaggregated               2,264,000                          126 permutations each                 arithmetic: 1,000 x 2,264 B
>                       1000 BLS sigs, aggregated                     221  ~2 pairings + key additions (~1 ms, estimate)  96 B aggregate + 1-bit-per-signer bitfield
>             1000 leanSig gen-1, SNARK aggregate  229-231 KiB + bitfield       proving 2.44-9.93 s; verify n/a in notes               leanBench 2026-06 (notes s.5)
>    1,400 leanXMSS gen-2 (Nov), leanVM aggregate    203.6 KiB + bitfield                 proving 0.702 s; verify 5.4 ms         leanVM README f9182f4f (2026-11-23)
>  1,300 leanXMSS (7 Dec draft, replaced), leanVM    204.4 KiB + bitfield                 proving 0.382 s; verify 5.2 ms         leanVM README b813e679 (2026-12-07)
> 500 leanSPHINCS (7 Dec draft, replaced), leanVM    282.9 KiB + bitfield                 proving 0.723 s; verify 6.2 ms         leanVM README b813e679 (2026-12-07)
>       1,300 leanXMSS (22 Dec, 160 bits), leanVM    252.2 KiB + bitfield                 proving 0.746 s; verify 7.8 ms         leanVM README 652b0d5b (2026-12-22)
>      500 leanSPHINCS (22 Dec, 160 bits), leanVM    362.0 KiB + bitfield                 proving 1.238 s; verify 8.3 ms         leanVM README 652b0d5b (2026-12-22)
> ```
>
> The BLS line is 96 bytes of aggregate plus 125 bytes of bitfield (1,000 bits). One thousand unaggregated
> hash-based signatures are 10,000 to 11,000 times larger (2,264,000 / 221 ≈ 10,200 for leanXMSS). The last five
> lines quote leanVM benchmarks. The two marked 22 December 2026 are for the present schemes with 20-byte hash values;
> the three lines above them are for older drafts with 16-byte values. A proof shrinks the signatures a lot, but it
> stays far larger than one BLS aggregate.

### 2.10.3 A preview of hash-based signatures and proof-based aggregation

What replaces BLS for validators, in both post-quantum tracks of Part V, is a **hash-based signature**: a signature
whose security rests only on a hash function, the one primitive that a quantum computer merely weakens. The idea
starts with a one-time key: the signer reveals hash preimages chosen by the message, and the verifier hashes them
forward and compares with the public key. A Merkle tree (section 2.3) then joins 2³² one-time keys under one 20-byte
root, so one 40-byte public key can sign once per slot for centuries. The price is size and a strict rule. A leanXMSS
signature is 2,264 bytes, and one key position must never sign two different messages. Chapter 26 builds this scheme
from zero up to leanSig and leanXMSS.

Such signatures have no algebra: two of them cannot be added into one. The replacement for aggregation is a
**succinct proof**: a node proves "I have checked these signatures and they are valid" in one object that others
verify quickly. The leanVM prover reports 252.2 KiB for a proof over 1,300 leanXMSS signatures, made in 0.746 s and
verified in 7.804 ms on an Apple M4 Max (README of 22 December 2026). That proof (258,253 bytes) is about 2,700 times
larger than a 96-byte BLS aggregate (258,253 / 96 ≈ 2,690), but about 11 times smaller than the 1,300 signatures
themselves (1,300 × 2,264 = 2,943,200 bytes). It costs most of a second of proving on a fast machine instead of
microseconds of point additions. Chapter 27 explains these proofs, and Chapters 28 and 31 ask whether the attestation
pipeline can afford them within a slot.

## Summary

- A cryptographic hash gives every piece of data a 32-byte name that nobody can forge on purpose; Ethereum uses
  Keccak-256 on the execution layer and SHA-256 on the consensus layer, and Keccak-256 is not FIPS SHA3-256.
- A Merkle tree commits to n items with one root and proves membership with ⌈log₂ n⌉ hashes, so a message such as a
  blob sidecar can carry its own 544-byte evidence and be checked before the block arrives.
- ECDSA signatures on secp256k1 are recoverable: the 65-byte signature yields the signer's public key, which is why
  transactions have no sender field and discv4 packets carry no node ID.
- One secp256k1 key gives a node three names: a 64-byte raw key, a 33-byte compressed key in the ENR, and a 32-byte
  node ID `keccak256(x‖y)`; such IDs are cheap, so Sybil limits must come from elsewhere.
- BLS signatures can be added: the sum of signatures on one message verifies against the sum of the public keys with
  one pairing check, and the aggregate stays 96 bytes.
- A single BLS check (about 1 ms, estimate) is slower than an ECDSA check, but aggregation reduces one slot's 24,600
  votes to at most 8 aggregates of 96 bytes plus a bitfield, about 600 times less data than unaggregated BLS.
- Aggregation needs a proof of possession for every key, which Ethereum checks once, in the deposit, to stop
  rogue-key attacks.
- ECDH lets two strangers agree on a secret, a KDF turns it into keys, and authenticated encryption protects the
  traffic; authentication of the peer needs a signature or a DH with a key obtained independently.
- A KZG commitment is a 48-byte promise about a polynomial; because the blob extension lies on the same polynomial,
  each 48-byte cell proof checks both membership and correct encoding, at the price of a trusted setup.
- Shor's algorithm breaks every elliptic-curve tool in this chapter, including BLS aggregation and KZG; Grover's
  algorithm only weakens hashes and symmetric ciphers, which is why Part V rebuilds consensus on hash-based signatures
  and proofs of many signatures. Security levels describe the best publicly known attacks. In December 2026 claims
  of an unpublished classical attack put the curve rows of Table 2.7 in question; no attack is published and no key
  is known to be broken (Section 25.9.3).

## Check yourself

1. A peer answers your request for block hash H with a block whose Keccak-256 hash is not H. What can it have done,
   and what do you do?
2. Compute the size of a Merkle proof for one leaf in a tree of 2²⁰ leaves with 32-byte hashes. What does the
   verifier have to trust beforehand?
3. Why does a discv4 packet contain no node ID field, while an ENR contains the public key explicitly?
4. A client computes node IDs with a library function `sha3_256(x‖y)`. What goes wrong?
5. Committee 7 has 384 members, and 300 of them sign the same `AttestationData`. How many bytes of signature does the
   aggregate carry, and how many pairing checks does the verifier run? What about 300 ECDSA signatures?
6. Explain in your own words why BLS without aggregation would be worse for the beacon chain than ECDSA.
7. What breaks if the beacon chain skipped the deposit signature check?
8. Mallory records an RLPx session today. Which secrets must she obtain later to decrypt it, and how does forward
   secrecy change the answer?
9. Why can a Merkle root over the 128 cells of an extended blob not replace KZG in PeerDAS without extra machinery?
10. Which rows of Table 2.7 does a quantum computer remove entirely, and which does it only weaken?

### Answers

1. It sent different data: a wrong block, a corrupted one, or an attack. Because the name is the hash, you detect it
   by hashing, reject the block, and may lower the peer's score. You do not need to trust the peer at all.
2. 20 hashes × 32 bytes = 640 bytes. The verifier must already trust the root, for example because it is inside a
   signed block header.
3. discv4 signatures are recoverable, so the receiver computes the sender's public key (its node ID) from the
   65-byte signature. The ENR "v4" scheme uses a 64-byte signature without a recovery id and stores the 33-byte
   compressed key, so the record is self-describing.
4. Most `sha3_256` functions compute FIPS SHA3-256, whose padding differs from Ethereum's Keccak-256. Every node ID
   would be wrong, so Kademlia distances and ENR checks would fail against other clients.
5. 96 bytes of signature, plus a bitfield of 384 bits (49 bytes with the end marker in SSZ). The verifier adds 300
   public keys (299 additions) and runs one pairing check (two pairings). With ECDSA: 300 × 65 = 19,500 bytes and 300
   separate checks.
6. One BLS check costs about 1 ms (estimate), several times an ECDSA check of about 170 µs, and a BLS signature is
   96 bytes instead of 65. The only reason to use BLS is that many signatures on one message can be added and checked
   once.
7. Rogue-key attacks: a validator could register a key computed from other validators' keys and then produce
   aggregates that seem to contain their votes, without their private keys.
8. Without forward secrecy she would need only the static private keys. RLPx also mixes an ECDH of ephemeral keys and
   random nonces into its keys, so she must break that ephemeral ECDH, which needs the deleted ephemeral private keys
   or a quantum computer.
9. A Merkle root proves that a cell is a leaf of the committed tree, but not that the leaves lie on one polynomial.
   A producer could commit to a bad extension; sampling would succeed and reconstruction would fail. A hash-based
   design must add a proof of correct encoding (EIP-8479's approach) or fraud proofs.
10. Removed: everything on secp256k1, Curve25519 and BLS12-381 (ECDSA, ECDH, X25519, Ed25519, BLS, KZG). Weakened:
    Keccak-256 and SHA-256 (preimage about 2¹²⁸ quantum work), AES-128 (about 64 bits), AES-256 and ChaCha20 (about
    128 bits).

## Terms introduced

- **Aggregate signature** - one BLS signature that is the sum of several signatures by different keys on the same
  message, verified against the sum of their public keys.
- **Aggregation** - adding BLS signatures on the same message into one signature of the same size, without the
  signers' help.
- **AEAD (authenticated encryption with associated data)** - an encryption primitive that also authenticates the
  ciphertext and unencrypted header data, and refuses to decrypt changed input.
- **Authentication path (Merkle proof, branch)** - the sibling hashes from a leaf to the root of a Merkle tree.
- **Birthday bound** - the fact that collisions in an n-bit hash appear after about 2ⁿ/² tries.
- **Bitfield** - a list of bits, one per committee member, that says which members' signatures are inside an
  aggregate.
- **BLS signature** - a pairing-based signature on BLS12-381 with 48-byte public keys and 96-byte signatures in
  Ethereum, whose signatures on one message can be added.
- **Collision resistance** - nobody can find two different inputs with the same hash.
- **CRQC (cryptographically relevant quantum computer)** - a quantum computer able to run Shor's algorithm against
  256-bit elliptic curves.
- **CTR mode** - a way to use a block cipher as a stream cipher by encrypting a counter into a keystream.
- **Cryptographic hash function** - a function that maps any input to a fixed-size digest with preimage,
  second-preimage and collision resistance.
- **ECDH (elliptic-curve Diffie-Hellman)** - key agreement in which both sides compute the same secret point from
  their own private key and the other side's public key.
- **ECDLP (elliptic-curve discrete logarithm problem)** - recovering k from Q = k·G; the hard problem behind all of
  today's Ethereum public-key cryptography.
- **ECDSA (Elliptic Curve Digital Signature Algorithm)** - the signature scheme of Ethereum accounts and devp2p, on
  secp256k1.
- **ECIES (Elliptic Curve Integrated Encryption Scheme)** - public-key encryption built from an ephemeral ECDH with
  the recipient's static key, a KDF, a cipher and a MAC.
- **Ephemeral key** - a key pair created for one connection and deleted afterwards.
- **Ethereum Node Record (ENR)** - a signed record of at most 300 bytes with a node's identity key and addresses.
- **Forward secrecy** - the property that stealing a long-term key later does not decrypt sessions recorded earlier.
- **Grover's algorithm** - a quantum search algorithm that reduces a 2ⁿ brute force to about 2ⁿ/² steps.
- **Harvest now, decrypt later** - recording encrypted traffic today in order to decrypt it with a future quantum
  computer.
- **Key derivation function (KDF)** - a function that turns one shared secret into several independent keys.
- **KZG commitment** - a 48-byte pairing-based commitment to a polynomial, with 48-byte proofs of its values at
  chosen points.
- **MAC (message authentication code)** - a short tag, computed with a secret key, that detects changes to a message.
- **Merkle tree, Merkle root** - a tree of pairwise hashes over a list of items; its single top hash commits to all
  of them.
- **Pairing** - a map e(P, Q) on BLS12-381 with e(a·P, Q) = e(P, a·Q), used to check that two pairs of points share a
  secret factor.
- **Polynomial commitment** - a short commitment to a polynomial that allows proofs of its value at any point.
- **Preimage resistance** - nobody can find an input for a given hash.
- **Proof of possession** - a signature by a key over a message about that key, required before the key may take
  part in aggregation.
- **Public-key recovery** - computing the signer's public key from an ECDSA signature and the message.
- **Recoverable signature** - a 65-byte ECDSA signature `r‖s‖v` whose recovery id allows public-key recovery.
- **Rogue-key attack** - publishing a public key computed from other keys so that a forged aggregate seems to include
  their signatures.
- **Second-preimage resistance** - given one input, nobody can find another input with the same hash.
- **Security level** - n bits if the best publicly known attack needs about 2ⁿ operations.
- **Shor's algorithm** - a quantum algorithm that solves discrete logarithms and factoring in polynomial time.
- **Static key** - a node's long-term identity key pair.
- **Trusted setup** - public parameters generated with a secret that must be destroyed; KZG needs one.
- **X25519** - ECDH on Curve25519 with 32-byte keys.

## Sources and further reading

Specifications

- Consensus specification, BLS functions, deposits and the proof of possession:
  https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/beacon-chain.md (section "BLS signatures",
  `apply_deposit`). Read it for the ciphersuite name and the exact verification calls.
- RLPx specification: https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md. Node identity, ECIES, key derivation
  and the frame MAC.
- ENR specification: https://github.com/ethereum/network-specs/blob/master/discovery/enr.md and EIP-778,
  https://eips.ethereum.org/EIPS/eip-778. The "v4" identity scheme and its test vector.
- discv4: https://github.com/ethereum/network-specs/blob/master/discovery/discv4/discv4.md. The recoverable packet signature and Kademlia
  distance on hashed keys.
- discv5 rationale: https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-rationale.md. The cost of recovery per
  packet and the reasons for session encryption.
- EIP-4844: https://eips.ethereum.org/EIPS/eip-4844. Blobs, KZG commitments and versioned hashes.
- EIP-7594: https://eips.ethereum.org/EIPS/eip-7594. PeerDAS and sender-computed cell proofs.
- PeerDAS core: https://github.com/ethereum/consensus-specs/blob/master/specs/fulu/das-core.md. Cells,
  columns and the extended blob.
- KZG functions now live in https://github.com/ethereum/cryptography-specs (moved from consensus-specs in July 2026).
- EIP-8479 draft (post-quantum PeerDAS): https://github.com/ethereum/EIPs/pull/12604. Merkle commitments plus a proof
  of correct encoding.

Papers, forum posts and sites

- "Hash-Based Multi-Signatures for Post-Quantum Ethereum" (Drake, Khovratovich, Kudinov, Wagner):
  https://eprint.iacr.org/2025/055. The basis of leanSig, for Chapter 26.
- "Lattice-based signature aggregation" (ethresear.ch, 2025): https://ethresear.ch/t/22282. Source of the BLS
  aggregation estimates (about 10 ms to aggregate and about 1 ms to verify 10,000 signatures) in a reply.
- "Lattice or hash-based" (ethresear.ch, 2026): https://ethresear.ch/t/26003. NIST signature sizes compared.
- "Exploring the Design Space for a Post-Quantum Public Key Registry" (ethresear.ch, 2026):
  https://ethresear.ch/t/25040. Proof of possession for post-quantum keys; why hash functions are being reconsidered.
- leanXMSS and leanSPHINCS, specifications in Lean, sizes and security claims:
  https://github.com/ethereum/lean-xmss (commit `d0c79c5`) and https://github.com/ethereum/lean-sphincs (commit
  `c0a5af0`), both of 22 December 2026.
- "Why 160 bits should be Ethereum's long-term security level" (Vitalik Buterin, 14 December 2026):
  https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775. The argument for
  20-byte hash values.
- leanVM repository: https://github.com/leanEthereum/leanVM. The aggregation benchmarks of its README (22 December
  2026, commit `652b0d5b`).
- EF blog, "PQAI #1: One hash to rule them all" (24 November 2026): https://blog.ethereum.org/2026/11/24/pqai-1. The
  recommendation of Keccak-256.
- EF blog, "A security warning about the BN254 curve" (6 December 2026):
  https://blog.ethereum.org/2026/12/06/bn254-security-warning. Chapter 25, Section 25.9.3, lists the other sources of
  December 2026, including the post by Justin Drake quoted in section 2.9.
- Ethereum Foundation post-quantum site: https://pq.ethereum.org. Threat timeline and roadmap.
- IETF BLS signature draft, https://www.ietf.org/archive/id/draft-irtf-cfrg-bls-signature-05.txt: the basic,
  message-augmentation and proof-of-possession schemes against rogue-key attacks. RFC 8032,
  https://www.rfc-editor.org/rfc/rfc8032: Ed25519 and its deterministic signing. FIPS 202,
  https://csrc.nist.gov/pubs/fips/202/final: SHA-3 (August 2015).
- MuSig2, two-round Schnorr multi-signatures: https://eprint.iacr.org/2020/1261. Non-interactive half-aggregation
  of EdDSA and Schnorr signatures: https://eprint.iacr.org/2021/350.
- Experiment: `experiments/hash-sigs/` in this repository. Hash-based signatures from zero and the 1,000-signature
  comparison.

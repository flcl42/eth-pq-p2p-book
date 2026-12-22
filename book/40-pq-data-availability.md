# Chapter 40. Data availability after KZG

> **In one paragraph.** PeerDAS checks blob data with KZG commitments: 48 bytes per blob, 48 bytes per cell, and
> a cheap check that lets any node verify any cell it receives from any peer. A quantum computer breaks the
> elliptic-curve assumption under KZG and recovers the secret of its trusted setup, after which anyone can forge cell
> proofs. This chapter lists exactly what KZG gives the network, shows why a plain Merkle tree is not enough, and
> explains the replacement that is being designed: Merkle commitments plus a STARK that proves the encoding (LeanDA,
> draft EIP-8479). Then it follows the change through column sidecars, gossip validation, sampling, reconstruction
> and the blob pool, and explains why this part of the migration can be scheduled later than signatures.

**You need:** Chapter 23 (PeerDAS), Chapter 25 (why KZG breaks), Chapter 27 (leanVM and recursive proofs); Chapter 11
helps for the blob pool. **You will meet again:** Chapter 41 (the order of migration), Chapter 42 (the decision
catalogue), Chapter 43 (open problems).

## 40.1 A 48-byte promise

### 40.1.1 The problem in one slot

Take slot N. The replacement studied in this chapter is written against Gloas, the consensus half of the next fork
(ePBS, not yet on mainnet in November 2026), so we let a builder fill the slot. Alice, a builder, wins the slot with
a payload that carries 21 blobs, the current mainnet maximum. The home node in Lisbon does not download
those blobs. It downloads 8 of the 128 columns of the extended data and checks every cell it receives: 8 × 21 = 168
cells. For each cell it checks a 48-byte proof against a 48-byte commitment that the block names. If all 168 cells
arrive and verify, the node treats the data as available and lets its fork choice accept the block.

This check is the only thing that stands between the home node and a block whose data was never published. It is
also the only thing that lets the home node accept a cell from a peer it does not trust. Carol, who relays a column
to the home node, could be anybody. The home node does not need to trust her, because a cell with a wrong value
fails its proof.

Now give Mallory a cryptographically relevant quantum computer (CRQC) for one day. Chapter 25 explained what she does
with it: she runs Shor's algorithm once against the public parameters of KZG and recovers the secret of the trusted
setup. From then on she can forge cell proofs on an ordinary laptop. The question of this chapter is what Ethereum
puts in place of those 48-byte proofs, and what the replacement costs the network.

### 40.1.2 PeerDAS in half a page

Chapter 23 explains PeerDAS (Peer Data Availability Sampling, EIP-7594, on mainnet since Fulu on 2025-12-03) in full.
Here is what this chapter needs:

- A **blob** is 4,096 field elements of 32 bytes: 131,072 bytes (128 KiB). Each blob is extended with a rate-1/2
  Reed-Solomon code to 256 KiB, so that any half of the extended blob rebuilds all of it.
- The extended blob is cut into 128 **cells** of 2,048 bytes. Each cell has a 48-byte KZG **cell proof** against the
  blob's 48-byte **KZG commitment**.
- Put the extended blobs of a block under each other. **Column** *j* is cell *j* of every blob. There are 128
  columns. A column travels as one `DataColumnSidecar` on its own gossip topic `data_column_sidecar_{subnet_id}`.
- A full node custodies at least 4 columns (`CUSTODY_REQUIREMENT`) and samples at least 8 (`SAMPLES_PER_SLOT`) by
  joining their subnets. A node with validators attached custodies one column per 32 ETH of attached balance, at least 8;
  a node with 4,096 ETH or more custodies all 128 (a **supernode**).
- A node that holds 64 or more columns rebuilds the missing ones and publishes them again (**reconstruction**).
- The sender of a blob transaction computes all 128 cell proofs per blob before the transaction enters the
  execution-layer blob pool (EIP-7594). Consensus clients fetch blobs and proofs from their own execution client with
  `engine_getBlobs` and can build columns from them.
- Next steps that this chapter meets again: **cell-level dissemination** with gossipsub partial messages (EIP-8136),
  the **sparse blobpool** (EIP-8070, `eth/72`, in Last Call), and distributed row reconstruction (RowDAS, EIP-8371, Declined for Hegotá).

The security argument of PeerDAS (Chapter 23, section 23.3.5) is about the network, not about one node: an attacker
who withholds more than half of the columns may be able to fool about 1 % of 10,000 nodes, but not 2 % (the EIP-7594
bound is 1 at 1 % and 10^-20.04 at 2 %). Every
step of that argument assumes that a cell which passes its check is the true cell.

### 40.1.3 What KZG gives the network

KZG is a polynomial commitment. The blob is read as a polynomial *p* of degree below 4,096; the commitment commits to
*p* itself. The extension cells are values of the same *p* at more points. This one fact produces five properties
that the network uses every slot.

Table 40.1 - What KZG gives PeerDAS today, and what a CRQC does to each property

| Property | Today | Who relies on it | After a CRQC |
|---|---|---|---|
| Small commitment | 48 bytes per blob, in the block (the bid in Gloas) | every sidecar check, the versioned hash in the transaction | size unchanged, but binding is gone |
| Small proof per cell | 48 bytes per cell, 2.3 % of a 2,048-byte cell | column sidecars, pool messages, `getBlobs` | anyone who knows the setup secret can forge one |
| A cell can be checked alone | one cell, or a batch of cells, against the commitment; column gossip verification p95 of 8.8-13.1 ms (Chapter 23) | gossip validation, sampling, accepting cells from untrusted relays | forged cells pass |
| The extension is correct by construction | the extension cells are values of the committed polynomial, so they verify like data cells | reconstruction: rebuilt cells verify against the original commitment (**repairability**) | a forger's "commitment" need not belong to any one polynomial |
| Proofs off the critical path | the sender computes 128 proofs per blob (FK20 method) before the slot | the builder, who only cuts cells | still true, but worthless |

The last row needs one more sentence. Computing cell proofs is expensive and verifying them is cheap, so EIP-7594
moved the computation to the transaction sender. The builder of a 21-blob block does not compute 21 × 128 = 2,688
proofs in the most time-critical seconds of the slot. Any replacement must say who does the expensive work, and when.

### 40.1.4 What the quantum computer takes away

KZG's security has two quantum problems (Chapter 25, section 25.6.3). First, the binding of a commitment rests on
the discrete-logarithm problem on the BLS12-381 curve, which Shor's algorithm solves. Second, KZG uses a **structured
reference string (SRS)**: public parameters produced by a trusted-setup ceremony, whose secret is a discrete
logarithm of published points. One run of Shor recovers that secret. After that, forging needs no quantum computer at
all. The quantum-resource whitepaper discussed in Chapter 25 calls this an **on-setup attack** and names Ethereum's data availability sampling as
its main blockchain example.

What can Mallory do with the secret? Two things, and both are network attacks.

**As a relay.** Alice is honest and publishes correct columns. Mallory runs nodes on many subnets. For some cells she
replaces the correct value with garbage and attaches a forged proof that verifies against Alice's honest commitment.
Gossip validation passes. The anti-equivocation rule keeps the first valid sidecar for each column of a block (keyed
by `(slot, proposer_index, index)` in Fulu, by `(beacon_block_root, index)` in Gloas), so whichever copy arrives
first wins. Nodes that rebuild from poisoned columns get wrong data and publish
wrong cells with correct-looking proofs. Today any node can relay columns *because* no node has to be trusted. With
forged proofs every relay must be trusted, which a permissionless network cannot do.

**As a builder.** Mallory wins a slot. She publishes commitments that she can open to any value. She answers every
sampling query with some cell and a valid proof. Every node's sampling succeeds, so every node accepts the block. But
there is no blob behind the commitments: two nodes that rebuild from two different sets of 64 columns get two
different "blobs", and the cells in the other columns do not match either of them. A rollup that needs the data
cannot find out what it was. This is what Chapter 25 means by "fake availability".

> **Common mistake.** "A forged availability proof steals funds." It does not, directly. It lets a block be accepted
> whose data nobody can obtain, or obtain consistently. That can stall the rollups that need the data and break
> the chain-wide guarantee that Table 23.1 quantifies. The damage is real, but it is a different kind of damage from
> a forged validator signature, and section 40.6 shows that this difference changes the timetable.

## 40.2 The naive replacement: a Merkle root per blob

### 40.2.1 Merkle trees are already post-quantum

The obvious repair is to commit to each blob with a hash. Build a binary **Merkle tree** whose 128 leaves are the
hashes of the 128 cells of the extended blob. The tree has depth 7, because 2^7 = 128. Its root is the commitment. To
prove that a cell belongs to the blob, send the cell with its **authentication path** (also called a Merkle path):
the 7 sibling hashes on the way from the leaf to the root. The receiver hashes the cell, combines the result with
the siblings one level at a time, and compares the result with the root.

```mermaid
flowchart TD
    R(["root<br/>the commitment, 32 B"])
    R --> A["h(0..63)"]
    R --> B["h(64..127)<br/>sibling 7"]:::path
    A --> C["h(0..31)"]
    A --> D["h(32..63)<br/>sibling 6"]:::path
    C -.-> E["...<br/>3 levels not shown,<br/>with siblings 3 to 5"]
    E -.-> F["h(4,5)"]
    E -.-> G["h(6,7)<br/>sibling 2"]:::path
    F --> H["h(c4)<br/>sibling 1"]:::path
    F --> K["h(c5)"]
    K --> L["cell 5<br/>2,048 B"]:::shown
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

The picture shows the way from cell 5 (thick border) up to the root; the dotted links skip the levels in between.
The nodes with a dashed border are the siblings, numbered from the bottom. The authentication path of cell 5 is
7 sibling hashes × 32 B = 224 B.

With 32-byte hashes, a path is 7 × 32 = 224 bytes, against 48 bytes for a KZG cell proof: 224 / 48 ≈ 4.7 times
larger. Security rests only on the hash function. Hash functions lose part of their security margin to Grover's
algorithm but are not broken by Shor's (Chapter 25), and there is no trusted setup, so there is nothing to steal
once. A cell can still be checked alone, with eight hash calls: one for the cell and seven for the path.

### 40.2.2 Why the naive replacement fails

A Merkle root binds the producer to 128 byte strings. It says nothing about the *relation* between them. KZG commits
to a polynomial, so the 64 extension cells are forced to be the extension of the 64 data cells. A Merkle root commits
to any 128 cells the producer likes.

Follow Mallory as a builder again, now with Merkle roots. She builds the extended blob, keeps the 64 data cells
correct, and replaces the 64 extension cells with random bytes. She computes the Merkle tree of this mixture and
publishes its root. Every cell she sends verifies against the root, because the root was computed from exactly these
cells. Then:

1. Bob samples 8 columns. All his cells verify. He accepts.
2. Carol holds 64 columns: 40 data columns and 24 extension columns. She runs the Reed-Solomon decoder. Because 24 of
   her inputs are garbage, the decoder returns a "blob" that is not the real data.
3. Carol computes the missing columns of that wrong blob and publishes them with fresh Merkle paths. Their hashes do
   not match the leaves of Mallory's tree, so every honest receiver rejects them.
4. Dave holds a different set of 64 columns and rebuilds a different "blob".

The network now disagrees about what the data is, and reconstruction, the step that makes the PeerDAS guarantee work
for the whole network, produces cells that nobody can verify. The property that was lost is **repairability**: the
guarantee that cells rebuilt by any honest node verify against the original commitment, even when the commitment was
produced by an attacker. The LeanDA authors say that KZG achieves it and that it is "implicitly assumed throughout the
protocol" (ethresear.ch topic 25642).

So the replacement needs a second ingredient: something that convinces every node that the 128 committed cells of
each blob form a valid Reed-Solomon code word. With KZG this came for free from the algebra. With hashes it must be
proved.

### 40.2.3 Three ways out

The research notes record three directions.

- **Hash-based schemes built for data availability**, such as FRIDA (ePrint 2024/248, based on the FRI proximity
  test) and ZODA. The LeanDA authors set both aside "because they do not satisfy a crucial property called
  *repairability*". Without it, "one would have to significantly adapt the surrounding protocol" (topic 25642).
- **Encode and prove.** Keep the Merkle commitment and add a succinct proof that the committed object is a valid code
  word. This is the construction of section 7 of "Foundations of Data Availability Sampling" (ePrint 2023/1079), which
  already comes with a pen-and-paper security proof.
- **Other codes or other layouts** (two-dimensional codes, row-based schemes). They are research topics for PeerDAS in
  general (Chapter 23) and none of them has a post-quantum proposal of its own in the sources.

> **Design decision: encode and prove instead of FRIDA, ZODA or plain Merkle roots**
>
> - **The question.** Which hash-based commitment replaces KZG in PeerDAS? Answered in 2026 by the authors
>   of LeanDA (topic 25642) and of EIP-8479 (created 2026-10-26).
> - **The options.** (a) Plain Merkle roots per blob. (b) FRIDA or ZODA, which test code-word structure with
>   hash-based techniques but lack repairability. (c) Merkle roots plus a STARK proof that every blob is a valid
>   Reed-Solomon code word and that the roots were computed from it ("encode + prove").
> - **The choice and the reason.** (c). The LeanDA authors (Meng, Wagner, Kadianakis, Risitano) keep repairability,
>   so that "reconstructed symbols can be reinserted into the network and verify with respect to the (potentially
>   maliciously generated) commitment". EIP-8479 adopts the construction and states that it "does not change column
>   custody assignments, sampling, subnet allocation, or recovery thresholds".
> - **If we had chosen differently.** With (a), section 40.2.2 shows the failure: one malicious builder makes honest
>   reconstructors disagree, at no cost beyond one slot. With (b), the surrounding protocol would need new rules for
>   rebuilt cells, for example accepting them only from trusted parties or adding a dispute step; the authors give no
>   numbers, but every PeerDAS mechanism that re-publishes cells (reconstruction, distributed publishing from the
>   pool, partial messages) would have to change. In its favour, (b) would avoid a heavy prover: FRIDA and ZODA do
>   not run a general-purpose proof system over the whole blob.
> - **Status.** Proposed (LeanDA, benchmarked prototype, 2026); Specified as draft EIP-8479 (open pull request,
>   November 2026).

## 40.3 LeanDA: encode, commit, prove

### 40.3.1 The construction

**LeanDA** is the encode-and-prove design described by Long Meng, Benedikt Wagner, George Kadianakis and Francesco
Risitano in "LeanDA: Design and Benchmark" (ethresear.ch topic 25642, 2026). The name follows the "lean" family of
post-quantum components (leanXMSS, leanVM). The design arranges data exactly as PeerDAS does and changes only the
cryptography:

1. **Encode.** Each blob is one row. The builder extends every row with a rate-1/2 Reed-Solomon code, as today.
2. **Commit.** It cuts every extended row into cells and hashes each cell. In the prototype, the digests of the data
   cells of a row are hashed into a row digest, the row digests go into one Merkle tree, the cell digests of each
   column go into a column tree, the column roots go into another tree, and one hash of the two roots is the
   commitment for the whole block.
3. **Prove.** It runs a proof in **leanVM**, the minimal zero-knowledge virtual machine of Chapter 27, for the
   statement: "I know cells such that (a) the published commitment is the hash structure of these cells, and (b)
   every row is a valid Reed-Solomon code word."
4. **Sample.** A node downloads the commitment and the proof once, verifies the proof, then samples columns. Each
   sampled cell comes with a Merkle path and is checked alone against the commitment.

The proof is a **STARK**: a transparent proof system (no trusted setup) built from hash functions, so its security
does not rest on elliptic curves. In leanVM, most of a proof's bytes are Merkle openings of the WHIR polynomial
commitment scheme (Chapter 27, section 27.3.2). The prototype uses the Poseidon hash and the Reed-Solomon code over
the degree-5 (quintic) extension of the KoalaBear field, the field in which leanVM worked at that time. Since
September 2026 leanVM uses binary fields (Chapter 27).

### 40.3.2 The cheap membership check

Proving "this row is a Reed-Solomon code word" naively means re-encoding the row inside the proof. That is an FFT of
thousands of field elements per row, executed in the virtual machine, which is slow. LeanDA uses a cheaper test.

For a code of rate 1/2, split the code word of a row into its values at even and odd positions and read each half as
a polynomial, *A*(x) and *B*(x). The row is a valid code word exactly when the identity A(p) = B(p/ω) holds for all
points *p*, where ω is the root of unity that defines the evaluation points. Checking it at one random point is
enough with high probability: if the row is not a code word, A(x) − B(x/ω) is a nonzero polynomial of degree at most
k − 1, which vanishes at a random point with probability at most (k − 1) / |F|. Across *n* rows, a union bound gives
n(k − 1) / |F|. Inside the proof, the check is one inner product of the row with a public vector *L* computed from
*p*.

> **Example.** The KoalaBear prime is close to 2^31, so its degree-5 extension has about 2^155 elements. A profile
> with n = 14 rows and k = 16,384 = 2^14 symbols per row passes a bad row with probability at most
> 14 × 2^14 / 2^155 ≈ 2^3.8 × 2^14 / 2^155 ≈ 2^-137.

The random point must not be known to the producer before it commits, or it could build a non-code-word that happens
to pass at that point. So *p* is derived by hashing the commitment (the **Fiat-Shamir transform**): the producer must
fix every cell before it learns where it will be tested. Two cautions come with this shortcut.

- The test is probabilistic and the producer can **grind**: try many commitments until one yields a lucky point. The
  EIP-8479 security section says that "the analysis must account for adaptive grinding over complete blob
  commitment lists and the resulting classical and quantum oracle-query loss". The bound above is per try.
- The proof does not check full code membership, so the usual pen-and-paper proof of encode-and-prove does not apply
  directly. Wagner published a machine-checked proof in the Lean proof assistant ("Formally Verified Security for
  PQ-DAS", topic 25746, 2026-08-18, code at `b-wagn/fv-pq-da`) that this optimised scheme is **position-binding**
  (a commitment opens to one value per position) and **code-binding** (a commitment opens only to code words). The
  author warns that it proves statements about an abstract scheme, "does not prove security of any production
  implementation", and leaves the final step from these properties to DAS security unformalised.

The proved bound is also loose, as Wagner explained on 24 November 2026 (ethresear.ch topic 26285). It has the form

```text
Pr[break code-binding] ≤ ε_ks + ε_pb + √((Q + 2) · (ε_pb' + δ + 1/|L|))
```

where Q is the number of hash queries the attacker makes, the ε terms are the advantages against the SNARK and the
vector commitment, and δ and 1/|L| belong to the **code checker**, the random-point membership test above. For a
hash with 128-bit security, ε_pb' is about (Q / 2^128)^2, so the square-root term is about Q · √Q / 2^128. The term
reaches 1, and the bound says nothing, at about Q = 2^85.3 rather than 2^128 (our check: Q^1.5 = 2^128 gives
Q = 2^85.3). The loss comes from the proof technique: the SNARK's witness is extracted only after the Fiat-Shamir
challenge is fixed, so the proof must run the attacker twice ("rewinding"). A reply in topic 25746 showed that the
loose bound "is somewhat necessary for this scheme, as long as one only assumes position-binding".

Wagner's variant repairs the order. The producer first makes a second proof π₀ that only shows it knows the cells
behind the commitment, and hashes it into the challenge: L = H(com, π₀). The main proof π then shows that the cells
pass the check at L, and the commitment becomes (com, π₀, π). The new bound, proved in Lean on the branch
`tighterscheme` of `b-wagn/fv-pq-da`, has no square root:

```text
Pr[break code-binding] ≤ ε_ks,0 + ε_ks + ε_pb + ε_pb' + (Q + 1) · δ
```

Q now multiplies only δ, which a larger extension field for the challenge can make small enough. "With 128 bit
secure vector commitments, code checkers and SNARKs, we may get close to 128 bits of security for code-binding."
The proof keeps the old limits: classical random-oracle model only, abstract building blocks, no quantum bound, and
no formal step from the commitment to full DAS security. The price is a second SNARK per commitment.

> **Design decision: one SNARK or two for the LeanDA commitment**
>
> - **The question.** Should the LeanDA commitment keep its single proof, whose proved security ends near 2^85 hash
>   queries, or add a second proof for a bound close to 128 bits? Raised by Benedikt Wagner on 24 November 2026
>   (ethresear.ch 26285).
> - **The options.** (a) The one-SNARK scheme of LeanDA and the EIP-8479 draft. (b) The two-SNARK variant, with π₀
>   hashed into the challenge. (c) The "naive scheme" that proves exact Reed-Solomon membership without a random
>   check, so without Fiat-Shamir.
> - **The choice and the reason.** Not made. Wagner: "Whether one wants to consider this scheme as a replacement
>   for the original scheme depends on how big the efficiency impact would be."
> - **If we had chosen differently.** With (b), the number of hash queries at which the proved bound says nothing
>   moves from about 2^85.3 to close to 2^128 (with 128-bit building blocks, as Wagner states), but every commitment
>   needs two SNARKs, so the prover's seconds of Section 40.3.3 grow; the post gives no measurement of by how much.
>   With (c), there is no square-root loss either, but the author calls it "less efficient than the main proposal".
>   Keeping (a) costs nothing today, and no attack near 2^85.3 queries is published: the figure is a limit of the
>   proof (our reading), although the reply in topic 25746 shows that this proof cannot do better from
>   position-binding alone.
> - **Status.** Proposed (a forum post with a Lean proof, 2026-11-24). No source records that EIP-8479 adopted it
>   by 7 December 2026.

### 40.3.3 What it costs

The LeanDA post and its supplementary tables report end-to-end runs on a desktop with an Intel Core i9-14900 (16
cores, 32 threads), averaged over 100 runs. A "1x" row holds 155 KiB of payload in the extension-field encoding
(2,170 KiB over 14 rows), a "2x" row 310 KiB and a "4x" row 620 KiB. Table 40.2 shows the profiles that matter for
the network.

Table 40.2 - LeanDA prototype benchmarks (i9-14900; WHIR rate 1/2 unless noted; `Supplementary.md` of the prototype
repository, linked from topic 25642; prototype numbers, not EIP-8479 numbers)

| Profile (prototype name) | Rows | Payload | Proof size | LeanVM proving time | Proof verification |
|---|---|---|---|---|---|
| 2x, 1 row (`b2-c32-r1-w1`) | 1 | 310 KiB | 277.36 KB | 0.667 s | 29 ms |
| 2x, 6 rows (`b2-c32-r6-w1`) | 6 | 1,860 KiB | 325.06 KB | 2.286 s | 37 ms |
| 2x, 14 rows (`b2-c32-r14-w1`, row-count sweep) | 14 | 4,340 KiB | 367.91 KB | 4.892 s | 39 ms |
| 2x, 14 rows, WHIR rate 1/4 (`b2-c32-r14-w2`) | 14 | 4,340 KiB | 243.73 KB | 7.138 s | 29 ms |
| 4x, 14 rows (`b4-c64-r14-w1`, blob-size sweep) | 14 | 8,680 KiB | 388.76 KB | 9.566 s | 45 ms |
| 2x, 32 rows (`b2-c32-r32-w1`) | 32 | 9,920 KiB | 350.37 KB | 21.419 s | 58 ms |
| 2x, 15 rows, with a leanVM precompile for DAS (`blob-ext-2x-15`) | 15 | 4,650 KiB | 399.74 KB | 4.246 s | 41 ms |

The same profile gives different times in different sweeps, because each sweep is a separate set of 100 runs. The
profile `b2-c32-r14-w1` took 4.808 s in the blob-size sweep, 5.128 s in the cell-size sweep, 4.892 s in the
row-count sweep and 5.498 s in the WHIR-rate sweep. So the WHIR rate 1/4 row (7.138 s) should be compared with
5.498 s, not with 4.892 s. Runs of one profile differ by up to about 14 % in these tables, so smaller differences
between profiles from different sweeps do not mean much.

Four facts follow from the table.

1. **The proof is a few hundred kilobytes and almost flat.** From 1 row to 32 rows the payload grows 32 times and
   the proof grows from 277 KB to at most 400 KB. This is the same behaviour as the aggregation proofs of Chapter 27,
   for the same reason: the bytes are mostly WHIR openings, whose number grows only slowly with the statement.
2. **Proving time grows with the data.** The best profiles prove about 0.9 MiB of payload per second ("roughly 0.9
   MiB/s across the strongest measured profiles"; the best single value is 907.38 KiB/s for `b4-c64-r14-w1`). This
   rate counts only the LeanVM proof. The authors' "full DAS throughput", which adds encoding, commitment, openings,
   verification and modelled transfer at 50 Mbit/s, is lower: at best 620.61 KiB/s. A server CPU (AMD EPYC 9V74) had
   about 30 % higher proving throughput (1,183.20 KiB/s for the same profile). The bottleneck is "Poseidon calls for
   cell/row/column commitments and extension-field operations for RS membership".
3. **Verification is cheap.** 29-58 ms per proof on the desktop, whatever the payload.
4. **There are cliffs.** Row counts that reach a power of two pay for padding inside the proof system: 32 rows took
   21.4 s against 12.1 s for 30 rows. The authors find that "row counts around n=12 to n=14 avoid the large
   proving-time cliffs".

Now do the arithmetic for mainnet. Twenty-one blobs of 128 KiB are 21 × 128 = 2,688 KiB of payload. At the best
measured rate of 907 KiB/s, proving takes 2,688 / 907 ≈ 3.0 s on the 16-core desktop; at the server's 1,183 KiB/s,
about 2.3 s. With the full pipeline rate of 620.61 KiB/s it is 2,688 / 620.61 ≈ 4.3 s. (The prototype's payload is
measured in its extension-field encoding, so this is an order of magnitude, not a precise conversion.) For
comparison, the Gloas mainnet config gives the builder until 6 s into the slot to reveal the payload
(`PAYLOAD_DUE_BPS = 5000`) and the payload-timeliness committee until 9 s to vote (`PAYLOAD_ATTESTATION_DUE_BPS =
7500`). Three or four seconds of a desktop machine inside that window would be a large new item in the time budget,
and it would grow linearly with the blob count. Section 40.4.2 shows how the draft EIP avoids putting it there.

The benchmarks are not the cost of EIP-8479. They use Poseidon instead of Keccak-256, a block-wide commitment
instead of one tree per blob, and 256 to 4,096 cells per row instead of 128. They are the most detailed published
sweep of the construction, and they are a prototype's numbers.

A second and much faster measurement comes from leanVM itself, which has its own LeanDA circuit. Its construction uses
Keccak-256 and fixes the geometry of today's blobs: 128 KiB of payload per row, 128 cells of 2 KiB, 1 to 32 blobs per
commitment, the matrix always padded to 32 rows (leanVM specification, section "Data availability: LeanDA"). Each row
has its own Merkle tree, and a tree over the 32 row roots gives the commitment, so a sampled cell needs 7 + 5 = 12
sibling hashes. Commitment and membership test differ from the LeanDA prototype's. The leanVM README benchmarks one
commitment over 32 blobs (4 MiB of payload, WHIR rate 1/2) on an M4 Max laptop with 12 performance cores, CPU only. In
the README of 22 December 2026 the proof has 339.5 KiB, proving takes 0.693 s (46.192 blobs/s, 5.774 MiB/s), and
verification 8.24 ms. The run was faster before: 0.56 s and 288.6 KiB at commit `b813e679` (6 December), 0.643 s and
289.8 KiB at commit `fa4b4393` (18 November). The main reason is a change of 13 December. leanVM moved from a 128-bit
to a 192-bit field in order to reach 128-bit soundness, so each field element in the proof became longer and each
multiplication more expensive.

At 5.774 MiB/s, 21 blobs of 128 KiB (2.625 MiB) would take about 2.625 / 5.774 ≈ 0.45 s. Because the matrix is always
padded to 32 rows, the measured 0.693 s for 32 blobs is the safer estimate (our arithmetic; the README reports no run
with 21 blobs). That is about four times less than the prototype's 3.0 s, on a different machine and with a different
construction, and still not the per-transaction proofs of EIP-8479.

### 40.3.4 From the prototype to the draft

**EIP-8479**, "Post-Quantum PeerDAS and Variable-Size Blobs" (authors Francesco Risitano, Thomas Coratger, Tom
Wambsgans, Benedikt Wagner; created 2026-10-26; status Draft, opened as EIPs pull request #12604), turns LeanDA into
a protocol change. Table 40.3 lists how it differs from the prototype.

Table 40.3 - The LeanDA prototype and the EIP-8479 draft

| | LeanDA prototype (topic 25642) | EIP-8479 draft |
|---|---|---|
| Hash | Poseidon | Keccak-256 |
| Commitment | one root per block, `H(root_row, root_col)` | one `BlobCommitment` per blob: Merkle root of its 128 cells plus byte length |
| Cells per row | 256 to 4,096 in the sweeps | 128, as in PeerDAS today |
| Path of one sampled cell | to the block root through a column root | 7 sibling hashes to the blob's root |
| Who proves | the builder, for the whole block | "a proof producer", per transaction, folded into the block's recursive STARK (EIP-8288) |
| Who verifies the proof | every sampling node | the execution layer, as part of the block's recursive STARK |

The choice of one tree per blob is a networking decision, and the draft explains it.

> **Design decision: one Merkle tree per blob, not one tree per column**
>
> - **The question.** What does a commitment cover: one blob (a row), or a whole block's matrix (with trees per
>   column, as in the LeanDA prototype)? Decided in the EIP-8479 draft (October 2026).
> - **The options.** (a) A tree over the 128 cells of each blob; the commitment is the root plus the byte length.
>   (b) Trees over each column of the block and one block-wide root.
> - **The choice and the reason.** (a). The rationale: "Anyone holding a blob can derive and seed any of its cells
>   and authentication paths without waiting for the other blobs or their ordering to be finalized. A tree over a
>   block column would make each path depend on that column's final blob set and ordering."
> - **If we had chosen differently.** With (b), a path is known only after the builder fixes the block's blob list.
>   Paths could not be computed from a blob in the pool, a node could not build columns from its own pool with
>   `getBlobs` before the block arrives (distributed publishing, Chapter 23), and every late change to the blob list
>   would invalidate every path. In its favour, (b) gives one commitment per block instead of a 40-byte commitment
>   per blob.
> - **Status.** Specified (draft EIP-8479, November 2026).

## 40.4 EIP-8479: the draft in detail

### 40.4.1 A blob becomes a code word of variable size

EIP-8479 changes two things at once: the cryptography, and the size of a blob. Its definition of a blob is new:
"A byte string representing a rate-1/2 additive Reed–Solomon codeword." The sender hands in the code word, not the
raw data, and the proof checks that the bytes form a code word. The blob is cut into `NUMBER_OF_COLUMNS = 128` cells
of equal length, and cell *i* of every blob belongs to column *i*, as today. The number of cells is fixed; their size
is not.

Table 40.4 - EIP-8479 constants that matter for the network (draft of 2026-10-26)

| Name | Value | Meaning |
|---|---|---|
| `NUMBER_OF_COLUMNS` | 128 | columns, and leaves of each blob's Merkle tree |
| `MIN_BLOB_BYTES` | 2,048 | smallest blob (16-byte cells) |
| `MAX_BLOB_BYTES` | 524,288 | largest blob (512 KiB) |
| `MAX_CELL_BYTES` | 4,096 | largest cell (524,288 / 128) |
| `MAX_BLOBS_PER_TX` | 6 | as in EIP-7594 |
| `MAX_BLOB_BYTES_PER_TX` | 786,432 | 6 × 131,072 bytes of code word, which is 3 × 131,072 bytes of data |
| `MERKLE_DEPTH` | 7 | levels of the 128-leaf tree |
| `HASH_BYTES` | 32 | Keccak-256 digest |
| `FIXED_MERKLE_BYTES_SIZE` | 4,064 | 127 internal nodes × 32 bytes, charged as blob gas |
| `FULL_BLOB_GAS` | 135,136 | 131,072 + 4,064: "one legacy-sized blob and its Merkle tree" |
| `PQ_VERSION` | `0x02` | first byte of a post-quantum versioned hash (KZG uses `0x01`) |
| `LEANDA_SCHEME` | `0x12` | scheme identifier of the LeanDA proof in EIP-8288 |

A valid length is a power of two between 2,048 and 524,288 bytes, which gives nine sizes: 2 KiB, 4 KiB, and so on up
to 512 KiB. A commitment is a `BlobCommitment(blob_merkle_root: Bytes32, blob_byte_length: Uint64)`, 40 bytes. The
draft explains why the length is part of it: "Signing the blob byte length prevents a root from being interpreted
under a different blob size." The versioned
hash that the EVM's `BLOBHASH` returns is `0x02 || keccak256(root || uint64_le(length))[1:]`, with the length as 8
little-endian bytes.

Blob gas becomes one unit per byte plus a fixed charge for the tree: `blob_byte_length + 127 × 32`. The motivation
is economic: a rollup with less than one blob of data no longer pays for a full blob or waits to fill one.

> **Example.** The equivalent of today's blob, 128 KiB of data, is a 262,144-byte code word with 2,048-byte cells.
> Its gas is 262,144 + 4,064 = 266,208. A 131,072-byte blob has 1,024-byte cells and carries 64 KiB of data; its gas
> is 135,136, which is `FULL_BLOB_GAS`. The smallest blob, 2,048 bytes, has 16-byte cells and costs
> 2,048 + 4,064 = 6,112 gas, two thirds of it for the tree.

One point in the draft needs attention. When the fork activates, the draft converts the blob schedule with
`target_blob_gas = blob_schedule.target * FULL_BLOB_GAS` and `max_blob_gas = blob_schedule.max * FULL_BLOB_GAS`. Its
constants table defines `FULL_BLOB_GAS` (131,072 + 4,064) as the gas "for one legacy-sized blob and its Merkle tree",
and it scales the base fee update fraction so as to preserve "the existing fee response per legacy-equivalent blob".
The same draft defines a blob as "a byte string representing a rate-1/2 additive Reed–Solomon codeword". A legacy
EIP-4844 blob is 131,072 bytes of *data*, while a 131,072-byte EIP-8479 blob is a code word that carries 65,536 bytes
of data. So the conversion treats a blob of the same *byte length* as equivalent, not a blob of the same *data*.
Read as written, a schedule with maximum 21 would allow 21 code words of 131,072 bytes, which is 1,376,256 bytes of
data instead of today's 2,752,512: half the data capacity. The per-transaction cap is affected in the same way:
`MAX_BLOB_BYTES_PER_TX` = 786,432 bytes of code word is 3 legacy blobs of data, while EIP-7594 allows 6. The draft
does not discuss the halving. We cannot tell from the text whether it is intended or an oversight to raise in the
discussion thread; as of November 2026 the draft does not say. The rest of this
chapter computes sizes for both cell sizes, 2,048 bytes (today's geometry) and 1,024 bytes.

### 40.4.2 Who computes what, and when

The draft moves blob transactions to **frame transactions** (EIP-8141, the account-abstraction format that Chapter 39
covers; Scheduled for Inclusion in Hegotá, whose final scope is due on 17 December 2026). The field
`blob_versioned_hashes` becomes an ordered list `blob_commitments`, so the sender's signature covers every root and
length. The proof travels through **EIP-8288** ("In-mempool signature and
proof aggregation", draft), the mechanism that also aggregates post-quantum transaction signatures. Its idea, in
short: a transaction declares the proofs it depends on in a *dependency frame*, as triples `(scheme, data_hash,
verification_key_hash)`; nodes in the mempool fold the proofs of pending transactions into one recursive STARK at a
fixed interval (`AGGREGATION_INTERVAL` of 1,000 ms in the draft); one recursive proof covers every dependency of
every transaction in the block. The proof travels in the execution payload, and the block header commits only to
its hash (`dependency_proof_hash`) and to the hash of the block's dependency list (`block_deps_hash`).

For a blob transaction the steps are, in the words of EIP-8479:

1. "A user constructs and signs a blob-carrying frame transaction with a data-availability dependency frame."
2. "The user submits the signed transaction and blob data to the transaction pool."
3. "A proof producer generates the LeanDA proof required by the transaction's dependency frame."
4. "Blob data may be disseminated before payload inclusion, with Merkle authentication paths authenticating
   individual cells."
5. EIP-8288 "folds the required LeanDA proof into its block-level recursive aggregate".
6. "The execution payload contains the blob-carrying frame transaction, and the execution payload bid carries its
   blob commitments."

The proof's public output is a single hash, `data_hash = keccak256(blob_binding_commitment + challenge_seed)`. The
execution client recomputes the expected value from the signed commitments, outside the proof, and checks it against
the proof's output. That binds the proof to exactly the roots and lengths the sender signed.

| Role | Today (KZG, EIP-7594) | EIP-8479 draft |
|---|---|---|
| sender | blob → 128 cell proofs (FK20) per blob; wrapper version 1 | code word → 128-leaf tree; signs root + length (40 B) |
| pool | tx + blobs + 128 × 48 B proofs per blob | frame tx; cells + 224 B paths; LeanDA proof by "a proof producer", folded (EIP-8288) |
| builder | cuts cells; no proving | cuts cells; paths from trees; block's recursive STARK |
| any node | 48 B proof per cell | 224 B path per cell; the EL checks the block STARK |

The draft names the role but not the actor. The research notes list the candidates: the blob submitter, a mempool
aggregator, or the builder. The prototype numbers give each a price.

> **Design decision: who produces the LeanDA proof**
>
> - **The question.** The proof needs the whole blob as private input and costs seconds of CPU. Who computes it,
>   and when? Open in the EIP-8479 draft (still on 7 December 2026), which says only "a proof producer".
> - **The options.** (a) The sender, before submission, as with KZG cell proofs today. (b) Mempool nodes that hold
>   the full blob, folding proofs at each EIP-8288 interval. (c) The builder, once per block.
> - **The choice and the reason.** Not made. The draft's structure (a proof per transaction, declared in a
>   dependency frame, folded by EIP-8288) keeps the work out of the slot's critical path, which rules out (c) as the
>   default. Between (a) and (b) the draft is silent.
> - **If we had chosen differently.** With (c), the prototype rate of about 0.9 MiB/s means about 3 s of a 16-core
>   desktop for 21 blobs after the builder chooses its transactions, growing linearly with the blob count. leanVM's
>   own LeanDA circuit (section 40.3.3) proved 32 blobs in about 0.69 s on an M4 Max laptop (22 December 2026), which
>   makes (c) less costly but still puts it after the builder's choice. With (a), each sender pays: one 2x row (310
>   KiB) took 0.667 s and produced a 277 KB proof, so for a single blob the proof is nearly as large as the data it
>   covers. The LeanDA authors make the same point about per-row proving: it pays only if the row proof is below about
>   278 KiB (2x rows) or 588 KiB (4x rows). Until the proof is folded, that proof must travel through the pool. With
>   (b), only nodes holding the full blob can prove; under the sparse blobpool (section 40.5.5) these are the
>   providers, about 15 % of nodes per transaction, so the design must make sure that enough of them prove.
> - **Status.** Under debate (draft EIP-8479; listed as an open question in the research notes).

### 40.4.3 Can a cell still be checked alone?

Yes. The check of one cell in a column sidecar, from the draft:

```python
def compute_root_from_path(cell, column_index, path) -> Bytes32:
    value = keccak256(cell)
    position = int(column_index)
    for sibling in path:                 # exactly MERKLE_DEPTH = 7 siblings
        if position % 2 == 0:
            value = keccak256(value + sibling)
        else:
            value = keccak256(sibling + value)
        position //= 2
    return value
```

`verify_data_column_sidecar` checks the index, that there is one cell and one path per commitment in the bid, that
each blob length is valid, that `len(cell) × 128` equals the signed length, and that each cell's computed root equals
the signed root. Nothing else is needed per cell, and nothing depends on other columns.

What a passing check *means* has changed, though. With KZG, a passing cell proof says "this is the committed
polynomial's value here", and the polynomial guarantees that the extension is right. With a Merkle path, a passing
check says "this is the leaf the producer committed to". That the leaves form a code word is a separate fact, proved
once per transaction by the LeanDA proof and checked once per block, inside the recursive STARK that the execution
client verifies with the payload. The draft is careful about what that proof gives: "The STARK proves correct encoding
and commitment derivation, not data availability. Availability continues to depend on PeerDAS custody, sampling,
reconstruction, and networking assumptions."

Table 40.5 - KZG and EIP-8479, property by property

| Property | KZG (Fulu, Gloas) | EIP-8479 draft |
|---|---|---|
| Commitment per blob | 48 bytes | 40 bytes (root and length) |
| Proof per cell | 48 bytes | 224 bytes (7 × 32) |
| Check one cell alone | yes, pairing-based, batchable | yes, 8 Keccak-256 calls |
| Extension is correct | by the algebra of the commitment | by the LeanDA proof, inside the block's STARK |
| Expensive work | sender: 128 cell proofs per blob (FK20) | "a proof producer": LeanDA proof, about 0.9 MiB/s in the prototype |
| Proofs for rebuilt cells | computed again from the rebuilt blob (`recover_cells_and_kzg_proofs` returns cells and proofs) | rebuild the blob's tree: 128 leaf hashes and 127 inner hashes |
| Trusted setup | yes | no |
| Quantum security | broken by Shor; setup secret recoverable once | "conditional on Keccak-256, the leanVM STARK, the LeanDA guest, and the complete EIP-8288 recursion path" |

## 40.5 What changes for each networking mechanism

### 40.5.1 Column sidecar size

The draft's `DataColumnSidecar` starts from the Gloas version (no commitments, header or inclusion proof; the
commitments are in the bid) and replaces `kzg_proofs` with `authentication_paths`:

```text
DataColumnSidecar (EIP-8479)                          bytes for b blobs
  index                 ColumnIndex                   8
  column                DataColumn (List of Cell)     b x s   (s = cell size)
  authentication_paths  List[MerklePath]              b x 224 (7 x 32 each)
  slot                  Slot                          8
  beacon_block_root     Root                          32
```

The Gloas sidecar with KZG has the same fields with `kzg_proofs` of b × 48 bytes. Ignoring SSZ offsets:

Table 40.6 - Column sidecar size, KZG (Gloas) against EIP-8479 (computed from the containers)

| Blobs | Cell size | KZG sidecar | EIP-8479 sidecar | Increase | Paths as share of sidecar |
|---|---|---|---|---|---|
| 21 | 2,048 B | 21 × 2,096 + 48 = 44,064 B | 21 × 2,272 + 48 = 47,760 B | +3,696 B (8.4 %) | 9.8 % |
| 72 | 2,048 B | 72 × 2,096 + 48 = 150,960 B | 72 × 2,272 + 48 = 163,632 B | +12,672 B (8.4 %) | 9.9 % |
| 21 | 1,024 B | not applicable (KZG cells are 2,048 B) | 21 × 1,248 + 48 = 26,256 B | - | 17.9 % |
| 464 | 16 B | not applicable | 464 × 240 + 48 = 111,408 B | - | 93.3 % |

For the home node, which samples 8 columns, a 21-blob block grows from 8 × 44,064 = 352,512 bytes to 8 × 47,760 =
382,080 bytes: 29,568 bytes more per slot, before gossip duplicates. A supernode, with all 128 columns, receives
128 × 21 × (224 − 48) = 473,088 bytes more per slot, about 39 kB/s over 12-second slots. At today's cell size the
cost is real but modest: the paths add about a tenth to every column.

The last row of the table is the case to worry about. The draft bounds the number of commitments per block by the
cheapest possible blob: `max_blob_commitments_per_block = maximum_scheduled_blob_gas // (MIN_BLOB_BYTES +
FIXED_MERKLE_BYTES_SIZE)`. With today's maximum of 21 converted at `FULL_BLOB_GAS`, that is
21 × 135,136 / 6,112 = 2,837,856 / 6,112 ≈ 464 blobs. A block full of 2,048-byte blobs puts 464 cells of 16 bytes,
each with a 224-byte path, in every column: 111,408 bytes per column, 14.3 MB over all 128 columns. A block of 21
blobs of 131,072 bytes uses about the same blob gas and needs 26,256 bytes per column, 3.4 MB in total. So, at equal
blob gas, the small blobs make the column network carry about 111,408 / 26,256 ≈ 4.2 times more bytes, while
carrying about a third of the data (464 × 1,024 = 475,136 bytes against 21 × 65,536 = 1,376,256 bytes). The cause is
that the gas charge of 4,064 per blob counts the tree once, while the network carries 128 × 224 = 28,672 bytes of
paths per blob, one path in each column. The draft says this openly: the charge "is a stable accounting convention
and does not represent the exact number of authentication-path bytes transmitted", and "Merkle authentication paths
increase bandwidth and denial-of-service exposure relative to KZG proofs". This arithmetic is ours; the draft
contains no numbers for the worst case.

### 40.5.2 Gossip validation

Validation becomes cheaper in computation and stays local. Checking a column of 21 cells costs 21 × 8 = 168
Keccak-256 calls, one over each 2,048-byte cell and seven over 64-byte pairs. The KZG check is a batched pairing
equation; measured column verification today has a 95th percentile of 8.8-13.1 ms depending on the client (Chapter
23). The sources contain no measurement of Merkle-path validation in a client, but a few hundred hash calls are far
less work than a pairing check. An invalid sidecar is rejected after at most eight hashes per cell, which helps
against floods of bad columns. The draft adds one order rule: "enforce all size and list bounds before allocating or
hashing".

Two things do not change. First, the sidecar is checked against commitments from the bid, so, as in Gloas, a node
must have seen the block first or must queue the sidecar. Second, the consensus client does not check the LeanDA
proof. That proof sits in the execution payload's recursive STARK, and the execution client checks it during
payload validation; the consensus client passes the versioned hashes, derived from the bid's commitments, in the
`NewPayload` request. If the STARK fails, the payload is invalid and its columns are worthless anyway.

**Cell-level dissemination** keeps its shape. `PartialDataColumnSidecar` replaces `kzg_proofs` with
`authentication_paths`, one per cell present; the bitmap, group ID, negotiation and scoring rules of EIP-8136 are
unchanged. Paths are required even when every bit is set, "because the message contains one column, not every cell
of each blob". The partial-messages specification motivates the extension with a node that misses one blob: it
fetches 2 KiB instead of 64 KiB per column. With paths, the 2 KiB becomes 2,048 + 224 = 2,272 bytes.

### 40.5.3 Sampling

The draft keeps "custody-group mapping, column-subnet mapping, sampling count, recovery threshold, gossip timing,
retention, and request/response rules". A node still samples 8 of 128 columns, and any 64 columns still rebuild the
data, so the security bound of EIP-7594 (Table 23.1) carries over, on one condition: the commitments must be
code-binding, which is what the LeanDA proof provides. Each sample, a column, grows by about 8.4 % at 2,048-byte
cells (Table 40.6).

The cost appears when sampling designs change. PeerDAS has several planned directions that make samples smaller:
EIP-7594 suggests sampling "1/16 or even 1/32" of the data "by reducing the size of samples (increasing the number
of columns)"; a researcher argued in 2025 for cells of 32 field elements (1,024 bytes); two-dimensional designs and
peer sampling move single cells (Chapter 23). With KZG, a proof is 48 bytes whatever the cell size. With Merkle
paths, the overhead grows in two ways when cells shrink: the path becomes a larger share of a smaller cell, and the
tree becomes deeper (256 columns need depth 8, a 256-byte path).

The prover pays too. In the LeanDA sweep over cell size (2x rows, 14 rows), more and smaller cells cost more proving
time but fewer sample bytes, because a node must open more but smaller columns:

Table 40.7 - Cell count against proving time and sample size (LeanDA prototype, 2x rows, 14 rows, i9-14900)

| Cells per row | Columns a node opens | Sample bytes per node | Proving time |
|---|---|---|---|
| 2,048 | 29 | 137.86 KB | 9.346 s |
| 1,024 | 19 | 172.86 KB | 5.128 s |
| 512 | 14 | 249.43 KB | 5.350 s |
| 256 | 11 | 388.14 KB | 5.441 s |

(The prototype computes the number of opened columns from a subset-soundness formula for its own security target,
so these are not PeerDAS's 8 samples.) Smaller samples save the sampling node's download; more cells cost the prover
hashing inside the proof. Under KZG this trade did not exist.

> **Design decision: keep 128 columns and depth-7 paths (proof size against sampling design)**
>
> - **The question.** When KZG goes, should the cell geometry change with it? Decided in the EIP-8479 draft
>   (October 2026), against the background of PeerDAS plans for smaller samples.
> - **The options.** (a) Keep 128 columns per blob, so paths of 7 hashes (224 bytes). (b) More columns and smaller
>   cells, for cheaper samples and better sampling, with deeper paths. (c) Fewer, larger cells, with shorter paths.
> - **The choice and the reason.** (a). The draft does "not change column custody assignments, sampling, subnet
>   allocation, or recovery thresholds", so the post-quantum change touches only the cryptography and the
>   containers, not the custody and subnet machinery that took years to tune. Variable blob sizes are absorbed by
>   varying the cell size, not the cell count: "Keeping 128 cells per blob preserves the PeerDAS column structure
>   while allowing cell byte lengths to vary."
> - **If we had chosen differently.** With (b) at 256 columns and 1,024-byte cells, each path would be 256 bytes,
>   25 % of its cell, and every subnet, custody and ENR parameter would change in the same fork as the cryptography.
>   With (c) at 64 columns and 4,096-byte cells, paths would be 192 bytes (under 5 % of a cell), but each sample
>   would cover 1/64 instead of 1/128 of the data, and a node sampling 8 columns would download twice as much. Option
>   (a) does have a cost of its own: at small blob sizes the 224-byte path dwarfs the cell (section 40.5.1).
> - **Status.** Specified (draft EIP-8479). The interaction with smaller-cell and 2D plans is open.

### 40.5.4 Reconstruction

Reconstruction is the mechanism that the naive Merkle design broke (section 40.2.2) and that the LeanDA proof
restores. A node with 64 or more columns decodes each row as today. It then rebuilds each blob's tree, which is 128
leaf hashes and 127 inner hashes, and so obtains a path for every rebuilt cell. Because the proof made the commitment
code-binding, the rebuilt cells hash to the signed root, and other nodes accept them with the usual path check. The
draft's rule for the blob pool states the check that a rebuilder can also apply: compute "the complete blob Merkle
tree and reject the response unless its root equals the corresponding `blob_merkle_root`".

Two details are better than with KZG. Recomputing proofs for rebuilt cells is cheap hashing, not polynomial
arithmetic; with KZG, `recover_cells_and_kzg_proofs` returns proofs that must be computed again (the RowDAS post
measured 162 ms of CPU per blob recovery with KZG; the sources contain no Merkle equivalent). And because each tree
covers one blob, a node responsible for one row can rebuild that row's tree alone, which fits RowDAS (EIP-8371,
proposed for Hegotá by its authors and Declined for Inclusion there), where reconstruction is shared by row.

The `getBlobs` path keeps working. `engine_getBlobsV5` returns, per blob, a `BlobCellsAndPathsV1` with up to 128
cells and their paths, under the same request parameters as `engine_getBlobsV4` and a 500 ms timeout. If all 128
cells come back, the paths list is empty and the consensus client rebuilds the tree itself and compares the root.

### 40.5.5 The blob pool

The blob pool is where the draft changes the most wire format. The draft read here defines its pool messages as
`eth/73` on top of the sparse blobpool of EIP-8070 (`eth/72`); since 23 November 2026 its pull request calls them a
provisional `eth/76` (see the end of this section). Announcements keep their 128-bit `cell_mask`. Transactions travel in the ordinary frame
transaction encoding; the EIP-7594 wrapper with `blobs`, `commitments` and `cell_proofs` is gone. `GetCells` keeps
its form, and `Cells` now carries, for each blob, the requested cells and their paths:

```text
BlobCells        = [cells: [B, ...],
                    authentication_paths: [[B_32, ...], ...]]
TransactionCells = [BlobCells, ...]
Cells            = [request_id: P, [transaction_hash_0: B_32, ...],
                    transaction_cells: [TransactionCells, ...],
                    cell_mask: B_16]
```

The receiver checks each cell's length against `blob_byte_length // 128`. Below 64 cells per blob, every cell comes
with a 7-hash path and is checked alone. At 64 cells or more, the paths are omitted: the receiver rebuilds the full
code word from the cells, checks that every returned cell matches it, computes the full tree and compares the root.

> **Design decision: omit paths when the receiver can reconstruct**
>
> - **The question.** In a `Cells` response, must every cell carry its path? Decided in the EIP-8479 draft
>   (October 2026) for the execution-layer pool only.
> - **The options.** (a) Always send paths. (b) Omit them when at least `NUMBER_OF_COLUMNS // 2` = 64 cells of a blob
>   are returned, and let the receiver reconstruct and check the root.
> - **The choice and the reason.** (b). With 64 cells the receiver can rebuild the blob, and one root comparison then
>   authenticates every cell at once. The draft states the price: "Omitting paths for reconstructable blobpool
>   responses trades authentication bandwidth for reconstruction work before the Merkle-root check can reject
>   invalid data. Clients must bound this work using the signed blob sizes and request/response limits." The rule
>   "does not apply to `DataColumnSidecar`, because each sidecar contains only one cell from each blob".
> - **If we had chosen differently.** With (a), a provider in the sparse blobpool, which fetches all 128 cells, would
>   download 128 × 224 = 28,672 bytes of paths per blob: 10.9 % of a 262,144-byte blob, 21.9 % of a 131,072-byte
>   blob, and 14 times the data for a 2,048-byte blob. In its favour, (a) lets a node reject a bad cell after eight
>   hashes instead of after decoding a whole blob, which matters if Mallory sends many large, wrong responses.
> - **Status.** Specified (draft EIP-8479).

How does the pool's proof traffic compare with today? Under EIP-8070, every node receives the transaction with all
commitments and cell proofs even when the blobs are elided: 128 × 48 = 6,144 bytes of proofs per blob. Under
EIP-8479, the transaction carries 40 bytes per blob. A provider (probability 0.15 per transaction in EIP-8070)
fetches all cells without paths. A sampler on a validator node with 8 custody columns plus EIP-8070's one extra
random column fetches 9 cells with 9 × 224 = 2,016 bytes of paths. So the per-cell authentication bytes in the pool
*fall*. What is new is the LeanDA proof itself, which travels in EIP-8288 wrappers until it is folded. Those
wrappers already carry the aggregated proofs of post-quantum signatures; a recent simulation of EIP-8288 found that
at 15 transactions per second the proof traffic costs a node 11-13 Mbit/s of upload at 6 peers when proofs are
pushed, and 7.9-8.1 Mbit/s with announce-and-fetch (ethresear.ch topic 26263, 2026-11-18, recursive proofs of 224-262 KiB). The LeanDA dependencies
join that stream; the sources contain no simulation that includes them.

The version number moved after the draft of October was written. Until mid-November 2026 three drafts claimed the
name `eth/73`: this one, EIP-8408 (indexed cell requests) and EIP-8437 (proof wrapper propagation). On 23 November
2026 the versions were chained: EIP-8408 is `eth/73`, EIP-8512 (dependency proof exchange) is `eth/74`, and EIP-8437
is `eth/75`, all three merged as Draft EIPs. The same day the pull request of EIP-8479 began to introduce the
post-quantum pool messages as a provisional `eth/76` that inherits the other three, keeping the `GetCells` and
`Cells` message IDs `0x14` and `0x15`. A second claimant, EIP-8518 ("eth/76 - Aggregated Proof Propagation",
pull request #12713), was closed unmerged by its author on 30 November 2026; its content moved into an open pull
request that makes EIP-8437 an aggregate-only `eth/75` (#12784, 1 December). Since then EIP-8479 is the only
candidate for `eth/76`.

## 40.6 Timing: why data availability can come later than signatures

### 40.6.1 A puzzle in the roadmap

Section 40.1.4 made KZG look like the most urgent item of all. BLS12-381 should be "accessible to the first CRQCs"
(Chapter 25), and the setup secret falls to one run of Shor, after which forging is classical and permanent. Yet
every roadmap places post-quantum blobs *after* post-quantum signatures:

- the strawmap of 2 November 2026 puts "leanDA PQ sampling" as the data-layer headliner of fork J* (dated 2028-29),
  after "leanVM PQ proofs" and "leanSPHINCS PQ transactions" in I*;
- pq.ethereum.org (June 2026) placed "PQ blobs" in a fork "M*", later still;
- the pqai27 proposal (November 2026) wants post-quantum consensus and accounts in Hegotá but post-quantum data
  availability only in I*, together with EIP-8288;
- the Ethereum Foundation's post "PQAI #0" (23 November 2026) names three parts of the plan, consensus, user
  accounts and "Data: Blobs switch to hash-based commitments", without an order or a fork for the third.

The dates moved after these documents. PQAI #0 reports that Justin Drake "put forward December 2028 as a target,
with 2029 still the EF's internal deadline with a timeline review planned for January". At ACDE #250 (3 December
2026) the developers discussed cutting Hegotá to a minimal post-quantum fork for spring 2027, and the minimal scope
discussed there did not include EIP-8479. The consensus-layer switch is now planned soon after Hegotá (Chapter 25,
the account of December
2026). So the strawmap's dates are superseded in practice, but no new date for post-quantum blobs was set by
7 December 2026. The order, signatures first and blobs later, stayed the same.

The reason is that urgency depends on three things besides the date of the break: the damage, the fallback, and the
length of the migration. For data availability, all three point the same way.

### 40.6.2 Three reasons, and the objection

**The damage is bounded.** A forged cell proof cannot move funds or finalise a wrong chain. It can make the network
accept a block whose blob data is missing or inconsistent (section 40.1.4), which hurts the rollups that need that
data. Blob data is also short-lived: nodes serve it for 4,096 epochs, about 18 days. And nothing is confidential, so
there is no "harvest now, decrypt later" problem (Chapter 25): recording today's blobs gives an attacker nothing.

**There is a fallback.** The pqai27 post states it: "while blobs are not post-quantum, rollups can fall back to
calldata, and today's blob throughput fits into regular blocks, albeit at higher inclusion cost." Mainnet used fewer
than 5 blobs per block on average in October 2026, far below the maximum of 21. A rollup that posts its data as
calldata in the execution payload relies on the execution layer's own data path, not on KZG. Capacity and cost get
worse; safety does not.

**The migration is one fork long.** Signatures belong to people. Every one of hundreds of thousands of validators and
every account holder must register or move to a new key, which takes years and must begin long before Q-day. A KZG commitment
belongs to nobody: a new one is made for every blob and expires with it. A fork that switches the scheme ends the
exposure of new blobs at once. Only blob senders, mainly rollups, must change their software, from type-3
transactions to frame transactions with signed Merkle commitments.

A fourth reason is a dependency. EIP-8479 lists `requires: 4844, 7594, 7892, 8070, 8136, 8141, 8288`. It reuses the
frame transactions of EIP-8141 and the recursive proof aggregation of EIP-8288, which are built first for
post-quantum transaction signatures. Data availability rides on the proving stack of Chapter 27; it cannot arrive
before that stack is in the protocol.

The objection is the on-setup attack. Once one CRQC exists, anyone who obtains the secret can forge, for as long as
KZG is in use. If Q-day comes early (Chapter 25 reports experts' estimates moving from 2032 to 2029 within one year),
the calldata fallback would carry the data at reduced capacity for as long as the replacement is not deployed.

> **Design decision: when to replace KZG**
>
> - **The question.** In which fork should post-quantum data availability replace KZG? Under discussion in autumn
>   2026 (strawmap, pqai27 proposal, EIP-8479 draft, PQAI #0).
> - **The options.** (a) Early, before or with the first post-quantum signatures (Hegotá). (b) Together with
>   EIP-8288, as one cross-layer fork (pqai27: I*, "pq DA + EIP-8288 (+ possibly FOCIL already)"). (c) Later, after
>   post-quantum attestations (strawmap: J*, 2028-29; pq.ethereum.org: M*).
>   The strawmap dates are from 2 November 2026 and are superseded in practice since ACDE #250 (section 40.6.1).
> - **The choice and the reason.** Not made. Both written plans put it after the signature work, because of the
>   dependency on EIP-8141 and EIP-8288 and because calldata is a safe, if expensive, fallback. pqai27 argues for
>   (b): from Hegotá "Ethereum can keep running safely no matter what, at reduced capacity if necessary", and in I*
>   "Post-quantum DA replaces the calldata fallback".
> - **If we had chosen differently.** (a) would need a proof path without EIP-8288: each blob's proof in the block or
>   in the sidecars, about 277-400 KB per proof in the prototype, or a builder proving on the critical path: about 3 s
>   per 21 blobs in the prototype, about 0.69 s per 32 blobs in leanVM's own circuit (22 December 2026). (c) leaves
>   blobs exposed for longer: if Q-day came in 2029, rollups would live on calldata from then until J*. In its favour,
>   (c) lets the proving stack mature on signatures first, and the draft's benchmarks for "PeerDAS network roles",
>   which it lists as a requirement for activation, could be done on real aggregation traffic.
> - **Status.** Proposed; no fork includes EIP-8479 as of 7 December 2026, and the minimal Hegotá scope discussed at
>   ACDE #250 (3 December 2026) does not include it.

## 40.7 What changes in the post-quantum era: status and open questions

> **Status (7 December 2026).**
>
> - KZG commitments and cell proofs: **Mainnet** since Deneb (2024-03-13) and, for cells, Fulu (2025-12-03).
> - LeanDA: **Proposed**, with a benchmarked prototype (`LongMeng-Crypto/PQ-DAS`), a Keccak-256 circuit benchmarked in
>   leanVM (0.69 s for 32 blobs, 22 December 2026), and a machine-checked security proof of the abstract scheme
>   (`b-wagn/fv-pq-da`; loose bound; a tighter two-SNARK variant was proposed on 2026-11-24, ethresear.ch 26285).
> - EIP-8479: **Specified** as a draft EIP, created 2026-10-26, still an open pull request (#12604). Its
>   `LEANDA_GUEST_VERIFICATION_KEY_HASH` is "TBD", and "proof and witness serialization are left to the Lean Ethereum
>   cryptography specifications". Not scheduled for any fork. Its pull request moved after this chapter's reading: on
>   23-25 November 2026 the authors split the variable-size blobs off into a separate draft, retitled the pull request
>   "Post-Quantum PeerDAS", and renamed its pool version to a provisional `eth/76`.
> - Dependencies: EIP-8141 (frame transactions) is Scheduled for Inclusion in Hegotá, whose final scope is due on
>   17 December 2026; EIP-8288 (in-mempool aggregation) is a draft; the sparse blobpool EIP-8070 is in Last Call;
>   cell-level deltas (EIP-8136) are specified and rolling out.
> - Roadmap: strawmap of 2 November 2026, J* "leanDA PQ sampling" (2028-29), superseded in practice since ACDE #250
>   with no new date; pqai27 proposes I*; PQAI #0 (23 November 2026) lists "Data: Blobs switch to hash-based
>   commitments" without a fork. A talk "leanDA and da.fast" (Risitano)
>   was given at the Cambridge workshop on 2026-10-12.

What is known: the replacement keeps the PeerDAS structure, costs 224 bytes per cell instead of 48 (about 8.4 % more
per column at today's cell size), makes per-cell checks cheaper, keeps repairability through a STARK of a few hundred
kilobytes, and moves seconds of proving work to a "proof producer" that EIP-8288 aggregates outside the slot.

What is not known:

1. **Who proves.** The draft names a role, not an actor (section 40.4.2). The answer decides whether senders need
   prover hardware, whether pool providers must prove, and how much proof traffic the pool carries.
2. **The cost of the draft's own construction.** The prototype benchmarks use Poseidon and a block-wide commitment.
   Since November 2026 leanVM has numbers for Keccak-256 rows of 128 cells (section 40.3.3), but for one commitment
   over up to 32 blobs. There are no numbers for the per-transaction proofs, or for folding them in EIP-8288.
3. **Small blobs and the network.** At equal blob gas, 2,048-byte blobs put about 4.2 times more bytes on the column
   network than 131,072-byte blobs (section 40.5.1), because the gas charge counts the tree once and the network
   carries a path per column. Whether the charge or the minimum size should change is not discussed in the draft.
4. **The schedule conversion.** `FULL_BLOB_GAS` treats a 131,072-byte code word as one legacy blob, although it carries
   half a legacy blob's data; read as written, the conversion and `MAX_BLOB_BYTES_PER_TX` halve data capacity
   (section 40.4.1).
5. **Pool protocol numbering and proof transport.** The post-quantum pool messages now sit in a provisional `eth/76`
   after a chain of three drafts (Section 40.5.5); since 30 November 2026 no other draft claims `eth/76`, and none
   of them is scheduled; the EIP-8288 wrapper protocol
   has its own open questions (push or fetch, number of peers, interval), and LeanDA proofs will share it.
6. **Smaller cells and 2D.** Every PeerDAS plan that shrinks samples now pays per sample in path bytes and in proving
   time (section 40.5.3).
7. **The security analysis.** The draft's claim depends on Keccak-256 as a quantum-accessible random oracle, on the
   grinding analysis of the Fiat-Shamir challenge, and on the whole recursion path; the formal proof covers the
   abstract scheme, not an implementation. With a 128-bit hash, its bound becomes vacuous near 2^85.3 hash queries
   (section 40.3.2, Wagner's analysis); the two-SNARK variant removes this loss for the price of a second proof, and
   no source records that the draft had chosen between them by 7 December 2026.

Back to slot N. The home node in Lisbon still downloads 8 columns and checks 168 cells, now with 224-byte paths and
eight hash calls each. Mallory's quantum computer gives her nothing to forge: there is no setup secret, and a wrong
cell does not hash to the signed root. What she could still try, a commitment to cells that are not a code word, is
stopped by a proof that the execution client checks with the payload. The price is a new dependency: blobs now need
the proving stack of Chapter 27 and the aggregating mempool of EIP-8288, and so they can only move after those are in
place. In what order all these pieces can be changed on a running network is the subject of Chapter 41.

## Summary

- KZG gives PeerDAS a 48-byte commitment per blob, a 48-byte proof per cell, a cheap check of any cell alone, and,
  through its algebra, extension cells that verify like data cells, so rebuilt cells verify against the original
  commitment (repairability).
- A quantum computer breaks KZG's binding and recovers the trusted-setup secret once; afterwards anyone can forge cell
  proofs classically, so relays become trusted parties and a malicious builder can fake availability.
- A plain Merkle root per blob is post-quantum and lets each cell be checked alone with a 224-byte path, but it does
  not force the cells to be a code word, so a malicious producer can make honest reconstructors disagree.
- LeanDA ("encode + prove") adds a STARK, built in leanVM, that proves the commitment was computed from cells forming
  valid Reed-Solomon code words, using a cheap random-point check whose randomness comes from the commitment.
- With a 128-bit hash, the machine-checked security bound of LeanDA becomes vacuous near 2^85.3 hash queries; a
  two-SNARK variant proposed on 24 November 2026 brings it close to 128 bits, at the price of a second proof whose
  cost has not been published.
- In the prototype the proof is about 277-400 KB, takes seconds to compute (about 0.9 MiB of payload per second on a
  16-core desktop) and tens of milliseconds to verify; these are prototype numbers, not the draft's. leanVM's own
  Keccak-256 circuit proved 32 blobs in about 0.69 s on a laptop (22 December 2026), still not the draft's
  per-transaction proofs.
- Draft EIP-8479 keeps 128 columns, custody, subnets, sampling and recovery thresholds, uses one Keccak-256 tree per
  blob, makes blobs variable-size code words from 2 KiB to 512 KiB, and moves blob transactions to frame transactions
  whose LeanDA proofs are folded by EIP-8288.
- A column sidecar grows by about 8.4 % at today's cell size, gossip validation becomes cheaper hashing, and the
  sparse blobpool omits paths when a receiver gets 64 or more cells of a blob and can check the root by reconstruction.
- At equal blob gas, the smallest blobs can put about four times more bytes on the column network, because each blob
  costs a 224-byte path in every column while the gas charge counts its tree once.
- Post-quantum data availability is planned after post-quantum signatures because the damage is bounded, calldata is
  a fallback, the switch needs no per-user key migration, and the design depends on EIP-8141 and EIP-8288.

## Check yourself

1. Mallory knows the KZG setup secret but is not a builder. What can she do to an honest block's columns, and which
   PeerDAS rule decides whether her copy or the honest copy is kept?
2. Why does a Merkle root per blob not give repairability? Describe the attack in three steps.
3. Compute the size of an EIP-8479 column sidecar for 15 blobs with 2,048-byte cells, and the increase over the Gloas
   KZG sidecar.
4. In LeanDA, why must the random point of the membership check be derived from the commitment and not chosen by the
   producer?
5. A sparse-blobpool provider receives all 128 cells of a 262,144-byte blob without paths. What must it do before it
   can trust them, and what does this cost compared with checking paths?
6. Why does EIP-8479 put one Merkle tree over each blob instead of one tree over each column of the block?
7. Compute `max_blob_commitments_per_block` for a schedule whose largest maximum is 21, and explain why this number,
   not 21, bounds the work of a column validator.
8. Give two reasons why replacing KZG can wait longer than replacing validator signatures, and the strongest argument
   against waiting.
9. In the proved LeanDA bound the square-root term is about Q · √Q / 2^128. At how many hash queries does the bound
   stop saying anything, and what does Wagner's variant pay to remove the square root?

### Answers

1. She can replace cells with garbage and attach forged proofs that verify against the honest commitment; gossip
   validation passes. The anti-equivocation rule keeps the first valid sidecar per column of a block (`(slot,
   proposer_index, index)` in Fulu, `(beacon_block_root, index)` in Gloas), so whichever copy arrives first wins,
   and reconstruction then spreads the damage.
2. The root binds 128 arbitrary byte strings, not a polynomial. (1) The producer commits to correct data cells and
   garbage extension cells. (2) Every sampled cell verifies, so nodes accept. (3) Reconstructors with different
   64-column sets decode different data, and their rebuilt cells do not match the root, so nobody can verify them.
3. 15 × (2,048 + 224) + 8 + 8 + 32 = 34,080 + 48 = 34,128 bytes. The KZG sidecar is 15 × 2,096 + 48 = 31,488 bytes.
   The increase is 15 × 176 = 2,640 bytes, about 8.4 %.
4. If the producer knew the point first, it could choose a non-code-word row whose polynomial identity happens to hold
   at that point. Deriving the point by hashing the commitment (Fiat-Shamir) forces it to fix every cell first. It
   can still grind over many commitments, which the security analysis must account for.
5. It must decode the code word from the cells (any 64 suffice), check that all received cells match, compute the
   full Merkle tree (255 hashes) and compare the root with the signed root. This is more computation before it can
   reject bad data, but saves 128 × 224 = 28,672 bytes of paths.
6. A blob-local tree can be computed by anyone holding the blob, before the block's blob list and order are fixed.
   So cells and paths can be produced from the pool, distributed publishing via `getBlobs` keeps working, and late
   changes to the block do not invalidate paths. A column tree would depend on the final blob set.
7. 21 × 135,136 = 2,837,856; 2,837,856 // (2,048 + 4,064) = 2,837,856 // 6,112 = 464. Blobs are variable-size, so a
   block may contain up to 464 small blobs, and each one adds a cell and a 224-byte path to every column; a
   validator must be ready to hash 464 paths per column.
8. Any two of: the damage is bounded (no theft, data kept about 18 days, nothing confidential); calldata is a
   fallback; no per-user keys must migrate, so one fork switches the scheme; EIP-8479 depends on EIP-8141 and
   EIP-8288. Against: the on-setup attack makes KZG fall at the first CRQC and permanently, and the fallback cuts
   rollup capacity.
9. The term reaches 1 when Q^1.5 = 2^128, so Q = 2^(128 / 1.5) ≈ 2^85.3. This is a limit of the proof, not an
   attack. The variant hashes a second proof π₀ into the challenge, L = H(com, π₀), so every commitment needs two
   SNARKs instead of one.

## Terms introduced

- **On-setup attack** - an attack that uses a quantum computer once to recover the secret of a trusted setup, after
  which forgeries need only a classical computer.
- **Merkle authentication path** - the sibling hashes from a leaf to the root of a Merkle tree; for a 128-leaf tree
  with 32-byte hashes, 7 × 32 = 224 bytes.
- **Repairability** - the property that cells rebuilt by any honest node from enough other cells verify against the
  original commitment, even if the commitment was made by an attacker.
- **Encode and prove** - a data-availability construction that commits to erasure-coded data with a hash-based
  vector commitment and adds a succinct proof that the committed data is a valid code word.
- **LeanDA** - the encode-and-prove design of Meng, Wagner, Kadianakis and Risitano that uses Reed-Solomon codes,
  Merkle commitments and a leanVM proof as a post-quantum replacement for KZG in PeerDAS.
- **Position-binding** - a commitment property: an opening at a given position can verify for only one value.
- **Code-binding** - a commitment property: a commitment can be opened only to a valid code word.
- **Fiat-Shamir transform** - deriving a verifier's random challenge by hashing the prover's earlier messages, here
  the commitment, so that the proof needs no interaction.
- **Code checker** - in LeanDA, the random-point test that a committed row is a Reed-Solomon code word; its error
  terms δ and 1/|L| appear in the security bound.
- **Rewinding** - a proof technique that runs an attacker a second time from an earlier point to extract a secret;
  in the LeanDA proof it costs a square root in the bound.
- **Grinding** - trying many inputs, such as many commitments, until a hash-derived challenge favours the attacker.
- **`BlobCommitment`** - in EIP-8479, the pair of a blob's 32-byte Merkle root and its 8-byte byte length that
  replaces the 48-byte KZG commitment.
- **Variable-size blob** - in EIP-8479, a blob whose code-word length is any power of two from 2,048 to 524,288 bytes,
  always cut into 128 cells.
- **Proof producer** - the EIP-8479 role that computes the LeanDA proof for a blob transaction; the draft does not say
  who plays it.
- **Dependency frame** - in EIP-8288, the part of a frame transaction that declares the proofs it depends on, which
  mempool nodes and the block's recursive STARK must cover.
- **Path omission** - the EIP-8479 rule that a `Cells` response with 64 or more cells of a blob carries no paths and
  is checked by reconstruction and a root comparison.

## Sources and further reading

Primary sources:

- EIP-8479 draft, "Post-Quantum PeerDAS and Variable-Size Blobs", https://github.com/ethereum/EIPs/pull/12604 (copy in
  `sources/raw/pq-transport/eip-pr-12604-pq-peerdas.diff`) - the constants, containers, `eth/73` messages (a
  provisional `eth/76` since 23 November 2026),
  `engine_getBlobsV5`, gas rule and security considerations used throughout this chapter. Discussion thread:
  https://ethereum-magicians.org/t/eip-8479-post-quantum-peerdas-and-variable-size-blobs/30167.
- EIP-7594, PeerDAS, https://eips.ethereum.org/EIPS/eip-7594 - sender-computed cell proofs, the security bound, the
  plan for smaller samples.
- EIP-8288, in-mempool signature and proof aggregation, https://eips.ethereum.org/EIPS/eip-8288 - dependency frames
  and the block-level recursive STARK that carries LeanDA proofs.
- EIP-8070, sparse blobpool, https://eips.ethereum.org/EIPS/eip-8070 - the `eth/72` pool that EIP-8479 extends.
- "Foundations of Data Availability Sampling", https://eprint.iacr.org/2023/1079 -
  section 7 defines encode-and-prove and the properties (soundness, consistency, repairability).
- FRIDA, https://eprint.iacr.org/2024/248, and ZODA, https://angeris.github.io/papers/da-construction.pdf - the
  alternatives set aside for lacking repairability.

Research posts and code:

- Meng, Wagner, Kadianakis, Risitano, "LeanDA: Design and Benchmark", https://ethresear.ch/t/25642 - the construction,
  the membership check and the benchmark summary.
- LeanDA prototype and supplementary tables, https://github.com/LongMeng-Crypto/PQ-DAS (branch `V2/V3-Demo`, file
  `PQ-DAS Docs/Supplementary.md`) - the per-profile proof sizes and timings of Tables 40.2 and 40.7.
- Wagner, "Formally Verified Security for PQ-DAS", https://ethresear.ch/t/25746, and https://github.com/b-wagn/fv-pq-da
  - the machine-checked position- and code-binding proofs and their limits.
- Wagner, tighter code-binding for LeanDA, https://ethresear.ch/t/26285 (2026-11-24) - the 2^85.3 limit of the
  proved bound and the two-SNARK variant (Lean proof on branch `tighterscheme` of `b-wagn/fv-pq-da`).
- leanVM, README and specification, section "Data availability: LeanDA" (`doc/leanvm/body/10-ethereum.tex`); copy in
  `sources/_clones/lean/leanVM`, commits `fa4b4393` (18 November 2026), `b813e679` (6 December) and `652b0d5b` (22
  December) - the Keccak-256 LeanDA circuit and its 32-blob benchmark.
- Kiraly, "EIP-8288: the networking side of recursive aggregation", https://ethresear.ch/t/26263 - simulated proof
  traffic in an aggregating mempool.
- Kiraly, RowDAS (EIP-8371), https://ethresear.ch/t/25897 - distributed reconstruction and the KZG recovery cost.
- Ethlabs, "An Ethlabs view on post-quantum and post-AI timelines (pqai27)",
  https://ethereum-magicians.org/t/an-ethlabs-view-on-post-quantum-and-post-ai-timelines-pqai27/30351 - the calldata
  fallback and the proposed fork for post-quantum data availability.
- The strawmap, https://strawmap.org (version of 2026-11-02), and https://pq.ethereum.org - the planned forks.
- Ethereum Foundation, "PQAI #0: Preparing Ethereum for a post-quantum, post-AI world" (Kev Wedderburn,
  2026-11-23), https://blog.ethereum.org/2026/11/23/pqai-0 - the three parts of the plan and the EF's dates.


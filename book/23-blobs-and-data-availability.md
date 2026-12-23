# Chapter 23. Blobs and data availability: from sidecars to PeerDAS and beyond

> **In one paragraph.** A block can promise data that nobody has seen. Signatures and proofs cannot show that bytes
> were published; only receiving them can. So "is the data available?" is a question that the network must answer,
> and every node's fork choice depends on the answer. This chapter follows Ethereum's answers: EIP-4844, where every
> node downloads every blob, and PeerDAS, where a node downloads one sixteenth of an erasure-coded matrix and still
> knows that the whole is recoverable. We do the arithmetic for a home node and for a proposer, read the measurements
> from mainnet, and look at the designs that lost and the ones being built. Chapter 40 later replaces the
> cryptography under all of it.

**You need:** Chapter 2 (Cryptography for network engineers), Chapter 11 (Transactions and blobs in the pool),
Chapter 13 (The Merge and the Engine API), Chapters 18-20 (discovery and gossipsub on the consensus layer), Chapter 22
(Request/response, sync and light clients).
**You will meet again:** Chapter 16 (The slot as a schedule) for the time budget of blobs under ePBS, Chapter 33
(ethp2p II: erasure-coded broadcast), Chapter 34 (Waggle, which can carry pieces such as cells), Chapter 35 (SEACAST
and sampled diffusion), Chapter 40 (Data availability after KZG), Chapter 42 (The decision catalogue).

## 23.1 The availability problem

### 23.1.1 Data that is promised but not published

Start with a rollup. A rollup executes transactions off the main chain and posts two things to Ethereum: a short
claim about its new state, and the transaction data from which anyone can recompute that state. The claim is useless
without the data. If the data is missing, nobody can check the claim, nobody can build a fraud proof against it, and
users cannot reconstruct their balances to leave the rollup.

Now suppose Alice is the proposer of slot N and wants to cheat. She builds a block that commits to some data, for
example with a hash or a polynomial commitment. She signs the block and publishes the block. She does not publish the
data. Every signature in the block is valid. Every commitment is well formed. A validity proof could even show that
the data, *if it exists*, encodes a correct state transition. None of this tells Bob whether the bytes were ever
sent to anyone.

This is the **data availability (DA)** problem: how can a node know that the data a block commits to has been
published, so that anyone who wants it can download it? Cryptography cannot answer it. A signature proves who wrote
something; a commitment proves what was written; neither proves that it was *distributed*. Only one kind of evidence
works: receiving the bytes, or enough of them.

So data availability is a networking problem. It also reaches into consensus. If honest validators vote for a block
whose data was withheld, the chain finalises a promise that nobody can check. The consensus specification therefore
makes availability a condition of the fork choice: a node must not treat a block as valid head or vote for it until
`is_data_available` returns true for that block (`specs/fulu/fork-choice.md`; the function exists since Deneb). The
function hides a network operation behind a boolean. This chapter is about what happens behind that boolean.

### 23.1.2 The naive solution: everybody downloads everything

The simplest rule is: a node considers the data available if it has downloaded all of it. Withholding is then
impossible to hide from anyone. If Alice withholds even one byte, every honest node notices and ignores her block.

This is the rule Ethereum shipped first, with EIP-4844 in March 2024. It is safe and simple. Its problem is
arithmetic: every node pays for all the data. If the chain carries *b* blobs of 131,072 bytes per slot, every node
downloads *b* × 131,072 bytes per slot, plus the duplicates that gossip produces. The throughput of the whole system
is capped by what the weakest node that we want to keep can download.

> **Example.** The home node in Lisbon has 100 Mbit/s down and 20 Mbit/s up (the running example of this book).
> Take 72 blobs per block, the maximum used in devnet tests (Fusaka Devnet 5 ran at a target of 48 and a maximum
> of 72, EIP-8070). Downloading
> them all costs 72 × 131,072 = 9,437,184 bytes, about 9.4 MB per slot. In gossipsub every node also forwards what it
> receives. With a mesh degree of 8 a node may send each message to up to 7 mesh peers that do not have it yet.
> In the worst case that is 7 × 9.4 MB = 66 MB of upload per slot. At 20 Mbit/s = 2.5 MB/s, this is 26 seconds of
> upload, more than two full slots. Real gossip sends fewer copies (Chapter 20 explains IDONTWANT), but the
> direction is clear: the load grows linearly with the blob count, and the uplink of a home node breaks first.

The way out is to make each node download only a small part of the data, while still making withholding detectable.
That sounds impossible: if Bob downloads 1/16 of the data, Alice can withhold the other 15/16 without Bob noticing.
The trick that makes it possible is erasure coding, and we reach it in section 23.3. First we look at what Ethereum
shipped in the meantime.

## 23.2 EIP-4844: blobs as sidecars (Deneb/Cancun, March 2024)

### 23.2.1 What a blob is

EIP-4844 ("Shard Blob Transactions", created 2022-02-25) added a new transaction type, type 3, that carries
**blobs**. A blob is 4,096 field elements of 32 bytes each (`FIELD_ELEMENTS_PER_BLOB = 4096`,
`BYTES_PER_FIELD_ELEMENT = 32`), so 131,072 bytes (128 KiB) of opaque data. The execution layer does not interpret
blobs and the EVM cannot read them. A blob is meant for rollups.

Each blob has a **KZG commitment**: a 48-byte value that commits to the blob seen as a polynomial of degree below
4,096, using a pairing-based scheme over the BLS12-381 curve with a trusted setup (Chapter 2 introduces commitments).
A 48-byte **KZG proof** shows that a claimed value of that polynomial at a point is correct. The transaction does not
carry the commitment itself but a **versioned hash**: `0x01 || sha256(commitment)[1:]`, 32 bytes. The leading
version byte leaves room for a different commitment scheme later, which matters in Chapter 40.

Two rules give blobs their networking character:

1. **Blobs never enter the execution block.** In the block, a type-3 transaction appears without its blobs. EIP-4844
   calls this "only one-way convertibility": from the network form you can get the block form, not back.
2. **Blobs are pruned.** Nodes keep them for about 18 days, not forever (section 23.2.4).

Capacity at launch was small on purpose: a target of 3 and a maximum of 6 blobs per block
(`TARGET_BLOB_GAS_PER_BLOCK = 393216`, `MAX_BLOB_GAS_PER_BLOCK = 786432`, with `GAS_PER_BLOB = 2**17`). EIP-4844
says: "These small initial limits are intended to minimize the strain on the network". Six blobs are
6 × 131,072 = 786,432 bytes, about 0.75 MB. The EIP's own security section compares this to the largest possible
execution block of that time: 30 million gas / 16 gas per calldata byte = 1.875 million bytes. The EIP says "40%
larger than", but the arithmetic gives 0.75 / 1.875 = 40 % *of* a worst-case block. Either way, the extra blob data
was smaller than a worst-case block that nodes already handled.

### 23.2.2 Blobs in the execution-layer pool, in one paragraph

Chapter 11 covers the blob pool in full. The short version: in the execution-layer `eth` protocol a blob transaction
travels with a wrapper, `rlp([tx_payload_body, blobs, commitments, proofs])`. The receiver checks that each commitment
hashes to the matching versioned hash and verifies the proofs. Blob transactions are never pushed: "Nodes MUST NOT
automatically broadcast blob transactions to their peers" (EIP-4844, Networking). A node only announces their hashes
(with type and size, EIP-5793), and peers fetch what they want with `GetPooledTransactions`. The reason is denial of
service: announce-then-fetch gives each receiver "control over which and how many transactions to receive". Every
execution node that accepts a blob transaction still stores the full blobs. This full replication becomes important
in section 23.6, because it means that most blob data has already crossed the network *before* the block that
includes it is built.

### 23.2.3 Sidecars on the consensus layer

The consensus layer needs the blobs too, because `is_data_available` runs there. The proposer gets the blobs from its
execution client together with the payload, and must spread them. Deneb did not put them in the beacon block. It
created a separate message per blob, the **blob sidecar** (`specs/deneb/p2p-interface.md`):

| `BlobSidecar` field | Type | Bytes | Contents |
|---|---|---|---|
| `index` | `BlobIndex` | 8 | |
| `blob` | `Blob` | 131,072 | |
| `kzg_commitment` | `KZGCommitment` | 48 | |
| `kzg_proof` | `KZGProof` | 48 | |
| `signed_block_header` | `SignedBeaconBlockHeader` | 208 | 112-byte `BeaconBlockHeader` + 96-byte BLS signature |
| `kzg_commitment_inclusion_proof` | `Vector[Bytes32, 17]` | 544 | Merkle branch from the commitment to `body_root` |
| total | | 131,928 | about 129 KiB |

The last two fields are the interesting ones. The signed header is the proposer's signature over the block header.
The inclusion proof is a Merkle branch of depth 17 (`KZG_COMMITMENT_INCLUSION_PROOF_DEPTH = 17`) from the
commitment to the `body_root` in that header. Together they let Bob check a sidecar *without having the block*: the
proposer signed this header, the header commits to this body, the body contains this commitment, and the blob
matches the commitment. A sidecar is self-authenticating. This is what allows sidecars to travel in parallel with
the block, on their own topics.

The gossip topics are `blob_sidecar_{subnet_id}` with `subnet_id = index % BLOB_SIDECAR_SUBNET_COUNT`. There were 6
subnets in Deneb and 9 from Electra (`BLOB_SIDECAR_SUBNET_COUNT_ELECTRA = 9`), one per possible blob. These were
subnets only in name: every node subscribed to all of them, because every node needed every blob. The spec says they
are "used solely for propagating new blob sidecars to all nodes on the networks".

Gossip validation (`validate_blob_sidecar_gossip`) follows the pattern of Chapter 19. The node IGNOREs a sidecar that
is not the first for its `(slot, proposer_index, index)`; this anti-equivocation key stops a proposer from flooding
the network with many different blobs for the same position. It REJECTs a sidecar with a bad header signature, a bad
inclusion proof or a bad KZG proof, and so on down the list.

> **Design decision: blobs as sidecars, not inside the block**
>
> - **The question.** In 2023, for Deneb: should blob data be part of the beacon block, or travel as separate
>   messages that the block only commits to?
> - **The options.** (a) Put the blobs in the block or the execution payload. (b) Send them as sidecars on their
>   own topics, each one self-authenticating through the signed header and an inclusion proof.
> - **The choice and the reason.** Sidecars. The Deneb networking FAQ gives the main reason: "forward compatibility
>   for further data increases by black-boxing `is_data_available()`: with full sharding `is_data_available()` can
>   be replaced by data-availability-sampling (DAS) thus avoiding all blobs being downloaded by all beacon nodes".
>   Two further reasons: sidecars propagate in parallel with the block, and they can be pruned after about 18 days
>   while the block is kept.
> - **If we had chosen differently.** With blobs inside the block, a 6-blob block would have been about 0.8 MB
>   larger, and every hop of block gossip would have had to receive the whole message before validating and
>   forwarding it. PeerDAS would have needed a change of the block structure instead of a new implementation of one
>   function. The cost of sidecars is real: each one repeats the 208-byte signed header and a 544-byte inclusion
>   proof, and every client must manage the case where the block and its sidecars arrive in any order. A measurement
>   across the Fulu fork points the same way, although it does not test blobs inside the block: when full blob
>   sidecars were replaced by sampled columns, the 99th percentile of block gossip arrival at one Prysm receiver fell
>   from 7,284 ms (2025-11-19 to 12-03) to 3,967 ms (2025-12-10 to 12-21, after BPO1) (StereumLabs, in the replies to
>   ethresear.ch topic 23801). StereumLabs reads this as less blob traffic competing with the block in the worst case.
> - **Status.** Mainnet since Deneb (2024-03-13) as blob sidecars, since Fulu (2025-12-03) as column sidecars. Gloas
>   (Scheduled for mainnet on 2027-01-26, section 23.10.4) drops the header and the inclusion proof again, because a
>   node then checks a column against the bid in the block.

### 23.2.4 Request/response and retention

A node that missed a sidecar, or that is syncing, fetches it with request/response (Chapter 22):
`BlobSidecarsByRange v1` (protocol ID `/eth2/beacon_chain/req/blob_sidecars_by_range/1/`, request `start_slot` and
`count`) and `BlobSidecarsByRoot v1` (a list of `BlobIdentifier(block_root, index)`).

Nodes must serve blob sidecars for `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS = 4096` epochs. One epoch is
32 slots × 12 s = 384 s, so 4,096 epochs are 4,096 × 384 s = 1,572,864 s, about 18.2 days. EIP-4844 calls this "a
much shorter delay compared to proposed ... one-year rotation times for execution payload history". Eighteen days is
long enough for a rollup's fraud-proof window and for anyone who cares to make a copy; after that, the data is no
longer the network's job.

> **Example.** Storage for a node in the EIP-4844 design. At the Electra maximum of 9 blobs per block, a node keeps
> at most 9 × 131,072 = 1,179,648 bytes per slot. The window holds 4,096 × 32 = 131,072 slots, so the worst case is
> 1,179,648 × 131,072 ≈ 154.6 GB. Actual usage was far below the maximum, but a node must be provisioned for it.

### 23.2.5 `getBlobs`: the first bridge from the pool

Soon after Cancun, client teams noticed an obvious waste. The blobs that the proposer pushes on the consensus layer
are, most of the time, already in the local execution client's pool, because they arrived there as blob
transactions seconds or minutes earlier. The Engine API therefore gained `engine_getBlobsV1`
(`execution-apis/src/engine/cancun.md`): the consensus client sends a list of versioned hashes and the execution client
returns, for each one, a `BlobAndProofV1` or `null`. Execution clients must accept at least 128 hashes per call; the
timeout is 1 s. The Deneb networking spec adds: "Honest nodes SHOULD query `engine_getBlobsV1` as soon as they receive
a valid gossip block that contains data, and import the returned blobs". A node that obtained blobs this way must
also publish the sidecars on gossip, which speeds up the spread of a block whose proposer has a slow uplink.

Chapter 13 explains the Engine API. Here the important fact is a change of direction: data availability on the
consensus layer started to rely on the execution-layer pool. Section 23.6 shows how far PeerDAS takes this.

### 23.2.6 Electra raises the numbers

Electra (EIP-7691, mainnet 2025-05-07) raised the target to 6 and the maximum to 9 blobs
(`MAX_BLOBS_PER_BLOCK_ELECTRA = 9`) and the number of blob subnets to 9. The EIP's rationale cites monitoring after
Dencun and analysis showing "that the inclusion of `IDONTWANT` messages could bring us a significant bandwidth
savings". So the second capacity step was paid for by a gossip improvement, not by a new data availability design.
The third step needed one.

## 23.3 Erasure coding: what it buys

### 23.3.1 The idea

An **erasure code** turns *k* pieces of data into *n* > *k* pieces such that some subsets of the *n* pieces are
enough to rebuild the original. A **Reed-Solomon (RS) code** is the erasure code with the best possible property:
*any* *k* of the *n* pieces are enough. Ethereum uses rate 1/2, which means *n* = 2*k*: the data is doubled, and any
half of the doubled data rebuilds all of it.

Here is why that property defeats the withholding attack. Without coding, Alice can hide one byte of a blob and
the blob is lost. With rate-1/2 coding, hiding a little does nothing: honest nodes rebuild the missing part from the
rest. To make the data unrecoverable, Alice must withhold **more than half** of the extended data. Hiding half of
the data is not subtle. A node that checks a few random pieces will almost surely hit a missing one.

The mechanism is polynomial evaluation. Read the *k* data symbols as the values p(0), ..., p(*k*-1) of the unique
polynomial p of degree below *k* that passes through them. Evaluate p at *n* points. Because the first *k* values are
the data itself, the code is **systematic**: the original data appears unchanged at the start of the code word. A
polynomial of degree below *k* is fixed by any *k* of its values (Lagrange interpolation), so any *k* of the *n*
values rebuild p and therefore the data.

### 23.3.2 A Reed-Solomon code you can check by hand

The experiment `experiments/erasure-coding/` contains a hand-sized example over the field of integers modulo 17
(GF(17)), with *k* = 3 and *n* = 6. Its real output:

```text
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
  ...
With only k-1 = 2 symbols (x = [1, 3]) the data is NOT determined: every value of p(0) fits.
  candidate data [0, 11, 15] -> consistent with p(1) = 11, p(3) = 12
  candidate data [1, 11, 9] -> consistent with p(1) = 11, p(3) = 12
  candidate data [2, 11, 3] -> consistent with p(1) = 11, p(3) = 12
  ... all 17 candidates for d[0] are consistent, so 2 symbols carry no information about it.
```

Check one line yourself. To divide by 8 modulo 17 you multiply by the inverse of 8, which is 15, because
8 × 15 = 120 = 7 × 17 + 1. So 15/8 = 15 × 15 = 225 = 13 × 17 + 4 = 4 (mod 17). Then 10 + 2 + 10 = 22 = 5 (mod 17),
and p(0) = 5 is the lost data symbol. Two data symbols and one parity symbol were erased; three survivors were enough.

The last block of output is the important one for data availability. With *k* - 1 symbols the result is not
"approximately right". It is *empty*: all 17 values of the missing symbol remain possible. Below *k* pieces you know
nothing; at *k* pieces you know everything. This sharp threshold is what sampling relies on.

> **Try it.** `cd experiments/erasure-coding && python reed_solomon.py`. Part 1b of the output does the same at the
> size of a blob, with bytes (GF(2^8)) instead of the BLS12-381 field: "Buffer 131,072 bytes -> 128 cells (262,144
> bytes). Kept a random half: 64 cells, of which 29 data and 35 parity (35 data cells lost). Rebuilt buffer
> identical to original: True. With 63 cells the decoder refuses: only 63 distinct symbols, need k = 64". The
> experiment does not implement KZG, and its speed figures describe a teaching codec in Python, not the cost of
> Ethereum's cryptography.

### 23.3.3 Why the pieces must be verifiable

Erasure coding alone has a hole. Alice could publish an extension that is *not* a correct Reed-Solomon code word:
the first half is real data, the second half is garbage. Then "any half rebuilds the whole" is false, and a node that
rebuilds from the garbage half gets garbage. Bob needs to check each piece he receives against something the block
commits to.

KZG gives this check almost for free. The blob's KZG commitment commits to the polynomial p itself, not to its first
4,096 values. A value of p at any point, including the extension points, can be proved against the same commitment
with a 48-byte proof. So an extension piece verifies exactly like a data piece, and a wrong extension piece fails
verification. This also gives a property that Chapter 40 calls **repairability**: a node that rebuilds missing pieces
can publish them, and other nodes can verify the rebuilt pieces against the original commitment without trusting the
node that rebuilt them. Keep this property in mind; it is what any replacement of KZG must keep.

### 23.3.4 Sampling: how much a node must download

Now we can define the idea that EIP-4844 prepared for. **Data availability sampling (DAS)** means that a node
downloads a few randomly chosen pieces of the extended data and checks each one against the commitment. If all
pieces arrive and verify, the node treats the data as available.

How safe is that for one node? Use the PeerDAS numbers that section 23.4 introduces: the extended data is cut into
128 columns, and any 64 rebuild everything. The worst case for Bob is an attacker who publishes as much as possible
while keeping the data unrecoverable: 63 of the 128 columns. Bob samples *s* distinct columns at random. He is fooled
only if all *s* fall into the published 63:

```text
P(fooled) = C(63, s) / C(128, s)            (a little below (63/128)^s)
```

The experiment computes this exactly and checks it by simulation. Part of its real output (Part 4a):

```text
 s  P(fooled) exact  (63/128)^s  sim (200,000)   1 in ...
--  ---------------  ----------  -------------  ---------
 1        4.922e-01   4.922e-01      4.905e-01          2
 2        2.403e-01   2.422e-01      2.384e-01          4
 4        5.584e-02   5.868e-02      5.683e-02         18
 8        2.709e-03   3.444e-03      2.770e-03        369
10        5.634e-04   8.343e-04      6.300e-04      1,775
16        3.925e-06   1.186e-05      5.000e-06    254,760
20        1.127e-07   6.960e-07      0.000e+00  8,870,975

P(fooled) < 0.001 needs s >= 10 samples (P = 5.63e-04; s-1 gives 1.24e-03)
P(fooled) < 1e-06 needs s >= 18 samples (P = 6.83e-07; s-1 gives 1.65e-06)
Fulu SAMPLES_PER_SLOT = 8: P(fooled) = 2.71e-03 = 1 in 369
```

Each extra sample roughly halves the chance of being fooled. With 8 samples, the PeerDAS minimum, a single node is
fooled in about 1 of 369 such attacks. That is not impressive for one node. The security of DAS does not come from
one node.

### 23.3.5 The network view: an attacker cannot fool many nodes

Bob is not alone. In the reference network of 10,000 nodes each node draws its own columns. Every node that the
attacker fools has seen *all* of its samples answered. So the attacker has published every column in the union of the
samples of all fooled nodes. Fooling many nodes means publishing many different columns, and as soon as 64 distinct
columns are out, anyone who collects them can rebuild the rest and publish it. The attack then fails for everybody.

The experiment shows this for 10,000 nodes that sample 8 columns each (Part 4b, real output):

```text
 s  fixed set: mean fooled  greedy targeted: fooled  upper bound (p<1e-6)  bound as % of M
--  ----------------------  -----------------------  --------------------  ---------------
 8                    27.1                       57                   127            1.27%

Columns the attacker must publish (to everyone) so that a given fraction of nodes is fooled on average:
 s         1% fooled         10% fooled         50% fooled         90% fooled
 8  74 (recoverable)   97 (recoverable)  118 (recoverable)  127 (recoverable)
```

Read the three numbers in the first row. An attacker who publishes one fixed set of 63 columns fools about 27 nodes
(0.27 %); the other 99.7 % see missing columns and reject the block. An attacker who knows which columns every node
samples, and chooses the 63 cleverly, fooled 57 nodes in the experiment's greedy attack. And a union bound over all
C(128, 63) possible sets shows that *no* choice of 63 columns fools more than 127 nodes (1.3 %), except with
probability below 10⁻⁶. The second table says the same from the other side: to fool even 1 % of the nodes on average,
the attacker must publish 74 columns, and then the data is recoverable.

EIP-7594, the PeerDAS specification, states a bound of the same kind in its security section. For mainnet
parameters and 10,000 nodes, the probability that an attacker can make the data look available to a fraction ε of
the nodes is at most:

Table 23.1 - EIP-7594 upper bound on fooling a fraction ε of 10,000 nodes (mainnet parameters)

| ε | nodes fooled | upper bound on the probability |
|---|---|---|
| 0.01 | 100 | 1 (no guarantee) |
| 0.02 | 200 | 10^-20.04 |
| 0.03 | 300 | 10^-101.55 |
| 0.04 | 400 | 10^-198.24 |
| 0.05 | 500 | 10^-306.34 |

In words: an attacker may be able to fool about 1 % of the nodes, but not 2 %. The guarantee is a property of the
network, not of a single node. The rollup that needs its data is safe, because enough honest nodes will hold or
rebuild it. One unlucky full node can still be fooled; section 23.5.3 shows why PeerDAS accepted that.

> **Common mistake.** "PeerDAS nodes download 1/16 of the data, so 15/16 could be missing." No: a block whose data
> is less than half published is rejected by about 99.7 % of nodes (fixed-set attack above), and a block whose data
> is half or more published is recoverable by anyone who collects the pieces. There is no third case. The guarantee
> depends on honest nodes actually collecting and republishing pieces, which section 23.6.4 covers.

One limit of the experiment must stay attached to these numbers. It counts a node as fooled for one block and ignores
time: late columns, reconstruction delays, and whether honest nodes really collect and re-seed released columns. It
is not a measurement of the Ethereum network; the research notes contain no measurement of PeerDAS sampling under
attack to compare it with.

## 23.4 PeerDAS: the shape of the data (Fulu/Osaka, December 2025)

### 23.4.1 From a blob to a matrix

**PeerDAS** (Peer Data Availability Sampling, EIP-7594) is the data availability design that Ethereum activated with
the Fulu/Osaka fork ("Fusaka") at epoch 411392 on 2025-12-03. The name comes from Danny Ryan's post of 2023-09-04,
"PeerDAS -- a simpler DAS approach using battle-tested p2p components". The EIP was created on 2024-01-12. The
shipped design is simpler than that first sketch, as section 23.5.3 explains.

The data layout comes from `specs/fulu/das-core.md` and the Fulu preset:

- Each blob is extended with a rate-1/2 Reed-Solomon code to `FIELD_ELEMENTS_PER_EXT_BLOB = 8192` field elements.
  The extended blob is 2 × 131,072 = 262,144 bytes (256 KiB).
- The extended blob is cut into **cells** of `FIELD_ELEMENTS_PER_CELL = 64` field elements, so a cell is
  64 × 32 = 2,048 bytes. An extended blob has 8,192 / 64 = 128 cells (`CELLS_PER_EXT_BLOB`).
- Each cell has its own 48-byte KZG **cell proof** against the blob's commitment. Any 64 of a blob's 128 cells
  rebuild the blob (`recover_cells_and_kzg_proofs`).
- Put the extended blobs of one block under each other. Row *i* is blob *i* with its extension. **Column** *j* is
  cell *j* of every blob. There are `NUMBER_OF_COLUMNS = 128` columns.

```mermaid
flowchart LR
    subgraph orig["original data (systematic)"]
        direction LR
        k0["<b>col 0</b><br/>cell 0,0<br/>cell 1,0<br/>...<br/>cell b-1,0"]
        g1["..."]
        k63["<b>col 63</b><br/>cell 0,63<br/>cell 1,63<br/>...<br/>cell b-1,63"]
        k0 ~~~ g1 ~~~ k63
    end
    subgraph ext["RS extension"]
        direction LR
        k64["<b>col 64</b><br/>cell 0,64<br/>cell 1,64<br/>...<br/>cell b-1,64"]
        g2["..."]
        k127["<b>col 127</b><br/>cell 0,127<br/>cell 1,127<br/>...<br/>cell b-1,127"]
        k64 ~~~ g2 ~~~ k127
    end
    orig ~~~ ext
```

Each box is one column of the matrix for a block with *b* blobs. Cell *i*,*j* is cell *j* of blob *i*. So row *i*,
read from left to right across all the boxes, is blob *i* plus its extension, and column *j* is cell *j* of every
blob. Columns 0 to 63 hold the original data; columns 64 to 127 hold the extension. One cell is 2,048 bytes, and it
travels with a 48-byte proof.

The extension is only horizontal: each row is extended, columns are not. This is "1D" PeerDAS. The unit of sampling,
custody and gossip is the column. Because every row is a separate RS code word, a node that holds any 64 full
columns holds 64 cells of every row and can rebuild the whole matrix (das-core, "Reconstruction and cross-seeding").

### 23.4.2 The column sidecar on the wire

The gossip message for one column is the `DataColumnSidecar` (`specs/fulu/das-core.md`):

| `DataColumnSidecar` field | Type | Bytes (*b* blobs) |
|---|---|---|
| `index` | `ColumnIndex` | 8 |
| `column` | `List[Cell, 4096]` | b × 2,048 |
| `kzg_commitments` | `List[KZGCommitment]` | b × 48 (all) |
| `kzg_proofs` | `List[KZGProof]` | b × 48 (per cell) |
| `signed_block_header` | `SignedBeaconBlockHeader` | 208 |
| `kzg_commitments_inclusion_proof` | `Vector[Bytes32, 4]` | 128 (whole list) |

Compare with the blob sidecar. The inclusion proof now has depth 4 (`KZG_COMMITMENTS_INCLUSION_PROOF_DEPTH = 4`)
because it proves the whole commitment list at once, not one commitment. Each column carries all *b* commitments,
because a cell is checked against the commitment of its own row. The list bound of 4,096 is an SSZ limit, not a
usage limit; gossip validation rejects a sidecar with more commitments than the `max_blobs_per_block` returned by
`get_blob_parameters(epoch)`.

> **Example.** Column size at the current mainnet maximum of 21 blobs (BPO2, section 23.7). The cells and proofs are
> 21 × (2,048 + 48) = 44,016 bytes. The commitments add 21 × 48 = 1,008 bytes; the header, the proof and the index
> add 208 + 128 + 8 = 344 bytes. Total about 45.4 KB per column before SSZ offsets and compression. All 128 columns
> together carry cells and proofs of 128 × 44,016 = 5,634,048 bytes, about 5.6 MB, against 21 × 131,072 =
> 2,752,512 bytes of raw blob data. The extension doubles the data, and the proofs add 48 / 2,048 ≈ 2.3 % more.
> Without the proofs, the 128 columns hold 128 × 21 × 2,048 = 5,505,024 bytes of cells, exactly twice the raw data.

Gossip runs on 128 topics `data_column_sidecar_{subnet_id}` with `subnet_id = column_index % 128`
(`DATA_COLUMN_SIDECAR_SUBNET_COUNT = 128`), so on mainnet one subnet carries exactly one column. Validation
(`validate_data_column_sidecar_gossip`) follows the blob sidecar rules, with the anti-equivocation key
`(slot, proposer_index, index)` and a batch check of all cell proofs (`verify_cell_kzg_proof_batch`). All 128
sidecars of a block share the header and the inclusion proof, so clients may cache that check per block. Measured
costs are small: the 95th percentile of column gossip verification was 8.8 ms in Lighthouse, 9.8 ms in Teku and
13.1 ms in Grandine (StereumLabs data in the replies to ethresear.ch topic 23801).

### 23.4.3 Who computes the cell proofs

Computing 128 cell proofs per blob is expensive. It uses the Feist-Khovratovich amortised method (FK20). Verifying
them is cheap. If the proposer had to compute them for every blob of its block, the work would sit on the critical
path of every slot. So Osaka moved the work to the sender of the blob transaction. The pool wrapper became
`rlp([tx_payload_body, wrapper_version, blobs, commitments, cell_proofs])` with `wrapper_version = 1` and 128 cell
proofs per blob (Chapter 11). The blobs travel unextended; anyone can recompute the extension cells, but the proofs
come with the transaction. The Engine API follows: `engine_getPayloadV5` returns a `BlobsBundleV2` whose `proofs`
list holds `CELLS_PER_EXT_BLOB` × (number of blobs) cell proofs. The proposer only computes the cells
(`compute_cells`), which is fast, and builds the 128 sidecars with `get_data_column_sidecars_from_block`
(`specs/fulu/validator.md`).

> **Design decision: sender-computed cell proofs and the 6-blob cap per transaction**
>
> - **The question.** For Osaka (2025): who computes the 128 cell proofs of each blob?
> - **The options.** (a) The proposer or builder, when it builds the block. (b) The sender of the blob transaction,
>   before it enters the pool.
> - **The choice and the reason.** The sender. EIP-7594: "computing the cell proofs for a blob is an expensive
>   operation, which a block producer would have to repeat for many blobs. Since proof verification is much cheaper
>   than proof computation, and the proof size is negligible compared to cell size, we instead require blob
>   transaction senders to compute the proofs themselves." The same EIP caps a transaction at 6 blobs.
> - **If we had chosen differently.** With builder-side proofs, a block with 21 blobs would need 21 × 128 = 2,688
>   proofs computed between the moment the builder picks the transactions and the moment it publishes the block,
>   in the most time-critical seconds of the slot. Sender-side proofs move this work out of the slot, but they broke
>   something: transactions signed in the old EIP-4844 wrapper format stopped propagating after Osaka (a Discord
>   report of 2025-11-17, "unexpected eip-4844 sidecar after osaka"). The pool messages also became larger: 128
>   proofs × 48 bytes = 6,144 bytes of proofs per blob instead of one 48-byte proof, about 4.7 % of the blob.
> - **Status.** Mainnet since Osaka (2025-12-03).

## 23.5 PeerDAS for the home node

We now follow the Lisbon home node through one slot: first as a plain full node without validators, then as the
home validator it really is.

### 23.5.1 What it custodies

The **custody** of a node is the set of columns it must download, store for the retention window and serve to peers.
Custody is counted in **custody groups**: `NUMBER_OF_CUSTODY_GROUPS = 128`. A group maps to columns by
`compute_columns_for_custody_group(g)`, which returns `[128 × i + g for i in range(columns_per_group)]`; with 128
columns and 128 groups, group *g* is column *g*. The two concepts are separate so that the number of columns can grow
later without changing how custody is counted.

Which groups? The node computes them from its node ID with a public function (`specs/fulu/das-core.md`):

```python
def get_custody_groups(node_id: NodeID, custody_group_count: Uint64) -> Sequence[CustodyIndex]:
    assert custody_group_count <= NUMBER_OF_CUSTODY_GROUPS
    # Skip computation if all groups are custodied
    if custody_group_count == NUMBER_OF_CUSTODY_GROUPS:
        return [CustodyIndex(index) for index in range(NUMBER_OF_CUSTODY_GROUPS)]
    current_id = Uint256(node_id)
    custody_groups: list[CustodyIndex] = []
    while len(custody_groups) < custody_group_count:
        custody_group = CustodyIndex(
            bytes_to_uint64(sha256(uint_to_bytes(current_id))[0:8]) % NUMBER_OF_CUSTODY_GROUPS
        )
        if custody_group not in custody_groups:
            custody_groups.append(custody_group)
        if current_id == UINT256_MAX:
            # Overflow prevention
            current_id = Uint256(0)
        else:
            current_id += 1
    assert len(custody_groups) == len(set(custody_groups))
    return sorted(custody_groups)
```

The function hashes the node ID, then the node ID plus one, and so on, and keeps each new group it finds. Two
properties follow. First, anyone who knows a peer's node ID and its group count can compute the peer's custody. A
peer that fails to serve a column it must hold can be downscored: "a node knows exactly what a peer should be able to
respond to" (`fulu/p2p-interface.md`). Second, a larger count only *adds* groups to the ones a smaller count
produces. A peer that does not know your count can still assume the first `CUSTODY_REQUIREMENT` groups.

How many groups? Table 23.2 lists the rules (`fulu/validator.md`, `configs/mainnet.yaml`).

Table 23.2 - Custody and sampling parameters on mainnet

| Parameter | Value | Meaning |
|---|---|---|
| `CUSTODY_REQUIREMENT` | 4 groups | minimum for every node |
| `VALIDATOR_CUSTODY_REQUIREMENT` | 8 groups | minimum for a node with at least one validator attached |
| `BALANCE_PER_ADDITIONAL_CUSTODY_GROUP` | 32 ETH | one more group per 32 ETH of attached effective balance |
| `SAMPLES_PER_SLOT` | 8 groups | minimum a node samples per slot |
| `MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS` | 4,096 epochs | serving window, about 18 days |

For a node with validators the requirement is `min(max(total_balance // 32 ETH, 8), 128)`, computed from the latest
finalised state. A node with 4,096 ETH or more attached custodies all 128 groups. A node that custodies all columns is
a **supernode**; any node may also choose to be one. A raised count SHOULD be advertised at once; a lowered count
SHOULD NOT be advertised. The node keeps its highest count, also across restarts, so that peers can rely on it.

> **Example.** The home node without validators custodies 4 groups. With one validator of 32 ETH it custodies
> max(32 / 32, 8) = 8 groups. With ten 32-ETH validators, 320 / 32 = 10 groups. A staking operator with 4,096 ETH
> behind one beacon node, for example 128 validators of 32 ETH or two consolidated validators of 2,048 ETH
> (EIP-7251), runs a supernode.

### 23.5.2 Which subnets it joins, and how peers find it

A node subscribes to the column subnets of the groups it samples, so the home validator joins 8 of the 128
`data_column_sidecar_{subnet_id}` topics. It advertises its custody group count in two places: the ENR key `cgc`
(a big-endian integer without leading zeros, required once `FULU_FORK_EPOCH` is set) and the field
`custody_group_count` in `MetaData v3` (`fulu/p2p-interface.md`). Chapter 18 explains ENR keys and discovery. With
`cgc` and the node ID from the Ethereum Node Record (ENR), any node can compute which columns a discovered peer
custodies before it connects. Clients MAY reject peers whose `cgc` is below `CUSTODY_REQUIREMENT`.

The node needs peers on its 8 subnets, and for request/response it wants peers that together hold every column. How
many random peers does that take? The experiment answers with the spec's custody function on random node IDs
(Part 4c, real output):

```text
 c  peers for 99%  P at that  P one fewer  sim (1000)  P with 100 peers  rule of thumb
--  -------------  ---------  -----------  ----------  ----------------  -------------
 4            298     0.9901       0.9898       0.991          0.002724            302
 8            147     0.9903       0.9897       0.994            0.8165            151
16             71     0.9903       0.9889       0.993            0.9998             76
64             14     0.9922       0.9845       0.995                 1             19
```

If every peer custodied only the minimum of 4 columns, a node would need 298 random peers to have every column
within reach with 99 % probability; with the reference 100 peers the chance is 0.3 %. At 8 columns per peer, 100
peers give 82 %. Random peering is not enough. This is why `cgc` sits in the ENR: a node chooses peers by their
custody, and a single supernode peer covers all columns alone.

> **Design decision: custody as a public function of the node ID, scaled by stake**
>
> - **The question.** For Fulu: how does each node learn what to store, and how do others learn what it stores?
> - **The options.** (a) A random, private choice per node, discovered by asking. (b) A public, deterministic
>   function of the node ID, with the count advertised in the ENR and `MetaData`. And for the count: the same for all
>   nodes, or growing with attached stake.
> - **The choice and the reason.** (b), with a count that grows with stake. A public function lets every peer check
>   custody without extra messages, and lets discovery find peers for every column by filtering ENRs. Scaling with
>   stake follows EIP-7594's rationale that "nodes with more resources can contribute to a more stable backbone".
>   The prefix property lets a node raise its count without changing its existing groups.
> - **If we had chosen differently.** With private random custody, a node would need an extra round trip per peer to
>   learn what the peer holds, and scoring a peer for not serving a column would be impossible: the peer could
>   always say "not mine". The price of the public function is privacy: an attacker knows exactly which columns each
>   node samples and can target one node by publishing exactly its columns (section 23.5.3). On stake scaling, a
>   proposal to require one group per 128 ETH instead of 32 ETH (consensus-specs PR #4477, which would have moved
>   the supernode threshold from 4,096 to 16,384 ETH) was closed unmerged in August 2025; the reasons are not in
>   our sources.
> - **Status.** Mainnet since Fulu (2025-12-03).

### 23.5.3 What it samples

Each slot the node downloads `sampling_size = max(SAMPLES_PER_SLOT, custody_group_count)` groups, namely
`get_custody_groups(node_id, sampling_size)`. Its custody is a subset of what it samples. "Sampling is considered
successful if the node manages to retrieve all selected columns" (das-core, "Custody sampling"). A plain full node
custodies 4 and samples 8 columns; the home validator custodies and samples the same 8.

Note what is missing: there is no separate random query to peers. The node samples by being subscribed to its 8
subnets and receiving the columns by gossip, with request/response as a fallback for columns it did not get. This is
**subnet sampling**, also called custody sampling. The alternative, **peer sampling**, means asking random peers for
random samples by request/response, ideally different samples each slot that nobody can predict. The first PeerDAS
sketch of 2023 had both: custody of rows and columns, plus about 75 peer-sampled samples per slot as example values.
Fulu shipped subnet sampling only.

> **Design decision: subnet sampling only; peer sampling dropped from Fulu**
>
> - **The question.** In July 2024, while PeerDAS devnets struggled: should the fork choice depend on random peer
>   sampling by request/response, or only on the columns a node gets from its subnets?
> - **The options.** (a) PeerDAS as first sketched: custody plus peer sampling. (b) Peer sampling that gates only a
>   "trailing" fork choice. (c) Subnet sampling only, with a higher sample count to compensate. This is
>   **SubnetDAS**, the design of Francesco D'Amato and Ansgar Dietrichs (ethresear.ch topic 17169, October 2023).
> - **The choice and the reason.** (c). D'Amato argued on the research Discord (2024-07-31) that "the current
>   protocol minus peer sampling is precisely SubnetDAS, where custody = subnet sampling", and proposed raising
>   full-node sampling to 8: "with 8 out of 128 we still get an 8x bandwidth reduction". He also argued that in the
>   catastrophic case peer sampling "does not actually offer much stronger protection", because the queries have no
>   anonymous routing; its main strength "is actually just that it's more efficient in bandwidth". Practice pointed
>   the same way: an early PeerDAS devnet died, likely because nodes could not get custody columns from peers.
> - **If we had chosen differently.** With peer sampling, a node could download fewer bytes and its samples could be
>   secret per slot, so an attacker could not target one node by publishing only its columns. But every slot would
>   depend on dozens of request/response round trips to random peers finishing before the attestation deadline, and
>   on those peers holding the right columns. With subnet sampling the samples are public and linkable. This weakens
>   the guarantee for a *single* full node (the SubnetDAS post accepts this as the price of a simple intermediate
>   design) but not the network-wide guarantee of section 23.3.5. Sampling 8 columns costs twice the custody
>   minimum of 4.
> - **Status.** Mainnet since Fulu as subnet sampling. Peer sampling remains a possible later optimisation that
>   clients could adopt one by one (Idea).

### 23.5.4 The bytes, per slot and in storage

> **Example.** The home validator samples 8 columns. At 21 blobs per block it receives at least
> 8 × 44,016 = 352,128 bytes of cells and proofs per slot, about 352 KB, against 2,752,512 bytes for all raw blobs.
> That is 0.128 of the raw data: the "1/8 of the total data" of EIP-7594, plus proofs. Gossip duplicates come on top:
> with mesh degree 8, a node receives about three copies of a message by ProbeLab's model (Chapter 19). Upload is
> the harder side. In the worst case the node forwards each of its 8 columns to 7 mesh peers:
> 8 × 7 × 44,016 ≈ 2.46 MB, about one second of the whole 20 Mbit/s (2.5 MB/s) uplink. IDONTWANT and peers that
> already got the column elsewhere reduce this in practice. Compare section 23.1.2: at 72 blobs the same node would
> sample 8 × 72 × 2,096 ≈ 1.2 MB instead of downloading 9.4 MB.

Storage follows the same factor. The serving window is 4,096 epochs, which is 131,072 slots. At 21 blobs in every
slot, 8 columns need 352,128 × 131,072 ≈ 46.2 GB. At the usage seen in 2026, about 4 blobs per slot, it is
8 × 4 × 2,096 × 131,072 ≈ 8.8 GB. A supernode at 21 blobs per slot needs 5,634,048 × 131,072 ≈ 738 GB. Compare
section 23.2.4: in the EIP-4844 design every node needed up to 155 GB at only 9 blobs.

### 23.5.5 What it serves

The node answers two request/response protocols (`fulu/p2p-interface.md`; Chapter 22 explains the framing):

- `DataColumnSidecarsByRange v1` (`/eth2/beacon_chain/req/data_column_sidecars_by_range/1/`), request
  `(start_slot, count, columns: List[ColumnIndex, 128])`. The response holds at most `count × 128` sidecars in
  `(slot, column_index)` order. If the node includes any column of a block, it must include all requested columns
  of that block. It must serve the range `[max(current_epoch - 4096, FULU_FORK_EPOCH), current_epoch]`. A node that
  cannot answers `3: ResourceUnavailable` and may be downscored.
- `DataColumnSidecarsByRoot v1`, request a list of `DataColumnsByRootIdentifier(block_root, columns)` with at most
  `MAX_REQUEST_BLOCKS_DENEB = 128` entries, so at most 128 × 128 = 16,384 sidecars.

A node that starts from a checkpoint must backfill its custody columns over the whole window. A node that raises its
custody count has the same problem in a smaller form: it advertises the new count at once but does not hold the old
columns of its new groups. `Status v2` therefore adds `earliest_available_slot`, so that peers know from which slot it
can serve and do not downscore it. This came out of a breakout call in June 2025, after client developers warned of
a "downscoring spree". The old `BlobSidecarsByRange` and `BlobSidecarsByRoot` stay only until
`FULU_FORK_EPOCH + MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS`; the `blob_sidecar_{subnet_id}` topics ended at Fulu.

### 23.5.6 The home node's slot, step by step

```mermaid
flowchart TD
    P["<b>before t = 0</b><br/>EL pool already holds<br/>most blob transactions<br/>of the slot"]
    A["<b>t = 0</b><br/>proposer Alice publishes<br/>block N (with<br/>blob_kzg_commitments)"]
    B["<b>t ≈ 0-1 s</b><br/>block arrives, CL calls<br/>engine_getBlobsV2<br/>(versioned hashes)"]
    Y["build its columns itself<br/>and publish them<br/>on its 8 subnets"]
    W["wait for gossip<br/>on 8 subnets"]
    C["<b>t ≈ 0-3 s</b><br/>columns arrive<br/>on the 8 subnets"]
    C2["batch-verify cell proofs<br/>and forward the columns<br/>to mesh peers"]
    D["<b>t &lt; 4 s</b><br/>is_data_available(<br/>block N): all 8 sampled<br/>columns present"]
    V["<b>t = 4 s</b><br/>attestation deadline:<br/>vote for block N<br/>only if available"]
    L["<b>later</b><br/>keep the 8 columns for<br/>4,096 epochs, serve<br/>them by req/resp"]
    P --> A --> B
    B -- "all blobs local" --> Y --> C
    B -- "any blob missing" --> W --> C
    C --> C2 --> D --> V --> L
```

The picture follows the home validator in Lisbon (cgc = 8) through slot N, from top to bottom; t is the time in
seconds from the start of the slot. After the `getBlobs` call the path splits: the node builds the columns itself if
its pool has every blob, and waits for gossip if any blob is missing.

The timings are schematic; Chapter 16 gives the real deadlines. The step that changes most in practice is the
`getBlobs` step, and section 23.6 explains why.

## 23.6 PeerDAS for a node that proposes

### 23.6.1 Building the columns

Now the home validator is chosen to propose slot N. Its consensus client asks the execution client for a payload
(`engine_getPayloadV5`) and receives the transactions plus a `BlobsBundleV2`: blobs, commitments and the senders'
cell proofs. It computes the 128 cells of each blob, puts the commitments into the block body
(`blob_kzg_commitments`), signs the block, and builds the 128 `DataColumnSidecar`s with
`get_data_column_sidecars_from_block`. Then it must publish the block and all 128 columns, although it subscribes to
only 8 of the column topics itself. For the other 120 it publishes to peers on those topics (gossipsub fanout,
Chapter 19).

### 23.6.2 The uplink problem

> **Example.** At 21 blobs, the 128 columns carry 5,634,048 bytes of cells and proofs. If the proposer sends one
> copy of every column to one peer, that is 5.6 MB, or 5,634,048 / 2,500,000 ≈ 2.3 s of the home uplink at 20 Mbit/s.
> If it sends every column to 8 peers, as a gossip publish to a full mesh would, it is 8 × 5.6 MB ≈ 45 MB, or about
> 18 s: longer than the slot. For comparison, in the EIP-4844 design at 9 blobs, sending every 131,928-byte blob
> sidecar to 8 peers was 8 × 9 × 131,928 ≈ 9.5 MB, about 3.8 s.

So PeerDAS made the proposer's problem worse in one respect: the extension doubles what leaves the proposer. The
order of sending matters a lot. If the proposer sends the first copy of *every* column before any second copy, the
whole network has all the data after about 2.3 s of upload, and the peers do the rest of the spreading. This is the
idea of **batch publishing** (Codex team, ethresear.ch topic 21713, February 2025): when the publisher's uplink is the
bottleneck, give priority to first copies. The research notes do not confirm which clients implement it.

The bigger relief comes from a different source: most nodes do not need the proposer's columns at all.

### 23.6.3 Distributed blob publishing: the pool feeds the consensus layer

Recall section 23.2.2: blob transactions are fully replicated in the execution-layer pools before they are included.
Measurements before Fulu show how much that is:

- ProbeLab (mainnet, 2025-03-01 to 03-15): 81.91 % of blob transactions were public before their slot, 14.5 % were
  never public (sent privately to builders), 4.12 % became public only after the slot started
  (ethresear.ch topic 22147).
- ProbeLab (May 2025, a home NUC running Prysm and Nethermind): `engine_getBlobsV1` returned all blobs of a block in
  76.6 % of cases in under 100 ms; of the partial results, 98 % missed only one blob (ethresear.ch topic 22475).
- Csaba Kiraly (May 2025): in about 60 % of blocks all blobs had been public, and then `getBlobs` "works almost
  perfect" (ethresear.ch topic 22329).

Fulu turned this into a rule, added by consensus-specs PR #4183 (March 2025): "Honest nodes SHOULD query
`engine_getBlobsV2` as soon as they receive a valid `beacon_block` or `data_column_sidecar` from gossip. If ALL blobs
matching `kzg_commitments` are retrieved, they should convert the response to data columns", and publish the columns
on the subnets they are subscribed to. The node SHOULD skip KZG verification of blobs from its own execution client.
The helper `get_data_column_sidecars_from_column_sidecar` rebuilds all sidecars from any one received sidecar (for
the header and inclusion proof) plus local cells and proofs. The stated purpose is to "increase the likelihood of
incorporating and attesting to the last block when its proposer is not able to publish data columns on time". This
is **distributed blob publishing**: thousands of nodes become publishers of the same columns at once, each on its own
subnets. In Kiraly's words, "the block builder doesn't even have to send out the blobs, just the block".

`engine_getBlobsV2` (`execution-apis/src/engine/osaka.md`) returns `BlobAndProofV2 { blob, proofs }` with the 128
cell proofs of each blob, and it is all-or-nothing: "Client software **MUST** return `null` in case of any missing or
older version blobs". All-or-nothing fits a world of whole columns: a column needs a cell from *every* blob, so in
Fulu a partial answer cannot complete any column. Section 23.10.1 shows how that changes.

> **Design decision: rely on the execution-layer pool for blob data**
>
> - **The question.** From 2024 (Deneb `getBlobsV1`) to 2025 (Fulu distributed publishing): should the consensus
>   layer get blob data only from its own gossip, or also from the execution-layer pool, which already holds most of
>   it?
> - **The options.** (a) Consensus-layer gossip only; the proposer pushes everything. (b) Use the local pool as a
>   cache (`getBlobsV1`, per blob). (c) Use it as a source of publication: build and publish columns from local blobs
>   (`getBlobsV2`, all or nothing). Later variants: partial answers (`getBlobsV3`) and cells (`getBlobsV4`).
> - **The choice and the reason.** (c) in Fulu. The measurements above show that the data has usually crossed the
>   network already; sending it again on the critical path wastes the slot's scarcest resource, the proposer's
>   uplink. Distributed publishing also lets proposers with low upload include more blobs.
> - **If we had chosen differently.** With gossip only, the 2.3 s minimum upload of the example above would sit on
>   every home proposer's critical path at 21 blobs, and more at higher counts. The reliance has costs too. The pool
>   is an execution-layer structure with its own full replication: on a Fusaka devnet at high blob counts the
>   average download of the execution layer was about 4-5 times that of the consensus layer (EIP-8070, Motivation).
>   Private blobs (14.5 % of transactions in the March 2025 data) never benefit, and with the all-or-nothing
>   `getBlobsV2` one private blob wastes all the local data for that block. `getBlobs` latency also moved onto the
>   forwarding path: on devnets, calls took 100-500 ms, against about 1 ms in an in-memory benchmark (Discord, May
>   2026).
> - **Status.** `getBlobsV1` mainnet since Deneb; `getBlobsV2` and distributed publishing mainnet since Fulu
>   (2025-12-03). `getBlobsV3` is specified in the Osaka Engine API document and partly implemented; `getBlobsV4`
>   belongs to the sparse blobpool (section 23.10.2).

### 23.6.4 Reconstruction and supernodes

What if some columns never arrive, because the proposer was slow or malicious? The erasure code answers. A node that
holds at least 50 % of the columns SHOULD rebuild the full matrix with `recover_matrix` (das-core, "Reconstruction
and cross-seeding"). It MAY wait a random delay first, so that not every node burns CPU at the same moment. It MUST
then treat the rebuilt columns as if received from the network, MUST send them to its mesh peers on the subnets it is
subscribed to, and SHOULD announce them on other subnets through gossip (IHAVE). This is **cross-seeding**.

Only a node with 64 or more columns can do this, and the home node has 8. So the network depends on high-custody
nodes. The Fulu networking spec says: "In order to reconstruct missing data, there must be at least one supernode on
the network", and expects "many (hundreds) of supernodes on mainnet". The RowDAS post of September 2026 estimates
"2000+" nodes with 64 or more columns, mostly staking nodes with large attached balances and nodes of layer-2
operators that need all blobs.

The cost is that reconstruction is not shared. Every high-custody node rebuilds every missing blob alone. Csaba
Kiraly measured 162 ms of CPU for one blob recovery with real KZG; at 32 blobs that is 5.2 s of CPU time per
reconstructor per slot when every blob needs recovery, and up to about 20 s at 128 blobs (ethresear.ch topic 25897).
Recoveries run in parallel, so this is load, not latency, but it grows linearly with the blob count and it is
repeated on 2,000 machines. Section 23.10.3 shows the proposed repair.

> **Design decision: subnets of gossip for dispersal, not a distributed hash table**
>
> - **The question.** Before PeerDAS (2023-2024): how do samples get from the builder to the nodes that must hold
>   them, and how does a node find a sample?
> - **The options.** (a) A Kademlia distributed hash table (DHT), as in the original Danksharding networking idea:
>   the builder seeds samples to the nodes closest to each sample's key, and samplers look them up. (b) Gossipsub
>   topics, one per column, with deterministic custody so that peers can be found by discovery.
> - **The choice and the reason.** (b). Simulations by the Codex team, calibrated on the IPFS DHT (ethresear.ch topic
>   18732 and arXiv 2402.09993, February 2024), found that looking up 70-80 samples took "a couple of seconds", but
>   seeding a 256 × 256 block of about 262,000 samples from one builder "was problematic in the timeline of one
>   slot"; "just seeding tens of thousands of samples ... already took several minutes". PeerDAS aimed to "reuse well
>   known, battle-tested p2p components" and to keep the work of an honest node "in the same realm as 4844
>   (downloading < 1MB per slot)" (Ryan, topic 16541). SubnetDAS called subnets "a tried and tested piece".
> - **If we had chosen differently.** A DHT would have given random, cheap lookups and fine-grained samples, which
>   suits peer sampling. It would also have put a multi-round lookup protocol with known eclipse problems
>   (Chapter 4) on the critical path, and by the Codex numbers the builder could not have seeded a block within a
>   slot. Gossip subnets have their own cost: push gossip with mesh degree 8 multiplies column bandwidth by the
>   duplicate factor, which motivates IDONTWANT, announcement-based gossip, batch publishing, partial messages and
>   coded broadcast. The das-core FAQ notes that the number of subnets "doesn't really matter"; their stability
>   depends on node count and churn.
> - **Status.** Mainnet since Fulu (2025-12-03). The DHT approach is abandoned for Ethereum's DAS.

## 23.7 Changing capacity without a full fork: BPO forks

PeerDAS made higher blob counts possible but did not raise them. Fulu activated with the Electra limits of target 6
and maximum 9. The increases came from **blob-parameter-only (BPO) forks** (EIP-7892): forks that change nothing
except blob limits, defined in configuration. On the consensus layer the config holds a `BLOB_SCHEDULE` list of
`{EPOCH, MAX_BLOBS_PER_BLOCK}` entries; `get_blob_parameters(epoch)` returns the latest entry at or before the epoch
(`fulu/beacon-chain.md`). On the execution layer each BPO has a `target`, a `max`, a `baseFeeUpdateFraction` and an
activation time.

Mainnet's schedule (`configs/mainnet.yaml`):

Table 23.3 - Blob limits on mainnet

| Fork | Date | Epoch | Target / max blobs per block |
|---|---|---|---|
| Deneb/Cancun | 2024-03-13 | 269568 | 3 / 6 |
| Electra/Prague | 2025-05-07 | 364032 | 6 / 9 |
| Fulu/Osaka | 2025-12-03 | 411392 | 6 / 9 (unchanged) |
| BPO1 | 2025-12-09 | 412672 | 10 / 15 |
| BPO2 | 2026-01-07 | 419072 | 14 / 21 |

The consensus config lists only the maximum; the targets live in the execution-layer blob schedule. The hard-fork
meta EIPs for the two steps, EIP-8134 (BPO1) and EIP-8135 (BPO2), both Final, give target 10 and maximum 15 for
BPO1 (base fee update fraction 8,346,193) and target 14 and maximum 21 for BPO2 (11,684,671). A MigaLabs report
(ethresear.ch topic 23853) writes that BPO1 raised the target "from 6 to 12"; that figure is wrong.

A BPO fork must still separate the network cleanly, because nodes with different blob limits validate columns
differently. From Fulu, `compute_fork_digest` mixes the blob parameters into the 4-byte fork digest:
`xor(base_digest, sha256(uint_to_bytes(epoch) + uint_to_bytes(max_blobs_per_block)))[:4]`. Every BPO therefore
changes all gossip topic names and the `Status` digest, without a new fork version. A new ENR key `nfd` (next fork
digest) announces the coming digest; the spec states that `nfd` mismatches do not cause disconnects (Chapter 18).

> **Design decision: blob-parameter-only forks**
>
> - **The question.** For Fulu (2025): how should blob capacity be raised once PeerDAS is live?
> - **The options.** (a) Regular hard forks. (b) On-chain voting, like the gas limit. (c) Config-only BPO forks.
> - **The choice and the reason.** (c). EIP-7892: "a typical hard fork implementation requires thousands of lines of
>   boilerplate"; BPO parameters can be tested without code changes; on-chain voting is too slow (the "gas limit
>   increase to 36M took nearly a year").
> - **If we had chosen differently.** With regular forks, each capacity step would wait for a fork slot on the
>   roadmap, months apart. With on-chain voting, capacity could drift up faster than client networking can carry,
>   without coordination; it would also give no clean network partition at the change. The cost of BPOs is a
>   topic-name change at each step and the `nfd` machinery.
> - **Status.** Mainnet since Fulu; used twice (2025-12-09, 2026-01-07). On 23 December 2026 the schedule in
>   `configs/mainnet.yaml` has no third entry.

**The same idea for gas.** EIP-8261 copies the mechanism for the gas limit, with one large difference. The configuration
gets a `GAS_LIMIT_SCHEDULE`, and its first entry for mainnet is 200,000,000 gas from epoch 505,600, the start of
Glamsterdam on 26 January 2027. It is a default for validators and not a rule: a block with another gas limit stays
valid, and the schedule is not part of the fork digest. The limit moves by at most 1/1024 of its value per block. If
every proposer follows the schedule, it climbs from 60 to 200 million gas in about 1,230 blocks, a little over four
hours (our arithmetic: ln(200/60) / ln(1 + 1/1024)).

For blobs this matters because the execution payload uses the same uplinks. Csaba Kiraly's model of 23 December 2026
puts a median payload at a 200 million limit at about 1.06 MB, block access list included, and the largest one that
compression cannot shrink at about 5.6 MB. The 8 columns of a home node at 21 blobs are 0.35 MB per slot, one copy
each. So from Glamsterdam the payload, not the blobs, can be the largest object of a slot for this node.

## 23.8 What was measured

Three public studies looked at PeerDAS on mainnet in its first two months. Read their numbers with their dates: they
describe December 2025 and January 2026 (MigaLabs also uses October and November 2025 as a baseline), before the
gossip improvements of section 23.10.

**Chainbound** (ethresear.ch topic 23801, 2026-01-05) compared block validation latency and attestation rates before
and after PeerDAS, using Xatu data, on mainnet (BPO1) and on the Hoodi test network (BPO2):

- Block validation latency grows about linearly with the blob count, before and after PeerDAS. With PeerDAS, the
  median and 75th percentile improved by 100-200 ms. The unluckiest 1 % got worse: the 99th percentile was above
  5 s for 9 or more blobs, and reached 12.4 s at 15 blobs.
- The failed-attestation rate rose with the blob count after PeerDAS. Its 75th percentile was stable at about 0.6 %
  before PeerDAS; after, it rose from 0.9 % to 1.8 % with the blob count. The 95th percentile rose from 2.4 % for 1
  blob to 7 % for 15 blobs.
- On Hoodi at BPO2, the 99th percentile of validators that did not attest to a block rose from 11 % at 14 blobs to
  37 % at 21 blobs. Many Hoodi nodes did not receive "enough blob columns to verify blocks".

**StereumLabs**, in replies to the same topic, reported the effect across the fork at one Prysm receiver: the 99th
percentile of block gossip arrival fell from 7,284 ms to 3,967 ms, and for non-supernodes received bytes fell by
about 60 % while CPU rose by about 30 %. Teku's block import delay rose from 286 ms to 339 ms.

**MigaLabs** (ethresear.ch topic 23853, 2026-01-15) measured missed-slot rates by blob count from 1 October 2025 to
mid-January 2026, so counts above 15 could occur only after BPO2 on 2026-01-07. The rate was about 0.5 % for 0-15
blobs, but 0.77 % to 1.79 % for 16-21 blobs. The sample at high counts was small, 165 to 259 slots per blob count from
16 to 21 out of more than 750,000. The median blobs per slot
*fell* from 6 to 4 after BPO1. MigaLabs recommended no further BPO until the high-blob miss rates normalise and demand
appears. Demand stayed low: client developers quoted 3.9 blobs per slot in June 2026 and "below 5 blobs/block on
average" in October 2026.

What do these numbers mean? The common reading is: PeerDAS made the typical node cheaper and the block faster, as
designed, but the tail at high blob counts got worse. Columns depend on more parties than whole blobs did (the
proposer's uplink, `getBlobs`, the subnets, the supernodes), and the slowest of them sets the tail. Chainbound
proposed a seeding network of supernodes; client teams chose to cut duplicates and wasted bytes first. The debate
about capacity is open. One side argues for preparing for "latent/unrealized demand"; another for proving that "the
network can handle the pressure at a sustained high bandwidth level"; a networking researcher replied that capacity
"when need arises requires networking changes" made in advance (Discord, 2025-11 and 2026-10). Evidence that would
settle it: tail latency and missed-slot rates at 21 blobs after the improvements of section 23.10 are deployed.

## 23.9 The roads not taken

PeerDAS is the third design in a line that started with full Danksharding. Knowing the designs that lost helps you
read the proposals that come back.

**Two-dimensional Danksharding.** The original plan extended the data in both directions: a 2D Reed-Solomon code
over rows and columns (K = 256 and N = 512 per dimension in the Codex team's description), with small cells as
samples. In 2D, a node can repair any row or any column from half of it, so repair can happen everywhere in the
network on small pieces. Francesco D'Amato's roadmap of December 2023 ("From 4844 to Danksharding", ethresear.ch topic
18046) split the way into stages: EIP-4844 first, then 1D PeerDAS, then 2D. FullDAS (Kiraly, Bautista-Gomez and
Ryajov, May 2024, topic 19529) is the most detailed networking design for 2D. It starts from "Danksharding was planned
for 32MB blocks, but our current networking stack can't handle that", separates dispersal (cell-level messages,
row and column cross-forwarding, in-network repair) from sampling, and argues that "2D encoding ... is required for
in-network-repair". FullDASv2 (topic 22477) aims at "200+" blobs and concludes that "raw bandwidth is not the main
concern ... it is per-message processing and signalling overhead". FullDAS calls the delivery of each node's own
samples, instead of the whole block, **sampled diffusion**. SEACAST, Kiraly's broadcast design of October 2026, treats
the broadcast of a payload as the special case of sampled diffusion in which every node wants the whole object
(Chapter 35, Section 35.9.1).

> **Design decision: one dimension before two**
>
> - **The question.** For the first DAS fork (decided 2024): extend blobs in one dimension or two?
> - **The options.** (a) Full 2D Danksharding. (b) 1D extension with row samples. (c) 1D extension with column
>   samples.
> - **The choice and the reason.** (c). The staged path reduces "the complexity and risk of each upgrade" (D'Amato,
>   topic 18046). EIP-7594 explains why columns: the row extension "can be done in advance (not on the critical
>   path), and moreover proof computation can be outsourced to senders", while a vertical extension must be computed
>   by the builder in the slot; and nodes "can be assumed to have much more of the complete data by default (e.g.
>   because most/all of the blobs are in the public mempool)". The das-core FAQ adds that rows would help rollups
>   and distributed reconstruction, "However, for simplicity, we don't assign row custody".
> - **If we had chosen differently.** 2D would sample better: Wagner and D'Amato (topic 22762) find that "the 2D
>   approach or 1D with small cell sizes offer the best sampling properties", and D'Amato estimated 2D about 3 times
>   more sample-efficient at 32 field elements per cell, but "only ~50% worse" for 1D once custody is counted
>   (Discord, 2025-08-04). It would also distribute repair. But 2D needs the builder to compute the vertical
>   extension and its proofs on the critical path, and it needs per-cell messaging that gossipsub did not have. The
>   costs of 1D are now visible: a column is useless until it has a cell from *every* blob, so one missing pool
>   blob forces a full column download (section 23.10.1), and reconstruction is all or nothing per node (section
>   23.6.4).
> - **Status.** 1D column sampling on mainnet since Fulu. 2D remains research (Proposed); RowDAS (section 23.10.3) was
>   the first FullDAS-derived step proposed for a fork; it was Declined for Inclusion in Hegotá (EIP-8081).

**Sampling variants.** LossyDAS, IncrementalDAS and DiDAS (Codex team, topic 18963, March 2024) tolerate a few missing
samples with a slightly larger sample, grow the sample on failure, or choose samples distinct in rows and columns in
2D. None was adopted; they fit peer sampling, which Fulu does not use.

**Peer sampling and the DHT.** Covered by the decision boxes of sections 23.5.3 and 23.6.4. Both remain possible
later: peer sampling as a per-client optimisation, a DHT-like structure in some research designs.

**Coding during broadcast.** Random linear network coding (RLNC) forwards random linear combinations of chunks
instead of the chunks themselves, so that almost every received piece is useful. Potuz proposed it for block and blob
broadcast in January 2025 (topic 21370), claiming "5% of the bandwidth" and "57% of the number of network hops" in
theory. The experiment's coupon-collector table shows the reason in miniature: to collect 128 pieces that arrive at
random, a receiver needs about 695 plain pieces, 177 pieces of a rate-1/2 RS code, and 128.0 pieces of RLNC over
GF(2^8). The hard part, which RS with KZG solves for blobs and RLNC proposals must solve, is verifying a coded piece
against a commitment. Chapter 33 treats coded broadcast; Ethereum's DAS has not adopted it as of December 2026.

## 23.10 The next steps

### 23.10.1 Cell-level deltas: send only the missing cells

The 1D design has a cliff. A node that has 20 of the 21 blobs in its pool still cannot build any column, because
every column needs a cell from the missing blob. So it downloads full columns by gossip and wastes most of what it
already holds. The libp2p specification of partial messages gives the numbers: a node lacks at least one blob in
about 38 % of cases, but almost always only one; with 32 blobs and one missing, a column could cost 2 KiB instead of
64 KiB, about 500 KiB saved per slot over 8 columns.

The repair is **cell-level deltas** (EIP-8136, built on the gossipsub **Partial Message Extension**, libp2p/specs PR
#685, merged 2026-02-26). Peers on a column topic exchange bitmaps of which cells they have and want, and send only
the missing cells. The message identity is not a hash but a **group ID** chosen by the application: in Fulu the
block root, in Gloas the block root and the slot. Nodes that use it MUST support gossipsub v1.3, whose Extensions
message negotiates it. The consensus spec (`specs/fulu/partial-columns/p2p-interface.md`, merged 2026-03-25) defines a
`PartialDataColumnSidecar` with a `cells_present_bitmap`, the present cells and their proofs, and an optional header
(commitments, signed header, inclusion proof). The parts metadata uses 2 bits per cell: `00` neither, `01` wants,
`1X` has and will provide. Pull is the default: a node asks for missing parts, pushes the header eagerly, and pushes
cells eagerly only when it is confident to be the first source, for example a proposer with private blobs. A node
that completes a column forwards the full `DataColumnSidecar` to peers that did not ask for partials, so the
extension is backwards compatible and needs no fork.

> **Design decision: cell-level deltas inside gossipsub, not new topics or new requests**
>
> - **The question.** In 2025-2026: how can nodes exchange only the cells their peers miss?
> - **The options.** (a) One gossip message per cell, on new topics. (b) A new request/response method. (c) A new
>   protocol outside gossipsub. (d) Coding (RLNC). (e) The partial message extension on the existing column topics,
>   pull by default.
> - **The choice and the reason.** (e). The EIP-8136 alternatives section explains the others: per-cell messages
>   need a 20-byte message ID per cell, and IDONTWANT "would always race against the peers pushing the same cells";
>   a new request method risks "only increasing network and compute load rather than reducing it"; a new protocol is
>   "too big a change... Especially if we'd like to deploy this without a hard fork". Marco Munizaga's post (topic
>   23017) adds that it "does not require consensus changes, can be deployed in a backwards compatible way".
> - **If we had chosen differently.** Per-cell messages would multiply message counts by up to 21 at today's limit,
>   and FullDASv2 already identified per-message overhead as the main cost. The chosen design has its own costs: an
>   extra request round trip at the first hop when nothing is pushed, and a scoring problem found on devnets. A peer
>   that sent one cell got the same first-delivery credit as a peer that sent a full column, so "it's easy for the
>   mesh to be overtaken by partial message peers only" (a client developer, 2026-04-28). The spec now asks clients
>   to rate-limit that reward.
> - **Status.** Mainnet in the clients that enable it; it needs no fork. EIP-8136 is in Last Call and listed among the
>   networking EIPs of Glamsterdam (EIP-7773). Lighthouse made it default on Hoodi and Sepolia in June 2026 and turned
>   it on by default on mainnet in October 2026 (reported in a call summary, not confirmed in release notes). Prysm
>   merged default-on for Fulu and Gloas to its development branch on 2026-09-29. Teku was behind in September 2026.
>   On 22 December 2026 Mikhail Kalinin called partial messages "already battle-tested and used on the mainnet today"
>   (ACDC #194, 01:21:39).

The first results came from Hoodi, where about 150 of about 2,000 nodes had partials enabled in July 2026: a
Lighthouse node in Australia saw its average bandwidth fall from 3 to 2 MiB/s, and the roughly 200 ms data
availability penalty of Australian nodes disappeared (Discord, 2026-07-09).

Partial messages changed what the consensus layer wants from the execution layer. A partial answer is useful now, so
`engine_getBlobsV3` (Osaka document) returns `null` only at the positions of missing blobs. Its latency on devnets,
100-500 ms, sits on the forwarding path, so Geth added `engine_hasBlobs`, a presence bitmap served from memory, which
lets the consensus client send its bitmap at once and fetch data in parallel. Chapter 13 has the Engine API details.

### 23.10.2 The sparse blobpool: sampling in the execution layer

Distributed publishing made the execution-layer pool part of data availability, and the pool still replicates every
blob to every node. EIP-8070 (`eth/72`, "Sparse Blobpool", in Last Call; its last-call deadline was 2026-11-01) applies
sampling there too. For each new blob transaction, a node becomes a *provider* with probability p = 0.15 and fetches
all cells, or a *sampler* that fetches only the cells of its consensus-layer custody columns plus one random extra
column. A new `custodyColumns` field in `engine_forkchoiceUpdatedV4` tells the execution client which columns its
consensus client custodies, and `engine_getBlobsV4` returns cells. The EIP computes the average bandwidth as
0.15 + 0.85 / 8 ≈ 0.25 of today's pool. Chapter 11 explains the roles, the new `GetCells`/`Cells` messages and the
attacks. EIP-8408 (`eth/73`, Draft; until mid-November 2026 three drafts claimed that name) refines the cell requests.
Status: Specified, and listed among the networking EIPs of Glamsterdam (EIP-7773, 23 December 2026). It changes no
consensus rule.

### 23.10.3 RowDAS: sharing the reconstruction

RowDAS (EIP-8371, Draft, created 2026-08-05 by Csaba Kiraly and Marco Munizaga) attacks the repeated reconstruction
of section 23.6.4. It adds 128 row topics `data_row_{subnet_id}` that carry partial messages only. Each slot, the
blobs are mapped to row subnets by a per-slot shuffle (`get_blob_row_subnet`), and each node has one designated row
subnet derived from its node ID (`get_row_subnet`, using bytes 8 to 16 of the same hash that custody uses). A node
collects at least 64 cells of the rows on its row subnet. Reconstruction runs in phases: row reconstructors (nodes
with 64 or more columns) first rebuild only their own rows; supernodes later rebuild what is still missing; finally
any row subscriber may rebuild. The post reports up to 128 times less reconstruction work (at 128 blobs, one blob
recovery of 162 ms per reconstructor instead of up to 20 s) and column completion within noise in a Prysm prototype
of up to 1,000 nodes (topic 25897). Status: Specified (draft EIP). The post calls it "Proposed for Inclusion (PFI) in
Hegotá", but the Hegotá meta EIP (EIP-8081, 23 December 2026) lists it as Declined for Inclusion. In SEACAST's
general protocol, a RowDAS row and a PeerDAS column are two object types carried by the same messages as payload
chunks (Chapter 35, Section 35.9.3). Only a simplified column stand-in of that protocol has been simulated, and no
client runs it.

### 23.10.4 Gloas: columns after ePBS

Glamsterdam (Gloas and Amsterdam) runs on Sepolia since 2026-10-06 and on Hoodi since 2026-12-15. It is Scheduled for
mainnet on 2027-01-26. With enshrined proposer-builder separation (EIP-7732, Chapter 16) the blob commitments move into
the builder's bid in the block, and the builder, not the proposer, publishes the columns. The `DataColumnSidecar`
shrinks to `{ index, column, kzg_proofs, slot, beacon_block_root }`: no commitments, no header, no inclusion proof.

The gossip rules change with it (`specs/gloas/p2p-interface.md`). A node:

- `IGNORE`s a second sidecar for the same `(beacon_block_root, index)`;
- `REJECT`s a sidecar on the wrong subnet and `IGNORE`s one from a future slot;
- `IGNORE`s a sidecar whose block it has not seen, but SHOULD queue at least one such sidecar per peer per subnet;
- `REJECT`s a sidecar whose block is invalid or has another slot, whose number of cells or proofs differs from the
  number of commitments in the bid, or whose KZG proofs are wrong.

The queue exists because a column can no longer be checked without its block. If a queued sidecar later fails, the
peers that forwarded it MUST be downscored; if it passes, the node MUST broadcast it again.

> **Example.** How large may a Gloas column be? The list types allow 4,096 cells, which would be a very loose bound.
> So `compute_max_data_column_sidecar_size` takes the largest entry of the blob schedule, 21. The fixed part is index
> 8 + two offsets 8 + slot 8 + root 32 = 56 bytes. The cells and proofs are 21 × (2,048 + 48) = 44,016 bytes. A node can
> refuse any sidecar above 44,072 bytes before it decodes it.

Data availability also leaves the path of the attesters. In Fulu a validator does not vote for a block whose columns
its node misses. In Gloas a node imports the block without the columns and calls `is_data_available` only for the
payload envelope. The payload timeliness committee reports `blob_data_available` at 9 s of the slot.

### 23.10.5 Further out

- **Smaller cells or 2D.** D'Amato argued in 2025 that "we should most likely move to 32 field elements per cell";
  FullDAS keeps arguing for 2D. Both are Proposed.
- **Ahead-of-time blobs.** Blob streaming (ethresear.ch topic 24202, February 2026) and blob tickets propose a
  reserved, ticketed lane so that blobs reliably reach pools before their slot. Proposed.
- **Coded broadcast.** The ethp2p project uses a Reed-Solomon code for large messages (Chapter 33).
  EIP-8411 (Draft, declined for Hegotá) proposes chunked payload broadcast. Not part of DAS as of December 2026.

## 23.11 What changes in the post-quantum era

Everything in this chapter that proves a piece of data rests on KZG: the blob commitment, the versioned hash, the
cell proofs, and the repairability that lets a reconstructed cell be verified by others. KZG is a pairing-based
scheme over BLS12-381 with a trusted setup, and its binding property rests on elliptic-curve assumptions. A quantum
computer that breaks them could produce a commitment and cell proofs for data that is not a valid code word, or open
one commitment to two different cells. Sampling would then prove nothing. The signed block header in every sidecar
uses a BLS signature, with the same problem (Chapter 25).

The first post-quantum fork does not repair this. Izar, Scheduled without a date, replaces the signatures of validators
and builders (Chapter 31, section 31.6), but blobs, columns and KZG proofs stay as they are in Gloas. Data availability
needs its own change in a later fork. The erasure code itself, the matrix, custody, subnets and sampling do not depend
on elliptic curves. The research line therefore replaces only the commitment. LeanDA (Meng, Wagner, Kadianakis and
Risitano, ethresear.ch topic 25642) commits with hashes and Merkle trees and adds a proof that the committed matrix is a
valid Reed-Solomon code word ("encode + prove"), which keeps repairability. EIP-8479 ("Post-Quantum PeerDAS", an open
pull request since November 2026) keeps 128 columns, custody and sampling, and replaces each 48-byte cell proof with a
224-byte Merkle authentication path (7 × 32 bytes). That is almost five times more proof per cell. Someone must also
produce a STARK proof for each batch of blobs; LeanDA's prototype proves about 0.9 MiB of payload per second on a
16-core desktop, and leanVM's circuit 5.8 MiB per second on a laptop (Chapter 40). The draft names only "a proof
producer" and folds each proof into the block's recursive STARK (EIP-8288), so that the work stays off the slot's
critical path. Status: LeanDA is Proposed (research with a benchmarked prototype); EIP-8479 is a draft EIP (Specified)
that no fork includes. Chapter 40 treats these designs and their effect on column sizes, subnets and the blob pool.

## Summary

- Data availability means that the data a block commits to was published; no signature or proof can show it, so the
  network answers the question and `is_data_available` makes the answer part of the fork choice.
- EIP-4844 (mainnet since 2024-03-13) added 128 KiB blobs that travel as self-authenticating sidecars beside the
  block and are pruned after 4,096 epochs (about 18 days); every node downloaded every blob, so load grew linearly
  with capacity.
- A rate-1/2 Reed-Solomon extension means that any half of the extended data rebuilds all of it, so an attacker must
  withhold more than half, and KZG proofs make every piece, including rebuilt ones, verifiable.
- One node sampling 8 of 128 columns is fooled in about 1 of 369 worst-case attacks, but an attacker cannot fool
  more than about 1 % of 10,000 nodes, because fooling many nodes means publishing enough columns to rebuild the
  data.
- PeerDAS (mainnet since 2025-12-03) cuts the extended data into 128 columns of 2,048-byte cells; a full node
  custodies 4 and samples 8 columns, a validator node one per 32 ETH of attached balance (at least 8, at most 128), and
  a node with 4,096 ETH is a supernode.
- Custody is a public function of the node ID advertised through `cgc`, so peers can be found and checked by their
  columns; the price is that samples are public, which Fulu accepted when it dropped peer sampling.
- Distributed blob publishing lets nodes build columns from their own execution-layer pool through `getBlobsV2`, so
  the proposer's uplink is no longer the bottleneck when blobs were public.
- Measurements in the first two months showed cheaper typical nodes and faster blocks, but worse tail latency,
  attestation and missed-slot rates at high blob counts, and blob demand stayed below 5 per block in 2026.
- The next steps reduce waste rather than add capacity: cell-level deltas with gossipsub partial messages, the sparse
  blobpool, RowDAS for shared reconstruction (Declined for Hegotá), and later perhaps smaller cells or 2D.
- From Glamsterdam (26 January 2027) the builder publishes the columns, and a node checks them against the bid in the
  block; votes no longer wait for them. The blob schedule stays at 14 / 21, while the recommended gas limit goes to
  200 million.
- KZG is not quantum-safe; hash-based "encode + prove" commitments keep the network design but make cell proofs
  larger and add a proving step, which the EIP-8479 draft assigns to "a proof producer" outside the slot (Chapter 40).
  Izar, the first post-quantum fork, leaves KZG in place.

## Check yourself

1. Why can a validity proof (a SNARK that the state transition is correct) not replace data availability?
2. A blob sidecar carries a signed block header and an inclusion proof. What would break if it carried only the blob
   and its KZG commitment?
3. Compute the size of one column at 15 blobs (cells and proofs only), and the bytes per slot for a node that samples
   8 columns.
4. An attacker publishes 70 of the 128 columns of a block and withholds 58. What happens, and who must act?
5. Why does a sample count of 8 give a weak guarantee for one node but a strong guarantee for the network?
6. A home node runs 3 validators of 32 ETH. How many custody groups does it custody and sample? It then removes 2
   validators. What does it advertise?
7. Why is `engine_getBlobsV2` all-or-nothing, and why did that stop being right once cell-level deltas existed?
8. What would go wrong if custody groups were chosen randomly and privately by each node?
9. Why does a BPO fork change gossip topic names, although no message format changes?
10. Which parts of PeerDAS must change when KZG is replaced, and which can stay?
11. In Gloas a column arrives before its block. What does the node do, and why could a Fulu node act at once?

### Answers

1. A validity proof shows that the data, if it exists, gives a correct transition. It cannot show that anyone else
   has the data; without it, users cannot rebuild their state or leave the rollup.
2. A node could not tell whether the commitment belongs to a block signed by the right proposer without having the
   block. Sidecars could not be validated or forwarded before the block arrived, and anyone could flood the topics
   with blobs for invented blocks.
3. 15 × (2,048 + 48) = 31,440 bytes; 8 × 31,440 = 251,520 bytes, about 252 KB per slot before duplicates.
4. 70 ≥ 64, so the data is recoverable. Nodes that collect 64 or more columns (supernodes and other high-custody
   nodes) SHOULD reconstruct and cross-seed the missing 58 columns; nodes that sample withheld columns see them late
   and accept the block once the rebuilt columns arrive, if that happens in time.
5. One node is fooled with probability C(63,8)/C(128,8) ≈ 0.0027. To fool many nodes, the attacker must answer all
   their samples, which means publishing the union of their columns; past 64 columns the data becomes recoverable.
   So at most about 1 % of 10,000 nodes can be fooled (EIP-7594 bound).
6. 96 / 32 = 3 is below 8, so it custodies 8 and samples max(8, 8) = 8. After removing validators it still advertises
   8 (the count is never lowered).
7. In Fulu a column needs a cell from every blob, so a partial set of blobs cannot complete any column and is useless
   to the consensus layer. With partial messages, peers exchange single cells, so every local blob saves bytes, and
   `getBlobsV3` returns partial results.
8. Peers could not know what a node should serve, so they could neither find peers for every column through
   discovery nor downscore a peer for missing columns; each peer would need an extra query.
9. Nodes with different blob limits accept different columns. Mixing the blob parameters into the fork digest puts
   them on different topics, so they partition cleanly instead of rejecting each other's messages.
10. The commitment, the versioned hash version, the cell proofs (to Merkle paths or similar) and the sidecar fields
    that carry them must change, and repairability must be kept. The erasure code, the 128-column matrix, custody,
    subnets, sampling and the reconstruction threshold can stay (as in the EIP-8479 draft).
11. It does not forward the column yet. It should keep at least one such sidecar per peer and subnet, and it checks the
    column when the block with the commitments arrives. A Fulu sidecar carries the commitments, the signed header and
    an inclusion proof, so it can be checked alone.

## Terms introduced

- **Data availability (DA)** - the property that the data a block commits to has been published, so that anyone who
  wants it can download it.
- **Blob** - 4,096 field elements (131,072 bytes) of opaque data carried by a type-3 transaction and committed with KZG.
- **KZG commitment** - a 48-byte pairing-based commitment to a polynomial; 48-byte proofs show its values at points.
- **Versioned hash** - `0x01 || sha256(commitment)[1:]`, the 32-byte reference to a blob inside a transaction.
- **Blob sidecar** - the Deneb consensus-layer message with one blob, its commitment and proof, the signed block
  header and an inclusion proof.
- **Erasure code** - a code that turns k pieces into n > k pieces so that the data survives the loss of some pieces.
- **Reed-Solomon (RS) code** - an erasure code built by polynomial evaluation in which any k of the n pieces rebuild
  the data.
- **Systematic code** - a code whose output contains the original data unchanged.
- **Repairability** - the property that pieces rebuilt from an erasure code verify against the original commitment.
- **Data availability sampling (DAS)** - checking availability by downloading a few random pieces of erasure-coded
  data and verifying each one.
- **PeerDAS** - the data availability design of EIP-7594, on mainnet since Fulu, based on columns, custody and
  gossip subnets.
- **Cell** - 64 field elements (2,048 bytes) of an extended blob with its own KZG proof.
- **Column** - cell j of every blob in a block; the unit of sampling, custody and gossip in PeerDAS.
- **`DataColumnSidecar`** - the gossip and request/response message that carries one column with proofs and context.
- **Custody** - the set of columns a node must download, store for the serving window and serve to peers.
- **Custody group** - the unit in which custody is assigned; 128 on mainnet, one column each.
- **`cgc`** - the ENR key (and `MetaData` field) that advertises a node's custody group count.
- **Supernode** - a node that custodies all 128 columns, required for nodes with 4,096 ETH or more attached.
- **Subnet sampling** - sampling by subscribing to the column subnets of one's sampled custody groups.
- **Peer sampling** - sampling by requesting random pieces from peers by request/response; not used in Fulu.
- **SubnetDAS** - the 2023 design with one subnet per sample, which equals Fulu PeerDAS without peer sampling.
- **Reconstruction and cross-seeding** - rebuilding all columns from at least half of them and publishing the
  rebuilt columns.
- **Distributed blob publishing** - nodes building and publishing columns from blobs that their execution client
  returns through `getBlobs`.
- **`getBlobs`** - the Engine API methods (V1-V4) through which the consensus client fetches blobs or cells from the
  execution-layer pool.
- **Batch publishing** - publishing the first copy of every column before any second copy when the uplink is the
  bottleneck.
- **BPO fork** - a blob-parameter-only fork that changes blob limits through configuration (EIP-7892).
- **Cell-level deltas** - the EIP-8136 use of gossipsub partial messages to send only the cells a peer misses.
- **Partial Message Extension** - the gossipsub extension that exchanges parts of a message identified by a group ID,
  with bitmaps of parts.
- **Group ID** - the application-chosen identifier of a full message in partial messages; the block root for columns.
- **Sparse blobpool** - the EIP-8070 execution-layer pool in which most nodes keep only their custody cells.
- **RowDAS** - the EIP-8371 proposal to share reconstruction through row subnets.
- **FullDAS** - the Codex team's 2D data availability networking design with cell-level messaging and in-network
  repair.
- **Sampled diffusion** - FullDAS's term for delivering to each node only the samples it needs (its cells or columns)
  instead of the whole block.
- **Random linear network coding (RLNC)** - forwarding random linear combinations of data chunks instead of the
  chunks themselves.
- **Encode + prove** - post-quantum DAS approach with hash commitments plus a proof that the data is a valid code word.

## Sources and further reading

Specifications and EIPs:

- `ethereum/consensus-specs`, `specs/deneb/p2p-interface.md` - blob sidecars, topics, validation, retention and the
  sidecar FAQ.
- `ethereum/consensus-specs`, `specs/fulu/das-core.md` - cells, columns, custody groups, `get_custody_groups`,
  sampling, reconstruction.
- `ethereum/consensus-specs`, `specs/fulu/p2p-interface.md` and `specs/fulu/validator.md` - column topics, `cgc`,
  request/response, distributed publishing, supernodes, validator custody.
- `ethereum/consensus-specs`, `specs/fulu/partial-columns/p2p-interface.md` and `specs/gloas/p2p-interface.md` -
  cell-level deltas and the Gloas column format and gossip rules.
- `ethereum/consensus-specs`, `configs/mainnet.yaml` - fork epochs, `BLOB_SCHEDULE`, `GAS_LIMIT_SCHEDULE`, custody
  parameters (checked at commit `b0ed6f5`, 22 December 2026).
- `ethereum/execution-apis`, `src/engine/cancun.md`, `osaka.md`, `amsterdam.md` - `engine_getBlobsV1` to `V4`.
- EIP-4844, EIP-7594, EIP-7691, EIP-7892, EIP-8070, EIP-8136, EIP-8371, EIP-8408 (copies in
  `sources/raw/data-availability/`) - the designs, rationales and security sections.
- EIP-8261, gas limit schedule: https://eips.ethereum.org/EIPS/eip-8261; EIP-7773, the list of EIPs in Glamsterdam:
  https://eips.ethereum.org/EIPS/eip-7773
- libp2p/specs PR #685, gossipsub Partial Message Extension: https://github.com/libp2p/specs/pull/685
- consensus-specs PR #4183, distributed blob publishing: https://github.com/ethereum/consensus-specs/pull/4183
- consensus-specs PR #4477, the rejected custody change: https://github.com/ethereum/consensus-specs/pull/4477

Research posts:

- PeerDAS, the original sketch (Ryan, 2023): https://ethresear.ch/t/16541
- SubnetDAS (D'Amato, Dietrichs, 2023) - subnet sampling and its linkability trade-off: https://ethresear.ch/t/17169
- From 4844 to Danksharding (D'Amato, 2024) - the staged roadmap: https://ethresear.ch/t/18046
- Scalability limitations of Kademlia DHTs when enabling DAS (Codex team, 2024): https://ethresear.ch/t/18732
- LossyDAS, IncrementalDAS, DiDAS (2024): https://ethresear.ch/t/18963
- FullDAS (Kiraly et al., 2024) and FullDASv2: https://ethresear.ch/t/19529, https://ethresear.ch/t/22477
- RLNC for block and blob propagation (potuz, 2025): https://ethresear.ch/t/21370
- Gossipsub batch publishing (2025): https://ethresear.ch/t/21713
- Blob hit rates in the execution-layer pool (ProbeLab, 2025): https://ethresear.ch/t/22147,
  https://ethresear.ch/t/22475
- Is data available in the EL mempool? (Kiraly, 2025): https://ethresear.ch/t/22329
- Revisiting secure DAS in one and two dimensions (Wagner, D'Amato, 2025): https://ethresear.ch/t/22762
- Partial messages and cell-level dissemination (Munizaga, 2025): https://ethresear.ch/t/23017
- Block and blob propagation with PeerDAS (Chainbound, 2026), with StereumLabs replies: https://ethresear.ch/t/23801
- Blob analysis after Fusaka and BPO updates (MigaLabs, 2026): https://ethresear.ch/t/23853
- Blob streaming (2026): https://ethresear.ch/t/24202
- LeanDA design and benchmark (2026): https://ethresear.ch/t/25642
- RowDAS measured (Kiraly, 2026): https://ethresear.ch/t/25897
- What a node must receive in a post-quantum slot (Kiraly, December 2026) - payload and column sizes at 200 million
  gas: https://notes.ethereum.org/@cskiraly/pq-slot-bytes

Experiment:

- `experiments/erasure-coding/` - Reed-Solomon by hand, "any half is enough" on a blob-sized buffer, sampling
  probabilities, the network view and peer coverage; read its Limits section before quoting it.

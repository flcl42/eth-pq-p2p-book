# Chapter 3. Encodings: RLP, SSZ, Protobuf, Snappy

> **In one paragraph.** Before a node can hash, sign, send or check anything, it must turn structured values into
> bytes, and every other node must get exactly the same bytes for the same value. This chapter teaches the four
> encodings you meet on Ethereum's wires: RLP on the execution layer, SSZ on the consensus layer, Protobuf inside
> libp2p, and Snappy compression on top of both. Each one is taught through a small object encoded byte by byte.
> Afterwards you can read a raw message, explain why canonical encodings matter for hashes and signatures, and say
> what SSZ Merkle proofs give that RLP cannot. Later chapters assume this vocabulary for every message they show.

**You need:** Chapter 2 (hash functions, Merkle trees, signatures). **You will meet again:** Chapter 8 (ENRs are RLP),
Chapter 9 (RLPx frames and EIP-706), Chapter 10 (`eth` messages in RLP), Chapter 13 (the Engine API and SSZ), Chapter
17 (Protobuf in libp2p), Chapter 18 (fork digests and the `eth2` ENR entry), Chapter 19 (message IDs over Snappy
payloads), Chapter 22 (`ssz_snappy` on request/response streams), Chapters 26-27 (post-quantum signature and proof
sizes inside SSZ containers).

## 3.1 One value, many byte strings

Alice is a validator. In slot N she signs a vote: "the head of the chain is block X, the source checkpoint is epoch
420,000, the target is epoch 420,001". She sends the vote to her peers. Bob receives it and checks the signature.

A signature is not computed over a vote. It is computed over bytes. So Alice must first turn the vote into a byte
string, and Bob must later turn his copy of the vote into the *same* byte string, or the signature check fails. The
same is true for hashes. Nodes name a block by its hash, remove duplicate gossip messages by their hash, and compare
states by their root hash. If two honest nodes can turn one value into two different byte strings, they get two
different hashes for one thing.

Turning a structured value into bytes is called **serialization** (or **encoding**); the reverse is
**deserialization** (or **decoding**). Let us try the naive solution first: JSON, the format every engineer knows.

```text
{"slot": 13439008, "index": 0, "target": {"epoch": 420001}}
{"index":0,"slot":13439008,"target":{"epoch":420001}}
{"slot": 13439008, "index": 0, "target": {"epoch": 420001.0}}
```

All three lines describe the same vote. They differ in field order, in white space, and in how the number is
written. Their SHA-256 hashes have nothing in common. JSON has other problems for a peer-to-peer network: field names
are repeated in every message, numbers are text, and a receiver cannot know how large a message will be before it
reads it. JSON is fine for the Engine API between two programs on one machine (Chapter 13), but not for a network
where an attacker writes some of the bytes you read.

From this failure we can list what a wire encoding for Ethereum must give:

1. **Canonical.** A **canonical encoding** has exactly one valid byte string for each value. The encoder must produce
   it, and the decoder must reject every other byte string. Without the second half, Mallory can send a valid
   object in a non-standard form that hashes differently.
2. **Compact.** Field names and type tags cost bandwidth on every copy of every message. Both Ethereum encodings
   leave them out and rely on a **schema**: a type definition that sender and receiver know in advance.
3. **Bounded.** A receiver must know the largest valid size of a message before it allocates memory, so that a
   few bytes cannot make it allocate gigabytes.
4. **Cheap to parse and, on the consensus layer, provable.** A light client wants to check one field of a large
   object against a known root without downloading the whole object.

The execution layer chose an encoding in 2014-2015 that meets the first three needs: RLP. The consensus layer, designed
in 2018-2020, built SSZ to meet all four. We take them in that order.

## 3.2 RLP: the execution layer's encoding

**Recursive Length Prefix (RLP)** is the serialization used by devp2p, the execution-layer network, and by the
execution layer's data structures. RLP knows only two kinds of value: a **byte string** and a **list** of values.
Everything else (integers, addresses, hashes, structures) must first be turned into one of those two. RLP has no
types, no field names and no fixed widths; the schema lives in the protocol specification that uses it.

### 3.2.1 The five prefix cases

The first byte of every RLP item says what follows. There are five cases, chosen by the value of that byte:

Table 3.1 - The RLP prefix cases

| First byte | Meaning | Rule |
|---|---|---|
| `0x00`-`0x7f` | one byte, which is its own encoding | only for a single byte below `0x80` |
| `0x80`-`0xb7` | byte string of 0 to 55 bytes | prefix = `0x80` + length |
| `0xb8`-`0xbf` | byte string of 56 bytes or more | prefix = `0xb7` + (number of length bytes), then the length, big-endian |
| `0xc0`-`0xf7` | list whose payload is 0 to 55 bytes | prefix = `0xc0` + payload length |
| `0xf8`-`0xff` | list whose payload is 56 bytes or more | prefix = `0xf7` + (number of length bytes), then the length |

A list's **payload** is the concatenation of the encodings of its elements. That is where "recursive" comes from: a list
can contain lists. An integer becomes a big-endian byte string with no leading zero bytes, so zero becomes the empty
string.

> **Example.** Integers in RLP, as printed by `experiments/wire-formats/rlp.py`:
>
> ```text
> == integer 0: 1 bytes
>     0  [80]                       empty (= int 0)
> == integer 15: 1 bytes
>     0  0f                         int 15  (byte < 0x80 is its own encoding)
> == integer 127: 1 bytes
>     0  7f                         int 127  (byte < 0x80 is its own encoding)
> == integer 128: 2 bytes
>     0  [81] 80                    int 128
> == integer 1024: 3 bytes
>     0  [82] 04 00                 int 1024 (0x0400)
> ```
>
> 15 and 127 are single bytes below `0x80`, so they are their own encoding. 128 is a single byte too, but it is not
> below `0x80`, so it needs the prefix `0x81` ("a string of one byte follows"). 1024 is `0x0400`, two bytes, prefix
> `0x82`. Zero is the empty string, `0x80`.

The border between short and long items is 55 bytes. The script shows it with two strings:

```text
== 55-byte string (last short string): 56 bytes
    0  [b7] 4c 6f 72 65 6d ..     "Lorem ipsum dolor sit .."

== 56-byte string (first long string): 58 bytes
    0  [b8 38] 4c 6f 72 65 6d ..  "Lorem ipsum dolor sit .."
```

55 bytes cost 55 + 1 = 56 bytes. At 56 bytes the length no longer fits into the prefix byte, so RLP writes `0xb8`
("one length byte follows"), then the length `0x38` = 56, then the data: 56 + 2 = 58 bytes. A 64-byte public key,
which is common in devp2p, therefore costs 66 bytes.

Lists work the same way. The list of two short strings `["cat", "dog"]` has a payload of 4 + 4 = 8 bytes, so its
prefix is `0xc0` + 8 = `0xc8`:

```text
    0  c8                         list (short list, 0xc8 = 0xc0+8 B payload)
    1  [83] 63 61 74                "cat"  (short string, prefix 0x83 = 0x80+3)
    5  [83] 64 6f 67                "dog"  (short string, prefix 0x83 = 0x80+3)
```

### 3.2.2 A real message: the `eth` `Status`

Now a message you will meet again in Chapter 10. The `eth` protocol specification (`execution/eth.md`) defines the
first message of a session as

```text
Status (0x00): [vsn: P, networkid: P, genesis: B_32, forkid,
               earliest: P, latest: P, latestHash: B_32]
```

The devp2p specifications use a short notation for RLP schemas, without a formal definition: `[...]` is an RLP list,
`P` is an integer (encoded as above, without leading zeros), `B` is a byte string of any length, and `B_32` is a byte
string of exactly 32 bytes. The `forkid` is itself a two-element list `[fork-hash, fork-next]` (EIP-2124, Chapter 8).

> **Example.** An eth/69 `Status` message, encoded by `rlp.py`. The fork ID `07c9462e` is the real mainnet value after
> the BPO2 fork (EIP-7607); `latest` and `latestHash` are placeholders, as the experiment's README warns.
>
> ```text
> == eth/69 Status-like list (placeholder head): 83 bytes
>   off  [prefix] payload bytes   meaning
>     0  f8 51                      Status: list
>     2  45                           version: int 69
>     3  01                           networkid: int 1
>     4  [a0] d4 e5 67 40 f8 ..       genesis: 32 bytes
>    37  c6                           forkid: list
>    38  [84] 07 c9 46 2e               fork-hash: int 130631214 (0x07c9462e)
>    43  [80]                           fork-next: empty (= int 0)
>    44  [80]                         earliest: empty (= int 0)
>    45  [84] 01 6b 28 c0             latest: int 23800000 (0x016b28c0)
>    50  [a0] aa aa aa aa aa ..       latestHash: 32 bytes
> ```
>
> Count the payload: 1 (version) + 1 (network ID) + 33 (genesis) + 7 (fork ID list: 1 + 5 + 1) + 1 (earliest) + 5
> (latest) + 33 (latest hash) = 81 bytes. 81 is above 55, so the list needs the long form `f8 51` (`0x51` = 81), and
> the message is 2 + 81 = 83 bytes. 64 of the 83 bytes are the two hashes. (Here and in the next listings we leave
> out the script's last column, which repeats how each prefix was computed, and shorten long strings and hashes.)

Two properties of RLP are visible here. First, integers have no width: 69 costs one byte, 23,800,000 costs five, zero
costs one. Second, there is no index. To find `latestHash`, a reader must parse the header of every earlier item,
because each item's length is known only after reading its prefix.

### 3.2.3 What makes RLP canonical

The encoding function of RLP produces one output per value. But a lenient decoder would accept other byte strings
that look like the same value: the byte `0x05` written with a needless prefix as `81 05`, a long-form length for a
short string (`b8 01 00`), or bytes left over after the item. A canonical decoder rejects all of them. The
experiment's decoder, which follows what clients do, raises:

```text
$ python -c "import rlp; rlp.decode(bytes.fromhex('8105'))"
ValueError: single byte < 0x80 must not have a prefix
$ python rlp.py --hex b80100
ValueError: non-canonical long string length
```

One more rule sits above the byte level. `82 00 05` is a valid RLP byte string, so a generic decoder accepts it.
Read as an integer (a `P` field), however, it has a leading zero byte, and the code that turns the string into an
integer must reject it.

> **Common mistake.** "RLP is canonical, so any RLP library will do." The *encoding* is canonical; the *decoding* is
> only canonical if the library enforces the minimal forms above. A library that accepts `81 05` as the integer 5
> lets two different byte strings stand for one transaction, and so two different hashes. Test your decoder against
> the rejection cases (the experiment's self-test has six).

Canonical decoding matters because the execution layer names objects by the Keccak-256 hash of their RLP encoding.
The block header is an RLP list, and each header's `parent-hash` must match "the hash of the preceding header"
(`eth.md`). A block access list is checked "by computing `keccak256(rlp.encode(bal))`" and comparing it with the
header. For lists inside a block (transactions, withdrawals, receipts), the header holds the root of a Merkle-Patricia
trie built over the RLP-encoded items, and a receiver must recompute that root. Chapter 12 explains the trie. One
detail shows how strict this is: since eth/69 receipts travel in a shorter form than the one they have in the trie,
so "the receipts need to be re-encoded into the format used by the Ethereum consensus protocol" before the receiver
can check `receipts-root` (`eth.md`). The bytes you hash must be the agreed bytes, not merely the agreed values.

> **Try it.** `cd experiments/wire-formats && python rlp.py` prints every example of this section, including a
> devp2p `Hello` message (129 bytes) with its capability list. `python rlp.py --hex c88363617483646f67` explains any
> RLP bytes you paste.

## 3.3 SSZ: the consensus layer's encoding

**Simple Serialize (SSZ)** is the serialization and hashing scheme of the consensus layer. Every beacon-chain object
(blocks, attestations, the state, network messages such as `Status`) is defined as an SSZ type in the consensus
specifications. The SSZ specification lived in `consensus-specs/ssz/` for years; it now lives in its own repository,
`ethereum/ssz-specs` (created in July 2026), as an executable Python reference implementation with JSON test vectors.
The consensus specifications link there, and the lean consensus project moved its SSZ code there too (2026-07-29).

### 3.3.1 Basic types and fixed-size containers

SSZ starts from the opposite end to RLP. Every type has a schema, and the schema fixes as much as possible:

- `uint8`, `uint16`, `uint32`, `uint64`, `uint128`, `uint256`: unsigned integers of exactly that width, written
  **little-endian** (least significant byte first). A `uint64` always costs 8 bytes, even when it is zero.
- `boolean`: one byte, `00` or `01`.
- `ByteVector[N]`, written `BytesN` in the specifications (`Bytes4`, `Bytes32`, `Bytes96`): exactly N bytes.
- `Bitvector[N]`: exactly N bits, packed eight per byte, least significant bit first.
- **Containers**: a fixed sequence of named fields, like a C struct. The encoding is the encodings of the fields,
  in order, with nothing between them.

None of these has a prefix. If every field of a container has a fixed size, the container has a fixed size too, and
the position of every field follows from the schema alone.

> **Example.** A `Checkpoint` is `(epoch: uint64, root: Bytes32)`. The experiment's `ssz.py` encodes one with the
> epoch 420,000 (`0x0668a0`) and a placeholder root:
>
> ```text
> Checkpoint: 40 bytes = fixed part 40 B + variable part 0 B
>    off  field                    type                   bytes
>      0  epoch                    uint64                 a0 68 06 00 00 00 00 00
>      8  root                     Bytes32                41 cf 67 94 ba 42 00 b8 .. (32 B)
> ```
>
> The epoch `0x0668a0` appears backwards as `a0 68 06`, followed by five zero bytes that fill the 8-byte width.
> 8 + 32 = 40 bytes, always.

An `AttestationData` - the content of Alice's vote from section 3.1 - is
`(slot, index, beacon_block_root, source: Checkpoint, target: Checkpoint)`:

```text
AttestationData: 128 bytes = fixed part 128 B + variable part 0 B
   off  field                    type                   bytes
     0  slot                     uint64                 20 14 cd 00 00 00 00 00
     8  index                    uint64                 00 00 00 00 00 00 00 00
    16  beacon_block_root        Bytes32                9f 2e 6d 33 a3 71 7e e8 .. (32 B)
    48  source                   Checkpoint             a0 68 06 00 00 00 00 00 .. (40 B)
    88  target                   Checkpoint             a1 68 06 00 00 00 00 00 .. (40 B)
```

8 + 8 + 32 + 40 + 40 = 128 bytes. The slot 13,439,008 (`0xcd1420`) and the epochs are invented example numbers, and
the roots are placeholders (the SHA-256 of a label); the sizes and positions are exact for the type. A program that
wants the target epoch reads 8 bytes at offset 88. It parses nothing before that.

### 3.3.2 Variable-size parts and offsets

Some fields cannot have a fixed size: the list of attestations in a block, or the bitfield that says which committee
members signed an aggregate. SSZ handles them with two rules:

- A container is laid out as a **fixed part** followed by a **variable part**. In the fixed part, each fixed-size
  field appears in place, and each variable-size field is replaced by a 4-byte **offset**: a little-endian `uint32`
  that says where that field's bytes start, counted from the beginning of the container.
- The bytes of the variable-size fields follow the fixed part, in field order. A field's length is the distance from
  its offset to the next offset, or to the end of the container for the last one.

The offset width is `BYTES_PER_LENGTH_OFFSET = 4` in the SSZ reference code, so one SSZ object is smaller than 2³²
bytes (4 GiB).

Two variable-size types matter most on the network. A `List[T, N]` holds 0 to N elements of type T; the limit N is
part of the type. A `Bitlist[N]` holds 0 to N bits. Because the receiver must learn how many bits there are, the
encoder appends one extra 1-bit, the **delimiter bit**, after the last data bit. The decoder finds the highest set bit
in the last byte; everything below it is data.

> **Example.** An Electra `Attestation` is `(aggregation_bits: Bitlist[131072], data: AttestationData, signature:
> Bytes96, committee_bits: Bitvector[64])`. The experiment uses a committee of 500 members in which every third
> member signed:
>
> ```text
> Attestation: 299 bytes = fixed part 236 B + variable part 63 B
>    off  field                    type                   bytes
>      0  aggregation_bits         offset (uint32 LE)     ec 00 00 00 -> 236
>      4  data                     AttestationData        20 14 cd 00 00 00 00 00 .. (128 B)
>    132  signature                Bytes96                b0 00 00 00 00 00 00 00 .. (96 B)
>    228  committee_bits           Bitvector[64]          20 00 00 00 00 00 00 00
>    236  aggregation_bits [var]   Bitlist[131072]        49 92 24 49 92 24 49 92 .. (63 B)
> ```
>
> The fixed part is 4 (offset) + 128 + 96 + 8 = 236 bytes, so the offset is `ec 00 00 00` = 236: the bitlist starts
> right after the fixed part. The bitlist holds 500 data bits plus the delimiter bit = 501 bits, and ⌈501 / 8⌉ = 63
> bytes. Total: 236 + 63 = 299 bytes. `committee_bits` is `20 00 ...`: bit 5 is set, so this aggregate belongs to
> committee 5. The signature is mostly zero bytes because it is a placeholder; a real BLS signature looks random.

The experiment's README suggests a change worth making: raise the committee to 2,048 members. The bitlist grows from
63 to 257 bytes (2,049 bits, ⌈2,049 / 8⌉ = 257), but the offset stays 236 and every fixed field keeps its position.
Variable data never moves fixed data.

### 3.3.3 What makes SSZ canonical and bounded

SSZ has one encoding per value by construction. Integers have a fixed width, so there is no question of leading
zeros; fields have a fixed order; there are no optional prefixes. The decoder must still refuse malformed input. The
reference code refuses an offset smaller than the one before it, a last offset past the end of the data, and a bitlist
whose delimiter is not in the final byte: "Whole zero bytes past the delimiter byte are refused, so a value has one
encoding" (`ssz-specs`, `bitfields.py`). The experiment's self-test includes such an offset rejection.

Because every list has a limit, every SSZ type has a largest valid size that can be computed from the type alone. The
phase0 network specification calls these **SSZ type size bounds** and uses them to reject messages early: "a small
`Status` message does not nearly require `MAX_PAYLOAD_SIZE` bytes". Section 3.8 returns to this.

> **Example.** The Fulu request/response `Status` message (`StatusV2`, Chapter 22) is all fixed-size:
> `fork_digest: Bytes4, finalized_root: Bytes32, finalized_epoch: uint64, head_root: Bytes32, head_slot: uint64,
> earliest_available_slot: uint64`. 4 + 32 + 8 + 32 + 8 + 8 = 92 bytes, and the experiment prints `head_slot` at
> byte 4 + 32 + 8 + 32 = 76. A `Status` that is not exactly 92 bytes is invalid, and a reader knows it as soon as it
> has read the length prefix.

## 3.4 `hash_tree_root` and Merkle proofs

### 3.4.1 The problem: proving one field

A light client on a phone knows one trusted 32-byte block root (Chapter 22 explains how it gets one). It wants to know
one value inside the beacon state, for example the current sync committee or one validator's balance. The state is
large: it holds a record for each of about 790,000 active validators and more. With RLP, the only commitment to an
object is the hash of its whole encoding, so checking one field needs every byte. SSZ was built so that a client can
check one field with a few hashes.

### 3.4.2 How the root is computed

Next to serialization, SSZ defines a second function, **`hash_tree_root`**, which maps every value to a 32-byte root.
The procedure, slightly simplified:

1. Cut the value into 32-byte **chunks**. A basic value such as a `uint64` is padded with zeros to one chunk. A
   `Bytes32` is one chunk. Longer byte vectors and bitfields are split into chunks. A container contributes one
   chunk per field, namely the `hash_tree_root` of that field.
2. Pad the chunks with zero chunks up to a power of two. For a `List` or a `Bitlist`, pad up to the number of chunks
   implied by the *limit*, not by the current length.
3. Build a binary Merkle tree with SHA-256: each parent is `SHA256(left || right)`. The top node is the root.
4. For a `List` or a `Bitlist`, hash that root together with the current length (the **length mix-in**), so that
   lists of different lengths with the same padded content get different roots.

Step 2 sounds expensive for a list with a limit in the millions, but it is not. A subtree of only zero chunks has a
fixed root that can be precomputed, so the work depends on the real content. The experiment checks this shortcut
against a naive computation that really pads.

> **Example.** The tree of the `AttestationData` from section 3.3. It has five fields, padded to eight leaves. Node g
> has the children 2g and 2g + 1; this numbering is called the **generalized index**.
>
> ```text
> hash_tree_root(AttestationData) - generalized index g: node g has children 2g and 2g+1
>   depth 0: g1:968dd0ea
>   depth 1: g2:9ba84f02  g3:d46efbcc
>   depth 2: g4:69089c97  g5:65725d41  g6:4cf38a8f  g7:f5a5fd42
>   depth 3: g8:2014cd00  g9:00000000  g10:9f2e6d33  g11:f96899d2
>            g12:c628df4a  g13:00000000  g14:00000000  g15:00000000
>   leaf g8   slot                 2014cd00..
>   leaf g9   index                00000000..
>   leaf g10  beacon_block_root    9f2e6d33..
>   leaf g11  source               f96899d2..
>   leaf g12  target               c628df4a..
>   leaf g13  (zero pad)           00000000..
>   ...
>   proof of 'target': gindex 12, 3 sibling hashes (96 B), verifies: True
> ```
>
> Leaf g8 is the slot, padded to 32 bytes. Leaf g11 is `f96899d2...`, which is exactly the `hash_tree_root` that the
> experiment prints for the source `Checkpoint`: a container field contributes its own root. Node g7 is
> `f5a5fd42...`, the hash of two zero chunks, because g14 and g15 are padding. To prove that `target` has the root
> `c628df4a...` under the root `968dd0ea...`, Alice sends three sibling hashes: g13, g7 and g2. Bob computes
> g6 = SHA256(g12 || g13), then g3 = SHA256(g6 || g7), then g1 = SHA256(g2 || g3), and compares g1 with the root he
> trusts. The proof is 3 × 32 = 96 bytes.

A **Merkle proof** (also called a branch) is such a list of sibling hashes. Its length is the depth of the tree, which
grows with log₂ of the number of chunks. A proof that one record belongs to a state with hundreds of thousands of
records needs a few dozen hashes, not the state. And because list trees are padded to their *limit*, the depth of a
list's tree does not change as the list grows. In the `Attestation` above, the `Bitlist[131072]` always has a tree of
131,072 / 256 = 512 chunks, 9 levels deep, whether the committee has 500 members or 2,048. A generalized index that
points to a field stays valid for the life of the type, so a light client or a smart contract can hard-code it.
The weak point is the word "type": when a fork changes a limit (Electra changed `MAX_ATTESTATIONS` from 128 to 8), the
tree changes shape and the hard-coded indices break. Section 3.9 shows the repair now being introduced.

### 3.4.3 Where the root is used

`hash_tree_root` is not only for light clients. The consensus layer uses it to name and sign everything:

- **Signatures.** A validator never signs serialized bytes. It signs a **signing root**, defined in the phase0
  `beacon-chain.md` as `hash_tree_root(SigningData(object_root=hash_tree_root(ssz_object), domain=domain))`. The
  domain separates message types and forks (Chapter 2).
- **Block identity.** A block is named by its root, and each block names its parent by the parent's root.
- **Network separation.** The 4-byte **fork digest** in every gossip topic is the first 4 bytes of
  `hash_tree_root(ForkData(current_version, genesis_validators_root))` (phase0; Fulu adds a mask, Chapter 18). The
  experiment reproduces the mainnet phase0 digest `b5303f2a`.

> **Common mistake.** "The root of a beacon block is the SHA-256 of its SSZ bytes." It is not. Serialization and
> `hash_tree_root` are two different functions. Two implementations can agree on every serialized byte and still
> disagree on the root, for example if one of them pads a list to its length instead of its limit, or forgets the
> length mix-in. Test both functions against the official vectors.

> **Try it.** `python ssz.py` prints the four objects of this section, both trees and the proof check;
> `python ssz.py --selftest` runs the known-answer tests.

A draft of 30 November 2026 would let one SSZ type choose its hash function. EIP-8526 (Draft, **Specified**; not
scheduled) adds a `hash` keyword to the type. Its first version offered Keccak-256 with the usual 32-byte nodes. Since
18 December 2026 its title is "SSZ SHAKE256/320 Merkleization": `Container(hash=Hasher.shake256_320)` builds the tree
with SHAKE256, and every chunk, node and root has 40 bytes instead of 32. The reason is the security level. A 32-byte
root gives at most 128 bits against collisions, and 40 bytes give 160, the level that Ethereum Foundation researchers
now propose for the long term (Section 25.4.4). The serialization stays the same. The tree does not: a 40-byte chunk
holds five `uint64` values instead of four, so generalized indices of small elements can change, a type may not contain
a type with another hash, and each step of a Merkle proof costs 40 bytes.

## 3.5 RLP and SSZ side by side

We now have two encodings that both give one byte string per value. What separates them is size, access and proofs.
The experiment's `compare.py` encodes the same field values both ways, mapping each SSZ container to an RLP list:

Table 3.2 - The same values in SSZ and in RLP (`experiments/wire-formats/results/compare.txt`; placeholder hashes)

| Object | SSZ (B) | RLP (B) | Field | SSZ: where | RLP: where | SSZ proof of field | RLP proof |
|---|---|---|---|---|---|---|---|
| `AttestationData` | 128 | 116 | `target.epoch` | byte 88 (schema only) | byte 79 (7 headers parsed) | gindex 24, 128 B | whole object, 116 B |
| `Attestation` | 299 | 291 | `signature` | byte 132 (schema only) | byte 184 (4 headers parsed) | gindex 6, 64 B | whole object, 291 B |
| `StatusV2` | 92 | 85 | `head_slot` | byte 76 (schema only) | byte 77 (6 headers parsed) | gindex 12, 96 B | whole object, 85 B |

Read the table column by column.

**Size.** RLP is 3-10 % smaller on these objects. Let us check the 116 bytes of `AttestationData`. The slot
13,439,008 is `0xcd1420`, three bytes plus a prefix: 4 bytes instead of 8. The index 0 is `0x80`: 1 byte instead of
8. Each epoch is 3 bytes plus a prefix: 4 instead of 8. Each 32-byte root costs 33 bytes instead of 32. Each
`Checkpoint` list is 1 + 4 + 33 = 38 bytes. The outer payload is 4 + 1 + 33 + 38 + 38 = 114 bytes, which is above 55,
so the outer list needs a 2-byte header: 116 bytes. SSZ pays for fixed widths; RLP pays one prefix per item. Objects
made mostly of hashes and signatures cost about the same in both.

**Access.** SSZ finds a field from the schema alone. RLP must parse 4 to 7 headers before it reaches the field,
because every length is known only after its prefix is read. For a 92-byte `Status` this costs nothing. For a beacon
state of hundreds of megabytes, in which a node wants one validator's record, it decides whether you can read in place
or must decode everything.

**Proofs.** SSZ can prove one field with a few sibling hashes; RLP's only commitment is the hash of the whole
encoding. But look at the numbers: for objects this small, the SSZ proof (64-128 bytes) is about as large as the whole
RLP object. Proofs pay off for large objects - a beacon state, a block body, a list of validators - where the proof
grows with log₂ of the size and the object grows linearly.

The execution layer is not without proofs. It commits to its state and to the lists in a block with Merkle-Patricia
tries over RLP-encoded items, and those tries support proofs too. The difference is that the trie is a separate data
structure, built and keyed differently for each use, while every SSZ type has its tree by definition.

> **Design decision: SSZ, not RLP or Protobuf, for consensus objects**
>
> - **The question.** Which encoding should the beacon chain use for its objects, its signatures and its network
>   messages? Decided while the beacon chain was designed; the network specification of 2019-08-05 (consensus-specs PR
>   #1328) uses SSZ for everything on the wire.
> - **The options.** (a) RLP, already used by every Ethereum 1 client. (b) Protobuf, which libp2p already uses.
>   (c) A new encoding, SSZ, designed together with a Merkle tree for each type.
> - **The choice and the reason.** (c). The phase0 network specification gives the network-side reason: "SSZ is used
>   at the consensus layer, and all implementations should have support for SSZ-encoding/decoding, requiring no
>   further dependencies", and SSZ "has well-defined schemas for consensus objects", so no schema data travels. The
>   design-side reasons are the ones this chapter has shown, and the lean consensus book lists them as SSZ's three
>   requirements: random access by offset, "exactly one valid byte sequence" for each object, and a Merkle-native
>   structure for proofs.
> - **If we had chosen differently.** With (a), messages would be 3-10 % smaller before compression (Table 3.2), but
>   every light-client proof would need a second commitment structure next to the encoding, as the execution layer
>   has with its tries. The Altair light-client protocol and the 4-byte fork digest, both built on
>   `hash_tree_root`, would have needed their own hashing rules. With (b), integers would be varints (compact, like
>   RLP), but Protobuf does not promise one encoding per value: libp2p itself had to add rules ("Fields must be
>   minimally encoded", "encoded in tag order") just to hash a public key deterministically (section 3.6). Every
>   signed consensus object would have needed the same extra rules, and every field would carry a tag byte. The cost
>   of (c) was real: a new format to specify, implement in every language and test, and two encodings inside every
>   node that runs both layers.
> - **Status.** Mainnet since the beacon chain genesis (2020-12-01). The SSZ specification moved to
>   `ethereum/ssz-specs` in 2026.

## 3.6 Protobuf and varints

SSZ is the payload. But the consensus layer's messages travel through libp2p (Chapter 17), and libp2p wraps them in
its own structures, defined in **Protocol Buffers (Protobuf)**, Google's schema-based serialization format. You meet
Protobuf in four places on the consensus-layer wire: the gossipsub `RPC` frames and their control messages (Chapters 19
and 20), the Noise handshake payload that carries a node's identity key, the identify protocol, and the encoding of a
public key inside a libp2p peer ID (Chapter 17). The ethp2p design of 2026 (Chapter 32) also carries one Protobuf
message per frame.

### 3.6.1 Varints

Protobuf's basic tool is the **varint** (variable-length integer). An unsigned integer is cut into groups of 7 bits,
least significant group first. Each group goes into one byte; the top bit of the byte is 1 if more bytes follow and 0
on the last byte.

Table 3.3 - Unsigned varints (computed by hand; the 240 and 92 cases also appear in the experiment's Snappy output)

| Value | Binary groups of 7 bits | Varint bytes |
|---|---|---|
| 1 | `0000001` | `01` |
| 127 | `1111111` | `7f` |
| 128 | `0000001` `0000000` | `80 01` |
| 240 | `0000001` `1110000` | `f0 01` |
| 92 | `1011100` | `5c` |
| 300 | `0000010` `0101100` | `ac 02` |
| 10,485,760 | four groups | `80 80 80 05` |

Take 300: in binary it is `100101100`. The low 7 bits are `0101100` = `0x2c`; more bytes follow, so the top bit is set:
`0xac`. The remaining bits are `10` = `0x02`, the last byte. Result `ac 02`. A varint of a 64-bit value is at most 10
bytes (⌈64 / 7⌉ = 10).

Varints appear outside Protobuf too. The consensus request/response protocol prefixes every SSZ payload with its length
as an "unsigned protobuf varint", and every Snappy block starts with one (section 3.7). The phase0 specification
explains the choice: "Instead of reserving a fixed-size field of as many bytes as necessary to convey the maximum
possible value, this field is elastic in exchange for 1-bit overhead per byte."

### 3.6.2 Fields, tags and a gossip message

A Protobuf message is a sequence of fields. Each field starts with a **key**, a varint equal to
`(field_number << 3) | wire_type`. The wire type says how to read the value; type 2 means "a varint length, then that
many bytes", used for strings, byte strings and embedded messages. Unlike SSZ and RLP, Protobuf is self-delimiting
per field: a reader can skip a field it does not know.

The libp2p pubsub specification defines the frame that gossipsub sends:

```text
message RPC {
	repeated SubOpts subscriptions = 1;
	repeated Message publish = 2;
	...                       (gossipsub adds: optional ControlMessage control = 3;)
}
message Message {
	optional string from = 1;
	optional bytes data = 2;
	optional bytes seqno = 3;
        required string topic = 4;
	optional bytes signature = 5;
	optional bytes key = 6;
}
```

Ethereum requires the `StrictNoSign` policy (Chapter 19): `from`, `seqno`, `signature` and `key` must be absent.
That leaves two fields: `data`, which holds the Snappy-compressed SSZ payload, and `topic`.

> **Example.** One attestation as it travels inside a gossipsub frame, computed by hand. The payload is the 231-byte
> Snappy block of section 3.7; the topic is `/eth2/8c9f62fe/beacon_attestation_17/ssz_snappy` (47 bytes).
>
> ```text
> RPC                                  286 bytes in total
>   12 9b 02                           key: field 2 (publish), wire type 2; length 283
>   Message                            283 bytes
>     12 e7 01                         key: field 2 (data), wire type 2; length 231
>     .. 231 bytes ..                  ssz_snappy payload
>     22 2f                            key: field 4 (topic), wire type 2; length 47
>     2f 65 74 68 32 2f 38 63 ..       "/eth2/8c9f62fe/beacon_attestation_17/ssz_snappy"
> ```
>
> The key for field 2 with wire type 2 is (2 << 3) | 2 = 18 = `0x12`; for field 4 it is (4 << 3) | 2 = 34 = `0x22`.
> The length 231 needs two varint bytes (`e7 01`), and the length 283 too (`9b 02`). The wrapping costs 286 - 231 =
> 55 bytes, and 47 of them are the topic string. On a stream, this frame may also carry other messages and
> control messages; the phase0 specification limits the whole encoded `RPC` frame (section 3.8).

### 3.6.3 Why Ethereum does not hash Protobuf

Protobuf allows several byte strings for one value: fields may appear in any order, a varint may carry redundant
`0x80` bytes, and unknown fields may be added. The libp2p peer-ID specification shows what it takes to fix this. To
make the hash of a public key stable, it imposes on the `PublicKey` message "a stronger requirement on the protobuf
encoder than the protobuf spec: encoding must be deterministic": fields "minimally encoded", "encoded in tag order",
all fields included, no additional fields.

The consensus layer avoids the problem by never giving meaning to Protobuf bytes. A gossip message is identified by a
hash of its *decompressed SSZ payload* and topic, not of the Protobuf frame (Chapter 19 gives the exact message-ID
function). A signature always covers an SSZ signing root. Protobuf is only the envelope, and an envelope may be
written in more than one way without harm. The pubsub specification does not even state how one `RPC` frame is
delimited from the next on a stream; that is left to the libp2p implementations, and Ethereum's specifications only
limit the frame's size.

> **Common mistake.** Treating a missing field and an empty field as the same. In Protobuf, "absent" and "present
> with zero length" are different encodings. During the migration to `StrictNoSign` in September 2020, exactly this
> difference - an empty `seqno` instead of no `seqno` - caused a client bug that developers had to track down in the
> libp2p channel of the R&D Discord.

## 3.7 Snappy compression

### 3.7.1 The problem: zeros and repeats cost bandwidth

SSZ writes every `uint64` in 8 bytes, even a zero. Blocks contain empty lists, zero-filled fields and repeated values.
On the execution layer, EIP-706 (2017) measured what sending such data uncompressed costs: a go-ethereum fast sync of
mainnet downloaded 33.59 GB without compression and 13.46 GB with it (Chapter 9 tells that story). So both layers
compress, and both chose the same algorithm: **Snappy**, a fast compression format published by Google.

Snappy trades ratio for speed and simplicity. A Snappy **block** (also called the raw format) is:

1. a varint with the uncompressed length;
2. a sequence of elements, each starting with a tag byte whose low 2 bits give the kind: a **literal** ("the next n
   bytes are copied as they are") or a **copy** ("repeat n bytes that appeared d bytes earlier"), with three copy
   kinds for offsets of 1, 2 or 4 bytes.

There is no entropy coding and no dictionary. A decoder fits in a page of code. And because the uncompressed length
comes first, a receiver knows how much memory the message will need *before* it decompresses anything.

> **Example.** A `SingleAttestation` (the Electra network form of one vote: `committee_index`, `attester_index`,
> `data`, `signature`; 8 + 8 + 128 + 96 = 240 bytes of SSZ) compressed as a Snappy block by `snappy.py`:
>
> ```text
> == Gossip: SingleAttestation as a snappy BLOCK (240 B SSZ -> 231 B)
>   topic /eth2/8c9f62fe/beacon_attestation_17/ssz_snappy
>      0  f0 01                            varint: uncompressed length 240
>      2  04 05 00                         literal, 2 B
>      5  16 01 00                         copy 6 B from 1 B back
>      8  08 87 d6 12                      literal, 3 B
>     12  12 09 00                         copy 5 B from 9 B back
>     15  08 20 14 cd                      literal, 3 B
>     19  12 08 00                         copy 5 B from 8 B back
>     22  1e 05 00                         copy 8 B from 5 B back
>     25  88 9f 2e 6d 33 a3 71 7e e8 26 .. literal, 35 B
>     61  12 2b 00                         copy 5 B from 43 B back
>     64  80 41 cf 67 94 ba 42 00 b8 39 .. literal, 33 B
>     98  1a 28 00                         copy 7 B from 40 B back
>    101  f0 7f 34 a0 40 05 bc af 20 6e .. literal, 128 B
> ```
>
> Follow the SSZ fields. `committee_index` = 5 is `05` followed by seven zeros: a 2-byte literal `05 00`, then "copy
> 6 bytes from 1 byte back" repeats the zero six times. `attester_index` (the example value 1,234,567 = `0x12d687`)
> is the literal `87 d6 12` plus 5 zeros copied from earlier. The slot is handled the same way, and the zero `index`
> is a copy of 8 zero bytes. Then come the block root and the source epoch (literal, 35 bytes), the zero padding of
> the epoch (copy), the source root and the first byte of the target epoch (literal, 33 bytes), and the rest of the
> target epoch, which repeats the source epoch from 40 bytes earlier (copy 7). The last 128 bytes - the target root
> and the 96-byte signature - do not repeat anything and stay a literal. 240 bytes become 231.

The example shows the general rule. Snappy removes the zero bytes of fixed-width integers and repeated values; it
cannot shrink hashes, signatures or blob contents, which look random. The experiment's table makes this plain:

Table 3.4 - Snappy on typical payloads (`results/snappy.txt`; the experiment's simple compressor; sizes in bytes)

| Payload | Raw | Block | Framed |
|---|---|---|---|
| `StatusV2` (92 B, mostly hashes) | 92 | 92 | 110 |
| `SingleAttestation` | 240 | 231 | 249 |
| `Attestation` (bitlist and a mostly-zero placeholder signature) | 299 | 147 | 165 |
| 4,096 zero bytes (empty block fields) | 4,096 | 196 | 214 |
| 4,096 random bytes (hashes, signatures, blobs) | 4,096 | 4,101 | 4,114 |

The `Attestation` row compresses well only because its example signature is mostly zeros; a real BLS signature would
not compress. Random data even grows a little (4,096 to 4,101 bytes) because of the length varint and the literal
tags. On real data the gains are moderate: a measurement of mainnet block access lists in October 2026 found 136.6
KiB raw and 92.1 KiB with Snappy, a factor of 1.48 (`slot-timeline-block-pipeline.md`).

### 3.7.2 Two formats: block and frames

Snappy also defines a **framing format** (or streaming format) for data that should not be held in memory at once.
A framed stream starts with a 10-byte stream identifier, then a sequence of chunks. Every chunk starts with a 1-byte
type and a 3-byte little-endian length. A data chunk then carries a 4-byte masked CRC-32C checksum of the
uncompressed data, followed by at most 65,536 bytes of uncompressed data in compressed (type `00`) or uncompressed
(type `01`) form.

The consensus layer uses both formats:

- **Gossip uses the block format.** The phase0 specification: "Gossip messages remain relatively small (100s of bytes
  to 100s of kilobytes) so basic snappy block compression is used to avoid the additional overhead associated with
  snappy frames." The gossipsub `Message.data` field already has a Protobuf length, so nothing more is needed.
- **Request/response uses the framing format**, behind a varint that gives the length of the *uncompressed* SSZ bytes.
  "To support large requests and response chunks, snappy-framing is used."

> **Example.** A response chunk carrying a `StatusV2` on a request/response stream:
>
> ```text
> == Req/resp response chunk for Status: result + varint + snappy FRAMES (112 B on the wire)
>      0  00                               result code 0 = success
>      1  5c                               varint: SSZ length 92
>      2  ff 06 00 00 73 4e 61 50 70 59    stream identifier: type ff, length 6, "sNaPpY"
>     12  01 60 00 00 97 7c 27 3d          uncompressed chunk: type 01, length 96,
>                                          masked CRC32C 3d277c97
> ```
>
> One result byte (Chapter 22 lists the codes), the varint `5c` = 92, the 10-byte stream identifier, and an 8-byte
> chunk header: type `01` (stored uncompressed, because 92 bytes of hashes do not compress), length `0x000060` = 96 =
> 4 bytes of checksum + 92 bytes of data. Then the 92 SSZ bytes follow. 1 + 1 + 10 + 8 + 92 = 112 bytes.

The execution layer made the opposite choice for its whole stream: since EIP-706, every devp2p message after `Hello`
is one Snappy *block*, and "Snappy framing is **not** used, since the DEVp2p protocol already message oriented"
(Chapter 9).

### 3.7.3 Snappy output is not canonical

Snappy compresses well enough, but it does not give one output per input. A compressor may choose different
literals and copies, and the EIP-706 authors say it directly: "There is more than one valid encoding of any given
input", and different implementations "might produce slight variations in the compressed form". So nobody may hash
compressed bytes. The consensus layer computes a gossip message's ID from the *decompressed* payload, with a domain
byte that separates valid from invalid Snappy (Chapter 19), because "compressed snappy messages are not guaranteed to
be unique for a given decompressed message" (consensus-specs PR #2089, October 2020). The same rule applies to
storage: identify data "by its uncompressed canonical hash, not post-compression checksum", as a client developer put
it in the history-expiry discussion of January 2024.

> **Design decision: one encoding, `ssz_snappy`, named in every topic and protocol ID**
>
> - **The question.** Should the consensus layer allow several encodings (plain SSZ, compressed SSZ, perhaps others),
>   and how should a node know which one a message uses? 2019-2020.
> - **The options.** (a) Several encodings, negotiated per connection. (b) Several encodings, each on its own set
>   of topics. (c) One encoding for everybody, with its name in the topic string (`/eth2/<digest>/<name>/ssz_snappy`)
>   and in the request/response protocol ID, so that a future change is possible.
> - **The choice and the reason.** (c). Naming the encoding in the protocol ID was agreed in consensus-specs PR #1281
>   (July 2019) because it "seems to be in the spirit of libp2p and gives us flexiblity". For gossip the phase0
>   specification rejects several encodings: they "would require the presence of relayers to translate between encodings
>   and topics so as to avoid network fragmentation", or double publishing. The early specification still allowed plain
>   `ssz` next to `ssz_snappy`; it was removed in July 2020 (issue #1931) after one client team's security audit
>   "concluded allowing these two options is a security risk that can result in a network partition", and another team
>   noted that "supporting both, when writing a new client, is more work". The suffix stayed: "For future extensibility
>   with almost zero overhead now".
> - **If we had chosen differently.** With (a) or (b), a node that spoke only plain SSZ could not receive a block that
>   was published only in compressed form: the network would split by encoding unless some nodes translated between
>   topics, and translators add a hop of latency to every message. With no suffix at all, a later change of encoding
>   could not run old and new topics side by side at a fork. The cost of (c) is small: `/ssz_snappy` adds 11 bytes to
>   every topic string, and a topic string travels in every gossip message (section 3.6).
> - **Status.** Mainnet since genesis (2020-12-01); `ssz_snappy` is still the only encoding (November 2026).

> **Design decision: Snappy, not no compression and not zstd or gzip**
>
> - **The question.** Should the consensus layer compress its messages, and with which algorithm? 2019-2020.
> - **The options.** (a) No compression. (b) Compression negotiated by libp2p for the whole connection. (c) Snappy in
>   the application. (d) A stronger general-purpose compressor such as zlib/gzip or zstd.
> - **The choice and the reason.** (c). The phase0 specification explains why not (b): libp2p had no negotiable
>   compression, and "Compression tends not to be a one-size-fits-all problem", so "the wisest choice is to consider
>   libp2p a messenger of bytes, and to make application layer participate in compressing those bytes". For Snappy it
>   gives three reasons: it "is used in Ethereum 1.0", it "is well maintained by Google, has good benchmarks", and it
>   "can calculate the size of the uncompressed object without inflating it in memory. This prevents DOS vectors".
>   A client developer later added simplicity as the main argument: Snappy decoding "can be implemented in a page of
>   code", and "I would (probably) have gone with zlib actually if it wasn't for the fact that snappy already
>   necessarily exists in all clients" (history-expiry channel, 2024-01-09).
> - **If we had chosen differently.** With (a), every node would upload the zero bytes of every fixed-width integer
>   in every copy of every message; for small attestations this changes little (240 against 231 bytes), but for
>   blocks with empty or repetitive fields and for sync, where EIP-706 measured a 60 % saving, it would be a large
>   waste on home upload links. With (d), messages could be somewhat smaller: a client developer wrote in 2025 that
>   zstd compresses better than Snappy "although I haven't looked at this for a while". The sources contain no
>   measurement of zstd against Snappy on Ethereum messages. Two facts limit the possible gain: the largest parts of
>   consensus messages (hashes, signatures, blob data) do not compress with any algorithm (Table 3.4), and a stronger
>   compressor costs more CPU on the critical path of every hop. It would also add a second compression library to
>   every execution-and-consensus node, which already ships Snappy for devp2p.
> - **Status.** Mainnet since genesis (2020-12-01) on the consensus layer; on devp2p since 2017 (EIP-706).

> **Design decision: Snappy blocks for gossip, Snappy frames with an uncompressed-length prefix for request/response**
>
> - **The question.** Which Snappy format on each domain, and what goes in front of a request/response payload?
>   Debated in February-March 2020; consensus-specs PR #1606 merged 2020-03-09.
> - **The options.** For the length prefix, a researcher listed them in the networking channel (2020-02-03): "A) we
>   prefix the length of the compressor output to then decompress and decode the chunk as whole. B) we prefix the
>   length of the actual data, stream compression and decompression ... Maybe we can do an option C: length prefix
>   for both". Another developer proposed no prefix at all, since Snappy carries the length. And for each domain,
>   block or frames.
> - **The choice and the reason.** Option B with frames for request/response; plain blocks for gossip. The argument
>   against A was memory: it needs "3 copies ... of the chunk in memory. Fine if we don't plan for big chunks, but not
>   pretty", while with B "you can compress on the fly, and don't need to buffer the full compressed thing". One
>   client team (which had implemented A) argued the gain was small; the spec editors were "pro frames" because they
>   "could be more useful for larger objects in the future". The specification adds a protection argument: the
>   uncompressed length enables "much stricter message length limiting based on SSZ type information", and a reader
>   "MUST NOT read more than `max_compressed_len(n)` bytes" after a prefix n. Gossip keeps blocks because its
>   messages are small and the Protobuf field already delimits them.
> - **If we had chosen differently.** Frames on gossip would add 10 + 8 = 18 bytes to every message (Table 3.4: 231
>   becomes 249 bytes for an attestation, about 8 % more), on the busiest message type of the network. Blocks on
>   request/response would force a node to hold a whole response chunk (up to 10 MiB, section 3.8) compressed and
>   uncompressed in memory before it can check anything, and option A would add a third copy. On the other hand,
>   frames carry a CRC-32C per chunk, which TLS or Noise already makes redundant on an authenticated channel, and two
>   formats mean two code paths that must both be tested.
> - **Status.** Mainnet since genesis (2020-12-01), unchanged; blob and column sidecar responses (Deneb, Fulu) use
>   the same framing.

## 3.8 Message size limits

### 3.8.1 The problem: a small message that asks for a lot of memory

Compression creates an attack. Mallory can send a few kilobytes of Snappy data that claim an uncompressed size of
gigabytes: a **decompression bomb**. More generally, a receiver must buffer, decode, validate, store and forward every
message, and an attacker chooses the sizes. So every Ethereum wire format has explicit limits, and they are set on the
*uncompressed* size, which Snappy reveals before decompression.

### 3.8.2 The limits on each layer

On the consensus layer, one constant has governed both domains since consensus-specs PR #4045 (merged 2025-01-09):

```text
MAX_PAYLOAD_SIZE      = 10 × 2²⁰                              = 10,485,760 bytes (uncompressed)
max_compressed_len(n) = 32 + n + n // 6                       (Snappy's worst case)
max_compressed_len(MAX_PAYLOAD_SIZE)
                      = 32 + 10,485,760 + 1,747,626           = 12,233,418 bytes
max_message_size()    = max(12,233,418 + 1,024, 1,048,576)    = 12,234,442 bytes
```

(10,485,760 // 6 = 1,747,626.) The phase0 specification states three rules for gossip: the encoded `RPC` frame,
"including control messages, framing, topics, etc", must not exceed `max_message_size()`; the compressed `data` must
not exceed `max_compressed_len(MAX_PAYLOAD_SIZE)`; and the uncompressed payload must not exceed `MAX_PAYLOAD_SIZE` "or
the type-specific SSZ bound, whichever is lower". The extra 1,024 bytes leave room for "a small amount (1 KiB) of
gossipsub overhead" next to one maximum-size message. On request/response streams, the varint length must be within
the type bound or `MAX_PAYLOAD_SIZE`, and the reader stops after `max_compressed_len(n)` bytes.

The type bound is the sharper tool. An attestation cannot be larger than a few hundred bytes, so a client can drop a
megabyte that claims to be one after reading its length, without decompressing. Blocks are the exception: the phase0
rationale calls them "currently the only message type without a practical SSZ-derived upper bound on size". The new
progressive SSZ types of section 3.9 have no static bound, so Gloas needs another source for the limit. Until 8 December
2026 it named maximum sizes as constants. Since then each progressive list type declares a `LIMIT`, and the decoder
rejects a longer list while it reads (consensus-specs pull request #5642). The largest `SignedAggregateAndProof` of
Gloas, for example, has 16,829 bytes.

On the execution layer, an RLPx frame length has 24 bits, so a message is at most 16 MiB. Because Snappy (EIP-706)
lets a small frame expand, the RLPx specification adds: "Messages carrying uncompressed data larger than 16 MiB
should be rejected by closing the connection". The `eth`
specification adds that "practical limits for the eth protocol are lower, typically 10 MiB", plus soft limits per
request type (Chapter 10).

> **Design decision: limit the uncompressed payload, at 10 MiB**
>
> - **The question.** How large may one consensus message be, and is the limit on compressed or uncompressed bytes?
>   Set at genesis, raised at Bellatrix (2022), restated in 2025.
> - **The options.** (a) 1 MiB, the genesis value of `GOSSIP_MAX_SIZE` and `MAX_CHUNK_SIZE`. (b) 10 MiB from Bellatrix.
>   (c) 15 MiB, proposed in December 2024 (PR #4041). (d) A limit on compressed bytes only.
> - **The choice and the reason.** (b), as one constant `MAX_PAYLOAD_SIZE` with derived compressed and frame limits.
>   Bellatrix raised the limit because an execution payload's `transactions` "can validly exceed" 1 MiB: a block of
>   about 30 million gas "filled entirely with data at a cost of 16 gas per byte can create a valid `ExecutionPayload`
>   of ~2 MiB". The limit is on uncompressed bytes "to protect against decompression bombs". The 15 MiB proposal was
>   decided against at an All Core Devs call in December 2024.
> - **If we had chosen differently.** With (a), a valid ~2 MiB block would be rejected by every node and the chain would
>   stall on it. With (c) or larger, each node would accept larger amplified messages: a block "cannot be fully verified
>   synchronously as part of gossipsub validity checks", so "invalid messages signed by a validator may be amplified by
>   the network". With (d), a few hundred kilobytes of compressed zeros could expand to gigabytes before any check. The
>   honest cost of (b): 10 MiB is far above any normal block, so the limit protects memory more than bandwidth.
> - **Status.** Mainnet: 1 MiB since genesis (2020-12-01), 10 MiB since Bellatrix (2022-09-06), one constant since
>   2025-01-09. Gloas adds per-type limits (specified, not on mainnet).

## 3.9 The execution layer and SSZ

### 3.9.1 Where RLP stays

As of November 2026, RLP is everywhere on the execution layer: every devp2p message (`Hello`, every `eth/72` and
`snap` message), every discv4 and discv5 packet body, every Ethereum Node Record, every transaction, block header and
receipt, and the leaves of the Merkle-Patricia tries. Even the newest structure, the block access list of Glamsterdam
(EIP-7928), is RLP, and the header commits to it as `keccak256(rlp(BAL))`.

### 3.9.2 Where the two encodings already meet

The two layers already share objects, and at each border one encoding carries the other as opaque bytes:

- **Node records.** An ENR is an RLP list (Chapter 8). The consensus layer's `eth2` entry inside it holds an SSZ
  `ENRForkID` (fork digest 4 bytes, next fork version 4 bytes, next fork epoch 8 bytes = 16 bytes). When the
  consensus networking specification was written in 2019, "ETH1 and ETH2 cross-compatible encoding of ENRs (RLP vs
  SSZ)" was an open item (consensus-specs PR #1328); the record stayed RLP and the SSZ value went inside it.
- **Execution payloads.** Since the Merge, the beacon block carries the execution payload as an SSZ container. Its
  `transactions` field is a list of `Transaction`, and a `Transaction` is an SSZ `ByteList` whose bytes are the
  RLP-based EIP-2718 encoding of the transaction. In Gloas the block access list travels the same way: RLP bytes
  inside an SSZ `ProgressiveList[Byte]` (`slot-timeline-block-pipeline.md`).
- **The Engine API.** Between the consensus client and the execution client, the payload travels today as JSON with
  hex strings (Chapter 13). The consensus client "converts SSZ → JSON → hex-strings" and the execution client parses
  them back. EIP-8178 (Draft, created 2026-03-01) and a draft REST-plus-SSZ redesign merged into the
  `execution-apis` repository propose binary SSZ instead. A benchmark measured `getPayloadV5` with 72 blobs at about
  9.9 MB in SSZ against 19.9 MB in JSON, and 5-36 ms against 63-446 ms to encode (ethresear.ch 24324). The redesign
  explains "Why not RLP?": the consensus client already holds every field as SSZ, SSZ "pins fixed/variable lengths at
  the type level", and it gives "`hash_tree_root` for free".

### 3.9.3 Proposals to move the execution layer itself

A family of draft EIPs would replace RLP in the execution layer's own data structures:

Table 3.5 - SSZ proposals for the execution layer (status from the EIPs repository, November 2026)

| EIP | Title | Status | Created |
|---|---|---|---|
| EIP-6404 | SSZ transactions | Draft | 2023-01-30 |
| EIP-6465 | SSZ withdrawals root | Draft | 2023-02-08 |
| EIP-6466 | SSZ receipts | Draft | 2023-02-08 |
| EIP-6493 | SSZ transaction signature scheme | Draft | 2023-02-24 |
| EIP-7807 | SSZ execution blocks | Draft | 2024-10-28 |
| EIP-7919 | Pureth Meta (bundles the above) | Stagnant | 2025-03-26 |
| EIP-8178 | Binary SSZ Transport for the Engine API | Draft | 2026-03-01 |

These EIPs depend on three new SSZ types: `ProgressiveContainer` (EIP-7495, Review), `ProgressiveList` and
`ProgressiveBitlist` (EIP-7916, Review), and `CompatibleUnion` (EIP-8016, Draft). They repair the weak point of
section 3.4. A **progressive** Merkle tree "grows progressively with increased leaf count and no longer has a bounded
capacity", and "a given chunk index is always assigned the same stable" generalized index (EIP-7916). A
`ProgressiveContainer` keeps each field's generalized index stable "even when different container versions append new
fields or drop existing fields" (EIP-7495). Proofs and verifiers - including smart contracts that check beacon-state
proofs - then survive forks.

The consensus layer adopts these types first. EIP-7688 ("Forward Compatible Consensus Data Structures", Review) is part
of Gloas: the Gloas specification redefines lists such as `Attestations` as `ProgressiveList[Attestation]`, and because
progressive lists have no static limit, each of these list types declares its own `LIMIT` (section 3.8). Gloas is
scheduled for the Glamsterdam fork, which runs on the test networks Sepolia and Hoodi and starts on mainnet on 26
January 2027.

> **Design decision: keep RLP on the execution layer, for now**
>
> - **The question.** Once the consensus layer had SSZ with Merkle proofs, should the execution layer move its wire
>   protocol and its data structures to SSZ too? Open since at least 2023 (EIP-6404).
> - **The options.** (a) Keep RLP everywhere. (b) Move the data structures (transactions, receipts, blocks) to SSZ in
>   a fork, as the Pureth EIPs propose, and the wire after them. (c) Move only the borders: SSZ on the Engine API
>   (EIP-8178) and SSZ values carried inside RLP or RLP values inside SSZ, as today.
> - **The choice and the reason.** In practice (a) plus (c). No specification in the sources states a decision against
>   (b); the EIPs are Draft or Stagnant and none is scheduled. The cost of change explains the status. A transaction's
>   hash is the Keccak-256 hash of its RLP-based EIP-2718 encoding, and wallets, explorers, signing devices, smart
>   contracts that parse RLP and every execution client depend on it. Changing it touches every layer at once, and each
>   fork already has a full list of other changes. RLP works: it is compact, canonical when decoded strictly, and its
>   weakness - no field proofs - matters mainly for light clients and provers, not for nodes that execute every block.
> - **If we had chosen differently.** With (b), receipts and transactions would get stable field proofs, which light
>   clients and zero-knowledge provers want, and a node would need one encoding instead of two. The EIPs also give
>   transactions a place for new signature schemes: EIP-6404 and EIP-6493 were cited in the August 2025 discussion of
>   post-quantum transaction signatures (Chapter 39). The price would be a migration of every tool that hashes or
>   parses transactions, during which both forms must be accepted. With pure (a) and no border changes, the
>   consensus and execution clients would keep paying the JSON conversion on the Engine API: about twice the bytes for
>   a 72-blob payload, by the benchmark above.
> - **Status.** RLP: Mainnet since 2015. EIP-6404 to EIP-7807: Specified (Draft EIPs), not scheduled; EIP-7919
>   Stagnant. EIP-8178: Specified (Draft). Progressive SSZ types: Scheduled with Gloas (Glamsterdam) on the consensus
>   layer.

## 3.10 What changes in the post-quantum era

The encodings in this chapter contain no elliptic curves. RLP, SSZ, Protobuf and Snappy are not broken by a quantum
computer. SSZ's Merkle trees use SHA-256, and against a hash function Grover's algorithm gives at most a square-root
speed-up (Chapter 25), which a 256-bit output absorbs. The post-quantum consensus designs keep SSZ: the lean consensus
specification uses it, and the `pq` branch (and the older `pq-dc` branch) of the consensus specifications build on the
same SSZ types (Chapters 29 and 31).

What changes is the size of what the encodings carry, and three points of this chapter feel it:

1. **Fixed-size signature fields.** A BLS signature is a `Bytes96`. A leanXMSS signature, chosen for the Izar fork, is
   2,264 bytes (Chapter 26). If only that field changed, a 240-byte `SingleAttestation`
   would become 240 - 96 + 2,264 = 2,408 bytes, about ten times larger. Public keys change too: a leanXMSS key is a
   `Bytes40`, where a BLS key is a `Bytes48`. The new designs change more than these fields, so take the number as
   an order of magnitude. The scheme is under audit, so its sizes are not final.
2. **Compression does not help.** Signatures and proofs look random, so Snappy leaves them as literals (Table 3.4).
   Every added kilobyte of signature is a kilobyte on the wire, in every copy that gossip makes.
3. **Size bounds.** Aggregate proofs are a few hundred kibibytes (leanSpec, archived on 29 November 2026 in favour of
   EthLib, has a hard bound of 512 KiB, Chapter 27).
   They fit under `MAX_PAYLOAD_SIZE` (10 MiB), but every new message type needs a type bound that is tight enough to
   stop abuse and loose enough for honest proofs. The list limits of Gloas show the pattern (section 3.8).

One record does not survive the change in size at all: the Ethereum Node Record. Its RLP encoding is limited to 300
bytes; the experiment's `enr.py` shows that real mainnet records are 134-185 bytes today and would grow to about 1.6
kB with a Falcon-512 key and signature, or 3.8 kB with ML-DSA-44. Chapter 18 explains the record, and Chapter 38 the
proposed ways out.

## 3.11 Back to Alice's vote

We started with Alice's vote and a question: how can Bob be sure that he hashes and checks the same bytes that Alice
signed? Now we can follow the vote all the way.

Alice's client builds an `AttestationData` and computes its `hash_tree_root`, mixes in the domain, and signs the
signing root. The canonical SSZ rules guarantee that Bob, holding the same values, computes the same root. Alice
serializes a 240-byte `SingleAttestation`, compresses it to a 231-byte Snappy block, and gossipsub wraps it with
the topic in a 286-byte Protobuf frame. Bob unwraps the frame, reads the Snappy length before decompressing, checks it
against the type bound, decompresses, and computes the message ID from the decompressed bytes, so that two different
compressions of the same vote count as one message. If he later needs to prove one field of a large object to a light
client, the SSZ tree gives him a short branch.

On the execution layer, the same guarantees come from strict RLP decoding and Keccak-256 hashes of the RLP bytes,
without field proofs, and a slow set of proposals would bring SSZ there too.

What is not solved yet is everything around the bytes. Bob received the vote from a peer, but how did he find that
peer among about 9,000 nodes, and why should he believe that the peer is not one of a thousand identities run by
Mallory? That is the problem of Chapter 4.

## Summary

- A signature or a hash covers bytes, not values, so every node must turn one value into exactly one byte string; an
  encoding with this property is canonical only if the decoder also rejects every other form.
- RLP encodes byte strings and lists with a prefix byte in one of five cases; integers have no fixed width and no
  leading zeros, which makes RLP compact (3-10 % smaller than SSZ on the experiment's objects) but forces a reader to
  parse every earlier header to find a field.
- SSZ fixes the width of every basic type, places fixed-size fields at schema-defined positions, and replaces each
  variable-size field by a 4-byte offset to a variable part; a bitlist marks its end with a delimiter bit.
- `hash_tree_root` builds a SHA-256 Merkle tree over 32-byte chunks of every SSZ value, padded to the list limits, so
  one field can be proven with a few sibling hashes (96 bytes for `target` in `AttestationData`); RLP's only
  commitment is the hash of the whole encoding.
- The consensus layer signs signing roots, names blocks by their roots and derives fork digests from roots; the
  execution layer names objects by the Keccak-256 hash of their RLP bytes and commits to lists with Merkle-Patricia
  tries.
- Protobuf, with varint lengths and tagged fields, is libp2p's envelope (gossipsub frames, Noise payloads, peer-ID
  keys); it is not canonical by default, so Ethereum never hashes Protobuf bytes.
- Snappy removes zero bytes and repeats but cannot compress hashes, signatures or blobs; gossip uses Snappy blocks,
  request/response uses Snappy frames behind a varint of the uncompressed SSZ length, and message IDs hash the
  decompressed payload because Snappy output is not unique.
- Size limits are set on uncompressed bytes (`MAX_PAYLOAD_SIZE` = 10,485,760 bytes on the consensus layer, 16 MiB on
  RLPx), and SSZ type bounds let a node reject an oversized message before it decompresses anything.
- The execution layer keeps RLP because changing it touches every tool that hashes transactions; SSZ enters at the
  borders (ENR `eth2` entry, execution payloads, the proposed SSZ Engine API), and progressive SSZ types arrive first
  on the consensus layer with Gloas.

## Check yourself

1. A client's RLP decoder accepts `81 05` as the integer 5. What can Mallory do with this, and which check would
   stop it?
2. Compute the RLP encoding of the list `[1024, ""]`.
3. An SSZ container has the fields `(a: uint64, b: List[uint8, 100], c: uint32, d: List[uint8, 100])`, with b = 3
   bytes and d = 2 bytes. Write the offsets and give the total size.
4. Why does `hash_tree_root` pad a `List[T, N]` to the limit N and not to its current length? What would break
   otherwise?
5. A light client wants the `target` of an `AttestationData`. How many bytes of proof does it need, and how many
   bytes would it need with RLP and a hash of the whole encoding?
6. Two nodes compress the same SSZ block with two different Snappy libraries and get different bytes. Does anything
   break? Which part of the protocol design makes sure it does not?
7. Why does request/response put the *uncompressed* SSZ length in front of the Snappy frames, and not the compressed
   length?
8. A peer sends a gossip message on an attestation topic whose Snappy header claims 2 MB. What should your node do,
   and why can it decide without decompressing?
9. Using the experiment's numbers, why would a stronger compressor than Snappy gain little on attestations?

### Answers

1. Mallory can re-encode a valid object with the needless prefix. The object decodes to the same values but has a
   different byte string, so a different hash: duplicate detection and caches keyed by hash fail, and in a hashed
   structure two nodes could disagree. The fix is strict decoding: a single byte below `0x80` must not have a
   prefix, and the decoder must reject the input.
2. 1024 = `0x0400` → `82 04 00` (3 bytes). The empty string → `80` (1 byte). Payload 4 bytes, so the list prefix is
   `0xc0 + 4` = `c4`. Result: `c4 82 04 00 80`, 5 bytes.
3. Fixed part: a (8) + offset of b (4) + c (4) + offset of d (4) = 20 bytes. b starts at 20, so its offset is
   `14 00 00 00`; d starts at 20 + 3 = 23, offset `17 00 00 00`. Total 20 + 3 + 2 = 25 bytes.
4. Padding to the limit keeps the tree depth and the generalized index of each element constant as the list grows.
   Without it, adding an element could deepen the tree, every stored proof and hard-coded index would break, and
   the root would no longer show the type's capacity. The length mix-in then separates lists of different lengths.
5. Three sibling hashes, 96 bytes (g13, g7, g2). With RLP the light client needs the whole object, 116 bytes for this
   example, to recompute the hash. For an object this small the difference is tiny; for a beacon state it is a few
   kilobytes against hundreds of megabytes.
6. Nothing breaks, because nobody hashes or signs compressed bytes. The gossip message ID is computed from the
   decompressed payload (with a domain byte), and signatures cover SSZ signing roots. Request/response chunks are
   checked after decompression.
7. With the uncompressed length, the reader knows the exact buffer size and can check it against the SSZ type bound
   before reading, and both sides can compress and decompress frame by frame without holding the whole compressed
   chunk (option B of PR #1606). The compressed length alone would force buffering and say nothing about the type.
8. Reject it (and treat it as invalid). Snappy's block starts with the uncompressed length as a varint, and an
   attestation's SSZ type bound is a few hundred bytes, far below 2 MB. The same rule protects against decompression
   bombs.
9. Of the 240 bytes of a `SingleAttestation`, Snappy already removes most of the zero padding (240 → 231); the rest is
   a 32-byte block root, two 32-byte checkpoint roots and a 96-byte signature, which look random and do not compress
   with any algorithm (4,096 random bytes became 4,101).

## Terms introduced

- **serialization (encoding)** - turning a structured value into a byte string; deserialization (decoding) is the
  reverse.
- **canonical encoding** - an encoding in which each value has exactly one valid byte string, enforced by the encoder
  and by a decoder that rejects all other forms.
- **schema** - a type definition known in advance to sender and receiver, so that field names and types need not be
  sent.
- **RLP (Recursive Length Prefix)** - the execution layer's serialization of byte strings and nested lists, using a
  prefix byte that encodes the kind and length of each item.
- **payload (of an RLP list)** - the concatenation of the encodings of a list's elements.
- **SSZ (Simple Serialize)** - the consensus layer's serialization and Merkleization scheme, with fixed-width types,
  schema-defined positions and offsets for variable-size fields.
- **fixed part / variable part** - the two regions of an SSZ container: fixed-size fields and offsets first, then the
  bytes of variable-size fields.
- **offset** - a 4-byte little-endian number in the fixed part of an SSZ container that gives the start of a
  variable-size field.
- **delimiter bit** - the extra 1-bit after the last data bit of an SSZ `Bitlist` that marks its length.
- **SSZ type size bound** - the smallest and largest valid encoded size of an SSZ type, computed from its definition
  and list limits.
- **`hash_tree_root`** - the SSZ function that maps a value to a 32-byte SHA-256 Merkle root over its chunks.
- **chunk** - a 32-byte leaf of an SSZ Merkle tree.
- **length mix-in** - hashing a list's tree root together with its current length.
- **generalized index** - the number of a node in a binary Merkle tree, with the root at 1 and children 2g and 2g + 1.
- **Merkle proof (branch)** - the sibling hashes needed to recompute a root from one leaf.
- **signing root** - the `hash_tree_root` of an object combined with a signature domain; what consensus-layer
  validators sign.
- **fork digest** - the first 4 bytes of the root of `ForkData`, used to separate networks and forks in topics and
  records.
- **Protocol Buffers (Protobuf)** - Google's schema-based serialization with tagged, varint-delimited fields, used by
  libp2p.
- **varint** - a variable-length unsigned integer written in 7-bit groups, least significant first, with a
  continuation bit in each byte.
- **Snappy** - a fast compression format from Google made of literals and back-references, preceded by the
  uncompressed length.
- **Snappy block (raw) format / framing format** - a single compressed message versus a stream of checksummed
  chunks of at most 65,536 bytes each.
- **decompression bomb** - a small compressed message that expands to a size meant to exhaust the receiver's memory.
- **`MAX_PAYLOAD_SIZE`** - the consensus layer's limit on the uncompressed size of a gossip message or response chunk,
  10,485,760 bytes.
- **progressive SSZ types** - `ProgressiveList`, `ProgressiveBitlist` and `ProgressiveContainer`: SSZ types whose
  Merkle trees have no fixed capacity and keep generalized indices stable across forks.

## Sources and further reading

Primary sources:

- `experiments/wire-formats/` (README, `rlp.py`, `ssz.py`, `compare.py`, `snappy.py`, `results/`) - every worked
  example and both comparison tables of this chapter; read the README's limits on placeholder values.
- SSZ specification, <https://github.com/ethereum/ssz-specs> (commit `4c2f0880`, 2026-11-16; files saved in
  `sources/raw/ssz-specs/`) - the executable reference for serialization, offsets, bitfields and `hash_tree_root`.
- consensus-specs, phase0 `p2p-interface.md`,
  <https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md> - `ssz_snappy`, size limits,
  and the "Compression/Encoding" part of the design rationale.
- consensus-specs, phase0 `beacon-chain.md` (`SigningData`, `compute_signing_root`) and Gloas `beacon-chain.md`
  (progressive lists, EIP-7688) in `sources/_clones/consensus-specs/specs/`.
- Networking specifications (the devp2p repository until December 2026), `execution/eth.md` and `transport/rlpx.md`,
  <https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md> - RLP schemas of `Hello` and `Status`,
  hashing and re-encoding rules.
- RLP description, <https://ethereum.org/en/developers/docs/data-structures-and-encoding/rlp> - the five prefix cases
  with examples.
- EIP-706, <https://eips.ethereum.org/EIPS/eip-706> - Snappy on devp2p, the bandwidth measurement and the
  decompression-bomb rule.
- EIP-6404, EIP-6465, EIP-6466, EIP-6493, EIP-7495, EIP-7688, EIP-7807, EIP-7916, EIP-7919, EIP-8016, EIP-8178 (in
  `sources/_clones/EIPs/EIPS/`) - the SSZ proposals of section 3.9.
- libp2p specifications: `pubsub/README.md` (the `RPC` and `Message` Protobuf definitions) and `peer-ids/peer-ids.md`
  (deterministic Protobuf rules), <https://github.com/libp2p/specs/tree/master/pubsub/gossipsub>.
- Snappy format description, <https://github.com/google/snappy/blob/master/format_description.txt> - the block format;
  the framing format is described next to it in the same repository.

Discussions and history:

- consensus-specs PR #1281 and PR #1328 (2019), PR #1606 (2020-03-09), issue #1931 (2020-07), PR #2089 (2020-10-07),
  PR #4045 (2025-01-09) - summarised with quotations in `sources/notes/discord-cl-networking.md` (DR-7, DR-8, DR-10,
  DR-24) and saved in `sources/raw/discord-cl-networking/`.
- "Binary SSZ Engine API benchmark", ethresear.ch 24324, saved in `sources/raw/el-networking/engine-api/forum/` - the
  SSZ against JSON measurement.
- Engine API redesign draft, `refactor.md` ("Why SSZ?", "Why not RLP?"), saved in
  `sources/raw/el-networking/engine-api/`.
- The lean consensus book (`sources/raw/lean-consensus/lean_consensus_pdf.txt`), chapter 2 "Simple Serialize (SSZ)" -
  a longer introduction to SSZ and its design reasons.

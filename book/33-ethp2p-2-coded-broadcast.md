# Chapter 33. ethp2p II: erasure-coded broadcast

> **In one paragraph.** Gossipsub moves whole messages: a node receives a block, checks it, and only then sends copies
> to its mesh peers. For a vote of a few hundred bytes this is fast. For a payload of 2 MB sent from a home uplink it
> is slow, and most of the copies are wasted. ethp2p's broadcast layer cuts each object into coded chunks that relays
> forward the moment they arrive, so that every useful chunk counts and no node needs any particular one. This chapter
> explains the broadcast engine, the Reed-Solomon and RLNC strategies step by step, the wire messages, how chunks are
> checked and how nodes stop, and what the simulations show. It ends with an honest map of where coding helps and
> where it does not. Chapter 32 described the stack below; Chapter 38 turns to keys and handshakes.

**You need:** Chapter 5 (Spreading messages: the duplicates-latency-robustness triangle and the idea of coding),
Chapter 19 (Gossipsub I), Chapter 20 (Gossipsub II: `IDONTWANT`, partial messages), Chapter 23 (Blobs and data
availability: Reed-Solomon over cells and columns), Chapter 32 (ethp2p I: streams, frames, outcome codes).
**You will meet again:** Chapter 34 (Waggle), Chapter 35 (SEACAST, compared with this chapter's broadcast in one
simulator), Chapter 37 (Choosing the broadcast layer), Chapter 40 (Data availability after KZG), Chapter 41
(Migration), Chapter 42 (The decision catalogue), Chapter 43 (Open problems), Chapter 44 (Laboratory:
`experiments/gossip-sim`, `experiments/erasure-coding`).

## 33.1 The last chunk problem

Start with the home node of this book: a validator in Lisbon on a line with 100 Mbit/s down and 20 Mbit/s up. In
slot N it must publish an execution payload of 2 MB. (Chapter 32 noted that sizes of this order become likely as the
gas limit rises; a client developer estimates 2 MB as the average contended block at a gas limit of 200 million.) With gossipsub, the
node sends the whole payload to each of its mesh peers. One copy holds its uplink for

```text
2,000,000 bytes × 8 = 16,000,000 bits
16,000,000 bits / 20,000,000 bit/s = 0.8 s
```

A mesh peer cannot forward anything until it holds the whole message and has validated it. If the home node serves
its peers one after another, the first peer starts forwarding after 0.8 s, the eighth after 6.4 s. If it serves them
in parallel, all eight wait 6.4 s. Every home relay further down the path pays the same price again. Chapter 32
(Section 32.1) did this arithmetic for a 50 Mbit/s path and found between 1.6 s and 9.7 s for four hops, against
0.65 s when the payload travels in pieces. Most of those copies are also useless to their receivers, because the
receiver already got the message from somebody else.

The obvious repair is to cut the payload into pieces and to forward each piece as soon as it arrives. Call this
**plain chunking**: k pieces, each a k-th of the message, each sent as its own message. A relay now starts forwarding
after the first piece instead of after the whole payload. The transfer time is paid once, not once per hop.

Plain chunking has a hidden cost. A receiver needs *every one* of the k pieces. In a mesh, pieces arrive from several
peers that do not coordinate. Early on, almost every arriving piece is new. Near the end, the receiver lacks only one
or two pieces, and almost every arriving piece is a duplicate of something it already holds. This is the
**coupon-collector problem**, named after collecting a full set of picture cards that come one at a time at random.
If pieces arrive as independent random draws, a receiver needs on average k·H_k pieces, where H_k = 1 + 1/2 + ... +
1/k. For k = 128 that is about 695 pieces to collect 128 distinct ones.

The repair of the repair is **erasure coding** (Chapter 5). The sender turns k data pieces into n > k coded pieces,
and *any* k of them rebuild the message. A Reed-Solomon code with n = 2k, the same rate-1/2 code that PeerDAS uses for
blobs (Chapter 23), turns "I need these exact 128 pieces" into "I need any 128 of these 256". A piece is useless only
if the receiver already holds that exact piece. **Random linear network coding (RLNC)** goes further: every coded
piece is a random mixture of the originals, and almost any k mixtures rebuild the message.

> **Example.** Pieces needed when they arrive at random. The experiment `experiments/erasure-coding` computes the
> exact mean and checks it by simulation (2,000 trials each). From its output (`coupon.py`):
>
> ```text
>   k        scheme  mean sim  mean exact  p95 sim  p95 exact  mean/k
> ---  ------------  --------  ----------  -------  ---------  ------
>  16  plain k-of-k      53.9        54.1       87         90   3.381
>  16       RS n=2k      21.6        21.7       27         27   1.356
>  16  RLNC GF(2^8)      16.0        16.0       16         16   1.000
> 128  plain k-of-k     689.8       695.4      977        998   5.433
> 128       RS n=2k     177.1       176.9      192        192   1.382
> 128       RS n=4k     147.1       147.1      156        155   1.149
> 128  RLNC GF(2^8)     128.0       128.0      128        128   1.000
> ```
>
> With plain chunks, the overhead grows like ln k: 5.4 times the minimum at k = 128. A rate-1/2 Reed-Solomon code
> makes it a constant that tends to 2 ln 2 ≈ 1.39. RLNC over a field of 256 elements needs on average k + 0.004
> pieces. The model is the worst case (independent random draws, no coordination). Real gossip avoids many
> duplicates with control messages, at the cost of round trips. The rest of this chapter is about how ethp2p gets
> close to the RLNC line in practice, and what it pays for it.

So coding changes the meaning of redundancy. In gossipsub, redundancy against faults appears as duplicate copies of
the whole message. With coding, redundancy appears as *parallelism*: a node downloads useful pieces from many peers
at once, and the extra pieces in the network are spare capacity, not waste. Section 33.8 tests this claim with
numbers, and Section 33.9 shows where it stops being true.

## 33.2 The broadcast abstraction

ethp2p's broadcast layer lives in the package `broadcast/` of the Go reference implementation. Its framework is
specified in `specs/002-ec-broadcast.md` (March 2026) and, more precisely and in line with the current code, in the
specification tree of the unmerged branch `raulk/site` (21 October 2026, files `03-broadcast/01-broadcast-framework`
and `02-broadcast-protocol`). This chapter follows the code on the main branch (commit `63111f76`, 19 October 2026)
and says where the older text differs.

The framework separates two concerns. The **engine** knows about peers, streams, sessions and stopping rules. A
**strategy** knows about one code: how to cut an object, how to check a chunk, what to send next. The engine never
looks inside a chunk.

Six terms carry the design. Each is defined here once and used with this meaning for the rest of the chapter.

- A **channel** is "an interest shared by peers and bound to a specific broadcastable object type (e.g. execution
  payload, blob, BALs, zkEVM proofs)", together with one coding scheme. Peers subscribe to channels according to
  their duties. A channel has at most one local subscriber, and delivery to it never blocks: if the subscriber is
  full, the object is dropped and logged.
- An **object** is one item published on a channel, identified by the pair `(channel, object_id)`. The object ID is
  "a content address of the seed payload (for execution payloads, the beacon block)".
- A **session** is the state that one node keeps for one object. A session has one of two roles. The **origin** is
  the publisher; every other node is a **relay**.
- A **chunk** is one piece of coded data. On the wire it is a header (a strategy-specific chunk identifier) followed
  by the data. They are separate "so a receiver can cancel after the header, before any data is transferred".
- The **preamble** is session metadata from the origin: coding parameters, chunk counts, and the material that lets a
  relay check chunks (hashes, commitments or signatures). A relay cannot build its strategy before it has the
  preamble.
- A **routing update** is an opaque, strategy-specific statement of what a node holds: a bitmap of shard indices for
  Reed-Solomon, a list of ranks for RLNC. Peers use it to avoid sending what the receiver has.

A relay session moves through three stages, always forward:

```mermaid
stateDiagram-v2
    direction LR
    state "Consuming" as C
    state "Decoding" as D
    state "Reconstructed" as R
    C: accept, verify,<br/>forward chunks
    D: decode in background,<br/>refuse new chunks
    R: keep serving peers<br/>that still need chunks
    [*] --> C
    C --> D: k useful chunks held<br/>signal completion<br/>to all peers
    D --> R: deliver to app
```

Each box is a stage with what the relay does in it; the label on an arrow is what moves the relay to the next
stage, and what it does at that moment. The origin is not in the picture: it holds the whole object from the start
and never changes stage.

Two rules in this picture matter more than they seem. First, **relays forward before they reconstruct**. After every
accepted chunk the engine asks the strategy what to send next, so a chunk leaves a relay long before the relay can
decode anything. This is the pipelining of Section 33.1. Second, a node tells its peers that it is complete *before*
it decodes. The framework gives the reason: "Notification happens before decode completes because decode failure is
non-recoverable. There is no case in which the node would resume accepting chunks after completeness has been
signaled." Section 33.7 returns to this.

The strategy is a Go interface with generic type parameters for the chunk identifier and the routing-update type.
Its main methods, in the order in which a chunk meets them:

| Method | Called when | What it returns or does |
|---|---|---|
| `HaveChunk(id)` | a chunk header arrives | true if the node already holds this chunk; must have no false positives |
| `DedupKey(id)` | before reading data | a key that groups "equivalent" in-flight chunks (same RS shard index) |
| `VerifyChunk(peer, id, data)` | after the data arrives | a verdict, or `VerdictPending` for asynchronous checks (KZG, BLS) |
| `TakeChunk(peer, id, data, dedup)` | after `VerdictAccepted` | a verdict, and `complete = true` once the object can be decoded |
| `RoutingUpdate(peer, r)` | a peer's routing update arrives | the in-flight sends that are now redundant, so the engine can cancel them |
| `PollRouting(force)`, `PollChunks()` | after each accepted chunk | the next routing update to send, and the next chunks to dispatch, per peer |
| `ChunkSent(peer, handle, err)` | a send ends | called exactly once per dispatch; the engine never retries |
| `Decode()` | after completion | the object, computed on a background goroutine |

Table 33.1 - The main methods of the broadcast strategy interface (`broadcast/`, main branch, October 2026)

The possible verdicts are `VerdictAccepted`, `VerdictRedundant`, `VerdictDecoding`, `VerdictSurplus`,
`VerdictInvalid` and `VerdictPending`. All calls run on the channel's single goroutine, "no locks on hot path",
except the asynchronous verification channel, the decode, and close. A strategy is created by a **scheme**, a factory
with a name and two constructors: `NewOrigin(id, payload)` returns a strategy and a preamble; `NewRelay(id,
preamble)` returns a strategy built from a received preamble.

> **Design decision: a pluggable strategy behind a fixed wire protocol**
>
> - **The question.** Should the broadcast protocol be built around one code, or should the code be a replaceable
>   part? Decided when the framework was written (published March 2026).
> - **The options.** (a) One fixed code, with its parameters in the wire format, as EIP-8411 does for its 64 Merkle
>   chunks. (b) A framework whose wire messages carry chunk identifiers, preambles and routing updates as opaque bytes,
>   with the code supplied by a strategy per channel. (c) A fully modular design in the libp2p style.
> - **The choice and the reason.** (b). The specification: "adding a new scheme requires implementing the Strategy
>   interface, with no changes to the wire protocol, session machinery, or stream multiplexing." The authors reject
>   (c) explicitly; the framework "simply exposes calculated flexibility in peering, routing, verification, and
>   gossip". The choice let the team run Reed-Solomon and RLNC on the same engine and compare them.
> - **If we had chosen differently.** With (a), every change of code or chunk size would be a new protocol version,
>   and the RS-versus-RLNC comparison of Section 33.8 could not have run on identical machinery. With (b), peers that
>   disagree on a channel's scheme cannot exchange that channel at all, and versioning a scheme is the scheme's own
>   job: the engine cannot help. An Ethereum specification would still have to fix one scheme per channel, so the
>   flexibility mostly serves research.
> - **Status.** Implemented in the Go reference implementation; the only production-candidate strategy is
>   Reed-Solomon (November 2026). Not part of any Ethereum specification.

## 33.3 The wire: three kinds of stream

Chapter 32 (Sections 32.7 to 32.9) described the stream header, the frame format `uvarint(type) || uvarint(len) ||
payload`, and the outcome codes. Broadcast uses three kinds of unidirectional stream, and it never uses a
bidirectional one. On the main branch each stream starts with `uvarint(family) uvarint(protocol)`, on the unmerged
single-protocol branch with `uvarint(protocol) uvarint(kind)`; for broadcast both give the same two bytes.

Table 33.2 - The three broadcast stream types (`broadcast/protocol.go`, `broadcast/pb/broadcast.proto`, main branch)

| Stream (header) | How many | Frames in order | Frame types | Ends with |
|---|---|---|---|---|
| control (`01 01`) | one per peer and direction | `HANDSHAKE`, then any number of `SUBSCRIBE` / `UNSUBSCRIBE` | 0, 1, 2 | end of the connection |
| session (`01 02`) | one per object, peer and direction | `OPEN`, then any number of `UPDATE` | 0, 1 | FIN (session disposed) or reset `Reconstructed` |
| chunk (`01 03`) | one per chunk | `HEADER`, then exactly one `DATA` | 0, 1 | FIN, or reset `Redundant` by the receiver |

The messages are protobuf, one per frame, except `DATA`, which is raw bytes:

```protobuf
message Bcast {
  message Handshake   { uint32 version = 1; repeated string channels = 2; }
  message Subscribe   { string channel = 1; }
  message Unsubscribe { string channel = 1; }
}
message Sess {
  message Open   { string channel = 1; string object_id = 2;
                   bytes preamble = 3; bytes initial_update = 4; }
  message Update { bytes data = 1; }
}
message Chunk {
  message Header { string channel = 1; string object_id = 2;
                   bytes chunk_id = 3; uint32 data_length = 4; }
}
```

Three fields are opaque to the engine and belong to the strategy: `preamble`, `Update.data` (the routing update) and
`chunk_id`. That is the whole wire contract between engine and strategy.

**The handshake.** Each side opens its control stream, writes `HANDSHAKE` with version 1 and the channels it is
attached to, and reads the peer's handshake *at the same time*. The branch specification explains why the two must
run concurrently: "write-then-read deadlocks when both frames are large". A broadcast frame may be up to 1 MiB
(`MAX_BROADCAST_FRAME`), while a QUIC stream starts with a receive window of 512 KiB, so two peers that both write
first could both wait for credit forever. The handshake must finish within 10 s.

**Opening a session.** When a node attaches a peer to a session, it opens a session stream and sends `OPEN` with the
preamble and `initial_update`, its current routing state, "so no round trip is spent on redundant sends". The branch
specification's example, for object `m1` on channel `blocks` with a 2-byte preamble and a 1-byte initial update:

```text
01 02                    stream header: broadcast, session
00 13                    frame OPEN, length 19
0a 06 62 6c 6f 63 6b 73  Open.channel = "blocks"
12 02 6d 31              Open.object_id = "m1"
1a 02 aa bb              Open.preamble
22 01 01                 Open.initial_update
```

If the receiver already has a session for this object, it still applies the opener's `initial_update`.

**Sending a chunk.** Section 32.9 showed a chunk stream with 4 bytes of illustrative data. A real Reed-Solomon chunk
of 16 KiB, shard number 3, looks like this. The chunk identifier is the protobuf `ChunkIdent{index = 3}`, two bytes
`08 03`, and 16,384 is the uvarint `80 80 01`:

```text
01 03                    stream header: broadcast, chunk           2 B
00 14                    frame HEADER, length 20                   2 B
0a 06 "blocks"           Header.channel                            8 B
12 02 "m1"               Header.object_id                          4 B
1a 02 08 03              Header.chunk_id = ChunkIdent{index: 3}    4 B
20 80 80 01              Header.data_length = 16,384               4 B
01 80 80 01              frame DATA, length 16,384                 4 B
<16,384 bytes of shard 3>
FIN
```

The framing costs 28 bytes for 16,384 bytes of data, 0.17 %. (QUIC adds its own stream and packet overhead, which is
the same for any protocol on QUIC.) The receiver reads the header first, within 5 s. If no session exists yet for
the object, it parks the stream unread (at most 32 parked streams per object and channel). If it already holds shard
3, or its session has passed `Consuming`, it resets the stream with `Redundant` (protocol value 2, wire code 5)
without reading `DATA`. Otherwise it reads `DATA` (again within 5 s), checks `HaveChunk` a second time, then calls
`VerifyChunk` and `TakeChunk`.

The reset saves the bytes that the sender has not yet written. It cannot recall bytes that are already in flight;
those still cross the link and are discarded. How many bytes that is depends on timing. In SEACAST's comparison of
November 2026, ECBroadcast received about 3.7 MiB per node for a 1 MiB payload, and the comparison's author reads most
of these bytes as duplicates that arrived before a cancellation took effect (Chapter 35, Section 35.10.2; an
interpretation, not a separate measurement).

A broadcast between Alice (origin), Carol (relay) and Bob looks like this. The control streams were opened when the
peers connected.

```mermaid
sequenceDiagram
    participant Alice as Alice (origin)
    participant Carol as Carol (relay)
    participant Bob as Bob (relay)
    Alice->>Carol: 01 02 OPEN(preamble, initial_update=all 1s)
    par
        Alice->>Carol: 01 03 HEADER+DATA s0
    and
        Carol->>Bob: 01 02 OPEN(preamble)
    end
    par
        Alice->>Carol: 01 03 HEADER+DATA s1
    and
        Carol->>Bob: 01 03 HEADER+DATA s0
    end
    par
        Alice->>Carol: 01 03 HEADER+DATA s5
    and
        Carol->>Bob: 01 03 HEADER+DATA s1
    end
    Note over Alice,Carol: ...
    Bob->>Carol: 01 02 OPEN, UPDATE(bitmap)
    Carol->>Bob: 01 03 HEADER s5
    Bob-->>Carol: reset Redundant (has s5)
    Note over Carol: Carol holds k shards
    Carol-->>Alice: reset SESS: Reconstructed
    Bob-->>Carol: reset SESS: Reconstructed
```

Each box marked "par" holds two sends that happen at the same time. Carol forwards shard 0 to Bob before she has
shard 1: she never waits for the whole object. Bob reads the header of shard 5 and resets the stream with
`Redundant` without reading its data, because he already got that shard from elsewhere. Each completed node resets
the write side of its session streams with `Reconstructed`.

> **Design decision: one QUIC stream per chunk, header before data**
>
> - **The question.** How should chunks travel: as frames on one long-lived stream per peer, or each on its own
>   stream? Decided in the first design (March 2026).
> - **The options.** (a) One stream per peer, chunks as frames, the way gossipsub sends whole messages on one shared
>   stream. (b) One stream per session, chunks as frames. (c) One unidirectional stream per chunk, header first.
> - **The choice and the reason.** (c). Per-chunk streams "mimic HTTP/3", give "better parallelization and flow
>   control", and let the receiver cancel a single chunk after its header. "Ephemeral streams are cheap in QUIC." In
>   (a) and (b) a chunk the receiver does not want sits in the same byte stream as the chunks it wants; it cannot be
>   skipped without being read, and one lost packet delays everything behind it.
> - **If we had chosen differently.** With (a), cancellation would need a new control message and would race the
>   bytes already queued, which is exactly the gossipsub problem of Chapter 20: `IDONTWANT` arrives when the copy is
>   already on the wire. The price of (c) is many streams: libp2p's limit of 5 incoming unidirectional streams made
>   eight parallel broadcasts deliver nothing, and ethp2p raised it to 256 (16,384 in simulation; Chapter 32,
>   Section 32.4). It also ties the design to a transport with cheap streams and per-stream reset, that is, QUIC.
> - **Status.** Implemented (Go reference, November 2026).

## 33.4 The Reed-Solomon strategy, step by step

Reed-Solomon (RS) is the strategy that the ethp2p authors propose for production. Its specification is
`specs/003-ec-broadcast-rs.md`; the code is in `broadcast/rs/` and uses the Go library `klauspost/reedsolomon`
v1.12.5. We follow one object through it.

### 33.4.1 Encoding

The code is **systematic**: the first k shards are the message itself, cut into k equal pieces (the last one padded),
and the remaining n − k shards are parity. Any k of the n shards rebuild the message. Chapter 23 showed the same
property for blob cells; `experiments/erasure-coding` (Part 1a) works a hand example over GF(17) in which three
survivors out of six give back the data and two survivors give nothing at all.

The origin chooses k and n from its configuration (`broadcast/rs/types.go`, `DefaultConfig`):

Table 33.3 - Reed-Solomon strategy parameters and defaults

| Parameter | Default | Meaning |
|---|---|---|
| `DataShards` (k) | 16 | the message is cut into k equal pieces |
| `ParityShards` (n − k) | 16 | any k of the n shards decode |
| `ChunkLen` | 0 | if > 0, the shard length in bytes is fixed; k = ⌈length / `ChunkLen`⌉ and n − k = k |
| `BitmapThreshold` | 50 | percentage of the n shards a node must hold before it sends bitmaps (0 = always) |
| `ForwardMultiplier` | 4 | maximum successful sends of one shard by one relay; the origin is unlimited |
| `DisableBitmap` | false | never send bitmaps |

So the default always uses a rate-1/2 code. With the defaults, a 2 MiB payload becomes 32 shards of 128 KiB. ethp2p's
2 MiB benchmarks instead set `chunk_len: 16384`, which gives k = 2,097,152 / 16,384 = 128 data shards and n = 256. At
256 shards or more the library switches to the Leopard algorithm, which needs shard lengths that are multiples of 64
bytes. Issue #7 of the repository asks that this algorithm be specified, because a client in another language must
produce exactly the same parity bytes.

### 33.4.2 The preamble

The origin hashes every shard with SHA-256 and the whole message once more, and puts everything into the preamble:

```protobuf
message Preamble {
  int32 num_data = 1;         // k
  int32 num_parity = 2;       // n - k
  int32 length = 3;           // unpadded message length
  repeated bytes hashes = 4;  // SHA-256 of each shard; "Provisional"
  bytes hash = 5;             // SHA-256 of the whole message
}
message ChunkIdent { int32 index = 1; }
```

> **Example.** The preamble for the 2 MiB benchmark (k = 128, n = 256). Each hash entry costs a tag byte, a length
> byte and 32 bytes: 34 bytes.
>
> ```text
> hashes:     256 × 34 B                          = 8,704 B
> hash:       1 + 1 + 32                          =    34 B
> num_data:   tag + uvarint(128) = 1 + 2          =     3 B
> num_parity: tag + uvarint(128) = 1 + 2          =     3 B
> length:     tag + uvarint(2,097,152) = 1 + 4    =     5 B
> total                                           = 8,749 B
> ```
>
> About 8.7 KB, or about seven QUIC packets of 1,300 bytes. The preamble grows linearly with n. The
> execution-payload draft wants the preamble to fit into one packet (Section 33.5), so this format cannot stay.

### 33.4.3 Verification

When a shard arrives, the strategy checks that its index lies in [0, n) and that SHA-256 of the data equals
`hashes[index]`. The check is synchronous and costs one hash of 16 KiB. "A single invalid chunk cannot corrupt the
decode; it is caught and rejected before entering the strategy's state." After decoding, SHA-256 of the output must
equal `hash`, which catches any inconsistency that slipped through. Section 33.5 discusses what this scheme does not
protect against.

### 33.4.4 Routing: bitmaps

The routing update is a bitmap: bit i says "I hold shard i", stored as bit (i mod 8) of byte (i div 8). For 10
shards with 0, 3 and 9 held, the bitmap is `09 02`. A receiver ORs each bitmap into its view of that peer, and the
strategy returns the in-flight sends that have become redundant so the engine can cancel them.

A node does not send bitmaps from the start. It waits until it holds `BitmapThreshold` = 50 % of the n shards; after
that, every accepted shard triggers an update. The origin is the exception: it sends its all-ones bitmap at once
(as `initial_update`), which also tells every peer that it is the origin, a disclosure the specification notes.

> **Design decision: bitmaps only after half of the shards**
>
> - **The question.** When should a relay start telling peers what it holds? Set with the RS strategy (March 2026).
> - **The options.** (a) From the first shard, an update per accepted shard. (b) Never; rely on optimistic marks
>   (a sender assumes a shard arrived once its send succeeded). (c) Only after a threshold L of the shards is held.
>   (d) On a timer (development builds sent updates every 25 ms).
> - **The choice and the reason.** (c) with L = 50 %. Early updates would flood the network "when the node has very
>   little to report, and where the coupon collector problem is not yet visible"; the integration draft calls 0.5
>   "the point where simulation shows the coupon collector problem starting to dominate". The 25 ms timer was dropped
>   because it "never found anything the event poll had not already sent".
> - **If we had chosen differently.** Our simulation (Section 33.8) shows the cost of the threshold with a rate-1/2
>   code: a node reaches 50 % of n = 2k shards exactly when it holds k shards and completes, so in practice it never
>   sends a bitmap before it is done, and relays route on optimistic marks only. With L = 0 (option a), the 2 MB
>   median fell from 1.59 to 1.50 s and waste from 1.89 to 1.63 copies per node, at the price of 160 instead of 10
>   control messages per node. ethp2p's own large-message benchmark configurations use 0 or 100, not the default.
>   SEACAST's comparison (Chapter 35, Section 35.10.1) ran ECBroadcast from one of these files, with threshold 0, so
>   the default of 50 has not been tested there either.
> - **Status.** Implemented, default 50; the specification calls the best value "an open empirical question".

### 33.4.5 Dispatch: the emit planner

After each accepted shard, the engine calls `PollChunks`, and the strategy decides what to send to whom. RS relays
cannot make new shards: they can only forward shards they hold. So their only lever against the coupon-collector
tail is the *order* in which they send. The **emit planner** is a min-heap of shards keyed by **allocation count**,
the number of sends of that shard started (and not undone) across all peers. Ties are broken by a per-relay random
priority:

```go
priority = (seed ^ uint64(idx) * 0x9E3779B97F4A7C15) >> 32  // random seed
```

The constant is the 64-bit golden-ratio multiplier of **Fibonacci hashing**. Two neighbouring relays that hold the
same shards with the same counts still prefer different shards, "reducing duplicate transmissions without explicit
coordination". The origin uses priority 0.

For every peer that has not completed, the planner pops the least-allocated shard and sends it if three conditions
hold: the peer's bitmap does not contain it, it is not already in flight to that peer, and (for relays only) the
shard's forward count is below `ForwardMultiplier` = 4. Otherwise it tries the next entry. One shard per peer per
poll. On success, the strategy marks the shard as present at the peer (optimistically) and adds 1 to the forward
count. On failure, it clears the mark and undoes the allocation, without charging the forward budget, because "a
shard whose send failed would otherwise look offered, rank behind untouched shards, and starve".

> **Example.** Carol, a relay, holds shards {0, 3, 7} of an object with k = 4, n = 8. She has two peers, Bob (bitmap
> empty) and Dave (holds 3). Allocation counts: shard 0 sent once, 3 and 7 never. Suppose her tie-break prefers 7 to
> 3. For Bob, the planner pops shard 7 (count 0, wins the tie), sends it, and its count becomes 1. For Dave it pops
> shard 3 (count 0), but Dave holds it, so it tries the next entry: 0 and 7 both have count 1, and whichever wins the
> tie-break is sent. A relay with a different seed would start Bob on shard 3 instead. In both cases the least-sent
> shard leaves first.

Origins have no forward limit: they send each shard to every peer that still needs it. Relays may send each shard at
most four times. This caps a relay's upload at 4 × n shards per object, which for a rate-1/2 code is at most 8 times
the object size.

### 33.4.6 Decoding

When `TakeChunk` has seen any k distinct valid shards, it returns `complete = true`. The engine signals completion to
all peers, moves to `Decoding`, and calls `Decode` on a background goroutine: clone the shards, `ReconstructData`,
concatenate the k data shards, trim to `length`, compare SHA-256 with `hash`. Decode failure is final.

### 33.4.7 Why relays that cannot recode still hurt

The emit planner reduces the tail but cannot remove it. The specification says so: the mechanisms "reduce but do not
eliminate the coupon collector tail; further topological optimizations are under investigation". A small experiment
shows the root cause.

> **Example.** Three relays each hold 6 random shards of an RS code with k = 16, n = 32. Together they hold 18 shards,
> more than k. The source goes offline, and a receiver pulls pieces from random relays. From
> `experiments/erasure-coding` (`rlnc.py`, Part 3b, 1,000 trials):
>
> ```text
> 3 relays (18 pieces held in total)
>                                scheme  P(decode)  mean pulls  p95 pulls
> RS n=2k, relay forwards stored symbol      0.295        53.3         92
>     RLNC, relay forwards stored chunk      1.000        35.9         51
>      RLNC, relay RE-CODES (fresh mix)      1.000        18.9         26
> ```
>
> The three RS relays' random sets overlap and cover on average 32 × (1 − (26/32)³) ≈ 14.8 distinct shards, fewer than
> 16, so the receiver can decode only 29.5 % of the time. An RS relay with fewer than k shards cannot create the
> missing ones. Section 33.6 explains why the RLNC rows look so different.

This is the structural weakness of RS in a mesh. Inside the network, diversity comes only from the origin and from
the order in which relays forward. The specification nevertheless claims that with bitmaps, least-allocated-first
and the Fibonacci tie-break, "these mechanisms bring RS within ~10% of RLNC's p90 latency across all benchmarked
message sizes". Section 33.8 tests that claim.

## 33.5 Checking a chunk before forwarding it

Gossipsub validates a whole message before it forwards it: a block carries its proposer's signature, and a node that
forwards an invalid block is penalised by its peers' scores (Chapter 20). A coded relay forwards a chunk long before
it has the object, so it can check only the chunk itself. If it cannot, Mallory can inject garbage chunks that
honest relays copy across the network, and every receiver discovers the damage only when decoding fails. Because
decode failure is final (Section 33.2), one bad chunk accepted early can cost a node the whole object for that slot.
So the question for every coded design is: **what lets a relay check one chunk alone, and who vouches for it?**

**Today: hashes in the preamble.** The RS strategy checks each shard against a SHA-256 hash listed in the preamble
(Section 33.4.3). This is cheap and synchronous, and a bad shard never enters the strategy's state. But it moves the
question one level up: who vouches for the preamble? The specification answers honestly: "Nothing binds the preamble
to a publisher, so a peer that opens a session with its own preamble can broadcast any object under any object
identifier the framework accepts." The application will eventually reject a fake block when it validates the decoded
object, but by then the bandwidth is spent. The framework also "applies no penalty to a peer that sends an invalid
chunk", and it does not validate routing updates: "A peer can advertise false inventory ... The cost is bandwidth,
not correctness." Peer scoring is left to the application, which ethp2p does not yet have (Chapter 32, Section
32.10).

The preamble also has a size problem. It needs the whole object to compute all n hashes, so the origin cannot start
sending until it has encoded everything, and at n = 256 it is 8.7 KB (Section 33.4.2).

**Two planned replacements.** The RS specification names two modes, "and the choice may vary per channel":

1. **Builder signature.** "In contexts like ePBS where the builder's identity is known, the builder authenticates
   every chunk via a signature. Sending invalid chunks is irrational for a builder, so this alone should afford the
   required security. This method is compatible with streaming chunks out." Relays forward RS shards unchanged, so the
   signature survives every hop. The execution-payload draft adds that the preamble would carry "a signed builder
   bid" or a reference to it. One of its open questions is that "Today's builder bid signs an execution header, not
   the payload body", so this mode "may require a bid format change".
2. **Merkle commitment.** "A Merkle tree over all chunk hashes, where each chunk carries its inclusion proof. This
   does not require a known signer but requires the full chunk set to construct the commitment, therefore
   incompatible with streaming. Suitable for contexts where the publisher is anonymous, or there are multiple
   concurrent publishers."

EIP-8411 (fast payload broadcast, Section 33.10) already uses the second mode inside gossipsub. The builder's bid
carries `payload_chunks_root`, the root of a Merkle tree over the SHA-256 hashes of 64 chunks, and every
`PayloadChunk` carries a proof of depth 6. Since the bid is signed and gossiped first, the root is authenticated
before any chunk arrives. The EIP rejected KZG commitments because they "place proof generation on the builder's
critical path". A client developer added that with the bid in hand, checking a chunk is "better than today cause you
need to check a Merkle root instead of a signature".

> **Example.** The cost of a Merkle proof per chunk. A tree over n chunks has depth log₂ n, and the proof carries one
> 32-byte hash per level.
>
> ```text
> EIP-8411:  n = 64   depth 6   6 × 32 = 192 B per chunk
> ethp2p:    n = 256  depth 8   8 × 32 = 256 B per chunk   (1.6 % of a 16 KiB shard)
> ```
>
> The preamble shrinks from 8,749 bytes to one 32-byte root plus the signature that covers it. The cost moves from
> one large message at the start to a small, constant addition to every chunk.

**RLNC has no hash to check.** A relay that recodes creates a combination nobody has seen before, so no precomputed
hash can match it. The RLNC specification is explicit: "A single malicious chunk with valid structure but garbage
data corrupts the generation's basis, detectable only at decode time." This is a **pollution attack**, and it is
worse in RLNC than a bad chunk in RS, because an honest relay that accepted the bad chunk mixes it into every
combination it sends afterwards. The repair is a **homomorphic commitment**: a commitment (KZG or Pedersen are the
specification's examples) that lets anyone check a linear combination of chunks against the commitments of the
originals, using the chunk's coefficient vector. A February 2026 research post proposes linearly homomorphic
signatures for the same purpose (ethresear.ch post 24072). ethp2p implements none of this for RLNC, because RLNC is
not a deployment candidate (Section 33.6).

> **Design decision: how to authenticate a chunk**
>
> - **The question.** What lets a relay verify a single chunk before forwarding it? Open since the first
>   specification (March 2026); the execution-payload drafts of autumn 2026 keep it open.
> - **The options.** (a) Per-chunk hashes in the preamble (implemented). (b) A builder signature on every chunk.
>   (c) A Merkle root, signed once, with an inclusion proof in every chunk. (d) Homomorphic commitments or
>   signatures, needed only if relays recode.
> - **The choice and the reason.** (a) today, as the simplest synchronous check, explicitly "Provisional". For
>   execution payloads after ePBS the team leans to (b): issue #12 (August 2026) calls builder-signed chunks "the
>   simple and protocol-aligned option for execution payloads post-Glamsterdam". EIP-8411, a separate design with the
>   ethp2p lead among its authors, chose (c) with the root in the signed bid.
> - **If we had chosen differently.** (a) cannot stream: the origin must encode everything first, and its preamble
>   (8.7 KB at n = 256) does not fit one packet, while it binds nothing to a publisher. (b) streams and needs no large
>   preamble, but costs a signature per chunk: 96 bytes with today's BLS signatures, 4.7 % of a 2 KiB chunk, and a
>   verification per chunk; Section 33.13 shows what post-quantum signatures do to this. (c) costs 192-256 bytes per
>   chunk and one signature per object, and works for anonymous publishers, but the root needs the full chunk set
>   first. (d) is the only option for RLNC, and its known instances (KZG, Pedersen, pairing-based signatures) add
>   proving cost on the critical path and are not quantum-safe.
> - **Status.** (a) implemented in ethp2p; (b) and (c) proposed for ethp2p; (c) specified in EIP-8411 (Draft,
>   considered for inclusion in Hegotá); (d) research (November 2026).

## 33.6 The RLNC strategy, step by step

Random linear network coding fixes the weakness of Section 33.4.7: relays *can* make new chunks. Its specification
is `specs/004-ec-broadcast-rlnc.md`, and its first line sets its status: "RLNC is specified and implemented here for
comparative benchmarking only. It is patent-encumbered and not a candidate for deployment." The implementation is
not in the public repository; it lives in a private repository (`ethp2p-extras`) and is enabled with a build tag.
The branch specification marks its field numbers as "illustrative". We describe it because it is the yardstick
against which RS is judged, and because RLNC proposals for Ethereum keep returning.

### 33.6.1 Chunks as mixtures

Think of the message as k vectors D₁, ..., D_k (the basis chunks). A coded chunk is a coefficient vector c = (c₁, ...,
c_k) of field elements together with the data c₁·D₁ + ... + c_k·D_k. A node that holds k chunks whose coefficient
vectors are linearly independent can solve the linear system and get back D₁, ..., D_k. The number of independent
chunks a node holds is its **rank**; at full rank, it can decode. A chunk is **innovative** for a receiver if it
raises the receiver's rank.

The field is the scalar field of **Ristretto255**, a prime-order group built on Curve25519: 253-bit elements stored as
32 canonical bytes. Payload bytes are packed in groups of 31 so that every value is a valid scalar, which "makes
chunk data ~3% larger than the raw payload". A large field is chosen so that random combinations are innovative
almost always. It would also be the field of a Pedersen commitment over the same group, which is the natural route
to the homomorphic authentication of Section 33.5. The ethp2p specification does not state this reason; it is our
reading.

### 33.6.2 Generations

Large messages are cut into **generations**, each coded separately, so that coefficient vectors and decoding stay
small. Defaults: `TargetChunkSize` 16,384 bytes, `NumChunksPerGeneration` 8, `OriginRedundancy` 16,
`ForwardMultiplier` 4 (and `NumChunks` 8 when no target size is set).

> **Example.** A 2 MiB payload with the defaults: 2,097,152 / 16,384 = 128 basis chunks, in 128 / 8 = 16 generations
> of 8. Every chunk carries its generation index and a coefficient vector of 8 scalars, 8 × 32 = 256 bytes, which is
> 1.6 % of a 16 KiB chunk. With the 3 % packing overhead, an RLNC chunk carries about 5 % more bytes than an RS shard
> of the same payload. The preamble is tiny: `{num_generations = 16, generation_size = 8, length = 2,097,152}`, with
> no hashes and no commitments.

### 33.6.3 The origin, the relays and the receivers

1. **Origin.** It first sends the basis chunks themselves, with unit coefficient vectors e_i. In the background an
   asynchronous producer computes `OriginRedundancy` × (total basis chunks) random combinations, 16 × 128 = 2,048 for
   the example, which go into a pending queue. For each peer, the origin picks from the queue a chunk of the
   generation with the lowest (sent + in flight) count for that peer, skipping generations where the peer is at full
   rank. When the queue is empty it recodes on demand.
2. **Relays always recode.** For each peer, a relay picks the eligible generation with the lowest dispatch count for
   that peer and sends a fresh random combination of everything it holds in that generation. It never forwards a
   chunk unchanged.
3. **Routing.** The routing update is a `HaveList` of (generation, rank) pairs. Unlike an RS bitmap, it reveals only
   how much a node holds, not which pieces, because any fresh combination is almost surely innovative while the
   receiver is below full rank. When a peer reports full rank for a generation, in-flight sends of that generation to
   it are cancelled.
4. **Forward budget.** Each accepted chunk grants 4 units of budget for its generation; each relay send uses one.
   Nodes that have decoded the whole message ignore the budget, "enabling pull recovery when surrounding peers have
   exhausted their budgets".
5. **Interaction count bound.** For each (peer, generation), the chunks sent to, in flight to, and received from that
   peer may not exceed the node's current rank for the generation. The reason: "chunks received from a peer already
   live in that peer's coding subspace. Sending combinations of those chunks back is mathematically redundant."
6. **Decoding.** Each arriving chunk is reduced against the node's basis in echelon form; a chunk that reduces to
   zero is not innovative and is rejected. A transformation matrix is kept up to date as chunks arrive, so at full
   rank only back-substitution remains.

> **Example.** How often is a random combination useless? `experiments/erasure-coding` (Part 3a, 2,000 trials per
> row) asks whether exactly k random combinations already decode:
>
> ```text
>   field   k  P(dec@k) sim   exact  mean extra sim  exact
>   GF(2)  16        0.2820  0.2888           1.642  1.607
> GF(2^8)  16        0.9930  0.9961           0.007  0.004
> ```
>
> Over a field of 256 elements, k random combinations decode 99.6 % of the time. Over GF(2), where mixing is XOR,
> only 29 % do and receivers need 1.6 extra chunks on average. Over Ristretto255's field of about 2^252 elements,
> the failure probability is negligible. In practice a chunk is useless only when the receiver already spans
> everything the sender knows, which is what the interaction bound and the `HaveList` try to prevent. Our gossip
> simulation found no visible difference between fields of 65,521 and 251 elements: "Field size is not why RLNC
> wins; recoding is."

Go back to the three relays of Section 33.4.7. When RLNC relays forward the chunks they hold unchanged, the receiver
needs 35.9 pulls on average (the 18 held vectors span the space, so it always decodes, but repeats cost pulls). When
they recode, it needs 18.9: every pull is a fresh mixture, useful until that relay has given the receiver all 6
dimensions it knows. RS, with the same 18 pieces, decodes only 29.5 % of the time.

RLNC is older in Ethereum's research than ethp2p. A post of January 2025 (ethresear.ch 21370) proposed RLNC for block
and blob broadcast, with 10 chunks sent as combinations to about 40 peers, and claimed in theory "5% of the bandwidth"
and "57% of the number of network hops" of gossipsub, at an extra 26 ms of proposer CPU time. Follow-up posts in
February 2026 worked on the size of the coefficient vectors and on homomorphic signatures (ethresear.ch 24149 and
24072). None of these became a specification.

> **Design decision: Reed-Solomon versus RLNC**
>
> - **The question.** Which code should ethp2p propose for deployment? Settled when the repository was published
>   (March 2026).
> - **The options.** (a) Reed-Solomon: systematic, each shard has a fixed content and can be hashed, relays forward
>   shards unchanged. (b) RLNC: relays recode, so every chunk is almost surely innovative. (c) Rateless (fountain)
>   codes such as R10, which appear in the design notes with an "attestation rate" feedback loop.
> - **The choice and the reason.** (a). RS "offers per-chunk authentication via Merkle proofs ... and sits comfortably
>   in the public domain", and "RS is already deployed in Ethereum for PeerDAS blob erasure coding, so the
>   network-level optimizations described here achieve close-to-optimal performance without adding any novelty to the
>   protocol". RLNC "is patent-encumbered and not a candidate for deployment", and it cannot be checked per chunk
>   without homomorphic commitments. The README adds that other schemes "did not appear to meet our requirements for
>   unencumbered use". The project's summary in one line: "RS has per-chunk authentication; RLNC has relay diversity."
> - **If we had chosen differently.** RLNC would remove the coupon-collector tail inside the network: in our
>   simulation RS needs 15-35 % more time than RLNC to reach 95 % of nodes (Section 33.8), and with silent relays or thin
>   connectivity the gap grows (Section 33.4.7). It would also cost about 5 % more bytes per chunk, a decoding cost
>   of O(k²) per byte within each generation, a homomorphic commitment scheme on the critical path that is not
>   quantum-safe, and legal risk that the authors judged unacceptable for a public protocol. Rateless codes would let
>   the origin keep producing pieces until it sees enough attestations, but they exist only as a sentence in the
>   design notes.
> - **Status.** RS implemented in the Go reference; RLNC specified, implemented privately for benchmarks only;
>   rateless codes an idea (November 2026).

## 33.7 Knowing when to stop

Coding solves "which pieces do I need?". It creates a new question: when does everybody stop sending? A relay that
completes still has chunks queued and in flight to it, and its peers keep producing chunks for it until they learn
that it is done. In our simulation (Section 33.8), 31-34 % of the wasted bytes for a 2 MB object, and 60-97 % for
small objects, are chunks that arrived *after* the receiver was already complete. For small objects, stopping is
where coded broadcast loses most of its remaining bytes; for large ones, about a third. (Our model has no
cancellation after the header, so it overstates this waste for ethp2p; Section 33.8.2.)

ethp2p suppresses unneeded chunks at four levels, from early to late:

1. **Routing updates.** A peer's bitmap or `HaveList` tells the sender what to skip, and a new update returns the
   in-flight sends that it makes redundant, which the engine cancels.
2. **Header before data.** If `HaveChunk` says the chunk is already held, the receiver resets the chunk stream with
   `Redundant` (wire code 5) before reading `DATA` (Section 33.3).
3. **Dedup groups.** Several concurrent reads of "the same" chunk (the same RS shard index; for RLNC, the same
   generation until it reaches full rank) share one cancellation context. "When the strategy decides the group is
   satisfied, the remaining reads are cancelled with `Redundant`, freeing stream credit and connection flow-control
   budget at once." The RS dedup key is the shard index as 4 big-endian bytes.
4. **Completion.** When `TakeChunk` first reports `complete`, the node resets the *write side* of its outbound session
   stream to every peer with the protocol code `Reconstructed` (value 1, wire code 3). A peer that sees this marks the
   node completed, cancels its in-flight sends to it and calls `DetachPeer(completed = true)`. It does not remove the
   node, "since a completed peer may still send chunks": a completed relay keeps serving others.

A FIN on a session stream means something else: the sender disposed of the session. A session is disposed when it
becomes idle (an origin or reconstructed node whose peers have all completed or left, or a consuming node whose peers
have all left), when it is replaced by a new publish with the same ID, when the channel stops, or after a time to live
(TTL) of 5 minutes from its creation. (The code on main schedules one expiry event per session; the branch
specification describes a sweep every 30 s instead, so there a session can live up to 30 s longer.) The framework sees explicit disposal as the
answer to the slot leakage of gossipsub (Chapter 32, Section 32.2): an object of slot N − 1 stops using links once its
sessions are gone. But a 5-minute TTL is 25 slots of 12 s, and the execution-payload draft lists "session lifetime vs
the attester deadline" as an open question.

**Back-pressure and bounds.** Following Chapter 32 (Section 32.8), broadcast "MUST NOT reset a stream merely because
the receiver is busy"; a slow receiver stops reading and so withholds stream credit. A node sends one chunk at a
time per peer, rotating across sessions "so one object cannot starve another", with at most 16 entries in the
outbound slot per peer and session and 5 s to open and write a chunk stream. On the receiving side: 64 session reader
slots per peer, 5 chunk-header readers per peer, 64 concurrent payload reads per session, 5 s deadlines for header
and data, and a routing queue of 16 events that drops when full, because "routing is advisory and the next update
supersedes it". The branch specification lists the known gaps itself. "Nothing bounds the relay sessions a peer can
open on a channel it is subscribed to except the 5 minute TTL", and "a peer that declares 1 MiB and sends nothing pins it until
the 5-second deadline: up to 64 MiB per session". The authors removed earlier per-peer limits and an `Overloaded`
code "with the expectation that admission will be decided by validating a session at open time", which depends on
the authenticated preamble of Section 33.5.

> **Design decision: signal completion with a stream reset, before decoding**
>
> - **The question.** How and when should a node tell its peers to stop sending? Decided in the framework (March
>   2026) and kept through the October 2026 rewrite.
> - **The options.** (a) A frame on the session stream (for example a final routing update with all bits set), sent
>   after decoding succeeds. (b) The same frame, sent at completeness. (c) A reset of the session stream's write side
>   with a dedicated code, at completeness.
> - **The choice and the reason.** (c). A reset "cannot queue behind routing updates", so it overtakes everything the
>   node has already written on that stream. Sending it before decoding saves the decode time, which is safe because
>   "decode failure is non-recoverable. There is no case in which the node would resume accepting chunks after
>   completeness has been signaled."
> - **If we had chosen differently.** With (a), every peer would keep sending during the decode, which for a 2 MiB
>   RS object is the background reconstruction plus a SHA-256 of the result, and the waste after completion
>   (already a third of all waste in our 2 MB runs) would grow. With (b), the signal could wait behind queued
>   updates on a congested stream. The price of (c) is that a node which signalled and then fails to decode, because
>   of a bad preamble for example, has no way to ask for more: it loses the object for that slot.
> - **Status.** Implemented (Go reference, November 2026). The code was "application error code `0x01`" in `002`; in
>   the current code it is protocol value 1, wire code 3.

## 33.8 What the simulations say

No coded broadcast runs on Ethereum mainnet or on a public testnet, so every number about its performance comes from
a simulator. This section puts the project's published results next to the small simulator of this book, and says
where they agree and where they do not.

### 33.8.1 The project's simulations

ethp2p's `sim/` directory has two drivers. **Shadow** is a discrete-event network simulator that runs every node as a
separate real process; it "Scales to 1000+ nodes", and ethp2p runs QUIC in it with a special profile (larger stream
limits, no path MTU discovery). **simnet** runs nodes inside one Go process with deterministic time, "Reliable up to
~16 nodes" according to its README. Topologies are drawn with node countries weighted by crawl data ("US (5031),
Germany (2241), France (1032), Finland (962)") and edge latencies from a country-to-country RTT matrix. Bandwidths:
the origin 50 Mbit/s up and 100 down, "super nodes" 1,024/1,024, regular nodes 50/50. The gossipsub baseline is
go-libp2p-pubsub v0.15 with Prysm's parameters (D = 8, D_lo = 6, D_hi = 12, D_lazy = 6, heartbeat 700 ms). The
configurations on main cover 4 to 1,000 nodes and 100 kB to 2 MiB, mostly with RS 16 + 16 or with 16 KiB chunks;
an unmerged branch adds 6 MiB and 3 MiB runs with RLNC. No result files are committed to the repository.

The only published table is in the description of pull request #27 (16 October 2026), run on simnet with a **ring
topology of degree 4**, links of 25-75 ms and 50 Mbit/s for every node. The RS runs use the default 16 + 16 shards.
The description says that the shipped configurations all target Shadow and that this simnet sweep "was driven
programmatically at matching shapes"; it does not explain how simnet ran 250 to 1,000 nodes when its README calls it
reliable up to about 16.

Table 33.4 - ethp2p's published results (PR #27, simnet, ring of degree 4)

| Run | RS p50 / p99 | gossipsub p50 / p99 | gossipsub / RS at p50 |
|---|---|---|---|
| 250 nodes, 3 × 100 KiB | 3.1 s / 6.0 s | 8.1 s / 22.8 s | 2.6× |
| 500 nodes, 1 × 2 MiB | 29.3 s / 57.9 s | 2 min 03 s / 4 min 05 s | 4.2× |
| 1,000 nodes, 1 × 1 MiB | 39.1 s / 1 min 17 s, 999/999 delivered | not reported | - |

A ring of degree 4 is a worst case for multi-hop latency: if each node links to its two nearest neighbours on each
side (the description does not define the ring further), a 500-node ring is about 125 hops deep, where mainnet is
about seven gossipsub hops deep (ProbeLab's model, Chapter 19). So the absolute times say nothing about
Ethereum; only the ratios carry information. The second published claim, that RS comes "within ~10% of RLNC's p90
latency across all benchmarked message sizes", appears in `003` without data, configurations or plots, and the RLNC
code is private. It is an author claim that nobody outside the team can reproduce today.

### 33.8.2 Our simulation

`experiments/gossip-sim` is a discrete-event simulator in one Python file, written for this book. It sends one
message through a random network and compares seven strategies, among them the gossipsub mesh with and without
`IDONTWANT`, and models of the ethp2p RS and RLNC strategies.

| Item | Value |
|---|---|
| Nodes | 10,000 (`--quick`: 2,000); each dials 50 random peers, so about 100 peers per node |
| Delay | regions NA, EU, AS, OC; one-way 10-30 ms in a region, 40-80 ms to a neighbouring region, 120-200 ms otherwise |
| Bandwidth | home node 20 Mbit/s up, 100 down; data-centre node 1 Gbit/s; 50 % home nodes by default |
| Publisher | a random home node |
| Validation | 2 ms per hop below 50 kB, 20 ms at or above (whole messages); the same once after decoding (coded) |
| Mesh | D = 8 (bounds 6-12), heartbeat 0.7 s, IHAVE/IWANT lazy path; `IDONTWANT` above 1 kB |
| `rs-chunks` | k = 16 data + 16 parity, least-allocated-first with random tie-break, `ForwardMultiplier` 4, bitmaps from 50 %, COMPLETE signal |
| `rlnc` | one generation of k = 16, exact rank tracking over GF(65521), recoding, forward budget 4, interaction bound, rank updates |
| Coded links | one chunk in flight per peer (`--window 1`), peers served round-robin |

Table 33.5 - The model of `experiments/gossip-sim` (from its README)

Its README lists what is left out: packet loss, congestion control, many messages competing for links, real
encodings, the preamble, per-chunk authentication, header-time cancellation of redundant chunks, and RLNC
generations. Control messages are free and never wait behind data, which flatters every strategy that uses many of
them. All numbers below are outputs of this model, not measurements of Ethereum.

**Message size decides.** Selected rows of the main comparison (N = 2,000, 5 seeds; times in seconds after
publication; `dup` is wasted bytes received per node in units of the message; `amplif` is total bytes uploaded
divided by N × size):

```text
 size        strategy  t50 s   +-sd  t99 s  t100 s  dup mean  amplif  late%
  1kB            mesh  0.126  0.008  0.269   0.310      7.66    8.66    0.0
  1kB       rs-chunks  0.461  0.039  0.782   0.896      1.54    2.55   64.4
  1kB            rlnc  0.350  0.019  0.601   0.703      1.00    2.00   97.1
100kB            mesh  0.455  0.054  0.641   0.761      7.84    8.84    0.0
100kB  mesh+idontwant  0.455  0.054  0.632   0.714      4.21    5.20    0.0
100kB       rs-chunks  0.533  0.028  0.848   0.957      1.57    2.57   62.6
100kB            rlnc  0.416  0.013  0.661   0.759      0.99    1.99   97.0
  2MB            mesh  2.193  0.451  2.528   5.451      8.63    9.63    0.0
  2MB  mesh+idontwant  2.187  0.451  2.505   3.197      3.29    4.29    0.0
  2MB       rs-chunks  1.612  0.039  1.905   2.054      1.90    2.90   30.8
  2MB            rlnc  1.432  0.041  1.636   1.725      1.71    2.71   34.0
```

At 1 kB, both coded strategies are slower than the mesh: RS needs 0.90 s to reach every node and RLNC 0.70 s, against
0.31 s. With 16 chunks and one chunk in flight per peer, a tiny message turns into a series of round trips. At
100 kB the mesh and the codes are close. At 2 MB the codes win: RS reaches 99 % of nodes in 1.91 s and RLNC in
1.64 s, against 2.51-2.53 s for the mesh, with about 30 % of the uploaded bytes (amplification 2.7-2.9 against
9.6; `IDONTWANT` brings the mesh to 4.3). The codes are also predictable: the seed-to-seed spread of the median is
±0.04 s against ±0.45 s for the mesh, whose speed depends on whether the home publisher's first copies happen to go
to data-centre nodes. At full size (N = 10,000, one seed) the medians at 2 MB come together (mesh 1.74 s, RS 1.76 s,
RLNC 1.62 s), and so does t99 for the mesh and RS (2.07 s and 2.05 s). The stable differences at 2 MB are the tail
(mesh t100 4.28 s, RLNC 1.93 s) and the waste (9.6 against 2.8 uploaded bytes per message byte).

**Bandwidth decides even more.** This is the central table of the experiment (2 MB, N = 2,000, 3 seeds), varying
the share of home nodes:

```text
size  home%        strategy   t50 s   t99 s  t100 s  dup mean  amplif
 2MB      0            mesh   0.505   0.722   0.782      8.17    9.17
 2MB      0       rs-chunks   0.687   0.983   1.111      2.00    3.00
 2MB      0            rlnc   0.545   0.771   0.866      1.44    2.44
 2MB     50            mesh   2.239   2.578   5.581      8.65    9.65
 2MB     50  mesh+idontwant   2.233   2.558   3.178      3.27    4.27
 2MB     50       rs-chunks   1.594   1.887   2.027      1.89    2.88
 2MB     50            rlnc   1.428   1.628   1.718      1.71    2.71
 2MB    100            mesh  10.131  15.397  16.987     10.15   11.15
 2MB    100  mesh+idontwant   9.410  11.836  12.374      3.88    4.88
 2MB    100       rs-chunks   2.719   3.018   3.108      1.41    2.41
 2MB    100            rlnc   1.981   2.245   2.332      0.49    1.49
```

With only data-centre nodes, a 2 MB copy leaves a 1 Gbit/s link in 16 ms, duplicates cost almost no time, and the
plain mesh is the *fastest* strategy (t100 0.78 s against 0.87 s for RLNC and 1.11 s for RS). With only home nodes,
the mesh needs 17.0 s to reach everyone and `IDONTWANT` 12.4 s, against 3.1 s for RS and 2.3 s for RLNC: the mesh is
5.5 times slower than RS and 7.3 times slower than RLNC. The README names two reasons. A home relay sends each peer
1/16 of the message at a time, so it starts forwarding after 125,000 × 8 / 20,000,000 = 50 ms instead of 0.8 s. And
the scarce upload is spent on pieces the receivers still lack, instead of on copies they already have.

**Chunk count and window.** More chunks mean smaller chunks and less waste at completion (RLNC at 2 MB: 1.90 wasted
copies at k = 8, 0.72 at k = 64), but with one chunk in flight per peer also more round trips: at 100 kB, RS takes
1.69 s to reach half the nodes at k = 64 against 0.43 s at k = 8. For 2 MB the best median was at k = 16 for both
codes. Allowing more chunks in flight removes the round-trip penalty (RLNC at 100 kB: t99 from 0.66 to 0.51 s with a
window of 4) but triples the waste (1.0 to 3.1 copies), because many more chunks are already on the way when
COMPLETE is sent. ethp2p's header-time cancellation would make that waste much cheaper than the model shows.

**Silent nodes.** With 20 % of nodes that receive everything and forward nothing, every strategy still reached every
honest node. The coded strategies paid in bandwidth: a silent node never sends COMPLETE or a bitmap, so its neighbours
keep feeding it until their budgets stop them, and amplification rose from 2.9 to 4.6 (RS) and from 2.7 to 3.4
(RLNC). In ethp2p a silent peer would hold stream credit rather than absorb data, so the model probably overstates
this cost.

### 33.8.3 Where the two agree and where they do not

The setting of ours that is closest to ethp2p's runs (uniform, slow links everywhere) is the all-home network.

Table 33.6 - ethp2p's published ratios next to `experiments/gossip-sim` (all home nodes, N = 2,000, 3 seeds)

| Message | ethp2p, gossipsub / RS at p50 | gossip-sim RS t50 / t99 | gossip-sim mesh t50 / t99 | gossip-sim mesh / RS at t50 |
|---|---|---|---|---|
| 100 kB | 2.6× (3 × 100 KiB, 250 nodes) | 0.68 s / 0.95 s | 0.84 s / 1.17 s | 1.24× |
| 2 MB | 4.2× (2 MiB, 500 nodes) | 2.72 s / 3.02 s | 10.13 s / 15.40 s | 3.7× |

1. **Large messages: the ratio agrees in one setting, the absolute times do not.** In the all-home setting, both
   simulators find gossipsub about four times slower than RS at the median for 2 MB (4.2× and 3.7×). The agreement
   depends on that choice: with half of our nodes in data centres the ratio falls to 1.4× (2.19 s against 1.61 s),
   and with none at home the mesh is faster. So this is a consistency check between one setting of ours and one
   topology of theirs, not a confirmation. Our times are about ten times shorter because a random graph with about
   100 peers is 3-4 mesh hops deep, while the degree-4 ring is likely over a hundred hops deep.
2. **Medium messages: they disagree.** At 100 kB ethp2p finds 2.6×, we find 1.24×. In a deep ring every hop adds a
   full store-and-forward delay for gossipsub, while chunks pipeline; with only 3-4 hops that advantage is small.
   ethp2p's run also sends three messages that compete for links, which hurts the duplicate-heavy mesh more. In our
   model the mesh is still competitive at 100 kB.
3. **RS versus RLNC: they disagree.** The specification claims RS within about 10 % of RLNC at p90. Our model finds
   RS slower at t95 by 15 % at 2 MB (1.826 s against 1.583 s) and 27 % at 100 kB (0.769 s against 0.607 s) with half
   the nodes at home, and by 35 % at 2 MB with all nodes at home (2.932 s against 2.178 s). The likely reasons are on
   our side: with the default threshold, our RS relays send their first bitmap only when they complete, while
   ethp2p's large-message configurations set the threshold to 0; with bitmaps from the start our RS median at 2 MB
   improved from 1.59 to 1.50 s, and its t95 of 1.73 s came within 10 % of RLNC's 1.58 s (one 3-seed run,
   `results/try-next.log`). Our RLNC also has no generations and no field overhead. So the claim is plausible
   with tuned bitmaps, but neither the claim nor our check is strong evidence.

A third source points in the same direction for segmentation in general. The EIP-8411 authors cross-checked their
gossipsub-based segmented design under Shadow (ethresear.ch post 26070, September 2026). For 500 nodes and a 1 MiB
payload from a home builder, whole-message gossip had medians of 4.9 s on their own harness and 3.2 s under Shadow,
both over their 3 s budget; their recommended segmented variant improved on these by 6.5× and 4.1×. Their own
conclusion: "Segmentation's advantage survives these cross-checks; the exact speedup and ranking of alternatives
depend on the network model."

A fourth source puts ethp2p's coded broadcast, SEACAST and gossipsub into one simulator. SEACAST's research harness
(Chapter 35) ran ethp2p's unmodified Reed-Solomon engine, called ECBroadcast there, through an adapter at the settings
of one of ethp2p's own benchmark files, on 500 nodes with 16 connections each and a 1 MiB payload, over ten networks.
With every node at home, 99 % of the nodes held enough chunks after 0.97 s with ECBroadcast, 0.64 s with SEACAST and
4.5 s with gossipsub, and each node received 3.7, 1.3 and 4.2 MiB. The caveats are large: ECBroadcast was not tuned,
ran at twice the connection count of its own benchmarks, and was not run in the second simulator; coding cost no time;
and nobody from the ethp2p team had replied by 2 December 2026. Chapter 35 (Section 35.10) gives the full table and
every caveat.

> **Common mistake.** Quoting simulated broadcast times as if they were mainnet times. "RS delivers 2 MiB in 29 s" and
> "RLNC delivers 2 MB in 1.7 s" are both true outputs of two different models, and neither is a prediction for
> Ethereum. Every simulator here leaves out loss, congestion control, competing traffic and real peer selection. What
> survives across models is narrower: for large objects on slow links, chunked or coded broadcast beats
> whole-message gossip by a factor of several, and wastes far fewer bytes. The size of the factor depends on the
> model.

## 33.9 Where coded broadcast helps, and where it does not

The simulations agree on a pattern, and the arithmetic explains it. The gain of coded broadcast comes from two
sources. **Pipelining** saves (hops − 1) × (message transfer time), so it grows with message size and hop count and
falls with bandwidth. **Useful bytes** save the duplicates a mesh pushes, so the gain grows with message size and
with how scarce upload bandwidth is. Its cost has three parts: round trips per chunk when few chunks are in flight,
per-chunk metadata and checks, and the waste of chunks that arrive after completion.

Table 33.7 - Where coded broadcast helps, from the simulations and arithmetic of this chapter

| Situation | Effect of coding | Evidence |
|---|---|---|
| 2 MB from home nodes, mixed network | faster at N = 2,000 (t99 1.6-1.9 s vs 2.5 s); at N = 10,000 only the tail is shorter; about 30 % of the uploaded bytes in both | gossip-sim, table 1 and N = 10,000 run |
| 2 MB, all home nodes | 5.5-7.3× faster to reach everyone | gossip-sim, home sweep; ethp2p 4.2× at p50 |
| 2 MB, all data-centre nodes | mesh is as fast or faster | gossip-sim, home sweep (0.78 s vs 0.87-1.11 s) |
| 2 MB from a data-centre publisher | most of the median gain disappears; the mesh tail remains | gossip-sim "what to try next": mesh t50 2.24 → 0.68 s |
| 100 kB | close to the mesh; depends on the model | gossip-sim 1.24×; ethp2p 2.6× in a deep ring |
| 1-3 kB (a single vote, a post-quantum signature) | slower: 0.70-0.90 s vs 0.31 s to reach everyone | gossip-sim, 1 kB rows |

**Small messages.** A single attestation is about 190 bytes today; a post-quantum vote with a leanXMSS signature is
about 2.4 kB: 144 bytes of data and a signature of 2,264 bytes, the size since 15 December 2026 (Chapter 28; the
scheme is under audit, so the size is not final). Cutting such a message into 16 chunks of about 150 bytes makes no
sense: each chunk would carry about as much framing and stream overhead as data, and each round trip adds 20-200 ms
while transfer time is negligible. A 2.4 kB message leaves a 20 Mbit/s uplink in 2,408 × 8 / 20,000,000 = 0.96 ms, so
there is nothing to pipeline. The problem of small messages is a different one: their *number* (about 24,600
attestations per slot today; Chapter 21) and the per-message overhead of topics, IDs and `IHAVE`/`IWANT`. The ethp2p
design text answers it with different tools: batching by committee, bitmaps instead of message IDs, and QUIC datagrams,
all unimplemented. The attestation draft on the ethp2p repository does not use coded chunks at all: it batches
attestations through gossipsub partial messages "simply [for] code reuse", and reports "1/2 the bandwidth usage with
almost 30% latency reduction" in a 512-node simulation.

**Large post-quantum objects** are another matter. Aggregate signature proofs of a few hundred kilobytes (Chapter 27)
sit at the lower edge of the range where coding begins to pay. In our model the break-even lies near 100 kB for a
mixed network, and coding already wins at 100 kB when all links are slow (median 0.68 s for RS against 0.84 s).

**Who benefits.** The gain is largest for the home node, as publisher and as relay. A builder in a data centre
publishing to a network of data-centre nodes gains little. Since ePBS moves payload publication to builders, most of
whom run in data centres, the honest question for execution payloads is how many slow relays sit on the paths to
the attesters, not how slow the publisher is.

> **Try it.** From `experiments/gossip-sim/`:
>
> ```text
> python gossip_sim.py sweep-home --quick
> python gossip_sim.py single --strategy mesh --size 2MB --quick --publisher dc
> python gossip_sim.py compare --quick --seeds 5
> ```
>
> The first prints the home-share table above (about 40 s on a laptop). The second shows the mesh median falling
> from 2.24 to 0.68 s when the publisher sits in a data centre, while the tail stays long (t100 4.9 s). Chapter 44
> lists more exercises.

## 33.10 Coded broadcast or a better gossipsub?

ethp2p is not the only answer to the large-object problem. Three improvements work inside gossipsub, and one of them
is much closer to mainnet than ethp2p.

**`IDONTWANT`** (gossipsub v1.2, in clients since 2024; Chapter 20). A node that receives a large message tells its
mesh peers not to send it. It helps only if the notice arrives before the peer's copy has started. In our model it
cuts the duplicates of a 2 MB message from 8.6 to 3.3 copies per node and the time to reach everyone from 5.45 to
3.20 s, but it does not move the median, because the first copy is never the one it cancels. Chapter 32 (Section
32.1) quoted a client team that measured no bandwidth gain on its nodes in December 2024.

**Partial messages** (libp2p specification PR #685, merged 26 February 2026). A message is split into **parts**, the
smallest pieces that can be verified alone, and peers exchange bitmaps of the parts they have and want, on the same
mesh. Ethereum uses it for data columns (Chapter 23): the parts are cells, each checked against its blob's KZG
commitment, and a node that already has most blobs from its execution client fetches only the cells it lacks. The
libp2p text gives the motivating case: a node lacks one cell of 32 in a column and fetches 2 KiB instead of 64 KiB.
The consensus specification defines it for Fulu and Gloas without a fork; client teams have been turning it on by
default through 2026. Prysm merged it as default into its development branch on 29 September, and Lighthouse
reported on the P2P call of 21 October 2026 that it had enabled partial messages by default on mainnet that week
(from the call summary, which is generated with machine help).

**Fast payload broadcast, EIP-8411** (Draft, created 5 September 2026; authors include the ethp2p lead). It replaces
the Gloas topic `execution_payload` with `execution_payload_chunks`. The serialised payload envelope is cut into
`TOTAL_EXECUTION_PAYLOAD_CHUNKS` = 64 chunks of at most `MAX_PAYLOAD_CHUNK_SIZE` = 163,840 bytes (64 × 163,840 =
10,485,760 bytes, the 10 MiB `MAX_PAYLOAD_SIZE`). The bid commits to them with `payload_chunks_root`, each chunk carries a
depth-6 Merkle proof (Section 33.5), and a chunk that passes the Merkle check "MUST be forwarded immediately, without
waiting for the remaining chunks or for the beacon block". It is segmentation without coding: a receiver needs all 64 chunks. The EIP keeps coding for
later: "The networking scheme could be extended by erasure coding the chunks ... However, it may mitigate 'coupon
collector' problems". The number 64 was chosen "for forward compatibility in case we decide to extend protocol
erasure coding via `c-kzg`, which segments data into 64 chunks and extends them to 128". On 29 October 2026 it became
a candidate for Hegotá (Considered for Inclusion). On that call a co-author claimed a propagation gain of "3X, at the
very least" from chunking (call transcript), a figure from the authors' own simulations.

Its debate is the debate of this chapter in miniature. Supporters (a builder, client and research developers) argue
that average blocks of 2 MB at a 200-million gas limit would be ten times the size of blocks that already take almost
a second to propagate, and that the change makes room for post-quantum traffic. Sceptics from two consensus clients call it
"a premature optimization" and say "we have 0 data so far that shows that payload propagation will be the
bottleneck". A builder voice expects builders to spend saved time on later building. On the P2P call of 7 October
2026 Csaba Kiraly argued for "at least the minimum, the segmentation and the batch publishing" (transcript); the only
decision in forkcast's record of the call is that Lighthouse would implement EIP-8411 whether or not Hegotá includes
it. (A machine-made summary of the call reports a "consensus to proceed with minimal segmentation and batch
publishing", which the transcript does not show.) In November 2026 two open draft pull requests propose to move the
chunks onto Waggle (Chapter 34, Section 34.4) and to add a chunking descriptor with Reed-Solomon coding adapted from
SEACAST (Chapter 35, Section 35.13.2).

Table 33.8 - Four ways to move a large object (November 2026)

| | gossipsub + `IDONTWANT` | partial messages (columns) | EIP-8411 segmentation | ethp2p RS broadcast |
|---|---|---|---|---|
| Unit forwarded | whole message | cells of a column | 64 Merkle chunks | n coded shards |
| Checked by | proposer signature on the whole message | KZG proof per cell | Merkle proof against the bid | SHA-256 against the preamble (signature or Merkle planned) |
| Forward before complete | no | yes | yes | yes |
| Any k of n suffice | no | no (but the blob code allows reconstruction from half the columns) | no | yes |
| Cancel an unwanted transfer | only before it starts | pull by bitmap | first-seen rule per chunk (merged text; the Waggle pull request adds `have` and `request` bitmaps, Chapter 34) | reset after header |
| Needs a new stack | no | no | no | yes (QUIC streams) |
| Status | Mainnet | Specified; default on mainnet in Lighthouse (October 2026), rolling out in others | Specified (Draft EIP), CFI for Hegotá | Proposed; Go reference only |

**Interaction with data-availability columns.** Blob data is already erasure-coded: each blob is extended with a
rate-1/2 Reed-Solomon code into 128 cells with a KZG proof each, and any 64 cells rebuild it (Chapter 23). A network
that carries columns does not need a second code; it needs to route verifiable cells well and to stop sending what
a peer has, which partial messages do inside gossipsub. ethp2p's design text plans a blob protocol with "column-based
distribution, cell-level deltas, 10x bandwidth reduction target", but nothing of it is specified. RLNC proposals for
columns exist as research: a "cell-centric" coding survey keeps cells as the unit so that blobs from the mempool still
count (ethresear.ch post 22298), and FullDAS work lists RLNC options. Chapter 40 asks what happens to all of this
when the KZG proofs per cell must be replaced.

> **Design decision: coded broadcast versus gossipsub with `IDONTWANT` and partial messages**
>
> - **The question.** Should Ethereum get the gains of chunked and coded propagation by extending gossipsub, or by a
>   new broadcast protocol on a new stack? Debated on the P2P calls of 2026 and in the EIP-8411 discussion.
> - **The options.** (a) Gossipsub with `IDONTWANT` only. (b) Gossipsub with partial messages and segmented topics
>   (EIP-8411), possibly with Reed-Solomon added later. (c) ethp2p's coded broadcast on QUIC streams. Two candidates
>   joined in the autumn of 2026: (d) Waggle, a new libp2p pubsub for objects made of pieces, with the schedule written
>   in each binding (Chapter 34); (e) SEACAST, a coded push-then-pull schedule that can run on gossipsub, Waggle or its
>   own stream (Chapter 35).
> - **The choice and the reason.** No final choice. The ecosystem took (b) first: partial messages for columns, and
>   EIP-8411 as the candidate for Hegotá, because it reuses every client's library and scoring and needs no new
>   stack. The ethp2p authors argue that (c) can do what (b) cannot: cancel an unwanted transfer after its header,
>   decode from any k pieces, and close per-object state on time. "Redundancy via routing needs duplicate tracking,
>   control messages, and cancellation semantics. Redundancy via coding needs none of them." The strawmap of
>   November 2026 puts fast payload broadcast in Hegotá and "ethp2p unification" in a later fork (L*). Hegotá's scope
>   is itself under review: at ACDC #192 (26 November 2026) Ben Edgington said "We will come back to that in two
>   weeks' time, and try to make decisions about the whole, Heze Hegota scope" (machine transcript). On ACDE #250
>   (3 December 2026) FOCIL's champions withdrew it as the fork's headliner, and the fork turned towards a minimal
>   post-quantum scope. ACDC #193 (10 December) is to decide the consensus-layer EIPs, and ACDE #251 (17 December)
>   the final scope.
> - **If we had chosen differently.** With (a) alone, large payloads keep paying a full transfer per hop: in our
>   all-home model a 2 MB object needs 12.4 s to reach everyone with `IDONTWANT`, against 3.1 s with RS chunks. With
>   (c) now, every client would need a second stack, in every language, with no scoring and one implementation of
>   its current wire format, which works against client diversity. (b) gets most of the pipelining gain at low cost
>   (EIP-8411's cross-check: 4.1-6.5× in its models), but a receiver still needs every chunk, so the last missing
>   chunk can dominate, and in-flight duplicates are still not cancelled. For (e) against (c), the one-simulator
>   comparison of Section 33.8.3 found SEACAST faster and lighter at 1 MiB, with the caveats given there.
> - **Status.** (a) Mainnet; partial messages for columns Specified, on by default on mainnet in Lighthouse since
>   October 2026 and rolling out in other clients; EIP-8411 Specified (Draft EIP), Considered for Inclusion in Hegotá
>   (29 October 2026), in a fork whose scope is under review (decisions expected on 10 and 17 December 2026); ethp2p
>   broadcast Proposed, its main branch unchanged since `63111f76` (19 October 2026) as of 2 December 2026; Waggle
>   and SEACAST Proposed, with open draft pull requests that bind EIP-8411 onto Waggle and adapt SEACAST's coding (no
>   change after 27 November; the coded one updated on 3 December as Wildcomb). For the post-quantum aggregate proofs,
>   the P2P networking call of 2 December 2026 recorded no objection to a new protocol on Waggle, named WOOF, for the
>   devnet (Chapter 36, Section 36.8.9); ethp2p is not mentioned in that call's transcript or chat. WOOF became
>   EIP-8529 on 3 December and was frozen for two Waggle devnets planned for 8 December (Chapter 34, Section 34.6.8).

## 33.11 What other chains do, and why Ethereum does not copy them

Two production chains already use erasure-coded broadcast for blocks, and Chapter 5 introduced them. Solana's
**Turbine** cuts each slot's data into packets of at most 1,232 bytes, grouped in sets of 32 data and 32 coding
shreds (Reed-Solomon). The leader signs a Merkle root, and each shred carries a proof of 6 hashes. For every shred,
all nodes are shuffled with a stake-weighted shuffle seeded by the leader, slot and shred; the shred travels down a
tree with fanout 200 and at most 4 hops. Monad's **RaptorCast** uses a Raptor code (a variant of RFC 5053) with a
redundancy factor of 2.5: a 2 MB block becomes 1,640 source chunks and about 4,100 coded chunks of about 1,220 bytes.
The leader sends chunks to every validator in proportion to stake, and each validator forwards its share to all
others; every chunk is authenticated by a signature over a Merkle root.

Both designs get what ethp2p wants: few hops, almost no duplicates, per-chunk authentication. Both rest on two
things Ethereum's network does not have. First, a **known, stake-weighted relay set**: the leader knows who the
relays are and how much bandwidth each owes. Ethereum's gossip has no stake input at all; peer scores are local and
behavioural, and anyone may join (the first of the book's four constraints). Second, a **public link between stake
and network address**: a stake-weighted tree tells everyone which IP address carries which validator, which
Ethereum's designs try to avoid (Chapter 24). What ethp2p borrows is the authentication pattern: a known publisher
(after ePBS, the builder) signs, relays forward unchanged pieces, and receivers check each piece. The relay topology
stays a permissionless mesh. Whether coding keeps its gains without stake weighting and with home nodes in the path
is exactly what the simulations of Section 33.8 try to measure, and the notes of this book list it as unsettled.

## 33.12 Status and the road to mainnet

> **Status (November 2026; checked again on 2 December 2026; Hegotá and the proof broadcast updated to 7 December).**
>
> - **Code.** The broadcast engine and the RS strategy are implemented in the Go reference implementation
>   (`ethp2p/ethp2p`, main branch, commit `63111f76` of 19 October 2026, unchanged on 2 December 2026; the open issues
>   #7, #12, #19 and #20 are unchanged too). Its own specification says: "No second implementation exists,
>   so interoperability is untested." RLNC exists
>   only in a private repository, for benchmarks.
> - **Other implementations.** A Zig port (`zig-ethp2p`) and a clean-room Rust port (`ethp2p-rs`) implement the older
>   wire format of March-August 2026 (single-byte selector, length-prefixed protobuf, ALPN `eth-ec-broadcast`), so
>   neither talks to the current Go stack (Chapter 32, Section 32.12).
> - **Lean clients.** zeam (with `-Dethp2p=true`) and ethlambda (by plan) run RS broadcast as a second, off-by-default
>   network beside libp2p and send every gossip message through both. No lean devnet specification requires it.
> - **Ethereum specifications.** No EIP, no fork assignment. The nearest target the team names is execution-payload
>   propagation after Glamsterdam, through a Prysm test deployment (issue #12, August 2026). The strawmap places
>   "ethp2p unification" in fork L*, after fast payload broadcast in Hegotá. Since 3 December 2026 Hegotá is heading
>   for a minimal post-quantum scope; ACDC #193 (10 December) is to decide the consensus-layer EIPs and ACDE #251
>   (17 December) the final scope, so that placement may change.
> - **Post-quantum proofs.** For its devnets the post-quantum track chose WOOF on Waggle (EIP-8529, frozen on
>   4 December 2026), with relays that only announce and pull. The rivals in the simulations were the whole proof on
>   gossipsub, announce and pull of the whole proof, and SEACAST profiles; ethp2p was not among the designs compared in
>   either public run in `leansim` (Chapter 34, Section 34.6.7).

The execution-payload adoption draft states plainly that "Nothing in this document is implemented", and lists seven
open questions: (1) the bid in the preamble or a reference to it; (2) a bid-to-body commitment, because today's bid
signs the header, not the body; (3) chunks that race the preamble; (4) preamble size, since per-chunk hashes exceed
one packet at large k; (5) coexistence with gossipsub (replace the topic, run a parallel topic, or use a fallback, in
a fleet of mixed clients); (6) session lifetime against the attester deadline; (7) publishers and relays on the path
builder → relay → proposer. A reader who wants to judge whether coded broadcast is ready can use this list as a
checklist: today none of the seven has a specified answer. Chapter 37 (Choosing the broadcast layer) puts coded
broadcast next to the other candidates and asks all of them the same questions.

## 33.13 What changes in the post-quantum era

**The coding itself is safe.** Reed-Solomon is linear algebra over a finite field, with no secret, and the RS
strategy checks chunks with SHA-256. A quantum computer speeds up hash preimage search with Grover's algorithm only
quadratically (Chapter 25), so per-shard hashes and Merkle commitments keep their purpose. Hash-based commitments are
also what EIP-8411 uses.

**Who vouches for the chunks is the problem.** Every authentication mode except bare hashes rests on a signature or
a commitment:

- *Builder signatures per chunk.* Builder keys are BLS keys today, which Shor's algorithm breaks. A post-quantum
  signature is much larger: 2,264 bytes for leanXMSS on the `pq` branch (Chapter 26, Section 26.8.4). On a 2 KiB chunk
  (k = 128, a 256 KiB payload) the signature would be larger than the chunk that it protects: 2,264 / 2,048 = 110.5 %
  overhead, so authentication alone would more than double the traffic. On a 16 KiB chunk it is 2,264 / 16,384 =
  13.8 %. A stateful hash-based key also spends one one-time key per signature. At 128 chunks per slot, a key with
  2^20 one-time keys would be used up after 8,192 slots, about 27 hours. A full key with 2^32 would last about 12.8
  years, but generating it takes hours of computation on one machine. This last point is our inference from
  Chapter 26, not a statement of the ethp2p authors.
- *One signature over a Merkle root.* One post-quantum signature per object, in the preamble or the bid, plus 192-256
  bytes of hash-based proof per chunk. This combination of modes (b) and (c) of Section 33.5 survives the transition
  with small per-chunk cost. It is the obvious post-quantum design, but no ethp2p document proposes it yet.
- *RLNC's homomorphic commitments.* KZG, Pedersen commitments and the pairing-based homomorphic signatures of the 2026
  posts all rest on discrete logarithms or pairings, which Shor's algorithm breaks. The sources of this book name no
  post-quantum replacement. This adds a third argument against RLNC, beside patents and per-chunk verification.

**Object sizes move towards coding.** A post-quantum vote of about 2.4 kB is still far too small for coding
(Section 33.9). But aggregate proofs of about 252-358 KiB (leanVM, December 2026, Chapter 27), blocks that carry
post-quantum transaction signatures (Chapter 39), and execution proofs of up to hundreds of kilobytes are in the size
range where the simulations show coding or segmentation paying off. The time budget makes this sharper: the quick-slots
proposal (EIP-8198) was declined for Hegotá in November 2026, when its champion withdrew it to focus the fork on
post-quantum work and a client developer said that Gasper with post-quantum signatures would not work with 10-second
slots. The sources on shorter slots that Chapter 16 reviews tie them to faster, chunked or coded propagation.

**The stack below is classical.** ethp2p's identity key is secp256k1 and its TLS certificate key is P-256; its key
exchange is probably already hybrid with ML-KEM through Go's TLS defaults, an inference that the repository does not
test. Chapter 38 treats both.

## Summary

- Whole-message gossip pays a full transfer per hop and pushes copies the receivers do not need; for a 2 MB object on
  a 20 Mbit/s home uplink one copy takes 0.8 s, so the cost grows with size, hop count and the number of mesh peers.
- Plain chunking fixes the per-hop delay but creates a coupon-collector tail (695 random pieces to collect 128);
  erasure coding turns "these k pieces" into "any k of n", and RLNC makes almost every piece useful.
- ethp2p's broadcast engine separates sessions, streams and stopping rules from a pluggable strategy; relays forward
  verified chunks before reconstructing, and each chunk travels on its own QUIC stream so that it can be cancelled
  after its header.
- The Reed-Solomon strategy uses a systematic rate-1/2 code, SHA-256 hashes per shard in the preamble, bitmaps after
  50 % of shards, and an emit planner (least-allocated first, Fibonacci-hash tie-break, at most 4 sends per shard per
  relay) to fight the coupon-collector tail, which it cannot remove because relays cannot recode.
- The RLNC strategy lets relays recode and so removes the tail, but it is patent-encumbered, needs homomorphic
  commitments to check chunks, and exists only as a private benchmark; RS is the production candidate.
- Chunk authentication is the open problem: today's preamble binds nothing to a publisher, builder signatures and
  Merkle commitments are proposed, and only hash-based Merkle proofs survive the post-quantum transition cheaply.
- Completion is signalled by resetting the session stream with `Reconstructed` before decoding; even so, a third of
  the remaining waste for large objects in our model arrives after the receiver is complete.
- The project's ring-topology simulation and this book's random-graph simulation agree that gossipsub is about four
  times slower than RS at the median for 2 MB when every link is slow; with half of our nodes in data centres our
  ratio is only 1.4×. They disagree for 100 kB (2.6× against 1.24×) and on the RS-RLNC gap (claimed about 10 % at
  p90, 15-35 % at t95 in our model).
- Coded broadcast helps large objects and bandwidth-limited nodes; it does not help in a data-centre-only network,
  and it makes small messages such as single votes slower.
- The ecosystem chose gossipsub-side steps first (partial messages for columns, EIP-8411 segmentation as a Hegotá
  candidate); ethp2p broadcast remains a proposal with one implementation, placed in fork L* on the strawmap. As of 2
  December 2026 its main branch is unchanged since 19 October. Hegotá's scope is under review (decisions expected on
  10 and 17 December 2026), and the post-quantum track chose WOOF on Waggle for its proof devnets, not ethp2p
  (4 December).

## Check yourself

1. Compute how long a home node with 20 Mbit/s upload needs to push a 2 MB payload to 8 mesh peers one after
   another, and when the first of them can start forwarding with 16 chunks instead.
2. A receiver collects pieces at random from uncoordinated peers. Why does a rate-1/2 Reed-Solomon code need about
   1.39 k pieces on average while plain chunking needs about k·ln k?
3. With the default RS configuration (k = 16, n = 32, `BitmapThreshold` 50), when does a relay send its first bitmap?
   What does that imply for routing, and which setting did ethp2p use in its large benchmarks?
4. Compute the size of the RS preamble for k = 64, n = 128 and a 1 MiB message, and say why it conflicts with the
   execution-payload draft.
5. Why can an RLNC relay not check an incoming chunk against a hash, and what would an attacker gain from that?
6. A node signals `Reconstructed`, then its decode fails because the preamble was forged. What happens to the
   object for this node, and why did the designers accept that?
7. In a network where every node has 1 Gbit/s, should Ethereum switch large-object propagation to RS chunks? Use the
   simulation results.
8. Why would coded broadcast not help a stream of 2.4 kB post-quantum votes, and what would?
9. Builder signatures per chunk work with BLS today. What breaks after the post-quantum transition, and what design
   survives?

### Answers

1. One copy: 2,000,000 × 8 / 20,000,000 = 0.8 s, so 8 copies take 6.4 s. With 16 chunks of 125 kB, one chunk takes
   125,000 × 8 / 20,000,000 = 50 ms, so the first peer can forward after about 50 ms plus the link delay.
2. With plain chunks, the last missing pieces are rarely hit by random draws (k·H_k draws on average). With n = 2k,
   any k distinct shards suffice, so a draw is useless only if it repeats a held shard; even at the end at least half
   of the shards are new, and the mean tends to 2 ln 2 ≈ 1.39 k.
3. After holding 50 % of n = 32 shards, that is 16 shards, which is also when it holds k shards and completes. So it
   never sends a bitmap while it still needs data, and relays route on optimistic marks only. ethp2p's 2 MiB
   benchmark configurations set the threshold to 0 or to 100 (four use 0, two use 100), never to the default.
4. 128 × 34 = 4,352 bytes of hashes, plus 34 for the message hash, 2 + 2 for k and n − k, and 1 + 4 for the length
   (1,048,576 = 2²⁰ needs a 3-byte uvarint): 4,352 + 34 + 2 + 2 + 4 = 4,394 bytes, about four
   packets, while the draft wants the preamble to fit one packet. It also needs the whole object before sending.
5. A recoded chunk is a new random combination that nobody computed before, so no precomputed hash can match it. An
   attacker can inject a well-formed garbage chunk; honest relays mix it into everything they send, and receivers
   fail to decode the whole generation (a pollution attack).
6. It loses the object for this slot: it has told its peers to stop and cannot resume. The designers accepted this
   because decode failure is non-recoverable anyway, and signalling early saves the chunks that would arrive during
   decoding; the real fix is an authenticated preamble.
7. No. In the all-data-centre setting the plain mesh reached every node in 0.78 s, against 0.87 s for RLNC and 1.11 s
   for RS; duplicates cost almost no time on 1 Gbit/s links. The gain of coding comes from slow uplinks.
8. A 2.4 kB message leaves a 20 Mbit/s uplink in 0.96 ms, under 1 ms, so there is nothing to pipeline, and 16 chunks
   would add round trips and per-chunk overhead (our 1 kB runs: 0.70-0.90 s against 0.31 s). The problem of votes is
   their number and per-message overhead: batching, bitmaps instead of message IDs, aggregation, datagrams.
9. BLS is broken by Shor's algorithm, and a post-quantum signature of 2,264 bytes per chunk costs 13.8 % of a 16 KiB
   chunk and 110.5 % of a 2 KiB chunk, and it would use up the one-time keys of a stateful key. One post-quantum
   signature over a Merkle root per object, with hash-based proofs of 192-256 bytes per chunk, survives.

## Terms introduced

- **Plain chunking** - splitting a message into k pieces that are all required, forwarded as separate messages.
- **Coupon-collector problem** - the growing share of duplicates when a receiver must collect every one of k distinct
  pieces from random arrivals; it needs about k·H_k pieces on average.
- **Random linear network coding (RLNC)** - a code in which every chunk is a random linear combination of the
  original pieces and relays create new combinations without decoding.
- **Channel** - in ethp2p broadcast, a subscription for one object type with one coding scheme.
- **Object** - one item published on a channel, identified by `(channel, object_id)`.
- **Session** - one node's broadcast state for one object, in the role of origin or relay.
- **Origin / relay** - the node that publishes an object / every other node that takes part in its session.
- **Chunk** - one piece of coded data, sent as a header followed by data on its own stream.
- **Preamble** - the origin's session metadata (coding parameters and verification material) sent in `Sess.Open`.
- **Routing update** - a strategy-specific statement of what a node holds (RS bitmap, RLNC `HaveList`).
- **Strategy / scheme** - the per-session code logic behind a fixed interface / the per-channel factory that creates
  it.
- **Verdict** - the strategy's classification of a chunk: accepted, redundant, decoding, surplus, invalid or pending.
- **Session stages** - `Consuming`, `Decoding` and `Reconstructed`, through which a relay session moves forward only.
- **Systematic code** - a code whose first k shards are the original data.
- **Shard** - an RS chunk with an index from 0 to n − 1; data shards below k, parity shards from k.
- **Bitmap threshold** - the share of shards (default 50 %) a node must hold before it sends RS bitmaps.
- **Emit planner** - the RS min-heap that sends the least-allocated shard first, with a per-relay random tie-break.
- **Fibonacci hashing** - multiplication by the 64-bit golden-ratio constant to give each relay its own shard order.
- **Allocation count / forward multiplier** - the number of started sends of a shard / the cap (4) on successful
  sends of one shard by one relay.
- **Rank / innovative chunk** - the number of independent chunks a node holds for an RLNC generation / a chunk that
  raises it.
- **Generation** - an independently coded part of an RLNC message (default 8 basis chunks).
- **Recoding** - an RLNC relay's creation of a fresh random combination of the chunks it holds.
- **Interaction count bound** - the RLNC rule that, per peer and generation, stops sending once the chunks sent to,
  in flight to and received from that peer reach the node's current rank.
- **Ristretto255** - a prime-order group built on Curve25519 whose scalar field is ethp2p's RLNC field.
- **Pollution attack** - injecting well-formed but false coded chunks so that honest relays spread corrupted
  combinations.
- **Homomorphic commitment** - a commitment that lets a receiver check a linear combination of chunks without the
  originals.
- **Dedup group** - concurrent reads of equivalent chunks that share one cancellation context.
- **`Reconstructed` / `Redundant`** - broadcast outcome codes (wire codes 3 and 5) that end a session stream after
  completion / cancel an unneeded chunk stream.
- **Builder-signed chunks** - the proposed mode in which the ePBS builder signs every RS chunk.
- **Segmentation** - cutting a message into verifiable pieces that are forwarded as they arrive, without coding
  (EIP-8411).

## Sources and further reading

Primary sources:

- ethp2p repository, https://github.com/ethp2p/ethp2p - `specs/002-ec-broadcast.md` (framework, older wire format),
  `specs/003-ec-broadcast-rs.md` (RS strategy and the "~10% of RLNC" claim), `specs/004-ec-broadcast-rlnc.md`
  (RLNC, benchmark only), `broadcast/` and `broadcast/rs/` (the code this chapter follows), PR #27 (published
  results), issues #7 and #12. Raw copies in `sources/raw/ethp2p/main-specs/`; clone in `sources/_clones/ethp2p/`.
- Branch `raulk/site` specification tree (21 October 2026): `03-broadcast/01-broadcast-framework`,
  `02-broadcast-protocol` (byte examples, bounds), `05-reed-solomon`, `06-rlnc`, `06-adoption/01-execution-payloads`
  (the seven open questions). Raw copies in `sources/raw/ethp2p/site-branch-specs/`.
- Architecture document, https://github.com/ethp2p/ethp2p/blob/main/specs/001-ethp2p.md - the planned per-object
  protocols and rateless codes.
- EIP-8411, Fast Execution Payload Broadcast,
  https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md - segmentation inside
  gossipsub; discussion at https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613.
- EIP-7870, Hardware and Bandwidth Recommendations, https://eips.ethereum.org/EIPS/eip-7870 - the bandwidth envelope.
- libp2p gossipsub partial messages, https://github.com/libp2p/specs/pull/685 - parts, group IDs and bitmaps.

Research posts:

- "Faster block/blob propagation in Ethereum", https://ethresear.ch/t/faster-block-blob-propagation-in-ethereum/21370 -
  the RLNC proposal of January 2025.
- "Linearly-homomorphic signatures for RLNC", https://ethresear.ch/t/linearly-homomorphic-signatures-for-rlnc/24072 -
  authenticating recoded chunks; the companion post on RLNC optimisations is ethresear.ch topic 24149 (raw copy
  `sources/raw/ethp2p/external/er_24149_rlnc-optimizations.md`).
- "Wen fast payload broadcast? Segment, code, push, pull and everything in between",
  https://ethresear.ch/t/wen-fast-payload-broadcast-segment-code-push-pull-and-everything-in-between/25913, and
  "EIP-8411: what segmented payload diffusion is made of",
  https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025 - the design space behind EIP-8411.
- "EIP-8411: payload segmentation under the Shadow simulator",
  https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070 - the cross-check of Section
  33.8.3.
- "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model",
  https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167,
  and its living version https://notes.ethereum.org/@cskiraly/seacast - the comparison with ECBroadcast and gossipsub
  in one simulator (Section 33.8.3; Chapter 35).
- "Gossipsub's partial messages extension and cell-level dissemination",
  https://ethresear.ch/t/gossipsubs-partial-messages-extension-and-cell-level-dissemination/23017, and "Improving
  column propagation with cell-centric erasure network coding",
  https://ethresear.ch/t/improving-column-propagation-with-cell-centric-erasure-network-coding/22298 - coding and
  columns.
- "Number of duplicate messages in Ethereum's gossipsub network",
  https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921 - the duplicate measurement.
- Solana Turbine, https://docs.anza.xyz/consensus/turbine-block-propagation, and Monad RaptorCast,
  https://docs.monad.xyz/monad-arch/consensus/raptorcast - coded broadcast with stake-weighted relays.
- ACDC #192 (26 November 2026), transcript in forkcast,
  https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdc/2026-11-26_192 - the review of Hegotá's
  scope set for ACDC #193 (10 December 2026, https://github.com/ethereum/pm/issues/2322); ACDE #250 (3 December
  2026), transcript in ethereum/pm, `.github/ACDbot/artifacts/acde/2026-12-03_250/` - FOCIL withdrawn as Hegotá's
  headliner; ACDE #251 (17 December 2026, https://github.com/ethereum/pm/issues/2336) - the final scope.
- P2P networking call #12 (2 December 2026), https://github.com/ethereum/pm/issues/2326, transcript and chat in
  forkcast, https://github.com/ethereum/forkcast/tree/12987333/public/artifacts/p2p/2026-12-02_012 - the proof
  broadcast of the post-quantum devnets (Chapter 36, Section 36.8.9).

Experiments in this repository:

- `experiments/gossip-sim/` - mesh, `IDONTWANT`, RS chunks and RLNC from 1 kB to 2 MB; sweeps over home share, chunk
  count and window; comparison with ethp2p's published ratios.
- `experiments/erasure-coding/` - Reed-Solomon by hand, the coupon-collector table, RLNC decoding probabilities and
  recoding at relays.

# Chapter 22. Request/response, sync and light clients

> **In one paragraph.** Gossip only delivers what is new. A node that was offline for an hour, a node that sees a
> block whose parent it never received, and a node that starts today with an empty disk all need something else: a
> way to ask one peer for one thing and get an answer. This chapter explains the consensus layer's request/response
> domain: protocol IDs, `ssz_snappy` framing, chunks and response codes, followed byte by byte on the wire. It then
> uses these messages to build sync: the `Status` handshake, range sync and its problems, weak subjectivity and
> checkpoint sync, backfill, optimistic sync, and the light-client protocol. After the chapter you can read any
> req/resp section of the specification and say why it has the shape it has.

**You need:** Chapter 3 (Encodings: SSZ and Snappy), Chapters 14-15 (Gasper: slots, epochs, finality), Chapter 17
(libp2p: streams and multistream-select), Chapter 19 (Gossipsub I), Chapter 21 (sync committees, Section 21.10).
**You will meet again:** Chapter 12 (execution-layer sync), Chapter 13 (the Engine API and optimistic import),
Chapter 23 (req/resp for blob sidecars and data columns), Chapter 24 (attacks), Chapter 30 (the lean chain's
req/resp), Chapter 31 (the post-quantum drafts), Chapter 41 (migration).

## 22.1 What gossip cannot do

Chapters 19-21 built a machine that spreads every new block and every new vote to every interested node within a few
seconds. The machine has one property that this chapter is about: **it forgets**. A gossipsub node keeps a message in
its message cache for a few heartbeats, so that a peer can still ask for it with IWANT. The phase0 parameters are a
heartbeat of 0.7 s, `mcache_gossip` = 3 (the node announces a message in IHAVE for 3 heartbeats, about 2.1 s) and
`mcache_len` = 6 (it keeps the full message for IWANT for 6 heartbeats, about 4.2 s). After that, the message is gone
from the gossip layer. Gossip is a broadcast of the present, not a store of the past.

Now look at four nodes that need the past.

1. **Bob was offline.** His home router in Lisbon restarted, and Bob's beacon node lost its peers for one hour. In
   that hour the chain grew by up to 3,600 s / 12 s = 300 blocks. None of them will ever be gossiped again.
2. **Bob missed one block.** Bob receives the block of slot N, but its parent, the block of slot N-1, never reached
   him (a peer dropped it, or it arrived too late and fell out of the cache). Bob cannot apply block N without its
   parent.
3. **Carol is new.** Carol installs a beacon node today, 19 November 2026. The chain has been running since
   1 December 2020, about 15.7 million slots. Carol knows nothing except the genesis state that ships with her client.
4. **Dave has a phone.** Dave's wallet wants to know the current head of the chain and check one account balance.
   It cannot download 80 KiB every 12 seconds and verify every block.

Bob's two problems are about *catching up*. Carol's problem is about *starting safely*. Dave's problem is about
*following cheaply*. The opening question of this chapter has two halves: how does a node get what it missed, and
how does a node that knows nothing start safely?

### 22.1.1 Three naive answers

**Naive answer 1: gossip the past again.** Bob could publish "I need blocks 1,000 to 1,300" on a topic, and peers
could republish them. But gossip sends every message to every subscriber. Take about 80 KiB per block (Chapter 31,
Section 31.4.5). That figure is the mean Snappy-compressed execution block over 1,000 mainnet blocks at a 60 million
gas limit (October 2026), not a measured size of the full `SignedBeaconBlock`, so treat it as a lower estimate. We use
it throughout this chapter. Then 300 blocks are 300 × 80 KiB ≈ 23.4 MiB. If the reference network of
10,000 nodes re-gossiped them, every node would receive them once and many twice: at least 10,000 × 23.4 MiB ≈
229 GiB of traffic to repair one node. A direct exchange with one peer costs 23.4 MiB. Gossip is the right tool
when everybody needs the message; it is a very wrong tool when one node does.

**Naive answer 2: use gossip's own repair path.** IHAVE and IWANT (Chapter 19) already let a node pull a message it
missed. But they only cover the message cache, a few seconds. They cannot help Bob after an hour, and nobody would want
gossip caches of five months.

**Naive answer 3: a distributed hash table.** Store every block under its root in a Kademlia DHT, as IPFS stores
files. Then any node can find any block with a lookup of a few hops. But a DHT solves a problem the beacon chain does
not have: *where* is the data? Every honest full node holds all recent blocks. Any connected peer is a good place to
ask, so the lookup hops are pure cost, and every hop is a node that can lie or stall. The phase0 specification makes
the same argument against the libp2p DHT for discovery: its "content routing and storage capabilities" are
"irrelevant" to Ethereum (Chapter 18).

What the beacon chain needs is simpler: **ask one connected peer for one thing, get the answer, check it, and move on
to another peer if the answer is bad.** This is the request/response domain, usually written **req/resp**: the set of
consensus-layer protocols in which a node sends one request on a libp2p stream and the peer answers on the same
stream. The specification chose the name "Req/Resp" instead of RPC "to avoid confusion with JSON-RPC".

> **Design decision: request/response over libp2p streams instead of gossip or a DHT**
>
> - **The question.** How should a beacon node obtain data that gossip no longer carries: missed blocks, the peer's
>   view of the chain, peer metadata? Settled in 2019 for the phase0 networking specification (consensus-specs PRs
>   #935, #1281 and #1328, merged 2019-08-05).
> - **The options.** (a) Re-gossip on request. (b) Content routing through a DHT (libp2p Kademlia, or later Portal).
>   (c) Direct requests to connected peers over libp2p streams. (d) HTTP from a few well-known servers.
> - **The choice and the reason.** (c). Every honest peer already has the recent chain, so there is nothing to look
>   up; the libp2p connection is already authenticated and encrypted (Chapter 17); a stream per request gives
>   natural back-pressure and a clear end. The rationale on discovery says the libp2p DHT's content routing and
>   storage are "irrelevant" here.
> - **If we had chosen differently.** (a) costs about 10,000 times more traffic per repair, as computed above. (b)
>   adds several lookup hops to every block request and gives each hop a chance to censor; it would help only for
>   data that few nodes hold, which is exactly why Portal-style designs were discussed for *expired* history
>   (Chapter 12) and not for recent blocks. (d) is simpler and faster, and the ecosystem did adopt it for one job,
>   the download of a checkpoint state (Section 22.7), but as the only path it would make sync depend on a few
>   operators.
> - **Status.** Mainnet since genesis (1 December 2020).

## 22.2 The req/resp domain

### 22.2.1 One protocol ID per message

Every req/resp message type has its own libp2p protocol ID, a string of the form

```text
/ProtocolPrefix/MessageName/SchemaVersion/Encoding
/eth2/beacon_chain/req/status/2/ssz_snappy
```

The prefix is always `/eth2/beacon_chain/req`. `MessageName` names the request (`status`, `beacon_blocks_by_range`,
`light_client_bootstrap`). `SchemaVersion` is an ordinal: 1, 2, 3. `Encoding` is the byte representation; today the
only one is `ssz_snappy`.

The dialer opens a new libp2p stream and proposes this string with multistream-select (Chapter 17, Section 17.5). If
the peer echoes it, both sides know the message type, its version and its encoding before a single payload byte
moves. A peer that does not know the version answers `na`, and the dialer can try the older version.

**We use ONE stream PER request/response interaction**, in the words of the specification. The stream lives for
exactly one exchange:

1. The requester opens the stream, negotiates the protocol ID and writes the request.
2. The requester closes its write side. The stream is now **half-closed**: the requester can still read.
3. The responder reads until end of file (EOF), validates the request, and writes zero or more response chunks.
4. The responder closes its write side. The stream is fully closed.

The closing of a write side is the delimiter. No request ID, no method ID and no message type travel in the payload;
the stream and its protocol ID carry all of that.

> **Design decision: one protocol ID per message type, versioned with ordinals**
>
> - **The question.** Should all requests share one long-lived protocol with method IDs and request IDs in the
>   payload, as devp2p does (Chapter 9), or should each message type be its own libp2p protocol? Decided in
>   consensus-specs PR #1281 (July 2019).
> - **The options.** (a) One umbrella protocol with a version for the whole set and request IDs. (b) One protocol ID
>   per message type and version, one stream per request.
> - **The choice and the reason.** (b). The phase0 rationale gives seven reasons: libp2p routes each stream to a
>   self-contained handler, "like HTTP handlers"; each request is versioned on its own; clients may support a subset
>   of requests; clients signal exactly which requests and versions they support; backward compatibility is chosen
>   per request; specification changes can be deployed independently, without "the cartesian product of RFCs
>   in-flight, O(n^2)" of umbrella versions; and request IDs and method IDs disappear from the payload. A Nimbus
>   developer added the implementation argument: a single stream "requires quite a lot of additional code for
>   tracking the requests that are in flight ... The multi-stream back-end is quite a bit simpler." Versions are
>   ordinals, not semver, because "Network protocol agreement should be explicit": with semver, 10 versions would
>   give 100 combinations to reason about.
> - **If we had chosen differently.** With (a), every request would save one multistream-select round trip and about
>   128 bytes of negotiation (Chapter 17), which matters on high-latency links. But every fork that changed one
>   message would have forced a new version of the whole protocol. In practice the per-message design has paid off:
>   Altair moved only the block requests and metadata to version 2; Fulu moved only `status` to version 2 and
>   `metadata` to version 3; each new fork added protocols without touching the others. The price is visible too:
>   clients carry deprecated handlers such as `beacon_blocks_by_range/1`, and the "overhead on every request" that
>   the specification expected multiselect 2.0 to remove is still paid, since multiselect 2.0 never shipped.
> - **Status.** Mainnet since genesis.

### 22.2.2 The grammar: request, response, chunk

The specification gives the exchange as a small grammar. In its current form (Altair added the context bytes):

```text
request        ::= <encoding-dependent-header> | <encoded-payload>
response       ::= <response_chunk>*
response_chunk ::= <result> | <context-bytes>
                   | <encoding-dependent-header> | <encoded-payload>
result         ::= "0" | "1" | "2" | "3" | ["128" ... "255"]
```

The `|` here means "followed by", not "or". A request is a header and a payload. A **response** is zero or more
**response chunks**. A **response chunk** is one result byte, optional context bytes, a header and a payload. If the
response type is a list (blocks by range, blocks by root), each list element is its own chunk. Every other response
is exactly one chunk.

The **result** byte, also called the response code, comes first in each chunk:

Table 22.1 - Response codes (phase0 `p2p-interface.md`)

| Code | Name | Meaning | Payload |
|---|---|---|---|
| 0 | `Success` | a normal response follows | the expected SSZ type |
| 1 | `InvalidRequest` | the request was malformed or semantically invalid | `ErrorMessage` |
| 2 | `ServerError` | the responder failed while processing | `ErrorMessage` |
| 3 | `ResourceUnavailable` | the responder does not have the resource; valid only where a message allows it | `ErrorMessage` |
| 4-127 | reserved | treat as an error if not recognised | - |
| 128-255 | client-specific errors | request-specific error responses | `ErrorMessage` |

`ErrorMessage` is `List[byte, 256]`: at most 256 bytes that "MAY be interpreted as a UTF-8 string (for debugging
purposes)". Only the last chunk of a response may carry a non-zero code; an error ends the response.

The **context bytes** were added in Altair (27 October 2021). They solve a problem that a fork creates. A block from
slot 100 and a block from slot 10,000,000 are both `SignedBeaconBlock`, but their SSZ types differ: the Altair block
has a sync aggregate, the Bellatrix block an execution payload, and so on. A reader must know which type to decode
*before* it decodes. So each successful chunk of a version 2 response starts with 4 bytes, the **`ForkDigest`
context**: `compute_fork_digest(genesis_validators_root, epoch)` for the epoch of that chunk's object. The digest is
the same 4-byte value that appears in gossip topic names (Chapter 18). For phase0 methods and for error chunks the
context bytes are empty.

### 22.2.3 The `ssz_snappy` encoding

The payload is the SSZ serialisation of the message (Chapter 3), compressed with Snappy. Messages with a single field
are encoded as that field, not as a container: a `BeaconBlocksByRoot` request is an SSZ list of roots, a `Ping`
request is one `Uint64`.

The **encoding-dependent header** of `ssz_snappy` is the length of the *uncompressed* SSZ bytes, written as an
unsigned protobuf varint (7 bits per byte, the high bit set on every byte but the last). The varint must not exceed
10 bytes and should be minimal.

Then comes the Snappy data, in Snappy's **framing format**, not its block format. The framing format starts with a
10-byte stream identifier (`ff 06 00 00` followed by the ASCII string `sNaPpY`) and then sends the data in chunks of at
most 65,536 uncompressed bytes. Each Snappy chunk has a 1-byte type (`00` compressed, `01` uncompressed), a 3-byte
length and a 4-byte masked CRC-32C checksum of the uncompressed data. Gossip, by contrast, uses the bare block
format (Chapter 19), because gossip messages are already framed by the gossipsub protobuf.

The varint header makes three checks possible before the reader allocates anything:

- the length must be within the bounds of the expected SSZ type, or `MAX_PAYLOAD_SIZE` = 10,485,760 bytes (10 MiB),
  whichever is smaller. A `Status` message is always 92 bytes, so a header that announces 5 MB is rejected at once.
- the reader must not read more than `max_compressed_len(n)` bytes of Snappy data after a header announcing `n`
  bytes. This is the bound on how far Snappy can expand incompressible data, so a peer cannot send an endless stream.
- after `n` uncompressed bytes the stream must end. Extra bytes, or EOF before `n` bytes, make the input invalid. An
  invalid request gets `InvalidRequest`; an invalid response "MUST be considered bad server behavior".

> **Design decision: the header is the uncompressed SSZ length, and Snappy uses frames**
>
> - **The question.** What should the length prefix measure, and which Snappy format should req/resp use? Debated in
>   February 2020, settled by consensus-specs PR #1606 (merged 2020-03-09).
> - **The options.** A client developer listed them on 2020-02-03: "A) we prefix the length of the compressor output
>   to then decompress and decode the chunk as whole. B) we prefix the length of the actual data, stream compression
>   and decompression ... Maybe we can do an option C: length prefix for both". Others proposed no prefix at all,
>   since Snappy carries its own length, and the block format instead of frames.
> - **The choice and the reason.** (B) with frames. With (A) a writer must compress the whole object before it can
>   write the first byte, which the same developer described as "3 copies ... of the chunk in memory. Fine if we
>   don't plan for big chunks, but not pretty"; with (B) "you can compress on the fly", since "getting the byte-length
>   of an ssz value should be super cheap". Frames allow streaming of large chunks. The specification adds the
>   denial-of-service argument: the prefix allows "much stricter message length limiting based on SSZ type
>   information".
> - **If we had chosen differently.** With (A), a 10 MiB block would be held in memory in compressed and uncompressed
>   form on both sides, and a reader could not check the announced size against the SSZ type before decompressing.
>   Without any prefix, a reader would learn the size only by decompressing, which is exactly the "decompression
>   bomb" the size rules exist to stop. The cost of the choice is small but real: frames add 10 + 8 bytes to every
>   chunk, which for a 92-byte `Status` is about 20 % (Section 22.3).
> - **Status.** Mainnet since genesis; the same framing carries blob sidecars and data columns (Chapter 23).

## 22.3 One request on the wire

We now follow one complete exchange. Alice's node has just connected to Bob's node. The specification says: "The
dialing client MUST send a `Status` request upon connection." So the first req/resp message on every connection is
`Status`.

### 22.3.1 The `Status` message

`Status` v2, the version since Fulu (3 December 2025), has six fixed-size fields:

| Field | Type | Bytes |
|---|---|---|
| `fork_digest` | `ForkDigest` | 4 |
| `finalized_root` | `Root` | 32 |
| `finalized_epoch` | `Epoch` | 8 |
| `head_root` | `Root` | 32 |
| `head_slot` | `Slot` | 8 |
| `earliest_available_slot` | `Slot` | 8 (new in Fulu) |
| total | | 92 |

The request and the response have the same type: each side tells the other what it sees. `fork_digest` is computed
for the node's *wall-clock* epoch, "not necessarily the epoch to which the node is sync[ed]". `finalized_root` and
`finalized_epoch` are the node's finalised checkpoint. `head_root` and `head_slot` are its head block.
`earliest_available_slot` is the oldest slot from which the node can serve blocks (and sidecars); Section 22.8
explains why Fulu added it.

The wire-formats experiment encodes a `Status` v2 with placeholder values. Two of them do not belong together on
mainnet: the fork digest and the head slot (the box after the decoding explains why). The byte layout is exact. This is
its real output
(`experiments/wire-formats/results/ssz.txt`; only the column spacing is condensed):

```text
StatusV2: 92 bytes = fixed part 92 B + variable part 0 B
 off  field                    type     bytes
   0  fork_digest              Bytes4   cb 0d 1a cc
   4  finalized_root           Bytes32  a3 83 bc b7 7c 83 2a 8f .. (32 B)
  36  finalized_epoch          uint64   9e 68 06 00 00 00 00 00
  44  head_root                Bytes32  9f 2e 6d 33 a3 71 7e e8 .. (32 B)
  76  head_slot                uint64   20 14 cd 00 00 00 00 00
  84  earliest_available_slot  uint64   40 5d c6 00 00 00 00 00
```

All fields are fixed-size, so there are no offsets: each field sits where the schema puts it. Integers are little
endian. `9e 68 06` is 0x06689e = 419,998, the finalised epoch. `20 14 cd` is 0xcd1420 = 13,440,032, the head slot,
which is in epoch 13,440,032 / 32 = 420,001, three epochs after the finalised checkpoint. `40 5d c6` is 0xc65d40 =
13,000,000, the earliest slot the node can serve.

> **Common mistake.** Treating `fork_digest` as a constant per fork. Since Fulu the digest also changes at every
> blob-parameter-only fork (Chapter 18). The experiment's placeholder uses `cb0d1acc`, the digest of BPO 1
> (epoch 412,672). But its head slot lies in epoch 420,001, after BPO 2 (epoch 419,072), so a real node at that slot
> would send `8c9f62fe`, and a peer would disconnect it for the mismatch. A node computes the digest from its clock
> and the blob schedule, never from a stored value.

### 22.3.2 The bytes of the exchange

The response chunk for this `Status` is 112 bytes. The experiment prints its first 20 bytes
(`results/snappy.txt`; long lines wrapped):

```text
== Req/resp response chunk for Status: result + varint + snappy FRAMES
   (112 B on the wire)
  0  00                             result code 0 = success
  1  5c                             varint: SSZ length 92
  2  ff 06 00 00 73 4e 61 50 70 59  stream identifier: type ff, length 6,
                                    "sNaPpY"
 12  01 60 00 00 97 7c 27 3d        uncompressed chunk: type 01, length 96,
                                    masked CRC32C 3d277c97
```

Byte by byte: `00` is the result code `Success`. There are no context bytes, because `Status` is not a
fork-dependent type. `5c` is the varint 92: one byte, since 92 < 128. Then the Snappy stream identifier, 10 bytes.
Then one Snappy chunk header: type `01` means "uncompressed", because the hashes in `Status` do not compress; the
3-byte length 0x000060 = 96 counts the 4-byte checksum plus the 92 data bytes; `97 7c 27 3d` is the masked CRC-32C.
The 92 SSZ bytes of Section 22.3.1 follow. Total: 1 + 1 + 10 + 8 + 92 = 112 bytes.

The request is the same without the result byte: 1 + 10 + 8 + 92 = 111 bytes. Now put the whole exchange on one
picture, including the stream negotiation of Chapter 17. Alice and Bob already share an encrypted, multiplexed
connection.

Figure 22.1 - A complete Status exchange on an open connection

```mermaid
sequenceDiagram
    participant A as Alice (dialer)
    participant B as Bob
    Note over A,B: round trip 1: negotiate the protocol
    A->>B: new stream (yamux SYN or QUIC stream)
    A->>B: "/multistream/1.0.0\n", 20 B
    A->>B: "/eth2/beacon_chain/req/status/2/ssz_snappy\n", 44 B
    B-->>A: "/multistream/1.0.0\n" + same protocol ID, 64 B
    Note over A,B: round trip 2: request and response
    A->>B: request, 111 B:<br/>5c | ff 06 00 00 sNaPpY | 01 60 00 00 crc | 92 B
    A->>B: close write side (half-close)
    Note over B: Bob checks: varint ≤ 92? 92 B, EOF?
    Note over B: digest equal? finalized checkpoint<br/>on my chain?
    B-->>A: response chunk, 112 B:<br/>00 | 5c | ff 06 00 00 sNaPpY | 01 60 00 00 crc | 92 B
    B-->>A: close write side (stream fully closed)
```

Time runs down the page; each note across both columns marks the start of a round trip. In the request and the
response, `|` separates the parts of Section 22.3.2, and "crc" stands for the 4-byte masked CRC-32C.

The payload of the request is 92 bytes. The framing adds 19 bytes, the result byte 1 more, and the stream negotiation
128 bytes. On a connection that already exists, the exchange costs two round trips; if Alice sends the request
optimistically together with her protocol proposal, it costs one. On a new connection, Chapter 17 counted about six
round trips on TCP and three on QUIC until this first answer arrives.

> **Try it.** The experiment's code builds any req/resp chunk. Running the snappy module of
> `experiments/wire-formats/` on a `BeaconBlocksByRange` request (`start_slot` = 13,440,000, `count` = 64, `step` =
> 1) and on a `ResourceUnavailable` error with the text "pruned" printed:
>
> ```text
> BlocksByRange req 24 41 18 ff 06 00 00 73 4e 61 50 70 59 00 1a 00 00 83
>   fa 5c 9a 18 0c 00 14 cd 00 0e 01 00 00 40 0e 05 00 0c 00 00 00 01 1a 08
>   00
> error chunk 26 03 06 ff 06 00 00 73 4e 61 50 70 59 01 0a 00 00 e4 7b 6d 77
>   70 72 75 6e 65 64
> ```
>
> (Our script printed each result on one line; we wrapped them. The two numbers after the label are the SSZ length
> and the length on the wire.)
>
> The request is 24 SSZ bytes (three `uint64`) and 41 bytes on the wire. Its many zero bytes compress, so the Snappy
> chunk has type `00` (compressed). The error chunk starts with `03` (`ResourceUnavailable`), has no context bytes,
> a varint `06`, and ends with the ASCII bytes of "pruned".

### 22.3.3 A response with many chunks

A block request returns a list, so the response is a sequence of chunks, one block each. When Alice sends a
`BeaconBlocksByRange` v2 request for slots [13,440,000, 13,440,064), Bob writes:

Figure 22.2 - A multi-chunk response (blocks by range, version 2)

```mermaid
sequenceDiagram
    participant A as Alice
    participant B as Bob
    A->>B: BeaconBlocksByRange v2,<br/>slots [13,440,000, 13,440,064)
    Note over A,B: every chunk: 00 | 8c 9f 62 fe |<br/>varint(len) | frames | block
    B-->>A: chunk 1: block, slot 13,440,000
    B-->>A: chunk 2: block, slot 13,440,001
    Note over A,B: slot 13,440,002 was empty: no chunk
    B-->>A: chunk 3: block, slot 13,440,003
    B-->>A: ... one chunk per block
    B-->>A: EOF
```

Every chunk has the same parts, given once in the first note: the result code, the 4 context bytes, the length
header, the Snappy frames and one block.

Each chunk carries the context bytes of its own block's epoch. Here all blocks are in the same fork period (after
BPO 2), so all carry `8c9f62fe`; a range that crosses a fork boundary would switch digests in the middle, and the
reader would switch SSZ types with it. An empty slot simply has no chunk. If Bob runs out of blocks or wants to stop,
he closes the stream; if something fails half-way, his last chunk may carry an error code.

## 22.4 The messages, fork by fork

Table 22.2 lists every req/resp protocol in the specification as of 28 December 2026 (consensus-specs commit `b756863`).
The light-client protocols are in Section 22.10, the blob and column protocols in Chapter 23.

Table 22.2 - Req/resp protocols per fork (prefix `/eth2/beacon_chain/req/`, encoding `ssz_snappy`)

| Protocol ID (name/version) | Since | Request | Response | Purpose |
|---|---|---|---|---|
| `status/1` | phase0 (2020-12) | `Status` (5 fields, 84 B) | same | handshake; replaced by `status/2` |
| `status/2` | Fulu (2025-12) | `Status` + `earliest_available_slot` (92 B) | same | handshake |
| `goodbye/1` | phase0 | `Uint64` reason | same | polite disconnect |
| `ping/1` | phase0 | `Uint64` metadata sequence number | same | liveness, metadata freshness |
| `metadata/1`, `/2`, `/3` | phase0, Altair, Fulu | none | `MetaData` (seq, `attnets`, + `syncnets`, + `custody_group_count`) | subnets and custody of the peer |
| `metadata/4` | Izar (Scheduled, no date) | none | `MetaData` without `syncnets` | the same, after the end of the sync committees |
| `beacon_blocks_by_range/1` → `/2` | phase0, Altair | `(start_slot, count, step)`, 24 B | `SignedBeaconBlock` chunks | sync; v1 deprecated |
| `beacon_blocks_by_root/1` → `/2` | phase0, Altair | `List[Root, MAX_REQUEST_BLOCKS_DENEB]` | `SignedBeaconBlock` chunks | unknown parents; v1 deprecated |
| `light_client_*` (4 protocols) | Altair (2021-10), until Izar | see Section 22.10 | | light clients |
| `blob_sidecars_by_range/1`, `_by_root/1` | Deneb (2024-03) | range or `BlobIdentifier` list | `BlobSidecar` chunks | blobs; deprecated after Fulu + 4,096 epochs |
| `data_column_sidecars_by_range/1`, `_by_root/1` | Fulu (2025-12) | range + column list, or roots + columns | `DataColumnSidecar` chunks | PeerDAS columns |
| `beacon_blocks_by_head/1` | added to the Fulu file 2026-05-11 | `(beacon_root, count)` | ancestors of `beacon_root`, newest first | backfill (Section 22.8) |
| `execution_payload_envelopes_by_range/1`, `_by_root/1` | Gloas (mainnet 2027-01-26) | range, or a list of at most `MAX_REQUEST_PAYLOADS` = 128 roots | `SignedExecutionPayloadEnvelope` chunks | payloads separate from blocks under ePBS |
| `inclusion_lists_by_indices/1` | no fork; only in the feature EIP-7805 | indices, `MAX_REQUEST_INCLUSION_LIST` = 16 | inclusion lists | FOCIL (Declined for Hegotá) |

Gloas, the consensus part of Glamsterdam, runs on Sepolia since 6 October and on Hoodi since 15 December 2026. It is
Scheduled for mainnet on 26 January 2027 (epoch 505,600 in `configs/mainnet.yaml`). The next two forks have no date.
Heze, the consensus part of Hegotá, adds no req/resp protocol; it changes only the types inside the messages. Izar
adds `metadata/4` and stops using the light-client protocols.
Two patterns stand out. First, every fork that adds a data type adds a pair of protocols, "by range" for sync and
"by root" for repair. Second, existing protocols change versions only when their types change: Altair's context bytes
forced version 2 of the block requests, and Fulu's new field forced version 2 of `status`.

### 22.4.1 The handshake: `Status`, and what follows from it

After the `Status` exchange each side checks two things. The specification says clients "SHOULD immediately
disconnect" if:

1. the peer's `fork_digest` differs from the local one: the peer is on another fork or another network;
2. the peer's (`finalized_root`, `finalized_epoch`) "is not in the client's chain at the expected epoch". The
   specification's example: Alice sends (A, 5), Bob sends (B, 3), but Alice has root C at epoch 3. Alice knows that
   the chains are "irreparably disjoint" and disconnects, because finalised blocks never change.

If both checks pass, "the client with the lower `finalized_epoch` or `head_slot` (if the clients have equal
`finalized_epoch`s) SHOULD request beacon blocks from its counterparty via the `BeaconBlocksByRange` request". So
`Status` is a sync handshake: it tells each side whether the other is useful and in which direction blocks should
flow.

Why must the *dialer* send `Status` at once? Because gossip from a peer on the wrong chain is waste. A client
developer measured this on a Prysm testnet in December 2019: in 5 minutes, 419 of 633 attestations and 7 of 11
blocks came from peers before the handshake and had to be discarded, about two thirds of the traffic.

`Status` is not refreshed on a timer by the specification. "Under abnormal network condition or after some rounds of
`BeaconBlocksByRange` requests, the client might need to send `Status` request again"; the details are left to
clients.

### 22.4.2 `Ping`, `MetaData` and `Goodbye`

A connection also needs to know whether the peer is alive, and which subnets it serves (Chapters 18 and 21). Two
small protocols do this. `Ping` carries the sender's `MetaData.seq_number`, a counter that the node increases whenever
its metadata changes. If the number in a peer's `Ping` is new, the node requests the full `MetaData` with
`GetMetaData` (protocol `metadata`). Since Fulu, `MetaData` v3 is `(seq_number, attnets, syncnets,
custody_group_count)`: the attestation subnets, the sync committee subnets and the custody group count of PeerDAS.
Izar defines `GetMetaData` v4 (`/eth2/beacon_chain/req/metadata/4/`), whose `MetaData` has no `syncnets`, because that
fork removes sync committees (Section 22.11). Until then version 3 stays current.

`Goodbye` carries a reason: 1 client shut down, 2 irrelevant network, 3 fault or error; codes of 128 and above are
for clients. Clients use them: Teku sends 128 ("failed to verify network") and 129 ("too many peers"), Lighthouse 250
(bad score) and 251 (banned). Client developers decided in 2020 not to standardise more codes, because "whatever
number the peer sends, the logic on the other side will be similar: reconnect later".

> **Design decision: `Ping` and `MetaData` beside `Status`, and no `hello` message**
>
> - **The question.** How should connected peers exchange information that changes during a connection (subnet
>   subscriptions) and check liveness? And should there be a greeting message with the client name and version?
>   Debated December 2019 to March 2020 (issues #1531 and #1637, PR #1673).
> - **The options.** (a) Repeat `Status` periodically as a ping, as Prysm did twice per epoch, and add subnets to
>   it. (b) Put the information in the ENR and re-read it through discovery. (c) A separate `Ping` with a light
>   payload plus `GetMetaData`. (d) A `hello` message at connection time with a client identifier (issue #1531).
> - **The choice and the reason.** (c). A specification author argued on 2020-03-20 that "there might be other items in
>   the future that we want to exchange on a regular interval. A general ping with a light payload seems
>   reasonable." The discv5 author added that an ENR is "not ideal" for "real-time in-protocol information exchange
>   ... If we are connected to a peer, we already have an authenticated session". `Status` stayed a pure sync
>   handshake. (d) was rejected: an "at-connection" message is "an implementation burden", and a client identifier
>   "would make quite easy to find nodes with vulnerable software". Clients read the libp2p identify
>   `agentVersion` instead (Chapter 17).
> - **If we had chosen differently.** With (a), every ping would carry 92 bytes of chain view that rarely changes,
>   and every new field (custody count in Fulu) would have forced a new `Status` version. With (b), a subnet change
>   would take a discovery round trip to become visible. With (d), a crawler could list vulnerable clients with one
>   message per peer; it can still do that with identify, which shows that the privacy argument was only partly won.
> - **Status.** Mainnet since genesis; `MetaData` is at version 3 since Fulu. Version 4 without `syncnets` is
>   Scheduled with the fork Izar, which has no date.

## 22.5 Limits, rate limiting and what peers must serve

A req/resp server answers strangers. Every request costs it disk reads, CPU and upload bandwidth, so every request
type is an attack surface (the fourth constraint of the book). The specification limits the damage in three ways:
how much one request may ask for, how many requests may run at once, and how a server slows down a greedy client.

### 22.5.1 Size limits

Table 22.3 - Req/resp limits (mainnet configuration, December 2026)

| Constant | Value | Applies to |
|---|---|---|
| `MAX_PAYLOAD_SIZE` | 10,485,760 B (10 MiB) | every uncompressed response chunk, and gossip messages |
| `MAX_REQUEST_BLOCKS` | 1,024 | blocks per request, phase0 to Capella |
| `MAX_REQUEST_BLOCKS_DENEB` | 128 | blocks per request since Deneb; also the entries of a data-column by-root request; blob sidecars allow 128 × blobs per block |
| `MAX_REQUEST_LIGHT_CLIENT_UPDATES` | 128 | light-client updates per request |
| `MAX_REQUEST_PAYLOADS` | 128 | payload envelopes per request, from Gloas |
| `MAX_CONCURRENT_REQUESTS` | 2 | concurrent requests per protocol ID, per peer |

`MAX_PAYLOAD_SIZE` unified the old gossip and req/resp limits in January 2025 (consensus-specs PR #4045). It was 1 MiB
at genesis and became 10 MiB in Bellatrix, because a block of about 30 million gas "filled entirely with data at a
cost of 16 gas per byte can create a valid `ExecutionPayload` of ~2 MiB".

`MAX_REQUEST_BLOCKS` dropped from 1,024 to 128 in Deneb (13 March 2024). Do the arithmetic of the worst case. A
response of 1,024 blocks of up to 10 MiB each is up to 10 GiB, an absurd amount for one request; with 128 blocks it is
1.25 GiB. At the average block size of 80 KiB, 128 blocks are about 10 MiB, which fits the idea of one request as one
modest unit of work.

Section 22.2.3 said that a reader checks the length header against the bounds of the SSZ type. Up to Fulu every list
type has its maximum length in the type itself. Gloas moves many containers to *progressive* lists (Chapter 3), whose
Merkle tree has no maximum. The specification therefore gives each progressive list type a `LIMIT`, and the decoder
refuses a longer list. The list of envelopes, for example, declares `LIMIT = MAX_REQUEST_PAYLOADS`. The bound of a
message still follows from its type, so Gloas needs no table of maximum sizes. The one exception is the data column
sidecar, whole or partial, whose size limit comes from the blob schedule (Chapter 23).

### 22.5.2 Rate limiting by withholding

The requester "MUST NOT make more than `MAX_CONCURRENT_REQUESTS` concurrent requests with the same protocol ID". The
responder "MAY penalise" peers that open more. Inside that limit, the server protects itself by being slow:

> "The responder MAY rate-limit chunks by withholding each chunk until capacity is available. The responder MUST NOT
> respond with an error or close the stream when rate limiting."

The rationale section recommends a "two-level token/leaky bucket with a per-peer limit and a global limit", with a
token cost for the request and a cost per chunk, "so as to remain protected both against large and frequent
requests". The requester, for its part, measures how fast each peer delivers and moves work to faster peers.

> **Example.** How fast can the home node in Lisbon range-sync? Suppose each request returns 128 blocks of 80 KiB,
> about 10 MiB = 83.9 Mbit. From a data-centre peer that is not rate limited, the transfer takes 83.9 Mbit /
> 100 Mbit/s ≈ 0.84 s on the home node's downlink, so the downlink is the limit and two concurrent requests to one
> peer are enough to fill it. From another home node with 20 Mbit/s upload, the same request takes 83.9 / 20 ≈ 4.2 s,
> and the requester needs requests to five such peers at once to fill its own 100 Mbit/s line. This is why sync
> clients spread batches over many peers and score peers by delivered blocks per second.

> **Design decision: rate limiting by withholding chunks, without an error code and without timeouts**
>
> - **The question.** What should a server do when a client asks too much, and what should a client do when a server
>   is slow? Debated from 2020 (PR #1577) and 2021 (PR #2690); settled by PR #3767 (merged 2024-10-31), which also
>   deprecated the timeouts; PR #4532 (2025-08-27) removed them from the configuration.
> - **The options.** (a) A "rate limited" error code with a waiting time, which Lighthouse used as a private code (a
>   developer saw "[Code -128] Rate limited: wait 400.633933ms" in 2020). (b) At most one request in flight, as in
>   devp2p. (c) Fixed deadlines: `TTFB_TIMEOUT` (5 s to the first byte) and `RESP_TIMEOUT` (10 s for the whole
>   response) were in the genesis specification. (d) The server withholds chunks; the client limits concurrency to
>   2 and uses its own timeouts.
> - **The choice and the reason.** (d). A Nimbus developer argued in 2020: "if a rate limiting error is added to the
>   spec, then it's expected that clients will implement back-offs - that in consequence means that hammering small
>   requests until rate limited is an expected behaviour". With withholding, "the client can judge how good a server
>   is" by one metric: how many valid blocks per second the server delivers. The trigger for
>   action was a real failure: "On merge event we hit the issue when Teku was regularly disconnecting Lodestar due to
>   exceeding block request rate limit" (October 2021). The timeouts went because PeerDAS sampling has no known
>   availability time, so deadlines "artificially introduce latency", and because "the timeouts have historically
>   not been implemented fully in clients".
> - **If we had chosen differently.** The best argument for (a) came from a Lighthouse developer: a slow response
>   looks like a timeout, and the slow server gets penalised; "Having an RPC rate limit message distinguishes the
>   two". With (d) a client cannot tell a rate-limiting server from a congested one, which the specification accepts
>   because the client must handle slow peers anyway. A third developer warned against tight concurrency limits:
>   "when the network bandwidth-delay product is high compared with the server's processing time, there will be
>   gaps in the data flow with 2 in flight requests". On a 300 ms intercontinental link this is real: each new
>   request waits a round trip before data flows. With (c) kept, a node backfilling columns from a busy peer would
>   abort good requests after 10 s.
> - **Status.** Mainnet (specification text since PR #3767, October 2024). Clients still use internal timeouts; a
>   Lighthouse developer said in August 2025 that Lighthouse uses 10 s.

### 22.5.3 What a peer must serve

A server cannot keep everything forever, and the network cannot rely on servers that keep nothing. The specification
therefore defines, for each data type, a **serving window**: the range of recent epochs for which a node MUST answer
requests. Outside the window it may prune and answer `3: ResourceUnavailable`.

Table 22.4 - Serving windows (mainnet)

| Data | Window | In days | Defined by |
|---|---|---|---|
| blocks | `compute_min_epochs_for_block_requests()` = 33,024 epochs | about 146.8 | weak subjectivity, worst case (Section 22.8) |
| blocks and payload envelopes from Gloas | 14,299 epochs (derived, Section 22.8) | about 63.6 | Gloas formula (mainnet 2027-01-26) |
| blob sidecars | `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` = 4,096 epochs | about 18.2 | EIP-4844 (Chapter 23) |
| data column sidecars | `MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS` = 4,096 epochs | about 18.2 | EIP-7594 (Chapter 23) |
| light-client data | not fixed; serving is optional | - | Section 22.10 |

One epoch is 32 × 12 s = 384 s, so 33,024 epochs are 33,024 × 384 s = 12,681,216 s ≈ 146.8 days, and 4,096 epochs
are 1,572,864 s ≈ 18.2 days. The window counts back from the *wall-clock* epoch. One more rule protects a chain that
stops finalising: clients "MUST also keep a record of all blocks more recent than their latest finalized checkpoint",
even outside the window, "as peers need them to sync during an extended period of non-finality". Why exactly
33,024 epochs is the subject of Section 22.8; first we need sync itself.

## 22.6 Range sync: catching up from peers

### 22.6.1 The algorithm

Return to Bob, who was offline for an hour. When he reconnects, he exchanges `Status` with each new peer. A peer
whose `finalized_epoch` or `head_slot` is higher than Bob's has blocks Bob lacks. Bob then runs **range sync**:
requesting consecutive ranges of slots with `BeaconBlocksByRange` and importing the blocks in order.

```text
Figure 22.3 - Range sync, simplified

Bob: finalized epoch E_b, head slot H_b    Peers P1, P2, P3 with higher Status
  1. target := highest finalized checkpoint shared by several peers
  2. split (H_b, target] into batches of up to 128 slots
  3. for each batch, pick a peer whose Status covers it:
        BeaconBlocksByRange(start_slot, count = 128, step = 1)
  4. verify: blocks are in slot order, each parent_root links to the
     previous block, signatures and state transition are valid
  5. on failure or a short answer: retry the batch with another peer,
     lower that peer's score
  6. after the finalized target: continue to the peers' head, then
     follow gossip
```

The specification fixes only the messages and the server's duties. The algorithm above is how clients use them; the
batch size, the number of parallel batches and the scoring differ by client.

> **Example.** Bob missed 300 slots. He needs ⌈300 / 128⌉ = 3 requests, perhaps to three peers in parallel, about
> 23.4 MiB in total at 80 KiB per block. Carol, starting from genesis with no checkpoint, would need about
> 15,685,000 slots / 128 ≈ 122,500 requests, and, as Section 22.8 shows, most peers are not even required to have
> the old blocks.

### 22.6.2 The server's duties, and where they came from

A `BeaconBlocksByRange` request asks for the slots `[start_slot, start_slot + count)`. The server "MUST respond with
at least the first block that exists in the range, if they have it, and no more than `MAX_REQUEST_BLOCKS` blocks".
The blocks "MUST be sent in consecutive order" and must come "from the single chain defined by the current head", so
that each `parent_root` matches the previous block's root. A server may limit the number of blocks, and "MAY stop in
the process of responding if their fork choice changes the view of the chain".

Every one of these rules repairs a problem met before mainnet.

**Empty slots.** Not every slot has a block. When asked for slots 2, 3, 4 and slot 4 was empty, the server returns
blocks 2 and 3 and closes the stream. But the client cannot tell "slot 4 is empty" from "the server did not send
block 4". The rationale is honest about this: "clients may not assume that block 4 doesn't exist ... successive blocks
will be needed to determine if there exists a block at slot 4 in this particular branch." Only a later block, whose
ancestry skips slot 4, proves that slot 4 was empty on that branch.

**Stale `Status`.** Bob chose the peer because of the `Status` it sent minutes ago. Since then the peer may have
finalised a new checkpoint and pruned the branch Bob expected. So the server picks the branch: it answers from its
current fork choice, and Bob validates what arrives.

**The `step` field.** The phase0 request had a third field, `step`, so that a client could ask for every n-th block
and spread one range over n peers. Prysm used it "to distribute requested blocks across peers". But a large step
made the server read scattered blocks, Lighthouse rate-limited large steps, and a Nimbus developer argued in 2020 that
"if sending a large step size is wrong, it would make more sense to put a limit on it in the spec (or remove stepsize
altogether)". The field stayed in the SSZ type for compatibility, but is "Deprecated, must be set to 1".

> **Design decision: the server picks the branch, and an empty response is just the end of the stream**
>
> - **The question.** What should a block response contain when slots are empty, when the server lacks blocks, or
>   when the chain has forks? Debated in December 2019; written into the phase0 specification.
> - **The options.** For missing blocks the rationale lists three: "0. Close the stream without sending any data; 1.
>   Add a `null` option to the `success` response ...; 2. Respond with an error result, using a specific error code
>   for 'No data'". For forks: (i) the requester names the branch (for example by a head root); (ii) the server
>   answers from its own fork choice.
> - **The choice and the reason.** Option 0 and option (ii). A missing block is not an error, so option 2 is
>   "unnatural". Option 1 lets the server say "no block", but "this information may be wrong - for example in the
>   case of a malicious node", and the client must handle lying peers anyway. On branches: the `Status` information
>   "may be stale", and the server "might have moved on to a new finalization point and pruned blocks". Letting the
>   server choose avoids the race; since both sides follow the same fork-choice rules, they "should at this point
>   arrive at the same canonical chain".
> - **If we had chosen differently.** With `null` markers (option 1) a client might *trust* a claim that a slot is
>   empty and import a chain with a hole that is really a withheld block; the protocol would carry a signal that
>   cannot be believed. With requester-chosen branches (i), a request for a pruned branch would fail, and the client
>   would need another round trip to learn the new head. The cost of the chosen design is that range sync cannot
>   detect withholding within one response: a malicious peer can return blocks 2 and 3 and stay silent about 4, and
>   only later blocks expose it. Interestingly, the 2026 addition `beacon_blocks_by_head` (Section 22.8) is a
>   requester-chosen branch after all, for the one case where the requester knows exactly which head it wants.
> - **Status.** Mainnet since genesis.

### 22.6.3 `BeaconBlocksByRoot`: repairing a gap

Bob's second problem, the missing parent of block N, needs a different request. Bob knows the *root* of the parent
(it is the `parent_root` of block N), but not necessarily its slot or which branch it is on. `BeaconBlocksByRoot` asks
for blocks by root: a list of up to `MAX_REQUEST_BLOCKS_DENEB` = 128 roots. It "is primarily used to recover recent
blocks (e.g. when receiving a block or attestation whose parent is unknown)". The response may be shorter than the
request, "in the case that the responding peer is missing blocks".

Failure to answer such a request is informative. "If a particular peer gossips a block, it should have access to its
parent. If a request for the parent fails, it's indicative of poor peer quality since peers should validate blocks
before gossiping them." Early in the design, by-root lookups were limited to blocks after the latest finalised
checkpoint, because "random `null` lookups bypasses all caches and eventually hits disk" (a client developer,
September 2019): a request for random roots is a cheap way to make a server read its disk.

> **Common mistake.** Using `BeaconBlocksByRoot` for bulk sync. By root, the server must look up each root in an
> index, and an attacker can send roots that do not exist. By range, the server reads consecutive blocks along its
> canonical chain. Use range for catching up and root for filling the occasional hole.

### 22.6.4 Range sync and long non-finality

Range sync leans on finality: Bob trusts that the finalised checkpoint his peers agree on will not change, and he
can treat everything before it as one linear chain. If the chain stops finalising, the part after the last finalised
checkpoint grows and may branch. The rule that blocks newer than the finalised checkpoint must always be served keeps
sync possible, but clients then have to follow several competing branches. How they do this is implementation
specific; the specification does not say more.

## 22.7 Starting from nothing: weak subjectivity and checkpoint sync

### 22.7.1 Why the genesis state is not enough

Now Carol. Her client contains the genesis state of 1 December 2020. The naive plan is range sync from genesis:
download every block, check every signature and every state transition, and arrive at today's head. In proof of work
this plan is sound, because the chain with the most work is objective: a node that sees two chains can measure which
one cost more energy. Is the same true for a chain whose blocks are signed by validators?

It is not, and the reason is cheap signatures. Imagine Mallory buys the old validator keys of a group that held a
large share of the stake in 2022. Those validators have long since exited and withdrawn their ETH. Slashing them is
impossible, because they no longer have stake to lose. With their keys, Mallory can sign a second history that
branches off in 2022: different blocks, different attestations, every signature valid. This is a **long-range
attack**: an alternative history built by validators who are no longer slashable.

Bob, who has been online all along, ignores Mallory's chain: his fork choice never reverts a finalised checkpoint
(Chapter 15). Carol has no such memory. She sees two chains from the same genesis, both with valid signatures and
both claiming finality. Nothing *inside* the protocol tells her which one the network followed. She needs one piece
of information from *outside*: a recent block root that she trusts. Ethereum calls this property **weak
subjectivity**: a node that has been offline too long, or never online, must obtain a recent checkpoint from a social
source, such as a friend, a block explorer or a client team, before it can sync safely. A **weak subjectivity
checkpoint** is such a trusted `Checkpoint` (a block root and an epoch).

### 22.7.2 The weak subjectivity period, with its arithmetic

How recent must the checkpoint be? The danger grows with time, because validators exit, and an exited validator stops
being slashable once it can withdraw. The specification defines the **weak subjectivity period** as "the number of
recent epochs within which there must be a Weak Subjectivity Checkpoint to ensure that an attacker who takes control
of the validator set at the beginning of the period is slashed at least a minimum threshold in the event that a
conflicting `Checkpoint` is finalized."

The threshold is a configuration value. `SAFETY_DECAY` = 10 is "the maximum percentage tolerable loss in the one-third
safety margin of FFG finality". Casper FFG normally guarantees that two conflicting finalised checkpoints require at
least one third of the stake to be slashable (Chapter 15). With `SAFETY_DECAY` = 10, an attack within the period
still faces a margin of at least 1/3 - 10/100 ≈ 23.3 % of the stake.

Since Electra (7 May 2025), the period is computed from the total active balance `t` and the balance churn limit
`delta`, the amount of stake that may enter or leave per epoch (`specs/electra/weak-subjectivity.md`):

```python
def compute_weak_subjectivity_period(state: BeaconState) -> Epoch:
    t = get_total_active_balance(state)
    delta = get_balance_churn_limit(state)
    epochs_for_validator_set_churn = Epoch(
        SAFETY_DECAY * t // (2 * delta * 100))
    return (MIN_VALIDATOR_WITHDRAWABILITY_DELAY
            + epochs_for_validator_set_churn)
```

`get_balance_churn_limit` returns max(`MIN_PER_EPOCH_CHURN_LIMIT_ELECTRA`, t / `CHURN_LIMIT_QUOTIENT`), that is
max(128 ETH, t / 65,536), rounded down to a whole ETH. Now compute.

> **Example.** The weak subjectivity period on mainnet, November 2026.
>
> 1. Total stake. With about 790,000 active validators, each with an effective balance of at least 32 ETH, `t` is at
>    least 786,795 × 32 ETH ≈ 25.2 million ETH.
> 2. Churn. t / 65,536 ≥ 25.2 million / 65,536 ≈ 384 ETH per epoch, which is more than the 128 ETH floor, so
>    `delta` = t / 65,536.
> 3. Churn epochs. 10 × t / (2 × (t / 65,536) × 100) = 10 × 65,536 / 200 = 3,276.8, rounded down to 3,276. The
>    stake cancels out: above 128 × 65,536 = 8,388,608 ETH of stake, the period no longer depends on it.
> 4. Withdrawal delay. `MIN_VALIDATOR_WITHDRAWABILITY_DELAY` = 256 epochs: an exited validator stays slashable for at
>    least 256 epochs.
> 5. Period. 256 + 3,276 = 3,532 epochs = 3,532 × 384 s = 1,356,288 s ≈ 15.7 days.
>
> The specification's own table gives exactly 3,532 epochs for every total stake from 8,388,608 ETH upwards. Read
> step 3 backwards: in 3,276 epochs at a churn of t / 65,536 per epoch, at most 3,276 / 65,536 ≈ 5 % of the stake can
> exit. That is half of `SAFETY_DECAY`; the factor 2 in the formula comes from the analysis the specification cites
> (Carl Beek's note on the Electra calculation), which we take as given here.

So a checkpoint younger than about two weeks is safe by this measure. Carol's genesis state is almost six years old,
about 140 weak subjectivity periods.

Gloas changes the formula again. EIP-8061 separates activation, exit and consolidation churn, and the Gloas guide
weights them (exit 2/3, activation 1/3, consolidation 1). Its table gives 1,484 epochs for 16,777,216 ETH and 1,566
epochs for 33,554,432 ETH, so for today's stake the period will be about 1,500 epochs, roughly 6.5-7 days, from the
Gloas fork on 26 January 2027. Izar changes the formula once more. There only the votes of a core of up to 7,168
validators justify a checkpoint, so `t` becomes the stake of the core, and the speed at which validators enter the core
joins the churn terms (`specs/izar/weak-subjectivity.md`; Chapter 31, section 31.6). That guide is still marked
work-in-progress and has no table of values.

From 7 January 2027 until Izar one assumption behind the period is weaker. The period counts on slashing: whoever
finalises a conflicting checkpoint loses stake. EIP-8560 switches attester slashings off for this time (Chapter 24,
section 24.4.6), so the protocol does not impose that loss by itself. The EIP says so openly; the formula does not
change.

### 22.7.3 Checkpoint sync

The phase0 weak subjectivity guide imagined a cautious procedure. The user passes a checkpoint as a command-line
parameter in `block_root:epoch_number` form, the node syncs from genesis, and it stops with "a critical and
irrecoverable failure" if the block at that epoch has a different root. This defends against long-range attacks, but
it still downloads six years of blocks.

The rationale section of the networking specification already expected something better: the checkpoint "can be in
the form of a `root` & `epoch` or it can be the entire beacon state and then a simple block sync from there to the
head. We expect the latter to be the dominant UX strategy." This is **checkpoint sync**: the node downloads a recent
finalised `BeaconState`, verifies it against a trusted root, and starts its fork choice from it, as if that state were
genesis.

Figure 22.4 - Checkpoint sync

```mermaid
flowchart TD
    T["trusted sources:<br/>explorer, friend's node,<br/>client team, several<br/>providers"]
    S["any beacon API server<br/>(untrusted):<br/>GET /eth/v2/debug/<br/>beacon/states/finalized"]
    C["<b>Carol checks</b><br/>hash_tree_root(state)<br/>matches the trusted root?"]
    A["anchor fork choice<br/>at this state (epoch E)"]
    F["following the head<br/>in minutes"]
    H["serving history, later"]
    T -- "root of the finalized<br/>block/state" --> C
    S -- "SSZ state" --> C
    C -- "yes" --> A
    A -- "forward: range sync<br/>E → head (req/resp,<br/>Section 22.6)" --> F
    A -- "backward: backfill<br/>blocks E → E - 33,024<br/>epochs (Section 22.8)" --> H
```

Carol's node takes two inputs from two kinds of source: the root from sources that she trusts, and the state itself
from a server that she does not need to trust. After the check, the node syncs in both directions from epoch E.

The state itself does not come over req/resp. It is an HTTP download from the standard beacon API. A 2022 proposal
to standardise the client options shows the intended separation of roles: `--checkpoint-sync-state-urls` for servers
that provide the state, which need not be trusted, and `--checkpoint-sync-trust-urls` for several independent servers
whose finalised block roots must agree with it. Clients implement this "slightly differently", as the author of that
proposal noted. The weak subjectivity guide's section "Distributing Weak Subjectivity Checkpoints" still reads, in
December 2026, "This section will be updated soon."

> **Common mistake.** Believing that sync from genesis is the trustless path and checkpoint sync the trusted one.
> Both need a trusted input. Sync from genesis without a recent checkpoint accepts whichever valid history it is shown
> first, which is exactly what a long-range attacker provides. A genesis sync is only as safe as the weak subjectivity
> checkpoint it is checked against, and once you have that checkpoint, downloading the six years before it adds no
> safety.

> **Design decision: checkpoint sync as the normal path (social trust in a recent checkpoint)**
>
> - **The question.** How should a new beacon node start? Proof-of-stake security already required some recent
>   trusted input; the question was what form it takes and whether a full sync from genesis remains the norm.
>   Discussed in the phase0 specification (2019-2020) and in the beacon API channel in 2022.
> - **The options.** (a) Sync from genesis, trusting the first chain seen. (b) Sync from genesis, checked against a
>   user-supplied weak subjectivity checkpoint (the phase0 guide). (c) Download a recent finalised state, verify its
>   root against trusted sources, and sync forward from it (checkpoint sync). (d) A light-client bootstrap that
>   verifies the head through sync-committee signatures (Section 22.10).
> - **The choice and the reason.** (c). The specification expected the full state to be "the dominant UX strategy".
>   In practice the weak subjectivity checkpoint as a separate number never caught on: "Beaconscan supported it for a
>   while but wound up removing it again and almost nobody noticed" (a Teku developer, April 2022). A Lighthouse
>   developer saw no reason to restrict even the age of the state: "I think the future of sync is proper state sync,
>   and don't see any value in limiting checkpoint sync to the start of the weak subjectivity period." And it is
>   fast: "With checkpoint sync, it'd take seconds" (a client developer, January 2023).
> - **If we had chosen differently.** With (a), a fresh node can be captured by a long-range attack, and the attack
>   gets easier every year as more old keys belong to exited validators. With (b), the safety is the same as (c) but
>   a node must download about 15.7 million slots, around 122,500 requests of 128 blocks, from the few peers that
>   still keep all blocks (Section 22.8), which takes hours to days. With (d), the node would trust the sync committee,
>   a smaller set of 512 validators, and would still need a full state to validate. The honest cost of (c) is
>   concentration: most nodes take their first state from a handful of public endpoints, and if users skip the step
>   of checking the root against independent sources, the trust is silently placed in one HTTP server.
> - **Status.** Mainnet practice: client teams compared their checkpoint-sync implementations in 2022, and the
>   beacon API download of the finalised state is the common path (first release dates per client not verified
>   here). The procedure for distributing and checking checkpoints is not specified.

## 22.8 Backfill and retention windows

### 22.8.1 Where 33,024 epochs come from

A checkpoint-synced node has a state but no history before it. Other nodes may need that history: a new node whose
checkpoint is older, or a node that comes back after a long time. How far back must every node be able to serve?

The answer is the worst case of the weak subjectivity period. If no honest checkpoint can be older than the period,
then nobody needs blocks from before it to sync. The specification computes the bound with the phase0 formula,
"the worst case event of a very large validator size" and "maximal allowed safety decay", that is `SAFETY_DECAY` =
100 instead of 10:

> **Example.** The phase0 formula for large validator sets is
> ws = 256 + N × (t × (200 + 12D) - T × (200 + 3D)) / (600 × delta × (2t + T)),
> with N validators, average balance t = 32 ETH, maximum balance T = 32 ETH and churn delta = N / 65,536.
> (The full function takes the larger of this term and a balance top-up term, N × (200 + 3D) / (600 × 512); with
> D = 100 the top-up term is smaller for any N below about 20 million validators, so we drop it.) With D = 100:
>
> 1. t × (200 + 12D) - T × (200 + 3D) = 32 × 1,400 - 32 × 500 = 44,800 - 16,000 = 28,800.
> 2. 600 × delta × (2t + T) = 600 × (N / 65,536) × 96 = 57,600 × N / 65,536.
> 3. Churn epochs = N × 28,800 / (57,600 × N / 65,536) = 65,536 / 2 = 32,768.
> 4. ws = 256 + 32,768 = 33,024 epochs.
>
> This is why the specification writes it as `MIN_VALIDATOR_WITHDRAWABILITY_DELAY + CHURN_LIMIT_QUOTIENT // 2`.
> 33,024 epochs × 384 s ≈ 146.8 days, about five months.

The real period on mainnet is 3,532 epochs; the serving window is about 9.3 times longer. An execution-client
developer summed it up in April 2026: the formula "arrives at 33024 epochs ... by picking the maximal safety decay
constant (i.e 100%) ... For mainnet we are on safety decay of 10%, hence WSP is 3533", and "it is a conservative value
picked because the difference in storage size doesn't make a big difference".

Gloas modifies the helper to follow its own churn rules (`specs/gloas/p2p-interface.md`):

```python
numerator = (3 * CHURN_LIMIT_QUOTIENT_GLOAS
             * CONSOLIDATION_CHURN_LIMIT_QUOTIENT)
denominator = (2 * CONSOLIDATION_CHURN_LIMIT_QUOTIENT
               + 3 * CHURN_LIMIT_QUOTIENT_GLOAS)
return (MIN_VALIDATOR_WITHDRAWABILITY_DELAY
        + (numerator // denominator) // 2)
```

With `CHURN_LIMIT_QUOTIENT_GLOAS` = 32,768 and `CONSOLIDATION_CHURN_LIMIT_QUOTIENT` = 65,536: the numerator is
3 × 32,768 × 65,536 = 6,442,450,944; the denominator is 131,072 + 98,304 = 229,376; the quotient is 28,086, half of
it 14,043, and the window 256 + 14,043 = 14,299 epochs, about 63.6 days. This number is our derivation from the
specified formula; the specification does not print it.

### 22.8.2 Backfill

To serve the window, a checkpoint-synced node must **backfill**: download the blocks before its checkpoint, newest
first, back to `current_epoch - compute_min_epochs_for_block_requests()`. The rule is in the specification of
`BeaconBlocksByRange`: such a node "MUST backfill the local block database to at least epoch `current_epoch -
compute_min_epochs_for_block_requests()` to be fully compliant".

Backfill verification runs backwards. The node trusts its checkpoint block. That block's `parent_root` names the
previous block, so each downloaded block must hash to the root its child expects. This hash chain proves the
`BeaconBlock`s, but not the signatures: the proposer's signature sits in the `SignedBeaconBlock` wrapper, outside the
hash. So the node "MUST validate both (1) the proposer signatures and (2) that the blocks form a valid chain". The
rationale explains why the signature matters although it adds no safety for the node itself: without the check, an
attacker could feed valid blocks with corrupted signatures, and the node "could unwittingly" store and re-serve
invalid data to others. The node does not need to re-run the state transition for backfilled blocks.

> **Example.** A full backfill of the block window is 33,024 × 32 = 1,056,768 slots, at most ⌈1,056,768 / 128⌉ =
> 8,256 requests. At the average of 80 KiB per block it is up to 1,056,768 × 80 KiB ≈ 80.6 GiB, less in practice
> because of empty slots and older, smaller blocks. On the home node's 100 Mbit/s line that is at least
> 80.6 × 8,590 Mbit / 100 Mbit/s ≈ 6,900 s, about two hours, if peers can deliver that fast. Backfill runs in the
> background while the node already follows the head and validates.

Not every client backfills by default. Client developers reported in August 2026 that Prysm, Lodestar and Grandine do
not, "so a fresh node may not hold the full 4-5 months". Such a node violates the MUST of the specification, and the
specification anticipates the consequence: peers that cannot serve the window "MAY get descored or disconnected at
any time".

**After Gloas the payloads need a backfill of their own.** From Gloas a beacon block contains no execution payload. It
contains the builder's **bid**, which commits to the payload's `block_hash`; the payload follows in an envelope
(Chapter 16). So the `parent_root` chain ties down the blocks, but not yet the payloads. The node fetches the envelopes
with `ExecutionPayloadEnvelopesByRange` and MUST verify each one with a function that the specification gives,
`verify_backfilled_execution_payload_envelope`. It makes three checks:

1. The bid of the *next* block builds on this payload: its `parent_block_hash` equals the payload's `block_hash`. So
   the payload is part of the chain. A block whose payload did not become part of the chain has no envelope to serve.
2. The envelope matches the bid in its own block.
3. The execution client confirms that the payload really hashes to `block_hash`.

After these checks each payload hangs on the trusted checkpoint through hashes, as the blocks do. The signature is a
different matter: "When backfilling, the envelope signature adds no security for the node itself." The node often
cannot check it. A builder's index can pass to another builder, and the node has no old states to look up the old key.
Envelopes whose signer it does not know "are stored and served as received".

### 22.8.3 `earliest_available_slot` and `BeaconBlocksByHead`

Two 2025-2026 additions make backfill visible and cheaper.

**`Status` v2** (Fulu) adds `earliest_available_slot`, the oldest slot from which the node can serve blocks, or,
if it has all blocks but not all sidecars, the oldest slot from which it can serve sidecars. Before this field, a
backfilling node looked exactly like a node that refused to serve, and peers would score it down. With PeerDAS the
problem became acute: a node that raises its custody count advertises it at once but does not yet hold the old
columns of its new custody groups (Chapter 23). The field came out of a breakout call in June 2025, after client
developers warned of a "downscoring spree".

**`BeaconBlocksByHead` v1** was added to the Fulu specification by consensus-specs PR #5181 on 11 May 2026. The
request is `(beacon_root, count)`; the response walks "the ancestry of `beacon_root`, inclusive of the block at
`beacon_root`, in descending slot order", up to `min(count, MAX_REQUEST_BLOCKS_DENEB)` blocks. It "is primarily used to
backfill a contiguous range of blocks relative to a known head". Compare it with `BeaconBlocksByRange` for backfill:
by range, the server answers from *its* fork choice, so the backfilling node must check that the answer joins its own
chain; by head, the node names the exact block it already trusts, and every block in the answer is an ancestor of
it. An open PR (#5265) would add `offset` and `min_slot` fields. As of 23 December 2026 the protocol is Specified, and
the Gloas and Izar files name their block types for it; we could not verify which clients serve it.

> **Design decision: fixed retention windows for blocks, blobs and columns**
>
> - **The question.** How much history must every node serve to peers, and on what basis? Blocks: settled for phase0
>   (issue #2116, "BlocksByRange under WS sync"); blobs: EIP-4844 (Deneb, 2024); columns: EIP-7594 (Fulu, 2025).
> - **The options.** (a) Everything since genesis, as execution clients served before history expiry (Chapter 12).
>   (b) The current weak subjectivity period, about 3,500 epochs. (c) A conservative worst case of the period (33,024
>   epochs for blocks). (d) A short, use-based window for bulky data: 4,096 epochs (about 18 days) for blobs and
>   columns, "long enough for a rollup's fraud-proof window" (Chapter 23).
> - **The choice and the reason.** (c) for blocks and (d) for blobs and columns. For blocks, the window follows
>   from the security argument: a checkpoint must lie within the period, so nobody needs older blocks to sync, and
>   the worst case covers any validator set size and any `SAFETY_DECAY` a user might choose. The extra storage was
>   judged small. Blob data is 128 KiB per blob and is only needed until it can be challenged, so its window is
>   set by its use, not by consensus safety.
> - **If we had chosen differently.** With (a), every node would store the full history: at 80 KiB per block, five
>   years of blocks are far more than the 80 GiB of the window, and the network would still have no rule for who
>   must keep it. With (b), the window would move whenever the formula changes (as it does in Electra and Gloas),
>   and a node with a slightly old checkpoint could find no peer to backfill from. With blobs under (c), the
>   worst-case storage at the Electra maximum of 9 blobs per block would be about 154.6 GB × 33,024 / 4,096 ≈ 1.2 TB
>   instead of 154.6 GB (Chapter 23's number). In 2026 the 33,024-epoch block window became the reference for the
>   execution layer's rolling history expiry as well (Chapter 12), although two client developers questioned its
>   100 % safety-decay basis.
> - **Status.** Blocks: Mainnet since genesis; the Gloas formula gives 14,299 epochs from 26 January 2027 (Scheduled).
>   EIP-8383, "Reduce CL Block Retention Window", was declined for Hegotá. Blobs: Mainnet since Deneb (13 March 2024).
>   Columns: Mainnet since Fulu (3 December 2025).

## 22.9 Optimistic sync: when the execution layer is behind

Since the Merge (15 September 2022), a beacon block contains an execution payload, and a block is valid only if its
payload is valid. Only the execution client can check the payload, and a freshly started execution client cannot,
because it does not have the state yet. Execution clients get the state with snap sync (Chapter 12), and snap sync
needs to know a recent head to converge: "If not constantly fed with the most recent head, state sync won't be able
to complete because the recent state soon becomes unavailable due to state trie pruning."

That is a deadlock. The consensus client cannot validate blocks until the execution client is synced, and the
execution client cannot sync until the consensus client gives it recent valid heads. **Optimistic sync**
(`specs/bellatrix/optimistic-sync.md`) breaks it: the consensus client imports beacon blocks *without* a verdict on
their payloads, marks them `NOT_VALIDATED`, and passes the newest head to the execution client, which syncs towards it.
When the execution client later finds a payload invalid, the block and its descendants become `INVALIDATED` and
leave fork choice.

An optimistic node is "not a full node". It "MUST NOT" propose blocks, attest or take part in sync committees,
because it has not verified what it would sign. It must flag optimistic data in the beacon API (`execution_optimistic`).
On the network, though, it keeps working: it relays blocks on gossip and serves them by range and by root. The
Bellatrix networking rationale accepts that invalid execution payloads may therefore propagate without the sender
being scored down, because optimistic nodes must relay blocks and serve parents ("Otherwise, they'd be censoring").

`SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY` = 128 restricted optimistic import of the *transition* block at the Merge, to
prevent "fork choice poisoning" by a block whose payload referenced a fake parent. For a checkpoint-synced node, the
specification allows the consensus client to assume that the anchor block's payload is `VALID`.

Gloas separates the payload from the block, so the optimistic unit changes too (`specs/gloas/optimistic-sync.md`). The
consensus client imports the beacon block without asking the execution client at all. It imports the *envelope*
optimistically and keeps the status per payload. If a payload turns out to be invalid, its block stays valid as a block
without a payload, and only the branch that builds on the payload leaves the fork choice.
> **Design decision: optimistic block import while the execution client syncs**
>
> - **The question.** How should a consensus client sync when its execution client cannot yet validate payloads?
>   Settled for Bellatrix (the Merge, 2022).
> - **The options.** (a) Lock step: give the execution client the payload of the checkpoint block, wait until it has
>   caught up, then import blocks one by one with full validation. (b) Run a light client beside the beacon node to
>   feed recent heads to the execution client. (c) Optimistic import.
> - **The choice and the reason.** (c), "opt-in and backwards compatible", and "a stop-gap measure ... until future
>   Ethereum roadmap items are implemented (e.g., statelessness)". The rationale: (a) "would keep user in limbo for
>   several hours and would increase time of the sync process as batch sync has more opportunities for optimisation
>   than the lock step"; (b) brings "their own set of complexities" and "may also restrict nodes from syncing from
>   genesis".
> - **If we had chosen differently.** With (a), a new node would wait for snap sync with nothing to show and then do
>   a second, slower pass. With (b), every beacon node would depend on the light-client data being served, which, as
>   Section 22.10 shows, is optional and patchy. The cost of (c) is a new class of node that looks synced on the
>   network but cannot vote, and a fork choice that must be able to remove blocks after the fact.
> - **Status.** Mainnet since the Merge (15 September 2022; the rules shipped with the Bellatrix fork of 6 September
>   2022). The version per payload is Scheduled with Gloas (26 January 2027). Chapter 12 (Section 12.6) gives the
>   execution client's side of the same deadlock, and Chapter 13 the Engine API calls involved.

## 22.10 Light clients

### 22.10.1 Following the chain without the chain

Dave's wallet wants the head of the chain and a trustworthy state root, so that it can check a balance with a Merkle
proof. A full node downloads about 7,200 blocks a day, 7,200 × 80 KiB ≈ 563 MiB, and verifies every attestation in
them. The naive alternative is to ask a server and believe its answer. The execution layer had a third way before the
Merge, the Light Ethereum Subprotocol (LES), and its experience shaped what came next: geth's light mode "sometimes
works excellently and sometimes you have to try three times", a researcher said in April 2021, and developers blamed
a lack of servers and of incentives to run them. After the Merge, "les is broken post merge" (a client developer,
November 2022), because the execution layer no longer decides what the head is.

Altair gave the consensus layer its own light-client protocol, built on the **sync committee** of Chapter 21: 512
validators, chosen for a **sync committee period** of `EPOCHS_PER_SYNC_COMMITTEE_PERIOD` = 256 epochs (256 × 384 s =
98,304 s ≈ 27.3 hours), who sign the head block root in every slot. Their signatures are aggregated into one 160-byte
`SyncAggregate` in the next block.

The key fact is that every `BeaconState` contains both `current_sync_committee` and `next_sync_committee`. A light
client that knows the current committee can verify a header signed by it, and a Merkle branch from that header's
state root proves who the *next* committee is. With the next committee it can verify headers of the next period, and
so on. The light client walks forward one period at a time, with one update per 27 hours, instead of one block per
12 seconds.

### 22.10.2 The messages

The protocol (`specs/altair/light-client/`) uses four containers. A `LightClientHeader` was a `BeaconBlockHeader`
(112 bytes) in Altair; since Capella it also contains the execution payload header and a Merkle branch to it, so that
the light client learns the execution state root.

Table 22.5 - Light-client containers, with Altair sizes (derived from the SSZ types)

| Container | Fields | Size in Altair |
|---|---|---|
| `LightClientBootstrap` | header; `current_sync_committee` (512 × 48-byte keys + 48-byte aggregate key); branch of 5 hashes | 112 + 24,624 + 160 = 24,896 B |
| `LightClientUpdate` | `attested_header`; `next_sync_committee` + branch (5 hashes); `finalized_header` + `finality_branch` (6 hashes); `sync_aggregate`; `signature_slot` | 112 + 24,624 + 160 + 112 + 192 + 160 + 8 = 25,368 B |
| `LightClientFinalityUpdate` | `attested_header`; `finalized_header` + `finality_branch`; `sync_aggregate`; `signature_slot` | 112 + 112 + 192 + 160 + 8 = 584 B |
| `LightClientOptimisticUpdate` | `attested_header`; `sync_aggregate`; `signature_slot` | 112 + 160 + 8 = 280 B |

The 584 bytes of the finality update match a real chunk quoted in the Discord channel in October 2022: context bytes
`74, 38, 197, 139`, then the varint `200, 4` = 72 + 4 × 128 = 584. Since Capella each header grows by the execution
payload header and its branch, roughly 700 bytes in Deneb (our estimate from the SSZ types), and Electra added one
hash to each branch, because the Electra state has more fields.

The req/resp protocols are:

- `light_client_bootstrap/1`: request a block `Root`, receive a `LightClientBootstrap`. "To fulfill a request, the
  requested block and its post state need to be known"; otherwise the answer is `3: ResourceUnavailable`.
- `light_client_updates_by_range/1`: request `(start_period, count)`, receive one `LightClientUpdate` chunk per
  period, at most `min(MAX_REQUEST_LIGHT_CLIENT_UPDATES, count)` = 128.
- `light_client_finality_update/1` and `light_client_optimistic_update/1`: no request content; receive the latest
  update the peer knows.

Each response chunk carries `ForkDigest` context bytes for the epoch of its attested header. Two gossip topics,
`light_client_finality_update` and `light_client_optimistic_update`, push the latest updates. Full nodes with a
validator in the current sync committee SHOULD publish them, `get_sync_message_due_ms()` after the start of the slot
(4 s with 12-second slots), "to ensure that the corresponding block was given enough time to propagate". A full node
forwards an update only if it "matches the locally computed one exactly"; a light client forwards it only if it is
valid and advances its store.

Figure 22.5 - Dave's light client, from trusted root to head

```mermaid
sequenceDiagram
    participant D as Dave
    participant S as full node (server)
    Note over D: trusted block root R<br/>(weak subjectivity!)
    D->>S: light_client_bootstrap(R)
    S-->>D: header(R), current_sync_committee, branch<br/>24,896 B (Altair)
    Note over D: check: hash(header) == R,<br/>branch proves committee
    D->>S: light_client_updates_by_range(p, n)
    S-->>D: one LightClientUpdate per period,<br/>about 25 kB each
    Note over D: check: ≥ 2/3 of committee signed,<br/>branch proves next committee
    D->>S: subscribe light_client_finality_update
    D->>S: subscribe light_client_optimistic_update
    par every epoch
        S-->>D: finality update, 584 B
    and every slot
        S-->>D: optimistic update, 280 B
    end
```

The first two exchanges are req/resp; the notes on Dave's side are the checks he makes before he trusts an answer.
The last part is gossip: after the two subscriptions, the two kinds of update arrive in parallel, without a
request.

> **Example.** Dave's daily traffic, with Altair sizes. Finality updates: 225 epochs per day × 584 B ≈ 131 kB.
> Optimistic updates: 7,200 slots × 280 B ≈ 2.0 MB. One period update: about 25 kB. In total about 2.2 MB per day,
> against about 563 MiB per day of blocks for a full node: roughly 250 times less, before gossip overhead.

A light client applies a finalised header only when at least two thirds of the committee signed: `get_set_bit_count(
sync_committee_bits) * 3 >= len(sync_committee_bits) * 2`, at least 342 of 512. Its security therefore rests on an
honest majority of a sample of 512 validators, not on the accountable finality of the whole validator set. And it
still needs a trusted starting root: the light client has the same weak subjectivity problem as Carol, only with a
smaller download after the root.

### 22.10.3 Who serves light clients?

Serving is optional. The networking specification says full nodes "SHOULD subscribe to and provide stability on" the
two gossip topics, but nothing obliges them to answer the four req/resp protocols. A light client that collects
data "MAY also" serve it and advertise the protocols. There is no discovery mechanism for servers: no ENR field says
"I serve light clients", so a light client must connect and try. One client team let its server implementation lapse:
"had an external contrib working on it and not enough momentum" (October 2023). In November 2026 light-client server
availability was still an open problem.

The early networking discussions had a related goal. A researcher said in March 2020: "a good outcome here is that
you can't (readily) distinguish a light peer from a full peer -- this would help us avoid the situation on eth1 where
there are basically no light client servers". Full nodes accordingly tolerate peers that serve only some protocols.

> **Design decision: light-client data over libp2p gossip and req/resp**
>
> - **The question.** How should light clients get sync-committee updates? Debated in December 2021, implemented
>   first by Nimbus (May 2022) and specified in consensus-specs PR #2802 and its successors.
> - **The options.** (a) "N-server out-of-band": the client asks several HTTP servers and compares. (b) libp2p gossip
>   plus req/resp on the beacon network. (c) The Portal network's beacon sub-network, a separate DHT. A researcher
>   asked: "Do we *need* the middle approach? Why not just have two, N-server out-of-band and portal-based?"
> - **The choice and the reason.** (b), in addition to a REST API in the beacon API. A participant noted that "the
>   middle approach has had the most mindshare ... A lot of folks automatically assume that there will be a libp2p
>   based networking layer". A specification author argued for gossip: "A gossip channel (one for per-slot, and one
>   for per-epoch) for light-client updates would make quite a bit of sense for light clients continually following
>   the head ... would require just one actor to seed the gossip channel."
> - **If we had chosen differently.** (a) is simpler, since "client asks for what they need, all servers respond",
>   and in practice many wallets do rely on HTTP providers; but it puts trust and availability in a few operators.
>   (c) needed a separate network that had to be kept alive: the Portal beacon network channel was archived in July
>   2026. With (b), light clients get data from the same peers as everyone else, but serving is unpaid and optional,
>   and without discovery of servers a light client may connect to many peers before it finds one.
> - **Status.** Gossip topics and req/resp protocols: Mainnet since Altair (27 October 2021), optional to serve. They
>   end with the sync committees at the fork Izar (Scheduled, no date; Section 22.11). Portal beacon network: Abandoned.

## 22.11 What changes in the post-quantum era

Req/resp itself contains no elliptic-curve cryptography: protocol IDs, SSZ, Snappy and response codes do not care
which signatures the payload carries. What changes is what the messages carry and what sync can trust. The first
post-quantum fork is Izar with PQ Orbit (EIP-8558), Scheduled on 22 December 2026 and without a date; Section 31.6 of
Chapter 31 describes it.

**The light-client protocol disappears, and nothing replaces it yet.** The networking file of Izar says: "Sync
committees are removed in Izar, and with them the light client protocol, so the light client topics and request/response
methods are no longer used." There is no `SyncAggregate`, no bootstrap and no update any more, and `syncnets` leaves
the ENR and `MetaData` (Section 22.4.2). The reason is size: 512 hash-based signatures of 2,264 bytes would cost about
1.2 MB per slot, and only light clients would use them. From Izar on, Dave has no light client on the consensus layer
unless a replacement is ready.

One replacement is proposed: EIP-8576, "PQ Light Client Verification", by Simon Jentzsch and Steffen Kux of corpus.core
(first numbered EIP-8566). It uses a property of PQ Orbit: every vote travels with its own signature, so a light client
can check the votes themselves.

- Dave holds the current **core**, the up to 7,168 validators whose votes count for finality, with their keys and
  balances.
- He accepts a head when members with at least two thirds of the core weight on duty in one slot have signed it.
- He moves to the core of the next epoch with one Merkle branch and the list of members who left and joined.

The price is data. By our estimate, the core with 40-byte keys and 8-byte balances takes 7,168 × 48 B ≈ 344 kB. With
equal balances, one confirmation needs 150 of about 224 signatures, 150 × 2,264 B ≈ 340 kB, against 280 bytes for an
optimistic update today. The authors state the limit of the check themselves: "A head confirmation is not finality." The
proposal needs one new field in the beacon state. On 28 December 2026 it is Proposed: the EIP (pull request #13007), the
field `core_root` (consensus-specs #6101) and the light-client protocol itself (#6102) are open, and no fork includes
them. Only the field would need a fork.

**Until Izar, light clients are the weaker target.** This follows from EIP-8560 (Chapter 24, section 24.4.6). The sync
committee's signatures are checked against one sum of public keys. An attacker with a quantum computer who recovers the
private key of that one sum can sign any header for Dave until the committee period ends. EIP-8560 pauses attester
slashings for the same weakness, and it says that it does not cover sync committee signatures.

**`Status` stays.** Izar keeps `Status` v2. Only PQ-DC (EIP-8453), a design that no fork has scheduled, changes it: its
`Status` v3 reports the finalised *slot* instead of the epoch, because its finality gadget works in rounds of 8 slots
(Chapter 31, Section 31.5). The lean chain's `Status` is `(finalized: Checkpoint, head: Checkpoint)`, 80 bytes of SSZ
(Chapter 30). The handshake rules are the same everywhere: compare digests, compare finalised checkpoints, disconnect
if they cannot be reconciled.

**Blocks grow, and so does sync.** Under PQ Orbit a block carries the signatures of the votes it includes, normally 256
of them: 256 × 2,264 B = 579,584 B. After missed slots it can carry 1,024, about 2.32 MB. Our arithmetic for sync, with
80 KiB per slot for everything else as before:

```text
one request, 128 slots, today      128 × 80 KiB              ≈ 10.5 MB
one request, 128 slots, PQ Orbit   128 × (80 KiB + 579,584 B) ≈ 84.7 MB
backfill of the Gloas window       14,299 × 32 = 457,568 slots
  signatures only                  457,568 × 579,584 B        ≈ 265 GB
  at 100 Mbit/s                    ≈ 21,200 s                 ≈ 5.9 hours
```

So a node stores and serves about 265 GB of vote signatures for a window of 63.6 days, more than three times the
80.6 GiB that today's longer window needs. PQ-Gasper, the unscheduled design with aggregation, would put one proof of
about 329 kB into each block instead, about 151 GB for the same window.

**Weak subjectivity matters more, and hash chains save the history.** This paragraph is our reasoning, except where it
quotes. A long-range attacker today must obtain old validator keys. An attacker with a quantum computer could
*compute* the BLS secret keys of historical validators from their public keys (Chapter 25) and sign an alternative
history from genesis that every BLS check accepts. A node that syncs from genesis by checking BLS signatures would
then have no defence at all. Checkpoint sync and backfill do have one: the node trusts a recent root, and every older
block is tied to it by `parent_root` hashes, which a quantum computer does not break in practice.

The Izar specification draws this conclusion for payload envelopes. The envelopes from before the fork "are signed with
BLS keys, which the state no longer holds, so their signatures are not verified"; the hash checks of Section 22.8.2
remain. For the proposer signatures of old blocks the text does not say this yet, although the same keys are gone.
Social trust in a recent checkpoint, chosen for convenience in 2022, becomes the only sound way to start.

**The channel and the checkpoint download.** Req/resp runs inside libp2p connections, whose Noise handshake over TCP
is still classical. QUIC connections negotiate the hybrid X25519MLKEM768 key exchange when both sides support it
(Chapter 38). How many consensus-layer connections do so today is not measured: "about 80 %" is an oral estimate
recorded in the summary of the core developers' call of 2026-11-12. Since 2 December 2026 one public reading doubts
X25519, the elliptic-curve half of that hybrid; no attack is published (Section 17.12, Section 25.9.3). The
checkpoint state comes over HTTPS, which inherits whatever the server's TLS stack offers.

**The lean chain kept the framing.** The lean consensus specification (Chapter 30) reuses this chapter's design almost
unchanged: protocol IDs under `/leanconsensus/req/`, `[response_code][varint][snappy-framed SSZ]` responses (after an
interoperability dispute in December 2025, "the beacon framing won"), `blocks_by_root` and `blocks_by_range` without
the `step` field, a block window `MIN_SLOTS_FOR_BLOCK_REQUESTS` = 3,600 slots, and checkpoint sync over HTTP.

## Summary

- Gossip delivers only the present: its repair path covers a few seconds of message cache (IHAVE for about 2.1 s,
  IWANT for about 4.2 s), so anything older must be
  fetched by direct request from a peer.
- Each req/resp message type has its own libp2p protocol ID (`/eth2/beacon_chain/req/<name>/<version>/ssz_snappy`)
  and uses one stream per exchange; stream half-closure delimits request and response, so no request IDs exist.
- A response is zero or more chunks; each chunk is a result byte (0 success, 1 invalid request, 2 server error, 3
  resource unavailable), 4 bytes of `ForkDigest` context since Altair for fork-dependent types, a varint of the
  uncompressed SSZ length, and Snappy frames.
- A complete `Status` v2 exchange is 111 bytes of request and 112 bytes of response for 92 bytes of SSZ, plus 128
  bytes of multistream-select negotiation per stream.
- Servers protect themselves with type-based size checks, at most 128 blocks per request, at most 2 concurrent
  requests per protocol, and slow serving instead of a rate-limit error; the fixed timeouts were removed in
  2024-2025.
- Range sync asks peers for consecutive slot ranges and validates the chain itself, because the server picks the
  branch and an empty slot cannot be told apart from a withheld block until later blocks arrive.
- Proof of stake needs a recent trusted checkpoint (weak subjectivity): on mainnet the period is 256 + 3,276 = 3,532
  epochs, about 15.7 days, independent of the stake above 8,388,608 ETH.
- Checkpoint sync, a verified recent state downloaded over HTTP, is the normal start because it is as safe as a
  checked genesis sync and takes seconds instead of hours; the network must serve blocks for 33,024 epochs (the
  worst-case period) and blobs and columns for 4,096 epochs.
- Optimistic sync lets the consensus client import blocks before the execution client can verify payloads, and the
  light-client protocol lets a client follow the chain with about 2 MB a day by trusting a 512-member sync committee.
- From Gloas a node also backfills payload envelopes. It verifies them through the hash in the next block's bid, not
  through their signatures.
- Izar removes sync committees and thus the light-client protocol; one replacement (EIP-8576) is Proposed. PQ Orbit's
  blocks carry about 0.58 MB of signatures, which makes range sync and backfill heavier.
- A quantum attacker would make sync from genesis meaningless, leaving checkpoint sync and hash chains as the safe
  path.

## Check yourself

1. Why does the specification not let Bob ask for missed blocks through gossip IWANT messages?
2. A responder receives a `Status` request whose varint header says 4,096. What should it do, and why can it decide
   before reading the payload?
3. Compute the bytes on the wire of a `Ping` request (one `Uint64`), assuming Snappy stores it uncompressed.
4. Bob asks a peer for slots 100-103 and receives blocks 100 and 101, then EOF. What may he conclude about slots
   102 and 103?
5. Why does the `BeaconBlocksByRange` v2 response need context bytes, while `Status` v2 does not?
6. Suppose the total stake fell to 4,194,304 ETH. Compute the weak subjectivity period with the Electra formula.
7. A node backfills blocks and checks the `parent_root` chain but skips proposer signatures. What can go wrong, for
   the node and for others?
8. Why does `Status` v2 need `earliest_available_slot`? What happened to backfilling nodes without it?
9. A light client receives a finality update signed by 300 of 512 sync committee members. Does it apply it?
10. Why would a quantum computer make "sync from genesis, check every signature" worthless, but not checkpoint sync
    with backfill?
11. After Gloas, Carol backfills a payload envelope and cannot verify its signature. How does she know that the payload
    belongs to the chain?

### Answers

1. IWANT only covers the gossip message cache: 6 heartbeats of 0.7 s, about 4.2 s (and IHAVE announces a message for
   only 3 heartbeats, about 2.1 s). Nothing older is kept by gossip,
   and re-gossiping history would send it to every node, about 10,000 times the traffic of one direct request.
2. Reset the stream or answer `InvalidRequest`: a `Status` is always 92 bytes, so a header above the SSZ type's
   bound is invalid. The varint gives the uncompressed SSZ length up front, which is what makes this check possible.
3. Varint 1 byte (8) + stream identifier 10 bytes + chunk header 8 bytes (type, length, CRC) + 8 data bytes = 27
   bytes, plus 128 bytes of negotiation for the stream.
4. Nothing certain. The slots may be empty, or the peer may lack or hide the blocks. Only a later block whose
   ancestry skips them proves they are empty on that branch.
5. Blocks from different forks have different SSZ types, and a range can cross a fork; the 4-byte digest tells the
   reader which type to decode. `Status` has one fixed type in a given version.
6. Churn = max(128, 4,194,304 / 65,536 = 64) = 128 ETH. Churn epochs = 10 × 4,194,304 / (2 × 128 × 100) =
   1,638.4 → 1,638. Period = 256 + 1,638 = 1,894 epochs, which matches the specification's table.
7. The hash chain proves the blocks but not the signatures, which sit outside the hash. The node is safe itself, but
   it may store blocks with corrupted signatures and serve invalid data to peers that sync from it.
8. A node that started from a checkpoint, or raised its custody count, cannot yet serve the whole window. Without
   the field it looked like a node that refuses to serve and was scored down; client developers feared a
   "downscoring spree".
9. No. Finality requires at least two thirds: 300 × 3 = 900 < 512 × 2 = 1,024. It needs at least 342 signers. It may
   still keep the update as a candidate.
10. A quantum attacker could derive old validators' BLS keys and sign a fake history that passes all signature
    checks. Checkpoint sync starts from a trusted recent root, and older blocks are bound to it by hashes, which stay
    secure.
11. The next block in her verified chain contains a bid whose `parent_block_hash` equals the payload's `block_hash`,
    the envelope matches the bid of its own block, and her execution client confirms the hash. The signature adds no
    security for her.

## Terms introduced

- **req/resp (request/response domain)** - the consensus-layer protocols in which a node sends one request on a
  dedicated libp2p stream and the peer answers on the same stream.
- **protocol ID** - the string `/eth2/beacon_chain/req/<MessageName>/<SchemaVersion>/<Encoding>` that names one
  req/resp message type, version and encoding.
- **half-closed stream** - a stream whose one side has closed its write direction but can still read; it marks the
  end of the request.
- **response chunk** - one unit of a response: result byte, context bytes, length header and payload; list responses
  send one chunk per element.
- **result (response code)** - the first byte of a chunk: 0 Success, 1 InvalidRequest, 2 ServerError, 3
  ResourceUnavailable, 128-255 client-specific.
- **context bytes** - the bytes between result and header; since Altair, the 4-byte `ForkDigest` that selects the SSZ
  type of the chunk.
- **`ssz_snappy`** - the only req/resp encoding: SSZ, a varint of the uncompressed length, then Snappy frames.
- **Snappy framing format** - Snappy's streaming format: a 10-byte stream identifier and chunks of at most 65,536
  bytes, each with type, length and masked CRC-32C.
- **`Status`** - the handshake message every dialer sends first, with fork digest, finalised checkpoint, head and
  (since Fulu) earliest available slot.
- **serving window** - the range of recent epochs for which a node must answer requests for a data type.
- **range sync** - catching up by requesting consecutive slot ranges with `BeaconBlocksByRange` and validating the
  result.
- **long-range attack** - an alternative history signed by validators who have exited and can no longer be slashed.
- **weak subjectivity** - the property that a new or long-offline node needs a recent trusted checkpoint from outside
  the protocol to sync safely.
- **weak subjectivity checkpoint** - a trusted `Checkpoint` (block root and epoch) used as input to sync.
- **weak subjectivity period** - the number of recent epochs within which such a checkpoint must lie; 3,532 epochs on
  mainnet since Electra.
- **checkpoint sync** - starting a node from a recent finalised state verified against a trusted root, instead of
  from genesis.
- **backfill** - downloading blocks backwards from the checkpoint, checking the `parent_root` chain and proposer
  signatures.
- **optimistic sync** - importing beacon blocks before the execution client has verified their payloads.
- **sync committee period** - 256 epochs (about 27.3 hours) during which one sync committee signs.
- **light client** - a client that follows the chain through sync-committee signed headers and Merkle branches
  instead of full blocks.

## Sources and further reading

Primary sources (consensus-specs at commit `b756863`, 25 December 2026, cloned in `sources/_clones/consensus-specs/`):

- `specs/phase0/p2p-interface.md`, "The Req/Resp domain" and "Design decision rationale / Req/Resp": the grammar,
  codes, `Status`, block requests, serving window and all quoted reasons.
  <https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md>
- `specs/altair/p2p-interface.md`: context bytes and the version 2 block requests.
- `specs/fulu/p2p-interface.md`: `Status` v2, `MetaData` v3, `BeaconBlocksByHead`, blob deprecation;
  `specs/gloas/p2p-interface.md`: payload envelopes, their backfill, the Gloas block window.
- `specs/izar/p2p-interface.md`: the end of the light-client protocol, `GetMetaData` v4, backfill of old envelopes.
  <https://github.com/ethereum/consensus-specs/tree/master/specs/izar>
- `specs/phase0/weak-subjectivity.md` and its versions in `specs/electra/`, `specs/gloas/` and `specs/izar/`: the
  period formulas and tables. Analyses cited there:
  <https://github.com/runtimeverification/beacon-chain-verification/blob/master/weak-subjectivity/weak-subjectivity-analysis.pdf>
  and <https://notes.ethereum.org/@CarlBeek/electra_weak_subjectivity>.
- `specs/altair/light-client/` (`sync-protocol.md`, `p2p-interface.md`, `full-node.md`): light-client containers,
  protocols and serving rules.
- `specs/bellatrix/optimistic-sync.md` and `specs/gloas/optimistic-sync.md`: optimistic import and its rationale.
- `configs/mainnet.yaml`: all limits and windows.

Experiment:

- `experiments/wire-formats/` (`ssz.py`, `snappy.py`, `results/ssz.txt`, `results/snappy.txt`): the `Status` bytes and
  the framed chunks of Section 22.3.

Discussions and history:

- Simon Jentzsch and Steffen Kux, "Light clients after the sync committee: verifying PQ Orbit core votes directly"
  (22 December 2026): <https://ethresear.ch/t/26515>; discussion of EIP-8576:
  <https://ethereum-magicians.org/t/30895>.
- Csaba Kiraly, "What a node must receive in a post-quantum slot" (block and proof sizes):
  <https://notes.ethereum.org/@cskiraly/pq-slot-bytes>.
- `sources/notes/discord-cl-networking.md` (DR-6, DR-7, DR-20 to DR-23, DR-30) and the Discord archive
  `sources/discord/archive/networking.md`, `libp2p.md`: the 2019-2021 decisions on stream shape, framing, Ping and
  MetaData, rate limiting.
- `sources/notes/discord-discovery-sync.md` (4.15, 4.16, 4.22) and `sources/discord/archive/apis.md`,
  `light-clients.md`: checkpoint sync, retention and light-client networking.
- Client checkpoint-sync routes compared in 2022: <https://notes.ethereum.org/@samcm/HJVJBRE3q>.
- Beacon APIs (the `execution_optimistic` flag, state download): <https://github.com/ethereum/beacon-APIs>.

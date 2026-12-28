# Chapter 33. ethp2p II: erasure-coded broadcast

> **In one paragraph.** Gossipsub moves whole messages: a node receives a block, checks it, and only then sends copies
> to its mesh peers. For a vote this is fast. For a payload of 2 MB sent from a home uplink it is slow, and most of
> the copies are wasted. ethp2p's broadcast layer cuts each object into coded pieces, and a relay forwards a piece as
> soon as it has checked it. Any 16 of 32 pieces rebuild the object. This chapter explains the design of December 2026
> step by step: the bytes on the wire, who checks what, how a receiver steers its senders, and how everybody stops. It
> ends with what the simulations show, and with the cases in which coding does not help.

**You need:** Chapter 5 (Spreading messages: the duplicates-latency-robustness triangle and the idea of coding),
Chapter 19 (Gossipsub I), Chapter 20 (Gossipsub II: `IDONTWANT`, partial messages), Chapter 23 (Blobs and data
availability: Reed-Solomon over cells and columns), Chapter 32 (ethp2p I: streams, frames, outcome codes, spans).
**You will meet again:** Chapter 34 (Waggle), Chapter 35 (SEACAST, compared with an older version of this chapter's
broadcast in one simulator), Chapter 37 (Choosing the broadcast layer), Chapter 40 (Data availability after KZG),
Chapter 41 (Migration), Chapter 42 (The decision catalogue), Chapter 43 (Open problems), Chapter 44 (Laboratory:
`experiments/gossip-sim`, `experiments/erasure-coding`).

## 33.1 The last chunk problem

Start with the home node of this book: a validator in Lisbon on a line with 100 Mbit/s down and 20 Mbit/s up. In
slot N it must publish an execution payload of 2 MB. (A client developer estimates 2 MB as the average contended block
at a gas limit of 200 million, the limit planned with Glamsterdam.) With gossipsub, the node sends the whole payload
to each of its mesh peers. One copy holds its uplink for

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

The first repair is to cut the payload into pieces and to forward each piece as soon as it arrives. Call this
**plain chunking**: k pieces, each a k-th of the message, each sent as its own message. A relay now starts forwarding
after the first piece instead of after the whole payload. The transfer time is paid once, not once per hop.

Plain chunking has a hidden cost. A receiver needs *every one* of the k pieces. In a mesh, pieces arrive from several
peers that do not coordinate. Early on, almost every arriving piece is new. Near the end, the receiver lacks only one
or two pieces, and almost every arriving piece is a duplicate of something it already holds. This is the
coupon-collector problem of Chapter 5, named after collecting a full set of picture cards that come one at a time.
If pieces arrive as independent random draws, a receiver needs on average k·H_k pieces, where H_k = 1 + 1/2 + ... +
1/k. For k = 128 that is about 695 pieces to collect 128 distinct ones.

The repair of the repair is erasure coding (Chapter 5). The sender turns k data pieces into n > k coded pieces,
and *any* k of them rebuild the message. A Reed-Solomon code with n = 2k, the same rate-1/2 code that PeerDAS uses for
blobs (Chapter 23), turns "I need these exact 128 pieces" into "I need any 128 of these 256". A piece is useless only
if the receiver already holds that exact piece. Random linear network coding (RLNC) goes further: every coded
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
> duplicates with control messages, at the cost of round trips. The rest of this chapter is about how close
> ethp2p comes to the RLNC line with a Reed-Solomon code, and what it pays for it.

So coding changes the meaning of redundancy. In gossipsub, redundancy against faults appears as duplicate copies of
the whole message. With coding, redundancy appears as *parallelism*: a node downloads useful pieces from many peers
at once, and the extra pieces in the network are spare capacity, not waste. Section 33.8 tests this claim with
numbers, and Section 33.9 shows where it stops being true.

A word on names. **Chunk** is the general word for a part of an object that travels alone. ethp2p's own word for it is
**piece**, and a piece made by a Reed-Solomon code is a **shard**. We use "piece" for what is true of every code and
"shard" for Reed-Solomon.

## 33.2 The broadcast abstraction

Broadcast is protocol 1 of the ethp2p stack (Chapter 32, Section 32.9). Its code is the Go package `broadcast/`. This
chapter describes the state of 23 December 2026: commit `22d4397` and two of the engineering notes, "Broadcast framework
& wire protocol" and "Reed-Solomon & receiver-steered broadcast". Both notes are marked `shipped`: the reference code
contains the design and tests it. No Ethereum network runs this code. Where a note and the code differ, we follow the
code and say so.

### 33.2.1 Three parts and their duties

Three parts share the work in every node.

```mermaid
flowchart LR
    APP["<b>application</b><br/>the consensus client:<br/>is this object wanted?<br/>is it valid?"]
    ENG["<b>engine</b><br/>peers, streams, limits,<br/>deadlines, when to stop"]
    SCH["<b>scheme</b><br/>one code: cut, check,<br/>choose, rebuild"]
    NET(["peers"])
    APP -- "publish,<br/>admit, accept" --> ENG
    ENG -- "next piece?<br/>is it correct?" --> SCH
    ENG <-- "streams and<br/>datagrams" --> NET
```

- The **engine** knows peers, streams, queues, memory limits and stopping rules. It never looks inside a piece.
- A **scheme** knows one code. It cuts an object into pieces, checks a piece, chooses which piece a peer should get
  next, and rebuilds the object. Two schemes exist: number 1 sends an object whole, number 2 uses Reed-Solomon.
- The **application** is the program that uses the layer, for Ethereum the consensus client. Only it knows the rules
  of Ethereum. It says which objects it wants before their bytes arrive, and it judges the rebuilt object.

Seven more words carry the design. Each has this meaning for the rest of the chapter.

- A **topic** is a named stream of objects of one kind, as in gossipsub. The name has at most 128 bytes, for example
  `blocks`. A topic uses one scheme with fixed parameters, and every node on the topic must use the same ones.
- A **member** of a topic is a connected peer that has subscribed to it.
- An **object** is one item published on a topic. Its **object ID** has 32 bytes, and the application chooses it.
- A piece has a **header**, which the scheme defines, and a **body**, the data. One stream carries one piece.
- The **manifest** is the description that all pieces of an object share: the object ID, a 32-byte **commitment** to
  the content, the scheme number, the object's length and the parameters of the code.
- The **evidence** is a field for the application, at most 16 KiB. The origin's application fills it, and the
  application of each receiver checks it before a body is read. Section 33.5 explains what must be in it.
- A **session** is the state that one node keeps for one object. The node that publishes the object is its **origin**;
  every other node is a **relay**.

### 33.2.2 Topics without a mesh

When a node joins a topic, its engine sends the message `SUB` with the topic name to every connected peer, on one
long-lived stream per peer and direction. `UNSUB` takes the subscription back. One peer may have at most 1,024
subscriptions.

This differs from gossipsub: there is no mesh, no `GRAFT` and no `PRUNE`. Every member is a possible receiver of every
piece. What keeps the number of copies low is not a small set of peers but the rules of Section 33.4: a relay sends
each shard at most four times, and a receiver says what it lacks. Scheme 1 has neither rule. A relay offers a whole
object to every member that has not yet shown that it has the object, and only a stopped stream saves bytes.

### 33.2.3 When may a relay forward?

A topic runs in one of two modes, and the application chooses the mode when it joins.

- **After validation** (`AfterValidation`; the notes say *store-and-forward*). A relay collects pieces, rebuilds the
  object and gives it to the application. It forwards nothing until the application accepts the object. This is what
  gossipsub does.
- **Cut-through** (`VerifiedCutThrough`; the notes say *immediate shard forwarding*). A relay forwards each piece once
  two checks have passed: the application admitted the object because of its evidence, and the piece matches the
  commitment. This is the pipelining of Section 33.1. The engine refuses to open a topic in this mode when the
  application provides no admission check.

A session moves through four stages, always forward:

```mermaid
stateDiagram-v2
    direction LR
    state "Receiving" as R
    state "Decoding" as D
    state "Pending" as P
    state "Serving" as S
    R: reserve, read and<br/>check pieces
    D: rebuild the object<br/>in the background
    P: wait for the<br/>application
    S: send to members<br/>that still lack pieces
    [*] --> R: object admitted
    R --> D: 16 pieces held<br/>send ENOUGH
    D --> P: object rebuilt
    P --> S: accepted
```

The labels are for a relay with the default code, in which 16 pieces are enough. `ENOUGH` is the datagram "stop, I
have this object"; the node sends it before it decodes. In cut-through mode, a relay sends pieces from the first piece
it has verified, in every stage. The stages then matter only for what it accepts. An origin starts in the last stage.

If the application does not accept, it has two other answers. **Reject** means that the object is invalid; **Ignore**
means that the node has no use for it. Both end the session.

### 33.2.4 What a scheme must provide

All decisions about a topic run on one thread of control, so the state needs no locks. Two kinds of slow work leave
that thread: the check of a piece and the decoding. A 2 MiB decode therefore does not delay the pieces of the next
object.

Table 33.1 - What the engine asks of a scheme (`broadcast/scheme.go`, 23 December 2026)

| Function | Called when | What it does |
|---|---|---|
| `Encode(id, data)` | the application publishes | makes the pieces and the manifest |
| `Open(manifest)` | the first piece of an unknown object arrives | checks the parameters, creates an empty session |
| `PieceSize(manifest, header)` | before a body is read | gives the exact number of body bytes to expect |
| `Wants(header)` | a piece head has arrived | false if the node holds this piece or can already decode |
| `Verify(header, body)` | the body has arrived | checks the piece against the commitment, off the main thread |
| `Add(from, piece)` | after `Verify` | stores the piece; says if it is new and if the object can be decoded |
| `Next(peer)` | a sending slot to this peer is free | the best piece for this peer, or nothing |
| `Sent(peer, header, result)` | a sending ends | records it: written, refused as redundant, cancelled or failed |
| `Snapshot()`, `Observe(peer, bytes)` | a state report leaves or arrives | writes and reads the bitmaps of Section 33.4.4 |
| `Decode()` | after the last needed piece | rebuilds the object, off the main thread |

> **Design decision: a pluggable scheme behind a fixed wire protocol**
>
> - **The question.** Should the broadcast protocol be built around one code, or should the code be a replaceable
>   part? Decided in the first framework (March 2026) and kept in the rewrite of December.
> - **The options.** (a) One fixed code, with its parameters in the wire format, as EIP-8411 does for its 64 Merkle
>   chunks. (b) A fixed envelope that carries a scheme number and two opaque fields, parameters and piece header; the
>   code comes from a scheme per topic. (c) A fully modular design in the libp2p style.
> - **The choice and the reason.** (b). Small objects and large ones need different treatment, but the same
>   subscriptions, limits and stopping rules. So one engine serves whole objects and coded ones. The authors' first
>   text rejected (c) and limited the freedom to "calculated flexibility in peering, routing, verification, and
>   gossip".
> - **If we had chosen differently.** With (a), every new code would be a new protocol version. With (b), nothing is
>   negotiated: two nodes with different parameters on one topic refuse each other's pieces. The Reed-Solomon note
>   says that changing any of them "requires every node to change together". An Ethereum specification would still have
>   to fix one scheme per topic, so the flexibility mostly serves research.
> - **Status.** Implemented in the Go reference code (23 December 2026). Not part of any Ethereum specification.

**What the first design looked like.** Until 7 December 2026 the session was visible on the wire. For each object, the
two nodes of a connection each opened a session stream to the other. It began with a **preamble**: the parameters of the
code and a list with the hash of every chunk.
Chunks travelled on streams of their own, and a receiver could not use a chunk before it had the preamble. The code
object was called a *strategy*. Chapters 35 and 37 describe measurements of that version, under the name ECBroadcast.
We return to it only where it explains a present choice.

## 33.3 The wire: streams and datagrams

Table 32.6 of Chapter 32 listed five kinds of broadcast message. Two of them move objects, on a one-way QUIC stream for
each piece. Two are datagrams, which QUIC does not repeat when they are lost. The fifth is the subscription stream of
Section 33.2.2.

### 33.3.1 The head of a piece, byte by byte

A piece stream has a **head**, one frame that describes everything, and then the body as raw bytes. Alice publishes an
object of 2 MiB on topic `blocks` with the default code, 16 data shards and 16 parity shards. This is the stream for
shard number 3, with no evidence:

```text
bytes               field                                      size
01                  broadcast protocol                            1
02                  kind 2: a coded piece                         1
01                  frame type 1: head                            1
f6 01               length of the head: 246                       2
06 "blocks"         topic                                         7
<32 bytes>          object ID                                    32
<32 bytes>          commitment: the Merkle root                  32
02                  scheme 2: Reed-Solomon                        1
80 80 80 01         object length: 2,097,152                      4
04 00 10 00 20      4 bytes of parameters: k = 16, n = 32         5
00                  evidence: 0 bytes                             1
a2 01               length of the piece header: 162               2
00 03               shard number 3                                2
<5 x 32 bytes>      Merkle proof                                160
                                                       total    251
<131,072 bytes>     body: shard 3
FIN                 end of the stream
```

Read it with three rules. Lengths are varints: 246 is `f6 01`, seven bits per byte, the lowest bits first. A field of
variable size has its length in front. The parameters and the shard number are the scheme's own bytes, two bytes per
number with the high byte first. The head has 246 bytes, and 5 bytes stand before it: 251 bytes for 131,072 bytes of
data, 0.19 %. QUIC's packet overhead comes on top, as for every protocol on QUIC.

The stream needs no other message to be understood. That is the main change against the first design: any of the 32
streams may arrive first. The price is repetition. The fields that are the same for all pieces, 82 bytes here, travel
with every piece, and so does the evidence. With a 96-byte BLS signature as evidence the overhead is 347 bytes, 0.26 %.

A small object can go whole. Scheme 1 has one piece, which is the object, and its commitment is the object's SHA-256
hash. If the application also uses this hash as object ID, the shorter kind 1 is used: topic, object ID, length,
evidence and body. For a post-quantum vote of 2,408 bytes on a topic `votes` the overhead is 45 bytes, 1.9 % (our
arithmetic). In gossipsub the topic name alone takes 47 bytes in such a message (Chapter 32, Section 32.1).

### 33.3.2 Receiving a piece, step by step

Carol opens a piece stream to Bob. Bob's node does this:

1. **Read the head.** It must be complete within 5 s and have at most 32 KiB. Bob handles at most 16 piece streams of
   one peer at a time; later ones wait.
2. **Know the topic and the scheme.** If Bob is not on the topic, or the scheme or its parameters differ from his
   own, he stops the stream.
3. **Look up the object.** If he has finished with it, he stops the stream and sends `ENOUGH` again. If the manifest
   contradicts the one he stored (another root, length or parameters), he refuses the piece and reports Carol to his
   application. If he already holds this shard, he stops the stream.
4. **Admit an unknown object.** Bob asks his application, with the evidence. No body has been read yet. Other streams
   of the same object wait for the answer.
5. **Reserve the shard number.** One stream per number may send its body (Section 33.4.4).
6. **Read the body.** Its exact size is known from the manifest. It must arrive within 10 s, or before the object's
   time ends.
7. **Verify, store, tell, forward.** The Merkle proof must lead to the root. Then Bob stores the shard, reports it to
   the members, and in cut-through mode sends it on.

The next picture shows the decisions of steps 2 to 5.

```mermaid
flowchart TD
    H["head of a piece<br/>arrives"] --> T{"my topic and<br/>my parameters?"}
    T -- "no" --> X1["stop: NotInterested<br/>or Refused"]
    T -- "yes" --> K{"object known?"}
    K -- "no" --> A{"application admits<br/>the evidence?"}
    A -- "no" --> X2["stop: Refused or<br/>NotInterested"]
    A -- "yes" --> S
    K -- "yes" --> M{"same manifest?"}
    M -- "no" --> X3["stop: Refused,<br/>report the sender"]
    M -- "yes" --> S{"shard needed?"}
    S -- "no" --> X4["stop:<br/>Redundant"]
    S -- "yes" --> R["reserve the number,<br/>then read the body"]
```

Every box that says "stop" is reached before Bob's program reads a body byte. The answers are outcome codes on the
QUIC stream (Chapter 32, Section 32.8.3), and the sender reacts to each one.

Table 33.2 - Bob's answers to a piece stream, and what Carol does with them

| Answer | Wire code | Bob gives it when | Carol's reaction |
|---|---:|---|---|
| `Redundant` | 3 | he holds the shard, or he has finished with the object | never offers this shard to him again |
| `NotInterested` | 5 | he is not on the topic, or his application does not want the object | sends him nothing more of this object |
| `Refused` | 2 | wrong scheme or parameters, bad evidence, contradicting manifest, or no room | counts a failure |
| `Closing` | 20 | two streams hold this number already, this stream was too slow, or he has just completed | counts a failure |
| `Timeout` | 4 | the head did not arrive in time, or the body did not | counts a failure |

After a failure Carol sends nothing new to Bob for 5 ms. The pause doubles with each further failure, up to 500 ms.
`Refused` does not say why: a peer cannot tell "your evidence is bad" from "I am full".

Stopping a stream saves only the bytes that Carol has not sent yet. QUIC lets her send a part of the body before Bob
has reacted to the head. Those bytes still cross the link.

### 33.3.3 Three nodes

Alice is the origin. Carol and Bob are both members of the topic and connected to each other and to Alice. We follow
shard 3.

```mermaid
sequenceDiagram
    participant A as Alice<br/>(origin)
    participant C as Carol<br/>(relay)
    participant B as Bob<br/>(relay)
    A->>C: head of shard 3
    Note over C: evidence is good:<br/>object admitted,<br/>number 3 reserved
    C-->>A: datagram: receiving 3
    C-->>B: datagram: receiving 3
    A->>C: body of shard 3
    Note over C: proof is correct
    C-->>A: datagram: have 3
    C-->>B: datagram: have 3
    C->>B: shard 3, head and body
    A->>B: shard 9, head and body
    Note over B: after 16 shards<br/>from both of them
    B-->>A: datagram: ENOUGH
    B-->>C: datagram: ENOUGH
    Note over A,C: stop every stream<br/>of this object to Bob
```

Solid arrows are bytes on streams, dashed arrows are datagrams. Carol forwards shard 3 before she has any other shard:
she never waits for the whole object. Alice sends Bob a different shard, because her own order prefers one that she has
not sent yet. Bob stops both senders with one datagram each.

> **Design decision: one QUIC stream per piece, and every piece describes itself**
>
> - **The question.** How should pieces travel, and where does a receiver learn what they belong to?
> - **The options.** (a) All pieces as frames on one long-lived stream per peer, the way gossipsub sends messages. (b)
>   One stream that opens the object, with the parameters and all hashes, and one stream per piece (the design of
>   March to December 2026). (c) One stream per piece, with the manifest, the evidence and the proof in its head.
> - **The choice and the reason.** (c). A stream per piece lets the receiver cancel one piece after its head without
>   touching the others: "Ephemeral streams are cheap in QUIC" (the first specification). The step from (b) to (c)
>   followed 252 simulated runs. In cut-through mode the self-describing pieces met 393 of 414 deadlines, the older
>   form 384 of 414. All nine extra deadlines, and more than half of the saved bytes, came from one case: an object of
>   2 MiB whose origin has an uplink of 10 Mbit/s. The sum of all bytes was 22 % lower, but in the median case only
>   0.7 %. The report's verdict was to delete the older wire format.
> - **If we had chosen differently.** With (a), a lost packet delays all pieces behind it, and a piece that nobody
>   needs must still be read. With (b), a piece carries neither root nor proof, so its head is smaller. But a
>   piece that overtakes the opening message must be parked, and the hash list grows with the number of pieces. The
>   price of (c) is that the evidence travels with every piece, which matters for large signatures (Section 33.13). It
>   also ties the design to QUIC.
> - **Status.** Implemented in the Go reference code (23 December 2026).

## 33.4 The Reed-Solomon strategy, step by step

Reed-Solomon (RS) broadcast is scheme 2, the one that the authors propose for large objects. Its code is in
`broadcast/rs/`. We follow one object through it, and then ask what the relays decide.

### 33.4.1 Encoding

The code is systematic (Chapter 5): the first k shards are the object itself, cut into k equal pieces, and the other
n − k are **parity shards**, computed from them. Any k of the n shards rebuild the object. Chapter 23 showed the same
property for blob cells; `experiments/erasure-coding` (Part 1a) works a hand example over GF(17) in which three
survivors out of six give back the data and two survivors give nothing at all.

The number of shards is fixed for a topic, so the size of a shard grows with the object. It is the length of the
object divided by k and rounded up; above 256 shards it is also rounded up to a multiple of 64 bytes. Zeros fill the
space after the end of the object: usually a part of the last shard, for a very short object more than one shard.

```text
object      shard = object / 16    all 32 shards    one shard at 20 Mbit/s
  256 KiB        16,384 B             512 KiB              6.6 ms
    2 MiB       131,072 B               4 MiB             52.4 ms
   16 MiB     1,048,576 B              32 MiB            419.4 ms
```

Table 33.3 - The Reed-Solomon scheme: parameters and defaults (`broadcast/rs/rs.go`, 23 December 2026)

| Parameter | Value | Meaning |
|---|---|---|
| `DataShards` (k) | 16 | the object is cut into k equal shards |
| `ParityShards` (n − k) | 16 | parity shards; any k of the n decode |
| `ForwardMultiplier` | 4 | a relay sends one shard to at most 4 peers; the origin has no limit |
| `Hash` | SHA-256, or Keccak-256 | the hash of the Merkle tree; fixed per topic (Section 33.13) |
| largest n | 1,024 | hard limit in the code |
| largest n for the bitmaps | 64 | above it, nodes send no state reports |
| memory for coding | 128 MiB | an object that needs more is refused |

The choice of k is a trade. With few, large shards, proofs are short and the state of an object fits into 64 bits. But
a relay can forward nothing before it has one whole shard. The benchmarks of October used shards of 16 KiB instead: a
2 MiB object had k = 128 and n = 256, a shard took 6.6 ms, and the list of hashes had 256 entries.

One gap is important for client teams. The note "does not specify the parity construction, so an independent
implementation cannot yet reproduce a root from it". The code uses the Go library `klauspost/reedsolomon` v1.12.5. Up
to 256 shards, each byte position is a code word of its own: the values of a polynomial of degree below k at the
points 0 to n − 1, over GF(2⁸) with the field polynomial 0x11D (our reading of the library's source). This is the code
of `experiments/erasure-coding`. Above 256 shards the library uses another construction, named Leopard, over GF(2¹⁶).
A second implementation must produce the same parity bytes, or its roots differ. Issue #7 of the repository asks for
such a text; it is open.

### 33.4.2 The manifest, which replaced the preamble

After coding, Alice builds a Merkle tree (Chapter 3) with one leaf per shard. H is the hash of the topic.

```text
leaf i  = H(0x00 || i as 2 bytes || body of shard i)
padding = H(0x02 || i as 2 bytes)            only if n is no power of two
parent  = H(0x01 || left || right)
root    = the commitment in the manifest
```

The first byte keeps the three uses of the hash apart, so nobody can present an inner node as a leaf. The leaf
contains the shard number, so nobody can present shard 3 as shard 9. The proof for a shard is the list of the five
sibling hashes on the way up:

```text
shard 3 of 32:  sibling 1 is leaf 2
                sibling 2 covers leaves  0 to  1
                sibling 3 covers leaves  4 to  7
                sibling 4 covers leaves  8 to 15
                sibling 5 covers leaves 16 to 31
piece header:   2 bytes (number) + 5 x 32 bytes = 162 bytes
```

The manifest is then complete: object ID, root, scheme 2, length, k and n. It is small and equal for all pieces, so it
can travel with each of them.

The preamble of the first design did the same job in another way. It held a hash for each shard and one for the whole
object, 34 bytes per entry with the framing. For n = 256 that was 8,749 bytes, or seven packets, and no chunk was
useful before all of them had arrived. A receiver now gets more proof bytes in total, 16 × 162 = 2,592 instead of
about 1,100 for 32 hashes. In return no piece depends on another message.

One property did not change: Alice needs the whole object before she can send the first byte, because the root covers
all shards. This design cannot stream an object while it is still being built.

### 33.4.3 Verification

When a stream of shard i is accepted, Bob checks in this order:

1. The number is below n, and the piece header has exactly 162 bytes. Bob checks this before he reads the body.
2. The body has exactly the expected size, no byte more.
3. The hash of the body, combined with the five siblings, gives the root in the manifest.

Step 3 costs one hash over 128 KiB and five small ones. It needs the complete body, so a relay stores and forwards
*shards*, not objects. A shard that fails never enters the session. The engine reports the sender to the application,
because the sender has done something wrong: honest relays check a shard before they forward it. But the bad shard has
used 128 KiB of Bob's download and has held its number until the check failed.

### 33.4.4 Routing: bitmaps

Now the central problem of a mesh of independent senders. Bob has ten neighbours, and each of them chooses a shard for
him without knowing what the others chose. The Reed-Solomon note separates two kinds of duplicates. "A duplicate of a
shard already held is inexpensive, because the index travels in the stream head and the receiver stops the stream
before the body. The expensive duplicate is concurrent: two bodies for one index in flight together." Only Bob can see
the second kind, because only he knows what is on its way to him. So Bob steers.

**Reservations.** For every shard number, Bob lets one stream send its body. This stream has the **reservation**. A
second stream for the same number is kept as **standby**: Bob does not read it. A third one is stopped with `Closing`.

- If the active stream delivers a correct shard, the standby is stopped with `Redundant`.
- If the active stream fails, or its shard does not match the root, the standby becomes active.
- If the active stream is too slow, the standby takes its place. This rule is the **lease**.

**The lease.** While a standby waits, Bob checks every 300 ms how many bytes the active stream has delivered since the
last check. The least it must deliver is the share that would complete the shard within its time limit.

> **Example.** A shard of 131,072 bytes has a time limit of 10 s. The least progress per check is 131,072 × 0.3 / 10 =
> 3,933 bytes, rounded up. That is about 105 kbit/s. Mallory sends 1 byte every 200 ms, the attacker of the project's
> own tests. She delivers one or two bytes in 300 ms and loses the reservation at the next check. If the object must be
> done within 4 s, the least progress is 9,831 bytes, about 262 kbit/s.

```mermaid
sequenceDiagram
    participant M as Mallory
    participant B as Bob
    participant C as Carol
    M->>B: head of shard 3
    Note over B: number 3 reserved<br/>for Mallory
    M->>B: 1 byte every 200 ms
    C->>B: head of shard 3
    Note over B: Carol's stream<br/>is the standby
    Note over B: check: too few bytes<br/>from Mallory
    B-->>M: stop: Closing
    Note over B: number 3 reserved<br/>for Carol
    C->>B: body of shard 3
    Note over B: proof is correct
```

The solid arrows are bytes on streams, the dashed one is a stop code. Without Carol nothing would happen to Mallory:
the lease works only when a standby exists. A lone slow sender keeps its number until the time limit, 10 s or the end
of the object's time.

"Standby" does not mean that no bytes arrive. Bob's program does not read the stream, but his QUIC library accepts
data up to the stream's receive window. It starts at 512 KiB, the library's default, and a shard of 128 KiB fits into
it. So a standby can cost a full shard of download. This is our reading of the code; the notes do not discuss it.

**The two bitmaps.** Bob tells his neighbours what he knows. His report has two bitmaps of 64 bits: **`have`**, the
shards he has verified, and **`receiving`**, the numbers that are reserved now. (The code calls the second one
`busy`.) Bit i stands for shard i, and the lowest byte comes first. Suppose Bob has shards 0, 3 and 9 and is receiving
4 and 17:

```text
01                        broadcast protocol                    1
04                        kind 4: state report                  1
06 "blocks"               topic                                 7
<32 bytes>                object ID                            32
05 00 00 00 00 00 00 00   epoch 5                               8
0c 00 00 00 00 00 00 00   sequence number 12                    8
09 02 00 00 00 00 00 00   have: 0, 3, 9                         8
10 00 02 00 00 00 00 00   receiving: 4, 17                      8
                                                     total     73
```

The report is one datagram, and it goes to every member of the topic. It always contains the full state, so a lost
datagram does no lasting harm: the next one repeats everything. The epoch is a counter that rises with each new
session of the node; it has nothing to do with the epochs of consensus. Together with the sequence number it lets a
receiver ignore a report that is older than the last one. Both counters start at 1, and a report with a 0 in one of
them is invalid. A report is also ignored if it sets a bit at n or above, or marks one shard in both bitmaps.

Bob sends a report when a reservation begins or ends. The note says "each time". The code is more careful: it waits
8 ms per peer and sends only the newest report of each object.

A sender uses the two bitmaps in different ways. A shard in `have` is never sent, and a transfer of it that is under
way is stopped. A shard in `receiving` is only put last: the sender takes it when nothing else is left. The reason is
that a reservation can fail. `receiving` is therefore forgotten after 350 ms, a little more than one lease.

> **Example.** What do the reports cost? Bob needs 16 shards, so without failures he opens and closes 16
> reservations: at most 32 reports. With 10 members that is 32 × 73 × 10 = 23,360 bytes, 1.1 % of a 2 MiB object. With
> 100 members it is 233,600 bytes, 11 %. The grouping within 8 ms lowers these numbers. This is our arithmetic; the
> project's simulations used about 10 connections per node or fewer, not 100.

> **Design decision: the receiver steers, with reservations and two bitmaps**
>
> - **The question.** How do independent senders avoid giving one receiver the same shard?
> - **The options.** (a) Senders guess: each marks a shard as delivered when its own sending succeeds. (b) Receivers
>   report what they hold, but only after they hold a share of the shards, to save messages (October 2026: 50 %). (c)
>   Receivers report what they hold and what they are receiving, from the first shard, and accept one stream per
>   number. (d) Nobody pushes; the receiver asks for each shard.
> - **The choice and the reason.** (c), since 7 December. "Only the receiver knows what it holds and what is already
>   in flight to it, so the receiver arbitrates, at the cost of per-index state, a lease timer, and one datagram to
>   every topic member per reservation change." In the project's 500-node simulation it lowered the 99th percentile
>   from 2,407 to 2,110 ms and the bytes by 20 %, compared with the same code without steering.
> - **If we had chosen differently.** (b) hardly worked with a rate-1/2 code: half of the 32 shards are 16, and a node
>   with 16 shards is finished. So it sent its first bitmap when it no longer needed one. Our simulation of that rule
>   (Section 33.8.2) confirms it: with bitmaps from the start, the 2 MB median fell from 1.59 to 1.50 s and the waste
>   from 1.89 to 1.63 copies per node. (d) avoids almost all duplicates but adds a round trip before every shard;
>   Waggle's bindings and SEACAST mix it with a small push (Chapters 34 and 35).
> - **Status.** Implemented in the Go reference code (23 December 2026); tested in simulation only.

### 33.4.5 Dispatch: what a relay sends to whom

Carol serves each member with its own loop, which can have up to 8 piece streams open at once. When a slot for Bob is
free, four choices follow.

1. **The topic.** The topic with the highest priority that has something for Bob. Topics of equal priority take turns.
2. **The object.** Any object of the topic that Bob has not finished. The code has no rule for the order here.
3. **The shard.** The rules below.
4. **The place on the link.** The stream gets the urgency of its topic and is not incremental, so the shards of one
   connection leave one after the other (Chapter 32, Section 32.4.3).

The rules for the shard are the heart of the scheme. A relay cannot make new shards, so its only means against the
last chunk problem is the choice among those that it has.

```mermaid
flowchart TD
    S["shards that Carol holds"] --> F1["remove: Bob has it, or<br/>it is on its way to him"]
    F1 --> F2["remove: Carol sent it<br/>to 4 peers already<br/>(an origin skips this)"]
    F2 --> P1["first: not in Bob's<br/>'receiving' bitmap"]
    P1 --> P2["then: the shard that<br/>Carol sent least often"]
    P2 --> P3["then: a random order,<br/>different for each peer"]
    P3 --> N["send this shard to Bob"]
```

The upper steps remove shards, the lower ones order what is left. "Bob has it" is true if his bitmap says so, if he
sent the shard to Carol, if he answered `Redundant`, or if Carol has finished sending it to him (see "Two repairs"
below). The number of sendings of a shard is its **allocation count**. It rises when a sending starts and falls again
if the sending does not succeed.

> **Example.** Carol, a relay, holds shards 0, 3 and 7. She has sent shard 0 once, the others never. She serves two
> members, Bob and Dave. Bob's report says: have nothing, receiving 7. For Bob, 7 goes last, and shard 3 has a lower
> count than shard 0, so he gets shard 3. Its count is now 1. Dave's report says: have 3, receiving nothing. Shard 3
> is out, and shard 7 has count 0, so Dave gets shard 7.

The random order is computed from three values: a secret random number that the node draws for each object, the peer,
and the shard number. Two relays with the same shards therefore usually start with different ones, and one relay offers
different shards to different peers. The code of
October had the first half of this idea: an **emit planner** kept the shards in a heap, least-sent first, with one
random order per relay for all its peers.

**What the limits mean in bytes.** A relay stops accepting shards at 16, and it sends each to at most 4 peers. So it
uploads at most 16 × 4 = 64 shards, four times the object: 8 MiB for a 2 MiB object. In the project's simulation 99 %
of the relays uploaded no more than 8.2 to 8.4 MiB. That is the bound plus, as we read it, packet overhead and stopped
transfers. An origin has no bound of its own. It stops when its peers say `ENOUGH`; in the same runs it uploaded
9 MiB.

**Two repairs.** If a sending has finished but Bob's `have` does not show the shard after 1 s, Carol offers it once
more. And if Bob restarts his session, the higher epoch in his report tells Carol to forget what she believed about
him.

**A difference between note and code.** The framework note says that the urgency of a consensus span takes precedence
over the topic's priority. A span is a phase of a slot with a deadline, an urgency and a byte budget (Chapter 32,
Section 32.10). In the code this holds only for objects that the node publishes itself. A relayed shard always travels
with the priority of its topic and is not counted in any budget.

### 33.4.6 Decoding

With the 16th different shard, Bob's node acts in this order:

1. It stops all other incoming streams of the object with `Closing`.
2. It sends `ENOUGH` to every member.
3. In the background it rebuilds the object. If all 16 data shards are there, it only joins them. Otherwise it first
   computes the missing data shards. Then it cuts the result to the length in the manifest.
4. It hands the object to the application, which answers accept, reject or ignore.

Two things do *not* happen, and both have consequences.

**Nobody checks the rebuilt object against the commitment.** The first design compared the SHA-256 hash of the result
with a hash in the preamble. The present code does not compute the parity again, and it does not compute the root
again. If the origin made its shards correctly, this is no loss, because each shard was checked. Section 33.5 shows
what a dishonest origin can do with it. (The whole-object scheme has no such gap: its one piece is checked against the
hash of the object.)

**A finished relay does not become a second origin.** Bob could now compute all 32 shards. The code does not. It goes
on serving the 16 shards that it received.

### 33.4.7 Why relays that cannot recode still hurt

Steering removes duplicates, but it does not create new shards. A small experiment shows why that matters.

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
the order in which relays forward.

The authors have a proposal that would soften it without RLNC: **two-dimensional Reed-Solomon**. The object becomes a
matrix, and the code extends each row and each column on its own. A relay that holds enough cells of one row can
compute the rest of that row and send cells that it never received, long before it can decode the object. The price is
smaller cells with more proof bytes, and a wait for a full row or column. The note is marked `proposal`, and nothing is
implemented. It names its own end: the idea is dropped if it does not improve the 99th percentile or the bytes by at
least 10 % over the steered code in 500-node simulations. If such a matrix spans several blobs, a further problem
appears: a parity shard across blobs has no commitment to verify against.

## 33.5 Checking a chunk before forwarding it

Gossipsub validates a whole message before it forwards it: a block carries its proposer's signature, and a node that
forwards an invalid block is penalised by its peers' scores (Chapter 20). A cut-through relay forwards a shard long
before it has the object, so it can check only the shard. If it cannot, Mallory can inject garbage that honest relays
copy across the network. So the question for every coded design is: **what lets a relay check one chunk alone, and who
vouches for it?**

The question has two halves. The Merkle proof answers the first: this shard belongs to this root. It says nothing
about the second: is this the right root? Anyone can compute a root over 32 garbage shards.

### 33.5.1 The evidence, and who checks it

ethp2p gives the second half to the application. Here is every step, with the party that takes it.

1. **Alice's application** publishes the object and gives the engine a function `Attest`.
2. **Alice's engine** makes the shards and the root, and calls `Attest` with the finished manifest. The application
   returns the evidence, for example its signature over the manifest's fields.
3. **Alice's engine** puts this evidence into the head of every shard.
4. **Bob's engine** receives the first head of an unknown object. It calls his application's function `Admit` with the
   sender, the object ID, the length, the root, the parameters and the evidence.
5. **Bob's application** checks the signature. It answers with the time until which the object is worth serving, or
   with an error.
6. **Bob's engine** checks the Merkle proof of each shard against the admitted root. Then it forwards the shard with
   its own stored copy of the evidence.

```mermaid
flowchart TD
    K["signer's key,<br/>known to all"]
    E["evidence:<br/>signature over<br/>ID, root, length"]
    R["Merkle root"]
    S["shard"]
    O["object is valid<br/>for Ethereum"]
    K -- "Admit: once<br/>per object" --> E
    E -- "names" --> R
    R -- "Verify: once<br/>per shard" --> S
    S -- "application:<br/>after decoding" --> O
```

Each arrow with a frequency is a check that somebody makes. The first two checks happen before a shard is forwarded,
the last one long after.

The engine asks `Admit` only once per object. The evidence in the heads of later shards is not looked at; only their
manifest must be the same as the first one. This saves signature checks, but it makes one demand on the application.
The evidence must bind all fields that the engine then holds fixed: object ID, root, length and parameters.

> **Example.** Suppose the signature covers only the object ID. Mallory takes a genuine signature from a shard of
> Alice, builds 32 garbage shards with a root of her own, and sends them to Bob first. `Admit` accepts, because the
> signature is genuine. Now Mallory's root is the stored one. When Carol offers an honest shard, its root contradicts
> the stored one, so Bob refuses it and reports *Carol*. If 16 of Mallory's shards arrive, Bob decodes garbage. His
> application rejects it, and he then refuses Alice's object as well for at least 30 s, because it has the same ID
> (Section 33.7.2). (Our analysis of the code.)

ethp2p does not define any evidence, and no Ethereum rule for it exists. In the project's simulator the field is empty
and `Admit` accepts everything. So none of the published numbers includes the cost of a signature check.

### 33.5.2 The execution payload, and EIP-8411

The first intended use is the execution payload after ePBS (Chapter 16). There the builder signs a bid, and every node
has the bid before the payload is revealed. A note with the status `proposal` describes the evidence: a compact signed
bid that binds slot, object ID, Merkle root and object length. A relay checks the signature and compares the root. The
admission would end at the attestation deadline of the slot, so late shards die by themselves.

Today's bid does not contain such a root. The note is strict about it: "a header-only signature lets an attacker forge
arbitrary shards under unauthenticated roots and amplify junk across the mesh". So it adds a condition for giving up:
"do not enable immediate shard forwarding if builder bids commit only to an execution header without binding the RS
Merkle root". Whether the root goes into the bid itself or into a second signed message is one of its open questions.

EIP-8411 (Section 33.10) uses the same pattern inside gossipsub. There the bid carries `payload_chunks_root`, the root
of a Merkle tree over the SHA-256 hashes of 64 chunks, and every chunk carries a proof of depth 6. The EIP rejected KZG
commitments because they "place proof generation on the builder's critical path". A client developer added that with
the bid in hand, checking a chunk is "better than today cause you need to check a Merkle root instead of a signature".

> **Example.** What does authentication cost per chunk?
>
> ```text
> EIP-8411:  n = 64   depth 6   6 x 32     = 192 B per chunk
> ethp2p:    n = 32   depth 5   5 x 32 + 2 = 162 B per shard (0.12 %)
>            evidence: one 96-byte signature in each head, 32 x 96 = 3,072 B
> ```
>
> EIP-8411 sends the signature once, with the bid. ethp2p repeats it in every head, because any shard may be the first
> one that a node sees.

### 33.5.3 What a dishonest origin can do

A dishonest *relay* can do little: a false shard is found at the first honest node. A dishonest *origin* signs what it
likes. Four cases:

1. **A garbage object, correctly coded.** Every relay forwards it, and every application rejects it after decoding.
   The network has carried the object once for nothing. The signature shows who did it.
2. **Two roots for one object ID.** Each node keeps the root that it saw first and refuses the other. The network
   splits into two parts, and at the border honest relays are reported for contradicting manifests. How admission
   should limit such double signing is an open question of the payload note.
3. **Too few shards.** With fewer than 16 different shards in the network, nobody can decode. This is the same as not
   publishing.
4. **Shards that do not fit together.** This case is the subtle one.

The parity shards must be computed from the data shards. If they are, the 32 shards form a **code word**. The Merkle
root proves that 32 particular shards were chosen, not that they form a code word. The note says so: "nothing checks
that the committed shards form a codeword. A faulty origin can commit shards that decode to different objects
depending on which `k` a node receives, and only the client's validation of the decoded object detects it."

> **Example.** Mallory is the origin. Her 16 data shards are a valid payload; her 16 parity shards are random bytes.
> She computes the root over all 32 and signs it. All proofs are correct. A node that receives exactly the 16 data
> shards gets the valid payload. A node with even one parity shard decodes garbage. Mallory chooses which shards she
> sends to whom, so she can try to steer who sees a valid payload. Two honest groups then disagree about it. For an
> execution payload these could be two parts of the committee that votes on its timeliness. (Our example.)

A remedy is known. After decoding, a node computes the 16 parity shards and the whole tree again and compares the root.
If the shards are no code word, *every* honest node then finds a mismatch, whichever 16 it received, and all reject
alike. The cost is one encoding and 32 hashes of a shard, after the shards have been forwarded. SEACAST does this
(Chapter 35, Section 35.6). ethp2p's code does not, and no note plans it.

### 33.5.4 Who is told about faults

ethp2p has no peer scores (Chapter 32, Section 32.11). The engine reports four kinds of fault to the application, with
the peer's identity, and applies no penalty itself: a bad offer (false evidence or a contradicting manifest), a bad
proof, malformed bytes, and an invalid object. For the last kind the code is stricter than the note. The note speaks
of "attributing faults to the responsible peers". The code names a peer only if a *single* peer supplied all shards;
otherwise it cannot know who is responsible, and reports nobody.

**RLNC has no root to check against.** A relay that recodes creates a combination that nobody has seen before, so no
hash computed in advance can match it. "A single malicious chunk with valid structure but garbage data corrupts the
generation's basis, detectable only at decode time", says ethp2p's own RLNC text of March 2026. This is a **pollution
attack**. It is worse than a bad shard, because an honest relay mixes the bad chunk into every combination that it
sends afterwards. The repair is a **homomorphic commitment**: a commitment, for example KZG or Pedersen, that lets
anyone check a linear combination of chunks against the commitments of the originals. A research post of February 2026
proposes linearly homomorphic signatures for the same purpose (ethresear.ch post 24072).

> **Design decision: how to authenticate a chunk**
>
> - **The question.** What lets a relay verify a single chunk before forwarding it?
> - **The options.** (a) A list with the hash of every chunk, sent first (ethp2p until December 2026). (b) A signature
>   of the publisher on every chunk. (c) A Merkle root that is signed once, with a proof in every chunk. (d)
>   Homomorphic commitments or signatures, needed only if relays recode.
> - **The choice and the reason.** (c), since the rewrite. Every chunk can be checked alone, in any order, with a few
>   hashes, and one signature covers the object. EIP-8411 made the same choice. Who signs, and what exactly, is left
>   to the application.
> - **If we had chosen differently.** (a) binds nothing to a publisher and makes all chunks wait for the list. (b) was
>   the plan for payloads in August 2026: it allows the publisher to send before it has the whole object, but it costs
>   a signature and a verification per chunk, and with post-quantum signatures far more (Section 33.13). (c) needs the
>   full object first. (d) is the only option for RLNC; its known forms cost time on the critical path and are not
>   safe against a quantum computer.
> - **Status.** The proof and the evidence field are implemented in ethp2p; evidence for execution payloads is
>   Proposed. EIP-8411 is Specified (Draft EIP) and was declined for Hegotá on 10 December 2026. (d) is an Idea.

## 33.6 The RLNC strategy, step by step

Random linear network coding repairs the weakness of Section 33.4.7: relays *can* make new chunks. ethp2p no longer
contains it. Until December 2026 the repository had a specification, `specs/004-ec-broadcast-rlnc.md`, whose first
lines set its status: "RLNC is specified and implemented here for comparative benchmarking only. It is
patent-encumbered and not a candidate for deployment." The implementation was private. The rewrite removed the text as
well. What is left is a decision. The README says that the project "ships only patent-unencumbered schemes", and the
index of the notes says "RLNC rejected under CROPS". CROPS is the authors' list of principles: censorship and capture
resistance, open source, privacy and security.

We describe the technique because it is the measure for every code without recoding, and because RLNC proposals for
Ethereum keep returning. The numbers are those of ethp2p's design of March 2026.

### 33.6.1 Chunks as mixtures

Think of the message as k vectors D₁, ..., D_k (the basis chunks). A coded chunk is a coefficient vector c = (c₁, ...,
c_k) of field elements together with the data c₁·D₁ + ... + c_k·D_k. A node that holds k chunks whose coefficient
vectors are linearly independent can solve the linear system and get back D₁, ..., D_k. The number of independent
chunks a node holds is its **rank**; at full rank, it can decode. A chunk is innovative (Chapter 5) for a receiver if
it raises the receiver's rank.

ethp2p's field was the scalar field of **Ristretto255**, a prime-order group built on Curve25519: 253-bit elements
stored as 32 bytes. Payload bytes are packed in groups of 31 so that every value is a valid scalar, which "makes chunk
data ~3% larger than the raw payload". With a large field, random combinations are innovative almost always. The same
field would also fit a Pedersen commitment over the same group, the natural route to the homomorphic authentication of
Section 33.5. The specification did not state this reason; it is our reading.

### 33.6.2 Generations

Large messages are cut into **generations**, each coded separately, so that coefficient vectors and decoding stay
small. ethp2p's defaults were chunks of 16,384 bytes and 8 chunks per generation.

> **Example.** A 2 MiB payload with these values: 2,097,152 / 16,384 = 128 basis chunks, in 128 / 8 = 16 generations of
> 8. Every chunk carries its generation index and a coefficient vector of 8 scalars, 8 × 32 = 256 bytes, which is 1.6 %
> of a 16 KiB chunk. With the 3 % packing overhead, an RLNC chunk carries about 5 % more bytes than an RS shard of the
> same payload.

### 33.6.3 The origin, the relays and the receivers

1. **Origin.** It first sends the basis chunks themselves, each with a coefficient vector that has one 1 and seven 0s.
   Then it sends random combinations, and gives each peer a chunk of the generation of which that peer has received the
   fewest.
2. **Relays always recode.** For each peer, a relay picks a generation in the same way and sends a fresh random
   combination of everything it holds in it. It never forwards a chunk unchanged.
3. **Reports.** A node reports pairs of (generation, rank). Unlike an RS bitmap, this tells only how much a node
   holds, not which pieces, because any fresh combination is almost surely innovative while the receiver is below full
   rank.
4. **Two limits.** Each accepted chunk allows four sendings in its generation. This limit ends when the relay has
   decoded the whole message. And a relay sends a peer no more chunks of a generation than its own rank, counting the
   chunks it received from that peer. Beyond that, a combination would lie in what both already know.
5. **Decoding.** A node reduces each arriving chunk against those it has. A chunk that reduces to zero is not
   innovative and is dropped. At full rank the node solves the rest.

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
> everything the sender knows, which is what the limits and the reports try to prevent. Our gossip simulation found no
> visible difference between fields of 65,521 and 251 elements: "Field size is not why RLNC wins; recoding is."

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
>   (March 2026), and confirmed by the rewrite.
> - **The options.** (a) Reed-Solomon: systematic, each shard has a fixed content and can be hashed, relays forward
>   shards unchanged. (b) RLNC: relays recode, so every chunk is almost surely innovative. (c) Reed-Solomon in two
>   dimensions, where relays can repair a row or a column.
> - **The choice and the reason.** (a). RS "sits comfortably in the public domain", Ethereum already uses it for blobs,
>   and a shard can be checked with hashes. RLNC "avoids the collision, since every coded piece is useful, but policy
>   excludes it as patent encumbered". The project's early summary in one line: "RS has per-chunk authentication; RLNC
>   has relay diversity."
> - **If we had chosen differently.** RLNC would remove the last chunk problem inside the network: in our simulation
>   RS needs 15-35 % more time than RLNC to reach 95 % of nodes (Section 33.8), and with silent relays or thin
>   connectivity the gap grows (Section 33.4.7). It would also cost about 5 % more bytes per chunk, more work for
>   decoding, a homomorphic commitment that is not safe against a quantum computer, and a legal risk that the authors
>   do not accept for a public protocol. (c) avoids the patents but has more proof bytes and is untested.
> - **Status.** (a) implemented in the Go reference code; (b) Abandoned in ethp2p; (c) Proposed (23 December 2026).

## 33.7 Knowing when to stop

Coding solves "which pieces do I need?". It creates a new question: when does everybody stop sending? When Bob
completes, his neighbours still have shards for him in their queues and on the line. They go on until they learn that
he is done. In our simulation (Section 33.8.2), 31-34 % of the wasted bytes for a 2 MB object, and 60-97 % for small
objects, are chunks that arrived *after* the receiver was complete. (Our model cannot stop a chunk that has started,
so it overstates this waste for ethp2p.)

### 33.7.1 Five ways to stop, from early to late

1. **The reports.** A shard in Bob's `have` is not sent, and a transfer of it that has started is stopped.
2. **The head.** Bob stops a stream for a shard that he already holds when he has read its head, with `Redundant`.
3. **The reservation.** A second stream for the same number waits, a third is stopped.
4. **`ENOUGH`.** With 16 shards Bob sends every member one datagram: "I need nothing more of this object".
5. **The clock.** Every object has an end time. After it, all state and all transfers of the object are gone.

`ENOUGH` has 41 bytes on topic `blocks`:

```text
01               broadcast protocol          1
03               kind 3: ENOUGH              1
06 "blocks"      topic                       7
<32 bytes>       object ID                  32
```

A sender that receives it stops all its streams of this object to Bob and offers him no more. The datagram can be
lost, and nothing depends on it: the next shard that somebody offers to Bob is stopped with `Redundant`, and he sends
`ENOUGH` again, at most once per 100 ms and peer. It can also come before the peer knows the object at all. The peer
then remembers it for 2 minutes, for at most 1,024 objects.

`ENOUGH` ends the flow *to* Bob, not *from* him. In cut-through mode, he goes on serving his 16 shards to members that
still lack them.

### 33.7.2 How long an object lives

An object is worth sending only for a part of a slot. Each session therefore has an end time, the **serve window**.
The application can set it when it publishes or admits the object. Without a value, the publisher uses the deadline of
its span, or 30 s if it has no span; a relay always uses 30 s. When the window ends, the node resets its transfers with
`Closing` and drops the shards.

The application can end a session earlier: it **retires** the object. The node then keeps only a mark with the object
ID, for at least 30 s, and answers every late shard with `Redundant` and `ENOUGH`. Without the mark, the next late
shard would look like a new object and open a new session. A topic keeps at most 4,096 marks. The answers *Reject* and
*Ignore* leave the same mark. So after a rejected object the node refuses every object with that ID until the mark
ends, also an honest one.

This is ethp2p's answer to the leak of old traffic into the next slot, which its authors criticise in gossipsub
(Chapter 32, Section 32.2).

### 33.7.3 Limits, and what is left for an attacker

A node must not store or read without bound for strangers. The defaults:

- an object has at most 16 MiB, a head at most 32 KiB, and the evidence at most 16 KiB;
- per topic, at most 32 objects and 64 MiB wait to be completed or to be fetched by the application, and at most 256
  objects are active;
- one member can have at most 4 objects open for which no shard has been verified yet, with together at most half of
  the 64 MiB; a peer that has not subscribed can have one;
- one peer has at most 16 piece streams handled at once, and is sent at most 8 at once;
- a head must arrive within 5 s, a body within 10 s.

What does not fit is refused with `Refused`.

> **Example.** Can Mallory keep Bob from getting shards? She sends the heads of 16 different shards and then just
> enough bytes to satisfy the lease, about 105 kbit/s for each: 1.7 Mbit/s together. She holds 16 of the 32 numbers for
> up to 10 s. The other 16 are enough for Bob, but only if his honest neighbours can offer all of them. With two
> connections she can hold all 32 numbers. An honest stream then waits as standby and gets its chance only when hers
> falls behind the least pace, or when her shard turns out to be false. This is our analysis of the code. The project's
> test attacker sends 1 byte per 200 ms, which the lease catches, so this slower attack has not been tested.

> **Design decision: say "enough" with a datagram, before decoding**
>
> - **The question.** How and when should a node tell its peers to stop sending?
> - **The options.** (a) No message: stop each unwanted stream after its head. (b) A reset of a session stream with a
>   code of its own (`Reconstructed`, until December 2026). (c) One datagram to every member. For each: at the moment
>   when enough shards are there, or after decoding.
> - **The choice and the reason.** (c), as soon as enough shards are there. Session streams no longer exist, and a
>   datagram does not wait behind data on a stream. The project compared (c) with (a) in the same simulated networks:
>   the wasted bytes fell by 11.4 % in cut-through mode and by 57.5 % after validation. Sending it before decoding saves
>   the decoding time.
> - **If we had chosen differently.** With (a), every peer opens one more stream before it learns the news. A message
>   after decoding would let the shards of that time arrive for nothing. The price of the early message is that there
>   is no way back. If the shards do not decode, or decode to garbage, Bob has told everybody to stop and loses the
>   object. It must then come by another way, for example a request (Chapter 22).
> - **Status.** Implemented in the Go reference code (23 December 2026).

## 33.8 What the simulations say

No coded broadcast runs on Ethereum mainnet or on a public testnet, so every number about its performance comes from
a simulator. This section puts the project's published results next to the small simulator of this book, and says
where they agree and where they do not.

### 33.8.1 The project's simulations

ethp2p's `sim/` directory has two drivers. **Shadow** is a discrete-event network simulator that runs every node as a
separate real process with simulated network traffic. **simnet** runs all nodes inside one Go process on a virtual
clock. In both, the nodes speak real QUIC.

**The main run.** 500 nodes run in Shadow, each with about 10 connections. 5 % of them are "supernodes" with
1,024 Mbit/s; the others have 50 Mbit/s in both directions. The origin has 50 Mbit/s up and 100 Mbit/s down. It
publishes two objects of 2 MiB, one 15 s after the other. Three programs are compared:

- **RS baseline**: 16 + 16 shards, cut-through, at most 4 sendings per shard, and, as we read the note, no
  reservations and no state reports;
- **RS steered**: the design of this chapter;
- **gossipsub**: go-libp2p's library with whole messages, D = 8 (bounds 6 and 12), heartbeat 700 ms.

Table 33.4 - ethp2p's published results: 500 nodes, 2 MiB, Shadow (note `07-benchmarks/01`, December 2026; first
object / second object)

| Measure | RS baseline | RS steered | gossipsub |
|---|---:|---:|---:|
| Nodes that received the object | 499 of 499 / same | 499 of 499 / same | 499 of 499 / same |
| Median time | 1,863 / 1,896 ms | 1,649 / 1,660 ms | 8,533 / 8,535 ms |
| 99th percentile | 2,407 / 2,470 ms | 2,110 / 2,072 ms | 10,698 / 10,806 ms |
| All bytes sent, in object sizes | 1,818 / 1,782 | 1,447 / 1,429 | 3,079 / 1,533 |
| The same per receiving node (÷ 499, ours) | 3.6 / 3.6 | 2.9 / 2.9 | 6.2 / 3.1 |
| Upload of the origin | 9.1 / 9.7 MiB | 9.0 / 8.8 MiB | 20.5 / 20.5 MiB |
| Upload of a relay, 99th percentile | 9.2 / 9.1 MiB | 8.2 / 8.4 MiB | 18.6 / 18.5 MiB |
| Complete shards received twice, median | 8 to 9 | 0 | - |

What does the table show?

- **Coded cut-through is about five times faster than whole messages** in this network (8,533 / 1,649 = 5.2). The
  comparison changes two things at once: pieces instead of whole messages, and coding. There is no run with plain
  chunks, so the table does not say how much of the gain is the code's.
- **Steering is worth about 12 % of the time and 20 % of the bytes.** It removes the shards that arrive complete a
  second time. It does not remove all waste: 2.9 object sizes per node is far above 1. The rest must be stopped
  transfers, retransmissions and overhead; the note does not split it.
- **The byte advantage over gossipsub is not stable.** On the first object gossipsub sent 2.1 times as much, on the
  second 1.07 times. The note does not explain the difference.

**The smaller runs.** They use simnet with 8 to 20 nodes and answer narrower questions. The first two items come from
prototypes that did not have the bitmaps and reservations of Section 33.4.4 yet. The steered code is faster in the same
kind of networks: for 2 MiB the note gives a 99th percentile of 2.1 s in the mesh of 20 nodes, and of 2.7 s in the
network with the slow origin.

- *Cut-through or after validation?* With 2 MiB and a deadline of 4 s, the after-validation mode reached between 0 and
  71 % of the nodes, depending on the network. Cut-through reached all of them in the three networks without loss, with
  99th percentiles of 1.4 to 3.0 s.
- *Coding or whole objects, after validation?* Both met 292 of 414 deadlines. At 64 KiB whole objects cost fewer bytes;
  at 256 KiB RS was 8 to 20 % faster at the 99th percentile in three of four networks. So the authors recommend whole
  objects up to 64 KiB and RS from 256 KiB.
- *Priorities.* With incremental streams, all 33 deliveries of one 2 MiB case missed the deadline; without, none did.
- *Loss.* With 2 % packet loss and two lost neighbours, objects of 64 and 256 KiB always arrived, but 2 MiB met its
  deadline in 6 of 27 cases. The authors suspect the congestion control of the QUIC library (Chapter 32, Section
  32.4.2).
- *Attackers.* In a mesh of 20 nodes, three sent slowly, sent false shards or sent false datagrams. In addition 0.5 %
  of the packets were lost, and one honest relay left. 256 KiB arrived in 45 of 45 cases, 2 MiB in 44 of 45, and no
  node ended with a corrupted object.

**What limits these results.** They come from the authors of the design. The main run has one topology and one random
seed. The baseline program cannot be selected any more: "No option in this tree selects the `RS baseline` arm, so the
comparison cannot be rerun here." The result files are not in the repository. Larger networks were not possible,
because Shadow ran out of memory above 500 nodes. No signature of an evidence field is checked, and only one object
travels at a time.

**The earlier published numbers.** Chapters 35 and 37 cite an older table, from pull request #27 of 16 October 2026. It
used the first design in a ring of nodes with degree 4. Gossipsub took 2.6 times as long at the median for three objects
of 100 KiB, and 4.2 times for one of 2 MiB. With 250 and 500 nodes, such a ring is up to 63 and 125 hops deep (our
arithmetic), so only the ratios carried information. The December run replaces it. A second claim of that time, that RS
comes "within ~10% of RLNC's p90 latency", was never published with data and is gone from the repository.

### 33.8.2 Our simulation

`experiments/gossip-sim` is a discrete-event simulator in one Python file, written for this book. It sends one
message through a random network and compares seven strategies, among them the gossipsub mesh with and without
`IDONTWANT`, and models of ethp2p's RS and RLNC strategies. The models follow the first design, as it was in October
2026: bitmaps only from 50 % of the shards, no reservations, and a `COMPLETE` signal in place of `ENOUGH`.

Table 33.5 - The model of `experiments/gossip-sim` (from its README)

| Item | Value |
|---|---|
| Nodes | 10,000 (`--quick`: 2,000); each dials 50 random peers, so about 100 peers per node |
| Delay | regions NA, EU, AS, OC; one-way 10-30 ms in a region, 40-80 ms to a neighbouring region, 120-200 ms otherwise |
| Bandwidth | home node 20 Mbit/s up, 100 down; data-centre node 1 Gbit/s; 50 % home nodes by default |
| Publisher | a random home node |
| Validation | 2 ms per hop below 50 kB, 20 ms at or above (whole messages); the same once after decoding (coded) |
| Mesh | D = 8 (bounds 6-12), heartbeat 0.7 s, IHAVE/IWANT lazy path; `IDONTWANT` above 1 kB |
| `rs-chunks` | k = 16 data + 16 parity, least-allocated-first with random tie-break, `ForwardMultiplier` 4, bitmaps from 50 %, COMPLETE signal |
| `rlnc` | one generation of k = 16, exact rank tracking over GF(65521), recoding, forward budget 4, the second limit of Section 33.6.3, rank reports |
| Coded links | one chunk in flight per peer (`--window 1`), peers served round-robin |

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

The setting of ours that is closest to ethp2p's runs, slow links almost everywhere, is the network with only home
nodes.

Table 33.6 - ethp2p's published ratios next to `experiments/gossip-sim` (ours: N = 2,000, 3 seeds)

| Object | ethp2p, gossipsub / RS at the median | gossip-sim, RS t50 / t99 | gossip-sim, mesh t50 / t99 | gossip-sim, mesh / RS at t50 |
|---|---|---|---|---|
| 2 MB, all nodes at home | 5.2× (2 MiB, 95 % of nodes at 50 Mbit/s) | 2.72 s / 3.02 s | 10.13 s / 15.40 s | 3.7× |
| 2 MB, half at home | no such run | 1.59 s / 1.89 s | 2.24 s / 2.58 s | 1.4× |
| 100 kB, all nodes at home | 2.6× (first design, 3 × 100 KiB, ring) | 0.68 s / 0.95 s | 0.84 s / 1.17 s | 1.24× |

1. **Large objects on slow links: both find a factor of several.** 5.2 and 3.7 are of the same size, although the two
   simulators share nothing: theirs runs real QUIC with loss recovery and 10 connections per node, ours has idealised
   links and about 100 peers per node. The agreement depends on the slow links. With half of our nodes in data centres
   the ratio falls to 1.4, and with no home nodes the mesh is faster.
2. **Copies: RS agrees, gossipsub does not.** Our RS model uploads 2.4 to 2.9 object sizes per node, theirs sends 2.9.
   Our plain mesh uploads 9.6 to 11.2, their gossipsub sends 6.2 and 3.1. Our mesh never stops a copy; with
   `IDONTWANT` it is at 4.3 to 4.9.
3. **Medium objects: no present comparison.** The old ring gave 2.6 for 100 KiB, our network 1.24. In a deep ring every
   hop adds a full transfer for gossipsub, while pieces flow through; with 3 to 4 hops that advantage is small. The
   December notes have a run with 256 KiB, but none for gossipsub at that size.
4. **RS against RLNC: only our model is left.** It finds RS slower at t95 by 15 % at 2 MB (1.826 s against 1.583 s) and
   27 % at 100 kB (0.769 s against 0.607 s) with half the nodes at home, and by 35 % at 2 MB with all nodes at home
   (2.932 s against 2.178 s). Our RS relays follow the October rule and send no useful bitmap. With bitmaps from the
   start, the t95 at 2 MB was 1.73 s, within 10 % of RLNC (one run with 3 seeds, `results/try-next.log`). We have not
   modelled the reservations of December.

A third source points in the same direction for segmentation in general. The EIP-8411 authors cross-checked their
gossipsub-based segmented design under Shadow (ethresear.ch post 26070, September 2026). For 500 nodes and a 1 MiB
payload from a home builder, whole-message gossip had medians of 4.9 s on their own harness and 3.2 s under Shadow,
both over their 3 s budget; their recommended segmented variant improved on these by 6.5× and 4.1×. Their own
conclusion: "Segmentation's advantage survives these cross-checks; the exact speedup and ranking of alternatives
depend on the network model."

A fourth source puts ethp2p's coded broadcast, SEACAST and gossipsub into one simulator. SEACAST's research harness
(Chapter 35) ran ethp2p's Reed-Solomon engine of October 2026, called ECBroadcast there, through an adapter at the
settings of one of ethp2p's own benchmark files. It had 500 nodes with 16 connections each and a payload of 1 MiB.
With every node at home, 99 % of the nodes held enough chunks after 0.97 s with ECBroadcast, 0.64 s with SEACAST and
4.5 s with gossipsub, and each node received 3.7, 1.3 and 4.2 MiB. The caveats are large. ECBroadcast was not tuned
and ran at more connections than in its own benchmarks, and coding cost no time. Above all, the engine has been
replaced since. We found no run of the December code in this harness. Chapter 35 (Section 35.10) gives the full table
and every caveat.

> **Common mistake.** Quoting simulated broadcast times as if they were mainnet times. "RS delivers 2 MiB in 1.65 s" and
> "RLNC delivers 2 MB in 1.7 s" are both true outputs of two different models, and neither is a prediction for
> Ethereum. None of the runs has competing traffic, signature checks or real peer selection. What survives across
> models is narrower: for large objects on slow links, forwarding in pieces beats whole-message gossip by a factor of
> several, and sends fewer bytes. The size of the factor depends on the model.

## 33.9 Where coded broadcast helps, and where it does not

The simulations agree on a pattern, and the arithmetic explains it. The gain of coded broadcast comes from two
sources. **Pipelining** saves (hops − 1) × (message transfer time), so it grows with message size and hop count and
falls with bandwidth. **Useful bytes** save the duplicates a mesh pushes, so the gain grows with message size and
with how scarce upload bandwidth is. Its cost has three parts: a fixed number of streams, heads and checks per object;
control messages to all neighbours; and the pieces that arrive after completion.

Table 33.7 - Where coded broadcast helps, from the simulations and arithmetic of this chapter

| Situation | Effect of coding | Evidence |
|---|---|---|
| 2 MB from home nodes, mixed network | faster at N = 2,000 (t99 1.6-1.9 s vs 2.5 s); at N = 10,000 only the tail is shorter; about 30 % of the uploaded bytes in both | gossip-sim, table 1 and N = 10,000 run |
| 2 MB, all nodes on slow links | several times faster | gossip-sim 5.5-7.3× to reach everyone; ethp2p 5.2× at the median |
| 2 MB, all data-centre nodes | mesh is as fast or faster | gossip-sim, home sweep (0.78 s vs 0.87-1.11 s) |
| 2 MB from a data-centre publisher | most of the median gain disappears; the mesh tail remains | gossip-sim "what to try next": mesh t50 2.24 → 0.68 s |
| 64 to 100 kB | close to whole messages; depends on the model | gossip-sim 1.24×; ethp2p recommends whole objects up to 64 KiB |
| 1-3 kB (a single vote, a post-quantum signature) | slower: 0.70-0.90 s vs 0.31 s to reach everyone | gossip-sim, 1 kB rows |

**Small messages.** A single attestation is about 190 bytes today. A post-quantum vote with a leanXMSS signature is
2,408 bytes: 144 bytes of data and a signature of 2,264 bytes (Chapter 28; the scheme is under audit, so the size is
not final). Cutting such a vote into 16 shards of about 150 bytes makes no sense: the head of each piece would be
larger than its data. A 2.4 kB message leaves a 20 Mbit/s uplink in 2,408 × 8 / 20,000,000 = 0.96 ms, so there is
nothing to pipeline. ethp2p would send a vote whole, as scheme 1. The problem of small messages is a different one:
their *number* and the overhead per message. Fewer voters are one answer: PQ Orbit has 256 votes per slot, not tens of
thousands (Chapter 31, Section 31.6).

**Large post-quantum objects** are another matter. Aggregate signature proofs of a few hundred kilobytes (Chapter 27)
sit at the lower edge of the range where coding begins to pay. In our model the break-even lies near 100 kB for a
mixed network, and coding already wins at 100 kB when all links are slow (median 0.68 s for RS against 0.84 s). The
largest block of PQ Orbit, with 2.3 MB of signatures, lies far inside that range (Section 33.13).

**Who benefits.** The gain is largest for the home node, as publisher and as relay. A builder in a data centre
publishing to a network of data-centre nodes gains little. Since ePBS moves payload publication to builders, most of
whom run in data centres, the open question for execution payloads is how many slow relays sit on the paths to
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
already runs on mainnet.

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
The consensus specification defines it for Fulu and Gloas without a fork, and client teams turned it on by default
during 2026. Lighthouse reported on the P2P call of 21 October 2026 that it had done so on mainnet that week (from the
call summary, which is generated with machine help).

**Fast payload broadcast, EIP-8411** (Draft, created 5 September 2026; authors include the ethp2p lead). It would
replace the Gloas topic `execution_payload` with `execution_payload_chunks`. The serialised payload envelope is cut
into 64 chunks of at most 163,840 bytes, which gives the 10 MiB of `MAX_PAYLOAD_SIZE`. The bid commits to them, each
chunk carries a depth-6 Merkle proof (Section 33.5.2), and a chunk that passes the check "MUST be forwarded
immediately, without waiting for the remaining chunks or for the beacon block". This is **segmentation** without
coding: a receiver needs all 64 chunks. The EIP keeps coding for later: "it may mitigate 'coupon collector' problems".
The number 64 was chosen "for forward compatibility in case we decide to extend protocol erasure coding via `c-kzg`,
which segments data into 64 chunks and extends them to 128".

EIP-8411 was a candidate for Hegotá from 29 October 2026 and was declined on 10 December, when its champion withdrew it
(ACDC #193, 00:57:09) and the fork was cut to a small post-quantum scope. The debate before that was the debate of
this chapter in small. Supporters argued that average blocks of 2 MB at a 200-million gas limit would be ten times the
size of blocks that already take almost a second to propagate. Sceptics from two consensus clients called it "a
premature optimization" and said "we have 0 data so far that shows that payload propagation will be the bottleneck".
Glamsterdam will bring the higher gas limit and a payload of its own on 26 January 2027, so the data will come.

The idea did not end with the decision. Open drafts carry it on: chunks on Waggle (EIPs #12671; Chapter 34), a
descriptor with Reed-Solomon coding adapted from SEACAST (EIPs #12674; Chapter 35), and, for the beacon block of PQ
Orbit, chunks on the existing gossipsub topic (EIP-8554) or with bitmaps (EIP-8577). Section 36.11.7 explains the last
two.

Table 33.8 - Four ways to move a large object (23 December 2026)

| | gossipsub + `IDONTWANT` | partial messages (columns) | EIP-8411 segmentation | ethp2p RS broadcast |
|---|---|---|---|---|
| Unit forwarded | whole message | cells of a column | 64 Merkle chunks | 32 coded shards |
| Checked by | proposer signature on the whole message | KZG proof per cell | Merkle proof against the bid | Merkle proof against a root; the client checks the evidence for the root |
| Forward before complete | no | yes | yes | yes |
| Any k of n suffice | no | no (but the blob code allows reconstruction from half the columns) | no | yes |
| Avoid two copies at once | no | the receiver asks by bitmap | first-seen rule per chunk | one reservation per shard number, reported to all neighbours |
| Needs a new stack | no | no | no | yes (QUIC streams and datagrams) |
| Status | Mainnet | Mainnet in part: default in Lighthouse since October 2026, rolling out in others | Specified (Draft EIP); declined for Hegotá | Proposed; Go reference code only |

**Interaction with data-availability columns.** Blob data is already erasure-coded: each blob is extended with a
rate-1/2 Reed-Solomon code into 128 cells with a KZG proof each, and any 64 cells rebuild it (Chapter 23). A network
that carries columns does not need a second code; it needs to route verifiable cells well and to stop sending what
a peer has, which partial messages do inside gossipsub. RLNC proposals for columns exist as research: a "cell-centric"
coding survey keeps cells as the unit so that blobs from the mempool still count (ethresear.ch post 22298), and FullDAS
work lists RLNC options. Chapter 40 asks what happens to all of this when the KZG proofs per cell must be replaced.

> **Design decision: coded broadcast versus gossipsub with `IDONTWANT` and partial messages**
>
> - **The question.** Should Ethereum get the gains of chunked and coded propagation by extending gossipsub, or by a
>   new broadcast protocol on a new stack? Debated on the P2P calls of 2026 and in the EIP-8411 discussion.
> - **The options.** (a) Gossipsub with `IDONTWANT` only. (b) Gossipsub with partial messages and segmented topics,
>   possibly with Reed-Solomon added later. (c) ethp2p's coded broadcast on QUIC. (d) Waggle, a libp2p protocol for
>   objects made of pieces, with the schedule written in each binding (Chapter 34). (e) SEACAST, a coded push-then-pull
>   schedule that can run on gossipsub, Waggle or its own stream (Chapter 35).
> - **The choice and the reason.** No final choice. For columns the ecosystem took (b), because it reuses every
>   client's library and scoring. For payloads and blocks it stays with whole messages for now: EIP-8411 is out of
>   Hegotá, and for Izar gossipsub as it is remains the base case (ACDC #194, 22 December 2026). The ethp2p authors
>   argue that (c) can do what (b) cannot: "Redundancy via routing needs duplicate tracking, control messages, and
>   cancellation semantics. Redundancy via coding needs none of them." Their own December code weakens the second
>   sentence: it has reservations, bitmaps and `ENOUGH`.
> - **If we had chosen differently.** With (c) now, every client would need a second stack, in every language, with no
>   scoring and one implementation, which works against client diversity. With segmentation, most of the pipelining gain
>   comes at low cost (EIP-8411's cross-check: 4.1-6.5× in its models), but a receiver still needs every chunk, so the
>   last missing chunk can dominate. With (a) alone, large objects keep paying a full transfer per hop: in our all-home
>   model a 2 MB object needs 12.4 s to reach everyone, against 3.1 s with RS chunks.
> - **Status.** (a) Mainnet; (b) Mainnet in part for columns, Specified and in no fork for payloads; (c), (d) and (e)
>   Proposed (23 December 2026). For its proof devnets the post-quantum track uses (d) with the protocol WOOF
>   (EIP-8529; Chapter 34, Section 34.6). The strawmap places "p2p unification" in fork L*, around the
>   middle of 2029.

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
Ethereum's designs try to avoid (Chapter 24). What ethp2p borrows is the authentication pattern: one signature covers
a Merkle root, relays forward unchanged pieces, and receivers check each piece. The relays stay whoever happens to be
connected. Whether coding keeps its gains without stake weighting and with home nodes in the path is what the
simulations of Section 33.8 try to measure. It is not settled.

## 33.12 Status and the road to mainnet

> **Status (23 December 2026).**
>
> - **Code.** Proposed. The broadcast engine, the whole-object scheme and the Reed-Solomon scheme are implemented in
>   the Go reference code (`ethp2p/ethp2p`, commit `22d4397` of 17 December 2026), after the rewrite of 7 December. The
>   code has run in simulation only.
> - **Other implementations.** None. A Zig port (`zig-ethp2p`) and a Rust port (`ethp2p-rs`) implement the format of
>   spring 2026 and cannot talk to the present code (Chapter 32, Section 32.12). The notes do not specify the parity
>   construction, so a second team cannot build a compatible one from the text alone.
> - **Lean clients.** zeam and ethlambda carry experimental, off-by-default paths of the older form beside libp2p. No
>   lean devnet specification requires them.
> - **Ethereum specifications.** No EIP, no fork. The strawmap of 14 December 2026 places "p2p unification" in L*.
> - **Neighbours.** EIP-8411 is declined for Hegotá. Waggle was merged into `ethereum/network-specs` on 11 December.
>   PQ Orbit needs no new broadcast protocol (Chapter 36, Section 36.11.6).

What would have to happen before a coded payload crosses mainnet? The notes and the code of December leave this list.
The order is ours.

1. **A binding for the root.** The builder's bid must commit to the Merkle root, or a second signed message must. This
   changes a consensus object, so it needs a fork.
2. **A rule for double signing.** How many roots per slot and builder may a node admit?
3. **A check of the code word**, or an argument why the application's check is enough (Section 33.5.3).
4. **A text for the parity construction**, and a second implementation that proves it.
5. **A transition plan.** During the change, gossipsub and RS topics would run side by side, and a node must not pay
   for both without a limit.
6. **Peer scoring.** The engine reports faults; no client rule says what to do with them.
7. **Runs with 1,000 nodes and more**, with other traffic, signature checks and attackers that know the lease.

The first plan of an actual use was a test in the client Prysm (issue #12, August 2026, still open). The December
notes contain a proposal for such an adapter, but no code. Chapter 37 (Choosing the broadcast layer) puts coded
broadcast next to the other candidates and asks all of them the same questions.

## 33.13 What changes in the post-quantum era

**The coding itself is safe.** Reed-Solomon is linear algebra over a finite field, with no secret, and the shards are
checked with a hash. A quantum computer speeds up the search for hash preimages only quadratically (Grover's algorithm,
Chapter 25), so Merkle proofs keep their purpose. ethp2p's notes foresee a **PQAI regime** (Chapter 32, Section 32.13)
in which the tree uses Keccak-256 instead of SHA-256. The parameters then have a fifth byte, `01`, and the head of our
example grows from 246 to 247 bytes. Nodes of the two regimes refuse each other's pieces. How a topic would move from
one to the other is open. The roadmap note names two ways: a version in the topic name, or a scheme number of its own.
The change is not needed for security; the authors want the hash that fits their post-quantum profile.

**The evidence is where the size goes.** The signature over the root must become post-quantum. A leanXMSS signature has
2,264 bytes (Chapter 26; under audit), and ethp2p repeats the evidence in the head of every shard. The arithmetic is
ours, with a bare signature as evidence:

```text
object                        one shard   head with signature   overhead
2 MiB payload                 131,072 B         2,516 B           1.9 %
PQ Orbit block, 1,024 votes   144,896 B         2,516 B           1.7 %
PQ Orbit block, 256 votes      36,224 B         2,515 B           6.9 %
aggregate proof, 252 KiB       16,128 B         2,515 B          15.6 %
```

For objects of 2 MB this is acceptable. For the smaller ones the repetition costs more than the Merkle proofs do. The
repairs are known from the other designs: send the signature once and ahead of the pieces, as EIP-8411 does with the
bid, or send it only to a peer that is not known to have it, as WOOF does (Chapter 34).

**One signature per object, not per chunk.** The plan of August 2026, a builder signature on every chunk, does not
survive the transition. On a 16 KiB chunk a leanXMSS signature adds 13.8 %, on a 2 KiB chunk 110.5 %. A hash-based key
also uses up one one-time key per signature, so 128 chunks would cost 128 of them for one payload. The design of
December, one signature over one root, needs one.

**PQ Orbit makes the block the large object.** The scheduled design for the fork Izar has no aggregation. Its block
carries the signatures of the votes themselves (Chapter 31, Section 31.6): 256 × 2,264 = 579,584 bytes in a usual slot
and up to 1,024 × 2,264 = 2,318,336 bytes after missed slots. That is the size of the payloads for which the
simulations of this chapter show the largest gain. On Alice's line in Lisbon the largest block takes 0.93 s per copy,
and one of its 16 data shards 58 ms.

This does not mean that Izar needs ethp2p. The developers decided on 22 December 2026 that gossipsub as it is remains
the base case. Francesco D'Amato wrote in the chat of that call: "I 100% think we should adopt chunking, but don't
think there's much value in trying to make it work now just to have a bit of a larger set" (ACDC #194, 01:21:50). The
drafts that would cut this block into chunks use gossipsub or Waggle, and none of the new studies on the post-quantum
slot has a run with ethp2p (Chapter 36, Section 36.11). A coded block would also need a new field. The proposer's
signature covers the block, not the root over its shards, so the root must become part of the block, as in EIP-8554
(Section 36.11.7), or be signed separately.

**Later, proofs come back.** With aggregation, planned after Orbit, the large objects are proofs of about 250 to
320 KiB, many per slot (Chapter 27). They lie at the lower edge of the range where coding pays. The devnets for them
use WOOF on Waggle, without coding.

**RLNC loses its last support.** The homomorphic commitments that it needs, KZG and Pedersen commitments and the
pairing-based signatures of the 2026 posts, rest on discrete logarithms or pairings. Shor's algorithm breaks both. The
sources of this book name no post-quantum replacement.

**The stack below** is half ready: its key exchange is hybrid, and its identity keys are classical (Chapter 32, Section
32.13; Chapter 38).

**Back to the opening problem.** The validator in Lisbon wants to publish 2 MB without paying for eight copies. With
coded cut-through, its first neighbour forwards after about 50 ms instead of 0.8 s, and the last chunk problem becomes
"any 16 of 32". What remains is not a problem of coding: who signs the root, who checks the rebuilt object, and which
of the competing designs all clients will build. The next two chapters present two competitors, Waggle and SEACAST.

## Summary

- Whole-message gossip pays a full transfer per hop and pushes copies that the receivers do not need. For a 2 MB object
  on a 20 Mbit/s home uplink one copy takes 0.8 s. The cost grows with size, hop count and number of mesh peers.
- Plain chunking removes the delay per hop but creates a last chunk problem: 695 random pieces to collect 128. Erasure
  coding turns "these k pieces" into "any k of n". RLNC makes almost every piece useful, but it is patent-encumbered
  and no longer part of ethp2p.
- In ethp2p an engine handles peers, streams and limits, a scheme handles the code, and the application judges the
  object. Every piece travels on its own QUIC stream, whose head contains all that is needed to check it.
- The Reed-Solomon scheme makes 16 data and 16 parity shards. A Merkle proof ties each shard to one root. The
  application's evidence, which the engine only carries, ties the root to a signer.
- The receiver steers: one stream may send each shard, a second one waits, and two bitmaps tell every neighbour what is
  held and what is on its way. A relay sends each of its 16 shards at most four times, least-sent first.
- With 16 shards a node sends `ENOUGH` to all members, before it decodes. Nothing checks afterwards that the shards form
  a code word. A dishonest origin can therefore make honest nodes decode different objects; the remedy, to encode
  again and compare the root, is known but not in the code.
- The project's 500-node simulation gives 1.65 s at the median against 8.53 s for whole-message gossipsub, at 2 MiB on
  slow links. Our own model finds a factor of 3.7 when all nodes are at home, and 1.4 when half are in data centres.
  No run separates the gain of coding from the gain of cutting into pieces.
- Coding helps large objects and nodes with little bandwidth. It does not help between data centres, and it makes
  small messages such as single votes slower.
- After the quantum transition the code and the Merkle proofs stay. The signature in the evidence grows to 2,264 bytes
  and is repeated in every shard: 1.7 % of the largest PQ Orbit block, but 15.6 % of a proof of 252 KiB.
- No Ethereum fork includes coded broadcast. EIP-8411, its uncoded relative, was declined for Hegotá on 10 December
  2026, and PQ Orbit in Izar starts from gossipsub as it is.

## Check yourself

1. Compute how long a home node with 20 Mbit/s upload needs to push a 2 MB payload to 8 mesh peers one after
   another, and when the first of them can start forwarding with 16 pieces instead.
2. A receiver collects pieces at random from uncoordinated peers. Why does a rate-1/2 Reed-Solomon code need about
   1.39 k pieces on average while plain chunking needs about k·ln k?
3. Bob holds shards 1, 2 and 5 of 32 and is receiving 0 and 8. Write the two bitmaps of his report as bytes. Carol
   holds shards 0, 2 and 6 and has sent none of them. Which one does she send to Bob?
4. How large is the head of a shard's stream for a 1 MiB object on topic `blocks` with a 96-byte signature as evidence?
   What share of the shard is that?
5. Mallory holds the reservation for shard 7 and sends 1 byte every 200 ms. What happens if Carol also offers shard 7,
   and what if nobody does?
6. A signature in the evidence covers the object ID but not the Merkle root. Describe the attack, and who is blamed.
7. All 32 Merkle proofs of an object are correct, and still two honest nodes decode different bytes. How is that
   possible, and which check would make both reject?
8. Why can an RLNC relay not check an incoming chunk against a hash, and what would an attacker gain from that?
9. In a network where every node has 1 Gbit/s, should Ethereum switch large-object propagation to RS shards? Use the
   simulation results.
10. Would coded broadcast help a stream of 2.4 kB post-quantum votes, and the largest PQ Orbit block?

### Answers

1. One copy: 2,000,000 × 8 / 20,000,000 = 0.8 s, so 8 copies take 6.4 s. With 16 pieces of 125 kB, one piece takes
   125,000 × 8 / 20,000,000 = 50 ms, so the first peer can forward after about 50 ms plus the link delay.
2. With plain chunks, the last missing pieces are rarely hit by random draws (k·H_k draws on average). With n = 2k,
   any k distinct shards suffice, so a draw is useless only if it repeats a held shard; even at the end at least half
   of the shards are new, and the mean tends to 2 ln 2 ≈ 1.39 k.
3. `have` = bits 1, 2, 5 = 2 + 4 + 32 = 38 = `26 00 00 00 00 00 00 00`. `receiving` = bits 0 and 8 = `01 01 00 00 00 00
   00 00`. Carol skips shard 2, which Bob has. Shard 0 is on its way to him from somebody else, so it goes last. She
   sends shard 6.
4. The parts after the length field: topic 7, object ID 32, root 32, scheme 1, object length 3 (1,048,576 = 2²⁰ needs
   three varint bytes), parameters 5, evidence 1 + 96, piece header 2 + 162: 341 bytes. With 3 bytes of protocol,
   kind and frame type and 2 bytes of length: 346 bytes. A shard has 65,536 bytes, so the share is 0.53 %.
5. Carol's stream becomes the standby. At the next check, at most 300 ms later, Mallory has delivered too little. Her
   stream is stopped with `Closing` and Carol's becomes active. Without a standby nothing happens until the time limit
   of the body, at most 10 s. Bob can complete with other shards meanwhile.
6. Mallory copies the signature from a genuine shard, makes garbage shards with a root of her own, and is first at Bob.
   His application admits her root. Honest shards then contradict the stored root, so Bob refuses them and reports
   their honest senders. The evidence must therefore cover object ID, root, length and parameters.
7. The proofs show that the shards belong to the root, not that the parity shards were computed from the data shards. A
   dishonest origin can commit to 32 shards that are no code word; different sets of 16 then decode to different bytes.
   If each node encodes its result again and compares the root, every honest node finds a mismatch and rejects.
8. A recoded chunk is a new random combination that nobody computed before, so no precomputed hash can match it. An
   attacker can inject a well-formed garbage chunk; honest relays mix it into everything they send, and receivers
   fail to decode the whole generation (a pollution attack).
9. No. In the all-data-centre setting the plain mesh reached every node in 0.78 s, against 0.87 s for RLNC and 1.11 s
   for RS; duplicates cost almost no time on 1 Gbit/s links. The gain of coding comes from slow uplinks.
10. Votes: no. One leaves a 20 Mbit/s uplink in 0.96 ms, so there is nothing to pipeline, and 16 shards would each have
    a head larger than their data (our 1 kB runs: 0.70-0.90 s against 0.31 s). The block: yes in principle. It has 2.3
    MB, 0.93 s per copy at home, against 58 ms per shard. But no run with ethp2p exists for it, the proposer would have
    to sign the root too, and Izar starts with gossipsub as it is.

## Terms introduced

- **Plain chunking** - splitting a message into k pieces that are all required, forwarded as separate messages.
- **Engine / scheme** - in ethp2p broadcast, the part that handles peers, streams and limits / the part that cuts,
  checks, chooses and rebuilds with one code.
- **Member** - a connected peer that has subscribed to a topic.
- **Object / object ID** - one item published on a topic / its 32-byte name, chosen by the application.
- **Manifest** - what all pieces of an object share: object ID, commitment, scheme, length and parameters.
- **Evidence** - bytes in each piece's head with which the application decides whether to trust an object's root.
- **Session** - one node's broadcast state for one object, in the role of origin or relay.
- **Origin / relay** - the node that publishes an object / every other node that takes part in its session.
- **After validation / cut-through** - a relay forwards only an object that its application accepted / forwards each
  piece as soon as the evidence and the piece's proof are checked.
- **Shard** - a piece made by a Reed-Solomon code, with a number from 0 to n − 1; the shards from k on are **parity
  shards**.
- **Reservation / standby** - the right of one stream to send the body of a shard / the one stream that waits for it.
- **Lease** - the rule that takes a reservation from a stream that delivers too slowly while a standby waits.
- **`have` / `receiving` bitmap** - the shards that a node has verified / the shards whose numbers are reserved now.
- **`ENOUGH`** - the datagram with which a node tells a peer that it needs nothing more of an object.
- **Serve window** - the time until which a node serves an object.
- **Retired object** - an object that a node has finished with and of which it keeps only a mark.
- **Preamble** - in ethp2p until December 2026, the first message of a session, with coding parameters and all hashes.
- **Bitmap threshold** - in ethp2p until December 2026, the share of shards (50 % by default) that a node had to hold
  before it sent bitmaps.
- **Emit planner** - ethp2p's name, until December 2026, for the rule that sends the least-sent shard first.
- **Allocation count / forward multiplier** - the number of sendings of a shard by one node / the limit (4) on them for
  a relay.
- **Code word** - a set of n shards in which the parity shards fit the data shards.
- **Two-dimensional Reed-Solomon** - a code over the rows and the columns of a matrix, so that a relay can repair one
  row or column before it has the object.
- **Rank** - the number of independent chunks that a node holds for an RLNC generation.
- **Generation** - an independently coded part of an RLNC message.
- **Ristretto255** - a prime-order group built on Curve25519 whose scalar field was ethp2p's RLNC field.
- **Pollution attack** - injecting well-formed but false coded chunks so that honest relays spread corrupted
  combinations.
- **Homomorphic commitment** - a commitment that lets a receiver check a linear combination of chunks without the
  originals.
- **Segmentation** - cutting a message into verifiable pieces that are forwarded as they arrive, without coding
  (EIP-8411).

## Sources and further reading

Primary sources:

- ethp2p repository, https://github.com/ethp2p/ethp2p - commit `22d4397` (17 December 2026). Code: `broadcast/`,
  `broadcast/rs/`, `broadcast/whole/`. Notes: `specs/03-broadcast/01-framework-and-protocol.md`,
  `02-reed-solomon.md` and `03-2d-reed-solomon.md` (proposal), `specs/06-adoption/04-execution-payloads.md`
  (proposal), `specs/07-benchmarks/`, `sim/BAKEOFF.md`. Issues #7 (parity construction) and #12 (Prysm).
- Pull request #30, "ethp2p v2", https://github.com/ethp2p/ethp2p/pull/30 - the rewrite of 7 December 2026.
- The first design, at commit `63111f76` (19 October 2026):
  https://github.com/ethp2p/ethp2p/blob/63111f76/specs/002-ec-broadcast.md (framework); `003-ec-broadcast-rs.md` and
  `004-ec-broadcast-rlnc.md` in the same folder; PR #27 (the older results). Raw copies in
  `sources/raw/ethp2p/main-specs/` and, for the drafts of the branch `raulk/site`, in
  `sources/raw/ethp2p/site-branch-specs/`.
- EIP-8411, Fast Execution Payload Broadcast,
  https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md - segmentation inside
  gossipsub; discussion at https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613.
- EIP-7870, Hardware and Bandwidth Recommendations, https://eips.ethereum.org/EIPS/eip-7870 - the bandwidth envelope.
- libp2p gossipsub partial messages, https://github.com/libp2p/specs/pull/685 - parts, group IDs and bitmaps.
- Calls: ACDC #193 (10 December 2026), https://github.com/ethereum/pm/issues/2322 - EIP-8411 declined; ACDC #194 (22
  December 2026) - PQ Orbit scheduled for Izar, gossipsub as the base case. Transcripts and chats at
  https://github.com/ethereum/forkcast.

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
- Solana Turbine, https://docs.anza.xyz/consensus/turbine-block-propagation, and Monad RaptorCast,
  https://docs.monad.xyz/monad-arch/consensus/raptorcast - coded broadcast with stake-weighted relays.

Experiments in this repository:

- `experiments/gossip-sim/` - mesh, `IDONTWANT`, RS chunks and RLNC from 1 kB to 2 MB; sweeps over home share, chunk
  count and window; comparison with ethp2p's published ratios.
- `experiments/erasure-coding/` - Reed-Solomon by hand, the coupon-collector table, RLNC decoding probabilities and
  recoding at relays.

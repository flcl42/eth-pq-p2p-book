# Chapter 34. Waggle: a pubsub for objects made of pieces

> **In one paragraph.** Many things that Ethereum broadcasts are not single messages but objects made of pieces that
> can be checked one by one: the 64 chunks of an execution payload, the votes of a subnet in a slot, the 64 chunks of
> a post-quantum aggregate proof. Gossipsub treats every piece as an independent message. Waggle, an experimental
> Ethereum networking specification since December 2026, makes the object the unit instead. This chapter reads its text
> word by word, separates what it requires from what it only describes, and then follows a payload, a bundle of votes
> and an aggregate proof through the three Ethereum proposals that put their own rules on top of it. Afterwards you can
> tell the framework from the policy, and you will know why "is Waggle fast?" has no answer until someone names the
> policy.

**You need:** Chapter 5 (Spreading messages), Chapter 16 (The slot as a schedule, Sections 16.6 and 16.7.2), Chapter 17
(libp2p as Ethereum uses it), Chapters 19 and 20 (Gossipsub I and II, especially Section 20.7), Chapter 23 (Blobs and
data availability, for partial messages), Chapters 27 and 28 (aggregate proofs and the post-quantum attestation
pipeline, for Section 34.6). **You will meet again:** Chapter 35 (Informed diffusion and SEACAST), Chapter 36
(Post-quantum votes on the wire), Chapter 37 (Choosing the broadcast layer), Chapter 42 (The decision catalogue),
Chapter 43 (Open problems).

> **Status (23 December 2026).**
>
> - **Waggle** is **Specified**, as an experimental text: `broadcast/waggle.md` in `ethereum/network-specs`, merged on
>   11 December 2026. It ran on two post-quantum devnets in December. No fork contains it.
> - **Its three Ethereum bindings are open pull requests**, in no fork: EIP-8411 over Waggle (payload chunks, #12671),
>   EIP-8334 (bundled votes, #11905) and EIP-8529, called WOOF (aggregate proofs, #12792). EIP-8411 and EIP-8334 were
>   declined for the fork Hegotá on 10 December. A newer draft, EIP-8577 (#13020), would carry the chunks of the beacon
>   block and prefers Waggle.
> - **The first post-quantum fork, Izar, does not need Waggle.** Its design, PQ Orbit, has no aggregate proofs, and its
>   votes and blocks stay on gossipsub (Chapter 36, Section 36.11). Waggle is the likely carrier for a later fork that
>   aggregates.

## 34.1 The problem: objects that arrive in pieces

Look at four things that the consensus-layer network carries in one slot, today or in one of the designs of 2026.

1. **An execution payload under EIP-8411.** The builder cuts the serialised envelope into 64 chunks and commits to them
   with one Merkle root in its signed bid (Chapter 16, Section 16.7.2). Each chunk can be checked on its own with a
   proof of 6 hashes.
2. **The attestations of one subnet in one slot.** With 786,795 active validators, a committee has about
   786,795 / 32 / 64 ≈ 384 members. Each vote carries its own signature and can be checked on its own. All votes are for
   the same slot, and most of them carry the same 128-byte `AttestationData` (Chapter 21).
3. **A data column.** One cell per blob, each with its own KZG proof (Chapter 23).
4. **A post-quantum aggregate.** In the post-quantum designs that aggregate (PQ-Gasper and PQ-DC, not the scheduled PQ
   Orbit), an aggregator proves the votes of its committee with a proof of about 200 kB (Chapters 27 and 28). As it
   stands, the proof can only be checked as a whole. EIP-8529 cuts it into 64 chunks under one signed Merkle root, so
   that each chunk can be checked on its own (Section 34.6).

Each of these is **one object made of pieces**. Different nodes start with different pieces. The builder holds every
chunk; an attester holds its own vote; a node whose mempool already has most blobs holds most cells of a column. Every
node wants the rest, and the network should let all of them converge on the whole object with few wasted bytes.

Gossipsub was not built for this. Its unit is a message, and a message is a sequence of bytes whose identity is its
hash (Chapter 19). So a piece that travels as its own message costs what a message costs: its own message ID, its own
announcement in IHAVE, its own IDONTWANT, its own copy of the topic string. And no message can say "I have everything
except chunks 17 and 40". The rewritten EIP-8411 text puts the problem in two sentences: "Gossipsub, however, routes
each chunk as an independent message. A peer can tell its mesh peers about the chunks it holds only one message at a
time, through control messages such as `IDONTWANT` and `IHAVE`, and recovers a missing chunk through heartbeat-driven
`IHAVE`/`IWANT` gossip."

The same mismatch appears with votes. On the peer-to-peer call of 12 August 2026 Sukun Tarachandani gave the example
of aggregates: "Currently, there are 16 aggregators who send only 2 or 3 distinct aggregates among them. But for gossip
sub, these are 16 distinct messages", because each aggregator's selection proof makes the bytes, and so the hash,
different (call transcript; the transcripts quoted in this chapter are automatic transcripts, which forkcast
publishes as "corrected" but which still mishear names and terms, so their wording is approximate).

### 34.1.1 The repairs inside gossipsub

Chapter 20 described the repairs that stay inside gossipsub. Two of them matter here.

- **Partial messages** (libp2p PR #685, merged 2026-02-26) let an application split a message into parts with an
  application-chosen group ID and exchange `partsMetadata`, a bitmap of parts held and wanted (Section 20.7.2). They are
  used for data columns, on by default in Lighthouse on mainnet since about October 2026.
- **Topic Streams** (libp2p PR #729, opened 2026-07-08, open) move each topic to its own long-lived stream, so that a
  large message in one topic does not delay small messages in another, and the topic name is not repeated in every
  message (Section 20.7.5).

Both work. But both must live with the rest of gossipsub: the mesh, the heartbeat, IHAVE and IWANT, the seen cache keyed
by message ID, the score. The Waggle specification states its verdict on this: "integrating partial messages with plain
gossipsub has made the implementation very complex and has also led to an awkward split in state handling between the
application and gossipsub. Most implementations also have the same mesh parameters for all the topics making topic level
optimizations more difficult."

So on 5 August 2026 three developers proposed to start again. João Oliveira (jxs) and Daniel Knopik (dknopik) of Sigma
Prime, the Lighthouse team, and Sukun Tarachandani (sukunrt), who also wrote the Prysm prototypes of EIP-8334, are the
authors of **Waggle**. In this chapter the name "Waggle" alone always means the carrier, never the rules that an
application puts on top; Section 34.3 explains why the debate used the word for both. Sukun presented it a week
later as "gossip sub v2" (call of 12 August, transcript: "gossip sub B2"): "we start with a clean slate and put Roughly
have a protocol which is equivalent to partial messages and topic streams, but without the burden of… One backwards
compatibility, and two… some of the other things which we felt went wrong with gossip-sub".

> **Design decision: a new protocol instead of more gossipsub extensions**
>
> - **The question.** Should Ethereum get piece-wise dissemination by extending gossipsub further, or by a new pubsub
>   protocol built around objects and pieces? Raised by the Waggle draft (5 August 2026) and debated on the peer-to-peer
>   calls of August to November 2026.
> - **The options.** (a) Keep extending gossipsub: partial messages (merged), topic streams (#729, open), part
>   forwarding (#737, open). (b) A new protocol, Waggle, that runs beside gossipsub on the same libp2p connections. (c)
>   A new broadcast on a new stack (ethp2p, Chapters 32 and 33). (d) A dissemination schedule such as SEACAST on
>   whichever carrier is chosen (Chapter 35).
> - **The choice and the reason.** (b) for new protocols, while everything that runs today stays on gossipsub. The
>   authors argue that partial messages made gossipsub's implementation "very complex", that its message IDs do not
>   fit Ethereum's objects, and that scoring is coupled to the network layer. Sukun did not claim a speed gain: "the
>   performance, I expect, will be equivalent to this sort of thing, with topic streams plus partial messages that
>   gossip gives us. But the biggest reason is that once we moved to Waggle, we would have dropped a lot of code"
>   (call of 12 August 2026). Aarsh Shah of Prysm welcomed "a gossip sub-library built specifically for Ethereum" on
>   the same call.
> - **If we had chosen differently.** With (a), every client keeps one tested library and one score, and changes ship
>   one extension at a time without a fork, as partial messages did. The cost is that each extension must fit the mesh,
>   the heartbeat and the seen cache. Sukun's own earlier argument points the other way: in the partial-messages version
>   of EIP-8334 (August 2026) he wrote that "a custom protocol for attestations can reduce the tail latency further by
>   10-20%", but chose partial messages because that change "can be rolled out in a backwards compatible way while
>   providing most of the latency improvements". With (b), two
>   pubsub protocols run side by side for years, and Csaba Kiraly warned on the call of 12 August that a dual stack
>   "sounds messy, because it also interacts with [peer scoring]"; he asked for "a good… Implementation first from
>   someone, then lots of testing". With (c), the gain could be larger (cancellation, coding), but the new stack is
>   younger still.
> - **Status.** Specified as an experimental text since 11 December 2026, and Devnet (pq-devnet-3 and 4). On the call of
>   2 December Kamil Salakhiev had said: "I think we also had an agreement, at least in Mumbai, that, yeah, we want to
>   build new protocols on top of Waggle", and asked "Anyone is against that?". The transcript records no objection. No
>   written record of the Mumbai agreement was found. For Izar the calls decided the opposite order: gossipsub as today,
>   and nothing new as a condition of the fork (ACDC #194, 22 December).

## 34.2 What the specification says

This section reads `broadcast/waggle.md` in `ethereum/network-specs`, as merged on 11 December 2026 (commit `5c424d4`).
Read it with one question in mind: which sentences *require* something, and which only *describe* something? Words such
as MUST and SHOULD bind an implementer; the other sentences explain. That difference is the spine of this chapter.

### 34.2.1 History and status

Waggle has had two texts.

- **The draft of August 2026.** João Oliveira (jxs) opened libp2p/specs pull request #732, "waggle: initial version", on
  5 August 2026: "first draft to start the conversation, info is in the spec." It got 31 reviews and 48 review comments
  until the end of November, but its text did not change after 6 August. The pull request is still open.
- **The merged text of December 2026.** Sukun Tarachandani wrote a new text, first in the repository of his Go
  implementation. He opened it as network-specs pull request #334 on 10 December, and Felix Lange merged it a day later.

The new text is not an edit of the old one. It drops the old description of how pieces spread, and it answers most of
the questions that implementers had asked in review. In this book, "Waggle" means the merged text. The old draft
matters for two reasons: it explains the debate of Section 34.3, and some code still speaks its wire format.

The front matter of the merged text says `status: experimental`. Its sections are Overview, Motivations and Prior Work,
Topic Membership, Messages, Peer Discovery, Peer Scoring, Suggested API, libp2p, Wire Format, Framing and Error Codes.
It has no section on timing, requests, retries, limits or the choice of peers.

### 34.2.2 The object model

The Overview defines the subject: "Waggle is a low level messaging protocol which can be used to build pubsub protocols.
It defines a way to run topics on different streams and a simple message format." The format is "defined to conveniently
reconstruct large objects by segmentation or reconcile a set of objects by exchanging bitmaps". Four words carry the
model:

- An **object** is the thing that every subscriber should end up with: a payload, the vote set of a slot, a file.
- A **piece** is a part of an object that can be transferred on its own. A piece need not be a slice of bytes: for a
  payload it is a chunk, and for "a set of messages" it is one message, such as one attestation.
- **Piece metadata** is the application's description of which pieces a peer holds and which it wants.
- A node's **view** of a peer is what it believes that peer holds, built from the metadata the peer sent and from the
  pieces exchanged with it. The specification leaves it to the application: "Maintaining peer state regarding the
  messages or message pieces peers have or have requested is left to the application."

> **Example.** Bob tracks a payload of 64 chunks and holds 61 of them. Under gossipsub, his peers learn about his
> holdings one message ID at a time: an IDONTWANT per received chunk to each mesh peer, an IHAVE entry per chunk in
> heartbeat gossip. In the object model, one piece of metadata says "61 of 64, missing 17, 40 and 63". With a bitmap
> that is 8 bytes. Chapter 23 showed the same idea for columns inside gossipsub; Waggle makes it the only way to speak.

### 34.2.3 Topic membership: one stream per topic

"To subscribe to messages for a topic from a peer, the node opens a new stream to the peer and sends a
`TopicSubscription` message with the TopicID on the stream. From this point onwards, from the perspective of the
initiating node, this stream is a read only stream and is only used to receive messages for the topic from the peer."

A **topic stream**, in this chapter, is the dedicated libp2p stream that carries one topic between two peers. Compare
gossipsub, which sends all RPCs for all topics to a peer on one stream and repeats the topic string in every message
(Section 19.2.2). In Waggle the topic is named once, when the stream opens. After that, every byte on the stream belongs
to that topic. Figure 34.1 shows two peers with two topics.

Figure 34.1 - Topic streams between Carol and Bob for two topics

```mermaid
sequenceDiagram
    participant Carol
    participant Bob
    Note over Carol,Bob: stream 1, opened by Carol
    Carol->>Bob: TopicSubscription(T1)
    Bob-->>Carol: ObjectPieces about objects of T1
    Note over Carol,Bob: stream 2, opened by Bob
    Bob->>Carol: TopicSubscription(T1)
    Carol-->>Bob: ObjectPieces about objects of T1
    Note over Carol,Bob: stream 3, opened by Carol
    Carol->>Bob: TopicSubscription(T2)
    Bob-->>Carol: ObjectPieces about objects of T2
    Note over Carol,Bob: stream 4, opened by Bob
    Bob->>Carol: TopicSubscription(T2)
    Carol-->>Bob: ObjectPieces about objects of T2
```

Each note starts a new stream. The opener writes `TopicSubscription` (solid arrow) and then reads: the
`ObjectPieces` come back to it on the same stream (dashed arrow). Two topics, two directions: four streams on one
connection.

The rules around the stream are these:

- **Subscribe everywhere.** Waggle has no negotiation of topics. So a node SHOULD open a stream for each of its topics
  to each of its peers, whether or not the peer is subscribed.
- **Not interested.** A peer that will never use the topic can reset the stream with the error code `NOT_INTERESTED`. It
  MUST NOT do so if it may use the topic later, "as there is no provision to reopen the topic stream".
- **Senders need not subscribe.** "Nodes MUST support receiving messages from peers who are not subscribed to the
  topic."
- **Unsubscribe.** The node resets its stream with the error code `UNSUBSCRIBE`.
- **Duplicates.** If a peer opens several streams for one topic, the node "MUST keep the stream with the highest stream
  ID and reset any other streams for the same topic".
- **Topic names.** A TopicID has at most 1,024 bytes. How topics are named and created is left to the application.

The direction of the stream looks like a detail, but it split the implementations. The August draft did not say who
writes pieces on a stream. The Nim, Go and Rust code let the opener read. One implementation, in Gattaca's pq-silver,
let each side open its own stream and write on it. "So a node of the first group writes on a stream pq-silver reads, but
pq-silver writes on a stream that node only sends on", Csaba Kiraly reported on 30 November. The merged text settles it:
the opener reads.

### 34.2.4 The wire: two messages

The Wire Format section is the whole wire protocol:

```protobuf
message TopicSubscription {
  bytes topicID = 1;
}

message ObjectPieces {
  optional bytes objectID = 1;
  optional bytes piecesMetadata = 2;
  optional bytes pieces = 3;
}
```

A **`TopicSubscription`** opens a topic stream and names the topic. An **`ObjectPieces`** message carries an object's
ID, metadata, pieces, or any combination. Every field is a byte string whose meaning is left to the application
(Section 34.2.6). Messages "are sent on the wire prefixed by their length as an unsigned varint". On libp2p, nodes
advertise Waggle with the protocol ID `/waggle/1.0`.

Figure 34.2 - One Waggle frame

```mermaid
flowchart LR
    L["<b>length</b><br/>varint, 1-3 bytes"]
    subgraph OP["ObjectPieces (protobuf)"]
        direction LR
        F1["<b>objectID</b><br/>tag 0x0a, len<br/>optional"]
        F2["<b>piecesMetadata</b><br/>tag 0x12, len<br/>optional"]
        F3["<b>pieces</b><br/>tag 0x1a, len<br/>optional"]
        F1 ~~~ F2 ~~~ F3
    end
    L ~~~ OP
```

The frame is read from left to right: a varint length, then the protobuf message. Each field of the message starts
with its tag byte and its own length.

> **Example.** How many bytes of framing does Waggle add? Take an announcement of the payload binding of Section 34.4:
> a 32-byte object ID and 24 bytes of metadata, no pieces. Each protobuf field costs one tag byte and one length byte
> here: (1 + 1 + 32) + (1 + 1 + 24) = 60 bytes, plus a 1-byte length prefix, so 61 bytes on the stream. A gossipsub
> message would add the topic string to every copy; the topic of EIP-8411's gossipsub text,
> `/eth2/{fork_digest}/execution_payload_chunks/ssz_snappy`, is 50 bytes with an 8-character fork digest.

> **Common mistake.** "Two implementations with the protocol ID `/waggle/1.0` understand each other." Not in December
> 2026. In the August draft the fields of `ObjectPieces` had the numbers 2, 3 and 4; in the merged text they have 1, 2
> and 3. The protocol ID did not change. A new node reads an old `objectID` (field 2) as metadata. The Nim
> implementation moved to the new numbers on 19 December and warns: "Upgrade both peers together." On 23 December the
> main branches of the Go and Rust implementations still had the old numbers (Table 34.3).

The specification sets no limit for the size of a message, so implementations and bindings add one. The Rust crate caps
a protobuf message at 65,536 bytes by default, the Go implementation at 10 MiB. A full payload chunk of 163,840 bytes is
two and a half times the Rust default (Section 34.4.2), so each binding must set its own limit.

### 34.2.5 Messages: the normative words

How do pieces spread from node to node? The specification does not say. It has one sentence on sending: "To send a
message to a subscribed peer, nodes send `ObjectPieces` message on the peer's topic stream." And it says who decides the
rest: "Waggle doesn't enforce any restrictions on the contents of the message. The semantics of the fields are left
entirely to the application."

It then suggests a use, "merely suggestive", from which applications MAY deviate. The object ID names the object or the
set of messages. The metadata shares which pieces a node has, requests pieces, and can carry a header that validates the
object ID. The pieces field carries the data. Two examples follow, and both are Ethereum's:

- **Attestations.** The object ID is the root of the `AttestationData`. The metadata marks the committee members whose
  votes the node has, and lists those it wants. The pieces are the votes.
- **Payload chunks.** The object ID is the root of the beacon block whose bid commits to the payload. The metadata holds
  the slot, the chunks the node has and the chunks it wants. A message carries one chunk with its index and its
  inclusion proof.

Table 34.1 lists every key word in capitals in the whole text.

Table 34.1 - Every normative statement in the Waggle specification (network-specs, `5c424d4`)

| Section | Key word | What it binds |
|---|---|---|
| Topic Membership | MUST NOT | a TopicID is not longer than 1,024 bytes |
| Topic Membership | MUST | of several streams for a topic from one peer, keep the one with the highest stream ID, reset the others |
| Topic Membership | MUST | accept messages from peers that are not subscribed |
| Topic Membership | SHOULD | open streams for all own topics to all peers |
| Topic Membership | MUST NOT | reset a stream if the node may use the topic with that peer later |
| Messages | MAY | applications deviate from the suggested use of the fields |

Look at what is absent. There is no fanout, no interval, no timeout, no request rule, no retry rule, and no statement of
when a peer counts as holding a piece. All of these are the application's.

> **Common mistake.** "Waggle forwards pieces to peers that miss them." It does not. Only the application can read the
> metadata, so only the application knows who misses what. EIP-8411's Waggle text says so in one sentence: "Waggle
> leaves the meaning of these fields to the application, and neither validates nor forwards messages itself." The
> August draft did describe such forwarding, and Section 34.3 explains the debate that followed.

### 34.2.6 What the specification leaves out on purpose

Four things that gossipsub has are missing from Waggle by design.

**No mesh.** "To reduce implementation complexity, waggle intentionally abandons a GossipSub like mesh letting the
application send any message to any connected peer."

**No scoring.** "This protocol does not define a peer scoring system or prescribe how peers should be ranked, trusted,
or penalized."

**No meaning of the fields.** "The semantics of the fields are left entirely to the application."

**No discovery.** "Peer discovery is outside the scope of this protocol." Waggle assumes a set of connected peers.

What remains is small: topic streams and one data message with three opaque fields. Each removal is a decision.

> **Design decision: no stable mesh**
>
> - **The question.** Should Waggle keep gossipsub's mesh of D peers per topic, maintained by GRAFT, PRUNE and a
>   heartbeat, or let a node send to peers chosen each time?
> - **The options.** (a) A fixed mesh, as in gossipsub. (b) A random subset each time, chosen by the library (the first
>   version of the draft, and the first Rust crate, with 50 peers). (c) Any peer, chosen by the application.
> - **The choice and the reason.** (c), "to reduce implementation complexity". Sukun called it the "More contentious"
>   point on the call of 12 August: "this is what EC-broadcast also does ... The only problem is that you need to ensure
>   that you have a sufficient set of peers". (EC-broadcast is ethp2p's erasure-coded broadcast, Chapter 33.)
> - **If we had chosen differently.** A mesh gives what Csaba Kiraly listed on the same call: with random forwarding,
>   peer scoring "becomes… Much less tight, because you don't have the symmetric relations", while "The mesh has ...
>   this advantage, that you have these symmetric relations, you are getting… a constant feed of information"; and
>   ordering ("sequentiality") suffers, which matters for transactions with nonces. A Prysm developer added in the chat
>   that scoring "gets more dangerous as we move more objects off legacy". The bindings show that the mesh comes back
>   when needed: SEACAST's Waggle binding adds its own GRAFT and PRUNE on top (Section 34.7). A paper on liveness
>   attacks (arXiv 2611.03509, 2 November 2026) showed that a constant number of geographically distributed attacker
>   nodes with a latency advantage can take over gossipsub's "First Message Deliveries" score term, and that one
>   physical node can make the route filtering of DOG, a CometBFT mempool protocol, "disable every forwarding route".
>   Optimisations that choose where to forward can be gamed; nobody has yet analysed Waggle's bindings this way.
> - **Status.** Specified, as part of Waggle (experimental). The first comparison with a mesh on real clients is that
>   of the devnets of December 2026 (Section 34.6.7).

> **Design decision: peer scoring moved to the application**
>
> - **The question.** Who decides that a peer misbehaves: the pubsub protocol, with one score function as in gossipsub
>   v1.1 (Chapter 20), or each application?
> - **The options.** (a) A built-in score with per-topic parameters (gossipsub). (b) No score; the application scores
>   what it sees. (c) A score library that applications may use.
> - **The choice and the reason.** (b), with (c) as a hope. Sukun on 12 August: "application also wants to do a lot of
>   cross-topic peer scoring"; "if that logic is so important, we should provide it as a library, not as a framework
>   that you opt into". EIP-8411's Waggle text turns this into an argument for itself: Waggle "leaves peer scoring to
>   the application, so penalties follow the validity rules of this EIP".
> - **If we had chosen differently.** With (a), every binding inherits a score tested under attack since 2020 (Chapter
>   20, Section 20.4). Without it, each binding must write its own. The two Ethereum bindings show the cost. EIP-8411
>   over Waggle defines penalties per rule (REJECT "SHOULD penalize"), but no score function. EIP-8334 falls back on the
>   old one: "Peer scoring in waggle should be done as in gossipsub. Peers whose score falls below the score threshold
>   MUST be disconnected", which needs a score Waggle does not provide. And a QUIC sender's priorities cannot be
>   checked by the receiver (last box of this section), so one class of misbehaviour cannot be scored at all.
> - **Status.** Specified, as part of Waggle (experimental); each binding defines its own penalties; no shared score
>   library exists.

> **Design decision: opaque fields in a fixed minimal message**
>
> - **The question.** Should Waggle define the format of metadata and pieces, define nothing, or define a minimal
>   envelope with opaque contents?
> - **The options.** (a) A typed format (gossipsub defines message IDs, IHAVE lists, and so on). (b) No format: the
>   application writes whatever bytes it wants on the stream. (c) One message with three opaque byte fields.
> - **The choice and the reason.** (c). When asked on 25 November 2026 why a message type is defined at all ("I might
>   not want to use protobuf because I do not want the extra decode step"), jxs answered that protobuf was chosen
>   "based on its history with libp2p protocols and availability across multiple different languages", and that
>   "disseminating pieces across the network requires a minimal contract". The merged text adds the use: the format
>   serves both to rebuild a large object and to compare two sets of messages.
> - **If we had chosen differently.** With (a), Waggle could act on metadata itself, but every new object type (bitmaps
>   for chunks, index lists for votes, SEACAST's own messages) would need a protocol change. With (b), every binding
>   would invent its own framing and the implementations could share nothing. The cost of (c) is that Waggle itself can
>   do nothing with the fields; since the merged text makes all three optional, even a message without an object ID is
>   valid.
> - **Status.** Specified, as part of Waggle (experimental).

> **Design decision: one stream per topic**
>
> - **The question.** Should all topics share one stream to a peer, as in gossipsub v1.x, or should each topic get its
>   own?
> - **The options.** (a) One stream for everything. Aarsh Shah of Prysm asked on 12 August whether "there is just one
>   stream, one topic to rule them all". (b) One stream per topic (Waggle; Topic Streams #729 for gossipsub). (c)
>   Separate streams for data and for control. (d) One stream per piece, as ethp2p's broadcast does (Chapter 32).
> - **The choice and the reason.** (b). Sukun on 12 August: "the whole reason why you want different streams is that
>   those messages have different priorities ... I don't want them to be head [of line] blocked" (the transcript has
>   "head offline"). On QUIC, separate streams have separate flow control, and a sender can order them. Asked whether
>   the application can convey priority, he said: "You can convey, but it's round robin, so it also works that way".
>   The quic-go change he pointed to was merged on 10 August 2026 (PR #5774); its API is `SetPriority(urgency int8,
>   incremental bool)`. EIP-8411's Waggle text adds the concrete benefit: "payload chunks do not queue behind messages
>   on gossipsub topics, nor delay them".
> - **If we had chosen differently.** With (a), a 160 KiB chunk ahead of a 240-byte vote delays the vote by the chunk's
>   whole transfer, as in gossipsub today (Section 20.7.5). With (c), a holdings update need not wait behind a chunk on
>   the same topic; SEACAST's Waggle binding calls this "the urgent lane" and notes that one stream per peer "cannot
>   give this" (Section 34.7). The specification names this cost and accepts it: metadata and pieces share a stream,
>   which "introduces some head of line blocking", because "in practice large object segmentation reduces head of line
>   blocking significantly". Priorities act on the send side only, so a receiver cannot easily see or punish a peer
>   that ignores them. And over TCP with yamux there are no stream priorities at all (a participant in the call chat of
>   29 July: "Yamux implementation I remember does RR").
> - **Status.** Specified, as part of Waggle (experimental). The text says nothing about priorities between topics.

## 34.3 Engine or transport: the debate behind the text

From August to December 2026 the word "Waggle" named two different things. The August draft contained a contradiction
in two sentences. Its dissemination section said that a peer "uses the metadata it maintains about remote peers to
identify peers that are known to be missing the received piece". Its section on opaque fields said that the protocol
"does not prescribe how these fields are ... interpreted". A protocol that cannot read the metadata cannot find the
peers that miss a piece. Something had to give, and the people involved resolved it in two ways. This chapter calls them
the **engine design** and the **transport design**. The merged text chose the transport design. The debate is still
worth reading, because it shows what a user of Waggle must now build.

### 34.3.1 The engine design: Waggle spreads the pieces

In this design, the library itself spreads the pieces. It sends a new piece to some peers, forwards it to peers known to
miss it, and advertises its metadata to some peers whose holdings it does not know. It asks the application only to
interpret the bytes. jxs, who opened the pull request in August, held this view. On 25 November 2026, asked whether
Waggle itself uses the three fields, he answered: "Yes, these components are used by Waggle itself. The protocol needs
`objectID` to track which object a piece belongs to, `piecesMetadata` to determine which peers are missing which pieces
for targeted forwarding, and pieces as the data being disseminated."

The first Rust crate of August was built this way, and the Nim implementation still offers it as "managed
dissemination", beside raw delivery. Its defaults are a fanout of 50 for publishing, 50 for forwarding and 50 for
metadata, and an object lifetime of five minutes. Notice what the defaults mean. A node that sends each new piece to 50
random subscribers and its metadata to 50 more is close to flooding when a node has 50 to 100 peers. So even the engine
ships a policy, and a strong one; it only lives in the library instead of in the application.

### 34.3.2 The transport design: the application decides everything

In this design, Waggle carries topic streams and `ObjectPieces` messages and nothing more. The application keeps the
views, chooses the peers, sets the timers, validates the pieces and stores them. Daniel Knopik, a co-author of the
August draft, held this view in review:

- On the object cache (6 and 7 August 2026): "There should not be a waggle maintained object cache. Waggle can not by
  itself utilize such a cache, as all fields are opaque".
- On the forwarding paragraph (11 November): "all of this is application defined".
- On retries and late subscribers (11 November): "that is application defined, but usually a request mechanism (e.g. a
  request field in the metadata) makes sense".
- On validation: "pieces should be validated by the application before being passed on in almost all cases".

Daniel built this design in code. His "alternate design" of the Rust crate removed the engine and the cache, and it
replaced the first version on 9 December 2026 (sigp/waggle pull request #2). Subscribing to a topic returns a stream of
events; each remote subscription arrives as an event with a `PieceSender` for that peer and topic. Its documentation
says: "The application decides which pieces go to which peers." The Go implementation by Sukun, go-waggle, was a
transport from the start. Every Ethereum prototype ran on one of the two: Lighthouse's EIP-8411 prototype, Prysm's
EIP-8334 prototype, WOOF on the devnets, `leansim` and Csaba Kiraly's SEACAST harness.

Csaba Kiraly gave the distinction its sharpest form on 19 November 2026, in the review of EIP-8411 over Waggle: "there
are two 'Waggles': 1. ... the low-level abstraction layer which defines a common vocabulary for pub-sub applications ...
but which explicitly delegates traffic pattern specific protocol logic to the higher layers; 2. the application logic
'Waggle', which it new here and which Waggle is not supposed to define. I think we can use the first one, in fact I
already have bindings to it from SEACAST. I do not support the second one, which is inefficient and feels out-of-scope
for Waggle".

> **Design decision: where the dissemination logic lives**
>
> - **The question.** Does the Waggle library decide which pieces go to which peers (with callbacks into the
>   application), or does it only carry messages while the application decides everything? Asked in the first review
>   on 6 August 2026.
> - **The options.** (a) An engine in Waggle, with configurable fanouts and a cache (the August draft). (b) A transport:
>   per-topic streams, per-peer senders and a receiver of pieces; no cache, no fanouts. (c) A transport plus a
>   separately specified schedule, such as the rules of an EIP or SEACAST's.
> - **The choice and the reason.** (b), with (c) on top. Only the application understands its pieces: "waggle will
>   always need some kind of judgement from the application which pieces to push" (Daniel). The merged text calls
>   Waggle "a lower level primitive that allows applications to easily define their broadcast protocol on top of it".
>   Felix Lange on the call of 2 December: "by itself, Waggle is not a full broadcasting protocol, it is more like a
>   piece of infrastructure that we can use to implement our broadcasting scheme" (transcript).
> - **If we had chosen differently.** (a) gives a guarantee: "the protocol should guarantee that applications are able
>   to in the limit flood the network so that a full dissemination is achieved" (jxs, 6 August). But every binding
>   would inherit the engine's pattern and defaults, close to flooding for Ethereum's peer counts. A binding with
>   tighter rules, such as EIP-8411's push to 2 peers, would have to fight the engine or switch it off. The honest
>   cost of (b) is that the specification work moves into each EIP. A reader of the Waggle text alone cannot know how
>   any object spreads.
> - **Status.** (b): Specified on 11 December 2026 (experimental). No written record shows the August draft's authors
>   agreeing in libp2p/specs, where the old text stays open unchanged.

### 34.3.3 The questions that remain open

The review of the August draft was the best map of what it left open. Richard Ramos of the Nim team and Gabriel Cruz
asked most of the questions in November, while implementing it. Table 34.2 shows where each one stands now.

Table 34.2 - Questions of the review and what the merged text says (23 December 2026)

| Question (who, when) | Answer in the merged text |
|---|---|
| Which way do pieces flow on a stream; one stream or two per pair? (Sukun 18 September; Ramos 5 November; Kiraly 30 November) | the opener reads; mutual exchange needs one stream in each direction |
| How are messages framed? (Ramos, 5 November) | varint length prefix |
| What happens on a malformed message? (Ramos, 5 November) | not stated |
| How large may a message be? | not stated; each binding sets a limit |
| Is metadata flooded first, and a single piece pushed only after? (Nashatyrev, 26 August) | the application decides; the forwarding text is gone |
| What keeps dissemination going for late subscribers or failed sends? (Ramos, 5 November) | the application; in the suggested API a message "is dropped if p has no topic stream to this node or if the send queue for p is full" |
| When does a remote peer count as holding a piece: when queued, sent or accepted? (Ramos, 5 November) | the application |
| Who owns the cache? (Daniel, Mikel Cortes, Ramos, Cruz, August-November) | there is none |
| Does Waggle itself use the fields? (a reviewer, 25 November) | no |
| What if a peer sends too many useless pieces? (go-waggle, 19 November) | not stated; scoring is out of scope |
| How do two versions of the format live side by side? (this chapter) | not stated; the field numbers changed under the same protocol ID |

The single-piece question deserves a closer look, because it shows what "the application decides" means in practice.
Must a node push a new piece to a peer that has said nothing yet, or wait until the peer announces that it misses the
piece? Each binding answers for its own object:

- **EIP-8411 over Waggle waits.** Every node announces empty metadata when it starts tracking a payload, and peers push
  only to nodes that have announced (Section 34.4.4).
- **WOOF does not wait.** The aggregator pushes chunks to peers that have announced nothing, and the first chunk brings
  the signed root that makes it checkable. No other node pushes; relays only announce and answer requests (Section
  34.6.5).

Table 34.3 collects the implementations. Look at the third column: it decides who can talk to whom.

Table 34.3 - Waggle implementations and prototypes (23 December 2026; for a prototype, the wire format is that of the
library it builds on; a dash: not checked for this book)

| Code | Language | Wire format | Notes |
|---|---|---|---|
| sigp/waggle `master` (`8024c63`, 9 December) | Rust | August draft (fields 2-4) | transport; engine and cache removed on 9 December; 64 KiB messages. Pull request #3, open since 10 December, moves it to the merged text |
| go-waggle `main` (`9552541c`, 9 December) | Go | August draft (fields 2-4) | transport; its `spec/waggle.md` is the source of the merged text, but its code still has the old numbers; used by Prysm's EIP-8334 prototype, the SEACAST harness and seacast-go |
| nim-libp2p Waggle | Nim | merged text, since 19 December | raw delivery, or an engine with fanouts 50/50/50; "experimental"; tested against the Rust pull request #3 over QUIC and yamux |
| bomanaps/js-libp2p `feat/waggle` (29 November) | JavaScript | - | the subscriber reads `ObjectPieces` on the stream it opened |
| Lighthouse `waggle-eip-8411` (draft PR sigp/lighthouse #10604) | Rust | August draft | EIP-8411 over Waggle, Section 34.4; last commit 2 December |
| Prysm `eip-8334-waggle` (29 October) | Go | August draft | EIP-8334 over Waggle, Section 34.5 |
| kamilsa/lighthouse `leanvm-proof-broadcast` (30 November) | Rust | August draft | WOOF, "Disseminate PQ aggregates over waggle as chunked proofs" (Section 34.6) |
| go-waggle branch `woof-2` (8 December) | Go | August draft | WOOF in a package of its own; header limit 100 KiB |
| kamilsa/leansim `subnet_proof_waggle.rs` | Rust | August draft | WOOF in Shadow simulations (Section 34.6.7) |
| cskiraly/seacast-go `bindings/waggle` | Go | August draft | SEACAST over go-waggle; "experimental"; "go-waggle's API limits its recovery from a failed write" |
| gattaca-com/pq-silver `seacast-waggle` (1 December) | Rust | - | SEACAST's Waggle binding; on 30 November each side opened its own stream and wrote on it, against the rule that the merged text now has |

## 34.4 The payload binding: EIP-8411 over Waggle

A **binding** is a text that maps an application's objects onto a carrier and gives the rules for using it. The first
Waggle binding for Ethereum is ethereum/EIPs PR #12671, "Update EIP-8411: Disseminate payload chunks over Waggle".
Daniel Knopik opened it on 17 November 2026 as a draft pull request; its single commit, `cb6bac6`, was written on 27
October. It adds 202 lines and removes 53, and it has no description. On the same 17 November he opened a draft pull
request in Lighthouse with the prototype he had written by 12 November (sigp/lighthouse #10604). Daniel is not one of
the EIP's five authors (Kamil Salakhiev, Csaba Kiraly, Potuz, Raúl Kripalani, Satyajit Das), and the repository's bot
asks for a review by one of them before a merge. The pull request is still open on 23 December, with no new commit since
the first.

Keep the status straight. EIP-8411 is a Draft EIP, and what is merged is its gossipsub text. The consensus developers
marked it as Considered for Inclusion in the fork Hegotá on 29 October 2026, before the Waggle text existed, and
declined it for that fork on 10 December, on the call ACDC #193. Hegotá had become a small fork, and Izar, the fork
after it, is limited to PQ Orbit (Chapter 41). So no fork contains chunked payloads, on either carrier. This section
is worth reading anyway: EIP-8411 over Waggle is the most complete binding, WOOF copied its rules, and the next
proposal for large payloads or blocks will start from the same questions.

### 34.4.1 What the rewrite removes, keeps and adds

Chapter 16 (Section 16.7.2) described the gossipsub text of EIP-8411, merged on 30 September 2026. Table 34.4 compares
it with the Waggle text, part by part.

Table 34.4 - EIP-8411 on master (gossipsub) and in PR #12671 (Waggle), 23 December 2026

| Part | Gossipsub text (master, `41ba25c`) | Waggle text (PR #12671, `cb6bac6`) |
|---|---|---|
| Chunking | 64 chunks, `MAX_PAYLOAD_CHUNK_SIZE` 163,840 B, SHA-256 leaves, root in the bid | the same |
| `ChunkIndex` | `uint64` | `uint8` ("Nothing specific, this was modified to match up with my prototype", Daniel, 27 November) |
| Carrier | new gossipsub topic `execution_payload_chunks` | Waggle topic named `execution_payload`; the gossipsub topic is removed |
| `PayloadChunk` | root, index, chunk, proof, `slot`, `beacon_block_root` | index, chunk, proof; the rest is the Waggle object ID |
| Verify a chunk against | any bid seen on the bid topic, before the block | only the bid inside a block the node has validated |
| Chunks before the block | forwarded at once, buffered | not sent, not buffered |
| Holdings and requests | IDONTWANT, IHAVE/IWANT, one message ID at a time | `ChunkMetadata` bitmaps `have` and `request` |
| Envelope | still signed (`SignedExecutionPayloadEnvelope`) | not signed: "the signature on the bid authenticates it through `payload_chunks_root`" |
| `beacon_block_root` in the envelope | removed (not known when the bid is made) | removed; the envelope becomes a progressive container with that field inactive |
| Validation | six gossip rules with a `Seen` cache | nine rules of its own; "There is no gossipsub validation on Waggle topics" |
| Dissemination rules | gossipsub's | push, announce, request, serve, with eight parameters |
| Request/response | unchanged | `ExecutionPayloadEnvelopesByRange` and `ByRoot` version 2 |

A **progressive container** (in the table) is an SSZ container type whose fields can be made inactive while the other
fields keep their Merkle positions; an inactive field is not serialised. The removal of the envelope signature follows
from the commitment. The builder signs the bid, the bid carries
`payload_chunks_root`, and every chunk is proven against that root. So the envelope, which is the concatenation of the
chunks, is authenticated by the bid signature already. `verify_execution_payload_envelope` now checks
`compute_payload_chunks_root(envelope) == bid.payload_chunks_root` in place of the signature. A node that rebuilt the
envelope from valid chunks may instead check that each chunk has the length that the chunking function gives it.

### 34.4.2 The mapping onto Waggle, in bytes

The binding fills Waggle's three opaque fields and the topic ID.

- **Topic ID**: the UTF-8 bytes of `/eth2/{fork_digest}/execution_payload/ssz_snappy`, 43 bytes, sent once per topic
  stream in `TopicSubscription`. Nodes subscribe and unsubscribe around forks as they do for gossipsub topics. A block's
  payload goes on the topic of the fork digest of the block's epoch.
- **`objectID`**: "The `hash_tree_root` of the `BeaconBlock` whose bid commits to the payload", 32 bytes. Every
  message about one payload carries the same object ID.
- **`piecesMetadata`**: if present, a `ChunkMetadata`, SSZ-serialised.
- **`pieces`**: if present, "a single `PayloadChunk`, SSZ serialized and compressed with Snappy block compression".
  Each chunk is compressed on its own; the commitment covers the uncompressed chunk.

```python
class ChunkMetadata():
    slot: Slot
    have: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]
    request: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]
```

`have` marks "the chunks the sender holds, all of which it validated", and `request` "the chunks the sender asks the
receiver to send". `slot` is the slot of the block. With 64 chunks, each bit vector is 8 bytes, so a `ChunkMetadata` is
8 + 8 + 8 = 24 bytes. Section 34.2.4 computed that an announcement with no chunk is 61 bytes on the stream.

The two texts define `PayloadChunk` with different fields. The table lists them in order, with their sizes.

| Field of `PayloadChunk`, in order | Gossipsub text | Waggle text |
|---|---|---|
| `payload_chunks_root` | 32 B | - |
| `index` | 8 B | 1 B |
| (SSZ offset of `chunk`) | 4 B | 4 B |
| `chunk_inclusion_proof` | 192 B | 192 B |
| `slot` | 8 B | - |
| `beacon_block_root` | 32 B | - |
| `chunk` | ≤ 163,840 B | ≤ 163,840 B |
| **fixed part** | **276 B** | **197 B** |

> **Example.** What do the shorter chunks save? The `PayloadChunk` shrinks by 276 - 197 = 79 bytes. But every Waggle
> message carries the 32-byte object ID, which is the block root, so the net saving is 79 - 32 = 47 bytes per chunk.
> Gossipsub also repeats the 50-byte topic string in every message, which Waggle sends once per stream. Together that
> is 47 + 50 = 97 bytes per chunk (ignoring the one or two protobuf tag and length bytes on each side), so
> 64 × 97 = 6,208 bytes per copy of the payload: about 0.6 % of a 1 MiB payload. The binding's Rationale names the
> first part ("each chunk carries only its index and inclusion proof, rather than the commitment, slot and block
> root"). The saving is real, but small. Whatever makes the binding fast or slow lies elsewhere.

The binding sets hard size limits, checked before parsing. Let `max_chunk_length` be the length of the largest valid
`PayloadChunk`, and `max_compressed_len(n) = 32 + n + n // 6`, the worst case of Snappy as the consensus networking
specification defines it.

```text
max_chunk_length     = 197 + 163,840                 = 164,037 B
max_compressed_len   = 32 + 164,037 + 164,037 // 6
                     = 32 + 164,037 + 27,339         = 191,408 B
Waggle message limit = 191,408 + 1,024               = 192,432 B
```

"Nodes MUST set the maximum message size of Waggle for the topic to this limit." The Rust crate's default of
65,536 bytes would drop every full-size chunk, so this sentence matters. A node also MUST check the uncompressed length
in the Snappy header of `pieces` before it decompresses, so that a peer cannot make it allocate more than a valid chunk.

For the walk-through below, take a 1 MiB envelope (1,048,576 bytes, the size used in the simulations quoted later). The
chunking function gives ⌈1,048,576 / 64⌉ = 16,384 bytes per chunk, and a `PayloadChunk` of 197 + 16,384 = 16,581 bytes
before compression.

### 34.4.3 Tracking a payload, and validation

The binding's central idea is **tracking**. A node **tracks** a payload "from the moment it validates the block until
`MAXIMUM_GOSSIP_CLOCK_DISPARITY` after the end of the slot following the block's slot". This is the payload's
**tracking window**. `MAXIMUM_GOSSIP_CLOCK_DISPARITY` is 500 ms, so with 12-second slots the window of a block
of slot N ends at t = 24.5 s, counted from the start of slot N. A node MUST track the payload of every block that
passes `beacon_block`
gossip validation, and SHOULD track that of any other valid block, for example one fetched by a lookup.

For each tracked payload a node keeps three things: the valid chunks it holds; per peer, the chunks the peer is known to
hold ("those it announced in `have`, sent to the node, or received from the node"); and per peer, whether the peer is
known to track the payload, which is the case once the peer has sent any `ChunkMetadata` about it. The builder is a
special case: "Once the builder observes a beacon block containing its bid, it tracks the payload of the block with all
chunks valid."

When a node holds all 64 chunks, it concatenates them, deserialises the envelope, and runs the envelope checks of
EIP-7732, "with the root of the block in place of `envelope.beacon_block_root`, except for the signature and duplicate
envelope checks". If they pass, it records the payload in `seen.execution_payloads` and calls
`on_execution_payload_envelope` with the block root. If they fail, the payload is invalid, and "The node does not
penalize its peers for it", because every chunk was valid against the builder's commitment. A member of the Payload
Timeliness Committee sets `payload_present` according to when the envelope passed these checks.

Validation replaces gossipsub's. "_[IGNORE]_ means the node drops the message. _[REJECT]_ means the node drops the
message and SHOULD penalize the sender."

Table 34.5 - Validation rules of EIP-8411 over Waggle (PR #12671)

| Applies to | Result | Rule |
|---|---|---|
| every message | REJECT | well-formed: within the size limits, `objectID` 32 bytes, metadata deserialises, `pieces` decompresses and deserialises |
| every message | IGNORE | the node tracks the payload of the block with root `objectID` (otherwise: untracked, below) |
| every message | IGNORE | it arrived on the topic of the fork digest of the block's epoch |
| a chunk | REJECT | `chunk.index` < 64 |
| a chunk | REJECT | the sender has not sent this index of this payload before |
| a chunk | REJECT | the proof is valid against `block.body.signed_execution_payload_bid.message.payload_chunks_root` (a node that holds the chunk may compare bytes instead) |
| metadata | REJECT | `metadata.slot` equals `block.slot` |
| metadata | REJECT | `have` includes every chunk the sender announced before (it only grows) |
| metadata | REJECT | `request` includes none of the chunks the sender announced or sent |

Two exceptions keep information that a dropped message carries. First, `ChunkMetadata` about a payload the node does
not track yet is remembered, if its `slot` is the current or the previous slot: "Peers often track a payload before the
node has validated its block." The memory "MUST be bounded, for example to a few untracked payloads per peer", and if
the block stays unknown, the node SHOULD look it up by root from the peers that announced it. Lighthouse's prototype
remembers at most 4 unknown payloads per peer (`MAX_UNKNOWN_PAYLOADS_PER_PEER`) and looks the block up after 1 s
(`UNKNOWN_PAYLOAD_LOOKUP_DELAY`). Second, a chunk whose proof is valid may be used even if its message is dropped for
bad metadata: "the inclusion proof makes the chunk valid whoever sent it".

Chunks of untracked payloads are dropped, not buffered. Since honest peers send chunks only to nodes that announced the
payload, such a chunk is unexpected; the node SHOULD NOT penalise the sender if it stopped tracking recently, and MAY
penalise it slightly otherwise.

### 34.4.4 The dissemination rules

Here is the part that Waggle does not have and the binding must write. The parameters are in Table 34.6, copied from
the pull request. "They are not part of consensus, and nodes MAY use different values, though they SHOULD NOT use a
lower `PUSH_PEERS`, nor a different `MAX_REQUESTS_PER_PEER`, as it also limits the requests a peer has to serve."

Table 34.6 - Dissemination parameters of EIP-8411 over Waggle (PR #12671, recommended values)

| Name | Recommended value | Description (verbatim) |
|---|---|---|
| `PUSH_PEERS` | 2 | Number of peers each valid chunk is pushed to |
| `PUSH_PHASE` | 250 ms | Time after the first chunk of a payload arrives during which a node pushes its chunks |
| `ANNOUNCE_INTERVAL` | 50 ms | Time for which announcements of a payload can be held back to coalesce them |
| `MAX_REQUESTS_PER_PEER` | 1 | Maximum number of chunks requested from a peer at a time, beyond which the peer need not serve requests |
| `REQUEST_DELAY` | 100 ms | Time after a node starts tracking a payload before it requests missing chunks |
| `REQUEST_TIMEOUT` | 500 ms | Time after which a requested chunk can be requested again, not counting the time to send it |
| `REQUEST_TIMEOUT_PER_BYTE` | 16 µs | Time added to `REQUEST_TIMEOUT` for every byte of the chunk |
| `MAX_UNANSWERED_REQUESTS` | 1 | Number of requests a peer can leave unanswered before it is not sent requests anymore |

A node does four things with the payloads it tracks.

**Push.** "When a chunk becomes valid, the node SHOULD send it right away to `PUSH_PEERS` peers that are known to track
the payload and not known to hold the chunk, preferring those with the fewest pending messages." It MAY send to more.
If fewer such peers exist, it SHOULD push to further ones "as they start to track the payload", until the chunk has
gone to `PUSH_PEERS` peers. It MAY limit how many chunks of one payload it pushes to one peer; the text gives no number.
`PUSH_PHASE` after its first chunk of the payload became valid, the node stops pushing: its chunks "are then only
announced and served on request". "`PUSH_PHASE` does not apply to the builder."

**Announce.** The node "MUST send its `ChunkMetadata` to each peer when it starts tracking the payload, even if it holds
no chunk yet, and whenever its `have` changed since it last told that peer". It MAY coalesce the announcements of
chunks that become valid within `ANNOUNCE_INTERVAL`, but SHOULD NOT hold back the first announcement nor the one of its
last chunk, "after which peers stop sending chunks". When a peer sends its first `ChunkMetadata` about a payload, the
node MUST send its own again, because the peer dropped earlier messages while it did not track the payload.

**Request.** The node SHOULD request the chunks it lacks from peers that announced them, through `request`, with at most
`MAX_REQUESTS_PER_PEER` outstanding per peer. A chunk not received within `REQUEST_TIMEOUT` plus
`REQUEST_TIMEOUT_PER_BYTE` per byte SHOULD be requested again, possibly from another peer. The node SHOULD prefer peers
that answered, and MAY stop asking a peer that left `MAX_UNANSWERED_REQUESTS` requests unanswered "until the peer sends
it chunks it lacked". It SHOULD NOT request within `REQUEST_DELAY` after it starts tracking.

**Serve.** The node "MUST send requested chunks it holds right away, unless it pushed them to the requester before". It
need not serve more than `MAX_REQUESTS_PER_PEER` requests of one peer at a time.

Finally, four MUST NOTs protect a node from its peers' penalties: never send a chunk of a payload the peer sent no
`ChunkMetadata` about; never send a peer the same chunk twice; never request a chunk from a peer it announced or sent
that chunk to; never remove a chunk from `have`.

> **Example.** How long until a chunk may be requested again? For a full chunk of 163,840 bytes:
> 500 ms + 163,840 × 16 µs = 500 + 2,621 = 3,121 ms. For a 16,384-byte chunk of a 1 MiB payload:
> 500 + 262 = 762 ms. The per-byte term is an assumed sending rate: 1 byte per 16 µs is 8 bits per 16 µs, which is
> 0.5 Mbit/s. Lighthouse's code comment says the same: it "allows for 0.5 Mbit/s, which makes 1.5 s for the chunks of a
> 4 MB payload" (62,500 bytes per chunk: 500 + 1,000 = 1,500 ms).

### 34.4.5 One payload, from the builder through Carol to Bob

Now follow one payload. The values below are assumptions chosen for the arithmetic, not measurements:

- Slot N, Gloas timing (Chapter 16): the proposer publishes its block at t = 0 s; the payload is due at 6 s.
- A 1 MiB envelope: 64 chunks of 16,384 bytes, `PayloadChunk` 16,581 bytes before compression.
- The builder is a data-centre node in Frankfurt with 1 Gbit/s. Carol is the home node in Lisbon, 100 Mbit/s down and
  20 Mbit/s up. Bob is another home node.
- One-way latency 75 ms between any two of them (the middle of the reference network's 50-100 ms). Each node has 16
  peers on the topic, as in the simulations quoted in Section 34.4.7. Real nodes keep more connections, and the binding
  uses all peers that subscribed to the topic.
- The builder validates the block at 0.30 s, Carol at 0.40 s, Bob at 0.60 s. Nodes validate a block at different times;
  that is the point of the tracking rule.

Before the slot, the builder computed the 64 chunks and their Merkle root and put the root in its bid. The bid crossed
the gossipsub bid topic. Under the Waggle text, Carol and Bob cannot use the bid for chunks yet: a chunk is checked only
against the bid inside a validated block. Long before, at connection time, every pair of peers opened its topic streams
and sent `TopicSubscription` with the 43-byte topic ID, once.

Figure 34.3 - One payload under EIP-8411 over Waggle (PR #12671); times in s from the start of slot N, assumptions
in the text

```mermaid
sequenceDiagram
    participant Bu as Builder<br/>(Frankfurt, 1 Gbit/s)
    participant Ca as Carol<br/>(Lisbon, 20 Mbit/s up)
    participant Bo as Bob
    Note over Bu: 0.300 validates block,<br/>tracks with 64 valid chunks
    Bu->>Ca: ChunkMetadata have=all<br/>(61 B to each peer)
    Note over Ca: 0.375 not tracking yet:<br/>remembers it
    Note over Ca: 0.400 validates block, tracks,<br/>knows builder holds all
    Ca->>Bu: ChunkMetadata have=none
    Ca->>Bo: ChunkMetadata have=none
    Note over Bo: Bob not tracking yet:<br/>he remembers it
    Note over Bu: 0.475 Carol tracks:<br/>resend own metadata,<br/>push chunks
    Bu->>Ca: PayloadChunk × up to 16<br/>(2 ms on 1 Gbit/s)
    Note over Ca: 0.500 REQUEST_DELAY over
    Note over Ca: 0.550 first chunk valid:<br/>PUSH_PHASE until 0.800,<br/>push each to 2 trackers
    Note over Bo: 0.600 Bob validates
    Bo->>Ca: ChunkMetadata have=none
    Note over Ca: 0.675 Bob tracks:<br/>resend own
    Ca->>Bo: ChunkMetadata have={..}
    Note over Bo: 0.700 REQUEST_DELAY over
    Bo->>Ca: ChunkMetadata request={c}
    Note over Ca: 0.775 serve chunk c at once
    Ca-->>Bo: PayloadChunk c
    Note over Ca: 0.800 PUSH_PHASE over:<br/>announce and serve only
    Note over Bo: ... Bob holds 64
    Bo->>Ca: ChunkMetadata have=all<br/>(not held back, peers stop)
    Note over Bu,Bo: 24.5 tracking window of the payload<br/>ends at every node
```

Each note gives a time and what the node under it does or learns at that time. The dashed arrow is the chunk that
Carol serves on Bob's request; every other arrow is a message that its sender sends on its own.

Read the steps one by one.

1. **t = 0.300 s, the builder.** It sees its bid in a validated block, so it tracks the payload with all 64 chunks
   valid. It MUST announce to each peer: `ChunkMetadata{slot: N, have: all 64, request: none}`, 61 bytes per peer. It
   cannot push yet: no peer has said it tracks the payload, and sending a chunk to such a peer is forbidden.
2. **t = 0.375 s, Carol.** The builder's announcement arrives. Carol has not validated the block, so she does not track
   the payload and IGNOREs the message. But its slot is the current slot, so she SHOULD remember it.
3. **t = 0.400 s, Carol.** She validates the block and starts tracking. The remembered announcement now counts: the
   builder tracks the payload and holds all 64 chunks. Carol announces `have: none` to all 16 peers. Her
   `REQUEST_DELAY` runs until 0.500 s.
4. **t = 0.475 s, the builder.** Carol's first announcement arrives. Two rules fire. The builder MUST send its own
   metadata to Carol again. And Carol is now a peer that tracks the payload and is not known to hold any chunk, so the
   builder pushes. Each chunk goes to 2 peers, and the builder is exempt from the push phase, so it pushes each chunk as
   soon as there are trackers to take it. If it limits pushes per peer, as Lighthouse does with `MAX_PUSH_SHARE` = 2
   (at most twice a peer's even share of the pushes), the even share with 16 peers is 64 × 2 / 16 = 8 chunks, and Carol,
   among the first trackers, gets at most 16. At 1 Gbit/s, 16 chunks of 16,581 bytes take 16 × 16,581 × 8 / 10⁹ ≈ 2 ms
   to send.
5. **t = 0.500 s, Carol.** Her request delay is over. She may now ask announcers for chunks she lacks, one at a time per
   peer. A request to the builder for a chunk it already pushed to her is not served ("unless it pushed them to the
   requester before"); the push answers it.
6. **t ≈ 0.550 s, Carol.** The first pushed chunk arrives (75 ms latency plus about 1.3 ms on her 100 Mbit/s
   downlink: 16,581 × 8 / 10⁸). It passes the proof check against the root in the block's bid. Her push phase starts
   and runs until 0.800 s. She pushes the chunk to 2 peers that track the payload and are not known to hold it,
   preferring those with the fewest messages queued. Her uplink is the bottleneck: one chunk copy takes
   16,581 × 8 / (20 × 10⁶) ≈ 6.6 ms, so pushing 16 chunks twice keeps it busy for 32 × 6.6 ≈ 212 ms. She announces her
   growing `have` to all peers; she may coalesce the changes of up to 50 ms (`ANNOUNCE_INTERVAL`) into one
   announcement.
7. **t = 0.600 s, Bob.** He validates the block, starts tracking, and announces `have: none` to his peers. Any
   announcements Carol sent him before now count.
8. **t = 0.675 s, Carol.** Bob's first announcement arrives. She MUST resend her own metadata to him. Bob is now a
   tracker. Chunks that become valid at Carol from now on can be pushed to him; chunks she has already pushed to 2 peers
   are not pushed again.
9. **t = 0.700 s, Bob.** His request delay is over. From each peer whose `have` shows chunks he lacks, he requests one.
   With 16 announcing peers he can have 16 requests in flight.
10. **t = 0.775 s, Carol.** Bob's request for chunk c arrives. She MUST serve it right away. On her uplink it waits
    behind the pushes she has queued.
11. **t = 0.800 s, Carol.** Her push phase ends. From now on she only announces and serves requests.
12. **Later, Bob.** He holds all 64 chunks, rebuilds the envelope, runs the EIP-7732 checks, and announces
    `have: all` at once, after which his peers stop sending him chunks. If Bob sits on the Payload Timeliness
    Committee, his `payload_present` vote depends on when the envelope passed the checks, against the 6-second payload
    deadline of Gloas.
13. **t = 24.5 s, everyone.** The tracking window ends. A node that missed the payload in slot N could still get it over
    Waggle during slot N + 1, which is when it needs the payload to import the next block.

Two pieces of arithmetic explain the shape of this schedule.

**The pull rate is bounded by the number of announcers.** With `MAX_REQUESTS_PER_PEER` = 1, Bob has at most one request
outstanding per peer. Each request costs at least one round trip plus the chunk's transfer on the server's uplink:
2 × 75 ms + 6.6 ms ≈ 157 ms from a home server. If Bob had to pull all 64 chunks:

```text
16 announcing peers:  64 / 16 = 4 rounds x 157 ms = 0.63 s
 8 announcing peers:  64 /  8 = 8 rounds x 157 ms = 1.26 s
 4 announcing peers:  64 /  4 = 16 rounds x 157 ms = 2.51 s
```

So the push phase must deliver most chunks, and the pulls fill the gaps. The limit has a reason ("Why serving is
limited per peer"): without it, a peer that requests every chunk at once could make a node queue a whole payload for
it. Lighthouse's code adds a second reason: the limit "Bounds the load on the publisher, which every peer hears from
first".

**The builder's upload is fixed by `PUSH_PEERS`.** Every chunk goes to 2 peers: 128 chunk copies, about
128 × 16,581 = 2.1 MB per payload of 1 MiB before compression, plus the requests it serves. At 1 Gbit/s that is
about 17 ms of uplink; for a builder at home with 20 Mbit/s it is about 0.85 s.

> **Example.** How much control traffic does Bob send? One announcement when he starts tracking, then at most one per
> 50 ms while chunks arrive, then the final one. If his chunks arrive over 400 ms, that is at most 1 + 8 + 1 = 10
> announcements per peer, 10 × 16 × 61 bytes ≈ 9.8 kB, plus his requests, which are also `ChunkMetadata` messages of
> 61 bytes. Against a 1 MiB payload this is about 1 %. Gossipsub's control traffic for 64 chunk messages is of the
> same order: IDONTWANTs alone, one 20-byte message ID per chunk to each of 8 mesh peers, are 64 × 8 × 20 = 10,240
> bytes, before any IHAVE. The difference is not the bytes but the content: one 24-byte bitmap tells a
> peer everything Bob holds and wants.

### 34.4.6 The two texts side by side

Table 34.7 follows the same payload through both versions of the EIP.

Table 34.7 - One payload under the gossipsub text and under the Waggle text of EIP-8411

| Step | Gossipsub text (master) | Waggle text (PR #12671) |
|---|---|---|
| Builder publishes | when it sees its bid in a block; 64 messages on the chunk topic to its mesh (or all peers with flood publishing, Chapter 20) | when it sees its bid in a block; announces first, pushes each chunk to 2 peers as they start to track |
| A relay can check a chunk | as soon as it has seen the bid on the bid topic, possibly before the block | only after it has validated the block |
| A relay forwards a chunk | "immediately", to its mesh peers (D = 8) | right away, to 2 tracking peers that lack it, during its 250 ms push phase only |
| Holdings are told by | IDONTWANT and IHAVE, one chunk ID at a time | one `have` bitmap, at most every 50 ms |
| A missing chunk comes by | IHAVE/IWANT in the heartbeat | a `request` bitmap, one chunk per peer at a time, after 100 ms |
| Retry | a later IHAVE from another peer; broken IWANT promises are penalised (Section 20.3.5) | after 500 ms + 16 µs per byte, possibly from another peer |
| Duplicates | up to about D copies per chunk, fewer with IDONTWANT | pushes and pulls can cross; no copy is sent twice to the same peer |
| Chunks of unknown blocks | MAY be queued, then revalidated | dropped; the metadata is remembered |
| Envelope authenticated by | builder's signature on the envelope | bid signature through `payload_chunks_root` |
| Penalties | gossipsub score | REJECT "SHOULD penalize"; no score function |
| Deployment | fork (the old topic is removed) | fork (the gossipsub topic is removed and every node must run Waggle) |

The table shows where the two texts really differ. The carrier changes, but the larger changes are rules: who is
allowed to receive a chunk, for how long a node pushes, and how missing chunks are fetched. Those rules are EIP-8411's,
not Waggle's. Section 34.7 returns to this.

> **Design decision: push only to peers that track the payload, and verify only against the block's bid**
>
> - **The question.** May a node send chunks to a peer that has not yet validated the block, and may a node check
>   chunks against a bid it saw before the block arrived?
> - **The options.** (a) The gossipsub text: verify against any bid accepted on the bid topic, forward at once, buffer
>   chunks of blocks not yet seen. (b) The Waggle text: a node announces when it starts tracking, peers push only to
>   announced trackers, and chunks are checked only against the bid in a validated block. (c) Push to anyone and let
>   receivers drop what they cannot check.
> - **The choice and the reason.** (b), in PR #12671. "Nodes validate a beacon block at different times, and a node
>   cannot verify a chunk before it knows the bid of the block. A node that received chunks earlier would have to buffer
>   them unverified, with bounds on the buffer and penalties for chunks of blocks that never arrive, or drop them and
>   fetch them again." Remembering early announcements "lets the node push to these peers as soon as it tracks the
>   payload, rather than once they sent it again". It also answers the single-piece question of Section 34.3.3 for this
>   object: nothing is pushed blind.
> - **If we had chosen differently.** The Rationale states the cost of (b) itself: "The cost is the delay until the
>   announcement of a node reaches its peers": one block validation plus one one-way latency before the first push, 75
>   ms in our example, at every hop. With (a), chunks could flow before the block is validated, but every node needs a
>   bounded buffer of unverified chunks and rules for punishing chunks of blocks that never come; the gossipsub text
>   bounds it by the bids per slot. With (c), honest nodes would waste upload on chunks that receivers must drop.
> - **Status.** Proposed in an open draft pull request. Csaba Kiraly's review found a related gap: a
>   set of proof-valid chunks "can count for `payload_present` if received in time ... and then fails the commitment
>   check at import". He asked that the commitment check move to the checks that replace the signature check.

> **Design decision: push a little, then pull, with these numbers**
>
> - **The question.** Given a carrier that lets a node push chunks, announce bitmaps and request chunks, how many peers
>   should each chunk be pushed to, for how long, and how should missing chunks be requested?
> - **The options.** (a) Push every chunk to many peers (gossipsub's D = 8, or the first Rust crate's fanout of 50). (b)
>   Pull only: announce and let peers ask. (c) Push each chunk to 2 trackers during 250 ms, announce in batches of
>   50 ms, request one chunk per peer after 100 ms, re-request after 500 ms plus 16 µs per byte (PR #12671). (d) Leave
>   the schedule to each node and only recommend one (PR #12674, Section 34.4.7). (e) A different schedule: SEACAST's
>   tiers (Chapter 35).
> - **The choice and the reason.** (c), in PR #12671. The Rationale argues the parts: a per-peer push limit, because
>   without it "the first `PUSH_PEERS` peers to track it" would get everything; the end of pushing, because "After
>   `PUSH_PHASE`, most peers have already requested the chunks they lack, so pushing them would send them twice"; the
>   builder's exemption, because it "holds every chunk before any of its peers tracks the payload"; the serve limit,
>   because it "bounds what it has queued for a peer". Lighthouse's code adds the only quantitative reason given:
>   for `REQUEST_DELAY`, "In simulations, 100 ms made small payloads arrive as fast as `PUSH_PEERS` 10 did, and cost
>   payloads of 1 MB and more little". Those simulations were not published.
> - **If we had chosen differently.** With (a), every relay uploads 8 copies of each chunk, and a home relay cannot
>   carry a 2 MB payload that way inside the Gloas window (Chapter 16: 8 × 0.8 s = 6.4 s of uplink). With (b), every
>   chunk costs a round trip at every hop, which a Lighthouse developer called "strictly worse" when the network is not
>   congested (Section 20.7.4). Against (c) itself, Csaba Kiraly reported from his re-implementation that,
>   on an all-home network, "54 % of the chunks become valid at a node after its 250 ms push phase", that "47 % of the
>   chunks sent are answers to requests, one at a time per peer", and that "44 % of the chunks sent arrive as
>   duplicates"; and that none of the single changes he tried in his toy simulator, with one seed (an unlimited push
>   phase, no request delay, no batching, more requests per peer) closed the gap to his own schedule. The builder's
>   per-peer push limit is not given a number (a MAY): Lighthouse uses twice the even
>   share; Csaba's toy simulator used 4.
> - **Status.** Proposed. The values are recommendations "not part of consensus"; no simulation by
>   the pull request's author was published.

### 34.4.7 Review, counter-proposals and the neighbours

The review of PR #12671 raised three kinds of points, all by 27 November.

**Questions of form.** Aarsh Shah of Prysm asked on 19 November: "Okay so we agree that Waggle will depend on libp2p
streams and not QUIC streams, right ?" Daniel answered on 27 November: "Yes, waggle builds upon libp2p and does not care
about the underlying transport." Aarsh also asked why `ChunkIndex` became `uint8` (answered above), why the textual
definition of `payload_chunks_root` was dropped (unanswered), and suggested linking the progressive-container EIP
instead of explaining it. He wanted the benefits written down: "reduced chatter/bandwidth usage (as no more control
messages) and better de-dup".

**Correctness.** Csaba Kiraly listed four points on 19 November. (1) The commitment check comes after the envelope
already counts for `payload_present`, as in the box above. (2) "A self-build's bid signature is the point at
infinity", so the sentence that the bid signature authenticates the envelope holds only for builders; for a self-build
it is the proposer's signature on the block. (3) The new root adds 32 bytes to the bid, so the networking limit
`MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` must grow from 196,932 to 196,964 bytes. (4) The new response type adds 36
bytes to the envelope (by our count, the 32-byte root and a 4-byte SSZ offset), so the version-2 responses need a
limit of `MAX_PAYLOAD_SIZE + 36`. None of the four has been fixed in the pull request.

**A different schedule on the same carrier.** Csaba began his review with the sentence that sums up this chapter: "As
agreed, Waggle fits EIP-8411 well as its low-level transport, but I don't think it fits as protocol logic." He stacked a
draft on top, ethereum/EIPs PR #12674 (described here at its head of 10 December 2026, `921fae2`). It changes three
things. It adds a chunking descriptor and rate-1/2 Reed-Solomon coding, which Chapter 35 explains. It replaces #12671's
messages by SEACAST's: `Have` says what a node holds or offers, `Want` asks, and `Graft` and `Prune` form a relation of
about 8 peers. And it replaces #12671's schedule by SEACAST's, as a recommendation only: whom a node pushes to, when it
announces and whom it asks "are scheduling choices. The rules below recommend them, following SEACAST, and a node MAY
choose differently". `MAX_REQUESTS_PER_PEER` becomes the number of requests every node serves at least. Reserved flag
bits and message kinds let later mechanisms work without a new topic. In other words: the binding keeps the wire and the
validity rules fixed and makes the policy replaceable.

**The comparison with SEACAST.** SEACAST, the broadcast protocol that Csaba Kiraly developed from his studies of
EIP-8411, is the subject of Chapter 35. It is a dissemination schedule, and it has its own Waggle binding; Csaba
proposed it, as "SEACAST Tier 3 with cards 7 to 11", as the recommended schedule of EIP-8411 in place of #12671's push
phase and request rules. For payloads, one comparison was run on the same carrier: in SEACAST's research harness, with
go-waggle and 16 connections per node, 100 nodes on an all-home network ("every node has 50/100 Mbit/s"), 1 MiB payloads
and 10 seeds, the 99th percentile of the time to hold enough chunks was **985 ms for #12671's rules against 556 ms for
SEACAST's tier 4**, with 1.36 MiB and 1.23 MiB received per node and payload (comment on PR #12671, 19 November 2026).
Read it with its caveats: the numbers are "preliminary"; the harness is not public; #12671's rules ran in the opponent's
own re-implementation ("If I've misread any of this PR's rules in our implementation, tell me and I'll rerun"), on all
16 connections, while SEACAST pushed within a mesh of about 8; every node tracked the payload from 500 ms before the
builder published, which removes the block-validation delay of Section 34.4.5; and the builder pushed with no per-peer
limit. Daniel Knopik has published no counter-numbers on the pull request. A second same-carrier
comparison, made by another author on proofs instead of payloads, put SEACAST behind (Section 34.6.7).

**Wildcomb against #12671.** Csaba Kiraly calls the design of PR #12674 **Wildcomb**. He measured it against #12671 in
a larger set-up (note "Wildcomb and #12671", 3 December 2026). In Wildcomb the payload is coded at rate 1/2, so any
half of the chunks rebuilds it. Each node keeps a push relation of about 8 random peers and pushes each new chunk to
relation peers until 2 of them hold it, for as long as the payload spreads. It offers new chunks to other peers at a
700 ms heartbeat and requests the rarest chunks first, one request per peer at a time. This time #12671 did not run in
Kiraly's own re-implementation: it ran as Lighthouse's code, ported into ec-sim, a simulator for EIP-8411 by Kamil
Salakhiev that runs real rust-libp2p stacks over QUIC in Shadow. The payload was 1 MiB, on 512 nodes with a home
builder on a 25 Mbit/s uplink, and on a map of 928 and 3,713 nodes with a builder in a data centre. At the median node
Wildcomb took 29 to 39 % less time than #12671, and at the 99th percentile 0.3 to 0.65 s less. The price was upload: a
node sent 1.5 to 2 payloads under #12671 and 2 to 3 under Wildcomb, as seacast-rs (SEACAST's Rust implementation) runs
it. With a second implementation, seacast-go, set so that no node pushes, the median node was 0.3 to 0.6 s sooner than
under #12671, with 26 to 43 % fewer bytes; for example 1,049 ms and 1.15 payloads against 1,633 ms and 1.56 payloads
with the home builder. The note names its limits: seacast-rs departs from the revision it measures (its data-centre
nodes "push each chunk to six relation peers instead of two", and it keeps many requests open to one peer); coding
costs no CPU time in Shadow; every node knows the block from the start; reruns over ten seeds were announced. The runs
and the note are the SEACAST author's, published under his account; only the simulator, ec-sim, is Kamil Salakhiev's.

## 34.5 The vote binding: EIP-8334 over Waggle

The second binding carries a different kind of object. In EIP-8334, "Bundled Attestation Propagation", the object is
"the set of attestations for a slot, and each attestation is a piece". The pieces are not slices of anything. They are
small, signed by different validators, created at different places, and most of them share one `AttestationData`.

### 34.5.1 From partial messages to Waggle

Sukun Tarachandani and Raúl Kripalani wrote EIP-8334 (created 6 July 2026) for today's BLS attestations, with decoupled
consensus as the target (Chapter 31). The text lives in ethereum/EIPs PR #11905, opened on 9 July 2026 and still open on
27 November. Its history has four commits. The first three (from April to 18 August 2026) bundle attestations over
gossipsub partial messages. The fourth, `f7f0cfb` on 29 October 2026, is titled "Update EIP-8334: use waggle instead of
gossipsub partial messages". It is the head of the pull request, so **the Waggle text is the version under review**, not
a side branch.

Sukun presented the partial-messages version on the peer-to-peer call of 29 July 2026. Its selling point was
deployment: partial messages give "this nice deployment strategy that we don't need any fork, and each client can ship
it independently". He had tried a custom protocol too: "with the custom protocol, I was able to see better… 20% better
tail latency. Now, all that protocol had different from partial messages is, like, this… Tight control over the queue
of outbound messages". He set it aside because "post-I-Star, we anyway need PQ signatures, which would, like, require
something very different". On 21 October, presenting simulations of decoupled consensus, he said: "this is based on
partial messages. We are porting it to Waggle, but I think the numbers would be even better on Waggle, because it gives
you slightly more control to the application." Eight days later the Waggle commit was pushed.

The status is simple now. EIP-8334 is an open pull request (#11905) in no fork. It was Considered for Inclusion in
Hegotá from 29 October 2026, the day of the Waggle commit, and declined on 10 December. On the October call Sukun had
said: "currently the EIP uses partial messages. I have modified the EIP to also work over Waggle" (transcript). The
variant with partial messages lives on as an open pull request to the consensus specifications (#5464). An EIP editor
blocked the merge on form: a link to ethresear.ch fails the EIP linter, and RFC 2119 words appear outside the
Specification (among them the bridging MUST of Section 34.5.3).

Izar would gain little from it. PQ Orbit has 256 votes per slot, and with hash-based signatures a bundle saves only
about 5 % of the bytes (Table 34.8).

### 34.5.2 Containers and sizes

The two containers are the same in both versions.

```python
class AttestationBundle(Container):
    committee_index: CommitteeIndex
    attestation_data: AttestationData
    attester_indices: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE]
    signatures: List[BLSSignature, MAX_VALIDATORS_PER_COMMITTEE]

class CommitteeAttestationPartsMetadata(Container):
    committee_index: CommitteeIndex
    available: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE]
    requests: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE]
```

An **`AttestationBundle`** holds attestations "from one committee sharing the same `attestation_data`";
`signatures[i]` belongs to validator `attester_indices[i]`, and no validator appears twice.
`MAX_ATTESTATIONS_PER_BUNDLE` is 50. A **`CommitteeAttestationPartsMetadata`** lists, for one committee, the validators
whose votes the sender holds (`available`) and those it wants (`requests`). It carries no attestation data, because
"the slot is the object identifier and a validator attests at most once per slot, so `(slot, validator_index)` fully
identifies an attestation". The EIP stresses: "This is not signature aggregation. Signatures remain separate and
bandwidth is saved by deduplicating attestation data."

The EIP gives no byte counts. We compute them from the phase0 types: `CommitteeIndex` and `ValidatorIndex` 8 bytes,
`AttestationData` 128 bytes, `BLSSignature` 96 bytes, and a 4-byte SSZ offset for each list. A bundle of n votes is
8 + 128 + 8 + n × (8 + 96) = 144 + 104 n bytes. Today's `SingleAttestation` is 8 + 8 + 128 + 96 = 240 bytes.

Table 34.8 - Size of n attestations as single messages and as one bundle (our arithmetic; post-quantum columns with
the 2,264-byte signature of the `pq` branch since 15 December 2026)

| n | n × `SingleAttestation` | `AttestationBundle` | saving | with 2,264-byte signatures: singles | bundle | saving |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 240 B | 248 B | -3 % | 2,408 B | 2,416 B | -0.3 % |
| 4 | 960 B | 560 B | 42 % | 9,632 B | 9,232 B | 4.2 % |
| 10 | 2,400 B | 1,184 B | 51 % | 24,080 B | 22,864 B | 5.0 % |
| 20 | 4,800 B | 2,224 B | 54 % | 48,160 B | 45,584 B | 5.3 % |
| 50 | 12,000 B | 5,344 B | 55 % | 120,400 B | 113,744 B | 5.5 % |

With a post-quantum signature of σ bytes, a single attestation is 240 − 96 + σ bytes and a bundle of n votes
144 + n × (8 + σ) bytes. At σ = 2,264: singles 2,408 n bytes, a bundle 144 + 2,272 n bytes.

The left half matches what was said on the calls. Sukun on 29 July: "as soon as you bundle 4, you get almost 45% of
savings here. And in my simulations, we bundle up to 10 most of the times." On 21 October: "4 attestations, that would
have taken 960 bytes, now take 552 bytes". The 960 bytes are 4 × 240. The 552 bytes do not match the EIP's
container, which is the same in the partial-messages and the Waggle versions: its SSZ encoding for 4 votes is
8 + 128 + 2 × 4 + 4 × 8 + 4 × 96 = 560 bytes, as in Table 34.8. The 552 bytes are exactly that count without the two
4-byte list offsets; the transcript does not say how the figure was obtained. A bundle of one vote is 8 bytes *larger*
than a single attestation, so bundling pays only where votes meet.

The right half is a hypothetical. EIP-8334 is written for BLS. If the same layout carried leanXMSS signatures of 2,264
bytes (Chapter 26, Section 26.8.4), the shared 128-byte `AttestationData` would be only 128 / 2,408 ≈ 5.3 % of each
vote, and so would the saving: 5.3 % for a bundle of 20.
Kamil Salakhiev said it on 18 November: "EIP8334 saves a lot of bandwidth because we have this, We basically have the
same attestation data, but we, like, have multiple signatures attached. But with large signatures, this doesn't really
save much." Chapter 28 (Section 28.8.6) made the same point.

> **Example.** Metadata for a whole committee. With 384 members all present, one `CommitteeAttestationPartsMetadata`
> with an empty `requests` list is 8 + 4 + 4 + 384 × 8 = 3,088 bytes, about 13 times the size of one single
> attestation. The EIP allows deltas: "The available set only grows, so a node MAY advertise to a peer only the
> attestations it has not advertised to that peer before." A delta of 20 new validators is 8 + 8 + 20 × 8 = 176 bytes.

### 34.5.3 The mapping onto Waggle and the rules

"Each `beacon_attestation_{subnet_id}` gossipsub topic has a waggle topic with the same name." The three fields are:

```protobuf
message ObjectPieces {
  // slot, little-endian uint64
  required bytes objectID = 2;
  // SSZ-encoded CommitteeAttestationPartsMetadata
  optional bytes piecesMetadata = 3;
  // SSZ-encoded AttestationBundle
  optional bytes pieces = 4;
}
```

(The EIP writes each comment at the end of its line; we moved them above to fit the page. The field numbers and the word
`required` come from the August draft of Waggle; the merged text differs in both, Section 34.2.4.)

The object ID is 8 bytes. `attestation_data.slot` in a bundle MUST equal it. The text names the encoding as SSZ and
does not mention Snappy compression, unlike the gossipsub topics' `ssz_snappy`. It does not give the full topic string,
with or without a fork digest.

Table 34.9 - Configuration parameters of EIP-8334 over Waggle ("RECOMMENDED. Nodes MAY use other values")

| Name | Value | Description (verbatim) |
|---|---|---|
| `ATTESTATION_BUNDLE_TICK_INTERVAL` | 20 ms | Interval at which a node pushes new attestations |
| `ATTESTATION_PUSH_FACTOR` | 8 | Number of peers that get each new attestation |
| `ATTESTATION_METADATA_ADVERTISE_FACTOR` | 2 | Number of random peers that get metadata in each advertise interval |
| `ATTESTATION_METADATA_ADVERTISE_INTERVAL` | 100 ms | Interval between metadata advertisements |

The protocol has three rules, introduced by one sentence: "Attestations are small, so a node eagerly pushes them."

1. "Every `ATTESTATION_BUNDLE_TICK_INTERVAL`, the node pushes its new attestations to `ATTESTATION_PUSH_FACTOR` random
   peers." It SHOULD bundle attestations with the same `(committee_index, attestation_data)`, SHOULD NOT send the same
   attestation to a peer twice, and MUST NOT exceed 50 per bundle.
2. "Every `ATTESTATION_METADATA_ADVERTISE_INTERVAL`, the node advertises its available attestations to
   `ATTESTATION_METADATA_ADVERTISE_FACTOR` random peers, one `CommitteeAttestationPartsMetadata` per committee". It MAY
   send only the part not yet advertised to that peer.
3. "On receiving `CommitteeAttestationPartsMetadata`, the node requests the attestations it lacks via the `requests`
   field".

Two more rules protect against a cheap attack. A node "MUST NOT deduplicate unvalidated attestations by
`(slot, validator_index)` alone — an invalid signature would suppress a later valid one"; before validation the identity
includes the data and the signature. After one vote of a validator for a slot has passed validation, further ones "MAY
be dropped". Validation is today's: "Each attestation in an `AttestationBundle` is validated individually under the
existing `beacon_attestation_{subnet_id}` gossip conditions. A node forwards only attestations that pass validation."

Deployment differs from the payload binding. "Support is negotiated with the waggle protocol ID `/waggle/1.0`. Upgraded
nodes MUST support both waggle and gossipsub, and MUST forward valid attestations between the waggle and
`beacon_attestation_{subnet_id}` gossipsub topics". Because metadata uses validator indices, the same identifier that
`SingleAttestation` carries, "bridging between the two propagation paths is field copying".

### 34.5.4 One bundle of votes, from Alice through Carol to Bob

Again the values are assumptions for the arithmetic. Alice runs a validator in committee c of slot N, which maps to
subnet s; Carol and Bob are subscribed to the Waggle topic of subnet s. One-way latency is 75 ms. Gloas timing applies:
attestations are due at 3 s, aggregates at 6 s (Chapter 16).

Figure 34.4 - One vote and one bundle under EIP-8334 over Waggle; times in s from the start of slot N, assumptions
in the text

```mermaid
sequenceDiagram
    participant Alice as Alice's node
    participant Carol
    participant Bob
    Note over Alice: 3.000 signs her vote
    Note over Alice: 3.010 tick: push new votes
    Alice->>Carol: bundle{c, data, [a]}<br/>248 B + 15 B framing
    Note over Alice,Carol: and to 7 other random peers,<br/>one vote: no saving
    Note over Carol: 3.085 validates a, it holds<br/>11 more new votes of c
    Note over Carol: 3.100 tick: one bundle of 12
    Carol->>Bob: bundle{c, data, 12 votes}<br/>1,392 B, to 8 random peers
    Note over Carol: 3.1xx advertise timer:<br/>2 random
    Carol->>Bob: meta{c, available=[180 idx]}<br/>1,456 B
    Note over Bob: 3.2xx Bob lacks v1, v2
    Bob->>Carol: meta{c, requests=[v1, v2]}
    Carol-->>Bob: bundle{c, data, [v1, v2]}<br/>352 B
    Note over Bob: Bob bridges every valid<br/>vote to gossipsub peers<br/>as SingleAttestation
    Note over Alice,Bob: 6.000 aggregates due
```

As in Figure 34.3, each note gives a time and what the node under it does; the dashed arrow is the bundle that
Carol sends because Bob requested it.

1. **t = 3.000 s.** Alice's node produces her vote.
2. **t = 3.010 s.** At its next tick (every 20 ms) the node pushes its new attestations to 8 random peers. It holds only
   Alice's vote for this committee, so the bundle has one vote: 248 bytes. In a Waggle frame with the 8-byte object ID
   that is (1 + 1 + 8) + (1 + 2 + 248) = 261 bytes, plus a 2-byte length prefix: 263 bytes, sent 8 times.
3. **t = 3.085 s.** Carol receives it and validates the signature under today's gossip rules. In the last 20 ms she
   also received 11 other new votes of committee c with the same data.
4. **t = 3.100 s.** At her tick, Carol pushes her new attestations to 8 random peers as one bundle of 12 votes:
   144 + 12 × 104 = 1,392 bytes, against 12 × 240 = 2,880 bytes as single attestations. She SHOULD NOT send a vote to a
   peer twice, so she leaves out what she sent that peer before. The text says "random peers"; it does not say to skip
   peers known to hold the votes. Prysm's prototype does skip them: its code pushes "at once to PushPeers peers that do
   not have it".
5. **Within 100 ms.** Carol's advertise timer picks 2 random peers; say Bob is one. She sends one metadata message per
   committee she holds votes for. If she holds 180 votes of committee c, the metadata is 8 + 8 + 180 × 8 = 1,456 bytes;
   later advertisements to Bob may carry only the new indices.
6. **Bob.** He compares `available` with his own set and lacks validators v1 and v2. He answers with metadata whose
   `requests` lists them (and which MAY also carry his own `available`). Carol answers with a bundle of the two votes:
   144 + 2 × 104 = 352 bytes.
7. **Bob, bridging.** Bob runs both protocols. Every valid vote he received over Waggle he forwards on the gossipsub
   topic `beacon_attestation_s` as a `SingleAttestation` to peers that speak only gossipsub, and votes from gossipsub go
   the other way.
8. **By t = 6 s.** The committee's aggregators must have collected enough votes; aggregation itself is unchanged.

What the text does not say is as instructive as what it says. It sets no request timeout and no retry, does not say
how many peers may be asked for the same vote, and gives no retention rule ("Retention and expiry of received
attestations are left to the consensus specifications"). Prysm's prototype (sukunrt/prysm, branch `eip-8334-waggle`,
29 October 2026, on go-waggle) fills these gaps with its own constants: at most 2 open requests per vote, a 500 ms
request timeout, advertisement of a vote only during 3 s after it arrived, a tombstone after 6 s, at most 2 votes kept
per validator so that a double vote reaches slashers, and at most 2,048 indices per metadata message. It also adds a
`data_root` field to the metadata container and keys votes by `(data root, validator)`: **the prototype diverges from
the EIP on the wire**. Its push and advertise defaults match the EIP (8 peers every 20 ms, 2 peers every 100 ms).

> **Example.** The load on one subnet. With about 384 votes per committee, single attestations carry
> 384 × 240 = 92,160 bytes per copy. If bundles average 10 votes, as in Sukun's simulations, about 38 bundles of 1,184
> bytes carry about 45,500 bytes: half. The number of copies is another matter. Each node pushes each new vote to 8
> random peers, the same number as gossipsub's mesh degree D = 8, so a node can receive each vote several times. The
> EIP gives no copy count. Chapter 36 examines what copies and queues cost when the votes are post-quantum.

> **Design decision: what the vote binding pushes and what it announces**
>
> - **The question.** For small pieces created at many places at once, what should be pushed, to whom, and how should
>   nodes repair what was missed? Decided by the EIP's author between July and October 2026.
> - **The options.** (a) Partial messages (EIP-8334 from April to 29 October, last revised 18 August): push all
>   attestations to the gossipsub mesh every 20 ms, advertise metadata "When gossipsub emits gossip for a group" (on
>   the heartbeat), and discard requests that cannot be served at once ("Requests ... are not persistent"). (b) Waggle
>   (since 29 October): push new attestations to 8 random peers every 20 ms, advertise to 2 random peers every 100 ms,
>   request what is missing. (c) A custom protocol with full control of the outbound queue, for which Sukun's
>   simulations showed "20% better tail latency" (call of 29 July). (d) Bitmaps of committee positions instead of
>   validator-index lists.
> - **The choice and the reason.** (b), because Waggle "gives you slightly more control to the application" (Sukun, 21
>   October), and because "Waggle runs next to gossipsub, so this can roll out between forks in a backwards compatible
>   way" (EIP Rationale). The Waggle commit deleted the sentence of the partial-messages version that "Using a custom
>   protocol for attestations can reduce the tail latency further by 10-20%". Validator indices beat bitmaps (d) because
>   committee positions depend on the shuffle and "Late attestations, and validators attesting to different blocks can
>   lead to greater bandwidth requirement than message hashes"; the EIP defers bitmaps to decoupled consensus.
> - **If we had chosen differently.** With (a), the mesh, the score and the deployment path stay those of gossipsub,
>   with no bridging and no second protocol, and the advertisement rides on a heartbeat that already exists. With (b),
>   every upgraded node MUST run both protocols and copy votes between them, and the score must be rebuilt ("Peer
>   scoring in waggle should be done as in gossipsub"). With (c), the gain claimed was 10-20 % of tail latency, at the
>   price of a protocol nobody else uses. With post-quantum signatures, all variants lose most of the byte saving
>   (Table 34.8), and keep only the per-message saving.
> - **Status.** Proposed: a draft EIP in an open pull request (#11905), declined for Hegotá on 10 December 2026;
>   prototype in a Prysm branch. The claim "up to 30% lower latency and around 50% bandwidth
>   savings" in the EIP cites no published simulation.

Whether a vote broadcast of this kind can carry post-quantum votes on home connections is the subject of Chapter 36
(Section 36.8.7). In an undated post in the repository of the decoupled-consensus networking work (added to the
repository on 24 November 2026; the avenue already appears in his slides dated 17 November), Yann Vonlanthen listed
"Fully new vote broadcast + new payload broadcast, e.g. on waggle" as one of ten changes that "might" make PQ-Gasper
work with leanVM aggregation (adding "I'm not saying any of these are good"), with the cost "a new p2p stack and a
hard-fork switch-over, **not clear if enough on its own.**" Chapter 36 weighs that avenue against the others.

## 34.6 The proof binding: WOOF

The third binding carries the aggregate proof of the post-quantum designs that aggregate, PQ-Gasper and PQ-DC. The
scheduled design, PQ Orbit, has no such proof, so WOOF belongs to a later fork. Its author is Kamil Salakhiev, a
co-author of EIP-8411, and its rules are those of EIP-8411 over Waggle with one large change. This section reads
EIP-8529 at commit `2d8a596` (11 December 2026). It follows one proof through the network, looks at the published
measurements, among them those of three devnets, and ends with what the text leaves open.

### 34.6.1 The problem: a proof that every node needs within the slot

In PQ-Gasper (Chapters 27 and 28) BLS aggregation is gone. Four aggregators per committee collect the leanXMSS votes
of their subnet and prove them with one leanVM proof each. The proof travels in a `SignedAggregateAndProof` on the
global topic `beacon_aggregate_and_proof`, which every node reads. Chapter 28 counts this message for the book's
reference committee of 1,537 members: 260,659 bytes. The proof is 258,048 bytes of it (252 KiB, the size that leanVM
measured for 1,300 signatures on 22 December 2026). The aggregator's leanXMSS signature is 2,264 bytes (the `pq`
branch since 15 December 2026; Chapter 26, Section 26.8.4), and the remaining fields take 347 bytes. The signature
scheme is under audit, so its size may still change. This section uses 2,264 bytes for its own arithmetic and keeps
the size that each source used. With 16 committees and 4 aggregators each, a slot carries up to 64 such messages, 64 ×
260,659 ≈ 16.7 MB, sent from 7.2 s into the slot at 0.6 s intervals (Chapter 28, Section 28.3.5).

The sources give different proof sizes, so keep the range in mind. The WOOF draft says "about 360 KiB for 1,400
signatures in the current leanVM benchmarks". On the call of 2 December its author assumed "approximately 250
kilobytes, or sometimes 200 kilobytes, sometimes 300". A size table in go-waggle uses a 300 KB proof, and the
simulations below use 200,000 bytes. The leanVM README of 22 December gives 252.2 KiB for 1,300 signatures, after the
signatures and the proof system both moved to a higher security level. The sources do not explain the rest of the
spread. This section uses the book's reference of 258,048 bytes for its arithmetic and says so where it matters.

Who needs the proofs, and by when? In PQ-Gasper the proposer of slot N + 2 merges the proofs of slot N, and every node
reads the topic (Chapter 28, Sections 28.3.5 and 28.3.6). Kamil Salakhiev put the target on the call of 2 December: "I
would say, like, we have time until the next slot to propagate all these proofs." So up to 64 messages of about 261 kB
must reach every node within the 4.8 s between 7.2 s and the end of the slot.

**The naive solution: the whole proof on gossipsub.** This is what the `pq` branch of the consensus specifications
does today. The WOOF draft names the two effects that make it scale badly:

1. "Once a peer has received a large message, it is hard to cancel in-flight duplicates, so the same bytes arrive
   several times and consume bandwidth that could carry new data."
2. "A peer must download the full message before it can forward any of it, so each hop adds a full transfer, leading to
   increased latency proportional to message size multiplied by hop count."

Do the arithmetic for Carol, the home node in Lisbon with 20 Mbit/s up. One copy of a 260,659-byte message takes
260,659 × 8 / (20 × 10⁶) ≈ 104 ms on her uplink. If she forwards it to the 8 peers of her mesh, the last copy leaves
0.83 s after the message arrived. At 4 copies per message the aggregate stage alone asks for 16 × 4 × 260,659 ≈ 16.7 MB
of upload per node and slot with one aggregator per committee, and 66.7 MB with four. In a 12-second slot her uplink
can send 30 MB in all, and the votes need it too (Chapter 28, Table 28.3). The simulations of Section 34.6.7 measured
6.3 to 6.8 times the bytes of one copy for the whole proof on gossipsub, with IDONTWANT on. Chapter 36 examines what
these loads do to a real slot.

**The second naive solution: cut the proof into pieces on gossipsub.** A piece can be forwarded as soon as it arrives,
so the second effect shrinks. But a relay must check a piece before it forwards it, and nothing commits to a proof
before it is broadcast. For a payload the commitment is a root in the builder's bid, which every node holds with the
block (Section 34.4). For a proof, the only commitment is the aggregator's signature, so it must travel with the
pieces. The draft does the arithmetic: "A leanXMSS signature is 2,404 bytes. A 200,000-byte proof split into 64 chunks
has chunks of 3,125 bytes, so a signature in every chunk message would add 77% to it." With today's 2,264-byte
signature the addition is 2,264 / 3,125 ≈ 72 % (our arithmetic), still far too much. On gossipsub every piece needs
the signature, because "a node that publishes or forwards a chunk does not know which chunks of the same proof its
mesh peers hold".

**The repair.** Waggle lets peers exchange bitmaps of the chunks they hold. The same bitmaps tell a node whether a peer
can already check a chunk. So the signature can travel with the first chunk a peer gets, and only then. That idea, and
EIP-8411's rules around it, are WOOF.

### 34.6.2 What the draft removes, keeps and adds

The EIP is titled "Fast leanVM Proof Broadcast" and headed "WOOF: **W**aggle Pr**oof**s". Its authors are Kamil
Salakhiev and Daniel Knopik, its status is Draft, and it requires EIP-8450 (the post-quantum consensus key registry).
It is an open pull request to the EIPs repository (#12792, opened on 2 December 2026). On 22 December Kamil opened the
same protocol as a networking specification, `consensus/woof.md` in `ethereum/network-specs` (pull request #343, also
open). The containers, the chunking, the parameters, the rule for the header and the dissemination rules are the same
in both texts. A few validation rules differ; Section 34.6.4 lists them and says which text to follow. The name came
from the chat of the PQ-CL breakout of 27 November, where one participant wrote "Woof - Waggle Proof" and Kamil answered
"love it. Lets call it woof".

The first draft of 23 November differed in one point that matters. Its relays pushed new chunks for 250 ms and waited
100 ms before they requested any. On 3 December both values became 0, so only the aggregator pushes. Some of the
measurements below were made with the older values.

The EIP still says `XMSS_SIGNATURE_SIZE` = 2404, so its byte counts are those of the November leanXMSS. This
section quotes them as the EIP's figures and recomputes them with 2,264 bytes.

**What it removes.** The draft removes the `beacon_aggregate_and_proof` gossipsub topic: "Nodes MUST NOT subscribe to it
or publish on it under the fork digests of the fork that activates this EIP and of later forks."
`SignedAggregateAndProof` is replaced by `SignedAggregateHeader`, so the change "requires a fork".

**What it adds.** A Waggle topic with the same name. A signed `AggregateHeader`, which is the `AggregateAndProof` of the
PQ fork "with a commitment to the chunked proof in place of the proof". A chunking function, three containers for the
wire, size limits, a state per aggregate, validation rules, a rule for when the header travels, and dissemination rules
with eight parameters.

**What it keeps.** No container of the beacon state or the beacon block changes. The aggregator's selection, the
broadcast time, the signing domain and the leaf of the signature stay as in the PQ fork. All checks of the old gossip
validation still run, but in two places: the header checks when the header arrives, and the proof check when the
proof is complete.

Table 34.10 compares the draft with the payload binding it copies.

Table 34.10 - EIP-8411 over Waggle (PR #12671) and WOOF (EIP-8529 at `2d8a596`, 11 December 2026), part by part

| Part | EIP-8411 over Waggle | WOOF |
|---|---|---|
| Object | the payload of one block | one aggregate: its header and its proof |
| Commitment | `payload_chunks_root` in the builder's bid | `proof_chunks_root` in the `AggregateHeader`, signed by the aggregator with leanXMSS |
| Commitment known before the first chunk? | yes: the node validated the block that holds the bid | no: the header travels with a chunk |
| What is cut into 64 chunks | the whole envelope; chunks of at most 163,840 B | the serialised `AttestationProof` only; chunks of at most 16,384 B |
| Topic ID | `/eth2/{fork_digest}/execution_payload/ssz_snappy`, 43 B | `/eth2/{fork_digest}/beacon_aggregate_and_proof/ssz_snappy`, 52 B |
| `objectID` | the block root, 32 B | `AggregateID`: slot, aggregator index, header root; 48 B |
| `piecesMetadata` | `ChunkMetadata`: slot, `have`, `request`; 24 B | `ProofChunkMetadata`: `have`, `request`; 16 B |
| `pieces` | one `PayloadChunk` | one `AggregatePiece`: a `ProofChunk` and, sometimes, the header |
| Tracking starts | when the node validates the block | with the first message whose `AggregateID` passes the checks |
| Tracking ends | 500 ms after the end of the slot after the block's slot | 500 ms after the end of slot `slot` + 2 |
| Push to | peers known to track the payload, during a 250 ms push phase | peers not known to hold the chunk, announced or not; with `PUSH_PHASE` 0 only the aggregator pushes |
| First announcement | MUST, even with no chunk | none until the node holds a chunk; an empty `have` goes only with a request |
| Request order | not given | the chunks that the fewest peers announced first |
| First request | 100 ms after tracking starts | at once (`REQUEST_DELAY` 0) |
| Request limit | per peer; `MAX_UNANSWERED_REQUESTS` = 1 | per peer and aggregate; no `MAX_UNANSWERED_REQUESTS` |
| Stop early | no | a node MAY stop requesting once it holds an aggregate that covers this one |
| Request/response fallback | `ExecutionPayloadEnvelopesByRange` and `ByRoot`, version 2 | none: "There is no request/response method for aggregates." |
| Deployment | in no fork; declined for Hegotá on 10 December 2026 | a fork: "It can be activated with the PQ fork or after it." |

The table shows that the dissemination rules were copied and the trust model was not. Everything that differs follows
from one fact: a proof has no commitment that the network holds before the proof arrives.

> **Design decision: a new binding for proofs instead of the payload binding**
>
> - **The question.** Should aggregate proofs reuse EIP-8411 over Waggle, or get a binding of their own? Raised in the
>   PQ-CL breakout of 18 November 2026, when Kamil Salakhiev asked whether "8411 style propagation for blocks, for
>   proofs" was acceptable, and answered by his draft of 23 November.
> - **The options.** (a) Reuse the payload binding as it is. (b) A new binding that copies its rules and changes the
>   commitment and the object (WOOF). (c) A generic schedule with a type per object, such as SEACAST's object types; a
>   SEACAST branch drafts a type for the block's proof (30 November). (d) Keep the whole proof on gossipsub, as the
>   `pq` branch does.
> - **The choice and the reason.** (b), in the draft. "A proof differs from a payload in what its chunks are verified
>   against. ... Nothing commits to a proof before it is broadcast: the commitment is a signature of the aggregator,
>   and has to travel with the chunks." Kamil on 2 December: "it's very similar to… 8411 design,
>   actually". Felix Lange gave a second reason on the same call: "for the proofs, we all agree that
>   there has to be some kind of custom technique, also because of the aggregation, and it's not that easy to assign,
>   for example, a stable identifier to the aggregate".
> - **If we had chosen differently.** (a) cannot work as written: its object ID is a block root, its chunks are
>   checked against a bid, and its tracking starts with a validated block; none of these exists for a proof. (c)
>   would give one specification for several objects and erasure coding, at the price of a much larger text; Kamil
>   said in the breakout of 27 November "I opened the seacast spec, it was just too huge". (d) keeps what clients run,
>   with the loads of Section 34.6.1. The cost of (b) is visible in its own text: two near-copies of the same rules to
>   maintain, and constants that "were not tuned for proofs". In the chat of 2 December a developer asked "could we
>   have a single spec for the different techniques? and then decide which to use when?"
> - **Status.** Devnet (pq-devnet-3 and 4, December 2026), as EIP-8529 in an open pull request (#12792); in no fork.

### 34.6.3 The containers and the mapping onto Waggle, in bytes

The aggregator signs a header in which the proof is replaced by its root. The other fields are those of the PQ fork's
`AggregateAndProof`. The other containers name the aggregate, describe holdings and carry a chunk (draft, sections
Commitment, Chunking and Messages; we put the Python classes in one listing):

```python
class AggregateHeader(Container):
    aggregator_index: ValidatorIndex
    aggregate: Attestation
    proof_chunks_root: Root

class SignedAggregateHeader(Container):
    message: AggregateHeader
    signature: XMSSSignature

class AggregateID():
    slot: Slot
    aggregator_index: ValidatorIndex
    header_root: Root

class ProofChunkMetadata():
    have: Bitvector[TOTAL_PROOF_CHUNKS]
    request: Bitvector[TOTAL_PROOF_CHUNKS]

class ProofChunk():
    index: ChunkIndex
    chunk: Chunk
    chunk_inclusion_proof: Vector[Bytes32,
                                  PROOF_CHUNK_INCLUSION_PROOF_DEPTH]

class AggregatePiece():
    signed_header: List[SignedAggregateHeader, 1]
    chunk: ProofChunk
```

The chunking follows EIP-8411. The aggregator serialises the proof and cuts it into 64 contiguous chunks of
⌈length / 64⌉ bytes, with no padding: "the last non-empty chunk can be shorter, and trailing chunks can be empty". The
leaves of a Merkle tree are the SHA-256 hashes of the 64 chunks, and its root is `proof_chunks_root`. Each chunk
travels with its Merkle branch of 6 hashes. A receiver concatenates chunks 0 to 63 and deserialises an
`AttestationProof`.

The binding fills Waggle's fields as follows.

- **Topic ID**: the UTF-8 bytes of `/eth2/{fork_digest}/beacon_aggregate_and_proof/ssz_snappy`, 52 bytes with an
  8-character fork digest, sent once per topic stream. "An aggregate is disseminated on the topic of the fork digest
  of the epoch of `aggregate.data.slot`."
- **`objectID`**: the `AggregateID`, SSZ-serialised: slot (8 bytes), aggregator index (8 bytes) and `header_root`,
  the `hash_tree_root` of the `AggregateHeader` (32 bytes). "It is 48 bytes long."
- **`piecesMetadata`**: if present, a `ProofChunkMetadata` of two 64-bit vectors, 16 bytes. Unlike EIP-8411's
  metadata it carries no slot; the slot is in the object ID.
- **`pieces`**: if present, "a single `AggregatePiece`, SSZ serialized and compressed with Snappy block compression".

**Where the bytes come from.** Take the book's reference proof of 258,048 bytes and committee of 1,537 members, and
the 2,264-byte signature of the `pq` branch. The header sizes follow from the PQ fork's types as Chapter 28 counted
them: an `Attestation` with 1,537 aggregation bits is 134 + 193 = 327 bytes.

```text
chunk size = 258,048 / 64                               4,032 B
ProofChunk = index 1 + offset 4 + branch 6 x 32
             + chunk 4,032                              4,229 B
SignedAggregateHeader = offset 4 + signature 2,264
             + aggregator_index 8 + offset 4
             + proof_chunks_root 32 + Attestation 327   2,639 B
AggregatePiece, no header = two offsets 8 + 4,229       4,237 B
AggregatePiece, header    = 4,237 + offset 4 + 2,639    6,880 B
```

The EIP gives one check, still at the November size of the signature: "A committee of 2,048
validators has a header of 2,843 bytes, of which 2,404 are the signature." With 2,048 bits the aggregation bits are
257 bytes, and the same sum gives 4 + 2,404 + 8 + 4 + 32 + 134 + 257 = 2,843 bytes, or 2,703 bytes with a 2,264-byte
signature.

Figure 34.5 - The bytes of a first piece to a peer (book reference values: a 258,048-byte proof, a committee of 1,537,
a 2,264-byte signature)

```mermaid
flowchart TD
    subgraph W["Waggle frame on the stream, 6,935 B"]
        direction LR
        L["<b>length</b><br/>varint, 2 B"] ~~~ O["<b>objectID</b><br/>AggregateID<br/>2 + 48 B"]
        O ~~~ P["<b>pieces</b><br/>AggregatePiece<br/>3 + 6,880 B"]
    end
    subgraph A["AggregatePiece, 6,880 B"]
        direction LR
        A1["two offsets<br/>8 B"] ~~~ A2["<b>signed_header</b><br/>offset 4 B<br/>+ 2,639 B"]
        A2 ~~~ A3["<b>chunk</b><br/>ProofChunk<br/>4,229 B"]
    end
    subgraph H["SignedAggregateHeader, 2,639 B"]
        direction LR
        H2["<b>signature</b><br/>leanXMSS 2,264 B<br/>(+ offset 4 B)"]:::shown
        H2 ~~~ H3["aggregator_index<br/>8 B<br/>(+ offset 4 B)"]
        H3 ~~~ H5["proof_chunks_root<br/>32 B"] ~~~ H6["aggregate<br/>Attestation<br/>327 B"]
    end
    subgraph C["ProofChunk, 4,229 B"]
        direction LR
        C1["index 1 B<br/>(+ offset 4 B)"]
        C1 ~~~ C3["inclusion proof<br/>6 x 32 = 192 B"]:::path
        C3 ~~~ C4["chunk<br/>4,032 B"]
    end
    W ~~~ A ~~~ H ~~~ C
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

Read the figure from the top: each lower row opens one field of a row above it. The thick border marks the signature,
which makes up most of the header; the dashed border marks the Merkle branch, which every piece carries.

Now the frames, counted as in Section 34.2.4: each protobuf field costs one tag byte and a varint length, and the
frame has a varint length prefix. We count `pieces` before Snappy compression.

```text
objectID field          = 1 + 1 + 48                       50 B
piece without header    = 50 + (1 + 2 + 4,237) = 4,290
                          + length prefix 2              4,292 B
piece with header       = 50 + (1 + 2 + 6,880) = 6,933
                          + length prefix 2              6,935 B
metadata only           = 50 + (1 + 1 + 16) = 68
                          + length prefix 1                 69 B
```

So a piece without the header costs 4,292 − 4,032 = 260 bytes more than its chunk, 6.4 %; the Merkle branch alone is
192 bytes, 4.8 %. A header in every piece would add 64 × (4 + 2,639) = 169,152 bytes to each copy of the proof, 66 %
of the proof itself. That is why the rule for the header matters
more than any other byte count in the binding.

**When the header travels.** "A node cannot verify a chunk without the header, and no other message brings it." The
draft lets a node infer what a peer holds. A peer is known to hold the header of an aggregate if it announced a
non-empty `have` about it, if it sent the node a valid chunk of it, or if the node sent it the header before. The
first two work because "A node only keeps a header that arrived with a valid chunk, and only keeps chunks it verified
against a header", so a node holds the header exactly when it holds a chunk. The rule is then: "A node MUST include
the header in every `AggregatePiece` it sends to a peer that is not known to hold it, and SHOULD NOT include it
otherwise." A node that holds nothing "requests its first chunk with an empty `have`", and the chunk it gets brings
the header.

The size limits follow EIP-8411's pattern. The largest valid piece holds a header of
`MAX_SIGNED_AGGREGATE_HEADER_SIZE` = 6,683 bytes and a chunk of 16,384 bytes:

```text
max_piece_length     = 8 + (4 + 6,683) + (197 + 16,384)  = 23,276 B
max_compressed_len   = 32 + 23,276 + 23,276 // 6
                     = 32 + 23,276 + 3,879               = 27,187 B
Waggle message limit = 27,187 + 1,024                    = 28,211 B
```

The first line matches the EIP's own figure of 23,276 bytes. "Nodes MUST set the maximum message size of Waggle for
the topic to this limit." Note the direction: EIP-8411 must raise the Rust crate's default of
65,536 bytes to 192,432 bytes (Section 34.4.2); WOOF must lower it to 28,211 bytes. A node MUST also check the
uncompressed length in the Snappy header before it decompresses.

These figures are still those of the November signature. The EIP derives 6,683 bytes from the PQ fork's bound for a
`SignedAggregateAndProof` at that time, 1,055,231 bytes. The `pq` branch no longer names such a bound: on 8 December
2026 the limits moved into the SSZ list types (consensus-specs pull request #5642). The largest message still follows
from the types, and with the 2,264-byte signature it is 140 bytes smaller, 1,055,091 bytes. The same derivation then
gives these values (our arithmetic; EIP-8529 at `2d8a596` still says 6,683 and 23,276):

```text
header bound         = 1,055,091 - (1,048,576 + 4) + 32   =  6,543 B
max_piece_length     = 8 + (4 + 6,543) + (197 + 16,384)   = 23,136 B
max_compressed_len   = 32 + 23,136 + 3,856                 = 27,024 B
Waggle message limit = 27,024 + 1,024                      = 28,048 B
```

> **Design decision: the signed root travels with the first chunk a peer gets**
>
> - **The question.** A chunk is useless without the header, and the header is 2,639 bytes for the reference
>   committee. How does the header reach every node without riding on every chunk?
> - **The options.** (a) The header in every piece. (b) The header as a message of its own, sent before any chunk.
>   (c) The header with a chunk, only while the receiving peer may lack it (WOOF). (d) A smaller commitment, for
>   example a root signed per chunk, which a leanXMSS key cannot give (Section 34.6.4).
> - **The choice and the reason.** (c). "A chunk is of no use to a peer that lacks the header, and the header is of
>   no use without a chunk. Sending them together lets a node verify, keep and forward the first chunk it receives of
>   an aggregate it never heard of." And: "a header in every chunk message would be almost half of the bytes sent". It
>   also keeps the invariant that lets a non-empty `have` stand for the header, so no new metadata field is needed.
> - **If we had chosen differently.** With (a), each copy of a reference proof grows by 169,152 bytes, 66 %; the EIP's
>   own example, with a 2,404-byte signature and 3,125-byte chunks, gives 77 %. With (b), a node that receives a chunk
>   before the header must buffer it unverified or drop it, the problem that EIP-8411 over Waggle avoided by its
>   tracking rule. The cost of (c) is twofold, and the draft names both. Duplicates: "A peer can get the header of an
>   aggregate from several nodes, as each of them pushes it a first chunk before the announcement of the peer reaches
>   them." Order: "Leaving out the header relies on the stream delivering messages in order." `leansim` measured the
>   first cost, with a 2,400-byte signature and the push phase of the November draft: the signature rode on 12 to 15 %
>   of the piece messages and made up 7.6 to 9.1 % of the bytes (Section 34.6.7). Since only the aggregator pushes (3
>   December), a relay sends the header only in answer to a request, but a node that asks several peers at once with an
>   empty `have` can still get it more than once (our reading).
> - **Status.** Proposed, in EIP-8529 (open pull request #12792, frozen for the devnets on 4 December 2026);
>   implemented in `leansim`, in a Lighthouse branch and in go-waggle's `woof` branch.

### 34.6.4 Validation of a piece before it is forwarded

"There is no gossipsub validation on Waggle topics." The draft writes its own rules, with EIP-8411's meanings:
"_[IGNORE]_ means the node drops the message. _[REJECT]_ means the node drops the message and SHOULD penalize the
sender." Table 34.11 lists them in the EIP's order. The EIP reads the committees from the state of the head block. The
networking specification `consensus/woof.md` differs in a few rules, which the text after the table lists.

Table 34.11 - Validation rules of WOOF (EIP-8529 at `2d8a596`, 11 December 2026)

| Applies to | Result | Rule |
|---|---|---|
| every message | REJECT | well-formed: within the size limits, `objectID` deserialises as an `AggregateID`, metadata deserialises, `pieces` decompresses and deserialises |
| every message | IGNORE | `aggregate_id.slot` is not in the future (with the clock allowance) and the tracking window has not ended |
| every message | IGNORE | it arrived on the topic of the fork digest of the slot's epoch |
| every message | REJECT (IGNORE in `consensus/woof.md`) | the aggregator index is in the aggregation committee of one of the slot's committees (`get_aggregation_committee`) |
| every message | REJECT | the sender has not used another `AggregateID` with the same slot and aggregator before (new on 4 December) |
| every message | IGNORE | the node does not hold the header of another aggregate with the same slot and aggregator |
| a header, if the node holds none yet | REJECT | `hash_tree_root(signed_header.message)` equals `aggregate_id.header_root` |
| a header, if the node holds none yet | REJECT | its slot and aggregator index equal those of the `AggregateID` |
| a header, if the node holds none yet | REJECT | the PQ fork's header checks: data index 0 or 1, one committee, epoch matches target, committee index in range, bit count matches committee size, participants present, an aggregator of the committee, valid aggregator signature over the `AggregateHeader` |
| a chunk | IGNORE | the node holds the header, or the message carries one that passed the checks above |
| a chunk | REJECT | `chunk.index` < 64 |
| a chunk | REJECT | the sender has not sent this index of this aggregate before |
| a chunk | REJECT | the inclusion proof is valid against `proof_chunks_root` (a node that holds the chunk may compare bytes instead) |
| metadata | REJECT | `have` includes every chunk the sender announced before (it may also include new ones) |
| metadata | REJECT | `request` includes none of the chunks the sender announced or sent |

"If the node already holds the header, it ignores `signed_header` without checking it." So the leanXMSS verification
runs once per aggregate and node, not once per piece. A chunk costs one SHA-256 of the chunk and six of the branch.
As in EIP-8411, a chunk with a valid branch may be used "even if the message is dropped for its
`ProofChunkMetadata`, as the inclusion proof makes the chunk valid whoever sent it".

**Where the two texts differ.** `consensus/woof.md` is eleven days newer than the EIP's last commit and has the same
first author. It changes these rules:

- **Which state.** The EIP reads committees and keys from the state of the head block. The newer text uses that state
  only for the `AggregateID`. It checks the header in the state of the block that the aggregate votes for, as the `pq`
  branch has done since 3 December.
- **A wrong aggregator index in the `AggregateID`** is a REJECT in the EIP and an IGNORE in the newer text. The block
  voted for can lie on another fork with other committees, "so a sender is not penalized".
- **A voted block that the node has not seen.** Under the EIP this check comes only when the proof is complete (our
  reading). In the newer text it is a check of the header: IGNORE while the block is missing, REJECT if it is invalid.
  The node SHOULD hold the piece until the block arrives, because a peer sends each chunk only once. It holds at most
  one piece per peer and aggregate, bounds the total, and does not use, announce or forward it before the checks pass.
- **A complete proof** that the remaining rules only ignore, for example because a larger aggregate is known, is still
  served to other nodes. The EIP does not say this.

Follow `consensus/woof.md` for the rules, because it fits the present `pq` branch (our reading; neither text mentions
the other). It gives no sizes in bytes, and those of the EIP belong to the November signature, so compute them with
2,264 bytes as in Section 34.6.3. The reasons for the design stand only in the EIP. The devnets of December ran before
the newer text existed.

What a relay can check before it forwards a chunk is therefore this: the header is signed by an aggregator of the
committee for this slot, and the chunk belongs to the proof that the header commits to. What it cannot check is the
proof. Only a node that holds all 64 chunks rebuilds the proof, compares its root, and runs the PQ fork's checks,
"In particular, this is where `stark_verify_aggregates` verifies the proof." The Security Considerations state the
consequence plainly: "an aggregator can make the network disseminate an invalid proof of up to
`MAX_STARK_PROOF_SIZE` bytes. ... A node only finds the proof invalid once it holds every chunk, by which time its
peers hold most of them, so such a proof reaches most nodes. The aggregator is not penalized for it."

Two smaller attacks are bounded by the object ID. An aggregator has one leanXMSS leaf for its aggregate in a slot, so
it "MUST NOT sign two different `AggregateHeader`s for the same slot, as two signatures at the same leaf expose the
leaf and let others forge signatures at it". Nodes keep the first valid header per slot and aggregator and ignore the
rest, and the header root in the object ID keeps the chunks of two such aggregates apart. Note one gap between the
EIP and the `pq` branch. The EIP still takes the aggregator's leaf from the slot (`compute_xmss_leaf_index`). The
`pq` branch stopped checking leaves on 4 December and replaced the slot-derived layout by a counter in the validator
client on 5 December (Chapter 26, Section 26.6). Under the counter, two headers for one slot are signed at two
different leaves and expose neither. The rule that keeps the first header per slot and aggregator then guards
against an aggregator that equivocates, not against a leaked leaf. `consensus/woof.md` gives this reason and names no
leaf: a second header "splits the nodes between two sets of chunks that do not complete each other". The EIP still
speaks of the leaf. And a peer can announce an
aggregate that does not exist, under the index of an eligible aggregator; the node loses one request and a bounded
amount of state, and penalises the peer if it serves a chunk with a wrong header.

> **Design decision: the aggregator signs the root in place of the proof**
>
> - **The question.** Who authenticates the chunks of a proof, with which signature, and what can a relay check before
>   it forwards a chunk?
> - **The options.** (a) The aggregator signs each chunk. (b) The aggregator makes a second signature over a root,
>   next to the existing one. (c) The aggregator's existing signature covers a header in which the root replaces the
>   proof (WOOF). (d) The existing signature stays over the full `AggregateAndProof`, and chunks are subtrees of the
>   proof's SSZ tree. (e) No commitment: relays forward unchecked chunks and check only the whole proof.
> - **The choice and the reason.** (c). (a) is impossible: "a leanXMSS key signs one message per leaf, and each
>   signature is 2,404 bytes" (2,264 bytes in the `pq` branch since 15 December). (b) needs a second leaf; (c) "needs no
>   second signature and no second leaf, and binds the chunks to the attestation data, the aggregation bits and the
>   aggregator". (d) was rejected because the SSZ tree of a `ByteList` "has 32-byte leaves at a depth set by its limit,
>   so chunks would have a fixed size whatever the length of the proof, and a receiver would recompute a subtree for
>   each chunk instead of one hash". A side effect of (c) helps: "A receiver also knows the committee and the attesters
>   of an aggregate from its first chunk, before it has downloaded the proof."
> - **If we had chosen differently.** With (e), any peer could inject chunks, and a receiver would learn only after
>   the 64th chunk that its bandwidth was wasted; WOOF filters "unsigned chunk spam ... at the first hop". With (b), an
>   aggregator would use two leaves per slot. Under the slot-derived layout of November that was a change to the key
>   schedule of Chapter 26; under the leaf counter of the `pq` branch (since 5 December) it costs one more leaf and
>   2,264 more bytes per header. The honest cost of (c) is
>   the gap between a valid chunk and a valid proof: on gossipsub "an invalid proof stopped at the first hop"; under
>   WOOF it reaches most nodes, once per aggregator and slot, with no penalty. Up to 64 aggregators per slot can do
>   this.
> - **Status.** Devnet, as EIP-8529 (open pull request). The text names no countermeasure for invalid
>   proofs beyond "SHOULD stop pushing and requesting its chunks".

### 34.6.5 The dissemination rules and where the constants come from

Table 34.12 lists every constant of EIP-8529, with the source of its value. The first four are fixed by the
format; the eight dissemination parameters "are not part of consensus, and nodes MAY use different values, though they
SHOULD NOT use a lower `PUSH_PEERS` or `ANNOUNCE_PEERS`, nor a different `MAX_REQUESTS_PER_PEER`, as it also limits
the requests a peer has to serve".

Table 34.12 - Constants of WOOF and where each value comes from

| Name | Value | Description (verbatim where quoted) | Where the value comes from |
|---|---|---|---|
| `TOTAL_PROOF_CHUNKS` | 64 | chunks per proof | EIP-8411's chunk count; the draft gives no reason of its own, and EIP-8411 says of its 64 "The value is not derived from measurement" |
| `PROOF_CHUNK_INCLUSION_PROOF_DEPTH` | 6 | hashes per Merkle branch | log₂ 64 |
| `MAX_PROOF_CHUNK_SIZE` | `MAX_STARK_PROOF_SIZE // TOTAL_PROOF_CHUNKS` = 16,384 B | largest chunk | derived from the PQ fork's proof bound of 1,048,576 B |
| `MAX_SIGNED_AGGREGATE_HEADER_SIZE` | 6,683 B | largest header | derived: the PQ fork's bound of 1,055,231 B, less the proof and its offset (1,048,576 + 4 B), plus the root (32 B); 6,543 B with a 2,264-byte signature (our arithmetic) |
| `PUSH_PEERS` | 2 | "Number of peers each valid chunk is pushed to" | copied from EIP-8411 over Waggle |
| `PUSH_PHASE` | 0 ms | "Time after the first chunk of an aggregate arrives during which a node pushes its chunks" | 250 ms in the first draft, copied from EIP-8411; 0 since 3 December; the EIP gives no reason |
| `ANNOUNCE_INTERVAL` | 50 ms | "Time between rounds of announcements of an aggregate, so that one announcement covers several chunks" | copied; the rounds are new |
| `ANNOUNCE_PEERS` | 6 | "Maximum number of peers a node announces an aggregate to in each round of announcements" | WOOF's own, added on 11 December; the EIP gives no reason for the number |
| `MAX_REQUESTS_PER_PEER` | 1 | "Maximum number of chunks of an aggregate requested from a peer at a time, beyond which the peer need not serve requests" | copied, now per aggregate |
| `REQUEST_DELAY` | 0 ms | "Time after a node starts tracking an aggregate before it requests missing chunks" | 100 ms in the first draft, copied from EIP-8411 (whose reason was about payloads, Section 34.4.6); 0 since 3 December |
| `REQUEST_TIMEOUT` | 500 ms | "Time after which a requested chunk can be requested again, not counting the time to send it" | copied |
| `REQUEST_TIMEOUT_PER_BYTE` | 16 µs | "Time added to `REQUEST_TIMEOUT` for every byte of the chunk" | copied: an assumed 0.5 Mbit/s (Section 34.4.4) |
| Waggle message limit | 28,211 B | `max_compressed_len(max_piece_length) + 1024` | derived (Section 34.6.3); 28,048 B with a 2,264-byte signature (our arithmetic) |

The first draft said itself where the dissemination values came from: "The dissemination parameters are those proposed
for execution payloads over Waggle, and were not tuned for proofs." The sentence is gone from the EIP. Three of the
eight values are now WOOF's own; the other five are still EIP-8411's.

The two zeros change the character of the protocol, and the EIP says so in a note under the table: "With
`PUSH_PHASE` and `REQUEST_DELAY` set to `0`, only the aggregator pushes chunks. Every other node announces the chunks
it holds and requests those it lacks as soon as it learns of them, so the protocol is essentially a segmented
announce-and-pull protocol." In this chapter **segmented announce and pull** means exactly that: the object travels
in verifiable pieces, but apart from its source no node sends a piece that nobody asked for.

A node runs four rules for every aggregate it tracks, towards the peers subscribed to the topic.

**Push.** "When a chunk becomes valid, the node SHOULD send it right away to `PUSH_PEERS` peers that are not known to
hold the chunk, preferring those with the fewest pending messages. A peer need not have announced the aggregate: the
first chunk a peer gets brings the header." This sentence is the largest change against EIP-8411, where a node pushes
only to peers that announced they track the payload. The node MAY push to more peers, and MAY limit how many chunks of
one aggregate it pushes to one peer; the text gives no number. `PUSH_PHASE` after its first valid chunk the node stops
pushing; "`PUSH_PHASE` does not apply to the aggregator." With `PUSH_PHASE` = 0 a relay's push phase ends at the
moment it would begin, so in practice the push rule applies only to the aggregator.

**Announce.** "The node MUST tell each peer its current `have`". It does so in rounds, 50 ms apart, and tells at most
`ANNOUNCE_PEERS` = 6 peers per round, so that a node with 33 peers has told all of them after 6 rounds, or 0.3 s. It MAY
leave out a peer that holds every chunk already. "A node that holds no chunk of an aggregate has nothing to announce,
and only sends `ProofChunkMetadata` about it to request chunks."

**Request.** The node SHOULD request missing chunks from peers that announced them, "with at most
`MAX_REQUESTS_PER_PEER` requests outstanding per peer and aggregate". New against EIP-8411: "It SHOULD first request
the chunks that the fewest of its peers announced." A chunk not received in time SHOULD be requested again, "from
another peer if one announced it". No request goes out during `REQUEST_DELAY` after tracking starts; with the value 0
a node requests as soon as it learns that a peer holds a chunk it lacks.

**Serve.** "The node MUST send requested chunks it holds right away, unless it sent them to the requester before." It
need not serve more than `MAX_REQUESTS_PER_PEER` requests of a peer about one aggregate at a time.

Three MUST NOTs protect a node from its peers' penalties: never send a peer a chunk twice, never request a chunk from
a peer it announced or sent that chunk to, and never remove a chunk from `have`. One rule adapts the superset rule of
today's aggregate topic (Chapter 28, Section 28.3.5): a node "MAY stop requesting the chunks of an aggregate once it
holds a valid aggregate with the same attestation data and committee whose attesters include all attesters of the
former". It still serves what it holds.

> **Example.** When may a chunk be requested again? For a 4,032-byte chunk of the reference proof:
> 500 ms + 4,032 × 16 µs = 500 + 64.5 = 564.5 ms. For the 3,125-byte chunks of a 200,000-byte proof:
> 500 + 50 = 550 ms, which is the request timeout that `leansim` uses (our arithmetic; the report gives only the
> 550 ms). Compare a full payload chunk of EIP-8411: 3,121 ms (Section 34.4.4). With chunks this small, the fixed
> 500 ms is almost the whole timeout.

> **Example.** What does "per peer and aggregate" mean on a full slot? With 64 aggregates in flight, a node may have
> up to 64 requests outstanding to one peer at once, one per aggregate, and that peer may have to serve 64 at once.
> For a payload, the limit was one request per peer in total. The other side of the limit is that one request per peer
> and aggregate is slow when a node has few peers that announced a chunk.

### 34.6.6 One proof, from Alice through Carol to Bob

Follow one aggregate under the rules of EIP-8529: no push phase for relays and no request delay. The values below are
assumptions chosen for the arithmetic, not measurements:

- Slot N with the PQ-Gasper timing of Chapter 28. Alice is the first aggregator of committee c and broadcasts at
  t = 7.2 s. Her proof is the reference proof of 258,048 bytes; the committee has 1,537 members; her signature is
  2,264 bytes.
- Alice is a data-centre node with 1 Gbit/s. Carol is the home node in Lisbon, 100 Mbit/s down and 20 Mbit/s up. Bob
  is another home node.
- One-way latency 75 ms between any two of them. Each node has about 33 peers on the topic, the average connection
  count of the simulations in Section 34.6.7.
- Alice limits her pushes to 4 chunks per peer (a MAY without a number), so her 128 pushes reach 32 peers.
- Bob is not one of Alice's peers. Since only the aggregator pushes, every chunk he gets, he gets by request.
- A node announces to 6 peers per round. Carol is in Alice's first round, and Bob is in Carol's.

Figure 34.6 - One aggregate under WOOF (EIP-8529, push window and request delay 0); times in s from the
start of slot N, assumptions in the text

```mermaid
sequenceDiagram
    participant Al as Alice<br/>(aggregator, 1 Gbit/s)
    participant Ca as Carol<br/>(Lisbon, 20 Mbit/s up)
    participant Bo as Bob<br/>(home node)
    Note over Al: 7.200 signs the header,<br/>tracks with 64 valid chunks
    Al->>Ca: AggregatePiece: header + chunk 5<br/>(6,935 B)
    Al->>Ca: AggregatePiece: chunks 6, 7, 8<br/>(4,292 B each, no header)
    Al->>Ca: ProofChunkMetadata have=all (69 B)
    Note over Ca: 7.276 checks header and branch,<br/>tracks, pushes nothing
    Ca->>Al: ProofChunkMetadata have={5},<br/>request={r} (at once)
    Ca->>Bo: ProofChunkMetadata have={5,6,7,8}<br/>(69 B)
    Note over Bo: 7.375 tracks, holds no header,<br/>requests at once
    Bo->>Ca: ProofChunkMetadata have={},<br/>request={7} (the rarest)
    Ca-->>Bo: AggregatePiece: header + chunk 7
    Note over Bo: 7.528 header and chunk valid,<br/>pushes nothing
    Bo->>Ca: ProofChunkMetadata have={7},<br/>request={40}
    Ca-->>Bo: AggregatePiece: chunk 40, no header
    Note over Bo: ... holds 64: rebuilds the proof,<br/>checks root, verifies the proof
    Bo->>Ca: ProofChunkMetadata have=all
    Note over Al,Bo: 36.5 tracking window of the aggregate<br/>ends at every node
```

Each note gives a time and what the node under it does or learns. Dashed arrows are pieces that Carol sends because
Bob asked; solid arrows are messages that their sender sends on its own. Only Alice sends pieces unasked.

1. **Before t = 7.2 s, Alice.** She computes the 64 chunks of 4,032 bytes and their root, and signs the
   `AggregateHeader`. She tracks the aggregate with the header and all 64 chunks valid.
2. **t = 7.200 s, Alice.** She pushes each chunk to 2 peers not known to hold it, preferring short queues; as the
   aggregator she is exempt from the push phase. Her first piece to each of the 32 peers carries the header. That is
   128 × 4,292 + 32 × 2,643 = 549,376 + 84,576 = 633,952 bytes, about 5.1 ms on 1 Gbit/s. A home aggregator with
   20 Mbit/s up would need 0.25 s. She also announces all 64 chunks, 69 bytes per peer, to 6 peers at once and to the
   others in further rounds of 6.
3. **t ≈ 7.276 s, Carol.** Chunk 5 arrives with the header: 75 ms of latency plus about 0.6 ms on her downlink. The
   object ID passes the checks, so she starts tracking. She checks the header once (header root, committee, the
   leanXMSS signature, 126 Keccak permutations; Chapter 28 quotes 32 µs for one verification of the November scheme,
   which needed 186) and then the chunk's branch. Chunks 6, 7 and 8 follow
   without the header, because the stream from Alice delivers in order. Alice's announcement tells her that Alice
   holds everything.
4. **t ≈ 7.276 s, Carol requests and does not push.** Her push phase is 0 ms, so she pushes nothing. Her request
   delay is 0 ms, so she asks Alice at once for one chunk she lacks, rarest first: one request per peer and
   aggregate.
5. **t = 7.300 s, Carol announces.** Within `ANNOUNCE_INTERVAL` of her first valid chunk she sends `have = {5, 6, 7,
   8}` to 6 peers, 69 bytes each. Her other 27 peers hear from her in the next five rounds, the last of them at 7.550
   s. By then she holds more chunks, and the later rounds say so.
6. **t = 7.375 s, Bob.** Carol's announcement arrives. The `AggregateID` passes the checks, so Bob tracks the
   aggregate, but he holds no header and cannot check the `header_root` that Carol announced. With no request delay,
   he asks Carol at once for the chunk that the fewest of his peers announced, say chunk 7, with `have` empty.
7. **t = 7.450 s, Carol serves.** She MUST serve at once. Bob's `have` is empty and she never sent him the header,
   so the piece carries it: 6,935 bytes, 2.8 ms on her uplink if nothing waits ahead of it.
8. **t ≈ 7.528 s, Bob.** He checks the header and the chunk and keeps both. He pushes nothing and announces
   `have = {7}` within 50 ms.
9. **Later, Bob.** He requests further chunks, rarest first, from every peer that announced them, one per peer. From
   Carol they now come without the header, because his `have` is not empty. A request not answered within 564.5 ms
   goes to another announcer.
10. **When Bob holds 64 chunks.** He concatenates them, deserialises the proof, checks its root against the header,
    and runs the PQ fork's checks, including `stark_verify_aggregates`. He then processes the aggregate and announces
    `have` = all.
11. **t = 36.5 s, everyone.** The tracking window ends 500 ms after the end of slot N + 2, "the slot of the first block
    that can include it". A node that missed the aggregate can still fetch it until then; there is no request/response
    fallback afterwards.

Two pieces of arithmetic explain why this schedule behaves differently from the payload one.

**Pulling is cheap for small chunks.** Almost every chunk travels by request, so the cost of a
request sets the pace. A request costs a round trip plus the chunk's transfer on the server's uplink:
2 × 75 ms + 4,292 × 8 / (20 × 10⁶) ≈ 150 + 1.7 ≈ 152 ms from a home server. With one request per peer and aggregate:

```text
33 announcing peers:  64 / 33 = 2 rounds  x 152 ms = 0.30 s
 8 announcing peers:  64 /  8 = 8 rounds  x 152 ms = 1.22 s
```

For a payload chunk of 16,581 bytes the same round took 157 ms (Section 34.4.5). For proofs the round trip, not the
transfer, sets the pace, which is one reason why a pull of small pieces can keep up with pushes (Section 34.6.7).

**The bytes add up over the slot.** One copy of every proof of a full slot is 64 × 258,048 = 16.5 MB per node. The
runs of the first draft in Section 34.6.7, with relays pushing for 250 ms, measured WOOF at 1.76 to 1.86 times one
copy: a node that sent the average, 1.86 × 16.5 ≈ 30.7 MB, would need 30.7 × 8 / 20 ≈ 12.3 s of Carol's 20 Mbit/s
uplink, a whole slot. Without relay pushes the copies fall. In Csaba Kiraly's runs of 3 December (Section 34.6.7) the
variant with EIP-8529's settings sent 15.37 MB per host for 64 proofs of 200,000 bytes, that is 15.37 / 12.8 ≈ 1.20
times one copy (our arithmetic). At that rate a node sends 1.20 × 16.5 ≈ 19.8 MB, which takes 19.8 × 8 / 20 ≈ 7.9 s of
Carol's uplink: less, but still more than the 4.8 s to the next slot. Both figures are averages over hosts; Kamil's
report adds that "the 1 Gbit/s hosts likely send more", so a home node may send less than the average. In the chat of 2
December Sukun Tarachandani wrote: "22MB in 4s is pretty much full bw utilisation of that node which will interfere
with other messages."

### 34.6.7 What the measurements show

WOOF has been measured in one public simulator and on two devnets. The simulator is `leansim`, by Kamil Salakhiev. Its
report, "Propagating committee proofs: three strategies" (master `8c91059d`, 2 December 2026; text "updated 1 December
2026"), compares WOOF with announce and pull of the whole proof and with the whole proof on gossipsub. An earlier
version (`1b172434`) also had SEACAST on its Waggle binding and pieces on gossipsub; both were removed from the report
on 1 and 2 December, with no reason given for SEACAST. Section 36.8.9 gives the full account of these runs. Here are
the setup and the headline numbers.

**Setup.** Shadow 3.3.0 with 3,713 hosts: 671 supernodes (18.1 %) at 1,000 / 1,000 Mbit/s, which hold 96.4 % of the
32,768 validators in one seed, and 3,042 regular hosts at 50 Mbit/s up and 100 Mbit/s down. Sixteen committees of
2,048 validators, latency by country pair with no jitter and no loss, and about 33 connections per host. Every
producer releases a synthetic proof of 200,000 bytes; there are 1, 2 or 4 producers per committee, all at the same
instant. Two seeds, 42 and 43. "These runs move proofs only: they send no signatures and do no proving." The main
metric is the time until a host holds one complete proof of every committee. Bytes are those written to QUIC streams,
"so it is not wire bytes", and "× one copy" divides them by one transfer of every proof to every other host.
`leansim`'s WOOF follows the first draft's rules with 64 pieces of 3,125 bytes, a 192-byte path, a 2,400-byte
signature, push to 2 peers for 250 ms, announcements every 50 ms, requests from 100 ms, rarest first, and a timeout of
550 ms.

Table 34.13 - Proof propagation in `leansim` (seed 42 / seed 43; whole proof on gossipsub at mesh 4/8/12 with
IDONTWANT; the SEACAST rows are from the removed version `1b172434`)

| Proofs per committee | Strategy | 95th-percentile host (s) | Last host (s) | MB sent per host | × one copy |
|---|---|---:|---:|---:|---:|
| 1 (16 proofs) | announce and pull | 3.05 / 2.83 | 3.96 / 3.67 | 3.3 / 3.3 | 1.02 / 1.02 |
| 1 | whole proof on gossipsub | 1.80 / 1.84 | 3.73 / 2.91 | 20.3 / 20.2 | 6.36 / 6.32 |
| 1 | WOOF | 1.44 / 1.43 | 1.90 / 2.06 | 5.8 / 5.8 | 1.82 / 1.82 |
| 1 | SEACAST on Waggle | 1.86 / 1.82 | 2.79 / 2.88 | 7.6 / 7.7 | 2.38 / 2.41 |
| 4 (64 proofs) | announce and pull | 2.03 / 2.07 | 4.44 / 2.94 | 13.1 / 13.1 | 1.02 / 1.02 |
| 4 | whole proof on gossipsub | 3.17 / 3.14 | 6.93 / 6.39 | 85.9 / 85.4 | 6.71 / 6.67 |
| 4 | WOOF | 2.87 / 2.88 | 3.38 / 3.45 | 23.7 / 23.7 | 1.86 / 1.85 |
| 4 | SEACAST on Waggle | 3.80 / 3.81 | 5.89 / 5.05 | 35.7 / 35.7 | 2.79 / 2.79 |

The report sums up: "WOOF was fastest with one and two proofs per committee. With four, announce and pull took the
lead (2.05 against 2.87 s) while sending 45% fewer bytes; WOOF kept the shorter tail in one of the two seeds and the
only full coverage by 4 s in every run." With two proofs per committee, WOOF's 95th percentile was 1.86 / 1.84 s and
announce and pull's 2.33 / 2.33 s. Three further results matter for the choice.

- **Announce and pull gets faster with more producers; WOOF gets slower.** Announce and pull's 95th percentile falls
  "from 2.94 to 2.05 s as producers are added"; WOOF's rises "from 1.43 to 2.87 s". The report's guess is that more
  producers put one proof closer to each host; it did not measure hop counts.
- **Staggered aggregators.** With the four aggregators of a committee 0.6 s apart, as the `pq` branch schedules them,
  the first proof of every committee reached 95 % of hosts "0.85 s sooner for the whole proof, no sooner for WOOF and
  0.41 s later for announce and pull". For all four proofs the order stayed WOOF, announce and pull, the whole proof.
- **Announce and pull on Waggle.** Run on one Waggle topic instead of a request-response stream per message, announce
  and pull got the first proof to 95 % of hosts "0.53 s sooner and all four 0.68 s sooner, with 2.1% fewer bytes". The
  report reads the code as about 1.5 round trips per hop on Waggle against about 3.5 with libp2p's protocol
  negotiation, "our reading of the code, not a measurement". Against WOOF it "was ahead for one to three proofs per
  committee and behind for all four".

Kamil presented the same runs on the call of 2 December: "surprisingly, actually, with announce and pull, results were
not much worse", and "even announce and pull. Seems to be good enough, to be honest." Asked why WOOF has more
duplicates, he named the push phase: "there might be peers that receive the same chunk multiple times". Sukun asked
for the case in between, "Don't you have numbers for announce and pull with segmentation?", and Kamil had none on
2 December: a WOOF "with 0 milliseconds push window" had not been run then. It was run the next day.

**A second harness run, 3 December.** Csaba Kiraly's report "WOOF protocol variants" (notes.ethereum.org, 3 December
2026) runs Kamil's variants and several SEACAST profiles in `leansim` itself, on Shadow 3.3.0. Its main network has
928 hosts: 168 supernodes at 1 Gbit/s and the rest at 100 Mbit/s down and 50 Mbit/s up. It keeps about 33 peers per
host, 16 committees and proofs of 200,000 bytes, mostly with seed 42. Three of its variants matter here:

- **KW1** is "Kamil's WOOF as he publishes it", the November draft with its 250 ms push phase.
- **KW4** is "KW1 with push window 0 and request delay 0", the settings of EIP-8529. The producer
  pushes each piece to 2 peers, relays push nothing, and a host asks another holder after 550 ms.
- **SW-Pull+2** is a SEACAST profile for WOOF: 13 data and 13 parity chunks of 16 KiB, so any 13 rebuild the proof.
  Nobody pushes, not even the source. A host keeps one ask open per peer and proof, asks another peer after 400 ms,
  and may keep two asks beyond the chunks it lacks.

The results, as 95th-percentile time and megabytes sent per host (seed 42, 928 hosts):

- **One proof per committee.** KW1 1,347 ms and 5.84 MB; KW4 1,238 ms and 3.86 MB; SW-Pull+2 1,185 ms and 4.35 MB.
  Announce and pull on Waggle took 1,976 ms and sent the fewest bytes, 3.21 MB.
- **Four staggered proofs per committee.** KW1 3,669 ms and 23.22 MB; KW4 3,175 ms and 15.37 MB; SW-Pull+2 3,173 ms
  and 17.24 MB. The report calls KW4 "the strongest of Kamil's variants".
- **Under attack.** A *withholder* announces chunks but never serves them; a *liar* also announces every chunk of a
  proof. With 20 % withholders and one proof, SW-Pull+2 took 1,502 ms and KW4 3,400 ms. With 20 % liars the times
  were 1,633 and 3,650 ms, with 40 % liars 2,608 and 6,875 ms. With four staggered proofs and 20 % withholders they
  were 3,576 and 5,397 ms. KW4 with 40 % withholders took 6,525 ms, more than five times its time without them.
- **The reproduction.** At 3,713 hosts the KW rows "reproduce Kamil's published ones, within 8.4 % in time and 0.9 %
  in bytes". KW4 with four staggered proofs took 3,262 ms there, against Kamil's 3,253 ms.

The report concludes: "SW-Pull+2 performs on par with KW4, the strongest of Kamil's variants, in the normal setting,
and handles adversaries much better. That is why we recommend it." That is the recommendation of SEACAST's author. It
has not been adopted. Csaba has proposed its two ideas as changes to the EIP: Reed-Solomon coding, so that any 32 of
the 64 chunks rebuild the proof (11 December), and up to two spare requests per aggregate (16 December). Both are
open.

**Real clients, 8 to 12 December.** Three devnets ran one after another on the same 189 machines with 65,536 validators.
They changed only the transport of the aggregates: gossipsub (pq-devnet-2), WOOF with the push phase of the first draft
(pq-devnet-3), and WOOF as EIP-8529 has it (pq-devnet-4). Table 36.16 has the numbers. Three results matter here:

- With one committee per slot, the three transports were equal.
- With 16 committees, WOOF as EIP-8529 has it was the best for small nodes with 15 Mbit/s up: 6.9 s at the 95th
  percentile, against 12.3 s on gossipsub.
- The push phase failed. With it, the same small nodes needed more than 24 s. In the simulator it had looked good.

**Coding, in a second report.** The devnet report also simulates EIP-8529 with Reed-Solomon chunks on 3,712 hosts (one
seed). Up to 10 % of the peers announced chunks and never served them. The 95th percentile of small nodes stayed at
about 4.4 s with coding, and was 5.0 to 5.4 s without. So coding helped, but less than in Csaba's runs with 20 %
withholders.

**The limits of the simulations.** Read their numbers with six caveats.

1. **Two authors, each for his own design.** Kamil's report is by WOOF's author, Csaba's by SEACAST's author; each ran
   the other's design. Csaba's KW rows reproduce Kamil's, which makes the harness more credible, not the comparison
   neutral. Kamil's report removed SEACAST without a stated reason. vladimir-ea opened a pull request on 1 December to
   put a SEACAST node back (kamilsa/leansim PR #3) and argued that in the test "all nodes forwarding 64 aggregates",
   while "in gossip aggregates get dropped ... if they do not add more votes"; the pull request is still open.
2. **Proofs only.** No votes, no blocks, no proving share the uplinks. "These are proof transfers only: the runs carry
   no signature traffic or proving, which would compete for the same uplinks in a real slot." Shadow also charges no
   CPU, so "KW4's 64 requests and replies a proof" cost nothing in time (Csaba's caveat).
3. **Few adversaries.** The runs of Table 34.13 are the "happy-day scenario", in Kamil's words. Csaba's adversarial
   cells exist, but "liars that announce only what honest peers announce were not run". There is no loss and no jitter
   in any of the reports, and nobody ran a producer that withholds.
4. **A network of fast nodes, and two stacks.** In Kamil's network supernodes are 18.1 % of hosts but hold 96.4 % of
   the validators, and 54 or 55 of the 64 producers are supernodes. The regular hosts have 50 Mbit/s up, not the
   20 Mbit/s of the book's home node. vlad pointed the other way in his pull request: "53% of node ips are in data
   centres", according to a presentation he cites. In Csaba's runs SW-Pull+2 runs in a Go host and KW4 in `leansim`'s
   Rust host; his control shows Go gossipsub 65 % slower at the 95th percentile than Rust gossipsub.
5. **Not today's sizes.** The proofs are 200,000 bytes. The leanVM README of 22 December gives 252.2 KiB (258,253
   bytes) for 1,300 signatures, 29 % more, so every time and byte count would be larger today. Kamil's `leansim` used
   a 2,400-byte signature, close to today's 2,264. The runs used about 33 connections per host, while Kamil said on the
   call "I did 50 connections".
6. **Averages and seeds.** "we recorded neither queues nor per-host bytes, and the 1 Gbit/s hosts likely send more"
   (Kamil). Csaba's report is "mostly one seed"; at seed 43 KW4 took 3,112 ms with four staggered proofs, so the tie
   with SW-Pull+2 "lies within the seed's spread".

Together with Csaba Kiraly's payload comparisons (Section 34.4.7) this makes four same-carrier comparisons of WOOF or
EIP-8411 with SEACAST. Each was run by the author of the schedule that came out ahead. In the last one the lead was
within one seed's spread, and the other author's rows reproduced his own numbers first. Section 34.7.1 draws the
lesson.

> **Design decision: pieces under a signed root, the whole proof, or announce and pull**
>
> - **The question.** How should 16 to 64 proofs of about 200 kB reach every node in a slot? Asked in the PQ-CL
>   breakouts from 18 November 2026.
> - **The options.** (a) The whole proof on gossipsub, as the `pq` branch specifies. (b) Announce and pull of the whole
>   proof, on request-response or on a Waggle topic. (c) 64 pieces under a signed Merkle root on Waggle, pushed by
>   relays for 250 ms and then pulled rarest first (WOOF as drafted on 23 November, KW1). (d) The same pieces with a
>   push phase and a request delay of 0 ms: only the aggregator pushes, and everyone else announces and pulls at once
>   (segmented announce and pull, KW4). (e) Erasure-coded pieces that nobody pushes, pulled with spare asks
>   (SEACAST's SW-Pull+2 profile).
> - **The choice and the reason.** (d), for version 1 and the devnets. Kamil set both constants to 0 on 3 December,
>   without a stated reason. The evidence supports it. In Csaba's runs KW4 was faster than KW1 (1,238 against 1,347 ms
>   with one proof) at about two thirds of its bytes (3.86 against 5.84 MB). On the devnets (d) was the best of three
>   for small nodes, and (c) the worst.
> - **If we had chosen differently.** In Kamil's `leansim` runs, (a) sends 6.3 to 6.8 times one copy, 86 MB per host
>   with four proofs per committee, "about 14 s" of a 50 Mbit/s uplink. (b) sends the fewest bytes but was the slowest
>   with one proof (1,976 ms in Csaba's runs), because each hop waits for a whole proof. (c) pushes many duplicates:
>   51 % more bytes than (d) for a slower result. (e) was level with (d) without adversaries (1,185 against 1,238 ms)
>   at about 12 % more bytes, and took 34 to 62 % less time with withholders or liars. Csaba Kiraly had warned that
>   "when you are in pull mode, ... other nodes can… can just delay you"; his runs measured that delay for (d). But (e)
>   is one author's proposal, measured across two software stacks, and it needs a decoder and parity bytes.
> - **Status.** (d): Devnet (pq-devnet-4). (c): Devnet (pq-devnet-3), given up. (a): Devnet (pq-devnet-2). No fork
>   contains aggregate proofs. "It's not for mainnet, definitely", Kamil had said of version 1 (2 December).

### 34.6.8 What the EIP leaves open, and how it became the devnet protocol

The EIP is honest about its gaps. Table 34.14 collects them, with the places in the text where they stand.

Table 34.14 - What WOOF leaves open (EIP-8529 at `2d8a596`, 23 December 2026)

| Item | What the EIP says | Where |
|---|---|---|
| Reference implementation | still open | Reference Implementation |
| Discussion forum | `discussions-to: ???` | front matter |
| Erasure coding | "The networking scheme could be extended by erasure coding the chunks, so that a receiver can reconstruct the proof from a subset of chunks." A change with 32 + 32 chunks is proposed | Open questions |
| Fetching every aggregate | nodes fetch every aggregate, although a proposer includes one per committee; a node MAY stop requesting an aggregate once it holds a valid one with the same attestation data and committee whose attesters include all of its attesters | Dissemination |
| Duplicate headers | "A peer can get the header of an aggregate from several nodes ... Announcing the first chunk without delay, or pushing to fewer peers, may lower this." With relays that do not push, only requests can duplicate a header (our reading) | Open questions |
| Other proofs | "The same scheme applies to other leanVM proofs that are broadcast with a signature of their producer" | Open questions |
| Pushes per peer | a node "MAY limit how many chunks of an aggregate it pushes to one peer"; no number | Dissemination |
| Invalid proofs | "The aggregator is not penalized for it." | Security Considerations |
| Restart of a peer | only in `consensus/woof.md`: a peer that restarts with the same peer ID has lost its chunks, the others may not send them again, and it is penalized if it announces fewer chunks than before | Open questions of that text |
| Stream order and direction | "Leaving out the header relies on the stream delivering messages in order"; the merged Waggle text fixes framing and which end writes (Section 34.2) | Security Considerations |
| Scoring | REJECT "SHOULD penalize the sender"; no score function | Validation |

**How it became the devnet protocol.** On the peer-to-peer call #12 of 2 December 2026, Kamil described WOOF as "it's
only segmentation" (no erasure coding) and "We don't have a thing called mesh". Csaba Kiraly saw agreement: "on the
selection of techniques that we want, there's convergence." Then Kamil put two questions to the call. First: "I think
we kind of have the consensus that we don't want to use gossip-sub. Correct me if I'm wrong." After a pause: "No one
disagreeing, that's good." Second: "I think we also had an agreement, at least in Mumbai, that, yeah, we want to build
new protocols on top of Waggle. ... Anyone is against that?" The transcript records no objection.

Kevaundray Wedderburn checked the result: "So this is a decision for version 1, right?" Kamil: "Yes." "It's not for
mainnet, definitely." Csaba: "Don't call it final." Kamil: "it's final for the devnet, for the upcoming devnet, okay?"
So the calls fixed a name, a carrier and a devnet, not a mainnet protocol. The specification was frozen on 4 December
and ran from 10 December.

**What comes next.** pq-devnet-5 is planned with WOOF over Waggle as announce and pull; it has no launch date. On the
call of 16 December Kamil said "we might just stick with WOOF". The devnets of PQ Orbit do not use it. Mikhail Kalinin
named the place where WOOF may fit best: "Announce and pull fits DC well where we really can trade latency for low
bandwidth consumption" (chat, 2 December).

> **Status (23 December 2026).** WOOF is a **Devnet** protocol. Its specification is an open pull request in two places,
> EIP-8529 (ethereum/EIPs #12792, `discussions-to: ???`, no reference implementation yet) and `consensus/woof.md`
> (ethereum/network-specs #343). No consensus specification and no fork contains it. It ran on pq-devnet-3 and
> pq-devnet-4.

## 34.7 Framework versus policy: why "is Waggle fast?" has no answer

On the call of 18 November 2026 Kamil Salakhiev reported that Lighthouse now had an implementation of EIP-8411 over
Waggle, and said of his own simulations of the same approach: "It seems nice, like, in terms of bandwidth savings, at
least". Mikel Cortes of ProbeLab asked "how much Waggle is
resilient compared to gossipsub", in Kamil's words. Questions like these sound simple. They are not, because the word
"Waggle" in them points at different things.

### 34.7.1 One carrier, many policies

Separate two layers. A **framework** (or carrier) is what all users of Waggle share: topic streams, the
`ObjectPieces` message, framing, queues. A **policy** (or schedule) is the set of rules that decides which piece goes
to which peer and when: push targets, announcement timing, requests, timeouts, stopping. Section 34.2 showed that the
Waggle specification contains nothing of the second layer. Table 34.15 shows what different users put there.

Table 34.15 - Policies that run on Waggle (23 December 2026)

| Policy | Push | Announce | Pull | Peer set | Where it is written |
|---|---|---|---|---|---|
| Engine of the Nim implementation (defaults) | each new piece to 50 random subscribed connections, forwarded to 50 | metadata only, to 50 other random connections | through the application's callback | all subscribers | nim-libp2p, "managed dissemination" |
| EIP-8411, PR #12671 | each chunk to 2 trackers with the fewest pending messages, for 250 ms (builder: always) | `have` bitmap to every peer, at most every 50 ms after the first | `request` bitmap, 1 per peer, after 100 ms; again after 500 ms + 16 µs per byte | every peer on the topic | EIP text (Section 34.4) |
| EIP-8411, PR #12674 (Wildcomb) | recommended: each new chunk until 2 relation peers hold it; "a node MAY choose differently" | holdings at once to the relation peers; offers to at least 6 others every 700 ms | rarest first, 1 per peer; another peer after 200 ms | a relation of about 8, formed with `Graft` and `Prune` | draft EIP text (Section 34.4.7) |
| SEACAST's Waggle binding | SEACAST's rules (Chapter 35) | SEACAST's holdings | SEACAST's asks | its own GRAFT and PRUNE; a mesh of about 8 | `seacast-bindings.md` §3 |
| EIP-8334 | new votes to 8 random peers every 20 ms | index lists to 2 random peers every 100 ms | `requests` list; no timeout given | random peers | EIP text (Section 34.5) |
| EIP-8577 (chunks of the beacon block) | example schedule: each new chunk until 4 relation peers hold it (6 with an uplink of 500 Mbit/s or more); the proposer 2 copies of each | a holding to every peer when the header is accepted, then one to the sender of each chunk; offers at once to relation peers that get no push, and every 700 ms to at least 6 others | rarest first, 1 per peer; another peer after 200 ms | a relation of about 8, formed with `Graft` and `Prune` | draft EIP, open pull request #13020 (Section 36.11.7) |
| WOOF, EIP-8529 (proofs) | only the aggregator: each chunk to 2 peers not known to hold it, fewest pending messages first; the first chunk to a peer carries the signed root | `have` bitmap to 6 peers per round, a round every 50 ms, until every peer knows | `request` bitmap, rarest chunk first, 1 per peer and aggregate, at once; again after 500 ms + 16 µs per byte | every peer on the topic | EIP-8529, open pull request #12792 (Section 34.6) |
| WOOF's first draft (KW1; `leansim` and pq-devnet-3) | each piece to at most 2 peers with the shortest send queues, for 250 ms (producer: always) | inventory every 50 ms | rarest first, 1 open request per peer and proof, from 100 ms; another peer after 550 ms | about 33 connections per host | `src/node/subnet_proof_waggle.rs` |

All eight run on the same two messages. EIP-8577 is written for any transport with a few properties, and names Waggle as
the preferred one (Chapter 36, Section 36.11.7). SEACAST's
binding states the relation directly. It calls Waggle "a transport", maps every SEACAST message into one
`ObjectPieces` (the 35-byte group ID as object ID, SEACAST's encoded message as metadata, the compressed chunk body as
pieces), and says: "SEACAST's rules take the place of the draft's dissemination prose" (it means the August draft of
Waggle). It even notes that "Waggle's `ObjectPieces` has the shape of the partial-messages binding's partial message:
a group id, the parts' metadata and the parts", so that a client can move between gossipsub partial messages and
Waggle "by changing mostly where the topic lives".

The same-carrier comparisons in the sources make the point with numbers, and they point in different directions. We
know of five. On go-waggle, with 16 connections per node and 1 MiB payloads, #12671's policy reached its 99th
percentile at 985 ms and SEACAST's tier 4 at 556 ms (Section 34.4.7, with its caveats). In ec-sim on 3 December,
Wildcomb's median node was 29 to 39 % sooner than #12671's, at more bytes (Section 34.4.7). In Kamil's `leansim`
report, with 200,000-byte proofs and one proof per committee, WOOF's 95th-percentile host was ready after 1.44 / 1.43
s (two seeds) and SEACAST's after 1.86 / 1.82 s. In Csaba's runs in the same simulator a day later, SEACAST's
SW-Pull+2 took 1,185 ms and WOOF's KW4 1,238 ms (Section 34.6.7, with its caveats). Each of these four was run by the
author of the schedule that won; in the last one the lead was within one seed's spread. The fifth is the only one on
real clients: on small nodes with 16 committees, WOOF took more than 24 s with a push phase and 6.9 s without. All
these numbers are "Waggle". A reader who quotes any of them as "Waggle's latency" has made the mistake this chapter is
about.

> **Common mistake.** "Waggle is slower (or faster) than gossipsub." A sentence of this form needs three names: the
> Waggle policy (whose rules?), the gossipsub configuration (which extensions, which D?), and the network (which
> links, how many peers, which adversary?). Without them it says nothing. The devnets show it best. On the same
> machines and the same Waggle, one parameter of WOOF decided whether it was better or worse than gossipsub.

### 34.7.2 What the carrier itself decides

The carrier is not irrelevant. Some properties hold under every policy:

1. **No head-of-line blocking between topics**, because each topic has its own stream. On QUIC the streams are
   independent down to the transport (Chapter 6). Over TCP with yamux they are independent only in the application: a
   lost TCP segment still stops all streams, and yamux sends in turn.
2. **The topic is named once per stream**, not in every message: 43 to 52 bytes saved per message for the topics of
   this chapter.
3. **One object ID per message**, so pieces need not repeat what identifies the object. For EIP-8411 the chunk loses
   79 bytes and the message gains the 32-byte object ID: 47 bytes saved per chunk (Section 34.4.2).
4. **No control traffic of its own** beyond one `TopicSubscription` per stream: no IHAVE, IWANT, IDONTWANT, GRAFT,
   PRUNE or heartbeat. Every other control byte on a Waggle topic is a byte the binding chose to send.
5. **Queues and limits** of the implementation: 100 queued messages per send queue and 64 KiB per message in the Rust
   crate, 10 MiB per message in the Go implementation. These shape behaviour under load, and none of them is in the
   specification.

And some properties no policy can get from the carrier, because the specification does not provide them: byte-level
pacing, cancellation of a write that has started, a priority that the receiver can check, and any guarantee that a
piece reaches every subscriber. A binding can work around the first two by queueing less (SEACAST cancels chunks still
in its own queue), and around the last with its own requests and retries, as EIP-8411 does. It cannot make a peer's
priorities checkable.

### 34.7.3 Evidence that would answer the question

So the useful question is "is binding X on Waggle fast enough, on network Y, against adversary Z?" On 23 December 2026
only WOOF has an answer from real clients. The evidence, binding by binding:

- Waggle's authors published no measurements. The one quantitative argument in Lighthouse's code (about
  `REQUEST_DELAY`) cites simulations that were not published.
- Sukun's EIP-8334 numbers (call of 21 October) were for the partial-messages version, from his own slides; the
  claim in the EIP ("up to 30% lower latency and around 50% bandwidth savings") cites no simulation.
- Csaba Kiraly's payload numbers are preliminary and test #12671's rules in his re-implementation: first in a
  non-public harness, then in ec-sim on 3 December, where #12671 runs as Lighthouse's code in ec-sim's port.
- Three devnets compared WOOF with gossipsub on 189 machines (Section 34.6.7). They had no attackers, and most machines
  were fast.
- Kamil Salakhiev's `leansim` report is public and states its settings, but it comes from WOOF's author and moves
  proofs and nothing else (Section 34.6.7). Its later runs add withholding peers, with one seed.
- Csaba's run of the same simulator reproduced Kamil's rows within 8.4 % in time, and added the first
  adversarial cells: withholders and liars made KW4 1.6 to 5.6 times slower (Section 34.6.7). It comes from SEACAST's
  author, compares two software stacks, and leaves out liars that announce only what honest peers announce.
- The Pollinate and WOOF simulations in Sukun's folder of the decoupled-consensus networking repository (100 and 200
  nodes) were written by an agent and say "Not reviewed by a person"; this chapter quotes none of their numbers.

What would settle it: the same binding run by two independent implementations on the same simulated network, against
gossipsub with partial messages and IDONTWANT, with home links of EIP-7870 class and with peers that announce chunks but
do not serve them.

### 34.7.4 Who holds which view

Table 34.16 gathers the positions, with their sources. Most of them were taken before the merge of 11 December, which
settled the difference between the first two rows in favour of the second.

Table 34.16 - Positions on Waggle and its bindings

| Who | Position | Source and date |
|---|---|---|
| jxs (Sigma Prime, opened PR #732) | Waggle should use the metadata to route; applications can raise the fanouts to approach flooding; Waggle came from the need for segmentation, "And if we want segmentation, then speaking about gossip no longer makes sense" | PR #732, 6 August and 25 November; call chat, 18 November; call of 2 December |
| Daniel Knopik (Sigma Prime, co-author) | Waggle is a transport; all routing is application-defined; wrote PR #12671 and the Lighthouse prototype | PR #732, 6 August and 11 November; PR #12671 |
| Sukun Tarachandani (author of the merged text) | "gossip sub v2"; same performance as topic streams plus partial messages, less code; moved EIP-8334 to Waggle; for Izar, no need: "I think pq-orbit will be fine without it [Pollinate, his vote protocol on Waggle] and that's the point of the system, minimal possible changes" | calls of 12 August and 21 October; network-specs #334; P2P #13 chat, 16 December |
| Prysm (Aarsh Shah and colleagues) | supportive, wants to work closely on the Go implementation; asks for a separate Waggle EIP; worried about scoring under priorities | calls of 12 August and 18 November; PR #12671, 19 November |
| Csaba Kiraly (EIP-8411 co-author, SEACAST) | Waggle as transport, yes; #12671's dissemination logic, no ("inefficient"); prefers one well-tested implementation before a switch; on WOOF and SEACAST, "on the selection of techniques that we want, there's convergence", but fault tolerance and withholding should be mapped "before deciding"; recommends SW-Pull+2 for WOOF, which "handles adversaries much better" than KW4, and proposes Wildcomb for payloads | call of 12 August; PR #12671 and #12674, 19 November; call of 2 December; notes of 3 December; EIP-8529 discussion, 16 December |
| Kamil Salakhiev (EIP-8411 co-author, author of WOOF) | sees bandwidth savings; "this thing should not live in libp2p at all"; proposed WOOF on Waggle for proofs; for the next devnet "we might just stick with WOOF"; for Izar, Waggle is an option and not a condition | calls of 12 August, 2 December and 16 December; EIP-8529; ACDC #194, 22 December |
| Mikel Cortes (ProbeLab) | gossipsub "has some resilience built on top of it"; asks for adversarial simulations | call of 18 November |
| Felix Lange (editor of network-specs) | merged Waggle into the shared networking specification; Waggle is "a piece of infrastructure", and proofs need "some kind of custom protocol": "with this WOOF thing, and then we can totally optimize it a bit later" | call of 2 December; network-specs #334, 11 December |
| Nim team (Richard Ramos) | implemented the draft and asked for direction, framing, retries and the single-piece case to be specified; follows the merged text since 19 December | PR #732, 5 November; nim-libp2p |
| Yann Vonlanthen (decoupled-consensus networking) | a new vote and payload broadcast "e.g. on waggle" is a possible avenue for PQ-Gasper, "not clear if enough on its own" | dc-networking post (undated; in the repository since 24 November) and slides dated 17 November |
| Mikhail Kalinin | "Announce and pull fits DC well where we really can trade latency for low bandwidth consumption"; for the part of decoupled consensus that needs low latency it is not the candidate | call chat, 2 December |
| Potuz, Mark (ethDreamer), Justin Traglia | measure gossipsub first; "whatever monster gossipsub is, it is what we have right now, if we can ship with gossipsub PQ we should" (Potuz) | PQ-CL breakout #6, 1 December |

ethp2p, the subject of Chapters 32 and 33, does not mention Waggle in its repository (commit `22d4397`). Sukun
described the two as independent: Waggle "has nothing to do with ethp2p. How we form the connection with the peer or
open new streams is a separate question from how the broadcast protocol should work" (his notes for the call of 12
August). One ethp2p author, Raúl Kripalani, co-authors EIP-8334, whose text now binds onto Waggle.

## 34.8 Status and maturity

> **Status (23 December 2026).**
>
> - **Waggle**: **Specified**, experimental (`broadcast/waggle.md` in network-specs, merged on 11 December). Three main
>   implementations: Nim follows the merged wire format, Go and Rust still have the older field numbers on their main
>   branches. The older draft in libp2p/specs (#732) is still open.
> - **EIP-8411 over Waggle** (ethereum/EIPs #12671): **Proposed**, an open draft pull request without activity since 27
>   November; four correctness points from a co-author unanswered. EIP-8411 itself is a Draft EIP, on its gossipsub
>   text, and was declined for Hegotá on 10 December. Prototype: a draft pull request in Lighthouse (#10604). Stacked
>   draft: #12674, called Wildcomb (coding; SEACAST's messages and schedule). The strawmap of 14 December places "fast
>   payload broadcast" in the fork J*, around the start of 2028.
> - **EIP-8334 over Waggle** (ethereum/EIPs #11905): **Proposed**, a draft EIP in an open pull request, declined for
>   Hegotá on 10 December. Prototype: a Prysm branch that differs from the EIP on the metadata container.
> - **WOOF** (EIP-8529, ethereum/EIPs #12792 and network-specs #343, both open): **Devnet**, on pq-devnet-3 and 4, and
>   planned for pq-devnet-5. In no fork.
> - **EIP-8577** (chunks of the beacon block, ethereum/EIPs #13020): **Proposed**, an open draft pull request; simulated
>   over Waggle by its author (Chapter 36, Section 36.11.7).
> - **Nothing about Waggle runs on mainnet or on a public testnet, and no fork contains it.** The consensus
>   specifications use gossipsub everywhere, for Izar too.

Some statements in this chapter rest on weaker ground than a specification. Here is the list.

- **Call transcripts.** All quotations from the peer-to-peer calls, the PQ-CL breakouts and the All Core Devs calls
  come from automatic transcripts that forkcast publishes as "corrected". They still mangle names and terms; we used
  the transcript, not memory, and marked obvious mis-hearings with brackets.
- **Unrecorded agreements.** The "agreement in Mumbai" (Kamil Salakhiev) and Csaba Kiraly's "As agreed" have no written
  record that we could find; their date and content are unknown.
- **Unpublished simulations.** Lighthouse's `REQUEST_DELAY` simulations, Sukun's EIP-8334 simulations, and the harness
  of SEACAST's payload runs on Waggle are not public. The `leansim` report is public, but why SEACAST was removed from
  it on 1 December is not stated anywhere we could find.
- **Open pull requests.** WOOF and the other two bindings are quoted from pull requests that can still change.
- **The state of the implementations** in Table 34.3 comes from reading the repositories, not from running the code. The
  wire format of a prototype is inferred from the library version that it uses.
- **Agent-written sources.** The Pollinate and WOOF simulations of 4 December in the decoupled-consensus networking
  repository are marked "Not reviewed by a person", and Sukun calls his go-waggle `woof` code "vibe coded". We use
  them only to say what exists.

## 34.9 What changes in the post-quantum era

Waggle itself holds no keys and signs nothing. It runs on libp2p connections, so it inherits whatever the connection
gives: the Noise or TLS handshake and the libp2p peer identity, both built on elliptic curves today. A quantum attacker
who can break those can impersonate a peer at the connection level, and Waggle cannot tell. The replacements are the
subject of Chapter 38. Note one consequence of the design: since scoring lives in the application, a binding's
penalties are attached to libp2p peer IDs, and those IDs change meaning when the identity keys change.

The **payload binding** is in a good position. Every chunk is authenticated by a Merkle proof of SHA-256 hashes, which
a quantum computer does not break in any practical sense (Chapter 25). The whole chain of trust ends in one signature
per payload: the builder's signature on the bid, which commits to `payload_chunks_root` (or, for a self-build, the
proposer's signature on the block, as Csaba Kiraly pointed out). Replace that one signature with a hash-based one and
the binding is post-quantum, at the cost of a larger bid, not larger chunks. The binding's Open questions also note
that "Waggle does not require pieces to be slices of the object, so it can carry erasure-coded chunks as well", which
PR #12674 uses.

The **vote binding** is in a weak position. Its saving comes from deduplicating 128 bytes of `AttestationData`
next to 96-byte signatures. With 2,264-byte leanXMSS signatures the same layout saves 5.3 to 5.5 % of the bytes for 20
to 50 votes (Table 34.8), and a bundle of 50 votes grows to 113,744 bytes. What remains is the per-message saving:
fewer messages, fewer announcements, one 8-byte index per vote in metadata instead of a message ID. Whether a
random-push broadcast of kilobyte votes fits a subnet's deadline on home uplinks is Chapter 36's question. Yann
Vonlanthen's list of avenues calls such a broadcast "not clear if enough on its own"; his overview slides dated 17
November 2026 nevertheless file "New vote broadcast (waggle)" among the ideas to keep for PQ-DC.

**Packets.** At 2,264 bytes no vote fits one packet. Csaba Kiraly's budget of 7 December gives the largest signature
that lets a PQ-Gasper vote travel in two packets: 2,499 bytes on 1,500-byte paths and 2,079 bytes on 1,280-byte paths.
So a vote takes two packets on an ordinary path, with 235 bytes to spare, and three on the narrowest one (our reading
of his table; he counted with 1,556 and 2,404 bytes). One packet would need a signature of at most 1,071 bytes, or
about 1,200 in the best case. Kamil Salakhiev's QUICHE runs found "no cliff at the MTU": 1,731 ms at the 95th
percentile with 1,500-byte messages against 1,698 ms with 1,400-byte messages, in QUIC packets of up to 1,452 bytes.
For a binding this means that a vote is a message of two packets, and that little would be gained by forcing it into
one. On a stream that is busy, Csaba notes, there is no step at the MTU at all. A whole aggregate proof of 1,300
signatures is about 183 packets (258,253 / 1,412).

**Aggregate proofs** of a few hundred kilobytes (Chapter 27) cannot be checked in parts as they are. A carrier for
pieces helps only if the producer commits to its pieces, as the builder does for payload chunks. WOOF does exactly that
(Section 34.6): the aggregator signs a Merkle root over 64 chunks in place of the proof, with the one leanXMSS signature
it already makes. Its own Rationale states the post-quantum point: "The commitment thus relies on hash functions only,
like the rest of the PQ fork." The cost that remains is the size of the signature. At 2,264 bytes it would add 72 % to a
3,125-byte chunk (our arithmetic; EIP-8529 says 77 %, for 2,404 bytes), so the rule that decides when it travels becomes
part of the protocol (Section 34.6.3).

**The first post-quantum fork does without.** Izar was chosen so that it needs no new protocol: no proofs, 256 votes
per slot, gossipsub for everything (Chapter 36, Section 36.11). Its large object is the beacon block, with up to 2.33
MB of signatures. If devnets show that slow nodes get it too late, chunks are the next step, and Waggle is one of the
two carriers proposed for them. On the call that scheduled PQ Orbit, Kamil Salakhiev proposed "an optional change now
for the Izar, and then make it mandatory later, when it becomes more critical" (ACDC #194, 22 December 2026).

## 34.10 Back to the opening problem

We started with objects made of pieces: payload chunks, a slot's votes, a column's cells, a proof's chunks. Gossipsub
treats each piece as a message with its own ID, so a node cannot describe what it holds in one message, and the
control traffic grows with the number of pieces. Waggle's answer is a model in which a node talks about objects: it
names the object once, sends pieces, and describes its holdings in metadata that the application defines. The
specification of this model is small and leaves almost everything open, and that is both its strength and its gap.

The chapter's main result is the distinction between framework and policy. The merged text *requires* that the opener
of a stream reads, that a node keeps one stream per topic, and that it accepts messages from non-subscribers. It says
nothing about who sends which piece to whom. An earlier draft described such a pattern, and its authors disagreed for
months whether the library or the application should run it; the application won. The real dissemination rules live in
the bindings. EIP-8411 over Waggle pushes each chunk to 2 trackers for 250 ms and pulls the rest one chunk per peer at
a time. EIP-8334 over Waggle pushes new votes to 8 random peers every 20 ms and advertises to 2 random peers every 100
ms. WOOF (EIP-8529) adds a signed root that travels with the first chunk a peer gets; only the aggregator pushes, and
everyone else announces and pulls at once. The same carrier also runs SEACAST's quite different schedule. So "is
Waggle fast?" is a question about a binding, a network and an adversary.

What problem remains? A carrier does not make a schedule good. The comparisons on Waggle suggest that the schedule,
and who tuned it for which object, decides most of the latency. For proofs the devnets of December 2026 showed that
WOOF without relay pushes serves slow nodes better than gossipsub, in a network without attackers. In one author's
simulations a rival profile was level without adversaries and much faster with them. And no scheduled fork needs any
of it yet. The next chapter, Chapter 35 (Informed diffusion and SEACAST), takes the schedule seriously: how a builder
at home can push a little, let peers ask for the rest, and fill its uplink without filling it with duplicates. Chapter
37 (Choosing the broadcast layer) then puts the carriers and the schedules side by side.

## Summary

- Waggle is a carrier for objects that nodes rebuild from pieces. It is an experimental specification in
  `ethereum/network-specs` since 11 December 2026 and ran on two devnets; no fork contains it, and Izar does not need
  it.
- Its wire protocol is two protobuf messages: `TopicSubscription`, sent once to open a dedicated stream per topic, and
  `ObjectPieces{objectID, piecesMetadata, pieces}`, whose three fields are opaque bytes that only the application
  interprets.
- The node that opens a stream reads from it; two peers that exchange a topic in both directions need two streams.
- The specification has no mesh, no scoring, no discovery, no fanouts or timers, and no request message. Because
  Waggle cannot read the metadata, it cannot find the peers that miss a piece; the application must.
- The merged text and the August draft number the fields of `ObjectPieces` differently under the same protocol ID, so
  old and new implementations do not understand each other.
- EIP-8411 over Waggle (PR #12671) defines the policy for payload chunks: a node tracks a payload from validating its
  block, announces `have` and `request` bitmaps of 64 bits, pushes each chunk to 2 trackers for 250 ms, and pulls the
  rest one chunk per peer at a time after 100 ms, with a timeout of 500 ms plus 16 µs per byte.
- Pushing only to announced trackers removes the buffering of unverifiable chunks, at the cost of one block validation
  and one one-way latency before the first push at every hop; the envelope is authenticated by the bid signature
  through `payload_chunks_root` and is no longer signed itself.
- EIP-8334 over Waggle (PR #11905) defines a different policy for votes: bundles that share one `AttestationData`,
  pushed to 8 random peers every 20 ms, with validator-index lists advertised to 2 random peers every 100 ms; bundling
  saves about half the bytes with BLS but only 5.3 % for 20 votes with 2,264-byte post-quantum signatures.
- WOOF (EIP-8529, an open pull request) is the third binding: it removes the gossipsub topic
  `beacon_aggregate_and_proof` and sends each aggregate proof as 64 chunks under a Merkle root, which the aggregator
  signs with its one leanXMSS signature in place of the proof.
- The signature travels in a `SignedAggregateHeader` of 2,639 bytes (at 2,264 bytes per signature) with the first
  chunk a peer gets, and only while the peer is not known to hold it; a header in every piece would add about 66 % to
  the reference proof.
- A relay checks the header once and each chunk's 6-hash branch, then forwards; it cannot check the proof, so an
  invalid proof reaches most nodes and the aggregator "is not penalized for it".
- In WOOF only the aggregator pushes, and every other node announces and pulls at once (segmented announce and pull). It
  requests the rarest chunks first, counts requests per peer and aggregate, and has no request/response fallback.
- On three devnets with the same machines, WOOF without relay pushes was the best of three transports for small nodes
  with 16 committees (6.9 s at the 95th percentile, gossipsub 12.3 s); with relay pushes it was the worst (over 24 s).
- In Kamil Salakhiev's `leansim` runs (3,713 hosts, 200,000-byte proofs, proofs only), WOOF with relay pushes was
  fastest with one or two proofs per committee; with four, announce and pull of the whole proof was faster at the 95th
  percentile and sent 45 % fewer bytes, while WOOF kept the only full coverage by 4 s.
- In Csaba Kiraly's runs in the same simulator, WOOF with EIP-8529's settings (KW4) beat WOOF with relay pushes at a
  third fewer bytes; SEACAST's SW-Pull+2 was level with it without adversaries and took 34 to 62 % less time
  with withholders or liars, in runs that cross two software stacks.
- EIP-8411 and EIP-8334 were declined for Hegotá on 10 December 2026; both Waggle bindings are open pull requests.
- "Is Waggle fast?" has no answer without naming the binding, the network and the adversary: on the same machines and
  the same carrier, one parameter of WOOF made it better or worse than gossipsub.
- The carrier still matters for what every binding shares: separate streams per topic, no per-message topic string, no
  control traffic of its own, and implementation limits that the specification does not set.

## Check yourself

1. List every rule of the Waggle specification that carries MUST or MUST NOT. What would an implementation that follows
   only those rules still have to decide?
2. Why can a Waggle library that treats `piecesMetadata` as opaque not forward a piece to "peers that are known to be
   missing" it, as the August draft described? Name the two ways out, and say which one the merged text took.
3. Compute the largest Waggle message that EIP-8411 over Waggle allows, and explain why the Rust crate's
   default limit would break the binding.
4. In the walk-through of Section 34.4.5, Bob has only 6 peers that announce chunks, and the push phase delivered
   none of the chunks he lacks. With a round trip of 150 ms and 7 ms per chunk on the servers' uplinks, about how long
   do his last 24 chunks take to pull? What does this say about `MAX_REQUESTS_PER_PEER`?
5. What breaks if a node sends a chunk to a peer that has not sent any `ChunkMetadata` about the payload? Answer for the
   receiver and for the sender.
6. EIP-8411's gossipsub text lets a relay check a chunk against a bid seen before the block; the Waggle text does not.
   Give one advantage of each choice.
7. Compute the size of an `AttestationBundle` of 20 votes with BLS signatures and with 2,264-byte signatures, and the
   saving against single attestations in each case.
8. A colleague says: "Waggle reached its p99 in 985 ms, SEACAST in 556 ms, so Waggle is slower." Correct the sentence.
9. EIP-8334 over Waggle requires upgraded nodes to bridge votes between Waggle and gossipsub; EIP-8411 over Waggle
   requires a fork. Why do the two bindings deploy so differently?
10. Which parts of EIP-8411 over Waggle depend on elliptic curves or pairings, and what would a post-quantum version
    have to change?
11. Compute the largest Waggle message that WOOF allows. Does a node have to raise or lower the Rust
    crate's default limit for the topic?
12. Take the reference proof of 258,048 bytes and a committee of 1,537. How many bytes would a header in every piece
    add to one copy of the proof? What does WOOF's rule for the header cost instead, and what does that rule assume
    about the stream?
13. EIP-8411 over Waggle pushes chunks only to peers that announced the payload; WOOF's aggregator pushes to peers
    that announced nothing. Why can WOOF do this, and why can the payload binding not?
14. In Section 34.6.6, Bob requests a chunk of 4,032 bytes from Carol at t = 7.375 s, and nothing arrives. From when
    should he ask another peer that announced the chunk? Which part of the timeout dominates, and why?
15. An aggregator signs a valid header whose `proof_chunks_root` commits to 64 chunks of random bytes. Follow them
    through the network: what do relays check, where is the fraud found, and who is penalised?
16. A colleague says: "leansim shows that WOOF is the fastest way to broadcast proofs." Correct the sentence.
17. EIP-8529 sets `PUSH_PHASE` and `REQUEST_DELAY` to 0. What does a relay do with a new valid chunk? What happens to a
    node when a fifth of its peers announce chunks but never serve them?
18. A node with the merged wire format receives an `ObjectPieces` message from a node with the August format. The
    message has an object ID and metadata, and no pieces. What does the new node read? Why does neither side notice at
    the start?

### Answers

1. A TopicID is at most 1,024 bytes long. Of several streams for a topic from one peer, keep the one with the highest
   stream ID and reset the others. Accept messages from peers that are not subscribed. Do not reset a stream if the
   topic may be used with that peer later. Everything else is open: which peers get a piece, how many, when metadata
   is sent, how requests work, timeouts, retries, size limits, when to stop, scoring.
2. Finding peers that miss a piece requires comparing the piece with each peer's metadata, and only the application
   knows what the metadata means. An engine asks the application through a callback and keeps fanouts of its own (the
   first Rust crate, and the managed mode of the Nim implementation). A transport removes the engine and lets the
   application send every piece itself. The merged text took the transport.
3. `max_chunk_length` = 197 + 163,840 = 164,037 bytes; `max_compressed_len` = 32 + 164,037 + 27,339 = 191,408 bytes; the
   limit is 191,408 + 1,024 = 192,432 bytes. The crate's default of 65,536 bytes would reject every chunk larger than
   about 64 KiB, so the binding MUST raise the limit for its topic.
4. 24 / 6 = 4 rounds of about 150 + 7 = 157 ms, so about 0.63 s. With one request outstanding per peer, the pull rate
   grows only with the number of announcing peers; a node with few peers depends on the push phase, and a higher limit
   would speed it up at the price of a larger queue at each server.
5. The receiver tracks no such payload (or has not told anyone that it does), so it drops the chunk without buffering;
   it may penalise the sender slightly unless it stopped tracking recently. The sender breaks a MUST NOT and wastes
   upload on bytes that are thrown away.
6. Gossipsub text: chunks can flow before a relay has validated the block, which saves the block validation and the
   announcement round on every hop. Waggle text: no node ever buffers unverified chunks, so there is no buffer to bound
   and no rule to punish chunks of blocks that never arrive.
7. BLS: 144 + 20 × 104 = 2,224 bytes against 20 × 240 = 4,800 bytes, a saving of about 54 %. With 2,264-byte
   signatures: 144 + 20 × (8 + 2,264) = 45,584 bytes against 20 × 2,408 = 48,160 bytes, a saving of about 5.3 %.
8. Both numbers are for policies running on the same Waggle implementation (go-waggle, 16 connections): 985 ms for
   PR #12671's rules, 556 ms for SEACAST's tier 4, in a preliminary, non-public run by SEACAST's author. The sentence
   should compare the two schedules, with the caveats, and say nothing about "Waggle" as such. A second same-carrier
   comparison, for proofs in `leansim`, put SEACAST behind WOOF; it was run by WOOF's author with SEACAST's constants
   for 1 MiB. Two more came on 3 December from SEACAST's author: Wildcomb against #12671 in ec-sim, and SW-Pull+2
   against WOOF's variants in `leansim`. Each of these comparisons favours the schedule of the person who ran it.
9. EIP-8334 changes only how existing `SingleAttestation`s travel; validator indices make bridging a field copy, so old
   and new nodes can coexist. EIP-8411 over Waggle changes consensus objects (the bid gains `payload_chunks_root`, the
   envelope loses its signature and its block root) and removes the gossipsub topic, so every node must switch at one
   fork.
10. The chunks and their proofs are SHA-256 Merkle proofs, safe enough. The root is trusted because of the builder's
    BLS signature on the bid (or the proposer's signature for a self-build), and Waggle runs on libp2p connections with
    elliptic-curve handshakes and identities. A post-quantum version needs a hash-based signature on the bid (one per
    payload) and post-quantum connection security (Chapter 38); the chunk format need not change.
11. `max_piece_length` = 8 + (4 + 6,683) + (197 + 16,384) = 23,276 bytes; `max_compressed_len` = 32 + 23,276 +
    3,879 = 27,187 bytes; the limit is 27,187 + 1,024 = 28,211 bytes. The crate's default of 65,536 bytes is larger,
    so the node lowers the limit for the topic ("Nodes MUST set the maximum message size of Waggle for the topic to
    this limit"). EIP-8411 over Waggle has to raise it to 192,432 bytes. These are EIP-8529's figures, derived for the
    November 2,404-byte signature. Re-derived for 2,264 bytes, the header bound is 6,543 bytes and the limit
    28,048 bytes (our arithmetic, Section 34.6.3); the answer to the question stays the same.
12. At 2,264 bytes per signature the header is 2,639 bytes, 2,643 with its list offset. In every one of 64 pieces:
    64 × 2,643 = 169,152 bytes, 66 % of the 258,048-byte proof. Under WOOF's rule
    the header goes once to each peer that is not known to hold it, so Alice's push to 32 peers costs 32 × 2,643 =
    84,576 bytes. Duplicates remain, because a peer can get first chunks from several nodes before its announcement
    reaches them (`leansim`, with relay pushes and a 2,400-byte signature: 7.6 to 9.1 % of the bytes). Without relay
    pushes, only requests can duplicate a header (our reading). The rule
    assumes that the stream delivers messages in order, so that a chunk without the header never overtakes the chunk
    that carried it.
13. In WOOF every first piece carries its own means of verification: the signed header. A receiver that never heard of
    the aggregate checks the header and the branch, keeps the chunk and forwards it. In EIP-8411 over Waggle the
    commitment is the root in the builder's bid, which a node trusts only after it validated the block. A chunk that
    arrives earlier cannot be checked, and the binding does not buffer it, so a push to a peer that is not tracking
    is wasted.
14. 500 ms + 4,032 × 16 µs = 564.5 ms, so from about 7.375 + 0.565 ≈ 7.94 s. The fixed 500 ms is 89 % of the timeout:
    the per-byte part assumes 0.5 Mbit/s and was set for payload chunks of up to 163,840 bytes, where it adds 2.6 s.
    For small proof chunks it adds only 64.5 ms.
15. The header passes every check, and every chunk passes its branch check against the signed root, so relays forward
    the chunks. Each node finds the fraud only when it holds all 64 chunks and `stark_verify_aggregates` fails; by then
    its peers hold most of them. The node SHOULD stop pushing and requesting the chunks and does not penalise its
    peers, and "The aggregator is not penalized for it." The cost is one useless proof of up to 1 MiB per aggregator
    and slot; on gossipsub it stopped at the first hop.
16. In `leansim` WOOF reached 95 % of hosts first with one or two proofs per committee (1.44 / 1.43 s and 1.86 / 1.84
    s). With four, announce and pull was faster (2.03 / 2.07 s against 2.87 / 2.88 s) and sent 45 % fewer bytes; WOOF
    kept the only full coverage by 4 s. The runs move proofs only, without loss or other traffic, on a network where
    supernodes hold 96 % of the validators, with constants that were not tuned for proofs, by the author of WOOF.
    Csaba Kiraly's runs of 3 December in the same simulator reproduced these rows, found the 0 ms variant (KW4) faster
    than WOOF with relay pushes, and found SEACAST's SW-Pull+2 level with KW4 and much faster under attack. On the
    devnets WOOF was the best only without relay pushes, only for slower nodes and only with many committees. Say
    "fastest at the 95th percentile with one or two proofs per committee in one simulator, in its author's runs".
17. A relay pushes nothing: it announces the chunk within 50 ms, asks at once for chunks it lacks (one request per peer
    and aggregate, rarest first) and serves requests. Only the aggregator pushes. A withholder holds a request until
    the timeout of 564.5 ms, and only then does the node ask another announcer. In Csaba Kiraly's runs (928 hosts, one
    proof per committee), 20 % withholders slowed KW4 from 1,238 to 3,400 ms at the 95th percentile, and 40 % to
    6,525 ms. SW-Pull+2, with two spare asks, took 1,502 ms with 20 % withholders. These are one author's runs
    across two stacks, without CPU costs.
18. The August format sends the object ID as field 2 and the metadata as field 3. The new node reads field 2 as metadata
    and field 3 as pieces, and finds no object ID. All fields are optional byte strings, so the message is well formed.
    The peers agreed on `/waggle/1.0` before, because the protocol ID did not change, and `TopicSubscription` has the
    same field number in both versions.

## Terms introduced

- **Waggle** - an experimental messaging protocol of `ethereum/network-specs` (`/waggle/1.0`) for objects that
  nodes rebuild from pieces, with one stream per topic, one data message with opaque fields, and no mesh or scoring.
- **object (Waggle)** - the application-defined thing that subscribers converge on, such as a payload or the vote set
  of a slot, named by an opaque object ID.
- **piece** - a part of an object that can be transferred and, in Ethereum's bindings, verified on its own; not
  necessarily a slice of bytes.
- **piece metadata** - the application's encoding of which pieces a peer holds and wants, carried in
  `piecesMetadata`.
- **view (of a peer)** - what a node believes a peer holds, built from the peer's metadata and the pieces exchanged.
- **topic stream** - a dedicated libp2p stream that carries one topic between two peers, opened with a
  `TopicSubscription`.
- **`TopicSubscription`** - the Waggle message, with one field `topicID`, that opens a topic stream.
- **`ObjectPieces`** - the Waggle data message, with optional `objectID`, `piecesMetadata` and `pieces`, all opaque
  bytes.
- **publish fanout, forward fanout, gossip fanout** - implementation parameters (not in the specification) for how
  many peers get a new piece, a forwarded piece, and metadata only.
- **engine design / transport design** - the two designs debated for Waggle: the library decides where pieces go through
  application callbacks, or it only carries messages and the application decides everything (the specification of
  December 2026).
- **binding** - a specification that maps an application's objects onto a carrier and gives the rules for using it,
  such as EIP-8411 over Waggle.
- **framework (carrier) versus policy (schedule)** - what all users of a dissemination protocol share, versus the rules
  that decide which piece goes to which peer and when.
- **tracking a payload** - in EIP-8411 over Waggle, the state a node keeps for a payload from validating its block until
  500 ms after the end of the next slot; only tracking peers receive chunks.
- **tracking window** - the period during which a node tracks a payload.
- **`ChunkMetadata`** - EIP-8411 over Waggle's metadata: `slot`, and the 64-bit vectors `have` and `request`, 24 bytes.
- **push phase** - in EIP-8411 over Waggle, the 250 ms after a node's first valid chunk of a payload during which it
  pushes chunks; afterwards it only announces and serves (the builder is exempt). In WOOF it is 0 ms,
  so only the aggregator pushes.
- **announce, request, serve** - in EIP-8411 over Waggle, sending a changed `have`, asking announcers for chunks through
  `request`, and answering such requests, at most one outstanding per peer.
- **`AttestationBundle`** - EIP-8334's container of up to 50 votes of one committee with one shared `AttestationData`
  and separate signatures.
- **`CommitteeAttestationPartsMetadata`** - EIP-8334's metadata: a committee index and lists of validator indices held
  (`available`) and wanted (`requests`).
- **bridging** - in EIP-8334, the duty of upgraded nodes to copy valid votes between the Waggle and gossipsub topics of
  a subnet.
- **WOOF** ("Waggle Proofs") - "Fast leanVM Proof Broadcast", EIP-8529, which carries post-quantum aggregate proofs over
  Waggle as 64 chunks under a signed Merkle root.
- **`AggregateHeader` / `SignedAggregateHeader`** - WOOF's version of `AggregateAndProof` with `proof_chunks_root` in
  place of the proof, and the same with the aggregator's leanXMSS signature; 2,639 bytes for a committee of 1,537 at
  2,264 bytes per signature.
- **`proof_chunks_root`** - the root of a Merkle tree whose leaves are the SHA-256 hashes of the 64 chunks of a proof.
- **`AggregateID`** - WOOF's object ID: slot, aggregator index and the root of the `AggregateHeader`, 48 bytes.
- **`ProofChunkMetadata`** - WOOF's metadata: the 64-bit vectors `have` and `request`, 16 bytes, with no slot.
- **`AggregatePiece` / `ProofChunk`** - WOOF's piece: one chunk with its index and 6-hash branch, plus the signed
  header when the receiving peer is not known to hold it.
- **known to hold the header** - in WOOF, a peer that announced a non-empty `have`, sent a valid chunk, or was sent the
  header before; such a peer gets chunks without the header.
- **tracking an aggregate** - in WOOF, the state a node keeps from the first message whose `AggregateID` passes the
  checks until 500 ms after the end of slot `slot` + 2.
- **rarest first** - a request order in which a node first asks for the chunks that the fewest of its peers announced.
- **announce and pull** - a broadcast in which a node only announces what it holds and peers request it; no piece is
  pushed unasked.

- **segmented announce and pull** - EIP-8529's own description of WOOF with `PUSH_PHASE` and `REQUEST_DELAY` at 0:
  only the aggregator pushes chunks, and every other node announces what it holds and requests what it lacks at once.
- **KW1, KW4** - in Csaba Kiraly's runs, WOOF as first drafted (250 ms push phase, 100 ms request delay) and WOOF with
  both set to 0, the settings of EIP-8529.
- **SW-Pull+2** - a SEACAST profile for WOOF: 13 data and 13 parity chunks, no pushes, one ask per peer and proof, and
  two spare asks beyond the chunks a node lacks.
- **Withholder / liar** - adversarial peers in Kiraly's runs: a withholder announces chunks but never serves them; a
  liar also announces every chunk of a proof.
- **Wildcomb** - Csaba Kiraly's name for his variant of EIP-8411 over Waggle (PR #12674), with Reed-Solomon coding and
  SEACAST's messages and schedule.

## Sources and further reading

Primary sources:

- Waggle, `broadcast/waggle.md` in ethereum/network-specs, merged as pull request #334 (11 December 2026, commit
  `5c424d4`): https://github.com/ethereum/network-specs/blob/master/broadcast/waggle.md
- libp2p/specs PR #732, "waggle: initial version" (open), https://github.com/libp2p/specs/pull/732 - the draft of
  August and its whole review; its text:
  https://github.com/libp2p/specs/blob/9328b68f8375c54dbe197e1814014a9c916ca5a4/pubsub/waggle.md
- ethereum/EIPs PR #12671, "Update EIP-8411: Disseminate payload chunks over Waggle" (open, draft),
  https://github.com/ethereum/EIPs/pull/12671 - the payload binding, with Csaba Kiraly's review and simulation table.
- EIP-8411 on master, https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8411.md, and the pinned merge,
  https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md - the gossipsub text
  for the side-by-side comparison; discussion:
  https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613
- ethereum/EIPs PR #12674 (draft; read at `921fae2`), https://github.com/ethereum/EIPs/pull/12674 - chunking
  descriptor, Reed-Solomon coding, and the schedule left to nodes; with Csaba Kiraly, "Wildcomb and #12671: two
  schedules for EIP-8411's payload over Waggle", https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb - the ec-sim
  comparison with #12671 of 3 December 2026.
- ethereum/EIPs PR #11905 (EIP-8334, open), https://github.com/ethereum/EIPs/pull/11905 - the vote binding; read the
  commit history to see the move from partial messages to Waggle; discussion:
  https://ethereum-magicians.org/t/eip-8334-bundled-attestation-propagation/29008
- libp2p/specs PR #685 (partial messages), https://github.com/libp2p/specs/pull/685, and PR #729 (Topic Streams),
  https://github.com/libp2p/specs/pull/729 - the gossipsub extensions that Waggle starts from.
- RFC 9218, Extensible Prioritization Scheme for HTTP, https://datatracker.ietf.org/doc/rfc9218/ - the priority scheme
  that QUIC libraries copy for streams.

Implementations and prototypes:

- https://github.com/sigp/waggle-rs - the Rust crate; its PR #2, https://github.com/sigp/waggle-rs/pull/2 (merged on 9
  December 2026), replaced the engine by the transport design, and its PR #3 moves it to the merged wire format.
- https://github.com/dknopik/lighthouse/tree/waggle-eip-8411 and https://github.com/sigp/lighthouse/pull/10604 - the
  Lighthouse prototype of EIP-8411 over Waggle; read `payload.rs` for the constants and their reasons.
- https://github.com/sukunrt/go-waggle - the Go implementation; https://github.com/sukunrt/prysm/tree/eip-8334-waggle -
  the Prysm prototype of EIP-8334 over Waggle.
- https://github.com/iftech/nim-libp2p - the Nim implementation; `docs/waggle.md` describes its two modes, and PR
  #3714 the change of the field numbers.
- https://github.com/dknopik/waggleshop - the Devcon VIII workshop.
- https://github.com/cskiraly/seacast-spec - SEACAST's specification; `seacast-bindings.md` §3 is its Waggle binding.
- https://github.com/kamilsa/leansim - a signature-aggregation simulator that vendors the transport-only Waggle.
- https://github.com/kamilsa/lighthouse/tree/leanvm-proof-broadcast - the Lighthouse prototype of WOOF.
- https://github.com/cskiraly/seacast-go/blob/9ba782c6/README.md - SEACAST in Go, with its Waggle binding.

The proof binding (WOOF):

- ethereum/EIPs PR #12792, EIP-8529 "Fast leanVM Proof Broadcast" (open; head `2d8a596`, 11 December 2026),
  https://github.com/ethereum/EIPs/pull/12792 - WOOF as it stands; the same protocol as a networking specification:
  https://github.com/ethereum/network-specs/pull/343 (open since 22 December). Csaba Kiraly's proposed changes:
  https://github.com/kamilsa/EIPs/pull/3 (coded chunks) and https://github.com/kamilsa/EIPs/pull/4 (spare requests).
- Kamil Salakhiev, report on pq-devnet-2, 3 and 4 (December 2026), https://notes.ethereum.org/@kamilsa/rJc7jEKxQg - the
  first measurements on real clients; Appendix B simulates erasure coding.
- Kamil Salakhiev, "Fast leanVM Proof Broadcast" (WOOF, draft of 23 November 2026),
  https://notes.ethereum.org/@kamilsa/rk_I4TMJme - the draft before EIP-8529: containers, validation, header rule,
  dissemination, open questions and security considerations.
- Csaba Kiraly, "WOOF protocol variants: performance and adversarial evaluation" (3 December 2026),
  https://notes.ethereum.org/@cskiraly/woof-protocol-variants, and "SEACAST for WOOF: the SW-Pull+2 profile",
  https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2 - KW1 to KW5, the SEACAST profiles, withholders,
  liars and the reproduction of Kamil's rows.
- https://github.com/sukunrt/go-waggle/tree/woof-2 - a Go implementation of WOOF.
- Kamil Salakhiev, "Crossing the MTU Is Not the Goal", https://notes.ethereum.org/@kamilsa/r1dqD6wqMg, and Csaba Kiraly,
  "The MTU budget for post-quantum votes", https://notes.ethereum.org/@cskiraly/pq-vote-mtu - how many packets a
  vote takes for each signature size.
- `leansim` report "Propagating committee proofs: three strategies", current version
  https://github.com/kamilsa/leansim/blob/8c91059d/leansim-html/reports/proof-propagation-report.html and the last
  version with SEACAST,
  https://github.com/kamilsa/leansim/blob/1b172434/leansim-html/reports/proof-propagation-report.html - the setup,
  the tables and the author's caveats.
- kamilsa/leansim PR #3, "add seacast node", https://github.com/kamilsa/leansim/pull/3 - the challenge to the
  comparison.
- Peer-to-peer call #12 of 2 December 2026, agenda https://github.com/ethereum/pm/issues/2326, recording
  https://youtu.be/1glZeY1ocuE; transcript, chat and machine summary in
  https://github.com/ethereum/forkcast/tree/12987333/public/artifacts/p2p/2026-12-02_012 (`tldr.json` is the
  machine summary).
- PQ-CL breakouts of 18, 24 and 27 November and 1 December 2026, transcripts and chats in
  https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl - the request for "8411 style propagation
  ... for proofs", the first link to the draft, and the name.
- SEACAST living post, version 3, https://notes.ethereum.org/@cskiraly/seacast - the other piece-based schedule
  that the call compared with WOOF.

Calls, notes and posts:

- Sukun Tarachandani's notes for the call of 12 August 2026, https://hackmd.io/@sukunrt/rkaAZAeUfx, and the recording,
  https://youtu.be/-428cUZ3Mfo - the presentation of Waggle and the discussion of mesh, priorities and upgrade path.
- Peer-to-peer call of 18 November 2026, agenda "8411, waggle discussions", https://github.com/ethereum/pm/issues/2302.
- Transcripts and chats of the peer-to-peer calls, https://github.com/ethereum/forkcast (directory
  `public/artifacts/p2p/`); the calls of the consensus developers, ACDC #193 and #194 among them, are in
  `public/artifacts/acdc/`.
- SEACAST post, https://ethresear.ch/t/26167 - §3 positions Waggle; §5 on specifications that run.
- "EIP-8411: what segmented payload diffusion is made of",
  https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025 - the mechanisms ("cards") that
  Csaba Kiraly maps #12671's rules onto.
- Decoupled-consensus networking repository, https://github.com/ethereum/dc-networking - `posts/pq-gasper-avenues.md`
  (Waggle as avenue 4).
- Li, Paramonov, Vonlanthen, "Attacking P2P Networks: Liveness Attacks on the GossipSub and DOG Gossip Protocols",
  https://arxiv.org/abs/2611.03509 - how selective forwarding can be gamed.


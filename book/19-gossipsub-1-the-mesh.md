# Chapter 19. Gossipsub I: the mesh

> **In one paragraph.** A beacon block must reach about 8,000 consensus-layer nodes within a few seconds, and an
> attestation must reach every node on its subnet before the next deadline. Nobody coordinates the network, many
> nodes run on home connections, and some peers lie. This chapter explains gossipsub, the publish-subscribe protocol
> that does this job on the consensus layer, at the level you need to implement or debug it: topics, the mesh and its
> degree bounds, the heartbeat, GRAFT and PRUNE, fan-out, the lazy IHAVE/IWANT path, Ethereum's message IDs,
> validation before forwarding, flood publishing and size limits. We follow one block hop by hop and measure what the
> mesh costs. Chapter 20 then shows how gossipsub defends itself and how it keeps changing.

**You need:** Chapter 5 (Spreading messages), Chapter 14 (Gasper I, for blocks and attestations), Chapter 17 (libp2p
as Ethereum uses it), Chapter 18 (Discovery and peer management on the consensus layer).
**You will meet again:** Chapter 20 (Gossipsub II: scoring, attacks and evolution), Chapter 21 (Attestations on the
wire), Chapter 23 (Blobs and data availability), Chapter 30 (Lean networking), Chapters 32-33 (ethp2p), Chapters 34
and 35 (Waggle and SEACAST), Chapter 36 (post-quantum votes on gossipsub, simulated).

## 19.1 The problem: one block, 8,000 nodes, a few seconds

At the start of slot N, the proposer Alice signs a block. We place her at the home node in Lisbon: 100 Mbit/s down,
20 Mbit/s up. This chapter takes the block as about 150 KiB. That figure is an unmeasured remark in consensus-specs
PR #5181 ("~150 KiB/slot post-Deneb" for full blocks), not a measurement. The measured mean is smaller: the
snappy-compressed execution block alone was about 79-80 KiB in October 2026 (Chapter 14). We keep 150 KiB as a
round upper case for the arithmetic; with 80 KiB every upload time below is about half as long. Every validator must see the block before it attests. Since the attestation deadline is
4 s after the slot start (Chapter 16), and Alice herself often publishes later than t = 0 s, the network has a budget
of a few seconds, and gossip should use only a small part of it.

Alice keeps about 100 peers (Chapter 18). She knows nothing about the rest of the network except what those peers
tell her. So the question is: **what should each node do with a message, so that every node gets it quickly, without
anyone sending far more bytes than necessary, and without trusting any single peer?**

**Naive answer 1: send it to everybody you know.** This is **flooding**: on first receipt, forward to every peer.
Chapter 5 showed that flooding is fast and survives failed nodes. Now count Alice's upload:

```text
one copy:     150 KiB = 153,600 B × 8 = 1,228,800 bit
at 20 Mbit/s: 1,228,800 / 20,000,000  = 0.061 s per copy
100 peers:    100 × 0.061 s           = 6.1 s of upload
```

Six seconds of upload for one block on Alice's line is already too long. Worse, every node that receives the
block does the same. Each node receives the block once from each of its roughly 100 peers, so it downloads about 100
copies to use one. The book's simulator (section 19.12; model output, not a measurement of Ethereum) shows exactly
this: with flooding, each node receives about 96 useless copies of every message.

**Naive answer 2: send it to one or two peers and let them continue.** This builds a sparse tree or chain. Chapter 5
showed why it fails: one silent or malicious node cuts off everything behind it, and with random peers the path to
the last node is long.

The repair that Ethereum uses is between these extremes. Each node forwards the full message to a small, fixed
number of peers, about 8. Then it tells some other peers, a little later and in a few bytes, which messages it has,
so that any node the first wave missed can ask for them. The first part is **eager push** over a **mesh**; the second
is **lazy push** plus **pull**. Chapter 5 described this hybrid in general terms. This chapter describes the concrete
protocol, **gossipsub**, a libp2p publish-subscribe protocol in which each node forwards full messages to a bounded
set of mesh peers and announces message IDs to others.

> **Status (23 December 2026).** The consensus specification requires "the gossipsub v1 libp2p Protocol including the
> gossipsub v1.1 extension", protocol ID `/meshsub/1.1.0` (phase0 `p2p-interface.md`). This has been mainnet since
> beacon chain genesis on 2020-12-01. Gossipsub v1.2 (`/meshsub/1.2.0`, which adds `IDONTWANT`) is implemented by all
> five consensus-layer libp2p stacks and negotiated when both sides support it, but no consensus-layer fork mandates
> it, neither Glamsterdam nor the fork after Hegotá, Izar. Chapter 20 covers v1.2 and later work.

## 19.2 Topics and subscriptions

### 19.2.1 Publish-subscribe

A consensus node does not want every message type. A node that does not run validators on attestation subnet 12
should not have to carry the about 384 votes per slot that belong to subnet 12. So gossipsub is a
**publish-subscribe** (pub/sub) protocol: messages are published to a named **topic**, and a node receives only the
topics it has **subscribed** to. The phase0 rationale gives the reason for pub/sub at all: it gives
"fire-and-forget" broadcast, and the alternative, a full mesh where everyone talks to everyone, "scales poorly
(O(n^2))".

A gossipsub router keeps one overlay per topic. The block topic has its own mesh, each attestation subnet has its
own mesh, and so on. Two nodes connected by one libp2p connection can be mesh partners on one topic, gossip partners
on a second topic and strangers on a third.

### 19.2.2 The wire: one stream, one RPC type

Chapter 17 showed how the connection is set up. When it is up, each side opens a long-lived stream with protocol
`/meshsub/1.1.0`. Everything gossipsub says travels on that stream as protobuf `RPC` messages. The base pubsub
specification (`libp2p-specs/pubsub/README.md`) and gossipsub v1.0/v1.1 define the message below. Each `RPC` on
the stream is preceded by its length in bytes, as an unsigned varint.

```protobuf
syntax = "proto2";
message RPC {
    repeated SubOpts subscriptions = 1;   // "I (un)subscribe to these topics"
    repeated Message publish = 2;         // full messages
    optional ControlMessage control = 3;  // gossipsub: mesh and gossip
    message SubOpts {
        optional bool subscribe = 1;      // true = subscribe
        optional string topicid = 2;
    }
}
message Message {
    optional string from = 1;             // absent on Ethereum (StrictNoSign)
    optional bytes data = 2;              // the payload: SSZ, then Snappy
    optional bytes seqno = 3;             // absent on Ethereum
    required string topic = 4;
    optional bytes signature = 5;         // absent on Ethereum
    optional bytes key = 6;               // absent on Ethereum
}
message ControlMessage {
    repeated ControlIHave ihave = 1;
    repeated ControlIWant iwant = 2;
    repeated ControlGraft graft = 3;
    repeated ControlPrune prune = 4;
    repeated ControlIDontWant idontwant = 5;   // v1.2, Chapter 20
}
message ControlIHave {
    optional string topicID = 1;
    repeated bytes messageIDs = 2;
}
message ControlIWant { repeated bytes messageIDs = 1; }
message ControlGraft { optional string topicID = 1; }
message ControlPrune {
    optional string topicID = 1;
    repeated PeerInfo peers = 2;          // v1.1 peer exchange
    optional uint64 backoff = 3;          // v1.1, seconds
}
```

One RPC can carry subscriptions, several full messages and several control messages at once. The v1.0
specification calls this **piggybacking**: control messages "can be coalesced and piggybacked on any other message in
the regular flow, for any topic". The `RPC` is the only message type on the stream; everything else in this chapter
is a field inside it.

When two peers connect, each sends an RPC with one `SubOpts` entry per topic it is subscribed to. A Fulu node with
its attestation, sync committee and data column subnets lists about 70 topics (Chapter 17). Later changes are sent
the same way. From this exchange each node knows, for every topic, which of its peers are subscribed. The v1.0
specification calls this set `peers.gossipsub[topic]`.

### 19.2.3 Ethereum's topics

The consensus specification fixes the topic string format:

```text
/eth2/ForkDigestValue/Name/Encoding
/eth2/8c9f62fe/beacon_block/ssz_snappy
```

- `ForkDigestValue` is the 4-byte fork digest in lowercase hex. It changes at every fork, and since Fulu also at every
  blob-parameter-only (BPO) fork (Chapter 18). `8c9f62fe` is the mainnet digest after the second BPO fork of
  2026-01-07, as computed in `sources/notes/discord-cl-networking.md`. Nodes on different forks therefore live on
  different topics and never mix their messages.
- `Name` is the message type, with a subnet number where the type is split into subnets.
- `Encoding` is always `ssz_snappy`: the SSZ encoding, compressed with Snappy in block format (Chapter 3).

"Clients MUST reject messages with an unknown topic." Table 19.1 lists the topics on mainnet and what the next two
forks with a networking change make of them. **Gloas** is the consensus half of Glamsterdam, which reaches mainnet on
26 January 2027. **Izar** is the post-quantum fork after Hegotá; it has a specification but no date. Its main feature,
**PQ Orbit** (Section 31.6), limits how many validators vote in an epoch, so that the network can carry one large
signature per vote without aggregation.

Table 19.1 - Gossip topics on mainnet (Fulu) and after the next forks (specifications of 23 December 2026)

| Topic name | Message type and typical size today (SSZ) | Gloas (Glamsterdam) | Izar |
|---|---|---|---|
| `beacon_block` | `SignedBeaconBlock`, about 150 KiB (see below) | modified | modified |
| `beacon_aggregate_and_proof` | `SignedAggregateAndProof`, about 490 B | modified rules | removed |
| `beacon_attestation_{subnet_id}` (64 topics) | `SingleAttestation`, 240 B | modified rules | 1 topic, 2,408 B |
| `sync_committee_contribution_and_proof` | `SignedContributionAndProof`, 360 B | unchanged | removed |
| `sync_committee_{subnet_id}` (4 topics) | `SyncCommitteeMessage`, 144 B | unchanged | removed |
| `voluntary_exit` | 112 B | unchanged | removed |
| `bls_to_execution_change` | 172 B | unchanged | removed |
| `proposer_slashing` | rare, 416 B | unchanged | new signatures |
| `attester_slashing` | rare, up to about 2 MiB; ignored from 7 January 2027 | ignored | used again |
| `data_column_sidecar_{subnet_id}` (128 topics) | `DataColumnSidecar`, variable | modified | as Gloas |
| `execution_payload` | the block's transactions and data | new | new signatures |
| `execution_payload_bid` | a builder's offer for a slot | new | new signatures |
| `payload_attestation_message` | a vote on the payload, 146 B | new | 2,314 B |
| `proposer_preferences` | a proposer's wishes, 172 B | new | 2,340 B |

Heze, the consensus half of Hegotá, adds no topic; it changes the types on `beacon_block` and `execution_payload`.

- **Attester slashings are off from 7 January 2027 until Izar** (EIP-8560), first under Fulu and then in Gloas and Heze.
  A node answers IGNORE on the `attester_slashing` topic and REJECT to a block that contains an attester slashing. The
  reason is that forging one with a quantum computer, or another attack on elliptic curves, would cost the same however
  many validators it names. Izar turns them on again.
- **Izar has one attestation subnet.** `ATTESTATION_SUBNET_COUNT_IZAR` = 1, and every node subscribes to
  `beacon_attestation_0`. There are no sync committees, no `syncnets`, and `MetaData` moves to version 4 (Chapter 18).
  The light-client topics go too. With 8,192 voting validators per epoch a slot has 256 votes of 2,408 bytes, which is
  616,448 bytes (our arithmetic).

The sizes of the small types are SSZ arithmetic from the specifications; the block size is the unmeasured remark of
section 19.1, and the measured compressed execution block there was about 80 KiB. Two light-client topics also exist
(Chapter 22). Chapter 21 explains the attestation and sync
committee topics; Chapter 23 the data column topics. For this chapter only one fact matters: message sizes range from
144 bytes to hundreds of kilobytes, and **one set of gossipsub parameters serves all of them**.

> **Design decision: one topic per message type and subnet**
>
> - **The question.** How should the network separate message types, encodings and forks (2019-2020)?
> - **The options.** (a) One topic for everything, with a type field inside the message. (b) One topic per message
>   type and per subnet, with the encoding and the fork in the name. (c) Hashed topic names. (d) Encodings negotiated
>   per peer pair.
> - **The choice and the reason.** Option (b). With one topic per type, a node subscribes only to what it needs, and
>   the router can apply per-topic rules (validation, scoring weights, mesh). The encoding sits in the name "for
>   future extensibility with almost zero overhead now"; a client developer argued in 2019 that "during transition
>   periods it's also easy for clients to publish to multiple topics". Negotiated encodings were rejected because they
>   "would require the presence of relayers to translate between encodings and topics so as to avoid network
>   fragmentation". Hashing was rejected because topic names are "a finite domain", so a hash hides nothing, and
>   strings are shorter than a SHA-256 digest (phase0 rationale).
> - **If we had chosen differently.** With (a), every node would receive all 64 subnets of attestations, about 24,600
>   votes per slot instead of a few hundred; Chapter 21 computes that this alone needs about 19.5 Mbit/s. With (d), one
>   client with a different encoding would split the network into groups that cannot read each other. The cost of (b)
>   is visible: a full topic string such as `/eth2/8c9f62fe/beacon_attestation_12/ssz_snappy` is 47 bytes and travels
>   in every copy of a 240-byte attestation (Chapter 21).
> - **Status.** Mainnet since genesis (2020-12-01). Plain SSZ without Snappy was removed before genesis (issue #1931,
>   July 2020) after a client's security audit called two encodings "a security risk that can result in a network
>   partition".

## 19.3 The mesh

### 19.3.1 Router state

The v1.0 specification lists the state a gossipsub router keeps. Learn these five names; the rest of the chapter uses
them.

- `peers.gossipsub[topic]`: connected peers that support gossipsub and are subscribed to `topic`.
- `mesh[topic]`: for each topic *we are subscribed to*, the peers we exchange full messages with. These are our
  **mesh peers**.
- `fanout[topic]`: for each topic we *publish to without being subscribed*, a set of peers we send our own messages
  to (section 19.4).
- `mcache`: the **message cache**, recent full messages kept so that we can answer requests (section 19.5).
- `seen`: a timed cache of the IDs of all messages we have recently received, used to drop duplicates.

### 19.3.2 Building the mesh: GRAFT

The **mesh** of a topic is a random overlay in which every node keeps a few links, called mesh links, and sends every
new message of the topic over all of them. The **mesh degree** is the number of mesh links a node has on that topic.
Gossipsub aims at a target degree `D` and accepts any degree between `D_low` and `D_high`. Ethereum uses `D` = 8,
`D_low` = 6 and `D_high` = 12.

When the application joins a topic (`JOIN(topic)` in the specification), the router picks up to `D` peers from
`peers.gossipsub[topic]` (first from `fanout[topic]` if it has one), puts them in `mesh[topic]` and sends each of them
a **GRAFT**: a control message that "informs a peer that it has been added to the local router's mesh view" for the
topic. On the wire a GRAFT is only the topic string:

```text
ControlGraft { topicID: "/eth2/8c9f62fe/beacon_block/ssz_snappy" }
                        (a 38-byte string)
```

Mesh links are **symmetric**. A peer that receives a GRAFT for a topic it is subscribed to adds the sender to its own
mesh. So if Bob is in Alice's mesh, Alice is in Bob's mesh. This has a consequence that confuses many readers: a node
grafts up to `D` peers itself, but other nodes graft it too, so its actual degree is often above 8. It stays at or
below `D_high` = 12 because of the heartbeat (below).

### 19.3.3 Leaving and trimming the mesh: PRUNE

A **PRUNE** is the opposite control message: it "notifies a peer that it has been removed from the local router's
mesh view". A node sends PRUNE to all its mesh peers when it leaves a topic, and to some of them when it has too many.
Gossipsub v1.1 adds two fields to PRUNE:

- `backoff` (seconds): neither side may GRAFT the other on this topic before it expires. The recommended
  `PruneBackoff` is 1 minute. A GRAFT that arrives during the backoff is answered with another PRUNE and counts as
  misbehaviour in the peer score (Chapter 20).
- `peers`: a list of other peers for **peer exchange** (PX), so that the pruned node can rebuild its mesh. Chapter 20
  discusses when to trust such a list.

### 19.3.4 The heartbeat

Peers come and go; Hermes, ProbeLab's measurement node, saw about 80 % of its connections on the Holesky test network
dropped within seconds (ethresear.ch 19750, 2024). A mesh built once would decay. So every node runs a periodic
procedure, the **heartbeat**, every `heartbeat_interval`. Ethereum sets this to 0.7 s. The heartbeat does three jobs:
mesh maintenance, fan-out maintenance and gossip emission. Mesh maintenance in v1.0 is:

```text
for each topic in mesh:
  if |mesh[topic]| < D_low:                          # fewer than 6
    select D - |mesh[topic]| peers from peers.gossipsub[topic] - mesh[topic]
    add each to mesh[topic]; send GRAFT(topic)        # back to 8
  if |mesh[topic]| > D_high:                         # more than 12
    select |mesh[topic]| - D peers from mesh[topic]
    remove each from mesh[topic]; send PRUNE(topic)   # back to 8
```

Note the two thresholds. A node does not GRAFT when it has 7 mesh peers, and it does not PRUNE when it has 11. The
band from 6 to 12 absorbs ordinary churn without a control message, and each repair returns to 8, the middle of the
band. ProbeLab's Holesky traces confirm that mesh sizes stay inside this band (ethresear.ch 19750).

Gossipsub v1.1 refines the choice of whom to keep and whom to add. When it prunes, it keeps the `D_score` best peers
by score and fills the rest at random. It keeps at least `D_out` peers to which it opened the connection itself
(**outbound** peers), so that an attacker who opens many connections *to* a node cannot fill its whole mesh. When it is
already at `D_high`, it accepts a GRAFT only from an outbound peer. It removes peers with a negative score, and once a
minute it may graft extra well-scored peers if the mesh's median score is low (**opportunistic grafting**). These
rules use the peer score, so Chapter 20 explains them. Ethereum's specification does not set `D_score` or `D_out`;
the libp2p values are "4 or 5" and "2" for a `D` of 6, and each client chooses its own.

> **Common mistake.** "D = 8 means a node has 8 mesh peers." It means the node *aims* for 8 when it repairs. Because
> links are symmetric and other nodes graft it, a node's degree on a topic is anywhere from 6 to 12, and often above 8.
> The simulator described in section 19.12 finds a mean degree of about 10 for a fixed mesh built by random GRAFTs.

### 19.3.5 Forwarding over the mesh

With the mesh in place, the forwarding rule is short. When a node receives a message on a topic it is subscribed to,
it computes the message ID, checks `seen`, validates the message (section 19.7) and, if the message is new and valid,
sends it to every peer in `mesh[topic]`, but never back to the peer it came from or to its original source. That is
all. There is no routing table, no
knowledge of where the message has already been, and no acknowledgement. Each node pushes each new message about 7 to
11 times, and the network is a random graph, so after a few hops nearly every subscriber has a copy.

How many hops? With each node forwarding to about 7 peers that do not have the message yet, the number of reached
nodes grows by a factor of about 7 per hop:

```text
hop:      1     2      3       4        5
reached:  8   ~56   ~400  ~2,800  ~20,000   (8 × 7^(h-1), before overlaps)
```

So the reference network of 10,000 nodes is covered in about 5 hops; a client developer uses the same estimate,
log₈(10,000) ≈ 4.4, rounded to 5 hops. The real count is higher, because the random graph has overlaps and some nodes
lie on long paths: ProbeLab's model of the Ethereum mesh gives a diameter of 7 hops (ethresear.ch 21561, 2025).

> **Design decision: a mesh of degree D = 8 (bounds 6 and 12)**
>
> - **The question.** How many peers should receive the full message from each node, and how far may this number
>   drift before the node repairs it (2019-2020)?
> - **The options.** (a) Flooding: all peers. (b) The execution layer's rule: full copies to √(peers), announcements
>   to the rest (Chapter 10). (c) A tree, such as Plumtree or episub (Chapter 5). (d) A random mesh with the libp2p
>   defaults `D` = 6, `D_low` = 4, `D_high` = 12. (e) A random mesh with a larger degree.
> - **The choice and the reason.** A random mesh with `D` = 8, `D_low` = 6, `D_high` = 12. The rationale in the phase0
>   specification says only that these are "recommended defaults", although the libp2p defaults are 6 and 4; the
>   specification does not record where 8 and 6 came from. The best public evidence is the gossipsub v1.1 evaluation
>   by Protocol Labs (Vyzovitis et al., July 2020), the same report the rationale cites for the heartbeat. Its
>   "Default D" setting is exactly `D` = 8, `D_low` = 6, `D_high` = 12 (its Table 3), and it varied the degree on a
>   testbed of 1,000 honest nodes:
>   `D` = 4 / 8 / 16 / 32 gave a p99 delivery latency of 175 / 139 / 117 / 113 ms and 100k / 227k / 480k / 995k
>   duplicate messages. Going from 4 to 8 buys 36 ms for about twice the duplicates; going from 8 to 16 buys only
>   22 ms for twice the duplicates again. Eight is near the knee of that curve.
> - **If we had chosen differently.** Flooding (a) costs about 100 copies per node (section 19.1). The √(peers) rule
>   (b) does not survive attacks: in the same evaluation it needed more than 11 s, with a p99 of 8 s, under a
>   network-wide eclipse attack, while gossipsub v1.1 kept a p99 of 141 ms. A tree (c) has almost no duplicates but
>   breaks at every silent node. The libp2p default `D` = 6 would save about a quarter of the duplicates. In the
>   simulator (Table 5.4 of Chapter 5 and the README's full sweep) it is slower for a 100 kB message and slightly
>   faster for a 2 MB message, although the 2 MB difference is within seed noise. A larger `D` (e) would help small messages and hurt large ones: every extra mesh peer adds 0.8 s to
>   a home node's queue for a 2 MB message.
> - **Status.** Mainnet since genesis (2020-12-01); unchanged since. One `D` serves every topic, from 144-byte sync
>   committee messages to blocks; this single compromise is a theme of Chapter 20.

## 19.4 Fan-out: publishing without subscribing

A validator must sometimes publish on a topic it does not follow. The main case is the unaggregated attestation: a
validator that is not an aggregator publishes its vote on its committee's subnet once per epoch, and the subnet
changes from epoch to epoch (Chapter 21). Joining the subnet's mesh for one message would cost GRAFTs, PRUNEs and a
stream of other validators' votes.

Gossipsub handles this with **fan-out**: a per-topic set of peers to which a node sends its own messages on a topic
it is not subscribed to. The rule in the v1.0 specification:

- When the node publishes on a topic it is not subscribed to, it looks at `fanout[topic]`. If the set is empty, it
  chooses up to `D` peers from `peers.gossipsub[topic]` and stores them there. It sends the message to each of them.
- At every heartbeat, fan-out maintenance drops `fanout[topic]` if the node has not published on the topic for
  `fanout_ttl`, and tops the set up to `D` peers otherwise.
- Fan-out peers receive no GRAFT; the link is one-way and the node forwards nothing it receives from them on that
  topic, because it does not receive anything there.

Ethereum keeps the libp2p default `fanout_ttl` = 60 s. The phase0 rationale explains why there is no reason to raise
it: fan-out "is primarily used by committees publishing attestations to subnets. This happens once per epoch per
validator and the subnet changes each epoch so there is little to gain". An epoch is 384 s. A validator's next vote
usually comes several minutes later and goes to a different subnet, so a fan-out set is rarely reused, whatever its
lifetime.

If the node later joins the topic, `JOIN` moves the fan-out peers into the mesh first and sends them GRAFTs. Section
19.8 adds one more option for one's own messages, flood publishing, which makes fan-out unnecessary when it is on.

## 19.5 The lazy path: IHAVE, IWANT and the message cache

### 19.5.1 Why the mesh is not enough

The mesh alone delivers to nearly every node, but not reliably to every node. A node can lose mesh peers shortly before
a message arrives. Some of its mesh peers may be slow, overloaded, or silently drop messages. An attacker can try to
fill a node's mesh with its own peers (Chapter 20). The second path of gossipsub covers these cases. It reaches beyond
the mesh, uses few bytes, and is driven by the receiver.

### 19.5.2 The message cache

The **message cache** (`mcache`) keeps recent full messages in **history windows**, one window per heartbeat. The
v1.0 specification defines four operations:

- `mcache.put(m)` adds a message to the current window;
- `mcache.get(id)` returns a message if it is still cached;
- `mcache.get_gossip_ids(topic)` returns the IDs in the newest `mcache_gossip` windows for that topic;
- `mcache.shift()` starts a new window and drops the oldest, so that `mcache_len` windows remain.

Ethereum uses `mcache_len` = 6 and `mcache_gossip` = 3. With 0.7 s heartbeats:

```text
a message is announced for  3 × 0.7 s = 2.1 s
a message is kept for       6 × 0.7 s = 4.2 s  (to answer requests)
```

The `seen` cache is separate and much longer. It holds only IDs, so that a node can drop a duplicate and does not ask
for a message it already had. Its lifetime `seen_ttl` must cover the time during which a copy can still arrive.
Ethereum sets it to `milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)` = 12 s × 32 × 2 = 768 s, two
epochs, because "attestation gossip validity is bounded by an epoch".

### 19.5.3 Gossip emission and IHAVE

At every heartbeat, after mesh and fan-out maintenance, the node emits **gossip**: for each topic in its mesh or
fan-out, it takes `mcache.get_gossip_ids(topic)` and, if the list is not empty, sends an **IHAVE** to some peers on
the topic that are *not* its mesh or fan-out peers. An IHAVE is a control message that lists the IDs of messages the
sender has recently seen:

```text
ControlIHave {
  topicID:    "/eth2/8c9f62fe/beacon_block/ssz_snappy"     38 B
  messageIDs: [ 20-byte ID, ... ]                          20 B each
}
```

How many peers receive gossip? Gossipsub v1.0 sends to `D_lazy` peers; Ethereum sets `D_lazy` = 6. Gossipsub v1.1
makes this **adaptive**: the node sends to a fraction `GossipFactor` of the eligible peers (those with a score above
the gossip threshold), but to at least `D_lazy`. The libp2p recommendation is `GossipFactor` = 0.25; Ethereum's
specification does not set it, and clients use the libp2p value or their own. The v1.1 specification explains the
number: with 3 rounds of gossip, the chance that a given peer hears about a fresh message from this node is

```text
1 - (3/4)³ = 1 - 27/64 = 1 - 0.421875 = 0.578125
```

so "each peer has at least a 50% chance of receiving gossip about a message" from each neighbour that has it. A node
has many neighbours with the message, so the chance that it hears from none of them is tiny.

### 19.5.4 IWANT and the reply

A node that receives an IHAVE checks every listed ID against `seen`. For each ID it has not seen, it sends an
**IWANT**, a control message that requests full messages by ID:

```text
ControlIWant { messageIDs: [ 20-byte ID, ... ] }
```

The peer that announced the ID looks it up with `mcache.get(id)` and sends the full message in the `publish` field of
an RPC, exactly as if it were forwarding it. The requester then treats the message like any other: it validates it,
forwards it to its own mesh, and adds it to its own cache, from which it will announce it in turn.

Gossipsub v1.1 adds limits to this exchange, because IHAVE and IWANT invite spam. A node answers only a limited
number of IWANTs per message and peer; it ignores IHAVEs beyond a cap per heartbeat; and for each IHAVE that it
answered with IWANT, it tracks one random requested ID and penalises the announcer if that message never arrives
(a "broken promise", Chapter 20). Since December 2026 the v1.1 specification names the limits and gives reasonable
defaults: `MaxIHaveMessages` = 10 IHAVE messages and `MaxIHaveLength` = 5,000 message IDs processed per peer and
heartbeat, and `GossipRetransmission` = 3 answers to a peer's IWANT for one message.

> **Example.** Frank's mesh on `beacon_block` consists of six peers that all happen to be overloaded during slot N.
> No full block arrives from them in the first second. At Bob's next heartbeat, Bob, who is connected to Frank but not
> his mesh partner on this topic, picks Frank among his about 22 gossip targets and sends `IHAVE(block ID)`. Frank has
> not seen the ID, so he answers `IWANT(block ID)` at once. Bob finds the block in his `mcache` and sends it. Frank
> pays one round trip plus the wait for Bob's heartbeat, up to 0.7 s, but he gets the block. Without the lazy path,
> Frank would wait until a mesh peer recovered, or would miss the block.

> **Design decision: heartbeat 0.7 s and a 3-of-6 message cache**
>
> - **The question.** How often should a node repair its mesh and announce what it has, and how long should it keep
>   full messages for requests (2020)?
> - **The options.** (a) The libp2p defaults: heartbeat 1 s, `mcache_len` 5, `mcache_gossip` 3. (b) A faster heartbeat
>   with the cache stretched to match. (c) A longer gossip window, 5 or 6 heartbeats.
> - **The choice and the reason.** Option (b): `heartbeat_interval` 0.7 s, "recommended for the beacon chain in the
>   GossipSub evaluation report by Protocol Labs", and `mcache_len` raised from 5 to 6 "to ensure that mcache is
>   around for long enough for `IWANT`s to respond to `IHAVE`s in the context of the shorter `heartbeat_interval`"
>   (phase0 rationale). The idea: a 12-second slot with a 4-second deadline needs repair within a fraction of a second,
>   not after a full second.
> - **If we had chosen differently.** A faster heartbeat has a price that was measured later. ProbeLab found on Holesky
>   that sent IHAVE messages used 23.4 % of a node's total bandwidth, and that for `beacon_block` only about one IHAVE
>   in 100 led to an IWANT (ethresear.ch 19952 and 19686, 2024; a node with about 250 peers). In its duplicates study
>   (ethresear.ch 19921) ProbeLab recommended going back to a 1 s heartbeat, to "reduce the excessive `IHAVE` messages"
>   and the IWANTs for messages already in transit, and limiting concurrent IWANTs. ProbeLab gave no figure for the
>   saving. A simple estimate shows its limit: each ID is still announced in `mcache_gossip` = 3 heartbeats, so the
>   IDs announced per message stay the same; only the number of IHAVE messages, and their per-message overhead, falls
>   by about 30 % (1 - 0.7 / 1.0). In
>   the other direction, a client developer pointed out in November 2020 that 3 windows of 0.7 s give "a window of
>   only 2.1 seconds", and test networks showed unanswered IWANTs; longer windows (c) of 7 to 12 heartbeats were
>   proposed but never adopted. The specification itself allows `mcache_gossip` of "5 or 6 (~4 seconds) if gossip
>   times are longer than expected".
> - **Status.** Mainnet since genesis (2020-12-01); unchanged as of December 2026, despite the 2024 recommendation.

> **Design decision: full messages in the mesh, not announcements**
>
> - **The question.** Should mesh peers push full messages, or announce IDs and let each receiver pull (2019)?
> - **The options.** (a) Eager push of full messages over the mesh, with lazy announcements only as a backup. (b)
>   Announce-and-pull everywhere, as the execution layer does for most transactions (Chapter 11). (c) Hashes only, with
>   the content fetched by request/response.
> - **The choice and the reason.** Option (a). The phase0 rationale: "Entire objects should be sent to get the
>   greatest propagation speeds. If only hashes are sent, then block and attestation propagation is dependent on
>   recursive requests from each peer", and "peers could receive hashes without knowing who to download the actual
>   contents from".
> - **If we had chosen differently.** Pulling costs three link delays per hop (announce, request, body) instead of
>   one. In the simulator of section 19.12, announce-and-pull sends exactly one copy per node but needs 0.84 s to reach
>   all nodes with a 1 kB message, against 0.31 s for the mesh: 2.7 times slower. For large messages on slow links
>   the picture changes, because duplicates then cost seconds of upload; this is why later designs revisit the choice
>   (IDONTWANT, partial messages, coded broadcast; Chapters 20 and 33), and why the 2026 proposals for payload chunks
>   push each chunk to only a few peers and let the others pull (Chapters 34 and 35).
> - **Status.** Mainnet since genesis (2020-12-01). A lazy-push mode for gossipsub (v2.0 draft, `IANNOUNCE`/`INEED`)
>   is a draft that was not merged (Chapter 20).

## 19.6 Message identity

### 19.6.1 Why the ID matters

Three parts of gossipsub depend on recognising a message: the `seen` cache drops duplicates by ID, IHAVE and IWANT
refer to messages by ID, and the message cache is indexed by ID. So the **message ID**, the short value that
identifies a gossip message, decides what counts as "the same message".

The libp2p default ID is the concatenation of the `from` field (the original publisher's peer ID) and `seqno` (a
counter). This identifies a message by *who sent it*, not by *what it says*. Ethereum replaces it with a hash of the
content.

### 19.6.2 The formula

Since the Altair fork (2021-10-27), the message ID is 20 bytes:

```text
if message.data decompresses with Snappy:
    message-id = SHA256(MESSAGE_DOMAIN_VALID_SNAPPY
                        + uint_to_bytes(Uint64(len(message.topic)))
                        + message.topic
                        + snappy_decompress(message.data))[:20]
else:
    message-id = SHA256(MESSAGE_DOMAIN_INVALID_SNAPPY
                        + uint_to_bytes(Uint64(len(message.topic)))
                        + message.topic
                        + message.data)[:20]

MESSAGE_DOMAIN_VALID_SNAPPY   = 0x01000000
MESSAGE_DOMAIN_INVALID_SNAPPY = 0x00000000
```

The topic length is a little-endian 8-byte integer (altair `p2p-interface.md`). In Python:

```python
import hashlib

def message_id(topic: bytes, data: bytes, snappy_decompress) -> bytes:
    """Altair+ gossip message-id; snappy_decompress raises if invalid."""
    prefix = len(topic).to_bytes(8, "little") + topic
    try:
        body = snappy_decompress(data)
        return hashlib.sha256(b"\x01\x00\x00\x00" + prefix + body
                              ).digest()[:20]
    except Exception:
        return hashlib.sha256(b"\x00\x00\x00\x00" + prefix + data
                              ).digest()[:20]
```

Each part of the formula repairs a specific problem:

- **Hash of the decompressed data.** Several Snappy encodings can decompress to the same bytes. Hashing the
  compressed bytes would give one block several IDs, and each would travel as a new message.
- **Two domains.** A message that does not decompress still needs an ID, so that the node can count it as seen and
  ignore it the next time. The domain bytes keep these IDs apart from the IDs of valid messages.
- **The topic.** Added in Altair. Without it, the same bytes published on two topics, or on the old and the new fork
  topic around a fork, would share one ID. A client developer explained the risk in 2022: "a peer could send the same
  message for a different topic and we would simply 'accept' it". The phase0 formula without the topic still exists
  for messages on phase0 topics.
- **20 bytes.** Shorter IDs make IHAVE messages smaller. Section 19.6.3 tells why 8 bytes were tried and abandoned.

"Clients MUST reject messages with `message-id` sizes other than 20 bytes."

### 19.6.3 No origin fields

With content IDs, the `from` and `seqno` fields are not needed. Ethereum goes further and forbids them, together with
`signature` and `key`: clients "MUST enforce this by applying the `StrictNoSign` signature policy". A message that
carries any of the four fields is rejected. Chapter 17 (section 17.11) gives the full decision. In short, the fields
would "expose origin of sender (`from`), type of sender (based on `seqno`)", they add bytes that nothing uses, and
every message that matters already carries a validator's BLS signature inside its SSZ payload. The libp2p pubsub
specification itself recommends `StrictNoSign` "for content-addressed messaging" and "when publisher anonymity is being
sought".

> **History.** The message ID changed three times in the autumn before genesis. Early drafts used the base64 text of
> a hash, which wastes a third of the bytes. PR #2044 (September 2020) switched to raw SHA-256 truncated to **8
> bytes**, after a bandwidth estimate: an IHAVE can list up to 5,000 IDs, "5000*21 = 105kb per heartbeat per peer per
> topic". Three weeks later PR #2089 went to **20 bytes** with the Snappy domains, because "8 byte messages [are]
> unsafe due to ability for attacker to pre-compute lookup table", and because "compressed snappy messages are not
> guaranteed to be unique for a given decompressed message". During the Medalla test network a client developer
> counted "like 4 different versions of the message id" in use at once. Altair then added the topic.

> **Design decision: content-based 20-byte message IDs and no origin fields**
>
> - **The question.** How should gossipsub decide that two messages are the same (2020)?
> - **The options.** (a) The libp2p default `from` + `seqno`, with libp2p signatures. (b) A hash of the compressed
>   data. (c) A hash of the decompressed data, with domains for valid and invalid Snappy (and, later, the topic). (d)
>   Shorter hashes, 8 bytes.
> - **The choice and the reason.** Option (c), 20 bytes. Content addressing lets the network "filter unnecessary
>   duplicates before hitting the application layer" (phase0 rationale). The spec names the cases: "a validator client
>   connected to multiple beacon nodes publishing duplicate gossip messages", duplicated partial aggregates, and
>   "clients re-publishing seen messages". Under (a) each of these copies would be a new message to every node.
> - **If we had chosen differently.** With (a), a staking operator who runs two beacon nodes for one validator would
>   double that validator's traffic everywhere, and the origin peer of every message would be visible. With (b), one
>   block could travel under several IDs. With (d), an attacker could precompute messages whose IDs collide with
>   expected ones; the saving would have been 12 bytes per ID, about 60 kB in an IHAVE listing 5,000 IDs.
> - **Status.** Mainnet since genesis (2020-12-01); the topic is included since Altair (2021-10-27). In Electra "the
>   derivation of the `message-id` remains stable". The ID is also the unit of IDONTWANT (Chapter 20). Chapter 17 has
>   the full decision box on `StrictNoSign`, the policy that removes the origin fields.

## 19.7 Validation before forwarding

### 19.7.1 The problem: relays amplify

A gossip network multiplies every message: each node forwards it to about 8 to 12 peers. This is the purpose for good
messages and a disaster for bad ones. If nodes forwarded first and checked later, one invalid block injected by
Mallory would cost every node on the network a download and a forward before anyone noticed. So the rule in Ethereum
is the opposite: **validate, then forward**. A node passes a message to its mesh only after the application has
checked it.

### 19.7.2 Three results

Gossipsub v1.1 defines **extended validators**: the application returns one of three results for each message.

- **ACCEPT**: the message is valid. Deliver it to the application and forward it to the mesh.
- **REJECT**: the message is invalid. Drop it, do not forward it, and penalise the peer that sent it (the P₄ score
  component of Chapter 20).
- **IGNORE**: do not deliver, do not forward, but do not penalise. The libp2p specification gives the motivating
  cases: "duplicate beacon messages or while an application is syncing its blockchain, in which case it would be
  unable to ascertain the validity of new messages".

The consensus specification lists, for each topic, an ordered set of conditions, each marked `[IGNORE]` or
`[REJECT]`. "If all validations pass, return `ACCEPT`. If one or more validations fail while processing the items in
order, return either `REJECT` or `IGNORE` as specified in the prefix of the particular condition." Since 2025-2026
the conditions are written as executable Python functions, such as `validate_beacon_block_gossip(seen, store, ...)`,
that raise `GossipIgnore` or `GossipReject`.

For `beacon_block` the phase0 conditions are, in order:

1. `[IGNORE]` The block is the first block with a valid signature for its (slot, proposer).
2. `[IGNORE]` The block is not from a future slot (it "MAY be queued").
3. `[IGNORE]` The block's slot is later than the latest finalised slot.
4. `[IGNORE]` The block's parent has been seen (the block "MAY be queued until parent is retrieved").
5. `[REJECT]` The parent passed validation.
6. `[REJECT]` The proposer index is a valid validator index.
7. `[REJECT]` The proposer's signature is valid.
8. `[REJECT]` The block's slot is higher than its parent's slot.
9. `[REJECT]` The finalised checkpoint is an ancestor of the block.
10. `[REJECT]` The proposer is the expected proposer for the slot (IGNORE and queue if the shuffling is not known).

Later forks add conditions, for example on the execution payload (Bellatrix), on the number of blob commitments
(Deneb, Electra) and, in Gloas, on the absence of attester slashings. Read the list as a cost ladder. The cheap checks
come first and are mostly IGNORE: they need only a lookup. The signature check costs a BLS verification and comes
after the node knows that the block is not a repeat. The full state transition and the execution of the payload are
*not* in the list. A node forwards a block after the proposer signature and the proposer index are checked, before it
knows whether the block's contents are valid. This keeps the per-hop delay at milliseconds; the price is that a
proposer can push a signed but invalid block through the network. The specification accepts this risk because only the
scheduled proposer can do it, and only once per slot: the first condition drops every further block for the same slot
and proposer. Bellatrix states the trade-off for execution payloads directly: invalid payloads may propagate, the
denial of service being limited to validators who produce such blocks.

The difference between IGNORE and REJECT is a judgement about intent. An honest peer can send a block whose parent
this node has not seen yet, or a vote that arrives a few hundred milliseconds early. Punishing it would split honest
nodes from each other. A bad signature, by contrast, cannot come from an honest relay, because every honest relay
checks it.

The timing checks need a tolerance, because node clocks differ. `MAXIMUM_GOSSIP_CLOCK_DISPARITY` = 500 ms widens every
slot range on both sides. The specification explains that slot ranges "reduce optionality in DoS attacks", and the
margin keeps gossip from being "overly brittle with respect to clock disparity".

> **Common mistake.** "IGNORE is a mild REJECT, so the message still travels." No: an ignored message is neither
> delivered nor forwarded. The only difference from REJECT is the missing penalty. This has a real consequence for
> attestations that arrive before their block: a node that ignores them will not forward them later, even when the
> block arrives. In 2026 clients still differ here. One client holds back the validation result until the block
> arrives, and go-libp2p-pubsub PR #719 (July 2026) re-validates and forwards a locally re-published message that was
> ignored before; another client team argued that this "disables a certain aspect of DoS-protection".

> **Design decision: validate before forwarding, with three results**
>
> - **The question.** Should a node forward a message before, during or after it checks it, and what should happen to
>   the sender of a bad or unverifiable message (2019-2020)?
> - **The options.** (a) Forward first, check later (fastest per hop). (b) Check everything, including full block
>   execution, before forwarding. (c) Check the cheap and the signature-level conditions first, forward, then do the
>   full processing; with two failure results, REJECT (penalise) and IGNORE (drop silently).
> - **The choice and the reason.** Option (c). Without validation, an invalid message is amplified by every relay. The
>   specification forbids forwarding blocks whose proposer signature the node cannot check, even when it is not synced,
>   "to ensure that such (amplified) DOS attacks are not possible". The expected-proposer check was added in March 2020
>   because otherwise there would be "a size N-1 DoS vector at each slot (for non-assigned proposers)", in the words of
>   a specification author. IGNORE exists because gossipsub v1.1 scoring would otherwise punish honest but early or
>   syncing peers.
> - **If we had chosen differently.** With (a), one invalid 150 KiB block would cost every one of about 8,000 nodes a
>   download and about 8 uploads before the first REJECT, and a peer could not be blamed for it. With (b), each hop
>   would add the full processing time of the block, including the execution of its payload, and five to seven hops
>   would pay it five to seven times in a row. With only REJECT and no IGNORE, a node that is a few seconds
>   behind would lose its mesh peers for being honest.
> - **Status.** Mainnet since genesis (2020-12-01); extended validators came with gossipsub v1.1 (spec PR #1796, May
>   2020). The executable form of the conditions is a change of format, not of behaviour.

## 19.8 Publishing your own message: flood publishing

So far we have seen how a node forwards other people's messages. Its own messages get special treatment in gossipsub
v1.1: **flood publishing**. With `FloodPublish` = true (the libp2p default), a node sends a message it originates "to
all connected peers with a score at or above the publish threshold", whether or not it is subscribed to the topic. The
mesh is still used to forward messages from others. The stated reason is to "counter eclipse attacks and ensure that a
newly published message from an honest node will reach all connected honest nodes", and it also "reduces message
propagation latency as the message is injected to more points in the network".

For a 300-byte attestation, flooding to 100 peers costs 30 kB once per epoch, which is nothing. For a block from
Alice's home line, section 19.1 already did the arithmetic: 100 copies of 150 KiB hold a 20 Mbit/s uplink for about
6 s. A block with blobs in the Deneb era was heavier still, because the blobs travelled as separate sidecars at the
same moment (Chapter 23).

> **Design decision: flood publishing for one's own messages**
>
> - **The question.** Should a node publish its own messages only to its mesh, or to all its peers (2020, revisited
>   2024)?
> - **The options.** (a) Mesh (or fan-out) only, as in gossipsub v1.0. (b) Flood publish on every topic. (c) Flood
>   publish for small messages, mesh only for blocks; or let the operator choose.
> - **The choice and the reason.** In 2020 clients chose (b). A client developer found flood publish "handy to push own
>   validator attestations and blocks for better propagation time", and a specification author wrote: "I think in
>   general that we should use it across the board on our topics". In 2024 home stakers lost blocks with blobs because
>   their uplinks could not push everything in time. Client teams then moved to (c): one team reported in September
>   2024 that it had "disabled flood publish by default for more than 6 months now and haven't seen any latency
>   issues", and others offered an opt-out.
> - **If we had chosen differently.** Flood publish everywhere costs Alice 6.1 s of upload per 150 KiB block on a
>   20 Mbit/s line, against 8 × 0.061 = 0.49 s for 8 mesh peers. The extra 5.6 s delay everything else she sends,
>   including her blob data. Mesh-only publishing on the other hand gives an attacker who controls Alice's few mesh
>   peers a chance to delay her block; flood publishing exists for exactly that eclipse case. For a data-centre node
>   at 1 Gbit/s, 100 copies take about 0.12 s, and flood publishing is cheap and useful.
> - **Status.** A client choice, not specified by Ethereum (November 2026). Large-message publishing is now handled by
>   other means: blobs come from the local mempool through `engine_getBlobs` and data columns are published by many
>   nodes (Chapter 23).

## 19.9 Size limits and the wire format

### 19.9.1 Layers of one message

A block on the wire has four layers. From the inside out:

```mermaid
flowchart TD
    subgraph S["carried on the /meshsub/1.1.0 stream"]
        subgraph R["RPC (protobuf; field 2 #quot;publish#quot;, repeated)"]
            subgraph M["Message (protobuf)"]
                direction LR
                T["<b>topic</b>, 38 B<br/>/eth2/8c9f62fe/<br/>beacon_block/ssz_snappy"]
                subgraph D["data = Snappy block format of ..."]
                    B["<b>SSZ SignedBeaconBlock</b><br/>about 150 KiB"]:::shown
                end
                T ~~~ B
            end
        end
    end
    classDef shown stroke-width:4px
```

Each frame wraps the one inside it. The block itself, with the thick border, is the innermost layer. The outer frame
is the `/meshsub/1.1.0` stream: yamux over Noise/TCP, or a QUIC stream (Chapter 17).

Chapter 21 does the same count for a 240-byte attestation and arrives at about 297 bytes per copy, of which 47 bytes
are the topic string. For a block, the envelope is negligible; for small votes, it is a fifth of the payload.

Snappy uses the **block** format on gossip, not the streaming frame format: "Gossip messages remain relatively small
(100s of bytes to 100s of kilobytes) so basic snappy block compression is used to avoid the additional overhead
associated with snappy frames" (phase0). Snappy also lets a receiver read the uncompressed length from the header
without decompressing, which protects against decompression bombs.

### 19.9.2 The limits

The phase0 specification (since PR #4045, January 2025) derives all gossip limits from one constant,
`MAX_PAYLOAD_SIZE` = 10 × 2²⁰ = 10,485,760 bytes:

```python
def max_compressed_len(n):                # Snappy worst case
    return 32 + n + n // 6
def max_message_size():                   # whole RPC, with 1 KiB for framing
    return max(max_compressed_len(MAX_PAYLOAD_SIZE) + 1024, 1024 * 1024)
```

```text
max_compressed_len(10,485,760) = 32 + 10,485,760 + 1,747,626 = 12,233,418 B
max_message_size()             = 12,233,418 + 1,024        = 12,234,442 B
```

Clients "MUST reject and MUST NOT emit or propagate" messages that break any of three limits: the encoded `RPC`
above `max_message_size()`; the compressed `data` above `max_compressed_len(MAX_PAYLOAD_SIZE)`; the uncompressed
payload above `MAX_PAYLOAD_SIZE` "or the type-specific SSZ bound, whichever is lower". The last clause matters most in
practice. A `SingleAttestation` has a fixed size of 240 bytes, so a 1 MB message on an attestation topic can be dropped
as soon as its Snappy header announces its length.

The type-specific bound comes from the SSZ types: a list type has a maximum length. Gloas uses new list types whose
encoding has no fixed bound of its own. Each of them therefore declares a `LIMIT`, which decoding enforces. An earlier
draft of Gloas wrote separate size constants and count checks by hand; the specification removed them. For data
column sidecars Gloas computes a tighter bound from the blob schedule (`compute_max_data_column_sidecar_size()`).
In Izar no SSZ type bounds the number of signatures in a block, so the `beacon_block` topic checks the counts after
decoding. The largest Izar block has 1,024 attestation signatures of 2,264 bytes, 2,318,336 bytes (our arithmetic),
well below `MAX_PAYLOAD_SIZE`.

> **Design decision: the maximum message size**
>
> - **The question.** How large may one gossip message be (2019, revised 2022 and 2025)?
> - **The options.** (a) A small limit, 1 MiB (`GOSSIP_MAX_SIZE` at genesis). (b) A larger limit, 10 MiB. (c) Larger
>   still, 15 MiB (proposed in December 2024). (d) No global limit, only per-type SSZ bounds.
> - **The choice and the reason.** 1 MiB at genesis, 10 MiB since Bellatrix (2022-09-06), unified as
>   `MAX_PAYLOAD_SIZE` in 2025. Bellatrix raised it because execution payloads "can validly exceed the
>   `GOSSIP_MAX_SIZE` limit (1 MiB)": a block of about 30 million gas "filled entirely with data at a cost of 16 gas per
>   byte can create a valid `ExecutionPayload` of ~2 MiB". A global limit is still needed because blocks are "the only
>   message type without a practical SSZ-derived upper bound" and "cannot be fully verified synchronously as part of
>   gossipsub validity checks", so "invalid messages signed by a validator may be amplified by the network" (phase0
>   rationale). The limit is on the *uncompressed* size "to protect against decompression bombs".
> - **If we had chosen differently.** With 1 MiB, valid blocks would have been unpublishable after the Merge. Without
>   a global limit (d), one signed block of hundreds of megabytes, valid in signature and invalid in content, would be
>   forwarded by every node before anyone executed it. The 15 MiB proposal was decided against at an All Core Devs
>   call in December 2024; at 10 MiB, one maximum-size block already holds a 20 Mbit/s uplink for 4.2 s per copy.
>   This limit is unchanged by Gloas.
> - **Status.** Mainnet: 10 MiB since Bellatrix (2022-09-06), current form since January 2025. Gloas (mainnet
>   26 January 2027) keeps it and gives each new SSZ list type a `LIMIT`.

## 19.10 All the parameters

Table 19.2 collects every gossipsub parameter with Ethereum's value. The first block is set by the consensus
specification; the second block comes from gossipsub v1.1 and is *not* set by Ethereum, so the libp2p recommendation
or each client's own value applies.

Table 19.2 - Gossipsub parameters: libp2p default and Ethereum's value (phase0 `p2p-interface.md`, 23 December 2026)

| Parameter | Meaning | libp2p default | Ethereum | Reason given |
|---|---|---|---|---|
| `D` | target mesh degree | 6 | **8** | "recommended defaults" (see 19.3.5) |
| `D_low` | graft below this degree | 4 | **6** | idem |
| `D_high` | prune above this degree | 12 | **12** | idem |
| `D_lazy` | minimum gossip targets | `D` | **6** | idem |
| `heartbeat_interval` | time between heartbeats | 1 s | **0.7 s** | Protocol Labs evaluation report |
| `fanout_ttl` | lifetime of an unused fan-out set | 60 s | **60 s** | attestations change subnet every epoch |
| `mcache_len` | history windows kept for IWANT | 5 | **6** | covers IWANT at the shorter heartbeat (4.2 s) |
| `mcache_gossip` | history windows announced in IHAVE | 3 | **3** | default; 2.1 s of gossip |
| `seen_ttl` | lifetime of a seen ID | 2 min | **768 s** (2 epochs) | attestation validity is bounded by an epoch |
| `PruneBackoff` | no re-GRAFT after PRUNE | 1 min | not set | v1.1 |
| `UnsubscribeBackoff` | backoff after leaving a topic | 10 s | not set | v1.1 |
| `FloodPublish` | flood own messages | `true` | not set (client choice, 19.8) | v1.1 |
| `GossipFactor` | share of eligible peers that get IHAVE | 0.25 | not set | v1.1 |
| `D_score` | peers kept by score when pruning | 4 or 5 for `D` = 6 | not set | v1.1 |
| `D_out` | minimum outbound mesh peers | 2 for `D` = 6 | not set | v1.1; must be < `D_low` and ≤ `D`/2 |
| `MaxIHaveMessages` | IHAVE messages processed per peer and heartbeat | 10 | not set | v1.1 |
| `MaxIHaveLength` | message IDs processed per peer and heartbeat | 5,000 | not set | v1.1 |
| `GossipRetransmission` | times one message is sent to a peer on IWANT | 3 | not set | v1.1 |
| score weights and thresholds | peer scoring | "TBD" in libp2p | not set: "under investigation" since 2020 | Chapter 20 |
| `MAXIMUM_GOSSIP_CLOCK_DISPARITY` | slot-range tolerance | - | **500 ms** | clock differences |
| `MAX_PAYLOAD_SIZE` | uncompressed payload limit | - | **10,485,760 B** | 19.9 |

Two details of this table are not consistent in the sources, and an implementer should know them:

- **`seen_ttl`.** The parameter list says `milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)`, which is
  768 s. The rationale section still gives the older formula `SLOTS_PER_EPOCH * SLOT_DURATION_MS / 1000 /
  heartbeat_interval`, about 549, a number of heartbeats (about 384 s, one epoch). The genesis specification (v1.0.0)
  said 550 heartbeats, 385 s. The parameter list is normative; the rationale text was not updated.
- **"Recommended defaults".** The rationale calls `D` = 8 and `D_low` = 6 recommended defaults, but the libp2p
  defaults are 6 and 4. Only `D_high` = 12 matches.

## 19.11 One block, hop by hop

We now follow Alice's block of slot N through the mesh and watch one relay, Bob, during two heartbeats. The setting
uses the book's running examples. The numbers that are not from a specification are assumptions, and are marked so:

- Alice: home node in Lisbon, 20 Mbit/s up. She publishes at t = 1.0 s (an assumption; with an external block builder
  the release is often later). Her client has flood publishing off, so she sends to her mesh only. Her
  `beacon_block` mesh has 9 peers.
- Bob: data-centre node in Frankfurt, 1 Gbit/s, 100 peers, of which 98 are subscribed to `beacon_block` and 10 are
  his mesh peers on that topic.
- Block: 150 KiB. Upload time per copy: 61 ms at 20 Mbit/s (section 19.1), 1.2 ms at 1 Gbit/s.
- One-way delay: 50 ms Lisbon-Frankfurt, 10-80 ms between other peers (reference network).
- Gossip validation of a block: 20 ms per hop. This is an assumption, the same as in the simulator of section 19.12;
  the main cost is one BLS signature verification and some lookups.
- Bob's heartbeats happen to fall at t = 1.40 s and t = 2.10 s. Heartbeats are not synchronised between nodes.

### 19.11.1 Hop 1: Alice's uplink

Alice's client encodes the block (SSZ, Snappy), wraps it in a `Message` with the topic
`/eth2/8c9f62fe/beacon_block/ssz_snappy`, computes the message ID, puts it in her own `seen` and `mcache`, and queues
9 copies. Her uplink sends one copy at a time:

```text
copy 1 (to Bob):   leaves 1.000-1.061 s, arrives 1.061 + 0.050 = 1.111 s
copy 9 (last):     leaves 1.488-1.549 s, arrives about 1.60-1.63 s
```

The first hop already shows the main fact about large messages on home links: **the publisher's uplink, not the
network delay, sets the pace.** If Alice's first copies go to well-connected data-centre nodes, the block spreads from
there; if they go to other home nodes, it spreads more slowly. The simulator in section 19.12 shows this as a large
seed-to-seed spread for home publishers.

### 19.11.2 Bob's view during two heartbeats

```mermaid
sequenceDiagram
    participant A as Alice
    participant B as Bob (mesh = 10)
    participant P as Bob's other peers
    Note over A,P: topic /eth2/8c9f62fe/beacon_block/ssz_snappy
    A->>B: 1.111 s: RPC{publish: block}
    Note over B: ID not in seen: new message
    Note over B: 1.131 s: validation done: ACCEPT<br/>(assumed 20 ms) -> block import
    B->>P: 1.131 s: block to 9 mesh peers (not Alice)<br/>9 x 1.2 ms = 11 ms on 1 Gbit/s
    P-xB: 1.16 s: Dave: RPC{publish: block}
    Note over B: ID in seen: duplicate, dropped
    P-xB: 1.19 s: Heidi: RPC{publish: block}
    Note over B: duplicate, dropped
    P->>B: 1.25 s: Erin: GRAFT(beacon_block)
    Note over B: subscribed, no backoff, 10 #lt; 12:<br/>accept, mesh = 11
    P->>B: 1.30 s: Ivan: IHAVE([block ID])
    Note over B: ID in seen: no IWANT
    Note over A,P: heartbeat H1, t = 1.40 s
    Note over B: mesh: 11 is within 6..12:<br/>nothing to do on this topic
    B->>P: 1.40 s: IHAVE([block ID]) to 22 non-mesh peers<br/>0.25 x (98 - 11) = 22
    Note over B: mcache.shift(): block now<br/>in window 2 of 6
    P->>B: 1.46 s: Frank: IWANT([block ID])
    Note over B: Frank lacks the block
    B->>P: 1.46 s: RPC{publish: block} to Frank<br/>served from mcache, 1.2 ms
    Note over A,P: heartbeat H2, t = 2.10 s
    Note over B: mesh: 11, no change
    B->>P: 2.10 s: IHAVE([block ID]) to 22 other random peers<br/>2nd of 3 rounds
    Note over B: mcache.shift(): block now<br/>in window 3 of 6
```

Time runs down the page, and every arrow starts with its time. The right column stands for all of Bob's other
peers; the label names the peer. A crossed arrow is a copy that Bob drops as a duplicate. The notes over Bob are his
own work, and the wide notes mark his two heartbeats.

The same heartbeats also maintain Bob's other topics. On his attestation subnet 12, one mesh peer disconnected at
t = 1.2 s, which leaves 5 mesh peers, below `D_low` = 6. At H1 Bob selects 8 - 5 = 3 peers from
`peers.gossipsub[beacon_attestation_12]` and sends each a GRAFT. One of them, Grace, already has 12 mesh peers on the
subnet, and the connection between them was opened by Bob, so it is inbound on Grace's side. Under the v1.1 rule she
accepts GRAFTs at `D_high` only from outbound peers, so she answers at t = 1.47 s:

```text
<-- Grace  PRUNE{topicID: ".../beacon_attestation_12/ssz_snappy",
                 backoff: 60, peers: [PeerInfo, ...]}
```

Bob removes Grace from his subnet mesh, now 7 peers, and records that he must not GRAFT her on this topic for 60 s.
At H2 the subnet mesh has 7 peers, inside the band, so nothing happens. Bob may dial some of the peers Grace offered,
but Chapter 20 explains why a node should not trust such a list blindly.

At H1 Bob also runs fan-out maintenance. His validator published one attestation on subnet 33 about 50 s ago, through
`fanout[beacon_attestation_33]`. The set is younger than `fanout_ttl` = 60 s, so Bob tops it up to 8 peers. About 10 s
later a heartbeat drops it.

What happens to the block in Bob's caches after H2:

```text
H3 at 2.80 s:  3rd and last IHAVE; after this shift it is no longer announced
H6 at 4.90 s:  the 6th shift drops it from mcache; later IWANTs get nothing
t = 1.111 + 768 = 769.1 s: the ID leaves seen
```

Count Bob's traffic for this one block: 1 copy received as the first, 2 duplicates received in this short window
(more may follow), 10 copies sent (9 to his mesh, 1 to Frank), and 66 IHAVE entries of 20 bytes sent over three
heartbeats (3 × 22). One of 66 announcements led to an IWANT. The IHAVE bytes are small next to the block (about
1.3 kB of IDs against 150 KiB), but for a 300-byte attestation the same 66 announcements would cost more than the
message itself, which is why Chapter 21 counts them.

### 19.11.3 Hops 2 to 5

Carol, a home node in Madrid, is one of Bob's mesh peers. She receives the block at about 1.20 s, validates it by
1.22 s, and forwards it to her own 9 other mesh peers. On her 20 Mbit/s uplink the last of these 9 copies leaves at
about 1.22 + 9 × 0.061 = 1.77 s. At 1.24 s a second copy reaches her from Dave; it is a duplicate and costs her only
the download. Meanwhile Bob's other mesh peers, several of them data-centre nodes, forward within milliseconds.

Each hop adds one link delay, the validation time and a place in some uplink's queue. Data-centre relays add about
30-100 ms per hop, home relays up to half a second. After about 5 hops (section 19.3.5) nearly all subscribers have
the block. The few that do not, like Frank, receive it through IHAVE/IWANT within one or two heartbeats. The measured
numbers are of the same order. In February 2026 blocks arrived at ethPandaOps' nodes with a median of 1.9 s after the
slot start and 99.94 % within 4 s. Most of those 1.9 s are release timing by builders, relays and proposers. The gossip
part, measured from the first sighting to arrival at the other nodes, had a median of 104 ms for 9 KB blocks and
348 ms for blocks of about 238 KB (ethPandaOps, 2026-04-25 to 2026-05-02). A fitted rule from the same data:
median dispersion ≈ 132 ms + 0.93 ms per KB.

## 19.12 What the mesh costs

### 19.12.1 How many copies does a node receive and send?

Every mesh link that does not carry the *first* copy of a message to its receiver carries a duplicate. ProbeLab
estimated the number in 2024 (ethresear.ch 19921). Take `n` nodes with mesh degree `k`, so `l = n·k/2` links. A
message reaches all nodes over a spanning tree of about `n` links. The other `l - n = n(k-2)/2` links carry
duplicates. ProbeLab assumed that each such link carries one duplicate and concluded that a node receives (k-2)/2
duplicates, so **3 duplicates per message** for `k` = 8.

In a reply in the same thread (2025-01-07), Guillaume Michel of ProbeLab corrected the model: an unused link carries
a duplicate *in each direction*, because both ends have already received the message elsewhere and both forward it.
So with zero processing time, a node receives and sends **k - 2 = 6 duplicates** per message. It sends 7 copies in
total (1 useful, 6 duplicates) and receives 7 (1 useful, 6 duplicates). Validation time reduces this: a node that is
still validating when a second copy arrives does not forward to that peer. Two weeks later, ProbeLab's stochastic
model of the mesh (ethresear.ch 21561, 2025-01-23; `D` = 8, 9,000 nodes) gave about **4.83 duplicates** per node,
"roughly D-3". Its authors say that the round-based model does not fully capture the timing of duplicates, and they
still give D - 2 as the expected average.

Note what `k` means in both models: the *actual* mean mesh degree, not the target `D`. Because GRAFTs are accepted up
to `D_high` = 12 (section 19.3.4), the actual degree is often above 8, and k - 2 grows with it.

The measurements are single vantage points, and they do not agree:

- **ProbeLab, Holesky, 2024, before IDONTWANT** (one Hermes node, ethresear.ch 19921). For `beacon_block`, only 1-2 % of
  blocks arrived without a duplicate, 54 % had "the expected 3" duplicates, and a tail went up to 34-40 copies. For
  aggregates and sync contributions (messages under 1 KB), 32-45 % had no duplicate at all, half had fewer than 2, and
  the mean was below 3. Half of the duplicate blocks arrived within 73 ms of the first copy.
- **A Prysm and Geth node, December 2024** (a forum reply in the same thread by a node operator; the data were shared
  as a file, the method was not published). With IHAVE/IWANT and IDONTWANT switched off, it counted a median of **7**
  duplicates per block, close to Michel's k - 2.
- **ProbeLab, mainnet, 2025, after IDONTWANT spread** (one Hermes node in Sydney, ethresear.ch 22652). A mean of 2
  duplicates per block instead of 3, and a tail of 6-8 instead of 34-40. IDONTWANT is not sent for messages under
  1 KB, so this improvement does not apply to attestations.

Over the whole network, the bytes sent equal the bytes received. So the mean number of copies a node *uploads* per
message equals the mean number it *receives*: one useful copy plus the duplicates. Table 19.3 keeps the figures apart.

Table 19.3 - Copies of one message per node: the sources do not agree

| Source | Kind | Duplicates received | Copies received (= mean copies uploaded) |
|---|---|---|---|
| ProbeLab model, (k-2)/2 with k = 8 (2024) | model, later corrected | 3 | 4 |
| Michel's correction, k - 2 with k = 8 (2025) | model, zero processing time | 6 | 7 |
| ProbeLab stochastic model (2025) | model | about 4.83 | about 5.8 |
| ProbeLab, Holesky, small messages (2024) | measurement, one node | mean below 3 | about 3-4 |
| ProbeLab, Holesky, blocks (2024) | measurement, one node | typically 3, tail 34-40 | about 4 |
| Prysm and Geth node, blocks (2024) | measurement, one node, method unpublished | median 7 | 8 |
| ProbeLab, mainnet, blocks after IDONTWANT (2025) | measurement, one node | mean 2 | 3 |
| The book's simulator, `D` = 8, mean degree about 10 (section 19.12.2) | model output, not Ethereum | 7.7-8.6 | 8.7-9.6 |

So "a node receives the first copy and 3 duplicates", four copies in total, matches ProbeLab's measurements for small
messages and its original model. It is the low end of the range: the corrected model gives 7 copies, and the one
independent measurement gives 8. Chapter 21 uses 4 copies per message for its attestation arithmetic, and Chapter 31
uses four as well. Readers should treat four as a lower estimate and 7 to 8 as the upper one for messages that
IDONTWANT does not cover.

ProbeLab also measured where the bytes go (Holesky, a node with about 250 peers, ethresear.ch 19952): sent IHAVE
messages took 23.4 % of the node's total bandwidth and received IHAVE messages 10 % (which is 42 % of its inbound
bandwidth). Received duplicates were 7.3 % of the total (31 % of inbound). ProbeLab estimated that receiving and
generating duplicates together took about 42 % of the total; only the received part was measured, and the sent part
assumes the same ratio of two duplicate bytes per original byte. For `beacon_block` about 1 IHAVE in 100 led to an IWANT; for aggregates 1 in 10; for sync committee
contributions 1 in 6 (ethresear.ch 19686). Most of the lazy path is insurance that is never claimed.

### 19.12.2 A simulator

The book's experiment `experiments/gossip-sim/` simulates one message on a random graph of 2,000 or 10,000 nodes with
about 100 peers each, the regional delays of the reference network, and half home nodes (20 Mbit/s up) and half
data-centre nodes (1 Gbit/s). The publisher is a home node. Its `mesh` strategy is gossipsub v1.1 with `D` = 8 (bounds
6 to 12), eager push to the mesh, and IHAVE at 0.7 s heartbeats for 3 heartbeats to max(6, 25 % of non-mesh peers).
Validation costs 2 ms per hop below 50 kB and 20 ms above.

Its README states the limits, and they matter: **these are outputs of a model, not measurements of Ethereum.** The
mesh is fixed during the broadcast (no GRAFT or PRUNE), there is no peer scoring and no flood publishing, control
messages are free and never wait behind data, links have no loss or congestion control, and only one message is in
flight. In the tables, `dup mean` is the number of wasted copies received per node and `amplif` the total upload
divided by N × message size.

> **Try it.** From `experiments/gossip-sim/` (Python 3.13 with numpy):
> `python gossip_sim.py compare --quick --seeds 5` (114 s on a laptop). The excerpt below is copied from the README's
> recorded output (Table 1). To fit the page, rows for other strategies and some columns (`t95`, `reach%`, `dup p95`,
> `late%`) are left out; the values shown are unchanged. In this run `reach%` is 100.0. Chapter 5 (Table 5.2) quotes
> the 1 kB and 100 kB rows of the same run; the excerpt here adds the 1 MB and 2 MB mesh rows and the control-message
> count.

**Mesh against flooding and announce-and-pull** (`compare --quick --seeds 5`, N = 2,000, mesh rows plus two
comparisons):

```text
 size       strategy  t50 s   +-sd  t99 s  t100 s  dup mean  amplif  ctrl/node
  1kB          flood  0.080  0.004  0.206   0.236     96.20   97.20          0
  1kB           mesh  0.126  0.008  0.269   0.310      7.66    8.66         66
  1kB  announce-pull  0.328  0.019  0.706   0.839      0.00    1.00          8
100kB           mesh  0.455  0.054  0.641   0.761      7.84    8.84         66
  1MB           mesh  1.341  0.276  1.592   2.438      8.44    9.44         66
  2MB          flood  2.396  0.415  3.294   3.479     96.66   97.66          0
  2MB           mesh  2.193  0.451  2.528   5.451      8.63    9.63         66
  2MB  announce-pull  2.471  0.313  4.701   5.716      0.25    1.25          7
```

Three readings. First, the mesh costs about 8 to 9 wasted copies per node at every size; the README explains this as
the mean mesh degree, about 10 because peers accept GRAFTs up to `D_high`, minus the peers that already sent the
message. With k = 10, Michel's k - 2 gives 8, which matches; (k-2)/2 gives 4, which does not. Second, at 1 kB this waste is irrelevant (8.7 kB per node)
and the mesh is 2.7 times faster than announce-and-pull. Third, at 2 MB the median is fine but the tail is not: the
last node needs 5.45 s, because home relays spend 0.8 s of upload on every copy, most of them duplicates. At full size
(N = 10,000, one seed) the 100 kB mesh reaches 50 % in 0.486 s and all nodes in 0.834 s, with 7.80 duplicates: up to one
more hop than at 2,000 nodes, and the same waste, because waste depends on degree, not on N.

**The mesh degree and silent nodes.** Chapter 5 already quotes the two other runs, and this chapter does not repeat
them. Table 5.4 (`sweep-d`) shows that duplicates grow linearly with `D`, that a larger `D` makes 100 kB messages faster
and 2 MB medians slower, and that a small `D` leaves the 2 MB tail to the lazy path; in the README's words, "D = 8 is a
compromise between small and large messages, which is the trade-off gossipsub's single topic-wide D has to make".
This agrees in direction with the 2020 testbed numbers of the decision box in section 19.3.5. Table 5.3 (`faulty`)
shows that with 20 % silent nodes the mesh still reaches every honest node, and that the 2 MB tail grows from 5.45 s
to 7.09 s, because a node whose mesh peers are mostly silent waits for the IHAVE/IWANT path. This is the lazy path
doing its job: it turns a delivery failure into a delay.

### 19.12.3 IDONTWANT in one paragraph

Gossipsub v1.2 adds one control message, **IDONTWANT**: on receiving the first copy of a large message, a node
immediately tells its mesh peers the message ID, so that they skip their queued copies to it. The libp2p
recommendation is to use it "for messages of a larger size"; go-libp2p does not send it below 1 KB. In the simulator
it does nothing at 1 kB and cuts the 2 MB duplicates from 8.63 to 3.29 copies per node; on mainnet the measured effect
on blocks was smaller (mean 3 to 2), and several client teams found little or no bandwidth gain, because by the time
IDONTWANT arrives, the copies are already in flight. Chapter 20 (Gossipsub II) treats IDONTWANT, its adoption and the
designs that followed it.

## 19.13 Back to the opening problem

We asked how to get one block to about 8,000 nodes in a few seconds, without central coordination, at a bearable
cost, and without trusting any single peer. Gossipsub's answer has four parts. A random mesh of degree 8, repaired
every 0.7 s with GRAFT and PRUNE, carries the full message in about 5 to 7 hops. IHAVE and IWANT reach the nodes the
mesh missed, at the price of a heartbeat and a round trip. Content-based message IDs make every copy of the same
content one message. Validation before forwarding keeps invalid messages from being amplified. The measured result:
gossip adds a few hundred milliseconds to a block's delivery, and 99.94 % of blocks arrived within 4 s in early 2026.

Two problems remain, and they lead to the next chapter. First, every node pays for this with duplicates: measured
values run from 2 to about 7 extra copies of every message (Table 19.3), harmless for votes and expensive for large
messages on home uplinks.
Second, the mechanism trusts its mesh peers to forward. An attacker who controls enough of a node's mesh peers, or
who sends floods of IHAVEs, can hurt it. Gossipsub v1.1 answers with peer scoring, backoff and the other defences that
we only touched in this chapter. Chapter 20 explains them, shows how hard they are to tune, and follows the protocol's
evolution: IDONTWANT, partial messages and the question of whether Ethereum should extend gossipsub or replace it.

## 19.14 What changes in the post-quantum era

Gossipsub itself contains almost no public-key cryptography, and this is a direct result of two decisions in this
chapter. Because of `StrictNoSign`, messages carry no libp2p signature. Because message IDs are content hashes, the
only primitive in the protocol is SHA-256, truncated to 20 bytes. Chapter 25 explains why hash functions survive a
quantum computer with at most larger outputs; nothing in the mesh, the heartbeat or IHAVE/IWANT breaks.

The cryptography that does break sits around gossipsub:

- **Below it**, the secure channel and the node identity. Noise XX uses X25519 and secp256k1 identity keys. QUIC uses
  TLS 1.3, and a QUIC connection negotiates the hybrid X25519MLKEM768 key exchange when both sides support it. A
  core developer estimated on a call (2026-11-12) that this covers about 80 % of the consensus-layer network; that is
  an oral estimate, not a measurement. Since 2 December 2026 the elliptic-curve half of that hybrid (X25519) is the
  half that one public reading doubts (Section 17.12 gives the attribution, Section 25.9.3 the statements; no attack
  is published). Peer IDs are secp256k1 keys. Chapter 38 covers the replacements.
- **Inside it**, the payloads. Today every block, attestation and aggregate carries BLS signatures, and validation
  before forwarding checks them at every hop. Chapters 26 to 28 treat the hash-based signatures and proofs that
  replace them.

These replacements change the two numbers that this chapter showed to matter most: message size and per-hop
validation time. A validator signature in the Izar specification is 2,264 bytes instead of 96 (leanXMSS, Chapter 26;
the scheme is under audit, so the size is not final). A single vote grows from 240 to 2,408 bytes.

The scheduled design, PQ Orbit (Section 31.6), answers with fewer votes instead of aggregation. All 256 votes of a slot
cross the one attestation subnet as 616,448 bytes. With 4 to 8 copies per message (Table 19.3) a node downloads 2.5 to
4.9 MB of votes per slot (our arithmetic). A block can carry up to 2,318,336 bytes of signatures, and at 20 Mbit/s one
copy of those takes 0.93 s of upload. Votes of 2.4 kB also cross the 1 KB threshold below which go-libp2p sends no
IDONTWANT, so the v1.2 mechanism starts to apply to them. Izar needs no new gossip protocol: gossipsub as today is the
base case, and improvements stay optional (All Core Devs consensus call #194, 22 December 2026). A researcher's
simulation of 1,000 nodes found that plain gossipsub still fell behind on 50/25 Mbit/s links in the PQ Orbit slot
(Csaba Kiraly, "Efficient networking for a post-quantum slot", 22 December 2026; preliminary results).

Aggregating the signatures into proofs is a later step that no fork has scheduled. PQ-Gasper is the reference design
for it (Chapters 28 and 31). There an aggregate proof of about 252 KiB for 1,300 signatures (leanVM, 22 December
2026; Chapter 27) is larger than a typical block of today. A home relay needs about 103 ms of upload per copy at
20 Mbit/s (258,253 × 8 / 20,000,000). With flood publishing or a large mesh, the uplink arithmetic of section 19.1
returns. And because nodes validate before they forward, the verification time of a proof is paid once per hop.

Lean consensus keeps a cut-down gossipsub (Chapter 30). The ethp2p work replaces store-and-forward of full messages
with erasure-coded broadcast exactly because of the duplicate and uplink costs measured here (Chapters 32 and 33);
Waggle and SEACAST attack the same costs in other ways (Chapters 34 and 35).

## Summary

- Gossipsub is a publish-subscribe protocol: nodes subscribe to topics such as `/eth2/8c9f62fe/beacon_block/ssz_snappy`,
  and each topic has its own mesh; Ethereum uses one topic per message type and subnet, with the fork digest and the
  encoding in the name. Gloas adds four topics for the payload, its bids, its votes and proposer preferences; Izar
  has one attestation subnet and removes the aggregate and sync committee topics.
- Each node keeps between `D_low` = 6 and `D_high` = 12 mesh peers per topic and returns to `D` = 8 when it repairs;
  GRAFT and PRUNE add and remove symmetric mesh links, and the heartbeat repairs the mesh every 0.7 s.
- New, valid messages are pushed in full to all mesh peers; with each node reaching about 7 new peers, 10,000 nodes are
  covered in about 5 hops, and ProbeLab's model gives a diameter of 7.
- Fan-out lets a validator publish on a subnet it does not follow; `fanout_ttl` = 60 s is enough because a validator
  publishes once per epoch on a changing subnet.
- The lazy path announces message IDs in IHAVE for 3 heartbeats (2.1 s) to max(`D_lazy`, 25 % of eligible) non-mesh
  peers, and serves IWANT from a cache of 6 heartbeats (4.2 s); it turns delivery failures into delays.
- The message ID is the first 20 bytes of a SHA-256 hash over a Snappy-validity domain, the topic and the decompressed
  data, so identical content from different publishers is one message; `StrictNoSign` removes all origin fields.
- Nodes validate before forwarding and return ACCEPT, REJECT (penalised) or IGNORE (dropped without penalty); cheap
  checks and the proposer signature come before forwarding, full block processing does not.
- Flood publishing sends a node's own messages to all peers; it protects against eclipse attacks but costs a home node
  about 6 s of upload for a 150 KiB block, so clients disable or limit it for blocks.
- A node receives, and on average uploads, one useful copy plus duplicates: 3 (original model) to 6 (corrected model)
  duplicates in theory, 2 to 7 in single-node measurements, and about 8 in the book's simulator; four copies in total
  is the low end. Duplicates (about 42 %, an estimate) and IHAVE traffic (about 33 %, sent and received) together used about three
  quarters of a measuring node's bandwidth in 2024.
- Ethereum's gossipsub parameters are unchanged since genesis (2020-12-01); the scoring parameters were never
  specified, which is where Chapter 20 begins.

## Check yourself

1. A node has 7 mesh peers on `beacon_block`. What does its next heartbeat do on that topic, and why?
2. Why is the message ID computed over the *decompressed* data and not over the bytes on the wire?
3. Compute how long a 20 Mbit/s uplink needs to send a 150 KiB block to 8 mesh peers, and to 100 peers with flood
   publishing.
4. What would go wrong if a node returned REJECT for an attestation whose block it has not seen yet?
5. With `GossipFactor` = 0.25 and 3 rounds of gossip, what is the chance that one particular neighbour with the message
   never sends you an IHAVE for it? Why is this not a problem in practice?
6. Bob receives an IWANT for a block 5 s after he first received it. Can he answer? What about after 4 s?
7. Why does Ethereum not use libp2p's `from` + `seqno` message IDs? Give one concrete case where they would cost
   bandwidth.
8. The simulator shows that for a 2 MB message `D` = 4 gives a faster median than `D` = 8. Why does Ethereum not
   lower `D`?
9. A topic string is 47 bytes and an attestation 240 bytes. Why did the designers still prefer strings to hashes?

### Answers

1. Nothing. Mesh maintenance grafts only below `D_low` = 6 and prunes only above `D_high` = 12; 7 is inside the band.
   The band absorbs churn without control messages.
2. Several Snappy encodings can decompress to the same bytes, so a hash of the wire bytes could give one message
   several IDs, and each would spread as a new message. Messages that fail to decompress get a separate domain.
3. One copy: 153,600 × 8 / 20,000,000 = 0.061 s. Eight copies: 0.49 s. One hundred copies: 6.1 s.
4. An honest relay that is a little ahead of this node (it has seen the block) would be penalised and might be pruned.
   Honest nodes would push each other out of their meshes; the specification uses IGNORE, and the vote "MAY be queued".
5. (3/4)³ = 0.42. You have many neighbours that hold the message, so the chance that none of them announces it is
   small; and most nodes get the message from the mesh anyway.
6. With `mcache_len` = 6 and 0.7 s heartbeats, a message stays in the cache for 6 shifts, about 3.5 to 4.2 s
   depending on when it arrived within the window. After 5 s it is gone; at 4 s it may or may not still be there.
   In the example of section 19.11 (received at 1.111 s, dropped at 4.90 s) he could answer until 3.8 s after receipt.
7. Content IDs merge identical content. A staking operator whose validator client publishes the same attestation
   through two beacon nodes would, with origin-based IDs, create two different messages that both cross the whole
   subnet. Origin fields would also reveal the publisher.
8. `D` is one value for all topics. A small `D` saves duplicates on large messages, but small messages become slower
   (100 kB: t99 0.80 s at `D` = 4 against 0.62 s at `D` = 8), the tail of large messages gets worse (2 MB t99 3.21 s
   at `D` = 4), and fewer mesh peers make eclipse and silent-peer attacks easier.
9. Hashes give no privacy, because the set of topic names is small and known; strings allow prefix subscriptions later;
   and the rationale adds that names are shorter than their digests, which holds against a 64-character hex digest
   but not against a raw 32-byte one.

## Terms introduced

- **gossipsub** - the libp2p publish-subscribe protocol used on the consensus layer, in which nodes push full
  messages to a bounded set of mesh peers and announce message IDs to others.
- **publish-subscribe (pub/sub)** - a messaging pattern in which messages are published to named topics and delivered
  to the nodes subscribed to them.
- **topic** - the name of a message stream in gossipsub; on Ethereum `/eth2/ForkDigestValue/Name/Encoding`.
- **RPC (gossipsub)** - the single protobuf message type on the `/meshsub` stream, carrying subscriptions, full
  messages and control messages.
- **piggybacking** - sending control messages in the same RPC as other traffic.
- **mesh** - the per-topic overlay of symmetric links over which a node forwards every new message in full.
- **mesh degree (`D`, `D_low`, `D_high`)** - the number of mesh peers on a topic; the target, and the bounds that
  trigger repair (8, 6, 12 on Ethereum).
- **GRAFT** - a control message that adds the sender to the receiver's mesh for a topic.
- **PRUNE** - a control message that removes a mesh link; since v1.1 with a backoff and optional peer exchange.
- **backoff** - the time after a PRUNE during which neither side may GRAFT the other on that topic.
- **peer exchange (PX)** - a list of other peers sent in a PRUNE so that the pruned node can rebuild its mesh.
- **heartbeat** - the periodic procedure (every 0.7 s on Ethereum) that maintains meshes and fan-out and emits gossip.
- **outbound peer** - a peer to which this node opened the connection; v1.1 keeps at least `D_out` of them in the mesh.
- **fan-out** - the set of peers to which a node sends its own messages on a topic it is not subscribed to.
- **message cache (`mcache`)** - recent full messages in per-heartbeat history windows, used to answer IWANT.
- **seen cache** - a timed cache of recently received message IDs used to drop duplicates.
- **gossip (lazy path)** - periodic announcements of message IDs to non-mesh peers.
- **IHAVE** - a control message listing the IDs of recently seen messages on a topic.
- **IWANT** - a control message requesting full messages by ID, answered from the message cache.
- **gossip factor** - the share of eligible non-mesh peers that receive IHAVE at each heartbeat (0.25 recommended by
  libp2p).
- **message ID** - the 20-byte identifier of a gossip message; on Ethereum a SHA-256 hash over a Snappy-validity
  domain, the topic and the decompressed data.
- **`StrictNoSign`** - the pubsub signature policy that forbids the `from`, `seqno`, `signature` and `key` fields.
- **extended validator** - the v1.1 interface through which the application returns ACCEPT, REJECT or IGNORE for a
  message.
- **ACCEPT / REJECT / IGNORE** - deliver and forward; drop and penalise the sender; drop without penalty.
- **flood publishing** - sending one's own messages to all connected peers above a score threshold, not only to the
  mesh.
- **duplicate (gossip)** - any copy of a message that arrives after the first copy.
- **IDONTWANT** - a gossipsub v1.2 control message that asks mesh peers not to send a message the node already has
  (Chapter 20).

## Sources and further reading

Primary sources:

- Consensus specification, phase0 networking:
  https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md - the gossip domain
  (parameters, topics, message ID, `StrictNoSign`, validation conditions, size limits) and the "Design decision
  rationale" section quoted throughout.
- Consensus specification, Altair networking:
  https://github.com/ethereum/consensus-specs/blob/master/specs/altair/p2p-interface.md - the message ID with the topic.
- libp2p gossipsub v1.0: https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.0.md - router
  state, GRAFT/PRUNE, IHAVE/IWANT, the heartbeat pseudo-code and the default parameters.
- libp2p gossipsub v1.1: https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md - backoff, peer
  exchange, flood publishing, adaptive gossip, outbound quotas, extended validators, spam limits.
- libp2p pubsub interface: https://github.com/libp2p/specs/blob/master/pubsub/README.md - the `RPC` and `Message`
  protobufs and the signature policies.
- Consensus specifications, `specs/gloas/p2p-interface.md` and `specs/izar/p2p-interface.md`:
  https://github.com/ethereum/consensus-specs/tree/master/specs - the new, changed and removed topics.
- Csaba Kiraly, "Efficient networking for a post-quantum slot" (2026): https://ethresear.ch/t/26514 - simulated PQ
  slots on gossipsub and other protocols.
- All gossipsub specifications, including v1.2 and v1.3: https://github.com/libp2p/specs/tree/master/pubsub/gossipsub
- Vyzovitis et al., "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks" (2020):
  https://arxiv.org/abs/2007.02754 - the v1.1 evaluation, including the degree sensitivity behind `D` = 8.
- consensus-specs PR #2089: https://github.com/ethereum/consensus-specs/pull/2089 - the move from 8-byte to 20-byte
  message IDs with Snappy domains.

Measurements and discussion:

- ProbeLab, "Number Duplicate Messages in Ethereum's Gossipsub Network" (2024):
  https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921 - the (k-2)/2 model, the
  Holesky data, the 1 s heartbeat and IWANT-limit recommendations, the Prysm and Geth measurement in a reply, and
  the reply that corrects the model to k - 2.
- ProbeLab, "Ethereum Node Message Propagation Bandwidth Consumption" (2024):
  https://ethresear.ch/t/ethereum-node-message-propagation-bandwidth-consumption/19952 - shares of duplicates and IHAVE
  in a node's bandwidth.
- ProbeLab, "Gossip IWANT/IHAVE Effectiveness in Ethereum's Gossipsub network" (2024): https://ethresear.ch/t/19686 -
  IHAVE to IWANT ratios and the question whether 0.7 s is too short.
- ProbeLab, "Gossipsub Network Dynamicity through GRAFTs and PRUNEs" (2024):
  https://ethresear.ch/t/gossipsub-network-dynamicity-through-grafts-and-prunes/19750 - churn and mesh sizes.
- ProbeLab, "Gossipsub Message Propagation Latency" (2024): https://ethresear.ch/t/19982 - block arrival times.
- ProbeLab, "Gossipsub Network Diameter Estimate" (2025): https://ethresear.ch/t/21561 - the 7-hop diameter and
  the modelled 4.83 duplicates per node.
- ProbeLab, "Impact of IDONTWANT in the number of duplicates" (2025):
  https://ethresear.ch/t/impact-of-idontwant-in-the-number-of-duplicates/22652 - duplicates after IDONTWANT.
- ethPandaOps, "Block Size vs. Propagation on Mainnet" (2026):
  https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation/ - gossip dispersion by block size.
- The book's experiment `experiments/gossip-sim/README.md` - the simulator, its full output and its limits.


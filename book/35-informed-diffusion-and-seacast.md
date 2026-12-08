# Chapter 35. Informed diffusion and SEACAST: push a little, ask for the rest

> **In one paragraph.** A builder at home has about three seconds and a 50 Mbit/s uplink to get a payload of a
> megabyte to every node. Whole-message gossip needs more than six seconds for that in simulation, and Chapter 33's
> coded broadcast is fast but spends many bytes. This chapter builds the most complete published answer, Csaba
> Kiraly's Informed Diffusion, now called SEACAST, one mechanism at a time, with the measured effect of each step. You
> will learn what each mechanism does on the wire, why it is there, how to read the measurements and their limits,
> what the executable specification and the formal model check, and how all of this relates to EIP-8411. Chapter 34
> covered Waggle; Chapter 36 turns to votes.

**You need:** Chapter 5 (Spreading messages: push, pull, trees, coding), Chapter 16 (Section 16.6.3, the Gloas
slot; Section 16.7.2, EIP-8411), Chapter 19 (Gossipsub I: mesh, `IHAVE`/`IWANT`, heartbeat), Chapter 20 (Gossipsub II:
`IDONTWANT`, partial messages, batch publishing), Chapter 23 (PeerDAS, RowDAS, FullDAS), Chapter 33 (ethp2p's
erasure-coded broadcast). **You will meet again:** Chapter 34 (Waggle and the Waggle version of EIP-8411), Chapter 36
(Post-quantum votes on the wire), Chapter 37 (Choosing the broadcast layer), Chapter 40 (Data availability after
KZG), Chapter 42 (The decision catalogue), Chapter 43 (Open problems), Chapter 44 (Laboratory).

> **Status (2 December 2026; updated to 7 December 2026).** Most of this book describes the state of 17-19 November
> 2026. This chapter describes the state on **27 November 2026**, because its subject changes every few days; this box
> and the parts on running code, reactions, reproduction and the post-quantum era (Sections 35.13.3 to 35.16) are
> updated to 2 December, and Section 35.13.4 adds the notes of 3 to 5 December. The
> specification repository released versions v0.10.2 (16 November), v0.12.0 (22 November) and v0.13.0-rc.1 (tagged 26
> November; its changelog entry is dated 25 November), and no release since. Every constant below is taken from
> **release v0.12.0** of `seacast-lite.md`, unless the text names another version. The release candidate changes no
> rule ("No rule changed", says its changelog entry). The `main` branch does: at commit `cda2a27` (30 November) the
> changelog has a section "After v0.13.0-rc.1 — not yet released", which says "Two rules are new", rewrites the text
> on the push degree (Section 35.14) and clarifies others; by its changelog, no value used below changes. A branch,
> `pq-block-type`, drafts an object type for the post-quantum block's proof (Section 35.15). SEACAST is a **Proposed**
> design in the book's terms: it has a detailed specification, but only in its author's own repository. No Ethereum
> or libp2p specification has merged it, no EIP carries it, and no fork has adopted it, so it has no agreed
> specification yet. EIP-8411, which carries a small part of it, is **Specified** (Draft EIP) and Considered for
> Inclusion (CFI) in Hegotá since the consensus-layer call of 29 October 2026 (Forkcast's status history of the EIP);
> Hegotá's scope is under review: since 3 December 2026 the fork is heading for a minimal post-quantum scope, ACDC #193
> (10 December) is to decide the consensus-layer EIPs and ACDE #251 (17 December) the final scope (Chapter 33,
> Section 33.12). A first simulation of a full post-quantum slot on SEACAST appeared on 5 December, as a draft, and
> there is still no devnet result (Section 35.13.4).

## 35.1 The problem: a megabyte from a home uplink in three seconds

Chapter 16 described the slot under Gloas (enshrined proposer-builder separation, on Sepolia since 6 October 2026, not
on mainnet). The beacon block carries only the builder's bid. The builder publishes the execution payload after it
sees its bid in a block, and the payload is due at half of the slot, where the payload timeliness committee (PTC) looks
for it. Kiraly's posts take the time from the builder's reveal to the payload's due time as **about 3 s**. In that
time one node, the builder, must get the payload to every other node.

Who is the builder? Today most builders run in data centres. But a solo staker can build its own payloads, and the
book's thread of the four constraints says that home nodes must be able to take part. EIP-7870 recommends 50 Mbit/s up
and 100 Mbit/s down for a local block builder. Kiraly calls a network in which every node, the builder included, has
exactly that link the **all-home network**. He also uses a **mixed-bandwidth network**: the same network with a fifth
of the nodes in data centres at 1 Gbit/s, run once with a data-centre builder and once with a home builder.

Now the arithmetic. The posts use a 1 MiB payload (1,048,576 bytes in Simple Serialize, SSZ). Snappy compresses the test payload to
746,262 bytes, so this is what crosses the wire when the payload travels as one message.

```text
one compressed copy at 50 Mbit/s:   746,262 B × 8 / 50,000,000 bit/s = 0.119 s
eight copies (a mesh of D = 8):     8 × 0.119 s                      = 0.955 s
the same at the Lisbon node's 20 Mbit/s uplink:
one copy:                           746,262 × 8 / 20,000,000         = 0.299 s
eight copies:                       8 × 0.299 s                      = 2.39 s
```

Gossipsub pushes a received message to all its mesh peers at once, and a peer can forward only after it holds and has
checked the whole message (store-and-forward, Section 16.7.2). So the first hop from a home builder costs about a second
at 50 Mbit/s (2.4 s at the Lisbon node's uplink). Every further home relay costs the same again, and most copies arrive
at nodes that already have the payload.

In Kiraly's simulations (Section 35.2), stock gossipsub delivers a 1 MiB payload to 99 % of the nodes of the all-home
network in **6.3 s**, and every node receives **4.4 copies** of it. In the mixed-bandwidth network the time is **1.8 s**
with a data-centre builder and **4.2 s** with a home builder. His summary is the problem statement of this chapter:
"If only a builder in a datacenter can publish in time, building moves to datacenters."

The repair has a short idea. Cut the payload into verifiable chunks and forward each chunk as it arrives. Push each
chunk to only a few peers and offer it to the others. Let each node keep a compact picture of what its neighbours hold,
and use it to decide what to send, to whom, and when. The posts call the idea **Informed Diffusion**: every node learns
what its peers hold and sends accordingly. Since 21 October 2026 the protocol is called **SEACAST**, and "Informed
Diffusion remains the name of how SEACAST diffuses".

The sources build the design as a staircase of small mechanisms, each with a measured effect, and we follow it. We start
from whole-message gossip, show what goes wrong in numbers, add one mechanism, show what it buys and what new problem it
creates, and continue.

## 35.2 Before the first step: how to read the numbers

Every number in Sections 35.3 to 35.7 comes from one simulation set-up, which the posts call the research harness.
You need to know what it is, because every result inherits its limits.

**The harness.** It runs the real Prysm consensus client and a modified copy (a fork) of the go-libp2p-pubsub library
over a simulated network on a virtual clock. The simulated network has 500 nodes with geographic latencies. In the
posts of September and October each node has about 70 connections ("a degree-70 neighbourhood as in Prysm") and a
gossipsub mesh of D = 8 on the payload topic. Since the October post, each run publishes six payloads, a slot apart, on
the same network, and reports the last five ("warm") payloads, because the first one pays for opening connections. Each
result is then the median over ten simulated networks of each network's median over the warm payloads. The September
posts did not yet separate warm payloads: there a point is the median over ten seeds of one per-node statistic.

**What a number means.** "p99" is the time after publication by which 99 % of the nodes hold the payload, or enough
chunks to rebuild it. "Copies" are the bytes a node receives for the payload, data and control together, until the last
node completes, divided by the size of the payload compressed as one message (746 KB at 1 MiB). So 1.0 copies would be
perfect, and a code's parity or a chunk's proof counts against the protocol.

**What is left out.** The times stop when a node holds enough chunks. They do not include checking the chunks'
Merkle proofs, waiting for the beacon block, decoding, or the application's checks. In the measured runs there were no
blocks at all: "a node admits the first segment group it sees as that slot's commitment". The harness charges no CPU
time, except in one test (300 µs per received data message, which moved one median by 7 ms). The networks are of two
archetypes, mostly with 500 nodes.

> **Common mistake.** Reading "0.63 s" as "Ethereum will deliver a payload in 0.63 s". It is the output of one
> simulator with one latency model, one bandwidth model and no blocks, proofs or decoding. Such numbers are good for
> comparing designs inside the same simulator, and the posts use them that way. A second simulator (Shadow, Section
> 35.10) moved gossipsub's time by more than a fifth and SEACAST's by a few percent. Nobody outside the author's work
> has reproduced any of these numbers yet (2 December 2026). One independent implementation of SEACAST did run, in
> another author's simulator, on 200 kB post-quantum proofs instead of 1 MiB payloads, and trailed that author's own
> design; it was removed from the runs on 1 December (Chapter 36, Section 36.8.9).

**Three things share one name.** Keep them apart in everything that follows:

Table 35.1 - What "SEACAST" can mean (27 November 2026)

| Name | What it is | Run or checked by | Measured? |
|---|---|---|---|
| The research implementation | Prysm plus a go-libp2p-pubsub fork; all measurements | the research harness; earlier tiers and later SEACAST also under Shadow | yes |
| **SEACAST Lite** (`seacast-lite.md`) | the specified payload protocol over gossipsub; "the protocol that was measured and proved" | the specification's small simulator; formal models of its rules | through the research implementation, which differs in details (Section 35.12) |
| **SEACAST** (`seacast.md`) | the specified general protocol: object types, interest and duty, bindings onto several transports | the specification's small simulator only; two messages model-checked | no, except a column stand-in |

The posts and the living text "call SEACAST Lite simply SEACAST wherever [they] report a measurement". This chapter
says "SEACAST" for a measured result only when the source does, and names the object each time it matters.

## 35.3 Step 0: whole-message gossip, and why it is slow from home

Stock gossipsub v1.2 carries the payload as one message (Chapter 19). A receiver sends `IDONTWANT` to its mesh,
validates the payload, and pushes it to every mesh peer that has not said `IDONTWANT` in the meantime. At each
heartbeat it announces the message ID to a sample of peers outside the mesh with `IHAVE`, and a node that lacks it
asks with `IWANT`. The go-libp2p implementation asks every peer that announced the message.

The posts find three reasons why this is slow when the builder is at home.

1. **Store-and-forward.** No node forwards anything before it holds and has checked the whole payload. Every hop adds
   a full transfer time.
2. **The parallel start.** The builder pushes eight copies at once on one uplink. Each copy leaves at an eighth of the
   link's speed, so the first peer that can forward waits for nearly the whole 0.955 s of Section 35.1.
3. **The source answers its own gossip.** At the next heartbeat the builder announces the payload to peers outside its
   mesh. They all ask, and each answer is the whole 746 KB, on the same busy uplink. In the all-home network "it
   uploads about thirty copies of the payload as answers, alongside its mesh pushes, on a 50 Mbps link".

Chapter 20 (Section 20.6.3) showed why `IDONTWANT` helps only partly: it can stop a copy that has not started, not one
that is already on the wire. Our own small simulator shows the same pattern in a different model.

> **Example (our model, not Kiraly's harness).** `experiments/gossip-sim` sends one 2 MB message through 2,000 nodes
> with about 100 peers each and D = 8. Every node is a home node with 20 Mbit/s up and 100 Mbit/s down (saved output
> `results/compare-100kB-2MB-home100-quick.txt`, 3 seeds; a selection of columns):
>
> ```text
>  size        strategy   t50 s   t99 s  t100 s  dup mean  amplif
>   2MB            mesh  10.131  15.397  16.987     10.15   11.15
>   2MB  mesh+idontwant   9.410  11.836  12.374      3.88    4.88
>   2MB   announce-pull   9.205  11.633  12.519      1.38    2.38
>   2MB       rs-chunks   2.719   3.018   3.108      1.41    2.41
> ```
>
> `dup` is wasted bytes received per node, in units of the message. `IDONTWANT` removes most duplicates but moves the
> median little. Pure announce-and-pull almost removes waste, yet it is no faster: every hop still stores and forwards
> the whole message. Only cutting the message into chunks (`rs-chunks`, a model of Chapter 33's Reed-Solomon
> broadcast) changes the time by a factor of more than three (median 9.41 s with `IDONTWANT`, 2.72 s with chunks).
> The model leaves out congestion control, loss and competing traffic.

**Step 0+: what gossipsub can gain without a fork.** Before cutting anything, Kiraly measured two local rules on the
whole message. The first is **paced gossip**: the heartbeat's announcements are released one peer at a time instead of
all at once. Then fewer peers ask the busy source before a push reaches them (Section 35.7.3 defines it exactly). The
second is a cap of **three whole copies in flight**, where a copy counts as delivered when the receiver's `IDONTWANT`
comes back to the sender. Stock peers do not send `IDONTWANT` to the peer they received from, so all peers must share
this behaviour.

Table 35.2 - Step 0 and step 0+ in the research harness (500 nodes, about 70 connections, 1 MiB; 26151 Table 1)

| | all-home p99 / copies | home builder, mixed p99 / copies | data-centre builder, mixed p99 / copies |
|---|---|---|---|
| step 0: stock gossipsub | 6.3 s / 4.4 | 4.2 s / 3.4 | 1.8 s / 3.4 |
| step 0+: paced gossip, three copies in flight | 2.7 s / 3.6 | 2.3 s / 3.2 | 1.8 s / 3.4 |

Paced gossip alone takes the all-home tail from 6.3 to 4.6 s; the cap brings it to 2.7 s. A cap of one copy "is a
disaster", because the uplink idles through every acknowledgement, and two copies are too few once some peers never
acknowledge. With a data-centre builder neither rule changes anything: "a 1 Gbps builder's uplink was never the
problem".

Step 0+ teaches the first lesson of the chapter: **at home, the uplink is the scarce resource, and a protocol should
decide what it carries.** But it cannot fix the rest: "the start still shares the uplink between whole copies, and
every hop still stores before it forwards". That needs a change to the message itself.

## 35.4 Step 1: cut the payload into chunks and forward each on arrival (tier 1)

**The mechanism.** The builder cuts the payload into fixed-size pieces, which the specification calls **chunks** (the
September post said "segments"). It commits to all of them in its bid, and publishes each chunk, with a proof, as an
ordinary gossipsub message on one topic. A node that receives a chunk checks it against the commitment and forwards it
at once, before it holds the rest. The sources call this card 1, **segmentation**. A second mechanism, card 2, **batch
publishing**, changes only the order at the source. The builder queues "a first copy of every chunk before a second copy
of any", so that "the whole payload leaves the source once within one payload-time". Each chunk starts its journey from
a different neighbour. Batch publishing is already upstream in go-libp2p-pubsub (pull request #607) and needs no protocol change
(Chapter 20, Section 20.7.3). Together, cards 1 and 2 are **tier 1**.

Why is this so much faster? A home relay now starts forwarding after one chunk-time instead of one payload-time. At
50 Mbit/s a chunk of about 12,000 bytes leaves the uplink in 12,000 × 8 / 50,000,000 = 1.9 ms, against 119 ms for
the whole compressed payload. Different chunks travel on different paths at the same time, so the uplinks of many nodes
work in parallel. Kiraly: "This is pipelining, and it is most of the latency gain in the whole post."

**What a chunk must carry.** A relay forwards a chunk before anyone has checked the payload, so the chunk must be
checkable on its own. In SEACAST Lite (v0.12.0, `seacast-lite.md` §1) the builder describes the set of chunks, called
a **group**, in a descriptor:

```python
UNIT = 16 * 1024              # target segment size, uncompressed
MAX_CHUNKS = 256              # codec limit on data + parity chunks
MAX_PLAIN_CHUNKS = 8192       # every group fits one HAVE bitmap
MAX_SEGMENT_SIZE = 32 * 1024  # above snappy's worst case at default UNIT

class SegmentDescriptor(Container):   # committed in the bid
    version: uint8        # 2 = coded (snappy, then RS); 1 = plain
    hash_id: uint8        # 0 = SHA-256
    encoding: uint8       # 1 = snappy applied before coding
    count: uint32         # N: chunks in the group (data + parity)
    segment_size: uint32  # bytes per chunk (last data chunk may be short)
    total_length: uint64  # length of the segmented byte string
    root: Bytes32         # Merkle root over the N chunks

def group_id(d: SegmentDescriptor) -> Bytes32:
    return sha256(b"\x02" + serialize(d))

def group_key(gid: Bytes32, slot: Slot) -> Bytes32:
    return sha256(b"\x03" + gid + uint64_le(slot))
```

The bid gains one field: the group ID (design A, in which every chunk also carries the descriptor) or the descriptor
itself (design B). Which of the two is "not made" in v0.12.0. The **authentication chain** is "installed block → bid →
descriptor → Merkle proof → chunk". The Merkle tree uses domain-separated hashes: leaves `sha256(0x00 ‖ chunk data)`,
inner nodes `sha256(0x01 ‖ left ‖ right)`, padded to a power of two. A chunk on the wire is an SSZ container, snappy-
compressed as every gossipsub message is:

| Field of `Chunk` (SEACAST Lite v0.12.0, design A), in order | Type or meaning | Bytes |
|---|---|---|
| `slot` | | 8 |
| `beacon_block_root` | the block whose bid commits it | 32 |
| `group` | the group key | 32 |
| `descriptor` | design A only | 51 |
| `index` | | 4 |
| `proof` | `List[Bytes32, 14]`, offset | 4 + 32 per step |
| `data` | `ByteList[MAX_SEGMENT_SIZE]`, offset | 4 + chunk bytes |
| **fixed part** | | **135** (84, design B) |

For the coded group of Section 35.6 (N = 128 chunks of 11,661 bytes) the proof has log₂ 128 = 7 steps, so a chunk is
135 + 7 × 32 + 11,661 = 12,020 bytes before snappy. The 224 bytes of proof are 1.9 % of the data.

**A structured message ID.** Gossipsub's message ID is a 20-byte hash of the content. A chunk's ID is instead "the
group's key, the chunk's index, and its content id": 32 + 4 + 20 = 56 bytes. With this ID a node can match an `IHAVE`
announcement to a committed group and an index before it holds the chunk. The idea comes from FullDAS (Chapter 23).

**When a chunk may be forwarded.** In SEACAST Lite a node checks a chunk only against a block it has installed: "Do
not forward a chunk whose block is not installed". A chunk that arrives earlier waits in a bounded store, with
reservations per peer. EIP-8411's base text, which Chapter 16 (Section 16.7.2) described, checks a chunk against any
valid bid seen on the bid topic, and a chunk that passes "MUST be forwarded immediately, without waiting for the
remaining chunks or for the beacon block". We return to this difference in Section 35.13.

**What tier 1 buys.** In the harness of Table 35.2, tier 1 takes the all-home p99 from 6.3 s to **1.26 s** (home builder
in the mixed network: 4.2 to 1.03 s; data-centre builder: 1.8 to 0.87 s). The September post adds the numbers at 16 KiB
chunks: tier 1 "cuts the 1 MiB median from 5 s to under a second and the tail from 6 s to just over 1 s". On thin links
the gain is larger: at 15 Mbit/s uplinks (downlinks twice that, 32 KiB chunks, the September harness) the median falls
from 28 s (whole message) to 12 s with segmentation alone and 4.3 s with batch publishing. And it scales. From 250 to
4,000 nodes, each doubling of the network adds about 0.4 s to the whole message's median, but only a few hundredths of a second to the segmented variants. A hop now costs a
chunk-time, not a payload-time.

**The new problem: bytes.** Every chunk is still pushed to every mesh peer that has not said it holds it, as the whole
message was. With 64 chunks racing through the mesh, most copies reach nodes that already have that chunk or are about
to. A node receives **6.5 copies** instead of 4.4 (6.2 and 5.7 in the mixed network). Control traffic grows too,
because every chunk has its own ID: from "a few kilobytes per payload to over a hundred at 1 MiB". Tier 1 trades bytes
for time. The next steps buy the bytes back.

> **History.** The September 2026 post compared three ways to put chunks on gossipsub: **variant A**, one topic with
> chunked messages; **variant B**, the partial-messages extension (Chapter 20); **variant C**, one topic per chunk,
> as PeerDAS does with columns. "Every segmented protocol variant beats whole-message gossip by a large margin." A was
> recommended as "simpler to introduce than B and C, yet it provides most if not all of the possible performance
> gains". The October post recalls that in the September measurements B was "about a fifth slower than variant A" in
> all three scenarios. EIP-8411 follows A.

> **Design decision: a fixed chunk size, not a fixed chunk count**
>
> - **The question.** How should the builder cut the payload: into a fixed number of chunks, or into chunks of a fixed
>   size? Debated from September 2026, when EIP-8411 fixed the count at 64.
> - **The options.** (a) A fixed count: 64 in EIP-8411's base text; the September post also tried a fixed count of 32.
>   (b) A fixed size: 8, 16, 32 or 64 KiB, so that the count follows the payload (the September ladder used 32 KiB).
> - **The choice and the reason.** SEACAST Lite uses (b) with `UNIT` = 16 KiB as the builder's default. In Kiraly's
>   sweep "the A family reaches its floor at 16 KiB": 16 instead of 32 KiB cut both latency statistics "by about a
>   tenth", 8 KiB "adds no speed and doubles control bytes again", and 64 KiB chunks "cost 15-40 % over 32 KiB".
>   "Fixed segment size behaves better than fixed segment count." EIP-8411's 64, by its own text, was "not derived
>   from measurement" but chosen for compatibility with c-kzg's 64-to-128 extension.
> - **If we had chosen differently.** With a fixed count of 64, a 128 KiB payload is cut into 2 KiB chunks (each with
>   its proof, ID and announcement) and a 10 MiB payload into 160 KiB chunks. Chunks that large bring back
>   store-and-forward at every hop: one takes 26 ms per hop at 50 Mbit/s and 66 ms at 20 Mbit/s. A fixed size has a cost
>   too: the commitment must state the count, so the bid needs a descriptor, and at 16 KiB a coded group exceeds
>   `MAX_CHUNKS` = 256 above 2 MiB of SSZ and falls back to plain chunks (Section 35.6). The living text of 26 November
>   found that small payloads want even smaller chunks (4 KiB from 32 to 128 KiB) and 4 MiB wants 32 KiB.
> - **Status.** SEACAST Lite default (Proposed); proposed for EIP-8411 in pull request #12674 (`PLAIN_CHUNK_SIZE` =
>   `RS_CHUNK_SIZE` = 16,384 bytes; open draft, November 2026).

## 35.5 Step 2: push a little, announce the rest, ask one peer at a time (tier 2)

### 35.5.1 Push where a duplicate is unlikely

Chapter 5 described the two halves of epidemic dissemination. A **push** sends the data unasked: fast, but it may be
a duplicate. An **announce-and-pull** offers the data and sends it only to a node that asks: never a duplicate, but it
costs a round trip. Kiraly puts the trade in one sentence: "a push can be seen as a pull with the round trip removed
and a duplicate risk added. Thus, a better approach is to push where a duplicate is unlikely and announce where it is
likely."

Tier 2 adds three cards that do exactly this.

**Card 3, announce instead of push.** When a node forwards a chunk, it pushes it to at most a few mesh peers and sends
an `IHAVE` for it to the other mesh peers at once, not at the next heartbeat. The maximum number of pushes per chunk is
the node's **push budget**, written `R`. Known holders get neither a push nor an announcement. The idea comes from the
push-pull phase transition proposal (PPPT, ethresear.ch 22118, 2025) and, further back, from Plumtree's split into
eager and lazy links (Chapter 5, Section 5.5.1), which gossipsub's mesh and lazy gossip already follow. Card 3 moves
that split from "mesh versus non-mesh peers" to "a few mesh peers versus the rest of the mesh", per chunk.

**Card 4, the phase.** A fixed push budget is blind to how far a chunk has spread. Early in a chunk's life almost
every push is useful; late, almost every push is a duplicate. A node knows which case it is in from a signal it gets
for free: the mesh peers that have told it they hold the chunk. So the budget shrinks with every known holder:

```python
budget = max(0, R - len(holders))   # holders: mesh peers known to hold it
```

A node announces that it holds a chunk before it forwards it, so the peer a chunk came from normally counts as a
holder. With R = 2, a chunk received from the mesh therefore goes on to **one** further peer early in its life, and to
none late. The rule goes back to a classic result of rumour spreading, "push while few nodes hold the message, pull
once most do" (Karp, Schindelhauer, Shenker and Vöcking, 2000). Counting `IDONTWANT`s for it was a suggestion by Marco
Munizaga in the PPPT discussion.

The measured effect: announcing instead of pushing took "a third of the bytes off the full-mesh push, and no slower".
The reason: "the uplink stops queueing copies that would have been refused, which pays for the round trip that a pulled
piece now costs". The phase took off "another ~20 % of the bytes". On idle uplinks (payloads below about 640 KiB in that
scenario) the phase costs a little latency; above that it only saves bytes.

### 35.5.2 Ask one peer at a time

Card 3 creates a new problem on the pull side. Many more `IHAVE`s now circulate, and go-libp2p asks every peer that
announces a missing message. "The duplicates we eliminated by not pushing return through the back door." The obvious
fix, asking only the first announcer, has two flaws, in Kiraly's words: "in networking nothing works without a
timeout", and waiting on one node is "an ideal surface for a capture attack".

**Card 5, disciplined pulls,** solves both with an offer table, two timers and a penalty. We give the rules as v0.12.0
of SEACAST Lite states them (§6.1, §8.3):

- **Offers.** A node remembers who announced each chunk it lacks: the first 16 announcers of a chunk, in order. An
  announcer is in at most 256 such lists, and an offer lives 30 s after the announcer's last offer of the group.
- **One ask at a time.** An **ask** is an `IWANT` for one chunk. A node does not send a second ask for a chunk while
  the first is within `IWANT_WINDOW` = 200 ms. When the window closes and the chunk has not arrived, it asks an
  announcer it has not asked yet, or else the one it asked longest ago (the **retry**, armed at `IWANT_WINDOW` +
  `RETRY_SLACK` = 205 ms). The first answer can still arrive and is accepted.
- **Promises.** Writing an ask to a peer opens a **promise** (since v0.5 the timer starts at the write, not at the
  decision). If nothing closes the promise within `PROMISE` = 400 ms, the peer is **parked** for that group for
  `PARK_TTL` = 30 s: the node stops asking it for that group's chunks. Parking affects only asks; pushes and answers
  continue, and a slow peer on one payload is not parked for the next.
- **The last resort** (added in v0.5). When every announcer of a chunk is parked, the node asks each of them once more,
  after waits that double: 0.4, 0.8, 1.6 s and so on. That allows "at most six such asks for a chunk within the 30 s an
  offer lives".

The two timers do different jobs. The 200 ms window gives fast recovery when an ask or its answer is lost. The 400 ms
promise bounds how long one peer can hold a chunk hostage before it loses the node's trust for this payload.

At 1 MiB "the 200 ms discipline alone takes received bytes from 3.3 payload copies to 1.5 at an unchanged p99". The
offer table, the move-on and the park "change neither statistic" on a clean network: "They are insurance: they cost
nothing when nothing goes wrong." The September post calls tier 2's whole policy **A-tuned**.

In the harness, tier 2 takes the all-home p99 from 1.26 to **0.87 s** and the bytes from 6.5 to **2.0 copies** (mixed
network: 0.83 s and 0.73 s, 2.0 copies in both). It more than halves the bytes and is also faster. "All of it is local
to the gossipsub library": nothing changes on the wire or in the consensus objects beyond tier 1.

**The new problems.** Two appear. First, a withholder, a node that announces chunks but never answers, now costs time.
The September post ran this attack: with one ask per chunk, A-tuned "starts best at 0.99 s but climbs steadily with
withholder count". The push-heavy rungs (segmentation and batch publishing) stay flat, because they barely ask and so
"never use the attacked channel". The rungs that ask every announcer pay only a little: from 1.05 s clean to 2.1 s with
70 % withholders.
Second, on fat links the request round trip costs latency that no bandwidth removes. And under both sits the old
**last chunk problem** of Chapter 33 (Section 33.1): a node needs all 64 chunks, and the last one comes down the slowest
or the attacked path.

> **Design decision: push a little and pull the rest, instead of pushing to everyone**
>
> - **The question.** When a node forwards a chunk, how many of its mesh peers should get it unasked? Studied in
>   PPPT (2025) and in the EIP-8411 measurements of September-October 2026.
> - **The options.** (a) Push to the whole mesh, as gossipsub does (the budget is D = 8). (b) Pure announce-and-pull.
>   (c) PPPT's probabilistic push, with a probability that falls as `IDONTWANT`s arrive. (d) A fixed small budget. (e)
>   A small budget that shrinks with known holders (cards 3 and 4). (f) ethp2p's rule of Chapter 33: send each chunk to
>   up to four peers whose bitmaps lack it, on every connection, with no limit at the origin.
> - **The choice and the reason.** (e), with R = 2 once the payload is coded (card 11, Section 35.7.2), and 6 for
>   forwarding nodes with an uplink of at least 500 Mbit/s (card 17). Push early, when a push is almost surely useful;
>   announce late, when it is almost surely a duplicate. Removing the phase from the finished design adds 8 % to the
>   all-home tail and 59 % to the bytes (one-card-removed table of the card reference).
> - **If we had chosen differently.** With (a), tier 1's 6.5 copies per node stay. With (b), every hop costs three
>   link delays: our own model gives pure announce-and-pull almost no waste but 9.2 s median for 2 MB on an all-home
>   network (Section 35.3), and in the harness pulls cost latency "above 100 Mbps". (d) without the phase keeps pushing
>   late copies into a mesh that already holds the chunk. In some places a larger push is better: the third push of
>   R = 3 "was not only duplicates: with it the tail is slightly shorter, for a quarter more bytes", and small payloads
>   do better with 4 to 6 pushes (Section 35.10.4).
> - **Status.** SEACAST Lite default (Proposed). Not in EIP-8411's base text; the Waggle version of EIP-8411 (pull
>   request #12671, Chapter 34) has a push to 2 peers during a time-based push phase.

> **Design decision: one ask at a time, with two timers and a park**
>
> - **The question.** A node lacks a chunk that several peers have announced. Whom does it ask, and when does it give
>   up on a peer? Set in September 2026 and amended by the formal model in October.
> - **The options.** (a) Ask every announcer, as go-libp2p does (issue #606). (b) Ask only the first. (c) Ask k peers
>   in parallel. (d) One ask at a time, move on after a window, park a peer that breaks a promise.
> - **The choice and the reason.** (d) with k = 1, a 200 ms window, a 400 ms promise and a 30 s park per (peer, group),
>   plus the last resort since v0.5. (a) brings back the duplicates that card 3 removed; (b) waits forever on a peer
>   that never answers. The park is scoped to one group. The reason: "with a datacenter builder an unscoped park is
>   clearly slower: a busy peer, the builder included, can break a promise on one payload and then be ignored on the
>   payloads that follow". Removing the group scope adds 12 % to the tail with a data-centre builder. The last resort
>   exists because the model found that "one slow answer parks a node's only provider" (gap F2, Section 35.12).
> - **If we had chosen differently.** (c) with k = 2 cuts the exposure to withholders and costs duplicates; the
>   September post names "two requests allowed in parallel, or a lower move-on timeout" as tuning knobs. A fixed
>   200 ms window is too short on thin links: "on a thin link a slow answer is asked for again and both arrive". The
>   main SEACAST draft therefore scales the window with the uplink (Section 35.11).
> - **Status.** SEACAST Lite default (Proposed). The Waggle version of EIP-8411 has one outstanding request per peer
>   with a timeout of 500 ms plus 16 µs per byte (Chapter 34).

## 35.6 Step 3: code the compressed payload (tier 3)

Chapter 33 (Section 33.1) did the arithmetic of the last chunk: with plain chunks a receiver needs every one, and
near the end almost every arriving chunk is a duplicate of one it has. An erasure code turns "these K chunks" into
"any K of N". Tier 3 adds one card, card 6, **the erasure code and stop-pull**. Three details make it different from
the codes of Chapters 23 and 33.

**Compress first, then code.** Gossipsub compresses every message with snappy. Payload data compresses well; parity
chunks are high-entropy bytes and do not. If the builder codes the raw payload and snappy compresses each chunk
afterwards, data chunks shrink and parity chunks do not, so chunk sizes on the wire become uneven and the parity
carries the uncompressed size. So the builder compresses the whole payload first and codes the compressed bytes:
"every segment has the same wire size, none of them compressible further". In `build_group` (v0.12.0, §1):

```python
K = ceil(len(body) / UNIT)               # data chunks: 64 at 1 MiB
coded = 2 * K <= MAX_CHUNKS              # 128 <= 256: coded
data = snappy_block_encode(body) if coded else body   # compress first
size = ceil(len(data) / K)               # the chunk size
segs = [data[i*size:(i+1)*size] for i in range(K)]
parity = rs_parity(pad_each(segs, size), K) if coded else []
```

**The code.** A systematic Reed-Solomon code over GF(2⁸) with the polynomial 0x11d and evaluation points 0 to N − 1.
Chunks 0 to K − 1 are the compressed bytes themselves; chunks K to N − 1 are parity; any K distinct chunks rebuild the
payload. The rate is one half: N = 2K. For the 1 MiB test payload:

```text
K = ceil(1,048,576 / 16,384)          = 64 data chunks
compressed length                     = 746,262 bytes
segment_size = ceil(746,262 / 64)     = 11,661 bytes
last data chunk = 746,262 - 63 × 11,661 = 11,619 bytes
descriptor: [version 2, hash 0, encoding 1, count 128,
             segment_size 11661, total_length 746262, root]
```

The 11,661 bytes belong to this test payload, not to the specification: another payload compresses differently.
`MAX_CHUNKS` = 256 limits a coded group to K ≤ 128, so with the default `UNIT` a body above 2 MiB of SSZ travels as a
plain, uncoded group. A builder that wants a coded 4 MiB payload must choose a larger chunk (32 KiB gives 128 + 128).

**Stop-pull.** Once a node holds K distinct chunks it asks for nothing more of that payload; pushes already on their
way still arrive.

**Why no proof that each chunk fits the code?** In data-availability sampling a sampler sees only a few cells, so each
cell needs a proof that it belongs to the code (the KZG proofs of Chapter 23). Here every node needs K chunks anyway, so
every node can check the whole code: decode, re-encode the parity, rebuild the Merkle tree, and compare the root.
"Here all nodes need K segments, so any node can verify the honesty of the builder, and refuse anything inconsistent
... so segment-level code consistency proofs are not needed."

This check gives SEACAST Lite three **validation levels** (v0.12.0, §3), and each one gates different actions:

Table 35.3 - The three validation levels of SEACAST Lite

| Level | What is checked | When | Who can fail it | What it gates |
|---|---|---|---|---|
| 1, per chunk | block installed; slot; descriptor gives this group key and is valid; index < count; exact length; Merkle proof | on arrival | the peer that sent the chunk (penalised) | holding, claiming, forwarding, serving and counting the chunk |
| 2, per group | decode from any K, re-encode parity, rebuild the tree, require the root | after K chunks, off the chunk path | only the builder, and then at every node | delivery, and every rebuilt chunk |
| 3, the application | builder signature, payload against bid, execution | after level 2 | the builder | nothing in diffusion: "forwarding never waits for it" |

The table also tells you what the measurements leave out. The research implementation ran **none** of these levels:
"Chunks were accepted, claimed and forwarded on arrival, with no proof check and no block gate". It never decoded:
"Completion was counted at K distinct received chunks." Section 35.12 lists all differences.

**What tier 3 buys and what it costs.** In the harness, the all-home p99 falls from 0.87 to **0.71 s** (mixed
network: 0.66 s with a home builder, 0.55 s with a data-centre builder), and the bytes rise from 2.0 to **2.5 copies**
(2.6 and 2.8). The tail shortens in all three scenarios, and the median follows, "because completion is every node's last segment,
and the code makes that the K-th of 2K rather than the last of K". The code also repairs what disciplined pulls gave
up: under withholding it "takes A-tuned's tail back to where the announcing rungs sit, at every dose and stranding
nobody", and with four of 32 original chunks never sent, everybody still completes. The price is bytes: receivers take
about a quarter to a half more ("about 25-45 %" in the October post), and "parity doubles what leaves the source".

**The new problem.** Tier 3 is faster, but heavier than tier 2, and its control traffic grows with the number of
chunk IDs (now 128 per payload). Worse, every node still acts blindly: it does not know which of its neighbours already
hold which chunks, except through one `IDONTWANT` per chunk.

> **Design decision: code before diffusion: compress, then Reed-Solomon at rate one half, checked by re-encoding**
>
> - **The question.** Should the builder add redundancy before the chunks leave, and how? Studied in September 2026;
>   proposed for EIP-8411 in November 2026.
> - **The options.** (a) No code: EIP-8411's base text, a receiver needs all 64 chunks. (b) Code the serialised payload
>   and let snappy compress each chunk on the wire (the coded scheme of pull request #12674). (c) Compress first, then
>   code the compressed bytes (SEACAST Lite). (d) Random linear network coding, where relays create new mixtures
>   (Chapter 33). (e) A lower rate (more parity). (f) Per-chunk consistency proofs such as KZG.
> - **The choice and the reason.** (c), systematic Reed-Solomon over GF(2⁸), rate one half, with consistency checked by
>   every node at level 2. Compressing first makes data and parity as small as the compressed payload. Only the source
>   codes; relays forward chunks unchanged, so a SHA-256 Merkle proof authenticates each one, and no homomorphic
>   commitment is needed. KZG was rejected in EIP-8411 because it would "place proof generation on the builder's
>   critical path".
> - **If we had chosen differently.** With (a) the last chunk sets everyone's time: tier 2 is 0.87 s against tier 3's
>   0.71 s in the all-home network, and withholding stretches the tail. With (b), "a coded set carries parity for the
>   envelope's uncompressed size, and a builder on a slow uplink spends the time to send it" (pull request #12674's
>   own rationale). (d) needs relays that recode and per-chunk authentication that survives mixing (Chapter 33,
>   Sections 33.5 and 33.13). (e) "bought a few percent of the tail for about a fifth more bytes", and only where the
>   source stripes wide. (c) has its own open cost: the root commits the builder's compressor output, so a node that
>   got the payload elsewhere cannot rebuild and serve the chunks unless every client reproduces one compressor
>   "byte for byte".
> - **Status.** SEACAST Lite (Proposed). EIP-8411 base text: no code. Pull request #12674 (open draft, 19 November
>   2026) proposes a Reed-Solomon scheme over the uncompressed envelope and proposes compressing first as an open
>   option.

## 35.7 Step 4: act on what you know about your neighbours (tier 4)

Tier 4 is the subject of the October post, "Informed Diffusion: making home builders publish fast". It adds eleven
cards, numbered 7 to 17, and asks one question: "what can a node do with what it can cheaply know?" Only one of them
changes the wire. We take them in four groups.

### 35.7.1 Holdings: a bitmap of what each neighbour has

**Card 7, HAVE bitmaps.** Instead of one 56-byte ID per chunk, a node describes everything it holds of a group in one
bitmap. Bit i of the bitmap stands for chunk i ("index i is bit i % 8 of byte i // 8, least significant bit first;
trailing zero bytes dropped"). The same bitmap structure has three meanings, set by the gossipsub control field that
carries it. SEACAST Lite adds no protobuf field: the bitmap travels as a message-ID string that opens with a magic word.

```python
class HaveBitmap(Container):  # MAGIC b"HAVE", VERSION 1; one ID string
    group: Bytes32
    bits: ByteList[MAX_HAVE_BYTES]     # MAX_HAVE_BYTES = 1024: 8192 bits

class WantIndex(Container):   # MAGIC b"WANT", VERSION 1; an ask by index
    group: Bytes32
    index: uint32                            # little-endian
```

Table 35.4 - The three meanings of a bitmap (SEACAST Lite v0.12.0, §2)

| Carried in | Means | Sent when |
|---|---|---|
| `IDONTWANT` | a **holding**: "I hold these chunks", always the sender's whole current bitmap for the group | on every new chunk that passes level 1, to the mesh **and to the chunk's sender**; by the source as its holding grows; on decode, all N bits |
| `IHAVE` | an **offer**: "I can send you these", exactly the chunks named, minus what the sender pushed you and what you said you hold | announce instead of push; when a peer joins the mesh; heartbeat gossip |
| `IWANT`, as `WantIndex` | an **ask** by index: "send me chunk `index`" | disciplined pulls (Section 35.5.2) |

The difference between a holding and an offer matters. A holding is the node's claim about itself. It suppresses
pushes to that node and counts the node as a holder. An offer only says who can serve: "An IHAVE bitmap tells the node
who can serve, not who holds", so it feeds the offer table and nothing else. A node keeps, per peer and group, the OR
of that peer's holdings, `peer_has[p][g]`, "the one view of what each peer holds". It lives `HAVE_TTL` = 3 heartbeats
after the peer's last holding for the group, the expiry of stock `IDONTWANT`.

The size saving is large. For a coded 1 MiB payload (N = 128), a full bitmap is 128 / 8 = 16 bytes, so the string is
about 4 (magic) + 1 (version) + 32 (group) + 16 = 53 bytes. (This is our count: v0.12.0 fixes the fields, and leaves
"byte-exact layouts" to "a second phase".) Saying the same with per-chunk IDs takes 128 × 56 = 7,168 bytes.
Measured, "control traffic falls by more than half".

**A holding is a promise, so it waits for level 1.** Stock gossipsub sends `IDONTWANT` on arrival, before validation.
SEACAST Lite claims a chunk only after its proof checks: "A node claims a chunk once its proof checks, not on arrival as
stock IDONTWANT does." The reason is an attack. If a forged chunk for index i made a node claim i, its peers would stop
pushing i to it and count it as a holder, and bitmaps cannot take a claim back. Forged chunks for more than N − K
indices would leave the node unable to complete.

**The claim wins.** Since a holding is reliable, SEACAST Lite can punish its contradiction: "An ask for a chunk the
asker claimed is dropped: the claim wins", and it counts against the asker. Is that safe for honest nodes? An honest
node drops its own queued asks for chunks it already holds, and a node handles a frame in a fixed order (chunks,
`IHAVE`s, `IWANT`s, `GRAFT`/`PRUNE`, then the `IDONTWANT` entries), so "an honest ask always arrives before the claim
it would contradict". Section 35.12 shows that this property was proved for any number of nodes.

**The new problem: everyone must speak it.** "A stock peer would misread the bitmaps." A stock gossipsub node that
gets a bitmap in an `IHAVE` would ask for it as if it were a message ID, get no answer, and might score a broken
promise. So every peer on the payload's topic must run the protocol; a mixed network "needs more than is written
here".

> **Design decision: holdings bitmaps instead of blind pushes and cancellation after the fact**
>
> - **The question.** How should a node learn which chunks its neighbours already have? Added in tier 4 (October
>   2026), from FullDAS (2024).
> - **The options.** (a) Per-chunk `IDONTWANT` and `IHAVE` IDs (tiers 1-3). (b) The partial-messages extension, which
>   exchanges bitmaps before pulling (variant B, Chapter 20). (c) New control message types. (d) ethp2p's approach
>   (Chapter 33): bitmaps sent once half of the shards are held, plus cancellation of streams after their header.
>   (e) One bitmap per group inside existing control fields, sent on every validated chunk, used to prune, order and
>   aim pushes (card 7).
> - **The choice and the reason.** (e). It replaces "one message id per chunk" with "a peer's whole holding in a few
>   bytes", and gives cards 8, 9, 10, 12, 14 and 16 their input. Against (b): "Tier 4 has a fast path with pushes,
>   which wait for no exchange, and uses the bitmaps to prune, order and aim them." Against (d), in the SEACAST
>   author's reading of his own comparison: a cancellation after the fact cannot recall bytes already in flight
>   (Section 35.10.2).
> - **If we had chosen differently.** With (a), each 1 MiB payload costs 7,168 bytes of IDs per full holding instead
>   of about 53, and none of the later cards has a picture to read. With (b), the exchange sits on the critical path,
>   which is why variant B was about a fifth slower than A. (e)'s own price: a stock peer misreads the strings, so all peers
>   on the topic must run it. And a holding string whose bitmap is 19 bytes long (4 + 1 + 32 + 19 = 56 bytes) is as
>   long as a chunk's 56-byte ID, so only the 5-byte magic word and version tell them apart. The formal work notes this
>   for the byte-exact phase; in tier 4 no full chunk ID travels in a control field, so nothing reaches the ambiguity.
> - **Status.** SEACAST Lite (Proposed). In the main SEACAST draft, holdings and offers are a first-class `Have`
>   message with an `offer` flag. The Waggle version of EIP-8411 carries `have` and `request` bitmaps (Chapter 34).

### 35.7.2 Using the picture: cancel, rarest, claim, two pushes, projection

Five cards read `peer_has`.

**Card 8, cancel at dispatch.** A push is decided when a chunk enters a peer's queue, but it leaves later. At the
moment of sending, the writer checks the peer's bitmap and drops the chunk if the peer has meanwhile said it holds it.
This applies to answers too. "A chunk already handed to the transport cannot be cancelled", which is why card 14 below
keeps the backlog in the node's own queue.

**Card 9, rarest at pop.** When a peer's queue holds several chunks, the writer sends first the one that the fewest of
its neighbours hold (counted from live holdings), the earliest on a tie. This is BitTorrent's rarest-first, applied at
the last moment. On a clean network "it rarely reorders anything"; under withholding "it buys a little of the tail".

**Card 10, the decode claim and repair.** At its K-th distinct chunk a node can rebuild every chunk, so it says so at
once, before decoding: it sends its mesh a holding with all N bits set. Its neighbours' writers then cancel everything
still queued toward it, and its own open asks close. After the level-2 check passes, the node **repairs**: it pushes
rebuilt chunks to each mesh peer whose holding shows it short of K, at most that peer's shortfall, picked at random.
A rebuilt chunk is the source's chunk byte for byte, with the same ID and proof. Note the measurement gap: the measured
runs claimed at K and never decoded, so "they did not repair"; repair was measured separately.

**Card 11, a push budget of two.** A coded receiver needs any K of 2K, so extra eager copies are more often duplicates.
With the code, R = 2 instead of 3. With the phase of card 4, this means one further push per received chunk. The
measurements used other budgets at other sizes: 4 at 256 KiB and below, 3 at 512 KiB, 2 from 1 MiB. Release v0.12.0
leaves this open: "R is 2 at 1 MiB. The rule should be keyed on K rather than on the uncompressed size, and is not yet
fixed." The unreleased text on `main` (commit `3ec1ecd`, 26 November 2026) drops the hint about K: "Each node sets
`R` within its bound (above); the reference value, 2, is the one measured at 1 MiB. This document gives no degree by
size and no key for one. Whether a later version does, and by what key, is not decided."

**Card 12, projection.** A push to a peer that will reach K without it is a duplicate in all but name. At the moment of
sending an unasked push, the writer projects the peer's progress:

```python
def projected(p, g):                   # SEACAST Lite v0.12.0, §7.2
    has, sent = peer_has[p][g].bits, sent_to[p][g]
    return (popcount(has) + FAN_IN * popcount(sent & ~has)
            >= K(desc[g]))             # FAN_IN = 2
```

The factor `FAN_IN` = 2 assumes "one other pusher as fast as us". If the peer holds 40 chunks and has 12 unconfirmed
chunks from us on the way, 40 + 2 × 12 = 64 ≥ K = 64, and the push is skipped. Since v0.5 a skipped push is offered
instead (the formal model found that without this "a triangle, a ring or a node with one peer never completes"; gap
F1, Section 35.12). Answers are never projected away: a peer that asked wants the chunk.

The October post sums up cards 7 to 12: "Together these cards take away a third of the bytes tier 3 carried and more
than half of its control traffic. They do not make a clean, uniform network faster, since the bytes they save were not
on anyone's critical path, but where uplinks are uneven the slow nodes stop carrying copies nobody needed."

### 35.7.3 The source and the uplink: striping, the window, paced gossip

The builder is special: at the start it is the only node that holds anything. Three cards treat its uplink, and one
of them, the window, applies to every node.

**Card 13, striped publishing.** A source with a fast uplink spreads its first copies over all its connections on the
topic, not only its eight mesh peers. Each chunk still goes to R = 2 peers, chosen fewest-planned-first, so "each
connection receives about 2N/C chunks" for C connections. With about 70 connections, "the payload starts from seventy
points instead of eight". It pays only "when the source can send faster than its eight mesh peers can pass the chunks
on". In the all-home network it never gained and cost "about 5 % of the tail at 768 KiB, about 16 % at 128 KiB". So a
source stripes only if its configured uplink is at least `STRIPE_UPLINK` = 1 Gbit/s. "The criterion cannot be computed
at the source": a node knows neither its peers' uplinks nor how much of its own it can count on. Striping has a privacy
cost: "the source touches every connection at once".

**Card 14, the static window.** This is the card that matters most on thin links. Without it, a node hands every queued
chunk to the transport at once. Then "a wide first hop shares one uplink among seventy transport streams and the chunks
that matter wait in the transport, out of the protocol's reach": cancel, rarest-first and projection can act only on
what is still in the node's own queue. So each node limits its chunks in flight to a fixed **window** of W slots,
shared by all its peers:

```python
W = ceil(uplink_bytes_per_s * (RTT_REF + TARGET) / CHUNK_BYTES)
# one window per node; RTT_REF = 112 ms (the network's mean round
# trip), TARGET = 20 ms (a small queue), CHUNK_BYTES ≈ 12 KB (the
# encoded chunk at 1 MiB and the default UNIT)
```

The arithmetic for three nodes:

```text
all-home node, 50 Mbit/s:
  6,250,000 B/s × 0.132 s = 825,000 B;     / 12,000 B = 68.75 -> W = 69
the Lisbon node, 20 Mbit/s:
  2,500,000 B/s × 0.132 s = 330,000 B;     / 12,000 B = 27.5  -> W = 28
a 1 Gbit/s node:
  125,000,000 B/s × 0.132 s = 16,500,000 B; / 12,000 B        -> W = 1,375
```

The rules (v0.12.0, §7.1): a chunk sent on the normal lane, push or answer, takes a slot. The slot comes back when that
peer's holding newly covers the chunk (from anyone's copy), or `WINDOW_TIMEOUT` = 500 ms after sending, or when the
queue closes. Urgent control (holdings, acknowledgements, decode claims) never waits for a slot. "The slot is taken
before the chunk is chosen, so the window never decides which chunk": cards 8, 9 and 12 do. Writers that wait for a
slot form one first-come-first-served line. The acknowledgement costs nothing new: it is the ordinary holding, sent "to
the chunk's sender" as well as to the mesh (Table 35.4).

The window needs one thing from the layer below, written into the specification in v0.9 (§7.3): "A writer should hand a
chunk to the transport only while the connection has less than one chunk unsent." quic-go keeps this rule. Over TCP it
needs `TCP_NOTSENT_LOWAT` at about `CHUNK_BYTES` and a multiplexer whose write waits. The specification also notes that
a deep first-in-first-out queue in a home router holds "hundreds of milliseconds to a second of a slow uplink". An
active queue manager such as fq_codel keeps it at a few milliseconds and moves the backlog up to the node's queue,
"where this protocol drops it".

Why a fixed window and not an adaptive one, like TCP's? The author tried: "The controllers we tried ... could not
converge within a single message: a whole payload is shorter than one bandwidth-delay product on a fast link." Five ways
of estimating the link's capacity from the payload's own traffic also failed. A configured value is enough: "a window
sized for twice the real uplink costs about a tenth in the tail".

**Card 15, paced gossip.** Gossipsub's heartbeat sends its `IHAVE`s to a sample of non-mesh peers all at once
(`max(D_LAZY, GOSSIP_FACTOR × n)` peers, with stock values 6 and 0.25). When the announcer is the busy source, those
peers all ask it at once. Paced gossip queues the heartbeat's announcements and releases one peer's announcement per
tick of heartbeat / 16 = 700 ms / 16 = 43.75 ms; an announcement still queued a heartbeat later is dropped. When it
joined the ladder it "cut the source's answers in the all-home network by a third"; in the finished design, the window
and card 16 do most of that job, and it stays for about 3 % of bytes.

**One privacy rule, [P4].** The source's holding names only chunks already acknowledged, because "a HAVE naming every
chunk before any has left could only come from the source". Since v0.9 the source also offers each chunk to the mesh
peers it did not push it to only at the chunk's acknowledgement (`SOURCE_OFFERS = ACK`); offers made at publish "drew
asks for chunks whose pushes were still queued". The research implementation offers at publish, which v0.10.3 permits
again as `SOURCE_OFFERS = PUBLISH`.

> **Design decision: one window per node, instead of sending on every connection**
>
> - **The question.** How much should a node hand to its transport, and how should its uplink be shared among dozens
>   of connections? Added in tier 4 (October 2026).
> - **The options.** (a) No window: hand chunks to the transport as fast as it takes them, as gossipsub and ethp2p do.
>   (b) A window per connection, as transport flow control gives. (c) An adaptive window driven by acknowledgements,
>   or a capacity estimate. (d) One static window per node, sized from the configured uplink, freed by holdings (card
>   14).
> - **The choice and the reason.** (d). The backlog must stay where the protocol can still act on it (cancel, rarest,
>   projection). One window across all peers matches the real bottleneck, the node's one uplink. (c) failed in
>   measurement: no controller converged within one payload, and five capacity estimators failed to recover a known
>   50 Mbit/s.
> - **If we had chosen differently.** Without the window (and card 16's guard, which the implementation tied to it),
>   tier 4's tail was 12 % longer at 50 Mbit/s and "nearly half again as long at 10", where most nodes missed 3 s in a
>   few payloads. The author's reading of ECBroadcast's results (Section 35.10) is that sessions on every connection
>   without a sender-side window let duplicates fill the links. The window has its own costs: a peer that never
>   acknowledges holds slots until they time out, and late-installing peers hold the source's slots. In the toy's
>   `late-block` cell, 18 of 60 nodes installing blocks 400 ms late moved the median from 427 to 635 ms (toy README).
>   Whether normal-lane control (`IHAVE`, `IWANT`, `GRAFT`, `PRUNE`) should bypass the window is open.
> - **Status.** SEACAST Lite default (Proposed); the main SEACAST draft counts its window in bytes over all object
>   types. Not in EIP-8411 or its Waggle version.

### 35.7.4 Aiming the pushes

**Card 16, furthest behind first.** When the push budget is smaller than the number of candidates, which peers get the
pushes? Those that hold the fewest chunks of the group, counting the pushes already queued to them: for them a push is
least likely to be a duplicate, and they would otherwise have to ask. But this rule "trusts what each peer says about
itself". A withholder that reports only what each pusher sent it always looks furthest behind, draws most of the
pushes, and passes none on; "against it the plain rule does worse than having no rule". So SEACAST Lite uses a **safer
form** (v0.12.0, §5.3):

```python
def choose_push(f, cands, budget, at_source):
    if budget >= len(cands): return cands
    g = f.group
    known = {p: popcount(peer_has[p][g].bits | pushed[p][g])
             for p in cands}
    unproven = {p: guard_fails(p, g) for p in cands}
    order = sorted(cands, key=lambda p: (tiebreak(f, p),
                   peer_id_bytes(p)), reverse=True)
    order.sort(key=lambda p: (unproven[p], known[p]))  # fewest first
    if not at_source:                      # forwarding: the safer form
        ok = [p for p in order if not unproven[p]]
        if ok:
            median = known[ok[(len(ok) - 1) // 2]]
            pool = [p for p in ok if known[p] <= median]
            drawn = sample_without_replacement(pool, min(budget, len(pool)))
            order = drawn + [p for p in order if p not in drawn]
    return order[:budget]
```

A forwarding node draws its targets at random among the peers at or below the median count. The **guard**
(`guard_fails`) moves to the back a peer that has been pushed at least `R_NODE` chunks of the group, the first more than
`GUARD_GRACE` = 200 ms ago, and has sent no holding at all for it. The source keeps the plain ranking, which is also
what spreads card 13's stripes evenly. Measured: removing card 16 lengthens the tail by 6 % (all-home) and 8 %
(data-centre builder); the safer form costs "a few percent on a clean network", and against the tailored
under-reporter tier 4 then "loses about what an ordinary withholder costs".

**Card 17, push degree by uplink.** A forwarding node whose configured uplink is at least `FAST_UPLINK` = 500 Mbit/s
starts from `R_FAST` = 6 instead of 2; the phase then subtracts known holders. "A duplicate is cheap on an abundant
uplink, so push more there", instead of answering asks a round trip later. Six is "the knee, beyond which receivers'
downlinks bind". The source keeps R = 2. In the all-home network no node is fast and nothing changes.

### 35.7.5 What tier 4 buys

Table 35.5 is the October post's Table 1 in full: the whole staircase in one harness.

Table 35.5 - The staircase in the research harness (500 nodes, about 70 connections, mesh 8, 1 MiB, 10 networks;
warm p99 and copies of the compressed payload received per node; 26151 Table 1)

| Step | Cards | all-home | home builder, mixed | data-centre builder, mixed |
|---|---|---|---|---|
| 0 stock gossipsub | 0 | 6.3 s / 4.4 | 4.2 s / 3.4 | 1.8 s / 3.4 |
| 0+ paced gossip, three copies in flight | 15 + window on whole messages | 2.7 s / 3.6 | 2.3 s / 3.2 | 1.8 s / 3.4 |
| tier 1 | 1, 2 | 1.26 s / 6.5 | 1.03 s / 6.2 | 0.87 s / 5.7 |
| tier 2 | + 3, 4, 5 | 0.87 s / 2.0 | 0.83 s / 2.0 | 0.73 s / 2.0 |
| tier 3 | + 6 | 0.71 s / 2.5 | 0.66 s / 2.6 | 0.55 s / 2.8 |
| **tier 4** | + 7 to 17 | **0.63 s / 1.7** | **0.58 s / 2.1** | **0.41 s / 2.1** |

Read it in both directions. Down the columns, each tier is faster than the one before in all three scenarios; tier 4
is lighter than tier 3 and, in the all-home network, the lightest of all. Across the rows is "the home builder's
story": with the whole message a home builder in the mixed network is 2.4 s behind a data-centre builder; at every tier
it is less than a fifth of a second behind. At tier 4 a home builder's p99 (0.58 s) is about a third of a data-centre
builder's with the whole message (1.8 s). One caveat in the post's own words: "The tier-4 rows ran with every source
striping"; for a home builder, not striping ties at this size.

Which cards earn their place? The card reference removes one card at a time from tier 4:

Table 35.6 - Tier 4 with one card removed: change in p99 and bytes against full tier 4 on the same network, median
over the networks (card reference; research harness, 500 nodes, about 70 connections, 1 MiB, clean networks)

| Card removed | all-home p99 | all-home bytes | data-centre builder p99 | data-centre builder bytes |
|---|---|---|---|---|
| 2 batch publishing | +8 % | -3 % | 0 | 0 |
| 4 the phase | +8 % | +59 % | +6 % | +12 % |
| 9 rarest at pop | +1 % | 0 | 0 | +1 % |
| 10 decode claim | -1 % | +2 % | 0 | +5 % |
| 11 budget of two (back to three) | -4 % | +26 % | +1 % | +7 % |
| 12 projection | +1 % | 0 | 0 | +12 % |
| 13 striped publishing | 0 | -1 % | +13 % | 0 |
| 14 the window (and card 16's guard) | +12 % | -2 % | +1 % | 0 |
| 15 paced gossip | -1 % | +3 % | -1 % | -1 % |
| 16 furthest behind first | +6 % | +1 % | +8 % | +3 % |
| 17 push degree by uplink | - | - | +7 % | -8 % |
| the park's group scope | +1 % | 0 | +12 % | -3 % |

Three lessons stand out. Some cards are about time and others about bytes: the phase and the budget of two are byte
cards. A card's value depends on the network: striping and card 17 matter only with fast nodes, the window only with
slow ones. And some cards are insurance that shows nothing on a clean network: rarest at pop, the park.

**Under stress** (the October post's companion note, same harness, all-home network): "Every node receives every warm
payload within 3 s in every stress we ran". Loss of 5 % of data or of requests "costs almost nothing". Withholders
that announce and never answer stretch the tail steadily; "with half the network withholding the tail is about 1 s".
Silent nodes, which also forward nothing, cost about a quarter more at half the network. A source that omits as many
chunks as the code can spare is covered "at a longer tail". On 10 Mbit/s uplinks tier 4 is about three times slower
than at 50 and still inside 3 s.

**What did not work**, and the author says so: an adaptive window, estimating the link's capacity, a lower-rate code,
and keeping chunk paths apart (variant C's independent paths "did not show as something tier 4 lacks").

**What changes on the wire.** Beyond tiers 1-3, only the holding bitmap and the ask by index are new, and both ends
must support them. "Only cards 1, 6, 7, 10 and 14 put anything new on the wire or in the consensus objects ... Everything
else is a decision a node makes on its own." A client can adopt the local cards one at a time.

## 35.8 One chunk through Lisbon, message by message

Now we follow two chunks through the book's home node in Lisbon, with the rules and constants of SEACAST Lite
**v0.12.0**. The times are illustrative: we chose the delays and the state of the queues to show each rule once. They
are not output of any simulator.

**The set-up.** Slot N, Gloas. The builder publishes a coded 1 MiB payload: K = 64, N = 128, chunks of 11,661 bytes,
12,020 bytes each on the wire before snappy (Section 35.4). The Lisbon node has 100 Mbit/s down and 20 Mbit/s up, so
`R_NODE` = R = 2 and its window is W = 28 (Section 35.7.3). It installed the beacon block of slot N at t = 1.250 s, so
it can check chunks of this group. Two of its eight mesh peers matter here:

- **Carol**, a home node in Madrid with 50 Mbit/s up, 10 ms one-way from Lisbon;
- **Bob**, a data-centre node in Frankfurt with 1 Gbit/s, 25 ms one-way from Lisbon, so his `R_NODE` = `R_FAST` = 6.

At t = 2.000 s the Lisbon node holds 9 chunks of the group; Bob has told it that he holds 4.

Figure 35.1 - Chunks 17 and 90 at the Lisbon node (illustrative times, slot N)

```mermaid
sequenceDiagram
    participant Carol as Carol (Madrid)
    participant Lisbon as Lisbon node
    participant Bob as Bob (Frankfurt)
    Note over Carol: 2.000
    Carol->>Lisbon: HAVE{..17} urgent
    Carol->>Lisbon: chunk 17, 12,020 B
    Note over Lisbon: 2.010 Carol holds 17
    Note over Lisbon: 2.012 level 1 ok:<br/>store, claim, forward
    Lisbon->>Carol: HAVE (ack)
    Lisbon->>Bob: HAVE (urgent)
    Note over Lisbon: 2.012 budget 2 - 1 = 1<br/>push: Bob (drawn)<br/>IHAVE{17}: 6 others
    Lisbon->>Bob: chunk 17 (4.8 ms)
    Note over Bob: 2.042 level 1 ok
    Bob->>Lisbon: HAVE (ack)
    Note over Lisbon: 2.067 slot comes back
    Bob->>Lisbon: IHAVE{90}
    Note over Lisbon: 2.075 retry at 2.280
    Lisbon->>Bob: WANT(g, 90)
    Note over Lisbon: 2.076 promise to 2.476
    Bob-->>Lisbon: chunk 90
    Note over Lisbon: 2.127 promise closed
    Note over Lisbon: 2.310 64th chunk: decode,<br/>claim, all 128 bits
    Lisbon->>Carol: HAVE all 128
    Lisbon->>Bob: HAVE all 128
    Note over Carol: 2.320 cancels queued 103
```

Each note gives a time in seconds and what the node under it does at that time. At 2.067 s Bob's acknowledgement
frees a window slot at the Lisbon node; at 2.075 s the offer of chunk 90 arms a retry; at 2.076 s the ask starts a
promise, and at 2.127 s the answer closes it. The dashed arrow is the chunk that Bob sends because the Lisbon node
asked for it.

**t = 2.000 s, at Carol.** Carol's chunk 17 passed level 1 a moment ago. Before she forwards it, she sends her holding,
which now includes bit 17, on the urgent lane to her whole mesh, the Lisbon node included. Her own `forward` picks the
Lisbon node as her one push target and her writer starts the 12,020-byte frame: 12,020 × 8 / 50,000,000 = 1.9 ms on
her uplink.

**t = 2.010 s.** Carol's holding arrives first, because it is small and urgent. The Lisbon node ORs it into
`peer_has[Carol][g]` and adds Carol to the holders of chunk 17.

**t = 2.012 s, the chunk arrives.** The node handles the frame's chunk before its control. Level 1 (`validate_chunk`)
runs its checks in order. The block of the chunk's root is installed, and the chunk's slot equals the block's slot. The
descriptor in the chunk (design A) hashes to the group ID in the bid, and with the slot it gives the group key that the
chunk names. The descriptor is valid. The index is in range: 17 < 128. The length is exactly 11,661 bytes. The 7-step
Merkle proof leads to the root. All pass. The node stores the chunk, marks its ID seen, closes any promise for it (there
is none), and sets bit 17 in its own holding.

It then sends its new holding on the urgent lane to its whole mesh and to the chunk's sender (`mesh | {p}` in
`on_validated`). Carol is in the mesh, so here that means the eight mesh peers. For Carol the holding is also the
acknowledgement that frees the window slot her copy holds. The bitmap now has 10 bits set; the highest is 17, in byte
17 // 8 = 2, so after trailing zero bytes are dropped it is 3 bytes long and the whole string is about 4 + 1 + 32 + 3 =
40 bytes (our count, as in Section 35.7.1).

**Still t = 2.012 s, the forwarding decision** (`forward`, v0.12.0 §5.2). The mesh peers known to hold chunk 17 are
Carol alone. The candidates are the other seven mesh peers. The budget is max(0, R_NODE − holders) = max(0, 2 − 1) = 1.
Since 1 < 7, `choose_push` ranks the candidates by what they are known to hold plus what the node has chosen to push
them. Suppose the counts are 4 (Bob), 6, 7, 9, 11, 12 and 15. The median is the fourth value, 9, so the pool is the four
peers with 4, 6, 7 and 9 chunks, and the node draws one of them at random. Here it draws Bob. It queues chunk 17 for
Bob and records the push (`note_push`). To the six other candidates it sends an `IHAVE` bitmap naming chunk 17 (an
offer), minus anything it pushed them or they claimed.

**Still t = 2.012 s, the writer for Bob** (`next_to_send`, §7.2). Urgent entries go first: the holding leaves at once.
Then the normal lane. Bob's queue holds two chunks, 41 (queued earlier) and 17. The writer first takes a window slot:
21 of the 28 slots are in flight, so it gets one. Rarest at pop: chunk 17 has one known holder among the node's peers,
chunk 41 three, so chunk 17 goes first. Cancel: Bob has not claimed 17. Projection: Bob holds 4 chunks and has 2
unconfirmed chunks from this node on the way, so 4 + 2 × 2 = 8, far below K = 64; no skip. The frame leaves the 20
Mbit/s uplink in 12,020 × 8 / 20,000,000 = 4.8 ms. The slot now travels with the chunk; `WINDOW_TIMEOUT` would free it at
2.517 s.

**t = 2.042 s, at Bob.** Chunk 17 arrives after 25 ms. Bob checks level 1, claims it, and sends his holding to his mesh
and to the Lisbon node. His own forward decision is different: his uplink is 1 Gbit/s, so he starts from `R_FAST` = 6,
minus the holders he knows (the Lisbon node, whose holding arrived at 2.037 s, and perhaps others).

**t = 2.067 s.** Bob's acknowledgement reaches Lisbon. `window_release(Bob, g, 17)` frees the slot, and the first writer
waiting in line, if any, may take it.

**t = 2.075 s, an offer.** Bob has chunk 90, a parity chunk, and did not choose the Lisbon node as a push target for it,
so he announced it with an `IHAVE` bitmap. The Lisbon node lacks chunk 90. It records the offer (Bob is the first
announcer of 90) and, since no ask for 90 is within its 200 ms window, it queues an ask: a `WantIndex(group=g,
index=90)` in an `IWANT`. The decision (`may_ask`) records the ask's time and arms the retry at once: 2.075 + 0.205 =
2.280 s.

**t = 2.076 s, the ask leaves.** The promise starts at this write, not at the decision: it falls due at 2.076 + 0.400 =
2.476 s.

**t = 2.127 s, the answer.** Bob gets the ask at 2.101 s. Lisbon has not claimed 90, so Bob answers with the chunk;
at 1 Gbit/s it leaves in 0.1 ms, crosses in 25 ms and enters Lisbon's 100 Mbit/s downlink in about 1 ms. Level 1
passes, the promise closes, nobody is parked. When the retry fires at 2.280 s, the node holds chunk 90 and does nothing.

What if Bob had not answered? At 2.280 s the retry would ask the next announcer of 90 that has not been asked, say
Dave. At 2.476 s Bob's promise would fall due and Bob would be **parked** for this group until 2.476 + 30 = 32.476 s:
the Lisbon node would stop asking him for chunks of g, but would still accept his pushes and answer his asks. If every
announcer of 90 were parked, the last resort would ask each once more after 0.4, 0.8, 1.6 s and so on.

**t = 2.310 s, the decode claim.** The 64th distinct chunk arrives. The node calls `claim_group`: it stops pulling,
claims all 128 chunks, sends its mesh a holding with all 128 bits (16 bytes of bitmap, about 53 bytes in all), and
closes its open promises for the group. At Carol, chunk 103 is still queued for Lisbon; when her writer reaches it,
cancel at dispatch drops it. The node decodes off the chunk path: level 2 decodes, re-encodes the parity, rebuilds the tree and
requires the root. On one server core this takes about 1.8 ms for 64 + 64 chunks of about 11.6 KB with the Leopard
Reed-Solomon codecs of SEACAST's research implementation (the benchmark quoted in pull request #12674); the research
harness charged no time for it. After level 2 the
node may repair: it pushes rebuilt chunks to mesh peers whose holdings show them short of K.

The walk shows each card at work: a holding before data (7), the phase (4), the draw among the peers furthest behind
(16), the window (14), rarest at pop (9), projection (12), an offer and a disciplined ask (3, 5), the decode claim and
cancel (10, 8). It leaves out heartbeat gossip and its pacing, the six other mesh peers, and everything below the
writer.

## 35.9 SEACAST: one protocol for whole objects and for samples

### 35.9.1 The name and the step beyond tier 4

On 21 October 2026 Kiraly gave the protocol a name "of its own", because "others are to implement, compare and cite
it": **SEACAST**, for "Segmented, Encoded, Availability-sampled broadCAST". *Segmented*: an object travels as chunks
forwarded on arrival. *Encoded*: the chunks are coded, so a node needs enough of them, not particular ones; "the E
could as well read *Elastic*". *Availability-sampled*: a node may want only a sample of an object, such as the columns
its custody assigns or the cells it samples. *broadCAST*: from one source to every node that wants the object or a
part of it. An unrelated video-streaming protocol of 2009 has the same name.

The new word is *sampled*. Chapter 23 showed that with data-availability sampling a node should receive its samples
of a block, not the block. Kiraly's FullDAS design of 2024 called this **sampled diffusion**, and the October post makes
the link explicit: "the broadcast is just a special case of the sampled diffusion we designed in our FullDAS posts:
the case where every node's interest is the whole payload". So the step after tier 4 is not another card. It is a
protocol in which the payload of tiers 1-4, PeerDAS columns and RowDAS rows are all cases of one thing.

### 35.9.2 What a gossipsub topic bundles

The main specification, `seacast.md`, starts from an observation about gossipsub: "Gossipsub bundles its notions: a
topic is the namespace, the unit of subscription, the unit of the mesh, the scope of scoring and the rendezvous". One
subscription means "everything here", is announced to every peer, and invites `GRAFT`s. For a broadcast that is fine.
For sampling it is not: a node that wants 8 of 128 columns must join 8 topics, and its subscriptions tell every peer
which columns it samples. `seacast.md` "unbundles" five things, each with its own parameter:

- **Interest**: what a node receives. `ALL` (the whole object), `DERIVED` (computed by both ends from the node ID and
  the custody count, "so a custodian never has to say what it wants"), or `DECLARED` (told per group in a `WANT`; "a
  sample is declared this way").
- **Duty**: what a node does for others. `FORWARD` (it holds push and announce relations and forwards into others'
  interest) or `NONE` (it only receives). "Serving is independent of duty: any node answers asks for what it holds,
  within the serving limit."
- **The push relation**: whom a node pushes to, per object type, family and colour. It is negotiated by `GRAFT` and
  `PRUNE` with a direction (out, in, both), and is "not necessarily symmetric: a node's uplink sizes its out-relations
  (card 17), and its need sizes its in-relations".
- **The announce relation**: whom it tells what it holds.
- **Rendezvous**: where it finds peers (in the decisions of 13 November 2026: gossipsub topics per family, with the Ethereum Node Record (ENR)
  beside them).

Roles follow from these. "A sampler joins as `(DECLARED, NONE)`; a custodian joins as `(DERIVED, FORWARD)`; every node
on the payload joins as `(ALL, FORWARD)`." A **colour** partitions a group's indices, `colour_of(g, i) = i % M`. With
M = 1 every link carries every index, which is SEACAST Lite's single mesh; with M = N "each index has its own pusher
set", which is variant C. "Variant C of the posts ... and `seacast-lite.md` ... are two settings of the same protocol."

### 35.9.3 Object types

What SEACAST carries is "a protocol parameter" that the consensus side supplies: an **object type**, an interface
that gives the number of indices N, the threshold K, how a chunk is verified (accept, reject, or defer until its
header is known), how a group is decoded, and which (group, index) pairs a chunk fills. Three are written out (for
RowDAS, a draft EIP that no fork includes, see Chapter 23, Section 23.10.3):

Table 35.7 - The three object types of `seacast.md` (v0.12.0, §1.1)

| | payload (SEACAST Lite) | column (PeerDAS) | row (RowDAS, EIP-8371) |
|---|---|---|---|
| a group | one descriptor's chunks at one slot | one column of one block | one row of one block |
| N | `descriptor.count` | the blob count | `NUMBER_OF_COLUMNS` = 128 |
| K | ceil(total_length / segment_size) | N ("no code across blobs") | 64 |
| verify | SEACAST Lite's level 1 | KZG cell proofs, one cell index, many commitments | KZG cell proofs, one commitment, many cell indices |
| decode | any K give all N | nothing rebuilt inside a column | recover a row from 64 cells |
| a chunk fills | its own index | its column and its row | its row and its column |
| default interest | all | the whole column if the node custodies it | the whole row of the node's row subnet |

"Blobs travel as columns and rows": a cell fills one column group and one row group, so a node that rebuilds a row
also completes cells in the columns its peers custody.

**The messages** are SEACAST's own (§2): `Join`, `Graft`, `Prune`, `Have` (a bitmap with flags for an offer, the
decode claim and completion), `Want` (a bitmap, with flags for a **standing** request that is answered when the chunks
arrive, a request routed one step towards a custodian, and a probe that verifies a peer's claim), `ChunkMsg` and a
reserved `Evidence`. A sampler asks every sample at block arrival as a standing `WANT`, so "a sampler needs no offer
and no promise timer, and the peer learns nothing about the sampler's other samples".

**Two scheduling rules differ from SEACAST Lite.** The window counts bytes over all object types, not chunks. And the
ask window follows the uplink: `IWANT_WINDOW` = 200 ms × max(1, 50 Mbit/s / uplink), "200 ms at 50 Mbps and above, 1 s
at 10 Mbps", which answers the double-fetching on thin links of Section 35.5. The promise stays 400 ms.

**Bindings.** A **binding** maps SEACAST's messages onto a transport. In v0.12.0 `seacast-bindings.md` has four, plus a
draft. The first is a **libp2p stream** of its own, protocol ID `/seacast/2.0.0`. The second is **Waggle** (Chapter 34),
used as a transport, with "SEACAST's rules [taking] the place of the draft's dissemination prose"; it uses one topic per
object type, never per family, because a per-family topic would disclose a sampler's samples. The third is **gossipsub's
wire**, as SEACAST Lite uses it. The fourth is gossipsub with the **partial-messages extension**, which "keeps the
rollout inside existing topics", but gives up interest without subscription (except a sampler's) and the push
relation's floor and direction. The draft is a **native QUIC** binding with one stream per
chunk, so that a written chunk can be cancelled by resetting its stream.

**Status, exactly.** `seacast.md` says of itself: "This document defines SEACAST, and its decisions are taken ... It is
not model-checked, except that §4.1's JOIN and answered GRAFT ... were checked exhaustively for one link and one
relation in small bounds." `seacast-decisions.md` records twelve marked decisions, [D1] to [D12]. Six of them ([D1],
[D4], [D6], [D9], [D10], [D11]) were taken on 13 November 2026; [D12] on 3 November; the others were confirmed as the
toy runs them.
It runs in the specification's small simulator. The only measurement of the general protocol's ideas in the research
harness is a **column stand-in**: "a block of 32 blobs as 128 columns of 32 cells, each node taking the eight columns
its custody assigns", 500 nodes, a 1 Gbit/s source and all other nodes at home. There, 99 % of the nodes hold their
columns about 0.7 s after publication, and the median node receives about 1.3 copies of its columns' data. The post
itself warns: "This is a proxy in our simulator, with checking a cell taken as free, not PeerDAS." And: "No client or
full simulation runs it yet."

> **Design decision: one protocol for broadcast and for sampling**
>
> - **The question.** Should the payload's broadcast and the columns' and rows' sampled diffusion share one protocol,
>   and on what wire? Drafted from October 2026; decisions [D1] and [D11] taken on 13 November 2026.
> - **The options.** (a) One gossipsub topic per object, as today. (b) One topic per column, as PeerDAS does. (c)
>   Gossipsub's partial-messages extension alone. (d) A protocol on its own messages, with interest, duty and relations
>   kept apart, carried by several bindings.
> - **The choice and the reason.** (d). "Broadcast is just the special case of sampled diffusion in which each node's
>   sample is the whole object." A subscription per column discloses a node's samples to every peer. [D1]: "The
>   extension alone was not taken: it gives up interest without subscription and the floor and direction of the push
>   relation." [D11] keeps gossipsub topics as the rendezvous: "This keeps the stock path."
> - **If we had chosen differently.** (a) and (b) keep every node's interest equal to its subscriptions, so a sampler
>   joins topics it does not forward on, and duty cannot be separated from interest. (c) can be adopted inside
>   today's topics, which is why it remains one of the bindings. (d)'s cost: it is a new protocol that every client
>   must implement, it needs bindings, "a mixed network needs a bridge between a binding and the stock path", and none
>   of its sampling behaviour has been measured outside the toy and the column stand-in.
> - **Status.** Proposed: specified in detail, but only in the author's own repository, with no EIP and no merged
>   Ethereum or libp2p specification (27 November 2026); not implemented in any client; colours between 1 and N left
>   "for later study" (decision [D10]: measured at M = 1 and M = N only).

### 35.9.4 Where the mechanisms come from

Kiraly is explicit that "most of SEACAST's mechanisms are not new on their own; they come from decades of work on
distributing content over peer-to-peer networks". Table 35.8 lists what the post and the card reference cite. We did
not open the papers themselves; the lines say what the SEACAST sources take from each.

Table 35.8 - The lineage of the cards, as the SEACAST sources cite it

| Source | What SEACAST takes from it | Cards |
|---|---|---|
| Epidemic algorithms (Demers et al., 1987); rumour spreading (Karp et al., 2000) | push and pull; "push while few nodes hold the message, pull once most do" | 3, 4 |
| Plumtree (Leitão, Pereira, Rodrigues, 2007) | eager push on some links, lazy announcements on the others | 3 |
| BitTorrent (Cohen, 2003); BEP 30 and 52 | hash-verified pieces and 16 KiB leaves; the bitfield; rarest-first; endgame cancel | 1, 7, 9, 8 |
| SplitStream (Castro et al., 2003) | stripes, so that every node forwards a share | 13 |
| CoolStreaming/DONet (Zhang et al., 2005) | chunks forwarded before the whole; the buffer map, "a per-partner bitmap of the chunks held" | 7 |
| PULSE (Pianese et al., 2007) | cited among the P2P live-streaming systems, and in card 6's lineage | 6 |
| Bonald et al. (2008) | source-coded epidemic streaming; the most-deprived-peer rule, cited as related to card 16 | 6, 16 |
| Erasure codes for networking (Rizzo, 1997); digital fountains (Byers et al., 1998) | "Coding the content so that no piece is the last" | 6 |
| Abeni, Kiraly, Lo Cigno (2009) | push-pull scheduling, source push; the Earliest-Latest peer rule, cited as related to card 16 | 3, 13, 16 |
| Hose rate control for P2P-TV (Birke, Kiraly et al., 2011) | "sizing what is in flight to the uplink" | 14 |
| FullDAS (Kiraly et al., 2024) | structured IDs, holding bitmaps for gossipsub, sampled diffusion, in-network repair | 1, 7, 10 |
| PPPT (2025); batch publishing (2025); go-libp2p-pubsub issue #606 | the push-pull phase; first copies first; one `IWANT` at a time | 3, 4, 2, 5 |

For four rules the post found "no earlier source": "a push budget of two; projection; paced gossip; and a push budget
set by the node's uplink" (cards 11, 12, 15, 17). "What is new above all is the combination, fitted to Ethereum's
constraints: one source, often at home; a deadline within the slot; nodes that may lie or withhold; a proof on every
chunk; and sampling."

## 35.10 The measurements against gossipsub, ECBroadcast and FullDAS

### 35.10.1 The set-up

Broadcast protocols are usually compared across papers, each in its own simulator. The SEACAST post of 21 October ran
three in one (gossipsub, ECBroadcast and SEACAST): "on the same links, queues, latencies, graph and payload". The living
version of 29 October added FullDAS, which runs on the same links, queues and latencies but keeps its own graph. The
set-up of Figure 4 in that version (tag `seacast-u1` of the data repository):

- **Nodes and connections.** 500 nodes, **16 connections per node** (fewer than the earlier posts' 70), ten simulated
  networks per panel, five warm payloads each.
- **Links.** The all-home network (every node 50 Mbit/s up, 100 down) and the mixed-bandwidth network with a
  data-centre builder (a fifth of the nodes at 1 Gbit/s, the builder among them; the data files call it `dcb20`).
- **Payload.** 1 MiB of SSZ, compressed to about 746 KB.
- **Transport.** All protocols over the same QUIC stack, libp2p's, inside the simulator.
- **Metric.** p99 until 99 % of the nodes hold enough chunks (for gossipsub, the whole payload). Bytes: what a node
  receives **on the wire**, including QUIC headers and control, until the last node completes, "a little more than the
  copies counted elsewhere".
- **The arms.** Stock gossipsub with Prysm's parameters. SEACAST: the research implementation, rerun "with version
  0.5's fixes and the two fixes" that the specification comparison found. **ECBroadcast**, which is what the SEACAST
  sources call ethp2p's erasure-coded broadcast of Chapter 33, in its Reed-Solomon mode. **FullDAS**, ported from its
  own simulator, with every node sampling every cell so that each ends with the whole payload. And, as open circles,
  the earlier tiers 1-3.

**How ECBroadcast was run.** This matters for every conclusion, so here are the author's own words. "ECBroadcast runs on
its own engine, unmodified, behind an adapter to libp2p's streams; only the adapter is ours." The adapter's test file
says that "every node runs ethp2p's engine on every one of its connections, and no gossipsub topic is joined". The
settings are "those of ethp2p's benchmarks (sim/configs/500n-2mb-rs.yaml at 78452f02c9): RS-ChunkLen with 16 KiB
chunks and as many parity as data chunks, ForwardMultiplier 4, routing bitmaps on from the first chunk (threshold 0)".
Chapter 33 (Section 33.4.4) explained that ethp2p's default bitmap threshold is 50 % and that its own large-message
benchmarks use 0 or 100; SEACAST did not test the default. Decoding takes no virtual time.

**How FullDAS was run.** The 64 data chunks form an 8 × 8 grid, extended to 16 × 16 cells; each row and each column is
a gossipsub topic, and each node holds one row and one column. FullDAS's own configuration has two rows and two
columns per node, which would need "about 32 connections per node, so at our 16 we keep one of each". A node also opens
about eight short-lived connections for its samples. "FullDAS was built for nodes that sample a small part of a much
larger block."

### 35.10.2 The results

Table 35.9 - One simulator, five arms (500 nodes, 16 connections, 1 MiB, 10 networks; medians; living version 1,
data `seacast_compare.csv`)

| Arm | all-home p99 | all-home MiB received per node | data-centre builder p99 | data-centre builder MiB |
|---|---|---|---|---|
| SEACAST (research implementation, tier 4) | **0.638 s** | **1.31** | **0.449 s** | **1.65** |
| tier 3 | 0.710 s | 1.97 | 0.568 s | 2.29 |
| FullDAS (every node samples every cell) | 0.756 s | 2.10 | 0.569 s | 2.38 |
| tier 2 | 0.878 s | 1.51 | 0.739 s | 1.48 |
| ECBroadcast, Reed-Solomon | 0.967 s | 3.67 | 0.577 s | 2.86 |
| tier 1 | 1.176 s | 4.69 | 0.915 s | 4.39 |
| gossipsub | 4.52 s | 4.20 | 1.58 s | 3.78 |

For scale: one copy of the compressed payload is 746,262 bytes = 0.71 MiB, so SEACAST's 1.31 MiB on the wire is about
1.8 copies including all overheads, and ECBroadcast's 3.67 MiB about 5.2.

What the post claims, and what the table shows. SEACAST is "faster and lighter on each of the ten networks" against
both gossipsub and ECBroadcast, in both networks, and on the all-home network "the byte ranges do not overlap". Against
FullDAS it is faster and lighter on all ten networks of both kinds. ECBroadcast falls between tiers 1 and 2 on the
all-home network, in both time and bytes; with a data-centre builder its time is close to tier 3's but its bytes are
higher than tier 2's or 3's. At about 70 connections per node, the earlier posts' setting, "ECBroadcast takes 2.2 times
SEACAST's time and four times its bytes on the all-home network".

**The author's explanation.** Both protocols "cut the payload into coded chunks, forward before decoding and exchange
bitmaps; the difference is in what enters flight. ECBroadcast's sessions span every connection. A node sends each chunk
to up to four peers whose bitmaps lack it; the source has no such limit and sends to all its peers." ECBroadcast does
cancel: sends that a later bitmap makes redundant, and incoming copies of a chunk already accepted. But "in these runs,
most of ECBroadcast's bytes are duplicates that arrive before a cancellation takes effect. As we read it, the useful
chunks wait behind those duplicates." Note the words "as we read it": this is an interpretation, not a separate
measurement. The suggested repair is in the same paragraph: "A sender-side window or sessions on fewer connections
would move it toward SEACAST."

**The caveats the author states.** Read them before you quote the table.

1. "ECBroadcast was not tuned; tuning it could narrow the gap." It ran at ethp2p's benchmark settings, not at settings
   searched for this network.
2. Connections: "Its own benchmarks connect each node to 8 peers; our simulator runs no fewer than 16 connections per
   node. Sessions that span every connection matter more as a node's connections grow." The gap is larger at 70
   connections. That it would be smaller at 8 is a plausible inference (ours), but nobody has measured it.
3. "The simulator charges no time for coding", for any arm.
4. ECBroadcast "has not run under Shadow", the second simulator.
5. The queue model matters to ECBroadcast in particular. The author replaced the simulator's uplink queue by Shadow's
   (one first-in-first-out queue per link, no drops). ECBroadcast then became slower and heavier: on the all-home
   network 2 % slower with a quarter more bytes, with a data-centre builder 21 % slower with 29 % more. SEACAST got 6 %
   faster and gossipsub 21 % faster. "As we read it, CoDel's drops had been discarding duplicates in flight that
   ECBroadcast's receivers had already cancelled."
6. Nobody from the ethp2p team has published a reply or rerun the comparison (searched to 2 December 2026).

> **Common mistake.** "SEACAST is three times better than ethp2p." The comparison is SEACAST Lite's research
> implementation, tuned over months in this simulator, against one untuned configuration of ECBroadcast's
> Reed-Solomon mode, run through an adapter, at twice its usual connection count, in a simulator where coding costs
> nothing. It is strong evidence that what enters flight matters as much as the code. It is not a ranking of the two
> projects.

### 35.10.3 A second simulator and larger networks

Living version 1 reran SEACAST and gossipsub under **Shadow**, a simulator that runs real processes (Chapter 33,
Section 33.8.1), on the same ten networks of each kind. SEACAST "was as fast or faster there, with about the same
bytes": 0.60 s against 0.64 s on the all-home network, and 0.44 s against 0.45 s with a data-centre builder. Gossipsub
gained more: 3.5 s against 4.5 s, and 1.4 s against 1.6 s, with about a fifth fewer bytes. The author traces the
difference to the uplink queue: the harness shares a node's uplink among its connections and drops packets as
fq_codel does; Shadow serves one queue in arrival order and drops nothing. "Gossipsub still takes 5.8 times SEACAST's
time and 2.6 times its bytes on the all-home network, and 3.3 and 1.9 times with a data-centre builder."

Scale: at 1,000 and 2,000 nodes, ten networks of each kind, SEACAST took 0.69 s on the all-home network at both sizes
(0.64 s at 500) and 0.48 and 0.50 s with a data-centre builder (0.45 s at 500), "about a tenth longer", with bytes
within about 4 %. The September post had shown the same logarithmic pattern for the earlier tiers from 250 to 4,000
nodes. ProbeLab's crawler counted 8,115 consensus-layer nodes on 17 November 2026 (Chapter 18), so applying these
results to mainnet is still an extrapolation.

### 35.10.4 Payload size

Living version 2 (17 November 2026) swept six payload sizes from 128 KiB to 4 MiB; version 3 (26 November) extended the
sweep to eight sizes from 32 KiB to 4 MiB. Both ran 500 nodes, 16 connections and ten networks of each kind. Version 3
also **tuned** two settings by size and chose one schedule for both networks. From 32 to 128 KiB it uses a push budget of 6 and 4 KiB chunks. From 256 KiB to 2 MiB it keeps the
earlier settings (16 KiB chunks, a budget falling from 4 to 2). At 4 MiB it codes 32 KiB chunks, which fit as 128 + 128
under `MAX_CHUNKS`.

Table 35.10 - p99 and copies of the compressed payload against payload size, all-home network (living version 3,
`figure6.txt`; medians over 10 networks; seven of the eight sizes, 64 KiB left out)

| Payload | SEACAST, tuned | SEACAST, earlier settings | ECBroadcast | gossipsub |
|---|---|---|---|---|
| 32 KiB | 0.226 s / 4.55 | 0.289 s / 3.54 | 0.285 s / 11.91 | 0.288 s / 5.26 |
| 128 KiB | 0.266 s / 4.54 | 0.322 s / 3.19 | 0.344 s / 7.54 | 0.664 s / 5.28 |
| 256 KiB | 0.356 s / 2.99 | 0.360 s / 3.00 | 0.451 s / 7.05 | 1.173 s / 5.23 |
| 512 KiB | 0.451 s / 2.42 | 0.447 s / 2.44 | 0.629 s / 6.09 | 2.175 s / 5.40 |
| 1 MiB | 0.650 s / 1.84 | 0.635 s / 1.83 | 0.940 s / 5.11 | 4.53 s / 5.83 |
| 2 MiB | 0.873 s / 1.78 | 0.874 s / 1.78 | 1.343 s / 4.02 | 9.81 s / 7.05 |
| 4 MiB | 1.364 s / 1.61 | 1.510 s / 1.58 | 1.946 s / 3.20 | 20.6 s / 8.00 |

From 256 KiB to 2 MiB the tuned schedule *is* the earlier settings; the small differences between the two columns are
two runs of different code. From 32 KiB to 4 MiB, 128 times the payload, tuned SEACAST's time grows about six times,
ECBroadcast's about seven times, gossipsub's about seventy times. Look at the smallest payload: at 32 KiB SEACAST at its
earlier settings is no faster than gossipsub (0.289 s against 0.288 s). The tuned schedule buys its 0.06 s with more
pushes, smaller chunks and about 29 % more bytes than the earlier settings. Chapter 33's lesson that small objects gain
little from chunking or coding holds here too. With a data-centre builder, tuned SEACAST ran from 0.204 s (32 KiB) to
0.891 s (4 MiB), ECBroadcast from 0.213 to 1.187 s, gossipsub from 0.255 to 4.52 s.

The tuning has its own caveats, all stated in the living text. "We chose the schedule after seeing the results, and the
new networks test it independently only at 32 to 128 KiB." "All the networks are of two kinds, with 500 nodes and no
faulty ones, and ECBroadcast was not tuned." The tuned coded runs used the Leopard Reed-Solomon codec "in place of the
specification's code: its groups have the same shape but different parity chunks". On coding time: decoding and checking
a 4 MiB payload takes about 7 ms with Leopard and 18 ms with an optimised version of the specification's code on one
server core, "at most about 2 % of SEACAST's time there". But "a plain table-driven implementation takes about 0.3 s,
more than coding gains". The choice of codec is therefore not a detail.

## 35.11 Elastic: thin uplinks and the lower bound

A protocol for home nodes "must degrade gracefully as links thin: take longer, but in proportion, and spend no more
bytes doing so". Figure 5 of the post cut every node's uplink in the all-home network from 50 to 25, 20 and 10 Mbit/s,
with the downlink at twice the uplink, at 16 connections and ten networks per point. The 20 Mbit/s row is the uplink of
the book's Lisbon node (with 40 Mbit/s down instead of 100).

Table 35.11 - As links thin (all-home network, 500 nodes, 16 connections, 1 MiB; living version 1, data
`seacast_elastic_all.csv` and `seacast_elastic_all_bound.tsv`)

| Uplink | SEACAST p99 / MiB | ECBroadcast p99 / MiB | gossipsub p99 / MiB | lower bound (median) |
|---|---|---|---|---|
| 50 Mbit/s | 0.638 s / 1.31 | 0.967 s / 3.67 | 4.52 s / 4.20 | 0.201 s |
| 25 Mbit/s | 0.924 s / 1.28 | 1.572 s / 3.31 | 9.77 s / 5.06 | 0.322 s |
| 20 Mbit/s | 1.067 s / 1.26 | 1.840 s / 3.11 | 12.39 s / 5.17 | 0.382 s |
| 10 Mbit/s | 1.777 s / 1.27 | 3.262 s / 2.77 | 24.96 s / 5.50 | 0.683 s |

**What the lower bound is.** It is a time that no chunked protocol could beat on these links. In the post's words:
"The source must first send enough distinct chunks to rebuild the payload. Every node that completes needs at least one
chunk sent that late. The bound takes the larger of two times: the time those late chunks need to spread by doubling,
and the time they need to reach 99 % of the nodes over their fastest paths." Total upload and each node's downlink set
further floors. The bound assumes "links that carry only the payload, at full rate from the first byte, and ... a
scheduler that knows at every moment what every node holds".

We can check the first part of the bound by hand. The source must send K = 64 distinct chunks of about 12,020 bytes:

```text
50 Mbit/s:  64 × 12,020 × 8 / 50,000,000 = 0.123 s    bound 0.201 s
20 Mbit/s:  64 × 12,020 × 8 / 20,000,000 = 0.308 s    bound 0.382 s
10 Mbit/s:  64 × 12,020 × 8 / 10,000,000 = 0.615 s    bound 0.683 s
```

So most of the bound is the source's own upload of K chunks; the rest, 70-80 ms, is the spreading of the last chunks.

**How far from the bound?** Divide each protocol's time by the bound:

```text
              SEACAST            ECBroadcast         gossipsub
50 Mbit/s:  0.638/0.201 = 3.2   0.967/0.201 = 4.8   4.52/0.201  = 22
10 Mbit/s:  1.777/0.683 = 2.6   3.262/0.683 = 4.8   24.96/0.683 = 37
```

The post states the same: SEACAST's ratio "stays between 2.6 and 3.2" (the median over the ten networks of the
per-network ratios), ECBroadcast's is "nearly five times", gossipsub's grows "from 22 to 37 times". The data file also
holds a second, "overlay-aware" bound computed on the simulator's own graphs, for reference: about 0.23 s at 50 Mbit/s
and 0.75 s at 10 Mbit/s. Against it SEACAST's ratios would be about 2.8 and 2.4 (our division).

**What the gap means.** SEACAST is still two to three times slower than an all-knowing scheduler on the same links. The
post gives one reason and is careful about its weight: "SEACAST has neither: it pays, in bytes and in time, to learn
what its peers hold, which the bound gets for free. How much of the gap that explains is still open; we are measuring
it." So the gap is an open research question, not a known cost. Two things are clear. First, the ratio stays roughly
constant as links thin, which is what "elastic" means: SEACAST's delay follows the bandwidth. Gossipsub falls further
behind, because "the copies share the node's uplink, so each takes longer. The notice that a peer already has the
payload arrives after the node has started sending that peer a copy." Second, SEACAST's bytes stay at about 1.3 MiB per
node. ECBroadcast's fall from 3.7 to 2.8 MiB ("less is in flight on a thinner link", as the author reads it) and
gossipsub's grow from 4.2 to 5.5 MiB.

**The window does it, and the ask window does not yet.** "A node keeps in flight only as many chunks as its uplink sends
in about 130 ms." Without the window, at about 70 connections, the tail was 12 % longer at 50 Mbit/s and "nearly half
again as long at 10". But SEACAST's bytes "do not yet fall with the link": the fixed 200 ms ask window makes a node ask
again for a slow answer on a thin link, and both copies arrive. The main SEACAST draft's ask window that follows the
uplink (Section 35.9.3) was tried in the research implementation at about 70 connections. At 10 Mbit/s up "the tail was
about 5 % shorter and the reduction was 0.2 data copies per node"; at 25 Mbit/s it changed little. It is not in SEACAST
Lite.

## 35.12 The specification that runs, and the formal model

### 35.12.1 What an executable specification is

The consensus specifications of Ethereum are Python: the code blocks of the Markdown files are extracted into a
package (the "pyspec"), and test vectors come from running it. Client teams read the same text that the tests execute.
Networking specifications have never worked this way. In the SEACAST post's survey: "Gossipsub's specification is
prose; Ethereum's networking specification is prose with some helper functions ...; ECBroadcast has prose
specifications and Go code, and Waggle a draft specification and a prototype. In none of them does the text run as
the protocol."

SEACAST Lite is written as the consensus specifications are: rules as Python-like code, wire fields and constants
beside them. "Where a rule has code, the code is the specification, and the prose says what it does and why." Then a
small simulator runs the document itself: "`extract.py` takes every `python` block of the document, in order, and the
toy executes that code once per simulated node, with each node's state in its own namespace. The document stays the
source of truth: change it, and the next run executes the change."

Why does this matter for a networking protocol? Three reasons, all visible in this project's history.

- **The text is complete enough to run.** A rule that prose leaves vague ("ask another peer later") must become a
  timer, a state field and an expiry before the toy can execute it. Many of the "Open:" paragraphs of the
  specification exist because writing the code exposed a question.
- **A change is seen to change exactly what it should.** `check.py` "compares a hash of every event each node processes
  with a recorded one, so an edit meant to change nothing is seen to change nothing, and one that changes behaviour
  shows where".
- **The text can be compared with an implementation.** The author loaded the research implementation's network into
  the toy, counted each rule's actions on both sides and checked the same invariants ("no node goes past its push
  budget or its window, and no second ask for a chunk is made while the first is open"). "Twice it was the
  implementation, not the text, that was wrong: a stale ask erased a newer holding, and the source sent each mesh peer a
  holding per chunk, 128 of them, where the text had one." Both were fixed, and Figures 4 and 5 were rerun on the fixed
  code.

### 35.12.2 The toy simulator, and how you would run it

The toy is in the `toy/` directory of the repository (`github.com/cskiraly/seacast-spec`, renamed from
`informed-diffusion-spec` on 18 November 2026). It is pure Python with no dependencies outside the standard library.
Its README says what it is not: "It is not a measurement. ... its numbers are not to be quoted in place of the
harness's."

**What it models.** It uses the harness's geographic latency model and a random graph in which every node has 70
connections, with a gossipsub mesh kept between 6 and 12 around D = 8. Each node's uplink is shared equally among the
connections that have something to send (processor sharing, "the fluid limit of the harness's FQ-CoDel"), and the
downlink is first-in-first-out. Since 15 November 2026 its transport takes one entry at a time per connection, as §7.3
of the specification asks. **What it leaves out.** QUIC's congestion control, CoDel's drops ("a fast sender is never
slowed") and processing time. Chunks carry no bytes, proofs always check, and a decode takes a fixed 5 ms. Every block
installs at publication, nothing expires and no connection closes, unless an option says otherwise.

**How to run it.** The commands below are from the toy's README, except the last, which uses the `--setting` option of
`run.py` (v0.12.0). We did not run them for this book, so we show no
output of our own.

```text
cd toy
# tier 4 in the all-home network, 500 nodes, 6 payloads
python3 run.py --net home --seed 7
# with a data-centre builder, without card 17
python3 run.py --net dcb20 --seed 7 --without 17
# every source stripes / nothing rebuilt, as in the harness's cells
python3 run.py --net home --stripe on
python3 run.py --net home --rebuilt none
# the latency summary line only
python3 run.py --latency-only --seed 7
# the document still runs as recorded: 15 small cells vs golden.txt
python3 check.py
# the main protocol, settings t4, c, custody or rows
python3 run.py --doc seacast --setting rows
```

The networks are `home` (every node 50/100 Mbit/s), `dc20` (a fifth at 1 Gbit/s, home builder), `dcb20` (the same with
a 1 Gbit/s builder) and `bld` (the 1 Gbit/s builder alone). `--without` takes a list of card numbers to switch off;
other options inject withholders or silent nodes (`--fault`), data loss (`--loss-data`), late blocks
(`--late-block`) or churn (`--churn`). A cell prints, for each payload, the receivers' p50 and p99 completion time (the
K-th distinct chunk) and the bytes each node received, in copies of the compressed payload, chunks and control apart.
"A 500-node cell takes about five minutes on one core and about 250 MB." `check.py` runs fifteen cells of 60 nodes and
three payloads and compares each cell's digest of every event with `golden.txt`.

The README records what some cells show, useful as illustrations of rules, not as measurements. With stock
gossipsub's limit of 10 `IHAVE`-bearing frames per peer and heartbeat, "26 799 asks are held back. The warm median goes
from the `push` cell's 427 ms to 512 ms", which is why SEACAST Lite sets reference limits of 4,096 frames and 5,000 IDs.

> **Try it.** To see a card's effect in the toy, run a cell twice, once with `--without` naming the card. Expect the
> toy's byte counts to run above the harness's: "Without congestion control, a sender is never held back by a slow
> receiver". This book's own simulator, `experiments/gossip-sim`, has a simpler `seacast-lite` arm written from the
> text of the specification (Chapter 44, Section 44.4.5). It shares no code with the toy, and it comes out 29 to
> 44 % slower than the published runs of Table 35.9.

### 35.12.3 Where the measured implementation differs from the text

Section 9 of SEACAST Lite (§9 of `seacast-lite.md` at v0.12.0; on `main` it moved to `seacast-lite-rationale.md` on
26 November, not yet in a release) lists where the research implementation,
on which every number of Sections 35.3 to 35.11 ran, does something the text does not specify. The items that matter
most when you quote a number:

- **No validation and no blocks.** "Chunks were accepted, claimed and forwarded on arrival, with no proof check and no
  block gate ... the simulated slot has no blocks." Block propagation, gated forwarding and proof checks are not in the
  numbers. The specification estimates that the proof check before a claim "adds microseconds", but a chunk that
  arrives before its block must wait for it, and that wait is not measured.
- **No decode.** "Completion was counted at K distinct received chunks." Decoding, decompression and the application's
  checks did not run, "so delivery's latency is not in the numbers"; no chunk was rebuilt, so the measured tier 4 did
  not repair.
- **A different wire.** A 101-byte structured ID instead of 56 bytes, a custom chunk encoding, generated payload bytes,
  K fixed at 64.
- **Behaviours that shaped the numbers.** Nodes claimed chunks on arrival; after its decode claim a node still announced
  each new chunk to its mesh ("about a fifth of the honest nodes' HAVEs at about 70 connections"); the source announced
  at publish; in the runs before 7 October an ask for a claimed chunk was still answered.

### 35.12.4 The formal model: what is checked and what is not

The `formal/` directory has four layers. Keep them apart, because each checks something different.

**1. A Quint model, checked on small instances.** Quint is a specification language that can be translated to TLA+
and checked with the TLC model checker. The model covers §4 to §7 of the payload protocol for **one group**, "written by
hand at v0.4's rules with v0.5's as switches", and "stays at v0.5's rules and is not ported further". Time is free:
"Links are FIFO and deliver at any time; a timer fires at any time after it is armed", so every interleaving is a
schedule the checker may pick. The adversary can forge chunks, withhold them, equivocate (a second block committing the
same group) or send an inconsistent code. The instances are tiny: "Three or four nodes, one group of K = 1 or 2 data
chunks out of at most N = 4."

- TLC explored **every** reachable state of the smallest instance, a triangle with one data chunk: "3,283,843 distinct
  states, depth 36; under ten minutes on six workers", with no violation, and eventual completion under weak fairness.
  But the README warns: "**Nobody asks on this instance**": every node completes on the first chunk it gets, so the
  asking, promise and park rules hold there trivially.
- With two data chunks TLC checked "every state within depth 29 (168 M distinct states)" and stopped at its eight-hour
  deadline. No exhaustive check at two data chunks has completed.
- Quint's random simulator ran up to 5,000 traces per configuration (20,000 where a case is rare).
- Runtime monitors check five safety properties on twelve of the toy's cells.

Among the safety properties checked: no honest node is penalised by another honest node (A1). No ask leaves for a chunk
the node holds, or after stop-pull (S1). The window keeps its slots and loses no wake-up (W1, W2). The source's holding
names only chunks it has sent, apart from each peer's first chunk (P4). A forged chunk counts only against its forger.
The model does **not** include heartbeat gossip and pacing, card 17, the offer table's limits, timed lifetimes such as
`PARK_TTL`, several groups at once, or restarts.

**2. Proofs at any size, in Veil.** Veil is a framework for verifying distributed protocols in the Lean proof assistant;
the solver's answers are rebuilt as proofs that Lean's kernel checks. These proofs hold for any number of nodes, groups
and chunks, and for every interleaving. They are proofs about state machines written by hand that model
**v0.8's rules with four later changes**, and "that each model matches the text is checked by inspection". What is
proved (v0.12.0, `formal/veil/`):

- **A1 everywhere.** An honest node is never penalised at any of the four places where the rules penalise a peer: an
  ask for a chunk the peer has claimed, a chunk that fails level 1, a malformed holding, a malformed `IHAVE` bitmap.
  The first case needed the live window introduced in v0.7. The solver also showed which rules are necessary: without
  the writer's filter on queued asks, with `IDONTWANT` handled before `IWANT`, or with frames handled out of order, it
  finds a run in which an honest node is penalised. (These counterexample runs are the solver's own; Lean's kernel
  does not check them.)
- **No stall (Q1).** For one object, when nothing is left to happen, every honest node that the source reaches along
  the mesh holds enough chunks to rebuild it, even as peers join and leave the mesh and connections close. The
  assumptions matter: an honest builder, "one block every node installs", a single object, "no traffic outside the mesh
  (heartbeat gossip and the source's stripes are left out)", "lifetimes that outlast diffusion", and "a sending window
  that lets every queue drain, which is checked on small instances only". Versions of Q1 also hold under equivocation
  and with malicious peers, for honest nodes reached through honest nodes, with relabelled copies excluded.
- **Quiescence (Q3).** With finitely many nodes and fair scheduling, runs go quiet once the environment stops.
- **Agreement.** Level 2 is all or none, and "two honest nodes never deliver different payloads", "under the codec's
  assumptions ... an MDS code and a binding hash among them" (MDS, maximum distance separable: any K chunks determine the rest).

**3. A Lean twin.** Since v0.10.7 the Python code of `seacast-lite.md` is transcribed function by function into
executable Lean, and `check.sh` replays recorded toy runs through it. At v0.12.0 the twin does not cover `seacast.md`'s
own functions; the release candidate v0.13.0-rc.1 extends it to them. The README is exact about its value: "it checks
the copying, not the rules".

**4. Refinement, a first piece.** It relates the twin's asking path at one node and one chunk to one Veil model; "The
piece is not a proof that the twin satisfies the model's properties."

The repository's own summary of the whole stack: "none of them yet proves that `seacast-lite.md`'s code has the
properties proved of the models. Even with a whole refinement, the last link, from the twin to the code, stays replay."
And nothing formal touches the research implementation that produced the numbers, or the main SEACAST protocol beyond
one bounded check of its join messages.

**What the model found.** The formal work earned its place by finding gaps. Checking v0.4 found ten (F1-F10) in
delivery, promise handling and expiry; "Version 0.5 fixes eight of the ten." Table 35.12 lists them with later ones.

Table 35.12 - Gaps found by the formal work, and their status on 27 November 2026

| Gap | What went wrong | Found by | Status |
|---|---|---|---|
| F1 | a push skipped by projection still counted as pushed, so its target was never offered the chunk: "a triangle, a ring or a node with one peer never completes" | TLC (shortest stall 20 steps) | closed in v0.5 |
| F2 | one slow answer parks a node's only provider | model | closed in v0.5 (the last resort) |
| F3, F4, F5, F7, F8, F10 | an answer waiting for its block parks the sender; a retry without expiry check; a peer parked for an ask that never left; a push refused by the deferred store is lost; a promise outlives its connection; a decode after expiry stores the group again | model | closed in v0.5 |
| F6 | equivocation stall: a node that switches from the proposer's other block to the builder's block | model | closed in v0.8 (ties, no second ask) |
| F9 | nothing re-offers a new connection what the old one lost | model | closed in v0.8 (announce at mesh join) |
| F11 | an `IHAVE` over gossipsub's limit was ignored and never offered again; a large uncoded object could stall | the no-stall proof | closed in v0.7 |
| F13 | an ask left queued to a peer whose offers were dropped | checking v0.8 | closed in v0.8 |
| **F12** | relabelled copies: if a proposer signs two blocks whose bids commit the same group, anyone can relabel chunks with the other block's root, and a node behind them can stall | checking v0.8 | **open**; three candidate fixes, none chosen |
| **F14** | an announcer that is never parked (its connection closes first, or it never reads so the ask is never written) holds the last resort off | the proofs' traces | **open** |

"How often these gaps bite in a real network is not measured." The implementation behind Figures 4 and 5 now has
v0.5's fixes; with them "the time stays within the spread between runs, the bytes fall a little".

> **Design decision: an executable specification and a formal model as part of the protocol's delivery**
>
> - **The question.** In what form should a networking protocol be specified, and how should it be checked before
>   clients implement it? A choice of the author from the first release (v0.3, 5 October 2026).
> - **The options.** (a) Prose with message definitions, as gossipsub and most libp2p specifications. (b) Prose plus a
>   reference implementation, as ethp2p and Waggle. (c) Prose with helper functions, as Ethereum's networking
>   specification. (d) Code that is the specification, run by a simulator, plus formal models and proofs.
> - **The choice and the reason.** (d), "in the style of the consensus specs". The toy runs the document, so rules are
>   complete; digests catch unintended change; comparing with the implementation found two implementation bugs; the
>   Quint model found F1-F10, and the work on the proofs found F11 to F14.
> - **If we had chosen differently.** With (a) or (b), F1 (a triangle that never completes) would have been a bug to
>   find in a devnet, and the implementation bugs would have shaped published figures without anyone knowing. (d) has
>   costs that the repository admits: the models are written by hand at older rules (Quint at v0.5, Veil at v0.8 plus
>   four changes), they can drift from the code, and no proof yet reaches the code itself. A Python document of
>   several thousand lines is also hard to review; on 26 November the rules and their reasons were split into separate
>   files for that reason.
> - **Status.** In the specification repository since v0.3 (October 2026); the Quint model frozen at v0.5; Veil proofs
>   at v0.8 plus four later rules; Lean twin since v0.10.7.

## 35.13 SEACAST and EIP-8411

### 35.13.1 What EIP-8411 is, and how far it is from SEACAST

EIP-8411, "Fast Execution Payload Broadcast", was created on 5 September 2026 by Kamil Salakhiev, Csaba Kiraly, Potuz,
Raúl Kripalani and Satyajit Das. It was merged as a Draft on 30 September (commit `41ba25cc`, still the only commit on
the EIPs repository's master branch on 27 November) and became Considered for Inclusion in Hegotá on 29 October 2026.
Chapter 16 (Section 16.7.2) described its content: the topic `execution_payload_chunks`, 64 chunks committed by
`payload_chunks_root` in the bid, a depth-6 proof per chunk, and forwarding of a chunk "immediately, without waiting for
the remaining chunks or for the beacon block".

The SEACAST post states the relation in one sentence: SEACAST is not "EIP-8411 at `41ba25cc`, which specifies a
smaller protocol, close to SEACAST's first tier". Table 35.13 lines them up.

Table 35.13 - EIP-8411 (base text) against SEACAST Lite (v0.12.0)

| | EIP-8411 at `41ba25cc` | SEACAST Lite |
|---|---|---|
| Tiers covered | close to tier 1 (card 1; batch publishing left to the publisher) | tiers 1-4, cards 1-17 |
| Chunk count and size | fixed count 64; size ceil(length / 64), up to 163,840 bytes | fixed size `UNIT` = 16 KiB uncompressed; count follows size |
| Compression | none before chunking (snappy per message) | snappy over the whole body before coding |
| Erasure code | none ("Open questions") | Reed-Solomon, rate 1/2, GF(2⁸) |
| Commitment | SSZ `hash_tree_root` of 64 SHA-256 chunk hashes | its own Merkle tree with domain-separated leaves over N chunks, in a descriptor |
| A chunk is checked against | a bid seen on the bid topic, before the block | only an installed block's bid |
| Message ID | not changed by the EIP (the Altair default) | 56-byte structured ID |
| Holdings bitmaps, asks by index | no | yes |
| Push and pull rules | stock gossipsub | cards 3-5, 8-17 |

Two points in this table deserve a sentence each. The local cards (2-5, 8-9, 11-17) need no change to the EIP: Kiraly
said on the P2P call of 21 October that they can be used "without changes to 8411 ... just by using 8411 as it is"
(machine transcript). The forwarding gate differs on purpose: forwarding on a bid alone is faster, but the card reference
argues that only an installed block shows which bid won, so chunks of a losing bid never validate and "at most one
payload per winning bid crosses the network".

### 35.13.2 The pull request that adds a descriptor and a Reed-Solomon code

EIP-8411 moves through pull requests, all open on 27 November 2026. Pull request #12671 (Daniel Knopik, 17 November)
moves the chunks onto a Waggle topic with `have` and `request` bitmaps and fixed push, announce and request rules;
Chapter 34 owns it. Pull request **#12674**, opened by Kiraly on 19 November 2026 as a draft stacked on #12671, is
"adapted from SEACAST" and has three parts. By 22 November it had six commits: #12671's commit, on which it is stacked,
and five of Kiraly's. By 27 November it had no review and no comment by another person (only the EIP bot's).

**First, a chunking descriptor.** The bid's `payload_chunks_root` is replaced by two fields:

```python
class PayloadChunksDescriptor(Container):
    scheme: ChunkingScheme          # uint8
    chunk_count: uint64
    chunk_size: uint64
    chunks_root: Root

class ExecutionPayloadBid(ProgressiveContainer):
    ...
    envelope_root: Root  # [New in this EIP]
    payload_chunks: PayloadChunksDescriptor  # [New in this EIP]
```

"Consensus checks `envelope_root` against `hash_tree_root(envelope)`. Only networking uses `payload_chunks`, to verify
the chunks as they arrive." Because consensus fixes only the descriptor's fields and their types, a new chunking
scheme can ship by client upgrade, without a fork. The size cost: the descriptor is 1 + 8 + 8 + 32 = 49 bytes, so "the
bid grows by 49 bytes over #12671 (81 over Gloas)", 49 + 32 for `envelope_root`. The constants change too:

Table 35.14 - EIP-8411 constants, base text against pull request #12674

| Constant | `41ba25cc` | #12674 |
|---|---|---|
| chunk count | `TOTAL_EXECUTION_PAYLOAD_CHUNKS` = 64 | up to `MAX_EXECUTION_PAYLOAD_CHUNKS` = 2¹¹ = 2,048 |
| `CHUNK_INCLUSION_PROOF_DEPTH` | 6 | ceillog2(2,048) = 11 |
| `MAX_PAYLOAD_CHUNK_SIZE` | `MAX_PAYLOAD_SIZE` // 64 = 163,840 bytes | 2¹⁸ = 262,144 bytes |
| plain scheme | (the only one) | `CHUNKING_SCHEME_PLAIN` = 0, `PLAIN_CHUNK_SIZE` = 16,384 bytes |
| coded scheme | none | `CHUNKING_SCHEME_RS` = 1, `RS_CHUNK_SIZE` = 16,384 bytes, `RS_MAX_GF8_DATA_CHUNKS` = 128 |

At the 10 MiB `MAX_PAYLOAD_SIZE` the plain scheme gives 10,485,760 / 16,384 = 640 chunks. "Proofs grow from 6 to 11
hashes", from 192 to 352 bytes per chunk.

**Second, a Reed-Solomon scheme.** The builder prefixes the serialised envelope with its length as an 8-byte
little-endian integer, pads with zeros to a multiple of 16,384 bytes, cuts K data chunks and appends K parity chunks in
the Leopard-RS layout. Up to 128 data chunks the field is GF(2⁸) (at most 256 chunks in all); above, GF(2¹⁶). "Receivers
regenerate parity and check the descriptor, so all nodes reach the same verdict", the same level-2 idea as in SEACAST. A
Python reference "reproduces klauspost/reedsolomon v1.12.5 vectors". The pull request also quotes a benchmark of the
Leopard-RS codecs in SEACAST's research implementation (so of SEACAST's compressed chunks, not of the EIP's 16 KiB ones):
"1.8 ms for 64 + 64 chunks of about 11.6 KB over GF(2^8) and 8.6 ms for 256 + 256 chunks of the same size over GF(2^16)" on one AMD EPYC
9254 core. The time includes decoding from half data and half parity, regenerating parity and hashing the tree.

Note the difference from SEACAST: this scheme codes the **uncompressed** envelope. Its own rationale names the problem
("a coded set carries parity for the envelope's uncompressed size"). It proposes coding the compressed envelope "as
SEACAST does", as another scheme or instead of this one, checked either by a canonical compressor or by "checking the
set before the envelope, as SEACAST does". This is left open, and so is the question to the co-authors: "should the bid
carry both commitments?"

**Third, leave scheduling to nodes.** #12671's push, announce, request and serve rules become the *recommended*
schedule. "Announcing a changed `have` and serving a request stay required, with their timing a recommendation".
Reserved bytes in the metadata let "later mechanisms both ends must support need no new version of the topic", "so
that clients can adopt better scheduling gradually". In a comment on #12671 the same day, Kiraly proposed "SEACAST Tier
3 with cards 7 to 11" as that recommended schedule, with preliminary Waggle simulations; Chapter 34 gives them and
their caveats.

> **Design decision: fix the dissemination schedule in the EIP, or leave it to nodes**
>
> - **The question.** Should EIP-8411 specify exactly whom a node pushes to and when it asks, or only the messages and
>   what they mean? Raised in pull request #12674 (19 November 2026).
> - **The options.** (a) The base text: stock gossipsub forwarding, nothing more. (b) #12671: fixed push, announce and
>   request rules on a Waggle topic. (c) #12674: messages and their meanings are required; the schedule is a
>   recommendation; reserved bytes let later mechanisms appear without a new topic version.
> - **The choice and the reason.** Not decided. The argument for (c) is the same as SEACAST Lite's split between
>   normative meanings and local scheduling: "A client may schedule differently without breaking interoperability,
>   provided those meanings hold" (`seacast-lite.md` §0). #12674 says the same in its own words: "a node MAY choose
>   differently". Most of SEACAST's gains come from local cards that a client can adopt one at a time.
> - **If we had chosen differently.** With (b) as a fixed rule, every improvement needs an EIP change and a coordinated
>   upgrade, and a poor schedule is locked in. Kiraly's preliminary Waggle runs found #12671's rules about 1.7 to 1.9
>   times slower than SEACAST's tier 4 at the p99 (985 against 556 ms on 100 all-home nodes; Chapter 34 has the numbers
>   and their limits, among them that #12671's rules ran in Kiraly's own re-implementation). With (c), clients may run different
>   schedules, so a network's behaviour is harder to predict and to simulate, and a selfish or careless schedule is
>   allowed as long as it keeps the meanings.
> - **Status.** Open draft pull request; no review by other authors was found by 2 December 2026. Updated again on
>   3 December, when Kiraly named its schedule Wildcomb and compared it with #12671 (Section 35.13.4; Chapter 34,
>   Section 34.4.7).

### 35.13.3 Other strands, and what runs

Pull request #12535 (October 2026) would place the block access list's (BAL) bytes first in the chunk stream. Kiraly asked to
hold such changes until after the inclusion decision, because his simulations suggest "simply releasing the BAL segments
first, without any further priority enforcement" is enough for now. On the P2P call of 18 November a co-author of the
EIP said that it "is CFI", but that "we will reconsider the scope of the Hegota" and would "know more, in the coming
ACDC calls" (machine transcript; ACDC is the All Core Devs consensus call). The call's machine-made summary shortens
this to "EIP-8411 is CFI for Hegota; scope may be reconsidered pending upcoming ACDC discussions". The scope in question
is that of the fork, not of this EIP alone.

**Running code.** On 25 November 2026 the ethpandaops image builder published devnet images named
`pq-devnet-0-seacast`, built from Kiraly's Prysm branch `seacast-devnet-clean` and Gattaca's Rust client
`pq-silver@seacast-gossip`, which "run SEACAST over gossipsub, not Waggle" and cannot talk to the Waggle builds.
The name is easy to confuse: these images are built from Ethereum consensus clients, not from lean clients, so they
are not the lean devnet pq-devnet-0 of Chapter 29. The sources do not say which test network they are meant for.
Gattaca's pull request #35 of the same day implements "the spec's chunk frame". A Gattaca developer said on the P2P
call of 18 November that he was "trying to produce a Rust seacast library that's kind of production-ready". No result
from these images had been published by 27 November, so SEACAST is not "Devnet" in the book's sense yet.

More code appeared in the following days. Kiraly created **seacast-go** on 27 November 2026, "The core of SEACAST in
Go", under the LGPL-3.0 licence. By 2 December it had releases v0.1.0 to v0.5.0 and separate modules for three
bindings: `bindings/stream` and `bindings/waggle` (each v0.1.0 to v0.2.0) and a gossipsub binding (v0.1.0) in a fork of
go-libp2p-pubsub. Its README says that "this code follows its `seacast.md` at v0.12.0" plus one later rule, that the
Waggle binding is "experimental" because "go-waggle's API limits its recovery from a failed write", and: "This is
research code. Until v1.0.0, any release may change the API." Gattaca's `pq-silver` has a branch `seacast-waggle` (8
commits, 29 November to 1 December), next to `seacast-gossip`. A Rust library named seacast-rs is the base of a pull
request that would put SEACAST back into leansim (Chapter 36, Section 36.8.9). The beacon-chain devnet pq-devnet-0,
launched on 23 November, still runs the `pq` branch on plain gossipsub. No result from the SEACAST images had been
published by 2 December 2026, so the status stays the same.

On the P2P networking call #12 of 2 December (quotes from its machine transcript) the agenda item "SEACAST (Csaba)"
was not reached. Kiraly said at the end, "I do want to present seacast", on a later call. SEACAST was still discussed. Kamil Salakhiev
described his own proof design, WOOF, as a subset: "I think seacast has so many features, actually, I would say Woof
is maybe… we can consider it as a subset of features." Felix of the Geth team said that "seacast is literally just a
collection of techniques", and that "Csaba is working right now on a more minimized spec ... And this optionality
will, at some point, disappear"; Kiraly answered "Yeah, yes." Section 35.14 gives the other reactions.

### 35.13.4 December: proofs, a full slot and a hidden payload

Between 3 and 5 December 2026 Kiraly published four notes on notes.ethereum.org that matter here. None of them is a
release of the specification, and all of them are by SEACAST's author.

**SEACAST for proofs.** "WOOF protocol variants" (3 December) runs SEACAST profiles against Kamil Salakhiev's WOOF
variants in Kamil's own simulator, `leansim`. The profile it recommends, SW-Pull+2, cuts a 200 kB proof into 13 data
and 13 parity chunks of 16 KiB. Nobody pushes; a node keeps one ask open per peer, plus two spare asks. Without
adversaries it was level with WOOF's settings of 3 December (1,185 against 1,238 ms at the 95th percentile, with one
proof per committee), at about 12 % more bytes. With 20 % of the hosts withholding, or 20 % or 40 % lying, it took 34
to 62 % less time. A companion note, "SEACAST for WOOF: the SW-Pull+2 profile", writes the profile as a specification
text. Chapter 34, Section 34.6.7, gives the numbers and their limits: SEACAST's author ran them, and the SW-Pull+2 rows
run in a Go host while WOOF's run in `leansim`'s Rust host. On 4 December WOOF was frozen for the devnets with its own
settings; SW-Pull+2 was not adopted.

**Wildcomb for payloads.** The same day Kiraly gave his schedule for pull request #12674 a name, Wildcomb, and
compared it with #12671 in another simulator, ec-sim, with 1 MiB payloads. Wildcomb's median node was 29 to 39 %
sooner, at 2 to 3 payloads of upload per node against 1.5 to 2. His Go implementation pulling only was 0.3 to 0.6 s
sooner than #12671 with 26 to 43 % fewer bytes. Chapter 34, Section 34.4.7, gives the details.

**A full post-quantum slot.** "Gossipsub and SEACAST over a full post-quantum slot" (5 December) is marked
"**Draft.** The results are preliminary." It runs four slots of the `pq` branch on 1,000 nodes in five bandwidth
tiers, with every kind of message: votes, aggregates, block, payload, columns and payload-timeliness votes. On
SEACAST, "Every kind reached every tier by its deadline, in every slot of every seed". At the 50/25 Mbit/s tier the
block reached 99 % of nodes in 306 ms on SEACAST and in 6,311 ms on gossipsub (medians over slots 2 to 4). The median
node of a home tier received about 17 to 24 MB per slot on SEACAST, against 67 to 158 MB on gossipsub. The simulator,
Wavetank, and the seacast-go branches it runs were not public on 7 December, so nobody else can rerun these numbers yet.
The vote messages were sized for the November signature (2,548 bytes).

**Pre-seeding.** A forum post of 18 November, "Reveal a key, not a payload" (ethresear.ch 26264), proposes that the
builder sends its payload encrypted and erasure-coded before the reveal, and later reveals only a 32-byte key. Its
simulation, in a reply of 23 November, uses SEACAST's executable specification on 500 home nodes. With 6-second slots,
73 to 79 % of nodes held a 1 to 4 MiB payload by the 3 s deadline when it was pre-seeded, against 1.8 to 12 % when it
was sent at the reveal. The idea is now an open pull request, EIPs #12706, "Add EIP: Pre-seeded Encrypted Execution
Payloads" (state read on 7 December). It is a use of SEACAST's mechanisms, not a change to them; Chapter 16 tells the
timing side.

**Still no devnet result.** The devnets planned for 8 December run gossipsub and WOOF on Waggle (Chapter 34,
Section 34.6.8), not SEACAST. No result from the `pq-devnet-0-seacast` images of Section 35.13.3 had been published by
7 December, so SEACAST stays **Proposed**.

## 35.14 What is open

The specification marks its open questions with "**Open:**", and the posts state their limits. Grouped by kind:

**Source privacy.** "SEACAST does not hide the source. Every copy of an object starts at its source. The source's
neighbours can tell which node is the source, as they can in today's whole-message gossip." The early privacy draft of
13 October 2026 found that no change tried in how the source sends hides it, "and we expect none can". What does hide it
is letting the payload enter the network at another node. The draft puts the cost "at a delay of about a tenth of a
second or less over warm connections; the simplest form has one node that knows, and for the most private form, getting
copies in place in time is still open". Striping makes things worse: it "makes spies spread across the network more
successful than against today's gossip". The [P4] rule removes only "one certain sign of which node is the source".
Chapter 24 explains why the location of a validator's node matters.

**Timers and limits.** The fixed 200 ms ask window double-fetches on thin links (the main draft scales it, SEACAST Lite
does not). A promise per peer was permitted as local policy on 13 November 2026 but not made the default, which "would
first call for runs in the research harness at ten seeds". The push budget against payload size: release v0.12.0 says
it "should be keyed on K ... and is not yet fixed"; the unreleased `main` no longer names a key: "This document gives
no degree by size and no key for one. Whether a later version does, and by what key, is not decided." Above 2 MiB at
the default `UNIT` a payload travels uncoded. A stock gossipsub peer would
misread the bitmaps, so a mixed network "needs more than is written here".

**Open rules in the text.** Where the descriptor travels, and whether the compressed bytes must be canonical. What
evidence that a peer holds the block should precede a push ("The push selectors of section 5 do not apply this rule:
they are the measured policy"). Relabelled copies (F12) and the never-parked announcer (F14). A chunk that is never
acknowledged when the source offers at acknowledgement. Whether normal-lane control should bypass the window. The main
draft adds its own list, from colours between 1 and N to a bridge between its bindings and stock gossipsub. And the gap
of two to three times the lower bound is itself open.

**Realism.** No proof checks, no block wait, no decoding, no CPU, two network archetypes, 500 nodes in most runs, and
no faulty nodes in the size sweep. Kiraly himself was candid on the P2P call of 21 October about adversarial testing:
"I run it, I don't know, 10 times, 20 times, and I didn't bump into a failure. But that's very far from knowing that
there's no such attack" (machine transcript). On peer scoring he said that it "already has weaknesses" and was not
"a part that I was focusing on first". On the P2P call of 18 November ProbeLab warned, about simulations in general and
not SEACAST in particular, that "all the simulations are only the positive things".

**Reactions.** No reply by the ethp2p authors to the ECBroadcast comparison, and no reply by the Waggle authors to the
card mapping, had been published by 27 November 2026; for the ethp2p authors this was still so on 2 December. The
scepticism of developers from two consensus clients about EIP-8411 ("we have 0 data so far that shows that payload
propagation will be the bottleneck", Chapter 33, Section 33.10) is about chunking the payload at all, not about
SEACAST.

The P2P call of 2 December (machine transcript) added two kinds of criticism. One is about the shape of the
specification. jxs said that
"seacast has contradictions in it, in the sense that you cannot say that it builds on top of gossip-sub, and also on
top of Waggle", and: "You either want segmentation, or you don't want segmentation." Kamil Salakhiev had said on 27
November: "I opened the seacast spec, it was just too huge." The other is about evidence. In Kamil's simulator an
independent implementation of SEACAST, run on 200 kB proofs with its reference constants and some rules left out,
trailed his own design in every case, and was then removed from the runs on 1 December with no reason given; a pull
request to put it back questions the set-up (Chapter 36, Section 36.8.9). Kiraly's own position on the call was to
evaluate attacks first: "we should really map out ... those tolerance, withholding, similar attacks ... before
deciding, because, we are just making calls too early" (machine transcript). The next day he published such runs in
the same simulator, with withholders and liars (Section 35.13.4); no reply to them by another author was
found by 7 December.

**What SEACAST is not for.** Votes, at least on 21 October. Asked on the P2P call of that day, Kiraly said that
attestation aggregation "is more in-network compute. So that's ... a different regime of networking techniques", with
"many-to-one traffic patterns". His full-slot draft of 5 December nevertheless carries the single votes on SEACAST too
(Section 35.13.4); aggregation itself stays outside it. Chapter 36 treats post-quantum votes on the wire.

## 35.15 What changes in the post-quantum era

**The chunk proofs are already post-quantum.** SEACAST Lite authenticates a chunk with a SHA-256 Merkle proof against a
root in the bid. A quantum computer speeds up a search for hash preimages only quadratically (Grover's algorithm,
Chapter 25), so the proofs keep their purpose. EIP-8411's commitment is also a SHA-256 Merkle root, in both its base
text and pull request #12674.

**The signature above the root is not.** The chain "installed block → bid → descriptor → Merkle proof → chunk" rests on
the signature of the bid (by the builder) and of the block (by the proposer), and both are BLS signatures under Gloas,
which Shor's algorithm breaks. With a post-quantum scheme the bid signature grows: 1,556 bytes for the one-tree
leanXMSS instance that the `pq` branch uses since 7 December 2026 (Chapter 26, Section 26.8). But the design pays it
**once per payload**, not per chunk. For the 1 MiB test payload that is 1,556 / 746,262 = 0.21 % of the compressed
bytes. A signature on every 12 KB chunk would cost 1,556 / 11,661 = 13.3 % per chunk. With the 2,404 bytes of the
November drafts the two figures were 0.3 % and 21 %. This is the "one signature over a Merkle root" design that Chapter
33 (Section 33.13) called the obvious post-quantum choice for coded broadcast; EIP-8411 and SEACAST already have it.

**Larger objects are coming.** The October post lists what else the mechanisms could carry: block access lists,
"consensus blocks with post-quantum (PQ) signatures, payloads carrying SNARK proofs of their transactions'
signatures, block execution proofs, or even individual large transactions". Aggregate signature proofs of about
209-303 KiB (Chapter 27) fall where Table 35.10 already shows a clear gain over gossipsub on the all-home network: at
256 KiB, 0.36 s against 1.17 s, about three times faster. (The relative gain keeps growing with size: about seven times
at 1 MiB and fifteen times at 4 MiB.) The September post argued that segmentation "provides more headroom for
post-quantum signatures and objects". Kiraly's post on the networking side of recursive signature aggregation for
transactions (EIP-8288, ethresear.ch 26263, 18 November 2026) applies the same tools to the execution layer; Chapter 39
covers it.

**A first object type for a post-quantum block.** On 30 November 2026 Kiraly pushed a branch, `pq-block-type` (commit
`aa302e0`, not merged into `main`), with a new Section 1.7, "The post-quantum block's proof". It begins: "*This object
type is a draft for devnets*" of the `pq` branch, where the block body ends with a proof (`AttestationProof`), "a
byte list under a size limit". The block travels as
a header, which is the signed block with an empty proof plus the proof's data root and length, followed by slices of
the proof of `UNIT` bytes, each with a Merkle branch to the data root. A node checks each slice against the header and
forwards it at once. "The proof travels uncoded", says the branch's changelog: "An erasure-coded form needs a coded
root under a signature." A block with an empty proof travels whole on the block topic. "A node opens one group per
slot and proposer", and the header goes once on each link, on the urgent lane, ahead of the first slice. "Recovery
fetches the whole block." "The proposer's push degree is open (§6.3), and 2 is currently recommended in this draft."
The draft lists "Six points are open in this draft", among them the bindings: "On the gossipsub binding a router
forwards a message to every peer alike ... So a header can't go to one link and not to another there". The
aggregate proofs, which travel apart from the block, and the first simulation that ran SEACAST on them, are the
subject of Chapter 36, Section 36.8.9; Kiraly's own runs on proofs of 3 December are in Chapter 34, Section 34.6.7.

**Columns depend on KZG.** SEACAST's column and row object types verify cells with KZG proofs, which rest on pairings and
are not quantum-safe (Chapter 40). The object-type interface separates verification from diffusion, so a hash-based
column type could in principle be plugged in; this is our reading of the interface, and no SEACAST document defines
such a type.

**The channel below is a separate question.** SEACAST runs on libp2p's QUIC or another transport; what a quantum
computer does to their handshakes is Chapter 38's subject.

## 35.16 Back to the opening problem

We started with a builder at home, 50 Mbit/s up, a 1 MiB payload and about 3 s. In Kiraly's harness stock gossipsub
needed 6.3 s and delivered 4.4 copies to every node. Step by step the staircase removed the causes. Chunks forwarded on
arrival removed store-and-forward (1.26 s, but 6.5 copies). Pushing to one more peer and offering the rest, with
disciplined asks, removed most duplicates (0.87 s, 2.0 copies). A rate-1/2 code over the compressed payload meant that
no particular chunk is the last one, which shortened the tail (0.71 s, 2.5 copies). Holdings bitmaps, a window per node, projection and aimed pushes let every
node act on what it knows (0.63 s, 1.7 copies). In a later run with 16 connections per node the measured design took
0.64 s and 1.3 MiB, and at the Lisbon node's 20 Mbit/s uplink 1.07 s: inside the budget, at about three times the
lower bound the links allow.

So the home builder's problem is solved in simulation, for the research implementation of SEACAST Lite. Four new
problems take its place. The numbers leave out proof checks, the wait for the block and decoding, and no independent
group has reproduced them; the one independent implementation that ran (on 200 kB proofs, untuned, in another
author's simulator) trailed that author's design and was then removed (Chapter 36, Section 36.8.9), which is not a
test of the 1 MiB results. Kiraly's own runs of 3 December in that simulator put a SEACAST profile level with WOOF and
ahead under attack (Section 35.13.4), but they are the author's runs, not a reproduction. Every peer on the topic must
speak the new bitmaps, so deployment needs a fork or a negotiated binding. The formal proofs cover models of the rules,
not the code. And the source can still be found by its neighbours. Meanwhile EIP-8411, the part that is a fork
candidate, specifies only tier 1, and pull request #12674 is where the next steps (a descriptor, a code, scheduling left
to nodes) are being proposed.

The mechanisms of this chapter are built for one large object from one source. The post-quantum era also brings the
opposite shape: thousands of small votes from thousands of sources, every slot, which must be collected rather than
broadcast. Chapter 36 shows what the simulations found when hash-based votes were put on today's network. Chapter
37 then puts SEACAST, Waggle with its bindings, ethp2p and gossipsub side by side, for the reader who has to choose.

## Summary

- A home builder with a 50 Mbit/s uplink loses with whole-message gossip because every hop stores before it forwards,
  the source shares its uplink among eight copies, and it answers its own gossip. In Kiraly's harness this costs 6.3 s
  for 1 MiB against a budget of about 3 s.
- Cutting the payload into Merkle-committed chunks that each node forwards on arrival (tier 1) gives most of the latency
  gain, but pushes many duplicates: 1.26 s and 6.5 copies per node.
- Tier 2 pushes each chunk to a budget that shrinks with known holders and announces it to the rest. A node asks one announcer at a time, with a 200 ms window, a 400 ms
  promise and a 30 s park per group. This cuts bytes to 2.0 copies and is faster, at the price of exposure to
  withholders.
- Compressing the payload first and coding it with a rate-1/2 Reed-Solomon code (tier 3) means that no particular chunk
  is the last one a node needs, which shortens the tail (0.87 to 0.71 s) at a cost in bytes; every node checks the code
  by re-encoding, so no per-chunk consistency proof is needed.
- Tier 4 gives each node a bitmap of what each neighbour holds and rules that use it (cancel, rarest first, decode
  claim, projection, aimed pushes), plus one window per node sized to its uplink (69 chunks at 50 Mbit/s). It reaches
  0.63 s and 1.7 copies, and only the bitmap and the ask by index change the wire.
- SEACAST generalises this to object types (payloads, PeerDAS columns, RowDAS rows) by separating interest, duty, push
  and announce relations and rendezvous, with bindings onto a libp2p stream, Waggle, gossipsub and partial messages.
  This general protocol has a written specification in its author's repository (Proposed, in the book's labels) but
  is not measured beyond a column stand-in.
- In one simulator with 16 connections per node, the measured SEACAST beat gossipsub (4.5 s) and an untuned ECBroadcast
  (0.97 s) at 0.64 s with a third of their bytes, and stayed within 2.6-3.2 times a lower bound as uplinks fell to 10
  Mbit/s. The author's caveats (no coding time, untuned ECBroadcast at twice its usual connections, no Shadow run of
  ECBroadcast) limit what the comparison proves.
- SEACAST Lite is an executable specification run by a small simulator, with Quint/TLC checks on three or four nodes,
  Veil proofs at any size of models of v0.8's rules, and gaps F12 and F14 still open. Nothing yet proves that the code
  has the properties proved of the models.
- EIP-8411's base text is close to tier 1 only; pull request #12674 proposes a chunking descriptor, a Reed-Solomon
  scheme over the uncompressed envelope (with compress-first as an open option) and leaving scheduling to nodes.
- As of 2 December 2026 the newest release is still v0.13.0-rc.1, which changes no rule; the unreleased `main` adds
  two rules and no longer says that the push degree should be keyed on K. A branch drafts a first object type for the
  post-quantum block's proof, uncoded. A Go library (seacast-go, research code) has been released.
- Nobody has reproduced the 1 MiB results. One independent implementation ran on 200 kB proofs in leansim, untuned and
  simplified, trailed WOOF, and was removed from those runs on 1 December (Chapter 36, Section 36.8.9). The SEACAST
  item of the P2P call of 2 December was not reached.
- In Kiraly's own runs of 3 December in leansim, the SW-Pull+2 profile was level with WOOF's devnet settings and took
  34 to 62 % less time with withholders or liars; his draft of 5 December carried a full post-quantum slot on SEACAST in
  time at every tier, in a simulator that is not public. WOOF, not SEACAST, was frozen for the devnets of 8 December.

## Check yourself

1. Compute the window W of SEACAST Lite for a node with a 100 Mbit/s uplink. What happens to a node's chunks when its
   configured uplink is twice its real one?
2. A chunk arrives at a node from mesh peer Carol. Two other mesh peers have already claimed it. The node's uplink is
   50 Mbit/s. How many pushes does it make, and what does it do for its other mesh peers?
3. Why does SEACAST Lite claim a chunk only after the Merkle proof checks, when stock gossipsub sends `IDONTWANT` on
   arrival? What attack does this prevent?
4. Tier 2 is faster than tier 1 although it pushes fewer copies and adds round trips. Explain why.
5. Projection: a peer has claimed 50 chunks of a group with K = 64, and you have sent it 6 chunks it has not yet
   confirmed. Do you push the next chunk? Would you answer its ask for that chunk?
6. Why does SEACAST need no per-chunk proof that a parity chunk is consistent with the code, while PeerDAS needs a KZG
   proof per cell?
7. The post says the measured SEACAST is 2.6-3.2 times the lower bound. What does the bound assume that SEACAST does
   not have, and why is the remaining gap not only "the cost of learning holdings"?
8. List three reasons why "SEACAST 0.64 s, ECBroadcast 0.97 s" should not be quoted as a ranking of the two projects.
9. The Quint model's exhaustive check of the triangle with one data chunk found no violation. Which rules does that
   result say nothing about, and why?
10. What does pull request #12674 put into the bid, and which of those fields does consensus check?
11. Kiraly's draft of 5 December carried a full post-quantum slot on SEACAST, and every message arrived in time. Give
    three reasons why this is not yet evidence that a fork should adopt SEACAST.

### Answers

1. 100 Mbit/s = 12,500,000 B/s; × 0.132 s = 1,650,000 B; / 12,000 B = 137.5, so W = 138. A window twice too large
   costs "about a tenth in the tail": more chunks wait in the transport, where cancel, rarest-first and projection
   cannot reach them.
2. With R_NODE = R = 2 (50 Mbit/s is below `FAST_UPLINK`), the holders are Carol plus the two claimers, so the budget is
   max(0, 2 − 3) = 0: no push. It announces the chunk with an `IHAVE` bitmap to the mesh peers that do not hold it,
   and sends its own holding to the mesh and to Carol (the acknowledgement).
3. A holding cannot be taken back. A forged chunk that made a node claim index i would stop its peers from pushing i
   and count it as a holder; forged chunks for more than N − K indices would leave it unable to complete. Claiming
   after level 1 also makes "the claim wins" safe to enforce.
4. On home uplinks bytes are time: tier 1's duplicates queue on scarce uplinks ahead of useful chunks. Removing them
   frees the uplink faster than the extra round trips cost; the measured result was "a third of the bytes off ... and
   no slower" for card 3 alone.
5. 50 + 2 × 6 = 62 < 64, so the push is not skipped by projection. With 7 unconfirmed chunks it would be (50 + 14 = 64).
   An ask is always answered: answers are never projected away.
6. Every node needs K chunks anyway, so every node can decode, re-encode the parity and compare the Merkle root (level
   2); an inconsistent code fails at every node and only the builder is to blame. A PeerDAS sampler sees only a few
   cells and cannot check the code itself.
7. The bound assumes links that carry only the payload at full rate from the first byte and a scheduler that knows at
   every moment what every node holds. Learning holdings is the author's proposed explanation, but he says "How much of
   the gap that explains is still open"; queues, congestion control and the protocol's own timers may also contribute.
8. Any three of these. ECBroadcast was not tuned. It ran at 16 connections, twice its own benchmarks' 8, which hurts
   sessions that span every connection. The simulator charges no time for coding. ECBroadcast was not run under Shadow,
   and a different queue model changed its results the most. The explanation "duplicates in flight" is the author's
   reading. No independent reproduction of these numbers exists; the one independent SEACAST implementation that ran
   did so on 200 kB proofs in another simulator, not on this comparison (Chapter 36, Section 36.8.9).
9. The asking rules (ask, promise, park, retry, last resort): "Nobody asks on this instance", because every node
   completes on its first chunk. They rest on the bounded search at two chunks, on random simulation, and on the Veil
   proofs at any size of models of later rules.
10. A `PayloadChunksDescriptor` (scheme, chunk count, chunk size, chunks root; 49 bytes) and an `envelope_root`.
    Consensus checks `envelope_root` against `hash_tree_root(envelope)`; only networking uses the descriptor, so new
    schemes can ship by client upgrade.
11. The note calls itself a draft with preliminary results that "still need more runs". Its simulator, Wavetank, and
    the seacast-go branches were not public on 7 December, so nobody else can rerun it. The runs were made by
    SEACAST's author, with vote sizes of the November signature. No devnet has run SEACAST, and no EIP carries more
    than tier 1 of it.

## Terms introduced

- **Informed Diffusion** - the first name of Kiraly's protocol, now the name of how SEACAST diffuses: every node learns
  what its peers hold and sends accordingly.
- **SEACAST** - "Segmented, Encoded, Availability-sampled broadCAST": the general protocol of `seacast.md`, with object
  types, interest and duty, and bindings onto several transports.
- **SEACAST Lite** - the payload protocol over gossipsub specified in `seacast-lite.md`; the protocol that was measured
  (through a research implementation) and proved (through models).
- **research harness** - the simulator behind SEACAST's measurements: real Prysm and a go-libp2p-pubsub fork on a
  simulated network with a virtual clock.
- **card** - one numbered mechanism (0 to 17) of the design, measured on its own.
- **tier** - a nested set of cards: tier 1 = cards 1-2, tier 2 adds 3-5, tier 3 adds 6, tier 4 adds 7-17.
- **all-home network** - a simulated network in which every node, the builder included, has 50 Mbit/s up and 100 down.
- **mixed-bandwidth network** - the all-home network with a fifth of the nodes at 1 Gbit/s, run with a home or a
  data-centre builder.
- **chunk** - the unit on the wire: a piece of the (coded) payload with its index and Merkle proof.
- **group** - the N chunks of one payload, named by a group key derived from the descriptor's hash and the slot.
- **descriptor** - `SegmentDescriptor`: version, hash, encoding, count, chunk size, total length and Merkle root,
  committed in the bid.
- **structured message ID** - a 56-byte chunk ID made of the group key, the index and the 20-byte content ID.
- **batch publishing** - the source queues a first copy of every chunk before a second copy of any.
- **push budget** - the most mesh peers a node pushes a chunk to unasked (`R`, `R_NODE`, `R_FAST`), reduced by the peers
  known to hold it.
- **the phase** - the rule that the push budget shrinks with every known holder: push early, announce late.
- **offer** - an `IHAVE` bitmap meaning "I can send you these"; it feeds only the offer table.
- **ask** - an `IWANT` for one chunk; in SEACAST Lite one ask per chunk at a time.
- **promise / park** - an ask opens a promise; if it is not kept within `PROMISE` (400 ms) the peer is parked for that
  group for `PARK_TTL` (30 s), which stops only asks to it.
- **last resort** - asking each parked announcer of a chunk once more after doubling waits, when all are parked.
- **stop-pull** - a node asks for nothing more of a group once it holds K chunks.
- **validation levels** - level 1 checks each chunk against the commitment, level 2 checks the code by re-encoding, level
  3 is the application's checks; only level 1 gates forwarding.
- **holding (HAVE bitmap)** - a node's claim of the chunks it holds, verified, carried in `IDONTWANT`; also the
  acknowledgement that frees window slots.
- **the claim wins** - an ask for a chunk the asker has itself claimed is dropped and counts against the asker.
- **decode claim** - at its K-th chunk a node claims all N chunks at once, before decoding.
- **repair** - a decoded node pushes rebuilt chunks to mesh peers short of K.
- **cancel at dispatch** - dropping a queued chunk at the moment of sending if the peer now claims it.
- **rarest at pop** - sending first the queued chunk that the fewest neighbours hold.
- **projection** - skipping a push to a peer whose holdings plus twice the unconfirmed chunks sent to it reach K.
- **striped publishing** - a fast source spreads first copies over all its connections, two per chunk.
- **window** - the per-node limit of W chunks in flight to all peers together, sized from the uplink × 132 ms, freed
  by holdings.
- **paced gossip** - releasing heartbeat announcements one peer per heartbeat/16 instead of all at once.
- **furthest behind first (safer form)** - pushing to peers drawn at random among those at or below the median count of
  known chunks, with a guard against peers that never report.
- **interest** - in SEACAST, what a node receives: all, derived from its node ID and custody, or declared.
- **duty** - in SEACAST, whether a node forwards (`FORWARD`) or only receives (`NONE`).
- **object type** - SEACAST's interface for what it carries: indices, threshold, verification, decoding, projection.
- **standing request** - in SEACAST, a `WANT` that is answered whenever the chunks arrive; samplers use it, so they need
  no offer and no promise timer.
- **colour** - in SEACAST, a partition of a group's indices (`i % M`); each colour can have its own pushers.
- **binding** - a mapping of SEACAST's messages onto a transport (libp2p stream, Waggle, gossipsub, partial messages,
  native QUIC draft).
- **executable specification** - a specification whose code blocks are the protocol and are run as written by a
  simulator.
- **lower bound** - the fastest time any chunked protocol could reach on given links, with an all-knowing scheduler.
- **ECBroadcast** - the SEACAST sources' name for ethp2p's erasure-coded broadcast (Chapter 33).
- **post-quantum block's proof (object type)** - a draft SEACAST object type (branch `pq-block-type`, 30 November
  2026) that sends a post-quantum block as a signed header and uncoded slices of its proof.
- **seacast-go** - Kiraly's Go library of SEACAST's core, with stream, Waggle and gossipsub bindings; research code,
  first released on 27 November 2026.
- **SW-Pull+2** - a SEACAST profile for WOOF's proofs (3 December 2026): 13 data and 13 parity chunks, no pushes, one
  ask per peer and proof, and two spare asks.
- **Wildcomb** - Kiraly's name, from 3 December 2026, for his schedule of EIP-8411 pull request #12674.
- **Wavetank** - Kiraly's simulator for the full post-quantum slot (5 December 2026), built on simnet and simlibp2p;
  not public on 7 December.
- **pre-seeding** - sending a payload encrypted and erasure-coded before its reveal, so that only a short key has to
  travel at the reveal (ethresear.ch 26264; EIPs pull request #12706).

## Sources and further reading

Primary sources (specifications, data, EIPs):

- SEACAST specification repository (Csaba Kiraly), https://github.com/cskiraly/seacast-spec - `seacast-lite.md`,
  `seacast.md`, `seacast-bindings.md`, `seacast-decisions.md`, `formal/`, `toy/`; read release v0.12.0 for constants,
  the CHANGELOG for what each version changed. Release v0.12.0: https://github.com/cskiraly/seacast-spec/tree/v0.12.0
- The CHANGELOG on `main` at commit `cda2a27` (30 November 2026), section "After v0.13.0-rc.1 — not yet released",
  https://github.com/cskiraly/seacast-spec/blob/cda2a27/CHANGELOG.md - the unreleased rule changes and the new text on
  the push degree (commit `3ec1ecd`, 26 November).
- Branch `pq-block-type` at commit `aa302e0` (30 November 2026),
  https://github.com/cskiraly/seacast-spec/tree/pq-block-type - Section 1.7, "The post-quantum block's proof".
- seacast-go, https://github.com/cskiraly/seacast-go - the Go library (README read at commit `9ba782c6`); copy in
  `sources/raw/broadcast-choice/seacast-go-README-9ba782c6.md`.
- kamilsa/leansim, proof propagation report,
  https://github.com/kamilsa/leansim/blob/8c91059d/leansim-html/reports/proof-propagation-report.html, and pull request
  #3, https://github.com/kamilsa/leansim/pull/3 - the independent SEACAST run on proofs and its removal; Chapter 36,
  Section 36.8.9 tells it.
- P2P networking call #12 (2 December 2026), https://github.com/ethereum/pm/issues/2326 - transcript and chat in
  forkcast, https://github.com/ethereum/forkcast/tree/12987333/public/artifacts/p2p/2026-12-02_012
- Kiraly, "WOOF protocol variants: performance and adversarial evaluation" (3 December 2026),
  https://notes.ethereum.org/@cskiraly/woof-protocol-variants, and "SEACAST for WOOF: the SW-Pull+2 profile",
  https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2 - SEACAST on proofs, with withholders and liars.
- Kiraly, "Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle" (3 December 2026),
  https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb
- Kiraly, "Gossipsub and SEACAST over a full post-quantum slot" (draft, 5 December 2026),
  https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast
- Kiraly, "Reveal a key, not a payload" (18 November 2026), https://ethresear.ch/t/26264, and EIPs pull request
  #12706, "Add EIP: Pre-seeded Encrypted Execution Payloads" (open on 7 December 2026) - pre-seeded encrypted
  payloads.
- Measurement data and scripts, https://github.com/cskiraly/eth-networking-studies/tree/main/seacast - tags
  `seacast-u1`, `seacast-u2`, `seacast-u3`; every number of Sections 35.10-35.11.
- EIP-8411 at `41ba25cc`,
  https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md - the base text
  (Chapter 16).
- EIPs pull request #12674, https://github.com/ethereum/EIPs/pull/12674 - chunking descriptor, envelope root,
  Reed-Solomon scheme, scheduling left to nodes.
- Waggle, libp2p/specs pull request #732, https://github.com/libp2p/specs/pull/732 - the transport of SEACAST's Waggle
  binding (Chapter 34).
- Batch publishing in go-libp2p-pubsub, https://github.com/libp2p/go-libp2p-pubsub/pull/607
- Quint, https://quint-lang.org/ and Veil, https://github.com/verse-lab/veil - the tools of the formal model.

Posts and notes, in order:

- "Wen fast payload broadcast? Segment, code, push, pull, and everything in between" (September 2026),
  https://ethresear.ch/t/wen-fast-payload-broadcast-segment-code-push-pull-and-everything-in-between/25913 - the
  design space.
- "EIP-8411: what segmented payload diffusion is made of" (17 September 2026),
  https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025 - tiers 1-3, variants A/B/C, chunk
  size, withholding, network size.
- "EIP-8411 payload segmentation under the Shadow simulator" (23 September 2026),
  https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070 - the cross-check.
- "Informed Diffusion: making home builders publish fast" (13 October 2026),
  https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151 - tier 4 and Table 1.
- Card reference, https://notes.ethereum.org/@cskiraly/segmented-stack-cards - each card's rule, cost, lineage, and the
  one-card-removed table.
- "Informed Diffusion, measured", https://notes.ethereum.org/@cskiraly/informed-diffusion-measured - stress results and
  what did not work.
- "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model" (21 October 2026,
  replies 29 October and 26 November),
  https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167
- Living version of the SEACAST post (version 3, 26 November 2026), https://notes.ethereum.org/@cskiraly/seacast -
  current numbers, Shadow, scale, size tuning, caveats.
- "Hiding the source of a segmented payload" (early draft, 13 October 2026),
  https://notes.ethereum.org/@cskiraly/segmented-source-privacy
- FullDAS (2024), https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529 - the
  origin of structured IDs, holding bitmaps and sampled diffusion.
- PPPT (2025), https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118 -
  the push-pull phase of cards 3 and 4.
- Batch publishing for DAS (2025), https://ethresear.ch/t/improving-das-performance-with-gossipsub-batch-publishing/21713
- EIP-8411 discussion, https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613

Lineage (cited by the SEACAST post; not opened for this chapter):

- Plumtree (Leitão, Pereira, Rodrigues, SRDS 2007), https://asc.di.fct.unl.pt/~jleitao/pdf/srds07-leitao.pdf
- BitTorrent (Cohen, 2003), https://bittorrent.org/bittorrentecon.pdf
- Digital fountain (Byers et al., SIGCOMM 1998), https://www.cs.bu.edu/fac/byers/pubs/digfoun.pdf





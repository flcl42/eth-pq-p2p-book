# Chapter 32. ethp2p I: a network stack built for Ethereum

> **In one paragraph.** The consensus layer moves every block, vote and blob through libp2p and gossipsub, a
> general-purpose stack designed for workloads that nobody knew in advance. Ethereum's workload is known: objects of
> predictable size, on a fixed schedule, with hard deadlines. ethp2p is a new stack, written by the Ethereum
> Foundation's P2P team, that is built around that workload. This chapter explains what its authors think is wrong
> with libp2p and gossipsub, how ethp2p is layered, and how its lower half works byte by byte: QUIC, identity, stream
> headers, the control protocol and the rules for closing. It separates sharply what is code, what is specification,
> and what is still a plan. Chapter 33 then explains the erasure-coded broadcast that runs on top.

**You need:** Chapter 6 (Transports and secure channels), Chapter 9 (RLPx), Chapter 17 (libp2p as Ethereum uses it),
Chapters 19 and 20 (Gossipsub I and II). Chapter 30 (Lean networking) helps for Section 32.12.
**You will meet again:** Chapter 33 (ethp2p II: erasure-coded broadcast), Chapters 34 and 35 (Waggle and SEACAST,
the other candidates), Chapter 37 (Choosing the broadcast layer: all candidates side by side), Chapter 38 (Secure
channels and node identity after elliptic curves), Chapter 41 (Migration), Chapter 43 (Open problems).

## 32.1 A large object, four hops away

Follow one object through the consensus-layer network of today. At slot N, Alice publishes an execution payload of
2 MiB. (This is the size that ethp2p's main benchmarks use. Payloads of this size are not typical today, but every
plan to raise the gas limit makes them more likely.) Bob sits four hops away from Alice. Every node on the path has a
link of 50 Mbit/s, and every hop adds a one-way latency of 75 ms, the middle of the range of our reference network.

Gossipsub, the publish-subscribe protocol of the consensus layer (Chapter 19), is a **store-and-forward** protocol: a
node receives the whole message, validates it, and only then forwards it. One full transfer of the payload takes:

```text
2 MiB = 2,097,152 bytes × 8 = 16,777,216 bits
16,777,216 bits / 50,000,000 bit/s = 0.336 s
```

Each hop must wait for the full transfer before it can start the next one. In the best case, each relay sends the
payload to the next hop first:

```text
4 hops × (0.336 s transfer + 0.075 s latency) = 1.64 s     (validation time not counted)
```

But a gossipsub relay does not serve one peer. It forwards to every peer in its mesh, about 7 of them (mesh degree 8,
minus the peer that sent the message). If it pushes the 7 copies in parallel, they share its upload link, and each copy
takes 7 × 0.336 = 2.35 s. Four such hops take 4 × (2.35 + 0.075) = 9.7 s. The real value lies somewhere between
1.6 s and 9.7 s, and it depends on details that no specification fixes: the order in which a client writes its
queues, and how many of its peers already have the message.

Now cut the payload into 128 pieces of 16 KiB and let every relay forward each piece as soon as it arrives. One piece
takes 16,384 × 8 / 50,000,000 = 2.6 ms to transfer. The pieces flow through the path like water through a pipe:

```text
4 hops × (0.075 s + 0.0026 s) + 0.336 s = 0.65 s
```

The transfer time of the whole object is paid once, not once per hop. This simple model ignores many things (loss,
congestion, the cost of checking each piece), but it shows the first complaint against store-and-forward: latency
grows with message size times the number of hops.

The second complaint is duplicates. In a mesh of degree k, each node receives a message once over the link that
delivers it first, and the other links carry copies it does not need. ProbeLab's first model predicted (k − 2) / 2 = 3
duplicates per message for k = 8. Their measurement on the Holesky test network in 2024 found the expected 3 duplicates
for 54 % of blocks, with a tail of up to 34-40 copies (ethresear.ch post 19921). Later replies in the same thread
disputed the model: one measurement found a median of 7 duplicates for blocks, and a corrected count gives k − 2 = 6
duplicates received per node. For a 2 MiB payload, 3 to 6 duplicates are 6-12 MiB of wasted download per node. Gossipsub v1.2 added the `IDONTWANT` message to suppress them, but a client team
measured no bandwidth gain on its nodes in December 2024: by the time the `IDONTWANT` arrives, the copies are already
on the wire (Chapter 20).

The third complaint concerns the opposite end of the size scale. An attestation is small: about 190 bytes after
compression. Its gossipsub topic name, for example `/eth2/<8 hex digits>/beacon_attestation_12/ssz_snappy`, is 47
bytes and travels with every message. 47 / 190 ≈ 25 %, which is the figure the ethp2p author gave at a workshop in
Cambridge in October 2025; the ethp2p specification says 27 %. The overhead pays for nothing that Ethereum needs,
because every node knows in advance which topics exist.

None of these problems is new; Chapters 19, 20 and 23 have met all three. What is new is the answer. Most of the
community's effort went into improving gossipsub: `IDONTWANT`, partial messages, batch publishing. ethp2p takes the
other road. It asks what a network stack would look like if it were designed for Ethereum's workload from the first
line, and it builds one. Two other candidates appeared in 2026 and keep libp2p's connections. Waggle is a draft
libp2p pubsub protocol for objects made of pieces, which runs beside gossipsub (Chapter 34). SEACAST is a
dissemination schedule for large objects with bindings onto gossipsub, Waggle and a libp2p stream of its own
(Chapter 35). ethp2p's repositories do not mention Waggle (code search, 27 November 2026).

## 32.2 The critique, point by point

ethp2p lives in the GitHub repository `ethp2p/ethp2p`. It is written in Go, led by Raúl Kripalani of the Ethereum
Foundation's P2P team, and was published on 29 March 2026. Its specifications and its issue tracker state the
critique of libp2p and gossipsub in the authors' own words. We collect it here, because each point maps to a design
choice later in the chapter.

1. **Store-and-forward is slow for large objects.** "Each node must receive and validate the full payload before
   forwarding it, which increases latency with message size, underuses available network capacity, wastes bandwidth
   due to the amplification factor necessary to retain security, and requires bookkeeping to contain that
   amplification" (`specs/002-ec-broadcast.md`). Section 32.1 did the arithmetic.
2. **Duplicates cannot be cancelled.** `IHAVE`, `IWANT` and `IDONTWANT` help only if they reach a peer before that
   peer's queued push starts. "Once a network write has started, gossipsub today has no cancellation semantics. Adding
   them would be a breaking change" (draft `005-integration-v2.md`). The pull path (`IHAVE` then `IWANT`) costs 1.5
   round trips, so Ethereum treats it as a way to recover from faults, not as the main path.
3. **One treatment for every message.** "Gossipsub, by contrast, treats every message identically: content-addressed
   dedup, IHAVE/IWANT chatter, shared streams across topics. This is a reasonable default for unknown workloads. But
   Ethereum objects tend to be bursty, time-sensitive, within specific size ranges, and often predictable (e.g. nodes
   know which attestations to expect in each committee)" (`specs/001-ethp2p.md`).
4. **Control overhead for small messages.** Topic names cost about a quarter of an attestation (Section 32.1). A draft
   on attestations adds that `IHAVE` and `IWANT` go to 25 % of the connected peers at 20 bytes per message ID, and
   that "in some measurements the receive bandwidth for IHAVE and IWANT is almost as much as the bandwidth used to
   transmit the actual messages themselves".
5. **Traffic leaks from one slot into the next.** Gossipsub has no notion of a slot, so messages of slot N − 1 can
   still occupy links in slot N. ethp2p's broadcast layer closes the state of each object explicitly to prevent this
   leak, which `specs/002` calls "a known problem with gossipsub today".
6. **A round trip per stream.** libp2p negotiates the protocol of every new stream with multistream-select. That costs
   one round trip per stream, which "compounds at thousands of streams per slot" (`specs/001`).
7. **Modularity has a price.** libp2p is built from exchangeable modules. Issue #19 of the repository (19 August 2026)
   wants to trade that machinery for "a simple and minimal-surface networking stack that (a) restores control to the
   application, (b) reduces the attack surface (removing 3rd party dependencies we don't need), (c) eliminates
   painpoints and failure modes, (d) kills indirection". It notes that Prysm already built its own peer management
   and limits beside go-libp2p, so "in large part, control already lies within the application". On the P2P call of
   9 September 2026, the author added an example: QUIC datagrams exist, but libp2p does not expose them, and exposing a
   feature that only Ethereum needs means changing every libp2p implementation.
8. **The two layers fight over one link.** "The EL and CL share the bandwidth envelope defined in EIP-7870, yet today
   they do not coordinate ... Neither knows what the other is doing, and neither yields" (`specs/001`). EIP-7870 is the
   document that recommends hardware and bandwidth for node operators, and the whole ethp2p design is "constrained by"
   it.
9. **Attestations reveal validators.** "Attestations are the strongest deanonymization vector in Ethereum: recurring,
   deterministic, correlatable. A passive observer monitoring outbound attestation timing over a few epochs can link IP
   addresses to validator identities" (`specs/001`). Chapter 24 discusses this attack.

Points 1-6 are about bytes and round trips; they can be measured. Points 7-9 are about structure: who controls the
connection, who sees the whole slot. The structural points explain why the authors did not stop at a new gossip
protocol.

The other side has strong arguments too, and the reader should hold them next to the list. libp2p has about eight
implementations of varying maturity, in Go, Rust, Nim, JavaScript, Java, Zig, C# and Python, and every consensus
client runs one of them. Its gossipsub has years of attack analysis and a scoring system (Chapter 20) that ethp2p does not have at all.
Many of the problems above are being repaired inside gossipsub: partial messages already carry data-availability
cells (Chapter 23), and several proposals on the 2026 P2P calls add chunking and coding to gossipsub itself (Chapter
33). And a new stack starts with one implementation, which is the opposite of client diversity, the third of the
book's four constraints.

> **Design decision: a purpose-built stack instead of evolving libp2p**
>
> - **The question.** Ethereum's consensus layer has run on libp2p since its genesis in December 2020. When its
>   limits became visible (duplicates, latency of large objects, control overhead), should Ethereum repair libp2p and
>   gossipsub, or build a stack of its own? The question was posed openly in 2025 and 2026.
> - **The options.** (a) Evolve gossipsub inside libp2p: `IDONTWANT` (v1.2), partial messages, batch publishing,
>   chunked or coded variants of gossipsub. (b) A minimal stack that stays wire-compatible with libp2p ("minp2p",
>   issue #19), so that gossipsub keeps working on it. (c) A stack designed for Ethereum ("EP2P" in the Cambridge
>   talk of October 2025), which can share a connection with libp2p during a transition.
> - **The choice and the reason.** The ethp2p authors chose (c), and passed through (b) on the way (Section 32.5).
>   Their argument: the workload is known, so the stack can use what it knows. Slots, duties, sizes and committees
>   are predictable, and a stack that sees them can schedule traffic, size its codes and drop dead objects. The
>   README states it as "vertical integration" and "mechanical sympathy": "There is no plug'n'play modularity: each
>   layer's design deliberately compounds with the next."
> - **If we had chosen differently.** With (a), every client keeps its library and its tested scoring, and changes
>   arrive one extension at a time; the November 2026 strawmap still lists gossipsub-based work such as fast payload
>   broadcast (EIP-8411) before any ethp2p step. But some limits stay: no cancellation of a write in progress, one
>   negotiation per stream, no datagrams, no slot awareness. With (b), compatibility would be easy, but most of
>   libp2p's design would remain and the gain would be small. Option (c) pays the highest price: a second stack to
>   specify, implement in every client language, audit and attack-test. Today it has one implementation of its
>   current wire format.
> - **Status.** Proposed. ethp2p is a published design with a reference implementation; no Ethereum specification,
>   EIP or fork includes it (November 2026). Waggle and SEACAST (Chapters 34 and 35) are Proposed as well; open
>   drafts of EIP-8411 and EIP-8334 bind onto Waggle, and one pull request adapts parts of SEACAST into EIP-8411.

## 32.3 The design in five layers

The architecture document, `specs/001-ethp2p.md`, defines five layers. Each layer has "a single responsibility, clear
interfaces, and the ability to degrade independently". Unlike libp2p, the layers are not meant to be exchanged: "The
layers share context (slot timing, duties, peer quality) to enable cross-layer optimization; isolation is for failure
containment, not information hiding."

```mermaid
flowchart TD
    CC(["consensus client<br/>(and validator)"])
    subgraph CP["CONTROL PLANE"]
        direction LR
        cp1["duty scheduler"] ~~~ cp2["slot-phase<br/>traffic shaping"]
        cp2 ~~~ cp3["EL/CL bandwidth<br/>conductor"] ~~~ cp4["circuit breakers"]
    end
    subgraph BC["BROADCAST"]
        direction LR
        bc1["erasure-coded<br/>broadcast engine"] ~~~ bc2["strategies"]
        bc2 ~~~ bc3["one protocol<br/>per object type"]
    end
    subgraph PR["PRIVACY"]
        direction LR
        pr1["2-hop mixnet"] ~~~ pr2["rate-limiting<br/>nullifiers"] ~~~ pr3["decoy traffic"]
    end
    subgraph PE["PEERING"]
        direction LR
        pe1["discv5 full<br/>network view"] ~~~ pe2["duty-aware<br/>peer tables"]
        pe2 ~~~ pe3["RTT scoring"] ~~~ pe4["connection<br/>warming"]
    end
    subgraph TR["TRANSPORT"]
        direction LR
        tr1["QUIC, TLS 1.3"] ~~~ tr3["congestion<br/>control"] ~~~ tr4["streams"]
        tr4 ~~~ tr5["datagrams"] ~~~ tr6["TCP fallback"]
    end
    CC --- CP --- BC --- PR --- PE --- TR
```

The picture shows the five layers from the top, under the consensus client that uses them. Each frame is one
layer, and the boxes inside it are the parts that the design document gives that layer.

This picture is the plan. The code is much smaller. Table 32.1 sets each layer's status as the README gives it next to
what the reference implementation contains at commit `63111f76` of 19 October 2026, the head of the main branch on
18 November 2026.

Table 32.1 - The five layers of ethp2p: the plan, the README's own label, and the code

| Layer | Contents in the design | README label | In the Go code (November 2026) |
|---|---|---|---|
| Transport | QUIC, TLS 1.3 with Encrypted Client Hello, BBRv3 or Prague/L4S congestion control, stream priorities, multipath QUIC, datagrams, TCP fallback | Designing | QUIC v1 and TLS 1.3, shared with libp2p. No ECH, no 0-RTT, no priorities, no choice of congestion control, no multipath, no fallback. Datagrams negotiated, not used |
| Peering | discv5 view of the whole network, duty-aware peer tables, RTT scoring, supernodes, 0-RTT resumption | Designing | Nothing. The stack "decides nothing about whom to dial" |
| Broadcast | erasure-coded engine, pluggable coding strategies, one protocol per object type | Implemented | Engine and Reed-Solomon strategy. RLNC only in a private repository, for benchmarks. No per-object protocols |
| Privacy | 2-hop mixnet over MASQUE, rate-limiting nullifiers, decoy traffic | Research | Nothing |
| Control | slot-phase traffic shaping, duty scheduler, EL/CL coordination | Designing | Nothing |

Between the transport and the broadcast layer, the code contains two pieces that the five-layer picture does not show:
a **stream layer** (headers that name the protocol of each stream, and typed frames) and a **control protocol** (the
`HELLO` and `GOAWAY` messages that open and close a connection). The newest specification tree, written on the
unmerged branch `raulk/site` on 21 October 2026, draws the stack as it exists, from the top layer down:

| Layer | Contents | Specification file |
|---|---|---|
| broadcast | channels, sessions, chunks | `03-broadcast` |
| control protocol | `HELLO`, `GOAWAY` | `05-control/01-control` |
| streams | stream headers, protocols, frames | `01-transport/02-streams` |
| QUIC and TLS | streams, credit, identity | `01-transport/01-quic-and-tls` |
| UDP socket | shared with libp2p | `01-transport/04-libp2p-compat` |

> **Common mistake.** The "control protocol" (`HELLO`, `GOAWAY`) and the "control plane" (the fifth layer) are two
> different things. The control protocol exists in code and manages one connection. The control plane, which would
> schedule traffic by slot phase and share bandwidth between the execution and consensus clients, exists only as a
> design text.

The same overview states five principles. They are a good summary of the rest of this chapter:

- **QUIC-native.** The design uses QUIC's streams, credit and connection close directly and "does not abstract over
  transports".
- **No per-stream negotiation.** A peer announces its protocols once; each stream carries one number.
- **Object-specific broadcast.** The broadcast protocol owns the propagation of large objects; the coding scheme is a
  pluggable strategy.
- **Explicit outcomes.** "Every reset and close carries a code in a defined namespace, so a peer can tell
  'unsupported', 'refused', 'timed out' and 'done' apart."
- **Failure stays contained.** An ethp2p failure on a connection does not disconnect libp2p traffic on it, and one
  protocol's failure does not end a peer's other protocols.

A note on sources before we go down the stack. There are three layers of text, and they do not always agree:

1. The **merged specifications** on the main branch: `001-ethp2p.md` (architecture), `002` (broadcast framework),
   `003` (Reed-Solomon), `004` (RLNC). They were written in March 2026. `002` describes an older wire format.
2. The **code** on the main branch (19 October 2026), which is the ground truth for behaviour.
3. The **branch specifications** of 21 October 2026 (`raulk/site`), which describe the code precisely, with one
   exception: they describe the unmerged branch `raulk/single-protocol` where it differs from main.

This chapter describes the code on main and points out each disagreement where it matters.

## 32.4 The transport: QUIC and nothing else

### 32.4.1 Why QUIC carries the design

Section 32.1 showed that a large object should travel as many small pieces, each forwarded as soon as it arrives.
That needs a transport in which many independent transfers run side by side without blocking each other. TCP cannot
do this alone: it delivers one ordered byte stream, so one lost packet stops every message behind it (head-of-line
blocking, Chapter 6). libp2p adds a multiplexer (yamux or mplex) on top of TCP, but the multiplexed streams still share
TCP's single ordered stream underneath.

**QUIC** (RFC 9000) is a transport protocol over UDP with built-in encryption (TLS 1.3) and native streams. Chapter 6
explains it; four of its properties carry ethp2p's design:

- **Independent streams.** A lost packet delays only the streams whose bytes it carried.
- **Unidirectional streams.** A stream can be one-way. It needs no answer, and two peers can open one at the same time
  without a rule to decide who goes first.
- **Stream credit.** A receiver tells the sender how many streams it may open (`MAX_STREAMS`) and how many bytes it
  may send on each stream and on the whole connection (the receive windows). We call the stream allowance **stream
  credit**. It is the only back-pressure mechanism ethp2p uses (Section 32.8.4).
- **Resets with codes.** Either side can abort one stream with `RESET_STREAM` or ask the other to stop with
  `STOP_SENDING`, each carrying an application error code, without touching other streams.

ethp2p uses one QUIC stream per chunk of a broadcast object, so a receiver that already has the chunk can reset that
one stream after reading its header and before the data arrives. The broadcast specification describes the pattern
as one that "mimics HTTP/3", and adds: "Ephemeral streams are cheap in QUIC."

### 32.4.2 The parameters

The branch specification `01-transport/01-quic-and-tls.md` and the code (`transport/config.go`) fix the values in
Table 32.2. There are two profiles: `Interop`, for real networks, and `Shadow`, for the Shadow network simulator with
1,000 and more nodes.

Table 32.2 - QUIC and TLS parameters of the ethp2p reference implementation (October 2026)

| Parameter | `Interop` | `Shadow` |
|---|---|---|
| QUIC version | 1 only | 1 only |
| TLS | 1.3 only; no session tickets, resumption or 0-RTT | same |
| Application protocol names offered (ALPN) | `ethp2p_0`, then `libp2p` | same |
| Datagrams (RFC 9221), partial-delivery reset | advertised, not used | same |
| Incoming streams, bidirectional / unidirectional | 256 / 256 | 16,384 / 16,384 |
| Maximum receive window per stream | 10 MiB | 6 MiB |
| Maximum receive window per connection | 15 MiB | 15 MiB |
| Initial windows | 512 KiB, tuned upward automatically | same |
| Keep-alive period | 15 s | none |
| Idle timeout | 30 s | 365 days |
| Path MTU discovery | on | off (Shadow cannot set the don't-fragment bit) |
| `HANDSHAKE_IDLE_TIMEOUT` | 5 s | 5 s |

Three entries need explanation.

**QUIC version 1 only.** QUIC can negotiate versions, but libp2p's QUIC transport rejects every version except 1.
Section 32.5 shows that ethp2p shares its connections with libp2p, so a connection must be one that libp2p accepts.

**No 0-RTT, no resumption.** TLS 1.3 can resume an earlier session and send data in the first packet (0-RTT). The
design text of `001` wants exactly this: during the quiet part of a slot, a node would "warm up connections to peers
and suspend them, so they can be resumed later via 0-RTT if needed". The code forbids it, "so every connection runs
the full certificate check". This is one of the clearest gaps between design and code.

**256 unidirectional streams.** Stock libp2p allows 256 bidirectional and only 5 unidirectional streams, because it
never opens unidirectional ones. ethp2p opens unidirectional streams for everything. The specification records the
test that set the value: "at the libp2p limit eight parallel broadcasts delivered nothing, and with the limit raised
to 256 they completed in 0.31 seconds."

> **Example.** How much can one peer make your node buffer? Under `Interop`, a peer can open 256 streams of each
> type, and each stream can hold up to 10 MiB, but the whole connection is capped at 15 MiB. So the bound is 15 MiB
> per peer. With 100 peers, the theoretical worst case is 1,500 MiB of receive buffers. In practice, windows start at
> 512 KiB and grow only when data flows, so an idle peer costs little.

### 32.4.3 Back-pressure through credit

What should a node do when a peer sends faster than the node can process? gossipsub implementations keep queues and
drop messages when a queue is full; the behaviour differs from client to client. ethp2p uses QUIC's own mechanism and
nothing else. A stream returns its credit to the opener only when it has finished at both ends. A stream that waits
unread keeps its credit. So "a caller that stops pulling applies backpressure to the peer instead of growing memory,
and the transport never resets a stream for lack of queue space" (`transport/doc.go`).

One detail shows how carefully the rule is applied. A reset returns credit at once. If a node that wants to close a
connection first reset all the unread streams, it would hand the peer new credit to open more. So the specification
requires the opposite order: close the connection first, then reset.

A **stateless reset** is a QUIC packet that tells a peer "I no longer have this connection". It must carry a token
that only the real endpoint can compute. ethp2p derives the token key from the node's identity key: HKDF-SHA256 over
the private key bytes, no salt, info string `ethp2p stateless reset`, 32 bytes of output. So a node that restarts can
still compute the tokens of its old connections, and it ends them within one round trip. Section 32.8.3 shows why
this matters.

> **Design decision: QUIC only, with no transport abstraction**
>
> - **The question.** Should ethp2p, like libp2p, hide its transport behind an interface, so that TCP, QUIC,
>   WebSocket and WebRTC can be exchanged? Or should it build directly on one transport?
> - **The options.** (a) A libp2p-style abstraction over several transports. (b) QUIC only, with a degraded TCP
>   fallback for networks that block UDP (TCP with QMux, an IETF draft that carries QUIC-style streams over TCP).
>   (c) QUIC only, nothing else.
> - **The choice and the reason.** The design chose (b); the code implements (c) so far. A comment in `001` states the
>   argument: "we do not abstract over transports in the libp2p sense... the transport layer knows about deadlines,
>   priorities, and slot phases because the transport layer is QUIC". The design treats stream priorities, pacing and
>   flow-control signals, datagrams and multipath as "load-bearing", and an abstraction would hide them.
> - **If we had chosen differently.** With (a), ethp2p would run wherever libp2p runs, including on networks that
>   block UDP. But the broadcast layer could rely only on what every transport offers: no cheap unidirectional streams,
>   no per-stream reset before the data arrives, no datagrams. Note that `002` still says the broadcast framework
>   "should work over any multiplexed transport that provides ordered byte streams, unidirectional stream creation,
>   stream reset with application error codes, and independent per-stream flow control"; that is QUIC's feature list
>   in other words. With (c) as it stands, a node behind a firewall that blocks UDP cannot use ethp2p at all. On the
>   consensus layer this is a smaller risk than it was: since consensus-specs PR #5330 (merged 6 July 2026), QUIC is
>   the mandatory, primary libp2p transport, and TCP is a fallback that clients SHOULD keep.
> - **Status.** QUIC v1 transport: implemented in the reference code. TCP/QMux fallback, ECH, BBRv3, priorities,
>   multipath, 0-RTT: Proposed (design text only).

## 32.5 One connection, two stacks

### 32.5.1 The problem of transition

No network replaces its stack in one day. For years, most peers of an ethp2p node would speak only libp2p, and even
two ethp2p nodes would still need libp2p for everything ethp2p does not offer: request/response, sync, gossipsub
topics. The obvious solution is two networks: one libp2p connection and one ethp2p connection per peer, on two ports.
This is what the two lean clients did in their experiments (Section 32.12): ethp2p on the libp2p QUIC port plus one.

Two connections per peer cost two handshakes, two congestion controllers that compete for the same link without
knowing of each other, and two NAT mappings that both must stay alive. They also need a second port in every node
record. ethp2p therefore takes a different road: it shares **one UDP socket and one QUIC connection** with libp2p.

### 32.5.2 Views, application protocol names and the first byte

The TLS handshake inside QUIC negotiates an **application protocol name** through ALPN (Application-Layer Protocol
Negotiation): the dialer offers a list, the listener picks one. libp2p uses the name `libp2p`. ethp2p adds a second
name, `ethp2p_0`, which means "this connection carries both stacks". Each stack's use of the connection is called a
**view**.

Table 32.3 - Connection forms by negotiated application protocol name (`01-transport/04-libp2p-compat.md`)

| Negotiated name | Form of the connection |
|---|---|
| `ethp2p_0` | one ethp2p view and one libp2p view on the same QUIC connection |
| `libp2p` | a plain libp2p connection; the peer is a **legacy peer** with no ethp2p view |
| anything else | no connection; the listener closes with application code 1 |

An ethp2p dialer offers `ethp2p_0` first and `libp2p` second. A stock libp2p node never offers `ethp2p_0`, so it
always lands on `libp2p` and notices nothing. An ethp2p dial that ends on `libp2p` returns the error
`ErrDialLegacyPeer`, and the connection is handed to libp2p.

On an `ethp2p_0` connection, both stacks open streams. How does the receiver know which stack owns an incoming stream?
The answer uses one byte. Every libp2p stream starts with multistream-select, whose first message is the protocol
header `/multistream/1.0.0\n` with a one-byte length prefix:

```text
13                       length: 19 bytes follow
2f 6d 75 6c 74 69 73 74  "/multist"
72 65 61 6d 2f 31 2e 30  "ream/1.0"
2e 30 0a                 ".0\n"
```

So the first byte of every libp2p stream is `0x13` (19). ethp2p reserves the number 19 and never assigns it. Every
ethp2p stream begins with a protocol number (Section 32.7), so no ethp2p stream begins with `0x13`. The receiver
applies two rules, which the specification calls **classification**:

1. An incoming bidirectional stream whose first byte is `0x13` belongs to libp2p. It is handed over with that byte
   unread, so libp2p reads an intact header.
2. Every other stream belongs to ethp2p. libp2p never opens unidirectional streams, so every unidirectional stream is
   ethp2p's; one that begins with `0x13` is rejected.

The first byte must arrive within `CLASSIFY_TIMEOUT` = 5 s, and at most `MAX_STREAMS_PENDING_CLASSIFY` = 4 streams per
direction may wait for their first byte at the same time on one connection.

```mermaid
sequenceDiagram
    participant A as Alice (ethp2p + libp2p)
    participant B as Bob (ethp2p + libp2p)
    A->>B: QUIC + TLS 1.3, ALPN offer [ethp2p_0, libp2p]
    B-->>A: ALPN chosen: ethp2p_0
    A->>B: uni stream: 00 00 ... (control, HELLO)
    Note right of B: ethp2p view
    B->>A: uni stream: 00 00 ... (control, HELLO)
    Note right of B: ethp2p view
    A->>B: bidi stream: 13 "/multistream/1.0.0\n" ...
    Note right of B: libp2p view
    A->>B: uni stream: 01 03 ... (broadcast chunk)
    Note right of B: ethp2p view
```

The first two arrows are the QUIC and TLS handshake, which picks `ethp2p_0`. After it, every stream starts with
the bytes shown, and the note under each stream says which view of the connection the stream belongs to.

Each view closes on its own. The QUIC connection stays open until both views have closed, and then carries the code
of the last view to close. The reason, in the specification's words: "A routine ethp2p failure must not disconnect
healthy libp2p traffic on the same connection." A node that runs no libp2p at all closes the libp2p view as soon as
the connection forms.

> **Example.** Bob runs an ethp2p node. Carol runs a stock libp2p client. Bob dials Carol with the offer
> `[ethp2p_0, libp2p]`. Carol's TLS stack knows only `libp2p` and picks it. Bob's dial returns `ErrDialLegacyPeer`;
> his libp2p host takes the connection, and Bob and Carol exchange gossipsub messages as before. Later Alice, who also
> runs ethp2p, dials Bob. Both offer `ethp2p_0`, so their single connection carries broadcast streams and libp2p
> request/response streams side by side.

### 32.5.3 Costs of sharing

Sharing is not free. ethp2p must accept QUIC version 1 only and libp2p's certificate format (Section 32.6), because
libp2p accepts nothing else. In Go, sharing needed a fork of go-libp2p (a branch that adds "support abstract QUIC
connections", pinned by a `replace` directive), and such a directive "does not reach modules that import ethp2p; they
must carry it themselves". One known limit appears in the classification rule. go-libp2p can open a stream lazily and
send the multistream-select header only with its first write. Such a stream occupies a classification slot until the
5 s timeout, and four of them delay the connection's later bidirectional streams by up to 5 s.

> **Design decision: share the QUIC connection with libp2p**
>
> - **The question.** How does an ethp2p node talk to peers during the years in which libp2p is still needed?
> - **The options.** (a) "minp2p" (issue #19, 19 August 2026): a minimal stack that is wire-compatible with libp2p,
>   with a compatibility layer so that gossipsub and request/response mount on it unchanged. (b) A separate ethp2p
>   network on its own port, beside libp2p. (c) One connection split into two views by the ALPN name and the first
>   byte of each stream.
> - **The choice and the reason.** (c), built in pull requests #21 to #27 and merged on 19 October 2026. The
>   specification gives the reason: "one handshake, one congestion controller, one set of NAT mappings", and "each
>   stack sees only its own streams, so neither can starve or reset the other's". The step from (a) to (c) came from
>   a co-author's comment on issue #19: if ALPN already separates the stacks, "we can drop multistream select
>   entirely and use a new protocol select method which can just have a simple <uint protocol id> as the first bytes
>   on the stream. This will allow unidirections streams". Pull request #27 then deleted the `compat/` layer of the
>   minp2p plan.
> - **If we had chosen differently.** With (a), ethp2p would have kept multistream-select and its round trip per
>   stream, which is the cost it was built to remove. With (b), every node pair would hold two connections, each with
>   its own congestion controller; during the burst at the start of a slot, both controllers would probe for the full
>   link and overshoot it together. A second port would also need a new entry in node records; the lean experiments
>   used "libp2p QUIC port + 1" by convention, which no record states. In favour of (b): it needs no fork of go-libp2p
>   and freezes no libp2p format into ethp2p.
> - **Status.** Implemented in the reference code (main branch, 19 October 2026). Not deployed on any network.

## 32.6 Identity: one key, two formats it inherits

### 32.6.1 The key and the peer ID

Every node in Ethereum already has a long-lived secp256k1 key. On the execution layer it is the devp2p node key
(Chapter 8); on the consensus layer it is the libp2p identity key, and its public half is in the node's Ethereum Node
Record (ENR, Chapter 8). ethp2p uses the same kind of key, and only this kind: secp256k1, "because ENR v4 uses the
same key". The Go code even uses the same library as Prysm and go-libp2p.

From the key, ethp2p derives a **peer ID** exactly as libp2p does: the identity multihash of the public key in
libp2p's protobuf form. For secp256k1 the result is 39 bytes. The specification's example for the private key 1:

```text
00                       multihash code 0x00: identity (no hashing)
25                       length: 37 bytes follow
08 02                    PublicKey field 1 (Type), varint 2: secp256k1
12 21                    PublicKey field 2 (Data), length 33
02 79 be 66 7e f9 dc bb  compressed public key,
ac 55 a0 62 95 ce 87 0b  33 bytes
07 02 9b fc db 2d ce 28
d9 59 f2 81 5b 16 f8 17
98
```

1 + 1 + 2 + 2 + 33 = 39 bytes. A receiver must derive a peer ID from the decoded key, re-encoded canonically, and
never from the bytes it received: one key can have several protobuf encodings, and two encodings must not give two
identities.

### 32.6.2 Authentication inside the TLS handshake

ethp2p authenticates peers with **libp2p's TLS certificate format, unchanged**. Each node creates, at start-up, a
self-signed X.509 certificate for a fresh P-256 key. The certificate key is thrown away when the node stops. The
certificate carries an extension with the object identifier `1.3.6.1.4.1.53594.1.1`, which holds a `SignedKey`: the
node's secp256k1 identity public key, and the identity key's signature over the string
`"libp2p-tls-handshake:"` followed by the certificate's public key. So the identity key signs one thing only: the
statement "this throwaway TLS key speaks for me".

TLS normally checks a certificate against a chain of authorities. Here there is no authority, so the specification
replaces chain verification with six checks, run by both sides on every connection:

1. The peer presented exactly one certificate, and it parses as X.509.
2. The certificate carries the extension `1.3.6.1.4.1.53594.1.1`.
3. The certificate is valid with itself as its only root, at the current time.
4. The extension decodes as `SignedKey`, and its public key decodes as a secp256k1 key.
5. The signature verifies under that key.
6. If the dialer expects a particular peer, the peer ID derived from the key equals the expected one.

The listener requires a client certificate, so both sides are authenticated before any stream exists. The
specification gives two reasons for this format. First: "To let a stock libp2p peer authenticate an ethp2p endpoint
with no extra step." Second: "The certificate key is throwaway and the identity key signs only the binding, so a
compromised TLS session never yields an identity signature over a transcript."

> **History.** Until August 2026 the simulator connected with TLS verification switched off (`InsecureSkipVerify`)
> under the ALPN name `eth-ec-broadcast`. A node announced its peer ID as a plain field of the broadcast handshake,
> marked in the code with "TODO: to be eliminated once ethp2p itself has a handshake". Pull request #13 removed it:
> "The peer ID is read solely from the transport's AuthInfo — no app-layer identity claim to spoof or verify." The
> ports to Zig and Rust (Section 32.12) still follow the older design.

### 32.6.3 Records add addresses, never identity

ethp2p reads and writes ENRs (EIP-778) with its own `enr` package: it parses, verifies and signs records under the
`v4` identity scheme and checks the 300-byte limit before it allocates memory. Records appear in two places. The
application calls `Stack.Connect(record)`, and the stack dials the record's QUIC addresses (`ip`/`quic`,
`ip6`/`quic6`) in order and requires the authenticated peer to be the record's key. And each side may send its current
record inside its `HELLO` message (Section 32.8). "No key is specific to ethp2p; it reads the ones libp2p nodes already
publish."

A record received in `HELLO` must name the peer that TLS authenticated, or the connection is closed as a violation.
The principle is: "The record adds endpoints and never decides identity", because "anyone can replay another node's
record". A record proves who made it, not who holds the connection's key. There is no discovery protocol in the Go
code. The application finds records however it likes (normally through discv5, Chapter 18) and passes them in.

> **Design decision: what to keep from devp2p and from libp2p**
>
> - **The question.** A new stack needs an identity scheme, a record format and a handshake. Ethereum already has two
>   of each. Which parts should ethp2p inherit?
> - **The options.** (a) Invent new formats. (b) Take devp2p's: ENR, the secp256k1 node key, and an identity proof
>   bound to the TLS session, as Felix Lange's draft "ethp2p QUIC transport" for the execution layer does (devp2p PR
>   #276, July 2026: a short-lived P-256 certificate whose hash is in the ENR key `qh`, plus an `id-proof` signature by
>   the node key over a value exported from the TLS session). (c) Take libp2p's: peer ID, certificate extension,
>   multistream-select. (d) Mix: the key and record from both worlds, the certificate from libp2p, nothing of
>   multistream-select.
> - **The choice and the reason.** (d). secp256k1 because both ENR v4 and Ethereum's libp2p use it. The ENR because
>   every node already publishes one with its QUIC address. The libp2p certificate because sharing connections
>   (Section 32.5) requires that a stock libp2p peer can authenticate an ethp2p listener. multistream-select was
>   dropped because its per-stream round trip is the cost the stack exists to remove (Section 32.7).
> - **If we had chosen differently.** With (a), every node would need a second identity and a second record, and
>   discovery would have to carry both. With (b), the handshake would match the execution layer's draft and one
>   design could serve both layers; a co-author asked on issue #19 "Can we merge both these connection handshakes?",
>   and the question is open. But (b) would break connection sharing with libp2p on the consensus layer. With (c)
>   complete, ethp2p would carry multistream-select. The price of (d): ethp2p freezes libp2p's certificate format and
>   QUIC version 1 into its own specification, and any change to them needs a new ALPN name.
> - **Status.** Implemented in the reference code. The convergence with the execution layer's QUIC draft is an open
>   question (November 2026).

## 32.7 Streams without negotiation

### 32.7.1 The problem: a round trip per stream

On a libp2p connection, every new stream negotiates its protocol by name. Take a consensus-layer request for the
`Status` message. The opener writes:

```text
13 "/multistream/1.0.0\n"                                1 + 19 = 20 bytes
2b "/eth2/beacon_chain/req/status/2/ssz_snappy\n"         1 + 43 = 44 bytes
```

The other side echoes both lines (or answers `na`). That is 64 bytes in each direction and, in the strict form, one
round trip before the first useful byte. (go-libp2p has a "lazy" mode that sends the names together with the first
data, which saves the wait but not the bytes.) For a request/response protocol this cost is small. For a broadcast
that sends every 16 KiB chunk on its own stream, it is not. One 2 MiB object at 16 KiB per chunk needs at least 128
chunks at each receiver, so at least 128 streams; at 64 bytes each way, that is 8 KiB of names in each direction, and
in strict mode one round trip before each chunk can flow (100-200 ms with the one-way latencies of our reference
network).

### 32.7.2 The stream header

ethp2p replaces negotiation with a number. Every ethp2p stream begins with a **stream header** that names the
stream's protocol, and the receiver reads the header before any protocol sees the stream. Here the code and the
newest branch specification differ, so we give both.

**Main branch (code, 19 October 2026): families.** The header is two minimal unsigned varints (uvarints, Chapter 3):

```text
stream_header = uvarint(family) || uvarint(protocol)     2 to 10 bytes
```

A **family** is "a set of protocols that nodes serve together". An application registers a family with
`Stack.Register(code, []ProtocolSpec{...}, wake)`, and each protocol in it gets a local queue bound `MaxQueued`.
Family 0 is the control protocol. Family 19 is reserved (Section 32.5). Broadcast is family 1, with three protocols:
`BCAST` = 1 (the broadcast control stream), `SESS` = 2 (one stream per object being broadcast), `CHUNK` = 3 (one
stream per chunk), with `MaxQueued` of 1, 64 and 128.

**Branch `raulk/single-protocol` and the branch specification (21 October 2026, not merged): protocols only.** The
header is one uvarint, 1 to 5 bytes: "Protocols are the only registered, announced and negotiated unit: there is no
grouping of protocols on the wire." Broadcast is protocol 1, and broadcast itself writes a second uvarint, the
**kind** (control 1, session 2, chunk 3), after the header.

The two encodings produce the same bytes for broadcast streams: `01 03` begins a chunk stream on both. They differ
for the control stream, which begins `00 00` on main and `00` on the branch. They also differ in the `HELLO` message,
which lists families on main and protocols on the branch. So a node built from main and a node built from the branch
do not interoperate, although most of their streams look identical.

```text
main branch                         single-protocol branch
00 00   control (family 0, prot. 0)  00      control (protocol 0)
01 01   broadcast, BCAST              01 01   broadcast, kind 1 (control)
01 02   broadcast, SESS               01 02   broadcast, kind 2 (session)
01 03   broadcast, CHUNK              01 03   broadcast, kind 3 (chunk)
13 ...  reserved: libp2p stream       13 ...  reserved: libp2p stream
```

Every number must be a minimal uvarint and at most 32 bits; anything else, or the reserved number 19, makes the
header invalid, and the receiver resets the stream with the outcome code `BadSelector`.

> **Common mistake.** The merged specification `002-ec-broadcast.md` describes a third format: each stream starts with
> a protobuf `Selector` message holding an enum `PROTOCOL_BCAST` = 1, `PROTOCOL_SESS` = 2 or `PROTOCOL_CHUNK` = 3,
> and messages are framed with a 4-byte big-endian length. This was the wire format from March to August 2026, under
> the ALPN name `eth-ec-broadcast`. It is no longer what the code does. If you implement from `002` alone, you will
> not talk to the current Go code.

### 32.7.3 Frames

After the header, a stream carries **frames**:

```text
frame = uvarint(type) || uvarint(length) || payload
```

The type says what the payload is. Types are numbered from 0 within each protocol. The payload is one protobuf
message, except the `DATA` frame of a chunk stream, which carries raw bytes. Both uvarints must be minimal, so every
frame has exactly one encoding. The receiver compares the length with the protocol's limit before it allocates
memory, and never reads past the end of a frame. A control `GOAWAY` frame that carries the code 11 looks like this:

```text
01                       type 1 (GOAWAY)
02                       length: 2 bytes follow
08 0b                    GoAway field 1 (code): 11
```

### 32.7.4 Announcing and sharing protocols

If streams carry no names, how does a node know what the peer understands? Each side lists, once per connection, the
families (on the branch: protocols) it serves, in its `HELLO` message. The list is strictly ascending, has at most
1,024 entries and contains neither 0 nor 19, so each set has exactly one encoding. The **shared protocols** are the
intersection of the two lists, plus the control protocol, which every node serves. Both sides compute the same
intersection from the same two messages, with no further exchange, and the result never changes for the life of the
connection. If nothing but control is shared, the connection closes with `NoSharedProtocols`.

```text
A's Hello.protocols   1 7
B's Hello.protocols   1
A shares              broadcast (7 is not in B's list)
B shares              broadcast
```

A stream for a protocol that is not shared is reset with code 9 (`UnsupportedSelector` on main,
`UnsupportedProtocol` on the branch) before any protocol sees it. A node that wants to stop serving a protocol to one
peer resets that protocol's streams with the same code; it sends no control message.

Table 32.4 - Protocol selection in libp2p and in ethp2p

| | libp2p multistream-select | ethp2p |
|---|---|---|
| When protocols are learned | on each stream (plus the Identify protocol for a list) | once per connection, in `HELLO` |
| Bytes on each stream | header and protocol name, echoed back (about 64 bytes each way for `Status`) | 2-10 bytes on main; 1-5 on the branch |
| Round trips per stream | one in strict mode; "lazy" mode pipelines but still sends the names | zero |
| Unidirectional streams | not used | the normal case for control and broadcast |
| New version | new protocol name string | new protocol number, or new ALPN name for stack-wide changes |
| Unknown protocol | answer `na` | reset with code 9 |

> **Design decision: numeric protocol identifiers, announced once**
>
> - **The question.** How does the receiver of a new stream learn which protocol it carries?
> - **The options.** (a) multistream-select on every stream, as in libp2p. (b) "Eager" multistream-select with an
>   Identify exchange at the start (the minp2p plan of issue #19): the opener knows the peer's list and writes the
>   protocol name with its first data. (c) A number per stream, with the list of numbers exchanged once (proposed by a
>   co-author in issue #19, chosen). (d) A number inside a length-prefixed header kept below 19.
> - **The choice and the reason.** (c). The branch specification: "Per-stream negotiation, as in multistream-select,
>   costs a round trip on every stream, and broadcast opens thousands of streams per slot." Option (d) was tried and
>   rejected: "it cost a byte on every stream and gave a second encoding to reject"; a uvarint marks its own end, so a
>   length prefix delimits nothing.
> - **If we had chosen differently.** With (a), Section 32.7.1 shows the cost: at least 8 KiB of names and, in strict
>   mode, a round trip before each chunk of a 2 MiB object. With (b), the round trip disappears but the names stay,
>   and the stack keeps two parsers. Numbers have a price too: names are self-describing and need no registry, while
>   numbers need one. ethp2p keeps a registry page in its specifications, and two independent teams that pick the same
>   number would collide. libp2p's names allow anybody to invent a protocol without asking; ethp2p does not want that.
> - **Status.** Implemented in the reference code. The exact header (family and protocol, or protocol only) is not
>   settled; see the next box.

> **Design decision: families or a single protocol**
>
> - **The question.** Should the stack know the internal structure of a protocol such as broadcast (three stream
>   types), or only that the protocol exists?
> - **The options.** (a) Families: the stack registers each stream type as a protocol of a family and keeps a queue
>   for each (main). (b) One protocol per family of streams, and the protocol classifies its own streams with a kind
>   byte (branch `raulk/single-protocol`, marked as a breaking change, 21 October 2026).
> - **The choice and the reason.** The branch argues for (b): "With one field on the wire, the shared protocols are the
>   intersection of two lists, and everything below the protocol — broadcast's kinds, for example — needs no stack
>   registration". And the stack "cannot impose per-kind queues whose relative priority it cannot know". With (b),
>   broadcast gets one queue bound of 193 (1 + 64 + 128) and drains control before session before chunk itself.
> - **If we had chosen differently.** (a) lets the stack bound each stream type separately, so a flood of chunk
>   streams cannot fill the queue of control streams; but the stack cannot know that control must go first, so its
>   three first-in-first-out queues have no order between them. (b) moves that decision into the protocol, which knows.
>   Neither option solves the deeper limit, which the branch states openly: "No per-protocol limits ... one protocol
>   that opens many streams can use up the pool and starve the others."
> - **Status.** (a) is implemented on main. (b) is on an unmerged branch, and the newest specifications describe (b)
>   (November 2026).

## 32.8 Opening and closing a connection

### 32.8.1 The control protocol: HELLO and GOAWAY

Once the QUIC handshake has authenticated both peers, each side opens one unidirectional **control stream**, as the
first unidirectional stream of the view. On it, a node writes exactly one `HELLO` frame (type 0), later at most one
`GOAWAY` frame (type 1), and then ends the stream. Two one-way streams, not one two-way stream, "let both peers open at
once with no rule to break the tie". The messages are small protobufs (`control/control.proto` on main):

```protobuf
message Hello {
  repeated uint32 families = 1;  // strictly ascending, <= 1024, not 0, not 19
                                 // (branch: "repeated uint32 protocols = 1")
  bytes record = 2;              // optional: sender's ENR, RLP-encoded, <= 300 bytes
}
message GoAway {
  uint64 code = 1;               // a stack outcome code value
}
```

> **Example.** Alice serves broadcast. Later she closes the view because Bob broke a rule. Her complete control stream
> on the main branch is 11 bytes, followed by FIN:
>
> ```text
> 00 00                    stream header: family 0, protocol 0 (control)
> 00                       frame type 0 (HELLO)
> 03                       length: 3 bytes follow
> 0a 01 01                 Hello field 1 (families), packed, 1 entry: [1]
> 01                       frame type 1 (GOAWAY)
> 02                       length: 2 bytes follow
> 08 0b                    GoAway field 1 (code): 11 (ControlViolation)
> ```
>
> On the single-protocol branch the header is the single byte `00`, so the stream is 10 bytes. Alice sent no record
> here; with one, the `HELLO` would grow by up to 300 bytes plus a few bytes of framing.

Two timers bound the exchange. `HELLO_TIMEOUT` = 5 s, counted from the creation of the view, covers the arrival of the
peer's stream, its header and its `HELLO`. `GOAWAY_TIMEOUT` = 1 s bounds the writing of `GOAWAY` and FIN. A control
frame may be at most 16,384 bytes (`MAX_CONTROL_FRAME`).

The control protocol has no extension points. Each of the following is a **control violation**: no valid `HELLO` in
time; a malformed or oversized frame; a frame in the wrong position; an invalid list or record; unknown protobuf
fields; a second control stream; a bidirectional stream for the control protocol; FIN before `HELLO`. A violation
makes the node send `GOAWAY` with `ControlViolation`, end its stream, stop reading the peer's stream and close the
view. It never resets its own control stream, "because a reset can make the other discard the `GOAWAY`".

### 32.8.2 The order of admission

A **supervisor** in the Go code owns each peer's view from start to end. It admits a new view in a fixed order:

```text
QUIC + TLS handshake       both identities authenticated
HELLO exchange             within 5 s
record check               a record, if present, must name the TLS peer
shared protocols           at least one besides control
duplicate rule             at most one view per peer (32.8.3)
open                       protocols receive PeerUp and their streams
```

The order matters. The checks run before the duplicate rule, so a view with a bad `HELLO` can never push out a view
that works. A peer therefore cannot use a broken `HELLO` to evict a working view, its own or another one: the broken
view is rejected before it is compared with anything.

What the stack does not decide is as important as what it decides. In the words of the package documentation: "The
stack decides nothing about whom to dial, when to retry or how many peers to keep. Discovery, retries, limits and
scoring belong to the application." Streams that arrive before the peer's `HELLO` wait unread, keeping their credit;
the receiver must not reset them because nobody has read them yet.

### 32.8.3 The duplicate rule

Alice and Bob may dial each other at the same moment. Then each has two connections to the other, and both must
agree which one to keep. The obvious rule, "keep the first one that arrived", fails: the two dials arrive in
opposite orders at the two ends, so Alice would keep one and Bob the other. ethp2p uses a rule that both sides compute
from shared facts:

- If the two views were dialed in **opposite directions**, keep the view dialed by the peer with the lower peer ID,
  compared byte by byte.
- If both were dialed in the **same direction** (one peer dialed twice), keep the newer one.

The other view is closed with the code `Duplicate`. The rule is not negotiated: "peers that applied different rules
could each keep a different view." One awkward case remains. Suppose Bob has the higher peer ID and restarts. He
re-dials Alice, who had dialed him before. The old view, dialed by the lower ID, wins the rule, but it is dead on Bob's
side. Here the stateless reset key of Section 32.4.3 helps: Bob's restarted node still derives the same reset key from
its identity key, answers Alice's next packet on the dead connection with a stateless reset, and the dead view ends
within one round trip.

### 32.8.4 Outcome codes

In libp2p, a stream reset carries no defined meaning; the receiver cannot tell "I do not speak this protocol" from
"I am busy" from "you sent garbage". ethp2p gives every reset and every close an **outcome code**, in two
namespaces: codes of the stack (meaningful for every protocol) and codes of the protocol that owns the stream. Both
travel in the QUIC application error code, which has no room for a namespace field, so ethp2p puts the namespace in
the lowest bit:

```text
wire_code = value << 1 | namespace        namespace 0 = stack, 1 = protocol
```

Table 32.5 - Stack outcome codes (`wire/wire.go`)

| Value | Wire code | Name | Meaning |
|---:|---:|---|---|
| 0 | 0 | `Unspecified` | no reason given |
| 1 | 2 | `Refused` | the protocol refuses the stream |
| 2 | 4 | `Timeout` | a deadline passed |
| 8 | 16 | `BadSelector` | invalid stream header |
| 9 | 18 | `UnsupportedSelector` (branch: `UnsupportedProtocol`) | protocol not shared, or stopped |
| 10 | 20 | `Closing` | the view is closing |
| 11 | 22 | `ControlViolation` | the control protocol was broken |
| 12 | 24 | `NoSharedProtocols` | nothing to talk about |
| 13 | 26 | `Duplicate` | lost the duplicate rule |

Values 3-7 are unassigned and 14-31 are reserved, so every stack code fits in one byte on the wire. A protocol code
works the same way: broadcast's `Reconstructed` has value 1, so its wire code is 1 << 1 | 1 = 3, and its `Redundant`
has value 2 and wire code 5. A `GOAWAY` carries the value only, because it is always a stack code. When ethp2p closes
the whole QUIC connection, the `CONNECTION_CLOSE` frame carries the wire code and the code's name as its reason phrase.
A close with an odd or unknown code is read as plain connection loss, because libp2p closes with 0 and 1 for its own
reasons, and because a peer must not make a receiver believe a code it never defined.

Something is missing from the table on purpose: a code for "I am overloaded". An earlier version had an `Overloaded`
code and advertised its capacity. Both were removed.

> **Design decision: back-pressure through QUIC credit only, with no overload signal**
>
> - **The question.** How does a busy receiver slow down a sender?
> - **The options.** (a) Explicit signals: an `Overloaded` reset code, capacity advertisements, per-peer queues that
>   reset streams when full (the approach of most gossipsub implementations, which drop messages from full queues).
>   (b) Only QUIC's own flow control: a receiver that cannot keep up stops reading, holds the stream credit, and the
>   sender waits.
> - **The choice and the reason.** (b), after (a) had been implemented and removed. The specification gives two
>   reasons. An overload code "would tell the peer how loaded the receiver is", which is information an attacker can
>   use to time an attack. And a reset hands credit back at once, so resetting streams under load would invite the
>   peer to open more. A second, local queue limit "would add a second limit that disagrees with QUIC's".
> - **If we had chosen differently.** With (a), a sender could react fast and move its traffic to another peer, which
>   matters at slot start. With (b), the sender sees only that its writes block; it cannot tell a slow peer from a
>   lost one until a timeout. And (b) has a known gap that the specifications admit: credit is shared by all protocols
>   on a connection, so a protocol that stops reading starves the others; there are "no per-protocol limits".
> - **Status.** Implemented in the reference code. Per-protocol fairness is an open problem (November 2026).

> **Design decision: strict versioning, no extension points**
>
> - **The question.** What should a node do with a frame type, a field or a code it does not know?
> - **The options.** (a) Ignore it, as HTTP/3 does for unknown frame types and as RFC 9170 recommends, so that
>   extensions can be deployed without negotiation (and "grease", random unknown values, keeps implementations honest).
>   (b) Treat it as an error, as QUIC does for unknown frame types.
> - **The choice and the reason.** (b). Unknown frame types, unknown protobuf fields in control messages and malformed
>   lengths are errors. The argument: "a new application protocol name already tells each peer which version the other
>   speaks", and "tolerance would let a mismatched peer continue with a half-understood exchange, while a violation
>   fails fast". A change to the header or the frame layout ships with a new ALPN name (`ethp2p_1`, ...); a protocol
>   versions itself with a new protocol number. There is one exception: a broadcast handshake with a version above 1 is
>   accepted and treated as version 1.
> - **If we had chosen differently.** With (a), an extension could be rolled out by one client at a time, and old
>   nodes would ignore it. That is how devp2p's `eth` messages and libp2p's protobufs evolved for years. The cost is
>   that a node never knows whether the peer understood. In a protocol where a missed field could mean a missed
>   deadline, ethp2p prefers a clean failure. The cost of (b) is that every change, however small, needs a new name and
>   a period in which both names are offered.
> - **Status.** Implemented in the reference code. The authors acknowledge the departure from RFC 9170.

## 32.9 Above the streams: a preview of broadcast

Everything so far exists to carry one protocol well: erasure-coded broadcast. Chapter 33 explains it in full: the
coding strategies, the verification of chunks, the simulation results and their limits. Here we give only the shape,
so that the reader sees how it uses the stack.

**Erasure coding** turns a message into more pieces than needed, so that any large enough subset of the pieces is
enough to rebuild it. A broadcast in ethp2p has these parts:

- A **channel** is a subscription for one type of object (for example, execution payloads) with one coding scheme.
- A **session** is one node's state for one object. The node that publishes is the **origin**; every other node is a
  **relay**. A relay forwards chunks it has verified before it has rebuilt the object, which is the pipelining of
  Section 32.1.
- A **chunk** is one coded piece. It travels on its own unidirectional stream: a header first, then the data, so that
  a receiver who already has the chunk can reset the stream with `Redundant` before the data arrives.
- The **preamble**, sent by the origin when a session opens, carries the coding parameters and the material to verify
  each chunk (today, one SHA-256 hash per chunk).

The three stream types of Section 32.7 map to these parts: the broadcast control stream (`HANDSHAKE`, `SUBSCRIBE`,
`UNSUBSCRIBE`), one session stream per object and peer (`OPEN` with the preamble, then routing `UPDATE`s), and one
chunk stream per chunk (`HEADER`, then `DATA`). A complete chunk stream from the branch specification, carrying the
4-byte chunk `de ad be ef` of object `m1` on channel `blocks`:

```text
01 03                    stream header: broadcast, chunk
00 12                    frame HEADER, length 18
0a 06 "blocks"           Chunk.Header.channel
12 02 "m1"               Chunk.Header.object_id
1a 02 00 03              Chunk.Header.chunk_id (2 opaque bytes)
20 04                    Chunk.Header.data_length = 4
01 04 de ad be ef        frame DATA, length 4, raw bytes
                         FIN
```

When a node has enough chunks, it resets the write side of its session stream to each peer with the protocol code
`Reconstructed` (wire code 3): a signal that cannot wait in a queue behind other frames. The code on main implements
one coding strategy, Reed-Solomon. A second one, random linear network coding (RLNC), is specified but "patent-encumbered
and not a candidate for deployment"; its code is private and used only for comparisons. Chapter 33 takes it from here.

## 32.10 What is designed but not built

Most of the ambition of ethp2p is in the three layers that have no code yet. They matter for judging the project,
because they carry the structural arguments of Section 32.2 (points 7-9). We list them with the status that their own
specification files give. The branch specification tree marks every file with `status: implemented`, `proposed`
(a specified design) or `idea` (no written design beyond a stub). Much of the detail below comes from comments in
`001` that are headed "MISSING from design doc", so it is design intent, not specification.

**Datagrams (`proposed`).** QUIC datagrams (RFC 9221) are unreliable messages without streams. The design wants them
for "fire-and-forget messages like attestations". The specification `01-transport/05-datagrams.md` defines a
datagram as `protocol_header || [kind] || payload`, kept within the 1,200-byte minimum packet size of QUIC, with a
token-bucket limit per peer, dropping of the oldest messages under load, and the rule never to close or reset because
of a bad datagram. Its own words: "Nothing here is implemented: only the QUIC negotiation of datagram support exists."

**Peering (`idea`).** The design gives each node a view of the whole network through discv5: "Storing ENR records of
10k peers only costs 7-9MiB, so a full network view is viable." Peer tables would be built on purpose, with
"selfish" segments for the node's own upcoming duties (its attestation subnet, its committee, its data-availability
columns) and "altruistic" segments that help others sync. Round-trip time would be a first-class score. Peers that
perform well would be promoted locally, so that a fast core of **supernodes** emerges "without deliberate
configuration", while "their absence does not break the network". The validator schedule is known in advance, so
the node would warm connections one or two slots before a duty. None of this exists; the stack leaves all peer
choices to the application.

**Control plane (design text).** The fifth layer would divide each 12-second slot into phases (0-2 s block, 2-4 s
attestation, 4-8 s aggregation, 8-12 s idle and preparation; "6s slots compress proportionally") and give bandwidth to
whatever is on the critical path. During block propagation the consensus client would get the link and the execution
client would be throttled; in the idle phase the execution client would get it back for mempool and state traffic.
This needs an interface on the execution side (`signal_throttle()` and `signal_release()` in the comments), which no
execution client has. These phase boundaries describe a 12-second slot as the design text saw it; Gloas moves the
slot's deadlines to new fractions of the slot (25, 50 and 75 %, Chapter 16), and the design text does not discuss
that.

**Privacy (`idea`).** A 2-hop mixnet over MASQUE (a QUIC-based proxy protocol) would route attestations through
relays chosen by a verifiable random function from beacon randomness, rotating each epoch, with a latency budget of
"<100ms total, ~50ms per hop". Rate-limiting nullifiers (RLN) or Privacy Pass tokens would stop spam without revealing
the sender. The design names the hard question itself: if the mixnet becomes slow, "should we revert to more
transparent communication ... or should the backpressure degrade the chain too as long as liveness is not
threatened?"

**Per-object protocols (design text).** For each object type the design sketches its own propagation: blocks with
erasure-coded push and "attestation-rate feedback" (a rateless code that keeps sending until attestations show that
the block has arrived), attestations in MTU-sized batches over datagrams, aggregates by "direct push to ~20
high-quality global peers", inclusion lists in two phases. The attestation work that does exist uses gossipsub's
partial-messages extension, not ethp2p streams (Chapter 33).

Table 32.6 - What exists, November 2026

| Item | Specification | Go reference code |
|---|---|---|
| QUIC v1 + TLS 1.3 + libp2p certificate, ALPN `ethp2p_0` | branch spec, `implemented` | yes, tested against stock go-libp2p |
| Shared socket and connection with libp2p, `0x13` classification | branch spec, `implemented` | yes |
| Stream headers, typed frames, outcome codes | branch spec, `implemented` | yes (families on main; single protocol on a branch) |
| `HELLO`/`GOAWAY`, record in `HELLO`, duplicate rule | branch spec, `implemented` | yes |
| ENR parsing, verification, signing | `07-enr`: `idea` | package exists; no discv5 |
| Broadcast framework, Reed-Solomon strategy | merged `002`, `003`; branch spec | yes; "interoperability is untested" |
| RLNC strategy | merged `004`; branch spec `proposed` | private repository, benchmarks only |
| Datagrams | `proposed` | negotiated, unused |
| Peering, scoring, supernodes | `idea` | no |
| Control plane, EL/CL coordination | design text in `001` | no |
| Privacy layer | `idea` | no |
| 0-RTT, ECH, BBRv3, priorities, multipath, TCP fallback | design text in `001` | no; 0-RTT explicitly disabled |
| Request/response, sync | not mentioned | no; libp2p keeps them on the shared connection |
| Post-quantum identity or handshake | not mentioned | no (Section 32.13) |

## 32.11 Three stacks side by side

The book has now described three network stacks for Ethereum: devp2p (Chapters 8-10), libp2p with gossipsub
(Chapters 17-20) and ethp2p. Table 32.7 compares them decision by decision. Read it as the summary of the sixth thread
of the book: what would a unified stack keep from each?

Table 32.7 - devp2p, libp2p and ethp2p compared (November 2026)

| Decision | devp2p (execution layer) | libp2p + gossipsub (consensus layer) | ethp2p (reference code) |
|---|---|---|---|
| Transport | TCP | QUIC primary since July 2026; TCP fallback | QUIC v1 only, sharing libp2p's socket and connection |
| Secure channel | RLPx: ECIES and secp256k1 ECDH, AES-CTR frames, Keccak MAC | TLS 1.3 with libp2p certificate (QUIC); Noise XX (TCP) | the same TLS 1.3 libp2p certificate, secp256k1 only |
| Identity | secp256k1 node key; 64-byte public key as node ID | libp2p peer ID (secp256k1 on Ethereum) | the same peer ID and key |
| Record | ENR (EIP-778) | ENR | ENR, sent in `HELLO`, checked against the TLS identity |
| Discovery | discv4, discv5, DNS lists | discv5 | none; the application supplies records |
| Protocol selection | `Hello` lists capabilities once per connection; shared ones get message-ID ranges | multistream-select on every stream | `HELLO` lists numbers once per connection; 1-10 byte header per stream |
| Multiplexing | none: one ordered stream, messages told apart by ID | QUIC streams, or yamux over TCP | QUIC streams, mostly unidirectional, one per chunk |
| Error signalling | `Disconnect` with a reason code | stream resets without defined meaning | outcome codes on every reset and close, plus `GOAWAY` |
| Dissemination | announce and pull (transactions); blocks via the consensus layer since the Merge | store-and-forward mesh (degree 8) plus lazy gossip | erasure-coded chunks, forwarded before reconstruction |
| Duplicate control | per-peer knowledge of announced hashes | message-ID cache, `IHAVE`/`IWANT`/`IDONTWANT`; no cancel of a write in progress | reset after the chunk header; `Reconstructed` signal; routing bitmaps |
| Back-pressure | TCP flow control; client queues | client queues, drop when full | QUIC stream credit only |
| Peer scoring | client-specific | gossipsub v1.1 scores | none (application's job) |
| Implementations | geth, Nethermind, Besu, Erigon, Reth and others | about eight libp2p implementations | one Go reference for the current format; Zig and Rust ports of the older format |

Two observations come out of the table. First, ethp2p's protocol selection is closer to devp2p than to libp2p:
devp2p's `Hello` also lists capabilities once, and both sides compute the shared set without further messages. ethp2p
adds what devp2p lacks: real streams, so one slow protocol does not block another on the same connection. Second,
ethp2p's lower half is mostly libp2p's: the same QUIC version, certificate, peer ID and key. The parts it discards are
the ones that cost round trips or bytes on every message: multistream-select and gossipsub.

> **Common mistake.** "ethp2p QUIC transport" is also the title of Felix Lange's devp2p pull request #276 (opened
> 23 July 2026), a QUIC and WebTransport draft for the execution layer. It is a different design: certificates live
> for two weeks and their hash is published in the ENR key `qh`, the node key proves itself with an `id-proof`
> signature over a value exported from the TLS session, and capabilities are exchanged as strings such as `eth/72`.
> It shares no wire format with the Go stack. The shared name reflects a shared goal (one stack for both layers), not
> shared code.

## 32.12 Implementations, lean clients and the roadmap

### 32.12.1 Who implements it

- **The Go reference**, `github.com/ethp2p/ethp2p`. Published on 29 March 2026 with the broadcast engine, the
  Reed-Solomon strategy and a simulator; the stack layers described in this chapter landed between August and
  October 2026. The code is licensed LGPLv3; a licence for the specifications (CC0 was proposed) is not decided.
- **zig-ethp2p** (`blockblaz/zig-ethp2p`), created on 31 March 2026, version 0.1.0 on 14 July 2026. It implements the
  older wire format: ALPN `eth-ec-broadcast`, "Length-prefixed protobuf frames", "Single-byte stream selector". It has
  its own discv5 and the latency-tier ordering that the Go code lacks.
- **ethp2p-rs** (`lambdaclass/ethp2p-rs`), a "clean-room" Rust port written from the specifications since 30 April
  2026, so that it can use a permissive licence. It also implements the older format.

Neither port interoperates with the October Go stack, because the wire format changed under them. No test checks one
implementation against another; the `libp2p/unified-testing` repository names ethp2p in its description but had no
ethp2p test suite as of 17 November 2026.

### 32.12.2 Lean clients

The idea of ethp2p grew up beside the lean consensus effort (Chapters 29 and 30). At Lean Week in Cambridge on
4 October 2025, the session on P2P performance proposed a path "MinP2P (libp2p-compatible simplification) to EP2P
(Ethereum-specific)" and erasure-coded broadcast for the next lean devnet. The lean teams chose otherwise for their
devnets. In the words of the ethp2p author in October 2025: "For teams it was easiest to adopt something off the shelf
vs start fresh at this stage", while "the minp2p and ethp2p efforts, which are lean-specific, ... cross feeds into lean
network choices". The lean specification (`leanSpec`, unchanged since 2 September 2026) uses libp2p over QUIC with
gossipsub, and no lean devnet specification mandates ethp2p.

Two lean clients built experimental ethp2p paths, both off by default:

- **zeam** (Zig) has an adapter enabled with the build flag `-Dethp2p=true`, present in its devnet-5 release snapshot
  of 21 July 2026. It runs on zig-ethp2p, on the libp2p QUIC port plus one, with channels `block`, `aggregation` and
  `attestation`, and its own header describes it as "single-peer-correct outbound, no peer auth, no
  discovery-driven peering".
- **ethlambda** (Rust) planned, on 24 June 2026, to run ethp2p-rs as "a parallel QUIC network alongside libp2p",
  with the risk "no peer auth (MITM can spoof peer-id)" accepted for an isolated devnet.

Both send every gossip message through libp2p and, in parallel, through erasure-coded broadcast, and remove the
duplicates at the consensus layer. On the lean interop call of 22 July 2026, the summary records that zeam and
ethlambda "have independent implementations interoping, but no benchmark vs libp2p yet", and teams that explore ethp2p
were asked to contact the EF P2P team. (The call summaries are generated with machine help, and we could not confirm
the interop claim from code; the two clients use different ports of the old format.) An earlier call had stated the
motive: "Erasure-coded broadcast from EthP2P research should be integrated for proof propagation", because
post-quantum aggregate proofs are objects of a few hundred KiB (Chapter 27).

### 32.12.3 The road to mainnet

There is no EIP for ethp2p and no fork includes it. Three facts mark its place on the road:

1. **The precondition shipped.** Consensus-specs PR #5330, merged on 6 July 2026, made QUIC the mandatory and primary
   libp2p transport. Without QUIC on every consensus client, sharing a QUIC connection would reach few peers.
2. **The first target is the execution payload.** Issue #12 ("Plan for week 33", 12 August 2026) plans builder-signed
   chunks as "the simple and protocol-aligned option for execution payloads post-Glamsterdam", then a canary in Prysm
   with the EF's devops team. After ePBS (Chapter 16) separates the payload from the beacon block, a builder can sign
   every chunk, and relays can check each chunk before they forward it. On the P2P call of 9 September 2026 the author
   presented the shared-endpoint design and a work branch for Prysm, and announced a single website for the
   networking specifications of both layers ("netspecs"). Nothing of this is in a fork. Glamsterdam itself is not on
   mainnet as of November 2026.
3. **The strawmap places unification late.** The strawmap of 2 November 2026, the EF's drawing of future forks,
   lists "ethp2p unification" in the execution-layer gossip row in the column L*, dated 2029-30, after fast payload
   broadcast (EIP-8411, a gossipsub-based design in its merged text, candidate for Hegotá; an open pull request of
   17 November 2026 moves its chunks onto Waggle, Chapter 34).

> **Status (November 2026).** ethp2p as an Ethereum protocol: Proposed. Its lower stack and its Reed-Solomon
> broadcast are implemented in one Go reference and run in simulation (Shadow and an in-process simulator). It runs
> experimentally, off by default, in two lean clients through ports of an older wire format. It is on no test network
> of the beacon chain or the execution layer, and in no scheduled fork. Re-check the main branch for the families
> question, and the strawmap for its fork placement.

## 32.13 What changes in the post-quantum era

ethp2p is part of the post-quantum part of the book because it grew up beside the lean effort and because
post-quantum objects are large: aggregate proofs of a few hundred KiB are the kind of object for which erasure-coded
broadcast was designed. But ethp2p's own cryptography is entirely classical, and no ethp2p specification or README
mentions post-quantum security.

- **Identity is broken by a quantum computer.** The identity key is secp256k1; the certificate key is P-256; both
  signature schemes (DER ECDSA in the certificate, the 64-byte `r || s` of ENR v4) are elliptic-curve signatures.
  Shor's algorithm (Chapter 25) recovers the private key from a public key. An attacker with that capability could
  impersonate any node: produce a valid `SignedKey`, sign a record, even compute the stateless reset tokens that
  derive from the identity key.
- **Key exchange is probably already hybrid.** The code builds its TLS configuration with TLS 1.3 as minimum and no
  explicit list of key-exchange groups. Go's TLS library has offered the hybrid group `X25519MLKEM768` by default since
  Go 1.24, and the module requires Go 1.27. So two Go ethp2p nodes probably agree on a hybrid post-quantum key exchange
  today. This is our inference from the defaults, not a statement of the authors, and the repository does not test it.
  It protects recorded traffic against later decryption; it does nothing for authentication.
- **The upgrade path is generic.** The identity specification says: "A new key type needs a new `Type` value, a new
  peer ID length and a decision about the signature scheme, and ships with a new application protocol name." The
  strict versioning of Section 32.8 makes this clean: a post-quantum ethp2p would be `ethp2p_1`, offered before
  `ethp2p_0`.
- **Two constraints make it hard.** The certificate format is libp2p's, so a post-quantum identity for ethp2p must
  also be one that libp2p accepts, or connection sharing ends. And records are limited to 300 bytes, while no
  post-quantum signature fits in 300 bytes; the peer ID, which embeds the whole public key, would grow too.

Chapter 38 (Secure channels and node identity after elliptic curves) treats these replacements: hybrid key exchange,
authentication by key encapsulation instead of large signatures, and node identifiers as hashes of large keys.

## Summary

- ethp2p is a network stack for Ethereum written by the EF P2P team since 2025; its reference implementation in Go was
  published on 29 March 2026, and as of November 2026 it is a Proposed design, in no EIP and no fork.
- Its authors argue that gossipsub's store-and-forward makes latency grow with message size times hops, that its
  duplicates cannot be cancelled once a write starts, and that one treatment for every message wastes bytes on
  Ethereum's known, scheduled workload.
- The design has five layers (transport, peering, broadcast, privacy, control), but only the transport and broadcast
  have code; peering, privacy and the control plane exist as design text or stubs.
- The transport is QUIC version 1 with TLS 1.3 and nothing else, because the broadcast layer depends on cheap
  unidirectional streams, per-stream resets and stream credit, which an abstraction over transports would hide.
- ethp2p shares one UDP socket and one QUIC connection with libp2p: the ALPN name `ethp2p_0` creates two views, and the
  first byte of each stream (`0x13` for multistream-select) decides which stack owns it.
- Identity reuses the secp256k1 key, the libp2p peer ID and the libp2p TLS certificate, so stock libp2p peers can
  authenticate ethp2p nodes; an ENR carried in `HELLO` adds addresses but never decides identity.
- Streams carry a numeric header instead of a negotiated name, and protocols are announced once per connection in
  `HELLO`, which removes the per-stream round trip of multistream-select.
- The code on main groups protocols in families (`uvarint(family) || uvarint(protocol)`), while an unmerged branch and
  the newest specifications use a single protocol number; the merged specification `002` still describes the older
  format of March-August 2026.
- Every reset and close carries an outcome code in a stack or protocol namespace, but there is deliberately no overload
  code: back-pressure comes from QUIC stream credit alone, which leaves per-protocol fairness unsolved.
- ethp2p's cryptography is classical; its key exchange is probably hybrid by Go's defaults, but its identities would
  fall to a quantum computer, and its libp2p certificate format and the 300-byte ENR limit constrain the repair.

## Check yourself

1. A 1 MiB object crosses 5 hops of 100 Mbit/s with 50 ms latency per hop. Compute the delivery time with
   store-and-forward (one copy per hop) and with 64 pipelined chunks. Which term dominates in each case?
2. Bob's ethp2p node dials Carol, who runs a stock libp2p client. What does each side offer and choose in ALPN, and
   what happens to the connection?
3. Why could ethp2p not use protocol number 19, and what would have happened if it had chosen a length prefix instead?
4. Alice's peer ID is lower than Bob's. Both dial each other at the same moment. Which view survives, and why would
   "keep the first view that arrived" fail?
5. A node under load wants to slow down a peer. Why does ethp2p forbid it to reset the peer's unread streams with a
   code that says "overloaded"? Name one cost of this choice.
6. A colleague implements ethp2p from `specs/002-ec-broadcast.md` on the main branch. Will her node talk to the Go
   reference? Explain what differs.
7. Why does ethp2p check the record in `HELLO` against the TLS identity, and what attack would succeed if it used the
   record's key as the peer's identity instead?
8. The lean clients ran ethp2p on a separate port beside libp2p. Name two costs of this approach that the shared
   connection avoids, and one advantage it has.
9. Which pieces of ethp2p's cryptography does a quantum computer break, and which piece is probably already
   post-quantum? Why does the libp2p certificate format make the repair harder?

### Answers

1. One transfer: 1,048,576 × 8 = 8,388,608 bits / 100,000,000 bit/s = 0.084 s. Store-and-forward: 5 × (0.084 + 0.050)
   = 0.67 s. Pipelined: one chunk takes 0.084 / 64 = 0.0013 s, so 5 × (0.050 + 0.0013) + 0.084 = 0.34 s. In the first
   case the transfer time per hop and the latency both matter; in the second, latency dominates and the transfer time
   is paid once.
2. Bob offers `ethp2p_0, libp2p`; Carol knows only `libp2p` and chooses it. Bob's dial returns `ErrDialLegacyPeer`, and
   his libp2p host takes the connection as an ordinary libp2p connection with no ethp2p view.
3. Every multistream-select stream begins with `0x13`, the length of `/multistream/1.0.0\n`, so a header beginning
   with 19 would be indistinguishable from a libp2p stream. A length prefix kept below 19 would have cost one byte on
   every stream and created a second encoding to validate.
4. Opposite directions: the view dialed by the lower peer ID, Alice's, survives on both sides. The two dials arrive in
   opposite orders at the two ends, so "first arrival" would make Alice keep one view and Bob the other.
5. An overload code tells the peer, and any attacker, how loaded the receiver is, and a reset returns stream credit at
   once, inviting more streams. The cost: the sender cannot distinguish a slow peer from a dead one quickly, and one
   protocol can starve others on the same connection.
6. No. `002` describes a protobuf enum selector, 4-byte big-endian length framing, a `peer_id` in the handshake and the
   ALPN `eth-ec-broadcast`. The Go code uses uvarint stream headers (family and protocol), typed uvarint frames, TLS
   identity, `HELLO`, and ALPN `ethp2p_0`.
7. Anyone can replay another node's signed record. If the record decided identity, Mallory could send Alice's record
   in her own `HELLO` and be treated as Alice. TLS proves who holds the connection's key; the record only adds
   addresses.
8. Costs: two handshakes, two congestion controllers competing for one link, two NAT mappings, and a second port that
   records do not express. Advantage: no fork of the libp2p library and no libp2p formats frozen into ethp2p.
9. Broken: the secp256k1 identity key, the P-256 certificate key, both ECDSA signature formats, and the stateless
   reset tokens derived from the identity key. Probably post-quantum already: the key exchange, if Go's default
   `X25519MLKEM768` is negotiated. The certificate format is shared with libp2p, so a new identity scheme must be one
   libp2p also accepts, or the two stacks can no longer share a connection.

## Terms introduced

- **Application protocol name (ALPN)** - the name that the TLS handshake negotiates for a connection; ethp2p uses
  `ethp2p_0` for a connection that carries both ethp2p and libp2p.
- **Channel** - in ethp2p broadcast, a subscription for one type of object with one coding scheme.
- **Classification** - the rule that assigns an incoming stream on a shared connection to libp2p (first byte `0x13`,
  bidirectional) or to ethp2p (everything else).
- **Control plane** - the planned fifth layer of ethp2p that would schedule bandwidth by slot phase and coordinate the
  execution and consensus clients; not implemented.
- **Control protocol** - ethp2p's protocol 0, carrying one `HELLO` and at most one `GOAWAY` on a unidirectional stream
  from each side.
- **Control violation** - any breach of the control protocol's rules, which closes the view with `ControlViolation`.
- **Duplicate rule** - ethp2p's rule for two views between the same peers: in opposite directions the view dialed by
  the lower peer ID survives, in the same direction the newer one.
- **ethp2p** - a network stack for Ethereum built on QUIC, with erasure-coded broadcast, developed by the EF P2P team
  (reference implementation `ethp2p/ethp2p` in Go).
- **Family** - on ethp2p's main branch, a set of protocols registered and announced together; broadcast is family 1.
- **Frame** - the unit of data on an ethp2p stream: `uvarint(type) || uvarint(length) || payload`.
- **`GOAWAY`** - the control-protocol frame that gives the stack code for which a view is closing.
- **`HELLO`** - the first control-protocol frame, listing the families or protocols a node serves and optionally its
  ENR.
- **Kind** - on the single-protocol branch, the number that broadcast writes after the stream header to classify its
  own streams (control 1, session 2, chunk 3).
- **Legacy peer** - a peer that negotiated the ALPN name `libp2p`, so the connection has no ethp2p view.
- **minp2p** - an intermediate plan (August 2026) for a minimal stack that stays wire-compatible with libp2p;
  superseded by the shared-connection design.
- **Outcome code** - the code carried in every ethp2p stream reset and connection close, encoded as
  `value << 1 | namespace` with a stack and a protocol namespace.
- **Peer ID** - the identity multihash of a node's public key in libp2p's protobuf form; 39 bytes for secp256k1.
- **Shared protocols** - the intersection of the protocols two peers list in their `HELLO` messages, plus control,
  computed once per view.
- **Stateless reset** - a QUIC packet that ends a connection the sender no longer has; ethp2p derives its key from the
  identity key so that a restarted node can still send it.
- **Store-and-forward** - a dissemination method in which each node receives and validates a whole message before it
  forwards it.
- **Stream credit** - the number of streams a QUIC peer may open, returned only when a stream finishes at both ends;
  ethp2p's only back-pressure mechanism.
- **Stream header** - the uvarint number or numbers at the start of every ethp2p stream that name its protocol.
- **View** - one stack's use of a shared QUIC connection; an `ethp2p_0` connection has an ethp2p view and a libp2p
  view.

## Sources and further reading

- ethp2p repository: <https://github.com/ethp2p/ethp2p> - main branch at commit `63111f76` (19 October 2026). Read
  `specs/001-ethp2p.md` first for the architecture and the design comments marked "MISSING from design doc", then the
  package documentation in `doc.go` and `transport/doc.go`. Copies: `sources/_clones/ethp2p/`,
  `sources/raw/ethp2p/main-specs/`.
- Architecture document: <https://github.com/ethp2p/ethp2p/blob/main/specs/001-ethp2p.md> - the five layers, the
  critique of gossipsub, the plans for peering, privacy and the control plane.
- Branch specifications of 21 October 2026 (branch `raulk/site`, unmerged), copied in
  `sources/raw/ethp2p/site-branch-specs/` - the most exact description of identity, QUIC and TLS, streams, connection
  lifecycle, libp2p compatibility, outcome codes and the control protocol, each with failure modes and rationale.
- Issue #19, "wire- and API-level libp2p compatibility (QUIC only)": <https://github.com/ethp2p/ethp2p/issues/19> -
  the minp2p plan and the comment that led to numeric stream headers.
- Issue #12, "Plan for week 33": <https://github.com/ethp2p/ethp2p/issues/12> - netspecs, builder-signed chunks, the
  Prysm canary.
- Pull request #27: <https://github.com/ethp2p/ethp2p/pull/27> - lands the stack on the shared transport and removes
  the old layers; its description contains the first published simulation numbers (discussed in Chapter 33).
- consensus-specs PR #5330, "Mandate QUIC as primary transport": <https://github.com/ethereum/consensus-specs/pull/5330>.
- devp2p PR #276, "ethp2p QUIC transport" for the execution layer: <https://github.com/ethereum/devp2p/pull/276>.
- EIP-7870, hardware and bandwidth recommendations: <https://eips.ethereum.org/EIPS/eip-7870>.
- Ports: <https://github.com/blockblaz/zig-ethp2p> (Zig) and <https://github.com/lambdaclass/ethp2p-rs> (Rust); the
  ethlambda integration plan is copied in `sources/raw/ethp2p/other-impls/`.
- ProbeLab, "Number Duplicate Messages in Ethereum's Gossipsub Network" (2024):
  <https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921> - the duplicate model and
  measurement used in Section 32.1.
- Lean Week Cambridge 2025, session pq1-15 "P2P Performance" (summary generated in part with AI), in
  `sources/raw/ethp2p/lean/`; video <https://youtu.be/5wBbofSUEfg>.
- P2P breakout call 8, 9 September 2026 - presentation of the shared-endpoint design; transcript in
  `sources/raw/ethp2p/external/pm_p2p-call-08_2026-09-09_transcript.txt`.
- The strawmap: <https://strawmap.org> - for "ethp2p unification" in L*.

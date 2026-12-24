# Chapter 32. ethp2p I: a network stack built for Ethereum

> **In one paragraph.** The consensus layer moves every block, vote and blob through libp2p and gossipsub, a
> general-purpose stack designed for workloads that nobody knew in advance. Ethereum's workload is known: objects of
> predictable size, on a fixed schedule, with hard deadlines. ethp2p is a new stack, written by the Ethereum
> Foundation's P2P team, that is built around that workload. This chapter explains what its authors think is wrong
> with libp2p and gossipsub, how ethp2p is layered, and how its lower half works byte by byte: QUIC, identity, stream
> headers, the `HELLO` message and the rules for closing. It separates sharply what is code, what is specification,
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

The second complaint is duplicates. In a mesh of degree k, each node receives a message once over the link that delivers
it first, and the other links carry copies it does not need. ProbeLab's first model predicted (k − 2) / 2 = 3 duplicates
per message for k = 8. Their measurement on the Holesky test network in 2024 found the expected 3 duplicates for 54 % of
blocks, with a tail of up to 34-40 copies (ethresear.ch post 19921). Later replies in the same thread disputed the
model: one measurement found a median of 7 duplicates for blocks, and a corrected count gives k − 2 = 6 duplicates
received per node. For a 2 MiB payload, 3 to 6 duplicates are 6-12 MiB of wasted download per node. Gossipsub v1.2 added
the `IDONTWANT` message to suppress them, but a client team measured no bandwidth gain on its nodes in December 2024: by
the time the `IDONTWANT` arrives, the copies are already on the wire (Chapter 20).

The third complaint concerns the opposite end of the size scale. An attestation is small: about 190 bytes after
compression. Its gossipsub topic name, for example `/eth2/<8 hex digits>/beacon_attestation_12/ssz_snappy`, is 47
bytes and travels with every message. 47 / 190 ≈ 25 %, which is the figure the ethp2p author gave at a workshop in
Cambridge in October 2025; the ethp2p specification says 27 %. The overhead pays for nothing that Ethereum needs,
because every node knows in advance which topics exist.

None of these problems is new; Chapters 19, 20 and 23 have met all three. What is new is the answer. Most of the
community's effort went into improving gossipsub: `IDONTWANT`, partial messages, batch publishing. ethp2p takes the
other road. It asks what a network stack would look like if it were designed for Ethereum's workload from the first
line, and it builds one. Two other candidates appeared in 2026 and keep libp2p's connections. Waggle is a messaging
protocol for objects made of pieces, which runs beside gossipsub (Chapter 34); it was merged into
`ethereum/network-specs` as an experimental specification on 11 December 2026. SEACAST is a dissemination schedule for
large objects with bindings onto gossipsub, Waggle and a libp2p stream of its own (Chapter 35). ethp2p's repository does
not mention Waggle (23 December 2026).

## 32.2 The critique, point by point

ethp2p lives in the GitHub repository `ethp2p/ethp2p`. It is written in Go, led by Raúl Kripalani of the Ethereum
Foundation's P2P team, and was published on 29 March 2026. Its specifications and its issue tracker state the
critique of libp2p and gossipsub in the authors' own words. We collect it here, because each point explains a later
design choice. The quotations from `specs/` come from the design documents of March 2026; a rewrite of 7 December 2026
replaced those files (Section 32.3).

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
client runs one of them. Its gossipsub has years of attack analysis and a scoring system (Chapter 20); ethp2p has no
scoring of its own. Many of the problems above are being repaired inside gossipsub: partial messages already carry
data-availability cells (Chapter 23), and several proposals on the 2026 P2P calls add chunking and coding to gossipsub
itself (Chapter 33). And a new stack starts with one implementation, which is the opposite of client diversity, the
third of the book's four constraints.

> **Design decision: a purpose-built stack instead of evolving libp2p**
>
> - **The question.** Ethereum's consensus layer has run on libp2p since its genesis in December 2020. When its
>   limits became visible (duplicates, latency of large objects, control overhead), should Ethereum repair libp2p and
>   gossipsub, or build a stack of its own? The question was posed openly in 2025 and 2026.
> - **The options.** (a) Evolve gossipsub inside libp2p: `IDONTWANT` (v1.2), partial messages, batch publishing,
>   chunked or coded variants of gossipsub. (b) A minimal stack that stays wire-compatible with libp2p ("minp2p",
>   issue #19), so that gossipsub keeps working on it. (c) A stack designed for Ethereum ("EP2P" in the Cambridge
>   talk of October 2025), which can share a connection with libp2p during a transition.
> - **The choice and the reason.** The ethp2p authors chose (c). Their argument: the workload is known, so the stack
>   can use what it knows. Slots, sizes and deadlines are predictable, and a stack that is told about them can schedule
>   traffic and drop dead objects. The first README called this "vertical integration" and "mechanical sympathy":
>   "There is no plug'n'play modularity: each layer's design deliberately compounds with the next."
> - **If we had chosen differently.** With (a), every client keeps its library and its tested scoring, and changes
>   arrive one extension at a time. But some limits stay: no cancellation of a write in progress, a protocol name on
>   every stream, no datagrams, no slot awareness. With (b), compatibility would be easy, but most of libp2p's design
>   would remain. Option (c) pays the highest price: a second stack to specify, implement in every client language,
>   audit and attack-test. Today it has one implementation.
> - **Status.** Proposed. ethp2p is a published design with a reference implementation; no Ethereum specification,
>   EIP or fork includes it (23 December 2026). Waggle and SEACAST (Chapters 34 and 35) are Proposed as well.

## 32.3 The design in layers

The first architecture document, `specs/001-ethp2p.md` of March 2026, drew five layers: transport, peering,
broadcast, privacy and control. Only the lower parts had code. On 7 December 2026 the authors merged pull request #30,
"ethp2p v2": a rewrite of the Go code, and 27 short "engineering notes" in place of the old specifications. Each note
is marked `shipped` (the behaviour is in the code and tested) or `proposal` (not implemented). This chapter describes
the repository as it stood on 23 December 2026 (commit `22d4397`): 20 notes are `shipped`, 7 are `proposal`.
"Shipped" is the authors' word for code in the reference implementation. It does not mean that any Ethereum network
runs it.

The overview note splits the stack into six layers and leaves three things to the consensus client: the clock, the
choice of peers and the eviction of peers.

```mermaid
flowchart TD
    CC(["consensus client<br/>clock, peer choice,<br/>eviction"])
    A["<b>adoption</b><br/>peer book,<br/>libp2p facade"]
    W["<b>workloads</b><br/>broadcast, RPC,<br/>reconciliation, XOR-PIR"]
    S["<b>scheduling</b><br/>consensus spans,<br/>uplink budget"]
    C["<b>core stack</b><br/>HELLO, admission,<br/>stream multiplexing"]
    T["<b>transport and identity</b><br/>QUIC v1, TLS 1.3,<br/>hybrid keys, ENR"]
    F["<b>wire framing</b><br/>varint headers, frames,<br/>outcome codes"]
    CC --- A --- W --- S --- C --- T --- F
```

The picture shows the layers from the top, under the consensus client that uses them. Table 32.1 says what each one
has and what it lacks.

Table 32.1 - The layers of ethp2p in the reference code (23 December 2026)

| Layer | In the Go code | Only a proposal, or absent |
|---|---|---|
| Wire framing | protocol prefix, length-delimited frames, outcome codes | - |
| Transport and identity | QUIC v1, TLS 1.3, hybrid `X25519MLKEM768`, datagrams, ENR | 0-RTT (disabled), TCP fallback, other congestion control, post-quantum identity |
| Core stack | `HELLO`, admission, duplicate rule, lifecycle events | - |
| Scheduling | spans with deadlines, stream priorities, uplink budget | coordination with the execution client |
| Workloads | broadcast (whole object, Reed-Solomon), request/response, set reconciliation, private column pull | two-dimensional Reed-Solomon, anonymous broadcast |
| Adoption | shared socket with libp2p, a libp2p host facade for unchanged gossipsub, peer book and planner | discv5, a Prysm adapter, execution payloads over Reed-Solomon |

The repository holds three Go modules (Go 1.27, `quic-go` 0.64.1): the core stack, which has no `go-libp2p`
dependency, the bridge to stock `go-libp2p` in `compat/libp2p`, and the simulator in `sim`.

A note on sources before we go down the stack. The notes are design notes, not a protocol specification that a second
team could implement alone. The Reed-Solomon note says so itself: it "does not specify the parity construction", so an
independent implementation cannot yet reproduce a commitment. Where a note and the code differ, the code decides.
Everything written before 7 December, including `specs/001` to `004`, describes a wire format that no longer exists.
Chapter 33 describes the broadcast layer in its present form and mentions the older one only where it explains a choice.

## 32.4 The transport: QUIC and nothing else

### 32.4.1 Why QUIC carries the design

Section 32.1 showed that a large object should travel as many small pieces, each forwarded as soon as it arrives.
That needs a transport in which many independent transfers run side by side without blocking each other. TCP cannot
do this alone: it delivers one ordered byte stream, so one lost packet stops every message behind it (head-of-line
blocking, Chapter 6). libp2p adds a multiplexer (yamux or mplex) on top of TCP, but the multiplexed streams still share
TCP's single ordered stream underneath.

**QUIC** (RFC 9000) is a transport protocol over UDP with built-in encryption (TLS 1.3) and native streams. Chapter 6
explains it; five of its properties carry ethp2p's design:

- **Independent streams.** A lost packet delays only the streams whose bytes it carried.
- **Unidirectional streams.** A stream can be one-way. It needs no answer, and two peers can open one at the same time
  without a rule to decide who goes first.
- **Stream credit.** A receiver tells the sender how many streams it may open (`MAX_STREAMS`) and how many bytes it
  may send on each stream and on the whole connection (the receive windows). We call the stream allowance **stream
  credit**.
- **Resets with codes.** Either side can abort one stream with `RESET_STREAM` or ask the other to stop with
  `STOP_SENDING`, each carrying an application error code, without touching other streams.
- **Datagrams** (RFC 9221). Encrypted messages outside any stream. QUIC never retransmits them.

ethp2p uses one QUIC stream per piece of a broadcast object, so a receiver that already has the piece can stop that one
stream after reading its header and before the data arrives.

### 32.4.2 The parameters

The code (`transport/config.go`) has two profiles: `Interop`, for real networks, and `Shadow`, for the Shadow network
simulator.

Table 32.2 - QUIC and TLS parameters of the ethp2p reference implementation (23 December 2026)

| Parameter | `Interop` | `Shadow` |
|---|---|---|
| QUIC version | 1 only | 1 only |
| TLS | 1.3 only; no session tickets, resumption or 0-RTT | same |
| Application protocol names (ALPN) | `ethp2p_0p`, `ethp2p_0d`, and `libp2p` beside them on a shared socket | same |
| Datagrams, partial-delivery reset | on | on |
| Incoming streams, bidirectional / unidirectional | 256 / 256 | 16,384 / 16,384 |
| Maximum receive window per stream / connection | 10 MiB / 15 MiB | library defaults |
| Keep-alive / idle timeout | 15 s / 30 s | none / 365 days |
| Path MTU discovery | on | off |

Three entries need explanation.

**QUIC version 1 only.** QUIC can negotiate versions, but libp2p's QUIC transport rejects every version except 1.
Section 32.5 shows that ethp2p shares its connections with libp2p, so a connection must be one that libp2p accepts.

**No 0-RTT, no resumption.** TLS 1.3 can resume an earlier session and send data in the first packet (0-RTT). ethp2p
disables this, "so every connection completes full identity verification".

**256 streams of each type.** Stock libp2p allows 256 bidirectional and only 5 unidirectional streams, because it
never opens unidirectional ones. ethp2p opens unidirectional streams for broadcast.

> **Example.** How much can one peer make your node buffer? Under `Interop`, the streams of a connection share a
> receive window of at most 15 MiB, whatever their number. With 100 peers, the theoretical worst case is 1,500 MiB of
> receive buffers. In practice a window starts small and grows only when data flows, so an idle peer costs little.

One limit is inherited from the library. `quic-go` 0.64.1 has one congestion controller, Reno, and it cuts its sending
rate sharply after a loss. In the authors' own test with 2 % random packet loss and two lost neighbours, 64 KiB and
256 KiB objects arrived in all 27 cases, but a 2 MiB object met its 4 s deadline in only 6 of 27. Other congestion
controllers (CUBIC, BBRv3) are listed as future work.

### 32.4.3 Priorities and the stateless reset

A node that sends 32 pieces of a block at once must decide which bytes leave first. QUIC does not fix this; the sender
chooses. RFC 9218 gives each stream an **urgency** from 0 (most urgent) to 7 and a flag **incremental**. An
incremental stream takes turns with others of the same urgency, packet by packet. A non-incremental stream is sent to
its end before the next one starts.

```text
4 pieces of 128 KiB, one link of 25 Mbit/s: one piece takes 42 ms alone

incremental       packets of all 4 take turns:  first whole piece at 168 ms
non-incremental   one piece after the other:    first whole piece at  42 ms
```

A relay can forward a piece only when it has the whole piece, so ethp2p marks every stream non-incremental. The
authors measured in simulation that the library's default, incremental, delayed the check of the first piece about
8 times. The urgency of a stream follows the current phase of the slot (Section 32.10). In the code this holds for
objects that the node publishes itself; a relayed piece has the fixed priority of its topic (Section 33.4.5).

A **stateless reset** is a QUIC packet that tells a peer "I no longer have this connection". It must carry a token
that only the real endpoint can compute. ethp2p derives the token key from the node's identity key: HKDF-SHA256 over
the private key bytes with the info string `ethp2p stateless reset`, 32 bytes of output. So a node that restarts can
still compute the tokens of its old connections, and it ends them within one round trip.

> **Design decision: QUIC only, with no transport abstraction**
>
> - **The question.** Should ethp2p, like libp2p, hide its transport behind an interface, so that TCP, QUIC,
>   WebSocket and WebRTC can be exchanged? Or should it build directly on one transport?
> - **The options.** (a) A libp2p-style abstraction over several transports. (b) QUIC only, with a degraded TCP
>   fallback for networks that block UDP. (c) QUIC only, nothing else.
> - **The choice and the reason.** The design of March 2026 wanted (b); the code and the notes of December implement
>   (c) and no longer plan a fallback. The first design text stated the argument: "we do not abstract over transports
>   in the libp2p sense". Deadlines, priorities, stream resets and datagrams are used directly, and an abstraction
>   would hide them.
> - **If we had chosen differently.** With (a), ethp2p would run wherever libp2p runs, including on networks that
>   block UDP. But the broadcast layer could rely only on what every transport offers: no cheap unidirectional
>   streams, no per-stream reset before the data arrives, no datagrams. With (c), a node behind a firewall that blocks
>   UDP cannot use ethp2p. On the consensus layer this costs less than it did: QUIC has been the primary libp2p
>   transport in the specification since July 2026 and is mandatory from Glamsterdam, and the retirement of TCP with
>   Noise is planned for the fork after it (P2P call #13, 16 December 2026).
> - **Status.** QUIC v1: implemented in the reference code. TCP fallback: dropped from the design.

## 32.5 One connection, two stacks

### 32.5.1 The problem of transition

No network replaces its stack in one day. For years, most peers of an ethp2p node would speak only libp2p, and even
two ethp2p nodes would still need libp2p for what they have not moved. The obvious solution is two networks: one
libp2p connection and one ethp2p connection per peer, on two ports. This is what the two lean clients did in their
experiments (Section 32.12): ethp2p on the libp2p QUIC port plus one.

Two connections per peer cost two handshakes, two congestion controllers that compete for the same link without
knowing of each other, and two NAT mappings that both must stay alive. They also need a second port in every node
record. ethp2p therefore shares **one UDP socket and one QUIC connection** with libp2p.

### 32.5.2 Application protocol names and the first byte

The TLS handshake inside QUIC negotiates an **application protocol name** through ALPN (Application-Layer Protocol
Negotiation): the dialer offers a list, the listener picks one. libp2p uses the name `libp2p`. ethp2p adds two names,
which say that the connection carries both stacks and how they divide the streams.

Table 32.3 - Connection forms by negotiated application protocol name

| Negotiated name | Bidirectional streams | Unidirectional streams and datagrams |
|---|---|---|
| `ethp2p_0p` ("prefix") | first byte `0x13`: libp2p; any other first byte: ethp2p | ethp2p only |
| `ethp2p_0d` ("direction") | libp2p only | ethp2p only |
| `libp2p` | libp2p only | none; the peer is a **legacy peer** |

Under `ethp2p_0p`, how does the receiver know which stack owns a new bidirectional stream? The answer uses one byte.
Every libp2p stream starts with multistream-select, whose first message is the protocol header `/multistream/1.0.0\n`
with a one-byte length prefix:

```text
13                       length: 19 bytes follow
2f 6d 75 6c 74 69 73 74  "/multist"
72 65 61 6d 2f 31 2e 30  "ream/1.0"
2e 30 0a                 ".0\n"
```

So the first byte of every libp2p stream is `0x13` (19). ethp2p reserves the number 19 and never uses it as a protocol
number. Every ethp2p stream begins with a protocol number (Section 32.7), so no ethp2p stream begins with `0x13`. The
receiver hands a stream that starts with `0x13` to libp2p with that byte unread. The first byte must arrive within
5 s, and at most 4 streams per direction may wait for it at the same time on one connection.

Under `ethp2p_0d` no byte is inspected: the direction of the stream decides. The price is that ethp2p cannot open any
bidirectional stream there, so request/response, set reconciliation, the private column pull and the libp2p facade of
Section 32.5.3 do not work. The mode is for a node that only broadcasts.

```mermaid
sequenceDiagram
    participant A as Alice (ethp2p + libp2p)
    participant B as Bob (ethp2p + libp2p)
    A->>B: QUIC + TLS 1.3, ALPN offer [0p, 0d, libp2p]
    B-->>A: ALPN chosen: ethp2p_0p
    A->>B: uni stream: 00 ... (HELLO, then FIN)
    B->>A: uni stream: 00 ... (HELLO, then FIN)
    A->>B: bidi stream: 13 "/multistream/1.0.0\n" ...
    Note right of B: belongs to libp2p
    A->>B: uni stream: 01 02 ... (broadcast piece)
    Note right of B: belongs to ethp2p
```

The first two arrows are the handshake ("0p" and "0d" stand for `ethp2p_0p` and `ethp2p_0d`). After it, every stream
starts with the bytes shown.

libp2p sees the connection only after ethp2p has admitted the peer (Section 32.8), so a refused peer never enters a
gossipsub mesh. The two stacks share fate unevenly. When libp2p closes or prunes the peer, only its logical handle
goes away, and ethp2p's streams keep flowing. When ethp2p closes, the whole QUIC connection ends. When an ethp2p node
has no room for more native peers, it offers `libp2p` alone, so legacy connectivity continues.

> **Example.** Bob runs an ethp2p node. Carol runs a stock libp2p client. Bob dials Carol with the offer
> `[ethp2p_0p, ethp2p_0d, libp2p]`. Carol's TLS stack knows only `libp2p` and picks it. Bob's dial returns
> `ErrDialLegacyPeer`, his libp2p host takes the connection, and his peer book records Carol as legacy only. Bob and
> Carol exchange gossipsub messages as before.

### 32.5.3 Running gossipsub over ethp2p

Sharing a connection keeps two parsers. The December code adds a further step: a **host facade**, a small object that
looks like a libp2p host to the programs above it and uses ethp2p streams below. Unchanged gossipsub and unchanged
request/response handlers run on it. Each stream carries the facade's protocol number, then the old libp2p protocol
name once, with its length, and then the data, with no echo and no multistream-select.

The cost: both peers must run the facade with the same number, over `ethp2p_0p`. A stock libp2p node cannot read such
a stream. The facade is for moving a node's topics one peer at a time, with gossipsub and its scoring intact.

The earlier code of October 2026 needed a fork of `go-libp2p` to share a connection. The December code uses stock
`go-libp2p` 0.51.0 with no fork.

> **Design decision: share the QUIC connection with libp2p**
>
> - **The question.** How does an ethp2p node talk to peers during the years in which libp2p is still needed?
> - **The options.** (a) "minp2p" (issue #19, 19 August 2026): a minimal stack that is wire-compatible with libp2p.
>   (b) A separate ethp2p network on its own port, beside libp2p. (c) One connection for both, told apart by the ALPN
>   name and the streams.
> - **The choice and the reason.** (c): one handshake, one congestion controller, one set of NAT mappings, and neither
>   stack can reset the other's streams. The step from (a) to (c) came from a co-author's comment on issue #19: if ALPN
>   already separates the stacks, "we can drop multistream select entirely and use a new protocol select method which
>   can just have a simple <uint protocol id> as the first bytes on the stream."
> - **If we had chosen differently.** With (a), ethp2p would have kept multistream-select on every stream. With (b),
>   every node pair would hold two connections, each with its own congestion controller; during the burst at the start
>   of a slot, both would probe for the full link and overshoot it together. A second port would also need a new entry
>   in node records. In favour of (b): it freezes no libp2p format into ethp2p.
> - **Status.** Implemented in the reference code (23 December 2026). Not deployed on any network.

## 32.6 Identity: one key, two formats it inherits

### 32.6.1 The key and the peer ID

Every node in Ethereum already has a long-lived secp256k1 key. On the execution layer it is the devp2p node key
(Chapter 8); on the consensus layer it is the libp2p identity key, and its public half is in the node's Ethereum Node
Record (ENR, Chapter 8). ethp2p uses the same kind of key.

From the key, ethp2p derives a **peer ID** exactly as libp2p does: the identity multihash of the public key in
libp2p's protobuf form. For secp256k1 the result is 39 bytes. For the private key 1:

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

1 + 1 + 2 + 2 + 33 = 39 bytes.

### 32.6.2 Authentication inside the TLS handshake

ethp2p authenticates peers with **libp2p's TLS certificate format, unchanged**. Each node creates a self-signed X.509
certificate for a fresh P-256 key. The certificate carries an extension with the object identifier
`1.3.6.1.4.1.53594.1.1`, which holds the node's secp256k1 public key and that key's signature over the string
`"libp2p-tls-handshake:"` followed by the certificate's public key. So the identity key signs one thing only: the
statement "this throwaway TLS key speaks for me". There is no authority that signs certificates. Each side checks the
extension and the signature, and a dialer that expects a particular peer compares the peer ID. Both sides present a
certificate, so both are authenticated before any stream exists. A stock libp2p node can therefore authenticate an
ethp2p node with no extra step.

### 32.6.3 Records add addresses, never identity

ethp2p reads and writes ENRs (EIP-778) with its own `enr` package, under the `v4` identity scheme and the 300-byte
limit. A dial takes a record and tries its QUIC addresses, IPv4 before IPv6. A record may carry one new key,
`"ethp2p"`: one byte that says which of the two ethp2p names the node accepts (1, 2, or 3 for both). Each side may
send its current record in `HELLO` (Section 32.8).

A record received in `HELLO` must name the peer that TLS authenticated, or the connection is closed. "The record adds
addresses and capability bits and never establishes identity", because anyone can replay another node's record.

> **Design decision: what to keep from devp2p and from libp2p**
>
> - **The question.** A new stack needs an identity scheme, a record format and a handshake. Ethereum already has two
>   of each. Which parts should ethp2p inherit?
> - **The options.** (a) Invent new formats. (b) Take the execution layer's new drafts: a certificate whose hash is
>   published in the record. (c) Take libp2p's: peer ID, certificate extension, multistream-select. (d) Mix: the key
>   and record of both worlds, the certificate from libp2p, nothing of multistream-select.
> - **The choice and the reason.** (d). secp256k1 and the ENR because every node already has them. The libp2p
>   certificate because sharing connections (Section 32.5) requires that a stock libp2p peer can authenticate an
>   ethp2p listener. multistream-select was dropped from native streams (Section 32.7).
> - **If we had chosen differently.** With (a), every node would need a second identity and a second record. With (b),
>   one handshake could serve both layers, but connection sharing with libp2p would break. The price of (d): ethp2p
>   freezes libp2p's certificate format and QUIC version 1 into its own design.
> - **Status.** Implemented in the reference code. The execution layer's draft for node-to-node QUIC (network-specs
>   pull request #340, open on 23 December 2026) takes a different road: ML-DSA-44 certificates and the name
>   `ethp2p/1`. The two designs do not meet yet.

## 32.7 Streams without negotiation

### 32.7.1 The problem: a string per stream

On a libp2p connection, every new stream negotiates its protocol by name. Take a consensus-layer request for the
`Status` message. The opener writes:

```text
13 "/multistream/1.0.0\n"                                1 + 19 = 20 bytes
2b "/eth2/beacon_chain/req/status/2/ssz_snappy\n"         1 + 43 = 44 bytes
```

The other side echoes both lines (or answers `na`). That is 64 bytes in each direction. In the strict form it is also
one round trip before the first useful byte; go-libp2p's "lazy" mode sends the names with the first data, which saves
the wait but not the bytes.

The December notes are frank about how much this matters. On a 128 KiB piece, 64 bytes are under 0.1 % of the stream.
The case for a number instead of a name rests on a short header that a receiver can route on without allocating
memory, and on knowing the shared set of protocols before a peer is admitted.

### 32.7.2 The stream header

Every ethp2p stream and datagram begins with the **protocol number**: an unsigned varint (uvarint, Chapter 3) of 1 to
5 bytes, at most 2^32 − 1, in its minimal form. Below 128 it is one byte.

```text
stream or datagram = uvarint(protocol) || bytes of that protocol

00        control: HELLO
01        broadcast
13 ...    never a protocol: a libp2p stream
others    assigned by the deployment (request/response, reconciliation,
          column pull, libp2p facade); both sides must use the same numbers
```

A stream for a protocol that the two peers do not share is reset with code 9 (`UnsupportedProtocol`). A bad header is
reset with code 8 (`BadHeader`). At most 4 headers are read at once per direction, each within 5 s. Behind that, each
peer and protocol has a queue of at most 256 unread unidirectional and 64 unread bidirectional streams; a stream that
does not fit is reset with code 10 (`Closing`).

Two older formats exist in the wild, and neither is current. From March to August 2026 each stream started with a
protobuf `Selector` message under the ALPN name `eth-ec-broadcast`. From August to October the header was two numbers,
a family and a protocol, under `ethp2p_0`.

### 32.7.3 Frames

After the header, a protocol usually sends **frames**:

```text
frame = uvarint(type) || uvarint(length) || payload
```

Each protocol numbers its own frame types and sets a byte limit for each. The receiver compares the length with the
limit before it allocates memory.

### 32.7.4 Announcing and sharing protocols

If streams carry no names, how does a node know what the peer understands? Each side lists, once per connection, the
protocol numbers it serves, in its `HELLO` message (Section 32.8). Both sides intersect the two lists. The result is
the set of **shared protocols**, and no further message is needed.

```text
A lists {1, 2, 3}:  00 01 05 0a 03 01 02 03
B lists {1, 3, 7}:  00 01 05 0a 03 01 03 07
                    |  |  |  |  |  \--- the three numbers
                    |  |  |  |  \------ length of the packed list: 3
                    |  |  |  \--------- protobuf field 1, length-delimited
                    |  |  \------------ frame length: 5
                    |  \--------------- frame type 1: HELLO
                    \------------------ protocol 0: control
shared on both sides: {1, 3}
```

Table 32.4 - Protocol selection in libp2p and in ethp2p

| | libp2p multistream-select | ethp2p |
|---|---|---|
| When protocols are learned | on each stream (plus Identify for a list) | once per connection, in `HELLO` |
| Bytes on each stream | names, echoed back (about 64 each way for `Status`) | 1-5 |
| Unknown protocol | answer `na` | reset with code 9 |
| Cost at connection setup | none before the first stream | wait for the peer's `HELLO` |

> **Design decision: numeric protocol identifiers, announced once**
>
> - **The question.** How does the receiver of a new stream learn which protocol it carries?
> - **The options.** (a) multistream-select on every stream, as in libp2p. (b) A number on each stream, the list of
>   numbers exchanged once (proposed by a co-author in issue #19). (c) A family number and a protocol number (the code
>   of October 2026).
> - **The choice and the reason.** (b). A protocol is the only unit that is registered and announced; what a protocol
>   does inside, such as broadcast's kinds of stream, needs no help from the stack.
> - **If we had chosen differently.** With (a), no wait at setup and no registry of numbers, but a variable-length
>   string to buffer on every stream. With (c), the stack could queue each stream type of a protocol separately, but it
>   could not know which type must go first. Numbers have a price: only 0, 1 and 19 are fixed for everyone, so two
>   deployments that give one number to different protocols connect and then fail inside the protocol. The authors
>   have measured neither the setup wait nor the bytes saved.
> - **Status.** Implemented in the reference code (23 December 2026).

## 32.8 Opening and closing a connection

### 32.8.1 HELLO

Once the handshake has authenticated both peers, each side opens its first unidirectional stream, writes protocol 0
and one `HELLO` frame, and ends the stream. Neither waits for the other. No control stream stays open.

```protobuf
message Hello {
  repeated uint32 protocols = 1;  // ascending, <= 1024 entries, not 0, not 19
  optional bytes  enr       = 2;  // signed record, <= 300 bytes
}
```

A receiver rejects a frame above 16 KiB before it allocates memory. Unknown protobuf fields are skipped, so a later
version can add a field. Table 32.5 lists what goes wrong. There is no `GOAWAY` message: the reason for a close
travels as the code of QUIC's `CONNECTION_CLOSE` frame.

### 32.8.2 The order of admission and the duplicate rule

The order is fixed: handshake, a first capacity check, `HELLO`, record check, shared protocols, the application's own
admission function, and then the commit, where the peer limit and the duplicate rule apply. The checks run before the
duplicate rule, so a connection with a bad `HELLO` can never push out one that works.

Alice and Bob may dial each other at the same moment. Then each has two connections to the other, and both must agree
which one to keep. "Keep the first one that arrived" fails: the two dials arrive in opposite orders at the two ends.
ethp2p uses a rule that both sides compute from shared facts:

- If the two connections were dialed in **opposite directions**, keep the one dialed by the peer with the lower peer
  ID, compared byte by byte.
- If both were dialed in the **same direction** (one peer dialed twice), keep the newer one. A restarted node can so
  reconnect at once.

The other connection is closed with the code `Duplicate`.

What the stack does not decide is as important as what it decides. It does not choose whom to dial, when to retry or
how many peers to keep, beyond a limit that the application sets. A separate package, `peering`, offers a **peer
book**: a table that the client owns, with each peer's record, subnets, custody columns and score, and a function that
takes the table and the client's targets and returns which peers to dial and which to drop. It can require that the
chosen peers are in different autonomous systems and address ranges. It does no network work itself.

> **Design decision: the client owns peer management**
>
> - **The question.** Who scores, evicts and dials peers: the network library or the consensus client?
> - **The options.** (a) The library, as a libp2p host with its connection manager and gossipsub scores. (b) The
>   client, with the stack offering only facts and a planner.
> - **The choice and the reason.** (b). The peer-book note: when both manage peers, "their policies can conflict over
>   which peers stay connected". Issue #19 noted that Prysm already keeps its own peer management beside go-libp2p.
> - **If we had chosen differently.** With (a), each client would get one tested behaviour for free. With (b), each
>   client team writes and tunes its own scoring, and ethp2p's broadcast has no score of its own: an attacker is
>   handled only as well as the client's policy handles it.
> - **Status.** Implemented in the reference code; no client uses it.

### 32.8.3 Outcome codes

In libp2p, a stream reset carries no agreed meaning; the receiver cannot tell "I do not speak this protocol" from
"I am busy" from "you sent garbage". ethp2p gives every reset and every close an **outcome code**, in two namespaces:
codes of the stack and codes of the protocol that owns the stream. Both travel in the QUIC application error code, so
ethp2p puts the namespace in the lowest bit:

```text
wire_code = value << 1 | namespace        namespace 0 = stack, 1 = protocol
```

Table 32.5 - Stack outcome codes (`wire/wire.go`, 23 December 2026)

| Value | Wire code | Name | Meaning |
|---:|---:|---|---|
| 0 | 0 | `Unspecified` | no reason given |
| 1 | 2 | `Refused` | the receiver will not process this, or is full |
| 2 | 4 | `Timeout` | a deadline passed; for example no complete `HELLO` within 5 s |
| 8 | 16 | `BadHeader` | invalid stream header |
| 9 | 18 | `UnsupportedProtocol` | protocol not shared |
| 10 | 20 | `Closing` | the connection or the protocol's queue is closing or full |
| 11 | 22 | `ControlViolation` | a broken `HELLO`, or a record of another identity |
| 12 | 24 | `NoSharedProtocols` | the two lists have nothing in common |
| 13 | 26 | `Duplicate` | lost the duplicate rule |

A protocol code works the same way: broadcast's `Redundant` has value 1, so its wire code is 3, and its
`NotInterested` has value 2 and wire code 5.

### 32.8.4 Back-pressure

What should a node do when a peer sends faster than the node can process? The first mechanism is QUIC's own: a stream
that waits unread keeps its credit, so the peer cannot open more. The December code adds local limits on top: the
queues of Section 32.7.2, at most 32 handshakes in progress, and, in broadcast, at most 32 objects and 64 MiB waiting
for the application. A node that is full says so with a code (`Refused` or `Closing`) instead of dropping data
silently.

> **Design decision: stream credit plus small local queues**
>
> - **The question.** How does a busy receiver slow down a sender?
> - **The options.** (a) Only QUIC flow control: hold the credit and let the sender block. (b) Also bounded queues per
>   protocol, which reset what does not fit. (c) Explicit overload signals and capacity advertisements.
> - **The choice and the reason.** The code of October 2026 chose (a) strictly. The December code moved to (b): one
>   busy protocol on a shared connection must not be able to hold unbounded state. A full pending-handshake pool still
>   closes with `Unspecified`, "to avoid leaking load state".
> - **If we had chosen differently.** With (a), fewer rules, but one protocol that stops reading uses up the stream
>   credit of all the others. With (c), a sender could move its traffic to another peer quickly, but every peer, also
>   an attacker, would learn how loaded the node is. (b) does not remove the shared credit: an application that accepts
>   a stream and never drains it still takes credit from its neighbours.
> - **Status.** Implemented in the reference code (23 December 2026).

> **Design decision: versions in the application protocol name**
>
> - **The question.** How can the stack change later without breaking nodes that have not upgraded?
> - **The options.** (a) A new ALPN name for every change. (b) Unknown fields are ignored, and new ALPN names only for
>   changes of the framing or the handshake. (c) A version number inside each message.
> - **The choice and the reason.** (b). The code of October 2026 rejected every unknown field; the December decoder
>   skips them, "so a later version can add fields without a new ALPN". A protocol that needs versions uses a new
>   protocol number or its own first frame.
> - **If we had chosen differently.** With (a), a mismatch fails at once and visibly, but every small addition needs a
>   period with two names. With (b), an old node ignores a new field and the sender cannot tell. With (c), every
>   message pays for a version that almost never changes.
> - **Status.** Implemented in the reference code.

## 32.9 Above the streams: broadcast and the other workloads

Everything so far exists mainly to carry one protocol well: broadcast, protocol 1. Chapter 33 explains
it in depth. Here we give only its shape, so that the reader sees how it uses the stack and knows what changed in
December 2026.

**Erasure coding** turns a message into more pieces than needed, so that any large enough subset of the pieces is
enough to rebuild it. The Reed-Solomon scheme cuts an object into k = 16 data pieces and adds 16 parity pieces; any 16
of the 32 rebuild it. The pieces are the leaves of a Merkle tree (Chapter 3), and each piece travels with the 5 hashes
that prove it belongs to the root. A second scheme sends a small object whole.

Table 32.6 - Kinds of broadcast message; each starts with `01` and the kind

| Kind | Carried on | Content |
|---:|---|---|
| 0 | a long-lived unidirectional stream | `SUB` and `UNSUB` for a topic name |
| 1 | a unidirectional stream | one whole object |
| 2 | a unidirectional stream | one coded piece: a head, then the bytes |
| 3 | a datagram | `ENOUGH`: "stop, I have this object" |
| 4 | a datagram | two bitmaps: the pieces the sender has, and those it is receiving |

There are no more session streams: every piece stream describes itself. Its head carries the topic, the object's
identifier, the Merkle root, the scheme, the length, the parameters, an **evidence** field that the application fills,
and the piece's proof.

> **Example.** One piece of a 2 MiB object on topic `blocks`, with no evidence:
>
> ```text
> 01 02               broadcast, kind 2 (piece)
> 01                  frame type 1 (head)
> f6 01               length of the head: 246
> head                topic 7, object ID 32, root 32, scheme 1, length 4,
>                     parameters 5, evidence 1, proof 2 + 162 = 246 bytes
> body                2,097,152 / 16 = 131,072 bytes
> ```
>
> The overhead is 251 bytes on 131,072, or 0.19 %. Of it, 162 bytes are the proof: 2 bytes of piece number and
> 5 × 32 bytes of hashes.

A relay checks the proof and forwards the piece before it can rebuild the object, which is the pipelining of
Section 32.1. It can do this safely only if it knows that the root is the right one. The application decides that from
the evidence field, for example a signature over the root. A receiver that already has a piece stops the stream after
the head (`Redundant`). A receiver reserves each piece number for one sender at a time and tells its neighbours with
kind 4 which pieces it is already receiving, so that two neighbours do not send the same piece at once. When it has 16
pieces, it sends `ENOUGH`.

The authors report a simulation of 500 nodes with a 2 MiB object. The median delivery time was 1,649 ms, against
8,533 ms for stock gossipsub in the same set-up, and the 99th percentile 2,110 ms against 10,698 ms. These are the
authors' own measurements of their own code, in the Shadow simulator, with whole-message gossipsub and no erasure
coding on the other side. The notes also state a limit of the scheme: the Merkle root proves each piece, but nothing
proves that the pieces form one consistent code, so only the check of the rebuilt object catches a cheating origin.

The other workloads are new since 7 December, and each is small:

- **Request/response.** One bidirectional stream per call: method number, version, request, then response chunks, each
  with a status byte.
- **Set reconciliation.** Two peers find the difference of two sets, for example of transaction hashes, by exchanging
  8 bytes per expected difference (a BCH sketch, built on an error-correcting code).
- **Private column pull.** A node asks 4 peers for random-looking bit masks and combines the answers into the one data
  column it wants. No 3 of the 4 learn which column (private information retrieval).

## 32.10 Scheduling, and what is only proposed

### 32.10.1 Spans and budgets

The March design had a "control plane" that would know the slot. The December code turns this around: the client owns
the clock and tells the stack about it. The client opens a **span** for a slot and child spans for its phases. A span
has a deadline, an urgency from 0 to 7 and, if wanted, a byte budget. Every outbound operation takes the current span:
it waits for budget, opens its stream with the span's urgency, and gives up at the deadline. When the urgency of a
span changes, its streams in flight change with it.

Table 32.7 - Priority classes of ethp2p's scheduler

| Urgency | Workload |
|---:|---|
| 0 | beacon blocks and execution payloads |
| 1 | post-quantum aggregate proofs |
| 2 | attestations and sync committee votes |
| 4 | transaction and witness reconciliation |
| 5 | data availability sampling |
| 6 | history and backfill sync |
| 7 | background repair |

A limit is easy to overlook: urgency and budget order only what the local node sends. They do not slow down a peer,
and they do not reach the execution client's own network stack.

### 32.10.2 The proposals

Table 32.8 - The seven notes marked `proposal` (23 December 2026)

| Note | What it would add | Condition on which the authors would drop it |
|---|---|---|
| Discovery v5 | records found over a UDP socket of its own, fed into the peer book | if clients' existing discv5 can feed the book |
| Two-dimensional Reed-Solomon | coding across pieces and across objects | if it improves neither the 99th percentile nor the bytes by at least 10 % |
| Anonymous broadcast | a first hop through a relay, to hide which node published | if it cannot meet slot deadlines |
| Prysm adapter | Prysm's sync over the facade and Reed-Solomon, with no change to its engine | above 900 lines of code |
| Execution payloads over Reed-Solomon | the builder's signed bid commits to the Merkle root | if the bid does not bind the root |
| Fuzzing and allocation budgets | continuous tests of every parser | a single check is dropped if its environment causes repeated false failures |
| PQAI roadmap | post-quantum identity and the moves it needs | if it breaks home-staker deadlines |

**PQAI** is the authors' abbreviation for "Post-Quantum & AI" (Section 32.13). The privacy design of March, a two-hop
mixnet with rate-limiting nullifiers and cover traffic, survives only as the exploration in the third row. A node's own
attestations still leave from its own address today.

## 32.11 Three stacks side by side

The book has now described three network stacks for Ethereum: devp2p (Chapters 8-10), libp2p with gossipsub
(Chapters 17-20) and ethp2p. Table 32.9 compares them decision by decision.

Table 32.9 - devp2p, libp2p and ethp2p compared (23 December 2026)

| Decision | devp2p (execution layer) | libp2p + gossipsub (consensus layer) | ethp2p (reference code) |
|---|---|---|---|
| Transport | TCP | QUIC primary; TCP fallback | QUIC v1 only, sharing libp2p's socket and connection |
| Secure channel | RLPx: ECIES, AES-CTR frames, Keccak MAC | TLS 1.3 with libp2p certificate (QUIC); Noise (TCP) | the same TLS 1.3 certificate, hybrid key exchange |
| Identity | secp256k1 node key | libp2p peer ID | the same peer ID and key |
| Discovery | discv4, discv5, DNS lists | discv5 | none yet; the client supplies records |
| Protocol selection | `Hello` once per connection; message-ID ranges | multistream-select on every stream | `HELLO` once; a 1-5 byte number per stream |
| Multiplexing | none: one ordered stream | QUIC streams, or yamux over TCP | QUIC streams and datagrams |
| Error signalling | `Disconnect` with a reason code | resets without agreed meaning | a code on every reset and close |
| Dissemination | announce and pull | mesh (degree 8) plus lazy gossip | coded pieces, forwarded before reconstruction |
| Back-pressure | TCP flow control; client queues | client queues, drop when full | QUIC stream credit and bounded queues |
| Peer scoring | client-specific | gossipsub v1.1 scores | the client's job, with a peer book |
| Implementations | geth, Nethermind, Besu, Erigon, Reth and others | about eight libp2p implementations | one, in Go |

Two observations come out of the table. First, ethp2p's protocol selection is closer to devp2p than to libp2p:
devp2p's `Hello` also lists capabilities once, and both sides compute the shared set. Second, ethp2p's lower half is
mostly libp2p's: the same QUIC version, certificate, peer ID and key.

> **Common mistake.** "ethp2p" now names several things. It is the Go stack of this chapter. It is also in the name of
> the ALPN token `ethp2p/1` of the execution layer's QUIC draft (network-specs pull request #340, opened by another
> group), which shares no wire format with the Go stack. That draft grew from Felix Lange's pull request #276, "ethp2p
> QUIC transport". Its browser part was merged on 8 December 2026 as `transport/webtransport.md` with the small
> protocol `webtx` for submitting transactions.

## 32.12 Implementations, lean clients and the roadmap

### 32.12.1 Who implements it

- **The Go reference**, `github.com/ethp2p/ethp2p`. Published on 29 March 2026 and rewritten on 7 December 2026. The
  code is now licensed Apache-2.0 or MIT, at the user's choice, and the notes are in the public domain (CC0).
- **zig-ethp2p** (`blockblaz/zig-ethp2p`), last changed on 14 July 2026, and **ethp2p-rs** (`lambdaclass/ethp2p-rs`),
  last changed on 24 July 2026. Both implement the format of spring 2026.

Neither port can talk to the current Go code. The wire format has changed twice since they were written.

### 32.12.2 Lean clients

The idea of ethp2p grew up beside the lean consensus effort (Chapters 29 and 30). At Lean Week in Cambridge on
4 October 2025, the session on P2P performance proposed a path "MinP2P (libp2p-compatible simplification) to EP2P
(Ethereum-specific)" and erasure-coded broadcast for the next lean devnet. The lean teams chose otherwise for their
devnets. The lean specification uses libp2p over QUIC with gossipsub.

Two lean clients built experimental ethp2p paths, both off by default:

- **zeam** (Zig) has an adapter enabled with the build flag `-Dethp2p=true`, present in its devnet-5 release snapshot
  of 21 July 2026. It runs on zig-ethp2p, on the libp2p QUIC port plus one.
- **ethlambda** (Rust) planned, on 24 June 2026, to run ethp2p-rs as "a parallel QUIC network alongside libp2p",
  and accepted for an isolated devnet that peers were not authenticated.

Both send every gossip message through libp2p and, in parallel, through erasure-coded broadcast. On the lean interop
call of 22 July 2026, the summary records that the two "have independent implementations interoping, but no benchmark
vs libp2p yet". The summaries are generated with machine help, and we could not confirm the claim from code.

### 32.12.3 The road to mainnet

There is no EIP for ethp2p and no fork includes it. Four facts mark its place on the road:

1. **The precondition shipped.** QUIC has been the mandatory, primary libp2p transport in the specification since
   6 July 2026 (consensus-specs pull request #5330).
2. **The first target is the execution payload.** Since ePBS (Chapter 16) separates the payload from the beacon block,
   a builder can sign a commitment that lets relays check each piece before they forward it. Issue #12 (August 2026)
   planned this, and it is now one of the proposal notes. Glamsterdam, which brings ePBS, is due on mainnet on
   26 January 2027.
3. **The post-quantum switch does not need it.** When ACDC #194 scheduled PQ Orbit for the fork Izar on 22 December
   2026 (Chapter 31, Section 31.6), no new P2P protocol was required: gossipsub as today is the base case, and
   improvements such as partial messages or Waggle stay optional.
4. **The strawmap places unification late.** The strawmap of 14 December 2026, the Ethereum Foundation's drawing of
   future forks, lists "p2p unification" in the execution-layer gossip row in the column L*, around the middle of 2029.
   The version of November called the same entry "ethp2p unification".

> **Status (23 December 2026).** ethp2p as an Ethereum protocol: Proposed. A rewritten stack with broadcast,
> request/response and libp2p coexistence runs in one Go implementation and in simulation. It is on no test network of
> the beacon chain or the execution layer, and in no scheduled fork. The older form runs experimentally, off by
> default, in two lean clients.

## 32.13 What changes in the post-quantum era

The December rewrite gave ethp2p a post-quantum position, which the March design did not have. Its notes use two
**regimes**, one setting for a whole deployment:

Table 32.10 - The two cryptographic regimes of ethp2p

| Setting | Classical | PQAI |
|---|---|---|
| TLS 1.3 key exchange | prefer `X25519MLKEM768`, allow `X25519` | require `X25519MLKEM768` on ethp2p connections |
| Hash of the Reed-Solomon tree | SHA-256 | Keccak-256 |
| Identity and records | secp256k1 | secp256k1, unchanged |

- **Key exchange is hybrid, on purpose.** A hybrid key exchange protects recorded traffic against later decryption by
  a quantum computer (Chapter 38). Topics of the two regimes reject each other's pieces.
- **Identity is still broken by a quantum computer.** secp256k1 and the P-256 certificate key are elliptic-curve keys.
  Shor's algorithm (Chapter 25) recovers the private key from a public key. The code has a primitive for a 32-byte
  commitment to a larger key, but nothing on the wire uses it, and a name `ethp2p_1pq` is only proposed.
- **Two constraints make it hard.** The certificate format is libp2p's, so a post-quantum identity must also be one
  that libp2p accepts, or connection sharing ends. And records are limited to 300 bytes, while no post-quantum
  signature fits in 300 bytes.

The objects matter too. The authors aim at post-quantum proofs of about 300 KB. PQ Orbit changes what is large: its
blocks carry the signatures themselves, up to 1,024 × 2,264 = 2,318,336 bytes (our arithmetic), which is the size
class of the payloads that ethp2p's benchmarks use. A single Orbit attestation is 2,408 bytes, more than the
1,152-byte datagram budget, so the plan to send attestations in datagrams does not fit it.

Chapter 38 (Secure channels and node identity after elliptic curves) treats the replacements.

## Summary

- ethp2p is a network stack for Ethereum written by the Ethereum Foundation's P2P team; its Go implementation was
  published on 29 March 2026 and rewritten on 7 December 2026, and it is a Proposed design, in no EIP and no fork.
- Its authors argue that gossipsub's store-and-forward makes latency grow with message size times hops, that its
  duplicates cannot be cancelled once a write starts, and that one treatment for every message wastes bytes.
- The transport is QUIC version 1 with TLS 1.3 and nothing else, with hybrid key exchange, datagrams, no 0-RTT and
  non-incremental stream priorities, so that a relay gets whole pieces early.
- ethp2p shares one UDP socket and one QUIC connection with libp2p: under `ethp2p_0p` the first byte `0x13` marks a
  libp2p stream, and under `ethp2p_0d` the direction of the stream decides.
- A host facade runs unchanged gossipsub and request/response over ethp2p streams, with stock `go-libp2p`.
- Identity reuses the secp256k1 key, the libp2p peer ID and the libp2p TLS certificate; an ENR in `HELLO` adds
  addresses but never decides identity.
- Every stream starts with a protocol number of 1-5 bytes, and each side announces its numbers once in `HELLO`;
  there is no standing control stream and no `GOAWAY`.
- Every reset and close carries an outcome code; back-pressure comes from stream credit and from small bounded queues.
- Broadcast sends whole objects or Reed-Solomon pieces, each on its own stream with its own proof, and uses datagrams
  to stop neighbours from sending what the node already has.
- The stack has no discovery and no peer scoring of its own, its identity is classical, and PQ Orbit, the scheduled
  post-quantum design, does not need it.

## Check yourself

1. A 1 MiB object crosses 5 hops of 100 Mbit/s with 50 ms latency per hop. Compute the delivery time with
   store-and-forward (one copy per hop) and with 64 pipelined chunks. Which term dominates in each case?
2. Bob's ethp2p node dials Carol, who runs a stock libp2p client. What does each side offer and choose in ALPN, and
   what happens to the connection?
3. Why can 19 never be a protocol number?
4. Alice's peer ID is lower than Bob's. Both dial each other at the same moment. Which connection survives, and why
   would "keep the first one that arrived" fail?
5. A node uses `ethp2p_0d`. Which workloads can it not run, and why?
6. Why does ethp2p send its 32 pieces one after the other and not packet by packet in turn? Both take the same time in
   total.
7. Why does ethp2p check the record in `HELLO` against the TLS identity, and what attack would succeed if it used the
   record's key as the peer's identity instead?
8. A relay forwards a piece before it has the whole object. Which two checks must pass first, and what still cannot be
   checked?
9. Which parts of ethp2p's cryptography does a quantum computer break, and which part is already post-quantum?

### Answers

1. One transfer: 1,048,576 × 8 = 8,388,608 bits / 100,000,000 bit/s = 0.084 s. Store-and-forward: 5 × (0.084 + 0.050)
   = 0.67 s. Pipelined: one chunk takes 0.084 / 64 = 0.0013 s, so 5 × (0.050 + 0.0013) + 0.084 = 0.34 s. In the first
   case the transfer time per hop and the latency both matter; in the second, latency dominates and the transfer time
   is paid once.
2. Bob offers `ethp2p_0p, ethp2p_0d, libp2p`; Carol knows only `libp2p` and chooses it. Bob's dial returns
   `ErrDialLegacyPeer`, his libp2p host takes the connection, and Bob records her as legacy only.
3. Every multistream-select stream begins with `0x13`, the length of `/multistream/1.0.0\n`. A header beginning with
   19 could not be told apart from a libp2p stream.
4. The one Alice dialed, because her peer ID is lower. The two dials arrive in opposite orders at the two ends, so
   "first arrival" would make Alice keep one connection and Bob the other.
5. Request/response, set reconciliation, the private column pull and the libp2p facade: all need bidirectional
   streams, which `ethp2p_0d` gives to libp2p.
6. A relay can check and forward only a whole piece. Taking turns, no piece is complete until almost all are;
   one after the other, the first is complete after 1/32 of the time.
7. Anyone can replay another node's signed record. If the record decided identity, Mallory could send Alice's record
   in her own `HELLO` and be treated as Alice.
8. The application's check that the Merkle root is the right one (the evidence), and the piece's Merkle proof. Nobody
   can check that all pieces belong to one consistent code until the object is rebuilt.
9. Broken: the secp256k1 identity key, the P-256 certificate key and the records' signatures. Already post-quantum:
   the key exchange, when `X25519MLKEM768` is negotiated.

## Terms introduced

- **Application protocol name (ALPN)** - the name that the TLS handshake negotiates for a connection; ethp2p uses
  `ethp2p_0p` or `ethp2p_0d` for a connection that carries both ethp2p and libp2p.
- **ethp2p** - a network stack for Ethereum built on QUIC, with erasure-coded broadcast, developed by the EF P2P team
  (reference implementation `ethp2p/ethp2p` in Go).
- **Duplicate rule** - ethp2p's rule for two connections between the same peers: in opposite directions the one dialed
  by the lower peer ID survives, in the same direction the newer one.
- **Frame** - the unit of data on an ethp2p stream: `uvarint(type) || uvarint(length) || payload`.
- **`HELLO`** - the one control message of each side, listing the protocol numbers a node serves and optionally its
  ENR.
- **Host facade** - an object that looks like a libp2p host and carries unchanged gossipsub and request/response over
  ethp2p streams.
- **Legacy peer** - a peer that negotiated the ALPN name `libp2p`, so the connection carries no ethp2p streams.
- **minp2p** - a plan of August 2026 for a minimal stack that stays wire-compatible with libp2p.
- **Outcome code** - the code carried in every ethp2p stream reset and connection close, encoded as
  `value << 1 | namespace` with a stack and a protocol namespace.
- **Peer book** - ethp2p's table of peers, owned by the client, with a function that plans whom to dial and drop.
- **Peer ID** - the identity multihash of a node's public key in libp2p's protobuf form; 39 bytes for secp256k1.
- **Shared protocols** - the intersection of the protocol numbers in two peers' `HELLO` messages.
- **Span** - a slot or a phase of a slot as ethp2p's scheduler sees it: a deadline, an urgency and a byte budget.
- **Stateless reset** - a QUIC packet that ends a connection the sender no longer has; ethp2p derives its key from the
  identity key so that a restarted node can still send it.
- **Store-and-forward** - a dissemination method in which each node receives and validates a whole message before it
  forwards it.
- **Stream credit** - the number of streams a QUIC peer may open, returned only when a stream finishes at both ends.
- **Stream header** - the protocol number at the start of every ethp2p stream.
- **Urgency** - the priority of a QUIC stream from 0 (first) to 7 (last), after RFC 9218.

## Sources and further reading

- ethp2p repository: <https://github.com/ethp2p/ethp2p> - main branch at commit `22d4397` (17 December 2026). Start
  with `specs/README.md`, then `specs/00-foundations/01-overview.md` and the notes under `specs/01-transport/`. The
  notes are published at <https://ethp2p.github.io/ethp2p/>.
- Pull request #30, "ethp2p v2": <https://github.com/ethp2p/ethp2p/pull/30> - the rewrite of 7 December 2026.
- The design documents of March 2026, at the last commit that had them:
  <https://github.com/ethp2p/ethp2p/blob/63111f76/specs/001-ethp2p.md> - the critique of gossipsub quoted in
  Section 32.2.
- Issue #19, "wire- and API-level libp2p compatibility (QUIC only)": <https://github.com/ethp2p/ethp2p/issues/19> -
  the minp2p plan and the comment that led to numeric stream headers.
- Issue #12, "Plan for week 33": <https://github.com/ethp2p/ethp2p/issues/12> - builder-signed pieces and a Prysm
  canary.
- consensus-specs PR #5330, "Mandate QUIC as primary transport": <https://github.com/ethereum/consensus-specs/pull/5330>.
- network-specs pull requests #276 (merged) and #340 (open) for the execution layer:
  <https://github.com/ethereum/network-specs/pull/276> and <https://github.com/ethereum/network-specs/pull/340>.
- EIP-7870, hardware and bandwidth recommendations: <https://eips.ethereum.org/EIPS/eip-7870>.
- Ports: <https://github.com/blockblaz/zig-ethp2p> (Zig) and <https://github.com/lambdaclass/ethp2p-rs> (Rust).
- ProbeLab, "Number Duplicate Messages in Ethereum's Gossipsub Network" (2024):
  <https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921> - the duplicate model and
  measurement used in Section 32.1.
- Lean Week Cambridge 2025, session pq1-15 "P2P Performance" (summary generated in part with AI); video
  <https://youtu.be/5wBbofSUEfg>.
- The strawmap: <https://strawmap.org> - for "p2p unification" in L* (version of 14 December 2026).

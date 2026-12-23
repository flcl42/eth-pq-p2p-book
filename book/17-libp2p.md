# Chapter 17. libp2p as Ethereum uses it

> **In one paragraph.** A consensus client learns a peer's address and key from discovery, but an address is not a
> conversation. Between the two lie a transport, a handshake that proves who is on the other end, a way to carry many
> independent exchanges over one connection, and a way to agree on which protocol each exchange speaks. On the
> consensus layer all of this is done by libp2p. This chapter takes the stack apart layer by layer: peer IDs and
> multiaddresses, TCP and QUIC, multistream-select, Noise XX and TLS 1.3, mplex and yamux, identify. It follows one
> connection byte by byte and round trip by round trip, and it explains why each layer was chosen, what was rejected,
> and which parts a quantum computer would break. Chapters 18 to 22 build on this stack.

**You need:** Chapter 2 (Cryptography for network engineers), Chapter 3 (Encodings), Chapter 6 (Transports and secure
channels), Chapter 9 (RLPx: the devp2p transport) for the comparison.  **You will meet again:** Chapter 18 (discovery,
which hands this chapter its addresses), Chapters 19-20 (gossipsub, which runs on top of it), Chapter 22 (req/resp, one
stream per request), Chapter 30 (the lean network's cut-down libp2p), Chapter 32 (ethp2p, which replaces most of it),
Chapter 38 (the post-quantum handshakes).

## 17.1 From an address to a conversation

Go back to the home node in Lisbon. Its consensus client has just asked discovery for peers, and discovery has
returned an Ethereum Node Record (ENR) for a node in Frankfurt. Chapter 18 explains how the record was found. For now,
the record gives the home node four useful facts: an IPv4 address, a TCP port, a QUIC (UDP) port, and a 33-byte
compressed secp256k1 public key. It also says which fork the node follows and which subnets it serves.

The home node wants to do several things with this peer, and it wants to do them at the same time:

- send and receive gossip on about 70 topics: blocks, aggregates, its attestation subnets, sync committee messages,
  data columns (Chapters 19-21 and 23);
- send a `Status` request and read the answer, then perhaps ask for a range of blocks (Chapter 22);
- answer the peer's own requests, which may arrive at any moment.

And it must do this safely. The peer may be Mallory. Someone on the path, for example a hostile network operator,
may read or change the bytes. Six consensus clients, written in Go, Rust, Java, Nim, TypeScript and Rust again, must
all understand each other without a central test lab.

So the job between "I know your address" and "we exchange protocol messages" has five parts:

1. **Reach the peer**: pick a transport that gets packets through home routers and firewalls.
2. **Prove identities and encrypt**: both sides must learn that the other really holds the key from the ENR, and no
   one on the path may read or change the traffic.
3. **Carry many conversations at once** over that one secured connection, so that a large block download does not
   stop a small vote.
4. **Agree on the protocol of each conversation**, and do it in a way that allows new versions later.
5. **Learn about the peer**: which protocols it supports, which address it sees for us.

### 17.1.1 The naive design, and why it fails

The simplest design opens one plain TCP connection per protocol: one socket for blocks, one for attestations, one for
each request. Each socket starts with a line that names the protocol. Nothing is encrypted, because the blocks and votes
are signed anyway.

This design breaks quickly.

- **Too many connections.** With 70 topics and a few requests in flight, a node would keep about 75 sockets per peer.
  With 100 peers that is 7,500 sockets, each with its own TCP handshake and its own congestion-control state.
- **No identity.** Signatures on blocks prove who made a block. They do not prove who is *sending* it. Without a
  handshake, Mallory can claim to be the Frankfurt node, and the home node's peer scores and connection limits
  (Chapter 18, Chapter 20) would attach to a name that anyone can take.
- **No integrity on the path.** An attacker on the path can change or drop requests and responses that carry no
  signature: a `Status` message, a `Goodbye` reason, a block-range request.
- **Visible traffic.** Anyone on the path can see which subnets the node serves and when it publishes its own votes.
  This helps to find which IP address hosts which validator (Chapter 24).

The repair is to open *one* connection per peer, secure it once, and then divide it into many logical channels. That
is the shape of every modern peer-to-peer stack. The execution layer's RLPx (Chapter 9) has this shape too: one TCP
connection, one ECIES handshake, and all sub-protocols multiplexed by message-ID offsets. libp2p has the same shape but
splits it into separate, replaceable layers.

## 17.2 What libp2p is

**libp2p** is a modular peer-to-peer networking library developed at Protocol Labs and also used by IPFS and
Filecoin. It is a set of specifications (`libp2p/specs`) and independent implementations in many languages. Each layer of the stack is
a separate protocol with its own name, and two peers *negotiate* which protocol to use at each layer.

Two words matter from now on:

- A **connection** is one secured link between two peers, over one transport (a TCP connection or a QUIC connection).
- A **stream** is a reliable, ordered, two-way byte channel inside a connection. A connection carries many streams, and
  opening one is cheap. Each stream speaks exactly one protocol.

Figure 17.1 shows the stack as Ethereum's consensus clients use it in November 2026.

Figure 17.1 - The consensus-layer libp2p stack (November 2026)

```mermaid
flowchart TD
    subgraph app["Ethereum protocols, one per stream"]
        direction LR
        G["<b>gossipsub</b><br/>/meshsub/1.1.0<br/>Chapters 19-21"]
        R["<b>req/resp</b><br/>/eth2/beacon_chain/req/<br/>.../ssz_snappy<br/>Chapter 22"]
        I["<b>identify</b><br/>/ipfs/id/1.0.0<br/>used in practice,<br/>not required"]
        G ~~~ R ~~~ I
    end
    M["<b>stream protocol<br/>negotiation</b><br/>multistream-select 1.0"]
    subgraph tcp["TCP path"]
        MX["<b>stream multiplexer</b><br/>yamux /yamux/1.0.0, MAY<br/>mplex /mplex/6.7.0, MUST"]
        SEC["<b>security: Noise XX</b><br/>/noise<br/>(negotiated on TCP)"]
        T["<b>TCP</b><br/>(fallback)"]
        MX --- SEC --- T
    end
    subgraph quic["QUIC path"]
        QS["<b>QUIC streams</b><br/>(built in)"]
        TLS["<b>TLS 1.3 inside QUIC</b><br/>ALPN #quot;libp2p#quot;"]
        Q["<b>QUIC v1 over UDP</b><br/>(primary)"]
        QS --- TLS --- Q
    end
    IP["<b>IP</b>"]
    D["<b>discv5</b><br/>own UDP port, Chapter 18<br/>side channel, not libp2p"]:::path
    app --- M
    M --- MX
    M --- QS
    T --- IP
    Q --- IP
    D -.- IP
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

Read the stack from the top down: each layer runs on the one below it. Below multistream-select the stack splits
into two paths, each in its own frame. The box with a dashed border, discv5, is not part of libp2p; it only shares
the IP layer.

The first frame is the **TCP path**. TCP gives only a byte pipe, so libp2p must add a security protocol and a
multiplexer on top, and it negotiates both. The second frame is the **QUIC path**. QUIC already contains TLS 1.3 and
streams, so libp2p adds nothing below the stream level. The phase0 networking specification calls these two kinds of
negotiation *connection-level* (security and multiplexer, only on TCP) and *stream-level* (the protocol of each
stream, on both paths).

### 17.2.1 The profile Ethereum fixes

libp2p allows many choices at each layer. Ethereum's phase0 `p2p-interface.md`, section "Network fundamentals", fixes
a small profile so that all clients can talk to each other. As of the specification commit of 2026-11-17 it says:

- **Transport.** "All implementations MUST support the QUIC (UDP) libp2p transport and the TCP libp2p transport."
  "QUIC is the primary transport. When a peer is reachable over both TCP and QUIC, clients SHOULD prioritise peer's
  QUIC addresses."
- **Reachability.** "All listening endpoints must be publicly dialable, and thus not rely on libp2p circuit relay,
  AutoNAT, or AutoRelay facilities." Nodes behind a NAT "MUST have their infrastructure configured to enable inbound
  traffic on the announced public listening endpoint."
- **Security.** QUIC is secured by TLS 1.3 "configured according to the libp2p TLS specification". On the TCP
  fallback, Noise "with `secp256k1` identities"; "clients MUST support the `XX` handshake pattern".
- **Negotiation.** "Clients MUST support multistream-select 1.0 and MAY support multiselect 2.0 when the specification
  solidifies." Protocol versions are matched by exact equality.
- **Multiplexing.** Only for TCP: "Clients that support the TCP transport MUST support mplex and MAY support yamux. If
  both are supported by the client, yamux MUST take precedence during negotiation."

Each of these lines is the result of a debate. The rest of the chapter goes through them in the order in which a
connection uses them.

**A second statement of the profile.** On 8 December 2026 the network-specs repository (the new name of devp2p)
gained the document `transport/libp2p.md`, marked `stable`. It describes the same stack in one place, down to the
bytes. It differs from the list above on one point. It says that implementations "must support the QUIC transport and
may support the TCP transport". The phase0 specification says that both are MUST, and so does the
`consensus/beacon.md` of the same repository. This book follows the phase0 text (checked on 23 December 2026).

**What is planned next.** At P2P networking call #13 (16 December 2026) it was reported that QUIC support is
mandatory from Glamsterdam, the fork that reaches mainnet on 26 January 2027. The retirement of TCP with Noise, and
of mplex with it, is planned for the fork after Glamsterdam. No specification text says this yet.

### 17.2.2 Six clients, five libraries

Client diversity (thread 1 of the book: many independent clients must interoperate) means that the profile above is
implemented five times. Table 17.1 lists the libp2p library behind each mainnet consensus client.

Table 17.1 - libp2p implementations in mainnet consensus clients (dependency files read on 2026-11-18)

| Client | Language | libp2p library | Evidence |
|---|---|---|---|
| Prysm | Go | go-libp2p v0.51.0, go-libp2p-pubsub v0.19.0, go-libp2p-mplex v0.11.0 (go-mplex v0.7.0) | `go.mod` |
| Lighthouse | Rust | rust-libp2p (Sigma Prime fork), with `quic`, `noise`, `yamux`, `libp2p-mplex` | `Cargo.toml` |
| Grandine | Rust | rust-libp2p, patched to the same Sigma Prime fork and revision as Lighthouse; own `eth2_libp2p` crate | `Cargo.toml` |
| Teku | Java | jvm-libp2p 1.4.0 (`1.4.0-RELEASE`) | `gradle/versions.gradle` |
| Nimbus | Nim | nim-libp2p (vacp2p) | `.gitmodules` |
| Lodestar | TypeScript | js-libp2p, `@chainsafe/libp2p-noise`, `@chainsafe/libp2p-quic`, `@libp2p/mplex` | `package.json` |

Five libraries, maintained by different teams with different priorities, must agree byte for byte. Much of the history
in this chapter is about this fact: a feature becomes usable on Ethereum only when the *slowest* of the five libraries
has it. The mplex story in Section 17.7 is the clearest example.

> **Design decision: libp2p instead of extending devp2p or writing a new stack**
>
> - **The question.** In 2018-2019 the beacon-chain designers needed a network stack. Should the new chain re-use the
>   execution layer's devp2p (RLPx plus the `eth` wire protocol), adopt libp2p, or build something new?
> - **The options.** (a) Extend devp2p: add new sub-protocols to RLPx. (b) Adopt libp2p, which offered several
>   transports, per-protocol streams and a ready pub/sub router (gossipsub). (c) Write a purpose-built stack.
> - **The choice and the reason.** libp2p, with Ethereum's own discv5 for discovery (Chapter 18). The choice is older
>   than the public Discord record: the first libp2p standardisation document for the beacon chain was merged in May
>   2019 (consensus-specs PR #935), and the unified networking specification in August 2019 (PR #1328). The reasons
>   were stated later. A Nimbus developer (March 2021): "better security in the p2p connection (noise vs insecure
>   devp2p encryption scheme), some sense of transport independence (can use both tcp / quic / etc) and the default
>   gossipsub implementation also does some smart mesh maintenance to better manage bandwidth consumption." An
>   execution-client developer (February 2021): "RLP is hardwired in devp2p, and there is no way we move away without
>   remaking the entire protocol." The specification's own argument is about change: "Networks evolve. Hardcoding
>   design decisions leads to ossification."
> - **If we had chosen differently.** (a) With devp2p, the consensus layer would have one transport (TCP), an ECIES
>   handshake whose cryptography has not changed since Frontier in 2015 (Chapter 9), RLP framing, and no gossip router: the teams
>   would have had to design and specify gossipsub's mesh, scoring and IHAVE/IWANT themselves. On the other hand, one
>   stack for both layers would have meant one identity system, one handshake to make post-quantum, and one set of
>   libraries instead of five. (c) A new stack in 2019 would have delayed the launch; it is, however, what the ethp2p
>   effort proposes in 2025-2026 (Chapter 32), after six years of experience with libp2p's limits.
>   The cost of (b) is visible throughout this chapter: Ethereum inherited libp2p's roadmap. multiselect 2.0 never
>   shipped (Section 17.5), mplex was deprecated upstream while Ethereum still required it (Section 17.7), and five
>   implementations must stay compatible.
> - **Status.** Mainnet since beacon-chain genesis, 1 December 2020.

## 17.3 Identity: peer IDs and multiaddresses

### 17.3.1 One key, three names

Every libp2p node has an **identity key pair**. libp2p supports four key types: RSA, Ed25519, secp256k1 and ECDSA.
The libp2p peer-ID specification says that implementations "MUST support Ed25519" and "MAY support Secp256k1".
Ethereum picks the optional one. The phase0 specification requires every consensus ENR to contain "The compressed
secp256k1 publickey, 33 bytes", and requires Noise "with `secp256k1` identities". The same secp256k1 key therefore
serves three roles:

- it signs the node's ENR, so discovery can check the record (Chapter 8, Chapter 18);
- it derives the discv5 **node ID**, `keccak256(x || y)` of the uncompressed key (32 bytes), which places the node in
  the discovery table;
- it derives the libp2p **peer ID**, which names the node in every libp2p connection.

> **Common mistake.** "The peer ID is the node ID in another encoding." It is not. Both come from the same key, but the
> discv5 node ID is a Keccak-256 hash of the 64-byte uncompressed key, and the libp2p peer ID contains the 33-byte
> compressed key itself, with no hashing at all. You cannot convert one into the other without the key; with the key
> (which the ENR carries) you can compute both.

### 17.3.2 How a peer ID is built

The peer-ID specification first serialises the public key as a small protobuf message:

```text
message PublicKey { required KeyType Type = 1; required bytes Data = 2; }
KeyType: RSA = 0, Ed25519 = 1, Secp256k1 = 2, ECDSA = 3
```

The encoding must be deterministic: fields minimally encoded, in tag order, all present. For secp256k1, `Data` is the
33-byte compressed key. Then the rule is: "keys that serialize to at most 42 bytes must be hashed using the 'identity'
multihash codec", which means they are not hashed at all; longer keys are hashed with SHA-256.

> **Example.** The peer-ID specification's test vector for a secp256k1 public key is, in hex:
>
> ```text
> 08 02 12 21 03 7777e994e452c21604f91de093ce415f5432f701dd8cd1a7a6fea0e630bfca99
> |  |  |  |  '-- 33-byte compressed key (0x03 prefix + 32-byte x coordinate)
> |  |  |  '----- length of Data = 0x21 = 33
> |  |  '-------- field 2 (Data), wire type 2 (length-delimited): tag 0x12
> |  '----------- value 2 = Secp256k1
> '-------------- field 1 (Type), wire type 0 (varint): tag 0x08
> ```
>
> That is 2 + 2 + 33 = 37 bytes, which is at most 42, so the peer ID is the **identity multihash**: one byte for the
> code `0x00` (identity), one byte for the length `0x25` (37), then the 37 bytes. The peer ID is 39 bytes long. In
> text, libp2p prints it in base58btc. 39 bytes give 53 characters, and because the first bytes are always
> `00 25 08 02 12 21`, every Ethereum consensus peer ID starts with the same characters: `16Uiu2HA...`. The libp2p TLS
> test vector for a secp256k1 key, for example, is `16Uiu2HAkutTMoTzDw1tCvSRtu6YoixJwS46S1ZFxW8hSx9fWHiPs` (53
> characters). An Ed25519 peer ID, by contrast, starts with `12D3KooW`.

So a consensus peer ID *is* the public key, with a 6-byte header. Anyone who sees the peer ID can verify signatures from
that peer without any other lookup. This property matters again in Section 17.12: a post-quantum key does not fit in 42
bytes, so a post-quantum peer ID would become a hash, and the key would have to travel separately.

### 17.3.3 Multiaddresses

A **multiaddress** (multiaddr) is a self-describing address: a path of protocol names and values, read from left to
right as "how to reach the node". Examples in the style of the libp2p addressing specification:

```text
/ip4/198.51.100.7/tcp/9000                  TCP listener
/ip4/198.51.100.7/udp/9001/quic-v1          QUIC (RFC 9000) listener
/ip4/198.51.100.7/udp/9001/quic-v1/p2p/<peer-id>
                                            QUIC listener plus the peer ID
                                            the dialer expects to find there
```

In the third line, `<peer-id>` stands for the full text form, for example
`16Uiu2HAkutTMoTzDw1tCvSRtu6YoixJwS46S1ZFxW8hSx9fWHiPs`.

The last component, `/p2p/<peer-id>`, is important. A dialer that knows the peer ID in advance can check, during the
handshake, that the remote side holds the matching key. The libp2p TLS specification makes this a MUST: "Clients MUST
verify that the peer ID derived from the certificate matches the peer ID they intended to connect to".

The QUIC component `quic-v1` means RFC 9000. The older component `/quic` meant IETF draft-29; the libp2p QUIC
specification says draft-29 is "being phased out". Ethereum uses only `quic-v1`.

Ethereum nodes do not exchange multiaddresses through discovery. They exchange ENRs, and each client converts the ENR
fields into multiaddresses: `ip` plus `tcp` gives `/ip4/.../tcp/...`; `ip` plus `quic` gives
`/ip4/.../udp/.../quic-v1`; `secp256k1` gives the `/p2p/...` part. The `quic` and `quic6` ENR keys were added to the
specification on 2 December 2024 (consensus-specs PR #3644). The phase0 rationale explains why ENRs, not multiaddresses,
are the record of choice: an ENR is signed and has a sequence number, so no intermediate node can change it, while a
multiaddress is only a composable address string. Chapter 18 tells that story.

> **Design decision: the discv5 secp256k1 key is also the libp2p identity**
>
> - **The question.** libp2p's default identity is Ed25519. Ethereum's discovery (discv5, Chapter 8) uses secp256k1.
>   Should a consensus node have one key or two?
> - **The options.** (a) Two keys: a secp256k1 key for discv5 and an Ed25519 libp2p key, with the libp2p peer ID
>   published in the ENR. (b) One secp256k1 key for both.
> - **The choice and the reason.** One key. The phase0 specification requires the 33-byte `secp256k1` ENR entry and
>   Noise "with `secp256k1` identities". The specification does not write down the reason. The effect is that the ENR
>   alone is enough to dial a node and to check its peer ID: the 37-byte key protobuf can be built from the ENR's
>   `secp256k1` field. The ethp2p project states the same reasoning for its own design in 2026: it uses secp256k1
>   identities "because ENR v4 uses the same key" (ethp2p PR #16, Chapter 32).
> - **If we had chosen differently.** With two keys, the ENR would need an extra field for the libp2p key (32 bytes of
>   Ed25519 plus a key-type marker) inside the 300-byte ENR limit, and every client would have to keep two private
>   keys and check that they belong together. Ed25519 would have been the libp2p default, supported by every
>   implementation; secp256k1 is only a MAY in libp2p, and each of the five libraries had to support it.
>   In the post-quantum transition, one key is one thing to replace, but it is also a single point: when it changes,
>   both discovery and libp2p identity change together (Chapter 38).
> - **Status.** Mainnet since genesis (December 2020).

## 17.4 Transports: TCP and QUIC

Chapter 6 explains TCP and QUIC in general. Here we need only what the consensus layer does with them.

**TCP** gives a reliable, ordered byte pipe. It has no encryption and no notion of separate channels. So libp2p must
add both, which costs negotiation round trips (Section 17.9). TCP also has **head-of-line blocking**: when one packet
is lost, all bytes behind it wait for the retransmission, even if they belong to a different logical stream. A lost
packet in the middle of a 2 MiB block response also delays the attestation that happens to sit behind it.

**QUIC** (RFC 9000) runs over UDP. It carries TLS 1.3 inside its own handshake, and it has independent streams: a lost
packet delays only the stream whose bytes it carried. The libp2p QUIC specification sums up the attraction: an
"inherently faster handshake latency (a single network-roundtrip)". It also states the limit: "UDP is blocked in a small
fraction of networks, therefore it is RECOMMENDED that libp2p nodes offer a TCP-based connection option as a fallback."

Ethereum's specification today follows this advice exactly. Both transports are MUST, QUIC is primary, and TCP is the
fallback (a fallback that is planned to end, Section 17.2.1). A node announces its ports in its ENR: `tcp` (and
`tcp6`) for the TCP listener, `quic` (and `quic6`) for the QUIC listener, `udp` (and `udp6`) for discv5. A node may,
for example, use TCP 9000, UDP 9000 for discv5 and UDP 9001 for QUIC; the numbers are local choices, and the ENR tells
peers which ones were made.

> **Example.** The home node sits behind a NAT router. To accept inbound connections it must forward the TCP port and
> both UDP ports on its router. The specification requires this ("MUST have their infrastructure configured to enable
> inbound traffic"), but no client can enforce it. A client developer explained in 2021 why it was never made a hard
> rule: because of ISPs and VPNs, "we can't make this a hard requirement without cutting off a non trivial amount of
> node operators". So in practice many home nodes only dial out, and nodes with open ports receive more than their
> share of inbound connections. Chapter 18 returns to this imbalance.

What Ethereum does *not* do here is as instructive as what it does. libp2p offers three services for nodes behind NAT:
**AutoNAT** (ask other peers whether you are reachable), **circuit relay** (route traffic through a third node) and
**AutoRelay** (find relays automatically). The phase0 specification excludes all three: listening endpoints "must be
publicly dialable, and thus not rely on libp2p circuit relay, AutoNAT, or AutoRelay facilities". A relay is a third
party on the path of time-critical messages. It adds latency, it must be trusted to forward, and it concentrates
traffic. Section 17.11 lists this exclusion with the other parts of libp2p that Ethereum leaves out.

## 17.5 Agreeing on a protocol: multistream-select 1.0

### 17.5.1 The problem

When two peers open a new channel, the bytes that follow must be read by the right code. A gossipsub frame given to
the req/resp handler is garbage; a request for a protocol version the peer does not know must fail cleanly. And every
layer must be able to change: new security protocols, new multiplexers, new versions of `Status`. So the two sides need
a small protocol whose only job is to agree on the next protocol.

RLPx solves this once per connection: the `Hello` message lists capabilities such as `eth/69` and `snap/1`, and both
sides compute message-ID offsets (Chapter 9). libp2p solves it once per *channel*: per connection for the security
and multiplexer layers, and again for every new stream.

### 17.5.2 The wire format

**multistream-select 1.0** is libp2p's negotiation protocol, protocol ID `/multistream/1.0.0`. The libp2p connections
specification defines it in a few lines. Each message is a UTF-8 string followed by a newline `\n`, and the whole is
prefixed by its length (including the newline) as an unsigned varint. The flow is:

1. Both sides send `/multistream/1.0.0`. They "may send the initial multistream protocol id simultaneously, without
   waiting to receive data from the other side".
2. The initiator proposes a protocol ID.
3. The responder echoes the same ID to accept, or sends `na` ("not available") to refuse.
4. After `na`, the initiator may propose another ID or give up.

> **Example.** The dialer proposes Noise on a fresh TCP connection. On the wire (hex):
>
> ```text
> 13 2f 6d 75 6c 74 69 73 74 72 65 61 6d 2f 31 2e 30 2e 30 0a   (20 bytes)
> |  '-- "/multistream/1.0.0\n" (19 bytes)
> '----- length 0x13 = 19
> 07 2f 6e 6f 69 73 65 0a                                        (8 bytes)
> |  '-- "/noise\n" (7 bytes)
> '----- length 7
> ```
>
> The listener answers with the same 28 bytes if it accepts. A refusal is `03 6e 61 0a` ("na\n", 4 bytes).

The connections specification allows both sides to send the header without waiting. It does not say that the dialer
may send its first proposal in the same packet, but implementations normally do so, as in the example. The libp2p
simultaneous-open extension, now deprecated, took this pipelining for granted ("the initiator pipelines the security
protocol negotiation together with the selection"). With pipelining, one negotiation costs one round trip if the first
proposal is accepted, and one more round trip for every `na`.

### 17.5.3 What it costs Ethereum

On the TCP path, multistream-select runs twice before any stream exists: once for the security protocol (`/noise`) and
once, inside the encrypted channel, for the multiplexer (`/yamux/1.0.0` or `/mplex/6.7.0`). On both paths it runs again
for every stream.

Every Ethereum request opens a new stream (Chapter 22 explains why), so every request pays a negotiation. For a `Status`
request the dialer sends `/multistream/1.0.0\n` (20 bytes) and `/eth2/beacon_chain/req/status/2/ssz_snappy\n` (44
bytes, with its length byte), and the responder echoes 64 bytes. The `Status` message itself is smaller than this
negotiation. In time, the cost is one round trip per request, unless the dialer sends the request *optimistically*
together with the proposal, before the echo arrives. This is safe only if the dialer is confident the protocol is
supported, because after an `na` the request bytes are meaningless and the stream must be dropped.

The phase0 rationale accepts this cost knowingly. It lists, among the reasons for one protocol ID per request message,
that multistream-select 1.0 "introduces overhead on every request", and adds that this is tolerable because "this
req/resp protocol is not the expected network bottleneck". Gossip uses one long-lived stream per peer, so it pays the
negotiation once per connection, not per message.

> **Design decision: multistream-select 1.0, waiting for a successor that never came**
>
> - **The question.** How should peers agree on protocols, at connection level and per stream, given that
>   multistream-select 1.0 costs a round trip each time? Decided in 2019 (consensus-specs PR #1281 and #1328).
> - **The options.** (a) multistream-select 1.0, available in every libp2p library. (b) Wait for multiselect 2.0,
>   then under discussion in libp2p (specs PR #95). (c) Avoid negotiation: one long-lived stream with request IDs in the
>   payload, as devp2p does.
> - **The choice and the reason.** (a) now, with (b) allowed later: "Clients MUST support multistream-select 1.0 and
>   MAY support multiselect 2.0 when the specification solidifies." A libp2p developer warned in July 2019 that
>   multistream-select 1.0 is "chatty and stateless" and that multiselect 2.0 "will introduce 0-RTT negotiation"; the
>   specification authors "opted for a forward-looking design, where we assume that multistream-select2 is adopted".
>   The rationale section still says it expected "a renewed initiative" "At some point in 2020". A Nimbus developer
>   argued against (c): "using a single stream requires quite a lot of additional code for tracking the requests that
>   are in flight ... The multi-stream back-end is quite a bit simpler."
> - **If we had chosen differently.** multiselect 2.0 never shipped. At networking call #6 (9 September 2020) the
>   participants judged that it "has limited benefits for Eth2, since we can optimistically open streams with the
>   assumed protocol", and agreed to remove it from the specification; the text was never removed. In 2025-2026 two new
>   libp2p proposals appeared, "Multistream Select V2" (libp2p specs PR #701, opened 2025-11-13) and optimistic
>   multistream-select (PR #721, opened 2026-05-22); both are open. Had Ethereum chosen (c), every request would save
>   one round trip and about 128 bytes of negotiation, but each client would carry request-ID bookkeeping, and adding or
>   versioning a single message type would be harder (Chapter 22 lists the specification's seven reasons for one
>   protocol ID per message).
> - **Status.** multistream-select 1.0: Mainnet since genesis. multiselect 2.0: Abandoned in practice (still named as
>   MAY in the specification, never specified). Successors: Proposed (libp2p PRs #701, #721, open as of December 2026).

## 17.6 Securing a TCP connection: Noise XX

### 17.6.1 What the handshake must achieve

After the first multistream-select exchange, both peers have agreed to speak `/noise`. Now they must turn a plain TCP
pipe into a secure channel. The phase0 rationale ("Why are we using encryption at all?") lists the properties it wants:
peer authentication ("the peer I'm talking to is really who they claim to be and who I expect them to be"),
confidentiality, integrity, and, depending on the mechanism, forward secrecy ("in the case that a peer key is
compromised, the content of a past conversation will not be compromised").

Chapter 6 compares three handshake families. libp2p's choice on TCP is **Noise**, a framework for building handshakes
from Diffie-Hellman (DH) operations. A **handshake pattern** in Noise is a short script of tokens:

- `e`: send my ephemeral public key (fresh for this connection);
- `s`: send my static public key (encrypted if a key already exists);
- `ee`, `es`, `se`, `ss`: compute a DH between my and your ephemeral or static keys, and mix the result into the
  running key.

Each DH result is hashed into a **chaining key**, and every later payload is encrypted with keys derived from it. After
the last message, both sides split the final chaining key into two transport keys, one per direction.

### 17.6.2 The XX pattern

libp2p's Noise specification (`/noise`) supports exactly one pattern, **XX**, in which neither side knows the other's
static key beforehand:

```text
XX:
  -> e
  <- e, ee, s, es
  -> s, se
```

Read it as three messages:

1. **Initiator to responder: `e`.** A 32-byte X25519 ephemeral key, in clear. No payload, because no secret exists
   yet to protect one.
2. **Responder to initiator: `e, ee, s, es`.** The responder's ephemeral key (32 bytes, in clear); then the first DH
   (`ee`), which gives a shared secret; then the responder's static key encrypted under it (32 bytes plus a 16-byte
   authentication tag); then a second DH (`es`, the initiator's ephemeral with the responder's static key); then an
   encrypted payload.
3. **Initiator to responder: `s, se`.** The initiator's static key, encrypted (48 bytes); a third DH (`se`); and an
   encrypted payload.

The cryptographic suite is fixed. The Noise protocol name "MUST be: `Noise_XX_25519_ChaChaPoly_SHA256`": X25519 for DH,
ChaCha20-Poly1305 for encryption, SHA-256 for hashing. There is nothing to negotiate. The libp2p Noise specification
explains the choice of ChaCha20-Poly1305 over AES-GCM: AES is fast only with hardware support, and "secure and
performant software implementations are hard to come by", so ChaChaPoly avoids "excluding runtime platforms without
hardware AES support".

### 17.6.3 The identity binding

The Noise static key is an X25519 key. The node's identity is a secp256k1 key. These are different curves, and Noise
can only use X25519 for DH. So libp2p uses a *separate* Noise static key and *binds* it to the identity with a
signature. The libp2p Noise specification gives two further reasons: no libp2p identity key type is "fully compatible
with Noise", and Noise recommends not re-using static keys outside Noise. Because the binding signature does the
authenticating, the Noise static key need not really be static: implementations "MAY generate a new static Noise
keypair for each new session" and "SHOULD NOT store the static Noise key to disk".

The binding travels in the encrypted payload of messages 2 and 3, as a protobuf:

```text
message NoiseHandshakePayload {
  optional bytes identity_key = 1;   // PublicKey protobuf, 37 B (secp256k1)
  optional bytes identity_sig = 2;   // signature by the identity key
  optional NoiseExtensions extensions = 4;  // e.g. stream_muxers
}
```

`identity_sig` signs the UTF-8 string `noise-libp2p-static-key:` followed by the 32-byte Noise static public key. For
secp256k1 the peer-ID specification says: hash with SHA-256, sign with ECDSA, encode in DER ("standard Bitcoin
encoding"). The receiver "MUST" decode the key, check the signature against the static key it just received, and
terminate the connection immediately if the signature is invalid. Then it computes the peer ID from `identity_key`
(Section 17.3) and compares it with the peer ID it expected.

Why is this enough? The DH steps `es` and `se` prove that each side holds the private half of its Noise static key:
without it, a party cannot compute the keys that decrypt the rest of the handshake. The signature proves that the
holder of the secp256k1 identity key approved that Noise static key. Together they prove that the peer on the other end
holds the identity key.

> **Common mistake.** "Noise uses the node key for the handshake." It does not. The node's secp256k1 key never takes
> part in a DH; it only signs. A node may use a fresh X25519 key for every connection. This matters for forward
> secrecy and for the post-quantum discussion: the X25519 keys protect the *confidentiality* of the session, and the
> secp256k1 signature protects *authentication*. They fail in different ways (Section 17.12).

### 17.6.4 Bytes on the wire

The libp2p Noise framing is simple: every Noise message is prefixed by a 2-byte big-endian length, and a Noise message
is at most 65,535 bytes. Each encrypted item carries a 16-byte Poly1305 tag. With a secp256k1 identity, the handshake
payload is:

```text
identity_key:  tag 0x0a + length 0x25 + 37 bytes            = 39 bytes
identity_sig:  tag 0x12 + length + DER ECDSA signature (~71) = ~73 bytes
                                                     payload = ~112 bytes
```

A DER-encoded secp256k1 signature is usually 70 or 71 bytes, and at most 72; we use 71. Table 17.2 adds up the three
messages.

Table 17.2 - Noise XX handshake bytes with secp256k1 identities (derived from the libp2p Noise and peer-ID specifications)

| Message | Contents | Bytes | With length prefix |
|---|---|---|---|
| 1, dialer to listener | `e` 32 | 32 | 34 |
| 2, listener to dialer | `e` 32 + `s` 32+16 + payload 112+16 | 208 | 210 |
| 3, dialer to listener | `s` 32+16 + payload 112+16 | 176 | 178 |
| Total | | 416 | **422** |

The signature length moves the total by a byte or two per payload: with 70-byte or 72-byte signatures the total is
420 or 424 bytes. With empty payloads (no identity binding at all) the three messages would be 34, 98 and 66 bytes,
198 in total; the binding more than doubles the handshake.

If both sides also announce their stream multiplexers in the `extensions` field (Section 17.7.4), each payload grows
by 16 bytes for one entry such as `/yamux/1.0.0` (field tag and length, then the entry with its own tag and length),
and the total reaches about 454 bytes. With two entries each (`/yamux/1.0.0` and `/mplex/6.7.0`) each payload grows by
30 bytes, and the total is about 482 bytes. These variations explain the other figures in circulation. The book's
research notes estimate "roughly 400-450 bytes" for the classical handshake, and libp2p PR #710 rounds it to "~500 B"
(Section 17.12). Both agree with Table 17.2 once the extensions are counted.

In time, XX is 1.5 round trips. The dialer can send encrypted application data in the same flight as message 3,
so from the dialer's point of view the handshake costs one round trip before it can send: message 1 out, message 2
back, then message 3 plus data out.

### 17.6.5 Who learns what, and when

The order of the messages has consequences.

- After message 2, the dialer has authenticated the listener. It knows it is talking to the peer ID it wanted.
- The listener sends its identity in message 2 *before* it knows who the dialer is. The libp2p Noise specification
  warns that this payload "might be sent to any party, including an active attacker". Anyone who opens a TCP
  connection learns the listener's identity.
- The dialer's identity, in message 3, is sent only after the dialer has authenticated the listener. An active
  attacker who is not the intended listener does not learn it.

For Ethereum this **identity hiding** is worth little. A consensus node publishes its key in its ENR anyway, and
discovery hands that ENR to anyone who asks. The property that matters is the other one: after message 3, both sides
know they are talking to the holder of a specific secp256k1 key, and no one on the path can read or change the bytes.

Ethereum dialers usually know the listener's identity *before* they connect: it is in the ENR. A pattern that uses
this knowledge, such as Noise IK, could save half a round trip. But IK needs the listener's *Noise static* key in
advance, and the ENR carries only the secp256k1 identity key. libp2p did once specify a compound protocol ("Noise
Pipes": IK with an XX fallback), and removed it in revision r2 of 30 March 2020. The libp2p Noise specification
says that during the Go and JavaScript implementations it was "determined to add too much complexity to be worth the
benfit [sic], and the benefit turned out to be less than originally hoped".

> **Design decision: Noise XX on TCP, instead of SecIO or TLS**
>
> - **The question.** Which handshake secures TCP connections? Decided in 2019-2020, before the beacon chain launched.
> - **The options.** (a) SecIO, libp2p's default secure channel at the time, "used in IPFS and Filecoin". (b) TLS 1.3
>   over TCP, which libp2p also specifies (`/tls/1.0.0`). (c) Noise, with the IK/XX compound "Noise Pipes" or with
>   XX alone.
> - **The choice and the reason.** (c), Noise XX. The phase0 rationale rejects SecIO because "it requires several round
>   trips to be sound, and doesn't support early data (0-RTT data)", and states that "SecIO is not considered secure
>   for the purposes of this specification". For Noise it quotes the Noise website ("mutual and optional
>   authentication, identity hiding, forward secrecy, zero round-trip encryption") and adds that Noise handshakes are
>   "lightweight and simple to understand", used in WireGuard, I2P and Lightning, and formally analysed. libp2p fixed
>   one cipher suite because negotiation is "a huge source of incidental complexity". The sources contain no explicit
>   argument for Noise *over* TLS 1.3 on TCP; TLS 1.3 appears in the specification only as the security layer that
>   QUIC brings with it.
> - **If we had chosen differently.** (a) SecIO would have needed a replacement later anyway: libp2p removed it, and a
>   libp2p developer reported in September 2020 that Filecoin "is now running on Noise as the primary handshake ...
>   and SecIO has been removed entirely". (b) TLS 1.3 on TCP would have given Ethereum *one* handshake for both
>   transports once QUIC arrived, with cipher-suite negotiation built in. That would have been better in one respect
>   that matters today: TLS libraries are adding hybrid post-quantum key exchange by default (Section 17.12), while
>   Noise needs a new protocol ID and a new libp2p specification. The cost would have been X.509 certificate handling
>   in every client, a larger handshake (two certificates of about 450 bytes each, Section 17.8) and dependence on TLS
>   libraries that support custom certificate checks in all five languages.
> - **History.** The switch happened on live test networks. In April 2020 Prysm asked to enable Noise; the plan was
>   that "upgraded nodes would support noise and the original protocol with a priority with noise". In June 2020,
>   before the Altona testnet, a Nimbus developer reported that a Noise-only node "anecdotally gets maybe 80% peers of
>   what my noise + secio nodes get", and Noise became the only handshake.
> - **Status.** Mainnet since genesis (December 2020). Since 6 July 2026 it is the security layer of the TCP
>   *fallback* only. The retirement of that fallback is planned for the fork after Glamsterdam (Section 17.2.1).

## 17.7 Many streams over one TCP connection: mplex and yamux

### 17.7.1 What a multiplexer must do

After the Noise handshake, the TCP connection is one encrypted byte pipe. A **stream multiplexer** (muxer) cuts it
into many streams. It must do four things:

1. **Frame** the bytes, so that each piece carries the ID of the stream it belongs to.
2. **Open, close and reset** streams, including half-close: "I have sent my request; I will now only read".
3. **Interleave** streams fairly, so that one large transfer does not hold the pipe for a long time.
4. **Apply backpressure**: let a slow receiver tell a fast sender to stop, for one stream, without stopping the others.
   This is **flow control** per stream.

The phase0 rationale names the two candidates and their trade-off in two sentences. yamux "supports stream-level
congestion control" but "Implementations exist in a limited set of languages, and it's not a trivial piece to
develop"; mplex is "simple, minimal" but "does not support stream-level congestion control and is subject to
head-of-line blocking".

### 17.7.2 mplex

**mplex** (protocol ID `/mplex/6.7.0`) frames every message as:

```mermaid
flowchart LR
    H["<b>header</b><br/>uvarint"] ~~~ L["<b>length</b><br/>uvarint"]
    L ~~~ D["<b>data</b><br/>'length' bytes"]
```

The header packs two values, and seven flags are defined:

```text
header: flag = header & 0x07, stream id = header >> 3
flags: 0 NewStream, 1 MessageReceiver, 2 MessageInitiator, 3 CloseReceiver,
       4 CloseInitiator, 5 ResetReceiver, 6 ResetInitiator
```

> **Example.** The dialer writes 200 bytes on stream 5, which it opened itself. The header is
> (5 << 3) | 2 = 42 = `0x2a`; the length 200 is the varint `c8 01`. The frame is `2a c8 01` followed by the 200 bytes:
> 3 bytes of overhead. A frame may carry "up to 1MiB per message".

That is the whole protocol. There is no window, no acknowledgement of a new stream, and no way to tell the sender to
slow down. The libp2p specification marks mplex as deprecated since 25 February 2025, with an unusually direct notice:
"**mplex is deprecated** for applications requiring resiliency and liveness. Users should **prefer QUIC or Yamux**."
The "core limitation" is the lack of stream flow control, which "leads to issues varying from easy to exploit DoS
vulnerabilities due to unbounded sender behavior to hard to debug application stalls caused by a single slow stream
receiver". When a receiver cannot keep up with one stream, an mplex implementation can only block the whole
connection until that stream is read, or reset the stream.

### 17.7.3 yamux

**yamux** (protocol ID `/yamux/1.0.0`), originally designed by HashiCorp, uses a fixed 12-byte header:

| Byte offset | Field | Size | Values |
|---|---|---|---|
| 0 | version | 8 bit | |
| 1 | type | 8 bit | 0 Data, 1 Window Update, 2 Ping, 3 Go Away |
| 2 | flags | 16 bit | 0x1 SYN (new stream), 0x2 ACK, 0x4 FIN (half-close), 0x8 RST |
| 4 | stream ID | 32 bit | |
| 8 | length | 32 bit | then 'length' bytes of data (type 0) |

Stream IDs are odd for the client side and even for the server side, so the two sides never pick the same ID. Each
stream starts with a receive window of 256 KiB. The sender may have at most that many unacknowledged data bytes in
flight on that stream; the receiver opens the window further with Window Update frames as it consumes data. This is
the per-stream backpressure that mplex lacks. A stream opens without a round trip: "a connection can begin sending
data once the SYN flag is sent. The corresponding ACK does not need to be received."

> **Example.** The dialer opens stream 3 and immediately sends the 64 bytes of multistream-select negotiation for a
> `Status` request (Section 17.5.3):
>
> ```text
> 00 00 0001 00000003 00000040   + 64 bytes
> |  |  |    |        '-- length 64
> |  |  |    '----------- stream ID 3 (odd: opened by the dialer)
> |  |  '---------------- flags SYN
> |  '------------------- type 0, Data
> '---------------------- version 0
> ```
>
> 12 bytes of header for 64 bytes of data. The listener answers on stream 3 with the flag ACK and its echo.

Since 3 December 2026 the specification also lets yamux say *why* it resets a stream. A Window Update frame with
the RST flag carries an error code in its length field (libp2p specs PR #622).

yamux has its own weak point. It "does not specify a backpressure mechanism for opening new streams", so the libp2p
specification adds that implementations "SHOULD at most allow an ACK backlog of 256 streams". Every implementation must
also bound the number of streams a peer may open, or a peer can open streams until memory runs out.

> **Example.** Why flow control and interleaving matter on the home node. Its uplink is 20 Mbit/s. A peer requests
> blocks, and the home node writes one 1 MiB mplex frame: 8,388,608 bits / 20,000,000 bit/s = about 0.42 s on the
> wire. A 240-byte `SingleAttestation` that the node wants to gossip at the same moment waits behind that frame,
> because mplex cannot interleave inside a frame; the libp2p deprecation notice lists "No way to interleave data from
> streams if one stream makes a big write, and another stream has a small write". 0.42 s is about a tenth of the 4 s
> that a block has to reach attesters (Chapter 16). With yamux, a single stream can have at most 256 KiB in flight,
> so the sender can switch to the vote after at most about 0.10 s (2,097,152 bits / 20,000,000 bit/s). With QUIC
> streams, even a lost packet of the block response does not delay the vote.

### 17.7.4 Saving a round trip: muxer negotiation inside the handshake

On the TCP path the multiplexer is normally chosen with a second multistream-select exchange after Noise, which costs
one round trip. The libp2p "inlined muxer negotiation" specification removes it. With Noise, the listener lists its
muxers in the `extensions.stream_muxers` field of message 2, and the dialer lists its own in message 3; "The
multiplexer to use is determined by picking the first item from the initiator's list that both parties support." If
the lists do not overlap, the handshake "MUST fail". With TLS, the same lists travel in the Application-Layer Protocol
Negotiation (ALPN) extension (Section 17.8), with `"libp2p"` always last as the fallback. The consensus specification
does not mention this optimisation. **Status:** Specified in libp2p; whether a given pair of mainnet clients uses it
depends on their libraries, and we did not verify this per client.

> **Design decision: mplex as the required muxer, yamux as an option, and the long exit**
>
> - **The question.** Which multiplexer must every client support on TCP? Decided in 2019 for genesis; reopened from
>   2023 to 2026.
> - **The options.** (a) mplex, simple and available in every library. (b) yamux, with flow control but fewer and less
>   mature implementations in 2019. (c) Require both. (d) Skip the question by moving to QUIC, whose streams are
>   built in. Later also (e) Qmux, an IETF draft that runs the QUIC stream interface over TCP.
> - **The choice and the reason.** (a) as MUST and (b) as MAY, with yamux preferred when both peers have it. The 2019
>   reason is in the rationale: yamux is "not a trivial piece to develop", mplex is "simple, minimal".
> - **What happened.** At networking call #6 (September 2020) a Nimbus developer asked "Could we just drop [yamux]
>   from the spec? ... QUIC obsoletes all our current protocols", while the spec lead answered that "yamux is a better
>   protocol that we should migrate to over time". Neither happened for years. By 2023 the libraries were leaving mplex:
>   go-libp2p dropped it from its default transport set (go-libp2p PR #2402), and a Prysm developer said that Prysm "had
>   to add it back since it is a requirement"; rust-libp2p kept it only as a separate, deprecated crate. When the
>   libp2p maintainers opened their mplex deprecation tracking issue (libp2p specs issue #553, June 2023), a nim-libp2p
>   developer replied that "Eth consensus still specifies `mplex` as a 'must have' multiplexer". In August 2023 a devnet split, and the Lighthouse team suspected
>   their missing mplex support. In August 2024 Lighthouse opened consensus-specs PR #3866 "Deprecate mplex", calling
>   mplex "potentially becoming a security vulnerability as it is inefficient and unmaintained". The other clients
>   preferred to "go straight to QUIC and skip the yamux step, given that yamux is pretty much a dead end anyway
>   (de-facto unmaintained)" (a Nimbus developer); by September 2024 "consensus is to move straight to QUIC". On
>   3 June 2026 Lighthouse disabled mplex by default (sigp/lighthouse PR #9365), and devnets at once had peering
>   failures with Nimbus and Teku; a Teku developer explained that "Teku doesn't support QUIC and yamux is not working
>   properly". The QUIC-primary change (PR #5330, July 2026) kept mplex as MUST because "yamux never made it to the
>   required list of protocols so it's not implemented in all clients". In September 2026 the specification editor
>   proposed to remove mplex in the client releases for Glamsterdam on the Hoodi testnet; later, at All Core Devs
>   consensus call (ACDC) #187, the teams "agreed to merge this PR after Glamsterdam goes live on mainnet".
> - **If we had chosen differently.** With (b) as MUST in 2019, the TCP path would have had per-stream flow control
>   from genesis, and the mplex deprecation would never have collided with a specification MUST. But it would have
>   forced every team to write or fix a yamux implementation before launch, and some teams still argue in 2026 that
>   yamux is "a way more complex than mplex, provides not that many benefits (if any at all in our use case)" and that
>   "if a peer is stuck on one stream, it's likely dead/useless and can be disconnected anyway". With (d) from the
>   start, the problem would not exist, but QUIC was a draft in 2019 (see the decision box in Section 17.8). The lesson the record shows: a
>   library-level deprecation cannot remove a protocol that a specification requires; the safe exit is a coordinated
>   move to a transport that does not need the layer at all.
> - **Status.** Mainnet: mplex MUST and yamux MAY on the TCP fallback (phase0 text at 2026-11-17). Removal of mplex:
>   Proposed (consensus-specs PR #3866, still open on 23 December 2026), with an agreement to merge it after
>   Glamsterdam reaches mainnet. That activation is set for 26 January 2027 (the Hoodi testnet forked on 15 December
>   2026). On 16 December the plan was reported as wider: retire mplex together with TCP and Noise in the fork after
>   Glamsterdam.

## 17.8 Securing QUIC: TLS 1.3 with a libp2p certificate

### 17.8.1 The problem

QUIC cannot run without TLS 1.3. TLS normally authenticates a server with a certificate chain that ends at a
certificate authority, and it checks a domain name. A peer-to-peer node has neither: it has a secp256k1 key and a peer
ID. Worse, TLS libraries support only some key types for certificates, and secp256k1 is rarely one of them. The libp2p
TLS design notes from the time say that Go supported only RSA and ECDSA certificates, and "I'm not aware of any plans
for Secp256k1".

### 17.8.2 The libp2p certificate

libp2p's answer, in the libp2p TLS specification, mirrors the Noise binding of Section 17.6.3:

1. Each side generates a certificate key that "SHOULD NOT be related to the host's key" (for example a P-256 ECDSA
   key), possibly a new one per connection, and makes a **self-signed certificate** with it.
2. The certificate carries the **libp2p Public Key Extension**, an X.509 extension with the object identifier
   `1.3.6.1.4.1.53594.1.1`. It contains a `SignedKey`: the host's public key as the same `PublicKey` protobuf as in
   Section 17.3.2, and a signature by the host key over the string `libp2p-tls-handshake:` followed by the
   certificate's public key (as a DER `SubjectPublicKeyInfo`).
3. Both sides send exactly one certificate. The server "MUST require client authentication". Each side checks the
   certificate's self-signature, its validity dates, the extension, and the host-key signature, then derives the peer
   ID. The client "MUST verify that the peer ID derived from the certificate matches the peer ID they intended to
   connect to".
4. ALPN must be `"libp2p"`; "QUIC enforces the use of ALPN, so the handshake will fail if both peers can't agree".

> **Example.** The libp2p TLS specification's test vector 3 is a valid certificate for a secp256k1 peer ID. It starts
> with `30 82 01 ba`: a DER SEQUENCE of 0x01ba = 442 bytes, so the certificate is 446 bytes in total. Inside the
> extension one finds `04 25 08 02 12 21 02 06 dc 69 ...`: an OCTET STRING of 0x25 = 37 bytes, which is exactly the
> secp256k1 `PublicKey` protobuf of Section 17.3.2. It is followed by `04 46 30 44 ...`: a 70-byte DER ECDSA signature
> by the secp256k1 host key. The certificate authenticates peer ID
> `16Uiu2HAkutTMoTzDw1tCvSRtu6YoixJwS46S1ZFxW8hSx9fWHiPs`.

The design notes explain why the host key does not sign the certificate directly, even when it could. Using the host
key for the certificate would save "about ~150 bytes" and one signature check, but would not work for all key types,
and "for ECDSA keys, the size of all handshake messages combined is less than 900 bytes, so having a slightly larger
certificate won't require us to send more (TCP / QUIC) packets". The design accepts two signature checks per side
for one uniform mechanism.

The 900-byte figure needs care, because Section 17.9.2 gives larger numbers. The note does not say what it counts. Our
estimate for the server's flight (from `ServerHello` to `Finished`, with one 446-byte certificate) is about 800 bytes,
and for all TLS messages of both sides about 1.7 KB. So "less than 900 bytes" fits one flight, the server's, which is
the largest; it does not fit the whole exchange. It also leaves out QUIC's padding (Section 17.9.2), which RFC 9000
requires whatever the TLS size. The note's argument survives this correction: 150 more bytes would still leave the
server's flight inside one 1,200-byte datagram.

One subtle point: TLS 1.3 lets the client finish its side of the handshake before the server has checked the client's
certificate. The libp2p TLS specification says so explicitly: the client "can already send application data. If
certificate verification fails on the server side, the server will close the connection without processing any data
that the client sent."

### 17.8.3 What QUIC removes from the stack

On the QUIC path there is no security negotiation, because QUIC always uses TLS 1.3, and no multiplexer negotiation,
because QUIC has streams. The only multistream-select left is the per-stream one. TLS 1.3 also negotiates its key
exchange group and cipher suite inside the handshake. This turns out to matter for the post-quantum transition:
a TLS library can add a new key-exchange group without any change to libp2p (Section 17.12).

> **Design decision: TCP first, QUIC primary later**
>
> - **The question.** Which transport is the baseline that every client must support? Decided in 2019 for genesis;
>   changed on 6 July 2026.
> - **The options.** (a) TCP only. (b) TCP required, QUIC optional (the genesis choice). (c) QUIC primary, TCP as a
>   required fallback (the 2026 choice). (d) QUIC only, which Lodestar calls "a desirable end-game foundation".
> - **The choice and the reason.** In 2019, (b): the genesis rationale says "The QUIC standard is still not finalized
>   (at working draft 22 at the time of writing), and not all mainstream runtimes/languages have mature ... QUIC
>   support. One remarkable example is node.js". In 2026, (c), by consensus-specs PR #5330 (authored by a Lodestar
>   developer, merged 2026-07-06, written as an "Alternative to #3866"). The new rationale: QUIC "has since been
>   standardized as RFC 9000 and is widely implemented across the libp2p ecosystem. Its native stream multiplexing,
>   built-in TLS 1.3 security, lower connection-establishment latency (including 0-RTT), and superior NAT-traversal
>   properties make it a better fit". It also solved the muxer problem of Section 17.7 without a yamux step.
> - **The objections.** A libp2p developer wanted to keep TCP because "ocassionally middleboxes block UDP traffic"; a
>   Nimbus developer answered that "we already have a de-facto hard requirement on UDP working (discv5)". A Teku
>   developer warned of users whose UDP port forwarding is broken: they "can rely on the MPLEX fallback and might not
>   even know they have some issue with their UDP config". A reviewer replaced "dial QUIC first" with a softer SHOULD,
>   because dialers use "happy eyeballs like" logic, and doubted the rationale's claim that QUIC traffic may look like
>   HTTP/3: "We'd need ECH to make this work otherwise the ALPN is still sent in cleartext." (ECH, Encrypted Client
>   Hello, is a TLS extension that hides the `ClientHello` contents.) The ALPN value is the
>   string `libp2p`, so an observer can still recognise the traffic.
> - **If we had chosen differently.** QUIC as primary from genesis was not possible in practice: the RFC appeared
>   in 2021 and one client's runtime (Node.js) had no usable QUIC. TCP only would have left Ethereum with the mplex
>   problem and no exit. QUIC only today, option (d), would remove a whole column of Figure 17.1 (Noise, mplex, yamux,
>   two negotiations), but home users with broken UDP would lose connectivity silently, and every TCP-only peer would
>   be cut off at once. Connection setup is where the gain is easiest to measure: Section 17.9 shows three round trips
>   to a first answer on QUIC against six on TCP.
> - **Status.** Specification text: Mainnet rule since 2026-07-06 (both transports MUST, QUIC preferred). Client
>   adoption differs: Nimbus did not yet enable QUIC by default in June 2026, and Teku added QUIC in September 2026
>   (Discord record). Note that the description of PR #5330 says TCP becomes SHOULD and mplex MAY, but the merged text
>   says both transports MUST and mplex MUST for TCP; the merged text is what counts. Since 16 December 2026 the plan
>   is option (d): TCP with Noise is to be retired in the fork after Glamsterdam (planned, not yet specified).

## 17.9 One connection, step by step

We now put the layers together. The home node in Lisbon (A) dials the data-centre node in Frankfurt (B) and sends a
`Status` request, the first thing a consensus dialer must do on a new connection (Chapter 22). We assume a one-way
latency of 50 ms, so one **round trip time (RTT)** is 100 ms, at the low end of the reference network's 50-100 ms.
We count bytes of payload above TCP and UDP; IP, TCP and UDP headers are not included. The byte counts are derived
from the specifications in this chapter, not measured.

### 17.9.1 TCP + Noise + yamux

Figure 17.2 - TCP fallback path, dialer's view (RTT = 100 ms)

```mermaid
sequenceDiagram
    participant A as A, Lisbon (dialer)
    participant B as B, Frankfurt
    Note over A,B: t = 0 ms, RTT 1
    A->>B: TCP SYN
    B-->>A: TCP SYN-ACK
    Note over A,B: t = 100 ms, RTT 2
    A->>B: ACK + mss "/multistream/1.0.0" "/noise", 28 B
    B-->>A: mss echo, 28 B
    Note over A,B: t = 200 ms, RTT 3
    A->>B: Noise msg 1: e, 34 B
    B-->>A: Noise msg 2: e, ee, s, es + id payload, 210 B
    Note over A,B: t = 300 ms, RTT 4
    A->>B: Noise msg 3: s, se + id payload, 178 B<br/>+ encrypted mss "/yamux/1.0.0", 52 B
    B-->>A: encrypted mss echo, 52 B
    Note over A,B: t = 400 ms, RTT 5
    A->>B: yamux SYN, stream 1: mss + status/2 id<br/>12 + 64 B, in a Noise frame (+18 B): 94 B
    B-->>A: yamux ACK + echo, 94 B
    Note over A,B: t = 500 ms, RTT 6
    A->>B: Status request (about 110 B + framing)
    B-->>A: Status response
    Note over A,B: t = 600 ms: A knows B's head,<br/>finalized checkpoint, fork
```

Time runs down the page; each note marks the start of a round trip. In the labels, mss means multistream-select 1.0
and id payload means the identity key plus its signature.

Step by step:

1. **TCP handshake (RTT 1).** No libp2p bytes yet.
2. **Security negotiation (RTT 2).** A pipelines the multistream-select header and `/noise` (Section 17.5); B echoes.
   An observer sees these 28 bytes in clear text and learns that this is a libp2p connection.
3. **Noise XX (RTT 3, and half of RTT 4).** After message 2, A has checked B's identity signature and peer ID. A sends
   message 3 and, in the same flight, the first encrypted bytes: the muxer proposal. Each encrypted Noise transport
   message costs 2 bytes of length and 16 bytes of tag, so the 34-byte proposal (`/multistream/1.0.0` 20 bytes,
   `/yamux/1.0.0` 14 bytes) becomes 52 bytes.
4. **Muxer negotiation (RTT 4).** B can process the proposal only after message 3 has authenticated A. It echoes.
5. **Stream negotiation (RTT 5).** A opens yamux stream 1 with a SYN and the 64 bytes of `/multistream/1.0.0` plus
   `/eth2/beacon_chain/req/status/2/ssz_snappy`.
6. **The request (RTT 6).** A sends the `Status` message: 92 bytes of SSZ (`fork_digest`, `finalized_root`,
   `finalized_epoch`, `head_root`, `head_slot`, `earliest_available_slot`), length-prefixed and Snappy-framed (Chapter
   22). B answers with its own `Status`.

So the first useful answer arrives after **6 RTT = 600 ms**. The setup bytes in front of it are about 28 + 28 + 422 +
52 + 52 = 582 bytes, plus 188 bytes for the stream negotiation.

Two optimisations cut this down. **Inlined muxer negotiation** (Section 17.7.4) removes RTT 4: 5 RTT. **Optimistic
stream negotiation**, sending the `Status` request together with the stream proposal, removes RTT 5: 4 RTT. Neither is
required by the consensus specification, and both depend on the libraries.

### 17.9.2 QUIC

Figure 17.3 - QUIC primary path, client's view (RTT = 100 ms)

```mermaid
sequenceDiagram
    participant A as A, Lisbon (client)
    participant B as B, Frankfurt
    Note over A,B: t = 0 ms, RTT 1
    A->>B: Initial: ClientHello (X25519 key share,<br/>ALPN "libp2p"), padded to >= 1,200 B
    B-->>A: Initial: ServerHello
    B-->>A: Handshake: EncryptedExtensions,<br/>CertificateRequest, Certificate (446 B cert)
    B-->>A: Handshake, continued: CertificateVerify, Finished
    Note over A,B: t = 100 ms, RTT 2
    A->>B: Handshake: Certificate, CertificateVerify, Finished
    A->>B: + 1-RTT data on stream 0:<br/>mss + status/2 protocol id, 64 B
    B-->>A: mss echo, 64 B
    Note over A,B: t = 200 ms, RTT 3
    A->>B: Status request
    B-->>A: Status response
    Note over A,B: t = 300 ms: A knows B's head,<br/>finalized checkpoint, fork
```

The figure is read like Figure 17.2: one note per round trip, mss for multistream-select 1.0. Arrows that follow
each other in the same direction travel together in one flight: B's three arrows in RTT 1 are one flight, and so
are A's two arrows in RTT 2.

Step by step:

1. **QUIC and TLS 1.3 together (RTT 1).** A's first packet is a QUIC Initial with the TLS `ClientHello`. RFC 9000
   requires that "UDP datagrams containing Initial packets have UDP payloads of at least 1200 bytes, adding PADDING
   frames as necessary", so A's first datagram is at least 1,200 bytes even though the `ClientHello` is smaller. The
   padding has a purpose: before B has validated A's address, B "MUST NOT send more than three times as many bytes as
   the number of bytes they have received". A 1,200-byte Initial lets B answer with up to 3,600 bytes, enough for its
   whole flight including the 446-byte libp2p certificate. B must pad too: a server datagram that carries an
   ack-eliciting Initial packet, here the one with the `ServerHello`, must also be at least 1,200 bytes (RFC 9000,
   Section 14.1). B's flight also asks A for a certificate
   (`CertificateRequest`), because the libp2p TLS specification requires client authentication.
2. **Client certificate and first stream (RTT 2).** A checks B's certificate and peer ID, then sends its own
   certificate, `CertificateVerify` and `Finished`. In the same flight it opens a QUIC stream and sends the
   multistream-select proposal. There is no security negotiation and no muxer negotiation. B checks A's certificate and
   echoes the protocol.
3. **The request (RTT 3).** As in the TCP case.

The first answer arrives after **3 RTT = 300 ms**, half the TCP figure. With optimistic stream negotiation it would be 2
RTT. In bytes, QUIC is *larger* than the TCP path. Count the TLS messages first. A's `ClientHello` is roughly 250-300
bytes. B's flight is about 800 bytes: `ServerHello` about 90, `EncryptedExtensions` (ALPN and QUIC transport
parameters) about 100, `CertificateRequest` about 40, `Certificate` about 460 (the 446-byte certificate plus framing),
`CertificateVerify` about 80 (a 70-72-byte signature) and `Finished` 36. A's second flight (`Certificate`,
`CertificateVerify`, `Finished`) is about 575 bytes. All TLS messages together are therefore about 1.7 KB. Then add
padding. RFC 9000 (Section 14.1) requires every client datagram that carries an Initial packet, and every server
datagram that carries an ack-eliciting Initial packet, to be at least 1,200 bytes. A's first datagram and B's first
datagram are padded to 1,200 bytes each; A's second datagram is padded too when it also carries an Initial packet
that acknowledges B's. On the wire the handshake is therefore about 3 to 3.6 KB, against about 580 bytes for TCP +
Noise + yamux. These QUIC figures are estimates from the message contents, not measurements; the size of the
transport parameters and extensions depends on the library, and acknowledgements add a little more. For a connection that will carry megabytes of gossip, neither number matters.
The round trips do.

### 17.9.3 Comparing the two paths

Table 17.3 - Round trips until the first req/resp answer (derived; RTT 100 ms within Europe, 300-400 ms between
continents)

| Path | RTT to first answer | Lisbon-Frankfurt (100 ms) | Intercontinental (300-400 ms) | Setup bytes (approx.) |
|---|---|---|---|---|
| TCP + mss + Noise XX + mss + yamux + mss stream | 6 | 600 ms | 1.8-2.4 s | 580 B + 188 B per stream |
| same, muxer inlined in Noise | 5 | 500 ms | 1.5-2.0 s | about 510 B + 188 B per stream |
| same, also optimistic stream negotiation | 4 | 400 ms | 1.2-1.6 s | about 510 B + 188 B per stream |
| QUIC v1 + TLS 1.3 + mss stream | 3 | 300 ms | 0.9-1.2 s | about 3-3.6 KB (1.7 KB of TLS messages) |
| QUIC, optimistic stream negotiation | 2 | 200 ms | 0.6-0.8 s | about 3-3.6 KB |

The cl-networking notes reach the same counts in a slightly different form: "~5" round trips on TCP and "~2" on
QUIC *before the first application byte can be sent*, which is one round trip less than the first *answer* in
Table 17.3.

Does this matter if connections last for hours? Two observations say yes. First, many connections do not last: a
ProbeLab measurement node on the Holesky testnet saw about 80% of its connections dropped within seconds (2024). Every
short-lived connection pays the full setup. Second, a node often needs a *new* peer at a bad moment: for example a peer
on the attestation subnet it must serve in the next slot (Chapter 21), or a peer that custodies a missing data column
(Chapter 23). There, the difference between 1.8 s and 0.9 s to an intercontinental peer is a large part of a 12-second
slot.

### 17.9.4 What happens next

When the connection is up, several streams open almost at once:

- **gossipsub.** Each side opens one long-lived stream with protocol `/meshsub/1.1.0` and sends its subscriptions,
  one entry per topic; a Fulu node with its attestation, sync committee and data column subnets has about 70 topics.
  Then mesh building starts (Chapter 19).
- **req/resp.** `Status` from the dialer (it "MUST" send it), usually `GetMetaData` and later `Ping` to track the
  peer's subnets; `Goodbye` with a reason code when one side disconnects (Chapter 22).
- **identify** (Section 17.10), which the specification does not require but which all clients use in practice.

If the `Status` shows a different fork digest, the node says `Goodbye` and closes the connection: all the work of
Figure 17.2 or 17.3 is lost. This is one reason why the ENR carries the fork digest in its `eth2` field: a node can
filter peers before it dials (Chapter 18).

## 17.10 identify, and the protocols Ethereum defines itself

**identify** (protocol ID `/ipfs/id/1.0.0`) lets a peer ask another peer to describe itself. The asking side opens a
stream; the other side sends one `Identify` protobuf and closes the stream. A push variant, `/ipfs/id/push/1.0.0`,
sends updates when something changes. The message has six fields:

```text
message Identify {
  optional string protocolVersion = 5;  // family of protocols, free text
  optional string agentVersion = 6;     // implementation, e.g. "name/version"
  optional bytes publicKey = 1;         // PublicKey protobuf (Section 17.3.2)
  repeated bytes listenAddrs = 2;       // multiaddresses the peer listens on
  optional bytes observedAddr = 4;      // the address the peer sees for *you*
  repeated string protocols = 3;        // protocol IDs it accepts streams for
}
```

Two fields are useful to an Ethereum node. `observedAddr` tells the home node which public address and port its
peers see, so it can detect its NAT. `agentVersion` names the client software and version, which is useful for
debugging and for network crawlers (Chapter 18); it is also a privacy leak, because it tells an attacker which
implementation, and which known bugs, a node has.

The consensus specification does not mention identify at all (**status:** used on mainnet through the libraries'
defaults, not specified by Ethereum). It is used because the libraries enable it by default,
and the dependency lists in Table 17.1 include it (Lighthouse and Grandine enable the `identify` feature of
rust-libp2p; Lodestar depends on `@libp2p/identify`). An unspecified protocol can still break interoperability. In
August 2026 a devnet operator reported that Teku needed 5-7 s to answer identify, while go-libp2p had just introduced
a strict 5 s timeout.

For everything that matters to consensus, Ethereum defines its own messages in the req/resp domain instead of using
libp2p's generic ones: `Status` instead of a protocol-version check, `Ping` and `GetMetaData` to track a peer's
subnet subscriptions, and `Goodbye` with Ethereum-specific reason codes. Chapter 22 explains them.

## 17.11 What Ethereum does not use from libp2p

libp2p is a large toolbox, built first for IPFS. Ethereum takes a small part of it. Table 17.4 lists the main parts it
leaves out and what replaces them.

Table 17.4 - libp2p components that the consensus layer does not use (phase0 specification, November 2026)

| libp2p component | Ethereum's position | Replacement | Chapter |
|---|---|---|---|
| Kademlia DHT (peer and content routing) | not used | discv5 with ENRs, shared with the execution layer | 18 |
| circuit relay, AutoNAT, AutoRelay | excluded: endpoints "must be publicly dialable" | port forwarding by the operator | 17.4, 18 |
| pubsub message signing (`from`, `seqno`, `signature`, `key`) | forbidden: `StrictNoSign` | validator signatures inside the messages | 17.11, 19 |
| default pubsub message ID (`from` + `seqno`) | overridden | 20-byte content hash of the decompressed data | 19 |
| negotiated compression | none in libp2p | Snappy, applied by the application | 3, 22 |
| WebSockets, WebRTC, WebTransport | allowed, not required | none | - |
| multiselect 2.0 | allowed as MAY, never specified | multistream-select 1.0 | 17.5 |

The phase0 rationale gives the reason for the first line: the libp2p Kademlia DHT is "a fully-fledged DHT
protocol/implementations with content routing and storage capabilities, both of which are irrelevant in this context",
and sharing discv5 with the execution layer gives an "additive effect on network size that enhances resilience". Chapter 18 tells
that decision in full. For compression, the rationale explains that libp2p had no negotiable compression and that
compression "tends not to be a one-size-fits-all problem", so the application compresses.

The third line deserves its own box, because it is the clearest case where Ethereum turned *off* a libp2p security
feature on purpose.

> **Design decision: no libp2p signatures on gossip messages (`StrictNoSign`)**
>
> - **The question.** libp2p pubsub, by default, lets the author of every message sign it: the message carries `from`
>   (the author's peer ID), `seqno` (a sequence number), `signature` and optionally `key`. Should Ethereum keep this?
>   Decided in 2020, before genesis (issue #1981, PR #2060).
> - **The options.** (a) Keep libp2p signing and verify it. (b) Send the fields but do not verify them (what several
>   clients did in mid-2020). (c) Omit all four fields and reject any message that has them: the `StrictNoSign` policy.
> - **The choice and the reason.** (c). The rationale says the fields would "Expose origin of sender (`from`), type of
>   sender (based on `seqno`)", "Add extra unused data to the gossip, since message IDs are based on `data`", and
>   "Introduce more message validation than necessary". Every message that matters is already signed by a *validator*
>   key (Chapter 2), and that signature is what the network checks. A specification author described the mixed state
>   before the decision: "some clients use it, some randomize it, some verify it - it's a privacy issue - with enough
>   effort, you can cause a little peer-scoring chaos." A Lighthouse developer put the goal simply: "We don't want the
>   publisher to be verified or known." The change was rolled out in stages on the Medalla testnet (first accept empty
>   fields, then send them empty by default, then enforce strictly) and merged on 30 September 2020.
> - **If we had chosen differently.** With (a), every gossip message would name the peer ID of the node that first
>   published it. For a validator's attestation, that is the node that runs the validator: the network would hand out
>   the mapping from validators to IP addresses for free (Chapter 24 shows that timing already leaks much of it). Each
>   message would also grow by roughly 125 bytes: `from` about 41 bytes (39-byte peer ID plus tag and length),
>   `seqno` 10 bytes, `signature` about 73 bytes. On a 240-byte `SingleAttestation` that is about 50% more, and every
>   node would check one more secp256k1 signature per message. One property would be gained: a relay could prove which
>   peer *originated* a message and score it, instead of only scoring the neighbour that delivered it (Chapter 20). With
>   (b), the network would carry the cost and the privacy leak without the benefit.
> - **Status.** Mainnet since genesis (December 2020).

### 17.11.1 Back to the opening problem

The chapter began with five jobs between an address and a conversation. libp2p does all five. The transport (QUIC,
or TCP as a fallback) reaches the peer. Noise XX or TLS 1.3, each with a secp256k1 signature binding, proves both
identities and encrypts. QUIC streams, or yamux and mplex on TCP, carry many conversations at once. multistream-select
1.0 names the protocol of each stream. identify tells each side what the other supports and which address it sees.
The cost is between three and six round trips before the first answer, and a dependence on five libraries that must
move together.

Two new problems remain, and they are the subject of the next chapters. First, the stack connects to *a* peer, but it
does not say *which* peers to connect to: a node needs peers on the right subnets, from many operators, and not all
from Mallory. That is Chapter 18 (Discovery and peer management on the consensus layer). Second, a connection carries
a message to *one* peer, but a block must reach about 8,000 consensus-layer nodes within seconds. That is Chapter 19 (Gossipsub I: the
mesh).

## 17.12 What changes in the post-quantum era

Every key in this chapter is an elliptic-curve key. Table 17.5 lists them and what a quantum computer able to run
Shor's algorithm would do to each (Chapter 25 explains the threat).

Table 17.5 - Quantum exposure of the libp2p stack as Ethereum uses it

| Key or primitive | Where | Role | What breaks | When it hurts |
|---|---|---|---|---|
| X25519 ephemeral keys | Noise XX (`e`, `ee`), TLS 1.3 key share | session confidentiality | recorded sessions can be decrypted | later: "harvest now, decrypt later" |
| X25519 Noise static key | Noise XX (`s`, `es`, `se`) | binds the session to the signed key | same as above | later |
| secp256k1 identity key | Noise payload `identity_sig`, TLS extension `SignedKey`, ENR signature | peer authentication | an attacker can impersonate any peer ID | only once a quantum computer exists |
| ECDSA certificate key (e.g. P-256) | libp2p TLS certificate | self-signature | certificate forgery | same |
| peer ID = 37-byte secp256k1 key | everywhere | naming | the name itself must change | at migration |

The two failure modes differ in time. Confidentiality can be broken *retroactively*: an adversary who records Noise or
TLS traffic today could decrypt it once a quantum computer exists. Authentication can only be broken *live*: a forged
handshake is useful only while the forger is connected. This is why the post-quantum work on transports starts with key
exchange.

**What already happened (as of December 2026).** On QUIC, TLS 1.3 negotiates its key-exchange group inside the
handshake (Section 17.8.3), so a TLS library can offer a hybrid group without any libp2p change. go-libp2p uses Go's
TLS library, whose defaults offer the hybrid group X25519MLKEM768; rust-libp2p PR #6568 (merged in July 2026) says
that "go-libp2p's tls implementation advertises hybrid X25519MLKEM768 key exchange in client hello" and switches
rust-libp2p's TLS to a provider that supports it. At All Core Devs consensus call (ACDC) #191 (2026-11-12) it was said,
according to the call summary, that "~80% of CL network already uses hybrid key exchange via go-libp2p". This is an
oral estimate. In December one mainnet node measured it for a day: 96 % of its inbound and 76 % of its outbound QUIC
connections used the hybrid group (Chapter 38, Section 38.6.1). The group is negotiated only when both sides support
it. The hybrid key shares add about 2.3 KB (1,216 instead of 32
bytes from the client, 1,120 instead of 32 from the server), so the `ClientHello` alone no longer fits in one
1,200-byte Initial datagram, but no round trip is added. **Status:** Mainnet through library defaults (go-libp2p;
rust-libp2p since July 2026), with no change to any Ethereum or libp2p specification.

**Since December 2026: which half is in doubt.** A hybrid key exchange stays secure if either of its two parts holds.
That property has not changed. What changed, in public, is which part people doubt. On 3 December 2026 an Ethereum
Foundation researcher said on All Core Devs execution call (ACDE) #250 that a classical attack on elliptic curves
exists, and wrote on X that secp256k1 "can no longer be considered unconditionally safe". On 2 December 2026 the
cryptographer Filippo Valsorda read a US government advisory as a hint that 256-bit curves such as X25519 and P-256 are
"likely broken or significantly weaker". We could not read the advisory first-hand, and his reading is an
interpretation. No attack is published, and no key is known to be broken. Our own inference, not a statement of any
source: if the doubt were right, the X25519 half of X25519MLKEM768 would be the weak half, and ML-KEM would carry the
protection alone. Two keys of this chapter are not hybrid at all: the secp256k1 identity key and the TLS certificate
key (P-256 in the usual case). A classical attack on such a key would allow forged handshakes before any quantum
computer exists. Section 25.9.3 (the account of December 2026) gives the statements in their words; Chapter 38
compares the options.

**What has not happened.** Noise on the TCP fallback is still classical. The planned retirement of TCP with Noise
(Section 17.2.1) would remove this case from Ethereum; that is our inference, not a reason that the plan gives.
Because the Noise suite is fixed (Section 17.6.2), a hybrid version needs a new protocol ID. The proposal
`/noise-mlkem768-hfs/0.1.0` (libp2p specs issue #723, draft PR #727, rust-libp2p PR #6481, all open) mixes an
ML-KEM-768 encapsulation into XX: message 1 grows by 1,184 bytes and message 2 by 1,088 bytes plus a tag; with empty
payloads the messages are 1,216, 1,200 and 64 bytes, still three messages. It keeps the secp256k1 identity signatures.
And it exposes a weakness of Section 17.5: the security protocol is chosen by multistream-select in clear text, so an
attacker on the path can answer `na` to the hybrid ID, and both peers silently fall back to classical `/noise`. A
reviewer demonstrated this downgrade with two js-libp2p nodes in 2026; the only mitigation proposed so far is a mode
that refuses `/noise` altogether. **Status:** Proposed (open libp2p pull requests; no consensus-specs text as of 23
December 2026).

**Outside libp2p.** A draft of December 2026, `transport/quic.md` (network-specs pull request #340, open), describes
QUIC between nodes without libp2p. TLS 1.3 must support X25519MLKEM768, both nodes present a certificate whose key is
an ML-DSA-44 node key, and the ALPN value is `ethp2p/1`. Each side checks the certificate hash against the other
side's ENR. It is written for Ethereum nodes in general, and no consensus specification uses it. Chapters 6 and 38
discuss it.

**What Izar changes here.** The post-quantum fork after Hegotá, Izar, replaces validator signatures (PQ Orbit,
Section 31.6). It changes no transport, handshake or node identity, and it needs no new P2P protocol.

**Identity is the harder part.** A post-quantum signature key does not fit in 42 bytes, so by the peer-ID rule of
Section 17.3.2 a post-quantum peer ID would be a SHA-256 multihash, and the full key would have to travel in every
handshake. libp2p PR #710 (open) estimates a handshake with hybrid key exchange plus ML-DSA-65 identities on both sides
at "~9,400 B", against "~500 B" for classical XX. And because Ethereum uses one key for discv5, the ENR and libp2p
(Section 17.3.1), the libp2p identity cannot change without discovery changing too, where the ENR is limited to 300
bytes. Chapter 38 (Secure channels and node identity after elliptic curves) treats these replacements, their sizes and
the order in which they could be deployed.

## Summary

- libp2p turns an address into many secured, named conversations in layers: transport, security, multiplexing,
  per-stream protocol negotiation; Ethereum's phase0 specification fixes one profile of it so that five libraries can
  interoperate.
- A consensus peer ID is the identity multihash of the 37-byte protobuf of the node's 33-byte secp256k1 key (39 bytes,
  `16Uiu2HA...` in text); the same key signs the ENR and derives the discv5 node ID, so the ENR alone is enough to dial
  and verify a peer.
- Since 6 July 2026, QUIC is the primary transport and TCP the required fallback; at genesis TCP was the baseline
  because QUIC was still an IETF draft and some runtimes, such as Node.js, lacked it.
- On TCP, Noise XX with the fixed suite `Noise_XX_25519_ChaChaPoly_SHA256` secures the connection in 1.5 round trips
  and about 422 bytes; a secp256k1 signature over `noise-libp2p-static-key:` and the X25519 static key binds the
  session to the identity.
- On QUIC, TLS 1.3 carries the identity in a self-signed certificate with the extension `1.3.6.1.4.1.53594.1.1`; both
  sides must present a certificate, and the client must check the peer ID it expected.
- multistream-select 1.0 negotiates the security protocol and the muxer on TCP, and the protocol of every stream on
  both transports, at one round trip each unless pipelined; its successor multiselect 2.0 never arrived.
- mplex is still the only muxer every client must support on TCP, although it has no flow control and libp2p
  deprecated it in February 2025; the clients chose to leave it by moving to QUIC instead of adopting yamux, and its
  removal waits for Glamsterdam on mainnet. TCP with Noise and mplex are planned to go in the fork after it.
- A first req/resp answer takes about 6 round trips on TCP + Noise + yamux and 3 on QUIC: 600 ms against 300 ms between
  Lisbon and Frankfurt, and up to 2.4 s against 1.2 s between continents.
- Ethereum leaves out large parts of libp2p (the Kademlia DHT, relays and AutoNAT, pubsub signing, default message IDs,
  compression) and turned off message signing on purpose to protect the origin of messages.
- Every key in the stack is an elliptic-curve key: QUIC connections already negotiate hybrid X25519MLKEM768 key exchange
  where both libraries offer it, while Noise, identity signatures and peer IDs are still classical (Chapter 38). Since
  December 2026 the half of the hybrid that is publicly doubted is the elliptic-curve one (Section 25.9.3), and the
  identity and certificate keys are not hybrid.

## Check yourself

1. A client receives an ENR with a `secp256k1` entry and a `quic` port but no `tcp` port. Write the multiaddress it
   dials, and explain how it will know, during the handshake, that it reached the right node.
2. Compute the peer ID length in bytes for an Ed25519 key (32-byte key). Is it hashed? Why does it start differently
   from an Ethereum peer ID in text?
3. In Noise XX, why does the listener reveal its identity to any dialer, while the dialer's identity is protected
   against an active attacker? Does this property help an Ethereum node?
4. Why can an Ethereum node not use the Noise IK pattern to save half a round trip, although it knows the listener's
   key from the ENR?
5. A home node with a 20 Mbit/s uplink serves a 1 MiB response on mplex while it must gossip a 240-byte vote. Estimate
   the worst-case delay of the vote, and say what yamux and QUIC change.
6. Count the round trips to the first `Status` answer on TCP + Noise + yamux with inlined muxer negotiation and
   optimistic stream negotiation. What is the time to a peer with a one-way latency of 150 ms?
7. On QUIC the handshake sends more bytes than on TCP + Noise. Where do the extra bytes come from, and why does RFC
   9000 require some of them?
8. What would break if one client turned on libp2p message signing (`from`, `seqno`, `signature`) for its gossip?
9. An attacker on the path wants a TCP connection between two hybrid-Noise-capable peers to use classical Noise. How
   can it do this, and why is the QUIC path not exposed in the same way?

### Answers

1. `/ip4/<ip>/udp/<quic>/quic-v1/p2p/<peer-id>`, with the peer ID built from the ENR's 33-byte key (Section 17.3.2).
   In the TLS handshake the server's certificate extension carries its public key and a signature; the client derives
   the peer ID from it and MUST abort if it differs from the expected one.
2. Protobuf: 2 + 2 + 32 = 36 bytes, at most 42, so the identity multihash is used, 38 bytes, not hashed. The key-type
   byte (1 instead of 2) and the length differ, so the base58 text differs from the first characters on (`12D3KooW...`
   instead of `16Uiu2HA...`).
3. The listener sends its signed identity in message 2, before message 3 tells it who the dialer is; the dialer sends
   its identity only after it has authenticated the listener. It does not help much: the node's key is public in its
   ENR anyway.
4. IK needs the listener's *Noise static* (X25519) key in advance, and the ENR carries only the secp256k1 identity key;
   libp2p also removed the IK-based "Noise Pipes" in 2020 as not worth the complexity.
5. 8,388,608 bits / 20 Mbit/s = about 0.42 s, because mplex cannot interleave inside a frame of up to 1 MiB. With
   yamux, at most 256 KiB per stream is in flight, about 0.10 s. With QUIC, streams are also independent when packets
   are lost.
6. TCP 1 + mss security 1 + Noise 1 + request with stream proposal 1 = 4 RTT. With RTT = 300 ms, about 1.2 s.
7. Datagrams that carry Initial packets are padded to at least 1,200 bytes (the client's first datagram, and the
   server's first one), and both sides send a self-signed certificate (446 bytes in the test vector) plus signatures.
   The TLS messages are about 1.7 KB; with padding the handshake is about 3 to 3.6 KB. The client's padding lets the
   server send up to three times as much before it has validated the client's address, which limits amplification
   attacks with spoofed source addresses.
8. Peers enforcing `StrictNoSign` would reject its messages, so its publications would not spread; and if accepted,
   the fields would reveal which node first published each message, linking validators to nodes.
9. The security protocol is negotiated by multistream-select in clear text before any key exists; the attacker
   answers `na` to the hybrid protocol ID and both sides fall back to `/noise`. On QUIC there is no such negotiation:
   the key-exchange group is chosen inside the TLS 1.3 handshake, whose transcript is authenticated.

## Terms introduced

- **libp2p** - a modular peer-to-peer networking library and set of specifications in which transport, security,
  multiplexing and protocols are separate, negotiated layers.
- **connection** - one secured link between two libp2p peers over one transport.
- **stream** - a reliable, ordered, two-way byte channel inside a connection that speaks exactly one protocol.
- **identity key pair** - the long-lived key pair from which a libp2p node derives its peer ID; secp256k1 on Ethereum.
- **peer ID** - a multihash of the protobuf-encoded public key; for keys of at most 42 bytes the identity multihash,
  so an Ethereum peer ID contains the 33-byte compressed secp256k1 key.
- **identity multihash** - a multihash with code `0x00` that contains the data itself instead of a hash.
- **multiaddress (multiaddr)** - a self-describing address such as `/ip4/198.51.100.7/udp/9001/quic-v1/p2p/<peer-id>`.
- **protocol ID** - the string that names a protocol in negotiation, such as `/noise` or `/yamux/1.0.0`.
- **multistream-select 1.0** - libp2p's negotiation protocol: length-prefixed, newline-terminated protocol IDs, echoed
  to accept or answered with `na`.
- **connection-level negotiation** - choosing the security protocol and the multiplexer of a TCP connection.
- **stream-level negotiation** - choosing the protocol of one stream.
- **multiselect 2.0** - a planned successor to multistream-select with fewer round trips that was never specified.
- **Noise** - a framework for building authenticated key-exchange handshakes from Diffie-Hellman operations.
- **handshake pattern** - the script of keys sent and Diffie-Hellman operations performed in a Noise handshake.
- **Noise XX** - the three-message Noise pattern in which both sides send their static keys, encrypted.
- **Noise static key** - the X25519 key a peer uses in Noise, separate from its identity key and signed by it.
- **identity binding** - the signature by the identity key over a handshake key, proving that the identity holder
  approved it.
- **chaining key** - the running secret in a Noise handshake into which every Diffie-Hellman result is mixed.
- **SecIO** - libp2p's early secure-channel protocol, rejected by Ethereum and later removed from libp2p.
- **stream multiplexer (muxer)** - a protocol that carries many streams over one byte pipe.
- **mplex** - a minimal libp2p muxer with varint headers and no flow control, deprecated by libp2p in 2025.
- **yamux** - a muxer with a 12-byte header and a per-stream flow-control window of 256 KiB.
- **flow control** - a mechanism that lets a receiver limit how much a sender may send on one stream.
- **head-of-line blocking** - a delay in which data waits behind earlier data that is lost or slow, even if it belongs
  to another stream.
- **inlined muxer negotiation** - choosing the muxer inside the Noise payloads or TLS ALPN to save one round trip.
- **libp2p Public Key Extension** - the X.509 extension (OID `1.3.6.1.4.1.53594.1.1`) that carries the host key and
  its signature in libp2p's self-signed TLS certificate.
- **ALPN** - the TLS extension that names the application protocol; `libp2p` for libp2p connections.
- **anti-amplification limit** - the QUIC rule that a server may send at most three times the bytes it received before
  it has validated the client's address.
- **identify** - the libp2p protocol (`/ipfs/id/1.0.0`) in which a peer describes its key, addresses, observed address,
  agent and protocols.
- **AutoNAT / circuit relay / AutoRelay** - libp2p services for reachability testing and relaying through third
  nodes, which Ethereum excludes.
- **StrictNoSign** - the pubsub policy that forbids the `from`, `seqno`, `signature` and `key` fields in gossip
  messages.
- **round trip time (RTT)** - the time for a packet to reach a peer and for the answer to come back.

## Sources and further reading

Primary sources:

- Ethereum consensus specifications, phase0 networking, sections "Network fundamentals", "ENR structure" and "Design
  decision rationale" (commit `2ea9d96`, 2026-11-17):
  https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md - the profile, and the reasons
  for transports, Noise, mplex/yamux, multistream-select, `StrictNoSign` and discv5.
- Fulu networking (`specs/fulu/p2p-interface.md`) - `Status` v2 fields.
- libp2p Noise specification: https://github.com/libp2p/specs/tree/master/noise - XX pattern, handshake payload,
  identity binding, framing, design considerations.
- libp2p TLS specification: https://github.com/libp2p/specs/blob/master/tls/tls.md - certificate extension, test
  vectors; also `tls/design considerations.md` in the same repository for the size and signature trade-offs.
- libp2p QUIC (`quic/README.md`), connections and multistream-select (`connections/README.md`, `simopen.md`,
  `inlined-muxer-negotiation.md`), peer IDs (`peer-ids/peer-ids.md`), identify (`identify/README.md`) and addressing
  (`addressing/README.md`) in `libp2p/specs` at commit `c750236` (2026-10-09).
- mplex: https://github.com/libp2p/specs/tree/master/mplex - format and the 2025 deprecation notice.
- yamux: https://github.com/libp2p/specs/blob/master/yamux/README.md - header, flow control, ACK backlog.
- multistream-select: https://github.com/multiformats/multistream-select/ - the negotiation protocol.
- RFC 9000, QUIC: https://www.rfc-editor.org/rfc/rfc9000 - Section 8 for address validation, padding and the
  anti-amplification limit.
- EIP-778, Ethereum Node Records: https://eips.ethereum.org/EIPS/eip-778 - the record that carries the keys and ports.

Pull requests and issues (read for the history of each decision):

- consensus-specs PR #3866 "Deprecate mplex": https://github.com/ethereum/consensus-specs/pull/3866 - the 2024-2026
  debate about mplex, yamux and QUIC.
- consensus-specs PR #5330 "Mandate QUIC as primary transport": https://github.com/ethereum/consensus-specs/pull/5330 -
  the 2026 transport change and its objections.
- consensus-specs issue #1981 (https://github.com/ethereum/consensus-specs/issues/1981) and PR #2060
  (https://github.com/ethereum/consensus-specs/pull/2060) - the `StrictNoSign` decision and its staged roll-out.
- libp2p specs issue #553: https://github.com/libp2p/specs/issues/553 - mplex deprecation and Ethereum as the blocker.
- sigp/lighthouse PR #9365: https://github.com/sigp/lighthouse/pull/9365 - mplex disabled by default in Lighthouse.
- libp2p specs PR #727 (https://github.com/libp2p/specs/pull/727) and issue #723
  (https://github.com/libp2p/specs/issues/723) - hybrid ML-KEM Noise, sizes and the downgrade discussion.
- libp2p specs PR #710: https://github.com/libp2p/specs/pull/710 - post-quantum peer identities and handshake sizes.
- `transport/libp2p.md` in network-specs:
  https://github.com/ethereum/network-specs/blob/master/transport/libp2p.md - the consensus profile in one document.
- network-specs PR #340: https://github.com/ethereum/network-specs/pull/340 - the draft of QUIC between nodes.

Measurements and discussion:

- ProbeLab, "Gossipsub Network Dynamicity through GRAFTs and PRUNEs" (2024-06-06):
  https://ethresear.ch/t/gossipsub-network-dynamicity-through-grafts-and-prunes/19750 - connection churn of a
  measurement node.
- Eth R&D Discord, channels `#networking` and `#libp2p` (2019-2026), as summarised in this book's research notes - the
  SecIO-to-Noise switch, the mplex debates and the QUIC decision in the words of client developers.

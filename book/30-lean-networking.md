# Chapter 30. Lean networking: specification and devnets

> **In one paragraph.** Chapter 29 described the lean chain: 4-second slots, a vote from every validator in every slot,
> hash-based signatures (2,536 bytes in the specification, about 1.2 KB on the later devnets) and aggregate proofs of a
> few hundred kilobytes. This chapter describes the network that carried that chain on its devnets from October 2025 to
> the autumn of 2026. It is a cut-down copy of the beacon-chain network of Part IV: libp2p over QUIC only, gossipsub 1.2
> without peer scoring, no discovery, three request/response protocols, and a new topic layout for votes and aggregates.
> For every difference from the beacon chain we give the reason when the sources state one. Then we follow the six
> devnets and their measurements, which show where a beacon-style network stops working for post-quantum objects.
> Chapters 31 to 33 start from these results.

**You need:** Chapters 17 (libp2p), 18 (discovery and peer management), 19 and 20 (gossipsub), 21 (attestation
subnets and aggregation), 22 (request/response), 27 (aggregation by proofs), 29 (lean consensus).
**You will meet again:** Chapter 28 (the attestation pipeline in depth), Chapter 31 (PQ-Gasper and PQ-DC), Chapters 32
and 33 (ethp2p), Chapter 38 (post-quantum channels and identity), Chapter 43 (open problems).

## 30.1 A network for a chain that does not exist yet

In the summer of 2025 about ten client teams agreed to build the lean chain of Chapter 29. They worked in Rust, Zig,
C++, C, Go and Python. Most of them had never shipped a consensus client. They wanted a first interop devnet within
weeks, not years. Every node in that devnet had to find its peers, receive blocks and votes in well under a second,
and ask peers for missing blocks. So the teams needed a network specification before they needed almost anything else.

The objects on that network were also new. Table 30.1 compares them with their beacon-chain counterparts.

Table 30.1 - Objects on the wire: beacon chain (mainnet, November 2026) and lean `lstar` specification

| Object | Beacon chain | Lean `lstar` (leanSpec `0b7d33e`) |
|---|---|---|
| Validator signature | BLS, 96 bytes | XMSS, 2,536 bytes (computed from the spec constants) |
| Who signs, how often | each validator once per 32-slot epoch | each validator in every 4 s slot |
| Aggregate | one 96-byte BLS signature plus a bitfield | a proof of up to 512 KiB (`ByteList512KiB`), measured at about 185-256 KiB |
| Block signature | one BLS signature | one proof covering the proposer and all votes |

Two simple answers were available, and both fail.

**Naive answer 1: copy the beacon-chain network specification as it is.** The phase0-to-Fulu `p2p-interface.md` is the
most tested peer-to-peer specification in Ethereum. But it serves a different chain. It defines discovery with discv5
and subnet advertisement, about 200 gossip topics on Fulu (64 attestation subnets, 4 sync-committee subnets, 128
data-column subnets, and global topics for blocks, aggregates, exits, slashings and light-client updates), a
peer-scoring function tuned for those topics, and more than a dozen request/response protocols. Most of these serve
mechanisms that the lean chain does not have: epochs, sync committees, execution payloads, blobs, deposits and exits
(Chapter 29, section 29.2). A team that copied all of it would spend months on code that the devnet never uses, and
every unused rule is one more place where two clients can disagree.

**Naive answer 2: design a new network for the new objects.** The EF peer-to-peer team was already working on such a
stack (ethp2p, Chapters 32 and 33). But in 2025 it was research code with one implementation. Ten teams cannot
interoperate on a stack that has no specification yet.

The teams chose a third path: take the beacon-chain network, keep its wire formats, cut away everything the lean chain
does not need, and change only what the new objects force. A peer-to-peer researcher of the EF summarised the attitude
in October 2025: "For teams it was easiest to adopt something off the shelf vs start fresh at this stage. We want to
start simple, with prearranged topologies instead of unstructured pubsub, and focus on the pipelining architecture
itself". The new-stack research continued in parallel.

So this chapter is organised around four questions: what was **kept** from the beacon-chain network, what was
**dropped**, what was **added**, and what the **devnets taught**. Table 30.2 is the map. Each row returns in a later
section.

Table 30.2 - The lean network compared with the beacon-chain network (leanSpec `0b7d33e`, 2 September 2026)

| Area | Beacon chain (consensus-specs, Fulu) | Lean `lstar` | Kept, dropped or added | Section |
|---|---|---|---|---|
| Transport | QUIC primary, TCP (Noise; mplex required, yamux optional) as fallback | QUIC only | TCP dropped | 30.3 |
| Discovery | discv5 with ENR | static list of peers | discovery dropped | 30.4 |
| Gossip protocol | gossipsub v1.1 mandated; clients add peer scoring with their own parameters; v1.2 widely implemented | gossipsub v1.2 (`/meshsub/1.2.0`), no scoring | scoring dropped, IDONTWANT kept | 30.5 |
| Mesh parameters | D = 8, D_low = 6, D_high = 12, heartbeat 0.7 s | same | kept | 30.5 |
| `seen_ttl` | 768 s | 24 s | changed | 30.5 |
| Message-id, encoding | SHA-256 with snappy domains, SSZ + snappy | same function and encoding | kept | 30.5 |
| Votes | 64 subnets, VRF-selected aggregators, `beacon_aggregate_and_proof` | `attestation_{subnet_id}` plus one `aggregation` topic, opt-in aggregators | added | 30.6 |
| Gossip validation | explicit IGNORE/REJECT rules per topic | store-level checks only | rule tables dropped | 30.5 |
| Request/response | Status, Goodbye, Ping, MetaData, blocks, blobs, columns, light client | Status, BlocksByRoot, BlocksByRange | most dropped | 30.7 |
| Req/resp framing | response code + varint + snappy frames | same | kept | 30.7 |
| ENR | `eth2`, `attnets`, `syncnets`, `cgc`, `quic` ... | `eth2`, `attnets`, `quic`, new `is_aggregator` | `is_aggregator` added | 30.4 |

> **Status (23 December 2026).** Everything in this chapter is **Devnet** status. The lean network ran on the
> pq-devnet-0 to pq-devnet-5 test networks from October 2025; the interop calls ended in July 2026, and a shared devnet
> of three clients still ran in September 2026 (leanSpec issues #1210 and #1211). The specification is leanSpec
> (`leanEthereum/leanSpec`), whose specification has not changed since commit `0b7d33e` of 2 September 2026. On 29
> November 2026 the repository was archived (commit `657c740`), with a pointer to EthLib, a Lean 4 library that as of 23
> December 2026 has no lean-consensus modules (Chapter 29, Section 29.1). What this chapter quotes from leanSpec stays
> true as a record of the lean devnets. No mainnet fork uses this network. The scheduled post-quantum design, PQ Orbit
> (fork Izar), needs no aggregator and no proof on gossip (Chapter 31, Section 31.6). The unscheduled designs with
> aggregation, PQ-Gasper and PQ-DC, reuse some ideas of this chapter on the beacon-chain network.

## 30.2 The stack in one picture

Before we look at each layer, here is the whole stack of a lean node as the specification defines it. The Python
reference node in leanSpec implements every layer; the client teams wrote their own (section 30.10).

```mermaid
flowchart TD
    C["<b>consensus</b><br/>blocks, votes and<br/>aggregates; Status<br/>and requests"]
    E["<b>encoding</b><br/>SSZ, then snappy<br/>(block format: gossip,<br/>frame format: req/resp)"]
    G["<b>gossipsub v1.2</b><br/>/meshsub/1.2.0<br/>three topics"]
    R["<b>req/resp</b><br/>status, blocks_by_root,<br/>blocks_by_range,<br/>one stream per request"]
    M["<b>multistream-select 1.0</b><br/>protocol name per stream"]
    Q["<b>QUIC v1 streams</b><br/>TLS 1.3 inside QUIC<br/>ALPN #quot;libp2p#quot;"]
    U["<b>UDP / IPv4</b>"]
    P(["peers come from a static<br/>list of ENRs or multiaddrs"])
    C --- E
    E --- G & R
    G & R --- M
    M --- Q --- U
    U ~~~ P
```

Read the picture from the top down: each layer uses the one below it. The consensus messages are `SignedBlock`,
`SignedAttestation`, `SignedAggregatedAttestation`, `Status` and the requests. The middle row holds the two ways in
which they travel: gossipsub with its three topics `block`, `aggregation` and `attestation_{subnet_id}`, and
request/response. The rounded box at the bottom is not a layer: it says where a node gets its peers.

Compare it with the beacon-chain stack of Chapter 17. The upper half is the same design. The lower half lost its
alternatives: there is one transport, no separate security layer (Noise) and no separate multiplexer (yamux or
mplex). Discovery is gone entirely: the static list in the rounded box takes its place.

## 30.3 Transport and identity: QUIC only

### 30.3.1 The problem

A node in a 4-second slot has very little time to spare. Chapter 29 showed the schedule: the block arrives in the
first 800 ms interval, votes go out in the second, aggregates in the third. When a node connects to a new peer, or
reconnects after a connection drops, every round trip of the handshake is time in which it cannot send or receive
consensus messages. Large objects add a second problem: an aggregate of 250 KB and a 2.7 KB vote may travel to the
same peer at the same time, and the small vote should not wait behind the large proof.

### 30.3.2 The mechanism

The lean specification has exactly one transport:

- **QUIC v1 over UDP** (RFC 9000). The multiaddr of a lean node looks like `/ip4/192.168.1.1/udp/9000/quic-v1`.
- **TLS 1.3 inside QUIC**, with the libp2p certificate extension that binds the TLS key to the node's identity key,
  and the Application-Layer Protocol Negotiation (ALPN) value `"libp2p"` (`LIBP2P_ALPN_PROTOCOL` in
  `node/networking/config.py`).
- **Native QUIC streams** as the multiplexer. The reference code says it directly: "QUIC provides native encryption
  (TLS 1.3) and multiplexing, eliminating the need for Noise and yamux layers" (`transport/quic/connection.py`).
- **multistream-select 1.0** on every new stream, to agree on the protocol name (for example
  `/meshsub/1.2.0` or `/leanconsensus/req/status/1/ssz_snappy`).
- **Identity**: a secp256k1 key pair. The public key is sent compressed (33 bytes). The libp2p **PeerId** is derived
  from the protobuf encoding of that key, exactly as on the beacon chain (Chapter 17).

There is no TCP code path in the current specification. The educational PDF of February 2026 still describes a
"TCP-based fallback" with Noise and yamux; the code of September 2026 has none. Where the two disagree, the code is
current.

> **Example.** How much time does QUIC save on a new connection? Chapter 17 counted the round trips (RTT) before the
> first gossip or request byte can flow. Over TCP: the TCP handshake (1), multistream-select for `/noise` (1), the
> Noise XX handshake (about 1), multistream-select for `/yamux/1.0.0` (1), and multistream-select for the first
> stream protocol (1): about 5 RTT. Over QUIC: the QUIC and TLS 1.3 handshake together (1) and multistream-select
> for the first stream protocol (1): about 2 RTT. In the reference network a round trip takes 100-200 ms, because the
> one-way latency is 50-100 ms. So QUIC saves 3 × 100 = 300 ms to 3 × 200 = 600 ms per new connection. That is 38 %
> to 75 % of one 800 ms interval.

QUIC also solves the second problem. On one TCP connection, all yamux streams share one ordered byte stream: if one
TCP packet of the large proof is lost, the small vote behind it waits for the retransmission. This is
**head-of-line blocking**. QUIC streams are ordered only inside each stream, so a lost packet of one stream delays
that stream only.

> **Design decision: QUIC as the only transport**
>
> - **The question.** At the first interop breakout (18 July 2025), before pq-devnet-0: which transport should lean
>   clients implement?
> - **The options.** (a) TCP with Noise and yamux, the beacon-chain baseline in 2025. (b) QUIC only. (c) Both, as the
>   beacon chain does.
> - **The choice and the reason.** (b). The Ream team argued from the direction of the beacon chain: the decision was
>   "based on assumption Beacon clients moving to QUIC (68-70% support, TCP/Yamux deprecated soon). No reason to try
>   TCP" (interop call #1). The specification's companion text adds the technical reasons: no head-of-line blocking
>   across streams, fewer handshake round trips, and connection migration (`lean_consensus.pdf`, chapter 5.3). The
>   Zeam team was "most likely okay with QUIC" because Rust and Zig libraries existed. The Qlean team argued for TCP
>   first, because QUIC "would give a more optimistic picture", and the devnets should "optimize for the most
>   pessimistic case". QUIC won; the pq-devnet-0 plan names QUIC as its transport.
> - **If we had chosen differently.** With (a), every new connection would cost about 3 more round trips (300-600 ms
>   in the reference network), and a lost packet of a 250 KB proof would delay every vote on the same connection.
>   The Qlean argument was not wrong, though: measurements over QUIC are optimistic for a mainnet where some nodes
>   cannot use UDP, and the BEAMSIM simulator later modelled TCP for its realistic backend. With (c), every team would
>   have written two transports and tested four combinations before the first devnet. The cost of (b) was real too:
>   every team needed a QUIC library with the libp2p TLS extension in its language (lsquic for C++, quic-go for Go,
>   Rust and Zig libraries), and QUIC bugs became the main connection problem of pq-devnet-1 (section 30.9).
> - **Status.** Devnet (leanSpec `lstar`). The beacon chain moved in the same direction later: consensus-specs PR
>   #5330 (merged 6 July 2026) made QUIC the primary transport there, with TCP kept as a fallback.

> **Common mistake.** "QUIC only means the lean network is post-quantum at the transport layer." It does not. The
> node identity is a secp256k1 key, and the libp2p TLS certificate is signed with classical cryptography. TLS 1.3
> libraries may negotiate a hybrid post-quantum key exchange, but the sources do not record which lean clients do
> so. Chapter 38 treats post-quantum channels and identity.

## 30.4 Finding peers: a static list instead of discovery

### 30.4.1 The problem and the shortcut

On mainnet a beacon node knows nobody when it starts. It asks a few bootnodes, then walks the discv5 distributed
hash table until it has found enough peers, including peers on the attestation subnets it needs (Chapter 18). This
machinery exists because mainnet has about 8,000 consensus-layer nodes (ProbeLab counted 8,115 on 17 November 2026,
Chapter 18) that join and leave without asking anyone.

A lean devnet in 2025 had between three and a few dozen nodes, all run by known teams. Every node was known before
genesis. Discovery solves a problem that such a network does not have.

### 30.4.2 The mechanism

The pq-devnet-0 networking specification says it in one sentence: "Nodes are defined as a list of their ENRs in a yaml
file" (`nodes.yaml`). An **Ethereum Node Record (ENR)** is the signed record of EIP-778 that carries a node's key and
addresses (Chapter 8). A node reads the list at start-up, converts each ENR to a multiaddr, and dials. The current
specification keeps the same idea under the name of bootnodes: the `--bootnode` option accepts multiaddrs or ENRs
(`cli/bootstrap.py`). There is no discovery module.

The lean ENR is the beacon-chain ENR with a few keys changed (`node/networking/enr/keys.py`):

Table 30.3 - ENR keys in the lean specification

| Key | Content | Required | Beacon chain |
|---|---|---|---|
| `id` | identity scheme, `"v4"` | yes | same |
| `secp256k1` | compressed public key, 33 bytes | yes | same |
| `ip` | IPv4 address, 4 bytes | no | same |
| `udp` | UDP port for discovery | no | same (used by discv5) |
| `quic` | QUIC port | no | same, since consensus-specs PR #3644 (December 2024) |
| `eth2` | fork data, 16 bytes | no | same |
| `attnets` | subnet bitvector, 8 bytes (`Bitvector[64]`) | no | same |
| `is_aggregator` | 1 byte, `0x00` or `0x01` | no | **new** |

There is no `tcp` key, because there is no TCP. The devnet-0 text listed only `secp256k1`, `ip` and `quic`, although its
example ENRs, made with beacon-chain tooling, still carried `eth2` and `attnets`. Both keys came back into the
specification later, as the code grew towards the beacon-chain shape. The new key `is_aggregator` arrived with
pq-devnet-3, in the words of its plan: "A boolean ENR record indicating whether the validator has the aggregator duty in
its attestation subnet". Section 30.6 explains the aggregator role.

The static list had a practical cost. ENRs are signed by the node key, so the deployment tools had to generate node
keys first, then build and sign an ENR for every node with its planned IP address and QUIC port, and only then write
the genesis configuration. The `lean-quickstart` tool did this, with an `enrFields` block per node such as
`ip: 10.0.0.0`, `quic: 10000` and, from devnet-3, `is_aggregator: true`.

> **Design decision: static peers, no discovery**
>
> - **The question.** At interop breakout #2 (23 July 2025): do lean clients need peer discovery for the first devnets?
> - **The options.** (a) discv5, as on the beacon chain. (b) A few bootnodes plus discovery. (c) A static list of
>   all peers, fixed before genesis.
> - **The choice and the reason.** (c). The breakout recorded "Peer discovery: Static peers, no discv5" and "whitelisted
>   peers, no full Discv5". The reasons were simplicity for small devnets and the fact that Zeam had no discovery
>   implementation at the time. In the stabilisation of May 2026, discv5 was removed from the specification
>   altogether (interop call #40, 20 May 2026).
> - **If we had chosen differently.** With (a) or (b), each of the ten teams would have needed a discv5
>   implementation before the first block, and some had to write libp2p itself first (section 30.10). Several teams
>   did write discv5 code anyway (Ream, Grandine's lean client, axiom), so it was possible, but it would have delayed
>   the first interop. The cost of (c) is that nothing in the lean network can find a peer by what it does. The
>   `attnets` key exists, but no node searches for it, so an aggregator cannot find the validators of its subnet; it
>   must already be connected to them. The BEAMSIM study (section 30.11) notes that structured topologies such as a
>   grid need the addresses of all nodes anyway, which a static list gives for free.
> - **Status.** Devnet. The specification says nothing about discovery for a public network; that question is open.

## 30.5 Gossip: gossipsub 1.2 without peer scoring

### 30.5.1 What was kept

Gossipsub is the publish-subscribe protocol of Chapters 19 and 20: each node keeps a **mesh** of about D peers per
topic, forwards every new message to its mesh peers, and tells other peers about recent messages with IHAVE so that
they can pull missing ones with IWANT. The lean specification keeps the beacon-chain mesh parameters unchanged
(`gossipsub/parameters.py`):

Table 30.4 - Gossipsub parameters, beacon chain and lean

| Parameter | Beacon chain | Lean | Meaning |
|---|---|---|---|
| Protocol ID | `/meshsub/1.1.0` mandated (v1.2 implemented by all clients) | `/meshsub/1.2.0` (devnet-0: `/meshsub/1.0.0`) | gossipsub version |
| `D` / `D_low` / `D_high` | 8 / 6 / 12 | 8 / 6 / 12 | target, minimum, maximum mesh size |
| `D_lazy` | 6 | 6 | peers that receive IHAVE gossip |
| `heartbeat_interval` | 0.7 s | 0.7 s | mesh maintenance period |
| `fanout_ttl` | 60 s | 60 s | lifetime of fanout state |
| `mcache_len` / `mcache_gossip` | 6 / 3 | 6 / 3 | heartbeats kept / advertised |
| `seen_ttl` | 768 s | 24 s | how long a message-id stays "seen" |
| Peer scoring | v1.1 score function, parameters chosen by each client (the spec gives none) | none | see below |
| Clock tolerance | 500 ms (`MAXIMUM_GOSSIP_CLOCK_DISPARITY`) | one interval, 800 ms | see 30.5.4 |

The **message-id** function is the beacon-chain function since Altair, unchanged (`gossipsub/message.py`):

```text
message_id = SHA256(domain + uint64_le(len(topic)) + topic + data)[:20]
  domain = 0x01000000  if data decompresses with snappy (data = decompressed)
  domain = 0x00000000  otherwise                        (data = raw bytes)
```

The message-id is 20 bytes; ids of another length are rejected. Messages are sent **StrictNoSign**: the protobuf
fields `from`, `seqno`, `signature` and `key` are left out, because the consensus objects carry their own signatures.
The payload is SSZ, compressed with the snappy **block** format on gossip (the frame format is used on req/resp,
section 30.7). The maximum uncompressed payload is `MAX_PAYLOAD_SIZE` = 10 MiB, as on the beacon chain.

Topics have the beacon-chain shape with a new prefix:

```text
/leanconsensus/{network_name}/{topic_name}/ssz_snappy
```

`network_name` plays the role of the beacon chain's fork digest. In `lstar` it is the fork's `GOSSIP_DIGEST` written
as hex, which is the placeholder `"12345678"`. A message on a topic with the wrong `network_name` raises
`ForkMismatchError` (`gossipsub/topic.py`). Devnet-0 used `/leanconsensus/devnet{N}/...` instead; in December 2025
some clients still published on topics with `devnet0` in the name during pq-devnet-1, which shows how loosely this
field was managed in practice.

### 30.5.2 What changed: `seen_ttl`

`seen_ttl` is the time a node remembers a message-id, so that it drops a copy that arrives later. On the beacon chain
it is `SLOT_DURATION_MS × SLOTS_PER_EPOCH × 2` = 12 s × 32 × 2 = 768 s, because "attestation gossip validity is bounded
by an epoch". Lean has no epochs. The devnet-0 text still used `SLOTS_PER_EPOCH`, a constant the lean chain does not
define; it was rewritten with the lean look-back constant:

```text
seen_ttl = SECONDS_PER_SLOT × JUSTIFICATION_LOOKBACK_SLOTS × 2
         = 4 s × 3 × 2 = 24 s
```

The sources give no reason for the choice of `JUSTIFICATION_LOOKBACK_SLOTS` beyond replacing the missing epoch. The
effect is a much smaller seen-cache: 24 s is 6 slots of 4 s, while the beacon value covers 64 slots of 12 s.

### 30.5.3 What changed: version 1.2, and no scoring

Devnet-0 used gossipsub v1.0. Interop call #6 (20 August 2025) recorded the reason: "Group confirmed using GossipSub v1
for DevNet-0, as it doesn't require peer scoring yet". Version 1.1 added peer scoring (Chapter 20), and a scoring
function needs per-topic weights that nobody had derived for the lean topics.

The current specification advertises v1.2 (`GOSSIPSUB_PROTOCOL_ID_V12`, commented "IDONTWANT bandwidth
optimization"). **IDONTWANT** is the v1.2 control message with which a node tells its mesh peers "I already have
this message, do not send it to me" (Chapter 20). The reference node sends IDONTWANT for every message of at least
`IDONTWANT_SIZE_THRESHOLD` = 1,024 bytes (`gossipsub/behavior.py`). The comment explains the threshold: "Messages
smaller than this are cheap to transmit and don't warrant the overhead of IDONTWANT control messages."

> **Example.** Which lean messages pass the 1,024-byte threshold? A `SignedAttestation` is a fixed-size container:
> `validator_index` (8 bytes) + `AttestationData` (128 bytes) + `Signature` (2,536 bytes) = 2,672 bytes. Hash-based
> signatures look random, so snappy does not shrink them much. An aggregate carries a proof of about 185-256 KiB, and
> a block carries one proof of similar size. So every lean consensus message is above the threshold, and every one
> triggers IDONTWANT. On the beacon chain the picture is the opposite: a single attestation (a 128-byte
> `AttestationData` plus a 96-byte BLS signature and a few small fields) stays far below 1,024 bytes, so IDONTWANT
> there mostly helps blocks, blobs and columns.

Peer scoring stayed off. The current code has no score function at all. What it does have are a few amplification
limits: a message is re-served to one peer at most `GOSSIP_RETRANSMISSION` = 3 times per heartbeat window, and at most
`MAX_IWANT_MESSAGE_IDS_PER_REQUEST` = 5,000 ids are processed from one IWANT. A `PRUNE_BACKOFF` of 60 s stops a pruned
peer from grafting again at once.

> **Design decision: gossipsub without peer scoring, first v1.0, then v1.2**
>
> - **The question.** In August 2025, for devnet-0, and again during the stabilisation of 2026: which gossipsub
>   version, and with or without the v1.1 peer score?
> - **The options.** (a) v1.1 with the beacon-chain score parameters. (b) v1.1 with scoring re-derived for the lean
>   topics. (c) v1.0, no scoring. (d) v1.2 for IDONTWANT, still without scoring.
> - **The choice and the reason.** (c) for devnet-0, because v1.0 "doesn't require peer scoring yet" (interop call
>   #6, 20 August 2025). Later (d): the specification moved to `/meshsub/1.2.0` for the bandwidth saving of IDONTWANT,
>   which matters when every message is larger than 1 KB. For leaving scoring out in the later devnets the sources
>   give no reason beyond the original one.
> - **If we had chosen differently.** With (a), the beacon-chain weights would have been wrong for the lean topics.
>   They are tuned for 12 s slots, 64 attestation subnets and an expected message rate per topic. A lean node would
>   score its peers by expectations that do not fit, and could prune honest peers. With (b), someone would have had
>   to derive weights for topics whose message rates changed with every devnet. The cost of (c) and (d) is that the
>   lean network has no defence against a peer that floods, withholds or sends invalid messages, other than the
>   store-level checks of section 30.5.4. Mallory, with one node in a mesh, can send invalid 500 KB "proofs" that
>   every receiver must decode and try to verify. A public deployment would need scoring, or another defence, first.
>   The evidence for IDONTWANT is also weaker than the choice suggests: the BEAMSIM study found that IDONTWANT did
>   "not play any significant role" in aggregation latency, and a 64-node simulation in June 2026 still saw about
>   60 MB per slot per node of duplicates on the aggregation topic (section 30.9).
> - **Status.** Devnet (leanSpec `lstar`: gossipsub v1.2, no scoring).

### 30.5.4 What was dropped: the validation tables

The beacon-chain specification lists, for every topic, numbered [IGNORE] and [REJECT] conditions (Chapter 20). An
IGNORE drops a message without penalty; a REJECT also penalises the sender through the peer score. The lean
specification has no such tables. A gossip message is accepted if the store functions accept it:
`validate_attestation` and `on_gossip_attestation` for votes, `on_gossip_aggregated_attestation` for aggregates, and
`on_block` for blocks. The sources give no reason for dropping the tables. Without scoring there is no penalty to
apply, so the IGNORE/REJECT distinction would have little to act on; but no source states this as the reason.

Two validation details are new. First, a vote whose blocks are not yet known is not dropped but buffered, for the
reasons listed in `BUFFERABLE_REJECTION_REASONS`, up to `MAX_PENDING_ATTESTATIONS` = 1,024 votes. Second, the clock
tolerance is counted in intervals. A vote is accepted only if `data.slot ≤ (store.time + 1) // 5`, where `store.time`
counts 800 ms intervals. So a vote for the next slot is accepted at most one interval (`GOSSIP_DISPARITY_INTERVALS =
1`, 800 ms) before that slot starts. The code gives the reason for not allowing a whole slot: "the early window lets an
adversary pre-publish next-slot aggregates". The beacon chain uses a fixed 500 ms (`MAXIMUM_GOSSIP_CLOCK_DISPARITY`).

## 30.6 Topics for votes: from one global topic to subnets and aggregates

### 30.6.1 The problem

In the lean chain every validator votes in every slot (Chapter 29). Each vote is a 2,672-byte `SignedAttestation`.
Where should these votes travel, and who should combine them? This is the central networking question of the lean
devnets, and the answer changed three times.

### 30.6.2 The naive layout and why it broke

Devnet-0 had two topics: `block` and `vote`. Every vote went to every node on one global topic, and the next block
carried the votes. Devnet-0 had zero-byte placeholder signatures, so this cost nothing. Devnet-1 (completed 20 January
2026) added real leanSig signatures, still with no aggregation: the block carried all signatures, concatenated.

> **Example.** What does a global vote topic cost? Take the largest lean validator set the specification allows,
> `VALIDATOR_REGISTRY_LIMIT` = 4,096. Every node receives every vote at least once:
> 4,096 × 2,672 bytes = 10,944,512 bytes, about 10.9 MB per 4 s slot. That is 10.9 MB × 8 / 4 s = about 21.9 Mbit/s
> of inbound traffic for the first copy alone. Gossipsub delivers some messages more than once, and the next block
> carries the same 10.9 MB of signatures again. For the home node in Lisbon (100 Mbit/s down) this is already a
> large share of the line; for the beacon chain's 790,000 validators it would be about 193 times more, which no home
> line can carry.

The devnets never ran 4,096 validators, but they met the same wall with fewer. In December 2025 the Qlean team
simulated devnet-1 in the Shadow network simulator, with gossipsub v1.1 (mesh degree 6) and bandwidths taken from
RIPE Atlas measurements (median 35.5 Mbit/s). The median block propagation time was 40.2 ms at 64 nodes, 51.6 ms at
128 nodes and 2,948 ms at 256 nodes, with a 99th percentile of 7.7 s. Votes slowed down too: a median of 38.6 ms at 64
nodes, 885 ms at 256. Doubling the bandwidth did not fix the blocks. The report's conclusion: "deploying networks
larger than 128 nodes in devnet-1 is challenging due to network congestion, likely caused by large blocks
propagation". (A later Qlean summary in the call minutes claimed a block P95 under 1 s at 256 nodes and 50 Mbit/s; the
two statements do not agree, and the report gives the details.)

Devnet-2 (completed 27 February 2026) made the proposer the only aggregator: it proved the signatures it had received
with leanMultisig and put the proofs in the block. The call minutes called this "simple, good stepping stone", with the
goal that "aggregation should not consume the whole first second of the slot". It moved the cost from bandwidth to the
proposer's CPU, at the most time-critical moment of the slot.

### 30.6.3 The layout since pq-devnet-3

Devnet-3 (completed 26 March 2026; leanSpec PR #282, merged 5 February 2026) introduced the layout that the
specification still has. Its plan states the goal: "Decouple aggregation from block production by introducing a
separate aggregator role".

Table 30.5 - Gossip topics of the lean specification (`gossipsub/topic.py`)

| Topic name | Message | Publishes | Subscribes |
|---|---|---|---|
| `block` | `SignedBlock` | the proposer | every node |
| `attestation_{subnet_id}` | `SignedAttestation` (2,672 bytes) | every validator, on its own subnet | aggregators of that subnet (the reference node also subscribes for its own validators) |
| `aggregation` | `SignedAggregatedAttestation` (`data` + one proof) | aggregators | every node |

The pieces work as follows.

- **Subnet assignment.** A validator's subnet is `validator_index % ATTESTATION_COMMITTEE_COUNT`
  (`ValidatorIndex.compute_subnet_id`). The devnet-3 plan chose the modulo "to ease debugging. In future devnets it will
  be replaced by the random assignment". The specification sets `ATTESTATION_COMMITTEE_COUNT = 1`; devnets configured
  more (devnet-4 ran 8 subnets with 64 validators).
- **Aggregators opt in.** A node becomes an aggregator by configuration (`--is-aggregator`, optionally
  `--aggregate-subnet-ids`) and announces it with the ENR key `is_aggregator`. The devnet-3 rule was: "Each attestation
  subnet must have 1 validator assigned as the aggregator". The planning notes mention about 10 % of the nodes of a
  subnet as aggregators as an earlier guideline.
- **Attesters only publish.** "Attesters do not need to subscribe to `attestation_{subnet_id}` topic if they are not
  aggregators, i.e. they only publish into the topic." A validator that publishes without subscribing uses gossipsub
  **fanout**: it sends to a few peers of that topic and keeps them for `fanout_ttl` = 60 s.
- **Everyone reads aggregates.** All nodes subscribe to `aggregation`, because the safe target and the fork choice
  count votes only from aggregates (Chapter 29, sections 29.4 and 29.6). Non-aggregators never store raw signatures.
- **The proposer merges.** The next proposer takes aggregates from the `aggregation` topic and, since devnet-5,
  merges them with its own block signature into one proof in the block (Chapter 27, Chapter 28).

The aggregate on the wire is small in structure and large in bytes:

```text
SignedAggregatedAttestation
  data  : AttestationData            128 bytes  (slot, head, target, source)
  proof : SingleMessageAggregate
            participants : BitList[4096]   1 bit per validator + 1 length bit
            proof        : ByteList[512 KiB]
                           measured: about 185 KiB (125 signatures)
                                     to 227 KiB (1,000 signatures)
```

Compare it with the beacon chain of Chapter 21. There, each of 64 committees per slot has its own subnet
`beacon_attestation_{subnet_id}`, about 16 aggregators per committee select themselves with a hash of their BLS
signature over the slot (`TARGET_AGGREGATORS_PER_COMMITTEE` = 16), and each aggregate travels on the global topic
`beacon_aggregate_and_proof` inside an `AggregateAndProof` wrapper, with the aggregator's index, its selection proof
and its own signature. The lean aggregate has none of these: no selection proof, no aggregator index, no signature
of the aggregator. The proof itself shows that the listed validators signed the data, so a forged aggregate fails
verification. The sources give no reason for dropping the wrapper. One consequence is that the network cannot tell
which aggregator published an aggregate, or whether it was allowed to; any node can publish one.

The choice of opt-in aggregators instead of randomly selected ones has a stated reason. EIP-8292 (Draft, created
7 June 2026) explains that proving is "far more computationally expensive than the elliptic-curve addition used to
aggregate BLS signatures", so the role goes to "an opt-in, higher-specification participant". Chapter 28 treats the
aggregator role, its hardware and its risks in full; here we only need the topics.

### 30.6.4 The network schedule inside a slot

Chapter 29 (section 29.4, Table 29.2) defines the five 800 ms intervals and the duty at each one. For the network
they are a list of delivery deadlines. Figure 30.1 shows them for slot N.

Figure 30.1 - Delivery deadlines in a lean slot (5 x 800 ms)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %Q ms
    tickInterval 800millisecond
    section int. 0
    block gossiped (proposer)                   :0, 800
    block must reach most validators            :crit, milestone, 800, 800
    section int. 1
    votes signed, gossiped                      :800, 1600
    votes must reach the aggregator             :crit, milestone, 1600, 1600
    section int. 2
    aggregates proved, gossiped                 :1600, 2400
    aggregates must reach every node (safe target) :crit, milestone, 2400, 2400
    section int. 3
    safe target from aggregates                 :2400, 3200
    aggregates must reach every node (head)     :crit, milestone, 3200, 3200
    section int. 4
    accept votes, new head                      :3200, 4000
    next proposer needs them before 4000        :crit, milestone, 4000, 4000
```

Each section is one interval of 800 ms. The bar is the duty of the interval, and the diamond at its end is the delivery
deadline that the duty sets. Each duty uses the result of the one before: the block, then the votes (gossiped on
`attestation_{subnet_id}`), then the aggregates (gossiped on `aggregation`). The aggregates have two deadlines: the safe
target at 2,400 ms and the new head at 3,200 ms both use them (Chapter 29, section 29.4).

The network budget for each message follows from the figure. A block must reach most validators within about 800 ms;
a validator waits at most 8 × 50 ms = 400 ms more for it. A vote has about 800 ms on the subnet mesh. An aggregate is
published at 1,600 ms plus its proving time, and is needed everywhere by 2,400 ms. So an aggregator has 800 ms in
which to both prove and propagate.

Why five intervals, and not the four of 1 s used until devnet-2 (Chapter 29 traces those to Buterin's 3sf-mini
simulation)? The reason was recorded in the devnet-3 discussion (agenda of interop call #25, 4 February 2026):
"Current 4-interval model doesn't leave time for aggregation before safe target update. Aggregators may import
attestations not seen by other nodes, so safe target calculation should happen *after* aggregated attestations are
published". Moving to 5 × 0.8 s was "the simplest solution that avoids structural changes to 3SF". At the same call,
the Qlean team warned: "at scale (e.g., subnets of 1000 validators with ~1000 sigs/sec aggregation), 0.8s intervals
could become a bottleneck". Section 30.9 shows that the warning was right.

> **Design decision: topic layout for votes and aggregates**
>
> - **The question.** In January and February 2026, for pq-devnet-3: how should individual votes and their proofs
>   travel, now that votes are 2.7 KB and proofs about 200 KB?
> - **The options.** (a) One global vote topic, the proposer aggregates (devnet-1 and devnet-2). (b) Vote subnets plus
>   one global aggregation topic, with dedicated aggregators (chosen). (c) Vote subnets plus one aggregation topic per
>   subnet, with a second level of aggregation. (d) A structured topology, such as the grid of the BEAMSIM study, in
>   which signatures reach aggregators in at most two hops (section 30.11). (e) The beacon-chain layout with 64
>   subnets and self-selected aggregators.
> - **The choice and the reason.** (b), by PR #282 and the devnet-3 plan, to "decouple aggregation from block
>   production" and to "establish protocol for propagating aggregated signatures". Option (e) failed on cost: EIP-8292
>   says proving is too heavy for randomly chosen validators. Option (d) was a research result, not a specification,
>   and the specification stayed on off-the-shelf gossipsub (section 30.11).
> - **If we had chosen differently.** With (a) at 4,096 validators, every node receives about 21.9 Mbit/s of votes
>   before duplicates (section 30.6.2), and the proposer must prove all signatures within its interval. With (c), the
>   global topic would carry one proof per slot instead of one per subnet, but every slot would need a second proving
>   step. The Cambridge workshop material (October 2026) assumes 0.3 s for a 2-to-1 merge and 1.2 s for 8-to-1 (values
>   on a slide titled "Assumptions", not measurements), and interop call #40 (20 May 2026) estimated that a multi-subnet
>   topology "may require an additional ~1-1.2s aggregation interval". With (b), the cost moves to the global
>   aggregation topic: every node receives every subnet's proof. With k subnets and about 230 KiB per proof, that is k ×
>   230 KiB per slot. For 8 subnets: 8 × 230 KiB = 1,840 KiB, and 1,840 × 1,024 × 8 bits / 4 s = about 3.8 Mbit/s for
>   the first copies only. Gossipsub duplicates multiply this, as section 30.9 measures. The PQ-Gasper draft would meet
>   the same problem at a larger scale: up to 64 proofs on one global topic. That is about 6.25 MiB per slot if each
>   proof is 100 KiB, as its first breakout call assumed, and 15.75 MiB with the 252 KiB measured in December 2026. The
>   machine-generated summary of that call names it the "main open blocker" (Chapter 31).
> - **Status.** Devnet (pq-devnet-3 to pq-devnet-5, leanSpec `lstar`). Multi-subnet devnets never ran stably (section
>   30.9).

## 30.7 Request/response: three protocols

### 30.7.1 The problem

Gossip delivers new messages, but a node also needs old ones. A node that misses a block cannot attach the next block
to its chain. A node that restarts must catch up. A node that connects to a new peer must learn whether that peer is on
the same chain. On the beacon chain these needs are served by more than a dozen request/response protocols
(Chapter 22). The lean chain needs only the first three.

### 30.7.2 The mechanism

Table 30.6 - Request/response protocols of the lean specification (`reqresp/message.py`)

| Protocol ID | Request | Response |
|---|---|---|
| `/leanconsensus/req/status/1/ssz_snappy` | `Status { finalized: Checkpoint, head: Checkpoint }`, 80 bytes | the responder's `Status` |
| `/leanconsensus/req/blocks_by_root/1/ssz_snappy` | `BlocksByRootRequest { roots: List[Bytes32, 1024] }` | 0 to n chunks, one `SignedBlock` each |
| `/leanconsensus/req/blocks_by_range/1/ssz_snappy` | `BlocksByRangeRequest { start_slot, count }` | 0 to n chunks, one `SignedBlock` each |

A `Checkpoint` is a block root (32 bytes) and a slot (8 bytes), so `Status` is 2 × 40 = 80 bytes. The dialer sends
`Status` as soon as a connection opens. The devnet-0 text adds that if the peer's finalized checkpoint is not on the
local chain, the peers SHOULD disconnect. Otherwise the side that is behind requests blocks. `BlocksByRoot` serves the
common case of a missing parent: a node receives a block or a vote that refers to a block it does not have, and asks for
that root. The Zeam team argued for it at the first interop call: "if you miss the parent block via gossip, it could
become a deadlock". `BlocksByRange` serves catch-up after a restart; it arrived later, without the `step` field of the
beacon chain ("The legacy step field is omitted").

The wire format is the beacon chain's, byte for byte (`reqresp/codec.py`):

```text
request         [varint: uncompressed length]
                [snappy frames of the SSZ request]
response chunk  [1 byte: response code]
                [varint: uncompressed length]
                [snappy frames of the SSZ payload]

response codes  0 SUCCESS          1 INVALID_REQUEST
                2 SERVER_ERROR     3 RESOURCE_UNAVAILABLE
                4-127 treated as server error, 128-255 as invalid request
error payload   at most MAX_ERROR_MESSAGE_SIZE = 256 bytes
```

The limits are set for 4-second slots. `MAX_REQUEST_BLOCKS` = 1,024 blocks per request. A responder must keep
`MIN_SLOTS_FOR_BLOCK_REQUESTS` = 3,600 slots, which is 3,600 × 4 s = 14,400 s = 4 hours; older requests get
`RESOURCE_UNAVAILABLE`. The beacon chain must serve 33,024 epochs, about 146 days. `RESP_TIMEOUT` = 10 s covers the
whole response, all chunks included. A requester sends at most `MAX_CONCURRENT_REQUESTS` = 2 requests to one peer at a
time.

Long-range sync does not use the peer-to-peer network at all. A new node starts from a finalized state that it
downloads over HTTP from a trusted node (checkpoint sync, leanSpec PR #279). For the devnets the Zeam team ran
**leanPoint**, a service that "Polls all clients every 5 seconds for justified/finalized slots; reports latest
finalized slot after receiving consensus from ≥50% of nodes; serves finalized state via SSZ endpoint". A Qlean
developer argued for a sync protocol inside libp2p instead, because of "validators needing to manage TLS certificates
for HTTP endpoints". The devnet-3 discussion decided that this was "Not in scope for Devnet-3 or Devnet-4".

### 30.7.3 What was dropped, and the reasons

Compared with Chapter 22, the lean node does not implement:

- **Goodbye**: a peer that wants to leave closes the connection. The reference node has a "Goodbye" connection state
  but no protocol for it.
- **Ping** and **MetaData**: on the beacon chain they tell a peer which attestation subnets (and since Fulu which
  custody groups) a node serves. The lean network has no discovery that could use this information.
- **Blob, data-column and light-client protocols**: the lean chain has no blobs, no execution payload and no light
  clients.
- **The fork digest in `Status`**: the beacon `Status` carries a 4-byte fork digest. The lean `Status` has only the two
  checkpoints. The network identity lives in the topic names (`network_name`) and in the ENR `eth2` field.

The sources record no discussion of these removals; they follow from what the lean chain lacks. Note that Zeam's
original plan of July 2025 expected "ping, metadata, status". The first two were never added.

> **Design decision: a minimal request/response set**
>
> - **The question.** For devnet-0 and later: which beacon-chain req/resp protocols does a lean node need?
> - **The options.** (a) The full beacon set adapted to lean containers. (b) Only what the lean chain uses: `Status`
>   and `BlocksByRoot` for devnet-0, `BlocksByRange` added later. (c) Gossip only, with restarts instead of sync.
> - **The choice and the reason.** (b). The sources give no explicit reason; the set matches the needs listed above.
>   `BlocksByRoot` was argued for explicitly, against the deadlock of a missing parent.
> - **If we had chosen differently.** Option (c) is close to what devnet-1 lived through: without working
>   sync, a client that dropped out needed a full restart, and req/resp bugs made it "impossible for some nodes to
>   fetch blocks from peers". Every crash then cost a network restart. Option (a) would have added Ping and MetaData,
>   which cost little and give a cheap liveness check; without Ping, a lean node notices a dead peer only through QUIC
>   idle timeouts, and the devnets did suffer from silent peer loss (section 30.9). The cost of (b) is visible
>   there: several teams added "peer redialing every 20 seconds" or "recurrent redialing for disconnected peers" on
>   their own.
> - **Status.** Devnet (leanSpec `lstar`).

### 30.7.4 The first interop bug: one missing byte

On 25 December 2025 a Qlean developer found that Zeam and Ream "expect extra 'response status' byte before varint
prefixed response frame. Couldn't find 'response status' in spec". The summary of another developer:

```text
zeam, ream   [status_u8][varint_length][ssz_snappy_payload]
qlean-mini   [varint_length][ssz_snappy_payload]
"the term response_chunk is never defined in the spec
 zeam/qlean are wire-incompatible right now"
```

The cause was simple. The lean specification text said that a response is "zero or more `response_chunk`", but it did
not define the chunk. Zeam and Ream had taken the definition from the beacon chain; one of their developers answered
"Reused beacon p2p spec". Qlean had implemented the text as written. A second mismatch sat in the same protocol: the
specification described the `BlocksByRoot` response as a list, while Zeam and Ream sent one block per chunk.

The beacon framing won. The current codec documents "Response format: `[response_code: 1 byte][varint:
uncompressed_length][snappy_framed_ssz_payload]`", and the client-status table of interop call #25 (4 February 2026)
records "Fixed sync protocol discrepancy between spec, Zeam, and Ream - PR merged". Related clean-ups followed: Lantern
removed a `lean_` prefix from protocol names (Zeam logs still show
`/leanconsensus/req/lean_blocks_by_root/1/ssz_snappy`), ethlambda "Added support for Zeam's blocks-by-root container
message format", and Lantern "Added fallback handling for non-spec-compliant SSZ responses".

> **Design decision: reuse the beacon-chain wire formats**
>
> - **The question.** From devnet-0 on: should the lean network define its own encodings and framing, or reuse those
>   of the beacon chain?
> - **The options.** (a) New framing designed for large post-quantum objects. (b) The beacon formats: `ssz_snappy`,
>   the message-id with snappy domains, the req/resp response code.
> - **The choice and the reason.** (b). It was the easiest path for teams that forked beacon networking code. The EF
>   peer-to-peer researcher quoted in section 30.1: "it was easiest to adopt something off the shelf vs start fresh at
>   this stage".
> - **If we had chosen differently.** With (a), no team could have reused its beacon code or libraries, and every
>   framing detail would have been a new chance to disagree. The response-code bug shows that even reuse needs a
>   complete text: the specification copied the idea of a response chunk but not its definition, and two groups of
>   clients were wire-incompatible for weeks. A new format would have had more such gaps, not fewer. What (b) does not
>   solve is size: snappy framing and SSZ were designed for objects of a few kilobytes, and nothing in them helps a
>   250 KB proof travel faster. That problem moved to the gossip layer (section 30.11).
> - **Status.** Devnet (leanSpec `lstar`).

## 30.8 Sizes on the wire, and signatures as opaque bytes

Table 30.7 collects the sizes of the lean objects, with the instance each number belongs to. Chapter 26 explains the
signature scheme and Chapter 27 the proofs.

Table 30.7 - Sizes of lean objects on the wire

| Object | Size | Source and instance |
|---|---|---|
| XMSS public key | 52 bytes (32-byte root + 20-byte parameter) | leanSpec `PROD_CONFIG`, Poseidon |
| XMSS signature | 2,536 bytes | leanSpec, computed from `SIGNATURE_LENGTH_BYTES` |
| XMSS signature | about 3,100 bytes (3,112 in one post) | leanSig parameters of late 2025 (64 chains) |
| XMSS signature, "sub-MTU" | about 1 KB; 1.17 KiB in EIP-8292 | leanVM instance, on leanVM main by July 2026 |
| `SignedAttestation` | 2,672 bytes | 8 + 128 + 2,536, leanSpec containers |
| Aggregate proof | 185 KiB (125 signatures) to 227 KiB (1,000 signatures) | EIP-8292 benchmarks |
| Aggregate proof bound | 512 KiB | `ByteList512KiB` |
| Block | one `MultiMessageAggregate` proof plus at most 8 distinct `AttestationData` and bitfields | leanSpec, devnet-5 |
| Block, devnet-4 shape | "can reach ~1MB" with one proof per `AttestationData` | interop call #30 |

Two numbers in the table do not agree with the devnets. On 22 September 2026 leanSpec issue #1210 reported that "Every
client on the shared devnet now runs leanVM's BLAKE2s XMSS, whose public key is the bare 32-byte root", so "the spec's
generated fixtures cannot be consumed". The deployed devnet signature (about 1.2 KB, 32-byte key) differs from the
frozen specification (2,536 bytes, 52-byte key). When you compute bandwidth for the lean devnets of summer 2026, use
the smaller value and say so. Neither size is that of the beacon-chain specification. Its leanXMSS has a 2,264-byte
signature and a 40-byte key since December 2026, because its hash values are wider (Sections 25.4.4 and 26.8.4).

The specification treats every signature as an opaque byte string of fixed length. This was a networking decision
as much as a cryptographic one.

> **Design decision: signatures as fixed-size opaque bytes**
>
> - **The question.** Between autumn 2025 and March 2026: how should the SSZ containers carry an XMSS signature?
> - **The options.** (a) Expose the parts (authentication path, randomness, chain hashes) as SSZ fields, as early pull
>   requests did. (b) A variable-length byte list. (c) A fixed-length byte vector.
> - **The choice and the reason.** (c). The consensus layer should "treat as black-box bytes in spec" (call minutes,
>   November 2025), and a fixed size "is cheaper and matches all client implementations" (call minutes, February
>   2026). The
>   decision was taken on 25 February 2026 and standardised on 11 March 2026. The current code adds a security
>   argument: with variable lists, "distinct byte strings of equal length could otherwise decode to signatures whose
>   lists hold the wrong number of digests"; a check after decoding rejects any other length.
> - **If we had chosen differently.** With (b), every `SignedAttestation` would carry SSZ offsets and a length that
>   must be checked, and containers holding signatures would be variable-size. Devnet-2 did meet exactly this class
>   of bug: "Missing SSZ offsets in gossip payloads" and "Variable vs fixed signature serialization" appear in its
>   problem list. With (a), every change of signature parameters (and there were several: 64 chains, then 46, then a
>   different hash) would have changed the consensus containers. The cost of (c) is that a parameter change still
>   changes the fixed length, so the containers change anyway, but only in one constant.
> - **Status.** Devnet (leanSpec `lstar`, March 2026 onward).

## 30.9 What the devnets taught

### 30.9.1 Six devnets in ten months

The lean network was not designed once and then tested. It was changed after every devnet. Table 30.8 lists the
devnets with what each changed in the network and what broke; Table 29.8 gives the consensus side of the same
history. The dates are the completion dates of the `leanEthereum/pm` repository; there is no devnet-5 plan document
there, so devnet-5 rests on the call summaries. The summaries of calls #28-#49 are machine-generated (Forkcast), so
the numbers taken from them are reported, not confirmed in a primary source.

Table 30.8 - The lean devnets from the network's point of view

| Devnet | Completed | Clients | Network changes | What broke or was learned |
|---|---|---|---|---|
| pq-devnet-0 | 2025-10-06 | Ream, Zeam, Qlean | QUIC, gossipsub v1.0, topics `block` and `vote`, `Status` and `BlocksByRoot`, static `nodes.yaml` | "Most hurdles in getting the interop up were around reconciling gossipsub parameter differences between clients"; no test vectors, so teams compared state dumps |
| pq-devnet-1 | 2026-01-20 | + Lantern, Grandine, a Lighthouse fork | real leanSig signatures, concatenated in blocks; 1 validator per client | QUIC handshake timeouts, keep-alive crashes, peer loss; the req/resp framing bug; no sync; unstable finality |
| pq-devnet-2 | 2026-02-27 | + ethlambda | proposer aggregates with leanMultisig; `BlocksByRoot` sync; checkpoint sync over HTTP | missing SSZ offsets in gossip payloads; first 24 h of continuous finality (call #28, 25 February 2026) |
| pq-devnet-3 | 2026-03-26 | Zeam, Ream, Lantern, ethlambda, leanSpec node; later Qlean, Grandine | `attestation_{subnet_id}` and `aggregation` topics, `is_aggregator` ENR key, 5 × 800 ms intervals, 1 subnet | 115 h and 100,000 slots without a stop, but a median of 2 signatures aggregated per slot (about 13 expected) and finality 20-82 slots behind |
| pq-devnet-4 | abandoned 2026-06-10 | + Lodestar, Gean, Peam | recursive aggregation per message; separate proposer key; up to 8 subnets | "DevNets fail with >2 subnets"; P95 aggregation 3-4 s; snappy decode errors traced to one client |
| pq-devnet-5 | from June 2026; a 3-client shared devnet still in September 2026 | Zeam, Ream, ethlambda, Lantern, Gean, Grandine, Qlean | one proof per block, merged by the proposer | block proof 2.5-2.8 s; finality gaps of 30-45 min; about 60 MB per slot per node of duplicates on `aggregation` (simulation) |

### 30.9.2 Connections before throughput (devnet-0 and devnet-1)

The first lessons were not about post-quantum objects at all. In devnet-0 the clients could not agree on gossipsub
parameters, although the specification listed them; the teams had started from different libraries with different
defaults. Without test vectors the only way to debug was to compare state dumps by hand. The ReamLabs write-up drew
the conclusion that spec test vectors are needed "before proceeding into a devnet", and leanSpec started generating
them for devnet-1.

Devnet-1 ran long enough to show connection problems. The retrospective lists log lines such as
`[QUIC] handshake timeout state=client_init_sent(1)` from the Lantern client. Other reports followed: "Intermittent
QUIC disconnects (Lantern ↔ Zeam)", fixed by repairing "QUIC keep-alive ping crashes"; a Lantern fix for "QUIC
certificate rotation when expired"; Ream's "peer redialing every 20 seconds". The effect on consensus was direct. With
one validator per client and five or six clients, losing the connections of two clients dropped the network below
two thirds of the votes. The retrospective says that finality was lost "primarily caused by unstable peer
connections, which led to a lack of sufficient votes for finalization".

The lesson for a network designer: at small scale, the reliability of each connection matters more than mesh
tuning, because each connection carries a large fraction of all votes.

### 30.9.3 Bandwidth: proofs and duplicates, not signatures

The first bandwidth figure came from devnet-3. Interop call #33 (25 March 2026) reported "Network usage 24Mbps (13
validators); EIP-7870 recommends 50Mbps minimum". EIP-7870 is the hardware recommendation whose 50 Mbit/s download
figure served as the reference in all lean discussions.

> **Example.** What does 24 Mbit/s mean per slot? 24 Mbit/s × 4 s = 96 Mbit = 12 MB per slot per node. The votes of
> 13 validators are 13 × 2,672 bytes = 34,736 bytes, about 35 KB, which is 0.3 % of 12 MB. Almost all the traffic
> was therefore something else: proofs in aggregates and blocks, their duplicates, and control traffic. The call
> summary does not break the figure down further.

The second figure came from a simulation of devnet-5. Interop call #43 (10 June 2026): "64-node single-subnet sim:
aggregation topic generating ~60 MB/slot per node due to GossipSub duplicates; tuning needed". The same call reported
"Block propagation P95 ~2 s at 50 Mbps bandwidth cap (EIP-7870 baseline)".

> **Example.** 60 MB per slot is 60 × 8 / 4 = 120 Mbit/s, 2.4 times the 50 Mbit/s reference, on one topic alone.
> If a proof is about 230 KiB (235,520 bytes), 60,000,000 / 235,520 = about 255 proof-sized messages per node per
> slot. The summary does not say how many aggregators the simulation had, so we cannot tell how many of these were
> distinct aggregates and how many were copies. Either way, the duplicate suppression of gossipsub v1.2 did not keep
> the topic near one copy per proof.

The duplicates follow from how gossipsub works. A node forwards a new message to all D = 8 mesh peers at once, and
IDONTWANT arrives only after a peer has received the first copy. For a 2.7 KB vote, a few extra copies cost little.
For a 230 KiB proof, each extra copy costs as much as about 88 votes (235,520 / 2,672 = 88.1). This is the
duplicates corner of the triangle of Chapter 5, and it is the reason why coded broadcast (section 30.11, Chapter 33)
became interesting for lean.

### 30.9.4 Time: the 800 ms interval was never met

Table 30.9 puts the measured times next to the budget of Figure 30.1.

Table 30.9 - Measured times against the lean slot budget

| Step | Budget | Measured | Devnet and date |
|---|---|---|---|
| Block propagation | within interval 0, under 800 ms | median 2,948 ms, P99 7.7 s at 256 nodes; median 51.6 ms at 128 nodes | devnet-1 Shadow simulation, 2025-12-17 |
| Block propagation | under 800 ms | P95 about 2 s at a 50 Mbit/s cap, 64 nodes | devnet-5 simulation, call #43, 2026-06-10 |
| Subnet aggregation | interval 2, 800 ms | P95 3-4 s across clients (8 subnets, 64 validators) | devnet-4, calls #40 and #41, May 2026 |
| Multi-message merge (9 payloads) | target under 0.4-0.5 s | 4-5 s (Zeam) | devnet-5 preparation, call #41, 2026-05-27 |
| Block proof (type 2) | inside interval 0 with block propagation | 2.5-2.8 s on 8-core machines; 0.4-0.5 s on a 20-core i7 | devnet-5, calls #44 and #45, June 2026 |
| Block production and aggregation | under 800 ms each | P95 about 4 s "across most clients" | devnet-5, call #48, 2026-07-22 |
| Aggregation, best clients | 800 ms | about 500 ms (ethlambda), about 2 s (Ream) | devnet-5, call #49, 2026-07-29 |

So the aggregation step took four to five times its interval for most of 2026, and the block proof took three to
three and a half times. Only in late July 2026 did one client report aggregation below 800 ms. The call of 24 June 2026
found the "Root cause of finality lag identified as recursive proof aggregation during block proposal, not XMSS row
signatures": the bottleneck was CPU on the proposer, not the network. The decision of that call, to "Increase DevNet
5 slot time in the lean spec (currently 4s) ... exact value TBD", never reached the specification; by 22 July the
"8-second slot proposal [was] not implemented by any team". Teams instead moved work earlier: ethlambda started
aggregating "at two-thirds attestation threshold", and Lantern built blocks "in final interval of previous slot".
Chapter 28 analyses these pipeline changes; Chapter 29 explains the slot timing.

### 30.9.5 Finality: the consensus symptom of network delays

When aggregates arrive late, the safe target and the votes in blocks lag, and finality falls behind. The devnets
measured it in slots; at 4 s per slot, the conversion is direct.

Table 30.10 - Finality measurements

| Devnet and date | Measured | In time |
|---|---|---|
| devnet-3, call #33, 2026-03-25 | finality 20-82 slots behind, against 3 expected | 80-328 s, against 12 s |
| devnet-5, call #45, 2026-06-24 | lags of about 30 slots, 16 ethlambda nodes on one 32-thread machine | about 120 s |
| devnet-5, call #46, 2026-07-01 | 6-client public devnet, 32 nodes, 12 h: gaps up to 45 min, "due to divergent recursive aggregation strategies across clients" | 45 min = 675 slots |
| devnet-5, call #46, 2026-07-01 | 12 ethlambda + 12 Ream nodes, 24 validators: finalized up to 90,000 slots, about 30-slot lag | about 120 s |
| devnet-5, call #48, 2026-07-22 | Zeam runs: justification stalls at about 12,000 slots, finalization at about 9,000 | - |
| devnet-5, call #49, 2026-07-29 | ethlambda, 64 nodes, latest leanVM: time to finality under 20-25 slots, 3 % reorg rate | under 80-100 s |

The devnet-3 result has one more lesson. A median of 2 signatures aggregated per slot, where about 13 were expected,
means that most aggregates covered only a small part of the votes. The call summary gives no single cause. One known
contributor is structural: votes with different `AttestationData` cannot share one proof, so when nodes have
different views of the head, the votes split into several small aggregates. Chapter 29 (section 29.2) describes this
effect, predicted in August 2025; no source confirms how much of the devnet-3 result it explains.

The devnet-5 result of 1 July is an interop lesson of a new kind. All clients spoke the same wire protocol, yet the
network lost finality for up to 45 minutes because the clients chose different strategies for which proofs to merge.
Interoperability in a proof-based network needs agreement on behaviour, not only on bytes.

### 30.9.6 What the devnets taught, in short

1. A specification needs test vectors and a complete definition of every wire structure before the first devnet
   (devnet-0, the response-code bug).
2. At small scale, each lost connection is a large share of the votes; connection stability comes first (devnet-1).
3. Bandwidth is dominated by proofs and their gossip duplicates, not by signatures (devnet-3: 12 MB per slot at 13
   validators; devnet-5 simulation: 60 MB per slot on one topic).
4. Each devnet moved the bottleneck: block size in devnet-1, aggregation latency in devnets 3 and 4, the proposer's
   block proof in devnet-5.
5. Topologies with more than two subnets never ran stably, so the subnet design was never validated at scale.
6. Client strategies for aggregation must be specified or at least aligned; otherwise finality suffers even when
   every message is valid.
7. Simulation became part of interop testing. By June 2026 several clients were "Shadow-compatible", and a Shadow
   fuzzer randomised "subnets, aggregators, latency, bandwidth, client mix".

## 30.10 Client implementations and their stacks

Every lean client implements the same stack: libp2p over QUIC with gossipsub. The diversity is in the
implementations, and that was a goal in itself: "libp2p in C" and "libp2p in Zig" were milestones of the leanroadmap
peer-to-peer track. Table 30.11 lists the clients and their networking libraries.

Table 30.11 - Lean clients and their networking stacks (manifests of November 2026 clones and GitHub metadata;
not every client was re-read at its latest commit)

| Client | Team, language | Status (last activity) | Networking stack |
|---|---|---|---|
| Ream | ReamLabs, Rust | active (2026-10) | rust-libp2p, own discv5 crate, `snap`; also a beacon client |
| Zeam | blockblaz, Zig | 2026-07 | Zig libp2p (first through a Rust libp2p bridge), multi-threaded QUIC by June 2026; optional ethp2p adapter |
| Qlean (qlean-mini) | Quadrivium, C++ | 2026-07 | own C++ libp2p `qdrvm/leanp2p`, lsquic |
| Lantern | Pier Two, later bitminetech, C | archived 2026-10 | own C libp2p and snappy; made Shadow-compatible in June 2026 |
| ethlambda | LambdaClass, Rust | active (2026-11) | fork of rust-libp2p; added libp2p Identify for Zeam interop; ethp2p as extra transport; since September 2026 also a mainnet beacon client |
| Gean | geanlabs, Go | active (2026-11) | go-libp2p, go-libp2p-pubsub, quic-go |
| Grandine (lean) | Grandine, Rust | 2026-08 | rust-libp2p, discv5, yamux, mplex |
| Lighthouse fork | Sigma Prime developer, Rust | active | Lighthouse networking (rust-libp2p) |
| Lodestar | ChainSafe, TypeScript/Zig | devnet-4 interop, April 2026 | Lodestar stack |
| Peam, ethean, axiom, nlean | Rust (three), .NET | 2026 | rust-libp2p or own crates; nlean not checked |
| leanSpec node | Python | 2026-09-02 | a libp2p subset on aioquic, written for the specification |

Two details explain much of the interop history. First, several teams wrote libp2p itself: Qlean in C++ (a team that
had maintained a C++ libp2p for Polkadot), Lantern in C, Zeam in Zig. Their first devnets were also the first
interop tests of these libraries against rust-libp2p and go-libp2p, which is why devnet-0 spent its time on
gossipsub parameters and devnet-1 on QUIC handshakes. Second, the Python node of leanSpec was not only a
specification: by April 2026 it served as the orchestrator and reference for Hive interop tests (calls #34 and #35),
and its authors wanted it to "enable direct experimentation with new P2P protocols".

## 30.11 Beyond gossipsub: grids, coded broadcast and ethp2p

### 30.11.1 The problem

Section 30.9 showed two network problems that tuning gossipsub did not solve: duplicate copies of large proofs, and
a dissemination path too slow for an 800 ms interval. Three families of alternatives were studied.

### 30.11.2 Structured topologies (BEAMSIM)

The Qlean team built a discrete-event simulator, BEAMSIM, and in 2025 compared gossipsub with a **grid**: nodes
arranged in two dimensions, each connected to all nodes of its row and column, so that any message reaches any node
in at most two hops. The model had 8 subnets of 1,024 validators, 10 % local aggregators, 100 global aggregators,
3,072-byte signatures, 128 KiB proofs, 1,000 signatures per second of aggregation and a 50 Mbit/s cap. Its results:

- the grid beat gossipsub by 30-40 %, "due to shorter message paths and fewer duplicates": at 100 Mbit/s the final
  proof was ready after 3.2 s on the grid and 3.9 s on gossipsub;
- a grid among aggregators only, with ordinary validators sending their signatures directly to aggregators, reached
  2.3 s at 200 Mbit/s and 20 recursive proofs per second;
- the theoretical floor was 2.07 s; for about 2 s at 50 Mbit/s, a subnet could hold at most about 768 validators on
  the grid and 512 on gossipsub;
- IDONTWANT did "not play any significant role";
- both topologies missed "the ideal sub-2-second target", and the report named the 50 Mbit/s of EIP-7870 and the
  speed of proving as the main bottlenecks.

A grid has costs that gossipsub avoids. Every node must know the addresses of its row and column, and aggregators
become visible targets. The report therefore proposed a "public" path (grid, aggregators advertised in ENRs) beside
a "private" path (gossipsub). Latency-aware forwarding designs (WFR-Gossip, SOON) were discussed in the same calls.
None of these entered leanSpec.

### 30.11.3 Coded broadcast and ethp2p

The second family splits a large message into coded pieces, so that a receiver needs any k of n pieces instead of
one complete copy from one peer (Chapter 33). The idea came into the lean track early: an EF peer-to-peer workshop in
October 2025 proposed erasure-coded broadcast for devnet-1, and interop call #30 (11 March 2026) recorded "Erasure-coded
broadcast from EthP2P research should be integrated for proof propagation". Qlean proposed "Reed-Solomon
propagation for proofs".

In July 2026 two clients tried it. Zeam has an optional ethp2p adapter (build flag `-Dethp2p=true`), present in its
devnet-5 release of 21 July 2026. It runs a second QUIC network beside libp2p on the libp2p QUIC port plus one, and
copies every publish on `block`, `aggregation` and `attestation` into Reed-Solomon broadcast; the consensus layer
removes the duplicates. ethlambda planned the same as a feature-flagged parallel path (plan of 24 June 2026) with a
Rust port, ethp2p-rs. Interop call #48 (22 July 2026) reported that ethlambda "added ETH P2P as additional transport
layer, interoping with Zeam", with "no benchmark vs libp2p yet". The sources disagree on one point: the ethp2p
research notes, based on the code, say that the two adapters use an old wire format and their own TLS set-ups and
"do not interoperate with the Go stack or with each other". The call summary is AI-generated; the code reading is
more specific, but it could not confirm what ethlambda merged. Chapters 32 and 33 describe ethp2p itself.

> **Design decision: stay on libp2p and gossipsub, or move to ethp2p**
>
> - **The question.** From the first devnets to July 2026: should the lean network keep the beacon-chain stack, or
>   move proofs and blocks to a purpose-built stack with coded broadcast?
> - **The options.** (a) libp2p and gossipsub, tuned. (b) A structured topology (grid) on libp2p. (c) ethp2p, as an
>   extra transport beside gossipsub. (d) ethp2p as the only stack.
> - **The choice and the reason.** (a) in the specification, with (c) as an experiment in two clients. The reason
>   for (a) was readiness: teams could "adopt something off the shelf" while the ethp2p and "minp2p" research ran in
>   parallel, and the EF peer-to-peer researcher called those efforts ones that "cross feed into lean network
>   choices". In July 2026 teams that explored ethp2p were told to contact the EF peer-to-peer team for guidance
>   (call #48). leanSpec stopped changing in September 2026 without adopting either (b) or (c).
> - **If we had chosen differently.** With (d) from the start, ten teams would have waited for a specification that
>   did not exist; ethp2p had one Go implementation in 2025. With (b), the topology would have needed complete
>   address knowledge and public aggregators. BEAMSIM's numbers say what it would have bought: about 3.2 s instead of
>   3.9 s for the final proof, still far from 800 ms. The honest case for (c) or (d) is the duplicate problem: a
>   coded broadcast sends each node roughly the bytes it needs plus a coding overhead, instead of several full
>   copies of a 230 KiB proof, and the 60 MB per slot of section 30.9 is exactly what it targets. But no lean
>   measurement compared the two, so the size of the gain for lean traffic is unknown.
> - **Status.** libp2p/gossipsub: Devnet (leanSpec `lstar`). ethp2p in Zeam and ethlambda: experimental, off by
>   default, not in leanSpec. On the strawmap of 14 December 2026, "p2p unification" appears in fork L*
>   (Proposed).

## 30.12 What is temporary

Many choices in this chapter were made for small, friendly devnets. Table 30.12 separates them from the choices that
the sources treat as lasting.

Table 30.12 - Temporary and lasting parts of the lean network (as of December 2026)

| Element | Why it is temporary, or why it may last |
|---|---|
| Static peer list, no discovery | fixed devnet membership; no design for a public network exists |
| No peer scoring | devnets had no attackers; a public network needs a defence |
| `ATTESTATION_COMMITTEE_COUNT = 1`, subnet = index modulo count | "to ease debugging. In future devnets it will be replaced by the random assignment" |
| Opt-in aggregators, flagged in the ENR | EIP-8292 keeps opt-in; PQ-Gasper samples aggregators instead; PQ Orbit has none (Chapter 31) |
| `GOSSIP_DIGEST = "12345678"` | a placeholder, not a real fork digest |
| No Ping, MetaData, Goodbye | nothing in the lean chain needed them yet |
| HTTP checkpoint sync | "Not in scope for Devnet-3 or Devnet-4"; a libp2p-native sync was argued for |
| 4 s slots, 5 × 800 ms | the decision of 24 June 2026 to lengthen slots was never written into the specification |
| QUIC only | likely to last: the beacon chain made QUIC primary in July 2026 and requires it from Glamsterdam |
| Beacon wire formats (SSZ, snappy, message-id, response codes) | likely to last; the beacon chain uses them anyway |
| secp256k1 identity, classical TLS certificates | lasts until the identity migration of Chapter 38 |

## 30.13 What changes in the post-quantum era

The lean network is itself a post-quantum design only in its payload. It carries hash-based signatures and proofs,
and every size and time in this chapter follows from them. Its own security layer is classical: the node identity is
a secp256k1 key, the ENR is signed with secp256k1, and the libp2p TLS certificate is classical. A quantum attacker who
can forge secp256k1 signatures could impersonate any lean node. The sources do not record whether lean clients'
TLS libraries negotiate the hybrid X25519MLKEM768 key exchange that many consensus-layer QUIC connections already use.
Chapter 38 covers both questions: post-quantum key exchange and the problem that no post-quantum signature fits the
300-byte ENR limit.

The more important change is where the lessons go. The mainnet path to post-quantum consensus is not the lean chain.
On 22 December 2026 the consensus-layer call ACDC #194 scheduled PQ Orbit for the fork Izar. It takes the opposite
route to lean consensus: so few validators attest that nothing needs aggregating. All of them publish whole
`SingleAttestation` messages of 2,408 bytes on one topic, `beacon_attestation_0`, which every node subscribes to, and
there is no aggregate topic at all. At 8,192 attesters in an epoch of 32 slots that is 256 votes, or
256 × 2,408 = 616,448 bytes, a slot (our arithmetic). No new P2P protocol is required: gossipsub as today is the base
case (Chapter 31, Section 31.6).

The designs with aggregation are the later, unscheduled step. They take over the lean ideas that this chapter measured:
an aggregator role and proofs gossiped on a global topic. They also inherit the lean problems in a larger form. The
PQ-Gasper draft must carry up to 64 proofs on one global topic. Its first breakout (17 November 2026) assumed about
100 KiB per proof, about 6.25 MiB per slot, and its machine-generated summary calls this the "main open blocker". The
leanVM benchmarks of 22 December 2026 give about 252 KiB per proof (258,048 bytes), so the real load may be
64 × 258,048 = 16,515,072 bytes, about 16.5 MB per slot (Chapter 31). Chapter 28 redoes the pipeline arithmetic for
those numbers, and Chapter 33 asks whether coded broadcast can remove the duplicates that gossipsub could not.

## Summary

- The lean network is a cut-down copy of the beacon-chain network: libp2p over QUIC, gossipsub, SSZ with snappy,
  the beacon message-id function and the beacon req/resp framing, because teams could reuse code and libraries.
- QUIC is the only transport, chosen at the first interop call because beacon clients were moving to QUIC and
  because it saves about 3 round trips per connection and avoids head-of-line blocking; the beacon chain made QUIC
  primary later, in July 2026.
- There is no discovery: peers come from a static list of ENRs, and discv5 was removed from the specification in May
  2026; the new ENR key `is_aggregator` marks aggregators.
- Gossipsub keeps the beacon mesh parameters (D = 8, heartbeat 0.7 s) but runs v1.2 without peer scoring, with
  `seen_ttl` = 24 s and a clock tolerance of one 800 ms interval.
- Since pq-devnet-3, votes travel on `attestation_{subnet_id}` topics read only by opt-in aggregators, and proofs
  travel on one global `aggregation` topic read by every node; there is no selection proof and no aggregator
  signature.
- Only three req/resp protocols exist (`Status`, `BlocksByRoot`, `BlocksByRange`); the first interop bug was a
  missing response-code byte, fixed by adopting the beacon framing.
- The devnets measured bandwidth dominated by proofs and duplicates (24 Mbit/s at 13 validators; about 60 MB per slot
  per node on the aggregation topic in a 64-node simulation), not by signatures.
- Aggregation (P95 3-4 s) and the block proof (2.5-2.8 s) never fitted the 800 ms intervals on commodity hardware
  in 2026, and finality lagged by 20-82 slots in devnet-3 and up to 45 minutes in devnet-5.
- Grid topologies and coded broadcast (ethp2p) were studied and tried in two clients, but leanSpec stayed on
  gossipsub, and no lean measurement compared them.

## Check yourself

1. A lean node in the reference network reconnects to a peer. How much time does QUIC save compared with TCP, Noise
   and yamux, and what fraction of an interval is that?
2. Why does every lean gossip message trigger IDONTWANT, while most beacon-chain attestations do not?
3. Compute `seen_ttl` for the lean chain and for the beacon chain. Why could the lean chain not copy the beacon
   formula?
4. A lean aggregate has no aggregator index and no aggregator signature. Why can an attacker still not forge one,
   and what can the network no longer tell?
5. A devnet node logs `failed to decode response` for every `Status` reply from one peer, while the peer's replies
   start with `0x00`. What is the most likely cause, given the history of December 2025?
6. Devnet-3 used 24 Mbit/s with 13 validators. Show that signatures cannot explain this figure.
7. A team proposes to move from one global `aggregation` topic to one aggregation topic per subnet plus a second
   level of proving. What do they gain on the wire, and what do they pay in time?
8. Why would the beacon-chain peer-scoring parameters have been a bad fit for the lean topics, and what is the risk
   of having no scoring at all?
9. In the devnet-5 run of 1 July 2026 all clients sent valid messages, but finality stopped for up to 45 minutes.
   What does that teach about interoperability in a proof-based network?

### Answers

1. TCP + Noise + yamux needs about 5 round trips before the first protocol byte, QUIC about 2. With a 100-200 ms
   round trip, QUIC saves 300-600 ms, which is 38-75 % of an 800 ms interval.
2. The threshold is 1,024 bytes. A lean `SignedAttestation` is 2,672 bytes and an aggregate carries a proof of about
   185-256 KiB, so all exceed it. A beacon attestation with a 96-byte BLS signature is a few hundred bytes.
3. Lean: 4 s × 3 × 2 = 24 s. Beacon: 12 s × 32 × 2 = 768 s. The beacon formula uses `SLOTS_PER_EPOCH`, and the lean
   chain has no epochs; the lean formula uses `JUSTIFICATION_LOOKBACK_SLOTS` instead.
4. The proof shows that the validators in the bitfield signed the data; a forged proof fails verification. But
   the network cannot tell who published the aggregate or whether that node was meant to aggregate, so any node can
   publish aggregates, valid or not, and receivers must verify each one.
5. One side omits or expects the 1-byte response code before the varint length. The beacon framing
   `[response_code][varint][snappy frames]` is the specified one; the peer is correct and the logging node reads
   the code byte as the start of the length.
6. 24 Mbit/s × 4 s = 96 Mbit = 12 MB per slot. 13 × 2,672 bytes = about 35 KB, 0.3 % of that. The rest is proofs in
   aggregates and blocks, their duplicates and control traffic.
7. With k subnets the global topic would carry one proof per slot instead of k, so for 8 subnets about 1.6 MiB less (7 ×
   230 KiB) before duplicates. They pay a second proving step: the Cambridge material assumes 0.3 s (2-to-1) to 1.2 s
   (8-to-1) per merge, and call #40 estimated an extra 1-1.2 s interval, on top of an aggregation that already took 3-4
   s.
8. The beacon weights assume 12 s slots, 64 subnets and expected message rates per topic, none of which hold, so
   honest peers could be penalised. Without scoring, Mallory can flood or send invalid 500 KB "proofs" that every
   receiver must decode and verify, and is never removed from the mesh.
9. Clients followed different strategies for which proofs to merge, so votes were not combined in time. In a
   proof-based network, interoperability needs aligned behaviour (aggregation strategy, timing), not only a shared
   wire format.

## Terms introduced

- **Lean network** - the peer-to-peer protocol of the leanSpec `lstar` fork: libp2p over QUIC, gossipsub v1.2
  without scoring, three req/resp protocols, static peers.
- **Head-of-line blocking** - the delay of later data on an ordered byte stream while an earlier lost packet is
  retransmitted; QUIC limits it to one stream.
- **ALPN (Application-Layer Protocol Negotiation)** - the TLS extension that names the application protocol; libp2p
  over QUIC uses the value `"libp2p"`.
- **StrictNoSign** - the gossipsub mode in which messages carry no `from`, `seqno`, `signature` or `key` fields.
- **`network_name`** - the topic component that identifies the lean network and fork; in `lstar` the hex form of
  `GOSSIP_DIGEST`, the placeholder `"12345678"`.
- **`is_aggregator`** - a 1-byte ENR key, introduced in pq-devnet-3, that tells whether a node aggregates votes for
  its subnet.
- **Aggregation topic** - the global gossip topic `aggregation`, on which aggregators publish
  `SignedAggregatedAttestation` proofs that every node receives.
- **Attestation subnet topic** - the topic `attestation_{subnet_id}` on which validators publish individual
  `SignedAttestation` messages for the aggregators of their subnet.
- **Fanout** - gossipsub state used to publish on a topic without subscribing to it.
- **leanPoint** - a devnet service that reports the finalized slot agreed by at least half of the nodes and serves the
  finalized state over HTTP for checkpoint sync.
- **Shadow** - a discrete-event network simulator in which real client binaries run over a simulated network; used
  for lean interop testing.
- **BEAMSIM** - a discrete-event simulator of lean signature aggregation that compared gossipsub with grid
  topologies.
- **Grid topology** - a structured overlay in which each node connects to all nodes of its row and column, so that
  any message needs at most two hops.

## Sources and further reading

Primary sources
- leanSpec, commit `0b7d33e` (2 September 2026; the repository was archived on 29 November 2026),
  https://github.com/leanEthereum/leanSpec - read `src/lean_spec/node/networking/` (`config.py`,
  `gossipsub/parameters.py`, `gossipsub/topic.py`, `gossipsub/behavior.py`, `enr/keys.py`, `reqresp/codec.py`,
  `reqresp/message.py`) for every constant in this chapter.
- Beacon-chain networking specification, https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md - the baseline the lean network was cut from.
- Gossipsub v1.2 specification, https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.2.md - IDONTWANT.
- libp2p TLS specification, https://github.com/libp2p/specs/blob/master/tls/tls.md - the certificate extension and ALPN used over QUIC.
- EIP-8292, Post-Quantum Attestation Aggregators (Draft), https://eips.ethereum.org/EIPS/eip-8292 - the reason for opt-in aggregators.

Devnet plans, retrospectives and call notes
- leanEthereum/pm, https://github.com/leanEthereum/pm - devnet plans pq-devnet-0 to pq-devnet-4 and interop breakout notes 1-10 (2025).
- lean-quickstart, https://github.com/blockblaz/lean-quickstart - the deployment tool that generated ENRs and genesis files.
- Forkcast, https://forkcast.org - summaries of PQ Interop calls #28-#49 (February-July 2026); AI-generated, so check key claims against recordings.
- ReamLabs devnet-0 write-up, the devnet-1 retrospective, the Qlean Shadow analysis of 17 December 2025 and the BEAMSIM
  report - copies in `sources/raw/discord-post-quantum/hackmd/`.

Clients and ethp2p
- Zeam, https://github.com/blockblaz/zeam - the optional ethp2p broadcast adapter.
- ethlambda, https://github.com/lambdaclass/ethlambda, and ethp2p-rs, https://github.com/lambdaclass/ethp2p-rs - the Rust port and its integration plan.

Background
- "lean Ethereum", blog post of 31 July 2025, https://blog.ethereum.org/2025/07/31/lean-ethereum - the goals of the programme.
- leanroadmap, https://leanroadmap.org - devnet list and the peer-to-peer research track.
- Second PQ research workshop and Cambridge sessions, https://pq.ethereum.org/cambridge/ - including the "PQ networking" talk on QUIC streams versus datagrams.

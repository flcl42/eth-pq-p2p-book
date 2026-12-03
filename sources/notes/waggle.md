# Waggle (libp2p pubsub proposal) and the Ethereum proposals that bind onto it

## 1. Scope

Waggle, the pubsub protocol proposed in libp2p/specs PR #732, its implementations and prototypes, and the two Ethereum
proposals that bind onto it: EIP-8411 as rewritten by ethereum/EIPs PR #12671 (execution payload chunks), and EIP-8334
(bundled attestation propagation, Waggle variant). Also: what the P2P networking calls said, how SEACAST/ethp2p/dc-networking
position against it, and a check of outside claims. Research date: 2026-11-27. Raw copies: `sources/raw/waggle/`.

Status in one line: **Waggle is a proposal** (libp2p/specs PR #732, open, "1A Working Draft"); nothing about it is
shipped on mainnet or in a consensus spec. EIP-8411-over-Waggle (PR #12671) and EIP-8334 are Draft EIPs / open PRs.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2026-07-06 | EIP-8334 "created" date in preamble (first commit in sukunrt/EIPs carries author date 2026-04-08) | `raw/waggle/eip-8334-first-5e81863.patch` |
| 2026-07-08 | Prysm prototype of EIP-8334 over gossipsub partial messages (sukunrt/prysm `eip-8334-bundled-attestations`, 5339c46); libp2p/specs #729 (topic streams, MarcoPolo) opened the same day | GitHub API |
| 2026-07-09 | ethereum/EIPs PR #11905 "Add EIP: Bundled Attestation Propagation" opened (sukunrt) | https://github.com/ethereum/EIPs/pull/11905 |
| 2026-07-14 | Magicians topic t/29008 for EIP-8334 (one post, no replies) | https://ethereum-magicians.org/t/29008 |
| 2026-07-29 | P2P call #5: Sukun presents EIP-8334 (partial-messages version); says a custom protocol gave ~20 % better tail latency but was dropped for deployability | forkcast `p2p/2026-07-29_005`, transcript 01:18:13 |
| 2026-08-05 | sigp/waggle repo created and PR #1 "initial version" (jxs); libp2p/specs PR #732 "waggle: initial version" opened 18:00Z by jxs | GitHub API |
| 2026-08-06 | Commits 18c9423 (protobuf: wrapper removed) and 9328b68 ("random" removed). **Last change to the spec text.** sigp/waggle master 4a42568 | `raw/waggle/pr732-diff-c1-to-head.diff` |
| 2026-08-10 | quic-go merges "implement RFC 9218-style stream priorities for Stream and SendStream" (#5774) | quic-go commit c03564a |
| 2026-08-12 | P2P call #6 (ethereum/pm #2189): Waggle presented by Sukun (agenda: "Waggle protocol (Joao, Sukun)"); HackMD notes https://hackmd.io/@sukunrt/rkaAZAeUfx | forkcast `p2p/2026-08-12_006`, https://youtu.be/-428cUZ3Mfo |
| 2026-08-25 | dc-networking "Fast Finality + Networking" meeting: Kamil on "Future Proofing with Waggle" (machine summary) | `raw/waggle/dc-networking/2026-08-25.md` |
| 2026-08-26 | Nashatyrev's single-piece question on PR #732; P2P call #7 (DOG/gossipsub liveness, Jiaheng Li) | PR #732; pm #2203 |
| 2026-09-05 | EIP-8411 "created" | EIP preamble |
| 2026-09-09 | P2P call #8: Daniel Knopik "a lot of work on Waggle ... started working on ... attestation broadcast" | forkcast `p2p/2026-09-09_008`, 00:09:31 |
| 2026-09-17 | First commits of sukunrt/go-waggle | GitHub API |
| 2026-09-18 | sukunrt proposes one outbound stream per side on PR #732 | `raw/waggle/pr732-discussion.md` |
| 2026-09-30 | EIP-8411 base text merged to ethereum/EIPs (41ba25c, #12299) | GitHub API |
| 2026-10-09 | libp2p/specs #726 SPREAD extension merged | GitHub API |
| 2026-10-13/14 | sigp/waggle PR #2 "alternate design" (dknopik): dissemination engine and cache removed from the crate | https://github.com/sigp/waggle/pull/2 |
| 2026-10-21 | P2P call #10: Sukun's decoupled-consensus simulations incl. EIP-8334; "We are porting it to Waggle" | forkcast `p2p/2026-10-21_010`, 00:20:29 |
| 2026-10-27 | nim-libp2p PR #3341 (richard-ramos) opened; authored date of dknopik's EIP-8411-over-Waggle commit cb6bac6 | GitHub API |
| 2026-10-28/29 | Prysm `eip-8334-waggle` branch (12 commits); EIP-8334 commit f7f0cfb "use waggle instead of gossipsub partial messages" pushed to PR #11905 | GitHub API |
| 2026-11-02 | arXiv 2611.03509 (Li, Paramonov, Vonlanthen): liveness attacks on GossipSub and DOG | https://arxiv.org/abs/2611.03509 |
| 2026-11-03/04 | dknopik/waggleshop, "Devcon VIII Waggle Workshop" | GitHub |
| 2026-11-05 | nim-libp2p Waggle merged; richard-ramos and gmelodie reviews on PR #732 | GitHub |
| 2026-11-11/12 | dknopik answers review on #732; Lighthouse `waggle-eip-8411` prototype commits | GitHub |
| 2026-11-12 | ACDC #191: "BLS decoupled consensus won't ship" (per Yann Vonlanthen's dc-networking overview) | `raw/waggle/dc-networking/yann-2026-11-17-pq-overview.html` |
| 2026-11-17 | ethereum/EIPs PR #12671 opened; sigp/lighthouse draft PR #10604 "EIP-8411: Payload Dissemination via Waggle" opened (dknopik) | GitHub API |
| 2026-11-18 | P2P call #11 (pm #2302, agenda "8411, waggle discussions") | forkcast `p2p/2026-11-18_011` |
| 2026-11-19 | cskiraly: long comment on #12671 and stacked draft #12674; Aarsh Shah review; "Waggle should get it's own EIP" | `raw/waggle/eips-pr12671-discussion.md` |
| 2026-11-19/20 | kamilsa/leansim: "benchmark Waggle subnet-proof dissemination", Waggle pipeline reports published | GitHub |
| 2026-11-24 | nim-libp2p PR #3505 (Waggle tests over QUIC) merged; dc-networking post "PQ Gasper avenues" lists Waggle as avenue 4 | GitHub |
| 2026-11-25 | vladimir-ea questions why Waggle defines a message type at all | PR #732 |
| 2026-11-27 | dknopik replies on #12671 (uint8; transport-agnostic). All three PRs (#732, #12671, #11905) still open | GitHub API |

No P2P networking call took place between 2026-11-18 and 2026-11-27 (ethereum/pm issues list ends at #2302).

## 3. How it works

### 3.1 The Waggle spec text (libp2p/specs PR #732, head 9328b68)

Source: `pubsub/waggle.md` at commit 9328b68f8375c54dbe197e1814014a9c916ca5a4
(https://github.com/libp2p/specs/blob/9328b68f8375c54dbe197e1814014a9c916ca5a4/pubsub/waggle.md), copy in
`sources/raw/waggle/waggle-spec-9328b68.md`. The text at head is byte-identical to the copy taken on 2026-11-17
(`sources/raw/cl-networking/libp2p-pr-732.md`): **the spec text has not changed since 2026-08-06**. All later activity
(Sept-Nov 2026) is review comments only.

Header: title "Waggle: Next-generation pubsub protocol for libp2p"; Lifecycle Stage `1A`, Maturity `Working Draft`,
Status `Active`, Latest Revision `r1, YYYY-MM-DD` (date never filled in); Authors `@dknopik`, `@jxs`, `@sukunrt`;
Interest Group `[...]`. PR opened by jxs (João Oliveira, Sigma Prime) on 2026-08-05T18:00:08Z; body: "first draft to start
the conversation, info is in the spec."

Sections, in order: Overview; Motivations and Prior Work; Topic Membership; Publishing and dissemination; Opaque Protocol
Fields; Object Cache; Peer discovery; Peer scoring and abuse mitigation; Wire Format. There is **no** section on framing,
stream direction, message sequence, error handling, timing, heartbeats, requests, or mesh maintenance.

**Overview.** "a publish-subscribe protocol for the dissemination of incrementally reconstructed objects, incorporating
lessons learned from years of Gossipsub development." Protocol string: `/waggle/1.0`.

**Motivations and Prior Work** (the authors' argument, paraphrased closely):
- An "increasingly common pattern ... remains poorly supported: the dissemination of incrementally reconstructed
  objects" - either a large payload split into pieces, or "different nodes initially possess different pieces of the same
  application-defined object"; all nodes "exchange pieces until they converge on the complete content".
- "Previous work on partial messages attempted to retrofit chunking onto Gossipsub through its extension system. However,
  integrating chunk dissemination with Gossipsub's mesh dynamics, including IHAVE/IWANT exchanges, heartbeat-driven
  maintenance, and message validation, proved increasingly complex."
- "years of accumulated legacy": extensions coexist with application-specific or little-used features; "core mechanisms
  such as scoring tightly couple application-level trust decisions with the network layer"; "head-of-line blocking through
  topic streams" adds more machinery (reference to topic streams, libp2p/specs #729).
- The model "treats partial views as first-class objects". Pieces "need not correspond to literal fragments": "In file
  distribution, these pieces may be chunks of the original file or erasure-coded shards ...; in attestation propagation,
  they are validator attestations that collectively form the attestation set for a slot." Routing, scheduling, validation
  and flow control "operate directly on incremental reconstruction and exchange of metadata". "This approach is necessarily
  incompatible with Gossipsub's message-centric model".
- "Peer scoring is an application-defined concern."
- "There is limited utility in maintaining a stable mesh through GRAFT and PRUNE messages. Publishing to a subset of
  connected peers potentially selected using latency or other application-defined criteria provides the same robustness
  and coverage with significantly reduced implementation complexity." (No evidence or citation is given in the spec.)

**Topic Membership** (normative): "To subscribe to a topic, a peer opens a new dedicated outbound stream with its connected
peers and MUST include the topic it wishes to participate in. Each topic is carried on its own dedicated stream." A peer in
several topics opens one stream per topic. Peers keep the subscription state of connected peers. "To unsubscribe from a
topic, a peer closes the corresponding stream". Topic creation, naming, authorization: application-defined.

**Publishing and dissemination** - exact normative content (only one MUST and one SHOULD):
1. Pieces may come from any peer; "Each published piece belongs to a topic and MUST be disseminated through the
   corresponding topic stream." (MUST)
2. Descriptive (no RFC 2119 keyword): "To publish a piece, a node selects a subset of its connected peers and transmits it
   to them. Upon receiving a previously unknown piece, a peer updates its local object view and begins propagating the
   piece through its own connected peers."
3. Descriptive: the receiver "uses the metadata it maintains about remote peers to identify peers that are known to be
   missing the received piece. The peer then transmits the piece to those peers ... In addition, the peer advertises its
   updated metadata to peers that maintain a view of its state".
4. Descriptive: "a peer also selects a subset of connected peers for which it has no current metadata view and advertises
   its current object metadata to them."
5. "The number of peers selected for initial publication, piece forwarding, and metadata dissemination SHOULD be
   configurable by implementations and tuned according to application and deployment requirements" (SHOULD).
So the spec *describes* a three-part dissemination pattern (initial publish fanout; forward to peers known to miss the
piece; metadata advertisement to peers with no view), but fixes no number, no timing, no request mechanism, no retry and
no stopping rule. Waggle cannot itself tell which piece is missing, because metadata is opaque (next item); in every
implementation that decision is an application callback (section 3.3). The PR authors confirmed in review that "all of this
is application defined" (dknopik, 2026-11-11, on the forwarding paragraph).

**Opaque Protocol Fields**: "Topic identifiers, object identifiers, and piece metadata are opaque protocol fields whose
semantics are defined by applications." Applications SHOULD use stable identifiers; MAY use content-derived identifiers
(hashes). Applications define the representation of piece metadata, "including how pieces are tracked and how objects are
reconstructed".

**Object Cache**: one sentence: lifetime of cached object and piece state "SHOULD be configurable by implementations and
tunable by applications".

**Peer discovery**: out of scope; SHOULD use DHTs or other discovery protocols.

**Peer scoring and abuse mitigation**: no scoring system. Implementations SHOULD expose events (successful exchanges, failed
requests, invalid pieces, protocol violations, subscription behaviour, resource consumption). Applications MAY use them to
deprioritize or disconnect. Implementations SHOULD provide basic protections (MAY include: limit concurrent streams, bound
metadata size, rate-limit requests and advertisements, validate identifiers, prevent unbounded memory/bandwidth use).

**Wire Format** (protobuf, at head):

```protobuf
message TopicSubscription {
  required bytes topicID = 1;
}

message ObjectPieces {
  required bytes objectID = 2;
  optional bytes piecesMetadata = 3;
  optional bytes pieces = 4;
}
```

The first commit (f2cb3d2, 2026-08-05) also had a wrapper `message Message { oneof payload { TopicSubscription subscription
= 1; ObjectPieces publication = 2; } }` and field comments: `piecesMetadata` = "Encoded representation of the pieces the peer
has and the pieces it needs."; `pieces` = "The raw bytes of one or more pieces of the object being published." Commit
18c9423 ("update protobuf", 2026-08-06) removed the wrapper and the comments after dknopik's review ("As `TopicSubscription`
is only sent exactly once, I'd omit this message definition"). Field numbers 2-4 in `ObjectPieces` are a leftover of the
oneof numbering. The spec says nothing about length-prefix framing; implementations use an unsigned-varint length prefix
(see 3.3).

**Diff between the three commits** (`sources/raw/waggle/pr732-diff-c1-to-head.diff`):
- f2cb3d2 "waggle: initial version" (2026-08-05T09:15Z, João Oliveira).
- 18c9423 "update protobuf" (2026-08-06T21:53Z): removed `Message` wrapper and field comments.
- 9328b68 "address Daniel's review" (2026-08-06T22:05Z): deleted the word "random" in three places - "Publishing to a
  random subset of connected peers" -> "a subset"; "a node selects a random subset" -> "a subset"; "selects a random subset
  of connected peers for which it has no current metadata view" -> "a subset". Reason: dknopik, "I'd also not explicitly
  require that this subset is random, the application should choose the subset."
Nothing else changed. dknopik's other suggestion in the same review ("subset of peers subscribed to the piece's topic"
instead of "connected peers") was answered "agree and updated" by jxs, but the text still says "connected peers".

### 3.2 Review discussion on PR #732 (2 issue comments, 30 reviews, 47 review comments; all read)

Full dump with ids and dates: `sources/raw/waggle/pr732-discussion.md`. By theme:

1. **Random vs application-chosen subsets** - dknopik 2026-08-06: subset should be of *subscribed* peers and not required to
   be random. jxs: agreed, removed "random".
2. **Is the metadata-advertisement step mandatory?** - dknopik 2026-08-06: "I am unsure if this should be codified here. At
   the very least, there should be a MAY". jxs 2026-08-06: "Why MAY? this is part of the dissemination, the protocol should
   guarantee that applications are able to in the limit flood the network so that a full dissemination is achieved. If
   applications set the gossip factor to 0 this step is skipped". Unresolved; text unchanged.
3. **Object cache inside Waggle or in the application** - dknopik: "There should not be a waggle maintained object cache.
   Waggle can not by itself utilize such a cache, as all fields are opaque". jxs: opaque fields can still be stored as bytes
   "as we do with partial messages cache". dknopik 2026-08-07: "maybe this boils down to being an API question ... I lean
   towards the latter [application]." cortze (Mikel Cortes) 2026-08-11: with per-topic TTL "I don't see the problem of the
   cache being directly at waggle." richard-ramos 2026-11-05: what happens when a peer evicts pieces it advertised?
   dknopik 2026-11-11: "that is application defined". gmelodie 2026-11-05: the cache need not be spec'd at all. Unresolved;
   dknopik's own Rust fork later removed the engine and cache entirely (3.3).
4. **Stream direction** - sukunrt 2026-09-18: "How about an outbound stream for each side of the connection ... The first
   stream would be read only for peer B and the second one would be read only for peer A. This would avoid simultaneous
   connect problems." richard-ramos 2026-11-05 (implementing it in Nim): "subscriber opens a stream and sends
   `TopicSubscription`. The remote peer then sends `ObjectPieces` back on that stream, so mutual exchange required a
   subscription in each direction"; asks to make direction, duplicate subscriptions and peer-vs-connection state explicit.
   dknopik 2026-11-11: "duplicate streams per connection are closed"; "waggle should associate a subscription to a
   connection"; state clearing "is defined by the application". Not written into the spec.
5. **Framing and message sequence** - richard-ramos 2026-11-05 proposes adding unsigned-varint length prefix (as in
   Kad-DHT) and the sequence: `TopicSubscription` first; `ObjectPieces` travels back to the opener; subscriber sends nothing
   after; mutual delivery needs a stream each way; and behaviour on malformed messages (reset the stream). No answer.
6. **Nashatyrev's single-piece question** (issue comment, 2026-08-26): "could we walk through the degenerate case of an
   object consisting of a single piece? As I read it, after the initial publication fanout, a peer does not forward the
   piece to another peer until it has metadata indicating that peer is missing it. Instead, it first disseminates its
   current object metadata in a FloodSub-like manner to progressively establish those views. Once such metadata exists,
   the piece can be selectively pushed to peers known to be missing it. Is that the intended model?" **No author answered
   on the PR.** richard-ramos 2026-11-05 seconded it and added: on metadata for an unknown object, his implementation passes
   it to the application, which publishes metadata "indicating that it has no pieces of the object, and without that step,
   the exchange may not progress"; "what steps are required by the protocol and which are the responsability of the
   application using waggle?" Also unanswered as an issue comment; the closest answers are dknopik's inline "that is
   application defined, but usually a request mechanism (e.g. a request field in the metadata) makes sense" and
   "'on its own' is kind of impossible, as waggle will always need some kind of judgement from the application which pieces
   to push" (2026-11-11). (EIP-8411 #12671 later answers the single-piece concern for its own case by requiring an empty
   `ChunkMetadata` announcement first and pushing only to peers that announced - section 3.5.)
7. **Retries, late subscribers, failed sends** - richard-ramos 2026-11-05: "if no new pieces are published and no further
   messages arrive, what causes dissemination to continue for peers that are still missing pieces?"; in the Rust
   implementation "new subscriptions don't trigger dissemination of cached objects, and republishing unchanged state doesn't
   trigger another send either." Also: when is a remote peer considered to have a piece (Nim marks it when queued)?
   jxs 2026-11-11: "this should be application specific, protocol assumes the pieces are successfully transmitted."
8. **Validation and storage** - richard-ramos: is the application responsible for validating and storing pieces?
   dknopik: "pieces should be validated by the application before being passed on in almost all cases"; a piece "is not
   required to be a literal byte chunk ... e.g. bls signature aggregation".
9. **Spec style and scope** - gmelodie (Gabriel Cruz) 2026-11-05/16: trim the motivation ("the protocol spec should
   [not] make a case for itself"), use enumerations, compare with QUIC RFC 9000's overview style; questions: is a topic
   "exactly like gossipsub"? how is "updated metadata" defined? does discovery guarantee a far-away piece is found? "piece
   discovery" is an important part. jxs: motivation is "the motivation and rational of waggle coming from years of
   experience with gossipsub"; follows gossipsub spec style ("this is not an IETF RFC"); guarantee questions are "outside of
   the scope of the protocol". gmelodie 2026-11-17: "sure".
10. **Why a fixed message type at all?** - vladimir-ea 2026-11-25: "why is this type defined? should it not be up to the
    application layer ... I might not want to use protobuf ... Or perhaps the stream is fixed length packets". jxs: fields
    are bytes so the application controls the content; protobuf chosen "based on its history with libp2p protocols and
    availability across multiple different languages"; object IDs are variable-length; "disseminating pieces across the
    network requires a minimal contract". vladimir-ea: are the fields used by Waggle itself? jxs 2026-11-25: "Yes ... The
    protocol needs `objectID` to track which object a piece belongs to, `piecesMetadata` to determine which peers are missing
    which pieces for targeted forwarding ... without metadata, they cannot know whom to forward to. These fields are not
    optional from the protocol's perspective." vladimir-ea 2026-11-25: "ok thanks - is that core protocol defined somewhere
    else?" (unanswered as of 2026-11-27).

Note the tension visible in theme 10 vs themes 6-8: jxs describes Waggle as using metadata to route; dknopik describes all
routing as application-defined, and his fork removed Waggle's routing engine.

### 3.3 Implementations and prototypes

| Implementation | Repo / branch | Last commit (date) | Lang | What it implements |
|---|---|---|---|---|
| sigp/waggle (reference, "engine" design) | https://github.com/sigp/waggle `master` | 4a42568 "initial commit", João Oliveira, 2026-08-06 (also branch `initial-version` f0530d1, 2026-08-05) | Rust (rust-libp2p 0.56) | Spec wire format; per-topic streams; LRU object cache; reconciliation engine driven by an application trait `Shard` (`object_id()`, `metadata()`, `action_from_metadata(peer, connection, metadata) -> Action{need, send}`) and `Metadata` (`as_slice`, `update`, `update_from_data`). `publish` shuffles subscribed connections and sends to `publish_fanout`; on receipt, replies on the same connection if the app's action says so, then sends metadata-only `ObjectPieces` to `gossip_fanout` random other subscribed connections. Defaults (`src/config.rs`): `publish_fanout` 50, `gossip_fanout` 50, `max_connection_queue_limit` 5000 messages, `max_topic_subscription` 50, `max_protobuf_size` 65536 B, `max_cached_objects` 100 per topic, `object_lifetime` 60 s. Crate authors: João Oliveira, Daniel Knopik. Doc comment: "Waggle is a P2P pubsub protocol designed as a successor to Gossipsub"; "Random dissemination - Publishing and forwarding select random subsets of connected peers." |
| dknopik/waggle `alternate-design` ("transport-only" design) | https://github.com/dknopik/waggle/tree/alternate-design | f437548 "use bytes::Bytes instead Vec<u8>", 2026-11-16 (series from 2026-10-14: "Remove the piece dissemination engine", "Hand the application a sender for each remote subscription", "Deliver received pieces on a per-topic channel", "Bound the send queue per topic instead of per connection") | Rust | Removes `shard.rs` (the engine and cache). `subscribe(topic)` returns a receiver of `TopicEvent`s; each remote subscription yields `Event::Subscribed` with a `PieceSender` for that peer and topic. Doc: "Application-driven dissemination - ... The application decides which pieces go to which peers." Defaults: `max_send_queue_limit` 100, `max_receive_queue_len` 100, `max_topic_subscription` 50, `max_protobuf_size` 65536. This is the Waggle used by Lighthouse's EIP-8411 prototype and by the Devcon workshop. |
| Lighthouse EIP-8411 prototype | https://github.com/dknopik/lighthouse/tree/waggle-eip-8411 | 5f71a08 "Add metrics for the payload dissemination over waggle", Daniel Knopik, 2026-11-12 (12 commits on top of unstable 1a704e5, 2026-11-11/12) | Rust | Heze fork: `payload_chunks_root` in bid, envelope without `beacon_block_root`, chunks over Waggle (`beacon_node/network/src/waggle_handlers/payload.rs`, 3,379 lines), envelope RPCs v2, stop subscribing to gossipsub `execution_payload` from Heze. Depends on `waggle = { git = "https://github.com/dknopik/waggle", branch = "alternate-design" }`. Constants identical to #12671 plus internal ones (below). |
| sukunrt/go-waggle | https://github.com/sukunrt/go-waggle `main` | 7c26a9d "don't wait for topicstreams with lock held", sukun, 2026-10-28 (first commits 2026-09-17; "add waggle interop" 2026-10-22; "add a OnSendCompleted callback" 2026-10-23); repo pushed 2026-11-19 | Go (go-libp2p) | Go implementation. Used by SEACAST's (non-public) Prysm research harness: Csaba Kiraly, 2026-11-19 on EIPs #12671: "SEACAST's tiers and our implementation of this PR's rules both run on go-waggle, over the same 16 connections per node". No README at main. |
| Prysm EIP-8334 prototypes | https://github.com/sukunrt/prysm branches `eip-8334-waggle` (3a20cd9) and `eip-8334-bundled-attestations` (5339c46) | see section 3.6 | Go | Bundled attestation propagation, Waggle and gossipsub variants. |
| nim-libp2p Waggle | https://github.com/iftech/nim-libp2p (repo formerly vacp2p/nim-libp2p) `master`: `libp2p/protocols/waggle.nim`, `docs/waggle.md`, `interop/waggle/` | PR #3341 "feat(waggle): add object-piece dissemination and Rust interoperability" by richard-ramos, opened 2026-10-27, merged 2026-11-05; PR #3505 "test(waggle): switch over QUIC and publishFanout" by rlve (Radoslaw Kaminski), merged 2026-11-24; ~10 `feat/waggle-*` branches | Nim | "follows specs#732 at revision `9328b68`", "experimental". Cross-tested against **sigp/waggle at 4a42568** (five scenarios: wire, reconcile, topology, lifecycle, pressure). Settings `publishFanout` 50, `forwardFanout` 50, `gossipFanout` 50 (may be 0); "There is no periodic heartbeat."; `objectLifetime` 5 min; limits: protobuf 64 KiB, topic ID 1024 B, 128 streams and connections, 16 streams per peer, 64 topics, 100 cached objects per topic, 100 remote views per topic and connection, 5000 queued messages per connection. Framing: "an unsigned varint length followed by a protobuf message"; "The subscriber opens a stream and sends one `TopicSubscription` ... The remote then sends `ObjectPieces` messages back on that stream"; "Two peers wanting mutual delivery each open their own subscription stream." "Framing and stream direction remain provisional in the draft." This is the implementation richard-ramos referred to on PR #732. |
| Interop test plans | `sukunrt/test-plans` and `jxs/test-plans`, branch `waggle-interop` (e7e9f2b / ddd419f) | - | - | libp2p interop harness branches (not inspected in detail). |
| Devcon VIII workshop | https://github.com/dknopik/waggleshop | 0905d5b, Daniel Knopik, 2026-11-04 | Rust | "Devcon VIII Waggle Workshop": minimal QUIC libp2p node with dknopik/waggle `alternate-design`, attendees write the dissemination themselves. |

Lighthouse prototype constants beyond the EIP (`payload.rs` lines 26-115, branch `waggle-eip-8411` @5f71a08):
`MAX_PUSH_SHARE = 2` (a peer gets at most 2x its even share of our pushes of a payload; this is the prototype's answer to
the EIP's "MAY limit how many chunks of a payload it pushes to one peer"); `REQUEST_RETRY_DELAY = 100 ms` (after a full send
queue); `TRACKED_SLOTS_AFTER_OWN = 1`; `PREVIOUS_PAYLOAD_SLOTS = 1` (no penalty for late chunks one slot after the
window); `UNKNOWN_PAYLOAD_LOOKUP_DELAY = 1 s`; `MAX_UNKNOWN_PAYLOADS_PER_PEER = 4`. Code comments give the reasoning:
`REQUEST_DELAY`: "In simulations, 100 ms made small payloads arrive as fast as `PUSH_PEERS` 10 did, and cost payloads of 1 MB
and more little"; `REQUEST_TIMEOUT_PER_BYTE` "allows for 0.5 Mbit/s, which makes 1.5 s for the chunks of a 4 MB payload";
`MAX_UNANSWERED_REQUESTS`: "The peer is not penalized: an honest one with a slow uplink leaves requests unanswered too";
`MAX_REQUESTS_PER_PEER`: "Bounds the load on the publisher, which every peer hears from first".

What "the prototype" in SEACAST's post refers to is not stated there; candidates are sigp/waggle (Aug 2026) and go-waggle.

### 3.4 EIP-8411 base text (master, 41ba25c) - what #12671 changes

Base text: `EIPS/eip-8411.md` on ethereum/EIPs master, only commit 41ba25ccbf "Add EIP: Fast Execution Payload Broadcast
(#12299)", 2026-09-30 (identical to `sources/raw/el-networking/eips/eip-8411.md`; fresh copy
`sources/raw/waggle/eip-8411-master-2026-11-27.md`). Authors: Kamil Salakhiev (@kamilsa), Csaba Kiraly (@cskiraly), Potuz
(@potuz), Raul Kripalani (@raulk), Satyajit Das (@satushh). Draft, Standards Track / Networking, created 2026-09-05,
requires 7732. Discussion https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613 (2 posts:
kamilsa 2026-09-07; cskiraly 2026-09-17 linking ethresear.ch t/25913 and t/26025).

Base mechanism: new gossipsub topic **`execution_payload_chunks`** (deprecates `execution_payload`) carrying
`PayloadChunk { payload_chunks_root: Root, index: ChunkIndex, chunk: Chunk, chunk_inclusion_proof:
Vector[Bytes32, CHUNK_INCLUSION_PROOF_DEPTH], slot: Slot, beacon_block_root: Root }`; `ChunkIndex` = `uint64`;
`Seen` extended with `payload_chunks_roots: Set[Tuple[Slot, Root]]` and `payload_chunk_tuples: Set[Tuple[Root, ChunkIndex]]`;
six gossip validation rules (IGNORE slot = current slot; REJECT index < 64; IGNORE unless `(slot, payload_chunks_root)` is in
`seen.payload_chunks_roots` - clients MAY queue chunks of unknown roots; REJECT invalid proof; REJECT wrong
`beacon_block_root` once the block is known; IGNORE unless first-seen per `(root, index)`); "A chunk that passes these
validations MUST be forwarded immediately, without waiting for the remaining chunks or for the beacon block, and buffered".
Chunks are verifiable as soon as the **bid** is seen (bids gossip before the block). The envelope stays signed
(`SignedExecutionPayloadEnvelope` remains); `beacon_block_root` is removed from the envelope.

Shared by both versions: `TOTAL_EXECUTION_PAYLOAD_CHUNKS = 64`, `CHUNK_INCLUSION_PROOF_DEPTH = 6`,
`MAX_PAYLOAD_CHUNK_SIZE = MAX_PAYLOAD_SIZE // TOTAL_EXECUTION_PAYLOAD_CHUNKS` (163,840 bytes, so MAX_PAYLOAD_SIZE =
10,485,760 B); `Chunk = ByteList[MAX_PAYLOAD_CHUNK_SIZE]`; `compute_payload_chunks` (chunk_size = ceil(len/64), no padding,
trailing chunks can be empty) and `compute_payload_chunks_root` (SSZ `hash_tree_root` of `Vector[Bytes32, 64]` of SHA-256
of each chunk); bid field `payload_chunks_root: Root`; Merkle rationale (KZG would put proof generation on the builder's
critical path); 64 chosen "for forward compatibility" with c-kzg's 64->128 extension, "not derived from measurement".

### 3.5 EIP-8411 over Waggle: ethereum/EIPs PR #12671

PR: https://github.com/ethereum/EIPs/pull/12671, "Update EIP-8411: Disseminate payload chunks over Waggle", by dknopik
(Daniel Knopik, Sigma Prime), opened 2026-11-17T08:04Z, open on 2026-11-27; one commit cb6bac6f5c (authored
2026-10-27T09:11Z) from `dknopik/EIPs:eip-8411-waggle`; +202/-53 lines; **no PR description** (body empty). Full text at
head: `sources/raw/waggle/eip-8411-pr12671-cb6bac6.md`; diff `eips-pr12671.diff`; discussion `eips-pr12671-discussion.md`.
eth-bot requires one more review from an EIP author (cskiraly, kamilsa, potuz, raulk, satushh); the only approval is from
masyoda25 (not an author), 2026-11-21. dknopik is not among the EIP's authors.

**What #12671 removes from the base EIP**: the `execution_payload_chunks` gossipsub topic; the `Seen` extensions
(`payload_chunks_roots`, `payload_chunk_tuples`); the fields `payload_chunks_root`, `slot`, `beacon_block_root` from
`PayloadChunk`; all six gossip validation rules; verification against bids seen before the block (chunks are now verified
only against the bid **in a validated block**); pre-block buffering of chunks; `SignedExecutionPayloadEnvelope` (the
builder no longer signs the envelope - "the signature on the bid authenticates it through `payload_chunks_root`");
`seen.execution_payload_envelopes`. It also changes `ChunkIndex` from `uint64` to `uint8` (dknopik 2026-11-27: "Nothing
specific, this was modified to match up with my prototype").

**What it adds**, in spec order:

- Abstract: "This EIP replaces it with a Waggle topic of the same name" (the topic stays named `execution_payload`).
- Motivation paragraph: gossipsub routes each chunk as an independent message; holdings can be told "only one message at a
  time, through control messages such as `IDONTWANT` and `IHAVE`", and missing chunks come through "heartbeat-driven
  `IHAVE`/`IWANT` gossip"; "Waggle makes the payload the unit of dissemination instead: peers exchange bitmaps of the chunks
  they hold, push new chunks to peers that lack them, and request missing chunks directly."
- `ExecutionPayloadBid(ProgressiveContainer)` gains active field `payload_chunks_root: Root` at a new field index.
- `ExecutionPayloadEnvelope(ProgressiveContainer(active_fields=[1, 1, 1, 0, 1]))`: `payload`, `execution_requests`,
  `builder_index`, (inactive `beacon_block_root`), `parent_beacon_block_root` (merkleized at field index 4 as before).
- `PayloadChunk { index: ChunkIndex, chunk: Chunk, chunk_inclusion_proof: Vector[Bytes32, CHUNK_INCLUSION_PROOF_DEPTH] }`;
  `verify_payload_chunk_inclusion_proof(payload_chunk, payload_chunks_root)` takes the root from the block's bid.
- `verify_execution_payload_envelope` checks `compute_payload_chunks_root(envelope) == bid.payload_chunks_root` instead of
  the signature and block root; `on_execution_payload_envelope(store, beacon_block_root, envelope)`. A node that rebuilt the
  envelope from valid chunks MAY instead check each chunk's length.
- **Networking**: nodes MUST NOT subscribe to or publish on the gossipsub `execution_payload` topic under the activating
  fork's digest and later; payloads go on the **Waggle topic `execution_payload`**.
- **Waggle** paragraph: "Waggle is the libp2p publish-subscribe protocol for objects that peers reconstruct incrementally from
  pieces, with the protocol ID `/waggle/1.0`. Nodes MUST implement it as specified by libp2p ... Waggle leaves the meaning of
  these fields to the application, and neither validates nor forwards messages itself."
- **Topic ID**: UTF-8 of `/eth2/{fork_digest}/execution_payload/ssz_snappy`; subscribe/unsubscribe around forks as for
  gossipsub; a block's payload goes on the topic of the fork digest of the block's epoch.
- **Message mapping**: `objectID` = `hash_tree_root` of the `BeaconBlock` whose bid commits to the payload (32 bytes);
  `piecesMetadata` = if present, a `ChunkMetadata`, SSZ; `pieces` = if present, **a single `PayloadChunk`**, SSZ and Snappy
  block-compressed (each chunk compressed on its own; the commitment covers uncompressed chunks).

```python
class ChunkMetadata():
    slot: Slot
    have: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]
    request: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]
```

  `have` = chunks the sender holds, "all of which it validated"; `request` = chunks it asks the receiver to send. SSZ size
  (my arithmetic): 8 (slot) + 8 + 8 = 24 bytes.
- **Size limits** (MUST NOT send, MUST treat as malformed): whole encoded Waggle message incl. framing <=
  `max_compressed_len(max_chunk_length) + 1024` bytes (Waggle's max message size for the topic MUST be set to this);
  Snappy header's uncompressed length of `pieces` <= `max_chunk_length` (checked before decompressing); `pieces` <=
  `max_compressed_len(n)`. `max_chunk_length` = length of the largest valid `PayloadChunk` (chunk of 163,840 B).
- **Payload state / tracking window**: tracked from validating the block until `MAXIMUM_GOSSIP_CLOCK_DISPARITY` after the
  end of the slot following the block's slot. MUST track every block passing `beacon_block` gossip validation; SHOULD track
  other valid blocks (e.g. from lookups). Per payload: valid chunks held; per peer, chunks known held (announced in `have`,
  sent to us, or received from us); per peer, whether it tracks the payload (it sent `ChunkMetadata` about it). The builder,
  once it sees a block containing its bid, tracks the payload "with all chunks valid". When all chunks are held: reconstruct,
  run EIP-7732's `execution_payload` checks (with block root instead of `envelope.beacon_block_root`, minus signature and
  duplicate checks), record `seen.execution_payloads[payload.block_hash]`, call `on_execution_payload_envelope`. Invalid
  envelope: "The node does not penalize its peers for it." PTC members set `payload_present` by when the envelope passed
  these checks.
- **Validation** ("There is no gossipsub validation on Waggle topics"): [IGNORE] = drop; [REJECT] = drop and SHOULD
  penalize. Nothing from a dropped message is used or forwarded except (a) `ChunkMetadata` about untracked payloads
  (remembered), (b) a `PayloadChunk` that passes chunk checks MAY be used even if the message is dropped for its metadata.
  Rules:
  - [REJECT] well-formed: within limits, `objectID` 32 bytes, metadata deserializes, `pieces` decompresses and deserializes.
  - [IGNORE] node tracks the block with root `objectID` (else: Untracked payloads).
  - [IGNORE] arrived on the topic of the fork digest of the block's epoch.
  - chunk: [REJECT] `chunk.index < TOTAL_EXECUTION_PAYLOAD_CHUNKS`; [REJECT] sender has not sent this index before;
    [REJECT] inclusion proof valid against `block.body.signed_execution_payload_bid.message.payload_chunks_root` (MAY
    compare bytes instead if already held).
  - metadata: [REJECT] `metadata.slot == block.slot`; [REJECT] `have` includes every chunk announced earlier (monotone);
    [REJECT] `request` includes none of the chunks the sender announced or sent.
- **Untracked payloads**: dropped, chunks not buffered. `ChunkMetadata` with `slot` = current or previous slot: SHOULD
  remember the sender's latest one (ignoring `request`), bounded ("for example to a few untracked payloads per peer"); if the
  block stays unknown, SHOULD look it up by root from announcers. Unexpected chunks: SHOULD NOT penalize if tracking
  stopped recently, MAY slightly penalize otherwise.
- **Dissemination parameters** ("not part of consensus ... nodes MAY use different values, though they SHOULD NOT use a
  lower `PUSH_PEERS`, nor a different `MAX_REQUESTS_PER_PEER`, as it also limits the requests a peer has to serve"):

| Name | Recommended value | Description (verbatim) |
| --- | --- | --- |
| `PUSH_PEERS` | `2` | Number of peers each valid chunk is pushed to |
| `PUSH_PHASE` | `250` milliseconds | Time after the first chunk of a payload arrives during which a node pushes its chunks |
| `ANNOUNCE_INTERVAL` | `50` milliseconds | Time for which announcements of a payload can be held back to coalesce them |
| `MAX_REQUESTS_PER_PEER` | `1` | Maximum number of chunks requested from a peer at a time, beyond which the peer need not serve requests |
| `REQUEST_DELAY` | `100` milliseconds | Time after a node starts tracking a payload before it requests missing chunks |
| `REQUEST_TIMEOUT` | `500` milliseconds | Time after which a requested chunk can be requested again, not counting the time to send it |
| `REQUEST_TIMEOUT_PER_BYTE` | `16` microseconds | Time added to `REQUEST_TIMEOUT` for every byte of the chunk |
| `MAX_UNANSWERED_REQUESTS` | `1` | Number of requests a peer can leave unanswered before it is not sent requests anymore |

  Worked example (my arithmetic): a full 163,840-byte chunk gets a re-request timeout of 500 ms + 163,840 x 16 us =
  500 ms + 2.62 s = 3.12 s; a 16,384-byte chunk (1 MiB payload / 64) gets 500 + 262 = 762 ms. 16 us per byte = 0.5 Mbit/s,
  as the Lighthouse code comment says.
- **Rules** (keywords verbatim):
  - Push: when a chunk becomes valid, SHOULD send it right away to `PUSH_PEERS` peers "known to track the payload and not
    known to hold the chunk, preferring those with the fewest pending messages"; MAY send to more; if fewer such peers,
    SHOULD push to later trackers until `PUSH_PEERS` reached; MAY limit chunks pushed per peer; `PUSH_PHASE` after the
    first chunk became valid the node stops pushing (chunks then "only announced and served on request");
    "`PUSH_PHASE` does not apply to the builder". The EIP gives no number for the per-peer limit (Lighthouse uses
    `MAX_PUSH_SHARE = 2`; cskiraly's toy used 4).
  - Announce: MUST send `ChunkMetadata` to each peer when it starts tracking, "even if it holds no chunk yet", and whenever
    `have` changed since last told; MAY coalesce within `ANNOUNCE_INTERVAL`; SHOULD NOT hold back the first announcement nor
    the one of its last chunk ("after which peers stop sending chunks"); when a peer sends its first `ChunkMetadata`, MUST
    send its own again.
  - Request: SHOULD request lacking chunks from announcers via `request`, at most `MAX_REQUESTS_PER_PEER` outstanding per
    peer; not received within `REQUEST_TIMEOUT` + `REQUEST_TIMEOUT_PER_BYTE` x bytes -> SHOULD re-request, possibly from
    another peer; SHOULD prefer peers that answered; "MAY stop requesting from a peer that left `MAX_UNANSWERED_REQUESTS`
    requests unanswered, until the peer sends it chunks it lacked"; SHOULD NOT request within `REQUEST_DELAY` after it
    starts tracking.
  - Serve: MUST send requested chunks it holds right away, unless it pushed them to the requester before; need not serve
    more than `MAX_REQUESTS_PER_PEER` at a time.
  - Penalty-avoidance MUSTs: never send a chunk to a peer that sent no `ChunkMetadata` about the payload; never send a peer a
    chunk twice; never request a chunk from a peer it announced or sent that chunk to; never remove a chunk from `have`.
- **Req/resp**: `ExecutionPayloadEnvelopesByRange` and `ExecutionPayloadEnvelopesByRoot` v2
  (`/eth2/beacon_chain/req/execution_payload_envelopes_by_range/2/`, `/.../execution_payload_envelopes_by_root/2/`) with
  response `ExecutionPayloadEnvelopeWithRoot { beacon_block_root: Root, envelope: ExecutionPayloadEnvelope }`; v1 only for
  earlier forks.
- **Open question** text adds: "Waggle does not require pieces to be slices of the object, so it can carry erasure-coded
  chunks as well."
- **Rationale additions**: "Why the envelope omits `beacon_block_root`" (the root is the Waggle object ID); "Why Waggle"
  (payload as unit; one object ID so each chunk carries only index and proof, "rather than the commitment, slot and block
  root"; "Each Waggle topic uses its own streams, so payload chunks do not queue behind messages on gossipsub topics, nor
  delay them"; scoring left to the application "so penalties follow the validity rules of this EIP"); "Why chunks are only
  pushed to peers that track the payload" (nodes validate blocks at different times; avoids buffering unverified chunks;
  "The cost is the delay until the announcement of a node reaches its peers"); "Why pushing is limited per peer and in
  time" (without a limit the first `PUSH_PEERS` trackers get everything; "After `PUSH_PHASE`, most peers have already
  requested the chunks they lack, so pushing them would send them twice"; builder exempt "as it holds every chunk before any
  of its peers tracks the payload"); "Why serving is limited per peer" (bounds queued work per peer); "Why payloads are
  tracked for the slot after their own".
- **Security additions**: `slot` unauthenticated - a peer can make a node look up made-up payloads of the current/previous
  slot, bounded by the memory bound; "Waggle does not interpret requests, so it cannot bound them. As a node sends a peer
  each chunk at most once, a peer can make it upload at most one copy of each payload."

**Review comments on #12671** (aarshkshah1992 = Aarsh Shah, 2026-11-19): (1) "Okay so we agree that Waggle will depend on
libp2p streams and not QUIC streams, right ?" - dknopik 2026-11-27: "Yes, waggle builds upon libp2p and does not care about
the underlying transport". (2) Note the benefits ("reduced chatter/bandwidth usage (as no more control messages) and better
de-dup"). (3) Why `uint8`? (answered above). (4) Why drop the textual definition of `payload_chunks_root`? (no answer).
(5) Don't explain progressive containers, link the EIP. Issue comment, Aarsh 2026-11-19: "I really think Waggle should get
it's own EIP so that we can discuss it's design space/tradeoff cleanly". cskiraly's long comment (2026-11-19): see decision
record D8 and section 5.

**Sibling PRs (interaction only)**:
- **#12674** (cskiraly, draft, opened 2026-11-19, updated 2026-11-23; branch `cskiraly/EIPs:eip-coded-readable`
  @c87a264): stacked on #12671 (contains cb6bac6), adds 5 commits: chunking descriptor + `envelope_root` in the bid
  (replaces #12671's chunk root; plain chunks 16 KiB so the count follows payload size; proofs 6 -> 11 hashes; bid +49 B over
  #12671, +81 over Gloas); rate-1/2 Reed-Solomon (Leopard-RS layout, any K of 2K; reference `assets/eip-8411/rs_scheme.py`
  reproducing klauspost/reedsolomon v1.12.5 vectors; decode benchmark 1.8 ms for 64+64 chunks of ~11.6 KB over GF(2^8),
  8.6 ms for 256+256 over GF(2^16), one AMD EPYC 9254 core); "leave dissemination scheduling to nodes" - keeps #12671's
  push/announce/request/serve as the **recommended** schedule but "Which peers a node pushes a chunk to and how many, when it
  pushes, announces and serves, and which peers it asks for a chunk and in what order are scheduling choices. The rules below
  recommend them, and a node MAY choose differently"; `MAX_REQUESTS_PER_PEER` becomes a floor every node serves; `PUSH_PHASE`
  stop becomes SHOULD; `ChunkMetadata` gains `flags: Bitvector[8]` and `piecesMetadata` a one-byte kind prefix (kind `0` =
  `ChunkMetadata`), `piecesMetadata` <= 768 bytes; adds a MUST to stop requesting once reconstructable; "disseminate the
  payload when the builder reveals it"; "let an EIP that requires it assign schemes, kinds, flag bits and leaves". Body:
  "Both schemes retain #12671's dissemination parameters." Raw: `eips-pr12674-body.md`, `eips-pr12674-commit3-scheduling.diff`,
  `eip-8411-pr12674-c87a264.md`.
- **#12535** (nerolation = Toni Wahrstaetter, opened 2026-10-17, open): separates the EIP-7928 BAL from the envelope and
  places its bytes first in the chunk stream "without another gossip topic or Merkle commitment". Written against the base
  (gossipsub) text, not against #12671; cskiraly 2026-10-25 asked to hold merging until the CFI decision. Its only interaction
  with #12671 is textual (both edit the chunking/envelope sections).

### 3.6 EIP-8334 Bundled Attestation Propagation

Where the text lives: **not merged**. ethereum/EIPs PR #11905 "Add EIP: Bundled Attestation Propagation"
(https://github.com/ethereum/EIPs/pull/11905), author sukunrt (Sukun Tarachandani), opened 2026-07-09T12:03Z, open, not
draft, last updated 2026-11-03; head branch `sukunrt/EIPs:sukun/attestation-broadcast`. The head commit **is**
f7f0cfb3a7550dbb5b77fe97fbc86a04f13efe04 (2026-10-29T12:15Z, "Update EIP-8334: use waggle instead of gossipsub partial
messages"), the same commit as branch `eip-8334-waggle` - so the Waggle variant is the version currently proposed in the
PR, not a side branch. Commits: 5e81863 (2026-04-08 author date, initial, partial messages), b35d830 (2026-07-21, rename
`TICK_DURATION` -> `ATTESTATION_BUNDLE_TICK_DURATION`), 09b25ff (2026-08-18, "address review"), f7f0cfb (2026-10-29, Waggle).
Preamble: authors Sukun Tarachandani (@sukunrt), Raul Kripalani (@raulk); Draft; Standards Track / Networking; created
2026-07-06; discussion https://ethereum-magicians.org/t/eip-8334-bundled-attestation-propagation/29008 (one post only, sukun,
2026-07-14; no discussion there). PR body: "bandwidth savings of up to 50%. The change is backwards compatible and can be
deployed without a fork." Merge blocker on 2026-11-03 (editor jochem-brouwer): the link to ethresear.ch (decoupled consensus
post t/24527) fails eipw; RFC 2119 words outside Specification; suggests linking EIP-8453 (decoupled consensus, PR #12566)
once merged. A copy of the Waggle text also appears in alt-research/eth2030 `specs/hegota/proposals/eip-8334.md` (found by
code search; third-party mirror).

Raw: `sources/raw/waggle/eip-8334-waggle-f7f0cfb.md`, `eip-8334-partialmsgs-09b25ff.md`, `eip-8334-first-5e81863.patch`,
`eip-8334-waggle-commit.diff`.

**Bundle format** (same in both variants):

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

One committee, one `attestation_data` per bundle; `signatures[i]` belongs to `attester_indices[i]`; MUST NOT list a validator
twice. `MAX_ATTESTATIONS_PER_BUNDLE = 50` (constant). Sizes (my arithmetic from phase0 types: `AttestationData` 128 B,
`BLSSignature` 96 B, `ValidatorIndex` 8 B): a `SingleAttestation` (committee_index 8 + attester_index 8 + data 128 +
signature 96) is 240 B; a full bundle of 50 is 8 + 128 + 2x4 offsets + 50x8 + 50x96 = 5,344 B, i.e. ~107 B per attestation
vs 240 B - consistent with the EIP's "reduces message size by around 50%" (the EIP gives no byte figures). Metadata
identifies attestations by `(slot, validator_index)`: "a validator attests at most once per slot".

**Waggle variant (f7f0cfb)** - mapping onto Waggle `ObjectPieces`:

```protobuf
message ObjectPieces {
  required bytes objectID = 2;       // slot, little-endian uint64
  optional bytes piecesMetadata = 3; // SSZ-encoded CommitteeAttestationPartsMetadata
  optional bytes pieces = 4;         // SSZ-encoded AttestationBundle
}
```

Each `beacon_attestation_{subnet_id}` gossipsub topic gets a Waggle topic of the same name. The Waggle object = "the set of
attestations for a slot, and each attestation is a piece". `attestation_data.slot` MUST equal the object ID. Configuration
parameters ("RECOMMENDED. Nodes MAY use other values"):

| Name | Value | Description (verbatim) |
|---|---|---|
| `ATTESTATION_BUNDLE_TICK_INTERVAL` | 20 ms | Interval at which a node pushes new attestations |
| `ATTESTATION_PUSH_FACTOR` | 8 | Number of peers that get each new attestation |
| `ATTESTATION_METADATA_ADVERTISE_FACTOR` | 2 | Number of random peers that get metadata in each advertise interval |
| `ATTESTATION_METADATA_ADVERTISE_INTERVAL` | 100 ms | Interval between metadata advertisements |

Protocol ("Attestations are small, so a node eagerly pushes them."):
1. Every `ATTESTATION_BUNDLE_TICK_INTERVAL`, push new attestations to `ATTESTATION_PUSH_FACTOR` **random** peers; SHOULD bundle
   by `(committee_index, attestation_data)`; SHOULD NOT send the same attestation to a peer twice; bundle MUST NOT exceed 50.
2. Every `ATTESTATION_METADATA_ADVERTISE_INTERVAL`, advertise available attestations to
   `ATTESTATION_METADATA_ADVERTISE_FACTOR` random peers, one metadata per committee; "The available set only grows, so a node
   MAY advertise to a peer only the attestations it has not advertised to that peer before."
3. On receiving metadata, request what it lacks via `requests` (empty = nothing).
Plus: MUST NOT dedupe unvalidated attestations by `(slot, validator_index)` alone (include data and signature); after one
passed validation, later ones from that validator in that slot MAY be dropped. Validation: each attestation individually
under existing `beacon_attestation_{subnet_id}` gossip conditions; forward only valid ones; SHOULD reject bundles > 50.
Backwards compatibility: "Support is negotiated with the waggle protocol ID `/waggle/1.0`. Upgraded nodes MUST support both
waggle and gossipsub, and MUST forward valid attestations between the waggle and `beacon_attestation_{subnet_id}` gossipsub
topics". Security: "Peer scoring in waggle should be done as in gossipsub. Peers whose score falls below the score threshold
MUST be disconnected." Not specified in the EIP: request timeout, how many peers may be asked for the same attestation, retry,
retention.

**Gossipsub / partial-messages variant (09b25ff, 2026-08-18; the version presented on P2P call #5)** - differences:
- Transport: gossipsub partial-messages extension (`libp2p/specs` `pubsub/gossipsub/partial-messages.md` at commit
  6b6203ee6f62938ce67efdb33498173f475851c0); group identifier = slot (little-endian `uint64`).
- Push: "a node always eagerly pushes all attestations it has to its **mesh peers**" (i.e. to the gossipsub mesh, D = 8 in
  Ethereum's config) every `ATTESTATION_BUNDLE_TICK_DURATION` (20 ms RECOMMENDED); "the node SHOULD NOT send
  `CommitteeAttestationPartsMetadata` to mesh peers".
- Advertise: only "When gossipsub emits gossip for a group" (i.e. on the gossipsub heartbeat to gossip peers), not on a fixed
  100 ms timer to 2 random peers.
- Requests: "not persistent. A node that cannot satisfy a request on reception SHOULD discard it." (dropped in the Waggle
  variant).
- Scoring: gossipsub scoring unchanged; partial-message peers must not be favoured.
- Rationale had: "Using a custom protocol for attestations can reduce the tail latency further by 10-20%. The benefits mostly
  come from a custom algorithm having complete control over the scheduling of outbound messages, which allows better
  prioritization and cancellation of messages." The Waggle commit deleted this paragraph and replaced the partial-messages
  rationale with: "Waggle disseminates objects that nodes build from pieces ... Waggle runs next to gossipsub, so this can roll
  out between forks in a backwards compatible way."
- Both claim "up to 30% lower latency and around 50% bandwidth savings" in simulations (no simulation is cited in the EIP).
- Alternative designs (both): bitmaps instead of validator-index lists are more compact but suffer with late attestations and
  split votes; deferred to decoupled consensus.

**Prysm prototype** (https://github.com/sukunrt/prysm/tree/eip-8334-waggle, 12 commits 2026-10-28/29, last 3a20cd9 "p2p:
hold one state for each waggle vote" 2026-10-29; uses `github.com/sukunrt/go-waggle v0.0.0-20261028112908-f56df46a6b0a`;
flags `--enable-waggle`, `--waggle-attestations`, `--waggle-push-peers`, `--waggle-push-interval`, `--waggle-metadata-peers`,
`--waggle-metadata-interval`, `--waggle-request-peers`, `--waggle-request-timeout`, `--waggle-max-validations`). Defaults in
`beacon-chain/p2p/waggle_topic.go` `DefaultWaggleAttConfig`: `PushPeers` 8 ("D"), `PushInterval` 20 ms, `MetadataPeers` 2
("K"), `MetadataInterval` 100 ms, `RequestPeers` 2 ("maximum number of open requests for one attestation"), `RequestTimeout`
500 ms, `MaxValidations` 100,000; constants `advertWindow` 3 s (an attestation is advertised only for 3 s after arrival),
`tombstoneAfter` 6 s, `maxVotesPerValidator` 2 (so a double vote reaches slashers), `maxIndicesPerMetadata` 2048. The
prototype keys votes by `(data root, validator)` and its `CommitteeAttestationPartsMetadata` has an extra `data_root` field
(changelog `changelog/sukunrt_waggle.md`) - i.e. **the prototype diverges from the EIP text** on the metadata container.
Code comment: push goes "at once to PushPeers peers that do not have it"; announce is "a full-set exchange, made cheap" as
deltas. The partial-messages prototype is branch `eip-8334-bundled-attestations` (5339c46, 2026-07-08, "implement EIP 8334
bundled attestations over gossipsub partial messages").

### 3.7 What the calls said (transcripts, not summaries)

Transcripts: forkcast `public/artifacts/p2p/<date>_<n>/transcript_corrected.vtt` (https://github.com/ethereum/forkcast),
copies and plain-text conversions in `sources/raw/waggle/calls/` (`*_transcript.txt`, `*_chat.txt`). The automatic
transcripts mangle names and terms ("QUICly", "Prism", "SP scolding"); quotes below are verbatim from them with obvious
mis-hearings noted in brackets.

**Call #5, 2026-07-29 (pm #2175), EIP-8334 partial-messages version** (01:18:13 onward). Sukun: bundling "as soon as you
bundle 4, you get almost 45% of savings"; "in my simulations, we bundle up to 10 most of the times"; partial messages give
"this nice deployment strategy that we don't need any fork"; "almost 50% bandwidth saving, I see 30% in ... the tail latency
improvement"; "with the custom protocol, I was able to see better… 20% better tail latency. Now, all that protocol had
different from partial messages is ... Tight control over the queue of outbound messages"; he chose the simplest design
because "post-I-Star, we anyway need PQ signatures, which would ... require something very different, because the
aggregations in the PQ world are not as cheap." Daniel Knopik described a tree-structured aggregation idea (~70 % savings in
his simulations); Raul Kripalani: bundling is "normalizing data ... in transit", "the easiest thing to implement".

**Call #6, 2026-08-12 (pm #2189), Waggle presentation** (Sukun from 00:21:00; agenda "Waggle protocol (Joao, Sukun)"):
- Before it, Aarsh Shah (Prysm, 00:05:59): "from Prysm, we are very excited about, the idea of Waggle, you know, basically…
  a gossip sub-library built specifically for Ethereum. That has first-class support for partial messages, EC-broadcast,
  and… doesn't have all the heavy control messages that gossip-sub has ... we are very interested in working closely on the
  Go implementation"; asked whether "all client teams [are] on board" and noted it can be deployed with or without a hard
  fork.
- Sukun: "the aim of the protocol, broadly, is that this is gossip sub B2 [v2]"; gossipsub "did not offer the correct
  primitives, like topic streams, or… partial messages, or it offered some primitives which were just not working ... like a
  message ID, which is very closely tied to the set of bytes"; "very orthogonal to what your connection to the peer is ...
  QUIC connection, TCP connection, carrier pigeons"; "we can move this spec discussion to [eth]P2P if people want to".
  Points: (1) message semantics in the application - aggregates example: "16 aggregators who send only 2 or 3 distinct
  aggregates ... But for gossip sub, these are 16 distinct messages"; (2) peer scoring in the application - "if that logic is
  so important, we should provide it as a library, not as a framework"; (3) "More contentious, consider removing a fixed mesh,
  and just forward to a random peerset ... this is what EC-broadcast also does ... The only problem is that you need to
  ensure that you have a sufficient set of peers"; (4) "the performance, I expect, will be equivalent to ... topic streams
  plus partial messages ... But the biggest reason is that once we moved to Waggle, we would have dropped a lot of code";
  (5) chunks of large messages are independently verifiable (attestations, data columns); "you can run EC broadcast on top";
  streams "of two types. One is ... the exact data that you're sending, and the other is control".
- Aarsh (00:27:15): why topic streams at all - "can we ... design this such that there is just one stream, one topic to rule
  them all?" Sukun: "the whole reason why you want different streams is that those messages have different priorities ... I
  don't want them to be head of line blocked". kasey (Prysm): does the application convey relative priority? Sukun (00:30:01):
  "You can convey, but it's round robin, so it also works that way ... you can convey the priority that is actually in master
  in go-quic ... the rust-QUIC ecosystem is much nicer, they can convey it today". Chat: FLCL "is there like stream priority in
  quic defined somewhere?"; Sukun: "^no. but there's an rfc for http3, most quic libraries give you that api for quic";
  "stream.SetPriority(int)"; link https://datatracker.ietf.org/doc/rfc9218/. (Verified: quic-go merged
  `SendStream.SetPriority(urgency int8, incremental bool)`, "RFC 9218-style", PR #5774 on 2026-08-10, two days before the call;
  its doc: urgency 0-7, lower first, incremental streams round-robin within a level, default urgency 3 incremental true. The
  signature is not `SetPriority(int)`.) kasey (00:40:52): if a peer ignores prioritization/flow-control signals, can libp2p
  see it for scoring? Sukun: "Good question. I will have to check"; "you can only control priorities on the send side". kasey
  in chat: "In the case of partial messages we have plenty of other topics for peers to maintain score, it gets more dangerous
  as we move more objects off legacy."
- **Csaba Kiraly on fixed mesh vs random forwarding** (00:32:41): random ("data-flow") routing works well for streaming, but two
  things suffer: "[peer scoring] becomes… Much less tight, because you don't have the symmetric relations ... The mesh has ...
  this advantage, that you have these symmetric relations, you are getting… a constant feed of information"; and
  "sequentiality" - in the mempool "with the nonces ... that's why we are not doing [random] for [routing], but ... A systematic
  choice based on ... the original… [sender] of the transaction." "Otherwise, I'm a big fan". Sukun: "this is something that will
  definitely depend on simulations".
- Upgrade path (00:38:06): Sukun - ENR says whether a peer supports Waggle; talk Waggle to Waggle peers, gossipsub to the rest;
  bandwidth would double with two D=8 sets, so reduce gossipsub's mesh size when Waggle peers exist. Csaba: "that sounds messy,
  because it also interacts with [peer scoring] ... we need… a good… Implementation first from someone, then lots of testing";
  Kamil: "So more like a hard fork"; Csaba: "more like [that], but also before that we need ... one implementation to be ... High
  quality and tested in lots of distributed settings". Sukun: "Prysm and Lighthouse is definitely on board. They are the ones
  drafting it."
- Kamil: "this thing should not live in libp2p at all ... it just could be built on top"; Sukun: API "add peer ..., connection
  ... completely independent from [lib]P2P".

**Call #7, 2026-08-26**: DOG/gossipsub liveness (section 3.9). Daniel Knopik: "research, around Waggle. I've been thinking about
possible API".

**Call #8, 2026-09-09**: Daniel: "a lot of work on Waggle ... started working on… Yeah, attestation broadcast, so it's also
[Sukun]'s proposal, using it". Daniel to Csaba (00:42:43): would Csaba's partial-messages generalizations be "good inspiration
for, Waggle"; Csaba: "Absolutely ... But I have to look into Waggle for that to be more specific." Chat: Kamil "curious to see
waggle branch once it is public"; Mikel Cortes: "What is the current roadmap atm? Waggle? Ethp2p? is there any clear
direction?" Kamil at close (01:55:58): "I feel like we have many directions ... [ethp2p], [Waggle] ... whether we want them
coexist ... whether we stick to gossip-sub or something new."

**Call #10, 2026-10-21**: Sukun's decoupled-consensus simulations (500 cloud nodes running his Prysm fork; 2,500 validators per
subnet): home nodes peak "roughly ... 40 Mbps" against a 25 Mbps limit without EIP-8334; "4 attestations, that would have
taken 960 bytes, now take 552 bytes"; with 8334 on partial messages home-node traffic "well within our 25 Mbps limit" and
"Goldfish votes actually are faster by almost 20% at P99 ... Scenario 1 has 1 second, almost ... Scenario 2 takes almost ...
730 ms"; "this is based on partial messages. We are porting it to Waggle, but I think the numbers would be even better on
Waggle, because it gives you slightly more control to the application."

**Call #11, 2026-11-18 (pm #2302; agenda "8411, waggle discussions")**: jxs: "research and… interact with Waggle, trying to find
the… Sweet spot between application and network ... working on the… EIP8411." Kamil: "we now have… 8411 implementation, in
Lighthouse using Waggle ... It seems nice, like, in terms of bandwidth savings ... there might be debates about ... updating the
EIP to use Waggle." Aarsh (Prysm): "now we are looking into implementing 8411 ... It's time to start diving into Waggle for us as
well ... review the PR that Daniel has opened". Kamil: get "feedback about the complexity of Waggle implementation, different
clients ... To make a decision whether we want that or not." Felix Lange (networking-specs repo demo): "we have the Waggle
specification. This is something that we will integrate into the new, broadcast category". Chat: jxs "waggle builds on top of
libp2p", "the curent working versions are built on top of multistream-select"; andrei "What is wagle?". Kamil's XMSS-signature
simulations (3,700 hosts, 32k validators, 50/100 Mbit/s): duplicate suppression by hashing peer IDs and message is "much easier
to implement" in Waggle "because ... Within gossipsub, we just forward the message to everyone"; Mikel Cortes (ProbeLab):
gossipsub "has some resilience built on top of it ... reducing the duplicates to almost zero ... it's gonna backfire if you go
away from the happy path"; simulations should include non-forwarding peers and eclipse attempts. jxs in chat: "you can always
increase the publish and the gossip factor on waggle". cayman (Lodestar): run simulations with EIP-7870 numbers. **Kamil's
summary of status** (end of call): "whether we want to switch to Waggle or not. I mean, we kind of agreed on that in Mumbai
already. But then we had these PQ discussions, and now it seems like we need… you might need to reconsider that"; "the current
status is the EIP is CFI, but ... we will reconsider the scope of the Hegota". Csaba (chat, 01:03:42): preparing a PR for "the
chunking descriptor and a Reed-Solomon scheme" (became #12674).

### 3.8 How others position against Waggle

- **SEACAST (Csaba Kiraly)**, post §3 (`sources/raw/ethp2p/external/er_26167_seacast.md` line 83): "**Waggle,** a libp2p proposal
  ... exchanges pieces with application-defined metadata and uses its view of each peer to decide where pieces go. Its draft
  leaves byte-level pacing unspecified, and it has no published results; carrying SEACAST's schedule would mean mapping its
  asks and its choice of peers onto that interface." §5 (line 102): "ECBroadcast has prose specifications and Go code, and
  Waggle a draft specification and a prototype. In none of them does the text run as the protocol."
- **SEACAST's Waggle binding** (cskiraly/seacast-spec `seacast-bindings.md` §3, last commit 1e35984 2026-11-26; copy
  `raw/waggle/seacast-spec-bindings.md`): treats Waggle as "a transport: it uses one stream per topic to each connected peer; it
  has one message type, `ObjectPieces{objectID, piecesMetadata, pieces}`, whose fields are opaque; it has no mesh and no
  scoring." Mapping: one Waggle topic per object type (never per family, so samplers do not disclose families); `objectID` = the
  35-byte `GroupId` or `0x00` for JOIN/GRAFT/PRUNE; `piecesMetadata` = SEACAST's encoded message (kind byte + SSZ), for a chunk
  just its kind byte; `pieces` = compressed chunk body. "SEACAST's rules take the place of the draft's dissemination prose".
  Notes an "urgent lane" if control messages get their own stream; "Waggle's `ObjectPieces` has the shape of the
  partial-messages binding's partial message". So SEACAST re-introduces GRAFT/PRUNE (its own, with colours) on top of Waggle.
- **cskiraly on #12671** (2026-11-19): "Waggle fits EIP-8411 well as its low-level transport, but I don't think it fits as
  protocol logic"; and later: "there are two 'Waggles': 1. ... the low-level abstraction layer which defines a common vocabulary
  for pub-sub applications ... but which explicitly delegates traffic pattern specific protocol logic to the higher layers; 2.
  the application logic 'Waggle', which it new here and which Waggle is not supposed to define. I think we can use the first one
  ... I do not support the second one, which is inefficient". (He wrote "EIP-4811", evidently meaning 8411.)
- **cskiraly, ethresear.ch t/26025** FAQ: "There is a confusion between the algorithmic side of a protocol, the composition of
  the stack, and the API ... mapped onto libp2p and gossipsub to show that even there it is possible."
- **ethp2p**: no mention of Waggle in the ethp2p org's repositories (GitHub code search, 2026-11-27) or in the local ethp2p
  documents beyond the external posts above. Raul Kripalani (an ethp2p author) is co-author of EIP-8334, whose current text
  binds onto Waggle. Sukun (call #6): Waggle "has nothing to do with ethp2p ... when we get ETH P2P with a fancier protocol
  select, we can just move to those connections" (HackMD: "Orthogonal to ethp2p handshake / multistream select").
- **dc-networking** (ethereum/dc-networking @5254f1a, 2026-11-25): `posts/pq-gasper-avenues.md` (Yann Vonlanthen, committed
  2026-11-24) avenue 4: "**Fully new vote broadcast + new payload broadcast, e.g. on waggle** (first-class partial messages, EC
  broadcast, per-topic priority, etc.). *Cost:* a new p2p stack and a hard-fork switch-over, **not clear if enough on its
  own.**" Context: "it doesn't seem to me that we can disseminate ~1'600 PQ attestations per subnet in ~4 seconds"; "I'm not
  saying any of these are good". Yann's 2026-11-17 overview slides sort avenues into "Keep for PQ-DC" (incl. "New vote broadcast
  (waggle)") and "Revert for PQ-DC". `meetings/2026-08-25.md` (machine summary): "Future Proofing with Waggle: Kamil Salakhiev
  noted that implementing these changes on Waggle would be advantageous ... The team is currently assessing the workload impact
  on client teams". No `research/` file mentions Waggle.
- **Prysm (Aarsh Shah, kasey)**: enthusiastic (call #6, #11), wants to co-own the Go implementation; questions about topic
  streams and scoring-under-priorities.
- **ProbeLab (Mikel Cortes)**: wants adversarial simulations (call #11).

### 3.9 Side items

**DOG (call #7, 2026-08-26).** DOG = "Dynamic Optimal Graph", a mempool transaction-dissemination protocol for **CometBFT**
(CometBFT ADR-119 "DOG mempool gossip"; it closes redundant routes by having a node send `HaveTx` back when it receives a
duplicate, converging toward a spanning tree, with a redundancy controller; optional on top of flood gossip) - per web search
results (CometBFT ADR-119 copy and a blog post); the ADR itself was not read in full. The talk: Jiaheng Li (master's student, ETH
Zurich), with Anton Paramonov and Yann Vonlanthen; paper **arXiv 2611.03509 "Attacking P2P Networks: Liveness Attacks on the
GossipSub and DOG Gossip Protocols"** (submitted 2026-11-02; abstract in `raw/waggle/arxiv-2611.03509-dog-gossipsub-abstract.md`).
Main results (abstract): for GossipSub, "an adversary operating a constant number of geographically distributed nodes with a
fixed latency advantage can take over the 'First Message Deliveries' peer-scoring term and separate a constant fraction of nodes
from the honest mesh"; for DOG, "simple counterexamples in which route filtering disconnects the dissemination graph even without
failures or Byzantine participants, and then ... a practical attack that uses only a single physical node with a constant number
of identities and legitimate actions to disable every forwarding route". In the talk: ~100 distributed adversary nodes could
separate ~40 % of nodes (geometric model, not run on a real network); gaining the scoring position takes "a few minutes, like 3
minutes" with default Ethereum score parameters; replacing honest outbound peers needs ~1 % of identities. Relevance to Waggle:
it is the first analysis of how a *selective forwarding / route-filtering* optimisation can be gamed - the class Waggle's
"no fixed mesh" and application-chosen subsets belong to; nobody drew this link on the call.

**SPREAD.** libp2p/specs **PR #726** "gossipsub: add SPREAD extension spec" by MatheusFranco99, opened 2026-07-02, **merged
2026-10-09T00:26:11Z** (merged by seetadev, merge commit c750236). Spec "SPREAD (Secure Peer-to-Peer Relay for Efficient
Anonymous Dissemination)", authors Diogo Cardoso, Matheus Franco, Rodrigo Rodrigues (`sources/raw/cl-networking/libp2p-gossipsub-spread.md`).

**leansim.** `flcl42/leansim` is a GitHub fork of **kamilsa/leansim** (Kamil Salakhiev), "simulation of lean signatures
aggregation": a Rust simulator on rust-libp2p 0.54 run under Shadow, with vendored/patched libp2p-gossipsub and libp2p-quic.
Fork branches: `master` (6c5f3e4, 2026-11-24), `main`, `netviz-compatibility`, `subnet-aware-peers`, `zero-copy-gossip`, and
`seacast-tartan` (e9f7c1b, 2026-11-26, adds a C# "fastsim" with SEACAST and TARTAN - the outside analyst's work, not a source).
The **master branch contains no Waggle code** (Cargo.toml has no waggle dependency); it holds only published reports of Waggle
runs (`leansim-html/output-32k-allhosts-waggle-pipeline/`, commits e31c5b8 and bfb413a, 2026-11-20) and report scripts. The Waggle
code is on upstream **kamilsa/leansim branch `feature/seacast-proofs`** (commits 180148d "feat: benchmark Waggle subnet-proof
dissemination" 2026-11-19, b999e75 "Carry the uncommitted piece formats and the Waggle slot pipeline" 2026-11-24, 84e5dba "Add
SEACAST as a proof propagation arm" 2026-11-24, 80b5dbb 2026-11-27), whose `patch/waggle/` vendors **"sigp/waggle PR #2 at
3b031d0"** (dknopik's transport-only `alternate-design`), ported to libp2p 0.54. The reported run config
(`experiment.toml`): `signature_transport = "waggle"`, `waggle_bundled = true`, `waggle_push_selection = "fixed"`,
`waggle_push_peers = 4`, `waggle_gossip_peers = 6`, `waggle_gossip_interval_ms = 300`, `bundle_tick_ms = 20`,
`bundle_max_signatures = 50`, `bundle_request_delay_ms = 200`, `bundle_request_timeout_ms = 1000`, 2,400-byte signatures,
32,768 validators, 16 subnets, 13,613 hosts, 50/100 Mbit/s default links; 200,000-byte proofs as "64 authenticated Waggle
chunks". So the dissemination policy in those runs is leansim's own (EIP-8334-like bundling with fixed-4 push), not anything in
the Waggle spec.

## 4. Decision records

**D1. Replace gossipsub (with extensions) by a new protocol rather than extend it further.**
- Options: keep extending gossipsub (partial messages #685 merged 2026-02-26; topic streams #729 open; #737 open); new protocol
  Waggle; ethp2p's broadcast stack; SEACAST on whichever carrier.
- Why (authors): retrofitting chunking onto gossipsub's mesh/IHAVE/IWANT/heartbeat "proved increasingly complex"; message IDs as
  byte hashes don't fit Ethereum objects (16 aggregators -> 16 distinct messages for 2-3 distinct aggregates); scoring coupled to
  the network layer; legacy features (spec Motivation; Sukun call #6). Sukun: performance expected "equivalent to ... topic
  streams plus partial messages"; "the biggest reason is that ... we would have dropped a lot of code".
- Against / caution: Csaba (call #6): need one high-quality implementation tested widely before any switch; dual-stack transition
  "messy" with scoring. Mikel Cortes (calls #8, #11): unclear roadmap; resilience of gossipsub. Sukun himself in the
  partial-messages version of EIP-8334: a custom protocol would only gain "10-20%" tail latency over partial messages while being
  harder to deploy.
- Consequences: two stacks during transition; Waggle peers discovered via ENR (call #6 plan, not specified anywhere).
- Status: **proposed** (libp2p/specs #732 open, spec unchanged since 2026-08-06). Kamil (call #11): "we kind of agreed on that in
  Mumbai already. But then we had these PQ discussions ... you might need to reconsider".

**D2. No stable mesh (no GRAFT/PRUNE); publish to an application-chosen subset of connected peers.**
- Spec: "limited utility in maintaining a stable mesh ... provides the same robustness and coverage with significantly reduced
  implementation complexity" - no data or reference given. Sukun (call #6): "More contentious ... this is what EC-broadcast also
  does ... you need to ensure that you have a sufficient set of peers".
- Options: fixed mesh (gossipsub, SEACAST tier 3/4 "mesh of about 8"); random subset (sigp/waggle reference: shuffle, fanout 50);
  application-chosen (spec after 2026-08-06; #12671: all connections, push to 2 "with the fewest pending messages").
- Counter-arguments: Csaba (call #6): lose symmetric relations that make peer scoring tight, and lose ordering ("sequentiality",
  e.g. nonces in the mempool). kasey (chat): scoring "gets more dangerous as we move more objects off legacy". Csaba (#12671): tier 3
  "pushes and announces within a mesh of about 8 peers, where this PR uses every connection; how nodes form such a set over Waggle
  is open". SEACAST's Waggle binding adds its own GRAFT/PRUNE on top. The DOG/GossipSub liveness paper shows selective-forwarding
  optimisations can be gamed (not raised by anyone against Waggle).
- Status: in the draft; no measurement published by the Waggle authors. Sukun: "will definitely depend on simulations".

**D3. One stream per topic.**
- Why: avoid head-of-line blocking between objects of different priority (Sukun, call #6: block vs attestation); #12671
  Rationale: "payload chunks do not queue behind messages on gossipsub topics, nor delay them".
- Options: one stream for everything (gossipsub v1.x; Aarsh's "one stream, one topic to rule them all"); topic streams as a
  gossipsub extension (#729); separate control/data streams (ethp2p's broadcast separates control, session and chunk streams -
  Raul, call #5 chat; Sukun call #6: "two types ... data ... and ... control"; SEACAST binding's "urgent lane"); stream per message
  (Sukun: "also makes sense, and we can consider it").
- Basis: QUIC per-stream flow control and scheduling. What was cited: Sukun's chat link to **RFC 9218** (Extensible Prioritization
  Scheme for HTTP) and "stream.SetPriority(int)", and the statement that priorities were "in master in go-quic" (quic-go #5774,
  merged 2026-08-10, `SetPriority(urgency int8, incremental bool)`) and that the Rust QUIC ecosystem already had them. "there is no…
  Priority RFC for QUIC, so everyone ... settle[s] on the HTTP one". Default without priorities: round-robin.
- Caveats: priorities are send-side only; receiver cannot enforce or easily detect misbehaviour (kasey/Sukun, call #6). The spec
  says nothing about priorities. Aarsh (#12671): "Waggle will depend on libp2p streams and not QUIC streams, right ?" - dknopik:
  "waggle builds upon libp2p and does not care about the underlying transport"; over TCP+yamux there is no per-stream priority
  (Csaba call #5 chat: "Yamux implementation I remember does RR"). go-waggle's QUIC adapter uses no priority API (grep).
- Open sub-question: stream direction (one outbound stream per side - sukunrt; subscriber-opens/receiver-side - Nim, go-waggle).
- Status: in the draft.

**D4. Peer scoring left to the application.**
- Why: different applications need different scoring and cross-topic scoring; "should provide it as a library, not as a framework"
  (Sukun). #12671: "penalties follow the validity rules of this EIP"; [REJECT] = "SHOULD penalize".
- Against: kasey's concern above; Csaba (scoring weaker without mesh symmetry); EIP-8334 Waggle text falls back on "Peer scoring in
  waggle should be done as in gossipsub. Peers whose score falls below the score threshold MUST be disconnected" - i.e. it needs a
  scoring function Waggle does not provide.
- Status: in the draft; each binding defines its own.

**D5. Opaque metadata and pieces; fixed minimal wire format.**
- Why: application semantics (bitvectors for payload chunks, validator-index lists for attestations, SEACAST's whole message set);
  jxs (2026-11-25): protobuf for libp2p history and language availability; "minimal contract".
- Against: vladimir-ea: why define a message type at all? Tension: if fields are opaque Waggle cannot decide "which peers are
  missing which pieces" without an application callback - the reference implementation uses a `Shard::action_from_metadata`
  callback; dknopik's fork drops this and gives the app raw senders.
- Status: in the draft.

**D6. Where dissemination logic lives: in Waggle (engine) or in the application (binding).**
- Options: (a) Waggle implements the spec's three-step pattern with app callbacks (sigp/waggle master, nim-libp2p); (b) Waggle is a
  transport and the application schedules everything (dknopik `alternate-design` = sigp/waggle PR #2; go-waggle; used by Lighthouse,
  Prysm prototypes, leansim, SEACAST harness).
- Arguments: dknopik: "'on its own' is kind of impossible, as waggle will always need some kind of judgement from the application";
  caches "might be very inefficient" generically; jxs: "the protocol should guarantee that applications are able to in the limit
  flood the network"; "you can always increase the publish and the gossip factor on waggle" (call #11 chat). Csaba (#12671): wants
  Waggle as transport, not as protocol logic.
- Status: open; the spec text still describes (a); all Ethereum prototypes use (b).

**D7. EIP-8411: disseminate payload chunks over Waggle (PR #12671) instead of a gossipsub topic.**
- Options: base text (`execution_payload_chunks` gossipsub topic, forward-on-validate, verify against bids before the block);
  #12671 (Waggle, push 2 + announce + pull, verify only against block's bid); #12674 (same carrier, coded chunks, scheduling left to
  nodes); SEACAST tiers on Waggle (cskiraly's proposal); EIP-8142-style payload column subnets (just_kk, Discord 2026-09-02).
- Why (#12671 Rationale): payload as unit, smaller per-chunk overhead (index + proof only), no HoL with gossipsub topics,
  application scoring; push only to trackers avoids buffering unverifiable chunks.
- Cost stated in the EIP: "the delay until the announcement of a node reaches its peers"; removes pre-block verification against
  bids, so chunks cannot flow before the block is validated; the builder no longer signs the envelope (the bid signature covers
  it through `payload_chunks_root`).
- Counter-evidence: cskiraly's simulations (section 5): this PR's p99 985 ms vs SEACAST tier 4 556 ms (research code, 100 nodes,
  all-home); "54 % of the chunks become valid at a node after its 250 ms push phase"; "44 % of the chunks sent arrive as
  duplicates". cskiraly's four correctness points: commitment check counted after `payload_present`; self-build bid signature is the
  point at infinity; `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` must grow 196,932 -> 196,964; v2 response limit `MAX_PAYLOAD_SIZE + 36`.
- Status: **open PR**, not merged; EIP-8411 is CFI'd for Hegota (Kamil, call #11; not independently verified). "As agreed, Waggle
  fits EIP-8411 well as its low-level transport" (cskiraly) - the agreement covers Waggle as carrier, not #12671's rules.

**D8. EIP-8411 #12671 parameter choices** (PUSH_PEERS 2, PUSH_PHASE 250 ms, ANNOUNCE_INTERVAL 50 ms, MAX_REQUESTS_PER_PEER 1,
REQUEST_DELAY 100 ms, REQUEST_TIMEOUT 500 ms + 16 us/B, MAX_UNANSWERED_REQUESTS 1).
- Why: Rationale sections (per-peer push limit spreads chunks; after the phase "pushing them would send them twice"; serve limit
  bounds queued work). Lighthouse code comments: REQUEST_DELAY "In simulations, 100 ms made small payloads arrive as fast as
  `PUSH_PEERS` 10 did"; timeout per byte allows 0.5 Mbit/s; unanswered peers not penalized because slow honest uplinks also time
  out. No simulation results published by dknopik.
- Against: cskiraly's single-change sweeps: "None of the single changes we tried closes the gap ... An unlimited push phase, no
  request delay and no announcement batching each moved the p99 by at most 27 ms ... Two or four requests per peer, and a builder
  pushing at once, made it slower, by 30 to 291 ms." The builder's per-peer push limit is unspecified (a MAY).
- Status: proposed; #12674 would make them recommendations only.

**D9. EIP-8334: move from gossipsub partial messages to Waggle (2026-10-29).**
- Options: partial-messages extension (backward compatible within gossipsub, scoring unchanged, shared with EIP-8136 cells); Waggle
  (application controls push targets and timing); custom protocol (Sukun: ~20 % better tail latency, call #5).
- Why: Sukun (call #10): "the numbers would be even better on Waggle, because it gives you slightly more control to the application";
  EIP: "Waggle runs next to gossipsub, so this can roll out between forks in a backwards compatible way". Mechanism change: push to 8
  random peers per 20 ms tick and advertise to 2 random peers per 100 ms, instead of pushing to the gossipsub mesh and advertising on
  gossipsub's heartbeat gossip.
- Costs: nodes MUST run both protocols and bridge attestations; scoring must be re-created; editor review still blocks merge on a
  link. With PQ signatures (~2.4 KB) the 50 % saving from deduplicating 128-byte `AttestationData` shrinks (Kamil, call #11: "with
  large signatures, this doesn't really save much").
- Status: Draft in open PR #11905.

**D10. EIP-8334: identify attestations by validator index lists, not bitmaps.**
- Why: committee positions depend on the shuffle; validator index maps 1:1 to `SingleAttestation`; one metadata covers all
  attestation datas of a committee. Bitmaps more compact but suffer with late attestations and split votes; deferred to decoupled
  consensus. Prysm prototype adds `data_root` to the metadata (divergence).
- Status: Draft.

## 5. Numbers worth quoting

- **Waggle defaults in implementations** (not spec): sigp/waggle `publish_fanout` 50, `gossip_fanout` 50, queue 5000 msgs,
  64 KiB max protobuf, 100 cached objects/topic, lifetime 60 s (`src/config.rs` @4a42568). nim-libp2p: fanouts 50/50/50, lifetime
  5 min, 64 KiB, topic ID 1024 B, 128 streams, 16 streams/peer (docs/waggle.md). dknopik alternate-design: send/receive queue 100.
- **EIP-8411 constants**: 64 chunks, proof depth 6 (6 x 32 = 192 B per chunk), max chunk 163,840 B; #12671 Waggle message limit
  `max_compressed_len(max_chunk_length) + 1024` B; `ChunkMetadata` 24 B (my arithmetic).
- **cskiraly's first simulations on Waggle** (comment on #12671, 2026-11-19; "preliminary"; research harness in Prysm over go-libp2p
  simulated network with virtual clock, not public; 16 connections/node; SEACAST in a mesh of ~8, #12671 on all 16; 1 MiB
  payloads; all-home = 50/100 Mbit/s; mixed = 1/5 of nodes and builder at 1 Gbit/s). p99 and MiB received per node and payload:

| setting | SEACAST tier 4 | SEACAST tier 3 | tier 3 + card 7 | tier 3 + cards 7-11 | #12671 | #12671 + #12674 coded |
|---|---|---|---|---|---|---|
| research, 100 nodes, all-home, 10 seeds | 556 ms, 1.23 | 568-585 ms, 1.70-1.78 (3 seeds) | 592 ms, 1.77 (1 seed) | 578-600 ms, 1.24-1.28 (2 seeds) | 985 ms, 1.36 | 938 ms, 1.49 |
| research, 100 nodes, mixed, 10 seeds | 413 ms, 1.55 | 476-531 ms, 1.89-2.15 | 511 ms, 1.83 | 481-551 ms, 1.43-1.47 | 775 ms, 1.65 | 540 ms, 1.85 |
| research, 500 nodes, all-home, 1 seed | 635 ms, 1.31 | running | running | running | 1,088 ms, 1.28 | 999 ms, 1.39 |
| research, 500 nodes, mixed, 1 seed | 480 ms, 1.66 | running | running | running | 811 ms, 1.59 | 665 ms, 1.79 |
| toy, 500 nodes, all-home, 1 seed (copies of ~0.71 MiB) | 621 ms, 2.20 | | 584 ms, 2.61 | 611 ms, 2.67 | 803 ms, 2.16 | 779 ms, 2.29 |
| toy, 500 nodes, mixed, home nodes (copies) | 409 ms, 2.67 | | 482 ms, 2.89 | 489 ms, 3.52 | 590 ms, 2.68 | 506 ms, 3.15 |

  Plus: all-home, 54 % of chunks become valid after the 250 ms push phase, 47 % of chunks sent are request answers, 44 % arrive as
  duplicates (mixed: 26 %, 30 %, 54 %); tier 3 alone 35-41 % lower p99 than #12671 for 18-29 % more bytes. The toy used a builder
  per-peer push limit of 4. These are an opponent's preliminary numbers on his own re-implementation of #12671; dknopik has not
  published counter-numbers.
- **#12674 RS benchmark**: decode + regenerate parity + hash tree 1.8 ms (64+64 chunks ~11.6 KB, GF(2^8)), 8.6 ms (256+256, GF(2^16)),
  one AMD EPYC 9254 core; "at exactly 1 MiB it has 65 data and 65 parity chunks" (16 KiB chunks).
- **EIP-8334**: claims "up to 30% lower latency and around 50% bandwidth savings" (EIP abstract, both variants; no simulation
  cited). Call #5: bundle of 4 -> "almost 45% of savings"; bundles "up to 10 most of the times"; custom protocol "20% better tail
  latency". Call #10: 4 attestations 960 B -> 552 B; home peak ~40 Mbit/s vs 25 limit without 8334; Goldfish p99 ~1 s -> ~730 ms
  with 8334 (partial messages, 500 cloud nodes, 2,500 validators/subnet). My arithmetic: `SingleAttestation` 240 B; full
  50-attestation bundle 5,344 B (~107 B each); with 2,400-byte PQ signatures the per-attestation saving would be ~128 B of ~2.5 KB
  (~5 %).
- **Lighthouse prototype**: `MAX_PUSH_SHARE` 2, `MAX_UNKNOWN_PAYLOADS_PER_PEER` 4, `UNKNOWN_PAYLOAD_LOOKUP_DELAY` 1 s.
- **Prysm EIP-8334-Waggle defaults**: push 8 / 20 ms, metadata 2 / 100 ms, 2 request peers, 500 ms request timeout, advertise window
  3 s, tombstone 6 s, max 2 votes per validator, 100,000 concurrent validations.
- **leansim Waggle pipeline** (kamilsa, reports 2026-11-20; modelled proving): 13,613 hosts, 32,768 validators, 2,400 B signatures,
  bundled fixed-4 Waggle; every host received the global proof in 3/3 seeds; end-to-end p95 8.469-8.930 s after first signature
  send; ~575 GB QUIC stream writes per run. A model of one pipeline, "they do not ... compare against another transport".
- **DOG/GossipSub liveness** (call #7, arXiv 2611.03509): ~100 distributed adversary nodes separate ~40 % of nodes (geometric
  model); ~3 min to win the first-message-deliveries score with Ethereum defaults; 1 % identities for outbound-quota replacement;
  DOG: one physical node disables every forwarding route.

## 6. Open questions and live debates (as of 2026-11-27)

1. **Scope of Waggle**: transport only (dknopik's fork, cskiraly, SEACAST binding) vs protocol with built-in dissemination engine
   and cache (jxs's statements, sigp/waggle master, Nim). The spec text still contains the dissemination prose and the Object
   Cache section. vladimir-ea's "is that core protocol defined somewhere else?" is unanswered.
2. **Stream direction, framing, message sequence, error handling** - not in the spec; implementations agree on varint-length
   framing and subscriber-opens-to-receive (Nim, go-waggle), contrary to sukunrt's per-side-outbound proposal.
3. **Nashatyrev's single-piece question** - unanswered on the PR since 2026-08-26.
4. **Retries / late subscribers / liveness** - left to applications (dknopik, jxs); no guarantee of full dissemination.
5. **Separate EIP for Waggle?** Aarsh Shah (2026-11-19) wants one; cskiraly: scope and specification first, form secondary;
   Felix Lange plans to host the Waggle spec in a new "broadcast" category of the networking-specs repository (call #11).
6. **EIP-8411's dissemination rules**: #12671's push-phase/request rules vs SEACAST tier 3 + cards 7-11 (cskiraly) vs leaving
   scheduling to nodes (#12674). Erasure coding (#12674) and BAL-first ordering (#12535) pending; Hegota scope being reconsidered
   after PQ discussions (Kamil, call #11).
7. **No mesh**: does random/app-chosen forwarding keep scoring tight and resist eclipse/liveness attacks (Csaba, kasey, Mikel)? No
   adversarial simulation of Waggle bindings published.
8. **QUIC priorities**: send-side only; TCP/yamux fallback has none; receivers cannot detect a peer ignoring priorities.
9. **Transition**: dual-stack Waggle + gossipsub with bridging (EIP-8334 MUST) vs a fork switch-over (EIP-8411 #12671 requires a fork;
   Csaba prefers one well-tested implementation first). Bandwidth doubling if both meshes run at D=8 (Sukun).
10. **PQ era**: dc-networking lists "new vote broadcast ... e.g. on waggle" as an avenue for PQ Gasper/PQ-DC, "not clear if enough on
    its own"; bundling's saving shrinks with large signatures.

## 7. Terms

- **Waggle** - proposed libp2p pubsub protocol (`/waggle/1.0`) for objects reconstructed from pieces; one stream per topic; one data
  message `ObjectPieces`; no mesh, no scoring. Named after the honeybee waggle dance (my inference; no source states it).
- **Object / piece / piece metadata** - the application-defined thing being converged on (payload, slot's attestation set), its
  independently transferable parts, and the application's description of which parts a peer has and wants.
- **`TopicSubscription`** - protobuf message with `topicID`, sent once when opening a topic stream.
- **`ObjectPieces`** - protobuf message `{objectID, piecesMetadata?, pieces?}`; all fields opaque bytes.
- **Topic stream** - a dedicated libp2p stream per topic per peer (Waggle) or the gossipsub extension #729.
- **Publish fanout / gossip fanout / forward fanout** - implementation parameters (not spec constants): peers chosen for first
  publication, for metadata advertisement, and for forwarding to peers known to miss a piece.
- **Engine design vs transport design** - whether the Waggle library decides what to send (via app callbacks such as `Shard`) or
  just hands the app per-peer senders and a receiver.
- **Tracking (a payload)** - EIP-8411 #12671: a node tracks a payload from validating its block until the end of the next slot (+
  clock disparity); only tracking peers are pushed chunks.
- **`ChunkMetadata`** - #12671's `piecesMetadata`: `slot`, `have` bitvector, `request` bitvector (64 bits each).
- **Push phase** - #12671: 250 ms after a node's first valid chunk of a payload during which it pushes; afterwards only announces
  and serves.
- **Announce / request / serve** - #12671: send `ChunkMetadata` with changed `have`; ask announcers for chunks via `request`; answer
  requests (at most `MAX_REQUESTS_PER_PEER` at a time).
- **`PayloadChunk`** - EIP-8411 container (index, chunk bytes, 6-hash Merkle branch); base version also carried root, slot, block root.
- **`payload_chunks_root`** - Merkle root over SHA-256 of the 64 chunks, committed in the execution bid.
- **Progressive container / active fields** - SSZ container type whose fields can be deactivated while others keep their Merkle
  positions (used for removing `beacon_block_root`).
- **`AttestationBundle`** - EIP-8334 container: one committee, one `AttestationData`, lists of validator indices and signatures.
- **`CommitteeAttestationPartsMetadata`** - EIP-8334 metadata: committee index, `available` and `requests` validator-index lists.
- **Partial messages** - gossipsub extension (libp2p/specs #685, merged 2026-02-26) carrying parts plus `partsMetadata` per group.
- **SEACAST / cards / tiers** - Csaba Kiraly's broadcast protocol for EIP-8411, built from numbered mechanisms ("cards") grouped in
  tiers 1-4.
- **RFC 9218** - "Extensible Prioritization Scheme for HTTP" (urgency 0-7, incremental flag); the API QUIC libraries copy for stream
  priorities.
- **DOG** - Dynamic Optimal Graph, CometBFT's optional route-filtering mempool gossip.
- **SPREAD** - gossipsub extension for sender anonymity (libp2p/specs #726).
- **CFI** - "Considered for Inclusion" in a fork (Hegota here).
- **Decoupled consensus (DC), PQ-DC, Goldfish, FFG votes** - proposed consensus redesign separating head votes from finality votes;
  the context for EIP-8334.

## 8. Sources

**Specs and EIPs**
- libp2p/specs PR #732 "waggle: initial version", jxs, opened 2026-08-05, open; head 9328b68 -
  https://github.com/libp2p/specs/pull/732 - the spec; `raw/waggle/waggle-spec-9328b68.md`, `pr732-discussion.md` (all comments),
  `pr732-diff-c1-to-head.diff`, JSON dumps.
- ethereum/EIPs PR #12671, dknopik, 2026-11-17, open - https://github.com/ethereum/EIPs/pull/12671 - EIP-8411 over Waggle;
  `raw/waggle/eip-8411-pr12671-cb6bac6.md`, `eips-pr12671.diff`, `eips-pr12671-discussion.md`.
- EIP-8411 on master (41ba25c) - https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8411.md - base text;
  `raw/waggle/eip-8411-master-2026-11-27.md`.
- ethereum/EIPs PR #12674, cskiraly, draft, 2026-11-19 - coded chunks, scheduling left to nodes; `raw/waggle/eips-pr12674-*`,
  `eip-8411-pr12674-c87a264.md`.
- ethereum/EIPs PR #12535, nerolation, 2026-10-17 - BAL first in chunk stream; `raw/waggle/eips-pr12535-body.md`.
- ethereum/EIPs PR #11905 (EIP-8334), sukunrt, 2026-07-09, open - https://github.com/ethereum/EIPs/pull/11905;
  `raw/waggle/eip-8334-waggle-f7f0cfb.md`, `eip-8334-partialmsgs-09b25ff.md`, `eip-8334-first-5e81863.patch`.
- libp2p/specs #726 SPREAD (merged 2026-10-09), #729 topic streams (open), #685 partial messages (merged 2026-02-26), #737 (open).
- RFC 9218 - https://datatracker.ietf.org/doc/rfc9218/ - cited by Sukun for stream priorities.

**Repositories**
- https://github.com/sigp/waggle (master 4a42568, 2026-08-06; PR #2 alternate design) - reference Rust implementation.
- https://github.com/dknopik/waggle/tree/alternate-design (f437548, 2026-11-16) - transport-only Rust Waggle.
- https://github.com/dknopik/lighthouse/tree/waggle-eip-8411 (5f71a08, 2026-11-12) and sigp/lighthouse draft PR #10604 - EIP-8411 prototype.
- https://github.com/sukunrt/go-waggle (7c26a9d, 2026-10-28) - Go implementation; `raw/waggle/go-waggle-waggle.md` (spec copy).
- https://github.com/sukunrt/prysm/tree/eip-8334-waggle (3a20cd9, 2026-10-29) and `eip-8334-bundled-attestations` - EIP-8334 prototypes.
- https://github.com/iftech/nim-libp2p (Waggle merged 2026-11-05) - Nim implementation; `raw/waggle/nim-libp2p-docs-waggle.md`.
- https://github.com/dknopik/waggleshop - Devcon VIII workshop; `raw/waggle/waggleshop-README.md`.
- https://github.com/kamilsa/leansim (`feature/seacast-proofs`), fork https://github.com/flcl42/leansim - signature-aggregation
  simulator with vendored Waggle.
- https://github.com/cskiraly/seacast-spec `seacast-bindings.md` - SEACAST's Waggle binding; `raw/waggle/seacast-spec-bindings.md`.
- https://github.com/ethereum/dc-networking (@5254f1a) - `posts/pq-gasper-avenues.md`, `meetings/2026-08-25.md`,
  `personal/yann/2026-11-17-pq-overview.html`; copies in `raw/waggle/dc-networking/`.
- https://github.com/ethereum/forkcast `public/artifacts/p2p/` - call transcripts and chats.
- quic-go PR #5774 (2026-08-10) - RFC 9218-style stream priorities.

**Forum posts**
- ethereum-magicians t/29008 (EIP-8334; one post) - `raw/waggle/magicians-29008-eip8334.md`.
- ethereum-magicians t/29613 (EIP-8411; two posts) - `raw/waggle/magicians-29613-eip8411.md`.
- ethresear.ch t/26167 SEACAST (Csaba Kiraly) - `raw/ethp2p/external/er_26167_seacast.md` §3, §5.
- ethresear.ch t/26025 EIP-8411 segmented diffusion (cskiraly, 2026-09-17) - `raw/ethp2p/external/er_26025_eip8411-segmented-diffusion.md`.

**Papers**
- arXiv 2611.03509, Li, Paramonov, Vonlanthen, "Attacking P2P Networks: Liveness Attacks on the GossipSub and DOG Gossip
  Protocols", 2026-11-02 - `raw/waggle/arxiv-2611.03509-dog-gossipsub-abstract.md`.

**Talks and notes**
- Sukun's HackMD for call #6 - https://hackmd.io/@sukunrt/rkaAZAeUfx - `raw/waggle/hackmd-sukunrt-waggle-call6.md`.

**Call notes** (forkcast transcripts, `raw/waggle/calls/`)
- P2P #5 2026-07-29 (pm #2175); #6 2026-08-12 (pm #2189, https://youtu.be/-428cUZ3Mfo); #7 2026-08-26 (pm #2203,
  https://youtu.be/-pRrQdzmqzM, Magicians t/29518); #8 2026-09-09 (pm #2214); #9 2026-10-07 (no Waggle content); #10 2026-10-21
  (pm #2274); #11 2026-11-18 (pm #2302, Magicians t/30433).
- Machine summary of call #6: `raw/discord-el-networking/magicians-p2p-call-6-29404.md` (see Not verified).

**Discord**
- `sources/discord/archive/uncategorized/2026.md`, 2026-09-02 (just_kk mentions "waggle style streams" as one carrier option for
  payload chunks; archive ends 2026-10-09, otherwise no Waggle mentions).

## 9. Not verified

- "We kind of agreed on that in Mumbai" (Kamil, call #11) and cskiraly's "As agreed" (#12671): no written record of the Mumbai
  (presumably Devcon VIII) agreement found; its date and exact content are unknown.
- EIP-8411 being "CFI" for Hegota: stated by Kamil (call #11); not checked against an ACD decision record here.
- Which code SEACAST's post means by Waggle's "prototype": not stated; probably sigp/waggle or go-waggle.
- DOG description (CometBFT ADR-119, `HaveTx`, spanning tree) rests on search-result snippets of the ADR and a blog; the ADR was not
  read in full.
- EIP-8334's "up to 30% lower latency and around 50% bandwidth savings": no simulation is cited in the EIP; call #5 and #10 numbers
  are from Sukun's own slides (not published as a document I could find).
- vladimir-ea's affiliation (possibly the "vlad" of Gattaca/Silver on call #11) - not verified.
- **Conflict**: the machine summary of call #6 (`magicians-p2p-call-6-29404.md`) says Csaba "explained the trade-offs between fixed
  mesh and random forwarding schemes in QUIC, noting that random forwarding could impact SPS coding and scrolling performance". The
  transcript shows Csaba's two points were weaker **peer scoring** (no symmetric relations) and loss of **ordering**
  ("sequentiality", mempool nonces); nothing about QUIC. Use the transcript.
- **Conflict**: Sukun's chat gave the priority API as `stream.SetPriority(int)`; quic-go's actual API is
  `SetPriority(urgency int8, incremental bool)`.
- **Conflict**: jxs answered dknopik's "subset of subscribed peers" suggestion with "agree and updated", but the spec text still says
  "connected peers".
- **Conflict**: SEACAST post line 1 in the local copy shows "2026-11-02" for post #1 although the post is commonly dated 21 Oct 2026
  (not in scope here; check in the SEACAST notes).

## 10. Verification of outside claims

Claims from `sources/_work/peer_claims.md` (analyst, 2026-11-25/26).

| Id | Verdict | What the source says | Source |
|---|---|---|---|
| W1 | CONFIRMED | "Authors: [@dknopik](@dknopik), [@jxs](@jxs), [@sukunrt](@sukunrt)"; table "1A \| Working Draft \| Active \| r1, YYYY-MM-DD" (date never filled). PR state open on 2026-11-27; opened by jxs. | `raw/waggle/waggle-spec-9328b68.md` header; `pr732.json` |
| W2 | CONFIRMED | "the dissemination of incrementally reconstructed objects"; "integrating chunk dissemination with Gossipsub's mesh dynamics, including IHAVE/IWANT exchanges, heartbeat-driven maintenance, and message validation, proved increasingly complex ... requiring protocol logic to work against the architecture"; "This approach is necessarily incompatible with Gossipsub's message-centric model". | spec, Motivations and Prior Work |
| W3 | CONFIRMED | "`/waggle/1.0` as the protocol string"; "a peer opens a new dedicated outbound stream ... Each topic is carried on its own dedicated stream"; "To unsubscribe from a topic, a peer closes the corresponding stream". (Stream direction and framing unspecified.) | spec, Overview, Topic Membership |
| W4 | CONFIRMED (minor omission) | `message TopicSubscription { required bytes topicID = 1; }` and `message ObjectPieces { required bytes objectID = 2; optional bytes piecesMetadata = 3; optional bytes pieces = 4; }` - `pieces` is also optional. | spec, Wire Format |
| W5 | PARTLY | Opaque: "Topic identifiers, object identifiers, and piece metadata are opaque protocol fields" (spec). The quote "neither validates nor forwards messages itself" is #12671's wording ("Waggle leaves the meaning of these fields to the application, and neither validates nor forwards messages itself") - but the Waggle spec itself describes forwarding ("Upon receiving a previously unknown piece, a peer ... begins propagating the piece through its own connected peers"), and jxs (2026-11-25) says Waggle uses `piecesMetadata` "to determine which peers are missing which pieces for targeted forwarding". Scoring: "This protocol does not define a peer scoring system" - confirmed. | spec §Publishing, §Opaque, §Peer scoring; #12671 §Waggle; PR #732 comment 4696140534 |
| W6 | PARTLY | The spec **does** contain a dissemination policy, but only as description: (1) "To publish a piece, a node selects a subset of its connected peers and transmits it to them"; (2) the receiver "uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers" and "advertises its updated metadata to peers that maintain a view of its state"; (3) "a peer also selects a subset of connected peers for which it has no current metadata view and advertises its current object metadata to them". Normative content of the section: only "Each published piece ... MUST be disseminated through the corresponding topic stream" and "The number of peers selected for initial publication, piece forwarding, and metadata dissemination SHOULD be configurable". No counts, timings, request mechanism, timeouts, retries or stopping rule - those are in the bindings (#12671 Dissemination; EIP-8334 Protocol). The authors say the routing decisions are "application defined" (dknopik, 2026-11-11). The reference implementation sigp/waggle does implement the 3-step pattern (publish_fanout/gossip_fanout 50) with app callbacks; dknopik's alternate-design and go-waggle implement none. So "performance belongs to the binding" is right for the Ethereum prototypes, but Waggle's transport properties (per-topic streams, queues, framing) also matter, and the spec's own prose is a (weak) policy. | spec §Publishing and dissemination; `raw/waggle/pr732-discussion.md` #4535002494; sigp/waggle `src/behaviour.rs` |
| E1 | CONFIRMED | Preamble: "author: Kamil Salakhiev (@kamilsa), Csaba Kiraly (@cskiraly), Potuz (@potuz), Raúl Kripalani (@raulk), Satyajit Das (@satushh)"; "status: Draft"; "created: 2026-09-05"; discussions-to https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613. | `raw/waggle/eip-8411-master-2026-11-27.md` lines 1-12 |
| E2 | CONFIRMED | "This EIP replaces that topic with `execution_payload_chunks`, which carries the payload envelope split into `TOTAL_EXECUTION_PAYLOAD_CHUNKS` chunks. The builder commits to the chunk set with a Merkle root carried in the execution bid"; `TOTAL_EXECUTION_PAYLOAD_CHUNKS` = `64`; chunks verified by `verify_payload_chunk_inclusion_proof`, each a separate `PayloadChunk` gossip message. | base EIP Abstract, Parameters, Networking |
| E3 | CONFIRMED | "[EIP-7732] propagates the execution payload as a single message on the `execution_payload` gossipsub topic. This EIP replaces it with a Waggle topic of the same name." (Note: relative to the base EIP-8411 text, it also drops `execution_payload_chunks`.) | `raw/waggle/eip-8411-pr12671-cb6bac6.md` line 16, §Networking |
| E4 | CONFIRMED | `class ChunkMetadata(): slot: Slot; have: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]; request: Bitvector[TOTAL_EXECUTION_PAYLOAD_CHUNKS]`. | #12671 §Messages |
| E5 | CONFIRMED (all numbers; wording nuances) | Table "Recommended value": `PUSH_PEERS` `2`; `PUSH_PHASE` `250` milliseconds; `ANNOUNCE_INTERVAL` `50` milliseconds; `MAX_REQUESTS_PER_PEER` `1`; `REQUEST_DELAY` `100` milliseconds; `REQUEST_TIMEOUT` `500` milliseconds; `REQUEST_TIMEOUT_PER_BYTE` `16` microseconds; `MAX_UNANSWERED_REQUESTS` `1`. "`PUSH_PHASE` does not apply to the builder." Nuances: values are recommendations, "not part of consensus" (but SHOULD NOT lower `PUSH_PEERS` nor change `MAX_REQUESTS_PER_PEER`); the first/last announcements are "SHOULD NOT hold back" (not "never"), and "last" means the announcement of the node's last chunk; the push phase starts when the first chunk "became valid"; `REQUEST_DELAY` counts from when the node starts tracking the payload. Lighthouse prototype uses identical values. | #12671 §Dissemination table and rules; `_clones/lh-waggle/payload.rs` 26-103 |
| E6 | CONFIRMED | Push: "to `PUSH_PEERS` peers that are known to track the payload and not known to hold the chunk, preferring those with the fewest pending messages". Serve: "MUST send requested chunks it holds right away, unless it pushed them to the requester before". "MAY stop requesting from a peer that left `MAX_UNANSWERED_REQUESTS` requests unanswered, until the peer sends it chunks it lacked" (verbatim). | #12671 §Dissemination |
| E7 | CONFIRMED | "There is no gossipsub validation on Waggle topics. Instead, a node checks each message it receives as follows. _[IGNORE]_ means the node drops the message. _[REJECT]_ means the node drops the message and SHOULD penalize the sender." Three general, three chunk and three metadata rules. | #12671 §Validation |
| B1 | CONFIRMED | Preamble: "author: Sukun Tarachandani (@sukunrt), Raul Kripalani (@raulk)"; "status: Draft"; "created: 2026-07-06"; discussions-to .../29008. Branch `eip-8334-waggle` at f7f0cfb exists; f7f0cfb is also the head of ethereum/EIPs PR #11905 (open), i.e. the Waggle text is the version under review. | `raw/waggle/eip-8334-waggle-f7f0cfb.md`; GitHub API |
| B2 | CONFIRMED | Configuration parameters ("RECOMMENDED. Nodes MAY use other values"): `ATTESTATION_BUNDLE_TICK_INTERVAL` 20 ms; `ATTESTATION_PUSH_FACTOR` 8 ("Number of peers that get each new attestation"); `ATTESTATION_METADATA_ADVERTISE_FACTOR` 2 ("Number of random peers that get metadata in each advertise interval"); `ATTESTATION_METADATA_ADVERTISE_INTERVAL` 100 ms. Rule 1: "Every `ATTESTATION_BUNDLE_TICK_INTERVAL`, the node pushes its new attestations to `ATTESTATION_PUSH_FACTOR` random peers"; rule 3: "requests the attestations it lacks via the `requests` field". Not in the EIP: request timeout/retries (Prysm prototype: 500 ms, 2 request peers). Prysm defaults identical (8, 20 ms, 2, 100 ms). | EIP-8334 f7f0cfb §Configuration parameters, §Protocol; sukunrt/prysm `beacon-chain/p2p/waggle_topic.go` |
| C2 | PARTLY | Core similarity confirmed by cskiraly's own mapping on #12671: card 7 "a bitmap of holdings per payload" = "the same, as `have`"; card 3 "announce instead of push" = "the same: push to `PUSH_PEERS` peers, announce to the rest"; card 11 "a push budget of 2" = "the same value"; erasure code (card 6) "not here". Rarest first (card 9) is SEACAST's, absent from #12671. Uplink-sized window: SEACAST post §3 "under a window sized to the sender's uplink". But the list of differences is incomplete: SEACAST pushes/announces within a mesh of ~8, #12671 on all connections; push target rule differs (peers furthest behind vs fewest pending messages); push phase vs shrinking push budget (card 4); one ask per chunk across peers and a last resort (card 5); cancelling queued chunks (card 8); decode claim (card 10); batch publishing (card 2). | `raw/waggle/eips-pr12671-discussion.md` (cskiraly 2026-11-19 table); `raw/ethp2p/external/er_26167_seacast.md` line 82 |


## 11. Corrections (2026-11-27, technical review of Chapter 34)

- 2026-11-27: **CFI status verified in a transcript.** forkcast `public/artifacts/acdc/2026-10-29_190/transcript_corrected.vtt`
  records the chair (stokes): "let's go ahead and, CFI8334" (00:55:19) and "let's go ahead and CFI8411" (~01:32). So both
  decisions rest on the transcript, not only on the machine summary (supersedes §9's "not checked against an ACD decision
  record"). On the same call Sukun said "currently the EIP uses partial messages. I have modified the EIP to also work over
  Waggle" and "I would like to propose it to be included with Waggle" (00:46:00). EIP-8081 on master (2026-11-27) lists
  **neither** EIP-8334 **nor** EIP-8411.
- 2026-11-27: **PR #12671 is a draft PR** (`isDraft: true`, GitHub API), not only "open".
- 2026-11-27: §3.8 "wants to co-own the Go implementation" (Prysm) overstates the transcript: Aarsh said "we are very
  interested in working closely on the Go implementation" (call #6, 00:05:59); "co-implement" is the machine tldr's word.
- 2026-11-27: **552 vs 560 B.** The `AttestationBundle` container is identical in all three EIP-8334 versions; its SSZ size
  for 4 votes is 8 + 128 + 2x4 + 4x8 + 4x96 = 560 B. Sukun's "552 bytes" (call #10) equals that count without the two
  4-byte list offsets; the source does not say how it was computed.
- 2026-11-27: Ramos's "when is a remote peer considered to have a piece" was answered by dknopik ("all of this is
  application defined", #4535002494); jxs's "this should be application specific" (#4541896040) answered the
  failed-transmission part of the same comment.
- 2026-11-27: `posts/pq-gasper-avenues.md` in dc-networking is **undated**; 2026-11-24 is only the commit that added it. The
  Waggle avenue already appears in `personal/yann/2026-11-17-pq-overview.html` ("Keep for PQ-DC: New vote broadcast (waggle)").
- 2026-11-27: the call #6 transcript has "head offline blocked", not "head of line blocked" (Sukun, 00:28:47); forkcast's
  "corrected" transcripts are not hand-corrected in any way the sources show.
- 2026-11-27: per-chunk overhead: #12671's per-chunk saving is 79 B in `PayloadChunk`, but each Waggle message adds the
  32-byte object ID, so 47 B net per chunk (plus the 50-byte gossipsub topic string not repeated).

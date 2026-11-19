# ethp2p: the Ethereum-specific p2p stack (QUIC transport + erasure-coded broadcast)

## 1. Scope

What ethp2p is (repository `ethp2p/ethp2p`, Go, lead author Raúl Kripalani, EF P2P team), why its authors think libp2p + gossipsub is the wrong tool for Ethereum, and how each layer works as of the code and specs on 2026-11-18: transport, identity, control protocol, streams, the erasure-coded broadcast framework, the Reed-Solomon and RLNC strategies, the simulator and its results, the Zig/Rust ports, the lean-client experiments, and the relation to the post-quantum roadmap. Research date: 2026-11-18. Main-branch commit read: `63111f76` (2026-10-19). Unmerged branches `raulk/site` and `raulk/single-protocol` (both 2026-10-21) were also read because they carry the newest spec tree.

Raw copies: `sources/raw/ethp2p/main-specs/` (README, 001-004, sim README), `sources/raw/ethp2p/site-branch-specs/` (the 2026-10-21 spec tree), `sources/raw/ethp2p/branch-drafts/` (attestation drafts, execution-payload integration drafts), `sources/raw/ethp2p/other-impls/`, `sources/raw/ethp2p/lean/`, `sources/raw/ethp2p/external/` (forum posts, call notes, Discord extracts collected separately; see `sources/notes/_ethp2p_external.md`).

---

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2025-08-01 | GitHub org `ethp2p` created with forks of prysm, go-libp2p, go-libp2p-pubsub and the measurement tool `afferent` (instrumented Prysm). Later org repos: `dasmon`, `eth-slot-analysis`, `notebooks` (P2P observatory), `attsim`, `netviz`, `xray` (per-slot bandwidth profiler, xray.ethp2p.dev), `wireshark-dissectors`. | `gh api orgs/ethp2p/repos` |
| 2025-10-04 | Lean Week Cambridge, session pq1-15 "P2P Performance" (Kripalani): L1 inefficiencies "duplicates, 190B attestations with 25% topic overhead, pulsatile broadcasts"; path "MinP2P (libp2p-compatible simplification) to EP2P (Ethereum-specific)"; suggestion "Erasure-coded broadcast (128KB) ... minimal stack for Devnet-1 (QUIC/streams/custom)". Day-1 debrief: "Devnet-1 (networking/PQ sigs, erasure-coded broadcast)", "adopt minp2p (QUIC/TLS primary); object-specific broadcasts". (AI-generated summaries of the talks.) | `sources/raw/ethp2p/lean/leanEthereum-pm_lean-week-cambridge_pq1-15.md`, `..._pq1-16.md`; video https://youtu.be/5wBbofSUEfg |
| 2026-02-05 | Earliest dated RLNC-vs-gossipsub Shadow experiment referenced in the repo's analysis notebook (`exp-20260205-...-algorithm-comparison`). | `sim/analysis/broadcast-analysis.ipynb` |
| 2026-03-29 | Public repo created; commit `47d79911` "ethp2p is born." (co-authored by sukun / sukunrt). Ships specs 001-004, RS strategy, broadcast engine, simulator; RLNC only as a spec plus a README about IP. | commit history |
| 2026-03-31 | License set to LGPLv3. `blockblaz/zig-ethp2p` created the same day. | commit `125bdaa3`; zig-ethp2p repo |
| 2026-04-01 | PR #1: simulator gossipsub parameters aligned with Prysm (D=8, Dlo=6, Dhi=12, Dlazy=6, heartbeat 700 ms). PR #3 (MarcoPolo) proposes CC0 for specs, still open. | PR #1, #3 |
| 2026-04-03 / 04-07 | PR #5 (sukunrt, draft, open): committee attestation broadcast over gossipsub partial messages. Issue #7: specify the Leopard RS algorithm used by klauspost/reedsolomon. | PR #5, issue #7 |
| 2026-04-30 | `lambdaclass/ethp2p-rs` created; clean-room Rust port from the specs. | ethp2p-rs `port-decisions.md` |
| 2026-06-03 → 07-06 | consensus-specs PR #5330 "Mandate QUIC as primary transport" (wemeetagain) opened, merged 2026-07-06: libp2p QUIC mandatory and primary, TCP downgraded to SHOULD fallback, mplex MUST → MAY. ethp2p issue #19 cites it as the trigger for the "minp2p" work. | https://github.com/ethereum/consensus-specs/pull/5330 |
| 2026-06-24 | ethp2p-rs adds a draft plan to integrate into the lean client `ethlambda` (feature-flagged parallel path). | `sources/raw/ethp2p/other-impls/ethp2p-rs_ethlambda-integration-plan.md` |
| 2026-07-14 | zig-ethp2p v0.1.0 ("BroadcastNode Host"). | zig-ethp2p commits |
| ~2026-07-17/21 | zeam (Zig lean client) has an optional `-Dethp2p=true` RS-broadcast adapter, present in the devnet5 release snapshot v0.5.12 (2026-07-21). | `blockblaz/zeam` `pkgs/network/src/ethp2p_broadcast.zig` |
| 2026-07-23 | devp2p PR #276 (fjl), file `quic.md` titled "ethp2p QUIC transport", for the execution layer (open). | https://github.com/ethereum/devp2p/pull/276 |
| 2026-08-12 | Issue #12 "Plan for week 33": publish "netspecs" (unified EL+CL networking specs), QUIC connection sharing with libp2p, prototype builder-signed chunks ("the simple and protocol-aligned option for execution payloads post-Glamsterdam"), then a Prysm canary for execution payloads with PandaOps. | issue #12 |
| 2026-08-13 → 08-18 | PRs #13-#16: peer identity moved into transport; libp2p-equivalent QUIC/TLS handshake; versioned ALPN `ethp2p_0`; secp256k1 keys. | PRs |
| 2026-08-19 | Issue #19 "wire- and API-level libp2p compatibility (QUIC only)" = the "minp2p" plan. Issue #20 "Happy Eyeballs" (08-28). | issues |
| 2026-10-05 → 10-19 | PRs #21-#29: go-libp2p v0.50 fork + quic-go v0.62 + Go 1.27; `identity`, `wire`, `enr` packages; `transport` (shared QUIC endpoint); `control` (HELLO/GOAWAY); PR #27 lands the stack on the shared transport and deletes `legacy/`, `compat/`, `protocol/`; Shadow smoke test in CI. | PRs |
| 2026-10-21 | Unmerged branches: `raulk/single-protocol` ("feat!: consolidate broadcast into a single protocol") and `raulk/site` (new spec tree `specs/00-foundations` … `09-roadmap`, with `status: implemented/proposed/idea` front matter, and a site renderer). | branches |

External events (forum posts, calls, Discord) are added in section 2b below.

---

## 3. How it works

### 3.1 Motivation: what the authors say is wrong with libp2p + gossipsub

From the repo (primary):

- **Store-and-forward.** "Store-and-forward broadcast (e.g. gossipsub) scales poorly in this regime. Each node must receive and validate the full payload before forwarding it, which increases latency with message size, underuses available network capacity, wastes bandwidth due to the amplification factor necessary to retain security, and requires bookkeeping to contain that amplification." (`specs/002-ec-broadcast.md` §0). Worked example in the integration draft: "Say the payload is 200 KiB and you sit 4 hops away from the original sender. You wait for 3 intermediate nodes to fully receive, validate, and forward the message before your first byte arrives. When the message arrives, you have probably received more copies than you need." (`branch-drafts/005-integration-v2.md` §1).
- **Duplicates cannot be cancelled.** "A node sends D replicas to its peers. Control messages such as IHAVE and IDONTWANT curtail duplicates. These mechanisms only help when the control message reaches a peer before that peer's queued push fires... Once a network write has started, gossipsub today has no cancellation semantics. Adding them would be a breaking change. **Point: the information dispersal efficiency and throughput of gossipsub are low.**" (same, §2). Pull (IHAVE/IWANT) "costs 1.5 RTT, so Ethereum treats it as a fault-recovery path".
- **One-size-fits-all.** "Gossipsub, by contrast, treats every message identically: content-addressed dedup, IHAVE/IWANT chatter, shared streams across topics. This is a reasonable default for unknown workloads. But Ethereum objects tend to be bursty, time-sensitive, within specific size ranges, and often predictable (e.g. nodes know which attestations to expect in each committee)." (`001` Broadcast).
- **Topic-name overhead.** Subnet topic names "represent 27% of the actual attestation data" (`001`); the Cambridge talk summary says "190B attestations with 25% topic overhead".
- **IHAVE/IWANT overhead for attestations.** "IHAVE and IWANT are shared with 25% of our connected peers. At 20 bytes per message ... In some measurements the receive bandwidth for IHAVE and IWANT is almost as much as the bandwidth used to transmit the actual messages themselves." (`branch-drafts/draft-committee-attestation.md`, sukunrt).
- **Slot leakage.** Explicit session disposal "prevents network activity for objects relevant in one slot from leaking into the next slot (a known problem with gossipsub today)" (`002` §2). The `xray` tool measures exactly this ("spill-over traffic analysis, e.g. objects from slot N-1 that continue propagating in slot N").
- **Per-stream negotiation.** multistream-select costs "one round trip per stream ... compounds at thousands of streams per slot" (`001` hidden comment; `site-branch-specs/01-transport_02-streams.md` Rationale).
- **libp2p's modularity is overhead.** Issue #19: go-libp2p "machinery that exists ... to support the modular design" is traded for "a simple and minimal-surface networking stack that (a) restores control to the application, (b) reduces the attack surface (removing 3rd party dependencies we don't need), (c) eliminates painpoints and failure modes, (d) kills indirection". "Prysm has implemented parallel constructs for peer management, limit enforcement, etc. ... In large part, control already lies within the application."
- **EL and CL compete for one pipe.** "The EL and CL share the bandwidth envelope defined in EIP-7870, yet today they do not coordinate... Neither knows what the other is doing, and neither yields." (`001` Control).
- **Privacy.** "Attestations are the strongest deanonymization vector in Ethereum: recurring, deterministic, correlatable. A passive observer monitoring outbound attestation timing over a few epochs can link IP addresses to validator identities." (`001` Privacy).
- **Hardware constraint.** The whole design is "constrained by EIP-7870 (Hardware and Bandwidth Recommendations)" (`001`).

Measured numbers the authors cite are mostly simulation results (section 5). External measurements that motivated the work (gossipsub duplicate rates, block arrival times, potuz's RLNC post, gossipsub v2 proposals) are summarised in section 3.17 from the helper file.

### 3.2 Architecture and status

`001-ethp2p.md` defines five layers, each with "a single responsibility, clear interfaces, and the ability to degrade independently. The layers share context (slot timing, duties, peer quality) to enable cross-layer optimization; isolation is for failure containment, not information hiding. There is no plug'n'play modularity."

| Layer | Contents (as designed) | Status in README | Status in code, 2026-11-18 |
|---|---|---|---|
| Transport | QUIC (RFC 9000) primary, TLS 1.3 + ECH, BBRv3 / Prague-L4S, stream priorities, multipath QUIC (RFC 9443), MASQUE, datagrams (RFC 9221), TCP/QMux fallback | Designing | QUIC v1 + TLS 1.3 (libp2p certificate) implemented; shared with libp2p; no ECH, no 0-RTT, no priorities, no CC selection, no multipath, no TCP fallback, datagrams negotiated but unused |
| Peering | discv5 full network view, duty-aware peer tables (selfish/altruistic segments), RTT scoring, supernodes, connection warming, 0-RTT resumption | Designing | Not implemented; the stack "decides nothing about whom to dial" (`doc.go`). Spec stub `02-peering` status `idea` |
| Broadcast | EC broadcast engine, pluggable strategies, per-object protocols | Implemented | Framework + RS implemented; RLNC private, benchmark-only; per-object protocols not implemented |
| Privacy | 2-hop mixnet over MASQUE/OHTTP, RLN, Privacy Pass, PoV, decoy traffic | Research | Nothing; stub status `idea` |
| Control | slot-phase traffic shaping, duty scheduler, EL/CL conductor, circuit breakers | Designing | Nothing of the "control plane" exists. Note: the implemented "control protocol" (HELLO/GOAWAY) is a different thing — it is connection control, not the control plane |

The 2026-10-21 spec tree's own overview reduces the implemented stack to: UDP socket shared with libp2p → QUIC and TLS → streams (headers, frames) → control protocol (HELLO, GOAWAY) → broadcast (`site-branch-specs/00-foundations_01-overview.md`). Its principles: "QUIC-native", "No per-stream negotiation", "Object-specific broadcast", "Explicit outcomes", "Failure stays contained".

Planned per-object protocols (all from the hidden "MISSING from design doc" comments in `001`, i.e. design intent, not spec):
- Blocks: "EC push with rateless extension, sqrt(n) first-hop fanout, attestation-rate feedback loop, deadline-aware".
- Attestations: "MTU-aware batching, QUIC datagrams, mixnet routing, 300ms target"; bitmaps per committee instead of message IDs; ordinal subnet IDs; source-level batching.
- Blobs (PeerDAS): "column-based distribution, cell-level deltas, 10x bandwidth reduction target".
- Aggregates: "direct push to ~20 high-quality global peers". PTC votes: committee-scoped push. FOCIL inclusion lists: two-phase (IL committee, then global after quorum).
- Rateless codes (e.g. R10) with "attestation rate" as an implicit ACK: "if attestations arrive quickly after a block, propagation succeeded and the encoder can stop; if attestations lag, the encoder increases output."
- Latency tiers: inner 0-60 ms, mid 60-120 ms, outer 120 ms+; "inner-tier peers receive chunks first". (Implemented in zig-ethp2p as "RTT tier order for RS pollChunks", commit `0a27421`; not in the Go code.)
- Control plane slot phases for 12 s slots: 0-2 s block, 2-4 s attestation, 4-8 s aggregation, 8-12 s idle/prep; "6s slots compress proportionally".
- Peering: "Storing ENR records of 10k peers only costs 7-9MiB, so a full network view is viable"; supernodes "top ~10% by composite score"; pool tiers (validator-proven, high-quality full nodes, light/transient) and warmth states hot/warm/cold; `prepare_for_slot()` lookahead 1-2 slots.
- Privacy: 2-hop mixnet "<100ms total, ~50ms per hop; timing jitter 10-50ms per hop", relays selected by VRF from beacon randomness, rotating per epoch; decoys "default 10% of real traffic".

### 3.3 Transport (implemented, `transport/`, spec `01-transport/*`)

**Library.** quic-go v0.62.0 (Go), via a fork of go-libp2p v0.50 (`replace` to commit `3a7331e5` of branch `quic-conn-interface`, "support abstract QUIC connections") so that both stacks can share one QUIC connection (`go.mod`, PR #22). Go 1.27. Not used: ECH, BBRv3, multipath (all in the design only).

**One socket, one connection, two "views".** `transport.NewEndpoint` wraps one UDP packet connection and serves a libp2p view (lent to the libp2p host through `quicreuse.ConnManager.LendTransport`) and an ethp2p view. The negotiated ALPN decides the connection form (`01-transport_04-libp2p-compat.md`):

| ALPN | Form |
|---|---|
| `ethp2p_0` | one ethp2p view + one libp2p view on the same QUIC connection |
| `libp2p` | legacy libp2p connection, no ethp2p view |
| anything else | listener closes with application code 1 |

The dialer offers `ethp2p_0` then `libp2p`; TLS ALPN is server-preference, and stock go-libp2p never offers `ethp2p_0`, so a stock libp2p peer always lands on `libp2p` (PR #15). An ethp2p dial that negotiates `libp2p` returns `ErrDialLegacyPeer` and the connection is handed to libp2p.

**Telling streams apart.** Every libp2p stream begins with multistream-select, whose first message is `prefixed("/multistream/1.0.0\n")`, so its first byte is `0x13` (19). ethp2p therefore reserves protocol id 19, and on an `ethp2p_0` connection an incoming bidirectional stream whose first byte is `0x13` goes to libp2p with that byte unread; anything else is ethp2p. libp2p never opens unidirectional streams, so every unidirectional stream is ethp2p. The first byte must arrive within `CLASSIFY_TIMEOUT` = 5 s, with at most `MAX_STREAMS_PENDING_CLASSIFY` = 4 classifications in flight per direction per connection. A view closes independently; the QUIC connection stays up until both views close and then carries the code of the last view to close. Rationale: "A routine ethp2p failure must not disconnect healthy libp2p traffic on the same connection." Rejected alternative: a length-prefixed header kept below 19, "it cost a byte on every stream and gave a second encoding to reject".

**QUIC/TLS parameters** (`01-transport_01-quic-and-tls.md`):

| Parameter | Value |
|---|---|
| QUIC version | 1 only (because libp2p's QUIC transport rejects every other) |
| TLS | 1.3 only; session tickets, resumption, 0-RTT disabled ("so every connection runs the full certificate check") |
| ALPN offer order | `ethp2p_0`, `libp2p` |
| Datagrams (RFC 9221) | enabled (advertised, unused) |
| Reset with partial delivery (draft-ietf-quic-reliable-stream-reset) | enabled, unused |
| Incoming bidi / uni streams | `Interop` 256 / 256; `Shadow` 16384 / 16384 |
| Max stream receive window | `Interop` 10 MiB; `Shadow` 6 MiB |
| Max connection receive window | 15 MiB both |
| Initial windows | 512 KiB, auto-tuned upward |
| Keep-alive | 15 s (`Interop`); none (`Shadow`) |
| Idle timeout | 30 s (`Interop`); 365 days (`Shadow`) |
| Path MTU discovery | on (`Interop`); off (`Shadow`, which cannot set DF) |
| `HANDSHAKE_IDLE_TIMEOUT` | 5 s |

Why 256 unidirectional streams instead of libp2p's 5: "Stock libp2p allows 256 bidirectional and 5 unidirectional streams, because it opens no unidirectional ones. An ethp2p node opens a unidirectional stream for the control protocol and one per broadcast control channel; at the libp2p limit eight parallel broadcasts delivered nothing, and with the limit raised to 256 they completed in 0.31 seconds."

**Back-pressure is QUIC stream credit.** A stream returns credit only when finished at both ends; a waiting stream holds credit, "so a caller that stops pulling applies backpressure to the peer instead of growing memory, and the transport never resets a stream for lack of queue space" (`transport/doc.go`). A node closing a connection must close it before resetting unread streams, because "A reset returns credit at once" and would let the peer open more.

**Stateless reset key** = HKDF-SHA256(private key bytes, no salt, info `ethp2p stateless reset`, 32 bytes), so a restarted node resets its old connections within one RTT (`00-foundations_05-identity.md`).

### 3.4 Identity and peer authentication (implemented, `identity/`)

- One long-lived **secp256k1** identity key (secp256k1 only, "because ENR v4 uses the same key"). Library: `decred/dcrd/dcrec/secp256k1/v4`, "the same library Prysm and go-libp2p use" (PR #16).
- **Peer ID** = libp2p `peer.ID` binary form: `0x00 || uvarint(37) || PublicKey-protobuf(Type=2, Data=33-byte compressed key)` = 39 bytes. The peer ID must be derived from the decoded key, re-marshalled canonically, never from received bytes (one key can have several protobuf encodings).
- **TLS certificate** = the libp2p TLS format, unchanged: self-signed X.509 for a fresh **P-256** key; extension OID `1.3.6.1.4.1.53594.1.1` holding `SignedKey{publicKey, signature}` where the identity key signs `"libp2p-tls-handshake:" || DER SPKI` (SHA-256, DER ECDSA); NotBefore = now − 1 h, NotAfter = 100 × 365 days. Standard chain verification is replaced by a 6-step check (one cert, extension present, self-valid, SignedKey decodes to secp256k1, signature verifies, peer ID matches the expected one if dialing a known peer). Listener uses `RequireAnyClientCert`, so both sides are authenticated.
- Two signature schemes on one key: libp2p TLS (DER ECDSA over SHA-256) and ENR v4 (64-byte low-S `r||s` over a caller-computed hash).
- History: until August 2026 the simulator used `InsecureSkipVerify: true` with ALPN `eth-ec-broadcast` and the peer ID was an unverified field of the broadcast handshake (`Bcast.Handshake.peer_id`, "TODO: to be eliminated once ethp2p itself has a handshake"). PR #13 removed it: "The peer ID is read solely from the transport's AuthInfo — no app-layer identity claim to spoof or verify."
- Rationale for the libp2p certificate: "To let a stock libp2p peer authenticate an ethp2p endpoint with no extra step"; "The certificate key is throwaway and the identity key signs only the binding, so a compromised TLS session never yields an identity signature over a transcript."
- Upgrade path: "A new key type needs a new `Type` value, a new peer ID length and a decision about the signature scheme, and ships with a new application protocol name." No PQ key type is specified (see 3.16).

### 3.5 ENR usage (implemented partially, `enr/`)

- `enr` package: parse, verify, sign EIP-778 records, v4 identity scheme, 300-byte limit checked before allocation, typed entries (`EntryIP`, `EntryQUIC`, `EntrySecp256k1`, …), unknown entries preserved (PR #24).
- Records are used in two places: `Stack.Connect(record)` dials the record's QUIC endpoints in order, requiring the record's identity; and `Hello.record` carries the sender's current record. Keys read: `id`=`v4`, `secp256k1`, `ip`/`quic`, `ip6`/`quic6` — "No key is specific to ethp2p; it reads the ones libp2p nodes already publish." A record must name the TLS-authenticated peer; otherwise `ControlViolation`. "The record adds endpoints and never decides identity" ("anyone can replay another node's record").
- No discv5 in the Go code; spec `00-foundations/07-enr.md` is status `idea`. Planned ENR extensions (custody columns, validator proof commitment, protocol versions, coarse geographic hint) exist only in `001` comments. zig-ethp2p has its own discv5 (commit `2769ab0`).

### 3.6 Streams, frames, protocol selection (implemented, `wire/`, `stack.go`, `supervisor.go`, `family.go`)

**Stream header** = the protocol selector, read before any protocol sees the stream; malformed headers are reset with `BadSelector` (stack code 8).

Two encodings exist and the book must say which it describes:

- **Main branch (2026-10-19), "families".** Header = `uvarint(family) || uvarint(protocol)`, each a minimal uvarint ≤ 32 bits, so 2-10 bytes (`wire.MaxHeaderLen = 10`). A *family* is "a set of protocols that nodes serve together", registered with `Stack.Register(code, []ProtocolSpec{...}, wake)`; `Hello.families` lists family codes. Family 0 = control, family 19 reserved, broadcast = family 1 with protocols BCAST=1, SESS=2, CHUNK=3 and per-protocol `MaxQueued` 1 / 64 / 128.
- **Branch `raulk/single-protocol` + spec tree `raulk/site` (2026-10-21, unmerged).** "Protocols are the only registered, announced and negotiated unit: there is no grouping of protocols on the wire." Header = `uvarint(protocol)` alone (1-5 bytes); broadcast = protocol 1 and writes its own *kind* uvarint after the header (control 1, session 2, chunk 3), so a broadcast chunk stream begins `01 03`. `Hello.protocols` replaces `Hello.families`. Broadcast gets one stack queue bound `MaxQueued` = 193 shared by its kinds (1+64+128), so that "broadcast can order its own draining (control ahead of session ahead of chunk) with full knowledge of the protocol, instead of the stack imposing three FIFO queues whose relative priority it cannot know."

**Frames** (both branches): `frame = uvarint(type) || uvarint(len) || payload`, minimal uvarints, length checked against the protocol's payload limit before allocation, reader never reads past a frame; payload is one protobuf message per frame type (except broadcast `DATA`, raw bytes). Unknown frame types are errors, not skipped: "QUIC treats a frame of unknown type as a connection error ... HTTP/3 instead ignores unknown frame types ... Rejecting them is safe here because the only peers that reach an ethp2p endpoint are the ones that selected `ethp2p_0`". Changes ship with a new ALPN (`ethp2p_1`, …) or a new protocol id.

**Header-read bounds:** `CLASSIFY_TIMEOUT` 5 s; at most 4 header reads in flight per direction per connection, directions not sharing slots ("a review found one incomplete stream header blocking a valid later stream for longer than the timeout"). Streams that arrive before `HELLO` wait unread holding credit; a receiver must not reset a stream only because nobody read it yet.

**Shared protocols:** each side announces in `HELLO` every protocol (family) it serves except control; the shared set is the intersection, computed once per view and never changed; empty intersection → close with `NoSharedProtocols` (12). A stream for an unshared protocol is reset with `UnsupportedSelector`/`UnsupportedProtocol` (9). Stopping a protocol for one peer = reset its streams with code 9, no control message.

**Comparison with multistream-select:**

| | libp2p multistream-select | ethp2p |
|---|---|---|
| When protocols are learned | per stream (plus Identify for listing) | once per connection, in `HELLO` |
| Bytes on each stream | `prefixed("/multistream/1.0.0\n")` + `prefixed("/proto/name\n")`, echoed back (or `na`) | 1-5 bytes (one uvarint) on the single-protocol branch; 2-10 on main |
| Round trips per stream | one negotiation RTT (optimistic "lazy" mode can pipeline but still sends names) | zero |
| Unidirectional streams | not used (libp2p streams are bidi) | the norm: control, session, chunk streams are all unidirectional |
| Versioning | new protocol name string | new protocol id, or new ALPN for stack-level changes |
| Unknown protocol | `na` reply | reset with outcome code 9 |

The intermediate "minp2p" plan of issue #19 (2026-08-19) kept multistream-select in "eager" mode ("because we enumerated the other party's protocols, we can push the protocol selection with the first write on the stream") with a compulsory Identify preamble; sukunrt replied that if ALPN separates libp2p from ethp2p "we can drop multistream select entirely and use a new protocol select method which can just have a simple <uint protocol id> as the first bytes on the stream. This will allow unidirections streams". The October code follows sukunrt's suggestion.

### 3.7 Control protocol, supervisor, lifecycle, outcome codes (implemented, `control/`, `session.go`, `supervisor.go`)

**Control stream** (protocol/family 0): each peer opens one *unidirectional* stream as its first uni stream on the view: `00 || HELLO || [GOAWAY]` then FIN. Two uni streams rather than one bidi "let both peers open at once with no rule to break the tie". Frame types `HELLO` = 0 (first, exactly once), `GOAWAY` = 1 (after HELLO, at most once, last). `MAX_CONTROL_FRAME` 16384 bytes.

```protobuf
message Hello {            // main: field 1 is "repeated uint32 families"
  repeated uint32 protocols = 1;  // strictly ascending, <= 1024, not 0, not 19
  bytes record = 2;               // optional EIP-778 RLP, <= 300 bytes
}
message GoAway { uint64 code = 1; }  // a stack code value (not the wire code)
```

Example (site spec): node serving broadcast, closed for a violation: `00 | 00 03 0a 01 01 | 01 02 08 0b` (header; HELLO len 3 with protocols=[1]; GOAWAY len 2 code 11).

**Timers:** `HELLO_TIMEOUT` 5 s from view creation (covers stream arrival, header and frame); `GOAWAY_TIMEOUT` 1 s for writing GOAWAY+FIN. **Violations** (→ GOAWAY `ControlViolation` + FIN, cancel reading peer's stream, close view; never reset own stream "because a reset can make the other discard the `GOAWAY`"): no valid HELLO in time, malformed or oversized frame, wrong first/second frame, invalid Hello or record, unknown protobuf fields, a second control stream or a bidi stream of protocol 0, a protocol-namespace reset of the control stream, FIN before HELLO. No extension points: "Tolerance would let a mismatched peer continue with a half-understood exchange, while a violation fails fast."

**Supervisor** (root package): one per admitted peer; it is "the view's sole lifecycle owner": runs HELLO, checks the record, computes shared families, applies the duplicate rule, reads stream headers and routes each stream to the family's queue (`Family.Next` delivers `PeerUp`, `StreamIn`, exactly one `PeerDown` per handle), watches GOAWAY, propagates close codes. Admission order: HELLO exchange → record check → ≥1 shared family → stack open → dial not abandoned → duplicate rule. "The stack decides nothing about whom to dial, when to retry or how many peers to keep. Discovery, retries, limits and scoring belong to the application" (`doc.go`).

**Duplicate rule:** at most one view per peer. Opposite directions → keep the view dialed by the lower peer ID (byte-wise); same direction → keep the newer. Checks run before the duplicate rule, so a bad HELLO can never evict a working view. Rejected alternative: "Keeping the first view to arrive locally fails: two simultaneous dials arrive in opposite orders at the two ends."

**Outcome codes** (`00-foundations_06-outcome-codes.md`, `wire/wire.go`): `wire_code = value << 1 | namespace` (0 = stack, 1 = protocol), carried in RESET_STREAM, STOP_SENDING and CONNECTION_CLOSE (reason phrase = code name); GOAWAY carries the value only.

| Value | Wire | Name |
|---:|---:|---|
| 0 | 0 | `Unspecified` |
| 1 | 2 | `Refused` |
| 2 | 4 | `Timeout` |
| 8 | 16 | `BadSelector` |
| 9 | 18 | `UnsupportedSelector` (main) / `UnsupportedProtocol` (site branch) |
| 10 | 20 | `Closing` |
| 11 | 22 | `ControlViolation` |
| 12 | 24 | `NoSharedProtocols` |
| 13 | 26 | `Duplicate` |

3-7 unassigned, 14-31 reserved; all codes fit one byte. Deliberately **no overload code**: "A code that said 'a local queue or budget is full' would tell the peer how loaded the receiver is" (an `Overloaded` code and capacity advertisements existed earlier and were removed). A CONNECTION_CLOSE with an odd or unknown code is read as plain connection loss, because libp2p closes with 0/1 for its own reasons.

### 3.8 Datagrams (proposed, not implemented)

`01-transport_05-datagrams.md` (status `proposed`): `datagram = protocol_header || [kind] || payload`; announcing a protocol in HELLO announces its datagram use too; per-peer token-bucket receive limit before parsing; never backpressure QUIC; drop-oldest for fast-aging messages; never close/reset on a bad datagram; keep payload within 1200-byte minimum MTU. "Nothing here is implemented: only the QUIC negotiation of datagram support exists." Raw `SendDatagram`/`RecvDatagram` were removed in commit `27f9937d`. Intended first consumer: attestations ("fire-and-forget messages like attestations", `001`).

### 3.9 Broadcast framework (implemented, `broadcast/`, specs `002` and `03-broadcast/01-02`)

**Concepts.**
- *Channel*: "An interest shared by peers and bound to a specific broadcastable object type (e.g. execution payload, blob, BALs, zkEVM proofs)" and one coding scheme. Peers subscribe according to duties. At most one local subscriber per channel; delivery never blocks (dropped and logged if the subscriber is full).
- *Object/message*: identified by `(channel, object_id)` (`message_id` in `002`). "An object ID is a content address of the seed payload (for execution payloads, the beacon block)".
- *Session*: one per object per node; roles *origin* (publisher) and *relay* (everyone else). Holds strategy, peers, buffered chunks, havelists.
- *Chunk* = header (strategy-specific id) + data; separated "so a receiver can cancel after the header, before any data is transferred".
- *Preamble*: session metadata from the origin (coding parameters, chunk/generation counts, commitments/signatures) that lets a relay build its strategy.
- *Routing update*: opaque strategy-specific inventory (RS bitmap, RLNC rank list).

**Session stages** (monotonic): `Consuming` (relay accepts verified chunks and forwards) → `Decoding` (strategy said complete; background decode; chunks refused) → `Reconstructed` (delivered; keeps serving peers). `Origin` never transitions. In Decoding an inbound chunk is cancelled with `Redundant` and counted `VerdictDecoding`; in Reconstructed/Origin cancelled with `Redundant`, counted `VerdictSurplus`.

**Reconstruction order:** when `TakeChunk` first returns `complete=true`: (1) move to Decoding and signal completion to every peer; (2) start decode; (3) on success deliver and move to Reconstructed. "Notification happens before decode completes because decode failure is non-recoverable. There is no case in which the node would resume accepting chunks after completeness has been signaled."

**Relays forward before reconstructing.** After each accepted chunk the framework polls the strategy (`PollRouting` then `PollChunks`).

**Disposal.** Idle when: Origin/Reconstructed and every attached peer completed or removed; or Consuming/Decoding and every attached peer removed. Also TTL (sweep every 30 s, dispose sessions older than 5 min, reason `ttl_expired`), replacement by a same-ID publish (`replaced`), channel stop, engine close. Disposal closes outbound session streams with FIN, cancels reads, cancels parked chunk streams, waits for background work, closes the strategy.

**Strategy interface** (Go generics `Strategy[CI ChunkIdent, R Wire]`; full text in `002` §8.2): `HaveChunk` (no false positives), `DedupKey`, `AttachPeer`, `DetachPeer(completed)`, `VerifyChunk` (sync verdict or `VerdictPending`), `Verified()` channel for async results (KZG/BLS), `TakeChunk(peer, id, data, dedup) (Verdict, complete, error)`, `RoutingUpdate(peer, R) (cancel []ChunkHandle)`, `PollChunks() []ChunkDispatch`, `PollRouting(force)`, `ChunkSent(peer, handle, err)` (exactly once per dispatch; session never retries), `Progress()`, `Decode()`, `Work()` (async producer), `Close()`. Factories: `Scheme{Name, NewOrigin(id, payload) (S, P), NewRelay(id, P) S, NewCI, NewR, NewP}`. Threading: all calls on the channel's single goroutine ("no locks on hot path"), except `Verified`/`Work` channels, `Decode` (background, safe because state is frozen) and `Close`.

**Verdicts:** `VerdictAccepted`, `VerdictRedundant`, `VerdictDecoding`, `VerdictSurplus`, `VerdictInvalid`, `VerdictPending`. Send outcomes: `nil`, `ErrChunkMarshal`, `ErrChunkPeerGone`, `ErrChunkSlotFull`, `ErrChunkWriteFail`, `ErrChunkCancelled`.

**Duplicate suppression, at four levels:**
1. Routing updates: peers advertise inventory; senders skip; a routing update returns in-flight handles that are now redundant and the session cancels them.
2. `HaveChunk` after the header: if already held, cancel the stream with `Redundant` (`0x05`) before reading `DATA`.
3. Dedup groups: concurrent in-flight reads of "the same" chunk (same RS shard index; same RLNC generation until full rank) share a cancellation context; when the strategy says the group is satisfied, the rest are cancelled with `Redundant`, "freeing stream credit and connection flow-control budget at once." The RS dedup key is the shard index as 4 big-endian bytes.
4. Completion: a reset of the session stream with `Reconstructed` makes peers stop sending.

**Completion signal.** On completeness the node resets the *write side* of its outbound session stream to each peer with protocol code `Reconstructed` (value 1, wire `0x03`). A receiver marks that peer completed (cancels in-flight sends to it, `DetachPeer(completed=true)`) but does not remove it, "since a completed peer may still send chunks". Signalled by reset code rather than a frame "so it cannot queue behind routing updates". FIN on a session stream means the sender disposed the session.

**Authentication** is the strategy's job; the framework guarantees only ordering: `VerifyChunk` before `TakeChunk`, a chunk enters strategy state only after `VerdictAccepted`, verification is against a strategy built from the session's preamble. "The framework applies no penalty to a peer that sends an invalid chunk." Routing updates are not validated: "A peer can advertise false inventory ... The cost is bandwidth, not correctness."

**Bounds and back-pressure** (site spec + code constants): `MAX_BROADCAST_FRAME` 1 MiB (also max `data_length`); broadcast handshake deadline 10 s; session-stream handoff queue before handshake 64; session reader slots 64 per peer (a session stream beyond that is cancelled at once, not queued, because its completion depends on chunk progress); chunk header readers 5 per peer, 5 s header deadline; parked chunk streams (arrived before `OPEN`) 32 per object per channel, swept every 30 s; payload reads 64 concurrent per session, 5 s deadline; outbound slot 16 entries per peer per session; chunk send (open + write) 5 s; channel inbox 1024 events; routing queue 16 events (full → drop; "routing is advisory and the next update supersedes it"). Principle: "Broadcast MUST NOT reset a stream merely because the receiver is busy. A slow receiver does not read, which withholds credit from the sender." A peer sends one chunk at a time per peer, rotating across sessions "so one object cannot starve another". Known gap: "Nothing bounds the relay sessions a peer can open on a channel it is subscribed to except the 5 minute TTL"; "a peer that declares 1 MiB and sends nothing pins it until the 5-second deadline: up to 64 MiB per session".

Removed mechanisms (with reasons, site spec Rationale): the `Overloaded` code and capacity advertisements (leak load); per-peer chunk-stream caps and a held-chunk registry (QUIC limits already bound it); a per-peer live-session lease and creator-departure disposal ("with the expectation that admission will be decided by validating a session at open time"); a 25 ms routing ticker ("never found anything the event poll had not already sent").

### 3.10 Broadcast wire format

Three unidirectional stream types; bidirectional streams must not be used for broadcast.

```protobuf
message Bcast {               // control kind / BCAST protocol
  message Handshake { uint32 version = 1; repeated string channels = 2; }   // version 1
  message Subscribe   { string channel = 1; }
  message Unsubscribe { string channel = 1; }
}
message Sess {                // session kind / SESS protocol
  message Open   { string channel = 1; string object_id = 2; bytes preamble = 3; bytes initial_update = 4; }
  message Update { bytes data = 1; }
}
message Chunk {               // chunk kind / CHUNK protocol
  message Header { string channel = 1; string object_id = 2; bytes chunk_id = 3; uint32 data_length = 4; }
}
```

| Stream | Grammar (site branch) | Frame types |
|---|---|---|
| control | `01 01 HANDSHAKE *(SUBSCRIBE / UNSUBSCRIBE)` | HANDSHAKE 0, SUBSCRIBE 1, UNSUBSCRIBE 2 |
| session | `01 02 OPEN *UPDATE` then FIN or reset | OPEN 0, UPDATE 1 |
| chunk | `01 03 HEADER DATA` then FIN | HEADER 0, DATA 1 (raw bytes, length must equal `data_length`) |

- **Handshake**: each side opens one control stream per peer, writes HANDSHAKE (version 1, attached channels) and reads the peer's *concurrently* ("write-then-read deadlocks when both frames are large", since frames can reach 1 MiB while the initial window is 512 KiB); 10 s; version > 1 accepted and treated as 1. Late subscriptions: the framework "SHOULD retroactively enroll new subscribers into active sessions"; chunks already sent are not replayed.
- **Session open**: sent when a peer is attached to a session; carries `initial_update` (routing state at attachment) "so no round trip is spent on redundant sends"; if the session already exists the receiver still applies the opener's `initial_update`.
- **Chunk**: receiver reads HEADER (5 s), routes by channel, parks if no session, admits or cancels (`Redundant` if held/past Consuming), reads DATA (5 s), re-checks `HaveChunk`, `VerifyChunk`, `TakeChunk`.

Example chunk stream (site spec): `01 03 | 00 12 0a06"blocks" 1202"m1" 1a02 00 03 2004 | 01 04 de ad be ef | FIN`.

**Wire history** (important for anyone comparing implementations):

| Period | Stream selector | Framing | Handshake identity | ALPN |
|---|---|---|---|---|
| 2026-03 → 08 | one raw byte, protobuf enum `Protocol {UNSPECIFIED=0, BCAST=1, SESS=2, CHUNK=3}` | 4-byte big-endian length + protobuf; messages wrapped in `oneof` (`Bcast{peer_handshake, topic_subscribe, topic_unsubscribe}`, `Sess{session_open, routing_update}`) | `peer_id` string in `Bcast.Handshake`, TLS with `InsecureSkipVerify` | `eth-ec-broadcast` |
| 2026-10-16 → (main) | `uvarint(family) uvarint(protocol)`, broadcast family 1 | `uvarint(type) uvarint(len) payload` | TLS (libp2p certificate), HELLO with record | `ethp2p_0` |
| 2026-10-21 (branch) | `uvarint(protocol)` + broadcast `uvarint(kind)` | same | same | `ethp2p_0` |

The `Reconstructed` code was "application error code `0x01`" in `002` §5.3; in the current code it is protocol value 1 = wire `0x03`. zig-ethp2p and ethp2p-rs implement the March-August format (zig README: "Length-prefixed protobuf frames", "Single-byte stream selector", ALPN `eth-ec-broadcast`; ethp2p-rs PR #20 2026-07-24: "BE-u32 framing, single-byte selector"), so neither interoperates with the October Go stack.

### 3.11 Reed-Solomon strategy (implemented, `broadcast/rs/`, specs `003` and `03-broadcast/05`)

**Code.** Systematic RS via `klauspost/reedsolomon` v1.12.5; for n ≥ 256 shards the library switches to the Leopard algorithm (64-byte blocks, so shard length must be a multiple of 64; the fixed-count path rounds up, the fixed-length path does not). Issue #7 asks that the Leopard details be specified so other languages can interoperate.

**Parameters** (`broadcast/rs/types.go`, `DefaultConfig`):

| Parameter | Default | Meaning |
|---|---|---|
| `DataShards` (k) | 16 | message split in k equal pieces |
| `ParityShards` (n−k) | 16 | any k of n decode |
| `ChunkLen` | 0 | if > 0: shard length fixed, k = ceil(len/ChunkLen), n−k = k (2x code) |
| `BitmapThreshold` | 50 | % of n held before emitting bitmaps (0 = always) |
| `ForwardMultiplier` | 4 | max successful sends per shard per relay (origin unlimited); ≤0 treated as 4 |
| `DisableBitmap` | false | never emit bitmaps |

Concrete: a 2 MiB payload with `chunk_len: 16384` (the main benchmark setting) gives k = 128, n = 256 (Leopard path) and a preamble of 256 SHA-256 entries ≈ 8.7 KB; with defaults a 2 MiB payload gives 32 shards of 128 KiB.

**Preamble and chunk id** (`broadcast/rs/pb/rs.proto`): `Preamble{int32 num_data=1; int32 num_parity=2; int32 length=3; repeated bytes hashes=4; bytes hash=5}`; `ChunkIdent{int32 index=1}` (shard 3 = `08 03`). Preamble for a 5-byte object with k=2, n−k=1 is 142 bytes. Validation: `num_data > 0`, `num_parity ≥ 0`, `len(hashes) == n`.

**Verification.** Synchronous: chunk accepted iff index in [0, n) and SHA-256(data) equals `hashes[index]`; after decode, SHA-256(output) must equal `hash` ("even if Reed-Solomon reconstruction produces output ... the message hash catches any inconsistency"). "A single invalid chunk cannot corrupt the decode." The hashes are "Provisional; will be replaced by Merkle commitment or builder signature". Two planned modes: (1) **builder signature** on every chunk — "Sending invalid chunks is irrational for a builder"; compatible with streaming; (2) **Merkle commitment** over chunk hashes with per-chunk inclusion proof — needs the full chunk set first, "therefore incompatible with streaming", suits anonymous or multiple publishers. Gap acknowledged: "Nothing binds the preamble to a publisher, so a peer that opens a session with its own preamble can broadcast any object under any object identifier the framework accepts."

**Routing.** Bitmap: bit i of the havelist = bit (i mod 8) of byte (i div 8); e.g. 10 shards with 0, 3, 9 held = `09 02`. Not emitted until `BitmapThreshold`% of shards are held ("avoids flooding the network with routing updates when the node has very little to report, and where the coupon collector problem is not yet visible"); above it every accepted shard triggers an update. Received bitmaps are OR-merged and in-flight sends of now-present shards are cancelled. The origin emits its all-ones bitmap immediately (which tells peers it is the origin — a disclosure the spec notes). `003` mentioned an extra 25 ms periodic update during development; the site spec says the ticker was dropped.

**Dispatch: the emit planner.** A min-heap keyed by *allocation count* (dispatches started and not undone across all peers), ties broken by per-relay random priority `(seed ^ uint64(idx) * 0x9E3779B97F4A7C15) >> 32` (Fibonacci hashing; seed random per relay per session; origin priority 0), "so neighboring relays naturally prioritize different shards, reducing duplicate transmissions without explicit coordination." For each non-completed peer: pop the least-allocated shard; eligible if the peer's bitmap lacks it, it is not in flight to that peer, and (relay only) forward count < `ForwardMultiplier`. One shard per peer per poll. On success: set peer bit, relay forward count +1. On failure: clear the bit, undo the allocation count, do not charge the forward budget ("a shard whose send failed would otherwise look offered, rank behind untouched shards, and starve"). A remote `Redundant` reset after a clean close counts as sent.

**The coupon-collector problem and the claimed result.** "RS relays cannot recode: they forward the exact shards they received ... as a node accumulates shards, the probability that the next arriving shard is novel decreases. Without countermeasures, the last few shards dominate completion time." Countermeasures: bitmaps, least-allocated-first, Fibonacci tie-break. "In simulations, these mechanisms bring RS within ~10% of RLNC's p90 latency across all benchmarked message sizes, despite the no-recode constraint. RS is already deployed in Ethereum for PeerDAS blob erasure coding, so the network-level optimizations described here achieve close-to-optimal performance without adding any novelty to the protocol." (`003` intro). The integration draft calls it "a Reed-Solomon based protocol with RLNC-like throughput" and names the threshold L = 0.5 "the point where simulation shows the coupon collector problem starting to dominate".

### 3.12 RLNC strategy (specified, implemented privately for benchmarks only)

"RLNC is specified and implemented here for comparative benchmarking only. It is patent-encumbered and not a candidate for deployment" (`004`). The public repo contains only `broadcast/rlnc/README.md`; the implementation lives in a private `ethp2p-extras` repo enabled with build tag `rlnc` (branch `raulk/sim-fixes`). The site spec marks it `proposed` with "field numbers are illustrative".

- Field: **Ristretto255 scalars** (253-bit, 32 canonical bytes); payload packed in 31-byte groups → chunk data ~3% larger than payload.
- Generations: message split into `num_generations` generations of `generation_size` basis chunks; origin first sends basis chunks with unit coefficient vectors e_i, then an async producer emits `OriginRedundancy × totalBasisChunks` random combinations; afterwards on-demand recoding.
- Preamble `{num_generations=1, generation_size=2, length=3}`; chunk carries generation index + coefficient vector (generation_size scalars) + coded data; no commitments.
- Routing: `HaveList` of (generation, rank) pairs; a peer at full rank for a generation gets its in-flight sends for that generation cancelled.
- Relays always recode: pick the eligible generation with the lowest dispatch count for that peer and send a fresh random combination of the basis.
- **Forward budget**: each accepted chunk grants `ForwardMultiplier` (4) units for its generation; decoded relays bypass the budget ("enabling pull recovery").
- **Interaction count bound**: per (peer, generation), chunks sent + in flight + received from that peer may not exceed the node's current rank for the generation, because "chunks received from a peer already live in that peer's coding subspace. Sending combinations of those chunks back is mathematically redundant."
- Decode: incremental echelon form with a maintained transformation matrix; back-substitution at full rank.
- Defaults: `NumChunks` 8, `NumChunksPerGeneration` 8, `TargetChunkSize` 16384, `OriginRedundancy` 16, `ForwardMultiplier` 4.
- Authentication: only structural checks. "A single malicious chunk with valid structure but garbage data corrupts the generation's basis, detectable only at decode time. For production deployment, homomorphic commitment schemes (KZG or Pedersen) are required."
- README summary of the trade-off: "RS has per-chunk authentication; RLNC has relay diversity" (`001` hidden comment).

### 3.13 Execution-payload adoption (proposed; `06-adoption/01-execution-payloads.md`, `branch-drafts/005-integration*.md`)

"Nothing in this document is implemented." Proposal: one session per execution payload on a channel; preamble carries "a signed builder bid" (or a reference) plus coding parameters and auth material, and SHOULD fit in one MTU; every chunk carries a builder signature verified against the bid's builder key; RS relays forward chunks unchanged so the signature survives every hop ("A recoding strategy would need homomorphic authentication"). Seven open questions, verbatim titles: (1) bid in the preamble or a reference; (2) bid-to-body commitment ("Today's builder bid signs an execution header, not the payload body ... may require a bid format change"); (3) chunks racing the preamble; (4) preamble size (per-chunk hashes exceed one MTU at large k); (5) coexistence with gossipsub (same-topic replacement, parallel topic, fallback; mixed fleets); (6) session lifetime vs the attester deadline; (7) publishers and relays (builder → relay → proposer). Issue #12 frames builder signatures as "the simple and protocol-aligned option for execution payloads post-Glamsterdam" (i.e., after ePBS separates the payload from the beacon block). The chunk example "With k=128, a 256 KiB payload travels as 2 KiB chunks" comes from the integration draft.

### 3.14 Attestation work (drafts on branch `sukun/attestation-broadcast`, PR #5, open)

`draft-committee-attestation.md`: uses the **gossipsub partial-messages extension** (not ethp2p streams) — "Reason for choosing partial messages was simply code reuse which gives us most of the benefits" (sukunrt, PR #5 comment 2026-04-07). Types: `BatchedAttestation{attestation_data, attestor_indices: Bitlist[MAX_VALIDATORS_PER_COMMITTEE], signatures: List[BLSSignature, ...]}` and `CommitteeAttestationPartsMetadata{slot, attestation_data, available: Bitlist, requests: Bitlist}`; `TICK_DURATION` 20 ms; eager push of all attestations to mesh peers, batched by identical `AttestationData`, no signature aggregation when forwarding ("you can only aggregate signatures whose validator sets are completely disjoint"); must not dedup by (slot, committee position) because committees differ across forks. Reported result: "1/2 the bandwidth usage with almost 30% latency reduction and with larger topic sizes almost 50% latency reduction" versus classic gossipsub (512-node mesh). Raúl's review asked for simulations with withheld attestations and propagation faults because "benchmarks measure 100% participation -- this is not always the case".

`draft-attestation-propagation.md` targets "1m to 1m propagation time down to 10-20 seconds in total", i.e. 2-3-slot finality; back-of-envelope with 1M validators, 128 committees, 1 committee per beacon node, 200-byte attestations, forwarding factor 8: "1M * 200 * 8 * 1 / 128 ~= 12.5 MB" per node, "12.5 * 8 / 25 Mbps = 4 seconds"; constraint `num_nodes_in_committee >= 64`; simulation tables (Run A: mesh 512, 4000 attestors/topic × 2 topics: p50 time-to-95% 1120 ms (D=8) / 1164 ms (D=4, IHAVE off), sent per mesh node ~33 MB / ~12 MB).

### 3.15 Simulation framework (`sim/`)

- **Drivers.** Shadow (discrete-event simulator; each node a separate process; "Scales to 1000+ nodes"; QUIC profile `Shadow`) and simnet (`marcopolo/simnet` with Go `testing/synctest`; deterministic, in-process, "Reliable up to ~16 nodes").
- **Topology** (`sim/cli/simctl/topology.py`): node countries drawn from `country_weights.json` ("relative frequency of Ethereum nodes per country, derived from network crawl data. Examples: US (5031), Germany (2241), France (1032), Finland (962)"), edge latency from a country-to-country RTT matrix; spanning tree then random edges to target degree; types `random`, `ring`, `realistic`; bandwidth: node 0 (builder/origin) 50 up / 100 down Mbps, super nodes 1024/1024, regular 50/50. Optional `origin_degree`.
- **Strategies.** RS, RLNC, RLNC-ChunkLen (via `ECStrategy` wrapping `Scheme`), and a gossipsub baseline (go-libp2p-pubsub v0.15 with Prysm parameters: D=8, Dlo=6, Dhi=12, Dlazy=6, HeartbeatInterval 700 ms, FanoutTTL 60 s, HistoryLength 6, HistoryGossip 3, ValidateQueueSize 600).
- **Outputs.** `.bctrace` NDJSON traces visualised in `ethp2p/netviz` (WebGL), Python analysis notebook.
- **Scenarios in `sim/configs`** (main):

| File | Nodes | Degree / type | Size × msgs | Strategies on main (RLNC entries removed) |
|---|---|---|---|---|
| `4n-100kb-rs-rlnc-gossipsub` | 4 | 2 random | 100 kB × 1 | RS 16+16, gossipsub |
| `ci-shadow-smoke` | 4 | 2 random | 100 kB × 1 | RS 16+16 |
| `250n-100kb-rs-rlnc-gossipsub` | 250 | 4 random | 100 kB × 2 | RS 16+16, gossipsub |
| `500n-256kb-rs-rlnc-gossipsub` | 500 | 4 realistic, 5% super | 256 kB × 2 | RS 16+16, gossipsub |
| `500n-2mb-gs` / `500n-2mb-rs` | 500 | 10 realistic | 2 MiB × 2 | gossipsub / RS chunk_len 16384, threshold 0 |
| `500n-2mb-rs-rlnc-gossipsub` | 500 | 10 realistic | 2 MiB × 2 | gossipsub, RS 16 KiB chunks |
| `500n-2mb-rs-rlnc-od100` | 500 | 8, origin_degree 100 | 2 MiB × 2 | RS 16 KiB chunks, threshold 100 |
| `1000n-1mb-rs-rlnc-gossipsub` | 1000 | 8 realistic | 1 MiB × 2 | RS 16+16, gossipsub |
| `1000n-2mb-rs-rlnc-gossipsub` | 1000 | 8 realistic | 2 MiB × 2 | gossipsub, RS 16 KiB |
| `rs_1000_trace` | 1000 | 12 realistic | 2 MiB × 2 | RS 16 KiB, bitmaps from start |
| `rs_500_trace_2` | 100 (sic) | 10 realistic | 2 MiB × 2 | RS 16 KiB |

Branch `raulk/sim-fixes` adds `100n-2mb`, `1000n-6mb-rs-rlnc-gossipsub` (6 MiB, 64 KiB RS chunks), `2000n-3mb-rs-rlnc` (RS 64 KiB chunks vs RLNC 64 KiB, 16 per generation) and a warm-up phase.

Published results: see section 5. No result files are committed to the repo.

### 3.16 Relation to the post-quantum roadmap and lean consensus

- **ethp2p's own cryptography is classical.** Identity = secp256k1; certificate key = P-256; signatures DER ECDSA and ENR v4. No PQ identity, no PQ handshake, and no mention of post-quantum in any ethp2p spec or README. The documented upgrade path is generic: a new key type "ships with a new application protocol name".
- **Key exchange is probably already hybrid-PQ by default (inference, not an author claim).** `transport/handshake.go` builds `tls.Config` with `MinVersion: tls.VersionTLS13` and no `CurvePreferences`; quic-go uses Go's `crypto/tls`, and since Go 1.24 the default curve list includes the hybrid `X25519MLKEM768` (module is `go 1.27.0`). So Go-to-Go ethp2p connections would negotiate ML-KEM hybrid key exchange unless the GODEBUG `tlsmlkem=0` is set. Authentication stays classical. Not tested in the repo.
- **Lean consensus.** The idea originates in the lean/PQ track: Raúl's Cambridge workshop (2025-10-04) proposed MinP2P → EP2P, erasure-coded broadcast for Devnet-1, and the debrief listed "adopt erasure-coded broadcast" for Devnet-1. As of 2026-11, two lean clients carry *experimental, off-by-default* ethp2p paths that run a **second QUIC network beside libp2p/gossipsub** and tee every gossip publish into RS broadcast: **zeam** (`-Dethp2p=true`, env `ZEAM_ETHP2P=1`, port = libp2p QUIC port + 1, channels `block`, `aggregation`, `attestation`; "single-peer-correct outbound, no peer auth, no discovery-driven peering") on zig-ethp2p, and **ethlambda** (plan of 2026-06-24, roadmap item "Replace libp2p with the experimental ethp2p, which we are porting to Rust"). Both use the old wire format and their own TLS setups, so they do not interoperate with the Go stack or with each other. leanSpec itself (2026-09-02) uses libp2p QUIC + gossipsub. No lean devnet spec mandates ethp2p (external sources in section 2b may refine this).
- **Mainnet fork.** No EIP or fork assignment. The nearest stated target is execution-payload propagation after Glamsterdam/ePBS via a Prysm canary (issue #12, 2026-08-12). The CL change that did ship to spec is QUIC-primary (consensus-specs #5330, merged 2026-07-06), which is the precondition for the shared-connection design.

### 3.17 Predecessors and related proposals

(Filled from `sources/notes/_ethp2p_external.md`; see section 2b and 5.)

### 3.18 What is specified vs implemented vs planned

| Item | Spec | Go implementation | Notes |
|---|---|---|---|
| QUIC v1 + TLS 1.3 + libp2p cert, ALPN `ethp2p_0` | implemented spec (site branch) | yes | interop-tested against go-libp2p (ed25519, rsa, ecdsa, secp256k1) |
| Shared endpoint/connection with libp2p, 0x13 classification | implemented | yes | |
| Stream headers, typed frames, outcome codes | implemented | yes | single-protocol variant only on branch |
| Control protocol HELLO/GOAWAY, record in HELLO, duplicate rule | implemented | yes | |
| ENR parse/verify/sign | `07-enr` = idea | package exists | no discv5 |
| Discovery (discv5), peer scoring, duty-aware peering, supernodes | idea | no | stack leaves this to the application |
| Datagrams | proposed | negotiated only | |
| 0-RTT, resumption, ECH, BBRv3/L4S, priorities, multipath, MASQUE, TCP/QMux fallback, Happy Eyeballs (#20) | design text only | no | 0-RTT/resumption explicitly disabled today |
| Broadcast framework, RS strategy | implemented | yes | single implementation; "interoperability is untested" |
| RS builder-signature / Merkle authentication | proposed | no | SHA-256 per-shard hashes only |
| RLNC | proposed (benchmark only) | private repo | patent-encumbered |
| Rateless codes (R10), latency tiers, attestation feedback | design text | no | tiers exist in zig-ethp2p |
| Execution-payload channel | proposed | no | |
| Attestation dissemination | drafts (partial messages) | no (in ethp2p) | |
| Req/resp, sync | not mentioned in specs | no | libp2p keeps doing it on the shared connection |
| Set reconciliation | "Bitmap reconciliation" for committees in design text; RS bitmaps implemented | RS bitmaps only | no IBLT/minisketch |
| PQ-secure handshake/identity | not mentioned | no (hybrid KEX probably by Go default) | |
| Privacy layer (mixnet, RLN, PoV, decoys) | idea | no | |
| Control plane (slot phases, EL/CL conductor, duty scheduler, circuit breakers) | design text | no | |
| EL adoption | README "Client adoption" | no | devp2p PR #276 is a separate EL QUIC design also named "ethp2p QUIC transport" |

### 3.19 libp2p/gossipsub vs ethp2p, feature by feature

| Feature | libp2p + gossipsub (Ethereum CL today) | ethp2p (Go, 2026-11) |
|---|---|---|
| Transport | QUIC primary since consensus-specs #5330 (merged 2026-07-06); TCP+Noise+yamux fallback | QUIC v1 only, sharing libp2p's socket and connection; no fallback yet |
| Security handshake | libp2p TLS 1.3 certificate (QUIC) / Noise XX (TCP) | the same libp2p TLS certificate, secp256k1 only; ALPN `ethp2p_0` |
| Identity | libp2p peer ID (secp256k1 on Ethereum) | same peer ID, same key; ENR record carried in HELLO and checked against TLS identity |
| Protocol negotiation | multistream-select per stream (+ Identify) | HELLO once per connection listing numeric protocols; 1-5 byte header per stream, 0 RTT |
| Stream direction | bidirectional only | unidirectional for everything broadcast and control |
| Error signalling | mostly stream reset without semantics | outcome codes (stack/protocol namespaces) on every reset/close; GOAWAY |
| Propagation model | store-and-forward of whole messages over a mesh (D=8) + lazy gossip | erasure-coded chunks, relays forward before reconstructing |
| Unit of transfer | full message (one RPC on a shared stream per peer) | one chunk per QUIC stream (HTTP/3-like) |
| Duplicate control | message-ID cache; IHAVE/IWANT/IDONTWANT; cannot cancel an in-progress write | header-before-data with `Redundant` cancel; dedup groups cancel concurrent reads; bitmaps; `Reconstructed` completion reset |
| Message identity | hash-based message ID per topic | `(channel, object_id)` session with explicit open/close and TTL |
| Per-message metadata | none beyond topic | preamble (coding params, per-chunk hashes) on `OPEN` |
| Validation before forward | whole message validated by the application | per-chunk verification (SHA-256 vs preamble today; builder signature planned) |
| Amplification bound | mesh degree D | RS `ForwardMultiplier` (4) per shard per relay; origin unlimited |
| Back-pressure | implementation-specific queues, drop on full | QUIC stream credit only; no overload code |
| Slot awareness | none (messages leak across slots) | session disposal designed for slot timing (TTL 5 min today; slot-bound lifetime is open question 6) |
| Peer scoring | gossipsub v1.1 scoring | none (application's job; designed: RTT-aware, duty-aware) |
| Discovery | discv5 | none (records passed by application) |
| Req/resp | libp2p protocols | not provided; libp2p continues on the shared connection |
| Datagrams | no | negotiated; routing proposed |
| Privacy | none | research only |
| Implementations | many (Go, Rust, Nim, JS, Java, Zig, C#, Python) | Go reference; Zig and Rust ports of the older wire format; no cross-implementation interop test |

---

## 4. Decision records

**D1. Replace store-and-forward with erasure-coded broadcast for large objects.**
- Options: gossipsub (whole-message push mesh + lazy pull); gossipsub improvements (IDONTWANT, choke/announce-pull v2, partial messages, batch publishing); erasure-coded broadcast.
- Why: store-and-forward "increases latency with message size, underuses available network capacity, wastes bandwidth due to the amplification factor", and duplicate suppression races queued pushes with no cancellation (`002` §0; `005-integration-v2` §1-2). With coding "parallel network paths carry useful chunks concurrently, rather than relying on propagation to execute as a sequential chain of full-message forwards"; "Redundancy via routing needs duplicate tracking, control messages, and cancellation semantics. Redundancy via coding needs none of them."
- Consequences: needs per-chunk authentication and a preamble; adds origin compute; requires many cheap streams (hence QUIC). Simulated gains in section 5.
- Status: implemented in the reference; not deployed anywhere; experimental in two lean clients.

**D2. Reed-Solomon as the production candidate; RLNC only as a benchmark.**
- Options: RS (systematic, per-chunk hashable), RLNC (relays recode), "other coding schemes" (rateless, e.g. R10; RaptorQ-like codes are implied but not named).
- Why: RS "offers per-chunk authentication via Merkle proofs ... and sits comfortably in the public domain"; already used in PeerDAS; with bitmaps, least-allocated-first and Fibonacci tie-break it gets "within ~10% of RLNC's p90 latency". RLNC "is patent-encumbered and not a candidate for deployment"; it also cannot be verified per chunk without homomorphic commitments (KZG/Pedersen). README: "We explored other coding schemes during development but they did not appear to meet our requirements for unencumbered use. Implementations were created purely for internal experimentation and benchmarking purposes, and only their specs are included." The RLNC code is kept in a private `ethp2p-extras` repo.
- Consequences: RS suffers the coupon-collector tail; mitigations "reduce but do not eliminate" it; "further topological optimizations are under investigation".
- Status: RS implemented; RLNC private; rateless codes design-only.

**D3. A pluggable Strategy interface, not a fixed code.**
- Why: "adding a new scheme requires implementing the Strategy interface, with no changes to the wire protocol, session machinery, or stream multiplexing"; chunk ids, routing updates and preambles are opaque bytes. Not "fully modular": the framework "simply exposes calculated flexibility in peering, routing, verification, and gossip".
- Consequence: peers that disagree on a channel's scheme do not interoperate on it; scheme versioning is the scheme's job. Status: implemented.

**D4. Per-shard SHA-256 hashes in the preamble now; builder signature or Merkle commitment later.**
- Options: hashes in preamble (needs whole object at origin; preamble grows with n), builder signature per chunk (streaming-friendly; needs a known signer, fits ePBS), Merkle root + proofs (anonymous publishers; not streaming), homomorphic commitments (needed only for recoding).
- Why: hashes are the simplest synchronous check; builder signature judged "the simple and protocol-aligned option for execution payloads post-Glamsterdam" (issue #12); "Sending invalid chunks is irrational for a builder, so this alone should afford the required security."
- Consequences: today the preamble itself is unauthenticated; at k=128 the preamble (~8.7 KB at n=256) exceeds one MTU, conflicting with the one-MTU preamble goal. Status: hashes implemented; others proposed/open.

**D5. Bitmap threshold L = 0.5 before emitting routing updates.**
- Why: avoid flooding updates "when the node has very little to report, and where the coupon collector problem is not yet visible"; 0.5 is "the point where simulation shows the coupon collector problem starting to dominate". Several benchmark configs nevertheless use 0 (bitmaps from start) or 100.
- Status: implemented default 50; optimal value "an open empirical question".

**D6. QUIC-native, no transport abstraction.**
- Options: libp2p-style transport abstraction (TCP/QUIC/WebSocket/WebRTC behind one interface); QUIC-only with TCP/QMux fallback.
- Why: "we do not abstract over transports in the libp2p sense... the transport layer knows about deadlines, priorities, and slot phases because the transport layer is QUIC" (`001` comment); streams, credit, priorities, pacing signals, datagrams, multipath are "load-bearing". `002` §9 still says the framework "should work over any multiplexed transport that provides ordered byte streams, unidirectional stream creation, stream reset with application error codes, and independent per-stream flow control".
- Consequences: environments blocking UDP need the (unbuilt) TCP/QMux fallback. Status: QUIC implemented; fallback not.

**D7. Share the QUIC endpoint and connection with libp2p instead of replacing libp2p or running a parallel network.**
- Options: (a) "minp2p": a minimal libp2p-wire-compatible stack with a `compat.Host` so gossipsub and RPC mount unchanged (issue #19); (b) separate ethp2p network on its own port (what zeam/ethlambda do); (c) one connection split into two views by ALPN + first byte (chosen, PRs #25-#27).
- Why: "one handshake, one congestion controller, one set of NAT mappings"; stock libp2p peers connect unchanged; "Each stack sees only its own streams, so neither can starve or reset the other's"; failure containment between stacks. Requires a go-libp2p fork ("support abstract QUIC connections") whose `replace` "does not reach modules that import ethp2p; they must carry it themselves".
- Consequences: QUIC version 1 only and libp2p's certificate format are frozen into ethp2p; libp2p keeps req/resp, gossipsub and discovery during transition. The `compat/` shim of the minp2p plan was deleted in PR #27. Status: implemented on main.

**D8. No per-stream negotiation: numeric protocol ids announced once in HELLO.**
- Options: multistream-select (lazy or eager); "eager multistream-select only" with Identify (issue #19 plan); varint protocol id (sukunrt's suggestion, chosen); a length-prefixed header (rejected).
- Why: "Per-stream negotiation, as in multistream-select, costs a round trip on every stream, and broadcast opens thousands of streams per slot." A length prefix "cost a byte on every stream and gave a second encoding to reject"; reserving id 19 keeps libp2p streams distinguishable.
- Status: implemented.

**D9. Families vs single protocol with kinds.**
- Main groups protocols into families; branch `raulk/single-protocol` (2026-10-21, `feat!`) removes families: "With one field on the wire, the shared protocols are the intersection of two lists, and everything below the protocol — broadcast's kinds, for example — needs no stack registration"; the stack "cannot impose per-kind queues whose relative priority it cannot know". Known limit kept: "No per-protocol limits ... one protocol that opens many streams can use up the pool and starve the others."
- Status: unmerged as of 2026-11-18.

**D10. Unidirectional streams; one stream per chunk.**
- Why: uni streams avoid simultaneous-open tie-breaks (control and broadcast handshakes); per-chunk streams "mimic HTTP/3", give "better parallelization and flow control", and let a receiver cancel after the header. "Ephemeral streams are cheap in QUIC."
- Consequence: libp2p's default 5 uni-stream limit broke broadcast; raised to 256 (Interop) and 16384 (Shadow). Status: implemented.

**D11. Back-pressure only through QUIC credit; no overload signalling.**
- Why: an overload code "would tell the peer how loaded the receiver is" and a reset "would ... hand the peer credit to open more streams". Removed: `Overloaded` code, capacity advertisements, per-peer chunk caps, held-chunk registry.
- Consequences: no per-protocol fairness; slow protocol can starve others on the same connection. Status: implemented.

**D12. Strict versioning: no extension points; reject unknown frames and fields.**
- Options: RFC 9170 / HTTP/3 "grease and ignore unknown"; strict.
- Why: "a new application protocol name already tells each peer which version the other speaks"; "Tolerance would let a mismatched peer continue with a half-understood exchange, while a violation fails fast." Departure from RFC 9170 acknowledged.
- Status: implemented. Exception: `Handshake.version` > 1 is accepted as 1.

**D13. Identity: libp2p certificate + secp256k1 only; identity from TLS, record only adds endpoints.**
- Options: app-layer `peer_id` claim (original), devp2p-style ENR id-proof via TLS exporter (fjl's devp2p PR #276), libp2p certificate (chosen).
- Why: interop with stock libp2p; a record "proves who made it, not that its sender holds the connection's TLS key". sukunrt asked in issue #19 whether to merge with devp2p PR #276 and whether the client peer ID needs verifying at all; unresolved.
- Status: implemented.

**D14. Duplicate-connection rule: lower peer ID's dial wins; same direction newer wins.**
- Why: both sides must compute the same answer; first-arrival fails under simultaneous dial. Consequence: re-dial churn; stale view after restart, fixed by a stable stateless-reset key. Status: implemented.

**D15. Session completion by stream-reset code, before decoding.**
- Why: decode failure is non-recoverable; a reset "cannot queue behind routing updates"; completed peers stay as chunk sources. Status: implemented.

**D16. License: LGPLv3 for code; specs license undecided.**
- Options: LGPLv3 (chosen 2026-03-31); Apache-2.0 OR MIT (PR #10, closed: "Was trying out a new Claude Code feature. Will create a proper PR later."); CC0 for specs (PR #3, open, "Same as consensus-specs").
- Consequences: ethp2p-rs went clean-room ("implementers do not read upstream `.go` files") to justify MIT/Apache; zig-ethp2p kept LGPLv3. Status: LGPLv3.

**D17. Attestations: start with gossipsub partial messages, not a new protocol.**
- Why: "code reuse which gives us most of the benefits" (sukunrt); custom protocol to be estimated later with the `sparse-blobpool` simulator. Status: draft PR #5.

**D18. No connection resumption/0-RTT (for now), although the design leans on it.**
- Design: "warm up connections ... resumed later via 0-RTT". Implementation: "MUST NOT enable session tickets, resumption or 0-RTT, so every connection runs the full certificate check". Status: disabled; design intent unrealised.

---

## 5. Numbers worth quoting

| Number | Context | Source, date |
|---|---|---|
| RS within ~10% of RLNC p90 latency "across all benchmarked message sizes" | Shadow sims, RS with bitmaps/emit planner vs RLNC | `003` intro, 2026-03-29 |
| 250 nodes, 3 × 100 KiB: RS 16+16 p50 3.1 s / p99 6.0 s vs gossipsub 8.1 s / 22.8 s | simnet, ring topology degree 4, 25-75 ms links, 50 Mbps | PR #27 body, 2026-10-16 |
| 500 nodes, 1 × 2 MiB: RS p50 29.3 s / p99 57.9 s vs gossipsub 2 min 03 s / 4 min 05 s | same simnet ring setup | PR #27 |
| 1000 nodes, 1 × 1 MiB: RS p50 39.1 s / p99 1 min 17 s, 999/999 delivered | same | PR #27 |
| Broadcast dispatch benchmark: 63.5-66.9 k ns/op at 50-peer fanout; chunk throughput 1,673 ns/op; 307 allocs/op | `go test ./broadcast -bench=.` | PR #27 |
| 8 parallel broadcasts delivered nothing at libp2p's 5 uni-stream limit; 0.31 s at 256 | stream-limit rationale | `01-transport_01-quic-and-tls.md` |
| 10k ENRs ≈ 7-9 MiB | full network view feasibility | `001` Peering |
| Topic names = 27% of attestation data (`001`); "190B attestations with 25% topic overhead" (Cambridge summary) | motivation | 2026 / 2025-10 |
| IHAVE/IWANT receive bandwidth "almost as much as" attestation payload; IHAVE to 25% of peers at 20 B per message ID | motivation | `draft-committee-attestation.md`, 2026-04 |
| Partial-message attestations: ½ bandwidth, ~30% lower latency, ~50% with larger topics | 512-node mesh simulation | PR #5 comment, 2026-04-07 |
| 1M validators, 128 committees: ~12.5 MB per beacon node per round, ~4 s at 25 Mbps | attestation back-of-envelope | `draft-attestation-propagation.md` |
| RLNC overhead: 31-byte packing → ~3% larger chunk data; 32 bytes per coefficient | Ristretto255 | `004` §2 |
| 2 MiB at 16 KiB chunks → k=128, n=256; RS preamble ≈ 8.7 KB | derived from code | `broadcast/rs/types.go` |
| k=128: 256 KiB payload → 2 KiB chunks | example | `005-integration-v2.md` |
| Sim bandwidths: regular 50/50 Mbps, origin 50 up/100 down, super nodes 1024/1024 | topology | `sim/README.md` |

Caveat for authors: the PR #27 numbers come from a ring topology of degree 4 (a worst case for multi-hop latency), so absolute latencies (tens of seconds) are not comparable with mainnet; only the RS/gossipsub ratio (≈2.6x at p50 for 100 KiB, ≈4.2x for 2 MiB) is meaningful. External published Shadow results (realistic topologies) are listed in section 5b.

---

## 6. Open questions and live debates

1. **Chunk authentication for execution payloads** — bid in preamble vs reference; bid must commit to the payload body (bid format change?); builder signature cost per chunk; Merkle alternative (`06-adoption`, issue #12).
2. **Session lifetime vs slot deadlines** — TTL is 5 min; slot-bound disposal and "what happens to a session whose payload misses the attestation deadline" are open (`002` §9, `06-adoption` Q6).
3. **Admission control / DoS** — unbounded relay sessions per subscribed peer except TTL; 64 MiB pinning per session; unauthenticated preambles; false routing and false `Reconstructed` (`03-broadcast/01` Failure modes).
4. **Optimal RS parameters** as a function of size and network: "an open empirical question" (`003` §8).
5. **Coexistence with gossipsub** — same topic replacement, parallel topic, fallback; mixed fleets (`06-adoption` Q5). Lean clients currently run both in parallel and dedup at the consensus layer.
6. **Families vs single protocol** (branch pending) and per-protocol stream-credit fairness ("No per-protocol limits ... known limit").
7. **Identity/handshake convergence with the EL** — sukunrt: "Can we merge both these connection handshakes?" (ethp2p issue #19 → devp2p PR #276); netspecs unification (issue #12).
8. **Spec licence** (CC0 PR #3 open) and the code licence's effect on ports.
9. **Leopard RS specification** for non-Go implementations (issue #7).
10. **Datagram priority vs streams** and first consumer (`01-transport_05` open questions).
11. **Privacy vs latency** — "should we revert to more transparent communication ... or should the backpressure degrade the chain too as long as liveness is not threatened?" (`001` Privacy).
12. **PQ** — nothing specified; the need for a PQ identity/authentication scheme compatible with libp2p's certificate format is unaddressed.

(Section 6b adds debates found in forums, calls and Discord.)

---

## 7. Terms

- **ethp2p**: Ethereum-specific p2p stack in Go (`ethp2p/ethp2p`); also, confusingly, the title of fjl's EL QUIC transport draft (devp2p PR #276).
- **minp2p**: intermediate plan (issue #19) for a minimal libp2p-wire-compatible stack; superseded by the shared-connection design. **EP2P**: Cambridge-talk name for the fully Ethereum-specific end state.
- **View**: one stack's use of a QUIC connection; an `ethp2p_0` connection has an ethp2p view and a libp2p view.
- **ALPN `ethp2p_0`**: TLS application protocol name meaning "this connection carries both stacks".
- **Legacy peer**: a peer that negotiated `libp2p`; no ethp2p view.
- **Stream header / selector**: the uvarint(s) at the start of every ethp2p stream naming its protocol (and family on main).
- **Family**: (main only) a group of protocols announced together; broadcast is family 1.
- **Kind**: (single-protocol branch) broadcast's own uvarint after the header: control 1, session 2, chunk 3.
- **Frame**: `uvarint(type) || uvarint(len) || payload` unit on a stream.
- **Outcome code**: QUIC application error code `value<<1 | namespace`; stack vs protocol namespace.
- **HELLO / GOAWAY**: control-protocol frames announcing protocols (+ ENR) and the reason for closing a view.
- **Classification**: first-byte test (`0x13` = libp2p) deciding which stack owns an incoming stream.
- **Stream credit**: QUIC `MAX_STREAMS` allowance; ethp2p's only back-pressure mechanism.
- **Channel**: subscription unit bound to one object type and one coding scheme.
- **Object / message**: one item published on a channel, `(channel, object_id)`.
- **Session**: per-object, per-node broadcast state with explicit open/close; **origin** vs **relay** roles.
- **Preamble**: session metadata from the origin (coding params, hashes) carried in `Sess.Open`.
- **Routing update / havelist**: strategy-specific inventory advertisement (RS bitmap, RLNC have-list).
- **Strategy / Scheme**: per-session coding logic / per-channel factory.
- **Verdict**: per-chunk classification (Accepted, Redundant, Decoding, Surplus, Invalid, Pending).
- **Dedup group / handle**: shared cancellation context for concurrent reads of an equivalent chunk.
- **Parked stream**: chunk stream that arrived before its session's `OPEN`, held unread.
- **Shard**: RS chunk with index 0..n−1 (data < k, parity ≥ k).
- **Systematic code**: first k shards are the raw data.
- **Coupon-collector effect**: with non-recoding relays, later arrivals are increasingly duplicates, so the last shards dominate completion time.
- **Emit planner**: RS min-heap ordering shards by allocation count with a Fibonacci-hash tie-break.
- **Allocation count / forward count / forward multiplier**: RS counters for sends started, successful relay sends, and the per-shard relay cap.
- **Bitmap threshold**: % of shards held before a node starts sending bitmaps (default 50).
- **Leopard**: FFT-based RS algorithm (catid/leopard) used by klauspost/reedsolomon for ≥ 256 shards.
- **RLNC**: random linear network coding; relays send random linear combinations.
- **Generation / basis / rank / coefficient vector / recoding**: RLNC partition, independent set held, its size, the combination weights, producing fresh combinations.
- **Interaction count bound**: RLNC rule stopping sends to a peer once interactions reach the node's rank.
- **Ristretto255**: prime-order group over Curve25519; its scalar field is RLNC's field here.
- **Homomorphic commitment**: commitment (KZG, Pedersen) that lets a linear combination of chunks be verified.
- **Builder-signed chunks**: proposal that the ePBS builder signs every RS chunk.
- **Partial messages**: gossipsub extension letting peers exchange parts of a message plus metadata bitmaps.
- **Shadow / simnet**: discrete-event multi-process simulator / in-process deterministic Go simulator.
- **`.bctrace`**: ethp2p's NDJSON trace format for netviz.
- **Supernode**: (design) peer promoted locally for high measured quality; an optimisation layer, not required.
- **Duty-aware peering**: (design) peer tables built from upcoming validator duties.
- **Latency tiers**: (design) inner 0-60 ms, mid 60-120 ms, outer 120 ms+ RTT classes for forwarding order.
- **Rateless code (R10)**: fountain code producing unbounded output; proposed with attestation-rate feedback.
- **EIP-7870**: hardware and bandwidth recommendations that bound ethp2p's design.
- **X25519MLKEM768**: hybrid classical+ML-KEM TLS key-exchange group, default in Go `crypto/tls` since 1.24.

---

## 8. Sources

### Specs and EIPs
- `specs/001-ethp2p.md` — architecture and rationale incl. hidden "MISSING from design doc" comments. https://github.com/ethp2p/ethp2p/blob/main/specs/001-ethp2p.md (raw: `sources/raw/ethp2p/main-specs/001-ethp2p.md`).
- `specs/002-ec-broadcast.md` — broadcast framework (older wire description). Raw copy as above.
- `specs/003-ec-broadcast-rs.md` — RS strategy; source of the "~10% of RLNC p90" claim.
- `specs/004-ec-broadcast-rlnc.md` — RLNC strategy, benchmark only.
- Branch `raulk/site` spec tree (2026-10-21) — the newest, most precise specs: identity, QUIC/TLS, streams, lifecycle, libp2p compat, datagrams, control, broadcast framework/protocol, RS, RLNC, execution payloads, legacy peers. `sources/raw/ethp2p/site-branch-specs/`.
- Branch drafts: `005-integration.md`, `005-integration-v2.md` (execution payloads; branch `raulk/quic-dispatch-accepter`), `draft-committee-attestation.md`, `draft-attestation-propagation.md` (branch `sukun/attestation-broadcast`). `sources/raw/ethp2p/branch-drafts/`.
- consensus-specs PR #5330 "Mandate QUIC as primary transport" (wemeetagain, merged 2026-07-06). https://github.com/ethereum/consensus-specs/pull/5330
- devp2p PR #276 "quic.md: add initial draft of QUIC transport" titled "ethp2p QUIC transport" (fjl, 2026-07-23, open). `sources/raw/ethp2p/other-impls/devp2p_pr276_ethp2p-quic-transport_fjl.md`.
- EIP-7870 (hardware/bandwidth), EIP-778 (ENR) — referenced constraints.

### Repositories
- https://github.com/ethp2p/ethp2p — Go reference; commits, PRs #1-#29, issues #7, #12, #19, #20. Clone: `sources/_clones/ethp2p` (+ fetched branches).
- https://github.com/blockblaz/zig-ethp2p — Zig port (zquic), v0.1.0 2026-07-14; RS, discv5, RTT tiers; old wire format. README in `other-impls/`.
- https://github.com/lambdaclass/ethp2p-rs — clean-room Rust port (quinn), slices 1-6 done; ethlambda plan. Files in `other-impls/`.
- https://github.com/blockblaz/zeam — `pkgs/network/src/ethp2p_broadcast.zig` experimental adapter.
- https://github.com/lambdaclass/ethlambda — README roadmap item.
- https://github.com/libp2p/unified-testing — description "Unified interoperability and scaling testing, observability framework for libp2p, ethp2p implementations"; as of 2026-11-17 has no ethp2p test suite (only transport, perf, hole-punch, kad-dht).
- ethp2p org tools: `afferent`, `xray`, `netviz`, `notebooks`, `eth-slot-analysis`, `attsim`, `dasmon`.

### Forum posts, papers, talks, call notes, Discord
See section 8b (from the helper file) and `sources/notes/_ethp2p_external.md`.
- Lean Week Cambridge 2025 summaries pq1-15, pq1-16 (leanEthereum/pm). `sources/raw/ethp2p/lean/`.

---

## 9. Not verified

- **"Within ~10% of RLNC's p90"**: stated in `003` without data, configs or plots; no result files are in the repo; the RLNC implementation is private. Treat as an author claim.
- **Hybrid PQ key exchange by default**: inferred from Go `crypto/tls` defaults (Go ≥ 1.24) and the absence of `CurvePreferences` in `transport/handshake.go`; not stated by the authors and not tested; quic-go version behaviour not checked.
- **zeam / ethlambda status**: zeam's adapter is in code (2026-07 snapshot); ethlambda's integration is a plan plus a README line, and zeam's header says it "mirrors ethlambda's `Ethp2pBroadcast`" — whether ethlambda merged code could not be confirmed (GitHub search rate-limited).
- **Spec vs code conflicts**: `002` describes a `Protocol` enum selector, 4-byte length frames, `peer_id` in Handshake, `topics` field names and `Reconstructed` = `0x01`; current code uses uvarint selectors/frames, no `peer_id`, `channels`, `object_id`, and `Reconstructed` = protocol value 1 = wire `0x03`. The site-branch specs match the code (except families vs protocols, which match the unmerged single-protocol branch).
- The Cambridge talk summaries are labelled "generated in part with the help of AI" by leanEthereum/pm.
- `rs_500_trace_2.yaml` says 500 nodes in its name/description but sets `num_nodes: 100`.

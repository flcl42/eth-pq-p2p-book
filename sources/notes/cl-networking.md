# Consensus-layer (beacon chain) networking: the specification today and how it got there

## 1. Scope

The libp2p-based networking of Ethereum's consensus layer as specified in `ethereum/consensus-specs` at commit
`2ea9d96` (2026-11-17), forks phase0 through Fulu (live on mainnet), Gloas (specified, not scheduled), Heze and the
`_features` drafts. It covers the transport/security/muxer stack, gossipsub mechanics and Ethereum's parameters, every gossip
topic and req/resp protocol per fork, discv5/ENR use, attestation subnets and aggregation, and the "Design decision
rationale" section of the phase0 spec. Data availability (blobs, PeerDAS columns) is mentioned only for context.
The Discord-based history of the same decisions is in `sources/notes/discord-cl-networking.md` (cited below as
"discord notes DR-n"); this file concentrates on spec text, exact parameters and measurements. Research date: 2026-11-18.

Clones used: `sources/_clones/consensus-specs` (commit `2ea9d96a`, 2026-11-17) and `sources/_clones/libp2p-specs`
(commit `c750236d`, 2026-10-09). Copies of the specs are in `sources/raw/cl-networking/` (`cs-<fork>-p2p-interface.md`,
`cs-*-validator.md`, `cs-configs-mainnet.yaml`, `libp2p-gossipsub-v1.*.md`, `libp2p-partial-messages.md`, `libp2p-pr-*.md`).

## 2. Timeline

Fork dates are from the comments in `configs/mainnet.yaml` (`sources/raw/cl-networking/cs-configs-mainnet.yaml`); PR dates
from `gh pr view` on 2026-11-18. Earlier history (2018-2020 Discord and call discussions) is in the discord notes.

| Date | Event | Source |
|---|---|---|
| 2019-08-05 | Unified "Ethereum 2.0 Networking Specification" merged (libp2p, gossipsub, req/resp, rationale section); Lighthouse, Nimbus, Protocol Labs | consensus-specs PR #1328 (`raw/discord-cl-networking/cs-pr-1328.md`) |
| 2020-03-12 | gossipsub v1.0 spec revision r2 | `libp2p-specs/pubsub/gossipsub/gossipsub-v1.0.md` header |
| 2020-07-06 | GossipSub v1.1 paper (Vyzovitis et al.) | arXiv 2007.02754 |
| 2020-12-01 | Beacon chain genesis (phase0): `/meshsub/1.1.0`, 64 attestation subnets, random per-validator subnet subscriptions, TCP + Noise + mplex | phase0 spec v1.0.0; config `MIN_GENESIS_TIME` 1606824000 (2020-12-01 12:00 UTC, lower bound on genesis time) |
| 2021-10-27 | Altair (epoch 74240): sync committee topics, topic-including message-id, req/resp v2 with context bytes, `syncnets` | config; Altair p2p |
| 2021-12-14 | gossipsub v1.1 spec r8 | libp2p v1.1 header |
| 2022-09-06 | Bellatrix (epoch 144896): max gossip/RPC size 1 MiB → 10 MiB | config; Bellatrix p2p rationale |
| 2023-04-12 | Capella (epoch 194048): `bls_to_execution_change` topic | config |
| 2023-05-10 | Deterministic per-node subnet backbone (`SUBNETS_PER_NODE` 2) merged | consensus-specs PR #3312 |
| 2024-03-13 | Deneb (epoch 269568): blob sidecar topics (6), blob req/resp, `MAX_REQUEST_BLOCKS_DENEB` 128, attestation window = current/previous epoch (EIP-7045) | config; Deneb p2p |
| 2024-05-15 | gossipsub v1.2 (IDONTWANT) merged in libp2p specs | libp2p PR #548 |
| 2024-08-05 | "Deprecate mplex" PR opened (still open) | consensus-specs PR #3866 |
| 2024-10-31 | `SingleAttestation` network type merged | consensus-specs PR #3900 |
| 2024-12-02 | `quic`/`quic6` ENR entries merged | consensus-specs PR #3644 |
| 2025-01-09 | `MAX_PAYLOAD_SIZE` unifies gossip/RPC limits | consensus-specs PR #4045 |
| 2025-02-25 | mplex deprecated in libp2p specs | libp2p commit `17f4088` |
| 2025-05-07 | Electra/Pectra (epoch 364032): `SingleAttestation`, single-committee aggregates (EIP-7549), 9 blob subnets | config; Electra p2p |
| 2025-06-11 | BPO-aware fork digest and `nfd` ENR entry merged | consensus-specs PR #4354 |
| 2025-08-11 | Slot deadlines as basis points (`ATTESTATION_DUE_BPS` etc.) | consensus-specs PR #4476 |
| 2025-08-15 | gossipsub v1.3 extensions control message merged | libp2p PR #684 |
| 2025-12-03 | Fulu (epoch 411392): PeerDAS columns (128 subnets), `cgc`, `nfd`, Status v2, MetaData v3 | config; Fulu p2p |
| 2025-12-09 / 2026-01-07 | BPO forks: max blobs 15 (epoch 412672) and 21 (epoch 419072); topic digests change | config `BLOB_SCHEDULE` |
| 2026-02-26 | Partial messages extension merged in libp2p specs | libp2p PR #685 |
| 2026-03-25 | Cell dissemination via partial messages in consensus-specs | consensus-specs PR #4558 |
| 2026-05-11 | `beacon_blocks_by_head/1` added (Fulu file) | consensus-specs PR #5181 |
| 2026-05-12 / 07-31 / 09-21 | Executable gossip validation functions for Electra / Gloas / Heze | consensus-specs PRs #5238, #5294, #5605 |
| 2026-06-02 | 6-second slots PR (EIP-7782) closed unmerged | consensus-specs PR #4484 |
| 2026-07-06 | QUIC mandated as primary transport | consensus-specs PR #5330 |
| 2026-10-09 | SPREAD experimental gossipsub extension merged | libp2p PR #726 |
| 2026-10-28 | Electra attestation subnet computed from `committee_index` (spec fix) | consensus-specs PR #5768 |
| 2026-11-17 | Spec snapshot used here; Gloas (ePBS) and Heze (FOCIL) specified, `GLOAS_FORK_EPOCH` unset | consensus-specs `2ea9d96` |

## 3. How it works

### 3.1 The stack (phase0 `p2p-interface.md` §Network fundamentals, current text)

| Layer | Spec requirement today | Source |
|---|---|---|
| Transport | "All implementations MUST support the QUIC (UDP) libp2p transport and the TCP libp2p transport." "QUIC is the primary transport. When a peer is reachable over both TCP and QUIC, clients SHOULD prioritise peer's QUIC addresses." Listening on IPv4 or IPv6 (at least one); MUST be able to dial both. | phase0 §Transport |
| Reachability | "All listening endpoints must be publicly dialable, and thus not rely on libp2p circuit relay, AutoNAT, or AutoRelay facilities." NATed nodes MUST configure port forwarding. | phase0 §Transport |
| Security on QUIC | TLS 1.3 per the libp2p TLS spec (self-signed cert, libp2p extension OID `1.3.6.1.4.1.53594.1.1`, ALPN `"libp2p"`). | phase0 §Encryption and identification; `libp2p-specs/tls/tls.md` |
| Security on TCP | libp2p-noise, `XX` pattern, `secp256k1` identities; protocol name `Noise_XX_25519_ChaChaPoly_SHA256`, protocol id `/noise`. | phase0 §Encryption; `libp2p-specs/noise/README.md` |
| Negotiation | multistream-select 1.0 (`/multistream/1.0.0`) MUST; "multiselect 2.0" MAY "when the specification solidifies" (it never did; see 3.12). Exact-equality matching of protocol IDs. | phase0 §Protocol negotiation |
| Multiplexing (TCP only) | "Clients that support the TCP transport MUST support mplex and MAY support yamux. If both are supported by the client, yamux MUST take precedence during negotiation." Protocol IDs `/mplex/6.7.0`, `/yamux/1.0.0`. | phase0 §Multiplexing |
| Identity | secp256k1 key, the same key as the discv5 node key; ENR MUST carry "The compressed secp256k1 publickey, 33 bytes". libp2p peer ID = identity multihash of the protobuf `PublicKey{Type=Secp256k1, Data=33 bytes}` (37 bytes, <= 42 so no hashing), text form starts `16Uiu2HA...`. | phase0 §ENR structure; `libp2p-specs/peer-ids/peer-ids.md` |

Notes on the stack text:

- The spec text still says mplex is MUST for TCP, although libp2p deprecated mplex on 2025-02-25 (commit `17f4088` in
  libp2p/specs: "**mplex is deprecated** for applications requiring resiliency and liveness. Users should **prefer QUIC or
  Yamux**"). The rationale section ("Why are we using mplex/yamux?") still describes mplex as the simple fallback. In
  practice clients moved to yamux (discord notes DR-4). Record as a spec/practice gap (section 9).
- QUIC was promoted from optional to primary in the current text; the rationale says: "When this networking specification
  was first written, the QUIC standard was not yet finalized (working draft 22 at the time) ... TCP was therefore mandated as
  the baseline ... QUIC has since been standardized as RFC 9000 ... It is therefore now the primary transport, with TCP
  retained as a fallback" (phase0 §Why is QUIC the primary transport?).
- libp2p spec details used by the CL stack (from `libp2p-specs`, see `sources/raw/cl-networking/libp2p-*`):
  - Noise XX: `-> e` / `<- e, ee, s, es` / `-> s, se`; payload `NoiseHandshakePayload { identity_key = 1; identity_sig = 2;
    extensions = 4 }`, `identity_sig` signs `"noise-libp2p-static-key:" || noise_static_pubkey`. Frames: 2-byte big-endian
    length, max 65535 bytes, 16-byte Poly1305 tag. `NoiseExtensions.stream_muxers = 2` allows inlined muxer negotiation
    (`connections/inlined-muxer-negotiation.md`).
  - yamux: 12-byte header (version 8b, type 8b, flags 16b, stream id 32b, length 32b), initial per-stream window 256 KiB,
    stream open is 0-RTT (data can follow SYN).
  - mplex: uvarint header (`flag = header & 0x07`, `id = header >> 3`), uvarint length, no per-stream flow control.
  - QUIC: `/quic-v1` = RFC 9000, ALPN `"libp2p"`, TLS 1.3 inside, native streams; libp2p QUIC spec: "a single
    network-roundtrip" handshake.
  - multistream-select: each message is uvarint length + UTF-8 + `\n`; the dialer SHOULD pipeline
    `/multistream/1.0.0\n` and the protocol proposal in one packet; the listener echoes or replies `na`.
  - identify: `/ipfs/id/1.0.0` and `/ipfs/id/push/1.0.0` (fields `protocolVersion`, `agentVersion`, `publicKey`,
    `listenAddrs`, `observedAddr`, `protocols`). The CL spec does not mandate identify; clients use it in practice.

**Connection setup cost (derivation from the component specs; not a spec statement).** Dialer-side round trips before the
first gossipsub/req-resp byte can be sent:

| Path | Steps | ~RTT |
|---|---|---|
| TCP + mss(`/noise`) + Noise XX + mss(`/yamux/1.0.0`) + mss(stream protocol) | 1 + 1 + ~1 (dialer may send right after msg 3) + 1 + 1 | ~5 |
| same, muxer inlined in Noise extensions | one mss round trip saved | ~4 |
| QUIC v1 (TLS 1.3 + ALPN, native streams) + mss(stream protocol) | 1 + 1 | ~2 |

Bytes (derivation): a classical Noise XX handshake with empty payloads is 32 + 96 + 64 bytes plus 2-byte prefixes; with
the secp256k1 identity payload (37-byte key protobuf + ~71-byte DER ECDSA signature + protobuf tags) each of messages 2
and 3 grows by ~110-120 bytes, so the whole XX exchange is roughly 400-450 bytes; libp2p's TLS design notes say an ECDSA
TLS 1.3 handshake is "less than 900 bytes" (`libp2p-specs/tls/design considerations.md`). Then every new stream costs a
multistream-select exchange (~20-60 bytes each way: `/multistream/1.0.0\n` is 20 bytes with its length byte, plus the
protocol id, e.g. `/eth2/beacon_chain/req/status/2/ssz_snappy\n`). After connecting, the CL application handshake is one
`Status` req/resp (dialer MUST send it) and usually a `GetMetaData`, plus gossipsub subscription exchange (one
`SubOpts` per topic, i.e. ~70+ topics on Fulu for a node subscribed to its attestation, sync and column subnets).
Comparison point for the PQ chapter: libp2p PR #727 (hybrid X25519+ML-KEM-768 Noise, open) adds ~2.3 KB (1184-byte
encapsulation key + 1088-byte ciphertext + tag) without extra round trips; PR #710 (ML-DSA peer identities, open)
estimates "XXhfs + ML-DSA-65 both sides ~9,400 B" against "~500 B" classical (`raw/cl-networking/libp2p-pr-727.md`,
`libp2p-pr-710.md`).

### 3.2 Gossipsub mechanics (libp2p specs) and Ethereum's parameters

Ethereum requirement: "Clients MUST support the gossipsub v1 libp2p Protocol including the gossipsub v1.1 extension.
**Protocol ID:** `/meshsub/1.1.0`" (phase0 §The gossip domain). No later CL fork file raises the mandated protocol ID;
gossipsub v1.2 (`/meshsub/1.2.0`, IDONTWANT) is implemented by all five CL libp2p stacks (`libp2p-specs/pubsub/gossipsub/
implementation-status.md`: Go, Rust, JS, Nim, Java "✅") and negotiated opportunistically, but is not mandated by the CL spec.

**Router state** (gossipsub v1.0 §Router State): `peers.gossipsub[topic]`, `mesh[topic]` (full-message peers),
`fanout[topic]` (peers used for topics we publish to but are not subscribed to), `mcache` (message cache, a sliding window of
`mcache_len` history windows shifted every heartbeat), `seen` (timed cache of message ids used for dedup and to decide whether
to answer an `IHAVE` with `IWANT`).

**Control messages** (protobuf, v1.0 + v1.1 + v1.2):
```
message ControlMessage { repeated ControlIHave ihave = 1; repeated ControlIWant iwant = 2;
  repeated ControlGraft graft = 3; repeated ControlPrune prune = 4; repeated ControlIDontWant idontwant = 5;
  optional ControlExtensions extensions = 6; /* v1.3 */ }
message ControlIHave { optional string topicID = 1; repeated bytes messageIDs = 2; }
message ControlIWant { repeated bytes messageIDs = 1; }
message ControlGraft { optional string topicID = 1; }
message ControlPrune { optional string topicID = 1; repeated PeerInfo peers = 2; optional uint64 backoff = 3; }
message ControlIDontWant { repeated bytes messageIDs = 1; }
```
- `GRAFT`: "informs a peer that it has been added to the local router's mesh view"; mesh links are symmetric.
- `PRUNE`: removes the sender from the receiver's mesh; v1.1 adds a backoff (recommended 1 minute; a GRAFT during backoff
  is answered with PRUNE and penalised via P₇) and optional peer exchange (PX) of signed peer records.
- `IHAVE`: gossip of recent message ids to non-mesh peers; `IWANT`: request for ids not in `seen`; served from `mcache`.
- `IDONTWANT` (v1.2): on receiving the first copy of a message a node "immediately broadcasts (not queue for later
  piggybacking) `IDONTWANT` with the `messageId` to all its mesh peers", possibly before validation; the receiver keeps a
  per-peer `dont_send_message_ids` set and MUST skip those peers when relaying. Parameter `max_idontwant_messages`
  ("Reasonable Default" literally `???`). Recommended "for messages of a larger size".

**Heartbeat** (every `heartbeat_interval`): (1) mesh maintenance: if `|mesh| < D_low` graft `D - |mesh|` peers; if
`|mesh| > D_high` prune down to `D` (v1.1: keep the best `D_score` by score, rest random, at least `D_out` outbound);
v1.1 drops negative-score peers; (2) fanout maintenance: drop topics not published to within `fanout_ttl`, top up to `D`;
(3) gossip emission: send `IHAVE` with the ids from the last `mcache_gossip` windows to `max(D_lazy, GossipFactor × eligible
peers)` non-mesh peers above `GossipThreshold`; then `mcache.shift()`. v1.1 adds opportunistic grafting (recommended every
1 minute, graft 2 peers whose score is above the median if the median mesh score is below `OpportunisticGraftThreshold`).

**Publishing and forwarding.** Forward a validated, unseen message to all mesh peers (minus the sender, minus IDONTWANT
peers). Publish own message to mesh (or fanout if not subscribed). v1.1 *flood publishing* (default `FloodPublish = true`)
sends own messages "to all connected peers with a score above a publish threshold", stated rationale: "to counter eclipse
attacks and ensure that a newly published message from an honest node will reach all connected honest nodes". Ethereum
clients disable or limit flood publish for large messages (blocks) because of upload bursts (discord notes DR-14).

**Ethereum's parameters** (phase0 §The gossip domain, values unchanged since 2020 except `seen_ttl`'s expression):

| Parameter | libp2p default (v1.0) | Ethereum | Rationale given in phase0 §Why are these specific gossip parameters chosen? |
|---|---|---|---|
| `D` | 6 | **8** | "recommended defaults" (the text says this for D/D_low/D_high/D_lazy even though D and D_low differ from the libp2p defaults; see section 9) |
| `D_low` | 4 | **6** | idem |
| `D_high` | 12 | **12** | idem |
| `D_lazy` | `D` | **6** | idem |
| `heartbeat_interval` | 1 s | **0.7 s** | "recommended for the beacon chain in the GossipSub evaluation report by Protocol Labs" |
| `fanout_ttl` | 60 s | **60 s** | "Fanout is primarily used by committees publishing attestations to subnets. This happens once per epoch per validator and the subnet changes each epoch so there is little to gain" from increasing it |
| `mcache_len` | 5 | **6** | "increase by one to ensure that mcache is around for long enough for `IWANT`s to respond to `IHAVE`s in the context of the shorter `heartbeat_interval`"; should be at least 3 (~2 s) more than `mcache_gossip` |
| `mcache_gossip` | 3 | **3** | default; "can be increased to 5 or 6 (~4 seconds) if gossip times are longer than expected" |
| `seen_ttl` | 2 min | **`milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)`** = 768 s on mainnet | "Attestation gossip validity is bounded by an epoch, so this is the safe max bound." |

With `heartbeat_interval` 0.7 s, `mcache_gossip` 3 means ids are gossiped for ~2.1 s and full messages are retained for IWANT
for 6 × 0.7 = 4.2 s. The v1.1 scoring parameters are explicitly not specified: "These are currently under investigation and
will be specified and released to mainnet when they are ready" (phase0). In practice each client ships its own score
parameters (Lighthouse's were derived from a write-up by Sigma Prime; discord notes DR-13).

**Gossipsub v1.1 peer score** (`gossipsub-v1.1.md` §The Score Function):
```
Score(p) = TopicCap(Σ_t t_i·(w1·P1 + w2·P2 + w3·P3 + w3b·P3b + w4·P4)) + w5·P5 + w6·P6 + w7·P7
```
- P1 time in mesh (`meshTime / TimeInMeshQuantum`, capped at `TimeInMeshCap`; small positive weight).
- P2 first message deliveries (counter capped at `FirstMessageDeliveriesCap`; positive).
- P3 mesh message delivery rate: after `MeshMessageDeliveriesActivation`, if deliveries < `MeshMessageDeliveriesThreshold`,
  value = deficit² (negative weight); "near-first" deliveries within `MeshMessageDeliveryWindow` ("e.g. 1-5 ms") count.
- P3b mesh failure penalty: sticky deficit² applied at prune time.
- P4 invalid messages: counter² (negative); incremented by `REJECT` validation results.
- P5 application-specific; P6 IP colocation: surplus² above `IPColocationFactorThreshold`; P7 behavioural penalty
  (e.g. GRAFT during backoff, broken IHAVE promises): counter², decaying via `BehaviourPenaltyDecay`.
- Counters decay every `DecayInterval` by per-counter factors; values below `DecayToZero` become 0; scores are retained
  for `RetainScore` after disconnect.
- Thresholds: `0` (below: pruned, no PX), `GossipThreshold` (< 0: no gossip to/from), `PublishThreshold` (<= gossip
  threshold: no flood publish to), `GraylistThreshold` (< publish threshold: all RPCs ignored), `AcceptPXThreshold`
  (>= 0), `OpportunisticGraftThreshold` (>= 0). The libp2p spec gives no default values ("Guidelines for Tuning: TBD").
- Other v1.1 mechanisms: `D_out` (outbound quota; "2 for a D of 6"; must be < `D_lo` and <= D/2), `D_score`
  ("4 or 5 for a D of 6"), `GossipFactor` 0.25, `PruneBackoff` 1 minute, `UnsubscribeBackoff` 10 seconds, explicit
  peering, IWANT/IHAVE spam limits (names left to implementations).

**Validation results** (phase0 §Topics and messages; v1.1 §Extended Validators): for every topic the spec lists ordered
conditions each prefixed `[IGNORE]` or `[REJECT]`. All pass → `ACCEPT` (deliver and forward). `REJECT` → drop and
"trigger the P₄ penalty". `IGNORE` → "neither delivered nor forwarded ... does not trigger the P₄ penalty" (the libp2p
spec's own motivating example: "duplicate beacon messages or while an application is syncing its blockchain").
Since late 2025 the phase0 spec expresses these as executable functions (`validate_beacon_block_gossip(seen, store, ...)`
raising `GossipIgnore`/`GossipReject`) with an explicit `Seen` dataclass (`proposer_slots`, `aggregator_epochs`,
`aggregate_data_roots`, `voluntary_exit_indices`, `proposer_slashing_indices`, `attester_slashing_indices`,
`attestation_validator_epochs`).

**Later gossipsub work** (libp2p, see `raw/cl-networking/libp2p-*`):
- v1.2 IDONTWANT: libp2p PR #548 merged 2024-05-15; PR body cites "~30% traffic reduction and ~3-5% message delivery
  latency reduction" in simulation. Open PR #642 (2024-11-13) allows sending IDONTWANT when *publishing* (for blobs a node
  got from the EL via `engine_getBlobs`), already implemented in Lighthouse and jvm-libp2p.
- v1.3 (`/meshsub/1.3.0`, PR #684 merged 2025-08-15): a one-shot `ControlExtensions` message in the first RPC on a stream
  advertises extensions (`partialMessages = 10`, experimental `testExtension = 6492434`, `spread = 6492435`); "Extensions
  are not negotiated; they describe characteristics of the sending peer."
- Partial messages extension (PR #685 merged 2026-02-26): `PartialMessagesExtension {topicID, groupID, partialMessage,
  partsMetadata}`; `SubOpts.requestsPartial = 3`, `supportsSendingPartial = 4`; built for PeerDAS cells ("32 blob cells in a
  column ... 2KiB rather than 64KiB per column"); used by consensus-specs `fulu/partial-columns/p2p-interface.md`.
- Drafts not merged: gossipsub v2.0 IANNOUNCE/INEED lazy push (#653, draft since 2024-12-14; `D_announce` default 4,
  `timeout` 400 ms), Choke extension (#681, 2025-06-04, deprioritised behind partial messages), PREAMBLE/IMRECEIVING v1.4
  (#654, #706, #720), Topic Streams (#729, per-topic streams to remove head-of-line blocking between topics), Waggle
  (#732, a new pubsub protocol for incrementally reconstructed objects), routing-loop timestamps (#659). Age Manning
  (Lighthouse) closed his "Generalised Gossipsub" #664 on 2025-11-26 saying "we may be moving more towards custom
  implementations for our needs and shifting from gossipsub."
- SPREAD (merged 2026-10-09 as an experimental extension): sender-anonymity dissemination aimed at validator
  deanonymisation; requires `StrictNoSign`.

### 3.3 Topic naming, fork digest, encoding, message id, size limits

- Topic string: `/eth2/ForkDigestValue/Name/Encoding`, e.g. `/eth2/446a7232/beacon_aggregate_and_proof/ssz_snappy`.
  `ForkDigestValue` = lowercase hex, no `0x`, of `compute_fork_digest(genesis_validators_root, epoch)`; "Clients MUST
  reject messages with an unknown topic."
- `compute_fork_digest` (phase0): `compute_fork_data_root(fork_version, genesis_validators_root)[:4]`. Fulu changes it
  (EIP-7892 BPO forks): the digest is XOR-ed with the hash of the current blob parameters (see 3.9).
- Encoding: only `ssz_snappy`, i.e. SSZ then Snappy **block** compression ("Gossip messages remain relatively small (100s
  of bytes to 100s of kilobytes) so basic snappy block compression is used to avoid the additional overhead associated
  with snappy frames"). "Implementations MUST use a single encoding for gossip."
- Message fields: `from` (1), `seqno` (3), `signature` (5), `key` (6) omitted; `StrictNoSign` MUST be applied.
- message-id, exact (phase0): if `message.data` snappy-decompresses,
  `SHA256(MESSAGE_DOMAIN_VALID_SNAPPY + snappy_decompress(message.data))[:20]`, otherwise
  `SHA256(MESSAGE_DOMAIN_INVALID_SNAPPY + message.data)[:20]`, with `MESSAGE_DOMAIN_VALID_SNAPPY = 0x01000000`,
  `MESSAGE_DOMAIN_INVALID_SNAPPY = 0x00000000`. "Clients MUST reject messages with `message-id` sizes other than 20 bytes."
  Altair changes it to also cover the topic (see 3.4).
- Size limits (phase0 §Maximum message sizes, §Gossipsub size limits):
  - `MAX_PAYLOAD_SIZE` = 10 × 2²⁰ = 10,485,760 bytes (uncompressed; PR #4045 "Clarify gossip limits", merged 2025-01-09, "unifies the
    two constants" `GOSSIP_MAX_SIZE` (gossip) and `MAX_CHUNK_SIZE` (req/resp) under `MAX_PAYLOAD_SIZE`; both were 1 MiB at
    phase0 and 10 MiB from Bellatrix).
  - `max_compressed_len(n) = 32 + n + n // 6` (snappy worst case) → 12,233,418 bytes for 10 MiB.
  - `max_message_size() = max(max_compressed_len(MAX_PAYLOAD_SIZE) + 1024, 1024*1024)` → 12,234,442 bytes; the limit on the
    whole encoded `RPCMsg` (control messages included).
  - Uncompressed payload must not exceed `MAX_PAYLOAD_SIZE` "or the type-specific SSZ bound, whichever is lower".
- Timing tolerance: `MAXIMUM_GOSSIP_CLOCK_DISPARITY` = 500 ms, applied by `is_future_slot`, `is_future_epoch`,
  `is_within_slot_range` (inclusive range `[slot, slot + slot_range]` widened by the disparity on both ends).

### 3.4 Gossip topics per fork

Sizes marked "(derived)" are my SSZ arithmetic from the container definitions in `beacon-chain.md`/`validator.md` (uncompressed
SSZ, before snappy and protobuf framing); "bound" values are quoted from the spec. Every topic is additionally capped by
`MAX_PAYLOAD_SIZE` (10 MiB) and its type-specific SSZ bound. "Validation summary" lists the main conditions; the full
ordered lists are in the copied spec files.

| Topic (`Name`) | Since | Message type | Size | Validation summary | Subnets |
|---|---|---|---|---|---|
| `beacon_block` | phase0 (type changes each fork) | `SignedBeaconBlock` | variable; post-Deneb average "~150 KiB/slot" (dapplion, PR #5181 body) | IGNORE: first valid block for (slot, proposer); not future slot (MAY queue); slot > finalized; parent seen (MAY queue). REJECT: parent invalid; proposer index valid; proposer signature valid; slot > parent slot; finalized checkpoint is ancestor; expected proposer (IGNORE + queue if shuffling unavailable). Bellatrix adds execution-payload timestamp check and optimistic-parent rules; Deneb/Electra add KZG commitment count <= limit; Gloas replaces payload checks with bid checks | global |
| `beacon_aggregate_and_proof` | phase0 | `SignedAggregateAndProof` | ~490 B on mainnet today (derived, 384-member committee, Electra layout); Gloas bound `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE` = 16829 | IGNORE: a superset aggregate already seen; first aggregate for (target epoch, aggregator); block seen; slot within range (phase0: `ATTESTATION_PROPAGATION_SLOT_RANGE` 32 slots; Deneb+: not future slot and epoch is current or previous). REJECT: committee index in range; epoch matches target; bits length = committee size; >= 1 participant; `is_aggregator(selection_proof)`; aggregator in committee; selection-proof signature; aggregator signature; aggregate signature; target is ancestor of LMD vote. Electra: `data.index == 0` and exactly one bit in `committee_bits`. Gloas: `data.index` in {0,1} | global |
| `beacon_attestation_{subnet_id}` | phase0 | phase0-Deneb: `Attestation` (exactly one bit); Electra+: `SingleAttestation` | phase0 `Attestation` ~277 B with 384-member committee (derived); `SingleAttestation` = 8+8+128+96 = **240 B** fixed (derived) | IGNORE: block seen (MAY queue); slot in range; first attestation for (target epoch, validator). REJECT: committee index in range; correct subnet; epoch = target; exactly one bit (pre-Electra) / attester is committee member (Electra); bits length; signature; target ancestor. Electra: `data.index == 0`; Gloas: `data.index` in {0,1} (1 = payload present, needs envelope seen and valid) | `ATTESTATION_SUBNET_COUNT` = 64 |
| `voluntary_exit` | phase0 | `SignedVoluntaryExit` | 112 B (derived) | first for validator; epoch not future; not already exiting (IGNORE); active, active >= `SHARD_COMMITTEE_PERIOD` (256 epochs), signature (REJECT); Electra: IGNORE if pending partial withdrawals | global |
| `proposer_slashing` | phase0 | `ProposerSlashing` | 416 B (derived) | first for proposer (IGNORE); same slot, same proposer, different headers, slashable, signatures (REJECT) | global |
| `attester_slashing` | phase0 (type changes in Electra) | `AttesterSlashing` | Gloas bound `MAX_ATTESTER_SLASHING_SIZE` = 2097616 (~2 MiB) | at least one new slashable index (IGNORE); slashable data, valid indexed attestations, >= 1 slashable validator (REJECT) | global |
| `sync_committee_contribution_and_proof` | Altair | `SignedContributionAndProof` | 360 B (derived) | superset seen / first per (slot, aggregator, subcommittee) / current slot (IGNORE); subcommittee index < 4, participants, `is_sync_committee_aggregator`, aggregator in subcommittee, selection proof, aggregator signature, aggregate signature (REJECT) | global |
| `sync_committee_{subnet_id}` | Altair | `SyncCommitteeMessage` | 144 B (derived) | first per (slot, validator, subnet) and current slot (IGNORE); validator index, subnet valid for validator, signature (REJECT) | `SYNC_COMMITTEE_SUBNET_COUNT` = 4 |
| `bls_to_execution_change` | Capella | `SignedBLSToExecutionChange` | 172 B (derived) | first for validator; epoch >= Capella (IGNORE); index valid, has BLS credentials, pubkey matches, signature (REJECT) | global |
| `blob_sidecar_{subnet_id}` | Deneb; deprecated in Fulu | `BlobSidecar` | ~131 KiB (blob 131072 B + proofs/header) | (DA; see other notes) | 6 (Deneb), 9 (Electra) |
| `data_column_sidecar_{subnet_id}` | Fulu | `DataColumnSidecar` | variable | (DA; see other notes) | 128 |
| `execution_payload_bid` | Gloas | `SignedExecutionPayloadBid` | bound 196932 (~192 KiB) | see 3.10 | global |
| `execution_payload` | Gloas | `SignedExecutionPayloadEnvelope` | variable (carries the EL payload) | see 3.10 | global |
| `payload_attestation_message` | Gloas | `PayloadAttestationMessage` | 146 B (derived) | see 3.10 | global |
| `proposer_preferences` | Gloas | `SignedProposerPreferences` | 172 B (derived) | see 3.10 | global |
| `inclusion_list` | Heze (EIP-7805, FOCIL) | `SignedInclusionList` | bound `MAX_SIGNED_INCLUSION_LIST_SIZE` = 41112 | first or second message from the validator (IGNORE, so equivocation is visible); current slot; non-empty; <= `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST` = 8192; includer in committee; signature | global |
| `execution_proof` | `_features/eip8025` (optional execution proofs) | signed proof envelope | bound 4194449 | ENR `eproof` (Uint8) marks proof-aware peers | global |
| `randao_commitment_registration` | `_features/eip8321` (hash-chain RANDAO, PQ motivated) | `SignedRandaoCommitmentRegistration` | - | - | global |

Light-client topics (`light_client_finality_update`, `light_client_optimistic_update`, Altair `light-client/p2p-interface.md`)
exist but are outside this file's scope.

Fork transitions (Altair §Transitioning the gossip, applies to every later fork): nodes subscribe to post-fork topics in
advance; pre-fork, peers publishing on post-fork topics "MAY be scored negatively proportionally to time till fork";
post-fork, publishing on pre-fork topics "MUST NOT be scored negatively"; pre- and post-fork topic variants "share
application-level caches"; "Two epochs after the fork, pre-fork topics SHOULD be unsubscribed from. This is well after
the configured `seen_ttl`." Messages "SHOULD NOT be re-broadcast from one fork to the other."

Message-id since Altair (Altair §Topics and messages): the topic is hashed in:
`SHA256(MESSAGE_DOMAIN_VALID_SNAPPY + uint_to_bytes(Uint64(len(message.topic))) + message.topic + snappy_decompress(message.data))[:20]`
(and the `INVALID` variant over raw data). Electra: "The derivation of the `message-id` remains stable."

### 3.5 Attestation flow end to end

Constants (phase0 preset/config, mainnet): `SLOTS_PER_EPOCH` 32, `SLOT_DURATION_MS` 12000, `MAX_COMMITTEES_PER_SLOT` 64,
`TARGET_COMMITTEE_SIZE` 128, `MAX_VALIDATORS_PER_COMMITTEE` 2048, `ATTESTATION_SUBNET_COUNT` 64,
`TARGET_AGGREGATORS_PER_COMMITTEE` 16, `ATTESTATION_PROPAGATION_SLOT_RANGE` 32, `EPOCHS_PER_SUBNET_SUBSCRIPTION` 256,
`SUBNETS_PER_NODE` 2, `ATTESTATION_SUBNET_EXTRA_BITS` 0.

1. **Committees.** `get_committee_count_per_slot` = `max(1, min(MAX_COMMITTEES_PER_SLOT, active // SLOTS_PER_EPOCH //
   TARGET_COMMITTEE_SIZE))`; every active validator attests once per epoch. Measured on mainnet 2026-11-18 (head slot
   15,682,720, public beacon API, see section 5): 786,795 active validators, 64 committees per slot, committee sizes 384-385.
   64 committees per slot requires >= 32 × 64 × 128 = 262,144 active validators, so mainnet is at the 64 cap and
   committees grow instead.
2. **Lookahead.** Assignments are known one epoch ahead (`get_committee_assignment(state, next_epoch, ...)`); the validator
   computes `subnet_id = compute_subnet_for_attestation(committees_per_slot, slot, committee_index)` =
   `(committees_per_slot × (slot % SLOTS_PER_EPOCH) + committee_index) % ATTESTATION_SUBNET_COUNT`. With 64 committees per
   slot the subnet id equals the committee index, so every subnet carries one committee in every slot.
   It then makes sure it has peers on that subnet (discovery by ENR `attnets`, confirmed by `GetMetaData`). Only an
   aggregator must *subscribe*; a non-aggregator "only needs sufficient number of peers on the topic to be able to publish"
   (phase0 validator §Lookahead) and publishes via gossipsub fanout (`fanout_ttl` 60 s).
3. **Attest.** At the earlier of (a) receiving a valid block for the slot from the expected proposer, (b)
   `get_attestation_due_ms()` = `get_slot_component_duration_ms(ATTESTATION_DUE_BPS)`; with 3333 bps and
   `(bps × SLOT_DURATION_MS + BASIS_POINTS // 2) // BASIS_POINTS` rounding this is **4000 ms** (phase0 `fork-choice.md`).
   Since Electra the message is `SingleAttestation {committee_index, attester_index, data, signature}` (EIP-7549 context,
   consensus-specs PR #3900 "Separate type for unaggregated network attestations", arnetheduck, merged 2024-10-31); before,
   an `Attestation` with a one-bit `aggregation_bits` of committee length. PR #5768 (merged 2026-10-28) fixed the spec text
   to "Use `committee_index` for the attestation subnet in Electra".
4. **Aggregator selection.** `slot_signature = Sign(DOMAIN_SELECTION_PROOF, slot)`;
   `is_aggregator = bytes_to_uint64(sha256(slot_signature)[0:8]) % max(1, len(committee) // TARGET_AGGREGATORS_PER_COMMITTEE) == 0`.
   With 384-member committees, modulo = 24, so the expected number of aggregators is 16 per committee (derived: P(no
   aggregator) = (23/24)^384 ≈ 8 × 10⁻⁸). The selection is private (only the validator can compute its BLS signature) and
   publicly verifiable.
5. **Aggregate.** The aggregator subscribes to its subnet, collects attestations with identical `AttestationData`, ORs the
   bits and `bls.Aggregate`s the signatures, and at `get_aggregate_due_ms()` (6667 bps → **8000 ms**) publishes a
   `SignedAggregateAndProof {message: AggregateAndProof {aggregator_index, aggregate, selection_proof}, signature}` on the
   global `beacon_aggregate_and_proof` topic. Electra network aggregates carry exactly one committee (`committee_bits` with
   one bit); the proposer merges per-committee aggregates with equal data into an on-chain aggregate with
   `compute_on_chain_aggregate` (Electra validator.md); `MAX_ATTESTATIONS_ELECTRA` = 8 per block (was `MAX_ATTESTATIONS` 128).
6. **Proposer.** Listens to `beacon_aggregate_and_proof` (all nodes typically subscribe), packs aggregates into the next block.

**Arithmetic for one slot on mainnet today (derived; 786,795 validators):**
- Unaggregated: 786,795 / 32 ≈ **24,600 `SingleAttestation`s per slot**, ≈ 384 per subnet, each 240 B SSZ (snappy gains
  little on roots and signatures); with gossipsub framing (topic string such as `/eth2/<8 hex>/beacon_attestation_12/ssz_snappy`,
  ~48 B, plus protobuf tags) ≈ 300 B on the wire per copy. Total unique unaggregated payload ≈ 24,600 × 240 ≈ 5.9 MB per
  slot network-wide, but a node only sees its subscribed subnets: a node with the 2 backbone subnets receives ~770 unique
  messages (~230 KB including framing) per slot, multiplied by the duplicate factor (~2-3 extra copies per message
  measured by ProbeLab, see section 5) and mirrored on the send side.
- Aggregates: 64 committees × ~16 aggregators ≈ **1,024 `SignedAggregateAndProof`s per slot**, each ≈ 493 B SSZ
  (4 + 96 + [8 + 4 + 96 + (4 + 128 + 96 + 8 + 49)]) ≈ 550 B framed, ≈ 0.55 MB unique per slot to every node on
  the global topic, i.e. ~1.5-2 MB per slot inbound with duplicates (~150 KB/s). This is consistent with ProbeLab finding
  `beacon_aggregate_and_proof` to be "over 90% of the tracked unique messages" (ethresear.ch 19921) and with redundant
  aggregates (16 per committee with largely overlapping bitfields) dominating attestation bandwidth (discord notes DR-19).
- Signature verification: per aggregate the selection proof, the aggregator signature and the aggregate signature: ~3 × 1,024
  ≈ 3,000 BLS verifications per slot for the global topic alone, plus one per unaggregated attestation on subscribed subnets.

**Timing inside the slot (12 s slot):**

| Fork | Block | Attestation due | Aggregate due | Sync message / contribution due | Other |
|---|---|---|---|---|---|
| phase0-Fulu (mainnet today) | 0 s | 4000 ms (`ATTESTATION_DUE_BPS` 3333) | 8000 ms (`AGGREGATE_DUE_BPS` 6667) | 4000 / 8000 ms (`SYNC_MESSAGE_DUE_BPS` 3333, `CONTRIBUTION_DUE_BPS` 6667) | `PROPOSER_REORG_CUTOFF_BPS` 1667 (~2 s) |
| Gloas (spec) | 0 s (beacon block with bid) | 3000 ms (`ATTESTATION_DUE_BPS_GLOAS` 2500) | 6000 ms (`AGGREGATE_DUE_BPS_GLOAS` 5000) | 3000 / 6000 ms | `PAYLOAD_DUE_BPS` 5000 (6 s, builder reveals payload envelope); `PAYLOAD_ATTESTATION_DUE_BPS` 7500 (9 s, PTC vote) |
| Heze (spec) | as Gloas | as Gloas | as Gloas | as Gloas | `INCLUSION_LIST_DUE_BPS` 7500 |
| EIP-8198 "Quick Slots" (`_features`, Draft, created 2026-03-17) | - | - | - | - | `SLOT_DURATION_MS_EIP8198` = 10000 with variable slot timing infrastructure |

The deadlines were expressed via `INTERVALS_PER_SLOT` (3 intervals of 4 s) until PR #4476 ("Replace INTERVALS_PER_SLOT
with explicit slot component times", jtraglia, merged 2025-08-11), which introduced basis-point constants so that slot
shortening (EIP-7782 6-second slots; spec PR #4484 by dankrad, closed unmerged 2026-06-02) and Gloas's four-phase slot
could be expressed.

Long-lived subnets (backbone) since PR #3312 (Age Manning, merged 2023-05-10, "Attnet revamp: Subnet backbone structure
based on beacon nodes"): every beacon node, validator or not, subscribes to `SUBNETS_PER_NODE` = 2 subnets computed by
`compute_subscribed_subnets(node_id, epoch)`: `prefix_bits = ceillog2(64) + 0 = 6`; `node_id_prefix = node_id >> (256 - 6)`;
`node_offset = node_id % 256`; `permutation_seed = sha256(uint_to_bytes(Uint64((epoch + node_offset) // 256)))`;
`permutated_prefix = compute_shuffled_index(node_id_prefix, 64, permutation_seed)`; subnets are `(permutated_prefix + index) % 64`
for index 0, 1 (two adjacent subnets). Subscriptions rotate every 256 epochs (~27.3 h) at a node-specific offset, and
anyone can compute which subnets a node id should be on (enforceable, discoverable by node-id prefix). Before a fork the
node subscribes to the post-fork subnets `EPOCHS_PER_SUBNET_SUBSCRIPTION` epochs in advance. Before PR #3312 each
*validator* picked random subnets (v1.0.0 phase0 `validator.md`: `RANDOM_SUBNETS_PER_VALIDATOR` = 1,
`EPOCHS_PER_RANDOM_SUBNET_SUBSCRIPTION` = 256, "~27 hours"; lifetime random in [256, 512] epochs; ENR updated at each
change), so a node's subnet count scaled with its validator count (history and reasons in discord notes DR-18).

### 3.6 Sync committee flow (Altair)

`SYNC_COMMITTEE_SIZE` 512, `EPOCHS_PER_SYNC_COMMITTEE_PERIOD` 256, `SYNC_COMMITTEE_SUBNET_COUNT` 4 (128 positions per
subnet; `compute_subnets_for_sync_committee` returns `index // 128` for each position the validator holds),
`TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` 16. Every member signs the head block root each slot
(`SyncCommitteeMessage`, 144 B) by `SYNC_MESSAGE_DUE_BPS` (4 s), published to `sync_committee_{subnet_id}`. Aggregator
selection: `bytes_to_uint64(sha256(sig(SyncAggregatorSelectionData{slot, subcommittee_index}))[0:8]) % max(1, 512 // 4 // 16) == 0`,
i.e. modulo 8, expected 16 aggregators per subnet, ~64 `SignedContributionAndProof` per slot on
`sync_committee_contribution_and_proof` by `CONTRIBUTION_DUE_BPS` (8 s). Subnet stability: members advertise `syncnets`
in ENR and join at a random 1-4 epochs before their period starts (assignments are known 256 epochs ahead).

### 3.7 Req/resp domain

Protocol ID form `/ProtocolPrefix/MessageName/SchemaVersion/Encoding` with prefix `/eth2/beacon_chain/req`, e.g.
`/eth2/beacon_chain/req/status/1/ssz_snappy`. One stream per request; the requester half-closes after writing; the
responder writes zero or more `response_chunk`s and closes. Grammar:
`request ::= <encoding-dependent-header> | <encoded-payload>`; `response_chunk ::= <result> | <context-bytes> |
<encoding-dependent-header> | <encoded-payload>` (`<context-bytes>` added in Altair: 4-byte `ForkDigest` of the chunk's
epoch, empty for phase0 methods and for errors).

- `ssz_snappy`: SSZ, then Snappy **frames** (streaming) format; header = unsigned protobuf varint of the *uncompressed* SSZ
  length (<= 10 bytes, SHOULD be minimal); a reader MUST NOT read more than `max_compressed_len(n)` bytes after a length `n`;
  trailing bytes or early EOF are invalid. Snappy frame contents max 65536 bytes, frame header 1 + 4 bytes.
- Result codes (1 byte): 0 Success, 1 InvalidRequest, 2 ServerError, 3 ResourceUnavailable; [4, 127] reserved; >= 128
  request-specific. Error payload `ErrorMessage = List[Byte, 256]`.
- Concurrency/rate limits: `MAX_CONCURRENT_REQUESTS` = 2 per protocol ID (requester MUST NOT exceed; responder MAY
  penalise). "The responder MAY rate-limit chunks by withholding each chunk until capacity is available. The responder
  MUST NOT respond with an error or close the stream when rate limiting." Recommended strategy (rationale section): a
  two-level token/leaky bucket, per-peer and global, preferably costed per chunk.
- `MAX_REQUEST_BLOCKS` 1024 (phase0), `MAX_REQUEST_BLOCKS_DENEB` 128; `MAX_PAYLOAD_SIZE` 10 MiB per chunk;
  `compute_min_epochs_for_block_requests()` = `MIN_VALIDATOR_WITHDRAWABILITY_DELAY + CHURN_LIMIT_QUOTIENT // 2` =
  256 + 65536 // 2 = 33,024 epochs (~146 days) of blocks must be served (Gloas modifies this helper).

| Protocol (current version) | Since | Request | Response | Notes |
|---|---|---|---|---|
| `status/1` → `status/2` (Fulu) | phase0 / Fulu | `(fork_digest, finalized_root, finalized_epoch, head_root, head_slot[, earliest_available_slot])` | same | dialer MUST send on connect; disconnect on digest mismatch or incompatible finality |
| `goodbye/1` | phase0 | `Uint64` reason: 1 client shut down, 2 irrelevant network, 3 fault/error; >= 128 client-specific | same | MAY be sent on disconnect |
| `beacon_blocks_by_range/1` → `/2` (Altair) | phase0 | `(start_slot, count, step)`; `step` deprecated, must be 1 | `SignedBeaconBlock` chunks | v1 deprecated; server chooses the branch; empty slots omitted; <= `MAX_REQUEST_BLOCKS[_DENEB]` |
| `beacon_blocks_by_root/1` → `/2` (Altair) | phase0 | `List[Root, MAX_REQUEST_BLOCKS(_DENEB)]` | blocks | used for unknown parents |
| `ping/1` | phase0 | `Uint64` metadata seq number | `Uint64` | liveness; peer refreshes `MetaData` if seq changed |
| `metadata/1` → `/2` (Altair) → `/3` (Fulu) | phase0 | none | `MetaData` = `(seq_number, attnets[, syncnets][, custody_group_count])` | |
| `blob_sidecars_by_range/1`, `blob_sidecars_by_root/1` | Deneb | | | DA; `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` 4096 |
| `data_column_sidecars_by_range/1`, `data_column_sidecars_by_root/1` | Fulu | | | DA |
| `beacon_blocks_by_head/1` | added to the Fulu spec by PR #5181 (dapplion, merged 2026-05-11) | `(beacon_root, count)` | ancestors of `beacon_root` in descending slot order, <= `MAX_REQUEST_BLOCKS_DENEB` | for backfilling from a known head; open PR #5265 adds `offset`, `min_slot` |
| `execution_payload_envelopes_by_range/1`, `execution_payload_envelopes_by_root/1` | Gloas | `(start_slot, count)` / `List[Root, MAX_REQUEST_PAYLOADS=128]` | `SignedExecutionPayloadEnvelope` chunks | payloads are separate from blocks under ePBS |
| `inclusion_lists_by_indices/1` | Heze | | | `MAX_REQUEST_INCLUSION_LIST` 16, `MIN_SLOTS_FOR_INCLUSION_LISTS_REQUESTS` 1 |

### 3.8 Discovery and peer management

- discv5 (protocol version v5.1), standalone UDP protocol on its own port; ENRs (EIP-778). Adaptor into libp2p's
  discovery/peer-routing interfaces (phase0 §Integration into libp2p stacks).
- ENR keys used by the CL:

| Key | Value | Since | Rule |
|---|---|---|---|
| `secp256k1` | compressed public key, 33 bytes | phase0 | MUST |
| `ip`, `ip6` | addresses | phase0 | MAY |
| `tcp`, `tcp6` | libp2p TCP ports | phase0 | MAY |
| `udp`, `udp6` | discv5 ports | phase0 | MAY |
| `quic`, `quic6` | libp2p QUIC ports | PR #3644 "`p2p-interface.md`: Add `quic` ENR entry" (nalepae, Prysm; opened 2024-04-02, merged 2024-12-02) | MAY |
| `eth2` | `ENRForkID = (fork_digest: ForkDigest, next_fork_version: Version, next_fork_epoch: Epoch)`, 16 bytes SSZ | phase0 | MUST; Fulu: `next_fork_epoch` also counts BPO forks, so `next_fork_version` can equal the current version |
| `attnets` | `Bitvector[64]` | phase0 | MUST if any bit set (= `MetaData.attnets`) |
| `syncnets` | `Bitvector[4]` | Altair | sync committee subnets |
| `cgc` | custody group count, big-endian `Uint64` without leading zeros (`0` = empty string) | Fulu | MUST once `FULU_FORK_EPOCH` is set |
| `nfd` | `ForkDigest` of the next scheduled fork, regular or BPO; zero bytes if none | Fulu (PR #4354, raulk, merged 2025-06-11) | "If there is a mismatch, the node MUST NOT disconnect before the fork boundary, but it MAY disconnect at/after the fork boundary." |
| `eproof` | `Uint8` | `_features/eip8025` | execution-proof-aware peers |

- Peer-management conventions in the spec: connect preferentially to peers whose `fork_digest`, `next_fork_version`,
  `next_fork_epoch` match; MAY connect if only `fork_digest` matches. Before genesis, bootnodes advertise `eth2` with
  `compute_fork_digest(b'\x00'*32, GENESIS_EPOCH)`. Subnet peers are found by `attnets`/`syncnets`/`cgc` filters on discv5
  results, confirmed by `GetMetaData`. Fulu §Peer scoring: "Due to the deterministic custody functions, a node knows
  exactly what a peer should be able to respond to" and may downscore non-responders. Fulu §Supernodes: a node whose
  attached validators hold >= 4096 ETH must custody all columns. Peer counts, scoring weights and connection limits are left
  to clients (targets range from ~25 to ~200 across clients; discord notes section 5).
- The phase0 rationale says ENRs "should ultimately not be used" for subnet advertisement; discv5 topics were meant to
  replace them but were never deployed (discord notes DR-25).

### 3.9 Fork digest and BPO forks (Fulu, EIP-7892)

`compute_fork_digest(genesis_validators_root, epoch)` (Fulu `beacon-chain.md`): before Fulu,
`compute_fork_data_root(fork_version, genesis_validators_root)[:4]`; from Fulu,
`xor(base_digest, sha256(uint_to_bytes(Uint64(blob_parameters.epoch)) + uint_to_bytes(Uint64(blob_parameters.max_blobs_per_block))))[:4]`
using the `BLOB_SCHEDULE` entry active at `epoch`. Effect: every Blob-Parameter-Only fork (mainnet `BLOB_SCHEDULE`: epoch
412672, 2025-12-09, max 15 blobs; epoch 419072, 2026-01-07, max 21 blobs) changes all gossip topic names and the `Status`
digest without a new fork version, so nodes with a wrong blob schedule partition themselves cleanly. The `nfd` ENR entry
lets peers detect a mismatched upcoming BPO fork before it happens.

### 3.10 Gloas (ePBS, EIP-7732) networking changes (specified; `GLOAS_FORK_EPOCH` not set in mainnet config at `2ea9d96`)

- Block/payload split: `beacon_block` carries `signed_execution_payload_bid`; the builder later publishes the payload in a
  `SignedExecutionPayloadEnvelope` on `execution_payload`. `DataColumnSidecar` loses `signed_block_header`,
  `kzg_commitments`, `kzg_commitments_inclusion_proof` and gains `slot`, `beacon_block_root` (commitments are taken from the
  bid in the block); proposers no longer publish columns ("this becomes a builder's duty").
- `execution_payload_bid` validation: IGNORE unless highest-value bid seen for (slot, parent); slot is current or next;
  parent known and imported; slot within proposer lookahead; matching `proposer_preferences` seen and `fee_recipient`
  matches; gas limit compatible; compatible with head; builder has not reached its bid limit; builder can cover the bid.
  REJECT: zero execution payment; block hash equals parent hash; too many blob commitments; previous randao wrong; invalid or
  inactive builder; bad signature. Spec notes: the proposer "SHOULD accept higher-value bids from a builder regardless of how
  many bids it has already seen" (otherwise a builder could show low bids to the proposer and a high bid to everyone else);
  implementations "SHOULD include DoS prevention measures" e.g. forward only bids exceeding the best by a minimum increment
  or only the best bid at intervals.
- `execution_payload` validation: first valid envelope for (block root, builder); block seen and valid; builder is the one
  committed in the bid; `prev_randao`, `gas_limit`, `block_hash`, execution-requests root match the bid; withdrawals match
  the post-state; timestamp correct; no empty transactions; signature.
- `payload_attestation_message` (PTC, `PTC_SIZE` 512 per slot): first per validator; current slot; block seen and valid
  and at the assigned slot; validator is in `get_ptc(state, slot)`; signature. `PayloadAttestationData {beacon_block_root,
  slot, payload_present, blob_data_available}`. Members broadcast "as soon as it has seen the execution payload envelope
  and blob data for the block, and no later than `get_payload_attestation_due_ms()`" (9 s). There is no PTC subnet or
  aggregation step: 512 messages per slot go directly on one global topic, and proposers aggregate up to
  `MAX_PAYLOAD_ATTESTATIONS` = 4 `PayloadAttestation`s into the block.
- `proposer_preferences`: proposers broadcast `ProposerPreferences {dependent_root, proposal_slot, validator_index,
  fee_recipient, target_gas_limit}` for their upcoming slots; nodes "SHOULD subscribe to this topic at least one epoch before
  the fork activation".
- Attestations: `data.index` reused as payload-status signal (0 empty or same-slot, 1 full).
- New req/resp: `ExecutionPayloadEnvelopesByRange/Root v1`, `MAX_REQUEST_PAYLOADS` 128.
- Type-specific SSZ bounds become explicit constants (EIP-7688 progressive containers): `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE`
  16829, `MAX_ATTESTER_SLASHING_SIZE` 2097616, `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` 196932; column size from
  `compute_max_data_column_sidecar_size()`.
- Timing changes: see the table in 3.5.
- Partial messages for columns continue (`gloas/partial-columns/p2p-interface.md`; PR #5835 2026-11-16 "Restore Gloas
  partial message group ID version byte").

### 3.11 What is prepared after Gloas

- **Heze** (EIP-7805 FOCIL): `inclusion_list` topic, `inclusion_lists_by_indices/1` req/resp, `INCLUSION_LIST_DUE_BPS` 7500,
  modified `execution_payload_bid` validation; bid bound becomes 196934.
- **`_features`** (research, each with a `p2p-interface.md`): EIP-8025 optional execution proofs (`execution_proof` topic,
  `eproof` ENR key); EIP-8148 custom sweep threshold (modified block/payload topics); EIP-8198 Quick Slots (10 s slots,
  `MIN_BLOB_DATA_RETENTION_MS`, retention-window changes in Status/DataColumnsByRange); EIP-8205 withdrawal credential
  preregistration; EIP-8321 hash-chain RANDAO ("Replace the BLS-signature RANDAO reveal with a post-quantum hash-chain
  commit-reveal scheme", Draft, created 2026-07-05) with a `randao_commitment_registration` topic; `eip7716` (no p2p file).
- **Transport/muxer**: consensus-specs PR #3866 "Deprecate mplex" (Age Manning, opened 2024-08-05) is still open; jtraglia:
  "At ACDC#187, we agreed to merge this PR after Glamsterdam goes live on mainnet." PR #5330 (wemeetagain, Lodestar, merged
  2026-07-06) "Mandate QUIC as primary transport" was explicitly an "Alternative to #3866"; Lodestar's comment on #3866: "We
  don't currently support yamux and have no intention to unless there's a spec requirement ... QUIC-only is a desirable
  end-game foundation".
- **Gossipsub evolution** (3.2): partial messages already used for columns; IDONTWANT-on-publish, batch publishing,
  choke/v2.0/preamble drafts, Topic Streams, Waggle; SPREAD for proposer/attester anonymity.

### 3.12 Phase0 "Design decision rationale", mined completely

Each entry: the question as titled in `phase0/p2p-interface.md` §Design decision rationale, then the answer (quote or close
paraphrase). Section 4 turns these into decision records.

Transport
- *Why define specific transports?* Multiaddrs make transports dynamic, so agreeing "on paper becomes irrelevant", but a
  "minimum baseline for interoperability" is useful.
- *Other transports allowed?* Yes (WebSockets, WebRTC), "Paving the way for interfacing with future light clients";
  transparent to the application layer.
- *Advantages of TCP/QUIC/WebSockets?* TCP: reliable, ordered, congestion-controlled, ubiquitous. QUIC: RFC 9000,
  "multiplexed, natively secure (TLS 1.3), reduces connection establishment latency vs. TCP, offers stream-level flow control
  (thus removing head-of-line blocking), 0-RTT connection establishment, and endpoint migration"; "UDP also has better NAT
  traversal properties than TCP—something we desperately pursue in peer-to-peer networks"; with HTTP/3 ports and encryption
  the traffic "may be indistinguishable from standard web traffic" (censorship resistance). WebSockets/WebRTC for browsers.
- *Why not a single transport?* "Networks evolve. Hardcoding design decisions leads to ossification"; multi-transport lets
  browsers and embedded devices join "as first-class citizens ... without the need for proxying or trust delegation".
- *Why is QUIC primary?* (added by PR #5330, 2026-07-06) QUIC was "working draft 22" when the spec was written and runtimes
  lacked mature support, so TCP was the baseline; now RFC 9000, widely implemented; "native stream multiplexing, built-in
  TLS 1.3 security, lower connection-establishment latency (including 0-RTT), and superior NAT-traversal properties".

Multiplexing
- *Why mplex/yamux?* Yamux "supports stream-level congestion control" but implementations were limited and "not a trivial
  piece to develop"; mplex is "simple, minimal" but "does not support stream-level congestion control and is subject to
  head-of-line blocking". Not needed on QUIC.

Protocol negotiation
- *multiselect 2.0?* Expected "At some point in 2020"; would reduce round trips, make one-stream-per-request cheap, use push
  data, help censorship resistance. Never shipped (libp2p PR #701 "Multistream Select V2" opened 2025-11-13, open; PR #721
  optimistic multistream-select opened 2026-05-22, open).
- *Connection- vs stream-level negotiation?* Connection-level = security + muxer (skipped on QUIC); stream-level = protocol
  per stream; multistream-select 1.0 does both.

Encryption
- *Why not SecIO?* "requires several round trips to be sound, and doesn't support early data (0-RTT data)"; "not considered
  secure for the purposes of this specification".
- *Why Noise?* "mutual and optional authentication, identity hiding, forward secrecy, zero round-trip encryption";
  "lightweight and simple to understand"; used in WireGuard, I2P, Lightning; formally analysed (Noise Explorer; ePrint 2019/436).
- *Why encrypt at all?* Peer authentication, confidentiality, integrity, non-repudiation, possibly non-replayability and
  forward secrecy; complements application-level signatures.

Gossipsub
- *Why pub/sub?* Fire-and-forget broadcast; a full mesh "scales poorly (O(n^2))".
- *Why an encoding suffix with only one encoding?* "For future extensibility with almost zero overhead now".
- *How to upgrade gossip channels?* Coordinated switch to new topics at an upgrade; join future topics ahead of duties.
- *Why one network-wide topic?* Multiple encodings need relayers/translators and risk fragmentation; double publishing costs
  computation and bandwidth; clients may additionally publish elsewhere.
- *Why strings, not hashes?* Possible prefix/wildcard subscriptions; hashing gives no privacy (finite domain); strings are
  shorter than SHA-256 digests.
- *Why `StrictNoSign`?* `from` exposes the origin, `seqno` the "type of sender"; ids are content-based so the fields are
  unused; avoids extra validation.
- *Why override message-id?* Content addressing filters duplicates "before hitting the application layer": validator clients
  connected to several beacon nodes, duplicated partial aggregates, re-publishing.
- *Why these parameters?* See the table in 3.2.
- *Why `MAXIMUM_GOSSIP_CLOCK_DISPARITY`?* Slot ranges "reduce optionality in DoS attacks"; the margin keeps gossip from being
  "overly brittle with respect to clock disparity"; fork choice still waits for the local slot start.
- *Why `ATTESTATION_SUBNET_COUNT` subnets?* Grouping may improve stability; "currently set to be equal to
  `MAX_COMMITTEES_PER_SLOT` if/until network tests indicate otherwise".
- *Why limit attestation gossip to `SLOTS_PER_EPOCH` slots?* Inclusion window was one epoch; old votes add little to fork
  choice; validating old attestations needs old states, "a higher resource burden and could serve as a DoS vector".
  (Deneb widened it to current + previous epoch, matching EIP-7045's longer inclusion window.)
- *Why `AggregateAndProof` and not bare aggregates?* "The dominant strategy for an individual validator is to always broadcast
  an aggregate containing their own attestation"; private selection with proof prevents flooding; without it "the global
  channel can trivially be spammed".
- *Why full objects, not hashes?* "Entire objects should be sent to get the greatest propagation speeds"; hash-only would
  need recursive requests and peers might not know whom to ask.
- *Gossip blocks without verifying the proposer signature (unsynced)?* No, "to ensure that such (amplified) DOS attacks are
  not possible".
- *How to discover peers in a topic?* ENR `attnets` for now; discv5 topics later; ENRs are "best suited to store identity,
  location, and capability information, rather than more volatile advertisements".
- *How to use fork version?* Incremented per upgrade; signature domain separation; `genesis_validators_root` mixed into
  `ForkDigest` so versions can be reused across chains, except contentious forks with the same genesis ("flip a high order
  bit").

Req/Resp
- *Why one protocol ID per message?* libp2p routing to self-contained handlers (like HTTP handlers); independent versioning;
  clients may support subsets; precise signalling of supported requests; per-request backwards compatibility; parallel EIPs
  without an O(n²) product of versions; no request/method ids in payloads. Caveat: multistream-select 1.0 "introduces
  overhead on every request", tolerable because "this req/resp protocol is not the expected network bottleneck".
- *Why a varint length prefix?* Buffer sizing, streaming SSZ decode, gRPC-like framing, strict per-type size checks ("a small
  `Status` message does not nearly require `MAX_PAYLOAD_SIZE` bytes").
- *Why ordinals, not semver?* Semver on the wire is ambiguous (10 versions → 100 combinations); agreement must be explicit;
  peers advertise several versions instead.
- *Why "Req/Resp" not "RPC"?* Avoid confusion with JSON-RPC.
- *Rate limiting?* Responder withholds chunks; requester uses timeouts and alternate peers; two-level token/leaky bucket.
- *Why empty responses?* Options: (0) close the stream with no data, (1) a `null` success option, (2) a "No data" error code.
  A missing block is not an error, (1) can lie anyway, so (0): clients must already handle malicious incompleteness.
- *Why does the server pick the branch?* Status information goes stale; avoids a race; the requester validates anyway.
- *Why serve only `compute_min_epochs_for_block_requests()` epochs?* Weak subjectivity: nodes start from a recent checkpoint
  and the worst-case WS period bounds what must be served and backfilled.
- *Why check proposer signatures on backfill?* The signature is outside the `BeaconBlock` hash chain, so corrupted signatures
  could be stored and re-served.
- *Empty slots and sync?* A missing block in a response proves nothing; later blocks decide.

Discovery
- *Why discv5, not libp2p Kademlia?* discv5 is discovery-only with ENRs and topic advertisement; libp2p Kad has "content
  routing and storage capabilities, both of which are irrelevant"; sharing with the EL gives an "additive effect on network
  size that enhances resilience".
- *ENR vs multiaddr?* ENRs are signed, sequenced records of identity, addresses and metadata; multiaddrs are composable
  address strings; ENR fields can be converted.
- *Why no ENRs before genesis?* `fork_digest` needs `genesis_validators_root`; it was known `GENESIS_DELAY` (7 days) ahead.

Compression/Encoding
- *Why SSZ?* Already in every CL client; known schemas; no new dependency.
- *Why compress, and where?* libp2p had no negotiable compression and compression "is not a one-size-fits-all problem", so
  the application compresses: gossip payloads before publishing, req/resp via reader/writer components.
- *Why Snappy?* Used in Ethereum 1.0, maintained by Google, fast, and "can calculate the size of the uncompressed object
  without inflating it in memory. This prevents DOS vectors".
- *Debug access to bytes?* Handler logging; `plaintext/2.0.0` for tests.
- *SSZ size bounds?* Derived from list limits (protolambda's gist).
- *Why sizes in terms of application payload?* Same limits regardless of transport; RPC frame limit = one max-size message
  plus 1 KiB; uncompressed limit "to protect against decompression bombs".
- *Why a limit at all?* DoS and amplification protection; blocks are "the only message type without a practical SSZ-derived
  upper bound" and cannot be fully verified synchronously, so invalid signed messages can be amplified.
- The "libp2p implementations matrix" section is still a placeholder ("will soon contain a matrix").

Later fork rationale sections: Bellatrix: 10 MiB because a ~30M-gas block "filled entirely with data at a cost of 16 gas per
byte can create a valid `ExecutionPayload` of ~2 MiB"; invalid execution payloads may propagate without downscoring because
optimistic nodes must relay blocks and serve parents ("Otherwise, they'd be censoring"), the DoS being limited to validators
producing slashable blocks. Deneb: blobs as sidecars "black-box" `is_data_available()` so DAS can replace it later.

## 4. Decision records

History from the Discord archive for most of these is in `discord-cl-networking.md` (DR numbers given); here the emphasis is
the spec's own reasoning and the current state.

**D1. libp2p + discv5, not devp2p or libp2p-Kad.** *Options*: devp2p RLPx stack; libp2p with Kademlia DHT; libp2p with discv5.
*Why*: libp2p for multi-transport, per-protocol streams, gossipsub; discv5 because Kad's "content routing and storage" are
"irrelevant" and a shared EL/CL discovery DHT is larger and harder to attack (phase0 rationale). *Consequences*: two
identity systems unified by using the secp256k1 discv5 key as libp2p identity (peer IDs `16Uiu2HA...`); ENR becomes the
capability advertisement channel (`attnets`, `syncnets`, `cgc`, `nfd`), which the spec itself calls a stopgap. *Status*:
shipped at genesis (2020-12-01). (discord DR-1, DR-25)

**D2. Transport baseline: TCP first, QUIC primary since 2026.** *Options*: TCP only; TCP + optional QUIC; QUIC primary with TCP
fallback; QUIC only (Lodestar's stated end-game). *Why*: QUIC was a draft in 2019; RFC 9000 plus NAT traversal, native
muxing, 1-RTT/0-RTT later justified promotion (PR #5330). *Consequences*: libp2p QUIC handshake ~1 RTT vs ~4-5 for
TCP+Noise+muxer (3.1); ENR `quic`/`quic6` (PR #3644, 2024-12-02). *Status*: spec text since 2026-07-06; both transports still
MUST. (discord DR-2)

**D3. Security: Noise XX (TCP), TLS 1.3 (QUIC); SecIO rejected.** *Options*: SecIO, TLS 1.3, Noise IK/XX/Pipes. *Why*: SecIO
needs "several round trips", no 0-RTT, "not considered secure"; Noise simple, analysed, no cipher negotiation (libp2p:
"removes a huge source of incidental complexity"); XX because both sides' static keys are not known beforehand; Noise
Pipes dropped by libp2p in 2020 as "too much complexity". *Consequences*: one fixed suite `Noise_XX_25519_ChaChaPoly_SHA256`
means a PQ change needs a new protocol id (libp2p PR #727 `/noise-mlkem768-hfs/0.1.0`, open) and multistream-select's
unauthenticated negotiation is a downgrade vector the PR acknowledges. *Status*: shipped. (discord DR-3)

**D4. Muxer: mplex MUST, yamux preferred; mplex deprecation pending.** *Options*: mplex, yamux, spdystream, QUIC streams.
*Why (2019)*: yamux "not a trivial piece to develop", mplex simple. *Consequences*: mplex has no flow control or backpressure;
libp2p deprecated it 2025-02-25; consensus-specs PR #3866 (2024-08-05) still open, to be merged "after Glamsterdam goes
live" (ACDC#187); Lodestar declines to implement yamux and pushes QUIC-only. *Status*: spec still says mplex MUST for TCP.
(discord DR-4)

**D5. Gossipsub v1.1 with Ethereum-specific parameters.** *Options*: floodsub; gossipsub defaults (D=6, 1 s heartbeat);
custom. *Why*: bounded amplification versus floodsub; v1.1 for attack resilience (paper: 5000+ VM testground, "stays immune
to all considered attacks"); D=8/D_low=6 and 0.7 s heartbeat from the Protocol Labs evaluation report; mcache_len 6 to cover
IWANTs at the shorter heartbeat; seen_ttl bounded by the attestation validity epoch. *Consequences*: ProbeLab (2024)
recommended raising the heartbeat back to 1 s and limiting concurrent IWANTs because IHAVE gossip used ~23% of total
bandwidth with IHAVE:IWANT ratios of 1:10 to 1:100 (section 5); mesh degree 8 implies ~3 duplicates per message by
ProbeLab's model. *Status*: parameters unchanged since 2020. (discord DR-12)

**D6. Peer scoring adopted but never specified.** *Options*: specify scoring parameters in consensus-specs; leave them to
clients. *Why*: phase0: "currently under investigation and will be specified and released to mainnet when they are ready";
it never happened. *Consequences*: each client tunes P1-P7 differently; extended validators (`REJECT` → P4) are the only
cross-client scoring contract; Bellatrix explicitly forbids downscoring for invalid execution payloads; Fulu allows
downscoring peers that fail custody requests. *Status*: still unspecified. (discord DR-13)

**D7. Validation results ACCEPT/REJECT/IGNORE with ordered conditions; IGNORE then forward later.** *Why*: v1.1 extended
validators let the application avoid penalising peers for messages that are merely early, duplicate, or unverifiable yet
(unknown parent/block → IGNORE and "MAY be queued"). *Consequences*: attestations for unknown blocks are queued, not
penalised; a REJECT is reserved for provably invalid content. Since 2026 the conditions are executable Python
(`validate_*_gossip`, PRs #5238 Electra 2026-05-12, #5294 Gloas 2026-07-31, #5605 Heze 2026-09-21), making them testable.
*Status*: shipped; executable form is a spec-format change only. (discord DR-26, DR-27)

**D8. Anonymous, content-addressed gossip (`StrictNoSign`, 20-byte SHA-256 message-id with snappy domains, topic hashed in
since Altair).** *Options*: libp2p default `from‖seqno` ids with signatures; content hash of compressed data; content hash of
decompressed data; 8-byte vs 20-byte ids. *Why*: no origin leakage, dedupe identical content from multiple publishers; hash
decompressed data because several snappy encodings decompress to the same bytes; domain bytes separate valid/invalid snappy;
topic added in Altair so identical bytes on different topics/forks do not collide. *Consequences*: attestation-level privacy
still leaks through timing (motivating SPREAD); IHAVE carries 20-byte ids (105 kB vs 85 kB per heartbeat at 5000 ids vs
16-byte ids, discord notes). *Status*: shipped. (discord DR-10, DR-11)

**D9. Snappy block for gossip, Snappy frames for req/resp, SSZ length prefix.** *Why*: gossip messages are small and
already framed by protobuf, so block format avoids frame overhead; req/resp chunks can be large, so frames allow streaming;
length prefix of the *uncompressed* size allows exact allocation and decompression-bomb protection; snappy can report the
uncompressed size without inflating. *Status*: shipped; unchanged. (discord DR-7, DR-8)

**D10. Message size limits.** *Options*: 1 MiB (`GOSSIP_MAX_SIZE`, `MAX_CHUNK_SIZE` at phase0); 10 MiB (Bellatrix); one
`MAX_PAYLOAD_SIZE` with derived compressed and frame limits (PR #4045 "Clarify gossip limits", arnetheduck, merged
2025-01-09). *Why*: execution payloads can exceed 1 MiB (~2 MiB at 30M gas); limit uncompressed size against bombs; frame
limit = compressed max + 1 KiB. *Consequences*: Gloas needs explicit per-type bounds because progressive SSZ types have no
static bound. *Status*: shipped (current form since 2025). (discord DR-24)

**D11. 64 attestation subnets, unaggregated → aggregated two-stage pipeline with private aggregator selection.** *Options*:
everyone on one global attestation topic; per-committee topics; subnets with random or proof-selected aggregators; tree
aggregation (Handel) was discussed in 2019 (not in this file's sources). *Why*: 64 = `MAX_COMMITTEES_PER_SLOT`, fits a 64-bit
ENR bitfield; selection proofs stop the "dominant strategy" flood; target 16 aggregators per committee for redundancy against
offline/malicious aggregators. *Consequences*: ~1,024 aggregates/slot on a global topic, mostly redundant, now the largest
message count on the network (section 5); every node verifies ~3,000 BLS signatures/slot for them. *Status*: shipped
unchanged since genesis apart from types. (discord DR-18, DR-19)

**D12. Subnet backbone: from per-validator random subscriptions to per-node deterministic subscriptions.** *Options*:
random per validator (genesis, `RANDOM_SUBNETS_PER_VALIDATOR` 1); deterministic per node id (PR #3312); pure prefix mapping
for Kademlia prefix search (PR #3545, closed 2024-08); subscribe to all. *Why*: random per-validator subscriptions could not
be enforced, leaked validator counts, and burdened large operators; node-id-based subscriptions are verifiable and discoverable.
*Consequences*: about 200 nodes per subnet instead of ~500 (PR #3312 data); node-id grinding possible; `attnets` in ENR kept
for compatibility. *Status*: shipped 2023 (client releases; spec merged 2023-05-10). (discord DR-18)

**D13. EIP-7549 / `SingleAttestation` (Electra).** *Options*: keep committee index inside signed `AttestationData`; move it
out (EIP-7549) and, on the wire, send the attester index explicitly. *Why*: EIP-7549 motivation: reduce "the average number of pairings
needed to verify consensus rules" (with >= 262,144 validators at least `ceil(32*64 * 2/3) = 1366` attestations are needed
for 2/3, because the committee index splits identical votes), mainly for ZK proofs of Casper FFG; with the index outside
the signed data, identical votes from different committees aggregate on chain (`MAX_ATTESTATIONS_ELECTRA` 8 instead of 128).
PR #3900 (arnetheduck) then added the network-only `SingleAttestation` because the EIP-7549 `Attestation` made network
processing ambiguous and costly: "placing the validator index directly in the attestation allows verifying the signature
without computing a shuffling - this closes a loophole where clients either must drop attestations or risk being
overwhelmed by shuffling computations"; fewer hash calls; fixed size allows stricter size bounds; removes the contextual
interpretation of the bits. *Consequences*:
network aggregates stay per committee (`committee_bits` exactly one bit), proposers merge them. *Status*: shipped in Pectra
(2025-05-07).

**D14. Attestation propagation window: 32 slots → current or previous epoch (Deneb).** *Why*: EIP-7045 extended on-chain
inclusion to the previous epoch, so gossip validity follows (`is_current_or_previous_epoch`). *Status*: shipped 2024-03-13.

**D15. Fork digest in every topic; BPO-aware digest and `nfd` (Fulu).** *Options*: version only in ENR/Status; digest in
topics (chosen 2019); for BPO forks either full forks or digest tweak. *Why*: topics and Status must partition by blob
schedule without a new fork version; `nfd` lets nodes see disagreement about the next fork in advance while not disconnecting
early. *Status*: shipped in Fulu (spec PR #4354 2025-06-11; BPO forks 2025-12-09 and 2026-01-07).

**D16. Req/resp: one stream per request, per-message protocol IDs with ordinal versions, server-paced rate limiting, empty
responses as EOF.** See 3.12. *Consequences*: a multistream-select round trip on every request (libp2p PR #721 optimistic
negotiation would remove it); new needs are met by adding methods (`beacon_blocks_by_head/1` 2026-05-11,
`execution_payload_envelopes_by_*` Gloas). *Status*: shipped. (discord DR-6, DR-20 to DR-23)

**D17. Slot timing as basis points; Gloas moves attestation deadline to 25%.** *Options*: keep 1/3-2/3 split; 6-second slots
(EIP-7782, PR #4484 closed unmerged 2026-06-02); 10-second Quick Slots (EIP-8198 draft); ePBS four-phase slot. *Why*:
ePBS needs time after attestations for the builder reveal (50%) and PTC vote (75%), so attesting moves to 3 s and aggregation
to 6 s. *Consequences*: the block must propagate within 3 s instead of 4 s (ProbeLab measured 98% of blocks within 4 s in
2024); the payload, not the block, carries the heavy bytes after the attestation deadline. *Status*: Gloas specified, not
scheduled at `2ea9d96`.

**D18. ePBS gossip design (Gloas).** *Decisions*: bids are public gossip (not only builder→proposer); proposer preferences
are gossiped so builders and relaying nodes can filter bids (fee recipient, gas limit); bid gossip keeps only the
highest-value bid per (slot, parent) plus explicit anti-spam guidance; PTC votes are 512 unaggregated messages on one global
topic. *Why (spec notes)*: forwarding only the best bid limits traffic; the proposer must still accept higher bids from the
same builder to avoid the "show low bids to the proposer" attack. *Status*: specified.

**D19. Partial messages and other gossipsub extensions instead of a gossipsub v2.** *Options*: IANNOUNCE/INEED lazy push
(v2.0 draft), choke/unchoke, PREAMBLE/IMRECEIVING, partial messages, a new protocol (Waggle). *Why*: lazy push adds an RTT
per hop and "When the network is not congested, this strategy is strictly worse" (Age Manning on libp2p #653, 2025-03-20);
extensions (v1.3) let features ship independently; partial messages give the biggest DA win. *Status*: partial messages
merged in libp2p (2026-02-26) and consensus-specs (PR #4558, 2026-03-25); others drafts. (discord DR-15 to DR-17)

## 5. Numbers worth quoting

| Number | Context | Source |
|---|---|---|
| 786,795 active validators; 64 committees/slot; committee size 384-385 | mainnet head 2026-11-18, slot 15,682,720 | my query of `/eth/v1/beacon/states/head/committees` on a public beacon API (publicnode.com), 2026-11-18 |
| ~24,600 unaggregated attestations/slot; ~1,024 aggregates/slot; ~3,000 BLS verifications/slot for aggregates | derived from the above | section 3.5 |
| `SingleAttestation` 240 B; `SignedAggregateAndProof` ~493 B; `SyncCommitteeMessage` 144 B; `PayloadAttestationMessage` 146 B | SSZ arithmetic | section 3.4 |
| 3 expected duplicates per message (`(k-2)/2` with k=8) | ProbeLab model | ethresear.ch 19921 (2024-06-27) |
| `beacon_block` (Holesky, pre-IDONTWANT): 1-2% of messages without duplicates; 54% with exactly 3; tail up to 34-40 copies; 50% of duplicate blocks arrive within 73 ms of the first copy | Hermes 3.5 h trace | ethresear.ch 19921 |
| `beacon_aggregate_and_proof` > 90% of tracked unique messages | Holesky, Hermes | ethresear.ch 19921 |
| IHAVE: 23.4% of total bandwidth (30% of outbound), RECV_IHAVE 10% of total (42% of inbound); ~400 KB/s on IHAVE; duplicates ~42% of total bandwidth | Hermes with ~250 peers, Holesky | ethresear.ch 19952 (2024-07-02) |
| IHAVE sent : IWANT received ≈ 1:100 (`beacon_block`), 1:10 (aggregates), 1:6 (sync contributions) | Hermes | ethresear.ch 19686 (2024-05-30) |
| 98% of blocks arrive before the 4 s mark | Xatu data 14-16 June 2024, EF sentries | ethresear.ch 19982 (2024-07-05) |
| Gossipsub diameter 7 hops; ~4.83 duplicates per node in the model | ProbeLab stochastic model | ethresear.ch 21561 (2025-01-23) |
| IDONTWANT support: ~1,879 nodes (20-25%) lacked it on 2025-02-24; 1,259 on 2025-04-02 (Prysm 952); ~5% (~400 nodes) on 2025-05-27 | discv5 crawls | ethresear.ch 21819; 22652 |
| After IDONTWANT: blocks without duplicates 2% → 9%; mean duplicates 3 → 2; tail 34-40 → 6-8; 98% of duplicates within 1 s, 79% within 0.5 s; no IDONTWANT for messages < 1 KB (go-libp2p threshold) | Hermes in Sydney, 2025-05-27 | ethresear.ch 22652 (2025-06-20) |
| ~30% traffic and ~3-5% latency reduction | IDONTWANT simulation | libp2p PR #548 body |
| Mean available bandwidth 18-23 Mbps during seconds 1-4 of the slot; 9-13% less than the rest of the slot; 60% of EU/US nodes > 20 Mbps vs 20% in Australia | ProbeLab Dec 2024 | ethresear.ch 21138 (2024-12-02) |
| ~80% of Hermes connections dropped within seconds; mesh degree stays within D_low 6 / D_high 12 | Holesky | ethresear.ch 19750 (2024-06-06) |
| GossipSub v1.1 evaluated on > 5000 VM nodes on AWS; "stays immune to all considered attacks" | paper abstract | arXiv 2007.02754 (2020-07-06) |
| Noise XX classical ~500 B total vs ~9,400 B with hybrid ML-KEM + ML-DSA-65 identities | PR comment estimate | libp2p PR #710 |
| ML-KEM-768 hybrid Noise: +1184 B (msg 1) and +1088 B (msg 2) | libp2p PR #727 | `raw/cl-networking/libp2p-pr-727.md` |
| "~150 KiB/slot" average block size post-Deneb | dapplion | consensus-specs PR #5181 body (2026) |

## 6. Open questions and live debates (late 2026)

- **mplex removal and QUIC-only.** Spec still says mplex MUST for TCP; PR #3866 waits for Glamsterdam; Lodestar argues for
  QUIC-only (no yamux), others for TCP+yamux fallback (libp2p mplex deprecation 2025-02-25).
- **Gossipsub's future in Ethereum.** Partial messages shipped for columns; Age Manning (2025-11-26) speaks of "moving more
  towards custom implementations ... and shifting from gossipsub"; Waggle (#732), Topic Streams (#729), choke (#681),
  v2.0 lazy push (#653), PREAMBLE (#654/#706/#720) all open. No CL fork mandates anything beyond `/meshsub/1.1.0`.
- **Heartbeat and gossip overhead.** ProbeLab recommends 1 s heartbeat and IWANT limits; parameters remain 0.7 s / D=8.
- **Attestation bandwidth.** Redundant aggregates and per-attestation signatures dominate message counts; proposals to
  bundle attestations or gossip `AttestationData` separately (ethresear.ch 19157; Sukun's "Bundling attestations EIP" on the
  2026-07-29 P2P call) are unresolved (discord DR-19). This becomes acute with PQ signatures (hash-based signatures are
  kilobytes, not 96 bytes) and is a key input for the PQ chapters.
- **Validator privacy.** Subnet subscriptions and first-seen timing deanonymise validators; SPREAD (libp2p, experimental)
  and anonymity work continue; no CL spec change yet.
- **Peer scoring standardisation.** Still client-specific; v1.3 adds P₇ penalties for extension protocol violations.
- **Gloas scheduling and slot time.** Gloas/ePBS deadlines (3 s attestation) versus Quick Slots (10 s, EIP-8198 draft) and
  the abandoned 6 s proposal (EIP-7782).
- **Req/resp for header-first sync.** `beacon_blocks_by_head` merged; `beacon_block_headers_by_root` (PR #5179) closed;
  PR #5265 (offset/min_slot) open.
- **Post-quantum transport.** Hybrid ML-KEM Noise (libp2p #727) and ML-DSA peer IDs (#710) are open libp2p PRs; the CL spec
  has no PQ transport text yet; EIP-8321 hash-chain RANDAO is the only PQ-motivated item in consensus-specs `_features`.

## 7. Terms

- **libp2p**: modular P2P networking stack (transports, security, muxers, protocols) used by the CL.
- **multiaddr**: self-describing address string, e.g. `/ip4/1.2.3.4/udp/9000/quic-v1`.
- **multistream-select 1.0**: line-based protocol negotiation (`/multistream/1.0.0`, propose, echo or `na`).
- **Noise XX**: three-message Diffie-Hellman handshake pattern where both static keys are transmitted encrypted.
- **yamux / mplex**: stream multiplexers over a single TCP connection; yamux has per-stream flow control, mplex does not.
- **QUIC**: UDP-based transport (RFC 9000) with built-in TLS 1.3 and streams.
- **Peer ID**: multihash of a libp2p public key; CL peer IDs embed the 33-byte secp256k1 key directly (`16Uiu2HA...`).
- **ENR**: Ethereum Node Record (EIP-778), signed key-value record used by discv5.
- **discv5**: Ethereum's UDP discovery protocol, a Kademlia-like DHT of ENRs.
- **gossipsub**: libp2p pub/sub router with a per-topic mesh (eager push) and gossip (lazy pull via IHAVE/IWANT).
- **mesh / fanout**: peers that receive full messages for a subscribed topic / peers used to publish to an unsubscribed topic.
- **heartbeat**: periodic gossipsub maintenance tick (0.7 s in Ethereum).
- **GRAFT / PRUNE**: control messages to add/remove a mesh link.
- **IHAVE / IWANT / IDONTWANT**: advertise ids / request messages / ask mesh peers not to send a message already received.
- **mcache / seen cache**: recent full messages kept for IWANT replies / recent message ids for dedup.
- **flood publishing**: sending one's own message to all peers above the publish threshold, not only the mesh.
- **peer score (P1-P7)**: gossipsub v1.1 local reputation function controlling mesh membership, gossip and graylisting.
- **ACCEPT / REJECT / IGNORE**: application validation results; REJECT penalises the sender (P4), IGNORE does not.
- **StrictNoSign**: pubsub policy that omits `from`, `seqno`, `signature`, `key`.
- **message-id**: 20-byte content hash identifying a gossip message for dedup and IHAVE/IWANT.
- **fork digest**: 4-byte digest of fork version and genesis validators root (since Fulu also blob parameters) used in topics,
  Status and ENR.
- **BPO fork**: Blob-Parameter-Only fork (EIP-7892) that changes blob limits without other protocol changes.
- **subnet**: one of several gossip topics that partition a message type (64 attestation, 4 sync committee, 128 data column).
- **backbone / long-lived subnets**: the 2 attestation subnets every node subscribes to, derived from its node id.
- **committee / aggregator / selection proof**: validators assigned to attest in a slot / committee member selected by a
  BLS-signature lottery to aggregate / the signature proving selection.
- **SingleAttestation**: Electra network type for an unaggregated vote with explicit `committee_index` and `attester_index`.
- **sync committee**: 512 validators signing the head each slot for light clients (Altair).
- **req/resp**: CL request/response protocols, one libp2p stream per request.
- **ssz_snappy**: the only encoding: SSZ serialised, Snappy compressed (block format for gossip, frames for req/resp).
- **context bytes**: 4-byte fork digest preceding each req/resp response chunk since Altair.
- **`cgc` / `nfd` / `attnets` / `syncnets` / `eth2`**: ENR keys for custody group count / next fork digest / attestation
  subnets / sync subnets / fork id.
- **PTC**: Payload Timeliness Committee (512 validators per slot) voting whether the builder's payload appeared on time (Gloas).
- **ePBS**: enshrined proposer-builder separation (EIP-7732): block contains a builder bid; payload revealed later.
- **partial messages**: gossipsub extension exchanging only missing parts of a message (cells of a column).
- **Hermes**: ProbeLab's gossipsub tracing node used in the measurement posts.

## 8. Sources

### Specs and EIPs
- `ethereum/consensus-specs` @ `2ea9d96` (2026-11-17), `specs/*/p2p-interface.md`, `validator.md`, `configs/mainnet.yaml`,
  `presets/mainnet/*` — copies in `sources/raw/cl-networking/cs-*.md`. Primary source for everything in section 3.
- `libp2p/specs` @ `c750236` (2026-10-09): `pubsub/gossipsub/gossipsub-v1.0.md`, `-v1.1.md`, `-v1.2.md`, `-v1.3.md`,
  `partial-messages.md`, `extensions/`, `spread/`, `noise/`, `tls/`, `quic/`, `mplex/`, `yamux/`, `connections/`,
  `identify/`, `peer-ids/`, `autonat/`, `relay/` — copies `sources/raw/cl-networking/libp2p-*`.
- EIP-7549, EIP-7251, EIP-7892, EIP-7594, EIP-8198 saved in `sources/raw/cl-networking/eip-*.md`; EIP-7732, 7688, 8025,
  8148, 8205, 8321 headers read from `https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-<n>.md`.
- consensus-specs v1.0.0 phase0 `validator.md` (random subnet constants), read via `gh api ...?ref=v1.0.0`.

### Repositories, PRs
- consensus-specs PRs: #3312 (attnet revamp, 2023-05-10), #3545 (prefix mapping, closed), #3644 (`quic` ENR, 2024-12-02),
  #3866 (deprecate mplex, open), #3900 (`SingleAttestation`, 2024-10-31), #4045 (gossip limits, 2025-01-09), #4354 (BPO
  digest + `nfd`, 2025-06-11), #4476 (BPS timing, 2025-08-11), #4484 (6 s slots, closed), #4558 (cell dissemination via
  partial messages, 2026-03-25), #5181 (`beacon_blocks_by_head`, 2026-05-11), #5238/#5294/#5605 (executable gossip
  validation), #5330 (QUIC primary, 2026-07-06), #5768 (Electra subnet fix, 2026-10-28), #5835 (Gloas partial group id).
- libp2p/specs PRs (saved `raw/cl-networking/libp2p-pr-*.md`): #548 IDONTWANT, #642, #653 v2.0, #654/#706/#720
  PREAMBLE/IMRECEIVING, #664, #681 choke, #684 v1.3, #685 partial messages, #710 ML-DSA ids, #727 PQ Noise, #729 Topic
  Streams, #732 Waggle, #737.

### Forum posts (ethresear.ch, saved as `raw/cl-networking/er-<id>-*.md`)
- 19686 "Gossip IWANT/IHAVE Effectiveness in Ethereum's Gossipsub network", ProbeLab, 2024-05-30 — gossip overhead ratios.
- 19750 "Gossipsub Network Dynamicity through GRAFTs and PRUNEs", ProbeLab, 2024-06-06 — mesh stability.
- 19921 "Number Duplicate Messages in Ethereum's Gossipsub Network", ProbeLab, 2024-06-27 — duplicate model and data.
- 19952 "Ethereum Node Message Propagation Bandwidth Consumption", ProbeLab, 2024-07-02 — bandwidth breakdown.
- 19982 "Gossipsub Message Propagation Latency", ProbeLab, 2024-07-05 — block arrival CDF.
- 20020 "Deep Diving Attestations - A quantitative analysis", 2024-07-09 — attestation timing (saved, skimmed).
- 21138 "Bandwidth Availability in Ethereum: Regional Differences and Network Impacts", ProbeLab, 2024-12-02.
- 21561 "Gossipsub Network Diameter Estimate", ProbeLab, 2025-01-23.
- 21819 "Status Update: IDONTWANT Message Adoption on Ethereum Mainnet", ProbeLab, 2025-02-24 (+2025-04-09 update).
- 21893 "Doubling the blob count with Gossipsub v2.0", 2025-03-07 (saved, not mined; DA-focused).
- 22652 "Impact of IDONTWANT in the number of duplicates", ProbeLab, 2025-06-20.

### Papers
- Vyzovitis, Napora, McCormick, Dias, Psaras, "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0
  Networks", arXiv 2007.02754, 2020-07-06 — abstract saved as `raw/cl-networking/paper-gossipsub-v1.1-arxiv-abstract.xml`.

### Other notes in this repository
- `sources/notes/discord-cl-networking.md` — Discord history of the same decisions (DR-1 to DR-30).

## 9. Not verified

- **Spec text vs PR #5330 description.** The PR body says TCP is downgraded to SHOULD and mplex from MUST to MAY; the merged
  text (and the current phase0 file) says "All implementations MUST support the QUIC (UDP) libp2p transport and the TCP
  libp2p transport" and "Clients that support the TCP transport MUST support mplex and MAY support yamux". The spec text is
  taken as authoritative.
- **"recommended defaults" for D/D_low.** The phase0 rationale calls D=8, D_low=6 "recommended defaults", but the libp2p v1.0
  defaults are D=6, D_low=4 (D_high=12 matches). Origin of 8/6 not traced here (probably the Protocol Labs evaluation report,
  whose IPFS link was not fetched).
- **`seen_ttl` formula conflict.** The parameter list gives `milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)`
  (768 s); the rationale gives `SLOTS_PER_EPOCH * SLOT_DURATION_MS / 1000 / heartbeat_interval` (≈ 548.6, which would be a
  number of heartbeats, ≈ 384 s). Client values not checked.
- **Gossipsub v1.2 not mandated.** No CL file names `/meshsub/1.2.0`; IDONTWANT deployment is client-driven (ProbeLab
  adoption data). Not checked whether any client refuses v1.1-only peers.
- **Connection setup round trips and bytes** in 3.1 are my derivations from component specs, not measurements.
- **Wire sizes** (240 B, ~493 B, framing ~60 B) and the per-slot bandwidth arithmetic in 3.5 are derivations; duplicate
  factors come from Holesky/mainnet Hermes traces with a non-standard node (~250 peers).
- **Validator count** from a single public beacon API endpoint (publicnode.com) at one moment; not cross-checked.
- **"over 90% of unique messages are aggregates"** is from a Holesky trace in 2024 (pre-Electra); not re-measured on mainnet.
- **Executable gossip validation for phase0/altair**: PRs found for Electra (#5238), Gloas (#5294), Heze (#5605); the date of
  the phase0 conversion was not traced.
- **Background items not covered in depth** (time budget): Least Authority / other gossipsub audits, the Protocol Labs
  gossipsub evaluation report's numbers, the gossipsub v1.1 paper's attack evaluation results beyond the abstract, client
  QUIC adoption dates per client, validator deanonymisation numbers (Heimbach et al.). These should be fetched before writing
  those passages.
- **Gloas activation**: `GLOAS_FORK_EPOCH` is `FAR_FUTURE_EPOCH` in `configs/mainnet.yaml` at `2ea9d96`; the planned date
  ("Glamsterdam") was not checked.

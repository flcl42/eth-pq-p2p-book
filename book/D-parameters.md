# Appendix D. Parameters and constants

Every value is copied from a specification file. All rows were checked on **23 December 2026**, and the rows whose
sources changed after that on **28 December 2026**, against these commits: `consensus-specs` b756863 (master, 25
December), `ethereum/network-specs` 42ceb27 (22 December), the branch `pq` of `consensus-specs` at 4aa9b2e (15
December), `libp2p-specs` d017f46 (14 December), `ethereum/EIPs` 7107043 (26 December) and `leanSpec` 657c740 (29
November, when its repository was archived). The ethp2p rows were read at `ethp2p` 22d4397 (17 December). Where a
caption or a row names another commit, the value is historical or was read there.

`network-specs` is the renamed `ethereum/devp2p`. Its files moved on 4 December 2026: `discv4.md`, `enr.md` and
`discv5/` are now in `discovery/`, `caps/eth.md` and `caps/snap.md` in `execution/`, and `rlpx.md` in `transport/`.
Names are written as in the specification. Source paths are relative to `sources/_clones/` (the clone of `network-specs`
is `devp2p/`, and the clone of the `pq` branch is `cs-pq/`), except the draft branches of 17 November, which are saved
in `sources/raw/consensus-evolution/spec-pq-gasper/` and `spec-pq-dc/`. A derived value says how it is computed, and a
value that no specification states is marked "our arithmetic". Status words follow the book's list. Appendix E indexes
the EIPs named here. Appendix C holds the message catalogues.

The forks behind the status words: Phase 0 to Fulu are Mainnet. **Gloas** is scheduled on mainnet for 26 January 2027;
**Heze** (Hegotá) and **Izar** have no date. The design that is scheduled for Izar is PQ Orbit (Section D.13). The `pq`
and `pq-dc` drafts of Section D.8 are not scheduled.

## D.1 Time

Table D.1 - slot and epoch (`consensus-specs/configs/mainnet.yaml`, `presets/mainnet/phase0.yaml`). Mainnet.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `SLOT_DURATION_MS` | 12000 | ms | length of a slot (12 s) | `configs/mainnet.yaml` | 16 |
| `SLOTS_PER_EPOCH` | 32 | slots | slots in an epoch; derived: 32 × 12 s = 384 s | `presets/mainnet/phase0.yaml` | 16 |
| `SLOT_DURATION_MS_EIP8198` | 10000 | ms | slot length proposed by EIP-8198 (declined for Hegotá, Chapter 16); not active | `configs/mainnet.yaml` | 16 |
| `MAXIMUM_GOSSIP_CLOCK_DISPARITY` | 500 | ms | clock difference assumed between honest nodes | `configs/mainnet.yaml` | 19, 21 |
| `ATTESTATION_PROPAGATION_SLOT_RANGE` | 32 | slots | slots during which an attestation may propagate | `configs/mainnet.yaml` | 21 |
| `GLOAS_FORK_VERSION`, `GLOAS_FORK_EPOCH` | `0x07000000`, 505600 | - | Glamsterdam on mainnet: 26 January 2027, 14:40:23 UTC (Scheduled) | `configs/mainnet.yaml` | 16 |
| `HEZE_FORK_VERSION`, `HEZE_FORK_EPOCH` | `0x08000000`, 18446744073709551615 | - | Hegotá; no epoch yet | `configs/mainnet.yaml` | 41 |
| `IZAR_FORK_VERSION`, `IZAR_FORK_EPOCH` | `0x09000000`, 18446744073709551615 | - | Izar; no epoch yet | `configs/mainnet.yaml` | 31, 41 |
| `GAS_LIMIT_SCHEDULE` | epoch 505600: 200,000,000 | gas | block gas limit from the Gloas fork (EIP-8261) | `configs/mainnet.yaml` | 16, 41 |

Table D.2 - slot deadlines in basis points of `SLOT_DURATION_MS` (`consensus-specs/configs/mainnet.yaml`). The time is
`(bps × SLOT_DURATION_MS + BASIS_POINTS // 2) // BASIS_POINTS` with `BASIS_POINTS` = 10000
(`specs/phase0/fork-choice.md`, `get_slot_component_duration_ms`), rounded to the millisecond.

| Name | Value (bps) | Time in a 12 s slot | Fork | Meaning | Chapter |
|---|---|---|---|---|---|
| `PROPOSER_REORG_CUTOFF_BPS` | 1667 | 2000 ms | Phase 0 to Fulu (Mainnet) | a proposer may re-org a late head only before this offset | 16 |
| `ATTESTATION_DUE_BPS` | 3333 | 4000 ms | Phase 0 to Fulu (Mainnet) | latest time to attest | 16 |
| `AGGREGATE_DUE_BPS` | 6667 | 8000 ms | Phase 0 to Fulu (Mainnet) | latest time to publish an aggregate | 16 |
| `SYNC_MESSAGE_DUE_BPS` | 3333 | 4000 ms | Altair to Fulu (Mainnet) | sync-committee message deadline | 16 |
| `CONTRIBUTION_DUE_BPS` | 6667 | 8000 ms | Altair to Fulu (Mainnet) | sync-committee contribution deadline | 16 |
| `ATTESTATION_DUE_BPS_GLOAS` | 2500 | 3000 ms | Gloas (Scheduled) | attestation deadline with enshrined builders | 16 |
| `AGGREGATE_DUE_BPS_GLOAS` | 5000 | 6000 ms | Gloas (Scheduled) | aggregate deadline | 16 |
| `SYNC_MESSAGE_DUE_BPS_GLOAS` | 2500 | 3000 ms | Gloas (Scheduled) | sync-committee message deadline | 16 |
| `CONTRIBUTION_DUE_BPS_GLOAS` | 5000 | 6000 ms | Gloas (Scheduled) | contribution deadline | 16 |
| `PAYLOAD_DUE_BPS` | 5000 | 6000 ms | Gloas (Scheduled) | the payload must be seen by this time to count as timely | 16 |
| `PAYLOAD_ATTESTATION_DUE_BPS` | 7500 | 9000 ms | Gloas (Scheduled) | payload timeliness votes due | 16 |
| `INCLUSION_LIST_DUE_BPS` | 7500 | 9000 ms | EIP-7805 feature built on Heze (Specified); listed under `# EIP7805` in `configs/mainnet.yaml` (FOCIL is declined for Hegotá) since 3389435 (2026-12-05), before that under Heze | inclusion lists due | 16 |

Table D.3 - rounds and slot components in the post-quantum drafts (Specified drafts, not merged). Rows of EIP-8453 read
at `pq` 67c1688 (2026-12-07); the feature entered the `pq` branch with commit 241e84f (2026-11-29).

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `SLOTS_PER_ROUND` | `Slot(2**3)` = 8 | slots | slots in one round of the finality gadget; derived: 8 × 12 s = 96 s. The PQ-DC networking design (dc-networking `research/strawman/README.md`) chose 32 on 3 December 2026; no specification has that value yet | `cs-pq/specs/_features/eip8453/beacon-chain.md`, `presets/mainnet/eip8453.yaml` | 31 |
| `GENESIS_ROUND` | `Round(0)` | round | first round | `cs-pq/specs/_features/eip8453/beacon-chain.md` | 31 |
| `TIMEOUT_DELAY_SLOTS` | `SLOTS_PER_ROUND` | slots | delay before a round times out | `cs-pq/specs/_features/eip8453/beacon-chain.md` | 31 |
| `HEAD_VOTE_DUE_BPS` | `Uint64(2500)` | bps | head votes due: 25 % of `SLOT_DURATION_MS`, 3000 ms | `cs-pq/specs/_features/eip8453/fork-choice/local-store.md`, `configs/mainnet.yaml` | 31 |
| `SUPPORT_CUTOFF_BPS` | `Uint64(5000)` | bps | support cutoff: 50 % of the slot, 6000 ms | same | 31 |
| `VIEW_FREEZE_BPS` | `Uint64(7500)` | bps | view freeze: 75 % of the slot, 9000 ms | same | 31 |
| `SLOW_LOCK_WINDOW` | `Slot(2**5)` = 32 | slots | slow-confirmation window and longest lock; was `Slot(2**2)` = 4 in `pq-dc` (2026-11-17) | `cs-pq/specs/_features/eip8453/fork-choice/available-chain.md` | 31 |
| `FAST_LOCK_EXTENSION` | `Slot(2)` | slots | slots added to the latest live fast expiry; new in EIP-8453 | same | 31 |
| `PENDING_FINALITY_WINDOW` | `Uint64(2**1)` = 2 | rounds | pending finality window; was `Uint64(2**2)` = 4 in `pq-dc` | `cs-pq/specs/_features/eip8453/beacon-chain.md`, `presets/mainnet/eip8453.yaml` | 31 |
| `DEEP_FG_SOURCE_SLOTS` | `Slot(2**10)` = 1024 | slots | a depth bound for finality-gadget sources; the spec calls the mainnet value "experimental" and "not a certified production healing bound"; derived: 1024 × 12 s = 3.4 hours | same | 31 |
| `FG_REWARD_WINDOW` | `Slot(16)` | slots | slots of delay after which the payments for a finality-gadget vote reach zero | `cs-pq/specs/_features/eip8453/beacon-chain.md` | 31 |
| `MIN_ROUNDS_TO_INACTIVITY_LEAK` | `Round(2**4)` = 16 | rounds | rounds without finality before the leak starts | `cs-pq/specs/_features/eip8453/beacon-chain.md`, `presets/mainnet/eip8453.yaml` | 31 |
| `AGGREGATION_CUTOFF_BPS` | `Uint64(4000)` | bps | PQ-Gasper only: the aggregator at position 0 of an aggregation committee stops collecting at 40 % of the slot, 4800 ms; each later position adds `AGGREGATOR_DELAY_BPS` (4.8 / 5.4 / 6.0 / 6.6 s) | `pq` `validator.md`, `configs/mainnet.yaml` (commit 4595f0f, 2026-11-19) | 28, 31 |
| `AGGREGATE_DUE_BPS_PQ` | `Uint64(6000)` | bps | PQ-Gasper only: the aggregator at position 0 broadcasts at 60 % of the slot, 7200 ms; later positions add `AGGREGATOR_DELAY_BPS` (7.2 / 7.8 / 8.4 / 9.0 s); replaces `AGGREGATE_DUE_BPS_GLOAS` | same | 28, 31 |
| `AGGREGATOR_DELAY_BPS` | `Uint64(500)` | bps | PQ-Gasper only: stagger between the aggregators of a committee, 5 % of the slot, 600 ms | same | 28, 31 |

PQ-Gasper itself (`specs/_features/pq/`) has no round constants; the round constants of the `pq` branch belong to its
EIP-8453 feature. It keeps the attestation deadline of Table D.2 (`ATTESTATION_DUE_BPS_GLOAS`, 3 s). Since commit
4595f0f (2026-11-19) its aggregators no longer use `AGGREGATE_DUE_BPS_GLOAS` but the staggered schedule of the three
rows above; at `ee867e9` (2026-11-17) all four aggregators of a committee broadcast at 6 s.

## D.2 Gossipsub parameters as Ethereum sets them

Table D.4 - parameters of `/meshsub/1.1.0` on the consensus layer (`consensus-specs/specs/phase0/p2p-interface.md`,
"Gossipsub Parameters"). Mainnet. Derived time values use the heartbeat of 0.7 s.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `D` | 8 | peers | stable mesh target per topic | `phase0/p2p-interface.md` | 19 |
| `D_low` | 6 | peers | graft below this mesh size | `phase0/p2p-interface.md` | 19 |
| `D_high` | 12 | peers | prune above this mesh size | `phase0/p2p-interface.md` | 19 |
| `D_lazy` | 6 | peers | gossip target (`IHAVE` recipients) | `phase0/p2p-interface.md` | 19 |
| `heartbeat_interval` | 0.7 | s | time between heartbeats | `phase0/p2p-interface.md` | 19 |
| `fanout_ttl` | 60 | s | lifetime of fan-out state for topics we publish to but do not subscribe to | `phase0/p2p-interface.md` | 19 |
| `mcache_len` | 6 | windows | history windows kept for `IWANT`; derived: 6 × 0.7 s = 4.2 s | `phase0/p2p-interface.md` | 19 |
| `mcache_gossip` | 3 | windows | windows announced in `IHAVE`; derived: 2.1 s | `phase0/p2p-interface.md` | 19 |
| `seen_ttl` | `milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)` = 768 | s | lifetime of a seen message ID (two epochs) | `phase0/p2p-interface.md` | 19 |
| Protocol ID | `/meshsub/1.1.0` | - | gossipsub version Ethereum mandates (v1.0 and the v1.1 extension) | `phase0/p2p-interface.md` | 19 |

Table D.5 - gossipsub parameters of version 1.1 that Ethereum does not set. "Not set" means `phase0/p2p-interface.md`
gives no value ("currently under investigation"). The default is the libp2p default.

| Name | libp2p default | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `PruneBackoff` | 1 minute | time | no re-GRAFT after a PRUNE | `libp2p-specs/pubsub/gossipsub/gossipsub-v1.1.md` | 19 |
| `UnsubscribeBackoff` | 10 seconds | time | backoff after leaving a topic | `gossipsub-v1.1.md` | 19 |
| `FloodPublish` | `true` | boolean | flood own messages to all peers above the publish threshold | `gossipsub-v1.1.md` | 19 |
| `GossipFactor` | 0.25 | fraction | share of eligible peers that get `IHAVE` when more than `D_lazy` are available | `gossipsub-v1.1.md` | 19 |
| `D_score` | 4 or 5 for a `D` of 6 | peers | peers kept by score when pruning | `gossipsub-v1.1.md` | 19, 20 |
| `D_out` | 2 for a `D` of 6 | peers | outbound mesh connections to keep; below `D_low` and at most `D`/2 | `gossipsub-v1.1.md` | 19, 20 |

The libp2p defaults of v1.0 are `D` 6, `D_low` 4, `D_high` 12, `heartbeat_interval` 1 second, `fanout_ttl` 60 seconds,
`mcache_len` 5, `mcache_gossip` 3 and `seen_ttl` 2 minutes (`gossipsub-v1.0.md`).

Two open drafts of 26 December 2026 add parameters of their own (Proposed; Chapter 20, Sections 20.7.6 and 20.7.7).
Gossipsub-Plus (network-specs #345): the request window `W`, 800 ms under heavy load or 200 ms at today's sizes;
`OfferTTL`, 30 seconds in the simulations; `MaxOffersPerPeer`, at least 256; `OwnGossipWait`, 10 heartbeats.
Gossipsub-PushPull (network-specs #346): `R` = 2 pushes per forwarded message, and `MaxIHaveMessages` of at least 512
instead of 10.

## D.3 Size limits

Table D.6 - size limits (bytes unless stated).

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `MAX_PAYLOAD_SIZE` | `Uint64(10 * 2**20)` = 10,485,760 | bytes | uncompressed payload of a gossip message or a req/resp chunk | `consensus-specs/specs/phase0/p2p-interface.md`, `configs/mainnet.yaml` | 19, 22 |
| `max_compressed_len(n)` | `32 + n + n // 6` | bytes | worst-case Snappy size of `n` bytes; for `MAX_PAYLOAD_SIZE`: 12,233,418 | `phase0/p2p-interface.md` | 3, 19 |
| `max_message_size()` | `max(max_compressed_len(MAX_PAYLOAD_SIZE) + 1024, 1 MiB)` = 12,234,442 | bytes | largest encoded gossipsub `RPCMsg` | `phase0/p2p-interface.md` | 19 |
| message-id length | 20 | bytes | first 20 bytes of SHA-256 over the domain and the data | `phase0/p2p-interface.md` | 19 |
| `MESSAGE_DOMAIN_VALID_SNAPPY` | `0x01000000` | 4 bytes | message-id domain for data that decompresses | `configs/mainnet.yaml` | 19 |
| `MESSAGE_DOMAIN_INVALID_SNAPPY` | `0x00000000` | 4 bytes | message-id domain for data that does not | `configs/mainnet.yaml` | 19 |
| `ErrorMessage` limit | `LIMIT = 256` | bytes | text of an unsuccessful response chunk | `phase0/p2p-interface.md` | 22 |
| `MAX_REQUEST_BLOCKS` | `Uint64(2**10)` = 1,024 | blocks | blocks per request, Phase 0 to Capella | `phase0/p2p-interface.md` | 22 |
| `MAX_REQUEST_BLOCKS_DENEB` | `Uint64(2**7)` = 128 | blocks | blocks per request since Deneb | `deneb/p2p-interface.md` | 22 |
| `compute_max_request_blob_sidecars()` | `MAX_REQUEST_BLOCKS_DENEB * MAX_BLOBS_PER_BLOCK` = 768; Electra: `MAX_REQUEST_BLOCKS_DENEB * MAX_BLOBS_PER_BLOCK_ELECTRA` = 1,152 | sidecars | blob sidecars per request (deprecated since Fulu) | `deneb/p2p-interface.md`, `electra/p2p-interface.md` | 23 |
| `compute_max_request_data_column_sidecars()` | `MAX_REQUEST_BLOCKS_DENEB * NUMBER_OF_COLUMNS` = 128 × 128 = 16,384 | sidecars | data column sidecars per request | `fulu/p2p-interface.md` | 23 |
| `MAX_REQUEST_PAYLOADS` | `Uint64(2**7)` = 128 | envelopes | payload envelopes per request (Gloas) | `gloas/p2p-interface.md` | 22 |
| `MAX_REQUEST_INCLUSION_LIST` | `Uint64(2**4)` = 16 | lists | inclusion lists per request (EIP-7805 feature built on Heze; in Heze until 3389435, 2026-12-05) | `specs/_features/eip7805/p2p-interface.md` at 02c6914 | 22 |
| `MAX_REQUEST_LIGHT_CLIENT_UPDATES` | `Uint64(2**7)` = 128 | updates | light-client updates per request | `altair/light-client/p2p-interface.md` | 22 |
| `MAX_CONCURRENT_REQUESTS` | `Uint64(2)` | requests | concurrent requests per protocol ID that a client may issue | `phase0/p2p-interface.md` | 22 |
| `MIN_TRANSACTION_GAS` | `Uint64(2**12)` = 4,096 | gas | smallest gas of a transaction; bounds the number of transactions that gossip accepts in an envelope (Gloas) | `gloas/p2p-interface.md`, `configs/mainnet.yaml` | 16 |
| `LIMIT` of a progressive list type | one per type; for example `MAX_ATTESTATIONS_ELECTRA` for `Attestations` | elements | the SSZ decoder rejects a longer list; since commit 2465d6c (2026-12-08, pull request #5642) this replaces the constants of the next three rows, in Gloas and in the features built on it | `gloas/beacon-chain.md` at 2465d6c | 3 |
| largest `SignedAggregateAndProof` | 16,829 | bytes | follows from the types of Gloas; the constant `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE` until 2026-12-08 | `gloas/p2p-interface.md` at 02c6914 | 19 |
| largest `AttesterSlashing` | 2,097,616 | bytes | the same; `MAX_ATTESTER_SLASHING_SIZE` until 2026-12-08 | same | 19 |
| largest `SignedExecutionPayloadBid` | 196,932; EIP-7805: 196,934 | bytes | the same; `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` and `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_EIP7805` until 2026-12-08 | same; `presets/mainnet/eip7805.yaml` at 02c6914 | 16 |
| `MAX_SIGNED_INCLUSION_LIST_SIZE` | `Uint64(41112)` | bytes | SSZ bound, EIP-7805 (Heze until 3389435, 2026-12-05); still a constant after 2465d6c | `specs/_features/eip7805/p2p-interface.md`, `presets/mainnet/eip7805.yaml` at 02c6914 | 16 |
| `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST` | `Uint64(2**13)` = 8,192 | bytes | transactions in one inclusion list (EIP-7805; Heze until 3389435, 2026-12-05) | `specs/_features/eip7805/p2p-interface.md` at 02c6914 | 16 |
| RLPx decompressed message limit | 16 MiB | bytes | "Messages carrying uncompressed data larger than 16 MiB should be rejected" | `network-specs/transport/rlpx.md` | 9 |
| RLPx `frame-size` | 24-bit big-endian; at most 16,777,215 | bytes | size of the frame data, compressed | `network-specs/transport/rlpx.md` | 9 |
| `eth` practical message limit | typically 10 MiB | bytes | larger messages: disconnect the peer | `network-specs/execution/eth.md` | 10 |
| `eth` response soft limit | 2 MiB | bytes | headers, bodies, receipts, access lists, cells | `network-specs/execution/eth.md` | 10 |
| `NewPooledTransactionHashes` soft limit | 4096 items (about 150 KiB) | items | one announcement | `network-specs/execution/eth.md` | 11 |
| `GetPooledTransactions` soft limit | 256 hashes (8 KiB) | hashes | one request | `network-specs/execution/eth.md` | 11 |
| `GetCells` soft limit | 64 hashes | hashes | one request | `network-specs/execution/eth.md` | 11 |
| `snap` `BlockAccessLists` soft limit | 2 MiB | bytes | one response | `network-specs/execution/snap.md` | 12 |
| maximum node record (ENR) | 300 | bytes | larger records must be rejected | `network-specs/discovery/enr.md` | 4, 8 |
| discv4 packet | at most 1,280 | bytes | UDP datagram | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv5 packet | at most 1,280; at least 63 | bytes | UDP datagram; smaller ones are rejected | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| discv5 `request-id` | at most 8 | bytes | RLP byte array chosen by the requester | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| ethp2p `maxHelloFrame` | 16 KiB | bytes | the `HELLO` frame, checked before allocation | `specs/01-transport/03-hello.md`; `hello.go` | 32 |
| ethp2p `MaxRecordSize` | 300 | bytes | node record in the `HELLO` | `enr/enr.go` | 32 |
| ethp2p `maxShardHeadFrame`, `maxTopicIDLen` | 32 KiB, 128 | bytes | head of a coded piece; topic name | `broadcast/wire.go` | 32 |
| ethp2p `defaultMaxObjectSize` | 16 MiB | bytes | one broadcast object; configurable | `broadcast/wire.go` | 32 |
| ethp2p `defaultMaxDatagramSize` | 1,152 | bytes | budget of one QUIC datagram | `transport/conn.go` | 32 |

The payload bound of a message is the lower of `MAX_PAYLOAD_SIZE` and its type-specific SSZ bound
(`phase0/p2p-interface.md`, "Gossipsub size limits").

## D.4 Attestation and committee constants

Table D.7 - attestation, committee and subnet constants (Mainnet unless the fork says otherwise).

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `MAX_COMMITTEES_PER_SLOT` | 64 | committees | upper bound of committees in a slot | `presets/mainnet/phase0.yaml` | 21 |
| `TARGET_COMMITTEE_SIZE` | 128 | validators | committee size when there are enough validators | `presets/mainnet/phase0.yaml` | 21 |
| `MAX_VALIDATORS_PER_COMMITTEE` | 2048 | validators | upper bound of a committee | `presets/mainnet/phase0.yaml` | 21 |
| `TARGET_AGGREGATORS_PER_COMMITTEE` | `Uint64(2**4)` = 16 | validators | expected aggregators per committee | `specs/phase0/validator.md` | 21 |
| `ATTESTATION_SUBNET_COUNT` | `Uint64(2**6)` = 64 | subnets | attestation subnets | `configs/mainnet.yaml` | 21 |
| `ATTESTATION_SUBNET_EXTRA_BITS` | `Uint64(0)` | bits | extra `NodeId` bits used to map a node to a subnet | `configs/mainnet.yaml` | 21 |
| `SUBNETS_PER_NODE` | `Uint64(2)` | subnets | long-lived subnets a beacon node subscribes to | `configs/mainnet.yaml` | 18, 21 |
| `EPOCHS_PER_SUBNET_SUBSCRIPTION` | `Epoch(2**8)` = 256 | epochs | rotation period of the long-lived subnets; derived: 256 × 384 s = 98,304 s | `configs/mainnet.yaml` | 21 |
| `MIN_ATTESTATION_INCLUSION_DELAY` | 1 | slots | earliest inclusion of an attestation | `presets/mainnet/phase0.yaml` | 21 |
| `MAX_ATTESTATIONS` | 128 | attestations | per block, Phase 0 to Deneb | `presets/mainnet/phase0.yaml` | 21 |
| `MAX_ATTESTATIONS_ELECTRA` | 8 | attestations | per block since Electra | `presets/mainnet/electra.yaml` | 21 |
| `MAX_ATTESTER_SLASHINGS` | 2 | slashings | per block, Phase 0 to Deneb | `presets/mainnet/phase0.yaml` | 21 |
| `MAX_ATTESTER_SLASHINGS_ELECTRA` | 1 | slashings | per block since Electra; from epoch 501,248 until Izar a block with one is rejected (EIP-8560) | `presets/mainnet/electra.yaml`, `fulu/p2p-interface.md` | 21 |
| `ATTESTER_SLASHINGS_DISABLED_EPOCH` | 501,248 | epoch | 7 January 2027, 06:27:35 UTC; Sepolia 373,880, Hoodi 148,672; from here to Izar no attester slashings (EIP-8560) | `configs/mainnet.yaml`, `fulu/fork-choice.md` | 15 |
| `SYNC_COMMITTEE_SIZE` | 512 | validators | sync committee | `presets/mainnet/altair.yaml` | 21 |
| `SYNC_COMMITTEE_SUBNET_COUNT` | `Uint64(2**2)` = 4 | subnets | sync-committee subnets | `specs/altair/validator.md` | 21 |
| `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` | `Uint64(2**4)` = 16 | validators | expected aggregators per sync subcommittee | `specs/altair/validator.md` | 21 |
| `PTC_SIZE` | 512 | validators | payload timeliness committee (Gloas, Scheduled) | `presets/mainnet/gloas.yaml` | 16 |
| `MAX_PAYLOAD_ATTESTATIONS` | 4 | attestations | per block (Gloas, Scheduled) | `presets/mainnet/gloas.yaml` | 16 |
| `PAYLOAD_TIMELY_THRESHOLD_DENOMINATOR`, `DATA_AVAILABILITY_THRESHOLD_DENOMINATOR` | `Uint64(2)`, `Uint64(2)` | - | a payload is timely, or its data available, with more than half of the PTC (Gloas) | `gloas/fork-choice.md` | 16 |
| `INCLUSION_LIST_COMMITTEE_SIZE` | 16 | validators | inclusion list committee (EIP-7805 feature built on Heze, Specified; in `heze.yaml` until 3389435, 2026-12-05) | `presets/mainnet/eip7805.yaml` at 02c6914 | 16 |
| `PROPOSER_SCORE_BOOST` | 40 | percent | fork-choice weight of a timely block | `configs/mainnet.yaml` | 14 |

## D.5 Data availability

Table D.8 - blob, cell, column and custody constants (Fulu, Mainnet). Derived sizes: a blob is 4096 × 32 = 131,072
bytes; an extended blob is 8192 × 32 = 262,144 bytes; a cell is 64 × 32 = 2,048 bytes.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `BYTES_PER_FIELD_ELEMENT` | `Uint64(32)` | bytes | one BLS scalar field element | `specs/deneb/beacon-chain.md` | 23 |
| `FIELD_ELEMENTS_PER_BLOB` | 4096 | elements | field elements in a blob | `presets/mainnet/deneb.yaml` | 23 |
| `FIELD_ELEMENTS_PER_EXT_BLOB` | 8192 (`2 * FIELD_ELEMENTS_PER_BLOB`) | elements | Reed-Solomon extended blob | `presets/mainnet/fulu.yaml` | 23 |
| `FIELD_ELEMENTS_PER_CELL` | 64 | elements | field elements in a cell | `presets/mainnet/fulu.yaml` | 23 |
| `CELLS_PER_EXT_BLOB` | 128 | cells | cells in an extended blob | `presets/mainnet/fulu.yaml` | 23 |
| `NUMBER_OF_COLUMNS` | 128 | columns | columns of the extended matrix | `presets/mainnet/fulu.yaml` | 23 |
| `MAX_BLOB_COMMITMENTS_PER_BLOCK` | 4096 | commitments | upper bound of blob commitments in a block body; also the limit of a `DataColumn` | `presets/mainnet/deneb.yaml` | 23 |
| `KZG_COMMITMENT_INCLUSION_PROOF_DEPTH` | 17 | hashes | Merkle proof depth of a blob commitment (Deneb) | `presets/mainnet/deneb.yaml` | 23 |
| `KZG_COMMITMENTS_INCLUSION_PROOF_DEPTH` | 4 | hashes | Merkle proof depth of the commitment list (Fulu) | `presets/mainnet/fulu.yaml` | 23 |
| `NUMBER_OF_CUSTODY_GROUPS` | 128 | groups | custody groups | `configs/mainnet.yaml` | 23 |
| `CUSTODY_REQUIREMENT` | 4 | groups | minimum custody of every node | `configs/mainnet.yaml` | 23 |
| `VALIDATOR_CUSTODY_REQUIREMENT` | 8 | groups | minimum custody of a node with validators | `configs/mainnet.yaml` | 23 |
| `BALANCE_PER_ADDITIONAL_CUSTODY_GROUP` | 32000000000 | Gwei | one more group per 32 ETH of attached balance | `configs/mainnet.yaml` | 23 |
| `SAMPLES_PER_SLOT` | 8 | groups | minimum sampling per slot; `sampling_size = max(SAMPLES_PER_SLOT, custody_group_count)` | `configs/mainnet.yaml`, `specs/fulu/das-core.md` | 23 |
| `DATA_COLUMN_SIDECAR_SUBNET_COUNT` | 128 | subnets | data column subnets | `configs/mainnet.yaml` | 23 |
| `BLOB_SIDECAR_SUBNET_COUNT` | 6 | subnets | blob sidecar subnets, Deneb (deprecated at Fulu) | `configs/mainnet.yaml` | 23 |
| `BLOB_SIDECAR_SUBNET_COUNT_ELECTRA` | 9 | subnets | blob sidecar subnets, Electra (deprecated at Fulu) | `configs/mainnet.yaml` | 23 |
| `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` | `Epoch(2**12)` = 4,096 | epochs | serving window for blob sidecars; derived: 4,096 × 384 s = 1,572,864 s, 18.2 days | `configs/mainnet.yaml` | 23 |
| `MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS` | `Epoch(2**12)` = 4,096 | epochs | serving window for data column sidecars | `configs/mainnet.yaml` | 23 |
| `MIN_BLOB_DATA_RETENTION_MS` | 1572864000 | ms | the same window in time; used by EIP-8198 (not active) | `configs/mainnet.yaml` | 16, 23 |
| `cgc` | `Uint64`, big endian, no leading zero bytes | ENR key | custody group count of the node | `specs/fulu/p2p-interface.md` | 23 |

Table D.9 - blob counts per block (`configs/mainnet.yaml`, `BLOB_SCHEDULE`; the dates are the comments of the file). The
latest entry whose epoch has passed applies.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `MAX_BLOBS_PER_BLOCK` | 6 | blobs | limit since Deneb (2024-03-13) | `configs/mainnet.yaml` | 23 |
| `MAX_BLOBS_PER_BLOCK_ELECTRA` | 9 | blobs | limit since Electra (2025-05-07) | `configs/mainnet.yaml` | 23 |
| `BLOB_SCHEDULE` epoch 412672 | `MAX_BLOBS_PER_BLOCK`: 15 | blobs | first Blob Parameter Only (BPO) change, 2025-12-09 | `configs/mainnet.yaml` | 23 |
| `BLOB_SCHEDULE` epoch 419072 | `MAX_BLOBS_PER_BLOCK`: 21 | blobs | second change, 2026-01-07 | `configs/mainnet.yaml` | 23 |

## D.6 Discovery

Table D.10 - discovery parameters, as the specifications state them. "Unspecified" means the specification gives no
value.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| discv4 `k` | 16 | nodes | entries per k-bucket; 256 buckets, `2^i ≤ distance < 2^(i+1)` | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv4 `α` | 3 ("such as 3") | requests | concurrent FindNode packets in a lookup; a system-wide parameter | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv4 endpoint proof validity | 12 | hours | a sender is verified after a valid Pong within this time | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv4 FindNode answer | closest 16 nodes | nodes | what the specification asks the recipient to return | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv4 `MaxNeighbors` | 12 | nodes per Neighbors packet | go-ethereum `p2p/discover/v4wire/v4wire.go` (verified 2026-11-19); not in the specification | go-ethereum | 8 |
| discv4 packet `version` | 4 | - | Ping field | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv4 expiration | unspecified | - | packets carry an absolute UNIX time; the specification gives no lifetime | `network-specs/discovery/discv4/discv4.md` | 8 |
| discv5 `k` | 16 | nodes | entries per k-bucket | `network-specs/discovery/discv5/discv5-theory.md` | 8, 18 |
| discv5 `α` | typically 3 | requests | implementation-defined lookup concurrency | `network-specs/discovery/discv5/discv5-theory.md` | 8, 18 |
| discv5 FINDNODE result limit | 16 | nodes | recommended limit | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| discv5 request timeout | 500 | ms | "good" timeout of one request/response | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| discv5 handshake timeout | 1 | s | "good" timeout of the handshake | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| discv5 `protocol-id`, `version` | `"discv5"`, `0x0001` | - | fixed fields of the static header; packets with another `protocol-id` get no answer | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| discv5 `masking-key` | `dest-id[:16]` | 16 bytes | AES-128-CTR key of the header mask | `network-specs/discovery/discv5/discv5-wire.md` | 8 |
| TopDisc `K_register` | 5 | registrations per bucket | target active or pending registrations; open PR #338: 10 | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `K_lookup` | 5 | queries per bucket | registrar queries per bucket in a lookup; open PR #338: replaced by an adaptive search | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `F_return` | 10 | advertisements | returned by one registrar; open PR #338: 16 | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `F_lookup` | 30 | advertisers | target of distinct advertisers in a lookup; open PR #338: removed, the caller decides | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `E` | 15 | min | advertisement expiry; the same in open PR #338 | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `C` | 1000 | advertisements | registrar ad cache capacity; the same in open PR #338, as a hard limit | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `δ` | TBD | - | registration retry window; open PR #338: 5 s | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `Pocc` | 10 | - | occupancy exponent of the waiting-time function; the same in open PR #338 | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| TopDisc `G` | 10^-7 | - | safety constant of the waiting-time function; the same in open PR #338, without a lower bound | `network-specs/discovery/discv5/discv5-theory.md` | 8, 46 |
| `NODE_ID_BITS` | `Uint64(256)` | bits | node ID width on the discovery network | `consensus-specs/specs/phase0/p2p-interface.md` (not in `configs/mainnet.yaml`) | 18 |
| RLPx `Disconnect` grace | 2 | s | a sender waits this long for the peer to disconnect first | `network-specs/transport/rlpx.md` | 9 |
| ethp2p `defaultClassifyTimeout` | 5 | s | first byte of a stream under `ethp2p_0p` | `transport/endpoint.go` | 32 |
| ethp2p `maxStreamsPendingClassify` | 4 | streams per direction | streams not yet assigned to a stack | `transport/prefix.go` | 32 |
| ethp2p `defaultHelloTimeout`, `defaultHeaderTimeout` | 5, 5 | s | the peer's `HELLO`; a stream header | `stack.go` | 32 |
| ethp2p `maxProtocols` | 1,024 | protocols | entries in `Hello.protocols` | `hello.go` | 32 |
| ethp2p `maxQueuedUniStreams`, `maxQueuedBidiStreams` | 256, 64 | streams | unread streams per peer and protocol | `peer.go` | 32 |
| ethp2p `defaultMaxPending`, `defaultMaxBytes` | 32, 64 MiB | objects, bytes | broadcast objects waiting for the application | `broadcast/wire.go` | 32 |
| ethp2p Reed-Solomon `DataShards`, `ParityShards` | 16, 16 | shards | default coding (k, p) | `broadcast/rs/rs.go` | 32 |
| ethp2p Reed-Solomon `ForwardMultiplier` | 4 | peers | a relay sends a piece to at most this many; the origin has no cap | `broadcast/rs/rs.go` | 32 |
| ethp2p `pieceReaderLease`, `busyLifetime` | 300, 350 | ms | slow-sender check; life of a `receiving` bitmap | `broadcast/reservation.go`; `broadcast/rs/rs.go` | 32 |

The TopDisc rows give the merged text. Pull request #338 (open and no longer a draft, last changed on 15 December 2026)
also adds parameters that the merged text does not name, such as a base factor `Wbase` of 0.1 and tables of 18 buckets.
Chapter 46, Table 46.9 lists all of them.

## D.7 Lean consensus

The repository `leanSpec` was archived on 29 November 2026 and points to its successor, EthLib. Tables D.11 to D.13 give
its last state, 657c740. The constants in these files did not change after 0b7d33e (2 September 2026).

Table D.11 - lean chain constants (`leanSpec/src/lean_spec/spec/forks/lstar/config.py`). Devnet.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `SECONDS_PER_SLOT` | 4 | s | slot length | `lstar/config.py` | 29, 30 |
| `MILLISECONDS_PER_SLOT` | 4000 (`SECONDS_PER_SLOT * 1000`) | ms | slot length | `lstar/config.py` | 29 |
| `INTERVALS_PER_SLOT` | 5 | intervals | fork-choice intervals in a slot | `lstar/config.py` | 29 |
| `MILLISECONDS_PER_INTERVAL` | 800 (`MILLISECONDS_PER_SLOT // INTERVALS_PER_SLOT`) | ms | one interval | `lstar/config.py` | 29 |
| `GOSSIP_DISPARITY_INTERVALS` | 1 | intervals | future-slot tolerance for gossip votes; about 800 ms | `lstar/config.py` | 30 |
| `JUSTIFICATION_LOOKBACK_SLOTS` | 3 | slots | lookback for justification | `lstar/config.py` | 29 |
| `HISTORICAL_ROOTS_LIMIT` | 2**18 = 262,144 | roots | block roots kept in the state; the file says about 12.1 days at 4 s | `lstar/config.py` | 29 |
| `ATTESTATION_COMMITTEE_COUNT` | 1 | committees | committees per slot | `lstar/config.py` | 30 |
| `VALIDATOR_REGISTRY_LIMIT` | 2**12 = 4,096 | validators | registry limit | `lstar/config.py` | 29 |
| `MAX_ATTESTATIONS_DATA` | 8 | entries | distinct attestation data per block | `lstar/config.py` | 29 |

Table D.12 - lean networking and sync constants (`leanSpec/src/lean_spec/node/networking/config.py`,
`gossipsub/parameters.py`, `node/sync/config.py`). Devnet.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `MAX_REQUEST_BLOCKS` | 2**10 = 1,024 | blocks | blocks per request | `networking/config.py` | 30 |
| `MAX_PAYLOAD_SIZE` | 10 * 1024 * 1024 | bytes | uncompressed payload | `networking/config.py` | 30 |
| `RESP_TIMEOUT` | 10.0 | s | time to receive a complete response | `networking/config.py` | 30 |
| `MAX_ERROR_MESSAGE_SIZE` | 256 | bytes | error message | `networking/config.py` | 30 |
| `MIN_SLOTS_FOR_BLOCK_REQUESTS` | 3600 | slots | history window for `BlocksByRange`; derived: 14,400 s, 4 hours | `networking/config.py` | 30 |
| `PRUNE_BACKOFF` | 60 | s | wait before re-graft after PRUNE | `networking/config.py` | 30 |
| `GOSSIPSUB_DEFAULT_PROTOCOL_ID` | `/meshsub/1.2.0` | - | gossipsub version | `networking/config.py` | 30 |
| gossipsub `d`, `d_low`, `d_high`, `d_lazy` | 8, 6, 12, 6 | peers | as the beacon chain | `gossipsub/parameters.py` | 30 |
| gossipsub `heartbeat_interval_secs`, `fanout_ttl_secs` | 0.7, 60 | s | as the beacon chain | `gossipsub/parameters.py` | 30 |
| gossipsub `mcache_length`, `mcache_gossip` | 6, 3 | windows | as the beacon chain | `gossipsub/parameters.py` | 30 |
| `seen_ttl_secs` | `SECONDS_PER_SLOT * JUSTIFICATION_LOOKBACK_SLOTS * 2` = 24 | s | lifetime of a seen message ID | `gossipsub/parameters.py` | 30 |
| `MAX_CONCURRENT_REQUESTS` | 2 | requests | concurrent requests to one peer | `node/sync/config.py` | 30 |
| `MAX_CACHED_BLOCKS` | 1024 | blocks | pending-block cache | `node/sync/config.py` | 30 |
| `MAX_BACKFILL_DEPTH` | 512 | blocks | depth of parent-chain backfill | `node/sync/config.py` | 30 |
| `MAX_PENDING_ATTESTATIONS` | 1024 | attestations | votes buffered until their block is processed | `node/sync/config.py` | 30 |
| ENR `MAX_SIZE` | 300 | bytes | largest ENR | `networking/enr/enr.py` | 30 |
| `LIBP2P_ALPN_PROTOCOL` | `"libp2p"` | - | ALPN value in the QUIC handshake | `networking/config.py` | 30 |

Table D.13 - lean XMSS instance `PROD_CONFIG` (`leanSpec/src/lean_spec/spec/crypto/xmss/constants.py`; Poseidon over the
KoalaBear field, `P_BYTES` = 4). Devnet.

| Name | Value | Unit | Meaning | Source file | Chapter |
|---|---|---|---|---|---|
| `LOG_LIFETIME` | 32 | levels | tree height: 2^32 slots | `xmss/constants.py` | 26 |
| `DIMENSION` | 46 | chains | hash chains per signature | `xmss/constants.py` | 26 |
| `BASE` | 8 | - | chain length base | `xmss/constants.py` | 26 |
| `Z` | 8 | digits | digits of the encoding; `Q * BASE^Z == P - 1` | `xmss/constants.py` | 26 |
| `Q` | 127 | - | quotient fixing the digit decomposition | `xmss/constants.py` | 26 |
| `TARGET_SUM` | 200 | - | required sum of the codeword | `xmss/constants.py` | 26 |
| `MAX_TRIES` | 100000 | tries | encoding attempts | `xmss/constants.py` | 26 |
| `PARAMETER_LENGTH` | 5 | field elements | public parameter | `xmss/constants.py` | 26 |
| `RAND_LENGTH_FIELD_ELEMENTS` | 7 | field elements | encoding randomness | `xmss/constants.py` | 26 |
| `HASH_LENGTH_FIELD_ELEMENTS` | 8 | field elements | one digest | `xmss/constants.py` | 26 |
| `SIGNATURE_LENGTH_BYTES` | 2536 | bytes | derived: 32 × 8 × 4 + 7 × 4 + 46 × 8 × 4 + 3 × 4 = 1,024 + 28 + 1,472 + 12 | `xmss/constants.py` | 26, 30 |
| public key | 52 | bytes | derived: root 8 × 4 = 32, parameter 5 × 4 = 20 | `xmss/containers.py` | 26, 30 |
| `ByteList512KiB` | `LIMIT = 512 * 1024` | bytes | bound of an aggregate proof | `spec/ssz_types.py` | 27, 30 |
| `LOG_INVERSE_RATE` | 2 (1 in test mode) | - | proof parameter of the aggregation | `lstar/containers/aggregation.py` | 27 |

## D.8 Post-quantum drafts

These drafts are **not scheduled**. PQ Orbit (Section D.13) is what Izar will run. PQ-Gasper is now the reference for an
aggregation step that may follow it, and EIP-8453 (decoupled consensus) is a research line.

Table D.14 - constants of the `pq` branch (PQ-Gasper, EIP-8530) and of EIP-8453, which the same branch carries since
commit 241e84f (2026-11-29) in `specs/_features/eip8453/`. Read at `pq` 4aa9b2e (2026-12-15). Source paths start at
`cs-pq/specs/_features/`, presets at `cs-pq/presets/mainnet/`. Two rows marked Heze come from consensus-specs master and
say so. All are Specified drafts, not merged. The signature scheme is leanXMSS over Keccak with 20-byte hash values.
Section D.12 gives all of its parameters; it is not the leanSpec instance of Table D.13. It is under audit and may
change.

| Name | Value | Unit | Meaning | Branch and source file | Chapter |
|---|---|---|---|---|---|
| `XMSS_SIGNATURE_SIZE` | `Uint64(2264)` | bytes | leanXMSS signature: leaf index, randomizer, 80 chain values, authentication path of 32 nodes (Table D.21) | `pq`, `pq/beacon-chain.md` | 26, 28 |
| `XMSSPubkey` | `Bytes40` | bytes | public parameter (20 bytes) followed by the Merkle root (20 bytes), in the order of `ethereum/lean-xmss`; the comment in the `pq` file still names the two parts in the older, reverse order | `pq`, `pq/beacon-chain.md` | 26, 28 |
| signed message | `Bytes40` | bytes | `compute_signing_root` appends 8 zero bytes to the 32-byte signing root, because leanXMSS signs exactly 40 bytes | `pq`, `pq/beacon-chain.md` | 26, 28 |
| `VRF_TREE_DEPTH` | `Uint64(32)` | levels | depth of the tree whose leaf for a slot commits to the validator's secret for that slot. The RANDAO reveal is a `VRFProof`: the secret followed by the leaf's branch, `VRF_TREE_DEPTH + 1` = 33 values of 40 bytes, 1,320 bytes in all | `pq`, `pq/beacon-chain.md` | 31 |
| `VRFRoot` | `Bytes40` | bytes | root of that tree, stored in the validator record; the tree hashes with SHAKE256, read to 40 bytes | `pq`, `pq/beacon-chain.md` | 31 |
| `VRF_LEAF_DOMAIN`, `XMSS_DEPOSIT_PREFIX` | `b"VRF_LEAF"`, `Bytes8()` | bytes | domain of a leaf of that tree; 8 zero bytes that turn a 40-byte key into the 48-byte `pubkey` field of a deposit | `pq`, `pq/beacon-chain.md` | 31, 41 |
| `VALIDATOR_PREREGISTRATION_REQUEST_TYPE`, `BUILDER_PREREGISTRATION_REQUEST_TYPE`, `VOLUNTARY_EXIT_REQUEST_TYPE` | `0x07`, `0x08`, `0x09` | request type | execution-layer requests of the PQ-Gasper draft; Izar has none of the three (Section D.13) | `pq`, `pq/beacon-chain.md` | 28, 41 |
| `MAX_VALIDATOR_PREREGISTRATION_REQUESTS_PER_PAYLOAD`, `MAX_BUILDER_PREREGISTRATION_REQUESTS_PER_PAYLOAD`, `MAX_VOLUNTARY_EXIT_REQUESTS_PER_PAYLOAD` | 64, 4, 16 | requests | per execution payload; not in Izar | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 41 |
| `PREREGISTRATIONS_LIMIT` | `Uint64(2**19)` = 524,288 | entries | preregistrations kept in the state | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 41 |
| `PREREGISTRATION_EXPIRY_EPOCHS` | `Epoch(2**13)` = 8,192 | epochs | lifetime of a preregistration; derived: 8,192 × 384 s, about 36 days; replaces `PREREGISTRATION_EXPIRY_SLOTS` = `Slot(2**18)` of b73c695 (2026-11-26) | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 41 |
| `VALIDATOR_PQ_REGISTRATION_REQUEST_TYPE`, `BUILDER_PQ_REGISTRATION_REQUEST_TYPE` | `0x05`, `0x06` | request type | PQ key registration requests of EIP-8483, which consensus-specs master holds in Heze (a request costs no fee, only gas); not the `pq` branch | Heze, `consensus-specs/specs/heze/beacon-chain.md` | 41 |
| `MAX_VALIDATOR_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD`, `MAX_BUILDER_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` | `Uint64(2**10)` = 1,024, `Uint64(2**10)` = 1,024 | requests | per execution payload | Heze, same, `presets/mainnet/heze.yaml` | 41 |
| `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` | `Epoch(2**14)` = 16,384 | epochs | withdrawability delay of a validator without a PQ registration | `pq`, `pq/beacon-chain.md` | 41 |
| `AGGREGATORS_PER_COMMITTEE` | `Uint64(2**2)` = 4 | validators | sampled aggregators per committee | `pq`, `pq/beacon-chain.md` | 27, 28 |
| `MIN_ATTESTATION_INCLUSION_DELAY_PQ` | `Slot(2**1)` = 2 | slots | earliest inclusion of an attestation; the timely head flag requires a delay of exactly 2 | `pq`, `pq/beacon-chain.md`, `pq.yaml` (commit ec4e216, 2026-11-18) | 28, 31 |
| `X_MAX_COMMITTEE_COUNT_PER_SLOT` | `Uint64(2**4)` = 16 | committees | temporary, testing-only cap on committees per slot, so that a small devnet gets fewer, larger committees; may not exceed `MAX_COMMITTEES_PER_SLOT_PQ` | `pq`, `pq/beacon-chain.md`, `configs/mainnet.yaml` (commit af898d0, 2026-11-20) | 28 |
| `X_COMMITTEE_COUNTS` | `tuple[Uint64, ...](())`; `[]` in `configs/mainnet.yaml` | committees | experimental rotation of committee counts, each entry held for eight epochs; the empty list keeps the cap rule; "supported only on a fresh PQ-from-genesis devnet"; example `[16, 8, 4, 2, 1]` for 65,536 validators (commit 66f143e, 2026-12-01) | `pq`, `pq/beacon-chain.md`, `configs/mainnet.yaml` | 28 |
| `MAX_COMMITTEES_PER_SLOT_PQ` | `Uint64(2**4)` = 16 | committees | committees per slot | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 28, 31 |
| `PTC_SIZE_PQ` | `Uint64(2**5)` = 32 | validators | payload timeliness committee of the PQ fork, against 512 in Gloas (Table D.7); 128 until commit b530f07 (2026-12-07); a payload counts as timely or available with more than half of the block's committee (`len(...) // 2`, `pq/fork-choice.md`) | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 16, 28 |
| `ATTESTATION_SUBNET_COUNT_PQ` | `Uint64(2**4)` = 16 | subnets | attestation subnets | `pq`, `pq/p2p-interface.md` | 28, 31 |
| `SUBNETS_PER_NODE_PQ` | `Uint64(1)` | subnets | subnets a node subscribes to, against 2 before the fork (commit 780d3d1, 2026-12-07) | `pq`, `pq/p2p-interface.md`, `configs/mainnet.yaml` | 28 |
| `MAX_ATTESTATIONS_PQ` | `Uint64(2**4)` = 16 | attestations | per block | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 27, 28 |
| `MAX_STARK_PROOF_SIZE` | `Uint64(2**20)` = 1,048,576 | bytes | placeholder for a STARK proof; fits at most `MAX_STARK_PROOF_SIZE // XMSS_SIGNATURE_SIZE` = 463 reference signatures (our arithmetic) | `pq`, `pq/beacon-chain.md`, `pq.yaml` | 27, 28 |
| `PQ_FORK_VERSION`, `PQ_FORK_EPOCH` | `0xe0000000`; `18446744073709551615` **TBD** | - | fork identity; no epoch yet | `pq`, `configs/mainnet.yaml` | 28, 31 |
| `ATTESTATION_COMMITTEES_PER_ROUND` | `Uint64(2**11)` = 2,048 | committees | committees per round; must be a multiple of `SLOTS_PER_ROUND`; derived: 256 per slot | EIP-8453, `eip8453/beacon-chain.md`, `eip8453.yaml` | 31 |
| `MAX_VALIDATORS_PER_AGGREGATE` | `Uint64(2**17)` = 131,072 | validators | one aggregate | EIP-8453, same | 31 |
| `HEAD_VOTE_COMMITTEE_SIZE` | `Uint64(2**9)` = 512 | tickets | head-vote committee; "The committee size is an expectation, not a bound"; a power of two | EIP-8453, same | 31 |
| `HEAD_VOTE_SEATS_PER_DYNASTY` | `Uint64(1)` | seats | seats per dynasty; `AC_SNAPSHOT_CYCLE_LENGTH` = `HEAD_VOTE_COMMITTEE_SIZE // HEAD_VOTE_SEATS_PER_DYNASTY` | EIP-8453, same | 31 |
| `HEAD_VOTE_FAST_LOCK_THRESHOLD`, `HEAD_VOTE_UNLOCK_THRESHOLD`, `HEAD_VOTE_PAYMENT_TARGET` | 327, 277, `Uint64(2**8)` = 256 | tickets | fast lock, unlock of an older lock, builder payment target (half the expected committee) | EIP-8453, same | 31 |
| `MAX_HEAD_VOTES` | `Uint64(2**3)` = 8 | head votes | per block | EIP-8453, same | 31 |
| `HEAD_VOTE_WEIGHT`, `FG_ATTESTER_WEIGHT`, `FG_PROPOSER_WEIGHT` | 4, 24, 3 | weight | reward weights; they replace `PROGRESS_WEIGHT` and `FINALITY_WEIGHT` (40 and 14 in `pq-dc`) | EIP-8453, `eip8453/beacon-chain.md` | 31 |
| `DOMAIN_HEAD_VOTE`, `DOMAIN_HEAD_VOTE_COMMITTEE`, `DOMAIN_FINALITY_ATTESTER` | `0x12000000`, `0x13000000`, `0x14000000` | domain | signature domains | EIP-8453, `eip8453/beacon-chain.md` | 31 |
| `ROUND_REWARD_FACTOR` | `Uint64(2**4)` = 16 | - | reward factor per round | EIP-8453, `eip8453/beacon-chain.md`, `eip8453.yaml` | 31 |
| `EJECTION_INACTIVITY_SCORE` | `Uint64(2**16)` = 65,536 | score | inactivity score for ejection | EIP-8453, same | 31 |
| `EIP8453_FORK_VERSION`, `EIP8453_FORK_EPOCH` | `0xe1000000`; `18446744073709551615` **TBD** | - | fork identity of the feature | EIP-8453, `configs/mainnet.yaml` | 31 |

**History, removed constants.** At `ee867e9` and `pq-dc` `bde2349` (both 2026-11-17), and until 4 December 2026, the
specification fixed which leaf signs each message. It reserved `XMSS_RESERVED_LEAVES` = 2^15, `XMSS_ATTESTATION_LEAVES`
= 2^29, `XMSS_BUILDER_BID_LEAVES` = 2^30 and `XMSS_LEAVES_PER_SLOT` = 8 leaves, with duty offsets
`LEAF_OFFSET_BEACON_PROPOSER` 0 to `LEAF_OFFSET_EXECUTION_PAYLOAD_ENVELOPE` 4 (and `LEAF_OFFSET_HEAD_VOTE` 5 in
`pq-dc`). Commit 9e6a7e4 (2026-12-04) stopped checking the leaf, 0e087ac (2026-12-04) moved the layout to the validator
guide, and 60f3e77 (2026-12-05) replaced it there by a leaf counter. Since then the state transition does not check the
leaf index. The validator guide gives `XMSSLeafCounter` and `get_next_xmss_leaf_index` only as "a minimal example of
leaf management" (`pq/validator.md`).

**History, removed size bounds.** Until 8 December 2026 the `pq` branch set a largest message size per type:
`MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ`, `MAX_ATTESTER_SLASHING_SIZE_PQ`, `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ`
and `MAX_ATTESTER_SLASHING_SIZE_EIP8453`. Commit 2465d6c (consensus-specs pull request #5642) removed them all; the
limits are now in the list types (Table D.6). The largest `SignedAggregateAndProof` still follows from the types:
1,048,576 bytes of proof, 2,264 of signature and 4,251 of other fields, together 1,055,091 bytes (our arithmetic).

**History, the `pq-dc` branch.** The branch `pq-dc` keeps its version of 17 November 2026 (`bde2349`, unchanged since);
the `pq` branch now carries its successor, EIP-8453. That older version has a head-vote committee of `Uint64(2**10)` =
1,024, `SLOW_LOCK_WINDOW` 4, `PENDING_FINALITY_WINDOW` 4, the flag weights 40 and 14, `LEAF_OFFSET_HEAD_VOTE` 5 and
2,404-byte signatures. The rows that this table listed for `pq-dc` before 8 December (`SLOTS_PER_ROUND`,
`ATTESTATION_COMMITTEES_PER_ROUND`, `MAX_VALIDATORS_PER_AGGREGATE`, `MAX_HEAD_VOTES`, `ROUND_REWARD_FACTOR`,
`EJECTION_INACTIVITY_SCORE`) have the same values in EIP-8453.

Values that depend on these constants are derived in Chapters 28 and 31 and are not specification values. With
2,264-byte signatures they are, by our arithmetic:

```text
PQ-Gasper vote       = 144 + 2,264                  =      2,408 B
votes of one slot    = 24,600 x 2,408               = 59,236,800 B ≈ 59.2 MB on the network
votes of one subnet  = 59,236,800 / 16              =  3,702,300 B ≈  3.7 MB per slot
head vote (EIP-8453) = 8 + 41 + 2,264 + 1,320       =      3,633 B
finality vote        = 105 + 2,264                  =      2,369 B
```

## D.9 The book's reference values

These are the values the chapters use for arithmetic. They are not specification constants. Sources: `book/STYLE.md`
section 7 and `book/01-the-map.md`.

Table D.15 - reference values.

| Name | Value | Unit | Meaning | Source | Chapter |
|---|---|---|---|---|---|
| Reference network | about 10,000 | nodes | round number for propagation arithmetic | `STYLE.md` section 7 | 1, 19 |
| Peers per node | about 100 | peers | peers each node keeps | `STYLE.md` section 7 | 1, 19 |
| Gossip mesh degree | 8 | peers | `D` | `STYLE.md` section 7 | 19 |
| One-way latency | 50-100 (typical), up to 150-200 (between continents) | ms | between peers | `STYLE.md` section 7 | 5, 19 |
| Active validators | 786,795 on 2026-11-18 (about 790,000) | validators | mainnet, beacon API | `STYLE.md` section 7; `01-the-map.md` | 1, 21 |
| Active validators, latest count | 679,424 on 2026-12-23 | validators | mainnet, beacon API, epoch 497,948; 21,232 votes per slot; the worked examples keep the count of 2026-11-18 | `14-gasper-1-lmd-ghost.md` | 14, 21 |
| Design assumption | 1,000,000 | validators | many design documents assume it; it is not today's count | `STYLE.md` section 7 | 21, 28, 31 |
| Attestations per slot | about 24,600 | attestations | 786,795 / 32 = 24,587 | `01-the-map.md` | 1, 21 |
| Attestation size | 240 | bytes | one `SingleAttestation` | `01-the-map.md` | 1, 21 |
| Votes per slot, unaggregated | about 5.9 | MB | 24,600 × 240 bytes | `01-the-map.md` | 1 |
| Consensus-layer nodes | 8,115 on 2026-11-17 | nodes | ProbeLab crawler | `STYLE.md` section 7; `01-the-map.md` | 1, 21 |
| Execution-layer nodes | 9,546 on 2026-11-17 | nodes | ProbeLab crawler; "about 9,000 nodes" | `STYLE.md` section 7; `01-the-map.md` | 1 |
| Home node | Lisbon, 100 Mbit/s down, 20 Mbit/s up, behind a NAT router | - | the reference validator on a consumer line | `STYLE.md` section 7; `01-the-map.md` | 1, 19 |
| Data-centre node | Frankfurt, public address, 1 Gbit/s | - | counterpart of the home node | `STYLE.md` section 7 | 1 |
| Home node peers | about 50 execution-layer and 100 consensus-layer | peers | different peer sets | `01-the-map.md` | 1 |
| Block size, measured | about 79-80 | KiB | mean Snappy-compressed execution block (RLP), 1,000 blocks at a 60M gas limit, October 2026; not a `SignedBeaconBlock` | `sources/_work/editor_notes.md` item 1 | 1, 14 |
| Block size, remark | about 150 | KiB | unmeasured remark in consensus-specs PR #5181 ("~average ~150 KiB/slot post-Deneb") | `sources/_work/editor_notes.md` item 1 | 19 |
| Copies uploaded per message | 4 (low end); 7-8 (corrected model, one measurement); about 3 for blocks after `IDONTWANT` | copies | Table 19.3 | `sources/_work/editor_notes.md` item 2 | 19 |
| Fork digest, Fulu | `cc2c5cdb` (BPO1 `cb0d1acc`, BPO2 `8c9f62fe`) | 4 bytes | mainnet topic prefix | `sources/_work/editor_notes.md` item 8 | 19 |

## D.10 The Waggle bindings

The Waggle specification was merged into `network-specs` on 11 December 2026 as `broadcast/waggle.md` (status
"experimental"). It sets no fanout, interval or timeout. Its limit is on a topic ID: at most 1,024 bytes. It also gives
two stream error codes, `UNSUBSCRIBE` `0x8ef53bcf` and `NOT_INTERESTED` `0x8ef53bd0`. The older libp2p/specs PR #732 is
still open (Chapter 34). The numbers live in the bindings: three open pull requests to the EIPs repository. Read at
ethereum/EIPs PR #12671, commit `cb6bac6`, PR #11905, commit `f7f0cfb`, and, for WOOF, PR #12792, commit `2d8a596`
(2026-12-11). Until early December WOOF was a draft outside the EIPs repository (notes.ethereum.org/@kamilsa/rk_I4TMJme,
fetched 2026-12-02); since then it is EIP-8529.

Table D.16 - EIP-8411 over Waggle (PR #12671; open draft pull request, Proposed). The dissemination values are
"Recommended value[s]", "not part of consensus"; nodes "SHOULD NOT use a lower `PUSH_PEERS`, nor a different
`MAX_REQUESTS_PER_PEER`".

| Name | Value | Unit | Meaning | Chapter |
|---|---|---|---|---|
| `TOTAL_EXECUTION_PAYLOAD_CHUNKS` | `64` | chunks | chunks per payload envelope (unchanged from the base text) | 16, 34 |
| `CHUNK_INCLUSION_PROOF_DEPTH` | `6` | hashes | Merkle proof per chunk | 16, 34 |
| `MAX_PAYLOAD_CHUNK_SIZE` | `MAX_PAYLOAD_SIZE // TOTAL_EXECUTION_PAYLOAD_CHUNKS` = 163,840 | bytes | largest chunk | 16, 34 |
| `ChunkIndex` | `uint8` | type | `uint64` in the base text | 34 |
| `PUSH_PEERS` | `2` | peers | "Number of peers each valid chunk is pushed to" | 34 |
| `PUSH_PHASE` | `250` | ms | "Time after the first chunk of a payload arrives during which a node pushes its chunks"; does not apply to the builder | 34 |
| `ANNOUNCE_INTERVAL` | `50` | ms | "Time for which announcements of a payload can be held back to coalesce them" | 34 |
| `MAX_REQUESTS_PER_PEER` | `1` | chunks | "Maximum number of chunks requested from a peer at a time, beyond which the peer need not serve requests" | 34 |
| `REQUEST_DELAY` | `100` | ms | "Time after a node starts tracking a payload before it requests missing chunks" | 34 |
| `REQUEST_TIMEOUT` | `500` | ms | "Time after which a requested chunk can be requested again, not counting the time to send it" | 34 |
| `REQUEST_TIMEOUT_PER_BYTE` | `16` | µs per byte | "Time added to `REQUEST_TIMEOUT` for every byte of the chunk"; derived: an assumed 0.5 Mbit/s | 34 |
| `MAX_UNANSWERED_REQUESTS` | `1` | requests | "Number of requests a peer can leave unanswered before it is not sent requests anymore" | 34 |
| Waggle message limit | `max_compressed_len(max_chunk_length) + 1024` = 192,432 | bytes | derived: `max_chunk_length` = 197 + 163,840 = 164,037; `max_compressed_len(n)` = 32 + n + n // 6 = 191,408; "Nodes MUST set the maximum message size of Waggle for the topic to this limit" | 34 |
| Tracking window | until `MAXIMUM_GOSSIP_CLOCK_DISPARITY` (500 ms) after the end of the slot after the block's slot | - | derived: t = 24.5 s from the start of slot N | 34 |

Table D.17 - EIP-8334 over Waggle (PR #11905; Draft EIP in an open pull request, Specified). The configuration
parameters are "RECOMMENDED. Nodes MAY use other values".

| Name | Value | Unit | Meaning | Chapter |
|---|---|---|---|---|
| `MAX_ATTESTATIONS_PER_BUNDLE` | 50 | attestations | "Maximum number of attestations in a single `AttestationBundle`" | 34 |
| `ATTESTATION_BUNDLE_TICK_INTERVAL` | 20 | ms | "Interval at which a node pushes new attestations" | 34 |
| `ATTESTATION_PUSH_FACTOR` | 8 | peers | "Number of peers that get each new attestation" | 34, 36 |
| `ATTESTATION_METADATA_ADVERTISE_FACTOR` | 2 | peers | "Number of random peers that get metadata in each advertise interval" | 34 |
| `ATTESTATION_METADATA_ADVERTISE_INTERVAL` | 100 | ms | "Interval between metadata advertisements" | 34 |

The EIP sets no request timeout, retry or retention rule. Prysm's prototype uses its own (500 ms request timeout, at
most 2 open requests per vote); they are implementation values, not specification values (Chapter 34, Section 34.5.4).

Table D.18 - WOOF, EIP-8529 "Fast leanVM Proof Broadcast (WOOF)" (Draft, created 2026-11-23, requires EIP-8450;
ethereum/EIPs PR #12792 at `2d8a596`, 2026-12-11;
Proposed). The open pull request to `network-specs`, #343 (22 December), has the same chunk constants and dissemination
values, but gives no sizes in bytes. The dissemination values
are not part of consensus, and nodes SHOULD NOT use a lower `PUSH_PEERS` or `ANNOUNCE_PEERS`, nor a different
`MAX_REQUESTS_PER_PEER`.

| Name | Value | Unit | Meaning | Chapter |
|---|---|---|---|---|
| `TOTAL_PROOF_CHUNKS` | `64` | chunks | chunks per proof; the same count as EIP-8411 | 34 |
| `PROOF_CHUNK_INCLUSION_PROOF_DEPTH` | `6` | hashes | Merkle proof per chunk | 34 |
| `MAX_PROOF_CHUNK_SIZE` | `MAX_STARK_PROOF_SIZE // TOTAL_PROOF_CHUNKS` = 16,384 | bytes | largest chunk | 34 |
| `MAX_SIGNED_AGGREGATE_HEADER_SIZE` | `6683` | bytes | largest `SignedAggregateHeader`; the EIP derives it from the bound of 1,055,231 bytes: 1,055,231 − (1,048,576 + 4) + 32. With a 2,264-byte signature the same formula gives 6,543 (our arithmetic); the EIP has not followed | 34 |
| `ChunkIndex` | `uint8` | type | as in EIP-8411 over Waggle | 34 |
| `PUSH_PEERS` | `2` | peers | "Number of peers each valid chunk is pushed to"; the peers need not have announced the aggregate | 34 |
| `PUSH_PHASE` | `0` | ms | "Time after the first chunk of an aggregate arrives during which a node pushes its chunks"; does not apply to the aggregator; 250 ms until commit 1056c93 (2026-12-03) | 34 |
| `ANNOUNCE_INTERVAL` | `50` | ms | "Time between rounds of announcements of an aggregate, so that one announcement covers several chunks" | 34 |
| `ANNOUNCE_PEERS` | `6` | peers | "Maximum number of peers a node announces an aggregate to in each round of announcements" (new in 2d8a596) | 34 |
| `MAX_REQUESTS_PER_PEER` | `1` | chunks | "Maximum number of chunks of an aggregate requested from a peer at a time, beyond which the peer need not serve requests" | 34 |
| `REQUEST_DELAY` | `0` | ms | "Time after a node starts tracking an aggregate before it requests missing chunks"; 100 ms until commit 1ba46bf (2026-12-03) | 34 |
| `REQUEST_TIMEOUT` | `500` | ms | "Time after which a requested chunk can be requested again, not counting the time to send it" | 34 |
| `REQUEST_TIMEOUT_PER_BYTE` | `16` | µs per byte | "Time added to `REQUEST_TIMEOUT` for every byte of the chunk"; 564.5 ms in all for a 4,032-byte chunk | 34 |
| Waggle message limit | `max_compressed_len(max_piece_length) + 1024` = 28,211 | bytes | derived: `max_piece_length` = 8 + (4 + 6,683) + (197 + 16,384) = 23,276 (the EIP's figure); `max_compressed_len` = 32 + 23,276 + 3,879 = 27,187; "Nodes MUST set the maximum message size of Waggle for the topic to this limit". With a 6,543-byte header bound: 23,136 and 28,048 (our arithmetic) | 34 |
| Tracking window | until `MAXIMUM_GOSSIP_CLOCK_DISPARITY` (500 ms) after the end of slot `slot + MIN_ATTESTATION_INCLUSION_DELAY_PQ` | - | derived: t = 36.5 s from the start of the aggregate's slot, with 12-second slots and a delay of 2 | 34 |

WOOF has no `MAX_UNANSWERED_REQUESTS`, and it counts `MAX_REQUESTS_PER_PEER` per peer and aggregate. With `PUSH_PHASE`
and `REQUEST_DELAY` at 0, only the aggregator pushes, and the EIP calls the protocol "essentially a segmented
announce-and-pull protocol" (since 3 December 2026). The EIP still lists `XMSS_SIGNATURE_SIZE` as 2404, describes a
2,843-byte header for a committee of 2,048, and signs at the slot leaf `compute_xmss_leaf_index(slot,
LEAF_OFFSET_AGGREGATE_AND_PROOF)`, which the `pq` branch removed on 4-5 December (Section D.8). With 2,264-byte
signatures the same header is 2,703 bytes (our arithmetic: 2,843 − 140). The `leansim` simulator ran WOOF with a request
timeout of 550 ms (the 500 ms plus 16 µs × 3,125 bytes), 64 pieces of 3,125 bytes and a 2,400-byte signature; those are
simulation values (Chapter 34, Section 34.6.7).

## D.11 SEACAST

SEACAST is Proposed: it is specified only in its author's repository `cskiraly/seacast-spec`. The values below are from
**release v0.13.0** (2026-12-27) of `seacast-lite.md`, §1, §2 and §8.3. That document is frozen at this release. The
research implementation behind the measurements of Chapter 35 differs from the text in
places (Chapter 35, Section 35.12.3).

Table D.19 - SEACAST Lite constants (`seacast-lite.md` v0.13.0).

| Name | Value | Unit | Meaning | Chapter |
|---|---|---|---|---|
| `UNIT` | 16 KiB | bytes | target segment size, uncompressed | 35 |
| `MAX_CHUNKS` | 256 | chunks | codec limit on data and parity chunks; above 2 MiB of SSZ at the default `UNIT` the group is plain | 35 |
| `MAX_PLAIN_CHUNKS` | 8,192 | chunks | every group fits one HAVE bitmap | 35 |
| `MAX_SEGMENT_SIZE` | 32 KiB | bytes | above snappy's worst case at the default `UNIT` | 35 |
| `MAX_HAVE_BYTES` | 1,024 | bytes | 8,192 indices per bitmap | 35 |
| Code | systematic Reed-Solomon over GF(2⁸), polynomial `0x11d`, rate 1/2 (N = 2K) | - | compress the whole body first, then code | 35 |
| `R`, `R_FAST` | 2, 6 | peers | push budget; `R_FAST` from a configured uplink of `FAST_UPLINK` | 35 |
| `FAST_UPLINK` | 500 | Mbit/s | where a node pushes `R_FAST` | 35 |
| `STRIPE_UPLINK` | 1 | Gbit/s | configured uplink from which a source stripes | 35 |
| `GUARD_GRACE` | 200 | ms | before an honest peer can be demoted for sending no HAVE | 35 |
| `SOURCE_OFFERS` | `ACK` | - | the source announces a chunk to its other mesh peers at the chunk's acknowledgement | 35 |
| `IWANT_WINDOW` | 200 | ms | one ask in flight per chunk, then move on | 35 |
| `RETRY_SLACK` | 5 | ms | the retry looks just after the ask's window closed | 35 |
| `PROMISE` | 400 | ms | after this an unanswered peer is parked | 35 |
| `PARK_TTL` | 30 | s | a park is per peer and group | 35 |
| `FAN_IN` | 2 | - | projection: one other pusher assumed as fast as us | 35 |
| `RTT_REF`, `TARGET` | 112, 20 | ms | the window: `W = ceil(uplink_bytes_per_s × (RTT_REF + TARGET) / CHUNK_BYTES)` | 35 |
| `CHUNK_BYTES` | about 12 KB | bytes | the encoded chunk at 1 MiB and the default `UNIT` | 35 |
| `WINDOW_TIMEOUT` | 500 | ms | a lost acknowledgement frees its window slot | 35 |
| Pace tick | heartbeat / 16 = 43.75 | ms | one announcement per tick | 35 |
| `MAX_IHAVE_MESSAGES`, `MAX_IHAVE_LENGTH` | 4,096 frames, 5,000 IDs | per peer and heartbeat | reference limits (stock gossipsub: 10 frames) | 35 |
| `D_LAZY`, `GOSSIP_FACTOR` | 6, 0.25 | - | stock gossipsub | 35 |
| `HAVE_TTL` | 3 | heartbeats | after a peer's last HAVE for the group | 35 |
| `PUSH_TTL` | 6 | heartbeats | after the last push | 35 |
| Heartbeat, mesh, cache | 700 ms; D = 8, Dlo = 6, Dhi = 12; 6 / 3 heartbeats | - | Prysm's gossipsub settings | 35 |
| `GROUP_TTL`, `LIVE_WINDOW`, `TOMBSTONE_TTL` | not fixed | - | bounded in the text, no value given | 35 |

In `seacast.md` the ask window follows the uplink, `IWANT_WINDOW` = 200 ms × max(1, 50 Mbit/s / uplink) (1 s at 10
Mbit/s), and the window counts bytes over all object types (Chapter 35, Section 35.9.3). It also has parameters per
object type that SEACAST Lite lacks. `SOURCE_OFFERS_TO` is `LINKS` for columns (a source offers each chunk to every
link) and `POOL` for the payload and rows (only to its push relation). `REPAIR_BUDGET` is 0 for the payload (rebuilt
chunks are offered, not pushed) and has no limit for columns. `START_DELAY` is 1 s for rows and 0 for the others. A
source waits at most `WINDOW_TIMEOUT` = 500 ms for an acknowledgement (Section 35.9.5). The message bounds of
`seacast-bindings.md` are in Appendix C, Table C.24.

## D.12 The signature schemes: leanXMSS and leanSPHINCS

Both schemes are Specified and under audit; their repositories warn that they "may change for security reasons". The
normative text is `formal/Scheme/Spec.lean` in each repository. leanXMSS is read at `ethereum/lean-xmss` d0c79c5 and
leanSPHINCS at `ethereum/lean-sphincs` c0a5af0 (both 2026-12-22). A commit of 23 December to `lean-xmss` (85ea0cc)
extends the quantum security proofs and leaves the scheme as it is. The leanXMSS design is frozen except for audit
findings; the first of three audits starts on 23 December and the last on 4 January 2027. Chapter 26 explains every
value: Section 26.8.4 for leanXMSS, Section 26.11.2 for leanSPHINCS, Section 26.9 for the choice of 160 bits. `P` is the
public parameter, `S` the secret seed, `R` the randomizer, `m` the message, and `||` joins byte strings.

Table D.20 - values that both schemes share.

| Name | Value | Unit | Meaning | Source | Chapter |
|---|---|---|---|---|---|
| `N` | 20 | bytes | every hash value, secret, tree node and randomizer: 160 bits | `formal/Scheme/Spec.lean` | 26 |
| Hash | `Th(P, A, x)` = first 20 bytes of Keccak-256(`P` \|\| `A` \|\| `x`) | - | Ethereum's Keccak-256, with padding byte `0x01` | same | 26, 45 |
| Address `A` | 22 | bytes | the compressed address `ADRSc` of FIPS 205: layer (1), tree (8), type (1), key pair (4), word 2 (4), word 3 (4), all big-endian | same | 26 |
| Address types 0 to 6 | `CHAIN`, `WOTS_PK`, `TREE`, `FORS_TREE`, `FORS_ROOTS`, `WOTS_PRF`, `FORS_PRF` | - | the types of FIPS 205; leanXMSS uses 0, 1, 2 and 5 | same | 26 |
| Address types 7 to 9 | `ENCODING`, `SURROGATE`, `KEYS` | - | new types; leanXMSS uses 8 and 9 | same | 26 |
| Secrets | SHAKE256(`P` \|\| `A` \|\| `S`), cut into pieces of 20 bytes | - | one call gives all chain starts of one one-time key | same | 26 |
| Public key | 40 | bytes | `P` (20) \|\| root (20) | same | 26, 28, 39 |
| Secret seed `S` | 32 | bytes | everything secret is derived from it; one key per seed | same | 26 |
| `MSG_LEN` | 40 | bytes | the only accepted message length | same | 26 |
| `FRAME` | `0x00` \|\| `0x12` \|\| context of 18 bytes | 20 bytes | names the parameter set inside every message digest; the context is `leanSPHINCS:160-v1`, or `leanXMSS:160-v1` and three zero bytes | same | 26 |
| `ATTEMPTS` | 2^32 | tries | every search of the signer stops after this many | same | 26 |
| Permutations for an input of L bytes | ⌊L / 136⌋ + 1 | permutations | how the tables below count the cost of a hash | our arithmetic | 26, 45 |

Table D.21 - leanXMSS, for validators. Stateful: a leaf must never sign two messages.

| Name | Value | Unit | Meaning | Source | Chapter |
|---|---|---|---|---|---|
| `V` | 80 | chains | hash chains of one one-time key | `lean-xmss/formal/Scheme/Spec.lean` | 26 |
| `W` | 4 | positions | positions 0 to 3 in a chain, so a digit has 2 bits | same | 26 |
| `T` | 160 | - | required sum of the 80 digits; it replaces the checksum chains | same | 26 |
| `H` | 32 | levels | height of the one Merkle tree: 2^32 leaves, one signature each | same | 26 |
| `b` | 0 to 32 | - | chosen at key generation: the key has the leaves 0 to 2^b - 1 | same | 26, 28 |
| `CACHED` | 10 | levels | the signer rebuilds the lowest 10 levels for each signature and stores the levels above; 167,772,140 bytes for b = 32 | same | 26 |
| Signature | 2,264 | bytes | leaf index 4 \|\| `R` 20 \|\| chain values 80 × 20 = 1,600 \|\| path 32 × 20 = 640; offsets 0, 4, 24 and 1,624 | same | 26, 28 |
| Message digest | Keccak-256(`R` \|\| `P` \|\| root \|\| `FRAME` \|\| `m` \|\| leaf index) | 124 bytes of input | its first 20 bytes are the 80 digits | same | 26 |
| Verification | 126 | permutations | digest 1, chain steps 3 × 80 - 160 = 80, leaf 13, path 32; 114 Keccak-256 calls | `lean-xmss/formal/Statements/Costs.lean` | 26, 27 |
| Key generation, b = 32 | 266 × 2^32 ≈ 2^40.06 | permutations | 1,142,461,300,736: 265 per one-time key and 1 per tree node | same | 26, 28 |
| Key generation, b < 32 | 266 × 2^b + 2 × (32 - b) | permutations | b = 20: 278,921,240 | same | 26, 28 |
| Randomizer search | about 84,352 | tries | average number until the digits sum to `T` (probability 2^-16.36) | our arithmetic | 26 |
| Signing | about 356,900 on average; at most 9,627,535 | permutations | 272,556 outside the search, mostly to rebuild the lower levels; the ceiling fails with probability (q + 1) / 2^160 | same; the average is our arithmetic | 26 |
| Security, one user | 159 | bits | strong unforgeability in the random permutation model, proved in Lean 4; 158 bits for up to 2^40 users | `lean-xmss/README.md`, `formal/README.md` | 26 |
| EVM verifier | 780; about 19,800; 2,596 | bytes of code; gas; bytes of calldata | reference verifier in Geas, warm call | `lean-xmss/README.md` | 26, 39 |

Table D.22 - leanSPHINCS, for accounts. Stateless: the signer keeps no counter, but each key has a limit.

| Name | Value | Unit | Meaning | Source | Chapter |
|---|---|---|---|---|---|
| `K`, `A` | 17, 10 | trees, levels | FORS: 17 trees with 2^10 secrets each; one signature opens one secret per tree | `lean-sphincs/formal/Scheme/Spec.lean` | 26 |
| `LAYERS` | 5, 5, 20 | levels | heights of the three layers of the hypertree, the bottom layer first; 30 in all | same | 26 |
| `V`, `W`, `T` | 40, 16, 375 | chains, positions, - | WOTS+C one-time keys: 40 digits of 4 bits that sum to 375 | same | 26 |
| Standard profile | b = 10; 130,687 | -; signing requests | the first 2^10 leaves of the top tree exist; limit per key | same | 26, 39 |
| Automated profile | b = 20; 33,981,680 | -; signing requests | all 2^20 leaves of the top tree exist; limit per key | same | 26, 39 |
| Signature | 6,772 | bytes | `R` 20 \|\| FORS 17 × 11 × 20 = 3,740 \|\| two lower layers 2 × (4 + 800 + 100) = 1,808 \|\| top layer 4 + 800 + 400 = 1,204; the 4 bytes are the WOTS+C counter | same | 26, 39 |
| Offsets in the signature | 0; 20; 3,760; 4,664; 5,568 | bytes | `R`; FORS; bottom, middle and top layer | our arithmetic | 26 |
| Message digest | Keccak-256(`R` \|\| `P` \|\| root \|\| `FRAME` \|\| `m`) | 120 bytes of input | bytes 0 to 21 give the 17 FORS indices, bytes 22 to 26 the 30-bit index of the FORS key | same | 26 |
| Verification | 920 | permutations | digest 1, FORS 190, three WOTS+C keys 3 × 233 = 699, paths 30; 900 Keccak-256 calls | `lean-sphincs/formal/Statements/Costs.lean` | 26, 27 |
| Key generation | 628,748; 643,825,664 | permutations | standard; automated | same | 26 |
| Signing | about 84,883 and 83,860 on average; at most 355,857 and 365,904 | permutations | standard; automated | same; the averages are our arithmetic | 26 |
| Signer's cache | 41,140; 41,943,020 | bytes | kept nodes of the top tree (2^(b+1) - 1 of 20 bytes), and 10 surrogates in the standard profile: about 40 KiB; about 40 MiB | our arithmetic | 26 |
| Security, one user | 159 | bits | strong unforgeability in the random permutation model, for both profiles up to the limit | `lean-sphincs/README.md`, `formal/README.md` | 26 |
| EVM verifier | about 80,800; 7,108 | gas; bytes of calldata | reference verifier in Geas, warm call | `lean-sphincs/README.md`, `evm/README.md` | 26, 39 |
| `LEANSPHINCS_VERIFIER` in EIP-8141 | 23,500 | gas | 920 permutations × 25.5 = 23,460, rounded up (draft, since 2026-12-21) | EIP-8141 | 39 |

## D.13 The Izar parameters (PQ Orbit)

Izar is the fork after Hegotá. Its main feature is **PQ Orbit** (EIP-8558), scheduled on 22 December 2026: only a core
of large validators and a rotating orbit of others vote in an epoch (Chapter 31, Section 31.6). The values are those of
`consensus-specs` b756863 (25 December). The specification says that they are configurable, so they may still change.
The EIP text of 15 December has older values.

Table D.23 - every constant of `presets/mainnet/izar.yaml` and of the Izar part of `configs/mainnet.yaml`. "Replaces"
names what plays the role today or in Gloas; "new" means that nothing does.

| Name | Value | Unit | Meaning | Replaces | Source file | Chapter |
|---|---|---|---|---|---|---|
| `PTC_SIZE_IZAR` | `Uint64(2**5)` = 32 | validators | payload timeliness committee; its votes are no longer put in blocks | `PTC_SIZE` 512 | `presets/mainnet/izar.yaml` | 31 |
| `ATTESTING_SET_EPOCHS` | `Uint64(3)` | epochs | epochs whose attesting sets the state holds | new | `presets/mainnet/izar.yaml` | 31 |
| `ATTESTING_SET_LIMIT` | `Uint64(2**14)` = 16,384 | validators | list limit of one attesting set; `CORE_SIZE + ORBIT_SIZE` must not exceed it | new | `presets/mainnet/izar.yaml` | 31 |
| `MAX_EFFECTIVE_BALANCE_IZAR` | `Gwei(2**13 * 10**9)` | Gwei | 8,192 ETH, the largest effective balance (EIP-8561) | `MAX_EFFECTIVE_BALANCE_ELECTRA` 2,048 ETH | `presets/mainnet/izar.yaml` | 31 |
| `MAX_ATTESTATIONS_IZAR` | `Uint64(2**4)` = 16 | attestations | per block | `MAX_ATTESTATIONS_ELECTRA` 8 | `presets/mainnet/izar.yaml` | 31 |
| `MAX_ATTESTATION_SIGNATURES_PER_BLOCK` | `Uint64(2**10)` = 1,024 | signatures | signatures of attestations and attester slashings together; 1,024 × 2,264 = 2,318,336 B (our arithmetic) | new | `presets/mainnet/izar.yaml` | 31 |
| `MAX_ATTESTER_SLASHING_SIGNATURES_PER_BLOCK` | `Uint64(2**7)` = 128 | signatures | the part of the above that attester slashings may use | new | `presets/mainnet/izar.yaml` | 31 |
| `MAX_ORBIT_ATTESTATION_SIGNATURES_PER_BLOCK` | `Uint64(2**7)` = 128 | signatures | orbit signatures in the attestations of a block | new | `presets/mainnet/izar.yaml` | 31 |
| `MAX_ATTESTER_SLASHINGS_IZAR` | `Uint64(2**6)` = 64 | slashings | per block; slashings are enabled again | `MAX_ATTESTER_SLASHINGS_ELECTRA` 1 (none accepted from epoch 501,248) | `presets/mainnet/izar.yaml` | 31 |
| `CORE_SIZE` | `Uint64(7 * 2**10)` = 7,168 | validators | seats of the core, ranked by effective balance | new: today every active validator votes once an epoch | `configs/mainnet.yaml` | 31 |
| `ORBIT_SIZE` | `Uint64(1 * 2**10)` = 1,024 | validators | others drawn anew each epoch | new | `configs/mainnet.yaml` | 31 |
| `ATTESTATION_SUBNET_COUNT_IZAR` | `Uint64(1)` | subnets | one subnet, `beacon_attestation_0` | `ATTESTATION_SUBNET_COUNT` 64 | `configs/mainnet.yaml` | 28, 31 |
| `SUBNETS_PER_NODE_IZAR` | `Uint64(1)` | subnets | every node subscribes to it | `SUBNETS_PER_NODE` 2 | `configs/mainnet.yaml` | 28, 31 |
| `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` | `Epoch(2**14)` = 16,384 | epochs | wait before a validator without a registration can withdraw; 72.8 days | new | `configs/mainnet.yaml` | 41 |
| `IZAR_FORK_VERSION`, `IZAR_FORK_EPOCH` | `0x09000000`, 18446744073709551615 | - | fork identity; no epoch yet | new | `configs/mainnet.yaml` | 41 |

Table D.24 - constants that `specs/izar/beacon-chain.md` itself adds (not presets).

| Name | Value | Meaning | Chapter |
|---|---|---|---|
| `TIMELY_SOURCE_WEIGHT_IZAR` | `Uint64(15)` | reward weight of a timely source; was 14 | 31 |
| `TIMELY_HEAD_WEIGHT_IZAR` | `Uint64(15)` | reward weight of a timely head; was 14 | 31 |
| `DOMAIN_ORBIT` | `0x12000000` | domain of the orbit sampling seed | 31 |
| `XMSS_SIGNATURE_SIZE` | `Uint64(2264)` | bytes of one signature; replaces a 96-byte BLS signature | 26, 31 |
| `VRF_TREE_DEPTH` | `Uint64(32)` | depth of the tree behind the RANDAO reveal; a `VRFProof` is 1,320 bytes | 31 |
| `VRF_LEAF_DOMAIN`, `XMSS_DEPOSIT_PREFIX` | `b"VRF_LEAF"`, `Bytes8()` | leaf domain; 8 zero bytes before a 40-byte key in a deposit | 31, 41 |

The weights still add to `WEIGHT_DENOMINATOR` = 64: source 15, target 26, head 15, proposer 8. The 2 of the sync
committee went to the source and head flags. With these constants, by our arithmetic:

```text
votes a slot          = (7,168 + 1,024) / 32      =        256
  from the core       = 7,168 / 32                =        224
  from the orbit      = 1,024 / 32                =         32
signatures of a slot  = 256 x 2,264               =    579,584 B
whole votes of a slot = 256 x 2,408               =    616,448 B
PTC votes of a slot   = 32 x 2,314                =     74,048 B
```

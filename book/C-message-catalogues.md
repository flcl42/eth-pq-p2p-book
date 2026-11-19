# Appendix C. Message catalogues

Every value in this appendix is copied from a specification file, read at these commits: `devp2p` 88f1c80 (2026-10-30), `consensus-specs` 2ea9d96 (2026-11-17), `libp2p-specs` c750236 (2026-10-09), `leanSpec` 0b7d33e (2026-09-02), ethp2p `main` 63111f7 (2026-10-19) and its unmerged specification branch `raulk/site` 3636e48 (2026-10-21), and the post-quantum draft branches `pq` ee867e9 and `pq-dc` bde2349 (both 2026-11-17).
Status words follow the book's list: Mainnet, Scheduled, Specified, Devnet, Proposed, Idea, Abandoned. The state is November 2026.
Appendix E indexes the EIPs named here. Appendix D holds the constants. The last column of each table gives the chapter that explains the entry.

## C.1 The devp2p base protocol (`p2p`)

The `p2p` capability is present on every RLPx connection. It owns message IDs `0x00` to `0x0f`. The shared capabilities get compact ID ranges from `0x10` onwards, in alphabetical order of their names (`rlpx.md`, "Message ID-based Multiplexing"). `eth` sorts before `snap`, so the wire ID of `eth` `Status` is `0x10`, although the `eth` specification calls it `0x00`, and the `snap` IDs follow the IDs that `eth` reserves.

Table C.1 - `p2p` messages, `p2p` version 5 (`devp2p/rlpx.md`). Hello is sent uncompressed; all later messages are Snappy-compressed.

| ID | Message | Content | Purpose | Status | Chapter |
|---|---|---|---|---|---|
| `0x00` | `Hello` | `[protocolVersion: P, clientId: B, capabilities, listenPort: P, nodeKey: B_64, ...]` | first message, sent once by each side; lists capabilities | Mainnet | 9 |
| `0x01` | `Disconnect` | `[reason: P]` | announce that the connection closes; a well-behaved sender waits 2 s | Mainnet | 9 |
| `0x02` | `Ping` | `[]` | ask for an immediate `Pong` | Mainnet | 9 |
| `0x03` | `Pong` | `[]` | answer to `Ping` | Mainnet | 9 |

Table C.2 - `Disconnect` reasons (`devp2p/rlpx.md`).

| Reason | Meaning |
|---|---|
| `0x00` | Disconnect requested |
| `0x01` | TCP sub-system error |
| `0x02` | Breach of protocol (malformed message, bad RLP) |
| `0x03` | Useless peer |
| `0x04` | Too many peers |
| `0x05` | Already connected |
| `0x06` | Incompatible P2P protocol version |
| `0x07` | Null node identity received |
| `0x08` | Client quitting |
| `0x09` | Unexpected identity in handshake |
| `0x0a` | Identity is the same as this node |
| `0x0b` | Ping timeout |
| `0x10` | Some other reason specific to a subprotocol |

## C.2 The `eth` protocol (eth/72)

The specification (`devp2p/caps/eth.md`) says: "The current protocol version is **eth/72**." In every message with a `request-id`, the responder must repeat the value. Sizes are the recommended soft limits of the specification.

Table C.3 - `eth/72` messages. "Introduced" names the first version that carried the message under this ID; "changed" names a later change of its encoding. IDs are the `eth` IDs, without the `0x10` offset of Table C.1.

| ID | Message | Pairing | Purpose | Introduced; changed | Soft limit | Chapter |
|---|---|---|---|---|---|---|
| `0x00` | `Status` | handshake, both sides | network ID, genesis, fork ID, block range, latest hash | first versions; fork ID eth/64; range eth/69 | - | 10 |
| `0x01` | `NewBlockHashes` | push | announce new block hashes | first versions; numbers added eth/62; deprecated at the Merge (EIP-3675): must be discarded | - | 10 |
| `0x02` | `Transactions` | push | send full transactions | first versions; typed transactions without a version bump (EIP-2976) | - | 10, 11 |
| `0x03` | `GetBlockHeaders` | request, answered by `0x04` | headers by number or hash, with `skip` and `reverse` | eth/62; `request-id` eth/66 | - | 10, 12 |
| `0x04` | `BlockHeaders` | response to `0x03` | headers | eth/62; `request-id` eth/66 | 2 MiB | 10, 12 |
| `0x05` | `GetBlockBodies` | request, answered by `0x06` | bodies by block hash | eth/62; `request-id` eth/66 | - | 10, 12 |
| `0x06` | `BlockBodies` | response to `0x05` | bodies | eth/62; `request-id` eth/66; withdrawals (EIP-4895) without a bump | 2 MiB | 10, 12 |
| `0x07` | `NewBlock` | push | one full block and its total difficulty | first versions; deprecated at the Merge (EIP-3675) | - | 10 |
| `0x08` | `NewPooledTransactionHashes` | push | announce pool transactions: types, sizes, hashes, `cells` bitmap | eth/65; types and sizes eth/68; `cells` eth/72 | 4,096 items (about 150 KiB) | 10, 11 |
| `0x09` | `GetPooledTransactions` | request, answered by `0x0a` | transactions by hash | eth/65; `request-id` eth/66 | 256 hashes (8 KiB) | 10, 11 |
| `0x0a` | `PooledTransactions` | response to `0x09` | transactions; blob data of type-3 transactions is left out | eth/65; `request-id` eth/66 | - | 10, 11 |
| `0x0f` | `GetReceipts` | request, answered by `0x10` | receipts by block hash, with `firstBlockReceiptIndex` | eth/63; `request-id` eth/66; offset eth/70 | - | 10, 12 |
| `0x10` | `Receipts` | response to `0x0f` | receipts; `lastBlockIncomplete` flag | eth/63; bloom removed eth/69; flag eth/70 | 2 MiB | 10, 12 |
| `0x11` | `BlockRangeUpdate` | push | change of the available block range | eth/69 | about one per 2 min | 10, 12 |
| `0x12` | `GetBlockAccessLists` | request, answered by `0x13` | block access lists (EIP-7928) by block hash | eth/71 | - | 10, 12 |
| `0x13` | `BlockAccessLists` | response to `0x12` | lists; RLP `0x80` for an unavailable list | eth/71 | 2 MiB | 10, 12 |
| `0x14` | `GetCells` | request, answered by `0x15` | cells of blob transactions, selected by a `cells` bitmap | eth/72 (EIP-8070) | 64 hashes | 10, 11 |
| `0x15` | `Cells` | response to `0x14` | cells of 2,048 bytes; bitmap must be a subset of the request's | eth/72 (EIP-8070) | 2 MiB | 10, 11 |

Status of the versions as of November 2026: eth/70 is Mainnet (Chapter 10). eth/71 and eth/72 are merged in the specification; the sources do not confirm that mainnet clients negotiate them. Three competing drafts exist for eth/73 (EIP-8408, EIP-8437, EIP-8479); none is in `eth.md`.

Table C.4 - messages removed or reassigned in earlier versions (`devp2p/caps/eth.md`, Change Log).

| ID | Message | Added | Removed | What happened | Chapter |
|---|---|---|---|---|---|
| `0x0d` | `GetNodeData` | eth/63 | eth/67 (EIP-4938) | removed; the ID stays unused | 10, 12 |
| `0x0e` | `NodeData` | eth/63 | eth/67 (EIP-4938) | removed; the ID stays unused | 10, 12 |
| `0x03` | `GetBlockHashes` | before eth/62 | eth/62 | ID reassigned to `GetBlockHeaders` | 10 |
| `0x04` | `BlockHashes` | before eth/62 | eth/62 | ID reassigned to `BlockHeaders` | 10 |
| `0x05` | `GetBlocks` | before eth/62 | eth/62 | ID reassigned to `GetBlockBodies` | 10 |
| `0x06` | `Blocks` | before eth/62 | eth/62 | ID reassigned to `BlockBodies` | 10 |
| `0x08` | `BlockHashesFromNumber` | eth/61 | eth/62 | removed; ID later reused for `NewPooledTransactionHashes` in eth/65 | 10 |

`0x0b` to `0x0e` carry no message in eth/72. Two messages are alive but unused on proof-of-stake networks: `NewBlockHashes` and `NewBlock`.

## C.3 The `snap` protocol (snap/1 and snap/2)

`snap` runs beside `eth` on the same RLPx connection. The current version is snap/2 (`devp2p/caps/snap.md`: "The current version is `snap/2`"). The change log dates snap/1 to November 2020 and snap/2 to EIP-8189, June 2026. Each message starts with `reqID`.

Table C.5 - `snap` messages (`devp2p/caps/snap.md`). "Soft limit" is the `responseBytes` or `bytes` field of the request.

| ID | Message | Pairing | Purpose | snap/1 | snap/2 | Chapter |
|---|---|---|---|---|---|---|
| `0x00` | `GetAccountRange` | request, answered by `0x01` | accounts of the state trie from `startingHash` to `limitHash`; `[reqID, rootHash, startingHash, limitHash, responseBytes]` | yes | yes | 12 |
| `0x01` | `AccountRange` | response to `0x00` | accounts and a range proof | yes | yes | 12 |
| `0x02` | `GetStorageRanges` | request, answered by `0x03` | storage slots of one or many accounts | yes | yes | 12 |
| `0x03` | `StorageRanges` | response to `0x02` | slots and a proof | yes | yes | 12 |
| `0x04` | `GetByteCodes` | request, answered by `0x05` | contract code by hash | yes | yes | 12 |
| `0x05` | `ByteCodes` | response to `0x04` | code; unavailable entries are skipped | yes | yes | 12 |
| `0x06` | `GetTrieNodes` | request, answered by `0x07` | trie nodes by path, for healing | yes | removed; ID reserved | 12 |
| `0x07` | `TrieNodes` | response to `0x06` | trie nodes | yes | removed; ID reserved | 12 |
| `0x08` | `GetBlockAccessLists` | request, answered by `0x09` | block access lists by block hash; `[reqID, hashes, bytes]` | no | yes | 12 |
| `0x09` | `BlockAccessLists` | response to `0x08` | lists in request order; RLP `0x80` for an unavailable list; soft limit 2 MiB | no | yes | 12 |

snap/2 replaces trie healing with the application of block access lists. The current `snap.md` no longer prints the encoding of `GetTrieNodes` and `TrieNodes`.

## C.4 Discovery: discv4 and discv5

Table C.6 - discv4 packets (`devp2p/discv4.md`). Packets are UDP datagrams of at most 1,280 bytes. Every packet is `hash || signature || packet-type || packet-data`; the signature is 65 bytes. The type is one byte.

| Type | Packet | `packet-data` | Pairing | Chapter |
|---|---|---|---|---|
| `0x01` | Ping | `[version = 4, from, to, expiration, enr-seq]` | answered by Pong | 8 |
| `0x02` | Pong | `[to, ping-hash, expiration, enr-seq]` | reply to Ping | 8 |
| `0x03` | FindNode | `[target, expiration]`; `target` is a 64-byte key | answered by Neighbors | 8 |
| `0x04` | Neighbors | `[nodes, expiration]`; `nodes = [[ip, udp-port, tcp-port, node-id], ...]` | reply to FindNode | 8 |
| `0x05` | ENRRequest | `[expiration]` (EIP-868) | answered by ENRResponse | 8 |
| `0x06` | ENRResponse | `[request-hash, ENR]` (EIP-868) | reply to ENRRequest | 8 |

Table C.7 - discv5 packet kinds (`devp2p/discv5/discv5-wire.md`). The header field `flag` selects the kind.

| `flag` | Packet | `authdata` | Chapter |
|---|---|---|---|
| 0 | ordinary message | `src-id` | 8, 18 |
| 1 | WHOAREYOU | `id-nonce` and `enr-seq`, no message | 8, 18 |
| 2 | handshake message | `src-id`, signature, ephemeral key, optional ENR | 8, 18 |

Table C.8 - discv5 messages (`devp2p/discv5/discv5-wire.md`). `message-type` is the first byte of the encrypted payload. Every `message-data` starts with `request-id`, an RLP byte array of at most 8 bytes.

| Type | Message | `message-data` | Pairing | Status | Chapter |
|---|---|---|---|---|---|
| `0x01` | PING | `[request-id, enr-seq]` | answered by PONG | Mainnet | 8, 18 |
| `0x02` | PONG | `[request-id, enr-seq, recipient-ip, recipient-port]` | reply to PING | Mainnet | 8, 18 |
| `0x03` | FINDNODE | `[request-id, [distance, ...]]`; distance 0 returns the recipient's record | answered by NODES | Mainnet | 8, 18 |
| `0x04` | NODES | `[request-id, total, [ENR, ...]]` | reply to FINDNODE, REGTOPIC or TOPICQUERY; may be split into `total` messages | Mainnet | 8, 18 |
| `0x05` | TALKREQ | `[request-id, protocol, request]` | answered by TALKRESP | Mainnet | 8 |
| `0x06` | TALKRESP | `[request-id, response]` | reply to TALKREQ; empty if the protocol is unknown | Mainnet | 8 |
| `0x07` | REGTOPIC | `[request-id, topic, ENR, ticket, [topic-distance, ...]]` | answered by REGCONFIRMATION, and optionally NODES | Specified | 8, 18 |
| `0x08` | REGCONFIRMATION | `[request-id, total, ticket, wait-time]` | reply to REGTOPIC | Specified | 8, 18 |
| `0x09` | TOPICQUERY | `[request-id, topic, [topic-distance, ...]]` | answered by TOPICNODES, and optionally NODES | Specified | 8, 18 |
| `0x0a` | TOPICNODES | `[request-id, total, [ENR, ...]]` | reply to TOPICQUERY | Specified | 8, 18 |

The messages `0x07` to `0x0a` belong to topic discovery (TopDisc). They are in the specification; Chapter 8 records that no client deploys them.

## C.5 Consensus-layer gossip topics

A topic string is `/eth2/ForkDigestValue/Name/Encoding` (`phase0/p2p-interface.md`, "Topics and messages"). The encoding is `ssz_snappy`. Each table lists the topic names that a fork adds, changes or deprecates. "Subnets" counts the topics behind one name: a name with `{subnet_id}` stands for that many topics.

Phase 0 to Fulu are Mainnet. Fork epochs and dates are from `configs/mainnet.yaml`: Altair 74240 (2021-10-27), Bellatrix 144896 (2022-09-06), Capella 194048 (2023-04-12), Deneb 269568 (2024-03-13), Electra 364032 (2025-05-07), Fulu 411392 (2025-12-03). Phase 0 started in December 2020.

Table C.9 - gossip topics of Phase 0 to Fulu (Mainnet).

| Fork | Topic name | Message type | Change | Subnets | Chapter |
|---|---|---|---|---|---|
| Phase 0 | `beacon_block` | `SignedBeaconBlock` | new | 1 (global) | 19, 21 |
| Phase 0 | `beacon_aggregate_and_proof` | `SignedAggregateAndProof` | new | 1 (global) | 19, 21 |
| Phase 0 | `beacon_attestation_{subnet_id}` | `Attestation` | new | 64 (`ATTESTATION_SUBNET_COUNT`) | 19, 21 |
| Phase 0 | `voluntary_exit` | `SignedVoluntaryExit` | new | 1 (global) | 19 |
| Phase 0 | `proposer_slashing` | `ProposerSlashing` | new | 1 (global) | 19 |
| Phase 0 | `attester_slashing` | `AttesterSlashing` | new | 1 (global) | 19 |
| Altair | `beacon_block` | `SignedBeaconBlock` (modified: sync aggregate) | modified | 1 | 19, 21 |
| Altair | `sync_committee_contribution_and_proof` | `SignedContributionAndProof` | new | 1 (global) | 21 |
| Altair | `sync_committee_{subnet_id}` | `SyncCommitteeMessage` | new | 4 (`SYNC_COMMITTEE_SUBNET_COUNT`) | 21 |
| Bellatrix | `beacon_block` | `SignedBeaconBlock` (modified: execution payload) | modified | 1 | 19 |
| Capella | `beacon_block` | `SignedBeaconBlock` (modified: `bls_to_execution_changes` in the body) | modified | 1 | 19 |
| Capella | `bls_to_execution_change` | `SignedBLSToExecutionChange` | new | 1 (global) | 19 |
| Deneb | `beacon_block` | `SignedBeaconBlock` (modified: blob commitments) | modified | 1 | 19, 23 |
| Deneb | `beacon_aggregate_and_proof` | `SignedAggregateAndProof` (modified: wider slot range) | modified | 1 | 21 |
| Deneb | `beacon_attestation_{subnet_id}` | `Attestation` (modified) | modified | 64 | 21 |
| Deneb | `voluntary_exit` | `SignedVoluntaryExit` (modified: fixed signing domain) | modified | 1 | 19 |
| Deneb | `blob_sidecar_{subnet_id}` | `BlobSidecar` | new | 6 (`BLOB_SIDECAR_SUBNET_COUNT`) | 23 |
| Electra | `beacon_block` | `SignedBeaconBlock` (modified: blob limit `MAX_BLOBS_PER_BLOCK_ELECTRA`, EIP-7691) | modified | 1 | 19 |
| Electra | `beacon_aggregate_and_proof` | `SignedAggregateAndProof` (modified: committee bits) | modified | 1 | 21 |
| Electra | `beacon_attestation_{subnet_id}` | `SingleAttestation` | modified | 64 | 21 |
| Electra | `attester_slashing` | `AttesterSlashing` (modified: wider `IndexedAttestation`, EIP-7549) | modified | 1 | 21 |
| Electra | `voluntary_exit` | `SignedVoluntaryExit` (modified: ignored while the validator has pending partial withdrawals) | modified | 1 | 19 |
| Electra | `blob_sidecar_{subnet_id}` | `BlobSidecar` | modified: subnets 6 to 9 | 9 (`BLOB_SIDECAR_SUBNET_COUNT_ELECTRA`) | 23 |
| Fulu | `beacon_block` | `SignedBeaconBlock` (modified: blob limit from `get_blob_parameters`, EIP-7892) | modified | 1 | 23 |
| Fulu | `blob_sidecar_{subnet_id}` | - | deprecated | 0 | 23 |
| Fulu | `data_column_sidecar_{subnet_id}` | `DataColumnSidecar` | new | 128 (`DATA_COLUMN_SIDECAR_SUBNET_COUNT`) | 23 |

Table C.10 - light-client gossip topics (`specs/altair/light-client/p2p-interface.md`, later forks change only the types). Serving is recommended, not required: full nodes SHOULD serve light-client data (`light-client/full-node.md`).

| Fork | Topic name | Message type | Subnets | Chapter |
|---|---|---|---|---|
| Altair | `light_client_finality_update` | `LightClientFinalityUpdate` | 1 (global) | 22 |
| Altair | `light_client_optimistic_update` | `LightClientOptimisticUpdate` | 1 (global) | 22 |

Fulu also has `specs/fulu/partial-columns/p2p-interface.md`. It sends cells of a data column as gossipsub partial messages on the same `data_column_sidecar_{subnet_id}` topics, with the container `PartialDataColumnSidecar`. It adds no topic name. Chapter 23 explains it.

Gloas and Heze are Specified. They are not on Mainnet: `GLOAS_FORK_EPOCH` and `HEZE_FORK_EPOCH` are 18446744073709551615 (unset) in `configs/mainnet.yaml`.

Table C.11 - gossip topics of Gloas and Heze (Specified; not on Mainnet).

| Fork | Topic name | Message type | Change | Subnets | Chapter |
|---|---|---|---|---|---|
| Gloas | `beacon_block` | `SignedBeaconBlock` (modified: carries the signed bid) | modified | 1 | 16 |
| Gloas | `beacon_aggregate_and_proof` | `SignedAggregateAndProof` (modified) | modified | 1 | 16, 21 |
| Gloas | `beacon_attestation_{subnet_id}` | `SingleAttestation` (modified: `index` is 0 or 1) | modified | 64 | 16, 21 |
| Gloas | `data_column_sidecar_{subnet_id}` | `DataColumnSidecar` (modified: commitments come from the bid) | modified | 128 | 16, 23 |
| Gloas | `execution_payload_bid` | `SignedExecutionPayloadBid` | new | 1 (global) | 16 |
| Gloas | `execution_payload` | `SignedExecutionPayloadEnvelope` | new | 1 (global) | 16 |
| Gloas | `payload_attestation_message` | `PayloadAttestationMessage` | new | 1 (global) | 16 |
| Gloas | `proposer_preferences` | `SignedProposerPreferences` | new | 1 (global) | 16 |
| Heze | `execution_payload_bid` | `SignedExecutionPayloadBid` (modified) | modified | 1 | 16 |
| Heze | `inclusion_list` | `SignedInclusionList` | new | 1 (global) | 16, 22 |

## C.6 Consensus-layer request/response protocols

A protocol ID is `/eth2/beacon_chain/req/MessageName/SchemaVersion/` followed by the encoding `ssz_snappy`, for example `/eth2/beacon_chain/req/status/1/ssz_snappy` (`phase0/p2p-interface.md`, "Protocol identification"). The table gives the name and version only. A chunk starts with a one-byte response code: 0 Success, 1 InvalidRequest, 2 ServerError, 3 ResourceUnavailable; 128 to 255 are client-specific.

"Current" means the specification uses the protocol and does not mark it deprecated. "Superseded" means a newer version exists and the older text still stands. "Deprecated" means the specification uses that word.

Table C.12 - request/response protocols (`consensus-specs` 2ea9d96).

| Protocol ID (name/version) | Request | Response | Fork introduced | Status | Chapter |
|---|---|---|---|---|---|
| `status/1` | `Status`: `fork_digest`, `finalized_root`, `finalized_epoch`, `head_root`, `head_slot` | same | Phase 0 | Superseded by `status/2` at Fulu | 18, 22 |
| `status/2` | as `status/1` plus `earliest_available_slot` | same | Fulu | Current | 22 |
| `goodbye/1` | `Uint64` reason | `Uint64` | Phase 0 | Current | 22 |
| `ping/1` | `Uint64` (`MetaData.seq_number`) | `Uint64` | Phase 0 | Current | 22 |
| `metadata/1` | none | `MetaData` | Phase 0 | Superseded by `metadata/2` | 22 |
| `metadata/2` | none | `MetaData` (Altair layout) | Altair | Superseded by `metadata/3` | 22 |
| `metadata/3` | none | `MetaData` (adds `custody_group_count`) | Fulu | Current | 22, 23 |
| `beacon_blocks_by_range/1` | `start_slot`, `count`, `step` (must be 1) | `SignedBeaconBlock` chunks | Phase 0 | Deprecated | 22 |
| `beacon_blocks_by_range/2` | same; `ForkDigest` context selects the block type | `SignedBeaconBlock` chunks | Altair | Current | 22 |
| `beacon_blocks_by_root/1` | `BeaconBlockRoots` | `SignedBeaconBlock` chunks | Phase 0 | Deprecated | 22 |
| `beacon_blocks_by_root/2` | `BeaconBlockRoots` | `SignedBeaconBlock` chunks | Altair | Current | 22 |
| `beacon_blocks_by_head/1` | `beacon_root`, `count` | ancestors of `beacon_root`, newest first | Fulu file (PR #5181, merged 2026-05-11) | Current in the specification; client deployment not confirmed | 22 |
| `blob_sidecars_by_range/1` | `start_slot`, `count` | `BlobSidecar` chunks | Deneb | Deprecated at `FULU_FORK_EPOCH + MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS` (epoch 415,488) | 23 |
| `blob_sidecars_by_root/1` | `BlobIdentifiers` (`block_root`, `index`) | `BlobSidecar` chunks | Deneb | Deprecated at the same epoch | 23 |
| `data_column_sidecars_by_range/1` | `start_slot`, `count`, `columns` | `DataColumnSidecar` chunks | Fulu | Current | 23 |
| `data_column_sidecars_by_root/1` | `DataColumnsByRootIdentifiers` (`block_root`, `columns`) | `DataColumnSidecar` chunks | Fulu | Current | 23 |
| `execution_payload_envelopes_by_range/1` | `start_slot`, `count` | `SignedExecutionPayloadEnvelope` chunks | Gloas | Specified | 16, 22 |
| `execution_payload_envelopes_by_root/1` | `ExecutionPayloadEnvelopeRoots` | `SignedExecutionPayloadEnvelope` chunks | Gloas | Specified | 16, 22 |
| `inclusion_lists_by_indices/1` | `slot`, `dependent_root`, `indices` | `SignedInclusionList` chunks | Heze | Specified | 22 |
| `light_client_bootstrap/1` | block root | `LightClientBootstrap` | Altair | Current (serving recommended) | 22 |
| `light_client_updates_by_range/1` | `start_period`, `count` | `LightClientUpdate` chunks | Altair | Current (serving recommended) | 22 |
| `light_client_finality_update/1` | none | `LightClientFinalityUpdate` | Altair | Current (serving recommended) | 22 |
| `light_client_optimistic_update/1` | none | `LightClientOptimisticUpdate` | Altair | Current (serving recommended) | 22 |

The block protocols keep their `/2` ID through Bellatrix, Capella, Deneb, Electra, Fulu, Gloas and Heze; only the response type changes with the fork (`phase0.SignedBeaconBlock` to `heze.SignedBeaconBlock`). Phase 0 to Fulu are Mainnet.

## C.7 The lean network

The lean network is Devnet only (pq-devnet-0 to pq-devnet-5). The source is `leanSpec` 0b7d33e: `src/lean_spec/node/networking/` and `src/lean_spec/spec/forks/lstar/config.py`. Topics follow `/leanconsensus/{network_name}/{topic_name}/ssz_snappy`; the gossipsub protocol ID is `/meshsub/1.2.0`.

Table C.13 - lean gossip topics (`gossipsub/topic.py`; Devnet).

| Topic name | Message type | Subnets | Chapter |
|---|---|---|---|
| `block` | signed block | 1 (global) | 30 |
| `attestation_{subnet_id}` | signed attestation | `ATTESTATION_COMMITTEE_COUNT` = 1 in `config.py`; devnet-4 ran 8 (Chapter 30) | 30 |
| `aggregation` | signed aggregated attestation | 1 (global) | 30 |

Table C.14 - lean request/response protocols (`reqresp/message.py`; Devnet).

| Protocol ID | Request | Response | Chapter |
|---|---|---|---|
| `/leanconsensus/req/status/1/ssz_snappy` | `Status`: `finalized` and `head` checkpoints, 80 bytes | `Status` | 30 |
| `/leanconsensus/req/blocks_by_root/1/ssz_snappy` | `BlocksByRootRequest`: `roots`, at most 1,024 | `SignedBlock` chunks | 30 |
| `/leanconsensus/req/blocks_by_range/1/ssz_snappy` | `BlocksByRangeRequest`: `start_slot`, `count` (no `step`) | `SignedBlock` chunks | 30 |

## C.8 The post-quantum drafts

The `pq` branch of `consensus-specs` (commit ee867e9, called PQ-Gasper in Chapter 28) and the `pq-dc` branch (commit bde2349, decoupled consensus, Chapter 31) are Specified drafts. Neither is merged or scheduled; `PQ_FORK_EPOCH` is `18446744073709551615` **TBD** in both. The text of both says: "This document is a work-in-progress for researchers and implementers." The files read are in `sources/raw/consensus-evolution/spec-pq-gasper/` and `spec-pq-dc/`.

Both branches remove sync committees, and with them the light-client topics and protocols. Both remove `voluntary_exit` (exits become execution-layer requests) and `bls_to_execution_change` (the operation is disabled). Both replace BLS signatures by XMSS signatures in every signed topic type, and both set `ATTESTATION_SUBNET_COUNT_PQ` = 16.

Table C.15 - gossip topics in the `pq` branch (Specified draft). The branch adds no new topic and no request/response protocol.

| Topic name | Change | Message type | Subnets | Chapter |
|---|---|---|---|---|
| `beacon_block` | modified | `SignedBeaconBlock` with XMSS signature | 1 | 28 |
| `beacon_aggregate_and_proof` | modified | `SignedAggregateAndProof` with a STARK proof | 1 | 27, 28 |
| `beacon_attestation_{subnet_id}` | modified | `SingleAttestation` with XMSS signature | 16 (was 64) | 28 |
| `proposer_slashing` | modified | `ProposerSlashing` | 1 | 28 |
| `payload_attestation_message` | modified | `PayloadAttestationMessage` | 1 | 28 |
| `execution_payload_bid` | modified | `SignedExecutionPayloadBid` | 1 | 28 |
| `proposer_preferences` | modified | `SignedProposerPreferences` | 1 | 28 |
| `voluntary_exit` | removed | - | 0 | 28 |
| `bls_to_execution_change` | removed | - | 0 | 28 |
| `sync_committee_contribution_and_proof` | removed | - | 0 | 28 |
| `sync_committee_{subnet_id}` | removed | - | 0 (was 4) | 28 |

The branch also raises the size bounds `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` (1,055,231), `MAX_ATTESTER_SLASHING_SIZE_PQ` (2,621,720) and `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ` (199,240), all in bytes. The `attester_slashing` topic is not listed as modified in the `pq` file, although its size bound changes.

Table C.16 - gossip topics and protocols in the `pq-dc` branch (Specified draft). Its networking file lists them in its table of contents.

| Name | Kind | Change | Message type | Subnets | Chapter |
|---|---|---|---|---|---|
| `beacon_block` | topic | modified | `SignedBeaconBlock` | 1 | 31 |
| `attester_slashing` | topic | modified | `AttesterSlashing` with proofs of the attesters' signatures | 1 | 31 |
| `beacon_aggregate_and_proof` | topic | deprecated | - | 0 | 31 |
| `beacon_attestation_{subnet_id}` | topic | deprecated | - | 0 (was 64) | 31 |
| `attestation_{subnet_id}` | topic | new | `SingleAttestation` (finality-gadget attestation, one per round) | 16 | 31 |
| `head_vote` | topic | new | `HeadVoteMessage` | 1 (global) | 31 |
| `head_vote_aggregate` | topic | new, not yet specified (TODO in the text) | aggregated head votes with a STARK proof | 1 | 31 |
| `attestation_aggregate` | topic | new, not yet specified (TODO in the text) | aggregated finality attestations with a STARK proof | 1 | 31 |
| `proposer_slashing`, `payload_attestation_message`, `execution_payload_bid`, `proposer_preferences` | topics | modified | as in Table C.15 | 1 each | 31 |
| `voluntary_exit`, `bls_to_execution_change`, `sync_committee_contribution_and_proof`, `sync_committee_{subnet_id}` | topics | removed | - | 0 | 31 |
| `status/3` | request/response | new | `Status` with `finalized_slot` instead of `finalized_epoch`, plus `earliest_available_slot` | - | 31 |
| `beacon_blocks_by_range/2`, `beacon_blocks_by_root/2`, `beacon_blocks_by_head/1` | request/response | modified: the response type of the PQ fork is added | `SignedBeaconBlock` chunks | - | 31 |

The draft EIP-8453 (`spec-eip8453`, from `dc-optimistic-confirmation` commit 259b6c7) is the earlier form of the same design. Its networking file lists `beacon_block`, `attester_slashing`, `head_vote` and `attestation_{subnet_id}`, and the same deprecations. Its size bound is `MAX_ATTESTER_SLASHING_SIZE_EIP8453` = 2,097,538 bytes. It does not change the subnet count.

## C.9 ethp2p

ethp2p is a Go implementation with specifications; Chapters 32 and 33 explain it. The repository README gives the maturity per layer: Transport, Peering and Control "Designing"; Broadcast "Implemented"; Privacy "Research". Two sets of specifications exist. The merged set on `main` (63111f7) has four documents: architecture, broadcast framework, Reed-Solomon strategy and RLNC strategy. The unmerged branch `raulk/site` (3636e48) has a newer tree with a front-matter status per file. Nothing here is on Mainnet.

Table C.17 - ethp2p protocols and frame types, `raulk/site` specifications (unmerged; the status is the file's own `status:` field).

| Level | Name | Number | Frame types or content | Status | Chapter |
|---|---|---|---|---|---|
| Application protocol (ALPN) | `ethp2p_0` | - | one ethp2p view and one libp2p view on one QUIC connection | Specified, "implemented" in the branch | 32 |
| Application protocol (ALPN) | `libp2p` | - | a libp2p connection with no ethp2p view | Specified, "implemented" | 32 |
| Protocol (stream header, one uvarint) | control | 0 | `HELLO` (0), `GOAWAY` (1) | Specified, "implemented" | 32 |
| Protocol | broadcast | 1 | kinds below | Specified, "implemented" | 32, 33 |
| Protocol | reserved | 19 (`0x13`) | never assigned: first byte of a libp2p stream | Specified | 32 |
| Broadcast kind | control | 1 (stream header `01 01`) | `HANDSHAKE` (0), `SUBSCRIBE` (1), `UNSUBSCRIBE` (2) | Specified, "implemented" | 33 |
| Broadcast kind | session | 2 (`01 02`) | `OPEN` (0), `UPDATE` (1) | Specified, "implemented" | 33 |
| Broadcast kind | chunk | 3 (`01 03`) | `HEADER` (0), `DATA` (1; raw chunk bytes, not a message) | Specified, "implemented" | 33 |
| Strategy | Reed-Solomon (`03-broadcast_05`) | - | preamble with shard hashes; routing bitmaps | Specified, "implemented" | 33 |
| Strategy | RLNC (`03-broadcast_06`) | - | preamble with generations; routing by rank | Proposed ("proposed") | 33 |
| Transport extension | datagrams (`01-transport_05`) | - | QUIC datagrams, protocol header plus kind plus payload | Proposed | 32 |
| Layer | peering, privacy, ENR entry, legacy peers | - | no wire format | Idea ("idea") | 32 |

Table C.18 - the broadcast wire of the merged `main` specifications (`specs/002-ec-broadcast.md`, protobuf; the older design that the branch above replaces).

| Stream | Selector (`Protocol` enum) | Frames | Direction | Chapter |
|---|---|---|---|---|
| `BCAST` | `PROTOCOL_BCAST` = 1 | `Bcast.Handshake` (`version` = 1, `topics`, `peer_id`), `Bcast.Subscribe`, `Bcast.Unsubscribe` | one unidirectional stream per direction, long-lived | 33 |
| `SESS` | `PROTOCOL_SESS` = 2 | `Sess.Open` (`channel`, `message_id`, `preamble`, `initial_update`), then `Sess.Update` (`data`) | one unidirectional stream per session and direction | 33 |
| `CHUNK` | `PROTOCOL_CHUNK` = 3 | `Chunk.Header` (`channel`, `message_id`, `chunk_id`, `data_length`), then `data_length` raw bytes | one unidirectional stream per chunk | 33 |

On `main`, a receiver that reconstructed the message resets its inbound `SESS` streams with application error code `0x01` (`reconstructed`). In the branch the same signal is the code `Reconstructed`, written `0x03` on the wire. The constants of both sets are in Appendix D.

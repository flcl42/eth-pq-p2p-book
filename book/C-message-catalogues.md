# Appendix C. Message catalogues

Every value in this appendix is copied from a specification file, read at these commits: `devp2p` 88f1c80 (2026-10-30),
`consensus-specs` 2ea9d96 (2026-11-17), `libp2p-specs` c750236 (2026-10-09), `leanSpec` 0b7d33e (2026-09-02), ethp2p
`main` 63111f7 (2026-10-19) and its unmerged specification branch `raulk/site` 3636e48 (2026-10-21), and the
post-quantum draft branches `pq` ee867e9 and `pq-dc` bde2349 (both 2026-11-17). Sections C.10 to C.12, added on
2026-11-27, read libp2p/specs PR #732 at `9328b68`, ethereum/EIPs PR #12671 at `cb6bac6` and PR #11905 at `f7f0cfb`, and
`cskiraly/seacast-spec` at release v0.12.0 and `main` `de083e75`. Entries changed for the update of 8 December 2026 are
read at `consensus-specs` 02c6914 (2026-12-05), `pq` 67c1688 (2026-12-07) and ethereum/EIPs PR #12792 at `d8b7046`
(2026-12-04); each changed table says so. Status words follow the book's list: Mainnet, Scheduled, Specified, Devnet,
Proposed, Idea, Abandoned. The state is November 2026, with the later changes that the tables name.
Appendix E indexes the EIPs named here. Appendix D holds the constants. The last column of each table gives the chapter
that explains the entry.

For the update of 22 December 2026, Tables C.15 and C.16 were read again at `pq` 4aa9b2e (2026-12-15), and the discovery
tables at `ethereum/network-specs` 9a2eb4d (2026-12-11). `network-specs` is the renamed `ethereum/devp2p`; since 4
December 2026 its discovery files are in `discovery/`, `caps/eth.md` and `caps/snap.md` in `execution/`, and `rlpx.md` in
`transport/`. A path that starts with `devp2p/` is the old one, read at 88f1c80.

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

Status of the versions as of November 2026: eth/70 is Mainnet (Chapter 10). eth/71 and eth/72 are merged in the
specification; the sources do not confirm that mainnet clients negotiate them. Until mid-November 2026 three drafts
claimed the name eth/73. Since 2026-11-23 they form a chain, none of it in `eth.md`: eth/73 is EIP-8408 (indexed forms
of `GetCells` `0x14` and `Cells` `0x15`; Draft); eth/74 is EIP-8512 (`GetDependencyProofs` `0x16`, `DependencyProofs`
`0x17`; Draft, until then numbered EIP-8498); eth/75 is EIP-8437 (`NewProofWrapperHashes` `0x18`, `GetProofWrappers`
`0x19`, `ProofWrappers` `0x1a`, `GetProofWrapperManifests` `0x1b`, `ProofWrapperManifests` `0x1c`; Draft, version and
IDs "provisional"); and the open pull request of EIP-8479 introduces a provisional eth/76 that keeps `0x14` and `0x15`
for its cells (Chapters 10, 39, 40). A second eth/76 draft, EIP-8518 (pull request #12713), was closed unmerged by its
author on 30 November 2026. Its content moved to the open pull request #12784, which reshapes EIP-8437 as an
aggregate-only eth/75, and pull request #12787 adapts EIP-8288 to its proof frames. EIP-8479 is therefore the only
eth/76 candidate as of 7 December 2026.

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

Table C.6 - discv4 packets (`network-specs/discovery/discv4/discv4.md`). Packets are UDP datagrams of at most 1,280 bytes. Every packet is `hash || signature || packet-type || packet-data`; the signature is 65 bytes. The type is one byte.

| Type | Packet | `packet-data` | Pairing | Chapter |
|---|---|---|---|---|
| `0x01` | Ping | `[version = 4, from, to, expiration, enr-seq]` | answered by Pong | 8 |
| `0x02` | Pong | `[to, ping-hash, expiration, enr-seq]` | reply to Ping | 8 |
| `0x03` | FindNode | `[target, expiration]`; `target` is a 64-byte key | answered by Neighbors | 8 |
| `0x04` | Neighbors | `[nodes, expiration]`; `nodes = [[ip, udp-port, tcp-port, node-id], ...]` | reply to FindNode | 8 |
| `0x05` | ENRRequest | `[expiration]` (EIP-868) | answered by ENRResponse | 8 |
| `0x06` | ENRResponse | `[request-hash, ENR]` (EIP-868) | reply to ENRRequest | 8 |

Table C.7 - discv5 packet kinds (`network-specs/discovery/discv5/discv5-wire.md`). The header field `flag` selects the kind.

| `flag` | Packet | `authdata` | Chapter |
|---|---|---|---|
| 0 | ordinary message | `src-id` | 8, 18 |
| 1 | WHOAREYOU | `id-nonce` and `enr-seq`, no message | 8, 18 |
| 2 | handshake message | `src-id`, signature, ephemeral key, optional ENR | 8, 18 |

Table C.8 - discv5 messages (`network-specs/discovery/discv5/discv5-wire.md`). `message-type` is the first byte of the encrypted payload. Every `message-data` starts with `request-id`, an RLP byte array of at most 8 bytes.

| Type | Message | `message-data` | Pairing | Status | Chapter |
|---|---|---|---|---|---|
| `0x01` | PING | `[request-id, enr-seq]` | answered by PONG | Mainnet | 8, 18 |
| `0x02` | PONG | `[request-id, enr-seq, recipient-ip, recipient-port]` | reply to PING | Mainnet | 8, 18 |
| `0x03` | FINDNODE | `[request-id, [distance, ...]]`; distance 0 returns the recipient's record | answered by NODES | Mainnet | 8, 18 |
| `0x04` | NODES | `[request-id, total, [ENR, ...]]` | reply to FINDNODE, REGTOPIC or TOPICQUERY; may be split into `total` messages | Mainnet | 8, 18 |
| `0x05` | TALKREQ | `[request-id, protocol, request]` | answered by TALKRESP | Mainnet | 8 |
| `0x06` | TALKRESP | `[request-id, response]` | reply to TALKREQ; empty if the protocol is unknown | Mainnet | 8 |
| `0x07` | REGTOPIC | `[request-id, topic, ENR, ticket, [topic-distance, ...]]` | answered by REGCONFIRMATION, and optionally NODES | Specified | 8, 18, 46 |
| `0x08` | REGCONFIRMATION | `[request-id, total, ticket, wait-time]` | reply to REGTOPIC | Specified | 8, 18, 46 |
| `0x09` | TOPICQUERY | `[request-id, topic, [topic-distance, ...]]` | answered by TOPICNODES, and optionally NODES | Specified | 8, 18, 46 |
| `0x0a` | TOPICNODES | `[request-id, total, [ENR, ...]]` | reply to TOPICQUERY | Specified | 8, 18, 46 |

The messages `0x07` to `0x0a` belong to topic discovery (TopDisc). They are in the specification; Chapter 8 records
that no client deploys them. Chapter 46 explains each message field by field, and the changes that open pull request
#338 proposes.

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

Gloas and Heze are Specified. They are not on Mainnet: `GLOAS_FORK_EPOCH` and `HEZE_FORK_EPOCH` are 18446744073709551615
(unset) in `configs/mainnet.yaml`. Since commit 3389435 (2026-12-05) inclusion lists (FOCIL, EIP-7805) are no longer
part of Heze: they form the feature `specs/_features/eip7805/`, which "is built upon Heze". Heze itself (EIP-8015,
EIP-8365 and EIP-8483 at 02c6914) defines no gossip topic.

Table C.11 - gossip topics of Gloas and of EIP-7805 on top of Heze (Specified; not on Mainnet). Gloas rows at 2ea9d96;
EIP-7805 rows at 02c6914 (2026-12-05), which were Heze rows until 3389435.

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
| EIP-7805 (on Heze) | `execution_payload_bid` | `SignedExecutionPayloadBid` (modified) | modified | 1 | 16 |
| EIP-7805 (on Heze) | `inclusion_list` | `SignedInclusionList` | new | 1 (global) | 16, 22 |

## C.6 Consensus-layer request/response protocols

A protocol ID is `/eth2/beacon_chain/req/MessageName/SchemaVersion/` followed by the encoding `ssz_snappy`, for example `/eth2/beacon_chain/req/status/1/ssz_snappy` (`phase0/p2p-interface.md`, "Protocol identification"). The table gives the name and version only. A chunk starts with a one-byte response code: 0 Success, 1 InvalidRequest, 2 ServerError, 3 ResourceUnavailable; 128 to 255 are client-specific.

"Current" means the specification uses the protocol and does not mark it deprecated. "Superseded" means a newer version exists and the older text still stands. "Deprecated" means the specification uses that word.

Table C.12 - request/response protocols (`consensus-specs` 2ea9d96; the `inclusion_lists_by_indices/1` row at 02c6914,
2026-12-05).

| Protocol ID (name/version) | Request | Response | Fork introduced | Status | Chapter |
|---|---|---|---|---|---|
| `status/1` | `Status`: `fork_digest`, `finalized_root`, `finalized_epoch`, `head_root`, `head_slot` | same | Phase 0 | Superseded by `status/2` at Fulu | 18, 22 |
| `status/2` | as `status/1` plus `earliest_available_slot` | same | Fulu | Current | 22 |
| `goodbye/1` | `Uint64` reason | `Uint64` | Phase 0 | Current | 22 |
| `ping/1` | `Uint64` (`MetaData.seq_number`) | `Uint64` | Phase 0 | Current | 22 |
| `metadata/1` | none | `MetaData` | Phase 0 | Superseded by `metadata/2` | 22 |
| `metadata/2` | none | `MetaData` (Altair layout) | Altair | Superseded by `metadata/3` | 22 |
| `metadata/3` | none | `MetaData` (adds `custody_group_count`) | Fulu | Current; the `pq` draft adds `metadata/4` (Table C.15) | 22, 23 |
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
| `inclusion_lists_by_indices/1` | `slot`, `dependent_root`, `indices` | `SignedInclusionList` chunks | EIP-7805 on Heze (Heze until 3389435, 2026-12-05) | Specified | 22 |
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

The `pq` branch of `consensus-specs` (called PQ-Gasper in Chapter 28) and the `pq-dc` branch (decoupled consensus,
Chapter 31) are Specified drafts. Neither is merged or scheduled; `PQ_FORK_EPOCH` is `18446744073709551615` **TBD** in
both. The text of both says: "This document is a work-in-progress for researchers and implementers." The files of 17
November 2026 (`pq` ee867e9, `pq-dc` bde2349) are in `sources/raw/consensus-evolution/spec-pq-gasper/` and
`spec-pq-dc/`. This section reads the `pq` branch at 4aa9b2e (2026-12-15). Its fork markers name EIP-8530,
"Post-Quantum Consensus Signatures" (Draft since 3 December 2026), EIP-8390 for the removal of sync committees and
EIP-8531 for voluntary exits as execution-layer requests. Since commit 241e84f (2026-11-29)
the branch also carries EIP-8453, the successor of `pq-dc`, in `specs/_features/eip8453/`. The `pq-dc` branch keeps its
version of 17 November.

Both drafts remove sync committees, and with them the light-client topics and protocols. Both remove `voluntary_exit`
(exits become execution-layer requests) and `bls_to_execution_change` (the operation is disabled). Both replace BLS
signatures by XMSS signatures in every signed topic type, and both set `ATTESTATION_SUBNET_COUNT_PQ` = 16.

Table C.15 - gossip topics and protocols in the `pq` branch (Specified draft; `specs/_features/pq/p2p-interface.md` at
4aa9b2e, 2026-12-15). An XMSS signature is a leanXMSS signature of 2,264 bytes (Appendix D, Table D.21). The branch adds
no new topic. Since commit 36dccb5
(2026-12-03) it adds one request/response protocol, `metadata/4`; before that it added none.

| Name | Change | Message type | Subnets | Chapter |
|---|---|---|---|---|
| `beacon_block` | modified | `SignedBeaconBlock` with XMSS signature | 1 | 28 |
| `beacon_aggregate_and_proof` | modified | `SignedAggregateAndProof` with a STARK proof | 1 | 27, 28 |
| `beacon_attestation_{subnet_id}` | modified | `SingleAttestation` with XMSS signature | 16 (was 64) | 28 |
| `proposer_slashing` | modified | `ProposerSlashing` | 1 | 28 |
| `attester_slashing` | modified | `AttesterSlashing`; each of its two attestations carries a proof, which the node checks | 1 | 28 |
| `payload_attestation_message` | modified | `PayloadAttestationMessage` | 1 | 28 |
| `execution_payload_bid` | modified | `SignedExecutionPayloadBid` | 1 | 28 |
| `proposer_preferences` | modified | `SignedProposerPreferences` | 1 | 28 |
| `voluntary_exit` | removed | - | 0 | 28 |
| `bls_to_execution_change` | removed | - | 0 | 28 |
| `sync_committee_contribution_and_proof` | removed | - | 0 | 28 |
| `sync_committee_{subnet_id}` | removed | - | 0 (was 4) | 28 |
| `metadata/4` (request/response) | new | no request; response `MetaData` = (`seq_number`, `attnets`, `custody_group_count`), without `syncnets`; protocol ID `/eth2/beacon_chain/req/metadata/4/` | - | 22, 28 |

With `metadata/4` the `MetaData` stored by clients loses its `syncnets` field, and after `PQ_FORK_EPOCH` nodes no longer
put `syncnets` in their ENR (since 3 December 2026).

Until 8 December 2026 the branch also named the largest size of three message types, for example
`MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ`. Commit 2465d6c (consensus-specs pull request #5642) removed these constants;
the limits are now in the SSZ list types (Appendix D, Table D.6). A proof has at most `MAX_STARK_PROOF_SIZE` = 1,048,576
bytes, so with the 2,264-byte signature the largest `SignedAggregateAndProof` is 1,055,091 bytes (our arithmetic).
For aggregates, the rule of ee867e9 that ignored, during the slot, an aggregate without more attesting balance than the
best one seen was removed on 2026-11-18 (commit 98814e4), and the superset rule applies again at all times (Chapter 28,
Section 28.8.1). Two other changes reached the `pq` networking file by b73c695 (2026-11-26): the signature checks call
`xmss_verify` and `stark_verify_aggregates` (renamed on 2026-11-20, commit 9bd63ad), and `execution_payload_bid` gained
an IGNORE rule for a bid received before the payload attestation deadline of the previous slot (merged from master on
2026-11-26, commit 1c624b3; master PR #5803).

Table C.16 - gossip topics and protocols of EIP-8453 in the `pq` branch (Specified draft;
`specs/_features/eip8453/p2p-interface.md` at 4aa9b2e, 2026-12-15). Its networking file lists them in its table of
contents. Until 29 November 2026 this design lived only in the `pq-dc` branch, whose file of 17 November lists the same
names.

| Name | Kind | Change | Message type | Subnets | Chapter |
|---|---|---|---|---|---|
| `beacon_block` | topic | modified | `SignedBeaconBlock` (`eip8453`) | 1 | 31 |
| `attester_slashing` | topic | modified | `AttesterSlashing` with proofs of the attesters' signatures | 1 | 31 |
| `beacon_aggregate_and_proof` | topic | deprecated | - | 0 | 31 |
| `beacon_attestation_{subnet_id}` | topic | deprecated | - | 0 (was 64) | 31 |
| `attestation_{subnet_id}` | topic | new | `SingleAttestation` (finality-gadget attestation, one per round) | 16 | 31 |
| `head_vote` | topic | new | `HeadVoteMessage`: `validator_index`, `data`, `signature` (`XMSSSignature`) and `proof` (`VRFProof`, 1,320 bytes, the opening that sets the vote's ticket weight); 3,633 bytes in all (our arithmetic) | 1 (global) | 31 |
| `head_vote_aggregate` | topic | new, not yet specified (TODO in the text) | aggregated head votes with a STARK proof | 1 | 31 |
| `attestation_aggregate` | topic | new, not yet specified (TODO in the text) | aggregated finality attestations with a STARK proof | 1 | 31 |
| `proposer_slashing`, `payload_attestation_message`, `execution_payload_bid`, `proposer_preferences` | topics | modified | as in Table C.15 | 1 each | 31 |
| `voluntary_exit`, `bls_to_execution_change`, `sync_committee_contribution_and_proof`, `sync_committee_{subnet_id}` | topics | removed (by PQ, which EIP-8453 builds on) | - | 0 | 31 |
| `status/3` | request/response | new | `Status` with `finalized_slot` instead of `finalized_epoch`, plus `earliest_available_slot`; protocol ID `/eth2/beacon_chain/req/status/3/` | - | 31 |
| `beacon_blocks_by_range/2`, `beacon_blocks_by_root/2`, `beacon_blocks_by_head/1` | request/response | modified: the response type `eip8453.SignedBeaconBlock` is added | `SignedBeaconBlock` chunks | - | 31 |

The `pq-dc` file of 17 November (bde2349) has the same rows, with three differences: its `HeadVoteMessage` has no
`proof` field, its signatures are 2,404 bytes, and its head-vote committee has 1,024 validators (Appendix D, Table
D.14). A still earlier form of the design, EIP-8453 in `dc-optimistic-confirmation` (`spec-eip8453`, commit 259b6c7),
lists `beacon_block`, `attester_slashing`, `head_vote` and `attestation_{subnet_id}`, and the same deprecations. Its
size bound is `MAX_ATTESTER_SLASHING_SIZE_EIP8453` = 2,097,538 bytes. It does not change the subnet count.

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

## C.10 Waggle

Waggle is a libp2p draft for objects that peers rebuild from pieces (libp2p/specs PR #732, file `pubsub/waggle.md` at head `9328b68`, text unchanged since 2026-08-06; open on 2026-12-02). Chapter 34 explains it. The draft defines two protobuf messages and nothing else: no framing, no request message, no control messages. All three fields of `ObjectPieces` are opaque bytes whose meaning each application defines. Proposed; nothing here runs on Mainnet or on a public testnet.

Table C.19 - the Waggle wire (`pubsub/waggle.md`, "Wire Format"; protocol string `/waggle/1.0`).

| Message | Fields (protobuf number) | When it is sent | Status | Chapter |
|---|---|---|---|---|
| `TopicSubscription` | `required bytes topicID = 1` | once, when a peer opens the dedicated stream of one topic; closing the stream unsubscribes | Proposed | 34 |
| `ObjectPieces` | `required bytes objectID = 2`, `optional bytes piecesMetadata = 3`, `optional bytes pieces = 4` | every later message on the topic's stream: about one object, with metadata, pieces or both | Proposed | 34 |

Framing and stream direction are not in the draft. The Rust, Go and Nim implementations prefix each message with an unsigned varint length. sigp/waggle, go-waggle, nim-libp2p and a JavaScript fork let the subscriber read `ObjectPieces` on the stream it opened; the `seacast-waggle` branch of pq-silver lets each side write on its own stream. As of 2026-12-02 the draft does not say which reading is right (Chapter 34, Section 34.2.3).

## C.11 The three Ethereum bindings onto Waggle

A binding fills Waggle's opaque fields for one kind of object. All three texts below are open pull requests to the EIPs
repository. The third, WOOF, was a draft outside that repository until early December 2026; since then it is EIP-8529
(pull request #12792).

Table C.20 - EIP-8411 over Waggle (ethereum/EIPs PR #12671, commit `cb6bac6`; open draft pull request). Proposed.

| Element | Name | Content | Notes | Chapter |
|---|---|---|---|---|
| Waggle topic | `/eth2/{fork_digest}/execution_payload/ssz_snappy` | UTF-8 topic ID, 43 bytes with an 8-character fork digest | replaces the gossipsub topic `execution_payload`; a block's payload goes on the topic of the fork digest of the block's epoch | 34 |
| `objectID` | block root | the `hash_tree_root` of the `BeaconBlock` whose bid commits to the payload, 32 bytes | one object per tracked payload | 34 |
| `piecesMetadata` | `ChunkMetadata` | `slot: Slot`, `have: Bitvector[64]`, `request: Bitvector[64]`; SSZ, 24 bytes | announcements and requests are the same message | 34 |
| `pieces` | `PayloadChunk` | `index: ChunkIndex` (`uint8`), `chunk: ByteList[MAX_PAYLOAD_CHUNK_SIZE]`, `chunk_inclusion_proof: Vector[Bytes32, 6]`; SSZ, compressed with Snappy block compression | exactly one chunk per message; verified against `payload_chunks_root` in the bid of a validated block | 34 |
| req/resp | `ExecutionPayloadEnvelopesByRange` v2, `ExecutionPayloadEnvelopesByRoot` v2 | `/eth2/beacon_chain/req/execution_payload_envelopes_by_range/2/` and `/eth2/beacon_chain/req/execution_payload_envelopes_by_root/2/`; response chunks are `ExecutionPayloadEnvelopeWithRoot` (`beacon_block_root`, `envelope`) | the envelope carries no signature and no block root | 34 |

The stacked draft PR #12674 replaces `payload_chunks_root` by a `PayloadChunksDescriptor` and an `envelope_root` in the bid, and reserves a flags byte in `ChunkMetadata` and a kind byte before the message in `piecesMetadata` (Chapter 35, Section 35.13.2).

Table C.21 - EIP-8334 over Waggle, "Bundled Attestation Propagation" (ethereum/EIPs PR #11905, commit `f7f0cfb`; open pull request of a Draft EIP). Specified (draft).

| Element | Name | Content | Notes | Chapter |
|---|---|---|---|---|
| Waggle topic | `beacon_attestation_{subnet_id}` | "a waggle topic with the same name" as each gossipsub attestation topic | the EIP gives no full topic string and does not mention Snappy | 34 |
| `objectID` | slot | the slot as a little-endian `uint64`, 8 bytes | one object per subnet and slot | 34 |
| `piecesMetadata` | `CommitteeAttestationPartsMetadata` | `committee_index`, `available: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE]`, `requests: List[ValidatorIndex, MAX_VALIDATORS_PER_COMMITTEE]`; SSZ | lists of validator indices, not bitmaps; `available` may be sent as a delta | 34 |
| `pieces` | `AttestationBundle` | `committee_index`, `attestation_data`, `attester_indices`, `signatures: List[BLSSignature, MAX_VALIDATORS_PER_COMMITTEE]`; SSZ; at most `MAX_ATTESTATIONS_PER_BUNDLE` = 50 | votes of one committee with the same `attestation_data`; 144 + 104 n bytes for n votes (Chapter 34's arithmetic) | 34 |
| Bridging | `SingleAttestation` on gossipsub | upgraded nodes run both protocols and forward valid votes between the Waggle and gossipsub topics | support negotiated by `/waggle/1.0`; no fork needed | 34 |

Table C.22 - WOOF, EIP-8529 "Fast leanVM Proof Broadcast (WOOF)" by Kamil Salakhiev and Daniel Knopik (Draft, created
2026-11-23, requires EIP-8450; ethereum/EIPs PR #12792 at `d8b7046`, 2026-12-04). Until early December it was a draft on
notes.ethereum.org (fetched 2026-12-02). Proposed.

| Element | Name | Content | Notes | Chapter |
|---|---|---|---|---|
| Waggle topic | `/eth2/{fork_digest}/beacon_aggregate_and_proof/ssz_snappy` | UTF-8 topic ID, 52 bytes with an 8-character fork digest | replaces the gossipsub topic `beacon_aggregate_and_proof`, which nodes MUST NOT use after the fork; an aggregate goes on the topic of the fork digest of the epoch of `aggregate.data.slot` | 34 |
| `objectID` | `AggregateID` | `slot: Slot`, `aggregator_index: ValidatorIndex`, `header_root: Root` (the `hash_tree_root` of the `AggregateHeader`); SSZ, 48 bytes | one object per aggregate; a node keeps the first valid header per slot and aggregator | 34 |
| `piecesMetadata` | `ProofChunkMetadata` | `have: Bitvector[64]`, `request: Bitvector[64]`; SSZ, 16 bytes | no slot field; a node that holds no chunk sends it only to request | 34 |
| `pieces` | `AggregatePiece` | `signed_header: List[SignedAggregateHeader, 1]`, `chunk: ProofChunk`; SSZ, compressed with Snappy block compression | one chunk per message; the header is included for a peer not known to hold it, and SHOULD NOT be otherwise | 34 |
| inside `AggregatePiece` | `ProofChunk` | `index: ChunkIndex` (`uint8`), `chunk: ByteList[MAX_PROOF_CHUNK_SIZE]`, `chunk_inclusion_proof: Vector[Bytes32, 6]` | verified against `proof_chunks_root` in the header; 197 bytes plus the chunk | 34 |
| inside `AggregatePiece` | `SignedAggregateHeader` | `message: AggregateHeader` (`aggregator_index`, `aggregate: Attestation`, `proof_chunks_root: Root`), `signature: XMSSSignature` | replaces `SignedAggregateAndProof`; signed with `DOMAIN_AGGREGATE_AND_PROOF` at the aggregator's leaf for the slot, `compute_xmss_leaf_index(slot, LEAF_OFFSET_AGGREGATE_AND_PROOF)`, which the EIP still names although the `pq` branch removed the slot leaves on 4-5 December 2026; 2,843 bytes for a committee of 2,048 with the EIP's 2,404-byte signature; with the 2,264-byte signature of the `pq` branch, 2,703 bytes for 2,048 and 2,639 for 1,537 (Chapter 34's arithmetic) | 34 |
| req/resp | none | "There is no request/response method for aggregates." (EIP-8529 at `d8b7046`, as in the draft of 2 December) | a node can fetch an aggregate over Waggle until its tracking window ends | 34 |

## C.12 SEACAST

SEACAST is Csaba Kiraly's broadcast design for large objects (Chapter 35). It exists only in its author's specification repository `cskiraly/seacast-spec`, so it is Proposed. The tables follow release v0.12.0 (2026-11-22) of `seacast-lite.md`, and `seacast.md` and `seacast-bindings.md` at `main` `de083e75` (2026-11-26), whose changelog says that no rule changed against v0.12.0.

Table C.23 - SEACAST Lite on gossipsub's wire (`seacast-lite.md` §1-§2, v0.12.0). It adds no protobuf field: chunks are gossipsub messages on one topic, and bitmaps travel as message-ID strings inside existing control fields. Every peer on the topic must run it. Proposed.

| Carried in | Name | Content | Meaning | Chapter |
|---|---|---|---|---|
| gossipsub `Message.data` | `Chunk` | `slot`, `beacon_block_root`, `group` (the group key), `descriptor` (design A only), `index: uint32`, `proof: List[Bytes32, 14]`, `data: ByteList[MAX_SEGMENT_SIZE]`; SSZ, snappy-compressed | one coded or plain chunk with its Merkle proof | 35 |
| message ID | structured ID | `group` (32) ‖ `index` (4, little-endian) ‖ content ID (20) = 56 bytes | lets a node match an announcement to a group and an index | 35 |
| bid (design B) or every chunk (design A) | `SegmentDescriptor` | `version` (2 coded, 1 plain), `hash_id` (0 = SHA-256), `encoding` (1 = snappy before coding), `count`, `segment_size`, `total_length`, `root` | the commitment to the group's N chunks | 35 |
| `IDONTWANT` | `HaveBitmap`, MAGIC `HAVE`, VERSION 1 | `group: Bytes32`, `bits: ByteList[1024]` | a holding: "I hold these chunks" | 35 |
| `IHAVE` | `HaveBitmap` | as above | an offer: "I can send you these" | 35 |
| `IWANT` | `WantIndex`, MAGIC `WANT`, VERSION 1 | `group: Bytes32`, `index: uint32` | an ask for one chunk by index | 35 |

Table C.24 - SEACAST messages (`seacast.md` §2; `seacast-bindings.md` §1.1, §1.2 and §1.4). An encoded message is one kind byte followed by the body's SSZ; chunk bodies are snappy-compressed. The bound is the body's largest uncompressed size. Proposed.

| Kind | Message | Body fields | Bound (bytes) | Chapter |
|---|---|---|---|---|
| `0x01` | JOIN | `object_type`, `fork_digest`, `interest` (ALL, DERIVED, DECLARED), `custody_count`, `duty` (NONE, FORWARD), `colours` | 17 | 35 |
| `0x02` | GRAFT | `object_type`, `family`, `colour`, `direction` (OUT, IN, BOTH), `answer` | 7 | 35 |
| `0x03` | PRUNE | `object_type`, `family`, `colour`, `direction` | 6 | 35 |
| `0x04` | HAVE | `group` (a 35-byte `GroupId`: type, key, index), `flags` (bit 0 offer, bit 1 claim_all, bit 2 complete), `bits` | 1,064 | 35 |
| `0x05` | WANT | `group`, `flags` (bit 0 standing, bit 1 probe), `hops`, `bits` | 1,065 | 35 |
| `0x06` | CHUNK of the payload | `seacast-lite.md`'s `Chunk` | 33,351 (design A), 33,300 (design B) | 35 |
| `0x07` | CHUNK of a cell | `CellChunk`: `group`, `index`, `cell` (2,048 bytes), `proof` (KZG), `header` | 199,091 | 35 |
| `0x08` | EVIDENCE | reserved: none in this version | - | 35 |

Table C.25 - SEACAST bindings (`seacast-bindings.md`, `main` `de083e75`). All Proposed.

| Binding | How SEACAST's messages travel | Chapter |
|---|---|---|
| libp2p stream, `/seacast/2.0.0` | encoded messages in frames on a stream of its own | 35 |
| Waggle (`/waggle/1.0`) | one topic per object type; each message is one `ObjectPieces`: `objectID` = the 35-byte `GroupId` (the one byte `0x00` for JOIN, GRAFT and PRUNE), `piecesMetadata` = the encoded message (for a chunk, its kind byte alone), `pieces` = the compressed chunk body | 34, 35 |
| gossipsub | SEACAST Lite's strings (Table C.23), with flags under version 4 of the strings | 35 |
| gossipsub partial messages | `partsMetadata.available` and `partsMetadata.requests`, `partialMessage`, with extension fields | 35 |
| native QUIC (draft) | one stream per chunk, so that a written chunk can be cancelled by resetting its stream | 35 |

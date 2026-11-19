# Data-availability networking: EIP-4844 blobs, PeerDAS (EIP-7594, Fulu) and what comes after

## 1. Scope

How Ethereum disseminates, samples and retrieves blob data on the consensus-layer (CL) gossip/req-resp network and in the
execution-layer (EL) blob pool: EIP-4844 as shipped (Deneb/Cancun), PeerDAS as shipped (Fulu/Osaka, mainnet 2025-12-03),
BPO forks, measured behaviour, the designs that lost, and what is being built next (cell-level dissemination via gossipsub
partial messages, sparse blobpool, RowDAS, 2D/FullDAS, coding-based broadcast, PQ-safe commitments).
Research date: 2026-11-18. Spec state: `ethereum/consensus-specs` commit `2ea9d96a` (2026-11-17), copies in
`sources/raw/data-availability/`. The Discord-side detail on sparse blobpool, cell-level deltas, eth/71-73 and getBlobs
versions is in `sources/notes/discord-el-networking-blobs-slots.md` (sections 3.3, 3.4, 4.8-4.14) and is not repeated here.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2022-02-25 | EIP-4844 "Shard Blob Transactions" created | `raw/data-availability/eip-4844.md` |
| 2023-09-04 | Danny Ryan posts "PeerDAS -- a simpler DAS approach using battle-tested p2p components" (rows+columns custody, peer sampling, example 32x32 rows/cols, 75 samples/slot) | https://ethresear.ch/t/16541 |
| 2023-11-09 | Francesco D'Amato and Ansgar Dietrichs post SubnetDAS (one subnet per sample) | https://ethresear.ch/t/17169 |
| 2024-01-12 | EIP-7594 PeerDAS created (Ryan, Feist, D'Amato, Wang, Stokes); consensus-specs PR #3574 "[WIP] EIP-7594: PeerDAS protocol" merged 2024-04-04 | `eip-7594.md`; https://github.com/ethereum/consensus-specs/pull/3574 |
| 2024-01-30 | "From 4844 to Danksharding: a path to scaling Ethereum DA" (fradamt): Stage 0 4844, Stage 1 1D PeerDAS, Stage 2 2D PeerDAS / full Danksharding | https://ethresear.ch/t/18046 |
| 2024-02-20 | Codex team: "Scalability limitations of Kademlia DHTs when Enabling DAS" (DHT seeding too slow) | https://ethresear.ch/t/18732, arXiv 2402.09993 |
| 2024-03-12 | LossyDAS / IncrementalDAS / DiDAS (Codex) | https://ethresear.ch/t/18963 |
| 2024-03-13 | Deneb/Cancun on mainnet (epoch 269568): blobs, target 3 / max 6 | `consensus-specs/configs/mainnet.yaml` |
| 2024-05-12 | FullDAS (Kiraly, Bautista-Gomez, Ryajov): 32 MB blocks, liteDAS, topic routing, 2D | https://ethresear.ch/t/19529 |
| 2025-01-07 | potuz: RLNC for block/blob broadcast | https://ethresear.ch/t/21370 |
| 2025-02-10 | GossipSub batch publishing (Codex) | https://ethresear.ch/t/21713 |
| 2025-02-28 | EIP-7892 Blob Parameter Only hardforks created | `eip-7892.md` |
| 2025-03-10 | "Doubling the blob count with Gossipsub v2.0" (Pop, Nishant, Chirag) | https://ethresear.ch/t/21893 |
| 2025-03-21..28 | consensus-specs PR #4183 "Add Distributed Blob Publishing to Fulu networking spec" (getBlobsV2 -> publish columns) | https://github.com/ethereum/consensus-specs/pull/4183 |
| 2025-04-14 | ProbeLab: theoretical blob hit rate in EL mempool (81.91 % public and pre-slot) | https://ethresear.ch/t/22147 |
| 2025-05-07 | Electra/Prague on mainnet (epoch 364032), EIP-7691: target 6 / max 9 | `mainnet.yaml`, `eip-7691.md` |
| 2025-05-13 | Kiraly: "Is Data Available in the EL Mempool?" | https://ethresear.ch/t/22329 |
| 2025-05-27 | ProbeLab: empirical getBlobsV1 hit rate 76.6 % | https://ethresear.ch/t/22475 |
| 2025-06-25 | libp2p specs PR #685 "Gossipsub: Partial Message Extension" opened (Munizaga); merged 2026-02-26 | https://github.com/libp2p/specs/pull/685 |
| 2025-07-17 | Wagner and D'Amato: "Revisiting Secure DAS in One and Two Dimensions" | https://ethresear.ch/t/22762 |
| 2025-07-30..08-05 | consensus-specs PR #4477 "Increase BALANCE_PER_ADDITIONAL_CUSTODY_GROUP from 32 to 128 ETH" closed unmerged | https://github.com/ethereum/consensus-specs/pull/4477 |
| 2025-09-03 | consensus-specs PR #4558 "Add Cell Dissemination via Partial Message Specification" opened; merged 2026-03-25; ethresear.ch post by Marco Munizaga same day | https://github.com/ethereum/consensus-specs/pull/4558, https://ethresear.ch/t/23017 |
| 2025-10-13..14 | PR #4650 "Ensure data column sidecars respect the blob limit" | https://github.com/ethereum/consensus-specs/pull/4650 |
| 2025-10-29 | EIP-8070 "eth/72 - Sparse Blobpool" created | `eip-8070.md` |
| 2025-12-03 | Fulu/Osaka (Fusaka) on mainnet, epoch 411392: PeerDAS live, blob params unchanged (6/9) | `mainnet.yaml`; MigaLabs https://ethresear.ch/t/23853 |
| 2025-12-09 | BPO1, epoch 412672: `MAX_BLOBS_PER_BLOCK: 15` | `mainnet.yaml` `BLOB_SCHEDULE` |
| 2026-01-05 | Chainbound: "Block & Blob Propagation with PeerDAS" (Xatu data, mainnet BPO1 and Hoodi BPO2) | https://ethresear.ch/t/23801 |
| 2026-01-07 | BPO2, epoch 419072: `MAX_BLOBS_PER_BLOCK: 21` | `mainnet.yaml` |
| 2026-01-15 | MigaLabs: "Blob Analysis after Fusaka and BPO Updates" (recommends no further BPO) | https://ethresear.ch/t/23853 |
| 2026-01-28..30 | PR #4875 "Move KZG commitments to the bid" (Gloas/ePBS): `DataColumnSidecar` loses commitments, header and inclusion proof | https://github.com/ethereum/consensus-specs/pull/4875 |
| 2026-02-25 | Blob streaming (QED, fradamt, Julian): ticketed ahead-of-time blob lane | https://ethresear.ch/t/24202 |
| 2026-04-20..24 | blob-devnet-0 run in partial-messages-only mode; Lighthouse merges cell-level deltas into `unstable` (2026-04-24); PR #5141 removes `PartialDataColumnHeader` for Gloas (merged 2026-04-24) | `discord/archive/cell-level-deltas.md` 2026-04-20..24 |
| 2026-05-08..09 | PR #5226 "Split out partial columns feature" into `specs/fulu/partial-columns/` | https://github.com/ethereum/consensus-specs/pull/5226 |
| 2026-07-29 | PR #5398 removes the KZG specification from consensus-specs; functions now referenced in `ethereum/cryptography-specs` (EthLib, Lean) | `raw/data-availability/cryptography-specs-kzg-README.md` |
| 2026-08-18 | "Formally Verified Security for PQ-DAS" (Wagner), Lean proof of the leanDA core | https://ethresear.ch/t/25746 |
| 2026-08-20 | Lighthouse: Gloas partial columns merged; partials to be enabled by default on mainnet in next release | `cell-level-deltas.md` 2026-08-20 |
| 2026-09-01 | EIP-8408 "eth/73 - Indexed Cell Requests" created (Draft) | `eip-8408.md` |
| 2026-09-12 | RowDAS (EIP-8371) post: "Proposed for Inclusion (PFI) in Hegotá" | https://ethresear.ch/t/25897 |
| 2026-09-29 | Prysm: partial data columns default-on for Fulu and Gloas merged to develop | `cell-level-deltas.md` 2026-09-29 |
| 2026-09-30 | "LeanDA: Design and Benchmark" (Meng, Wagner, Kadianakis, Risitano) - first post timestamp in the raw dump; the search index lists topic creation 2026-08-06 | https://ethresear.ch/t/25642 |
| 2026-10-27..28 | PR #5765 "Bind column sidecars to the block in Fulu `is_data_available`" | https://github.com/ethereum/consensus-specs/pull/5765 |
| 2026-11-01 | EIP-8070 Last Call deadline | `eip-8070.md` front matter |
| 2026-11-16 | PR #5835 "Restore Gloas partial message group ID version byte" (`0x01`) | https://github.com/ethereum/consensus-specs/pull/5835 |

## 3. How it works

### 3.1 Why data availability is a networking problem

- The availability problem: a rollup (or anyone reconstructing L2 state / fraud-proving) needs the data a block commits to to have
  been *published*, not just committed. A block producer can publish a header with commitments and withhold the data. Validity
  proofs and signatures cannot show that bytes were published; only receiving the bytes (or enough of them) can. So "is the data
  available?" is answered by the network, and each node's fork choice must refuse blocks whose data it cannot obtain
  (`is_data_available` in fork choice, `specs/fulu/fork-choice.md`).
- "Download everything" (EIP-4844 as shipped) makes every node's bandwidth the throughput cap: per-node load grows linearly with
  blob count. EIP-4844's own security section: max blob payload ~0.75 MB per block, "40% larger than the theoretical maximum
  size of a block today (30M gas / 16 gas per calldata byte = 1.875M bytes)" (`eip-4844.md`, Security Considerations).
- DAS: extend the data with an erasure code of rate 1/2 so that **any 50 %** of the extended data recovers all of it. A producer
  that wants the data to be unrecoverable must withhold **more than 50 %**. A node that downloads `k` uniformly random distinct
  units out of `m` is fooled only if all `k` fall in the released < 50 %. With PeerDAS mainnet values (`m = 128` custody groups,
  `k = SAMPLES_PER_SLOT = 8`, adversary releases 63 of 128):
  `P = C(63,8)/C(128,8) = 0.0027` (computed here; ~ (63/128)^8). For `k = 16`: `3.9e-6`; `k = 32`: `6.2e-13`.
  One node alone is thus only ~99.7 % safe; the security comes from many nodes: to make the data look available to a fraction
  `epsilon` of `n` nodes the adversary must satisfy all their (pseudo-random, independent) queries while keeping < 50 % released.
- EIP-7594 Security Considerations gives the bound (formula in an SVG; prose: first term = ways to choose the `n*epsilon` nodes to
  trick, second = ways to choose a maximal non-reconstructable subset of samples, third = probability all chosen nodes' queries
  fall in it) and, for mainnet parameters and 10,000 nodes:

  | epsilon | target nodes | upper bound on P |
  |---|---|---|
  | 0.01 | 100 | 1 |
  | 0.02 | 200 | 10^-20.04 |
  | 0.03 | 300 | 10^-101.55 |
  | 0.04 | 400 | 10^-198.24 |
  | 0.05 | 500 | 10^-306.34 |

  (`eip-7594.md`). I.e. an attacker can fool ~1 % of nodes but not 2 %.
- Caveat that shaped Fulu (SubnetDAS post, https://ethresear.ch/t/17169): when samples are fetched by *joining subnets*, queries
  are public and linkable, so an attacker can target a specific node by publishing exactly its columns. This does not threaten
  the chain-wide availability guarantee (rollup safety), but weakens a single full node's safety; accepted as the price of a
  simple intermediate design. PeerDAS custody is even a public deterministic function of node-id (`das-core.md`
  "Public, deterministic selection").

### 3.2 EIP-4844 as shipped (Deneb/Cancun, 2024-03-13)

Sizes and constants (`eip-4844.md`, `presets/mainnet/deneb.yaml`):
- `BYTES_PER_FIELD_ELEMENT = 32`, `FIELD_ELEMENTS_PER_BLOB = 4096` -> blob = 131,072 bytes (128 KiB). `GAS_PER_BLOB = 2**17`.
- Commitment and proof: KZG on BLS12-381, 48 bytes each; versioned hash = `0x01 || sha256(commitment)[1:]` in the tx.
- Throughput at launch: `TARGET_BLOB_GAS_PER_BLOCK = 393216` (3 blobs, 0.375 MB), `MAX_BLOB_GAS_PER_BLOCK = 786432` (6 blobs,
  0.75 MB). "These small initial limits are intended to minimize the strain on the network" (EIP-4844 Rationale/Throughput).
- `MAX_BLOB_COMMITMENTS_PER_BLOCK = 4096` (SSZ list bound, not a usage limit); `KZG_COMMITMENT_INCLUSION_PROOF_DEPTH = 17`
  (= 4 + 1 + 12) (`presets/mainnet/deneb.yaml`).

EL blob pool (EIP-4844 "Networking"):
- Two representations. In `PooledTransactions` responses the tx is wrapped: `rlp([tx_payload_body, blobs, commitments, proofs])`.
  In `BlockBodies` (and in the block) only the tx without blobs is present. Blobs never enter the EL block; there is "only
  one-way convertibility" (Backwards Compatibility, "Blob non-accessibility").
- Receiving node MUST check counts match, `kzg_to_versioned_hash(commitments[i]) == blob_versioned_hashes[i]`, and verify the
  proofs (batchable via `verify_blob_kzg_proof_batch`).
- "Nodes MUST NOT automatically broadcast blob transactions to their peers. Instead, those transactions are only announced using
  `NewPooledTransactionHashes` messages, and can then be manually requested via `GetPooledTransactions`." Reason: mempool DoS;
  announce-only lets the receiver "control over which and how many transactions to receive"; EIP-5793 adds type and size to
  announcements; recommends a 1.1x blob-base-fee bump for replacement (EIP-4844 "Mempool issues").

CL blob sidecars (`specs/deneb/p2p-interface.md`, copy `raw/data-availability/spec-deneb-p2p-interface.md`):
- `BlobSidecar { index: BlobIndex, blob: Blob, kzg_commitment: KZGCommitment, kzg_proof: KZGProof,
  signed_block_header: SignedBeaconBlockHeader, kzg_commitment_inclusion_proof: KZGCommitmentInclusionProof }` (17 x 32-byte
  Merkle branch proving the commitment is in `BeaconBlockBody.blob_kzg_commitments`).
- Gossip topics `blob_sidecar_{subnet_id}`, `subnet_id = blob index % BLOB_SIDECAR_SUBNET_COUNT`; `BLOB_SIDECAR_SUBNET_COUNT = 6`
  (Deneb), `BLOB_SIDECAR_SUBNET_COUNT_ELECTRA = 9` (`configs/mainnet.yaml`). Every node subscribes to all of them (no DAS):
  "used solely for propagating new blob sidecars to all nodes on the networks".
- Validation (`validate_blob_sidecar_gossip`): IGNORE if not first for `(slot, proposer_index, index)`; REJECT if
  `index >= MAX_BLOBS_PER_BLOCK`, wrong subnet; IGNORE future slot / finalized slot / unknown parent; REJECT bad parent,
  bad proposer signature on the header, slot not above parent, finalized checkpoint not ancestor, invalid inclusion proof,
  invalid `verify_blob_kzg_proof`, wrong expected proposer. The header signature plus inclusion proof let a node validate a
  sidecar *without having the block* - this is what lets sidecars travel in parallel with the block.
- Req/resp: `BlobSidecarsByRange v1` (`/eth2/beacon_chain/req/blob_sidecars_by_range/1/`, request `(start_slot, count)`) and
  `BlobSidecarsByRoot v1` (list of `BlobIdentifier(block_root, index)`); `MAX_REQUEST_BLOCKS_DENEB = 128`.
- Retention: `MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS = 4096` epochs (~18 days); serve range
  `[max(current_epoch - 4096, DENEB_FORK_EPOCH), current_epoch]`. EIP-4844: "around 18 days, a much shorter delay compared to
  proposed ... one-year rotation times for execution payload history".
- getBlobs (added post-Cancun, `engine_getBlobsV1`, `execution-apis/src/engine/cancun.md`): CL asks its EL for blobs by versioned
  hash; returns `BlobAndProofV1` or `null` per item; MUST support >= 128 hashes; timeout 1 s. Deneb p2p: "Honest nodes SHOULD
  query `engine_getBlobsV1` as soon as they receive a valid gossip block that contains data, and import the returned blobs", and
  MUST then publish the sidecars on gossip and update the anti-equivocation cache (consensus-specs PR #3864, 2024-08 to 2024-10).
- Why a sidecar and not inside the block (Deneb p2p FAQ): "forward compatibility for further data increases by black-boxing
  `is_data_available()`: with full sharding `is_data_available()` can be replaced by data-availability-sampling (DAS) thus
  avoiding all blobs being downloaded by all beacon nodes". Also: blobs propagate on separate topics in parallel with the block.
- Electra (EIP-7691, mainnet 2025-05-07): `MAX_BLOBS_PER_BLOCK_ELECTRA = 9`, `TARGET_BLOBS_PER_BLOCK_ELECTRA = 6`,
  `BLOB_BASE_FEE_UPDATE_FRACTION_PRAGUE = 5007716`. Rationale cites mainnet monitoring after Dencun and "analysis on messages in
  gossipsub indicate that the inclusion of `IDONTWANT` messages could bring us a significant bandwidth savings" (`eip-7691.md`).

### 3.3 Erasure coding, cells, columns and KZG cell proofs (Fulu)

Constants (`specs/fulu/das-core.md`, `presets/mainnet/fulu.yaml`):
- `FIELD_ELEMENTS_PER_EXT_BLOB = 2 * FIELD_ELEMENTS_PER_BLOB = 8192` (Reed-Solomon rate 1/2, one dimension, "horizontal").
- `FIELD_ELEMENTS_PER_CELL = 64` -> a `Cell` is 64 x 32 = **2048 bytes**; `CELLS_PER_EXT_BLOB = 8192 / 64 = 128`.
- `NUMBER_OF_COLUMNS = CELLS_PER_EXT_BLOB = 128`. Extended blob = 128 cells = 256 KiB (2x the 128 KiB blob).
- Matrix: row = one blob plus its extension; column `j` = cell `j` of every blob in the block. "Each row containing a `Blob` and
  its corresponding extension" (das-core "Extended data"). Any 64 of a row's 128 cells recover the row
  (`recover_cells_and_kzg_proofs`, "given at least half of its cells").
- Each cell has its own 48-byte KZG proof against the *blob's* commitment ("The unit of extended blob data that has its own
  `KZGProof`"). Cell proofs are computed with the Feist-Khovratovich amortized method (FK20), batch-verified with the
  "universal verification equation"; recovery uses the FFT erasure-recovery method (`raw/data-availability/cryptography-specs-kzg-README.md`).
  KZG's linearity is what makes the extension self-verifying: an extension cell verifies against the same commitment, so a
  node that reconstructs can re-publish cells others can verify without trusting it.
- KZG specification location: removed from consensus-specs by PR #5398 on 2026-07-29; specs now point to
  `ethereum/cryptography-specs` (EthLib, Lean). EthLib's README notes no one has settled which text is normative; EIP-7594 pins
  consensus-specs commit `9d377fd5`; little- vs big-endian field-element decoding differs between old and new text
  (`cryptography-specs-kzg-README.md`).
- Who computes cell proofs: the blob transaction *sender*. EIP-7594 changes the pool wrapper to
  `rlp([tx_payload_body, wrapper_version, blobs, commitments, cell_proofs])`, `wrapper_version = 1`,
  `cell_proofs` = `CELLS_PER_EXT_BLOB` (128) proofs per blob including extension cells; blobs are sent unextended. Reason:
  "computing the cell proofs for a blob is an expensive operation, which a block producer would have to repeat for many blobs.
  Since proof verification is much cheaper than proof computation, and the proof size is negligible compared to cell size, we
  instead require blob transaction senders to compute the proofs themselves" (`eip-7594.md`, Networking). Also: limit of
  **6 blobs per transaction** (EIP-7594 Specification). Consequence noted on Discord: presigned old-format 4844 txs stopped
  propagating after Osaka ("unexpected eip-4844 sidecar after osaka"; `data-availability-sampling.md` 2025-11-17).
- Engine API: `engine_getPayloadV5` returns `BlobsBundleV2` whose `proofs` are `CELLS_PER_EXT_BLOB * len(blobs)` cell proofs;
  `engine_getBlobsV2` returns `BlobAndProofV2 { blob, proofs[128] }` and is all-or-nothing ("MUST return `null` in case of any
  missing or older version blobs"); timeout 1 s; >= 128 hashes (`raw/data-availability/engine-osaka.md`). `engine_getBlobsV3`
  (also Osaka document) is the partial variant returning `null` only at missing positions. `engine_getBlobsV4` (Amsterdam
  document) returns cells: params `versioned_blob_hashes`, `indices_bitarray` (16 bytes); result `BlobCellsAndProofsV1`
  with `null` for missing cells (`engine-amsterdam.md`; EIP-8070 lists a 500 ms timeout, the execution-apis text says 1 s).
- `DataColumnSidecar` (Fulu): `{ index: ColumnIndex, column: DataColumn (List[Cell, 4096]), kzg_commitments: BlobKZGCommitments,
  kzg_proofs: KZGProofs, signed_block_header, kzg_commitments_inclusion_proof: KZGCommitmentsInclusionProof }`;
  `KZG_COMMITMENTS_INCLUSION_PROOF_DEPTH = 4` (proof for the whole commitments list, not per commitment).
  Size per column, ignoring header/commitments/SSZ offsets: `b * (2048 + 48)` bytes for `b` blobs: 9 blobs 18.9 KB,
  15 blobs 31.4 KB, 21 blobs 44.0 KB, 48 blobs 100.6 KB, 72 blobs 150.9 KB (computed here). Each sidecar also repeats all `b`
  commitments (48 B each), the signed header and the 4-hash proof.
- The proposer computes cells from the blobs (`kzg.compute_cells`, no proof computation thanks to the bundle) and builds
  128 sidecars via `get_data_column_sidecars_from_block` (`specs/fulu/validator.md`).

### 3.4 Custody groups, column subnets, sampling (Fulu)

Parameters (`das-core.md`, `fulu/p2p-interface.md`, `fulu/validator.md`, `configs/mainnet.yaml`):

| Name | Value | Meaning |
|---|---|---|
| `NUMBER_OF_COLUMNS` | 128 | columns in extended matrix (preset) |
| `NUMBER_OF_CUSTODY_GROUPS` | 128 | custody groups; columns per group = 128/128 = 1 on mainnet |
| `DATA_COLUMN_SIDECAR_SUBNET_COUNT` | 128 | gossip topics `data_column_sidecar_{subnet_id}`, `subnet_id = column_index % 128` |
| `CUSTODY_REQUIREMENT` | 4 | min groups a node custodies and serves |
| `SAMPLES_PER_SLOT` | 8 | min groups a node samples per slot |
| `VALIDATOR_CUSTODY_REQUIREMENT` | 8 | min groups for a node with >= 1 validator attached |
| `BALANCE_PER_ADDITIONAL_CUSTODY_GROUP` | 32 ETH (32 * 10**9 Gwei) | one extra group per 32 ETH effective balance attached |
| `MIN_EPOCHS_FOR_DATA_COLUMN_SIDECARS_REQUESTS` | 4096 | ~18 days serve/retention window |
| `MAX_REQUEST_BLOCKS_DENEB` | 128 | per-request blocks bound; max sidecars per request = 128 * 128 = 16,384 |

- Custody assignment: `get_custody_groups(node_id, custody_group_count)` hashes `node_id, node_id+1, ...` with SHA-256, takes
  the first 8 bytes mod 128, skips duplicates, returns sorted groups. Increasing the count *extends* the list, so a peer that
  does not know your count can still assume the first `CUSTODY_REQUIREMENT` groups (das-core "Public, deterministic
  selection"). `compute_columns_for_custody_group(g)` = `[128*i + g for i in range(columns_per_group)]`.
- The count is advertised in the ENR key `cgc` (uint64 big-endian, no leading zeros; MUST be added once `FULU_FORK_EPOCH` is
  set) and in `MetaData v3` field `custody_group_count`; clients MAY reject peers with `cgc < CUSTODY_REQUIREMENT`
  (`fulu/p2p-interface.md`). Discovery thus lets a node find peers covering every column; peer scoring: "a node knows exactly
  what a peer should be able to respond to ... may downscore or disconnect".
- Custody sampling: each slot a node downloads `sampling_size = max(SAMPLES_PER_SLOT, custody_group_count)` groups from
  `get_custody_groups(node_id, sampling_size)`; custody groups are a subset of sampled groups; "Sampling is considered
  successful if the node manages to retrieve all selected columns" (das-core "Custody sampling"). A plain full node therefore
  custodies 4 and samples 8 columns = 8/128 = 1/16 of the extended data = 1/8 of the raw blob data. Sampling is done by
  subscribing to the 8 column subnets (subnet sampling); there is no separate peer-sampling step in the Fulu spec (see 4.5).
- Validator custody: `get_validators_custody_requirement` = `min(max(total_node_balance // 32 ETH, 8), 128)` using the latest
  finalized state. A node with >= 4096 ETH attached custodies all 128 (supernode). Increases are advertised immediately (MAY
  backfill); decreases are NOT advertised: the node keeps the highest `cgc`, persisting across restarts. `earliest_available_slot`
  in `Status v2` reflects when cgc changed (`fulu/validator.md`).
- Supernode: subscribes to all 128 subnets, custodies everything, performs reconstruction and cross-seeding. "In order to
  reconstruct missing data, there must be at least one supernode on the network ... there are expected to be many (hundreds)
  of supernodes on mainnet" (`fulu/p2p-interface.md` "Supernodes"). RowDAS post (2026-09-12) estimates "2000+ such high-custody
  nodes".
- Bandwidth for a default full node (8 columns, ignoring overheads and gossip amplification): 9 blobs 151 KB/slot, 15 blobs
  252 KB, 21 blobs 352 KB, 72 blobs 1.21 MB vs full extended matrix 2.36 MB / 3.93 MB / 5.51 MB / 18.9 MB (computed here from
  the constants). EIP-7594: "1/8 of the total data ... which can in the future be decreased to 1/16 or even 1/32 by reducing the
  size of samples (increasing the number of columns)".

### 3.5 Column gossip validation, reconstruction, distributed publishing (Fulu)

- `validate_data_column_sidecar_gossip` (`fulu/p2p-interface.md`): IGNORE if not first for `(slot, proposer_index, index)`;
  REJECT if `verify_data_column_sidecar` fails (index >= 128, zero commitments, more commitments than
  `get_blob_parameters(epoch).max_blobs_per_block`, column/proof length != commitments length), wrong subnet; IGNORE future /
  finalized / unknown parent; REJECT bad parent, bad header signature, slot not above parent, finalized checkpoint not an
  ancestor, bad inclusion proof, bad `verify_cell_kzg_proof_batch`, wrong proposer. Clients may cache the inclusion-proof check
  per `(kzg_commitments, inclusion_proof, signed_block_header)` since all 128 sidecars share it.
- Reconstruction and cross-seeding (das-core): with >= 50 % of columns a node SHOULD reconstruct via `recover_matrix`; MAY
  delay with a random delay to desynchronize CPU load; MUST expose reconstructed columns as if received, MUST send them to mesh
  peers on subnets it is subscribed to, SHOULD announce them via gossip emission (IHAVE) on others, MAY then delete
  non-custody columns. Open PR #4657 (2025-10-15, open) "Only require nodes to publish custody columns from reconstruction".
- Distributed blob publishing (PR #4183): "Honest nodes SHOULD query `engine_getBlobsV2` as soon as they receive a valid
  `beacon_block` or `data_column_sidecar` from gossip. If ALL blobs matching `kzg_commitments` are retrieved, they should
  convert the response to data columns", skip KZG verification of EL-sourced blobs, and publish the columns on subnets they
  are subscribed to, updating the anti-equivocation cache. Purpose: "increase the likelihood of incorporating and attesting to
  the last block when its proposer is not able to publish data columns on time". `get_data_column_sidecars_from_column_sidecar`
  rebuilds all 128 sidecars from any one received sidecar plus local cells/proofs.
- Fork choice: `is_data_available(beacon_block_root)` retrieves the sidecars to sample and checks
  `hash_tree_root(signed_block_header.message) == beacon_block_root` (added by PR #5765, Oct 2026), structure, inclusion proof
  and KZG proofs (`fulu/fork-choice.md`).

### 3.6 Req/resp and sync of columns (Fulu)

- `DataColumnSidecarsByRange v1` (`/eth2/beacon_chain/req/data_column_sidecars_by_range/1/`): request
  `(start_slot, count, columns: List[ColumnIndex, 128])`; response at most `count * 128` sidecars in `(slot, column_index)`
  order; MUST include all requested sidecars of each block it includes any of; serve range
  `[max(current_epoch - 4096, FULU_FORK_EPOCH), current_epoch]`; unable peers respond `3: ResourceUnavailable` and may be
  descored. Checkpoint-synced nodes MUST backfill columns over that range.
- `DataColumnSidecarsByRoot v1`: request `List[DataColumnsByRootIdentifier(block_root, columns), MAX_REQUEST_BLOCKS_DENEB]`;
  at most 16,384 sidecars.
- `Status v2` adds `earliest_available_slot` (the result of a June 2025 breakout: nodes that raise `cgc` advertise it
  immediately and say from which slot they can serve, so peers do not downscore them; `data-availability-sampling.md`
  2025-06-10). Prysm's Kasey proposed per-column `AvailableColumns { minimum_slot, columns: Bitvector[128] }` in Status
  (2025-06-11, not adopted).
- `BlobSidecarsByRange/ByRoot v1` deprecated as of `FULU_FORK_EPOCH + MIN_EPOCHS_FOR_BLOB_SIDECARS_REQUESTS`;
  `blob_sidecar_{subnet_id}` deprecated at Fulu.
- `BeaconBlocksByHead v1` (new in this spec version, walks ancestry of a root) is in the Fulu file at this commit.

### 3.7 BPO forks (EIP-7892) and blob schedule

- Blob parameters move into config: CL `BLOB_SCHEDULE: [{EPOCH, MAX_BLOBS_PER_BLOCK}]`; EL `blobSchedule` per fork with
  `target`, `max`, `baseFeeUpdateFraction` and `bpo<N>Time` (`eip-7892.md`). `get_blob_parameters(epoch)` returns the latest
  entry <= epoch, else Electra's 9 (`fulu/beacon-chain.md`).
- Network separation: from Fulu `compute_fork_digest` XORs the base digest with
  `sha256(uint_to_bytes(blob_parameters.epoch) + uint_to_bytes(max_blobs_per_block))` and truncates to 4 bytes, so every BPO
  changes gossip topic names and req/resp contexts; ENR `eth2.next_fork_epoch` counts BPO forks, new ENR key `nfd` (next fork
  digest); mismatch MUST NOT cause disconnect before the boundary (`fulu/p2p-interface.md`).
- Mainnet schedule: Electra 6/9; Fulu 2025-12-03 unchanged; BPO1 epoch 412672 (2025-12-09) max 15; BPO2 epoch 419072
  (2026-01-07) max 21 (`configs/mainnet.yaml`). Targets are EL-side; Chainbound's study uses (10, 15) and (14, 21)
  (https://ethresear.ch/t/23801), matching the EIP-7892 example values (bpo1 10/15, fraction 8346193; bpo2 14/21, fraction
  11684671), but MigaLabs writes BPO1 "Target blobs increased from 6 to 12" (https://ethresear.ch/t/23853) - see 9.
- EIP-7918 (Final, in Fusaka) bounds the blob base fee by execution cost; economic, not networking (`eip-7918.md`).
- EIP-8198 feature (quick slots) replaces the epoch-based window with `MIN_BLOB_DATA_RETENTION_MS = 1572864000` ms
  (= 4096 * 32 * 12,000 ms, ~18 days) so retention stays constant in wall time if slot length changes
  (`specs/_features/eip8198/p2p-interface.md`).

### 3.8 Gloas (ePBS, EIP-7732) changes to columns

- Commitments move to the builder bid: `block.body.signed_execution_payload_bid.message.blob_kzg_commitments` (PR #4875).
- `DataColumnSidecar` becomes `{ index, column, kzg_proofs, slot, beacon_block_root }` (no commitments, no header, no
  inclusion proof). Anti-equivocation key becomes `(beacon_block_root, index)`. Gossip validation needs the block: IGNORE if the
  block is unseen (MAY queue; "SHOULD queue at least one sidecar per peer per subnet"), REJECT if `slot` mismatches. "If the
  sidecar fails deferred validation, its forwarding peers MUST be downscored retroactively. If validation succeeds, the client
  MUST re-broadcast the sidecar" (`gloas/p2p-interface.md`). The `slot` field exists so a node can cache a sidecar that
  arrives before its block (potuz, `cell-level-deltas.md` 2026-04-21).
- Message-size bound: `compute_max_data_column_sidecar_size()` uses the largest `MAX_BLOBS_PER_BLOCK` in the schedule; SSZ
  progressive lists (EIP-7688).
- Timing (as summarized on Discord, not normative): block at t=0, attestation deadline at 4 s, builder reveals payload envelope
  and columns ~4-6 s, PTC checks `blob_data_available` by ~8 s - availability leaves the attestation critical path
  (`cell-level-deltas.md` 2026-06-25; EIP-7732 text quoted there).

### 3.9 Cell-level dissemination: gossipsub Partial Messages (spec'd for Fulu and Gloas, deployed opt-in / rolling default-on)

libp2p side (`raw/data-availability/libp2p-gossipsub-partial-messages.md`, libp2p/specs PR #685 merged 2026-02-26; authors
Munizaga, Rao, jxs, Kiraly):
- Terms: Full Message, Message Part (smallest verifiable part), Partial Message (one or more parts), Group ID (identifies the
  full message without knowing it), Parts Metadata (what a peer has/wants), Eager Data.
- `SubOpts` gains `requestsPartial` and `supportsSendingPartial`; same mesh as full messages; a peer that did not request
  partials gets full messages; partials replace IHAVE/IWANT gossip for such peers. Rollout: first deploy support without
  requesting, then request.
- Motivation numbers (spec text): node lacks *all* blobs in ~38 % of cases but "almost always has all but one"; with 32 cells per
  column and one missing, 2 KiB instead of 64 KiB per column, ~500 KiB/slot saved across 8 columns.

Consensus side (`specs/fulu/partial-columns/p2p-interface.md`, PR #4558 merged 2026-03-25, split out by #5226):
- `CellsBitList` (BitList, limit 4096, one bit per blob); `PartialDataColumnSidecar { cells_present_bitmap, partial_column,
  kzg_proofs, header: OptionalPartialDataColumnHeader }`; `PartialDataColumnHeader { kzg_commitments, signed_block_header,
  kzg_commitments_inclusion_proof }`; `PartialDataColumnGroupID { beacon_block_root }`, sent as `0x00 || ssz`. Column index is
  implied by the topic.
- Parts metadata `PartialDataColumnPartsMetadata { available, requests }`: 2 bits per cell, `00` neither, `01` wants,
  `1X` has and will provide.
- Validation in two parts: header (once per block, then reused across all subnets) and cells (bitmap length must equal
  number of commitments; batch KZG verification). Receivers MAY compare against local copies.
- Pull by default: "a client explicitly requests missing parts"; clients MAY eagerly push, SHOULD eagerly push the header,
  SHOULD NOT eagerly push cells when proposing (opt-in flag), but a proposer with private blobs SHOULD push those cells.
  Scoring: report first-message-delivery on novel data, rate-limit the reward so one-cell-at-a-time does not score better.
  Backward compatibility: once a full column can be built, forward the full `DataColumnSidecar` to peers that did not
  request partials.
- Gloas version (`specs/gloas/partial-columns/p2p-interface.md`): header removed (commitments come from the block's bid);
  `PartialDataColumnGroupID { beacon_block_root, slot }` with version byte `0x01` (restored by PR #5835, 2026-11-16);
  REJECT empty messages; IGNORE until block seen. Discord: Gloas also drops proposer eager pushing of cells (aarsh,
  `cell-level-deltas.md` 2026-05).
- EL support for building the "available" bitmap fast: `hasBlobs` in geth (PR 34859, merged per Discord 2026-05), getBlobsV3
  partial responses; details in `discord-el-networking-blobs-slots.md` 4.13.
- Deployment (Discord): Lighthouse `unstable` 2026-04-24, default on Hoodi/Sepolia 2026-06-22, mainnet default planned for
  next release (2026-08-20); Prysm default-on merged to develop 2026-09-29; Teku behind (2026-09-04). ~150 of ~2000 Hoodi
  nodes had partials enabled (2026-07-09). See `discord-el-networking-blobs-slots.md` 4.12.

### 3.10 EL blob pool after Fusaka, and the sparse blobpool (EIP-8070, Last Call)

- Today (eth/68-71): full replication of every blob tx to every EL node that accepts it; announce-then-fetch. The CL pulls blobs
  via getBlobs; the EL pool therefore pre-propagates most blob data off the critical path (sec. 5 hit rates).
- EIP-8070 (`eip-8070.md`, status Last Call, deadline 2026-11-01): new `eth/72`:
  - `NewPooledTransactionHashes (0x08)` gains `cell_mask: B_16` (128-bit bitmap of columns the announcer has for all type-3 txs
    in the message).
  - `PooledTransactions (0x0a)` elides blobs: `blobs` encoded as `0xc0`; commitments and cell proofs still sent.
  - New `GetCells (0x14)`: `[[hash...], cell_mask]`; `Cells (0x15)`: `[[hash...], cells: [[B_2048...]...], cell_mask]`.
  - Per new type-3 tx, a node is a *provider* with probability `p = 0.15` (fetches all cells, announces all-ones mask) or a
    *sampler* (fetches tx body, waits for >= 2 provider announcements, fetches its CL custody columns plus `C_extra = 1`
    random column from providers as "sampling noise").
  - Builders SHOULD act as providers with `p = 1.0` for txs they will include.
  - Engine API: `engine_forkchoiceUpdatedV4` gains `custodyColumns` (16-byte bitarray) so EL sampling = CL custody;
    `engine_getBlobsV4` returns cells.
  - Numbers: mesh/peer degree `D = 50`; with `p = 0.15`, `P(>= 3 of 50 peers are providers) = 0.985811`,
    `P(0 providers) = 0.000296`; reconstruction from ~47 samplers covers >= 64 distinct columns with > 99.99 %; average
    bandwidth ratio vs full pool `0.15 + 0.85/8 ~ 0.25` (the abstract says "8 out of 64 cells", i.e. counted against
    unextended data). Motivation figure: on Fusaka devnet-5 at 22/33 and 48/72 blobs, EL average download was ~4-5x the CL's.
- EIP-8408 (`eth/73`, Draft, 2026-09-01): indexed per-tx masks for `GetCells/Cells` (<= 64 hashes, <= 64 masks); motivated by
  synthetic traces, but "92 scheduling batches contained zero fragmented batches" in a devnet observation, so explicitly a
  conditional optimization.
- Discord status and objections: `discord-el-networking-blobs-slots.md` 3.3, 4.8, 4.9.

## 4. Decision records

### 4.1 Blobs as sidecars, not in the block
- *Decision:* blob data travels on separate `blob_sidecar_{subnet_id}` topics (later column topics), each sidecar
  self-authenticating via signed header + inclusion proof; the block carries only commitments.
- *Options:* blobs inside `BeaconBlock`/payload; sidecars.
- *Why:* "forward compatibility for further data increases by black-boxing `is_data_available()`" so DAS can replace full
  download without touching block structure (Deneb p2p FAQ); parallel propagation; blobs prunable after ~18 days while the
  block is kept (EIP-4844 Security Considerations).
- *Consequences:* inclusion proof + header signature check in every sidecar; equivocation keyed per `(slot, proposer, index)`.
  StereumLabs data (reply in https://ethresear.ch/t/23801) shows block-gossip arrival p99 7284 ms -> 3967 ms across the Fusaka
  boundary, attributed to blob sidecars no longer competing with the block. In Gloas header/proof are dropped again because
  commitments live in the bid and the block arrives first.
- *Status:* shipped (Deneb 2024-03-13; columns Fulu 2025-12-03).

### 4.2 Blob transactions announce-only in the EL pool
- *Decision:* never push blob txs; announce hashes (with type and size, EIP-5793) and let peers fetch.
- *Why:* mempool DoS; receivers control "which and how many transactions to receive" (EIP-4844 "Mempool issues").
- *Consequences:* blob txs still spread fast (50 % of nodes in < 2 s, Kiraly https://ethresear.ch/t/22329; 99 % seen in US and
  AU within 1 s of each other, ProbeLab https://ethresear.ch/t/22147); full replication becomes the dominant EL bandwidth cost
  at high blob counts (EIP-8070 Figure 1: EL ~4-5x the CL's average on Fusaka devnet-5).
- *Status:* shipped (Cancun); to be replaced by a sampled pool (EIP-8070, Last Call).

### 4.3 1D extension, column sampling, no row custody (PeerDAS) instead of 2D Danksharding
- *Decision:* extend each blob horizontally only (rate 1/2), sample whole columns.
- *Options:* full Danksharding 2D RS (K=256, N=512 per dimension, https://ethresear.ch/t/18963) with cell samples; 1D rows;
  1D columns.
- *Why:* staged path "reducing the complexity and risk of each upgrade", 2D later (fradamt, https://ethresear.ch/t/18046).
  EIP-7594 "Column sampling vs row sampling": reconstruction over columns is tractable because "nodes can be assumed to have
  much more of the complete data by default (e.g. because most/all of the blobs are in the public mempool)"; row extension
  "can be done in advance (not on the critical path), and moreover proof computation can be outsourced to senders", whereas
  sampling rows needs a vertical extension computed by the builder on the critical path. das-core FAQ: rows would help
  rollups and distributed reconstruction, "However, for simplicity, we don't assign row custody".
- *Consequences:* a column is unusable unless every blob's cell is present -> one missing mempool blob forces whole-column
  download (motivation for 4.9); reconstruction is all-or-nothing per node: every node with >= 64 columns repeats it (RowDAS:
  162 ms per blob recovery, 5.2 s CPU per reconstructor per slot at 32 blobs, up to 20 s at 128 blobs,
  https://ethresear.ch/t/25897). 1D sampling cost scales with blob count; 2D only for custody (fradamt,
  `data-availability-sampling.md` 2025-08-04).
- *Status:* shipped (Fulu). 2D remains research (4.10).

### 4.4 Gossip subnets instead of a DHT for dispersal
- *Decision:* gossipsub topics (one per column) disperse data; no DHT.
- *Options:* Kademlia DHT seeding and lookups (original Danksharding networking); Proto's PeerDHT; gossip subnets.
- *Why:* Codex simulations calibrated on IPFS: sampling 70-80 samples took "a couple of seconds", but seeding a 256x256 block
  (~262K samples) from one builder "was problematic in the timeline of one slot"; "just seeding tens of thousands of samples
  ... already took several minutes" (https://ethresear.ch/t/18732, arXiv 2402.09993). PeerDAS intent: "reuse well known,
  battle-tested p2p components" keeping honest-node work "in the same realm as 4844 (downloading < 1MB per slot)"
  (https://ethresear.ch/t/16541). SubnetDAS: subnets are "a tried and tested piece" (https://ethresear.ch/t/17169).
- *Consequences:* push-gossip amplification (mesh degree D=8) multiplies column bandwidth; motivates IDONTWANT, gossipsub v2
  announcements, batch publishing, partial messages, coding. das-core FAQ: number of subnets "doesn't really matter";
  stability depends on node count and churn.
- *Status:* shipped.

### 4.5 Subnet (custody) sampling only; peer sampling dropped from Fulu
- *Decision:* sampling = joining `SAMPLES_PER_SLOT` (8) column subnets; no random req/resp peer sampling in Fulu fork choice.
- *Options:* PeerDAS as first sketched (custody rows+columns, 75 peer-sampled samples per slot, example values in
  https://ethresear.ch/t/16541); peer sampling gating justification ("trailing fork choice", fradamt,
  `data-availability-sampling.md` 2024-07, ~line 791); SubnetDAS.
- *Why (fradamt, `data-availability-sampling.md` 2024-07-31, ~lines 1595-1665):* "dropping peer sampling means going back to
  ... SubnetDAS as a stepping stone (the current protocol minus peer sampling is precisely SubnetDAS, where custody = subnet
  sampling)"; compensate by raising full-node sampling to 8: "with 8 out of 128 we still get an 8x bandwidth reduction ...
  Even with custody = 16, it's a 4x bandwidth reduction". In the catastrophic case (malicious supermajority) peer sampling
  "does not actually offer much stronger protection" since it "does not come with anonymous routing of queries"; "the main
  strength of peer sampling is actually just that it's more efficient in bandwidth" (writeup
  https://hackmd.io/@fradamt/no-peer-sampling, not fetched). Migration idea: keep advertised custody 4 and do extra
  unadvertised subnet sampling so clients can later switch to peer sampling individually (~line 1690). Practical:
  devnet-0 died likely because nodes could not get custody columns from peers (jimmygchen, ~line 786).
- *Consequences:* `SAMPLES_PER_SLOT` counts custody groups, a unitless "security parameter" (fradamt 2025-07-01); queries
  public and linkable. Hoodi nodes often failed to get "enough blob columns to verify blocks" (https://ethresear.ch/t/23801).
- *Status:* shipped as subnet sampling; peer sampling a possible later per-client optimisation.

### 4.6 Parameters: 128 columns/groups/subnets, custody 4, sampling 8, validator custody 8 + 1 per 32 ETH
- *Why:* 128 columns -> 2 KiB cells; sampling 8 of 128 gives the EIP-7594 bound (fooling >= 2 % of 10,000 nodes <= 10^-20).
  Custody groups decouple custody units from columns (Discord 2025-06-27..07-01). Validator custody scales with stake so
  "nodes with more resources can contribute to a more stable backbone" (EIP-7594 Rationale); >= 4096 ETH -> supernode.
- *Rejected:* PR #4477 (raise `BALANCE_PER_ADDITIONAL_CUSTODY_GROUP` to 128 ETH, i.e. supernode threshold 16,384 ETH),
  closed 2025-08-05 (reasons not read). Earlier example values (32 rows/cols, custody 2, 75 samples) in the 2023 sketch.
- *Consequences:* cgc never decreases; Status v2 `earliest_available_slot` to avoid a "downscoring spree" after cgc increases
  (`data-availability-sampling.md` 2025-06-10).
- *Status:* shipped (Fulu).

### 4.7 Sender-computed cell proofs and the 6-blobs-per-tx cap
- *Decision:* sender supplies 128 cell proofs per blob; <= 6 blobs per tx (EIP-7594).
- *Why:* FK20 proof computation is expensive and would sit on the builder's critical path; verification is cheap; proofs are
  small relative to cells (EIP-7594 Networking).
- *Consequences:* wrapper version 1; old-format signed txs stopped propagating after Osaka (Discord 2025-11-17); larger
  Engine API bundles (serde benchmark, jimmygchen 2025-07-03).
- *Status:* shipped (Osaka).

### 4.8 getBlobs and distributed blob publishing: let the EL pool feed the CL
- *Decision:* CLs SHOULD call getBlobs on a valid block/column and, if all blobs are local, publish the columns themselves.
- *Options:* CL gossip only; V1 per-blob (Deneb); V2 all-or-nothing (Fulu); V3 partial; V4 cells.
- *Why:* most blob data is already in EL pools: theoretical 81.91 % public and pre-slot, 14.5 % never public, 4.12 % public
  only after slot start (ProbeLab, 2025-03-01..15, https://ethresear.ch/t/22147); empirical getBlobsV1 76.6 % complete in
  < 100 ms; 23.4 % partial, of which 98 % miss one blob (ProbeLab, May 2025, https://ethresear.ch/t/22475); Kiraly: getBlobs
  "works almost perfect" when all blobs were public (60 % of cases) but "the current version of the CL has no chance"
  otherwise; distributed publishing lets low-uplink proposers include more blobs ("the block builder doesn't even have to send
  out the blobs, just the block", https://ethresear.ch/t/22329).
- *Consequences:* V2 wastes local data if one blob is private -> 4.9; getBlobs latency sits on the forwarding path (100-500 ms
  on blob-devnet-0 vs ~1 ms in geth master benchmarks; `discord-el-networking-blobs-slots.md` 4.13).
- *Status:* V1 Deneb, V2 Fulu shipped; V3 (Osaka doc) partially implemented by CLs; V4 (Amsterdam doc) with sparse blobpool.

### 4.9 Cell-level deltas via gossipsub partial messages (no new topics, no fork)
- *Decision:* keep column topics; peers exchange bitmaps and only missing cells using the libp2p Partial Message Extension,
  pull by default (EIP-8136; consensus-specs `fulu/partial-columns`).
- *Options:* per-cell topics/messages; new req/resp; always-eager push; FullDAS cell-level messaging.
- *Why:* fixes the cliff "if even a single blob is missing then nodes must wait for the full columns" (Munizaga,
  https://ethresear.ch/t/23017); "does not require consensus changes, can be deployed in a backwards compatible way".
- *Consequences:* extra request round trip at first hop (optional eager push; eager header push in Fulu); scoring problem: a
  peer sending one cell at a time got full first-delivery credit and could take over meshes (aarsh, `cell-level-deltas.md`
  2026-04-28) -> spec asks to rate-limit rewards; Lighthouse on Hoodi: Australian nodes' average bandwidth 3 -> 2 MiB/s and the
  ~200 ms Australia DA penalty removed (danielknopik 2026-07-09). Gloas drops the header and the proposer's eager push.
- *Status:* specified (Fulu, Gloas), libp2p spec merged, default-on releases rolling out late 2026; not consensus-critical.

### 4.10 2D / FullDAS, LossyDAS: postponed
- *For 2D:* FullDAS (https://ethresear.ch/t/19529): "Danksharding was planned for 32MB blocks, but our current networking stack
  can't handle that"; separate dispersal (cell-level messaging, row/column cross-forwarding, in-network repair) from sampling
  (liteDAS, ephemeral connect, topic routing); "2D encoding ... is required for in-network-repair, the key to availability
  amplification". FullDASv2 (https://ethresear.ch/t/22477) targets "200+" blobs, adds getBlobs, EL encoding, RLNC options, and
  concludes "raw bandwidth is not the main concern ... it is per-message processing and signalling overhead". Wagner/D'Amato
  (https://ethresear.ch/t/22762): "the 2D approach or 1D with small cell sizes offer the best sampling properties"; open: per-sample
  topics "unlikely to be the right design", vertical extension on the critical path.
- *Against now:* fradamt (Discord 2025-08-04): first cut gossip duplication ("ROI here is much higher than big architectural
  changes"); 2D ~3x more sample-efficient at 32 field elements per cell but "only ~50% worse" for 1D once custody is counted;
  "we should most likely move to 32 field elements per cell".
- *LossyDAS/IncrementalDAS/DiDAS* (Codex, https://ethresear.ch/t/18963): tolerate a few missing samples with a slightly larger
  sample; grow the sample on failure; row-and-column-distinct samples in 2D. Not adopted.
- *Status:* research; RowDAS (4.12) is the first FullDAS-derived step proposed for a fork.

### 4.11 Propagation protocol improvements
- *IDONTWANT (gossipsub v1.2):* cited by EIP-7691 as enabling 6/9. Shipped.
- *Gossipsub v2.0 announcements (IANNOUNCE/INEED, libp2p specs PR #653):* 1,000-node sims (20 % 1 Gbps, 80 % 50 Mbps): 16
  messages by the 4 s deadline with `D_announce=0` vs 32 with `D_announce=7,8` -> "we can double whatever the blob count is in
  Pectra"; little gain above ~1 MB messages due to INEED timeouts (https://ethresear.ch/t/21893). Proposal.
- *Batch publishing* (https://ethresear.ch/t/21713): prioritize first copies of all columns when the publisher uplink is the
  bottleneck. Client adoption not verified here.
- *RLNC* (potuz, https://ethresear.ch/t/21370): N=10 chunks, combinations to ~40 peers; "5% of the bandwidth and ... 57% of the
  number of network hops"; +26 ms proposer CPU (< 2 ms parallel). Cell-centric coding survey (fradamt,
  https://ethresear.ch/t/22298) keeps cells as unit so mempool blobs contribute. Research; payload-side descendant EIP-8411
  (`discord-el-networking-blobs-slots.md` 3.5).

### 4.12 Distributed reconstruction: RowDAS (EIP-8371)
- *Proposal:* row assignment / row topics so reconstruction is shared per row instead of repeated per high-custody node.
- *Why:* up to 128x less reconstruction work (162 ms CPU per slot instead of up to 20 s at 128 blobs); "reconstruction no longer
  needs supernodes"; column completion within noise (-30 to +6 ms) in a Prysm prototype at up to 1000 nodes
  (https://ethresear.ch/t/25897).
- *Status:* "Proposed for Inclusion (PFI) in Hegotá" (post 2026-09-12). EIP text not read.

### 4.13 Sparse blobpool (EIP-8070) vs other EL designs
- *Options:* full replication; sharded pools; blob/mempool tickets (https://ethresear.ch/t/23338); blob streaming with ticketed
  ahead-of-time lane (https://ethresear.ch/t/24202); EL-encoded / RLNC blobs (FullDASv2).
- *Why EIP-8070:* "preserves the unstructured, stochastic nature of the current blobpool rather than introducing complex
  sharding architectures"; EL fetches exactly the CL's custody cells so getBlobs stays useful; ~4x lower average EL bandwidth.
  Normative peer scoring dropped as "brittle".
- *Status:* Last Call (deadline 2026-11-01); CFI* for Glamsterdam (ACDE 2025-12-04), optional in Glamsterdam devnets
  (`discord-el-networking-blobs-slots.md` 4.8). eth/73 (EIP-8408) Draft.

### 4.14 BPO forks for blob capacity
- *Options:* regular forks; on-chain voting; config-only BPO.
- *Why:* "a typical hard fork implementation requires thousands of lines of boilerplate"; parameters testable without code;
  on-chain voting too slow ("gas limit increase to 36M took nearly a year") (`eip-7892.md`).
- *Consequences:* each BPO changes `ForkDigest` (topic names); `nfd` ENR key.
- *Status:* shipped (Fulu), used twice. No BPO3 by 2026-10-09: usage "below 5 blobs/block on average" (jtraglia), "we can
  schedule a BPO in 3 weeks approx" (barnabasbusa) (`data-availability-sampling.md` 2026-10-09).

### 4.15 PQ-safe commitments: keep KZG for now, research hash-based "encode + prove"
- *Options:* Merkle/hash commitments + SNARK proving correct RS encoding ("encode + prove", Foundations of DAS sec. 7, ePrint
  2023/1079) = LeanDA; FRIDA (ePrint 2024/248) and ZODA set aside by the LeanDA authors because they lack *repairability*:
  "reconstructed symbols can be reinserted into the network and verify with respect to the (potentially maliciously generated)
  commitment" (https://ethresear.ch/t/25642).
- *LeanDA:* rows RS-extended as in PeerDAS; per-cell digests; row digests and column roots in Merkle trees; a LeanVM (WHIR)
  proof that the matrix is a valid codeword using a cheap probabilistic RS-membership check with Fiat-Shamir randomness from the
  commitment; samples are cell columns with Merkle paths. Benchmarks: ~0.9 MiB/s proving throughput, best end-to-end
  ~620 KiB/s (i9-14900), ~790 KiB/s (EPYC 9V74). Networking impact: samples carry Merkle paths instead of 48-byte proofs; the
  builder must prove on the critical path; reconstructed cells remain verifiable (repairability kept, unlike plain Merkle).
- *Security:* machine-checked Lean proof (mathlib + VCVio) that the optimized scheme is position- and code-binding (Wagner,
  https://ethresear.ch/t/25746; https://github.com/b-wagn/fv-pq-da); does not cover implementations.
- *Status:* research with benchmarked prototype (https://github.com/LongMeng-Crypto/PQ-DAS); no EIP or fork found.

## 5. Numbers worth quoting

| Number | What | Source, date |
|---|---|---|
| 131,072 B | blob (4096 x 32 B) | EIP-4844 |
| 2,048 B / 128 / 256 KiB | cell size / cells per extended blob / extended blob | `das-core.md`, `fulu.yaml` |
| 48 B | KZG commitment, KZG (cell) proof | EIP-4844, EIP-7594 |
| 3/6 -> 6/9 -> BPO1 max 15 -> BPO2 max 21 | target/max blobs: Cancun 2024-03-13, Prague 2025-05-07, 2025-12-09, 2026-01-07 | EIP-4844, EIP-7691, `mainnet.yaml` |
| 4096 epochs (~18 d) | blob and column serve window | `mainnet.yaml` |
| 8/128 = 1/16 | extended-data fraction sampled by a full node (1/8 of raw data) | `das-core.md`, EIP-7594 |
| 0.0027 | P(one node with 8 samples fooled when 63/128 columns released) | computed from spec values |
| <= 10^-20.04 | P(fooling 2 % of 10,000 nodes) | EIP-7594 Security |
| 4096 ETH | attached balance making a node a supernode | `fulu/p2p-interface.md` |
| 2000+ | estimated high-custody (>= 64 columns) nodes | RowDAS post 2026-09-12 |
| 81.91 % / 14.5 % / 4.12 % | blob txs public before slot / never public / public only after slot start (mainnet 2025-03-01..15) | ProbeLab https://ethresear.ch/t/22147 |
| 76.6 %; 98 % of partials miss 1 blob | getBlobsV1 complete hits < 100 ms (Prysm+Nethermind, home NUC, May 2025) | ProbeLab https://ethresear.ch/t/22475 |
| 60 % | blocks whose blobs were all public | Kiraly https://ethresear.ch/t/22329 (2025-05) |
| ~38 % | cases a node lacks at least one blob (motivation) | libp2p partial-messages spec |
| p50 -100..-200 ms; p99 12.4 s at 15 blobs | block validation latency after PeerDAS vs Pectra (mainnet BPO1) | Chainbound https://ethresear.ch/t/23801 (2026-01-05) |
| p75 0.9 % -> 1.8 %; p95 2.4 % -> 7 % | failed-attestation rate vs blob count, mainnet BPO1 (Pectra p75 ~0.6 %) | same |
| p99 11 % -> 37 % | non-attesting validators for 14 vs 21 blobs, Hoodi BPO2 | same |
| 7284 -> 3967 ms | block gossip arrival p99, Prysm receiver, pre vs post Fusaka | StereumLabs reply in https://ethresear.ch/t/23801 |
| 286 -> 339 ms | Teku block import delay pre-Fusaka vs post-BPO1 | same |
| RX -60 %, CPU +30 % | non-supernode resource shift at Fusaka | same (StereumLabs blog link) |
| 8.8 / 9.8 / 13.1 ms | data column gossip verification p95: Lighthouse / Teku / Grandine | same |
| ~0.5 % vs 0.77-1.79 % | missed-slot rate after slots with 0-15 vs 16-21 blobs (Dec 2025-Jan 2026) | MigaLabs https://ethresear.ch/t/23853 |
| median 6 -> 4 blobs | median blobs per slot fell after BPO1 | same |
| 165-259 | slots observed per blob count 16-21 out of >750,000 | same |
| 3.9 blobs/slot (Jun 2026); < 5 (Oct 2026) | mainnet blob usage | Discord `cell-level-deltas.md` 2026-06-22; `data-availability-sampling.md` 2026-10-09 |
| 3 -> 2 MiB/s | Australian Lighthouse node bandwidth with partial messages on Hoodi | `cell-level-deltas.md` 2026-07-09 |
| ~150 / ~2000 | Hoodi nodes with partial messages enabled | same |
| p = 0.15, D = 50 | sparse blobpool provider probability, peer degree | EIP-8070 |
| 0.985811 / 0.000296 | P(>= 3 providers among 50) / P(0) | EIP-8070 |
| ~0.25 (~4x) | sparse vs full blobpool average bandwidth | EIP-8070 |
| 162 ms; 5.2 s; 20 s | one blob recovery CPU; per reconstructor per slot at 32 blobs; at 128 blobs | RowDAS https://ethresear.ch/t/25897 |
| 16 -> 32 messages | publishable by 4 s with gossipsub v2 announcements (sim) | https://ethresear.ch/t/21893 |
| 5 % bandwidth, 57 % hops | RLNC block broadcast claim (theory) | https://ethresear.ch/t/21370 |
| ~0.9 MiB/s | LeanDA PQ-DAS proving throughput | https://ethresear.ch/t/25642 |
| 30 % faster, 4x less memory | Constantine PeerDAS crypto vs c-kzg-4844 | https://ethresear.ch/t/24978 (2026-05-27) |

## 6. Open questions and live debates (as of 2026-11-18)

1. **When to raise blob capacity again.** MigaLabs: no BPO until high-blob miss rates normalize and demand appears
   (2026-01-15). Chainbound: tail latency and attestation rates worsen with blob count; proposes a seeding supernode network.
   Discord 2026-10-09: trent_vanepps argues for preparing for latent demand; leobago: question is whether the network can sustain
   high bandwidth; cskiraly: networking changes are needed before capacity exists; barnabasbusa: a BPO could be scheduled in
   ~3 weeks if usage trends up.
2. **Partial messages in production:** scoring of partial-message peers; eager push policy; mixed networks (full vs partial)
   and IHAVE leakage; client coverage (Teku behind). `discord-el-networking-blobs-slots.md` 4.12.
3. **getBlobs shape:** V3 vs `hasBlobs` vs V4 cells; whether `custodyColumns` belongs in FCUv4 (EIP-8070) (`discord-...` 4.13).
4. **Sparse blobpool fork placement** (Glamsterdam CFI* vs later) and remaining threat-model items (RBF impact, selective
   withholding, eclipse) listed as open points in EIP-8070.
5. **Reconstruction scaling:** RowDAS (PFI Hegotá) vs relying on supernodes; open PR #4657 on publishing only custody columns.
6. **1D with smaller cells vs 2D:** fradamt's 32-field-element cells vs FullDAS 2D with separate sampling; vertical extension on
   the critical path; per-message overhead at 200+ blobs.
7. **Ahead-of-time vs just-in-time blobs:** blob streaming / tickets to make pre-propagation reliable and sampled
   (https://ethresear.ch/t/24202); interaction with ePBS where builders reveal columns after the attestation deadline.
8. **PQ DAS:** encode+prove (LeanDA) vs other PQ schemes; cost of proving on the builder's critical path; no timeline found.
9. **Normative KZG text** after its move to EthLib (endianness discrepancy, `cryptography-specs-kzg-README.md`).

## 7. Terms

- **Data availability (DA):** the property that block data was published so anyone can download it.
- **Data availability sampling (DAS):** checking availability by downloading random pieces of erasure-coded data.
- **Blob:** 4096 field elements (128 KiB) of opaque data attached to a type-3 transaction, committed by KZG.
- **Blob sidecar:** Deneb CL message carrying one blob, its commitment/proof, the signed block header and an inclusion proof.
- **Versioned hash:** `0x01 || sha256(commitment)[1:]`, how the EL tx references a blob.
- **KZG commitment:** 48-byte pairing-based polynomial commitment; opening proofs are 48 bytes; requires a trusted setup.
- **Reed-Solomon extension:** evaluating the blob polynomial at twice as many points so any half recovers all.
- **Cell:** 64 field elements (2 KiB) of an extended blob with its own KZG proof.
- **Column / DataColumnSidecar:** cell j of every blob in a block plus proofs and context; the PeerDAS sample and gossip unit.
- **Custody group:** unit of custody assignment (128 on mainnet, one column each).
- **cgc:** custody group count, advertised in ENR and MetaData.
- **Custody sampling / subnet sampling:** sampling by subscribing to the subnets of one's sampled custody groups.
- **Peer sampling:** requesting random samples from peers by req/resp (not in Fulu).
- **Supernode:** node custodying all columns (>= 4096 ETH attached, or voluntary).
- **Validator custody:** extra custody of 1 group per 32 ETH attached (min 8).
- **Reconstruction / cross-seeding:** recovering missing columns from >= 50 % and re-publishing them.
- **Distributed blob publishing:** CLs building and publishing columns from blobs fetched from their EL (getBlobs).
- **getBlobs:** Engine API methods (V1-V4) for the CL to fetch blobs/cells from the EL pool.
- **BPO fork:** blob-parameter-only fork changing blob limits via config (EIP-7892).
- **Partial messages:** gossipsub extension to exchange parts of a message referenced by a group ID and bitmaps.
- **Cell-level deltas:** EIP-8136 use of partial messages for columns.
- **Eager push:** sending parts before the peer's parts metadata arrives.
- **Sparse blobpool:** EIP-8070 sampled EL pool with provider/sampler roles.
- **Provider / sampler:** EIP-8070 roles (fetch all cells with p = 0.15 / fetch only custody cells).
- **Sampling noise (C_extra):** extra random column requested from providers to detect fake providers.
- **IDONTWANT / IANNOUNCE / INEED:** gossipsub controls to suppress duplicates / announce before sending / request.
- **RLNC:** random linear network coding; forwarding random linear combinations of chunks.
- **FullDAS / LossyDAS / DiDAS / IncrementalDAS / liteDAS:** Codex-team 2D DAS design and sampling variants.
- **SubnetDAS:** one subnet per sample; essentially Fulu PeerDAS without peer sampling.
- **RowDAS:** EIP-8371 distributed row-based reconstruction.
- **Repairability:** property that reconstructed symbols verify against the original commitment.
- **Encode + prove:** PQ DAS paradigm: hash commitments plus a SNARK that the committed data is a valid codeword.
- **AOT / JIT blobs:** blobs propagated ahead of time (mempool) vs in the slot's critical path.
- **ePBS (EIP-7732, Gloas):** builders commit via bids; commitments move into the bid.

## 8. Sources

### Specs and EIPs (copies in `sources/raw/data-availability/`)
- consensus-specs @ `2ea9d96a` (2026-11-17): `spec-deneb-p2p-interface.md`, `spec-fulu-das-core.md`,
  `spec-fulu-p2p-interface.md`, `spec-fulu-validator.md`, `spec-fulu-fork-choice.md`, `spec-fulu-partial-columns-p2p.md`,
  `spec-gloas-p2p-interface.md`, `spec-gloas-partial-columns-p2p.md`, `spec-eip8198-p2p-interface.md`,
  `consensus-specs-mainnet-config-excerpt.yaml` - normative mechanics and parameters.
- `cryptography-specs-kzg-README.md` (ethereum/cryptography-specs EthLib) - KZG/cell functions, normative-text question.
- `eip-4844.md` (Final), `eip-7594.md` (Final), `eip-7691.md` (Final), `eip-7892.md` (Final), `eip-7918.md` (Final),
  `eip-8070.md` (Last Call), `eip-8408.md` (Draft) - from ethereum/EIPs master, fetched 2026-11-18.
- `engine-cancun.md`, `engine-osaka.md`, `engine-amsterdam.md` (ethereum/execution-apis main) - getBlobsV1-V4, BlobsBundleV2.
- `libp2p-gossipsub-partial-messages.md` (libp2p/specs, PR #685) - partial message extension.

### Forum posts (ethresear.ch; raw dumps saved as `er-<id>-*.md`)
- 16541 PeerDAS (Ryan, 2023-09-04) - original design and goals.
- 17169 SubnetDAS (D'Amato, Dietrichs, 2023-11) - subnet sampling, linkability trade-off.
- 18046 From 4844 to Danksharding (D'Amato, 2024-01-30) - staged roadmap.
- 18732 Kademlia DHT limits (Bautista-Gomez et al., 2024-02-20) - why no DHT.
- 18963 LossyDAS (Kiraly et al., 2024-03-12) - sampling variants.
- 19529 FullDAS (Kiraly et al., 2024-05-12) - 2D networking design.
- 21370 RLNC block/blob propagation (potuz, 2025-01-07).
- 21713 Batch publishing (Kiraly, 2025-02-10).
- 21893 Gossipsub v2.0 (Pop, Nishant, Chirag, 2025-03-10).
- 22147 / 22475 ProbeLab theoretical and empirical getBlobs hit rates (cortze, 2025-04-14 / 2025-05-27).
- 22329 Is Data Available in the EL Mempool? (Kiraly, 2025-05-13).
- 22298 Cell-centric erasure/network coding (D'Amato, 2025-08-04).
- 22477 FullDASv2 (Kiraly, 2025-05-28).
- 22762 Revisiting Secure DAS in 1D and 2D (Wagner, D'Amato, 2025-07-17).
- 23017 Partial Messages and cell-level dissemination (Munizaga, 2025-09-03).
- 23801 Block & Blob Propagation with PeerDAS (Chainbound, 2026-01-05) - mainnet/Hoodi measurements + StereumLabs replies.
- 23853 Blob Analysis after Fusaka and BPO (MigaLabs, 2026-01-15) - miss rates by blob count.
- 24202 Blob streaming (QED, D'Amato, Julian, 2026-02-25).
- 24978 PeerDAS 30 % acceleration (mratsim, 2026-05-27).
- 25642 LeanDA design and benchmark (Meng, Wagner, Kadianakis, Risitano, 2026).
- 25746 Formally verified PQ-DAS security (Wagner, 2026-08-18).
- 25897 RowDAS (EIP-8371) measured (Kiraly, 2026-09-12).
- Also saved, skimmed only by title/head: 20426 PANDAS, 20562 peers for peer sampling, 20932, 20912, 21096, 22328, 22537,
  22613, 22651, 22709, 23018, 23338, 23839, 24611.

### Repositories / PRs
- consensus-specs PRs #3574, #3864, #4183, #4477, #4558, #4650, #4657, #4875, #5141, #5226, #5357, #5398, #5765, #5835
  (titles/dates from `gh search prs`, 2026-11-18).
- libp2p/specs PR #685 (partial messages), PR #653 (gossipsub v2.0, via 21893).

### Discord (`sources/discord/archive/`)
- `data-availability-sampling.md` - 2024-07-31 peer-sampling removal (fradamt), 2025-06-10 cgc/backfill/Status v2, 2025-06-27..07-01
  `SAMPLES_PER_SLOT` units, 2025-08-04 1D vs 2D, 2026-10-09 BPO debate.
- `cell-level-deltas.md` - partial messages devnet results and rollout (2026-04..09).
- `sparse-blobpool.md` - EIP-8070 implementation status (2026-06..09).
- Digest: `sources/notes/discord-el-networking-blobs-slots.md`.

## 9. Not verified

- **BPO1 target:** MigaLabs says BPO1 raised target "from 6 to 12"; Chainbound and EIP-7892's (illustrative) example use 10/15
  and 14/21. The CL config only lists max (15, 21). EL mainnet `blobSchedule` targets were not read from a client config.
- **Fusaka activation incident:** MigaLabs excluded "the first couple of days after Fusaka, as there was an abnormal number of
  missed slots"; the cause (client bug?) was not read from a primary postmortem.
- **EIP-8136 and EIP-8371 texts** were not read here (taken from the Discord digest and the RowDAS post).
- **getBlobsV4 timeout:** EIP-8070 says 500 ms; execution-apis Amsterdam text says 1 s.
- **EIP-8070 abstract** says validators download "8 out of 64 cells"; with 128 cells per extended blob this is 8/128 of extended
  data (= 1/8 of raw data). Wording inconsistency, not a parameter conflict.
- **LeanDA post date:** raw dump first-post timestamp 2026-09-30 vs search index topic date 2026-08-06; the formal-security post
  (2026-08-18) calls LeanDA "a previous post", so the earlier date is likely the original and the raw timestamp may reflect an edit.
- **PR #4477 rejection reasons**, the exact earlier PeerDAS parameter history (32 vs 128 subnets) and the hackmd
  "no-peer-sampling" writeup were not read.
- Reasons for 0.0027 etc. are my computations from spec constants (uniform sampling without replacement), not a quoted source.
- PANDAS, peer-sampling peer counts (20562), blob tickets (23338) and several other saved posts were not read beyond titles.
